"""Tests for the unattended daily ETL run."""

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.etl import daily_collect

PIPELINE = "techpulse.etl.run_pipeline.run_etl_pipeline"


def _result(failed=0):
    return SimpleNamespace(load_metrics={"inserted": 3, "updated": 5, "failed": failed})


class TestDailyCollect(unittest.TestCase):
    def test_success_keeps_files_out_of_manual_folders(self):
        with patch(PIPELINE, return_value=_result()) as run:
            self.assertTrue(daily_collect.run_daily())
        run.assert_called_once()
        self.assertEqual(run.call_args.kwargs["raw_dir"], daily_collect.DAILY_DIR / "raw")
        self.assertEqual(run.call_args.kwargs["processed_dir"], daily_collect.DAILY_DIR / "processed")

    def test_retries_then_succeeds(self):
        with patch(PIPELINE, side_effect=[ConnectionError("no network"), _result()]) as run:
            with self.assertLogs(daily_collect.logger, "ERROR"):
                self.assertTrue(daily_collect.run_daily(delay=0))
        self.assertEqual(run.call_count, 2)

    def test_gives_up_and_reports_failure(self):
        for outcome in ({"side_effect": RuntimeError("db down")}, {"return_value": _result(failed=2)}):
            with patch(PIPELINE, **outcome) as run:
                with self.assertLogs(daily_collect.logger, "ERROR") as logs:
                    self.assertFalse(daily_collect.run_daily(attempts=2, delay=0))
            self.assertEqual(run.call_count, 2)
            self.assertIn("DAILY RUN FAILED", logs.output[-1])

    def test_prune_removes_only_old_csv_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw"
            raw.mkdir()
            for name in ("old.csv", "new.csv", "old.txt"):
                (raw / name).write_text("x")
            past = time.time() - 40 * 86_400
            for name in ("old.csv", "old.txt"):
                os.utime(raw / name, (past, past))
            self.assertEqual(daily_collect.prune_old_files(Path(tmp), keep_days=30), 1)
            self.assertEqual(sorted(f.name for f in raw.iterdir()), ["new.csv", "old.txt"])


if __name__ == "__main__":
    unittest.main()
