"""
Unattended daily run of the ETL pipeline, started by Windows Task Scheduler.

Set up or remove the schedule with scripts/schedule_daily_collect.ps1.

- Output goes to data/logs/daily_collect.log, because nobody is watching a console.
- CSV files go to data/daily/ and are deleted after KEEP_DAYS. Files in data/raw and
  data/processed come from manual runs and are never touched.
- After a successful run the database is backed up to data/backups/.
- A failed run is retried, in case the network or PostgreSQL is not up yet.
"""

from __future__ import annotations

import logging
import sys
import time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

DAILY_DIR = PROJECT_ROOT / "data" / "daily"
LOG_FILE = PROJECT_ROOT / "data" / "logs" / "daily_collect.log"
KEEP_DAYS = 30
MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 600
MAX_LOG_BYTES = 2_000_000

logger = logging.getLogger("techpulse.etl.daily_collect")


def prune_old_files(directory: Path = DAILY_DIR, keep_days: int = KEEP_DAYS) -> int:
    """Delete CSV files in the daily directory older than keep_days. Returns the count."""
    cutoff = time.time() - keep_days * 86_400
    old_files = [f for f in directory.glob("*/*.csv") if f.stat().st_mtime < cutoff]
    for file in old_files:
        file.unlink()
    return len(old_files)


def run_daily(attempts: int = MAX_ATTEMPTS, delay: float = RETRY_DELAY_SECONDS) -> bool:
    """Run the pipeline, retrying on failure. Returns True when a run succeeds."""
    from techpulse.etl.run_pipeline import run_etl_pipeline

    for attempt in range(1, attempts + 1):
        try:
            result = run_etl_pipeline(
                raw_dir=DAILY_DIR / "raw",
                processed_dir=DAILY_DIR / "processed",
            )
            load = result.load_metrics
            if load.get("failed", 0):
                raise RuntimeError(f"{load['failed']} records failed to load")
            logger.info(
                "DAILY RUN OK: %d new jobs, %d updated.",
                load.get("inserted", 0),
                load.get("updated", 0),
            )
            return True
        except Exception:
            logger.exception("Daily run attempt %d of %d failed.", attempt, attempts)
            if attempt < attempts:
                time.sleep(delay)
    logger.error("DAILY RUN FAILED after %d attempts.", attempts)
    return False


def run_backup() -> bool:
    """Back up the database. A failure is logged, because the collected jobs are already saved."""
    from techpulse.database.backup import create_backup

    try:
        create_backup()
        return True
    except Exception:
        logger.exception("DAILY BACKUP FAILED. The collected jobs are saved.")
        return False


def main() -> int:
    """Run once with all output in the log file. Returns the process exit code."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if LOG_FILE.exists() and LOG_FILE.stat().st_size > MAX_LOG_BYTES:
        LOG_FILE.replace(LOG_FILE.with_suffix(".old.log"))

    # pythonw.exe has no console, so redirect before the ETL modules set up logging.
    with open(LOG_FILE, "a", encoding="utf-8", buffering=1) as log:
        with redirect_stdout(log), redirect_stderr(log):
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
                stream=log,
                force=True,
            )
            try:
                # A failed backup also gives exit code 1, so Task Scheduler shows it.
                succeeded = run_daily() and run_backup()
                logger.info("Removed %d old CSV file(s).", prune_old_files())
                return 0 if succeeded else 1
            finally:
                logging.shutdown()


if __name__ == "__main__":
    sys.exit(main())
