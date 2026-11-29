"""
Centralized Design Tokens and Global CSS for TechPulse Dashboard.

Provides a Linear/Stripe-inspired enterprise light theme:
- Crisp off-white canvas (#F8FAFC) with elevated pure-white cards (#FFFFFF)
- Deep slate ink (#0F172A) and muted secondary typography (#64748B)
- Hairline borders (#E2E8F0) and restrained shadows
- Electric blue (#2563EB) and sky (#0EA5E9) data accents
- Zero-emoji policy
"""

from __future__ import annotations

from typing import Any, Dict

# ---------------------------------------------------------------------------
# Color Palette Tokens
# ---------------------------------------------------------------------------

BG_APP = "#F8FAFC"
BG_CARD = "#FFFFFF"
BG_SUBTLE = "#F1F5F9"

TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#64748B"
TEXT_MUTED = "#94A3B8"
TEXT_BODY = "#334155"

BORDER_DEFAULT = "#E2E8F0"
BORDER_STRONG = "#CBD5E1"

ACCENT_PRIMARY = "#2563EB"
ACCENT_PRIMARY_DARK = "#1D4ED8"
ACCENT_PRIMARY_SOFT = "#EFF6FF"
ACCENT_PRIMARY_BORDER = "#BFDBFE"

ACCENT_SECONDARY = "#0EA5E9"
ACCENT_SECONDARY_DARK = "#0284C7"

SUCCESS = "#16A34A"
SUCCESS_TEXT = "#047857"
SUCCESS_BODY = "#065F46"
SUCCESS_SOFT = "#ECFDF5"
SUCCESS_BORDER = "#A7F3D0"

WARNING = "#D97706"
WARNING_TEXT = "#B45309"
WARNING_SOFT = "#FFFBEB"
WARNING_BORDER = "#FDE68A"

DANGER = "#EF4444"
DANGER_TEXT = "#B91C1C"
DANGER_BODY = "#991B1B"
DANGER_SOFT = "#FEF2F2"
DANGER_BORDER = "#FECACA"

# Chart-specific tokens
CHART_BG_COLOR = BG_CARD
PLOT_BG_COLOR = BG_CARD
CHART_GRID_COLOR = BORDER_DEFAULT
CHART_BAR_MUTED = "#94A3B8"
CHART_BAR_MUTED_LIGHT = "#CBD5E1"

# ---------------------------------------------------------------------------
# Typography Tokens
# ---------------------------------------------------------------------------

FONT_FAMILY = (
    '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
)
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace'

FONT_SIZE_XS = "0.75rem"
FONT_SIZE_SM = "0.82rem"
FONT_SIZE_BASE = "0.9rem"
FONT_SIZE_LG = "1.05rem"
FONT_SIZE_XL = "1.25rem"
FONT_SIZE_KPI = "1.8rem"

# ---------------------------------------------------------------------------
# Spacing, Radius, and Card Tokens
# ---------------------------------------------------------------------------

SPACE_XS = "4px"
SPACE_SM = "8px"
SPACE_MD = "16px"
SPACE_LG = "24px"
SPACE_XL = "32px"

RADIUS_SM = "6px"
RADIUS_MD = "8px"
RADIUS_LG = "10px"
RADIUS_XL = "12px"
RADIUS_PILL = "999px"

CARD_SHADOW = "0 1px 2px rgba(15, 23, 42, 0.04)"
CARD_SHADOW_ELEVATED = "0 1px 3px rgba(15, 23, 42, 0.06)"
CARD_BORDER = f"1px solid {BORDER_DEFAULT}"
CARD_PADDING = "18px 20px"


# ---------------------------------------------------------------------------
# Chart Layout Helper
# ---------------------------------------------------------------------------


def get_base_chart_layout(
    *,
    height: int = 340,
    margin: Dict[str, int] | None = None,
) -> Dict[str, Any]:
    """
    Return base Plotly layout dictionary aligned with TechPulse design tokens.
    """
    return {
        "paper_bgcolor": CHART_BG_COLOR,
        "plot_bgcolor": PLOT_BG_COLOR,
        "height": height,
        "margin": margin or {"l": 12, "r": 20, "t": 16, "b": 20},
        "font": {"color": TEXT_PRIMARY, "family": FONT_FAMILY},
        "hoverlabel": {
            "bgcolor": BG_CARD,
            "bordercolor": BORDER_DEFAULT,
            "font": {"color": TEXT_PRIMARY, "size": 12, "family": FONT_FAMILY},
        },
    }


