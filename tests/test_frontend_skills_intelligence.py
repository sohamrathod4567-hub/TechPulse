"""
Unit tests for Skills Intelligence View logic (frontend/views/skills_intelligence.py).

Tests:
- Data fetching wrappers and client method invocations
- Cache invalidation functionality
- KPI calculation (total_skills, total_categories, total_job_associations)
- Skills data table preparation and category filtering
- Empty, invalid, and API failure handling (no misleading zero values)
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.api.client import TechPulseClient
from frontend.views.skills_intelligence import (
    clear_skills_intelligence_cache,
    compute_total_associations,
    fetch_skill_categories_data,
    fetch_top_skills_data,
    prepare_skills_table_rows,
    render_kpi_cards,
    render_skills_intelligence,
    render_skills_table,
)


class TestFrontendSkillsIntelligence(unittest.TestCase):
    """Test suite for Skills Intelligence view logic and data handling."""

    def setUp(self):
        clear_skills_intelligence_cache()
        self.mock_client = MagicMock(spec=TechPulseClient)

    def tearDown(self):
        clear_skills_intelligence_cache()

    def test_fetch_top_skills_data_invokes_client(self):
        """Verify fetch_top_skills_data calls get_top_skills with limit."""
        self.mock_client.get_top_skills.return_value = {"total_skills": 57, "skills": []}
        result = fetch_top_skills_data(self.mock_client, limit=50)
        self.assertEqual(result, {"total_skills": 57, "skills": []})
        self.mock_client.get_top_skills.assert_called_once_with(limit=50)

    def test_fetch_skill_categories_data_invokes_client(self):
        """Verify fetch_skill_categories_data calls get_skill_categories with limit."""
        self.mock_client.get_skill_categories.return_value = {
            "total_categories": 9,
            "categories": [],
        }
        result = fetch_skill_categories_data(self.mock_client, limit=50)
        self.assertEqual(result, {"total_categories": 9, "categories": []})
        self.mock_client.get_skill_categories.assert_called_once_with(limit=50)

    def test_clear_skills_intelligence_cache_runs_cleanly(self):
        """Verify clear_skills_intelligence_cache executes without error."""
        try:
            clear_skills_intelligence_cache()
        except Exception as exc:
            self.fail(f"clear_skills_intelligence_cache raised an unexpected exception: {exc}")

    def test_compute_total_associations(self):
        """Verify total job-skill associations are summed across all categories."""
        categories_data = {
            "total_categories": 2,
            "categories": [
                {"category": "Programming Languages", "total_job_associations": 120},
                {"category": "Cloud", "total_job_associations": 85},
            ],
        }
        self.assertEqual(compute_total_associations(categories_data), 205)

    def test_compute_total_associations_handles_invalid_or_missing(self):
        """Verify None is returned when categories_data is None or malformed."""
        self.assertIsNone(compute_total_associations(None))
        self.assertIsNone(compute_total_associations({}))
        self.assertIsNone(compute_total_associations({"categories": "invalid"}))

    def test_prepare_skills_table_rows_sorting_and_filtering(self):
        """Verify table rows are sorted descending by job_count and filtered by category."""
        skills_list = [
            {"skill": "Docker", "category": "DevOps", "job_count": 15},
            {"skill": "Python", "category": "Programming Languages", "job_count": 44},
            {"skill": "SQL", "category": "Databases", "job_count": 30},
        ]

        all_rows = prepare_skills_table_rows(skills_list, selected_category="All Categories")
        self.assertEqual(len(all_rows), 3)
        self.assertEqual(all_rows[0]["Skill"], "Python")
        self.assertEqual(all_rows[0]["Jobs Requiring Skill"], 44)
        self.assertEqual(all_rows[2]["Skill"], "Docker")

        devops_rows = prepare_skills_table_rows(skills_list, selected_category="DevOps")
        self.assertEqual(len(devops_rows), 1)
        self.assertEqual(devops_rows[0]["Skill"], "Docker")

    def test_prepare_skills_table_rows_empty(self):
        """Verify empty or None input returns an empty list."""
        self.assertEqual(prepare_skills_table_rows([]), [])
        self.assertEqual(prepare_skills_table_rows(None), [])

    @patch("streamlit.error")
    @patch("frontend.views.skills_intelligence.render_kpi_card")
    @patch("streamlit.columns")
    def test_render_kpi_cards_success(self, mock_columns, mock_kpi_card, mock_error):
        """Verify KPI cards render Total Active Skills (57, not 66), Categories, and Associations."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col, mock_col]

        skills_data = {"total_skills": 57, "skills": []}
        categories_data = {
            "total_categories": 9,
            "categories": [
                {"category": "Programming Languages", "total_job_associations": 200},
                {"category": "Cloud", "total_job_associations": 281},
            ],
        }

        render_kpi_cards(skills_data, categories_data)
        mock_error.assert_not_called()
        self.assertEqual(mock_kpi_card.call_count, 3)

        self.assertEqual(mock_kpi_card.call_args_list[0].kwargs["label"], "Total Active Skills")
        self.assertEqual(mock_kpi_card.call_args_list[0].kwargs["value"], "57")

        self.assertEqual(mock_kpi_card.call_args_list[1].kwargs["label"], "Total Skill Categories")
        self.assertEqual(mock_kpi_card.call_args_list[1].kwargs["value"], "9")

        self.assertEqual(
            mock_kpi_card.call_args_list[2].kwargs["label"],
            "Total Job-Skill Associations",
        )
        self.assertEqual(mock_kpi_card.call_args_list[2].kwargs["value"], "481")

    @patch("streamlit.error")
    @patch("frontend.views.skills_intelligence.render_kpi_card")
    @patch("streamlit.columns")
    def test_render_kpi_cards_partial_api_failure_no_fake_zeros(
        self, mock_columns, mock_kpi_card, mock_error
    ):
        """Verify failed endpoint displays error and never renders fake zero values."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col, mock_col]

        categories_data = {
            "total_categories": 9,
            "categories": [{"category": "Cloud", "total_job_associations": 50}],
        }

        render_kpi_cards(None, categories_data, skills_err="Timeout error", categories_err=None)
        mock_error.assert_called_once()
        self.assertIn("Timeout error", mock_error.call_args[0][0])
        # Only the 2 category-based KPIs should render; active skills must not render 0
        self.assertEqual(mock_kpi_card.call_count, 2)

    @patch("streamlit.error")
    @patch("frontend.views.skills_intelligence.render_kpi_card")
    def test_render_kpi_cards_total_failure(self, mock_kpi_card, mock_error):
        """Verify both endpoints failing renders consolidated error without metrics."""
        render_kpi_cards(
            None,
            None,
            skills_err="Connection refused",
            categories_err="Connection refused",
        )
        mock_error.assert_called_once()
        mock_kpi_card.assert_not_called()

    @patch("streamlit.error")
    @patch("streamlit.dataframe")
    def test_render_skills_table_error_state(self, mock_dataframe, mock_error):
        """Verify table displays error instead of empty table when API fails."""
        render_skills_table(None, skills_err="API 500 error")
        mock_error.assert_called_once()
        self.assertIn("API 500 error", mock_error.call_args[0][0])
        mock_dataframe.assert_not_called()

    @patch("frontend.views.skills_intelligence.render_skills_table")
    @patch("frontend.views.skills_intelligence.render_chart_card")
    @patch("frontend.views.skills_intelligence.render_kpi_cards")
    @patch("frontend.views.skills_intelligence.render_header")
    @patch("streamlit.columns")
    def test_render_skills_intelligence_requests_limit_100(
        self,
        mock_columns,
        mock_header,
        mock_kpis,
        mock_chart_card,
        mock_table,
    ):
        """Verify render_skills_intelligence requests up to 100 skills so table is not capped at 50."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        self.mock_client.get_top_skills.return_value = {"total_skills": 57, "skills": []}
        self.mock_client.get_skill_categories.return_value = {"total_categories": 9, "categories": []}

        render_skills_intelligence(self.mock_client)
        self.mock_client.get_top_skills.assert_called_once_with(limit=100)


if __name__ == "__main__":
    unittest.main()
