"""
Unit tests for Job Explorer View and API Client job filtering
(frontend/views/job_explorer.py & frontend/api/client.py).

Covers:
1. Job listing API requests
2. Search parameters (title)
3. Company filtering
4. Location filtering
5. Remote filtering and status distinction
6. Pagination calculations
7. Filter reset behavior
8. Job details retrieval
9. Missing fields handling
10. Missing / invalid application URLs
11. Empty search results
12. API failure handling
13. Refresh functionality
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
from frontend.views.job_explorer import (
    NO_FILTERS,
    _go_to_page,
    _render_skill_filter,
    _reset_job_filters,
    _select_job,
    apply_filter_change_reset,
    classify_description_blocks,
    clear_job_explorer_cache,
    compute_pagination_state,
    fetch_job_detail_data,
    fetch_jobs_data,
    format_description_paragraphs,
    format_job_types,
    format_posting_date,
    format_remote_status,
    is_valid_http_url,
    map_remote_filter,
    normalize_filter_text,
    open_jobs,
    render_job_details_panel,
    render_job_explorer,
    render_job_preview_pane,
    split_job_type_chips,
)


class TestFrontendJobExplorer(unittest.TestCase):
    """Test suite for Job Explorer view logic, pagination, filtering, and error handling."""

    def setUp(self):
        clear_job_explorer_cache()
        self.mock_client = MagicMock(spec=TechPulseClient)

    def tearDown(self):
        clear_job_explorer_cache()

    # 1, 2, 3, 4, 5. Job listing API requests & filter parameters
    def test_client_get_jobs_with_filters_and_offset(self):
        """Verify TechPulseClient.get_jobs sends offset, limit, title, company, location, and remote."""
        client = TechPulseClient(base_url="http://testbackend:8000")
        try:
            with patch.object(client, "get", return_value={"total": 1, "jobs": []}) as mock_get:
                client.get_jobs(
                    limit=20,
                    offset=40,
                    title="Python",
                    company="TechCorp",
                    location="Paris",
                    remote=True,
                    skills=("Python", "SQL"),
                )
                mock_get.assert_called_once_with(
                    "/jobs",
                    params={
                        "offset": 40,
                        "limit": 20,
                        "title": "Python",
                        "company": "TechCorp",
                        "location": "Paris",
                        "remote": True,
                        "skill": ["Python", "SQL"],
                    },
                )
        finally:
            client.close()

    def test_fetch_jobs_data_invokes_client(self):
        """Verify fetch_jobs_data delegates all filter and pagination params to client."""
        self.mock_client.get_jobs.return_value = {"total": 2, "jobs": [{"id": 1}, {"id": 2}]}
        result = fetch_jobs_data(
            self.mock_client,
            limit=20,
            offset=20,
            title="Engineer",
            company="Acme",
            location="Berlin",
            remote=False,
            skills=("Go",),
        )
        self.assertEqual(result["total"], 2)
        self.mock_client.get_jobs.assert_called_once_with(
            limit=20,
            offset=20,
            title="Engineer",
            company="Acme",
            location="Berlin",
            remote=False,
            skills=("Go",),
        )

    def test_filter_normalization_and_remote_mapping(self):
        """Verify text filter trimming and remote option mapping."""
        self.assertEqual(normalize_filter_text("  Python  "), "Python")
        self.assertIsNone(normalize_filter_text("   "))
        self.assertIsNone(normalize_filter_text(None))

        self.assertIsNone(map_remote_filter("All"))
        self.assertTrue(map_remote_filter("Remote"))
        self.assertFalse(map_remote_filter("Non-remote"))

    def test_format_remote_status_distinguishes_unspecified(self):
        """Verify True, False, and None map cleanly without conflating non-remote and unspecified."""
        self.assertEqual(format_remote_status(True), "Remote")
        self.assertEqual(format_remote_status(False), "Non-remote")
        self.assertEqual(format_remote_status(None), "Unspecified")

    # 6. Pagination calculations
    def test_compute_pagination_state(self):
        """Verify first, middle, last, and empty page pagination bounds and disabled flags."""
        first = compute_pagination_state(current_page=1, total_items=55, page_size=20)
        self.assertEqual(first["total_pages"], 3)
        self.assertEqual(first["offset"], 0)
        self.assertEqual((first["start_item"], first["end_item"]), (1, 20))
        self.assertTrue(first["disable_prev"])
        self.assertFalse(first["disable_next"])

        middle = compute_pagination_state(current_page=2, total_items=55, page_size=20)
        self.assertEqual(middle["offset"], 20)
        self.assertEqual((middle["start_item"], middle["end_item"]), (21, 40))
        self.assertFalse(middle["disable_prev"])
        self.assertFalse(middle["disable_next"])

        last = compute_pagination_state(current_page=3, total_items=55, page_size=20)
        self.assertEqual(last["offset"], 40)
        self.assertEqual((last["start_item"], last["end_item"]), (41, 55))
        self.assertFalse(last["disable_prev"])
        self.assertTrue(last["disable_next"])

        empty = compute_pagination_state(current_page=1, total_items=0, page_size=20)
        self.assertEqual(empty["total_pages"], 1)
        self.assertEqual((empty["start_item"], empty["end_item"]), (0, 0))
        self.assertTrue(empty["disable_prev"])
        self.assertTrue(empty["disable_next"])

    # 7. Filter reset behavior
    def test_apply_filter_change_reset(self):
        """Verify changing filters resets current page back to 1."""
        new_page, new_filters = apply_filter_change_reset(
            current_filters=("Python", None, None, None),
            last_filters=(None, None, None, None),
            current_page=4,
        )
        self.assertEqual(new_page, 1)
        self.assertEqual(new_filters, ("Python", None, None, None))

        same_page, _ = apply_filter_change_reset(
            current_filters=("Python", None, None, None),
            last_filters=("Python", None, None, None),
            current_page=3,
        )
        self.assertEqual(same_page, 3)

    # 8. Job details retrieval
    def test_fetch_job_detail_data_invokes_client(self):
        """Verify fetch_job_detail_data calls get_job_by_id."""
        self.mock_client.get_job_by_id.return_value = {"id": 42, "title": "Staff Engineer"}
        result = fetch_job_detail_data(self.mock_client, 42)
        self.assertEqual(result["title"], "Staff Engineer")
        self.mock_client.get_job_by_id.assert_called_once_with(42)

    # 9 & 10. Missing fields and missing/invalid application URLs
    def test_missing_fields_and_url_validation(self):
        """Verify missing dates, job types, descriptions, and invalid URLs are handled safely."""
        self.assertEqual(format_posting_date(None), "Not specified")
        self.assertEqual(format_posting_date("2026-11-23T17:45:21Z"), "2026-11-23")

        self.assertEqual(format_job_types([]), "Not specified")
        self.assertEqual(format_job_types(["Full-time", "Contract"]), "Full-time, Contract")

        self.assertEqual(format_description_paragraphs(None), [])
        self.assertEqual(
            format_description_paragraphs("First paragraph.\n\nSecond paragraph."),
            ["First paragraph.", "Second paragraph."],
        )

        self.assertTrue(is_valid_http_url("https://example.com/jobs/1"))
        self.assertTrue(is_valid_http_url("http://example.com/jobs/1"))
        self.assertFalse(is_valid_http_url("ftp://invalid.com"))
        self.assertFalse(is_valid_http_url(""))
        self.assertFalse(is_valid_http_url(None))

    @patch("streamlit.info")
    @patch("streamlit.link_button")
    @patch("streamlit.markdown")
    @patch("streamlit.button", return_value=False)
    @patch("streamlit.container")
    @patch("streamlit.columns")
    def test_render_job_details_panel_missing_url_and_description(
        self, mock_columns, mock_container, mock_button, mock_markdown, mock_link_button, mock_info
    ):
        """Verify job details panel shows info notices instead of inventing URL or description."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        mock_container.return_value.__enter__.return_value = MagicMock()
        self.mock_client.get_job_by_id.return_value = {
            "id": 7,
            "title": "Backend Engineer",
            "company_name": "Acme",
            "location": None,
            "remote": None,
            "job_types": [],
            "tags": [],
            "url": "",
            "description": "",
        }

        render_job_details_panel(self.mock_client, 7)
        mock_link_button.assert_not_called()
        self.assertEqual(mock_info.call_count, 2)

    # 11. Empty search results & 12. API failure handling
    @patch("streamlit.error")
    @patch("streamlit.button", return_value=False)
    @patch("streamlit.columns")
    def test_render_job_details_panel_api_error(self, mock_columns, mock_button, mock_error):
        """Verify individual job lookup failure displays error cleanly."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        self.mock_client.get_job_by_id.side_effect = APIResponseError("Job not found", 404)

        render_job_details_panel(self.mock_client, 9999)
        mock_error.assert_called_once()
        self.assertIn("Job not found", mock_error.call_args[0][0])

    @patch("streamlit.error")
    def test_fetch_jobs_connection_error_propagates_cleanly(self, mock_error):
        """Verify APIConnectionError is raised by fetch_jobs_data for view error boundary."""
        self.mock_client.get_jobs.side_effect = APIConnectionError("Backend unreachable")
        with self.assertRaises(APIConnectionError):
            fetch_jobs_data(self.mock_client, limit=20, offset=0)

    # 13. Refresh functionality & filter reset callback
    def test_clear_job_explorer_cache(self):
        """Verify clear_job_explorer_cache runs cleanly without error."""
        try:
            clear_job_explorer_cache()
        except Exception as exc:
            self.fail(f"clear_job_explorer_cache raised an unexpected exception: {exc}")

    def test_reset_job_filters_callback(self):
        """Verify _reset_job_filters resets all widget keys and pagination in session_state."""
        fake_state = {
            "je_filter_title": "Python",
            "je_filter_company": "Acme",
            "je_filter_location": "Paris",
            "je_filter_remote": "Remote",
            "je_filter_skills": ["SQL"],
            "je_current_page": 5,
            "je_last_filters": ("Python", "Acme", "Paris", True, ("SQL",)),
            "je_selected_job_id": 42,
        }
        with patch("frontend.views.job_explorer.st.session_state", fake_state):
            _reset_job_filters()
        self.assertEqual(fake_state["je_filter_title"], "")
        self.assertEqual(fake_state["je_filter_company"], "")
        self.assertEqual(fake_state["je_filter_location"], "")
        self.assertEqual(fake_state["je_filter_remote"], "All")
        self.assertEqual(fake_state["je_filter_skills"], [])
        self.assertEqual(fake_state["je_current_page"], 1)
        self.assertEqual(fake_state["je_last_filters"], NO_FILTERS)
        self.assertIsNone(fake_state["je_selected_job_id"])

    @patch("frontend.views.job_explorer.render_pagination_controls")
    @patch("frontend.views.job_explorer.render_job_card")
    @patch("frontend.views.job_explorer.st.markdown")
    @patch("frontend.views.job_explorer.render_job_details_panel")
    @patch("frontend.views.job_explorer.render_search_filters", return_value=("Python", None, None, None, ()))
    @patch("frontend.views.job_explorer.render_header")
    def test_render_job_explorer_exits_detail_view_when_filters_change(
        self,
        mock_header,
        mock_filters,
        mock_details_panel,
        mock_markdown,
        mock_job_card,
        mock_pagination,
    ):
        """Verify changing filters while viewing job details exits detail view and fetches jobs."""
        fake_state = {
            "je_last_filters": NO_FILTERS,
            "je_current_page": 1,
            "je_selected_job_id": 99,
        }
        self.mock_client.get_jobs.return_value = {
            "total": 1,
            "jobs": [{"id": 1, "title": "Python Engineer"}],
        }

        with patch("frontend.views.job_explorer.st.session_state", fake_state):
            render_job_explorer(self.mock_client)

        self.assertIsNone(fake_state["je_selected_job_id"])
        mock_details_panel.assert_not_called()
        mock_job_card.assert_called_once()

    @patch("frontend.views.job_explorer.st.rerun")
    @patch("frontend.views.job_explorer.render_search_filters", return_value=NO_FILTERS)
    @patch("frontend.views.job_explorer.render_header")
    def test_render_job_explorer_clamps_out_of_bounds_page_and_reruns(
        self,
        mock_header,
        mock_filters,
        mock_rerun,
    ):
        """Verify out-of-bounds page clamps to last valid page and triggers rerun."""
        fake_state = {
            "je_last_filters": NO_FILTERS,
            "je_current_page": 5,
            "je_selected_job_id": None,
        }
        self.mock_client.get_jobs.return_value = {
            "total": 25,
            "jobs": [],
        }

        with patch("frontend.views.job_explorer.st.session_state", fake_state):
            render_job_explorer(self.mock_client)

        self.assertEqual(fake_state["je_current_page"], 2)
        mock_rerun.assert_called_once()

    @patch("frontend.views.job_explorer.render_pagination_controls")
    @patch("frontend.views.job_explorer.render_job_preview_pane")
    @patch("frontend.views.job_explorer.render_job_card")
    @patch("frontend.views.job_explorer.st.button")
    @patch("frontend.views.job_explorer.render_search_filters", return_value=NO_FILTERS)
    @patch("frontend.views.job_explorer.render_header")
    def test_back_button_only_for_a_job_the_user_opened(
        self, mock_header, mock_filters, mock_button, mock_card, mock_pane, mock_pagination
    ):
        """The default preview is not 'opened': no back button, and its card stays clickable."""
        self.mock_client.get_jobs.return_value = {
            "total": 2,
            "jobs": [{"id": 1, "title": "A"}, {"id": 2, "title": "B"}],
        }
        for selected, expected in ((None, [False, False]), (2, [False, True])):
            mock_button.reset_mock()
            mock_card.reset_mock()
            fake_state = {
                "je_last_filters": NO_FILTERS,
                "je_current_page": 1,
                "je_selected_job_id": selected,
            }
            with patch("frontend.views.job_explorer.st.session_state", fake_state):
                render_job_explorer(self.mock_client)
            self.assertEqual([c.kwargs["is_selected"] for c in mock_card.call_args_list], expected)
            self.assertEqual(mock_button.called, selected is not None)

    def test_open_jobs_sets_only_the_given_filters(self):
        """Each chart sets its own filters; anything left from before is dropped."""
        for given, key, value in (
            ({"title": "Data Engineer"}, "je_filter_title", "Data Engineer"),
            ({"company": "AT&T <b>"}, "je_filter_company", "AT&T <b>"),
            ({"location": "Berlin"}, "je_filter_location", "Berlin"),
            ({"skill": "SQL"}, "je_filter_skills", ["SQL"]),
        ):
            state = {
                "je_filter_title": "old",
                "je_filter_company": "old",
                "je_filter_location": "old",
                "je_filter_remote": "Remote",
                "je_filter_skills": ["old"],
                "je_current_page": 7,
            }
            with self.subTest(given=given), patch(
                "frontend.views.job_explorer.st.session_state", state
            ):
                open_jobs(**given)
                empty = {
                    "je_filter_title": "",
                    "je_filter_company": "",
                    "je_filter_location": "",
                    "je_filter_remote": "All",
                    "je_filter_skills": [],
                    "je_current_page": 1,
                }
                expected = {**empty, key: value}
                self.assertEqual({name: state[name] for name in empty}, expected)
                self.assertEqual(state["active_page"], "Job Explorer")

    def test_open_jobs_for_skill_clears_other_filters(self):
        """Opening a skill's jobs must show all of them, so old filters are dropped."""
        fake_state = {"je_filter_title": "Lead", "active_page": "Skills Intelligence"}
        with patch("frontend.views.job_explorer.st.session_state", fake_state):
            open_jobs(skill="Python")
        self.assertEqual(fake_state["je_filter_skills"], ["Python"])
        self.assertEqual(fake_state["je_filter_title"], "")
        self.assertEqual(fake_state["active_page"], "Job Explorer")

    def test_skill_filter_keeps_chosen_skills_when_options_fail(self):
        """A failed options request must not drop or crash on the skills already chosen."""
        self.mock_client.get_top_skills.side_effect = APIConnectionError("down")
        with (
            patch("frontend.views.job_explorer.st.session_state", {"je_filter_skills": ["SQL"]}),
            patch("frontend.views.job_explorer.st.multiselect", return_value=["SQL"]) as picker,
        ):
            self.assertEqual(_render_skill_filter(self.mock_client), ("SQL",))
        self.assertEqual(picker.call_args.kwargs["options"], ["SQL"])

    def test_split_job_type_chips_truncates_and_deduplicates(self):
        """Verify split_job_type_chips splits comma items, deduplicates case-insensitively, and truncates."""
        self.assertEqual(split_job_type_chips(None), ([], 0))
        self.assertEqual(split_job_type_chips([]), ([], 0))

        visible, overflow = split_job_type_chips(
            ["Full-time, Contract", "full-time", "Internship", "Remote"],
            max_chips=2,
        )
        self.assertEqual(visible, ["Full-time", "Contract"])
        self.assertEqual(overflow, 2)

    def test_classify_description_blocks_headings_bullets_prose(self):
        """Verify classify_description_blocks distinguishes headings, bullets, and prose."""
        desc = (
            "What you'll do:\n"
            "• Build scalable APIs\n"
            "- Write clean tests\n"
            "Benefits\n"
            "We offer competitive compensation and flexible hours across distributed teams."
        )
        blocks = classify_description_blocks(desc)
        self.assertEqual(
            blocks,
            [
                ("heading", "What you'll do:"),
                ("bullet", "Build scalable APIs"),
                ("bullet", "Write clean tests"),
                ("heading", "Benefits"),
                (
                    "prose",
                    "We offer competitive compensation and flexible hours across distributed teams.",
                ),
            ],
        )

    def test_select_job_and_go_to_page_callbacks(self):
        """Verify _select_job and _go_to_page update session_state cleanly."""
        fake_state = {"je_selected_job_id": None, "je_current_page": 1}
        with patch("frontend.views.job_explorer.st.session_state", fake_state):
            _select_job(42)
            self.assertEqual(fake_state["je_selected_job_id"], 42)
            _go_to_page(3)
            self.assertEqual(fake_state["je_current_page"], 3)
            self.assertIsNone(fake_state["je_selected_job_id"])
            _go_to_page(0)
            self.assertEqual(fake_state["je_current_page"], 1)

    @patch("frontend.views.job_explorer.st.link_button")
    @patch("frontend.views.job_explorer.st.markdown")
    @patch("frontend.views.job_explorer.st.container")
    def test_render_job_preview_pane_reuses_inline_job_without_extra_api_call(
        self, mock_container, mock_markdown, mock_link_button
    ):
        """Verify render_job_preview_pane skips get_job_by_id when inline description is present."""
        mock_container.return_value.__enter__.return_value = MagicMock()
        inline_job = {
            "id": 101,
            "title": "Senior Backend Engineer",
            "company_name": "Acme",
            "location": "Berlin",
            "remote": True,
            "job_types": ["Full-time"],
            "tags": ["Python", "FastAPI"],
            "url": "https://example.com/jobs/101",
            "description": "Build reliable backend services.",
            "created_at": "2026-12-01T10:00:00Z",
        }
        render_job_preview_pane(self.mock_client, inline_job, job_id=101)
        self.mock_client.get_job_by_id.assert_not_called()
        mock_link_button.assert_called_once()


if __name__ == "__main__":
    unittest.main()
