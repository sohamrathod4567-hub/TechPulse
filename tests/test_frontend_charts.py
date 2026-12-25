"""
Unit tests for TechPulse Frontend Plotly Chart Generators (frontend/components/charts.py).

Tests:
- Empty and fallback chart generation
- Top job titles horizontal bar chart (ordering, max_items, truncation, styling)
- Top hiring companies horizontal bar chart (ordering, long company name handling)
- Remote work distribution donut chart (pie trace, hole size, zero handling, unspecified filtering)
- Dark SaaS theme styling attributes
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import plotly.graph_objects as go

from frontend.components.charts import (
    CHART_BG_COLOR,
    MUTED_TEXT_COLOR,
    PRIMARY_BLUE,
    TEXT_COLOR,
    create_category_coverage_chart,
    create_empty_chart,
    create_location_comparison_chart,
    create_remote_distribution_chart,
    create_skills_by_category_chart,
    create_skills_by_location_chart,
    create_top_companies_chart,
    create_top_locations_chart,
    create_top_skills_chart,
    create_top_titles_chart,
)


class TestFrontendCharts(unittest.TestCase):
    """Test suite for Plotly chart generation utilities."""

    def test_create_empty_chart(self):
        """Verify empty chart generates a valid figure with message annotation and light theme."""
        fig = create_empty_chart("Custom empty state message", height=300)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(fig.layout.paper_bgcolor, CHART_BG_COLOR)
        self.assertEqual(fig.layout.plot_bgcolor, CHART_BG_COLOR)
        self.assertEqual(fig.layout.height, 300)
        self.assertEqual(len(fig.layout.annotations), 1)
        self.assertIn("Custom empty state message", fig.layout.annotations[0].text)

    def test_create_top_titles_chart_valid_data(self):
        """Verify top titles chart generates horizontal bar trace with descending order placed on top."""
        sample_titles = [
            {"title": "Senior Backend Engineer", "job_count": 15},
            {"title": "DevOps Architect", "job_count": 10},
            {"title": "Frontend Developer", "job_count": 7},
            {"title": "Data Engineer", "job_count": 4},
        ]

        fig = create_top_titles_chart(sample_titles, max_items=10)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(len(fig.data), 1)

        trace = fig.data[0]
        self.assertEqual(trace.type, "bar")
        self.assertEqual(trace.orientation, "h")

        # Because Plotly horizontal bar charts plot bottom-to-top, the items should be reversed
        # so the highest job count ("Senior Backend Engineer", 15) is at the top of the chart
        self.assertEqual(list(trace.x), [4, 7, 10, 15])
        self.assertEqual(list(trace.customdata), [
            "Data Engineer",
            "Frontend Developer",
            "DevOps Architect",
            "Senior Backend Engineer",
        ])
        self.assertEqual(fig.layout.paper_bgcolor, CHART_BG_COLOR)
        self.assertEqual(fig.layout.xaxis.title.text, "Number of Job Openings")
        self.assertFalse(fig.layout.dragmode)
        self.assertTrue(fig.layout.xaxis.fixedrange)
        self.assertTrue(fig.layout.yaxis.fixedrange)

    def test_create_top_titles_chart_max_items_limit(self):
        """Verify chart honors max_items argument slicing."""
        sample_titles = [{"title": f"Title {i}", "job_count": 20 - i} for i in range(15)]
        fig = create_top_titles_chart(sample_titles, max_items=5)
        self.assertEqual(len(fig.data[0].x), 5)
        # Top item (Title 0, count 20) is at the top (last in reversed array)
        self.assertEqual(fig.data[0].x[-1], 20)
        self.assertEqual(fig.data[0].customdata[-1], "Title 0")

    def test_create_top_titles_chart_empty_list(self):
        """Verify empty titles list returns empty chart fallback figure."""
        fig = create_top_titles_chart([])
        self.assertEqual(len(fig.data), 0)
        self.assertIn("No job title data available", fig.layout.annotations[0].text)

    def test_create_top_titles_chart_handles_missing_fields(self):
        """Verify chart handles missing keys gracefully with default values."""
        malformed = [{"other_key": "val"}, {"title": "Valid Engineer"}]
        fig = create_top_titles_chart(malformed)
        self.assertEqual(len(fig.data[0].x), 2)
        self.assertEqual(fig.data[0].x[0], 0)

    def test_create_top_companies_chart_valid_data_and_long_name_truncation(self):
        """Verify companies chart handles long company names with truncation on tick labels and full name in customdata."""
        long_name = "Very Long International Corporation Name LLC & Partners Europe"
        sample_companies = [
            {"company_name": long_name, "job_count": 22},
            {"company_name": "Tech Corp", "job_count": 18},
            {"company_name": "Startup Inc", "job_count": 9},
        ]

        fig = create_top_companies_chart(sample_companies, max_items=10)
        self.assertIsInstance(fig, go.Figure)
        trace = fig.data[0]
        self.assertEqual(trace.type, "bar")
        self.assertEqual(trace.orientation, "h")

        # Top company is at the top (last in reversed trace.x)
        self.assertEqual(list(trace.x), [9, 18, 22])
        self.assertEqual(trace.customdata[-1], long_name)

        # Truncated display label
        y_labels = list(trace.y)
        self.assertTrue(y_labels[-1].endswith("..."))
        self.assertLessEqual(len(y_labels[-1]), 29)

    def test_create_top_companies_chart_empty_list(self):
        """Verify empty companies list returns empty chart fallback figure."""
        fig = create_top_companies_chart([])
        self.assertEqual(len(fig.data), 0)
        self.assertIn("No company hiring data available", fig.layout.annotations[0].text)

    def test_create_remote_distribution_chart_valid_with_unspecified(self):
        """Verify donut chart configuration when remote, non-remote, and unspecified are present."""
        data = {
            "total_jobs": 300,
            "remote_jobs": 30,
            "non_remote_jobs": 260,
            "unspecified_jobs": 10,
            "remote_percentage": 10.0,
            "non_remote_percentage": 86.7,
            "unspecified_percentage": 3.3,
        }

        fig = create_remote_distribution_chart(data)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(len(fig.data), 1)

        trace = fig.data[0]
        self.assertEqual(trace.type, "pie")
        self.assertEqual(trace.hole, 0.66)
        self.assertEqual(list(trace.labels), ["Remote", "On-Site / Hybrid", "Unspecified"])
        self.assertEqual(list(trace.values), [30, 260, 10])

        # Center annotation shows total jobs
        self.assertEqual(len(fig.layout.annotations), 1)
        self.assertIn("300", fig.layout.annotations[0].text)

    def test_create_remote_distribution_chart_omits_zero_unspecified(self):
        """Verify unspecified slice is omitted when count is 0 to avoid clutter."""
        data = {
            "total_jobs": 100,
            "remote_jobs": 20,
            "non_remote_jobs": 80,
            "unspecified_jobs": 0,
        }

        fig = create_remote_distribution_chart(data)
        trace = fig.data[0]
        self.assertEqual(list(trace.labels), ["Remote", "On-Site / Hybrid"])
        self.assertEqual(list(trace.values), [20, 80])

    def test_create_remote_distribution_chart_zero_jobs(self):
        """Verify donut chart handles 0 total jobs safely without crashing."""
        data = {
            "total_jobs": 0,
            "remote_jobs": 0,
            "non_remote_jobs": 0,
            "unspecified_jobs": 0,
        }

        fig = create_remote_distribution_chart(data)
        self.assertEqual(len(fig.data), 0)
        self.assertIn("No job listings available", fig.layout.annotations[0].text)

    def test_create_remote_distribution_chart_none_or_empty(self):
        """Verify None or empty dictionary returns empty chart."""
        fig_none = create_remote_distribution_chart(None)
        self.assertEqual(len(fig_none.data), 0)

        fig_empty = create_remote_distribution_chart({})
        self.assertEqual(len(fig_empty.data), 0)

    def test_create_top_skills_chart_valid_and_limit(self):
        """Verify top skills chart slices to max_items=15 and sorts descending at top."""
        sample_skills = [
            {"skill": f"Skill {i}", "category": "Cat", "job_count": 30 - i}
            for i in range(20)
        ]
        fig = create_top_skills_chart(sample_skills, max_items=15)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(len(fig.data), 1)
        trace = fig.data[0]
        self.assertEqual(trace.type, "bar")
        self.assertEqual(trace.orientation, "h")
        self.assertEqual(len(trace.x), 15)
        # Highest count (30, Skill 0) should be at the top (last element in reversed list)
        self.assertEqual(trace.x[-1], 30)
        self.assertEqual(trace.y[-1], "Skill 0")
        self.assertEqual(fig.layout.paper_bgcolor, CHART_BG_COLOR)

    def test_create_top_skills_chart_empty(self):
        """Verify empty skills list returns fallback empty chart."""
        fig = create_top_skills_chart([])
        self.assertEqual(len(fig.data), 0)
        self.assertIn("No skill demand data available", fig.layout.annotations[0].text)

    def test_create_skills_by_category_chart_valid(self):
        """Verify grouped bar chart includes Unique Jobs, Total Associations, and Active Skills."""
        categories = [
            {
                "category": "Programming Languages",
                "skill_count": 10,
                "total_job_associations": 120,
                "unique_jobs": 85,
            },
            {
                "category": "Cloud",
                "skill_count": 5,
                "total_job_associations": 60,
                "unique_jobs": 45,
            },
        ]
        fig = create_skills_by_category_chart(categories)
        self.assertIsInstance(fig, go.Figure)
        self.assertEqual(fig.layout.barmode, "group")
        self.assertEqual(len(fig.data), 3)
        trace_names = [t.name for t in fig.data]
        self.assertEqual(trace_names, ["Unique Jobs", "Total Associations", "Active Skills"])
        # Highest unique_jobs ("Programming Languages") at top (last in reversed array)
        self.assertEqual(fig.data[0].y[-1], "Programming Languages")
        self.assertEqual(fig.data[0].x[-1], 85)

    def test_create_skills_by_category_chart_empty(self):
        """Verify empty categories list returns fallback empty chart."""
        fig = create_skills_by_category_chart([])
        self.assertEqual(len(fig.data), 0)
        self.assertIn("No skill category data available", fig.layout.annotations[0].text)

    def test_create_category_coverage_chart_valid_and_empty(self):
        """Verify category coverage chart compares unique_jobs descending and handles empty."""
        categories = [
            {
                "category": "Cloud",
                "skill_count": 5,
                "total_job_associations": 60,
                "unique_jobs": 45,
            },
            {
                "category": "Programming Languages",
                "skill_count": 10,
                "total_job_associations": 120,
                "unique_jobs": 85,
            },
        ]
        fig = create_category_coverage_chart(categories)
        self.assertEqual(len(fig.data), 1)
        self.assertEqual(list(fig.data[0].x), [45, 85])
        self.assertEqual(list(fig.data[0].y), ["Cloud", "Programming Languages"])

        fig_empty = create_category_coverage_chart([])
        self.assertEqual(len(fig_empty.data), 0)
        self.assertIn("No category coverage data available", fig_empty.layout.annotations[0].text)

    def test_horizontal_bar_charts_left_align_y_headers(self):
        """Verify all horizontal bar charts render left-aligned Y-axis row headers."""
        companies = [
            {"company_name": "Setsales <HQ>", "job_count": 16},
            {"company_name": "ionq", "job_count": 4},
        ]
        titles = [{"title": "Engineer", "job_count": 5}, {"title": "DevOps", "job_count": 3}]
        skills = [
            {"skill": "Python", "category": "Languages", "job_count": 20},
            {"skill": "SQL", "category": "Databases", "job_count": 10},
        ]
        cats = [
            {"category": "Languages", "unique_jobs": 20, "total_job_associations": 30, "skill_count": 5},
            {"category": "Cloud", "unique_jobs": 10, "total_job_associations": 12, "skill_count": 2},
        ]
        locs = [{"location": "Berlin", "job_count": 15}, {"location": "Paris", "job_count": 10}]
        shared = [{"skill": "Python", "category": "Languages", "count_a": 10, "count_b": 7}]

        charts = [
            create_top_companies_chart(companies),
            create_top_titles_chart(titles),
            create_top_skills_chart(skills),
            create_category_coverage_chart(cats),
            create_skills_by_category_chart(cats),
            create_top_locations_chart(locs),
            create_skills_by_location_chart(skills, location_name="Berlin"),
            create_location_comparison_chart(shared, "Paris", "Berlin"),
        ]

        for fig in charts:
            self.assertFalse(fig.layout.yaxis.showticklabels)
            self.assertGreaterEqual(len(fig.layout.annotations), 1)
            left_margin = fig.layout.margin.l
            self.assertGreaterEqual(left_margin, 110)
            for ann in fig.layout.annotations:
                self.assertEqual(ann.xref, "paper")
                self.assertEqual(ann.x, 0)
                self.assertEqual(ann.xanchor, "left")
                self.assertEqual(ann.align, "left")
                self.assertEqual(ann.xshift, -(left_margin - 1))

        company_texts = [ann.text for ann in charts[0].layout.annotations]
        self.assertTrue(any("&lt;HQ&gt;" in txt for txt in company_texts))

    def test_charts_handle_explicit_none_fields_safely(self):
        """Verify explicit None values in dict payloads do not raise TypeError."""
        titles_fig = create_top_titles_chart([{"title": None, "job_count": None}])
        self.assertEqual(len(titles_fig.data), 1)
        self.assertEqual(list(titles_fig.data[0].x), [0])
        self.assertEqual(list(titles_fig.data[0].customdata), ["Unknown"])

        companies_fig = create_top_companies_chart([{"company_name": None, "job_count": None}])
        self.assertEqual(len(companies_fig.data), 1)
        self.assertEqual(list(companies_fig.data[0].x), [0])
        self.assertEqual(list(companies_fig.data[0].customdata), ["Unknown"])

        locs_fig = create_top_locations_chart([{"location": None, "job_count": None}])
        self.assertEqual(len(locs_fig.data), 1)
        self.assertEqual(list(locs_fig.data[0].x), [0])
        self.assertEqual(list(locs_fig.data[0].customdata), ["Unknown"])

        skills_fig = create_top_skills_chart([{"skill": None, "category": None, "job_count": None}])
        self.assertEqual(len(skills_fig.data), 1)
        self.assertEqual(list(skills_fig.data[0].x), [0])

        cats_fig = create_skills_by_category_chart([
            {"category": None, "skill_count": None, "total_job_associations": None, "unique_jobs": None}
        ])
        self.assertEqual(len(cats_fig.data), 3)

        cov_fig = create_category_coverage_chart([
            {"category": None, "skill_count": None, "total_job_associations": None, "unique_jobs": None}
        ])
        self.assertEqual(len(cov_fig.data), 1)

        loc_skills_fig = create_skills_by_location_chart(
            [{"skill": None, "category": None, "job_count": None}],
            location_name="Paris",
        )
        self.assertEqual(len(loc_skills_fig.data), 1)

        comp_fig = create_location_comparison_chart(
            [{"skill": None, "count_a": None, "count_b": None}],
            "Paris",
            "Berlin",
        )
        self.assertEqual(len(comp_fig.data), 2)

    def test_duplicate_truncated_labels_do_not_merge_bars_or_drop_annotations(self):
        """Verify distinct rows with identical truncated labels keep separate bars and annotations."""
        long_prefix = "Senior Principal Staff Platform Infrastructure "
        titles = [
            {"title": f"{long_prefix}Engineer Alpha", "job_count": 12},
            {"title": f"{long_prefix}Engineer Beta", "job_count": 8},
        ]
        fig_titles = create_top_titles_chart(titles)
        self.assertEqual(len(fig_titles.data[0].x), 2)
        self.assertEqual(len(set(fig_titles.data[0].y)), 2)
        self.assertEqual(len(fig_titles.layout.annotations), 2)

        loc_prefix = "San Francisco Bay Area Metropolitan "
        locs = [
            {"location": f"{loc_prefix}North", "job_count": 20},
            {"location": f"{loc_prefix}South", "job_count": 15},
        ]
        fig_locs = create_top_locations_chart(locs)
        self.assertEqual(len(fig_locs.data[0].x), 2)
        self.assertEqual(len(set(fig_locs.data[0].y)), 2)
        self.assertEqual(len(fig_locs.layout.annotations), 2)

    def test_empty_chart_and_comparison_hover_escaping(self):
        """Verify HTML and Plotly template syntax are escaped in empty chart and comparison hover."""
        empty_fig = create_empty_chart("<script>alert(1)</script>")
        self.assertEqual(
            empty_fig.layout.annotations[0].text,
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )

        shared = [{"skill": "Python", "count_a": 10, "count_b": 5}]
        comp_fig = create_location_comparison_chart(shared, "<b>Paris</b> %{x}", "Berlin & Co")
        self.assertEqual(comp_fig.data[0].name, "<b>Paris</b> %{x}")
        self.assertIn("&lt;b&gt;Paris&lt;/b&gt; &#37;{x}", comp_fig.data[0].hovertemplate)
        self.assertIn("Berlin &amp; Co", comp_fig.data[1].hovertemplate)

    def test_zero_count_axis_guards_and_remote_zero_total(self):
        """Verify count x-axis guards prevent negative ticks and remote chart handles total_jobs=0."""
        zero_fig = create_top_titles_chart([{"title": "Intern", "job_count": 0}])
        self.assertEqual(zero_fig.layout.xaxis.rangemode, "nonnegative")
        self.assertEqual(list(zero_fig.layout.xaxis.range), [0, 1])
        self.assertEqual(zero_fig.layout.xaxis.dtick, 1)

        large_fig = create_top_titles_chart([{"title": "Senior", "job_count": 25}])
        self.assertEqual(large_fig.layout.xaxis.rangemode, "nonnegative")
        self.assertIsNone(large_fig.layout.xaxis.dtick)

        remote_zero = create_remote_distribution_chart(
            {"total_jobs": 0, "remote_jobs": 2, "non_remote_jobs": 0, "unspecified_jobs": 0}
        )
        self.assertEqual(len(remote_zero.data), 0)
        self.assertIn("No job listings available", remote_zero.layout.annotations[0].text)


if __name__ == "__main__":
    unittest.main()
