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
    render_page_header,
    render_section_header,
    render_sidebar,
)
from frontend.components.sidebar import (
    _THEME_TOGGLE_WIDGET_KEY,
    _on_theme_toggle_change,
)
from frontend.styles import (
    ACCENT_PRIMARY,
    ACCENT_SECONDARY,
    BG_APP,
    BG_CARD,
    BORDER_DEFAULT,
    CHART_BG_COLOR,
    DARK_THEME,
    PLOT_BG_COLOR,
    SUCCESS,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING,
    get_base_chart_layout,
    get_global_css,
    get_static_css,
    get_theme_tokens,
    get_theme_vars_css,
)


class TestFrontendUIFoundation(unittest.TestCase):
    """Test suite for centralized design tokens and reusable UI components."""

    def test_design_tokens_match_spec(self):
        """Verify core design system color tokens match the Swiss Monochrome palette."""
        self.assertEqual(BG_APP, "#FAFAFA")
        self.assertEqual(BG_CARD, "#FFFFFF")
        self.assertEqual(TEXT_PRIMARY, "#111111")
        self.assertEqual(TEXT_SECONDARY, "#52525B")
        self.assertEqual(BORDER_DEFAULT, "#E4E4E7")
        self.assertEqual(ACCENT_PRIMARY, "#2563EB")
        self.assertEqual(ACCENT_SECONDARY, "#52525B")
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
        self.assertIn("st-key-_theme_toggle_switch", css)
        self.assertIn("data:image/svg+xml,", css)

    def test_get_global_css_dark_mode_uses_dark_tokens(self):
        """Verify get_global_css('dark') emits dark theme palette and color-scheme."""
        css = get_global_css("dark")
        self.assertIn(DARK_THEME["BG_APP"], css)
        self.assertIn(DARK_THEME["BG_CARD"], css)
        self.assertIn("color-scheme: dark", css)
        self.assertEqual(get_theme_tokens("dark")["BG_APP"], "#09090B")

    def test_static_css_invariant_and_theme_vars_split(self):
        """Verify static CSS uses custom properties, suppresses stale flash, and stays invariant."""
        static_css = get_static_css()
        light_vars = get_theme_vars_css("light")
        dark_vars = get_theme_vars_css("dark")
        self.assertIn('[data-stale="true"]', static_css)
        self.assertIn("var(--tp-bg-app)", static_css)
        self.assertIn("prefers-reduced-motion", static_css)
        self.assertIn("https://rsms.me/inter/inter.css", static_css)
        self.assertIn("IBM+Plex+Mono", static_css)
        self.assertIn("slashed-zero", static_css)
        self.assertIn('font-feature-settings: "zero" 1', static_css)
        self.assertIn(f"--tp-bg-app: {BG_APP};", light_vars)
        self.assertIn(f"--tp-bg-app: {DARK_THEME['BG_APP']};", dark_vars)
        self.assertNotIn(DARK_THEME["BG_APP"], static_css)

    def test_get_base_chart_layout(self):
        """Verify base Plotly layout dictionary uses centralized chart tokens."""
        layout = get_base_chart_layout(height=400)
        self.assertEqual(layout["paper_bgcolor"], CHART_BG_COLOR)
        self.assertEqual(layout["plot_bgcolor"], PLOT_BG_COLOR)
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
    def test_render_chart_card(self, mock_markdown, mock_plotly_chart):
        """Verify render_chart_card renders borderless editorial header with hairline rule and chart."""
        fig = go.Figure()

        render_chart_card(fig, title="Chart Title", subtitle="Chart Subtitle")
        mock_markdown.assert_called_once()
        html_out = mock_markdown.call_args[0][0]
        self.assertIn("tp-section-rule", html_out)
        self.assertIn("Chart Title", html_out)
        self.assertIn("Chart Subtitle", html_out)
        mock_plotly_chart.assert_called_once_with(
            fig,
            use_container_width=True,
            config={"displayModeBar": False, "scrollZoom": False, "doubleClick": False},
        )

    @patch("streamlit.markdown")
    def test_render_info_card_tones_and_escaping(self, mock_markdown):
        """Verify render_info_card supports tone variants and escapes HTML safely."""
        for tone in ("default", "info", "success", "warning", "danger"):
            render_info_card(title=f"Title {tone}", body="Body <script>", tone=tone)
            html_out = mock_markdown.call_args[0][0]
            self.assertIn(f"Title {tone}", html_out)
            self.assertIn("Body &lt;script&gt;", html_out)

    @patch("streamlit.button", return_value=True)
    @patch("streamlit.markdown")
    @patch("streamlit.columns")
    def test_render_page_header_with_action(self, mock_columns, mock_markdown, mock_button):
        """Verify render_page_header renders title, subtitle, and optional action button."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col, mock_col]
        clicked = render_page_header(
            title="Market Overview",
            subtitle="Macro summary",
            action_label="Refresh Data",
            action_key="btn_test",
        )
        self.assertTrue(clicked)
        html_out = mock_markdown.call_args_list[0][0][0]
        self.assertIn("Market Overview", html_out)
        self.assertIn("Macro summary", html_out)
        mock_button.assert_called_once()

    @patch("streamlit.toggle", return_value=False)
    @patch("streamlit.columns")
    @patch("streamlit.button", return_value=False)
    @patch("streamlit.markdown")
    def test_render_sidebar_navigation_and_status(
        self, mock_markdown, mock_button, mock_columns, mock_toggle
    ):
        """Verify render_sidebar renders 4 nav buttons, slider toggle, branding, and API status."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col] * 7
        mock_client = MagicMock()
        mock_client.base_url = "http://127.0.0.1:8000"
        fake_state = {}

        with patch("frontend.components.sidebar.st.session_state", fake_state):
            selected = render_sidebar(mock_client, is_healthy=True)

        self.assertEqual(selected, "Market Overview")
        self.assertEqual(fake_state["theme_mode"], "light")
        self.assertFalse(fake_state[_THEME_TOGGLE_WIDGET_KEY])
        self.assertEqual(mock_button.call_count, 4)
        # Active nav uses type="primary", remaining nav buttons use type="secondary"
        self.assertEqual(mock_button.call_args_list[0].kwargs["type"], "primary")
        self.assertEqual(mock_button.call_args_list[1].kwargs["type"], "secondary")
        mock_toggle.assert_called_once_with(
            "Dark theme",
            key=_THEME_TOGGLE_WIDGET_KEY,
            on_change=_on_theme_toggle_change,
            label_visibility="collapsed",
        )
        footer_html = mock_markdown.call_args_list[-1][0][0]
        self.assertIn("API Connected", footer_html)

    @patch("streamlit.toggle", return_value=True)
    @patch("streamlit.columns")
    @patch("streamlit.button", return_value=False)
    @patch("streamlit.markdown")
    def test_theme_toggle_switches_between_light_and_dark(
        self, mock_markdown, mock_button, mock_columns, mock_toggle
    ):
        """Verify _on_theme_toggle_change syncs theme_mode and sidebar initializes toggle state."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col] * 7
        mock_client = MagicMock()

        fake_state = {
            "active_page": "Market Overview",
            "theme_mode": "light",
            _THEME_TOGGLE_WIDGET_KEY: True,
        }
        with patch("frontend.components.sidebar.st.session_state", fake_state):
            _on_theme_toggle_change()
            self.assertEqual(fake_state["theme_mode"], "dark")

            fake_state[_THEME_TOGGLE_WIDGET_KEY] = False
            _on_theme_toggle_change()
            self.assertEqual(fake_state["theme_mode"], "light")

            dark_init_state = {"active_page": "Market Overview", "theme_mode": "dark"}
            with patch("frontend.components.sidebar.st.session_state", dark_init_state):
                render_sidebar(mock_client, is_healthy=True)
            self.assertTrue(dark_init_state[_THEME_TOGGLE_WIDGET_KEY])


if __name__ == "__main__":
    unittest.main()
