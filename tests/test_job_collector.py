"""
Unit tests for TechPulse Job Collector (job_collector.py).
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import requests

# Ensure src is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.etl.job_collector import JobCollector, _parse_timeout_seconds


class TestJobCollector(unittest.TestCase):
    """Test suite for float timeout parsing and collision-safe CSV export."""

    def test_parse_timeout_seconds_valid_and_invalid(self):
        """Verify _parse_timeout_seconds parses positive floats and falls back safely."""
        self.assertEqual(_parse_timeout_seconds("2.5"), 2.5)
        self.assertEqual(_parse_timeout_seconds(" 10 "), 10.0)
        self.assertEqual(_parse_timeout_seconds(None), 15.0)
        self.assertEqual(_parse_timeout_seconds(""), 15.0)
        self.assertEqual(_parse_timeout_seconds("0"), 15.0)
        self.assertEqual(_parse_timeout_seconds("-3.5"), 15.0)
        self.assertEqual(_parse_timeout_seconds("nan"), 15.0)
        self.assertEqual(_parse_timeout_seconds("inf"), 15.0)
        self.assertEqual(_parse_timeout_seconds("invalid", default=20.0), 20.0)

    def test_fetch_jobs_accepts_float_timeout_and_logs_timeout(self):
        """Verify JobCollector passes float timeout to requests.get and handles Timeout cleanly."""
        collector = JobCollector(timeout=2.5)
        self.assertEqual(collector.timeout, 2.5)

        with patch("techpulse.etl.job_collector.requests.get", side_effect=requests.exceptions.Timeout("timed out")) as mock_get:
            with self.assertRaises(requests.exceptions.Timeout):
                collector.fetch_jobs()
            mock_get.assert_called_once()
            _, kwargs = mock_get.call_args
            self.assertEqual(kwargs["timeout"], 2.5)

    def test_save_to_csv_avoids_same_second_collisions(self):
        """Verify save_to_csv avoids overwriting existing files even within the same second."""
        df = pd.DataFrame([{"slug": "a", "title": "Engineer"}])
        with tempfile.TemporaryDirectory() as tmpdir:
            collector = JobCollector(output_dir=Path(tmpdir))
            with patch("techpulse.etl.job_collector.datetime") as mock_dt:
                mock_dt.now.return_value.strftime.return_value = "20260101_120000"
                p1 = collector.save_to_csv(df)
                p2 = collector.save_to_csv(df)
                p3 = collector.save_to_csv(df, filename="raw.csv")
                p4 = collector.save_to_csv(df, filename="raw.csv")
                p5 = collector.save_to_csv(df, filename="raw.csv")

            paths = [p1, p2, p3, p4, p5]
            self.assertEqual(len({p.name for p in paths}), 5)
            for p in paths:
                self.assertTrue(p.exists())


if __name__ == "__main__":
    unittest.main()
