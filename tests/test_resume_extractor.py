"""
Unit tests for pure resume skill analysis (`techpulse.matching.resume_extractor`).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from techpulse.etl.skill_extractor import SKILL_TAXONOMY, TAXONOMY_CATEGORIES
from techpulse.matching.resume_extractor import (
    TEXT_PREVIEW_LIMIT,
    analyze_resume_text,
)
from techpulse.matching.resume_parser import EmptyDocumentError


class TestResumeExtractor(unittest.TestCase):
    """Test suite for pure skill analysis and enrichment."""

    def test_skill_detection_category_ordering_and_coverage(self):
        resume_text = (
            "Experienced engineer proficient in Git, AWS, PostgreSQL, React, "
            "FastAPI, and Python with Docker containerization."
        )
        result = analyze_resume_text(resume_text)

        expected_categories = [
            cat
            for cat in TAXONOMY_CATEGORIES
            if cat
            in {
                "Programming Languages",
                "Frontend",
                "Backend",
                "Databases",
                "Cloud",
                "DevOps and Infrastructure",
                "Version Control",
            }
        ]
        self.assertEqual(list(result["skills_by_category"].keys()), expected_categories)
        self.assertEqual(result["total_skills_detected"], 7)
        self.assertEqual(result["total_taxonomy_skills"], len(SKILL_TAXONOMY))
        expected_pct = round((7 / len(SKILL_TAXONOMY)) * 100.0, 1)
        self.assertEqual(result["taxonomy_coverage_pct"], expected_pct)
        self.assertEqual(result["categories_detected"], 7)
        self.assertEqual(result["total_categories"], len(TAXONOMY_CATEGORIES))
        self.assertEqual(result["warnings"], [])

    def test_sorting_by_market_job_count_desc_then_name_asc(self):
        resume_text = (
            "Core stack includes Python, FastAPI, Docker, AWS, and PostgreSQL "
            "for building cloud-native microservices."
        )
        demand = {
            "FastAPI": 15,
            "Docker": 50,
            "AWS": 50,
            "Python": 120,
            # PostgreSQL intentionally omitted -> defaults to 0
        }
        result = analyze_resume_text(resume_text, job_demand=demand)
        ordered_names = [item["skill"] for item in result["skills"]]
        self.assertEqual(
            ordered_names,
            ["Python", "AWS", "Docker", "FastAPI", "PostgreSQL"],
        )
        self.assertEqual(result["skills"][-1]["market_job_count"], 0)

    def test_warnings_for_short_text_and_zero_skills(self):
        short_no_skills = "Looking for a role in operations and management."
        result = analyze_resume_text(short_no_skills)
        self.assertEqual(result["total_skills_detected"], 0)
        self.assertEqual(len(result["warnings"]), 2)
        self.assertTrue(any("Very short text" in w for w in result["warnings"]))
        self.assertTrue(any("No canonical technical skills" in w for w in result["warnings"]))

    def test_empty_or_whitespace_text_raises_empty_document_error(self):
        for blank in ("", "   \n\t  "):
            with self.subTest(text=repr(blank)):
                with self.assertRaises(EmptyDocumentError):
                    analyze_resume_text(blank)

    def test_text_preview_truncated_at_limit(self):
        long_text = "Python developer " + ("x" * (TEXT_PREVIEW_LIMIT + 500))
        result = analyze_resume_text(long_text)
        self.assertEqual(len(result["text_preview"]), TEXT_PREVIEW_LIMIT)
        self.assertEqual(result["char_count"], len(long_text.strip()))


if __name__ == "__main__":
    unittest.main()
