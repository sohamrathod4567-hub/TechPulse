"""Tests for opening Job Explorer by clicking a chart bar."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
for path in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from frontend.components import charts
from frontend.components.ui import get_clicked_bar
from frontend.views import location_intelligence, market_overview, skills_intelligence


def _event(customdata):
    return {"selection": {"points": [{"customdata": customdata}]}}


class TestChartLinks(unittest.TestCase):
    def test_get_clicked_bar(self):
        for event, expected in (
            (_event("Berlin"), "Berlin"),
            (_event(["Python", "Languages"]), "Python"),
            (_event([]), None),
            (_event(None), None),
            ({"selection": {"points": []}}, None),  # the bar was deselected
            (None, None),
        ):
            with self.subTest(event=event):
                with patch("frontend.components.ui.st.session_state", {"chart": event}):
                    self.assertEqual(get_clicked_bar("chart"), expected)

    def test_each_chart_opens_the_matching_filter(self):
        for view, callback, args, key, expected in (
            (market_overview, "_open_clicked_company", (), "COMPANIES_CHART_KEY", {"company": "X"}),
            (market_overview, "_open_clicked_title", (), "TITLES_CHART_KEY", {"title": "X"}),
            (location_intelligence, "_open_clicked_location", (), "LOCATIONS_CHART_KEY",
             {"location": "X"}),
            (location_intelligence, "_open_clicked_location_skill", ("Berlin",),
             "LOCATION_SKILLS_CHART_KEY", {"location": "Berlin", "skill": "X"}),
            (skills_intelligence, "_open_clicked_skill", (), "TOP_SKILLS_CHART_KEY", {"skill": "X"}),
        ):
            with self.subTest(callback=callback), patch.object(view, "open_jobs") as open_jobs:
                state = {getattr(view, key): _event("X")}
                with patch("frontend.components.ui.st.session_state", state):
                    getattr(view, callback)(*args)
                open_jobs.assert_called_once_with(**expected)

                open_jobs.reset_mock()
                with patch("frontend.components.ui.st.session_state", {}):
                    getattr(view, callback)(*args)
                open_jobs.assert_not_called()

    def test_linked_charts_accept_clicks_and_keep_the_full_name(self):
        name = "A very long name that the axis label has to shorten to fit"
        for create, field in (
            (charts.create_top_companies_chart, "company_name"),
            (charts.create_top_titles_chart, "title"),
            (charts.create_top_locations_chart, "location"),
            (charts.create_skills_by_location_chart, "skill"),
            (charts.create_top_skills_chart, "skill"),
        ):
            with self.subTest(chart=create.__name__):
                figure = create([{field: name, "job_count": 3}])
                self.assertEqual(figure.layout.clickmode, "event+select")
                with patch(
                    "frontend.components.ui.st.session_state",
                    {"chart": _event(figure.data[0].customdata[0])},
                ):
                    self.assertEqual(get_clicked_bar("chart"), name)


if __name__ == "__main__":
    unittest.main()
