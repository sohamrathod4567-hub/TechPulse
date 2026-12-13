"""
Centralized Design Tokens and Global CSS for TechPulse Dashboard.

Provides dual Light and Dark Swiss / Vercel Monochrome editorial themes:
- Light: Crisp off-white paper canvas (#FAFAFA), white surfaces (#FFFFFF), obsidian ink (#111111)
- Dark: Deep obsidian canvas (#09090B), elevated zinc surfaces (#111113), crisp ink (#FAFAFA)
- Ultra-thin 1px hairline borders and flat architectural elevation
- Disciplined single cobalt accent (#2563EB light / #3B82F6 dark) for focal telemetry
- InterVariable sans-serif + IBM Plex Mono numerals with consistent slashed zeros
- Zero-emoji policy
"""

from __future__ import annotations

from typing import Any, Dict, Optional

# ---------------------------------------------------------------------------
# Dual Theme Token Palettes (Swiss / Vercel Monochrome)
# ---------------------------------------------------------------------------

THEME_SESSION_KEY = "theme_mode"
VALID_THEMES = ("light", "dark")

LIGHT_THEME: Dict[str, str] = {
    "BG_APP": "#FAFAFA",
    "BG_CARD": "#FFFFFF",
    "BG_SUBTLE": "#F4F4F5",
    "TEXT_PRIMARY": "#111111",
    "TEXT_BODY": "#27272A",
    "TEXT_SECONDARY": "#52525B",
    "TEXT_MUTED": "#71717A",
    "BORDER_DEFAULT": "#E4E4E7",
    "BORDER_STRONG": "#D4D4D8",
    "INK_BLACK": "#111111",
    "INK_ON_PRIMARY": "#FFFFFF",
    "ACCENT_PRIMARY": "#2563EB",
    "ACCENT_PRIMARY_DARK": "#1D4ED8",
    "ACCENT_PRIMARY_SOFT": "#EFF6FF",
    "ACCENT_PRIMARY_BORDER": "#BFDBFE",
    "ACCENT_SECONDARY": "#52525B",
    "ACCENT_SECONDARY_DARK": "#27272A",
    "SUCCESS": "#16A34A",
    "SUCCESS_TEXT": "#15803D",
    "SUCCESS_BODY": "#166534",
    "SUCCESS_SOFT": "#F0FDF4",
    "SUCCESS_BORDER": "#BBF7D0",
    "WARNING": "#D97706",
    "WARNING_TEXT": "#B45309",
    "WARNING_SOFT": "#FFFBEB",
    "WARNING_BORDER": "#FDE68A",
    "DANGER": "#DC2626",
    "DANGER_TEXT": "#B91C1C",
    "DANGER_BODY": "#991B1B",
    "DANGER_SOFT": "#FEF2F2",
    "DANGER_BORDER": "#FECACA",
    "CHART_BAR_PRIMARY": "#18181B",
    "CHART_BAR_MUTED": "#A1A1AA",
    "CHART_BAR_MUTED_LIGHT": "#D4D4D8",
    "DONUT_TEXT": "#FFFFFF",
    "DONUT_BG_BORDER": "#FAFAFA",
    "FOCUS_RING": "rgba(17, 17, 17, 0.08)",
    "COLOR_SCHEME": "light",
}

DARK_THEME: Dict[str, str] = {
    "BG_APP": "#09090B",
    "BG_CARD": "#111113",
    "BG_SUBTLE": "#18181B",
    "TEXT_PRIMARY": "#FAFAFA",
    "TEXT_BODY": "#D4D4D8",
    "TEXT_SECONDARY": "#A1A1AA",
    "TEXT_MUTED": "#71717A",
    "BORDER_DEFAULT": "#27272A",
    "BORDER_STRONG": "#3F3F46",
    "INK_BLACK": "#FAFAFA",
    "INK_ON_PRIMARY": "#09090B",
    "ACCENT_PRIMARY": "#3B82F6",
    "ACCENT_PRIMARY_DARK": "#60A5FA",
    "ACCENT_PRIMARY_SOFT": "rgba(59, 130, 246, 0.14)",
    "ACCENT_PRIMARY_BORDER": "rgba(59, 130, 246, 0.36)",
    "ACCENT_SECONDARY": "#A1A1AA",
    "ACCENT_SECONDARY_DARK": "#E4E4E7",
    "SUCCESS": "#22C55E",
    "SUCCESS_TEXT": "#4ADE80",
    "SUCCESS_BODY": "#86EFAC",
    "SUCCESS_SOFT": "rgba(34, 197, 94, 0.12)",
    "SUCCESS_BORDER": "rgba(34, 197, 94, 0.32)",
    "WARNING": "#F59E0B",
    "WARNING_TEXT": "#FBBF24",
    "WARNING_SOFT": "rgba(245, 158, 11, 0.12)",
    "WARNING_BORDER": "rgba(245, 158, 11, 0.32)",
    "DANGER": "#EF4444",
    "DANGER_TEXT": "#F87171",
    "DANGER_BODY": "#FCA5A5",
    "DANGER_SOFT": "rgba(239, 68, 68, 0.12)",
    "DANGER_BORDER": "rgba(239, 68, 68, 0.32)",
    "CHART_BAR_PRIMARY": "#E4E4E7",
    "CHART_BAR_MUTED": "#52525B",
    "CHART_BAR_MUTED_LIGHT": "#3F3F46",
    "DONUT_TEXT": "#FFFFFF",
    "DONUT_BG_BORDER": "#09090B",
    "FOCUS_RING": "rgba(250, 250, 250, 0.14)",
    "COLOR_SCHEME": "dark",
}

