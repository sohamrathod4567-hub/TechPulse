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
    '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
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
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

            /* Global canvas and typography */
            html, body, .stApp, .stMarkdown, button, input, select, textarea {{
                font-family: {FONT_FAMILY} !important;
            }}
            .stApp {{
                background-color: {BG_APP};
                color: {TEXT_PRIMARY};
                -webkit-font-smoothing: antialiased;
            }}

            /* Streamlit chrome cleanup (preserve sidebar toggle in header) */
            #MainMenu {{
                visibility: hidden;
            }}
            footer {{
                visibility: hidden;
            }}
            div[data-testid="stDecoration"] {{
                display: none;
            }}
            div[data-testid="stAppDeployButton"],
            [data-testid="stToolbarActions"] {{
                display: none !important;
            }}
            header[data-testid="stHeader"] {{
                background-color: transparent;
            }}

            /* Main content container width and responsive padding */
            .block-container {{
                padding-top: 1.75rem;
                padding-bottom: 3rem;
                padding-left: 2.25rem;
                padding-right: 2.25rem;
                max-width: 1320px;
            }}
            @media (max-width: 1024px) {{
                section[data-testid="stSidebar"] {{
                    width: 240px !important;
                    min-width: 240px !important;
                }}
                .block-container {{
                    padding-top: 1.25rem;
                    padding-left: 1.25rem;
                    padding-right: 1.25rem;
                }}
                div[data-testid="stHorizontalBlock"] {{
                    flex-wrap: wrap !important;
                    gap: 12px !important;
                }}
                div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {{
                    min-width: 160px !important;
                    flex: 1 1 180px !important;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding-top: 1.15rem;
                    padding-left: 1rem;
                    padding-right: 1rem;
                }}
            }}

            /* Sidebar shell */
            section[data-testid="stSidebar"] {{
                background-color: {BG_CARD};
                border-right: {CARD_BORDER};
            }}
            section[data-testid="stSidebar"] .block-container {{
                padding-top: 1.25rem;
                padding-bottom: 1.25rem;
                padding-left: 1rem;
                padding-right: 1rem;
            }}

            /* Sidebar navigation buttons */
            section[data-testid="stSidebar"] .stButton > button {{
                justify-content: flex-start;
                border-radius: {RADIUS_MD};
                padding: 0.5rem 0.75rem;
                font-size: 0.88rem;
                box-shadow: none;
                transition: background-color 0.12s ease, color 0.12s ease, border-color 0.12s ease;
            }}
            section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
                background-color: transparent;
                border: 1px solid transparent;
                color: {TEXT_SECONDARY};
                font-weight: 500;
            }}
            section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {{
                background-color: {BG_SUBTLE};
                color: {TEXT_PRIMARY};
                border-color: transparent;
            }}
            section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
                background-color: {ACCENT_PRIMARY_SOFT};
                border: 1px solid {ACCENT_PRIMARY_BORDER};
                border-left: 3px solid {ACCENT_PRIMARY};
                color: {ACCENT_PRIMARY_DARK};
                font-weight: 600;
            }}
            section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
                background-color: {ACCENT_PRIMARY_SOFT};
                border-color: {ACCENT_PRIMARY_BORDER};
                color: {ACCENT_PRIMARY_DARK};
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

            /* Plotly chart container (outer card owns border/shadow) */
            div[data-testid="stPlotlyChart"] {{
                background-color: transparent;
                border: none !important;
                border-radius: 0;
                padding: 0;
                box-shadow: none !important;
            }}

            /* Unified card containers (st.container(border=True)) */
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {BG_CARD};
                border-color: {BORDER_DEFAULT} !important;
                border-radius: {RADIUS_XL} !important;
                box-shadow: {CARD_SHADOW};
            }}

            /* Main area buttons */
            .stButton > button {{
                white-space: nowrap;
            }}
            .stButton > button[kind="secondary"] {{
                background-color: {BG_CARD};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_STRONG};
                border-radius: {RADIUS_MD};
                font-weight: 500;
                transition: all 0.15s ease-in-out;
            }}
            .stButton > button[kind="secondary"]:hover {{
                background-color: {BG_SUBTLE};
                border-color: {TEXT_MUTED};
                color: {TEXT_PRIMARY};
            }}
            .stButton > button[kind="primary"] {{
                background-color: {ACCENT_PRIMARY};
                color: {BG_CARD};
                border: 1px solid {ACCENT_PRIMARY};
                border-radius: {RADIUS_MD};
                font-weight: 500;
            }}
            .stButton > button[kind="primary"]:hover {{
                background-color: {ACCENT_PRIMARY_DARK};
                border-color: {ACCENT_PRIMARY_DARK};
                color: {BG_CARD};
            }}

            /* Expander & Inputs */
            div[data-testid="stExpander"] {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
            }}
            div[data-testid="stTextInput"] input,
            div[data-baseweb="select"] > div {{
                background-color: {BG_CARD} !important;
                border-color: {BORDER_DEFAULT} !important;
                border-radius: {RADIUS_MD} !important;
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            div[data-testid="stTextInput"] input:focus {{
                border-color: {ACCENT_PRIMARY} !important;
                box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
            }}
            div[data-testid="stDataFrame"] {{
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                overflow: hidden;
            }}

            /* Subtle horizontal rule */
            hr {{
                border-color: {BORDER_DEFAULT};
            }}

            /* Tab bar styling */
            div[data-testid="stTabs"] button[role="tab"] {{
                font-size: 0.88rem;
                font-weight: 500;
                color: {TEXT_SECONDARY};
                padding: 0.55rem 0.9rem;
            }}
            div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
                color: {ACCENT_PRIMARY} !important;
                font-weight: 600;
            }}

            /* Reusable TechPulse component classes */
            .tp-page-header {{
                padding-bottom: 12px;
            }}
            .tp-page-divider {{
                border-bottom: 1px solid {BORDER_DEFAULT};
                margin-bottom: 20px;
                width: 100%;
            }}
            .tp-page-eyebrow {{
                font-size: 0.68rem;
                font-weight: 600;
                color: {TEXT_MUTED};
                text-transform: uppercase;
                letter-spacing: 0.08em;
                margin-bottom: 3px;
            }}
            .tp-page-title {{
                font-size: 1.65rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.03em;
                line-height: 1.2;
            }}
            .tp-page-subtitle {{
                font-size: 0.9rem;
                color: {TEXT_SECONDARY};
                margin-top: 4px;
                line-height: 1.45;
            }}
            .tp-kpi-card {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                padding: 16px 18px;
                min-height: 114px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                box-shadow: {CARD_SHADOW};
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            .tp-kpi-card:hover {{
                border-color: {BORDER_STRONG};
                box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
            }}
            .tp-kpi-header {{
                display: flex;
                align-items: center;
                justify-content: space-between;
                gap: 8px;
            }}
            .tp-kpi-label {{
                font-size: 0.72rem;
                font-weight: 600;
                color: {TEXT_SECONDARY};
                text-transform: uppercase;
                letter-spacing: 0.06em;
            }}
            .tp-kpi-value {{
                font-size: 1.9rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.025em;
                font-variant-numeric: tabular-nums;
                margin-top: 6px;
                line-height: 1.15;
            }}
            .tp-kpi-delta {{
                font-size: 0.78rem;
                font-weight: 500;
                color: {TEXT_SECONDARY};
                margin-top: 5px;
            }}
            .tp-section-title {{
                font-size: 1.04rem;
                font-weight: 600;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.015em;
                margin-bottom: 2px;
            }}
            .tp-section-subtitle {{
                font-size: 0.8125rem;
                color: {TEXT_SECONDARY};
                line-height: 1.4;
                margin-bottom: 12px;
            }}
        </style>
    """
