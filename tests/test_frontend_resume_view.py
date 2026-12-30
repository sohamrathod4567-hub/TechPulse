"""
Unit tests for Resume Skill Extractor view helpers and chart generator
(frontend/views/resume_analyzer.py).
"""

from __future__ import annotations

import csv
import io
import json
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import plotly.graph_objects as go

from frontend.views.resume_analyzer import (
    ALLOWED_UPLOAD_TYPES,
    MAX_RESUME_BYTES,
    build_category_badges_html,
    build_match_card_html,
    create_resume_skill_demand_chart,
    format_skills_as_csv,
    format_skills_as_json,
)


class TestResumeAnalyzerHelpers(unittest.TestCase):
    """Test suite for pure helpers and chart generation in resume_analyzer view."""

    def test_constants_match_spec(self):
        """Verify client-side upload limits and allowed extensions."""
        self.assertEqual(MAX_RESUME_BYTES, 5 * 1024 * 1024)
        self.assertEqual(ALLOWED_UPLOAD_TYPES, ["pdf", "docx", "txt", "md"])

    def test_format_skills_as_csv(self):
        """Verify CSV serializer produces valid header and escaped skill rows."""
        skills = [
            {"skill": "Python", "category": "Programming Languages", "market_job_count": 142},
            {"skill": "FastAPI", "category": "Web & API Frameworks", "market_job_count": 0},
        ]
        csv_text = format_skills_as_csv(skills)
        rows = list(csv.reader(io.StringIO(csv_text)))
        self.assertEqual(rows[0], ["skill", "category", "market_job_count"])
        self.assertEqual(rows[1], ["Python", "Programming Languages", "142"])
        self.assertEqual(rows[2], ["FastAPI", "Web & API Frameworks", "0"])

    def test_format_skills_as_csv_empty(self):
        """Verify empty skills list still emits a valid CSV header."""
        csv_text = format_skills_as_csv([])
        rows = list(csv.reader(io.StringIO(csv_text)))
        self.assertEqual(rows, [["skill", "category", "market_job_count"]])

    def test_format_skills_as_json(self):
        """Verify JSON serializer round-trips full extraction result cleanly."""
        payload = {
            "source": "text",
            "total_skills_detected": 2,
            "skills": [
                {"skill": "Python", "category": "Programming Languages", "market_job_count": 42}
            ],
        }
        serialized = format_skills_as_json(payload)
        self.assertEqual(json.loads(serialized), payload)

    def test_build_category_badges_html_escapes_and_shows_counts(self):
        """Verify category headers and skill pill badges escape HTML and format demand counts."""
        markup = build_category_badges_html(
            category="Web & <Frameworks>",
            skill_names=["Python", "Django<script>"],
            demand_by_skill={"Python": 142, "Django<script>": 0},
        )
        self.assertIn("Web &amp; &lt;Frameworks&gt;", markup)
        self.assertIn("Python · 142", markup)
        self.assertIn("Django&lt;script&gt;", markup)
        self.assertNotIn("<script>", markup)

    def test_create_resume_skill_demand_chart_with_active_skills(self):
        """Verify demand chart includes up to 15 active skills sorted by demand descending."""
        skills = [
            {"skill": f"Skill{i}", "category": "Cat", "market_job_count": i * 10}
            for i in range(1, 20)
        ] + [{"skill": "ZeroDemand", "category": "Cat", "market_job_count": 0}]

        fig = create_resume_skill_demand_chart(skills)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(len(fig.data), 1)
        bar = fig.data[0]
        # Top 15 active skills reversed for horizontal bar plot: Skill5 (50) .. Skill19 (190)
        self.assertEqual(len(bar.x), 15)
        self.assertEqual(list(bar.x)[-1], 190)
        self.assertEqual(list(bar.y)[-1], "Skill19")
        self.assertNotIn("ZeroDemand", list(bar.y))

    def test_create_resume_skill_demand_chart_handles_empty_or_zero_demand(self):
        """Verify empty or zero-demand skills return an empty informational Plotly Figure."""
        fig_empty = create_resume_skill_demand_chart([])
        self.assertIsInstance(fig_empty, go.Figure)
        self.assertEqual(len(fig_empty.data), 0)

        fig_zero = create_resume_skill_demand_chart(
            [{"skill": "Rust", "category": "Programming Languages", "market_job_count": 0}]
        )
        self.assertIsInstance(fig_zero, go.Figure)
        self.assertEqual(len(fig_zero.data), 0)

    def test_match_card_shows_counts_and_shortens_long_lists(self):
        """Verify the card states the match in words and limits badges."""
        markup = build_match_card_html({
            "title": "Data Engineer", "company_name": "Acme", "location": None, "remote": True,
            "url": "https://example.com/a?b=1&c=2", "created_at": "2026-12-29T10:00:00Z",
            "matched_skills": ["Python", "SQL"],
            "missing_skills": [f"Skill{n}" for n in range(8)],
        })
        self.assertIn("You have 2 of 10 skills", markup)
        self.assertIn("width: 20%", markup)
        self.assertIn("Acme · Location not given · Remote · 2026-12-29", markup)
        self.assertIn("+2 more", markup)
        self.assertNotIn("Skill6", markup)
        self.assertIn('href="https://example.com/a?b=1&amp;c=2"', markup)

    def test_match_card_escapes_text_and_rejects_unsafe_links(self):
        """Verify job text cannot inject HTML and only http(s) links are rendered."""
        attack = '"><script>alert(1)</script>'
        markup = build_match_card_html({
            "title": attack, "company_name": attack, "location": attack,
            "url": "javascript:alert(1)", "matched_skills": [attack], "missing_skills": [attack],
        })
        self.assertNotIn("<script>", markup)
        self.assertNotIn("<a ", markup)
        self.assertIn("rel=\"noopener", build_match_card_html({"url": "https://x.com/" + attack}))
        self.assertNotIn("<script>", build_match_card_html({"url": "https://x.com/" + attack}))

    def test_match_card_without_missing_skills(self):
        """Verify a full single-skill match reads correctly and has no Missing row."""
        markup = build_match_card_html({"title": "Dev", "matched_skills": ["Go"], "missing_skills": []})
        self.assertIn("You have 1 of 1 skill<", markup)
        self.assertNotIn("Missing", markup)


if __name__ == "__main__":
    unittest.main()
