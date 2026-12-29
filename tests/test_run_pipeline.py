"""
Unit tests for TechPulse End-to-End ETL Pipeline Orchestrator.
All pipeline stages are mocked so no network or database calls occur.
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.etl.run_pipeline import PipelineResult, run_etl_pipeline
from techpulse.etl.skill_backfill import BackfillMetrics


class TestRunPipeline(unittest.TestCase):
    def test_full_four_stage_flow_defaults(self):
        raw_path = Path("data/raw/jobs_raw.csv")
        processed_path = Path("data/processed/jobs_processed.csv")
        cleaning_summary = {
            "records_before": 10,
            "records_after": 7,
            "records_removed": 3,
            "content_duplicates_removed": 1,
            "non_tech_removed": 2,
        }
        load_metrics = {
            "inserted": 5,
            "updated": 2,
            "skipped": 0,
            "failed": 0,
        }
        backfill_metrics = BackfillMetrics(
            total_taxonomy_skills=66,
            skills_inserted=66,
            skills_existing=0,
            total_jobs_analyzed=7,
            jobs_with_skills=6,
            jobs_without_skills=1,
            associations_inserted=18,
            associations_existing=0,
            associations_deleted=0,
        )
        fake_engine = MagicMock()

        with (
            patch("techpulse.etl.run_pipeline.collect_jobs", return_value=raw_path) as mock_collect,
            patch(
                "techpulse.etl.run_pipeline.clean_jobs",
                return_value=(processed_path, cleaning_summary),
            ) as mock_clean,
            patch("techpulse.etl.run_pipeline.load_jobs", return_value=load_metrics) as mock_load,
            patch(
                "techpulse.etl.run_pipeline.backfill_skills",
                return_value=backfill_metrics,
            ) as mock_backfill,
        ):
            result = run_etl_pipeline(engine=fake_engine)

        self.assertIsInstance(result, PipelineResult)
        self.assertEqual(result.raw_csv_path, raw_path)
        self.assertEqual(result.processed_csv_path, processed_path)
        self.assertEqual(result.cleaning_summary, cleaning_summary)
        self.assertEqual(result.load_metrics, load_metrics)
        self.assertEqual(result.backfill_metrics, backfill_metrics)
        self.assertGreaterEqual(result.elapsed_seconds, 0.0)

        mock_collect.assert_called_once_with(output_dir=None, max_pages=None)
        mock_clean.assert_called_once_with(
            input_file=raw_path,
            output_dir=None,
            filter_non_tech=True,
            deduplicate_content=True,
        )
        mock_load.assert_called_once_with(
            file_path=processed_path,
            engine=fake_engine,
            conflict_strategy="update",
        )
        mock_backfill.assert_called_once_with(engine=fake_engine)

    def test_input_raw_csv_skips_collect_and_validates_existence(self):
        with self.assertRaises(FileNotFoundError):
            run_etl_pipeline(input_raw_csv=Path("non_existent_raw_file.csv"))

        with tempfile.TemporaryDirectory() as tmpdir:
            raw_csv = Path(tmpdir) / "existing_raw.csv"
            raw_csv.write_text("slug,title,company_name\n", encoding="utf-8")
            processed_csv = Path(tmpdir) / "processed.csv"

            with (
                patch("techpulse.etl.run_pipeline.collect_jobs") as mock_collect,
                patch(
                    "techpulse.etl.run_pipeline.clean_jobs",
                    return_value=(processed_csv, {"records_before": 0, "records_after": 0, "records_removed": 0}),
                ) as mock_clean,
                patch(
                    "techpulse.etl.run_pipeline.load_jobs",
                    return_value={"inserted": 0, "updated": 0, "skipped": 0, "failed": 0},
                ),
                patch("techpulse.etl.run_pipeline.backfill_skills", return_value=BackfillMetrics()),
            ):
                result = run_etl_pipeline(input_raw_csv=raw_csv)

            mock_collect.assert_not_called()
            mock_clean.assert_called_once_with(
                input_file=raw_csv,
                output_dir=None,
                filter_non_tech=True,
                deduplicate_content=True,
            )
            self.assertEqual(result.raw_csv_path, raw_csv)

    def test_skip_backfill_sets_metrics_none(self):
        raw_path = Path("data/raw/jobs_raw.csv")
        processed_path = Path("data/processed/jobs_processed.csv")

        with (
            patch("techpulse.etl.run_pipeline.collect_jobs", return_value=raw_path),
            patch(
                "techpulse.etl.run_pipeline.clean_jobs",
                return_value=(processed_path, {"records_before": 2, "records_after": 2, "records_removed": 0}),
            ),
            patch(
                "techpulse.etl.run_pipeline.load_jobs",
                return_value={"inserted": 2, "updated": 0, "skipped": 0, "failed": 0},
            ),
            patch("techpulse.etl.run_pipeline.backfill_skills") as mock_backfill,
        ):
            result = run_etl_pipeline(skip_backfill=True)

        mock_backfill.assert_not_called()
        self.assertIsNone(result.backfill_metrics)
        summary_text = result.format_summary()
        self.assertIn("Skill Backfill    : skipped", summary_text)

    def test_invalid_conflict_strategy_raises_value_error(self):
        with self.assertRaises(ValueError):
            run_etl_pipeline(conflict_strategy="replace")

    def test_format_summary_renders_all_sections(self):
        result = PipelineResult(
            raw_csv_path=Path("data/raw/raw.csv"),
            processed_csv_path=Path("data/processed/proc.csv"),
            cleaning_summary={
                "records_before": 12,
                "records_after": 9,
                "records_removed": 3,
                "content_duplicates_removed": 1,
                "non_tech_removed": 2,
            },
            load_metrics={
                "inserted": 6,
                "updated": 3,
                "skipped": 0,
                "failed": 0,
            },
            backfill_metrics=BackfillMetrics(
                total_jobs_analyzed=9,
                jobs_with_skills=8,
                skills_inserted=10,
                skills_existing=56,
                associations_inserted=20,
                associations_existing=4,
                associations_deleted=1,
            ),
            elapsed_seconds=1.23,
        )

        summary = result.format_summary()
        self.assertIn("Raw CSV", summary)
        self.assertIn("Processed CSV", summary)
        self.assertIn("before=12, after=9, dropped=3 (content_dups=1, non_tech=2)", summary)
        self.assertIn("inserted=6, updated=3, skipped=0, failed=0", summary)
        self.assertIn("analyzed 9 jobs (8 with skills)", summary)
        self.assertIn("inserted=10, existing=56", summary)
        self.assertIn("inserted=20, existing=4, deleted=1", summary)
        self.assertIn("1.23s", summary)


if __name__ == "__main__":
    unittest.main()
