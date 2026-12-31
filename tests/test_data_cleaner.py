"""
Unit tests for TechPulse Data Cleaner.
"""

import sys
import unittest
from pathlib import Path

# Ensure src is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pandas as pd

from techpulse.etl.data_cleaner import (
    DataCleaner,
    clean_html_text,
    convert_dates,
    filter_non_tech_jobs,
    handle_missing_values,
    remove_content_duplicates,
    remove_duplicates,
    standardize_text,
    validate_data,
)


class TestDataCleaner(unittest.TestCase):
    def test_remove_duplicates(self):
        df = pd.DataFrame({
            "slug": ["job-1", "job-1", "job-2"],
            "title": ["Dev 1", "Dev 1", "Dev 2"],
        })
        cleaned = remove_duplicates(df, "slug")
        self.assertEqual(len(cleaned), 2)
        self.assertListEqual(cleaned["slug"].tolist(), ["job-1", "job-2"])

    def test_handle_missing_values(self):
        df = pd.DataFrame({
            "title": ["Software Engineer", "", None, "Data Analyst"],
            "company_name": ["TechCorp", "Google", "Meta", None],
            "tags": [None, "[]", None, "['AI']"],
            "job_types": [None, None, "[]", "['Full-time']"],
        })
        cleaned = handle_missing_values(df)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned["title"].iloc[0], "Software Engineer")
        self.assertEqual(cleaned["tags"].iloc[0], "[]")
        self.assertEqual(cleaned["job_types"].iloc[0], "[]")

    def test_clean_html_text(self):
        raw_html = (
            "<h2>About the Role</h2>"
            "<p>We are hiring! Contact &amp; join us.</p>"
            "<ul><li>Python &amp; Pandas</li><li>FastAPI</li></ul>"
        )
        cleaned = clean_html_text(raw_html)
        self.assertIn("About the Role", cleaned)
        self.assertIn("Contact & join us.", cleaned)
        self.assertIn("• Python & Pandas", cleaned)
        self.assertIn("• FastAPI", cleaned)
        self.assertNotIn("<", cleaned)
        self.assertNotIn(">", cleaned)

    def test_convert_dates(self):
        df = pd.DataFrame({
            "created_at": [1795429844, "invalid_timestamp", None],
        })
        cleaned = convert_dates(df, "created_at")
        self.assertEqual(cleaned["created_at"].iloc[0], "2026-11-23 10:30:44")
        self.assertTrue(pd.isna(cleaned["created_at"].iloc[1]))
        self.assertTrue(pd.isna(cleaned["created_at"].iloc[2]))

    def test_standardize_text(self):
        df = pd.DataFrame({
            "slug": ["  job-slug-1  "],
            "location": ["   "],
            "company_name": ["Acme Corp"],
        })
        cleaned = standardize_text(df)
        self.assertEqual(cleaned["slug"].iloc[0], "job-slug-1")
        self.assertTrue(pd.isna(cleaned["location"].iloc[0]))
        self.assertEqual(cleaned["company_name"].iloc[0], "Acme Corp")

    def test_validate_data(self):
        df_before = pd.DataFrame({"title": ["A", "B", "C"]})
        df_after = pd.DataFrame({"title": ["A", "B"]})
        summary = validate_data(df_before, df_after)
        self.assertEqual(summary["records_before"], 3)
        self.assertEqual(summary["records_after"], 2)
        self.assertEqual(summary["records_removed"], 1)

    def test_clean_html_text_preserves_escaped_entities_and_strips_scripts(self):
        raw = (
            "<style>.x{color:red}</style>"
            "<script>alert('xss')</script>"
            "<p>Use &lt;T&gt; &amp; generics</p>"
        )
        cleaned = clean_html_text(raw)
        self.assertIn("Use <T> & generics", cleaned)
        self.assertNotIn("alert", cleaned)
        self.assertNotIn("color:red", cleaned)

    def test_save_processed_data_avoids_same_second_collisions(self):
        import tempfile
        from unittest.mock import patch

        from techpulse.etl.data_cleaner import save_processed_data

        df = pd.DataFrame({"slug": ["a"], "title": ["Dev"], "company_name": ["Corp"]})
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = Path(tmpdir)
            with patch("techpulse.etl.data_cleaner.datetime") as mock_dt:
                mock_dt.now.return_value.strftime.return_value = "20260101_120000"
                p1 = save_processed_data(df, output_dir=out_dir)
                p2 = save_processed_data(df, output_dir=out_dir)
                p3 = save_processed_data(df, output_dir=out_dir, filename="custom.csv")
                p4 = save_processed_data(df, output_dir=out_dir, filename="custom.csv")
                p5 = save_processed_data(df, output_dir=out_dir, filename="custom.csv")

            paths = [p1, p2, p3, p4, p5]
            self.assertEqual(len({p.name for p in paths}), 5)
            for p in paths:
                self.assertTrue(p.exists())

    def test_remove_content_duplicates(self):
        df = pd.DataFrame({
            "slug": ["s1", "s2", "s3"],
            "title": ["  Backend Engineer ", "backend engineer", "Backend Engineer"],
            "company_name": ["Acme GmbH", " acme gmbh ", "Acme GmbH"],
            "location": ["Berlin", "berlin ", "Munich"],
        })
        cleaned, removed = remove_content_duplicates(df)
        self.assertEqual(removed, 1)
        self.assertListEqual(cleaned["slug"].tolist(), ["s1", "s3"])

        # Empty DataFrame
        empty_cleaned, empty_removed = remove_content_duplicates(df.iloc[0:0])
        self.assertEqual(empty_removed, 0)
        self.assertTrue(empty_cleaned.empty)

        # Missing location column
        df_no_loc = pd.DataFrame({
            "slug": ["s1", "s2"],
            "title": ["Data Engineer", "data engineer "],
            "company_name": ["Corp", "corp"],
        })
        no_loc_cleaned, no_loc_removed = remove_content_duplicates(df_no_loc)
        self.assertEqual(no_loc_removed, 1)
        self.assertListEqual(no_loc_cleaned["slug"].tolist(), ["s1"])

    def test_filter_non_tech_jobs(self):
        df = pd.DataFrame({
            "slug": ["placeholder", "sales-plain", "recruiter-plain", "sales-tech-hint", "recruiter-python", "swe"],
            "title": [
                "IT Support Specialist [STADT]",
                "Account Executive",
                "Technical Recruiter",
                "IT Sales Engineer",
                "Talent Acquisition Partner",
                "Senior Software Engineer",
            ],
            "description": [
                "Helpdesk in [CITY]",
                "Drive B2B revenue and manage client accounts.",
                "Source candidates and manage interviews.",
                "Work with enterprise customers on cloud architecture.",
                "Hiring engineers working with Python and PostgreSQL.",
                "Build backend services.",
            ],
        })
        cleaned, dropped = filter_non_tech_jobs(df)
        self.assertEqual(dropped, 3)
        self.assertListEqual(
            cleaned["slug"].tolist(),
            ["sales-tech-hint", "recruiter-python", "swe"],
        )

    def test_data_cleaner_run_optional_flags_and_backwards_compatibility(self):
        import tempfile

        raw_df = pd.DataFrame({
            "slug": ["s1", "s2", "s3", "s4"],
            "title": [
                "Backend Developer",
                "backend developer",
                "Account Executive",
                "Software Engineer",
            ],
            "company_name": ["Acme", "Acme", "Acme", "Beta"],
            "location": ["Berlin", "berlin", "Berlin", "Munich"],
            "description": [
                "<p>Python and FastAPI</p>",
                "<p>Python and FastAPI</p>",
                "<p>Outbound sales calls</p>",
                "<p>Build APIs</p>",
            ],
            "created_at": [1795429844, 1795429844, 1795429844, 1795429844],
            "tags": ["[]", "[]", "[]", "[]"],
            "job_types": ["[]", "[]", "[]", "[]"],
        })

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            raw_csv = tmp_path / "raw.csv"
            raw_df.to_csv(raw_csv, index=False)

            cleaner = DataCleaner(raw_dir=tmp_path, processed_dir=tmp_path / "out")

            # Default flags preserve existing behavior (no content dedup / non-tech filtering)
            _, default_summary = cleaner.run(input_file=raw_csv, output_filename="default.csv")
            self.assertEqual(default_summary["records_after"], 4)
            self.assertEqual(default_summary["content_duplicates_removed"], 0)
            self.assertEqual(default_summary["non_tech_removed"], 0)

            # Enabled flags deduplicate content and filter non-tech roles
            _, filtered_summary = cleaner.run(
                input_file=raw_csv,
                output_filename="filtered.csv",
                filter_non_tech=True,
                deduplicate_content=True,
            )
            self.assertEqual(filtered_summary["records_after"], 2)
            self.assertEqual(filtered_summary["content_duplicates_removed"], 1)
            self.assertEqual(filtered_summary["non_tech_removed"], 1)

    def test_is_tech_or_relevant_job_uppercase_it_vs_lowercase_it(self):
        """Verify lowercase 'it' in non-tech titles is dropped while uppercase 'IT' is kept."""
        from src.techpulse.etl.data_cleaner import _is_tech_or_relevant_job

        self.assertFalse(
            _is_tech_or_relevant_job("Make it happen - Sales Representative", "Outbound calls")
        )
        self.assertTrue(
            _is_tech_or_relevant_job("IT Sales Representative", "Outbound calls")
        )


if __name__ == "__main__":
    unittest.main()