# ---------------------------------------------------------------------------
# Backwards-Compatible Default (Light) Module-Level Tokens
# ---------------------------------------------------------------------------

BG_APP = LIGHT_THEME["BG_APP"]
BG_CARD = LIGHT_THEME["BG_CARD"]
BG_SUBTLE = LIGHT_THEME["BG_SUBTLE"]

TEXT_PRIMARY = LIGHT_THEME["TEXT_PRIMARY"]
TEXT_BODY = LIGHT_THEME["TEXT_BODY"]
TEXT_SECONDARY = LIGHT_THEME["TEXT_SECONDARY"]
TEXT_MUTED = LIGHT_THEME["TEXT_MUTED"]

BORDER_DEFAULT = LIGHT_THEME["BORDER_DEFAULT"]
BORDER_STRONG = LIGHT_THEME["BORDER_STRONG"]

INK_BLACK = LIGHT_THEME["INK_BLACK"]
ACCENT_PRIMARY = LIGHT_THEME["ACCENT_PRIMARY"]
ACCENT_PRIMARY_DARK = LIGHT_THEME["ACCENT_PRIMARY_DARK"]
ACCENT_PRIMARY_SOFT = LIGHT_THEME["ACCENT_PRIMARY_SOFT"]
ACCENT_PRIMARY_BORDER = LIGHT_THEME["ACCENT_PRIMARY_BORDER"]

ACCENT_SECONDARY = LIGHT_THEME["ACCENT_SECONDARY"]
ACCENT_SECONDARY_DARK = LIGHT_THEME["ACCENT_SECONDARY_DARK"]

SUCCESS = LIGHT_THEME["SUCCESS"]
SUCCESS_TEXT = LIGHT_THEME["SUCCESS_TEXT"]
SUCCESS_BODY = LIGHT_THEME["SUCCESS_BODY"]
SUCCESS_SOFT = LIGHT_THEME["SUCCESS_SOFT"]
SUCCESS_BORDER = LIGHT_THEME["SUCCESS_BORDER"]

WARNING = LIGHT_THEME["WARNING"]
WARNING_TEXT = LIGHT_THEME["WARNING_TEXT"]
WARNING_SOFT = LIGHT_THEME["WARNING_SOFT"]
WARNING_BORDER = LIGHT_THEME["WARNING_BORDER"]

DANGER = LIGHT_THEME["DANGER"]
DANGER_TEXT = LIGHT_THEME["DANGER_TEXT"]
DANGER_BODY = LIGHT_THEME["DANGER_BODY"]
DANGER_SOFT = LIGHT_THEME["DANGER_SOFT"]
DANGER_BORDER = LIGHT_THEME["DANGER_BORDER"]

# Chart-specific tokens (transparent plot on clean canvas + monochrome/cobalt series)
CHART_BG_COLOR = "rgba(0,0,0,0)"
PLOT_BG_COLOR = "rgba(0,0,0,0)"
CHART_GRID_COLOR = BORDER_DEFAULT
CHART_BAR_PRIMARY = LIGHT_THEME["CHART_BAR_PRIMARY"]
CHART_BAR_MUTED = LIGHT_THEME["CHART_BAR_MUTED"]
CHART_BAR_MUTED_LIGHT = LIGHT_THEME["CHART_BAR_MUTED_LIGHT"]

# ---------------------------------------------------------------------------
# Typography Tokens
# ---------------------------------------------------------------------------

FONT_FAMILY = (
    '"InterVariable", "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
)
FONT_MONO = '"IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

FONT_SIZE_XS = "0.75rem"
FONT_SIZE_SM = "0.8125rem"
FONT_SIZE_BASE = "0.875rem"
FONT_SIZE_LG = "1.0rem"
FONT_SIZE_XL = "1.25rem"
FONT_SIZE_KPI = "1.85rem"

# ---------------------------------------------------------------------------
# Spacing, Radius, and Surface Tokens
# ---------------------------------------------------------------------------

SPACE_XS = "4px"
SPACE_SM = "8px"
SPACE_MD = "16px"
SPACE_LG = "24px"
SPACE_XL = "32px"

RADIUS_SM = "4px"
RADIUS_MD = "6px"
RADIUS_LG = "8px"
RADIUS_XL = "10px"
RADIUS_PILL = "999px"

CARD_SHADOW = "none"
CARD_SHADOW_ELEVATED = "0 1px 2px rgba(17, 17, 17, 0.04)"
CARD_BORDER = f"1px solid {BORDER_DEFAULT}"
CARD_PADDING = "16px 20px"


# ---------------------------------------------------------------------------
# Runtime Theme State Helpers
# ---------------------------------------------------------------------------


def get_active_theme() -> str:
    """Return active theme mode ('light' or 'dark') from Streamlit session state."""
    try:
        import streamlit as st

        mode = st.session_state.get(THEME_SESSION_KEY, "light")
        return mode if mode in VALID_THEMES else "light"
    except Exception:
        return "light"


def set_active_theme(mode: str) -> str:
    """Persist a validated theme mode ('light' or 'dark') in session state."""
    normalized = mode if mode in VALID_THEMES else "light"
    try:
        import streamlit as st

        st.session_state[THEME_SESSION_KEY] = normalized
    except Exception:
        pass
    return normalized


