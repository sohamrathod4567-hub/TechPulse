"""
Unit tests for TechPulse Design System & Reusable UI Components
(frontend/styles/theme.py & frontend/components/ui.py).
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

from frontend.components import (
    render_chart_card,
    render_info_card,
    render_kpi_card,
    render_section_header,
)
from frontend.styles import (
    ACCENT_PRIMARY,
    ACCENT_SECONDARY,
    BG_APP,
    BG_CARD,
    BORDER_DEFAULT,
    SUCCESS,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING,
    get_base_chart_layout,
    get_global_css,
)


class TestFrontendUIFoundation(unittest.TestCase):
    """Test suite for centralized design tokens and reusable UI components."""

    def test_design_tokens_match_spec(self):
        """Verify core design system color tokens match the Linear/Stripe light palette."""
        self.assertEqual(BG_APP, "#F8FAFC")
        self.assertEqual(BG_CARD, "#FFFFFF")
        self.assertEqual(TEXT_PRIMARY, "#0F172A")
        self.assertEqual(TEXT_SECONDARY, "#64748B")
        self.assertEqual(BORDER_DEFAULT, "#E2E8F0")
        self.assertEqual(ACCENT_PRIMARY, "#2563EB")
        self.assertEqual(ACCENT_SECONDARY, "#0EA5E9")
        self.assertEqual(SUCCESS, "#16A34A")
        self.assertEqual(WARNING, "#D97706")

    def test_get_global_css_contains_tokens_and_classes(self):
        """Verify get_global_css generates style block with theme tokens and tp-* classes."""
        css = get_global_css()
        self.assertIn("<style>", css)
        self.assertIn(BG_APP, css)
        self.assertIn(BG_CARD, css)
        self.assertIn(".tp-kpi-card", css)
        self.assertIn(".tp-section-title", css)

    def test_get_base_chart_layout(self):
        """Verify base Plotly layout dictionary uses centralized chart tokens."""
        layout = get_base_chart_layout(height=400)
        self.assertEqual(layout["paper_bgcolor"], BG_CARD)
        self.assertEqual(layout["plot_bgcolor"], BG_CARD)
        self.assertEqual(layout["height"], 400)
        self.assertEqual(layout["font"]["color"], TEXT_PRIMARY)

    @patch("streamlit.markdown")
    def test_render_kpi_card_with_and_without_delta(self, mock_markdown):
        """Verify render_kpi_card escapes content and renders optional delta."""
        render_kpi_card(
            label="Total Jobs",
            value="300",
            delta="4.0% remote",
            help_text="Tooltip <info>",
        )
        html_out = mock_markdown.call_args[0][0]
        self.assertIn("Total Jobs", html_out)
        self.assertIn("300", html_out)
        self.assertIn("4.0% remote", html_out)
        self.assertIn("Tooltip &lt;info&gt;", html_out)

        mock_markdown.reset_mock()
        render_kpi_card(label="Companies", value="179")
        html_no_delta = mock_markdown.call_args[0][0]
        self.assertNotIn("tp-kpi-delta", html_no_delta)

    @patch("streamlit.markdown")
    def test_render_section_header(self, mock_markdown):
        """Verify render_section_header renders title and optional subtitle."""
        render_section_header("Top Titles", subtitle="Most common roles")
        html_out = mock_markdown.call_args[0][0]
        self.assertIn("Top Titles", html_out)
        self.assertIn("Most common roles", html_out)

    @patch("streamlit.plotly_chart")
    @patch("streamlit.markdown")
    @patch("streamlit.container")
    def test_render_chart_card(self, mock_container, mock_markdown, mock_plotly_chart):
        """Verify render_chart_card renders inside bordered container with header and chart."""
        mock_ctx = MagicMock()
        mock_container.return_value.__enter__.return_value = mock_ctx
        fig = go.Figure()

        render_chart_card(fig, title="Chart Title", subtitle="Chart Subtitle")
        mock_container.assert_called_once_with(border=True)
        mock_markdown.assert_called_once()
        mock_plotly_chart.assert_called_once_with(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )

    @patch("streamlit.markdown")
    def test_render_info_card_tones_and_escaping(self, mock_markdown):
        """Verify render_info_card supports tone variants and escapes HTML safely."""
        for tone in ("default", "info", "success", "warning", "danger"):
            render_info_card(title=f"Title {tone}", body="Body <script>", tone=tone)
            html_out = mock_markdown.call_args[0][0]
            self.assertIn(f"Title {tone}", html_out)
            self.assertIn("Body &lt;script&gt;", html_out)


if __name__ == "__main__":
    unittest.main()
