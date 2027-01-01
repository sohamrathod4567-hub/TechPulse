"""
Centralized Design Tokens and Global CSS for TechPulse Dashboard.

Provides dual Light and Dark Swiss / Editorial Monochrome themes:
- Light: Crisp off-white paper canvas (#FAFAFA), white surfaces (#FFFFFF), obsidian ink (#111111)
- Dark: Deep obsidian canvas (#09090B), elevated zinc surfaces (#111113), crisp ink (#FAFAFA)
- Ultra-thin 1px hairline borders and flat architectural elevation
- Disciplined single accent (#2563EB cobalt light / #C86446 terracotta-copper dark, #E8A086 soft highlight) for focal telemetry
- InterVariable sans-serif + IBM Plex Mono numerals with consistent slashed zeros
- Zero-emoji policy
"""

from __future__ import annotations

import json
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
    "TEXT_MUTED": "#63636B",
    "BORDER_DEFAULT": "#E4E4E7",
    "BORDER_STRONG": "#D4D4D8",
    "INK_BLACK": "#111111",
    "INK_ON_PRIMARY": "#FFFFFF",
    "ACCENT_PRIMARY": "#2563EB",
    "ACCENT_FILL": "#2563EB",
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
    "DONUT_NON_REMOTE": "#18181C",
    "FOCUS_RING": "rgba(17, 17, 17, 0.08)",
    "COLOR_SCHEME": "light",
    "GLASS_NAV_BG": "rgba(255, 255, 255, 0.72)",
    "GLASS_HEADER_BG": "rgba(255, 255, 255, 0.62)",
    "GLASS_PILL_BG": "rgba(255, 255, 255, 0.60)",
    "GLASS_ACTIVE_NAV_BG": "rgba(255, 255, 255, 0.90)",
    "GLASS_HOVER_NAV_BG": "rgba(17, 17, 17, 0.045)",
    "GLASS_BORDER": "rgba(17, 17, 17, 0.09)",
    "GLASS_SPECULAR": "rgba(255, 255, 255, 0.94)",
    "GLASS_SHEEN": "rgba(255, 255, 255, 0.42)",
    "GLASS_SHADOW": "0 10px 30px -10px rgba(17, 17, 17, 0.09), 0 1px 3px rgba(17, 17, 17, 0.04)",
    "GLASS_HEADER_SHADOW": "0 6px 24px -8px rgba(17, 17, 17, 0.06), 0 1px 3px rgba(17, 17, 17, 0.03)",
    "HERO_GLOW_1": "rgba(37, 99, 235, 0.19)",
    "HERO_GLOW_2": "rgba(99, 102, 241, 0.15)",
    "HERO_GLOW_3": "rgba(14, 165, 233, 0.14)",
    "HERO_GLOW_4": "rgba(139, 92, 246, 0.11)",
    "BG_GRID": "rgba(15, 23, 42, 0.075)",
    "BG_DOT": "rgba(37, 99, 235, 0.28)",
    "BG_VEIL": "rgba(250, 250, 250, 0.22)",
    "BG_BEAM": "rgba(59, 130, 246, 0.07)",
    "GLASS_HOVER_PILL_BG": "rgba(255, 255, 255, 0.84)",
    "GLASS_ACTIVE_BORDER": "rgba(37, 99, 235, 0.34)",
    "GLASS_ACTIVE_GLOW": "rgba(37, 99, 235, 0.16)",
}

DARK_THEME: Dict[str, str] = {
    "BG_APP": "#09090B",
    "BG_CARD": "#111113",
    "BG_SUBTLE": "#18181B",
    "TEXT_PRIMARY": "#FAFAFA",
    "TEXT_BODY": "#D4D4D8",
    "TEXT_SECONDARY": "#A1A1AA",
    "TEXT_MUTED": "#8E8E98",
    "BORDER_DEFAULT": "#27272A",
    "BORDER_STRONG": "#3F3F46",
    "INK_BLACK": "#FAFAFA",
    "INK_ON_PRIMARY": "#09090B",
    "ACCENT_PRIMARY": "#C86446",
    "ACCENT_FILL": "#B4532F",
    "ACCENT_PRIMARY_DARK": "#E8A086",
    "ACCENT_PRIMARY_SOFT": "rgba(200, 100, 70, 0.13)",
    "ACCENT_PRIMARY_BORDER": "rgba(232, 160, 134, 0.34)",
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
    "DONUT_NON_REMOTE": "#27272B",
    "FOCUS_RING": "rgba(250, 250, 250, 0.14)",
    "COLOR_SCHEME": "dark",
    "GLASS_NAV_BG": "rgba(18, 18, 20, 0.72)",
    "GLASS_HEADER_BG": "rgba(20, 19, 21, 0.62)",
    "GLASS_PILL_BG": "rgba(255, 255, 255, 0.048)",
    "GLASS_ACTIVE_NAV_BG": "rgba(255, 255, 255, 0.11)",
    "GLASS_HOVER_NAV_BG": "rgba(255, 255, 255, 0.065)",
    "GLASS_BORDER": "rgba(255, 255, 255, 0.10)",
    "GLASS_SPECULAR": "rgba(255, 255, 255, 0.15)",
    "GLASS_SHEEN": "rgba(255, 255, 255, 0.04)",
    "GLASS_SHADOW": "0 14px 36px -10px rgba(0, 0, 0, 0.68), 0 2px 6px rgba(0, 0, 0, 0.38)",
    "GLASS_HEADER_SHADOW": "0 10px 28px -10px rgba(0, 0, 0, 0.54), 0 1px 3px rgba(0, 0, 0, 0.32)",
    "HERO_GLOW_1": "rgba(245, 240, 235, 0.055)",
    "HERO_GLOW_2": "rgba(196, 118, 86, 0.075)",
    "HERO_GLOW_3": "rgba(214, 208, 198, 0.032)",
    "HERO_GLOW_4": "rgba(184, 134, 96, 0.045)",
    "BG_GRID": "rgba(255, 255, 255, 0.048)",
    "BG_DOT": "rgba(229, 178, 148, 0.24)",
    "BG_VEIL": "rgba(9, 9, 11, 0.26)",
    "BG_BEAM": "rgba(255, 248, 240, 0.025)",
    "GLASS_HOVER_PILL_BG": "rgba(255, 255, 255, 0.095)",
    "GLASS_ACTIVE_BORDER": "rgba(232, 160, 134, 0.42)",
    "GLASS_ACTIVE_GLOW": "rgba(200, 100, 70, 0.20)",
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
    'fill="#EAE4DC" stroke="#FAF7F2" stroke-width="1.5" stroke-linejoin="round"/>'
    '<path d="M18.2 4.8v2.8M16.8 6.2h2.8" stroke="#E8A086" stroke-width="1.6" stroke-linecap="round"/>'
    "</svg>"
)

_TOGGLE_STARS_TRACK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none">'
    '<path d="M8.5 5.5L9.3 8.2L12 9L9.3 9.8L8.5 12.5L7.7 9.8L5 9L7.7 8.2Z" fill="#E8D5C4"/>'
    '<circle cx="16.5" cy="7.5" r="1.15" fill="#FAF7F2" opacity="0.85"/>'
    '<circle cx="14" cy="16.5" r="1.4" fill="#E8A086" opacity="0.9"/>'
    '<circle cx="7" cy="18" r="0.9" fill="#E8D5C4" opacity="0.65"/>'
    "</svg>"
)


def _svg_data_uri(svg: str) -> str:
    """Encode inline SVG markup into a CSS url(...) data URI."""
    from urllib.parse import quote

    return f'url("data:image/svg+xml,{quote(svg.strip(), safe="")}")'


def _hex_to_rgb_str(hex_color: str) -> str:
    """Convert a #RRGGBB hex color string into a normalized rgb(r, g, b) string."""
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        return hex_color
    r = int(cleaned[0:2], 16)
    g = int(cleaned[2:4], 16)
    b = int(cleaned[4:6], 16)
    return f"rgb({r}, {g}, {b})"


def _build_theme_vars_dict(theme_mode: Optional[str] = None) -> Dict[str, str]:
    """Build the CSS custom-property map for the resolved theme mode."""
    resolved = theme_mode if theme_mode in VALID_THEMES else get_active_theme()
    t = get_theme_tokens(resolved)
    df_filter = "invert(0.93) hue-rotate(180deg) contrast(0.95)" if resolved == "dark" else "none"
    return {
        "color-scheme": t["COLOR_SCHEME"],
        "--tp-bg-app": t["BG_APP"],
        "--tp-bg-card": t["BG_CARD"],
        "--tp-bg-subtle": t["BG_SUBTLE"],
        "--tp-text-primary": t["TEXT_PRIMARY"],
        "--tp-text-body": t["TEXT_BODY"],
        "--tp-text-secondary": t["TEXT_SECONDARY"],
        "--tp-text-muted": t["TEXT_MUTED"],
        "--tp-border-default": t["BORDER_DEFAULT"],
        "--tp-border-strong": t["BORDER_STRONG"],
        "--tp-ink-black": t["INK_BLACK"],
        "--tp-ink-on-primary": t["INK_ON_PRIMARY"],
        "--tp-accent-primary": t["ACCENT_PRIMARY"],
        "--tp-accent-fill": t["ACCENT_FILL"],
        "--tp-accent-primary-dark": t["ACCENT_PRIMARY_DARK"],
        "--tp-accent-primary-soft": t["ACCENT_PRIMARY_SOFT"],
        "--tp-accent-primary-border": t["ACCENT_PRIMARY_BORDER"],
        "--tp-success": t["SUCCESS"],
        "--tp-success-text": t["SUCCESS_TEXT"],
        "--tp-success-soft": t["SUCCESS_SOFT"],
        "--tp-success-border": t["SUCCESS_BORDER"],
        "--tp-warning": t["WARNING"],
        "--tp-warning-text": t["WARNING_TEXT"],
        "--tp-warning-soft": t["WARNING_SOFT"],
        "--tp-warning-border": t["WARNING_BORDER"],
        "--tp-danger": t["DANGER"],
        "--tp-danger-text": t["DANGER_TEXT"],
        "--tp-danger-body": t["DANGER_BODY"],
        "--tp-danger-soft": t["DANGER_SOFT"],
        "--tp-danger-border": t["DANGER_BORDER"],
        "--tp-focus-ring": t["FOCUS_RING"],
        "--tp-df-canvas-filter": df_filter,
        "--tp-glass-nav-bg": t["GLASS_NAV_BG"],
        "--tp-glass-header-bg": t["GLASS_HEADER_BG"],
        "--tp-glass-pill-bg": t["GLASS_PILL_BG"],
        "--tp-glass-active-nav-bg": t["GLASS_ACTIVE_NAV_BG"],
        "--tp-glass-hover-nav-bg": t["GLASS_HOVER_NAV_BG"],
        "--tp-glass-border": t["GLASS_BORDER"],
        "--tp-glass-specular": t["GLASS_SPECULAR"],
        "--tp-glass-sheen": t["GLASS_SHEEN"],
        "--tp-glass-shadow": t["GLASS_SHADOW"],
        "--tp-glass-header-shadow": t["GLASS_HEADER_SHADOW"],
        "--tp-hero-glow-1": t["HERO_GLOW_1"],
        "--tp-hero-glow-2": t["HERO_GLOW_2"],
        "--tp-hero-glow-3": t["HERO_GLOW_3"],
        "--tp-hero-glow-4": t["HERO_GLOW_4"],
        "--tp-bg-grid": t["BG_GRID"],
        "--tp-bg-dot": t["BG_DOT"],
        "--tp-bg-veil": t["BG_VEIL"],
        "--tp-bg-beam": t["BG_BEAM"],
        "--tp-glass-hover-pill-bg": t["GLASS_HOVER_PILL_BG"],
        "--tp-glass-active-border": t["GLASS_ACTIVE_BORDER"],
        "--tp-glass-active-glow": t["GLASS_ACTIVE_GLOW"],
    }


