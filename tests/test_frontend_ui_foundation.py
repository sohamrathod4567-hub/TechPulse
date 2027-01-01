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

from frontend.app import configure_page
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
    _on_nav_select,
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
    LIGHT_THEME,
    PLOT_BG_COLOR,
    SUCCESS,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING,
    get_base_chart_layout,
    get_entrance_animation_script,
    get_global_css,
    get_static_css,
    get_theme_tokens,
    get_theme_vars_css,
    get_toggle_drag_script,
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

    def test_theme_toggle_squash_stretch_css_properties(self):
        """Verify theme toggle registers Houdini knob properties and squash-and-stretch physics."""
        static_css = get_static_css()
        self.assertIn("@property --tp-knob-l", static_css)
        self.assertIn("@property --tp-knob-r", static_css)
        self.assertIn('syntax: "<number>";', static_css)
        self.assertIn("scaleY(clamp(", static_css)
        self.assertIn(
            "linear(0, 0.32 20%, 0.68 42%, 0.94 62%, 1.11 77%, 0.985 91%, 1)",
            static_css,
        )
        self.assertIn("--tp-knob-l: 34;", static_css)
        self.assertIn("--tp-knob-r: 56;", static_css)
        self.assertIn("--tp-knob-r: 25;", static_css)
        self.assertIn("--tp-knob-l: 31;", static_css)
        self.assertNotIn("translateX(34px)", static_css)
        self.assertNotIn("translateX(31px)", static_css)
        self.assertNotIn(DARK_THEME["BG_APP"], static_css)
        self.assertTrue(get_global_css("light").startswith(static_css))
        self.assertTrue(get_global_css("dark").startswith(static_css))

    def test_theme_toggle_drag_script_and_css_hooks(self):
        """Verify toggle drag script and CSS drag/preview hooks are properly emitted."""
        script = get_toggle_drag_script()
        self.assertIn('id="tp-toggle-drag-hook"', script)
        self.assertIn("<script>", script)
        self.assertIn("__tpToggleDragInstalled", script)
        self.assertIn("pointerdown", script)
        self.assertIn("pointermove", script)
        self.assertIn("pointerup", script)
        self.assertIn("--tp-knob-l", script)
        self.assertIn("--tp-knob-r", script)
        self.assertIn("{ passive: false, capture: true }", script)
        self.assertIn('removeEventListener("pointermove", onPointerMove, true)', script)
        self.assertIn('removeEventListener("pointerup", onPointerUp, true)', script)
        self.assertIn('removeEventListener("pointercancel", onPointerCancel, true)', script)
        self.assertIn("}, true);", script)

        static_css = get_static_css()
        self.assertIn("touch-action: none", static_css)
        self.assertIn('data-tp-dragging="true"', static_css)
        self.assertIn('data-tp-drag-target="dark"', static_css)
        self.assertIn('data-tp-drag-target="light"', static_css)
        self.assertIn("tp-toggle-grabbing", static_css)
        self.assertIn(':has(> [data-testid="stMarkdown"] style)', static_css)

    @patch("frontend.app.st.html")
    @patch("frontend.app.st.markdown")
    @patch("frontend.app.st.set_page_config")
    def test_configure_page_injects_css_and_toggle_drag_script(
        self, mock_set_page_config, mock_markdown, mock_html
    ):
        """Verify configure_page configures Streamlit, injects CSS, and mounts client scripts."""
        configure_page()
        mock_set_page_config.assert_called_once()
        self.assertEqual(mock_markdown.call_count, 2)
        self.assertEqual(mock_markdown.call_args_list[0][0][0], get_static_css())
        self.assertEqual(mock_markdown.call_args_list[0][1], {"unsafe_allow_html": True})
        self.assertEqual(mock_markdown.call_args_list[1][0][0], get_theme_vars_css())
        self.assertEqual(mock_markdown.call_args_list[1][1], {"unsafe_allow_html": True})
        self.assertEqual(mock_html.call_count, 2)
        self.assertEqual(mock_html.call_args_list[0][0][0], get_toggle_drag_script())
        self.assertEqual(mock_html.call_args_list[0][1], {"unsafe_allow_javascript": True})
        self.assertEqual(mock_html.call_args_list[1][0][0], get_entrance_animation_script())
        self.assertEqual(mock_html.call_args_list[1][1], {"unsafe_allow_javascript": True})

    def test_entrance_animation_script_and_css_hook(self):
        """Verify entrance animation script and zero-footprint CSS hook are emitted."""
        script = get_entrance_animation_script()
        self.assertIn('id="tp-entrance-anim-hook"', script)
        self.assertIn("<script>", script)
        self.assertIn("__tpEntranceAnimInstalled", script)
        self.assertIn("MutationObserver", script)
        self.assertIn("IntersectionObserver", script)
        self.assertIn("requestAnimationFrame", script)
        self.assertIn("tp-kpi-value", script)
        self.assertIn("g.trace.bars", script)
        self.assertIn("g.pielayer", script)
        self.assertIn("prefers-reduced-motion", script)
        self.assertIn("stroke-dashoffset", script)
        self.assertIn('getAttribute("data-tp-target")', script)
        self.assertIn("leafTspans", script)
        self.assertIn('gd.querySelectorAll("g.infolayer g.annotation text")', script)
        self.assertIn("writeTextPreserveNode", script)
        self.assertIn("first.nodeValue", script)
        self.assertIn("runScan()", script)

        static_css = get_static_css()
        self.assertIn("#tp-entrance-anim-hook", static_css)
        self.assertIn("height: 0 !important;", static_css)

    def test_glassmorphism_tokens_vars_and_static_css(self):
        """Verify top-section glassmorphism tokens, theme vars, and invariant static CSS."""
        glass_keys = (
            "GLASS_NAV_BG",
            "GLASS_HEADER_BG",
            "GLASS_PILL_BG",
            "GLASS_ACTIVE_NAV_BG",
            "GLASS_HOVER_NAV_BG",
            "GLASS_BORDER",
            "GLASS_SPECULAR",
            "GLASS_SHEEN",
            "GLASS_SHADOW",
            "GLASS_HEADER_SHADOW",
            "HERO_GLOW_1",
            "HERO_GLOW_2",
        )
        for key in glass_keys:
            self.assertIn(key, LIGHT_THEME)
            self.assertIn(key, DARK_THEME)
            self.assertTrue(LIGHT_THEME[key])
            self.assertTrue(DARK_THEME[key])

        light_vars = get_theme_vars_css("light")
        dark_vars = get_theme_vars_css("dark")
        for css_var, token_key in (
            ("--tp-glass-nav-bg", "GLASS_NAV_BG"),
            ("--tp-glass-header-bg", "GLASS_HEADER_BG"),
            ("--tp-glass-pill-bg", "GLASS_PILL_BG"),
            ("--tp-glass-active-nav-bg", "GLASS_ACTIVE_NAV_BG"),
            ("--tp-glass-hover-nav-bg", "GLASS_HOVER_NAV_BG"),
            ("--tp-glass-border", "GLASS_BORDER"),
            ("--tp-glass-specular", "GLASS_SPECULAR"),
            ("--tp-glass-sheen", "GLASS_SHEEN"),
            ("--tp-glass-shadow", "GLASS_SHADOW"),
            ("--tp-glass-header-shadow", "GLASS_HEADER_SHADOW"),
            ("--tp-hero-glow-1", "HERO_GLOW_1"),
            ("--tp-hero-glow-2", "HERO_GLOW_2"),
        ):
            self.assertIn(f"{css_var}: {LIGHT_THEME[token_key]};", light_vars)
            self.assertIn(f"{css_var}: {DARK_THEME[token_key]};", dark_vars)

        static_css = get_static_css()
        self.assertIn("@property --tp-bg-app", static_css)
        self.assertIn("@property --tp-glass-specular", static_css)
        self.assertIn("@property --tp-hero-glow-1", static_css)
        self.assertIn("@property --tp-hero-glow-2", static_css)
        self.assertIn("position: sticky", static_css)
        self.assertIn("backdrop-filter:", static_css)
        self.assertIn('div[data-testid="stLayoutWrapper"]:has(.tp-brand)', static_css)
        self.assertIn('div[data-testid="stHorizontalBlock"]:has(.tp-brand)', static_css)
        self.assertIn('div[data-testid="stHorizontalBlock"]:has(.tp-page-header)', static_css)
        self.assertIn('[data-testid="stMain"]', static_css)
        self.assertIn("radial-gradient(", static_css)
        self.assertNotIn(DARK_THEME["BG_APP"], static_css)
        self.assertNotIn(DARK_THEME["BG_CARD"], static_css)
        self.assertTrue(get_global_css("light").startswith(static_css))
        self.assertTrue(get_global_css("dark").startswith(static_css))

    def test_subtle_fancy_background_tokens_and_css(self):
        """Verify architectural micro-grid and ambient mesh background tokens and CSS."""
        bg_keys = (
            "HERO_GLOW_3",
            "HERO_GLOW_4",
            "BG_GRID",
            "BG_DOT",
            "BG_VEIL",
            "BG_BEAM",
        )
        for key in bg_keys:
            self.assertIn(key, LIGHT_THEME)
            self.assertIn(key, DARK_THEME)
            self.assertTrue(LIGHT_THEME[key])
            self.assertTrue(DARK_THEME[key])

        light_vars = get_theme_vars_css("light")
        dark_vars = get_theme_vars_css("dark")
        for css_var, token_key in (
            ("--tp-hero-glow-3", "HERO_GLOW_3"),
            ("--tp-hero-glow-4", "HERO_GLOW_4"),
            ("--tp-bg-grid", "BG_GRID"),
            ("--tp-bg-dot", "BG_DOT"),
            ("--tp-bg-veil", "BG_VEIL"),
            ("--tp-bg-beam", "BG_BEAM"),
        ):
            self.assertIn(f"{css_var}: {LIGHT_THEME[token_key]};", light_vars)
            self.assertIn(f"{css_var}: {DARK_THEME[token_key]};", dark_vars)

        static_css = get_static_css()
        self.assertIn("@property --tp-bg-grid", static_css)
        self.assertIn("@property --tp-bg-dot", static_css)
        self.assertIn("@property --tp-bg-veil", static_css)
        self.assertIn("@property --tp-bg-beam", static_css)
        self.assertIn("@property --tp-hero-glow-3", static_css)
        self.assertIn("@property --tp-hero-glow-4", static_css)
        self.assertIn("56px 56px", static_css)
        self.assertNotIn(DARK_THEME["BG_APP"], static_css)

    def test_oval_glass_nav_and_calm_transition(self):
        """Verify floating oval frosted-glass nav pills and calm transition primitives."""
        for key in (
            "GLASS_HOVER_PILL_BG",
            "GLASS_ACTIVE_BORDER",
            "GLASS_ACTIVE_GLOW",
        ):
            self.assertIn(key, LIGHT_THEME)
            self.assertIn(key, DARK_THEME)
            self.assertTrue(LIGHT_THEME[key])
            self.assertTrue(DARK_THEME[key])

        light_vars = get_theme_vars_css("light")
        dark_vars = get_theme_vars_css("dark")
        for css_var, token_key in (
            ("--tp-glass-hover-pill-bg", "GLASS_HOVER_PILL_BG"),
            ("--tp-glass-active-border", "GLASS_ACTIVE_BORDER"),
            ("--tp-glass-active-glow", "GLASS_ACTIVE_GLOW"),
        ):
            self.assertIn(f"{css_var}: {LIGHT_THEME[token_key]};", light_vars)
            self.assertIn(f"{css_var}: {DARK_THEME[token_key]};", dark_vars)

        static_css = get_static_css()
        self.assertIn("@property --tp-glass-active-border", static_css)
        self.assertIn("@property --tp-glass-active-glow", static_css)
        self.assertIn("background: transparent !important;", static_css)
        self.assertIn("border: none !important;", static_css)
        self.assertIn("border-radius: 999px !important;", static_css)
        self.assertIn("backdrop-filter:", static_css)
        self.assertNotIn("#tp-nav-glide-pill", static_css)
        self.assertIn(".tp-page-leaving", static_css)

        script = get_entrance_animation_script()
        self.assertIn("scheduleScan", script)
        self.assertNotIn("startNavGlide", script)
        attr_filter_idx = script.index("attributeFilter:")
        self.assertNotIn('"transform"', script[attr_filter_idx:attr_filter_idx + 120])
        self.assertIn("easeGentle", script)
        self.assertIn("Math.cos", script)
        self.assertIn("revealedBlocks", script)
        self.assertIn("writeTextPreserveNode", script)
        self.assertIn("data-tp-target", script)
        self.assertIn("leafTspans", script)

    def test_offscreen_chart_restore_and_svg_race_guards(self):
        """Verify off-screen cancel registration and Plotly in-place SVG race guards."""
        script = get_entrance_animation_script()
        kpi_idx = script.index("function processKpiEl")
        kpi_obs_idx = script.index("observeOnce(el,", kpi_idx)
        self.assertIn("activeCancelers.add(nextRec.cancel);", script[kpi_idx:kpi_obs_idx])

        bar_idx = script.index("function prepareBarChart")
        bar_obs_idx = script.index("observeOnce(gd,", bar_idx)
        self.assertIn("activeCancelers.add(restore);", script[bar_idx:bar_obs_idx])

        pie_idx = script.index("function preparePieChart")
        pie_obs_idx = script.index("observeOnce(gd,", pie_idx)
        self.assertIn("activeCancelers.add(restore);", script[pie_idx:pie_obs_idx])

        for token in (
            "getPlotSignature",
            "svgRecords",
            "abort",
            "expectedPaths",
            "expectedTexts",
            "ownNodes",
            '"hidden", "aria-hidden", "data-tp-target"',
            "_fullLayout",
            "ArrayBuffer.isView",
            "sl.origOpacity",
            "cn.origText",
        ):
            self.assertIn(token, script)
        self.assertNotIn("if (mainSvg && activeSvgs.has(mainSvg)) return true;", script)

        proc_idx = script.index("function processPlotlyContainer")
        freeze_idx = script.index("if (performance.now() < themeFreezeUntil)", proc_idx)
        active_idx = script.index("if (activeSvgs.has(svg))", proc_idx)
        self.assertLess(freeze_idx, active_idx)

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
        self.assertIn('data-tp-target="300"', html_out)
        self.assertIn("4.0% remote", html_out)
        self.assertIn('data-tp-target="4.0% remote"', html_out)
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
        """Verify render_sidebar renders 5 nav buttons, slider toggle, branding, and API status."""
        mock_col = MagicMock()
        mock_columns.return_value = [mock_col] * 8
        mock_client = MagicMock()
        mock_client.base_url = "http://127.0.0.1:8000"
        fake_state = {}

        with patch("frontend.components.sidebar.st.session_state", fake_state):
            selected = render_sidebar(mock_client, is_healthy=True)

        self.assertEqual(selected, "Market Overview")
        self.assertEqual(fake_state["theme_mode"], "light")
        self.assertFalse(fake_state[_THEME_TOGGLE_WIDGET_KEY])
        self.assertEqual(mock_button.call_count, 5)
        # Active nav uses type="primary", remaining nav buttons use type="secondary"
        self.assertEqual(mock_button.call_args_list[0].kwargs["type"], "primary")
        self.assertEqual(mock_button.call_args_list[0].kwargs["on_click"], _on_nav_select)
        self.assertEqual(mock_button.call_args_list[0].kwargs["args"], ("Market Overview",))
        self.assertEqual(mock_button.call_args_list[1].kwargs["type"], "secondary")
        self.assertEqual(mock_button.call_args_list[1].kwargs["on_click"], _on_nav_select)
        self.assertEqual(mock_button.call_args_list[1].kwargs["args"], ("Skills Intelligence",))
        self.assertEqual(mock_button.call_args_list[4].kwargs["type"], "secondary")
        self.assertEqual(mock_button.call_args_list[4].kwargs["args"], ("Resume Skills",))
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
        mock_columns.return_value = [mock_col] * 8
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

    def test_mobile_640px_stacking_and_spacer_cleanup_in_static_css(self):
        """Verify get_static_css includes <= 640px column stacking and .tp-col-spacer hiding."""
        static_css = get_static_css()
        self.assertIn("@media (max-width: 640px)", static_css)
        self.assertIn('div[data-testid="stHorizontalBlock"]:not(:has(.tp-brand)) > div[data-testid="stColumn"]', static_css)
        self.assertIn("min-width: 100% !important;", static_css)
        self.assertIn(".tp-col-spacer", static_css)
        self.assertIn("display: none !important;", static_css)

    def test_responsive_breakpoints_header_and_kpi_grid(self):
        """Verify 900px 2-row header, 640px 2x2 KPI grid, and 560px 2x2 nav pills."""
        static_css = get_static_css()
        self.assertIn("@media (max-width: 900px)", static_css)
        self.assertIn("@media (max-width: 560px)", static_css)
        self.assertIn("order: 2", static_css)
        self.assertIn("calc(50% - 4px)", static_css)
        self.assertIn("calc(50% - 3px)", static_css)

    def test_dark_mode_editorial_palette_avoids_blue_purple_slop(self):
        """Verify Dark Mode uses Obsidian & Terracotta-Copper with zero blue/indigo/purple slop."""
        from urllib.parse import unquote

        self.assertEqual(DARK_THEME["ACCENT_PRIMARY"], "#C86446")
        self.assertEqual(DARK_THEME["BG_APP"], "#09090B")

        forbidden = (
            "#3B82F6",
            "#60A5FA",
            "#6366F1",
            "#8B5CF6",
            "#93C5FD",
            "#E0F2FE",
            "#090D16",
            "#172033",
            "#111827",
            "59, 130, 246",
            "99, 102, 241",
            "139, 92, 246",
            "56, 189, 248",
        )

        dark_theme_text = "\n".join(DARK_THEME.values()).upper()
        dark_vars_css = get_theme_vars_css("dark").upper()
        static_css = get_static_css()
        toggle_start = static_css.index('div[class*="st-key-_theme_toggle_switch"]')
        toggle_end = static_css.index('label[data-tp-dragging="true"]', toggle_start)
        toggle_dark_assets = unquote(static_css[toggle_start:toggle_end]).upper()

        for literal in forbidden:
            needle = literal.upper()
            self.assertNotIn(needle, dark_theme_text, f"Unexpected {literal} in DARK_THEME")
            self.assertNotIn(needle, dark_vars_css, f"Unexpected {literal} in dark vars CSS")
            self.assertNotIn(needle, toggle_dark_assets, f"Unexpected {literal} in toggle dark assets")

    def test_theme_toggle_radial_spill_view_transition(self):
        """Verify View Transition CSS and radial spill controller hooks for theme toggling."""
        static_css = get_static_css()
        self.assertIn("::view-transition", static_css)
        self.assertIn("::view-transition-old(root)", static_css)
        self.assertIn("::view-transition-new(root)", static_css)
        self.assertIn("will-change: clip-path, opacity;", static_css)
        self.assertIn(".tp-origin-ripple", static_css)
        self.assertIn("mix-blend-mode: normal;", static_css)
        self.assertIn("html.tp-theme-instant", static_css)
        self.assertIn("transition: none !important;", static_css)
        self.assertNotIn(DARK_THEME["BG_APP"], static_css)
        self.assertNotIn(DARK_THEME["BG_CARD"], static_css)

        drag_script = get_toggle_drag_script()
        self.assertIn("startViewTransition", drag_script)
        self.assertIn("clipPath", drag_script)
        self.assertIn("::view-transition-new(root)", drag_script)
        self.assertIn("tp-theme-instant", drag_script)
        self.assertIn("pendingSpillOrigin", drag_script)
        self.assertIn("applyClientTheme", drag_script)
        self.assertIn("textWrites", drag_script)
        self.assertIn("shapeWrites", drag_script)
        self.assertIn("scheduleThemeInlineCleanup", drag_script)
        self.assertIn("THEME_VARS", drag_script)
        self.assertIn("CHART_SWAPS", drag_script)
        self.assertIn('addEventListener("change"', drag_script)

        spill_start = drag_script.index("function startThemeSpill")
        spill_end = drag_script.index("function waitForPageApplied", spill_start)
        spill_slice = drag_script[spill_start:spill_end]
        self.assertNotIn("async", spill_slice)
        self.assertNotIn("await", spill_slice)
        self.assertIn("duration: 620", spill_slice)
        self.assertIn("cubic-bezier(0.32, 0.72, 0.25, 1)", spill_slice)
        self.assertIn("spillAnim.cancel()", spill_slice)
        self.assertIn("emitOriginRipple", spill_slice)

    def test_nav_buttons_radial_spill_view_transition(self):
        """Verify top navigation buttons use non-blocking ripple + leave/reveal transitions."""
        drag_script = get_toggle_drag_script()
        self.assertIn("NAV_BTN_SEL", drag_script)
        self.assertIn("st-key-nav_btn_", drag_script)
        self.assertIn("tp-page-leaving", drag_script)
        self.assertIn("tp-nav-pending", drag_script)
        self.assertIn("emitOriginRipple", drag_script)
        self.assertIn("waitForPageApplied", drag_script)

        page_start = drag_script.index("function waitForPageApplied")
        page_end = drag_script.index("function endDrag", page_start)
        page_slice = drag_script[page_start:page_end]
        self.assertIn("setTimeout", page_slice)
        self.assertNotIn("requestAnimationFrame", page_slice)
        self.assertIn(".tp-page-title", page_slice)
        self.assertIn("data-test-script-state", page_slice)
        self.assertIn("data-stale", page_slice)
        self.assertIn("Most Demanded Skills", page_slice)

        nav_click_start = drag_script.index("const btn = e.target && e.target.closest ? e.target.closest(NAV_BTN_SEL)")
        nav_click_slice = drag_script[nav_click_start:]
        self.assertNotIn("startViewTransition", nav_click_slice)
        self.assertNotIn("startRadialSpill", nav_click_slice)

    def test_audit_bug_regressions(self):
        """Verify regressions for theme cleanup, rapid nav cancel, donut contrast, disconnected state, afterplot, and initial reveal."""
        import inspect

        from frontend.app import render_disconnected_state

        drag_script = get_toggle_drag_script()
        cleanup_start = drag_script.index("function scheduleThemeInlineCleanup")
        cleanup_end = drag_script.index("function emitOriginRipple", cleanup_start)
        cleanup_slice = drag_script[cleanup_start:cleanup_end]
        timeout_branch = cleanup_slice[cleanup_slice.index("now - startAt >= 4000"):]
        self.assertNotIn("clearInlineVars()", timeout_branch)

        self.assertIn("pendingNavTitle", drag_script)
        nav_click_start = drag_script.index("const btn = e.target && e.target.closest ? e.target.closest(NAV_BTN_SEL)")
        nav_click_slice = drag_script[nav_click_start:]
        same_tab_slice = nav_click_slice[
            nav_click_slice.index("if (targetTitle === currentTitle)"):
            nav_click_slice.index("const rect = btn.getBoundingClientRect()")
        ]
        self.assertIn("clearTimeout(navPollTimer)", same_tab_slice)

        self.assertIn("DONUT_NON_REMOTE", LIGHT_THEME)
        self.assertIn("DONUT_NON_REMOTE", DARK_THEME)
        self.assertNotEqual(LIGHT_THEME["DONUT_NON_REMOTE"], LIGHT_THEME["CHART_BAR_PRIMARY"])
        self.assertNotEqual(DARK_THEME["DONUT_NON_REMOTE"], DARK_THEME["BORDER_DEFAULT"])
        self.assertIn("rgb(39, 39, 43)", drag_script)

        page_start = drag_script.index("function waitForPageApplied")
        page_end = drag_script.index("function endDrag", page_start)
        page_slice = drag_script[page_start:page_end]
        self.assertIn(".tp-disconnected-state", page_slice)
        self.assertIn('[data-testid="stAlert"]', page_slice)

        entrance_script = get_entrance_animation_script()
        self.assertIn("plotly_afterplot", entrance_script)
        self.assertIn("const isInitialLoad = lastPage === \"\";", entrance_script)
        self.assertIn("isInitialLoad ? performance.now() + 900 : 0", entrance_script)

        disconnected_src = inspect.getsource(render_disconnected_state)
        self.assertIn("tp-disconnected-state", disconnected_src)
        self.assertIn("var(--tp-bg-card)", disconnected_src)

    def test_text_tokens_meet_wcag_aa_contrast(self):
        """Small text must reach 4.5:1 on every surface, and white on filled links."""

        def luminance(hex_color):
            channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def contrast(a, b):
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        for theme in (LIGHT_THEME, DARK_THEME):
            for text in ("TEXT_PRIMARY", "TEXT_BODY", "TEXT_SECONDARY", "TEXT_MUTED", "ACCENT_PRIMARY_DARK"):
                for surface in ("BG_APP", "BG_CARD", "BG_SUBTLE"):
                    self.assertGreaterEqual(contrast(theme[text], theme[surface]), 4.5, (text, surface))
            self.assertGreaterEqual(contrast("#FFFFFF", theme["ACCENT_FILL"]), 4.5)

    @patch("streamlit.markdown")
    def test_headers_are_exposed_as_headings(self, mock_markdown):
        """Page and section titles are real headings for screen readers."""
        render_page_header("Market Overview")
        self.assertIn('role="heading" aria-level="1"', mock_markdown.call_args_list[0][0][0])
        mock_markdown.reset_mock()
        render_section_header("Top Titles")
        self.assertIn('role="heading" aria-level="2"', mock_markdown.call_args[0][0])

    @patch("frontend.app.st.empty")
    @patch("frontend.app.st.container")
    def test_page_slot_empties_every_other_page(self, mock_container, mock_empty):
        """Only the selected page keeps a container, so old content cannot linger."""
        from frontend.app import NAVIGATION_PAGES, page_slot

        self.assertIs(page_slot("Job Explorer"), mock_container.return_value)
        mock_container.assert_called_once_with(key="tp_page_job_explorer")
        self.assertEqual(mock_empty.call_count, len(NAVIGATION_PAGES) - 1)

    def test_link_button_high_contrast_css_rule(self):
        """Verify stLinkButton and child selectors force crisp white text on accent background."""
        static_css = get_static_css()
        self.assertIn('a[data-testid="stLinkButton"] *', static_css)
        link_slice = static_css[static_css.index('a[data-testid="stLinkButton"] *'):]
        block_end = link_slice.index("}")
        self.assertIn("color: #FFFFFF !important;", link_slice[:block_end])


if __name__ == "__main__":
    unittest.main()