# ---------------------------------------------------------------------------
# Global CSS Generator
# ---------------------------------------------------------------------------


def get_global_css() -> str:
    """
    Build the global CSS stylesheet for the TechPulse Streamlit application.

    Returns:
        str: Complete <style> block ready for st.markdown(..., unsafe_allow_html=True).
    """
    return f"""
        <style>
            /* Global canvas and typography */
            .stApp {{
                background-color: {BG_APP};
                color: {TEXT_PRIMARY};
                font-family: {FONT_FAMILY};
            }}

            /* Sidebar */
            section[data-testid="stSidebar"] {{
                background-color: {BG_CARD};
                border-right: {CARD_BORDER};
            }}

            /* Headings */
            h1, h2, h3, h4 {{
                color: {TEXT_PRIMARY} !important;
                font-weight: 600 !important;
                letter-spacing: -0.02em !important;
            }}

            /* Native Streamlit metric cards */
            div[data-testid="stMetric"] {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                padding: 16px 20px;
                box-shadow: {CARD_SHADOW};
            }}
            div[data-testid="stMetricLabel"] {{
                color: {TEXT_SECONDARY} !important;
                font-size: 0.78rem !important;
                font-weight: 600 !important;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }}
            div[data-testid="stMetricValue"] {{
                color: {TEXT_PRIMARY} !important;
                font-size: {FONT_SIZE_KPI} !important;
                font-weight: 700 !important;
            }}

            /* Plotly chart container */
            div[data-testid="stPlotlyChart"] {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                padding: 10px 12px 6px 12px;
                box-shadow: {CARD_SHADOW};
            }}

            /* Unified card containers (st.container(border=True)) */
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {BG_CARD};
                border-color: {BORDER_DEFAULT} !important;
                border-radius: {RADIUS_XL} !important;
                box-shadow: {CARD_SHADOW};
            }}

            /* Buttons */
            .stButton > button {{
                background-color: {BG_CARD};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_STRONG};
                border-radius: {RADIUS_MD};
                font-weight: 500;
                transition: all 0.15s ease-in-out;
            }}
            .stButton > button:hover {{
                background-color: {BG_SUBTLE};
                border-color: {TEXT_MUTED};
                color: {TEXT_PRIMARY};
            }}

            /* Expander */
            div[data-testid="stExpander"] {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
            }}

            /* Radio navigation in sidebar */
            div[data-testid="stRadio"] > div {{
                gap: 6px;
            }}
            div[data-testid="stRadio"] label {{
                padding: 7px 12px;
                border-radius: {RADIUS_SM};
                transition: background-color 0.1s ease;
            }}
            div[data-testid="stRadio"] label:hover {{
                background-color: {BG_SUBTLE};
            }}
            div[data-testid="stRadio"] label:has(input:checked) {{
                background-color: {ACCENT_PRIMARY_SOFT};
                border-left: 3px solid {ACCENT_PRIMARY};
                font-weight: 600;
            }}

            /* Subtle horizontal rule */
            hr {{
                border-color: {BORDER_DEFAULT};
            }}

            /* Reusable TechPulse component classes */
            .tp-kpi-card {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                padding: 16px 20px;
                box-shadow: {CARD_SHADOW};
            }}
            .tp-kpi-label {{
                font-size: 0.74rem;
                font-weight: 600;
                color: {TEXT_SECONDARY};
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }}
            .tp-kpi-value {{
                font-size: {FONT_SIZE_KPI};
                font-weight: 700;
                color: {TEXT_PRIMARY};
                margin-top: 4px;
                line-height: 1.2;
            }}
            .tp-kpi-delta {{
                font-size: {FONT_SIZE_XS};
                font-weight: 600;
                color: {ACCENT_PRIMARY};
                margin-top: 6px;
            }}
            .tp-section-title {{
                font-size: {FONT_SIZE_LG};
                font-weight: 600;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.01em;
                margin-bottom: 2px;
            }}
            .tp-section-subtitle {{
                font-size: {FONT_SIZE_SM};
                color: {TEXT_SECONDARY};
                margin-bottom: 12px;
            }}
        </style>
    """