def get_theme_vars_css(theme_mode: Optional[str] = None) -> str:
    """
    Build the lightweight CSS custom-property (<style id="tp-theme-vars">) block.

    Only this small token map updates on theme switches so the main static
    stylesheet and Google Fonts remain untouched in the DOM, enabling smooth
    CSS transitions across all surfaces without font or layout jumps.
    """
    vars_dict = _build_theme_vars_dict(theme_mode)
    declarations = "\n".join(
        f"                {prop}: {val};" for prop, val in vars_dict.items()
    )

    return f"""
        <style>
            :root {{
{declarations}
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

            @property --tp-knob-l {{
                syntax: "<number>";
                inherits: true;
                initial-value: 0;
            }}
            @property --tp-knob-r {{
                syntax: "<number>";
                inherits: true;
                initial-value: 22;
            }}
            @property --tp-bg-app {{
                syntax: "<color>";
                inherits: true;
                initial-value: #FAFAFA;
            }}
            @property --tp-glass-specular {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(255, 255, 255, 0.94);
            }}
            @property --tp-hero-glow-1 {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(37, 99, 235, 0.19);
            }}
            @property --tp-hero-glow-2 {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(99, 102, 241, 0.15);
            }}
            @property --tp-hero-glow-3 {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(14, 165, 233, 0.14);
            }}
            @property --tp-hero-glow-4 {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(139, 92, 246, 0.11);
            }}
            @property --tp-bg-grid {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(15, 23, 42, 0.075);
            }}
            @property --tp-bg-dot {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(37, 99, 235, 0.28);
            }}
            @property --tp-bg-veil {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(250, 250, 250, 0.22);
            }}
            @property --tp-bg-beam {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(59, 130, 246, 0.07);
            }}
            @property --tp-glass-active-border {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(37, 99, 235, 0.34);
            }}
            @property --tp-glass-active-glow {{
                syntax: "<color>";
                inherits: true;
                initial-value: rgba(37, 99, 235, 0.16);
            }}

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
            [data-testid="stMain"] {{
                background-image:
                    radial-gradient(52% 44% at 50% 48%, var(--tp-bg-veil) 0%, transparent 82%),
                    radial-gradient(circle, var(--tp-bg-dot) 1.4px, transparent 1.5px),
                    linear-gradient(to right, var(--tp-bg-grid) 1px, transparent 1px),
                    linear-gradient(to bottom, var(--tp-bg-grid) 1px, transparent 1px),
                    linear-gradient(125deg, transparent 18%, var(--tp-bg-beam) 46%, transparent 74%),
                    radial-gradient(66% 400px at 50% -40px, var(--tp-hero-glow-1) 0%, transparent 74%),
                    radial-gradient(48% 46% at 10% 22%, var(--tp-hero-glow-2) 0%, transparent 70%),
                    radial-gradient(46% 48% at 90% 66%, var(--tp-hero-glow-3) 0%, transparent 72%),
                    radial-gradient(56% 46% at 46% 106%, var(--tp-hero-glow-4) 0%, transparent 70%);
                background-size:
                    100% 100%,
                    56px 56px,
                    56px 56px,
                    56px 56px,
                    100% 100%,
                    100% 100%,
                    100% 100%,
                    100% 100%,
                    100% 100%;
                background-position:
                    0 0,
                    -0.5px -0.5px,
                    0 0,
                    0 0,
                    0 0,
                    0 0,
                    0 0,
                    0 0,
                    0 0;
                transition:
                    background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    color 0.32s ease,
                    --tp-hero-glow-1 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-hero-glow-2 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-hero-glow-3 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-hero-glow-4 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-bg-grid 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-bg-dot 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-bg-veil 0.42s cubic-bezier(0.22, 1, 0.36, 1),
                    --tp-bg-beam 0.42s cubic-bezier(0.22, 1, 0.36, 1) !important;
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
            button[data-testid="stExpandSidebarButton"],
            div[data-testid="stMainBlockContainer"] div[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style) {{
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

            /* Top Navigation Header Bar Container & Individual Floating Oval Glass Pills */
            div[data-testid="stLayoutWrapper"]:has(.tp-brand) {{
                position: sticky !important;
                top: 10px;
                z-index: 90;
                overflow: visible !important;
            }}
            /* Full-width frosted backdrop, so content does not show above or through the nav.
               It fades in on scroll; browsers without scroll timelines always show it. */
            div[data-testid="stLayoutWrapper"]:has(.tp-brand)::before {{
                content: "";
                position: absolute;
                z-index: -1;
                top: -10px;
                bottom: 2px;
                left: calc(50% - 50vw);
                width: 100vw;
                pointer-events: none;
                /* Same glows as the page background, so the bar keeps the page's tint */
                background:
                    radial-gradient(66% 400px at 50% -40px, var(--tp-hero-glow-1) 0%, transparent 74%),
                    radial-gradient(48% 46vh at 10% 22vh, var(--tp-hero-glow-2) 0%, transparent 70%),
                    color-mix(in srgb, var(--tp-bg-app) 78%, transparent);
                backdrop-filter: blur(18px) saturate(160%);
                -webkit-backdrop-filter: blur(18px) saturate(160%);
                border-bottom: 1px solid var(--tp-border-default);
            }}
            @supports (animation-timeline: scroll()) {{
                div[data-testid="stLayoutWrapper"]:has(.tp-brand)::before {{
                    animation: tpNavBackdrop linear both;
                    animation-timeline: scroll(nearest block);
                    animation-range: 0 48px;
                }}
            }}
            @keyframes tpNavBackdrop {{
                from {{ opacity: 0; }}
                to {{ opacity: 1; }}
            }}
            [data-testid="stMain"] {{
                overflow-x: hidden !important;  /* the backdrop is as wide as the window */
                overscroll-behavior-y: none;    /* no bounce that uncovers a blank strip */
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) {{
                display: flex !important;
                flex-wrap: nowrap !important;
                justify-content: flex-start !important;
                align-items: center !important;
                gap: 6px !important;
                background: transparent !important;
                background-image: none !important;
                backdrop-filter: none !important;
                -webkit-backdrop-filter: none !important;
                border: none !important;
                border-radius: 0 !important;
                padding: 6px 0 8px 0 !important;
                margin-bottom: 10px !important;
                box-shadow: none !important;
                overflow: visible !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"] {{
                flex: 0 0 auto !important;
                width: auto !important;
                min-width: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_market_overview"]) {{
                margin-left: auto !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-_theme_toggle_switch"]) {{
                margin-left: auto !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has(.tp-status-pill) {{
                margin-left: 4px !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"],
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"] .stButton,
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"] button {{
                width: auto !important;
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
                border-radius: 999px !important;
                height: 36px !important;
                min-height: 36px !important;
                padding: 0 14px !important;
                font-size: 0.795rem !important;
                line-height: 1 !important;
                letter-spacing: -0.01em !important;
                white-space: nowrap !important;
                backdrop-filter: blur(10px) saturate(170%) !important;
                -webkit-backdrop-filter: blur(10px) saturate(170%) !important;
                transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.32s ease, border-color 0.32s ease, color 0.28s ease, box-shadow 0.36s ease !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"],
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"] {{
                color: var(--tp-text-secondary) !important;
                font-weight: 500 !important;
                background-color: var(--tp-glass-pill-bg) !important;
                border: 1px solid var(--tp-glass-border) !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), 0 2px 8px -4px rgba(0, 0, 0, 0.06) !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"]:hover,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"]:hover {{
                color: var(--tp-text-primary) !important;
                background-color: var(--tp-glass-hover-pill-bg) !important;
                border-color: var(--tp-border-strong) !important;
                transform: translateY(-1px) !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), 0 8px 20px -8px rgba(0, 0, 0, 0.14) !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"],
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"] {{
                color: var(--tp-text-primary) !important;
                font-weight: 600 !important;
                background-color: var(--tp-glass-active-nav-bg) !important;
                border: 1px solid var(--tp-glass-active-border) !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), 0 0 0 2px var(--tp-accent-primary-soft), 0 6px 16px -6px var(--tp-glass-active-glow) !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"]:hover,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"]:hover {{
                color: var(--tp-ink-black) !important;
                background-color: var(--tp-glass-active-nav-bg) !important;
            }}
            div[class*="st-key-nav_btn_"] .stButton button:active,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-primary"]:active,
            div[class*="st-key-nav_btn_"] button[data-testid="stBaseButton-secondary"]:active {{
                transform: scale(0.97) !important;
            }}

            /* Fancy Celestial Theme Slider Toggle */
            div[data-testid="stElementContainer"]:has(#tp-toggle-drag-hook),
            div[data-testid="stHtml"]:has(#tp-toggle-drag-hook),
            div[data-testid="stElementContainer"]:has(#tp-entrance-anim-hook),
            div[data-testid="stHtml"]:has(#tp-entrance-anim-hook) {{
                position: absolute !important;
                width: 0 !important;
                height: 0 !important;
                margin: 0 !important;
                padding: 0 !important;
                overflow: hidden !important;
                pointer-events: none !important;
            }}
            body.tp-toggle-grabbing,
            body.tp-toggle-grabbing * {{
                cursor: grabbing !important;
                user-select: none !important;
            }}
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
                touch-action: none !important;
                cursor: grab !important;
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
                touch-action: none !important;
                cursor: grab !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label > span:first-child input {{
                width: 100% !important;
                height: 100% !important;
                margin: 0 !important;
                touch-action: none !important;
                cursor: grab !important;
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
                --tp-knob-l: 0;
                --tp-knob-r: 22;
                width: calc((var(--tp-knob-r) - var(--tp-knob-l)) * 1px) !important;
                height: 22px !important;
                margin: 0 !important;
                border-radius: {RADIUS_PILL} !important;
                display: flex !important;
                align-items: center !important;
                justify-content: center !important;
                background: linear-gradient(145deg, #FFFFFF 0%, #FFFBEB 100%) !important;
                box-shadow: 0 2px 5px rgba(15, 23, 42, 0.16), 0 0 0 1px rgba(217, 119, 6, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
                transform: translateX(calc(var(--tp-knob-l) * 1px)) scaleY(clamp(0.86, calc(1 + (22 - (var(--tp-knob-r) - var(--tp-knob-l))) * 0.028), 1.14)) !important;
                transition: --tp-knob-l 0.36s cubic-bezier(0.25, 0.9, 0.35, 1) 0s, --tp-knob-r 0.42s linear(0, 0.32 20%, 0.68 42%, 0.94 62%, 1.11 77%, 0.985 91%, 1) 0.02s, background 0.36s ease, box-shadow 0.36s ease !important;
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
            div[class*="st-key-_theme_toggle_switch"] label:is(:has(input:checked):not([data-tp-drag-target="light"]), [data-tp-drag-target="dark"]) > span + div {{
                background: linear-gradient(135deg, #121113 0%, #1E1C1D 100%) !important;
                border-color: #3F3F46 !important;
                box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.65), 0 1px 2px rgba(0, 0, 0, 0.35) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:is(:has(input:checked):not([data-tp-drag-target="light"]), [data-tp-drag-target="dark"]) > span + div::before {{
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
            div[class*="st-key-_theme_toggle_switch"] label:is(:has(input:checked):not([data-tp-drag-target="light"]), [data-tp-drag-target="dark"]) > span + div::after {{
                right: 4px !important;
                width: 24px !important;
                height: 24px !important;
                background-color: transparent !important;
                background-image: radial-gradient(circle, rgba(232, 160, 134, 0.22) 0%, rgba(232, 160, 134, 0) 72%) !important;
                background-size: cover !important;
                opacity: 1 !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked) > span + div > div {{
                --tp-knob-l: 34;
                --tp-knob-r: 56;
                transition: --tp-knob-r 0.36s cubic-bezier(0.25, 0.9, 0.35, 1) 0s, --tp-knob-l 0.42s linear(0, 0.32 20%, 0.68 42%, 0.94 62%, 1.11 77%, 0.985 91%, 1) 0.02s, background 0.36s ease, box-shadow 0.36s ease !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:is(:has(input:checked):not([data-tp-drag-target="light"]), [data-tp-drag-target="dark"]) > span + div > div {{
                background: linear-gradient(145deg, #2A2829 0%, #151416 100%) !important;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.72), 0 0 8px rgba(232, 160, 134, 0.22), 0 0 0 1px rgba(232, 160, 134, 0.34), inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:is(:has(input:checked):not([data-tp-drag-target="light"]), [data-tp-drag-target="dark"]) > span + div > div::before {{
                background-image: {moon_active_uri} !important;
            }}
            div[class*="st-key-_theme_toggle_switch"] label[data-tp-dragging="true"] > span + div > div,
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked)[data-tp-dragging="true"] > span + div > div {{
                transition: none !important;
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
                --tp-knob-r: 25;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:checked):active > span + div > div {{
                --tp-knob-l: 31;
            }}
            div[class*="st-key-_theme_toggle_switch"] label:has(input:focus-visible) > span + div {{
                border-color: var(--tp-accent-primary) !important;
                box-shadow: 0 0 0 3px var(--tp-accent-primary-soft) !important;
            }}

            /* Radial View Transition theme spill */
            ::view-transition {{
                pointer-events: none;
            }}
            ::view-transition-old(root),
            ::view-transition-new(root) {{
                animation: none;
                mix-blend-mode: normal;
            }}
            ::view-transition-old(root) {{
                z-index: 1;
            }}
            ::view-transition-new(root) {{
                z-index: 9999;
                will-change: clip-path, opacity;
                transform: translateZ(0);
            }}
            @keyframes tp-origin-ripple {{
                0% {{
                    transform: translate(-50%, -50%) scale(0.15);
                    opacity: 0.42;
                }}
                100% {{
                    transform: translate(-50%, -50%) scale(1);
                    opacity: 0;
                }}
            }}
            .tp-origin-ripple {{
                position: fixed;
                width: 260px;
                height: 260px;
                border-radius: 999px;
                border: 1.5px solid var(--tp-accent-primary);
                background: radial-gradient(circle, var(--tp-accent-primary-soft) 0%, transparent 68%);
                pointer-events: none;
                z-index: 10000;
                will-change: transform, opacity;
                animation: tp-origin-ripple 520ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
            }}
            /* Non-blocking nav transitions: keep top bar crisp & interactive at all times */
            [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div:has([class*="st-key-nav_btn_"]) ~ div {{
                transition: opacity 150ms cubic-bezier(0.22, 1, 0.36, 1), transform 150ms cubic-bezier(0.22, 1, 0.36, 1);
                will-change: opacity, transform;
            }}
            html.tp-page-leaving [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > div:has([class*="st-key-nav_btn_"]) ~ div {{
                opacity: 0.45 !important;
                transform: translateY(6px) !important;
            }}
            button.tp-nav-pending {{
                border-color: var(--tp-glass-active-border) !important;
                background: var(--tp-glass-active-nav-bg) !important;
                color: var(--tp-text-primary) !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), 0 6px 18px -6px var(--tp-glass-active-glow) !important;
                transform: translateY(-0.5px);
            }}
            html.tp-theme-instant *,
            html.tp-theme-instant *::before,
            html.tp-theme-instant *::after {{
                transition: none !important;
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
            a[data-testid="stLinkButton"],
            a[data-testid="stBaseLinkButton-primary"],
            a[data-testid="stBaseLinkButton-secondary"] {{
                border-radius: {RADIUS_MD} !important;
                background-color: var(--tp-accent-fill) !important;
                border: 1px solid var(--tp-accent-fill) !important;
                color: #FFFFFF !important;
                font-weight: 600 !important;
                font-size: 0.84rem !important;
                min-height: 38px !important;
                box-shadow: 0 6px 18px -8px var(--tp-glass-active-glow) !important;
                transition: opacity 0.2s ease, transform 0.2s ease, background-color 0.3s ease !important;
            }}
            a[data-testid="stLinkButton"] *,
            a[data-testid="stLinkButton"] p,
            a[data-testid="stLinkButton"] span,
            a[data-testid="stBaseLinkButton-primary"] *,
            a[data-testid="stBaseLinkButton-primary"] p,
            a[data-testid="stBaseLinkButton-primary"] span {{
                color: #FFFFFF !important;
            }}
            a[data-testid="stLinkButton"]:hover,
            a[data-testid="stBaseLinkButton-primary"]:hover {{
                opacity: 0.92 !important;
                transform: translateY(-1px);
            }}

            /* Button labels follow their button, not the page body colour */
            button [data-testid="stMarkdownContainer"] p,
            [role="tab"] [data-testid="stMarkdownContainer"] p {{
                color: inherit !important;
            }}
            .stDownloadButton button,
            div[data-testid="stFileUploader"] button {{
                background-color: var(--tp-bg-card) !important;
                color: var(--tp-text-primary) !important;
                border: 1px solid var(--tp-border-strong) !important;
                border-radius: {RADIUS_MD};
            }}
            .stDownloadButton button:hover,
            div[data-testid="stFileUploader"] button:hover {{
                background-color: var(--tp-bg-subtle) !important;
            }}

            /* Keyboard focus: one ring for every control */
            button:focus-visible,
            a:focus-visible,
            summary:focus-visible,
            [role="tab"]:focus-visible,
            [role="tab"][data-focus-visible="true"],
            div[class*="st-key-_theme_toggle_switch"] label:has(input:focus-visible) > span + div {{
                outline: 2px solid var(--tp-accent-primary-dark) !important;
                outline-offset: 2px !important;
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
            div[data-testid="stMultiSelect"] label,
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
            div[data-testid="stMultiSelect"] div[role="group"],
            div[data-baseweb="select"] > div {{
                background-color: var(--tp-bg-card) !important;
                border-color: var(--tp-border-default) !important;
                border-radius: {RADIUS_MD} !important;
                transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.3s ease, box-shadow 0.2s ease !important;
            }}
            div[data-testid="stTextInputRootElement"]:focus-within,
            div[data-testid="stMultiSelect"] div[role="group"]:focus-within,
            div[data-testid="stSelectbox"] [role="group"]:focus-within {{
                border-color: var(--tp-ink-black) !important;
                box-shadow: 0 0 0 2px var(--tp-focus-ring) !important;
            }}
            div[data-testid="stTextInput"] input,
            div[data-testid="stMultiSelect"] input,
            div[data-testid="stSelectbox"] input {{
                background-color: transparent !important;
                border: none !important;
                font-size: 0.85rem !important;
                color: var(--tp-text-primary) !important;
                transition: color 0.3s ease !important;
            }}
            div[data-testid="stTextInput"] input::placeholder,
            div[data-testid="stMultiSelect"] input::placeholder,
            div[data-testid="stSelectbox"] input::placeholder {{
                color: var(--tp-text-muted) !important;
            }}
            div[data-testid="stMultiSelect"] [data-tag] {{
                background-color: var(--tp-accent-primary-soft) !important;
                border: 1px solid var(--tp-accent-primary-border) !important;
                border-radius: 999px !important;
                color: var(--tp-accent-primary-dark) !important;
            }}
            div[data-testid="stMultiSelect"] [data-tag] * {{
                color: var(--tp-accent-primary-dark) !important;
            }}
            div[data-testid="stMultiSelect"] div[role="group"] > button {{
                color: var(--tp-text-secondary) !important;
            }}
            div[data-testid="stMultiSelect"] [data-tag] button {{
                min-width: 24px !important;
                min-height: 24px !important;
            }}
            [role="listbox"] * {{
                color: var(--tp-text-primary) !important;
            }}
            div[class*="st-key-si_top_skills_chart"] .nsewdrag,
            div[class*="_link_chart"] .nsewdrag {{
                cursor: pointer !important;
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

            /* Text area, file uploader, expander and code block */
            div[data-testid="stTextAreaRootElement"],
            section[data-testid="stFileUploaderDropzone"] {{
                background-color: var(--tp-bg-card) !important;
                border: 1px solid var(--tp-border-strong) !important;
                border-radius: {RADIUS_MD} !important;
            }}
            div[data-testid="stTextAreaRootElement"]:focus-within {{
                border-color: var(--tp-ink-black) !important;
                box-shadow: 0 0 0 2px var(--tp-focus-ring) !important;
            }}
            div[data-testid="stTextArea"] textarea {{
                background-color: transparent !important;
                color: var(--tp-text-primary) !important;
                caret-color: var(--tp-text-primary) !important;
            }}
            div[data-testid="stTextArea"] textarea::placeholder {{
                color: var(--tp-text-muted) !important;
                opacity: 1;
            }}
            div[data-testid="stFileUploaderDropzoneInstructions"] span {{
                color: var(--tp-text-secondary) !important;
            }}
            div[data-testid="stFileUploader"] [data-testid*="File"]:not([data-testid*="Dropzone"], button) {{
                background-color: var(--tp-bg-subtle) !important;
                color: var(--tp-text-body) !important;
            }}
            div[data-testid="stFileChip"] div {{
                color: var(--tp-text-body) !important;
            }}
            div[data-testid="stCode"] code {{
                white-space: pre-wrap !important;
                overflow-wrap: anywhere;
            }}
            div[data-testid="stExpander"] details {{
                background-color: var(--tp-bg-card) !important;
                border-color: var(--tp-border-default) !important;
            }}
            div[data-testid="stExpander"] summary {{
                background-color: transparent !important;
                color: var(--tp-text-primary) !important;
            }}
            div[data-testid="stCode"] pre,
            div[data-testid="stCode"] code {{
                background-color: var(--tp-bg-subtle) !important;
                color: var(--tp-text-body) !important;
            }}

            /* Captions: solid muted text instead of Streamlit's 60% opacity */
            div[data-testid="stCaptionContainer"] {{
                opacity: 1 !important;
            }}
            div[data-testid="stCaptionContainer"] p {{
                color: var(--tp-text-muted) !important;
            }}
            div[data-testid="stCaptionContainer"] a {{
                color: var(--tp-accent-primary-dark) !important;
                text-decoration: underline;
            }}

            /* Panels that group form controls */
            div[class*="st-key-tp_panel_"] {{
                background-color: var(--tp-bg-card) !important;
                border: 1px solid var(--tp-border-default) !important;
                border-radius: {RADIUS_LG} !important;
            }}

            /* Alert & Spinner theming */
            div[data-testid="stAlert"] {{
                background-color: var(--tp-bg-subtle) !important;
                border: 1px solid var(--tp-border-default) !important;
                color: var(--tp-text-primary) !important;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, color 0.3s ease !important;
            }}
            div[data-testid="stAlertContainer"] {{
                background-color: transparent !important;
                color: var(--tp-text-body) !important;
            }}
            div[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {{
                background-color: var(--tp-danger-soft) !important;
                border-color: var(--tp-danger-border) !important;
            }}
            div[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {{
                background-color: var(--tp-warning-soft) !important;
                border-color: var(--tp-warning-border) !important;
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
            div[data-testid="stTabs"] [role="tablist"] {{
                gap: 24px;
                border-bottom: 1px solid var(--tp-border-default);
                transition: border-color 0.35s ease;
            }}
            div[data-testid="stTabs"] [role="tab"] {{
                font-size: 0.85rem;
                font-weight: 500;
                color: var(--tp-text-secondary) !important;
                padding: 0.5rem 0.1rem;
                background-color: transparent !important;
                transition: color 0.3s ease;
            }}
            div[data-testid="stTabs"] [role="tab"]:hover {{
                color: var(--tp-text-primary) !important;
            }}
            div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
                color: var(--tp-ink-black) !important;
                font-weight: 600;
            }}
            div[data-testid="stTabs"] [role="tab"][aria-selected="true"] > div[data-rac] {{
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
                gap: 8px;
                padding: 5px 0;
                white-space: nowrap;
            }}
            .tp-brand svg rect,
            .tp-brand svg path {{
                transition: fill 0.38s cubic-bezier(0.22, 1, 0.36, 1), stroke 0.38s cubic-bezier(0.22, 1, 0.36, 1);
            }}
            .tp-brand-name {{
                font-size: 0.94rem;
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
                font-size: 0.75rem;
                font-weight: 500;
                color: var(--tp-text-muted);
                transition: color 0.32s ease;
            }}
            .tp-status-pill {{
                display: inline-flex;
                align-items: center;
                justify-content: center;
                height: 30px;
                gap: 6px;
                padding: 0 11px;
                border-radius: {RADIUS_PILL};
                border: 1px solid var(--tp-glass-border);
                background-color: var(--tp-glass-pill-bg);
                backdrop-filter: blur(10px) saturate(165%);
                -webkit-backdrop-filter: blur(10px) saturate(165%);
                box-shadow: inset 0 1px 0 var(--tp-glass-specular);
                font-size: 0.72rem;
                line-height: 1;
                font-weight: 500;
                color: var(--tp-text-secondary);
                white-space: nowrap;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, color 0.3s ease, box-shadow 0.35s ease;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header),
            div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] .tp-page-header):not(div[data-testid="stColumn"] div) {{
                background-color: var(--tp-glass-header-bg) !important;
                background-image: linear-gradient(135deg, var(--tp-glass-sheen) 0%, transparent 65%) !important;
                backdrop-filter: blur(12px) saturate(160%) !important;
                -webkit-backdrop-filter: blur(12px) saturate(160%) !important;
                border: 1px solid var(--tp-glass-border) !important;
                border-radius: 14px !important;
                padding: 18px 22px !important;
                margin-bottom: 6px !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), var(--tp-glass-header-shadow) !important;
                transition: background-color 0.42s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.35s ease, box-shadow 0.35s ease, --tp-glass-specular 0.42s ease !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) {{
                align-items: center !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) [data-testid="stMarkdown"],
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) [data-testid="stMarkdownContainer"],
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) [data-testid="stMarkdownContainer"] > p {{
                margin-bottom: 0 !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) .stButton button[kind="secondary"],
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) .stButton button[data-testid="stBaseButton-secondary"] {{
                background-color: var(--tp-glass-pill-bg) !important;
                border: 1px solid var(--tp-glass-border) !important;
                border-radius: 9px !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular) !important;
                backdrop-filter: blur(8px) !important;
                -webkit-backdrop-filter: blur(8px) !important;
            }}
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) .stButton button[kind="secondary"]:hover,
            div[data-testid="stHorizontalBlock"]:has(.tp-page-header) .stButton button[data-testid="stBaseButton-secondary"]:hover {{
                background-color: var(--tp-glass-active-nav-bg) !important;
                border-color: var(--tp-border-strong) !important;
            }}
            .tp-page-header {{
                padding-bottom: 0;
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
            div[data-testid="stElementContainer"]:has(.tp-page-divider) {{
                display: none !important;
            }}
            .tp-page-divider {{
                border-bottom: none;
                margin: 0;
                height: 0;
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

            /* Streamlit pulls markdown blocks up by 1rem to cancel a paragraph margin.
               These blocks have no paragraph, so the pull made them overlap what follows. */
            [data-testid="stMarkdownContainer"]:has(> .tp-page-header),
            [data-testid="stMarkdownContainer"]:has(> .tp-kpi-card),
            [data-testid="stMarkdownContainer"]:has(> .tp-info-card),
            [data-testid="stMarkdownContainer"]:has(> .tp-filter-badges),
            [data-testid="stMarkdownContainer"]:has(> .tp-je-badges) {{
                margin-bottom: 0 !important;
            }}
            .tp-kpi-label,
            .tp-kpi-value,
            .tp-kpi-delta {{
                overflow-wrap: anywhere;
            }}
            .tp-skill-groups {{
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(min(300px, 100%), 1fr));
                gap: 16px 24px;
                margin-bottom: 20px;
            }}

            /* Resume page: jobs that fit the detected skills */
            .tp-match-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(min(420px, 100%), 1fr));
                gap: 14px;
                margin-bottom: 14px;
            }}
            .tp-match-card {{
                display: flex;
                flex-direction: column;
                gap: 8px;
                min-width: 0;
                padding: 14px 16px 6px;
                border: 1px solid var(--tp-border-default);
                border-radius: 6px;
                background: var(--tp-bg-card);
                overflow-wrap: anywhere;
            }}
            .tp-match-meta {{
                font-size: 0.8rem;
                color: var(--tp-text-secondary);
            }}
            .tp-match-score {{
                font-size: 0.86rem;
                font-weight: 600;
                color: var(--tp-text-primary);
            }}
            .tp-match-bar {{
                height: 4px;
                border-radius: 999px;
                background: var(--tp-border-default);
                overflow: hidden;
            }}
            .tp-match-bar > span {{
                display: block;
                height: 100%;
                background: var(--tp-accent-primary);
            }}
            .tp-match-row,
            .tp-match-gaps {{
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                gap: 6px;
            }}
            .tp-match-gaps {{
                margin-bottom: 20px;
            }}
            .tp-match-label {{
                min-width: 58px;
                font-size: 0.76rem;
                color: var(--tp-text-secondary);
            }}
            .tp-match-card a.tp-match-link {{
                display: inline-flex;
                align-items: center;
                align-self: flex-start;
                min-height: 44px;
                margin-top: auto;
                font-size: 0.84rem;
                font-weight: 600;
                color: var(--tp-accent-primary-dark);
            }}
            .tp-visually-hidden {{
                position: absolute;
                width: 1px;
                height: 1px;
                overflow: hidden;
                clip-path: inset(50%);
                white-space: nowrap;
            }}

            /* Each page renders in its own slot; unused slots take no space */
            div[data-testid="stElementContainer"]:has(> [data-testid="stEmpty"]) {{
                display: none !important;
            }}
            div[data-testid="stElementContainer"]:has(#tp-je-scroll-hook) {{
                position: absolute !important;
                width: 0 !important;
                height: 0 !important;
                overflow: hidden !important;
            }}
            /* Desktop shows the list and details side by side, so no way back is needed */
            div[data-testid="stElementContainer"][class*="st-key-btn_je_back"] {{
                display: none;
                scroll-margin-top: 150px;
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

            /* Job Explorer Master-Detail Interface */
            div[class*="st-key-je_filter_box"] {{
                background-color: var(--tp-glass-header-bg) !important;
                backdrop-filter: blur(12px) saturate(160%) !important;
                -webkit-backdrop-filter: blur(12px) saturate(160%) !important;
                border: 1px solid var(--tp-glass-border) !important;
                border-radius: 14px !important;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), var(--tp-glass-header-shadow) !important;
                padding: 14px 18px 12px 18px !important;
            }}
            div[class*="st-key-je_card_"] {{
                background: var(--tp-glass-nav-bg);
                border: 1px solid var(--tp-glass-border);
                border-radius: 12px;
                padding: 12px 14px;
                margin-bottom: 8px;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular);
                transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.25s ease;
            }}
            div[class*="st-key-je_card_"]:hover {{
                border-color: var(--tp-border-strong);
                transform: translateY(-1px);
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), 0 8px 20px -12px rgba(0, 0, 0, 0.22);
            }}
            div[class*="st-key-je_card_"]:has(.tp-je-card-active) {{
                border-color: var(--tp-glass-active-border) !important;
                box-shadow: inset 3px 0 0 var(--tp-accent-primary), inset 0 1px 0 var(--tp-glass-specular), 0 8px 22px -10px var(--tp-glass-active-glow) !important;
                background: var(--tp-glass-active-nav-bg) !important;
            }}
            .tp-je-card-title {{
                font-size: 0.91rem;
                font-weight: 600;
                color: var(--tp-text-primary);
                letter-spacing: -0.015em;
                line-height: 1.32;
                display: -webkit-box;
                -webkit-line-clamp: 2;
                -webkit-box-orient: vertical;
                overflow: hidden;
                transition: color 0.32s ease;
            }}
            div[class*="st-key-je_card_"] .tp-je-badges {{
                display: flex;
                align-items: center;
                gap: 6px;
                flex-wrap: nowrap;
                overflow: hidden;
            }}
            div[class*="st-key-je_card_"] .tp-je-badges > span {{
                max-width: 145px;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                flex-shrink: 1;
            }}
            div[class*="st-key-je_card_"] .tp-je-badges > span:first-child,
            div[class*="st-key-je_card_"] .tp-je-badges > span:last-child {{
                flex-shrink: 0;
            }}
            div[class*="st-key-btn_view_job_"] button {{
                min-height: 32px !important;
                height: 32px !important;
                padding: 0 11px !important;
                font-size: 0.74rem !important;
                border-radius: 999px !important;
            }}
            div[class*="st-key-je_card_"]:has(.tp-je-card-active) div[class*="st-key-btn_view_job_"] button:disabled {{
                opacity: 1 !important;
                color: var(--tp-accent-primary-dark) !important;
                background-color: var(--tp-accent-primary-soft) !important;
                border-color: var(--tp-accent-primary-border) !important;
                font-weight: 600 !important;
            }}
            div[data-testid="stColumn"]:has([class*="st-key-je_detail_box"]),
            div[data-testid="stColumn"]:has(.tp-je-detail-card) {{
                position: sticky !important;
                top: 80px !important;
                align-self: flex-start !important;
            }}
            div[class*="st-key-je_detail_box"],
            .tp-je-detail-card {{
                background-color: var(--tp-glass-header-bg);
                backdrop-filter: blur(12px) saturate(160%);
                -webkit-backdrop-filter: blur(12px) saturate(160%);
                border: 1px solid var(--tp-glass-border);
                border-radius: 14px;
                padding: 20px 24px;
                box-shadow: inset 0 1px 0 var(--tp-glass-specular), var(--tp-glass-header-shadow);
            }}
            .tp-je-detail-scroll {{
                max-height: calc(100vh - 280px);
                overflow-y: auto;
                padding-right: 6px;
                scrollbar-width: thin;
                scrollbar-color: var(--tp-border-strong) transparent;
            }}
            .tp-je-meta-grid {{
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 8px;
                margin: 14px 0 16px 0;
            }}
            .tp-je-meta-cell {{
                background-color: var(--tp-bg-subtle);
                border: 1px solid var(--tp-border-default);
                border-radius: 10px;
                padding: 9px 12px;
            }}
            .tp-je-meta-label {{
                font-size: 0.67rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                color: var(--tp-text-muted);
                margin-bottom: 2px;
            }}
            .tp-je-meta-value {{
                font-size: 0.82rem;
                font-weight: 600;
                color: var(--tp-text-primary);
                font-variant-numeric: tabular-nums slashed-zero;
                font-feature-settings: "zero" 1, "tnum" 1;
            }}
            .tp-je-desc-heading {{
                font-size: 0.86rem;
                font-weight: 700;
                color: var(--tp-text-primary);
                margin: 14px 0 6px 0;
                letter-spacing: -0.01em;
            }}
            .tp-je-desc-bullet {{
                display: flex;
                gap: 8px;
                align-items: flex-start;
                margin: 0 0 6px 0;
                line-height: 1.58;
                font-size: 0.86rem;
                color: var(--tp-text-body);
            }}
            .tp-je-desc-dot {{
                color: var(--tp-accent-primary);
                font-weight: 700;
                flex-shrink: 0;
            }}
            .tp-je-desc-prose {{
                margin: 0 0 10px 0;
                line-height: 1.62;
                font-size: 0.86rem;
                color: var(--tp-text-body);
                max-width: 68ch;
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
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) {{
                    flex-wrap: wrap !important;
                    justify-content: flex-start !important;
                    gap: 6px !important;
                    padding: 4px 0 !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"] {{
                    min-width: 0 !important;
                    flex: 0 0 auto !important;
                    margin-left: 0 !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_market_overview"]),
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-_theme_toggle_switch"]),
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has(.tp-status-pill) {{
                    margin-left: 0 !important;
                }}
                div[data-testid="stLayoutWrapper"]:has(.tp-brand) {{
                    top: 6px;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) {{
                    padding: 14px 16px !important;
                    border-radius: 12px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) > div[data-testid="stColumn"]:first-child {{
                    flex: 1 1 320px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) > div[data-testid="stColumn"]:last-child {{
                    flex: 0 0 auto !important;
                    min-width: max-content !important;
                }}
                div[data-testid="stColumn"]:has([class*="st-key-je_detail_box"]),
                div[data-testid="stColumn"]:has(.tp-je-detail-card) {{
                    position: static !important;
                }}
                .tp-je-detail-scroll {{
                    max-height: none;
                    overflow-y: visible;
                }}
            }}
            @media (max-width: 900px) {{
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) {{
                    flex-wrap: wrap !important;
                    align-items: center !important;
                    gap: 8px 6px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has(.tp-brand) {{
                    order: 1 !important;
                    margin-right: auto !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-_theme_toggle_switch"]) {{
                    order: 2 !important;
                    margin-left: auto !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has(.tp-status-pill) {{
                    order: 3 !important;
                    margin-left: 4px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand)::after {{
                    content: "";
                    flex-basis: 100%;
                    width: 100%;
                    height: 0;
                    order: 3;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_"]) {{
                    order: 4 !important;
                    flex: 1 1 auto !important;
                    min-width: max-content !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_market_overview"]) {{
                    margin-left: 0 !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"],
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"] .stButton,
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"] button {{
                    width: 100% !important;
                }}
            }}
            @media (max-width: 820px) {{
                div[data-testid="stHorizontalBlock"]:has([class*="st-key-je_card_"]) > div[data-testid="stColumn"] {{
                    flex: 1 1 100% !important;
                    min-width: 100% !important;
                }}
                /* One view at a time: the list, or the job the user opened */
                div[data-testid="stHorizontalBlock"]:has([class*="st-key-btn_je_back"]) > div[data-testid="stColumn"]:has([class*="st-key-je_card_"]),
                div[data-testid="stHorizontalBlock"]:has([class*="st-key-je_card_"]):not(:has([class*="st-key-btn_je_back"])) > div[data-testid="stColumn"]:has([class*="st-key-je_detail_box"]) {{
                    display: none !important;
                }}
                div[data-testid="stElementContainer"][class*="st-key-btn_je_back"] {{
                    display: block;
                }}
                /* Touch targets */
                .stButton button,
                .stDownloadButton button,
                div[data-testid="stFileUploader"] button,
                a[data-testid="stLinkButton"],
                a[data-testid^="stBaseLinkButton"],
                div[class*="st-key-nav_btn_"] .stButton button,
                div[class*="st-key-btn_view_job_"] button,
                div[data-testid="stTextInputRootElement"],
                div[data-testid="stSelectbox"] [role="group"],
                div[data-testid="stMultiSelect"] div[role="group"],
                div[data-testid="stTabs"] [role="tab"],
                div[class*="st-key-_theme_toggle_switch"] label {{
                    min-height: 44px !important;
                }}
                div[data-testid="stFileUploader"] button {{
                    min-width: 44px !important;
                }}
                div[class*="st-key-nav_btn_"] .stButton button,
                div[class*="st-key-btn_view_job_"] button {{
                    height: 44px !important;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding-top: 0.85rem;
                    padding-left: 0.9rem;
                    padding-right: 0.9rem;
                }}
            }}
            @media (max-width: 640px) {{
                div[data-testid="stLayoutWrapper"]:has(.tp-brand)::before {{
                    display: none;
                }}
                div[data-testid="stLayoutWrapper"]:has(.tp-brand) {{
                    position: static !important;
                }}
                div[data-testid="stHorizontalBlock"]:not(:has(.tp-brand)) > div[data-testid="stColumn"] {{
                    min-width: 100% !important;
                    flex: 1 1 100% !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-kpi-card):not(:has([data-testid="stHorizontalBlock"], [data-testid="stSelectbox"])) {{
                    gap: 10px 8px !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-kpi-card):not(:has([data-testid="stHorizontalBlock"], [data-testid="stSelectbox"])) > div[data-testid="stColumn"] {{
                    min-width: calc(50% - 4px) !important;
                    max-width: calc(50% - 4px) !important;
                    flex: 1 1 calc(50% - 4px) !important;
                    margin-bottom: 0 !important;
                }}
                .tp-kpi-card {{
                    padding: 12px 13px !important;
                }}
                .tp-kpi-value {{
                    font-size: 1.38rem !important;
                }}
                .tp-page-title {{
                    font-size: 1.4rem !important;
                }}
                .tp-page-subtitle {{
                    font-size: 0.82rem !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) > div[data-testid="stColumn"] {{
                    min-width: 100% !important;
                    flex: 1 1 100% !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) .stButton,
                div[data-testid="stHorizontalBlock"]:has(.tp-page-header) button {{
                    width: 100% !important;
                }}
                div[class*="st-key-je_detail_box"],
                .tp-je-detail-card {{
                    padding: 16px 16px !important;
                }}
                .tp-je-meta-grid {{
                    gap: 6px !important;
                }}
                .tp-je-meta-value {{
                    font-size: 0.78rem !important;
                }}
                div[class*="st-key-je_card_"] .tp-je-badges > span {{
                    max-width: 120px;
                }}
                .stTabs [role="tablist"] {{
                    gap: 14px;
                }}
                .stTabs [role="tab"] {{
                    font-size: 0.78rem;
                    padding-left: 0;
                    padding-right: 0;
                }}
                .tp-col-spacer {{
                    display: none !important;
                    height: 0 !important;
                }}
            }}
            @media (max-width: 560px) {{
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_"]) {{
                    flex: 1 1 calc(50% - 3px) !important;
                    min-width: calc(50% - 3px) !important;
                    max-width: calc(50% - 3px) !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) > div[data-testid="stColumn"]:has([class*="st-key-nav_btn_resume_skills"]) {{
                    flex: 1 1 100% !important;
                    min-width: 100% !important;
                    max-width: 100% !important;
                }}
                div[data-testid="stHorizontalBlock"]:has(.tp-brand) div[class*="st-key-nav_btn_"] button {{
                    padding: 0 10px !important;
                    font-size: 0.77rem !important;
                }}
                .tp-status-pill > span:last-child {{
                    display: none !important;
                }}
                .tp-status-pill {{
                    padding: 0 9px !important;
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


def get_toggle_drag_script() -> str:
    """
    Build the client-side pointer-drag script for the Light/Dark theme switch.

    Enables horizontal dragging with live velocity-driven squash-and-stretch
    while preserving regular click-to-toggle behavior.
    """
    theme_vars = {
        "light": _build_theme_vars_dict("light"),
        "dark": _build_theme_vars_dict("dark"),
    }
    text_keys = ("TEXT_PRIMARY", "TEXT_SECONDARY", "TEXT_MUTED")
    shape_keys = (
        "ACCENT_PRIMARY",
        "CHART_BAR_PRIMARY",
        "CHART_BAR_MUTED",
        "CHART_BAR_MUTED_LIGHT",
        "DONUT_BG_BORDER",
        "DONUT_NON_REMOTE",
        "BORDER_DEFAULT",
    )
    chart_swaps = {
        "text": {
            "toDark": {
                _hex_to_rgb_str(LIGHT_THEME[k]): _hex_to_rgb_str(DARK_THEME[k])
                for k in text_keys
            },
            "toLight": {
                _hex_to_rgb_str(DARK_THEME[k]): _hex_to_rgb_str(LIGHT_THEME[k])
                for k in text_keys
            },
        },
        "shape": {
            "toDark": {
                _hex_to_rgb_str(LIGHT_THEME[k]): _hex_to_rgb_str(DARK_THEME[k])
                for k in shape_keys
            },
            "toLight": {
                _hex_to_rgb_str(DARK_THEME[k]): _hex_to_rgb_str(LIGHT_THEME[k])
                for k in shape_keys
            },
        },
    }

    script = """
        <div id="tp-toggle-drag-hook"></div>
        <script>
        (() => {
            if (window.__tpToggleDragInstalled) return;
            window.__tpToggleDragInstalled = true;

            const SWITCH_SEL = '[class*="st-key-_theme_toggle_switch"] label';
            const NAV_BTN_SEL = '[class*="st-key-nav_btn_"] button';
            const THEME_VARS = __THEME_VARS_JSON__;
            const CHART_SWAPS = __CHART_SWAPS_JSON__;
            const DRAG_THRESHOLD_PX = 5;
            const MAX_TRAVEL = 34;
            const KNOB_W = 22;

            let dragState = null;
            let suppressClickUntil = 0;
            let allowProgrammaticClick = false;
            let pendingSpillOrigin = null;
            let activeSpillTransition = null;
            let pendingThemeSync = null;
            let themeCleanupTimer = null;
            let navPollTimer = null;
            let pendingNavTitle = null;
            let navRevealAnims = [];

            const clamp = (val, min, max) => Math.max(min, Math.min(max, val));

            function resolveToggleOrigin(input) {
                if (pendingSpillOrigin) {
                    const origin = pendingSpillOrigin;
                    pendingSpillOrigin = null;
                    return origin;
                }
                const label = input && input.closest ? input.closest(SWITCH_SEL) : null;
                const track = label ? label.querySelector("span + div") : null;
                const thumb = track ? track.firstElementChild : null;
                for (const el of [thumb, track, label]) {
                    if (!el || typeof el.getBoundingClientRect !== "function") continue;
                    const rect = el.getBoundingClientRect();
                    if (rect.width > 0 && rect.height > 0) {
                        return {
                            x: rect.left + rect.width / 2,
                            y: rect.top + rect.height / 2,
                        };
                    }
                }
                return { x: window.innerWidth - 96, y: 28 };
            }

            function normalizeRgb(val) {
                if (!val) return "";
                const m = String(val).match(/rgba?\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)/i);
                return m ? `rgb(${m[1]}, ${m[2]}, ${m[3]})` : "";
            }

            function applyClientTheme(targetScheme) {
                const vars = THEME_VARS[targetScheme] || {};
                const dir = targetScheme === "dark" ? "toDark" : "toLight";
                const textMap = CHART_SWAPS.text[dir] || {};
                const shapeMap = CHART_SWAPS.shape[dir] || {};

                const texts = document.querySelectorAll('[data-testid="stPlotlyChart"] svg.main-svg text:not(.slicetext)');
                const textWrites = [];
                for (const el of texts) {
                    const norm = normalizeRgb(getComputedStyle(el).fill || el.getAttribute("fill"));
                    if (norm && textMap[norm]) {
                        textWrites.push([el, textMap[norm]]);
                    }
                }

                const shapes = document.querySelectorAll('[data-testid="stPlotlyChart"] svg.main-svg path, [data-testid="stPlotlyChart"] svg.main-svg rect');
                const shapeWrites = [];
                for (const el of shapes) {
                    const cs = getComputedStyle(el);
                    const fillNorm = normalizeRgb(cs.fill || el.getAttribute("fill"));
                    if (fillNorm && shapeMap[fillNorm]) {
                        shapeWrites.push([el, "fill", shapeMap[fillNorm]]);
                    }
                    const strokeNorm = normalizeRgb(cs.stroke || el.getAttribute("stroke"));
                    if (strokeNorm && shapeMap[strokeNorm]) {
                        shapeWrites.push([el, "stroke", shapeMap[strokeNorm]]);
                    }
                }

                for (const [prop, val] of Object.entries(vars)) {
                    if (prop === "color-scheme") {
                        document.documentElement.style.colorScheme = val;
                    } else {
                        document.documentElement.style.setProperty(prop, val);
                    }
                }
                for (const [el, val] of textWrites) {
                    el.style.fill = val;
                }
                for (const [el, prop, val] of shapeWrites) {
                    el.style[prop] = val;
                }

                pendingThemeSync = targetScheme;
            }

            function scheduleThemeInlineCleanup(targetScheme) {
                if (themeCleanupTimer) {
                    clearTimeout(themeCleanupTimer);
                    themeCleanupTimer = null;
                }
                const startAt = performance.now();

                function clearInlineVars() {
                    const vars = THEME_VARS[targetScheme] || {};
                    for (const prop of Object.keys(vars)) {
                        document.documentElement.style.removeProperty(prop);
                    }
                }

                function check() {
                    if (pendingThemeSync !== targetScheme) {
                        themeCleanupTimer = null;
                        return;
                    }
                    const now = performance.now();
                    const app = document.querySelector('[data-testid="stApp"]');
                    const main = document.querySelector('[data-testid="stMain"]');
                    const scriptRunning = app && app.getAttribute("data-test-script-state") === "running";
                    const staleCount = main ? main.querySelectorAll('[data-stale="true"]').length : 0;

                    let styleMatched = false;
                    const styles = document.querySelectorAll('[data-testid="stMain"] style, head style');
                    for (const st of styles) {
                        if ((st.textContent || "").includes(`color-scheme: ${targetScheme}`)) {
                            styleMatched = true;
                            break;
                        }
                    }

                    if (!scriptRunning && staleCount === 0 && styleMatched) {
                        clearInlineVars();
                        themeCleanupTimer = null;
                        return;
                    }
                    if (now - startAt >= 4000) {
                        themeCleanupTimer = null;
                        return;
                    }
                    themeCleanupTimer = setTimeout(check, 120);
                }

                themeCleanupTimer = setTimeout(check, 120);
            }

            function emitOriginRipple(ox, oy) {
                if (
                    window.matchMedia &&
                    window.matchMedia("(prefers-reduced-motion: reduce)").matches
                ) {
                    return;
                }
                const ring = document.createElement("div");
                ring.className = "tp-origin-ripple";
                ring.style.left = `${ox.toFixed(1)}px`;
                ring.style.top = `${oy.toFixed(1)}px`;
                document.body.appendChild(ring);
                ring.addEventListener("animationend", () => ring.remove(), { once: true });
                setTimeout(() => {
                    if (ring.parentNode) ring.remove();
                }, 600);
            }

            function startThemeSpill(targetScheme, ox, oy) {
                const reduced = window.matchMedia &&
                    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
                if (reduced || typeof document.startViewTransition !== "function") {
                    applyClientTheme(targetScheme);
                    scheduleThemeInlineCleanup(targetScheme);
                    return;
                }
                emitOriginRipple(ox, oy);
                if (activeSpillTransition) {
                    try {
                        activeSpillTransition.skipTransition();
                    } catch (_) {}
                    document.documentElement.classList.remove("tp-theme-instant");
                    activeSpillTransition = null;
                }

                const vt = document.startViewTransition(() => {
                    document.documentElement.classList.add("tp-theme-instant");
                    applyClientTheme(targetScheme);
                });
                activeSpillTransition = vt;

                let spillAnim = null;

                vt.ready.then(() => {
                    const endRadius = Math.hypot(
                        Math.max(ox, window.innerWidth - ox),
                        Math.max(oy, window.innerHeight - oy)
                    );
                    spillAnim = document.documentElement.animate(
                        {
                            clipPath: [
                                `circle(10px at ${ox.toFixed(1)}px ${oy.toFixed(1)}px)`,
                                `circle(${endRadius.toFixed(1)}px at ${ox.toFixed(1)}px ${oy.toFixed(1)}px)`,
                            ],
                        },
                        {
                            duration: 620,
                            easing: "cubic-bezier(0.32, 0.72, 0.25, 1)",
                            fill: "both",
                            pseudoElement: "::view-transition-new(root)",
                        }
                    );
                }).catch(() => {});

                vt.finished.catch(() => {}).finally(() => {
                    if (spillAnim) {
                        try {
                            spillAnim.cancel();
                        } catch (_) {}
                        spillAnim = null;
                    }
                    document.documentElement.classList.remove("tp-theme-instant");
                    if (activeSpillTransition === vt) {
                        activeSpillTransition = null;
                    }
                    scheduleThemeInlineCleanup(targetScheme);
                });
            }

            function waitForPageApplied(targetTitle, onArrived) {
                const PAGE_SIGNATURES = {
                    "Market Overview": "Top Hiring Companies",
                    "Skills Intelligence": "Most Demanded Skills",
                    "Location Intelligence": "Top 10 Hiring Locations",
                };
                const PAGE_TITLE_ALIASES = {
                    "Resume Skills": "Resume Skill Extractor",
                };
                const expectedTitle = PAGE_TITLE_ALIASES[targetTitle] || targetTitle;

                const startAt = performance.now();
                let titleMatchedAt = null;

                function hasVisibleChart() {
                    const svgs = document.querySelectorAll('[data-testid="stPlotlyChart"] svg.main-svg');
                    for (const svg of svgs) {
                        const rect = svg.getBoundingClientRect();
                        if (rect.width > 0 && rect.height > 0) return true;
                    }
                    return false;
                }

                function hasTargetSignature() {
                    const main = document.querySelector('[data-testid="stMain"]');
                    if (!main) return false;
                    if (targetTitle === "Job Explorer") {
                        return Boolean(main.querySelector('[data-testid="stTextInput"]'));
                    }
                    if (targetTitle === "Resume Skills") {
                        return Boolean(main.querySelector('[data-testid="stTabs"]'));
                    }
                    const sig = PAGE_SIGNATURES[targetTitle];
                    if (sig) {
                        const headings = main.querySelectorAll(".tp-chart-title, .tp-section-title");
                        let foundHeading = false;
                        for (const el of headings) {
                            if ((el.textContent || "").includes(sig)) {
                                foundHeading = true;
                                break;
                            }
                        }
                        if (!foundHeading) return false;
                    }
                    return hasVisibleChart();
                }

                function isStreamIdle() {
                    const app = document.querySelector('[data-testid="stApp"]');
                    const main = document.querySelector('[data-testid="stMain"]');
                    const scriptRunning = app && app.getAttribute("data-test-script-state") === "running";
                    const staleCount = main ? main.querySelectorAll('[data-stale="true"]').length : 0;
                    return !scriptRunning && staleCount === 0;
                }

                function poll() {
                    const now = performance.now();
                    const main = document.querySelector('[data-testid="stMain"]');
                    const currentTitle = (document.querySelector(".tp-page-title")?.textContent || "").trim();
                    if (currentTitle === expectedTitle && titleMatchedAt === null) {
                        titleMatchedAt = now;
                    }
                    const hasTerminalFallback = main && (
                        Boolean(main.querySelector(".tp-disconnected-state")) ||
                        (currentTitle === expectedTitle && Boolean(main.querySelector('[data-testid="stAlert"]')))
                    );
                    if (
                        (isStreamIdle() && hasTerminalFallback) ||
                        (currentTitle === expectedTitle &&
                            isStreamIdle() &&
                            hasTargetSignature()) ||
                        (titleMatchedAt !== null && now - titleMatchedAt >= 500) ||
                        now - startAt >= 1800
                    ) {
                        navPollTimer = null;
                        onArrived();
                        return;
                    }
                    navPollTimer = setTimeout(poll, 16);
                }

                navPollTimer = setTimeout(poll, 16);
            }

            function endDrag(commit, clientX) {
                if (!dragState) return;
                const state = dragState;
                dragState = null;

                window.removeEventListener("pointermove", onPointerMove, true);
                window.removeEventListener("pointerup", onPointerUp, true);
                window.removeEventListener("pointercancel", onPointerCancel, true);
                document.body.classList.remove("tp-toggle-grabbing");

                const { label, input, thumb, startChecked, isDragging, currentPos } = state;
                delete label.dataset.tpDragging;
                delete label.dataset.tpDragTarget;
                const wantDark = currentPos >= MAX_TRAVEL / 2;
                if (isDragging && commit && wantDark !== startChecked) {
                    const rect = thumb.getBoundingClientRect();
                    pendingSpillOrigin = {
                        x: rect.left + rect.width / 2,
                        y: rect.top + rect.height / 2,
                    };
                }
                thumb.style.removeProperty("--tp-knob-l");
                thumb.style.removeProperty("--tp-knob-r");

                if (!isDragging) return;

                suppressClickUntil = performance.now() + 300;
                if (commit && wantDark !== startChecked) {
                    allowProgrammaticClick = true;
                    try {
                        input.click();
                    } finally {
                        allowProgrammaticClick = false;
                    }
                }
            }

            function onPointerMove(e) {
                if (!dragState || e.pointerId !== dragState.pointerId) return;
                const dx = e.clientX - dragState.startX;
                if (!dragState.isDragging) {
                    if (Math.abs(dx) < DRAG_THRESHOLD_PX) return;
                    dragState.isDragging = true;
                    dragState.label.dataset.tpDragging = "true";
                    document.body.classList.add("tp-toggle-grabbing");
                }
                e.preventDefault();

                const basePos = dragState.startChecked ? MAX_TRAVEL : 0;
                const rawPos = basePos + dx;
                const clampedPos = clamp(rawPos, 0, MAX_TRAVEL);
                dragState.currentPos = clampedPos;

                const vx = e.clientX - dragState.lastClientX;
                dragState.lastClientX = e.clientX;
                dragState.smoothVel = dragState.smoothVel * 0.55 + vx * 0.45;
                const velStretch = clamp(Math.abs(dragState.smoothVel) * 0.45, 0, 7.5);

                let knobL = clampedPos;
                let knobR = clampedPos + KNOB_W;

                if (rawPos > MAX_TRAVEL) {
                    const edgeSquash = clamp((rawPos - MAX_TRAVEL) * 0.16, 0, 3.8);
                    knobR = MAX_TRAVEL + KNOB_W;
                    knobL = MAX_TRAVEL + edgeSquash;
                } else if (rawPos < 0) {
                    const edgeSquash = clamp(Math.abs(rawPos) * 0.16, 0, 3.8);
                    knobL = 0;
                    knobR = KNOB_W - edgeSquash;
                } else if (dragState.smoothVel >= 0) {
                    knobR = clamp(knobR + velStretch, KNOB_W, MAX_TRAVEL + KNOB_W);
                } else {
                    knobL = clamp(knobL - velStretch, 0, MAX_TRAVEL);
                }

                dragState.thumb.style.setProperty("--tp-knob-l", knobL.toFixed(2));
                dragState.thumb.style.setProperty("--tp-knob-r", knobR.toFixed(2));
                dragState.label.dataset.tpDragTarget = clampedPos >= MAX_TRAVEL / 2 ? "dark" : "light";
            }

            function onPointerUp(e) {
                if (!dragState || e.pointerId !== dragState.pointerId) return;
                endDrag(true, e.clientX);
            }

            function onPointerCancel(e) {
                if (!dragState || e.pointerId !== dragState.pointerId) return;
                endDrag(false, e.clientX);
            }

            document.addEventListener("pointerdown", (e) => {
                if (e.button !== undefined && e.button !== 0) return;
                const label = e.target && e.target.closest ? e.target.closest(SWITCH_SEL) : null;
                if (!label) return;
                const input = label.querySelector('input[type="checkbox"]');
                const track = label.querySelector("span + div");
                const thumb = track ? track.firstElementChild : null;
                if (!input || !thumb) return;

                dragState = {
                    pointerId: e.pointerId,
                    label,
                    input,
                    thumb,
                    startX: e.clientX,
                    lastClientX: e.clientX,
                    smoothVel: 0,
                    startChecked: Boolean(input.checked),
                    currentPos: input.checked ? MAX_TRAVEL : 0,
                    isDragging: false,
                };
                window.addEventListener("pointermove", onPointerMove, { passive: false, capture: true });
                window.addEventListener("pointerup", onPointerUp, true);
                window.addEventListener("pointercancel", onPointerCancel, true);
            }, true);

            document.addEventListener("click", (e) => {
                if (allowProgrammaticClick) return;
                const label = e.target && e.target.closest ? e.target.closest(SWITCH_SEL) : null;
                if (!label) return;
                if (performance.now() < suppressClickUntil) {
                    e.preventDefault();
                    e.stopPropagation();
                }
            }, true);

            document.addEventListener("change", (e) => {
                const target = e.target;
                if (!target || !target.matches || !target.matches(`${SWITCH_SEL} input[type="checkbox"]`)) {
                    return;
                }
                const targetScheme = target.checked ? "dark" : "light";
                const { x, y } = resolveToggleOrigin(target);
                startThemeSpill(targetScheme, x, y);
            }, true);

            document.addEventListener("click", (e) => {
                const btn = e.target && e.target.closest ? e.target.closest(NAV_BTN_SEL) : null;
                if (!btn) return;
                const targetTitle = (btn.innerText || btn.textContent || "").trim();
                const currentTitle = (document.querySelector(".tp-page-title")?.textContent || "").trim();
                if (!targetTitle) return;
                if (targetTitle === currentTitle) {
                    if (navPollTimer || pendingNavTitle) {
                        if (navPollTimer) {
                            clearTimeout(navPollTimer);
                            navPollTimer = null;
                        }
                        pendingNavTitle = null;
                        for (const anim of navRevealAnims) {
                            try { anim.cancel(); } catch (_) {}
                        }
                        navRevealAnims = [];
                        for (const nb of document.querySelectorAll(NAV_BTN_SEL)) {
                            nb.classList.remove("tp-nav-pending");
                        }
                        document.documentElement.classList.remove("tp-page-leaving");
                    }
                    return;
                }
                const rect = btn.getBoundingClientRect();
                if (rect.width <= 0 || rect.height <= 0) return;

                if (navPollTimer) {
                    clearTimeout(navPollTimer);
                    navPollTimer = null;
                }
                for (const anim of navRevealAnims) {
                    try {
                        anim.cancel();
                    } catch (_) {}
                }
                navRevealAnims = [];
                pendingNavTitle = targetTitle;

                emitOriginRipple(rect.left + rect.width / 2, rect.top + rect.height / 2);
                const allNavBtns = document.querySelectorAll(NAV_BTN_SEL);
                for (const nb of allNavBtns) {
                    nb.classList.remove("tp-nav-pending");
                }
                btn.classList.add("tp-nav-pending");
                document.documentElement.classList.add("tp-page-leaving");

                waitForPageApplied(targetTitle, () => {
                    pendingNavTitle = null;
                    for (const nb of document.querySelectorAll(NAV_BTN_SEL)) {
                        nb.classList.remove("tp-nav-pending");
                    }
                    document.documentElement.classList.remove("tp-page-leaving");

                    if (
                        window.matchMedia &&
                        window.matchMedia("(prefers-reduced-motion: reduce)").matches
                    ) {
                        return;
                    }
                    const blocks = document.querySelectorAll(
                        '[class*="st-key-tp_page_"] > div'
                    );
                    blocks.forEach((block, idx) => {
                        if (typeof block.animate !== "function") return;
                        const anim = block.animate(
                            [
                                { opacity: 0, transform: "translateY(10px)" },
                                { opacity: 1, transform: "translateY(0px)" },
                            ],
                            {
                                duration: 320,
                                delay: Math.min(idx * 22, 88),
                                easing: "cubic-bezier(0.22, 1, 0.36, 1)",
                                fill: "backwards",
                            }
                        );
                        navRevealAnims.push(anim);
                    });
                });
            }, true);
        })();
        </script>
    """
    return (
        script.replace("__THEME_VARS_JSON__", json.dumps(theme_vars))
        .replace("__CHART_SWAPS_JSON__", json.dumps(chart_swaps))
    )


def get_job_detail_scroll_script() -> str:
    """
    Build the phone-only scroll script for Job Explorer.

    Opening a job swaps the list for its details, so scroll the details into view
    and move focus to "Back to listings". Going back restores the list position.
    """
    return """
        <div id="tp-je-scroll-hook"></div>
        <script>
        (() => {
            if (window.__tpJobScrollInstalled) return;
            window.__tpJobScrollInstalled = true;
            const BACK_SEL = '[class*="st-key-btn_je_back"]';
            let listTop = 0;
            document.addEventListener("click", (e) => {
                if (!window.matchMedia("(max-width: 820px)").matches) return;
                const opening = Boolean(e.target.closest('[class*="st-key-btn_view_job_"] button'));
                const closing = Boolean(e.target.closest(`${BACK_SEL} button`));
                const main = document.querySelector('[data-testid="stMain"]');
                if (!main || (!opening && !closing)) return;
                if (opening) listTop = main.scrollTop;
                const startAt = performance.now();
                (function poll() {
                    const back = document.querySelector(BACK_SEL);
                    if (Boolean(back) === opening) {
                        if (opening) {
                            back.scrollIntoView({ block: "start" });
                            back.querySelector("button")?.focus({ preventScroll: true });
                        } else {
                            main.scrollTop = listTop;
                        }
                        return;
                    }
                    if (performance.now() - startAt < 8000) setTimeout(poll, 50);
                })();
            }, true);
        })();
        </script>
    """


def get_entrance_animation_script() -> str:
    """
    Build the client-side zero-to-target entrance animation script for KPI cards
    and Plotly charts.

    Animates numeric KPI/summary values, horizontal bar widths/labels, and donut
    radial sweeps smoothly on page/tab/filter loads while staying steady during
    Light/Dark theme switches.
    """
    return """
        <div id="tp-entrance-anim-hook"></div>
        <script>
        (() => {
            if (window.__tpEntranceAnimInstalled) return;
            window.__tpEntranceAnimInstalled = true;

            if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
                return;
            }

            const SVG_NS = "http://www.w3.org/2000/svg";
            const KPI_DURATION_MS = 1800;
            const KPI_STAGGER_MS = 110;
            const BAR_DURATION_MS = 1850;
            const PIE_DURATION_MS = 1950;

            const KPI_VALUE_RE = /^([^0-9-]*)(-?\\d[\\d,]*(?:\\.\\d+)?)(.*)$/;
            const KPI_DELTA_RE = /^(\\s*)(\\d[\\d,]*(?:\\.\\d+)?)(%.*| of \\d+.*| jobs.*)?$/;
            const ISO_DATE_RE = /^\\d{4}-\\d{2}-\\d{2}$/;
            const BAR_PATH_RE = /^M\\s*([+-]?[\\d.eE+-]+)\\s*,\\s*([+-]?[\\d.eE+-]+)\\s*V\\s*([+-]?[\\d.eE+-]+)\\s*H\\s*([+-]?[\\d.eE+-]+)\\s*V\\s*([+-]?[\\d.eE+-]+)\\s*Z$/i;
            const TRANSLATE_RE = /^translate\\(\\s*([+-]?[\\d.eE+-]+)\\s*,\\s*([+-]?[\\d.eE+-]+)\\s*\\)(.*)$/;
            const PURE_NUM_RE = /^(\\d[\\d,]*(?:\\.\\d+)?)$/;

            const clamp = (val, min, max) => Math.max(min, Math.min(max, val));
            const easeGentle = (t) => 0.5 * (1 - Math.cos(Math.PI * clamp(t, 0, 1)));
            const getScrollRoot = () => document.querySelector('main[data-testid="stMain"]') || null;
            const getThemeScheme = () => getComputedStyle(document.documentElement).colorScheme || "light";
            const getPageTitle = () => document.querySelector(".tp-page-title")?.textContent?.trim() || "";

            function formatNumber(val, decimals, useCommas) {
                const fixed = val.toFixed(decimals);
                if (!useCommas) return fixed;
                const parts = fixed.split(".");
                parts[0] = parts[0].replace(/\\B(?=(\\d{3})+(?!\\d))/g, ",");
                return parts.join(".");
            }

            function parseNumericParts(text) {
                const m = KPI_VALUE_RE.exec(text);
                if (!m) return null;
                const numStr = m[2];
                const targetVal = parseFloat(numStr.replace(/,/g, ""));
                if (!Number.isFinite(targetVal)) return null;
                const dotIdx = numStr.indexOf(".");
                return {
                    prefix: m[1] || "",
                    targetVal,
                    decimals: dotIdx >= 0 ? numStr.length - dotIdx - 1 : 0,
                    useCommas: numStr.includes(","),
                    suffix: m[3] || "",
                };
            }

            function parseKpiText(el, raw) {
                if (!raw || ISO_DATE_RE.test(raw)) return null;
                if (el.classList.contains("tp-kpi-delta")) {
                    const m = KPI_DELTA_RE.exec(raw);
                    if (!m) return null;
                    const numStr = m[2];
                    const targetVal = parseFloat(numStr.replace(/,/g, ""));
                    if (!Number.isFinite(targetVal)) return null;
                    const dotIdx = numStr.indexOf(".");
                    return {
                        prefix: m[1] || "",
                        targetVal,
                        decimals: dotIdx >= 0 ? numStr.length - dotIdx - 1 : 0,
                        useCommas: numStr.includes(","),
                        suffix: m[3] || "",
                    };
                }
                return parseNumericParts(raw);
            }

            function isVisibleElement(el) {
                if (!el || !el.isConnected) return false;
                if (el.closest('[hidden], [aria-hidden="true"]')) return false;
                const rect = el.getBoundingClientRect();
                return rect.width > 0 || rect.height > 0;
            }

            function isInScrollViewport(el) {
                const rect = el.getBoundingClientRect();
                if (rect.width === 0 && rect.height === 0) return false;
                const root = getScrollRoot();
                const bounds = root
                    ? root.getBoundingClientRect()
                    : { top: 0, bottom: window.innerHeight || document.documentElement.clientHeight };
                return rect.bottom >= bounds.top - 12 && rect.top <= bounds.bottom + 12;
            }

            let lastTheme = getThemeScheme();
            let lastPage = "";
            let themeFreezeUntil = 0;
            let pageRevealUntil = 0;
            let pageRevealIdx = 0;
            let kpiOrderCounter = 0;
            let pieMaskCounter = 0;
            let isScanning = false;
            let scanTimerId = 0;
            let pendingRefresh = false;
            let refreshRequestedAt = 0;
            let refreshTimerId = 0;

            let kpiRecords = new WeakMap();
            let revealedBlocks = new WeakSet();
            let settledSvgs = new WeakSet();
            const plotlyAfterplotBound = new WeakSet();
            let activeSvgs = new WeakMap();
            let svgRecords = new WeakMap();
            let activeCancelers = new Set();
            let pendingCallbacks = new WeakMap();
            let ioInstance = null;
            let ioRoot = null;

            function ensureObserver() {
                const root = getScrollRoot();
                if (ioInstance && ioRoot === root) return ioInstance;
                if (ioInstance) ioInstance.disconnect();
                ioRoot = root;
                ioInstance = new IntersectionObserver(
                    (entries) => {
                        for (const entry of entries) {
                            if (!entry.isIntersecting) continue;
                            const cb = pendingCallbacks.get(entry.target);
                            if (cb) {
                                pendingCallbacks.delete(entry.target);
                                ioInstance.unobserve(entry.target);
                                cb();
                            }
                        }
                    },
                    { root, threshold: 0.08 }
                );
                return ioInstance;
            }

            function observeOnce(target, cb) {
                if (isInScrollViewport(target)) {
                    cb();
                    return;
                }
                pendingCallbacks.set(target, cb);
                ensureObserver().observe(target);
            }

            function getContentBlocks() {
                const mainBlock = document.querySelector('div[data-testid="stMainBlockContainer"]');
                const vBlock = mainBlock
                    ? mainBlock.querySelector(':scope > div[data-testid="stVerticalBlock"], :scope div[data-testid="stVerticalBlock"]')
                    : null;
                if (!vBlock) return [];
                const navWrapper = vBlock.querySelector('div[data-testid="stLayoutWrapper"]:has(.tp-brand)');
                // Pages render inside a keyed container; animate its sections, not the wrapper.
                const page = vBlock.querySelector('[class*="st-key-tp_page_"]');
                const children = Array.from((page || vBlock).children);
                const startIdx = navWrapper && !page ? children.indexOf(navWrapper) + 1 : 0;
                return children.slice(startIdx).filter((el) => {
                    if (!isVisibleElement(el)) return false;
                    if (el.querySelector("#tp-toggle-drag-hook, #tp-entrance-anim-hook")) return false;
                    if (el.matches('div[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] style)')) return false;
                    const rect = el.getBoundingClientRect();
                    return rect.height > 2;
                });
            }

            function animateSectionReveal() {
                if (performance.now() < themeFreezeUntil) return;
                if (performance.now() > pageRevealUntil) return;
                getContentBlocks().forEach((block) => {
                    if (revealedBlocks.has(block)) return;
                    revealedBlocks.add(block);
                    const idx = pageRevealIdx++;
                    if (typeof block.animate === "function") {
                        block.animate(
                            [
                                { opacity: 0, transform: "translateY(8px)" },
                                { opacity: 1, transform: "translateY(0px)" },
                            ],
                            {
                                duration: 580,
                                delay: Math.min(idx, 5) * 115,
                                easing: "cubic-bezier(0.22, 1, 0.36, 1)",
                                fill: "backwards",
                            }
                        );
                    }
                });
            }

            function checkThemeTransition() {
                const nextTheme = getThemeScheme();
                const nextPage = getPageTitle();
                if (nextPage && nextPage !== lastPage) {
                    Array.from(activeCancelers).forEach((cancel) => cancel());
                    activeCancelers.clear();
                    kpiRecords = new WeakMap();
                    settledSvgs = new WeakSet();
                    activeSvgs = new WeakMap();
                    svgRecords = new WeakMap();
                    pendingCallbacks = new WeakMap();
                    if (ioInstance) ioInstance.disconnect();
                    const isInitialLoad = lastPage === "";
                    lastPage = nextPage;
                    lastTheme = nextTheme;
                    themeFreezeUntil = 0;
                    kpiOrderCounter = 0;
                    revealedBlocks = new WeakSet();
                    pageRevealUntil = isInitialLoad ? performance.now() + 900 : 0;
                    pageRevealIdx = 0;
                    return;
                }
                if (nextTheme !== lastTheme && nextPage !== "") {
                    lastTheme = nextTheme;
                    themeFreezeUntil = performance.now() + 900;
                }
            }

            function writeTextPreserveNode(el, value) {
                const first = el.firstChild;
                if (first && first.nodeType === 3 && el.childNodes.length === 1) {
                    if (first.nodeValue !== value) first.nodeValue = value;
                } else if (el.textContent !== value) {
                    el.textContent = value;
                }
            }

            function processKpiEl(el) {
                if (!isVisibleElement(el)) return;
                const raw = (el.getAttribute("data-tp-target") || el.textContent || "").trim();
                const rec = kpiRecords.get(el);

                if (performance.now() < themeFreezeUntil) {
                    if (rec && rec.cancel) rec.cancel();
                    writeTextPreserveNode(el, raw);
                    if (!rec || rec.rawTarget !== raw) {
                        kpiRecords.set(el, {
                            rawTarget: raw,
                            currentRendered: raw,
                            state: "done",
                            cancel: null,
                        });
                    }
                    return;
                }

                if (rec) {
                    if (rec.state !== "done" && (raw === rec.currentRendered || raw === rec.rawTarget)) {
                        return;
                    }
                    if (rec.state === "done" && raw === rec.rawTarget) {
                        return;
                    }
                    if (rec.cancel) rec.cancel();
                }

                const parsed = parseKpiText(el, raw);
                if (!parsed) {
                    writeTextPreserveNode(el, raw);
                    kpiRecords.set(el, {
                        rawTarget: raw,
                        currentRendered: raw,
                        state: "done",
                        cancel: null,
                    });
                    return;
                }

                const zeroText = parsed.prefix + formatNumber(0, parsed.decimals, parsed.useCommas) + parsed.suffix;
                const orderIdx = kpiOrderCounter++;
                const nextRec = {
                    rawTarget: raw,
                    currentRendered: zeroText,
                    state: "pending",
                    parsed,
                    rafId: 0,
                    cancel: null,
                };
                nextRec.cancel = () => {
                    if (nextRec.rafId) cancelAnimationFrame(nextRec.rafId);
                    nextRec.rafId = 0;
                    pendingCallbacks.delete(el);
                    if (ioInstance) ioInstance.unobserve(el);
                    activeCancelers.delete(nextRec.cancel);
                    if (el.isConnected) {
                        writeTextPreserveNode(el, nextRec.rawTarget);
                    }
                    nextRec.currentRendered = nextRec.rawTarget;
                    nextRec.state = "done";
                };

                kpiRecords.set(el, nextRec);
                writeTextPreserveNode(el, zeroText);
                activeCancelers.add(nextRec.cancel);

                observeOnce(el, () => {
                    if (kpiRecords.get(el) !== nextRec || !el.isConnected) {
                        activeCancelers.delete(nextRec.cancel);
                        return;
                    }
                    nextRec.state = "running";
                    const startTime = performance.now();
                    const delayMs = Math.min(orderIdx, 6) * KPI_STAGGER_MS;

                    const tick = (now) => {
                        if (kpiRecords.get(el) !== nextRec || !el.isConnected) {
                            activeCancelers.delete(nextRec.cancel);
                            return;
                        }
                        const authTarget = (el.getAttribute("data-tp-target") || "").trim();
                        if (authTarget && authTarget !== nextRec.rawTarget) {
                            activeCancelers.delete(nextRec.cancel);
                            nextRec.rafId = 0;
                            kpiRecords.delete(el);
                            processKpiEl(el);
                            return;
                        }
                        const elapsed = now - startTime;
                        if (elapsed < delayMs) {
                            nextRec.rafId = requestAnimationFrame(tick);
                            return;
                        }
                        const p = easeGentle((elapsed - delayMs) / KPI_DURATION_MS);
                        const curVal = parsed.targetVal * p;
                        const rendered = parsed.prefix + formatNumber(curVal, parsed.decimals, parsed.useCommas) + parsed.suffix;
                        nextRec.currentRendered = rendered;
                        writeTextPreserveNode(el, rendered);

                        if (elapsed >= delayMs + KPI_DURATION_MS) {
                            nextRec.currentRendered = nextRec.rawTarget;
                            writeTextPreserveNode(el, nextRec.rawTarget);
                            nextRec.state = "done";
                            nextRec.rafId = 0;
                            activeCancelers.delete(nextRec.cancel);
                            return;
                        }
                        nextRec.rafId = requestAnimationFrame(tick);
                    };
                    nextRec.rafId = requestAnimationFrame(tick);
                });
            }

            function getPlotSignature(gd, svg) {
                const w = (gd && gd._fullLayout && gd._fullLayout.width) || svg.getAttribute("width") || "";
                const h = (gd && gd._fullLayout && gd._fullLayout.height) || svg.getAttribute("height") || "";
                const toStr = (v) =>
                    Array.isArray(v) || ArrayBuffer.isView(v) ? Array.from(v).join(",") : "";
                if (gd && Array.isArray(gd.data) && gd.data.length) {
                    const parts = gd.data.map((tr) => {
                        const type = tr && tr.type ? tr.type : "";
                        const x = toStr(tr && tr.x);
                        const y = toStr(tr && tr.y);
                        const vals = toStr(tr && tr.values);
                        const labs = toStr(tr && tr.labels);
                        return `${type}:${x}:${y}:${vals}:${labs}`;
                    });
                    return `data|${w}x${h}|${parts.join("|")}`;
                }
                const existingRec = svgRecords.get(svg);
                const barPaths = Array.from(svg.querySelectorAll("g.trace.bars g.point path")).map((p) => {
                    const curD = p.getAttribute("d") || "";
                    const exp = existingRec ? existingRec.expectedPaths.get(p) : null;
                    return exp && exp.curD === curD ? exp.origD : curD;
                });
                const piePaths = Array.from(svg.querySelectorAll("g.pielayer g.slice path")).map(
                    (p) => p.getAttribute("d") || ""
                );
                return `dom|${w}x${h}|${barPaths.length}:${barPaths.join(";")}|${piePaths.length}:${piePaths.join(";")}`;
            }

            function prepareBarChart(gd, svg, sig) {
                const traces = Array.from(svg.querySelectorAll("g.trace.bars"));
                if (!traces.length) return false;

                const bars = [];
                let minY = Infinity;
                let maxY = -Infinity;

                traces.forEach((trace, traceIdx) => {
                    const paths = Array.from(trace.querySelectorAll("g.point path"));
                    const fallbackTexts = Array.from(trace.querySelectorAll("text.bartext"));
                    paths.forEach((path, ptIdx) => {
                        const origD = path.getAttribute("d") || "";
                        if (!origD || origD === "M0,0Z") return;
                        const m = BAR_PATH_RE.exec(origD);
                        if (!m) return;

                        const x0 = parseFloat(m[1]);
                        const y1 = parseFloat(m[2]);
                        const y0 = parseFloat(m[3]);
                        const x1 = parseFloat(m[4]);
                        const y1b = parseFloat(m[5]);
                        if (![x0, y1, y0, x1, y1b].every(Number.isFinite)) return;

                        const topY = Math.min(y0, y1);
                        if (topY < minY) minY = topY;
                        if (topY > maxY) maxY = topY;

                        const point = path.closest("g.point");
                        const bartext = (point ? point.querySelector("text.bartext") : null) || fallbackTexts[ptIdx] || null;

                        let origTransform = "";
                        let hasTransform = false;
                        let tx = 0;
                        let ty = 0;
                        let txSuffix = "";
                        let tipGap = 0;
                        let origBtText = "";
                        let btParsed = null;

                        if (bartext) {
                            origTransform = bartext.getAttribute("transform") || "";
                            const tm = TRANSLATE_RE.exec(origTransform);
                            if (tm) {
                                tx = parseFloat(tm[1]);
                                ty = parseFloat(tm[2]);
                                txSuffix = tm[3] || "";
                                if (Number.isFinite(tx) && Number.isFinite(ty)) {
                                    hasTransform = true;
                                    tipGap = tx - x1;
                                }
                            }
                            origBtText = bartext.textContent || "";
                            btParsed = parseNumericParts(origBtText.trim());
                        }

                        bars.push({
                            traceIdx,
                            path,
                            origD,
                            x0,
                            y1,
                            y0,
                            x1,
                            y1b,
                            topY,
                            bartext,
                            origTransform,
                            hasTransform,
                            ty,
                            txSuffix,
                            tipGap,
                            origBtText,
                            btParsed,
                            delayMs: 0,
                        });
                    });
                });

                if (!bars.length) return false;

                const expectedPaths = new WeakMap();
                const expectedTexts = new WeakMap();
                const ownNodes = new WeakSet();

                const rowsCount = Math.max(1, Math.round(bars.length / traces.length));
                const maxStagger = Math.min(440, rowsCount * 42);
                const ySpan = Math.max(1, maxY - minY);
                let maxDelay = 0;

                for (const bar of bars) {
                    const rowNorm = (bar.topY - minY) / ySpan;
                    bar.delayMs = bar.traceIdx * 50 + rowNorm * maxStagger;
                    if (bar.delayMs > maxDelay) maxDelay = bar.delayMs;

                    const zeroD = `M${bar.x0},${bar.y1}V${bar.y0}H${bar.x0}V${bar.y1b}Z`;
                    expectedPaths.set(bar.path, { origD: bar.origD, curD: zeroD });
                    bar.path.setAttribute("d", zeroD);
                    if (bar.bartext) {
                        let zeroBtText = bar.origBtText;
                        if (bar.btParsed) {
                            zeroBtText =
                                bar.btParsed.prefix +
                                formatNumber(0, bar.btParsed.decimals, bar.btParsed.useCommas) +
                                bar.btParsed.suffix;
                        }
                        let zeroTxf = bar.origTransform;
                        if (bar.hasTransform) {
                            zeroTxf = `translate(${bar.x0 + bar.tipGap},${bar.ty})${bar.txSuffix}`;
                        }
                        expectedTexts.set(bar.bartext, { curText: zeroBtText, curTxf: zeroTxf, curOp: null });
                        if (bar.btParsed) bar.bartext.textContent = zeroBtText;
                        if (bar.hasTransform) bar.bartext.setAttribute("transform", zeroTxf);
                    }
                }

                const state = { rafId: 0, cancelled: false };
                const cleanupCommon = () => {
                    state.cancelled = true;
                    if (state.rafId) cancelAnimationFrame(state.rafId);
                    state.rafId = 0;
                    pendingCallbacks.delete(gd);
                    if (ioInstance) ioInstance.unobserve(gd);
                    activeCancelers.delete(restore);
                    activeSvgs.delete(svg);
                };
                const abort = () => {
                    for (const bar of bars) {
                        const pathState = expectedPaths.get(bar.path);
                        if (bar.path.isConnected && pathState && bar.path.getAttribute("d") === pathState.curD) {
                            pathState.curD = bar.origD;
                            bar.path.setAttribute("d", bar.origD);
                        }
                        if (bar.bartext && bar.bartext.isConnected) {
                            const txtState = expectedTexts.get(bar.bartext);
                            if (bar.btParsed && txtState && bar.bartext.textContent === txtState.curText) {
                                txtState.curText = bar.origBtText;
                                bar.bartext.textContent = bar.origBtText;
                            }
                            if (bar.hasTransform && txtState && bar.bartext.getAttribute("transform") === txtState.curTxf) {
                                txtState.curTxf = bar.origTransform;
                                bar.bartext.setAttribute("transform", bar.origTransform);
                            }
                        }
                    }
                    cleanupCommon();
                };
                const restore = () => {
                    for (const bar of bars) {
                        const pathState = expectedPaths.get(bar.path);
                        if (pathState) pathState.curD = bar.origD;
                        if (bar.path.isConnected) bar.path.setAttribute("d", bar.origD);
                        if (bar.bartext && bar.bartext.isConnected) {
                            const txtState = expectedTexts.get(bar.bartext);
                            if (txtState) {
                                txtState.curText = bar.origBtText;
                                txtState.curTxf = bar.origTransform;
                            }
                            bar.bartext.textContent = bar.origBtText;
                            if (bar.origTransform) {
                                bar.bartext.setAttribute("transform", bar.origTransform);
                            }
                        }
                    }
                    cleanupCommon();
                };
                const svgRec = {
                    sig,
                    gd,
                    restore,
                    abort,
                    expectedPaths,
                    expectedTexts,
                    ownNodes,
                    isStillConnected: () => bars.every((b) => b.path.isConnected),
                };
                activeSvgs.set(svg, restore);
                svgRecords.set(svg, svgRec);
                activeCancelers.add(restore);

                observeOnce(gd, () => {
                    if (state.cancelled || !svg.isConnected) {
                        activeCancelers.delete(restore);
                        return;
                    }
                    const startTime = performance.now();

                    const tick = (now) => {
                        if (state.cancelled || !svg.isConnected) {
                            activeCancelers.delete(restore);
                            return;
                        }
                        const elapsed = now - startTime;
                        for (const bar of bars) {
                            const p = easeGentle((elapsed - bar.delayMs) / BAR_DURATION_MS);
                            const curX1 = bar.x0 + (bar.x1 - bar.x0) * p;
                            const nextD = `M${bar.x0},${bar.y1}V${bar.y0}H${curX1.toFixed(2)}V${bar.y1b}Z`;
                            const pathState = expectedPaths.get(bar.path);
                            if (pathState) pathState.curD = nextD;
                            bar.path.setAttribute("d", nextD);
                            if (bar.bartext) {
                                const txtState = expectedTexts.get(bar.bartext);
                                if (bar.btParsed) {
                                    const curNum =
                                        bar.btParsed.decimals === 0
                                            ? Math.round(bar.btParsed.targetVal * p)
                                            : bar.btParsed.targetVal * p;
                                    const nextBt =
                                        bar.btParsed.prefix +
                                        formatNumber(curNum, bar.btParsed.decimals, bar.btParsed.useCommas) +
                                        bar.btParsed.suffix;
                                    if (txtState) txtState.curText = nextBt;
                                    bar.bartext.textContent = nextBt;
                                }
                                if (bar.hasTransform) {
                                    const nextTxf = `translate(${(curX1 + bar.tipGap).toFixed(2)},${bar.ty})${bar.txSuffix}`;
                                    if (txtState) txtState.curTxf = nextTxf;
                                    bar.bartext.setAttribute("transform", nextTxf);
                                }
                            }
                        }

                        if (elapsed >= maxDelay + BAR_DURATION_MS) {
                            restore();
                            settledSvgs.add(svg);
                            return;
                        }
                        state.rafId = requestAnimationFrame(tick);
                    };
                    state.rafId = requestAnimationFrame(tick);
                });

                return true;
            }

            function preparePieChart(gd, svg, sig) {
                const pieLayer = svg.querySelector("g.pielayer");
                if (!pieLayer) return false;

                let box;
                try {
                    box = pieLayer.getBBox();
                } catch (_err) {
                    return false;
                }
                if (!box || box.width <= 0 || box.height <= 0) return false;

                const expectedPaths = new WeakMap();
                const expectedTexts = new WeakMap();
                const ownNodes = new WeakSet();

                const cx = box.x + box.width / 2;
                const cy = box.y + box.height / 2;
                const outerR = Math.max(box.width, box.height) / 2;
                const maskR = outerR * 0.55;
                const strokeW = outerR * 1.15;
                const circumference = 2 * Math.PI * maskR;

                let defs = svg.querySelector("defs");
                if (!defs) {
                    defs = document.createElementNS(SVG_NS, "defs");
                    ownNodes.add(defs);
                    svg.insertBefore(defs, svg.firstChild);
                }

                const maskId = `tp-pie-mask-${++pieMaskCounter}`;
                const maskEl = document.createElementNS(SVG_NS, "mask");
                maskEl.setAttribute("id", maskId);
                ownNodes.add(maskEl);

                const circleEl = document.createElementNS(SVG_NS, "circle");
                circleEl.setAttribute("cx", String(cx));
                circleEl.setAttribute("cy", String(cy));
                circleEl.setAttribute("r", String(maskR));
                circleEl.setAttribute("fill", "none");
                circleEl.setAttribute("stroke", "white");
                circleEl.setAttribute("stroke-width", String(strokeW));
                circleEl.setAttribute("transform", `rotate(-90 ${cx} ${cy})`);
                circleEl.setAttribute("stroke-dasharray", `${circumference} ${circumference}`);
                circleEl.setAttribute("stroke-dashoffset", String(circumference));
                ownNodes.add(circleEl);

                maskEl.appendChild(circleEl);
                defs.appendChild(maskEl);
                pieLayer.setAttribute("mask", `url(#${maskId})`);

                const sliceLabels = [];
                svg.querySelectorAll("g.pielayer text.slicetext").forEach((st) => {
                    const tspans = st.querySelectorAll("tspan");
                    const textNode = tspans.length === 1 ? tspans[0] : st;
                    const origText = textNode.textContent || "";
                    const origOpacity = st.style.opacity || "";
                    const parsed = parseNumericParts(origText.trim());
                    sliceLabels.push({ el: st, textNode, origText, origOpacity, parsed });
                    let zeroText = origText;
                    if (parsed) {
                        zeroText =
                            parsed.prefix +
                            formatNumber(0, parsed.decimals, parsed.useCommas) +
                            parsed.suffix;
                    }
                    expectedTexts.set(st, { curText: zeroText, curTxf: null, curOp: "0" });
                    if (textNode !== st) {
                        expectedTexts.set(textNode, { curText: zeroText, curTxf: null, curOp: "0" });
                    }
                    if (parsed) {
                        textNode.textContent = zeroText;
                    }
                    st.style.opacity = "0";
                });

                const centerNumbers = [];
                gd.querySelectorAll("g.infolayer g.annotation text").forEach((annText) => {
                    const allTspans = Array.from(annText.querySelectorAll("tspan"));
                    const leafTspans = allTspans.filter((t) => t.children.length === 0);
                    const targets = leafTspans.length ? leafTspans : (annText.children.length === 0 ? [annText] : []);
                    targets.forEach((node) => {
                        const raw = (node.textContent || "").trim();
                        if (!PURE_NUM_RE.test(raw)) return;
                        const parsed = parseNumericParts(raw);
                        if (!parsed) return;
                        const zeroNum = formatNumber(0, parsed.decimals, parsed.useCommas);
                        centerNumbers.push({ node, origText: node.textContent || "", parsed });
                        expectedTexts.set(node, { curText: zeroNum, curTxf: null, curOp: null });
                        node.textContent = zeroNum;
                    });
                });

                const state = { rafId: 0, cancelled: false };
                const cleanupPieState = () => {
                    state.cancelled = true;
                    if (state.rafId) cancelAnimationFrame(state.rafId);
                    state.rafId = 0;
                    pendingCallbacks.delete(gd);
                    if (ioInstance) ioInstance.unobserve(gd);
                    activeCancelers.delete(restore);
                    activeSvgs.delete(svg);
                };
                const removePieMask = () => {
                    if (pieLayer.isConnected) pieLayer.removeAttribute("mask");
                    if (maskEl.isConnected) maskEl.remove();
                };
                const abort = () => {
                    for (const sl of sliceLabels) {
                        const elState = expectedTexts.get(sl.el);
                        if (sl.el.isConnected && elState && sl.el.style.opacity === elState.curOp) {
                            elState.curOp = sl.origOpacity;
                            sl.el.style.opacity = sl.origOpacity;
                        }
                        const tnState = expectedTexts.get(sl.textNode);
                        if (sl.parsed && sl.textNode.isConnected && tnState && sl.textNode.textContent === tnState.curText) {
                            tnState.curText = sl.origText;
                            if (elState) elState.curText = sl.origText;
                            sl.textNode.textContent = sl.origText;
                        }
                    }
                    for (const cn of centerNumbers) {
                        const cnState = expectedTexts.get(cn.node);
                        if (cn.node.isConnected && cnState && cn.node.textContent === cnState.curText) {
                            cnState.curText = cn.origText;
                            cn.node.textContent = cn.origText;
                        }
                    }
                    removePieMask();
                    cleanupPieState();
                };
                const restore = () => {
                    for (const sl of sliceLabels) {
                        const elState = expectedTexts.get(sl.el);
                        if (elState) {
                            elState.curText = sl.origText;
                            elState.curOp = sl.origOpacity;
                        }
                        const tnState = expectedTexts.get(sl.textNode);
                        if (tnState) tnState.curText = sl.origText;
                        if (sl.textNode.isConnected) sl.textNode.textContent = sl.origText;
                        if (sl.el.isConnected) sl.el.style.opacity = sl.origOpacity;
                    }
                    for (const cn of centerNumbers) {
                        const cnState = expectedTexts.get(cn.node);
                        if (cnState) cnState.curText = cn.origText;
                        if (cn.node.isConnected) cn.node.textContent = cn.origText;
                    }
                    removePieMask();
                    cleanupPieState();
                };
                const svgRec = {
                    sig,
                    gd,
                    restore,
                    abort,
                    expectedPaths,
                    expectedTexts,
                    ownNodes,
                    isStillConnected: () => pieLayer.isConnected && centerNumbers.every((cn) => cn.node.isConnected),
                };
                activeSvgs.set(svg, restore);
                svgRecords.set(svg, svgRec);
                activeCancelers.add(restore);

                observeOnce(gd, () => {
                    if (state.cancelled || !svg.isConnected) {
                        activeCancelers.delete(restore);
                        return;
                    }
                    const startTime = performance.now();

                    const tick = (now) => {
                        if (state.cancelled || !svg.isConnected) {
                            activeCancelers.delete(restore);
                            return;
                        }
                        const elapsed = now - startTime;
                        const p = easeGentle(elapsed / PIE_DURATION_MS);
                        circleEl.setAttribute("stroke-dashoffset", String(circumference * (1 - p)));

                        const sliceOpacity = clamp((p - 0.12) / 0.3, 0, 1);
                        for (const sl of sliceLabels) {
                            const opStr = String(sliceOpacity);
                            const elState = expectedTexts.get(sl.el);
                            if (elState) elState.curOp = opStr;
                            sl.el.style.opacity = opStr;
                            if (sl.parsed) {
                                const val =
                                    sl.parsed.decimals === 0
                                        ? Math.round(sl.parsed.targetVal * p)
                                        : sl.parsed.targetVal * p;
                                const nextSlice =
                                    sl.parsed.prefix +
                                    formatNumber(val, sl.parsed.decimals, sl.parsed.useCommas) +
                                    sl.parsed.suffix;
                                if (elState) elState.curText = nextSlice;
                                const tnState = expectedTexts.get(sl.textNode);
                                if (tnState) tnState.curText = nextSlice;
                                sl.textNode.textContent = nextSlice;
                            }
                        }

                        for (const cn of centerNumbers) {
                            const val =
                                cn.parsed.decimals === 0
                                    ? Math.round(cn.parsed.targetVal * p)
                                    : cn.parsed.targetVal * p;
                            const nextCenter = formatNumber(val, cn.parsed.decimals, cn.parsed.useCommas);
                            const cnState = expectedTexts.get(cn.node);
                            if (cnState) cnState.curText = nextCenter;
                            cn.node.textContent = nextCenter;
                        }

                        if (elapsed >= PIE_DURATION_MS) {
                            restore();
                            settledSvgs.add(svg);
                            return;
                        }
                        state.rafId = requestAnimationFrame(tick);
                    };
                    state.rafId = requestAnimationFrame(tick);
                });

                return true;
            }

            function processPlotlyContainer(gd) {
                if (!isVisibleElement(gd)) return;
                const svg = gd.querySelector("svg.main-svg") || gd.querySelector("svg");
                if (!svg) return;
                if (!gd.querySelector("g.trace.bars, g.pielayer")) return;

                const nextSig = getPlotSignature(gd, svg);
                const existingRec = svgRecords.get(svg);

                if (performance.now() < themeFreezeUntil) {
                    if (activeSvgs.has(svg) && existingRec) {
                        if (existingRec.abort) existingRec.abort();
                        else if (existingRec.restore) existingRec.restore();
                    }
                    settledSvgs.add(svg);
                    svgRecords.set(svg, {
                        sig: nextSig,
                        gd,
                        restore: null,
                        abort: null,
                        expectedPaths: new WeakMap(),
                        expectedTexts: new WeakMap(),
                        ownNodes: new WeakSet(),
                        isStillConnected: () => svg.isConnected,
                    });
                    return;
                }

                if (activeSvgs.has(svg)) {
                    if (existingRec && nextSig === existingRec.sig && existingRec.isStillConnected()) {
                        return;
                    }
                    if (existingRec && existingRec.abort) {
                        existingRec.abort();
                    }
                    settledSvgs.delete(svg);
                    svgRecords.delete(svg);
                } else if (settledSvgs.has(svg)) {
                    if (existingRec && nextSig === existingRec.sig) {
                        return;
                    }
                    settledSvgs.delete(svg);
                    svgRecords.delete(svg);
                }

                if (svg.querySelector("g.trace.bars")) {
                    prepareBarChart(gd, svg, nextSig);
                } else if (svg.querySelector("g.pielayer")) {
                    preparePieChart(gd, svg, nextSig);
                }
            }

            function scanAll() {
                if (
                    document.documentElement.classList.contains("tp-theme-instant") ||
                    document.documentElement.classList.contains("tp-page-leaving")
                ) {
                    return;
                }
                checkThemeTransition();
                animateSectionReveal();
                document.querySelectorAll(".tp-kpi-value, .tp-kpi-delta").forEach(processKpiEl);
                document.querySelectorAll(".js-plotly-plot").forEach((gd) => {
                    if (!plotlyAfterplotBound.has(gd)) {
                        plotlyAfterplotBound.add(gd);
                        if (typeof gd.on === "function") {
                            gd.on("plotly_afterplot", () => scheduleScan(60));
                        } else if (typeof gd.addEventListener === "function") {
                            gd.addEventListener("plotly_afterplot", () => scheduleScan(60));
                        }
                    }
                    processPlotlyContainer(gd);
                });
            }

            function runScan() {
                if (isScanning) return;
                isScanning = true;
                try {
                    scanAll();
                } finally {
                    isScanning = false;
                }
            }

            function scheduleScan(delayMs = 80) {
                if (scanTimerId) return;
                scanTimerId = setTimeout(() => {
                    scanTimerId = 0;
                    if (
                        document.documentElement.classList.contains("tp-theme-instant") ||
                        document.documentElement.classList.contains("tp-page-leaving")
                    ) {
                        scheduleScan(120);
                        return;
                    }
                    runScan();
                }, delayMs);
            }

            function resetPageAnimations() {
                themeFreezeUntil = 0;
                kpiOrderCounter = 0;
                Array.from(activeCancelers).forEach((cancel) => cancel());
                activeCancelers.clear();
                kpiRecords = new WeakMap();
                settledSvgs = new WeakSet();
                activeSvgs = new WeakMap();
                svgRecords = new WeakMap();
                pendingCallbacks = new WeakMap();
                if (ioInstance) ioInstance.disconnect();
                runScan();
            }

            function consumePendingRefresh() {
                if (!pendingRefresh) return false;
                const elapsed = performance.now() - refreshRequestedAt;
                if (elapsed >= 4000) {
                    pendingRefresh = false;
                    return false;
                }
                if (elapsed < 180) return false;
                if (document.querySelector('[data-testid="stSpinner"]')) return false;
                pendingRefresh = false;
                if (refreshTimerId) {
                    clearTimeout(refreshTimerId);
                    refreshTimerId = 0;
                }
                return true;
            }

            function getPlotSvgForNode(node) {
                if (!node || !node.closest) return null;
                const plot = node.closest(".js-plotly-plot");
                if (!plot) return node.closest("svg");
                return plot.querySelector("svg.main-svg") || plot.querySelector("svg");
            }

            function isOwnAnimationMutation(m) {
                if (m.type === "attributes") {
                    if (
                        m.attributeName === "hidden" ||
                        m.attributeName === "aria-hidden" ||
                        m.attributeName === "data-tp-target"
                    ) {
                        return false;
                    }
                    const target = m.target;
                    const mainSvg = getPlotSvgForNode(target);
                    const svgRec = mainSvg ? svgRecords.get(mainSvg) : null;
                    if (!svgRec || !activeSvgs.has(mainSvg)) return false;
                    if (m.attributeName === "d") {
                        const exp = svgRec.expectedPaths.get(target);
                        return Boolean(exp && exp.curD === target.getAttribute("d"));
                    }
                    if (m.attributeName === "transform") {
                        const exp = svgRec.expectedTexts.get(target);
                        return Boolean(exp && exp.curTxf === target.getAttribute("transform"));
                    }
                    return false;
                }
                if (m.type === "characterData") {
                    const parent = m.target && m.target.parentElement;
                    if (!parent) return false;
                    const rec = kpiRecords.get(parent);
                    if (rec && (rec.state === "pending" || rec.state === "running")) {
                        return parent.textContent === rec.currentRendered;
                    }
                    const mainSvg = getPlotSvgForNode(parent);
                    const svgRec = mainSvg ? svgRecords.get(mainSvg) : null;
                    if (svgRec && activeSvgs.has(mainSvg)) {
                        const textParent = parent.closest ? parent.closest("text") : null;
                        const expDirect = svgRec.expectedTexts.get(parent);
                        const expText = textParent ? svgRec.expectedTexts.get(textParent) : null;
                        return Boolean(
                            (expDirect && expDirect.curText === parent.textContent) ||
                            (expText && expText.curText === m.target.textContent)
                        );
                    }
                    return false;
                }
                if (m.type === "childList" && m.target) {
                    const targetEl = m.target.nodeType === 1 ? m.target : m.target.parentElement;
                    if (!targetEl) return false;
                    const rec = kpiRecords.get(targetEl);
                    if (rec && (rec.state === "pending" || rec.state === "running")) {
                        return targetEl.textContent === rec.currentRendered;
                    }
                    const mainSvg = getPlotSvgForNode(targetEl);
                    const svgRec = mainSvg ? svgRecords.get(mainSvg) : null;
                    if (svgRec && activeSvgs.has(mainSvg)) {
                        if (svgRec.ownNodes.has(targetEl)) return true;
                        const exp = svgRec.expectedTexts.get(targetEl);
                        if (exp && exp.curText === targetEl.textContent) return true;
                        const added = Array.from(m.addedNodes || []);
                        const removed = Array.from(m.removedNodes || []);
                        const touched = added.concat(removed);
                        if (touched.length > 0 && touched.every((n) => svgRec.ownNodes.has(n))) {
                            return true;
                        }
                    }
                    return false;
                }
                return false;
            }

            document.addEventListener(
                "click",
                (e) => {
                    const target = e.target && e.target.closest
                        ? e.target.closest('div[class*="st-key-btn_refresh"] button, button[class*="st-key-btn_refresh"]')
                        : null;
                    if (!target) return;
                    pendingRefresh = true;
                    refreshRequestedAt = performance.now();
                    if (refreshTimerId) clearTimeout(refreshTimerId);
                    refreshTimerId = setTimeout(() => {
                        refreshTimerId = 0;
                        if (consumePendingRefresh()) {
                            resetPageAnimations();
                        }
                    }, 185);
                },
                true
            );

            const observeTarget = document.querySelector('[data-testid="stMainBlockContainer"]') || document.body;
            const mo = new MutationObserver((mutations) => {
                if (consumePendingRefresh()) {
                    resetPageAnimations();
                    return;
                }
                if (mutations.every(isOwnAnimationMutation)) return;
                scheduleScan(80);
            });
            mo.observe(observeTarget, {
                childList: true,
                subtree: true,
                characterData: false,
                attributes: true,
                attributeFilter: ["hidden", "aria-hidden", "data-tp-target"],
            });

            runScan();
        })();
        </script>
    """