def get_theme_tokens(mode: Optional[str] = None) -> Dict[str, str]:
    """Return the active theme token dictionary for light or dark mode."""
    resolved = mode if mode in VALID_THEMES else get_active_theme()
    return DARK_THEME if resolved == "dark" else LIGHT_THEME


# ---------------------------------------------------------------------------
# Chart Layout Helper
# ---------------------------------------------------------------------------


def get_base_chart_layout(
    *,
    height: int = 340,
    margin: Dict[str, int] | None = None,
    theme_mode: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Return base Plotly layout dictionary aligned with active Swiss Monochrome tokens.
    """
    t = get_theme_tokens(theme_mode)
    return {
        "paper_bgcolor": CHART_BG_COLOR,
        "plot_bgcolor": PLOT_BG_COLOR,
        "height": height,
        "margin": margin or {"l": 8, "r": 24, "t": 12, "b": 16},
        "font": {"color": t["TEXT_PRIMARY"], "family": FONT_FAMILY},
        "hoverlabel": {
            "bgcolor": t["BG_CARD"],
            "bordercolor": t["BORDER_STRONG"],
            "font": {"color": t["TEXT_PRIMARY"], "size": 12, "family": FONT_FAMILY},
        },
    }


# ---------------------------------------------------------------------------
# Theme Slider SVG Vectors & Global CSS Generator
# ---------------------------------------------------------------------------

_TOGGLE_SUN_ACTIVE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<circle cx="12" cy="12" r="4.2" fill="#FBBF24" stroke="#D97706" stroke-width="1.8"/>'
    '<path d="M12 2.2v2.1M12 19.7v2.1M4.93 4.93l1.48 1.48M17.59 17.59l1.48 1.48'
    'M2.2 12h2.1M19.7 12h2.1M4.93 19.07l1.48-1.48M17.59 6.41l1.48-1.48" '
    'stroke="#D97706" stroke-width="2" stroke-linecap="round"/>'
    "</svg>"
)

_TOGGLE_MOON_HINT_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<path d="M20.2 13.6A8.2 8.2 0 0 1 10.4 3.8a7.4 7.4 0 1 0 9.8 9.8Z" '
    'stroke="#71717A" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M18.2 5.2v2.4M17 6.4h2.4" stroke="#71717A" stroke-width="1.7" stroke-linecap="round"/>'
    "</svg>"
)

_TOGGLE_MOON_ACTIVE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<path d="M20.2 13.6A8.2 8.2 0 0 1 10.4 3.8a7.4 7.4 0 1 0 9.8 9.8Z" '
    'fill="#60A5FA" stroke="#E0F2FE" stroke-width="1.5" stroke-linejoin="round"/>'
    '<path d="M18.2 4.8v2.8M16.8 6.2h2.8" stroke="#E0F2FE" stroke-width="1.6" stroke-linecap="round"/>'
    "</svg>"
)

_TOGGLE_STARS_TRACK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<path d="M8.5 5.5L9.3 8.2L12 9L9.3 9.8L8.5 12.5L7.7 9.8L5 9L7.7 8.2Z" fill="#93C5FD"/>'
    '<circle cx="16.5" cy="7.5" r="1.15" fill="#E0F2FE" opacity="0.85"/>'
    '<circle cx="14" cy="16.5" r="1.4" fill="#60A5FA" opacity="0.9"/>'
    '<circle cx="7" cy="18" r="0.9" fill="#E0F2FE" opacity="0.65"/>'
    "</svg>"
)


def _svg_data_uri(svg: str) -> str:
    """Encode inline SVG markup into a CSS url(...) data URI."""
    from urllib.parse import quote

    return f'url("data:image/svg+xml,{quote(svg.strip(), safe="")}")'


def get_theme_vars_css(theme_mode: Optional[str] = None) -> str:
    """
    Build the lightweight CSS custom-property (<style id="tp-theme-vars">) block.

    Only this small token map updates on theme switches so the main static
    stylesheet and Google Fonts remain untouched in the DOM, enabling smooth
    CSS transitions across all surfaces without font or layout jumps.
    """
    resolved = theme_mode if theme_mode in VALID_THEMES else get_active_theme()
    t = get_theme_tokens(resolved)
    df_filter = "invert(0.93) hue-rotate(180deg) contrast(0.95)" if resolved == "dark" else "none"

    return f"""
        <style>
            :root {{
                color-scheme: {t["COLOR_SCHEME"]};
                --tp-bg-app: {t["BG_APP"]};
                --tp-bg-card: {t["BG_CARD"]};
                --tp-bg-subtle: {t["BG_SUBTLE"]};
                --tp-text-primary: {t["TEXT_PRIMARY"]};
                --tp-text-body: {t["TEXT_BODY"]};
                --tp-text-secondary: {t["TEXT_SECONDARY"]};
                --tp-text-muted: {t["TEXT_MUTED"]};
                --tp-border-default: {t["BORDER_DEFAULT"]};
                --tp-border-strong: {t["BORDER_STRONG"]};
                --tp-ink-black: {t["INK_BLACK"]};
                --tp-ink-on-primary: {t["INK_ON_PRIMARY"]};
                --tp-accent-primary: {t["ACCENT_PRIMARY"]};
                --tp-accent-primary-dark: {t["ACCENT_PRIMARY_DARK"]};
                --tp-accent-primary-soft: {t["ACCENT_PRIMARY_SOFT"]};
                --tp-accent-primary-border: {t["ACCENT_PRIMARY_BORDER"]};
                --tp-success: {t["SUCCESS"]};
                --tp-success-text: {t["SUCCESS_TEXT"]};
                --tp-success-soft: {t["SUCCESS_SOFT"]};
                --tp-success-border: {t["SUCCESS_BORDER"]};
                --tp-warning: {t["WARNING"]};
                --tp-warning-text: {t["WARNING_TEXT"]};
                --tp-warning-soft: {t["WARNING_SOFT"]};
                --tp-warning-border: {t["WARNING_BORDER"]};
                --tp-danger: {t["DANGER"]};
                --tp-danger-text: {t["DANGER_TEXT"]};
                --tp-danger-body: {t["DANGER_BODY"]};
                --tp-danger-soft: {t["DANGER_SOFT"]};
                --tp-danger-border: {t["DANGER_BORDER"]};
                --tp-focus-ring: {t["FOCUS_RING"]};
                --tp-df-canvas-filter: {df_filter};
            }}
        </style>
    """


def get_static_css() -> str:
    """
    Build the invariant structural CSS stylesheet backed by --tp-* CSS variables.

    Because this block is identical in both Light and Dark mode, Streamlit never
    re-parses fonts or tears down active CSS transitions when toggling themes.
    """
    sun_active_uri = _svg_data_uri(_TOGGLE_SUN_ACTIVE_SVG)
    moon_hint_uri = _svg_data_uri(_TOGGLE_MOON_HINT_SVG)
    moon_active_uri = _svg_data_uri(_TOGGLE_MOON_ACTIVE_SVG)
    stars_track_uri = _svg_data_uri(_TOGGLE_STARS_TRACK_SVG)

    return f"""
        <style>
            @import url('https://rsms.me/inter/inter.css');
            @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&display=swap');

            /* Suppress jarring Streamlit stale opacity blink & rerun status flicker */
            [data-stale="true"] {{
                opacity: 1 !important;
            }}
            div[data-testid="stStatusWidget"] {{
                opacity: 0 !important;
                pointer-events: none !important;
            }}

            /* Global canvas and slashed-zero typography */
            html, body, .stApp, .stMarkdown, p, span, div, h1, h2, h3, h4,
            button, input, select, textarea, canvas,
            div[data-testid="stPlotlyChart"] svg text,
            div[data-testid="stPlotlyChart"] svg tspan {{
                font-variant-numeric: slashed-zero;
                font-feature-settings: "zero" 1;
            }}
            html, body, .stApp, .stMarkdown, button, input, select, textarea {{
                font-family: {FONT_FAMILY} !important;
            }}
            [data-testid="stIconMaterial"],
            .material-symbols-rounded,
            .material-icons {{
                font-variant-numeric: normal !important;
                font-feature-settings: "liga" 1 !important;
            }}
            html, body,
            .stApp,
            [data-testid="stAppViewContainer"],
            [data-testid="stMain"] {{
                background-color: var(--tp-bg-app) !important;
                color: var(--tp-text-primary) !important;
                -webkit-font-smoothing: antialiased;
                -moz-osx-font-smoothing: grayscale;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), color 0.32s ease !important;
            }}
            .stMarkdown p,
            .stMarkdown li,
            [data-testid="stMarkdownContainer"] p,
            [data-testid="stMarkdownContainer"] li {{
                color: var(--tp-text-body);
                transition: color 0.32s ease;
            }}

            /* Completely remove Streamlit chrome and sidebar rail */
            #MainMenu,
            footer,
            div[data-testid="stDecoration"],
            div[data-testid="stAppDeployButton"],
            [data-testid="stToolbarActions"],
            section[data-testid="stSidebar"],
            div[data-testid="stSidebarCollapsedControl"],
            button[data-testid="stExpandSidebarButton"] {{
                display: none !important;
            }}
            header[data-testid="stHeader"] {{
                display: none !important;
                height: 0 !important;
            }}

            /* Main content container width and architectural padding */
            .block-container {{
                padding-top: 1.25rem;
                padding-bottom: 3.5rem;
                padding-left: 2.5rem;
                padding-right: 2.5rem;
                max-width: 1280px;
            }}

            /* Headings */
            h1, h2, h3, h4 {{
                color: var(--tp-text-primary) !important;
                font-weight: 600 !important;
                letter-spacing: -0.025em !important;
                transition: color 0.32s ease !important;
            }}

            /* Top Navigation Header Bar Container & Buttons */
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) {{
                align-items: center !important;
                border-bottom: 1px solid var(--tp-border-default);
                padding-bottom: 8px;
                margin-bottom: 22px;
                transition: border-color 0.35s ease;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) [data-testid="stMarkdown"],
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) [data-testid="stMarkdownContainer"],
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) [data-testid="stMarkdownContainer"] > p {{
                margin-bottom: 0 !important;
            }}
            div[class*="st-key-nav_btn_"] {{
                display: flex;
                justify-content: center;
            }}
            div[class*="st-key-nav_btn_"] .stButton button,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"],
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"] {{
                background-color: transparent !important;
                border-top: none !important;
                border-left: none !important;
                border-right: none !important;
                border-bottom: 2px solid transparent !important;
                border-radius: 0 !important;
                padding: 0.55rem 0.25rem !important;
                font-size: 0.85rem !important;
                box-shadow: none !important;
                min-height: 0 !important;
                white-space: nowrap !important;
                transition: color 0.3s ease, border-color 0.3s ease !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"],
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"] {{
                color: var(--tp-text-muted) !important;
                font-weight: 500 !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"]:hover,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"]:hover {{
                color: var(--tp-text-primary) !important;
                background-color: transparent !important;
                border-bottom-color: var(--tp-border-strong) !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"],
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"] {{
                color: var(--tp-text-primary) !important;
                font-weight: 600 !important;
                border-bottom: 2px solid var(--tp-ink-black) !important;
                background-color: transparent !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"]:hover,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"]:hover {{
                color: var(--tp-ink-black) !important;
                background-color: transparent !important;
            }}

            /* Fancy Celestial Theme Slider Toggle */
            div[class*="st-key-_theme_toggle_switch"] {{
                display: flex !important;
                justify-content: flex-end !important;
                align-items: center !important;
                width: 100% !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] [data-testid="stCheckbox"] {{
                margin: 0 !important;
                padding: 0 !important;
                min-height: 0 !important;
                display: flex !important;
                justify-content: flex-end !important;
                align-items: center !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label {{
                position: relative !important;
                display: inline-flex !important;
                align-items: center !important;
                gap: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                cursor: pointer !important;
                user-select: none !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span:first-child {{
                position: absolute !important;
                inset: 0 !important;
                width: 100% !important;
                height: 100% !important;
                margin: 0 !important;
                padding: 0 !important;
                clip: auto !important;
                clip-path: none !important;
                opacity: 0 !important;
                z-index: 5 !important;
                cursor: pointer !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span:first-child input {{
                width: 100% !important;
                height: 100% !important;
                margin: 0 !important;
                cursor: pointer !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] div[data-testid="stWidgetLabel"] {{
                position: absolute !important;
                width: 1px !important;
                height: 1px !important;
                padding: 0 !important;
                margin: -1px !important;
                overflow: hidden !important;
                clip-path: inset(50%) !important;
                white-space: nowrap !important;
                border: 0 !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span + div {{
                position: relative !important;
                box-sizing: border-box !important;
                width: 64px !important;
                height: 30px !important;
                padding: 0 3px !important;
                margin: 0 !important;
                border-radius: {RADIUS_PILL} !important;
                display: flex !important;
                align-items: center !important;
                overflow: hidden !important;
                background: linear-gradient(135deg, #E8EFFA 0%, #F4F4F5 100%) !important;
                border: 1px solid var(--tp-border-strong) !important;
                box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.09), 0 1px 2px rgba(15, 23, 42, 0.04) !important;
                transition: background 0.36s ease, border-color 0.28s ease, box-shadow 0.28s ease !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span + div::before {{
                content: "" !important;
                position: absolute !important;
                left: 6px !important;
                top: 50% !important;
                width: 22px !important;
                height: 22px !important;
                transform: translateY(-50%) scale(0.85) !important;
                background-color: transparent !important;
                background-image: radial-gradient(circle, rgba(245, 158, 11, 0.26) 0%, rgba(245, 158, 11, 0) 72%) !important;
                background-size: cover !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                opacity: 0.9 !important;
                pointer-events: none !important;
                z-index: 1 !important;
                transition: opacity 0.32s ease, transform 0.36s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span + div::after {{
                content: "" !important;
                position: absolute !important;
                right: 8px !important;
                top: 50% !important;
                width: 14px !important;
                height: 14px !important;
                transform: translateY(-50%) scale(1) !important;
                background-color: transparent !important;
                background-image: {moon_hint_uri} !important;
                background-size: contain !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                opacity: 0.72 !important;
                pointer-events: none !important;
                z-index: 1 !important;
                transition: opacity 0.28s ease, transform 0.34s ease !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span + div > div {{
                position: relative !important;
                z-index: 2 !important;
                box-sizing: border-box !important;
                width: 22px !important;
                height: 22px !important;
                margin: 0 !important;
                border-radius: {RADIUS_PILL} !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                background: linear-gradient(145deg, #FFFFFF 0%, #FFFBEB 100%) !important;
                box-shadow: 0 2px 5px rgba(15, 23, 42, 0.16), 0 0 0 1px rgba(217, 119, 6, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
                transform: translateX(0px) !important;
                transition: transform 0.38s cubic-bezier(0.34, 1.48, 0.64, 1), width 0.16s ease, background 0.36s ease, box-shadow 0.36s ease !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span + div > div::before {{
                content: "" !important;
                width: 14px !important;
                height: 14px !important;
                display: block !important;
                background-image: {sun_active_uri} !important;
                background-size: contain !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                transition: transform 0.38s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div {{
                background: linear-gradient(135deg, #090D16 0%, #172033 100%) !important;
                border-color: #3F3F46 !important;
                box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.65), 0 1px 2px rgba(0, 0, 0, 0.35) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div::before {{
                left: 7px !important;
                width: 18px !important;
                height: 18px !important;
                background-color: transparent !important;
                background-image: {stars_track_uri} !important;
                background-size: contain !important;
                background-repeat: no-repeat !important;
                background-position: center !important;
                transform: translateY(-50%) scale(1) !important;
                opacity: 0.92 !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div::after {{
                right: 4px !important;
                width: 24px !important;
                height: 24px !important;
                background-color: transparent !important;
                background-image: radial-gradient(circle, rgba(59, 130, 246, 0.34) 0%, rgba(59, 130, 246, 0) 72%) !important;
                background-size: cover !important;
                opacity: 1 !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div > div {{
                transform: translateX(34px) !important;
                background: linear-gradient(145deg, #27272A 0%, #111827 100%) !important;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.72), 0 0 10px rgba(59, 130, 246, 0.34), 0 0 0 1px rgba(147, 197, 253, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.14) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div > div::before {{
                background-image: {moon_active_uri} !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:hover > span + div {{
                border-color: var(--tp-accent-primary) !important;
                box-shadow: inset 0 1px 2px rgba(15, 23, 42, 0.1), 0 0 0 3px var(--tp-accent-primary-soft) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:hover > span + div > div::before {{
                transform: rotate(22deg) scale(1.06) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked):hover > span + div {{
                border-color: var(--tp-accent-primary) !important;
                box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.7), 0 0 0 3px var(--tp-accent-primary-soft) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked):hover > span + div > div::before {{
                transform: rotate(-12deg) scale(1.06) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:active > span + div > div {{
                width: 25px !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked):active > span + div > div {{
                transform: translateX(31px) !important;
                width: 25px !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:focus-visible) > span + div {{
                border-color: var(--tp-accent-primary) !important;
                box-shadow: 0 0 0 3px var(--tp-accent-primary-soft) !important;
            }}

            /* Main area buttons (Monochrome high-craft controls; support tooltip wrappers) */
            .stButton button {{
                white-space: nowrap;
                min-height: 36px;
                font-size: 0.825rem;
                border-radius: {RADIUS_MD};
                box-shadow: none !important;
            }}
            .stButton button[kind="secondary"],
            .stButton button[data-testid="stBaseButton-secondary"] {{
                background-color: var(--tp-bg-card) !important;
                color: var(--tp-text-primary) !important;
                border: 1px solid var(--tp-border-default) !important;
                font-weight: 500;
                transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.32s ease, color 0.3s ease !important;
            }}
            .stButton button[kind="secondary"]:hover,
            .stButton button[data-testid="stBaseButton-secondary"]:hover {{
                background-color: var(--tp-bg-subtle) !important;
                border-color: var(--tp-border-strong) !important;
                color: var(--tp-text-primary) !important;
            }}
            .stButton button[kind="primary"],
            .stButton button[data-testid="stBaseButton-primary"] {{
                background-color: var(--tp-ink-black) !important;
                color: var(--tp-ink-on-primary) !important;
                border: 1px solid var(--tp-ink-black) !important;
                font-weight: 500;
                transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.32s ease, color 0.3s ease, opacity 0.16s ease !important;
            }}
            .stButton button[kind="primary"]:hover,
            .stButton button[data-testid="stBaseButton-primary"]:hover {{
                opacity: 0.88;
                color: var(--tp-ink-on-primary) !important;
            }}
            .stButton button:disabled {{
                opacity: 0.45 !important;
                color: var(--tp-text-muted) !important;
                background-color: var(--tp-bg-subtle) !important;
                border-color: var(--tp-border-default) !important;
            }}
            a[data-testid="stLinkButton"] {{
                border-radius: {RADIUS_MD} !important;
                background-color: var(--tp-ink-black) !important;
                border-color: var(--tp-ink-black) !important;
                color: var(--tp-ink-on-primary) !important;
                font-weight: 500 !important;
                font-size: 0.84rem !important;
                transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.32s ease, color 0.3s ease !important;
            }}

            /* Plotly charts sit directly on the editorial grid with zero nested frames */
            div[data-testid="stPlotlyChart"] {{
                background-color: transparent !important;
                border: none !important;
                border-radius: 0 !important;
                padding: 0 !important;
                box-shadow: none !important;
            }}
            div[data-testid="stPlotlyChart"] svg.main-svg text,
            div[data-testid="stPlotlyChart"] svg.main-svg path,
            div[data-testid="stPlotlyChart"] svg.main-svg rect,
            div[data-testid="stPlotlyChart"] svg.main-svg line {{
                transition: fill 0.35s ease, stroke 0.35s ease !important;
            }}
            div[data-testid="stPlotlyChart"] svg text,
            div[data-testid="stPlotlyChart"] svg tspan {{
                font-variant-numeric: slashed-zero !important;
                font-feature-settings: "zero" 1 !important;
            }}

            /* Bordered containers (reserved for structured filter bars & summary rail) */
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: var(--tp-bg-card) !important;
                border-color: var(--tp-border-default) !important;
                border-radius: {RADIUS_LG} !important;
                box-shadow: none !important;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease !important;
            }}

            /* Native Streamlit metric cards fallback */
            div[data-testid="stMetric"] {{
                background-color: var(--tp-bg-card);
                border: 1px solid var(--tp-border-default);
                border-radius: {RADIUS_LG};
                padding: 14px 18px;
                box-shadow: none;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease;
            }}

            /* Inputs, Selectboxes & Popovers (React Aria + BaseWeb) */
            div[data-testid="stTextInput"] label,
            div[data-testid="stSelectbox"] label {{
                font-size: 0.74rem !important;
                font-weight: 600 !important;
                color: var(--tp-text-secondary) !important;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                transition: color 0.3s ease;
            }}
            div[data-testid="stTextInputRootElement"],
            div[data-testid="stSelectbox"] [role="group"],
            div[data-baseweb="select"] > div {{
                background-color: var(--tp-bg-card) !important;
                border-color: var(--tp-border-default) !important;
                border-radius: {RADIUS_MD} !important;
                transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease, box-shadow 0.2s ease !important;
            }}
            div[data-testid="stTextInputRootElement"]:focus-within,
            div[data-testid="stSelectbox"] [role="group"]:focus-within {{
                border-color: var(--tp-ink-black) !important;
                box-shadow: 0 0 0 2px var(--tp-focus-ring) !important;
            }}
            div[data-testid="stTextInput"] input,
            div[data-testid="stSelectbox"] input {{
                background-color: transparent !important;
                border: none !important;
                font-size: 0.85rem !important;
                color: var(--tp-text-primary) !important;
                transition: color 0.3s ease !important;
            }}
            div[data-testid="stTextInput"] input::placeholder,
            div[data-testid="stSelectbox"] input::placeholder {{
                color: var(--tp-text-muted) !important;
            }}
            div[data-testid="stSelectbox"] span,
            div[data-testid="stSelectbox"] svg,
            div[data-baseweb="select"] span,
            div[data-baseweb="select"] svg {{
                color: var(--tp-text-secondary) !important;
                fill: var(--tp-text-secondary) !important;
                transition: color 0.3s ease, fill 0.3s ease;
            }}
            div[data-testid="stSelectboxVirtualDropdown"],
            div[data-baseweb="popover"],
            div[data-baseweb="popover"] > div,
            ul[role="listbox"],
            div[role="listbox"],
            div[data-baseweb="menu"] {{
                background-color: var(--tp-bg-card) !important;
                border: 1px solid var(--tp-border-default) !important;
                border-radius: {RADIUS_MD} !important;
                color: var(--tp-text-primary) !important;
            }}
            li[role="option"],
            div[role="option"] {{
                background-color: var(--tp-bg-card) !important;
                color: var(--tp-text-primary) !important;
            }}
            li[role="option"]:hover,
            li[role="option"][aria-selected="true"],
            div[role="option"]:hover,
            div[role="option"][aria-selected="true"],
            div[role="option"][data-focused="true"] {{
                background-color: var(--tp-bg-subtle) !important;
                color: var(--tp-text-primary) !important;
            }}

            /* Alert & Spinner theming */
            div[data-testid="stAlert"] {{
                background-color: var(--tp-bg-subtle) !important;
                border: 1px solid var(--tp-border-default) !important;
                color: var(--tp-text-primary) !important;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, color 0.3s ease !important;
            }}
            div[data-testid="stAlert"] p {{
                color: var(--tp-text-body) !important;
                transition: color 0.3s ease !important;
            }}
            div[data-testid="stSpinner"] {{
                color: var(--tp-text-secondary) !important;
            }}

            /* DataFrames */
            div[data-testid="stDataFrame"] {{
                border: 1px solid var(--tp-border-default) !important;
                border-radius: {RADIUS_MD};
                overflow: hidden;
                background-color: var(--tp-bg-card) !important;
                font-family: {FONT_FAMILY} !important;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease !important;
            }}
            div[data-testid="stDataFrame"] canvas {{
                font-family: {FONT_FAMILY} !important;
                font-variant-numeric: tabular-nums slashed-zero !important;
                font-feature-settings: "zero" 1, "tnum" 1 !important;
                filter: var(--tp-df-canvas-filter);
                transition: filter 0.42s cubic-bezier(0.22, 1, 0.36, 1) !important;
            }}

            /* Subtle horizontal rule */
            hr {{
                border: none;
                border-top: 1px solid var(--tp-border-default);
                margin: 18px 0;
                transition: border-color 0.35s ease;
            }}

            /* Minimal Swiss Underline Tab Bar */
            div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
                gap: 24px;
                border-bottom: 1px solid var(--tp-border-default);
                transition: border-color 0.35s ease;
            }}
            div[data-testid="stTabs"] button[role="tab"] {{
                font-size: 0.85rem;
                font-weight: 500;
                color: var(--tp-text-muted);
                padding: 0.5rem 0.1rem;
                background-color: transparent !important;
                transition: color 0.3s ease;
            }}
            div[data-testid="stTabs"] button[role="tab"]:hover {{
                color: var(--tp-text-primary);
            }}
            div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
                color: var(--tp-ink-black) !important;
                font-weight: 600;
            }}
            div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
                background-color: var(--tp-ink-black) !important;
                height: 2px !important;
                transition: background-color 0.35s ease;
            }}

            /* ---------------------------------------------------------------
               Reusable TechPulse Editorial Component Classes
               --------------------------------------------------------------- */

            .tp-topnav-bar {{
                border-bottom: 1px solid var(--tp-border-default);
                margin-bottom: 22px;
                padding-bottom: 2px;
                transition: border-color 0.35s ease;
            }}
            .tp-brand {{
                display: flex;
                align-items: center;
                gap: 9px;
                padding: 6px 0;
                white-space: nowrap;
            }}
            .tp-brand svg rect,
            .tp-brand svg path {{
                transition: fill 0.38s cubic-bezier(0.22, 1, 0.36, 1), stroke 0.38s cubic-bezier(0.22, 1, 0.36, 1);
            }}
            .tp-brand-name {{
                font-size: 0.96rem;
                font-weight: 700;
                color: var(--tp-text-primary);
                letter-spacing: -0.025em;
                transition: color 0.32s ease;
            }}
            .tp-brand-sep {{
                color: var(--tp-border-strong);
                font-size: 0.9rem;
                transition: color 0.32s ease;
            }}
            .tp-brand-sub {{
                font-size: 0.78rem;
                font-weight: 500;
                color: var(--tp-text-muted);
                transition: color 0.32s ease;
            }}
            .tp-status-pill {{
                display: inline-flex;
                align-items: center;
                justify-content: flex-end;
                gap: 7px;
                padding: 5px 10px;
                border-radius: {RADIUS_PILL};
                border: 1px solid var(--tp-border-default);
                background-color: var(--tp-bg-card);
                font-size: 0.72rem;
                font-weight: 500;
                color: var(--tp-text-secondary);
                white-space: nowrap;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, color 0.3s ease;
            }}
            .tp-page-header {{
                padding-bottom: 4px;
            }}
            .tp-page-eyebrow {{
                font-family: {FONT_MONO};
                font-size: 0.68rem;
                font-weight: 500;
                color: var(--tp-text-muted);
                text-transform: uppercase;
                letter-spacing: 0.08em;
                margin-bottom: 4px;
                transition: color 0.32s ease;
            }}
            .tp-page-title {{
                font-size: 1.75rem;
                font-weight: 700;
                color: var(--tp-text-primary);
                letter-spacing: -0.035em;
                line-height: 1.15;
                transition: color 0.32s ease;
            }}
            .tp-page-subtitle {{
                font-size: 0.88rem;
                color: var(--tp-text-secondary);
                margin-top: 5px;
                line-height: 1.45;
                transition: color 0.32s ease;
            }}
            .tp-page-divider {{
                border-bottom: 1px solid var(--tp-border-default);
                margin-top: 14px;
                margin-bottom: 22px;
                width: 100%;
                transition: border-color 0.35s ease;
            }}

            /* Hairline Editorial Metric Block */
            .tp-kpi-card {{
                background-color: var(--tp-bg-card);
                border: 1px solid var(--tp-border-default);
                border-radius: {RADIUS_MD};
                padding: 15px 18px;
                min-height: 100px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.32s ease, color 0.3s ease;
            }}
            .tp-kpi-card:hover {{
                border-color: var(--tp-border-strong);
            }}
            .tp-kpi-header {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
            }}
            .tp-kpi-label {{
                font-size: 0.7rem;
                font-weight: 600;
                color: var(--tp-text-muted);
                text-transform: uppercase;
                letter-spacing: 0.06em;
                transition: color 0.32s ease;
            }}
            .tp-kpi-value {{
                font-family: {FONT_MONO};
                font-size: 1.75rem;
                font-weight: 600;
                color: var(--tp-text-primary);
                letter-spacing: -0.03em;
                font-variant-numeric: tabular-nums slashed-zero !important;
                font-feature-settings: "zero" 1, "tnum" 1 !important;
                margin-top: 6px;
                line-height: 1.1;
                transition: color 0.32s ease;
            }}
            .tp-kpi-delta {{
                font-size: 0.76rem;
                font-weight: 500;
                color: var(--tp-text-secondary);
                margin-top: 6px;
                transition: color 0.32s ease;
            }}

            /* Borderless Editorial Section Headings */
            .tp-section-rule {{
                border-top: 1px solid var(--tp-border-default);
                padding-top: 14px;
                margin-bottom: 6px;
                transition: border-color 0.35s ease;
            }}
            .tp-section-title {{
                font-size: 0.98rem;
                font-weight: 600;
                color: var(--tp-text-primary);
                letter-spacing: -0.015em;
                margin-bottom: 2px;
                transition: color 0.32s ease;
            }}
            .tp-section-subtitle {{
                font-size: 0.8rem;
                color: var(--tp-text-muted);
                line-height: 1.4;
                margin-bottom: 12px;
                transition: color 0.32s ease;
            }}

            /* Notice / Info Card */
            .tp-info-card {{
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, color 0.3s ease;
            }}

            /* Hairline Editorial Job Row */
            .tp-job-row {{
                padding: 14px 4px 10px 4px;
            }}
            .tp-job-divider {{
                border-bottom: 1px solid var(--tp-border-default);
                margin-bottom: 4px;
                transition: border-color 0.35s ease;
            }}

            /* Respect OS reduced-motion preference */
            @media (prefers-reduced-motion: reduce) {{
                *, *::before, *::after {{
                    transition-duration: 0.01ms !important;
                }}
            }}

            /* Responsive Tablet & Mobile Adaptation */
            @media (max-width: 1024px) {{
                .block-container {{
                    padding-top: 1rem;
                    padding-left: 1.25rem;
                    padding-right: 1.25rem;
                }}
                .tp-brand-sub, .tp-brand-sep {{
                    display: none;
                }}
                div[data-testid="stHorizontalBlock"] {{
                    flex-wrap: wrap !important;
                    gap: 10px !important;
                }}
                div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                    min-width: 150px !important;
                    flex: 1 1 160px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"] {{
                    min-width: max-content !important;
                    flex: 1 1 auto !important;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding-top: 0.85rem;
                    padding-left: 0.9rem;
                    padding-right: 0.9rem;
                }}
            }}
        </style>
    """


def get_global_css(theme_mode: Optional[str] = None) -> str:
    """
    Build the complete global CSS stylesheet (static base + theme variables).

    Args:
        theme_mode: Optional explicit theme override ('light' or 'dark').

    Returns:
        str: Combined <style> blocks ready for st.markdown(..., unsafe_allow_html=True).
    """
    return f"{get_static_css()}\n{get_theme_vars_css(theme_mode)}"
