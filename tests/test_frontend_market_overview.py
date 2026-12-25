"""
Unit tests for Market Overview View logic (frontend/views/market_overview.py).

Tests:
- Data fetching wrappers and client method invocations
- Cache invalidation functionality
- KPI metric calculation, formatting, and edge cases (zero jobs, missing data)
- Market summary formatting and proportion calculations
- Component-level error handling isolation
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

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseClient,
)
from frontend.views.market_overview import (
    clear_market_overview_cache,
    fetch_overview_data,
    fetch_remote_data,
    fetch_top_companies_data,
    fetch_top_titles_data,
    render_kpi_cards,
    render_market_summary,
)


class TestFrontendMarketOverview(unittest.TestCase):
    """Test suite for Market Overview view logic and data handling."""

    def setUp(self):
        clear_market_overview_cache()
        self.mock_client = MagicMock(spec=TechPulseClient)

    def tearDown(self):
        clear_market_overview_cache()

    def test_fetch_overview_data_invokes_client(self):
        """Verify fetch_overview_data calls get_analytics_overview on client."""
        self.mock_client.get_analytics_overview.return_value = {"total_jobs": 300}
        result = fetch_overview_data(self.mock_client)
        self.assertEqual(result, {"total_jobs": 300})
        self.mock_client.get_analytics_overview.assert_called_once()

    def test_fetch_remote_data_invokes_client(self):
        """Verify fetch_remote_data calls get_remote_distribution on client."""
        self.mock_client.get_remote_distribution.return_value = {"remote_jobs": 12}
        result = fetch_remote_data(self.mock_client)
        self.assertEqual(result, {"remote_jobs": 12})
        self.mock_client.get_remote_distribution.assert_called_once()

    def test_fetch_top_titles_data_invokes_client_with_limit(self):
        """Verify fetch_top_titles_data calls get_top_titles with specified limit."""
        self.mock_client.get_top_titles.return_value = {"titles": []}
        result = fetch_top_titles_data(self.mock_client, limit=10)
        self.assertEqual(result, {"titles": []})
        self.mock_client.get_top_titles.assert_called_once_with(limit=10)

    def test_fetch_top_companies_data_invokes_client_with_limit(self):
        """Verify fetch_top_companies_data calls get_top_companies with specified limit."""
        self.mock_client.get_top_companies.return_value = {"companies": []}
        result = fetch_top_companies_data(self.mock_client, limit=10)
        self.assertEqual(result, {"companies": []})
        self.mock_client.get_top_companies.assert_called_once_with(limit=10)

    def test_clear_market_overview_cache_clears_all(self):
        """Verify clear_market_overview_cache runs cleanly without error."""
        try:
            clear_market_overview_cache()
        except Exception as exc:
            self.fail(f"clear_market_overview_cache raised an unexpected exception: {exc}")

    @patch("streamlit.error")
    @patch("frontend.views.market_overview.render_kpi_card")
    @patch("streamlit.columns")
    def test_render_kpi_cards_success(self, mock_columns, mock_kpi_card, mock_error):
        """Verify render_kpi_cards renders 4 KPI cards with expected values and formatting."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col, mock_col, mock_col]

        overview = {
            "total_jobs": 300,
            "remote_jobs": 15,
            "unique_companies": 180,
            "unique_locations": 95,
        }
        remote = {
            "remote_jobs": 15,
            "remote_percentage": 5.0,
        }

        render_kpi_cards(overview, remote)
        mock_error.assert_not_called()
        self.assertEqual(mock_kpi_card.call_count, 4)

        first_call = mock_kpi_card.call_args_list[0]
        self.assertEqual(first_call.kwargs["label"], "Total Jobs")
        self.assertEqual(first_call.kwargs["value"], "300")

        second_call = mock_kpi_card.call_args_list[1]
        self.assertEqual(second_call.kwargs["label"], "Remote Jobs")
        self.assertEqual(second_call.kwargs["value"], "15")
        self.assertEqual(second_call.kwargs["delta"], "5.0% of total")

    @patch("streamlit.error")
    @patch("frontend.views.market_overview.render_kpi_card")
    def test_render_kpi_cards_error_isolation(self, mock_kpi_card, mock_error):
        """Verify render_kpi_cards displays error and does not render misleading 0 metrics when error occurs."""
        render_kpi_cards(None, None, overview_err="Backend connection timeout")
        mock_error.assert_called_once()
        self.assertIn("Backend connection timeout", mock_error.call_args[0][0])
        mock_kpi_card.assert_not_called()

    @patch("streamlit.error")
    @patch("frontend.views.market_overview.render_kpi_card")
    @patch("streamlit.columns")
    def test_render_kpi_cards_zero_jobs_handles_percentage(self, mock_columns, mock_kpi_card, mock_error):
        """Verify zero total jobs is handled safely without division by zero."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col, mock_col, mock_col]

        overview = {
            "total_jobs": 0,
            "remote_jobs": 0,
            "unique_companies": 0,
            "unique_locations": 0,
        }
        remote = {"total_jobs": 0, "remote_jobs": 0, "remote_percentage": 0.0}

        render_kpi_cards(overview, remote)
        mock_error.assert_not_called()
        self.assertEqual(mock_kpi_card.call_count, 4)

    @patch("frontend.views.market_overview.render_info_card")
    @patch("frontend.views.market_overview.render_kpi_card")
    @patch("frontend.views.market_overview.render_section_header")
    @patch("streamlit.markdown")
    @patch("streamlit.columns")
    def test_render_market_summary_success(
        self,
        mock_columns,
        mock_markdown,
        mock_section_header,
        mock_kpi_card,
        mock_info_card,
    ):
        """Verify market summary renders 4 insight KPI cards and dataset snapshot info card."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]

        overview = {
            "total_jobs": 300,
            "remote_jobs": 12,
            "unique_companies": 179,
            "unique_locations": 108,
            "jobs_with_location": 290,
        }
        remote = {
            "remote_percentage": 4.0,
            "non_remote_percentage": 96.0,
        }
        companies = {
            "companies": [{"company_name": "Setsales", "job_count": 16}]
        }

        render_market_summary(overview, remote, companies_data=companies)
        mock_section_header.assert_called_once()
        self.assertEqual(mock_kpi_card.call_count, 4)
        mock_info_card.assert_called_once()
        body_text = mock_info_card.call_args.kwargs["body"]
        self.assertIn("300", body_text)
        self.assertIn("179", body_text)
        self.assertIn("108", body_text)
        self.assertIn("4.0%", body_text)
        self.assertIn("96.0%", body_text)

    @patch("frontend.views.market_overview.render_info_card")
    @patch("frontend.views.market_overview.render_section_header")
    def test_render_market_summary_none_overview(
        self, mock_section_header, mock_info_card
    ):
        """Verify market summary displays warning card when overview data is missing."""
        render_market_summary(None, None)
        mock_info_card.assert_called_once()
        self.assertEqual(mock_info_card.call_args.kwargs["tone"], "warning")
        self.assertIn("unavailable", mock_info_card.call_args.kwargs["title"].lower())

    def test_clear_market_overview_cache_clears_shared_location_overview_cache(self):
        """Verify clear_market_overview_cache also invalidates location_intelligence overview cache."""
        from frontend.views.location_intelligence import fetch_location_overview_data

        self.mock_client.get_analytics_overview.return_value = {"total_jobs": 100, "jobs_with_location": 90}
        fetch_location_overview_data(self.mock_client)
        self.assertEqual(self.mock_client.get_analytics_overview.call_count, 1)

        clear_market_overview_cache()
        fetch_location_overview_data(self.mock_client)
        self.assertEqual(self.mock_client.get_analytics_overview.call_count, 2)


if __name__ == "__main__":
    unittest.main()
