"""
End-to-End ETL Pipeline Orchestrator for TechPulse.

Coordinates all four ETL stages in sequence:
    1. Extract: Collect job listings from Arbeitnow API (or use an existing raw CSV)
    2. Transform: Clean, deduplicate, and filter non-technical job postings
    3. Load: Upsert or skip job records in PostgreSQL
    4. Backfill: Extract canonical technical skills and populate job_skills

Usage from CLI:
    python -m techpulse.etl.run_pipeline
    python -m techpulse.etl.run_pipeline --input-raw-csv data/raw/jobs_raw.csv --skip-backfill
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from sqlalchemy import Engine

# ---------------------------------------------------------------------------
# Path & Environment Setup
# ---------------------------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.etl.data_cleaner import clean_jobs
from techpulse.etl.db_loader import load_jobs
from techpulse.etl.job_collector import collect_jobs
from techpulse.etl.skill_backfill import BackfillMetrics, backfill_skills

# ---------------------------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("techpulse.etl.run_pipeline")


@dataclass
class PipelineResult:
    """Structured result returned by an end-to-end ETL pipeline run."""

    raw_csv_path: Path
    processed_csv_path: Path
    cleaning_summary: Dict[str, Any]
    load_metrics: Dict[str, Any]
    backfill_metrics: Optional[BackfillMetrics]
    elapsed_seconds: float

    def format_summary(self) -> str:
        """Render a concise, human-readable summary of all pipeline stages."""
        records_before = self.cleaning_summary.get("records_before", 0)
        records_after = self.cleaning_summary.get("records_after", 0)
        records_removed = self.cleaning_summary.get("records_removed", 0)
        content_dups = self.cleaning_summary.get("content_duplicates_removed", 0)
        non_tech_removed = self.cleaning_summary.get("non_tech_removed", 0)

        inserted = self.load_metrics.get("inserted", 0)
        updated = self.load_metrics.get("updated", 0)
        skipped = self.load_metrics.get("skipped", 0)
        failed = self.load_metrics.get("failed", 0)

        if self.backfill_metrics is None:
            backfill_lines = ["Skill Backfill    : skipped"]
        else:
            backfill_lines = [
                f"Skill Backfill    : analyzed {self.backfill_metrics.total_jobs_analyzed} jobs "
                f"({self.backfill_metrics.jobs_with_skills} with skills)",
                f"  - Skills        : inserted={self.backfill_metrics.skills_inserted}, "
                f"existing={self.backfill_metrics.skills_existing}",
                f"  - Associations  : inserted={self.backfill_metrics.associations_inserted}, "
                f"existing={self.backfill_metrics.associations_existing}, "
                f"deleted={self.backfill_metrics.associations_deleted}",
            ]

        lines = [
            "=" * 70,
            "TECHPULSE - END-TO-END ETL PIPELINE COMPLETE",
            "=" * 70,
            f"Raw CSV           : {self.raw_csv_path}",
            f"Processed CSV     : {self.processed_csv_path}",
            f"Cleaning          : before={records_before}, after={records_after}, dropped={records_removed} "
            f"(content_dups={content_dups}, non_tech={non_tech_removed})",
            f"Database Load     : inserted={inserted}, updated={updated}, skipped={skipped}, failed={failed}",
            *backfill_lines,
            f"Elapsed Time      : {self.elapsed_seconds:.2f}s",
            "=" * 70,
        ]
        return "\n".join(lines)


def run_etl_pipeline(
    raw_dir: Optional[Path] = None,
    processed_dir: Optional[Path] = None,
    input_raw_csv: Optional[Path] = None,
    conflict_strategy: str = "update",
    filter_non_tech: bool = True,
    deduplicate_content: bool = True,
    skip_backfill: bool = False,
    engine: Optional[Engine] = None,
    max_pages: Optional[int] = None,
) -> PipelineResult:
    """
    Execute the full TechPulse ETL pipeline (Extract -> Transform -> Load -> Backfill).

    Args:
        raw_dir: Optional directory for saving raw CSVs when collecting from API.
        processed_dir: Optional directory for saving cleaned CSVs.
        input_raw_csv: Optional existing raw CSV path; skips API collection when set.
        conflict_strategy: DB conflict handling ('update' or 'skip').
        filter_non_tech: Whether to filter out non-tech and placeholder listings.
        deduplicate_content: Whether to deduplicate by (title, company_name, location).
        skip_backfill: If True, skip the skill backfill stage.
        engine: Optional SQLAlchemy Engine for database stages.
        max_pages: Optional limit on API pages collected.

    Returns:
        PipelineResult: Paths, stage metrics, and total elapsed time.

    Raises:
        ValueError: If conflict_strategy is not 'update' or 'skip'.
        FileNotFoundError: If input_raw_csv is provided but does not exist.
    """
    if conflict_strategy not in ("update", "skip"):
        raise ValueError(
            f"Unknown conflict strategy '{conflict_strategy}'. Expected 'update' or 'skip'."
        )

    if input_raw_csv is not None:
        raw_csv_path = Path(input_raw_csv)
        if not raw_csv_path.exists():
            raise FileNotFoundError(f"Input raw CSV file does not exist: {raw_csv_path}")
    else:
        raw_csv_path = None

    start_time = time.perf_counter()
    logger.info("=== Starting TechPulse End-to-End ETL Pipeline ===")

    if raw_csv_path is None:
        raw_csv_path = collect_jobs(output_dir=raw_dir, max_pages=max_pages)
    else:
        logger.info("Using provided raw CSV (skipping API collection): %s", raw_csv_path)

    processed_csv_path, cleaning_summary = clean_jobs(
        input_file=raw_csv_path,
        output_dir=processed_dir,
        filter_non_tech=filter_non_tech,
        deduplicate_content=deduplicate_content,
    )

    load_metrics = load_jobs(
        file_path=processed_csv_path,
        engine=engine,
        conflict_strategy=conflict_strategy,
    )

    backfill_metrics: Optional[BackfillMetrics] = None
    if not skip_backfill:
        backfill_metrics = backfill_skills(engine=engine)
    else:
        logger.info("Skipping skill backfill stage (--skip-backfill).")

    elapsed_seconds = time.perf_counter() - start_time
    logger.info(
        "=== TechPulse End-to-End ETL Pipeline Completed in %.2fs ===",
        elapsed_seconds,
    )

    return PipelineResult(
        raw_csv_path=raw_csv_path,
        processed_csv_path=processed_csv_path,
        cleaning_summary=cleaning_summary,
        load_metrics=load_metrics,
        backfill_metrics=backfill_metrics,
        elapsed_seconds=elapsed_seconds,
    )


def _build_arg_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the ETL pipeline runner."""
    parser = argparse.ArgumentParser(
        description="Run the TechPulse end-to-end ETL pipeline."
    )
    parser.add_argument(
        "--input-raw-csv",
        type=Path,
        default=None,
        help="Path to an existing raw CSV file (skips API collection).",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=None,
        help="Maximum API pages to collect (default: ARBEITNOW_MAX_PAGES or 50).",
    )
    parser.add_argument(
        "--conflict-strategy",
        choices=["update", "skip"],
        default="update",
        help="Database conflict resolution strategy (default: update).",
    )
    parser.add_argument(
        "--no-filter-non-tech",
        action="store_true",
        help="Disable conservative non-tech and placeholder job filtering.",
    )
    parser.add_argument(
        "--no-dedup-content",
        action="store_true",
        help="Disable content-based deduplication on (title, company_name, location).",
    )
    parser.add_argument(
        "--skip-backfill",
        action="store_true",
        help="Skip the canonical skill backfill stage.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> None:
    """CLI entrypoint for running the end-to-end TechPulse ETL pipeline."""
    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    try:
        result = run_etl_pipeline(
            input_raw_csv=args.input_raw_csv,
            conflict_strategy=args.conflict_strategy,
            filter_non_tech=not args.no_filter_non_tech,
            deduplicate_content=not args.no_dedup_content,
            skip_backfill=args.skip_backfill,
            max_pages=args.max_pages,
        )
        print("\n" + result.format_summary() + "\n")
    except Exception as exc:
        logger.exception("End-to-end ETL pipeline failed: %s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
