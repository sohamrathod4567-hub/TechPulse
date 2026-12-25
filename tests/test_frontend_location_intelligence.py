"""
Unit tests for Location Intelligence View and Charts
(frontend/views/location_intelligence.py & frontend/components/charts.py).

Covers:
1. Location API response handling
2. Location KPI calculations
3. Location selector data preparation
4. Skills-by-location API requests
5. Location-specific skill data preparation
6. Comparison calculations
7. Shared and exclusive skill identification
8. Chart generation
9. Empty datasets
10. API failures (partial & total, no misleading zero values)
11. Refresh and cache invalidation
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

import plotly.graph_objects as go

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseClient,
)
from frontend.components.charts import (
    CHART_BG_COLOR,
    create_location_comparison_chart,
    create_skills_by_location_chart,
    create_top_locations_chart,
)
from frontend.views.location_intelligence import (
    clear_location_intelligence_cache,
    compare_location_skills,
    compute_location_kpis,
    extract_location_options,
    fetch_location_overview_data,
    fetch_locations_data,
    fetch_skills_by_location_data,
    prepare_location_skills_table,
    render_location_comparison_section,
    render_location_explorer_section,
    render_location_kpis,
)


class TestFrontendLocationIntelligence(unittest.TestCase):
    """Test suite for Location Intelligence view logic, comparisons, and charts."""

    def setUp(self):
        clear_location_intelligence_cache()
        self.mock_client = MagicMock(spec=TechPulseClient)

    def tearDown(self):
        clear_location_intelligence_cache()

    # 1. Location API response handling
    def test_fetch_locations_data_invokes_client(self):
        """Verify fetch_locations_data calls get_locations with limit."""
        self.mock_client.get_locations.return_value = {
            "total_locations": 108,
            "locations": [{"location": "Paris", "job_count": 25}],
        }
        result = fetch_locations_data(self.mock_client, limit=50)
        self.assertEqual(result["total_locations"], 108)
        self.mock_client.get_locations.assert_called_once_with(limit=50)

    def test_fetch_location_overview_data_invokes_client(self):
        """Verify fetch_location_overview_data calls get_analytics_overview."""
        self.mock_client.get_analytics_overview.return_value = {"jobs_with_location": 290}
        result = fetch_location_overview_data(self.mock_client)
        self.assertEqual(result["jobs_with_location"], 290)
        self.mock_client.get_analytics_overview.assert_called_once()

    # 2. Location KPI calculations
    def test_compute_location_kpis_valid(self):
        """Verify KPI calculation extracts total_locations, jobs_with_location, and top location."""
        locations_data = {
            "total_locations": 108,
            "locations": [
                {"location": "Berlin", "job_count": 18},
                {"location": "Paris", "job_count": 32},
            ],
        }
        overview_data = {"jobs_with_location": 290}
        kpis = compute_location_kpis(locations_data, overview_data)

        self.assertEqual(kpis["total_locations"], 108)
        self.assertEqual(kpis["jobs_with_location"], 290)
        self.assertEqual(kpis["top_location"], "Paris")
        self.assertEqual(kpis["top_location_jobs"], 32)

    def test_compute_location_kpis_empty_and_missing(self):
        """Verify KPI calculation handles empty location list and None inputs safely."""
        kpis_empty = compute_location_kpis({"total_locations": 0, "locations": []}, None)
        self.assertEqual(kpis_empty["total_locations"], 0)
        self.assertIsNone(kpis_empty["jobs_with_location"])
        self.assertEqual(kpis_empty["top_location"], "None")
        self.assertEqual(kpis_empty["top_location_jobs"], 0)

        kpis_none = compute_location_kpis(None, None)
        self.assertIsNone(kpis_none["total_locations"])
        self.assertIsNone(kpis_none["top_location"])

    # 3. Location selector data preparation
    def test_extract_location_options(self):
        """Verify location options are extracted cleanly and deduplicated."""
        locations_data = {
            "locations": [
                {"location": "Paris", "job_count": 30},
                {"location": "Berlin", "job_count": 20},
                {"location": "Paris", "job_count": 30},
                {"location": "   ", "job_count": 1},
            ]
        }
        self.assertEqual(extract_location_options(locations_data), ["Paris", "Berlin"])
        self.assertEqual(extract_location_options(None), [])
        self.assertEqual(extract_location_options({}), [])

    # 4. Skills-by-location API requests
    def test_fetch_skills_by_location_data_invokes_client(self):
        """Verify fetch_skills_by_location_data calls get_skills_by_location."""
        self.mock_client.get_skills_by_location.return_value = {
            "location": "Paris",
            "total_skills": 12,
            "skills": [{"skill": "Python", "category": "Programming Languages", "job_count": 10}],
        }
        result = fetch_skills_by_location_data(self.mock_client, location="Paris", limit=50)
        self.assertEqual(result["location"], "Paris")
        self.mock_client.get_skills_by_location.assert_called_once_with(
            location="Paris",
            limit=50,
        )

    # 5. Location-specific skill data preparation
    def test_prepare_location_skills_table(self):
        """Verify location skills table rows are sorted descending by job_count."""
        skills = [
            {"skill": "Docker", "category": "DevOps", "job_count": 4},
            {"skill": "Python", "category": "Programming Languages", "job_count": 11},
            {"skill": "AWS", "category": "Cloud", "job_count": 7},
        ]
        rows = prepare_location_skills_table(skills)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0], {"Skill": "Python", "Category": "Programming Languages", "Jobs Requiring Skill": 11})
        self.assertEqual(rows[1]["Skill"], "AWS")
        self.assertEqual(rows[2]["Skill"], "Docker")
        self.assertEqual(prepare_location_skills_table([]), [])
        self.assertEqual(prepare_location_skills_table(None), [])

    # 6 & 7. Comparison calculations, shared and exclusive skill identification
    def test_compare_location_skills_shared_and_exclusive(self):
        """Verify shared, exclusive-A, and exclusive-B skills are accurately partitioned."""
        skills_a = [
            {"skill": "Python", "category": "Programming Languages", "job_count": 10},
            {"skill": "SQL", "category": "Databases", "job_count": 8},
            {"skill": "Kubernetes", "category": "DevOps", "job_count": 5},
        ]
        skills_b = [
            {"skill": "Python", "category": "Programming Languages", "job_count": 7},
            {"skill": "AWS", "category": "Cloud", "job_count": 6},
            {"skill": "SQL", "category": "Databases", "job_count": 5},
        ]

        comp = compare_location_skills(skills_a, skills_b)
        self.assertEqual([s["skill"] for s in comp["shared"]], ["Python", "SQL"])
        self.assertEqual(comp["shared"][0]["count_a"], 10)
        self.assertEqual(comp["shared"][0]["count_b"], 7)

        self.assertEqual([s["skill"] for s in comp["only_a"]], ["Kubernetes"])
        self.assertEqual([s["skill"] for s in comp["only_b"]], ["AWS"])

    def test_compare_location_skills_empty_inputs(self):
        """Verify comparison handles empty or None inputs without error."""
        comp = compare_location_skills([], None)
        self.assertEqual(comp["shared"], [])
        self.assertEqual(comp["only_a"], [])
        self.assertEqual(comp["only_b"], [])

    # 8 & 9. Chart generation and empty datasets
    def test_create_top_locations_chart_valid_and_empty(self):
        """Verify top locations chart sorts descending from top and handles empty list."""
        locs = [
            {"location": "Berlin", "job_count": 15},
            {"location": "Paris", "job_count": 25},
        ]
        fig = create_top_locations_chart(locs, max_items=10)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(len(fig.data), 1)
        self.assertEqual(fig.data[0].type, "bar")
        self.assertEqual(fig.data[0].orientation, "h")
        self.assertEqual(list(fig.data[0].x), [15, 25])
        self.assertEqual(list(fig.data[0].customdata), ["Berlin", "Paris"])
        self.assertEqual(fig.layout.paper_bgcolor, CHART_BG_COLOR)

        fig_empty = create_top_locations_chart([])
        self.assertEqual(len(fig_empty.data), 0)
        self.assertIn("No location data available", fig_empty.layout.annotations[0].text)

    def test_create_skills_by_location_chart_valid_and_empty(self):
        """Verify skills-by-location chart limits to 10 and handles empty skill list."""
        skills = [
            {"skill": f"Skill {i}", "category": "Cat", "job_count": 20 - i}
            for i in range(15)
        ]
        fig = create_skills_by_location_chart(skills, location_name="Paris", max_items=10)
        self.assertEqual(len(fig.data[0].x), 10)
        self.assertEqual(fig.data[0].x[-1], 20)
        self.assertEqual(fig.data[0].y[-1], "Skill 0")

        fig_empty = create_skills_by_location_chart([], location_name="Zurich")
        self.assertEqual(len(fig_empty.data), 0)
        self.assertIn("Zurich", fig_empty.layout.annotations[0].text)

    def test_create_location_comparison_chart_valid_and_empty(self):
        """Verify grouped comparison chart builds two traces and handles no shared skills."""
        shared = [
            {"skill": "Python", "category": "Programming Languages", "count_a": 10, "count_b": 7},
            {"skill": "SQL", "category": "Databases", "count_a": 8, "count_b": 5},
        ]
        fig = create_location_comparison_chart(shared, "Paris", "Berlin")
        self.assertEqual(fig.layout.barmode, "group")
        self.assertEqual(len(fig.data), 2)
        self.assertEqual(fig.data[0].name, "Paris")
        self.assertEqual(fig.data[1].name, "Berlin")
        self.assertEqual(fig.data[0].x[-1], 10)
        self.assertEqual(fig.data[1].x[-1], 7)

        fig_empty = create_location_comparison_chart([], "Paris", "Berlin")
        self.assertEqual(len(fig_empty.data), 0)
        self.assertIn("Paris", fig_empty.layout.annotations[0].text)

    # 10. API failures and edge cases
    @patch("streamlit.error")
    @patch("frontend.views.location_intelligence.render_kpi_card")
    @patch("streamlit.columns")
    def test_render_location_kpis_partial_failure_no_fake_zeros(
        self, mock_columns, mock_kpi_card, mock_error
    ):
        """Verify partial API failure displays error without misleading zero values."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col, mock_col, mock_col]

        locations_data = {
            "total_locations": 108,
            "locations": [{"location": "Paris", "job_count": 25}],
        }
        render_location_kpis(
            locations_data,
            None,
            locations_err=None,
            overview_err="Overview timeout",
        )
        mock_error.assert_called_once()
        self.assertIn("Overview timeout", mock_error.call_args[0][0])
        # Only 3 location-derived KPIs should render; known-location count must not show 0
        self.assertEqual(mock_kpi_card.call_count, 3)

    @patch("streamlit.info")
    @patch("streamlit.selectbox")
    @patch("streamlit.markdown")
    def test_render_location_explorer_prompts_before_selection(
        self, mock_markdown, mock_selectbox, mock_info
    ):
        """Verify helpful message is shown before a location is selected."""
        mock_selectbox.return_value = None
        render_location_explorer_section(self.mock_client, ["Paris", "Berlin"])
        mock_info.assert_called_once()
        self.assertIn("Select a location", mock_info.call_args[0][0])

    @patch("streamlit.error")
    @patch("streamlit.selectbox")
    @patch("streamlit.markdown")
    def test_render_location_explorer_handles_api_error(
        self, mock_markdown, mock_selectbox, mock_error
    ):
        """Verify API error when fetching skills for a location is handled gracefully."""
        mock_selectbox.return_value = "Paris"
        self.mock_client.get_skills_by_location.side_effect = APIConnectionError("Backend offline")
        render_location_explorer_section(self.mock_client, ["Paris", "Berlin"])
        mock_error.assert_called_once()
        self.assertIn("Backend offline", mock_error.call_args[0][0])

    @patch("streamlit.warning")
    @patch("streamlit.selectbox")
    @patch("streamlit.columns")
    @patch("streamlit.markdown")
    def test_render_location_comparison_identical_locations_warning(
        self, mock_markdown, mock_columns, mock_selectbox, mock_warning
    ):
        """Verify selecting identical locations shows warning and skips comparison API calls."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        mock_selectbox.side_effect = ["Paris", "Paris"]

        render_location_comparison_section(self.mock_client, ["Paris", "Berlin"])
        mock_warning.assert_called_once()
        self.assertIn("two different locations", mock_warning.call_args[0][0])
        self.mock_client.get_skills_by_location.assert_not_called()

    @patch("streamlit.error")
    @patch("streamlit.selectbox")
    @patch("streamlit.columns")
    @patch("streamlit.markdown")
    def test_render_location_comparison_handles_api_failure(
        self, mock_markdown, mock_columns, mock_selectbox, mock_error
    ):
        """Verify comparison handles APIResponseError gracefully."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        mock_selectbox.side_effect = ["Paris", "Berlin"]
        self.mock_client.get_skills_by_location.side_effect = APIResponseError("Server Error", 500)

        render_location_comparison_section(self.mock_client, ["Paris", "Berlin"])
        self.assertEqual(mock_error.call_count, 2)

    # 11. Refresh and cache invalidation
    def test_clear_location_intelligence_cache(self):
        """Verify clear_location_intelligence_cache executes cleanly and clears shared overview cache."""
        from frontend.views.market_overview import fetch_overview_data

        self.mock_client.get_analytics_overview.return_value = {"total_jobs": 300}
        fetch_overview_data(self.mock_client)
        self.assertEqual(self.mock_client.get_analytics_overview.call_count, 1)

        clear_location_intelligence_cache()
        fetch_overview_data(self.mock_client)
        self.assertEqual(self.mock_client.get_analytics_overview.call_count, 2)

    @patch("frontend.views.location_intelligence.render_data_table")
    @patch("frontend.views.location_intelligence.render_chart_card")
    @patch("frontend.views.location_intelligence.render_kpi_card")
    @patch("streamlit.columns")
    @patch("streamlit.selectbox", return_value="Paris")
    @patch("streamlit.markdown")
    def test_location_explorer_requests_limit_100(
        self,
        mock_markdown,
        mock_selectbox,
        mock_columns,
        mock_kpi,
        mock_chart,
        mock_table,
    ):
        """Verify location explorer requests limit=100 skills per city."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        self.mock_client.get_skills_by_location.return_value = {
            "location": "Paris",
            "total_skills": 1,
            "skills": [{"skill": "Python", "category": "Languages", "job_count": 10}],
        }

        render_location_explorer_section(self.mock_client, ["Paris", "Berlin"])
        self.mock_client.get_skills_by_location.assert_called_once_with(location="Paris", limit=100)


if __name__ == "__main__":
    unittest.main()
