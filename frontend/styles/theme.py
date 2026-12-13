"""
Centralized Design Tokens and Global CSS for TechPulse Dashboard.

Provides a Crisp Swiss / Vercel Monochrome editorial light theme:
- Clean off-white paper canvas (#FAFAFA) with pure white elevated surfaces (#FFFFFF)
- Deep obsidian ink (#111111) and crisp secondary zinc typography (#52525B, #71717A)
- Ultra-thin 1px hairline borders (#E4E4E7) and flat architectural elevation
- Disciplined single cobalt accent (#2563EB) reserved for focal telemetry & active states
- Inter sans-serif + JetBrains Mono tabular numerals
- Zero-emoji policy
"""

from __future__ import annotations

from typing import Any, Dict

# ---------------------------------------------------------------------------
# Color Palette Tokens (Swiss / Vercel Monochrome)
# ---------------------------------------------------------------------------

BG_APP = "#FAFAFA"
BG_CARD = "#FFFFFF"
BG_SUBTLE = "#F4F4F5"

TEXT_PRIMARY = "#111111"
TEXT_BODY = "#27272A"
TEXT_SECONDARY = "#52525B"
TEXT_MUTED = "#71717A"

BORDER_DEFAULT = "#E4E4E7"
BORDER_STRONG = "#D4D4D8"

# Disciplined monochrome + single cobalt accent
INK_BLACK = "#111111"
ACCENT_PRIMARY = "#2563EB"
ACCENT_PRIMARY_DARK = "#1D4ED8"
ACCENT_PRIMARY_SOFT = "#EFF6FF"
ACCENT_PRIMARY_BORDER = "#BFDBFE"

ACCENT_SECONDARY = "#52525B"
ACCENT_SECONDARY_DARK = "#27272A"

SUCCESS = "#16A34A"
SUCCESS_TEXT = "#15803D"
SUCCESS_BODY = "#166534"
SUCCESS_SOFT = "#F0FDF4"
SUCCESS_BORDER = "#BBF7D0"

WARNING = "#D97706"
WARNING_TEXT = "#B45309"
WARNING_SOFT = "#FFFBEB"
WARNING_BORDER = "#FDE68A"

DANGER = "#DC2626"
DANGER_TEXT = "#B91C1C"
DANGER_BODY = "#991B1B"
DANGER_SOFT = "#FEF2F2"
DANGER_BORDER = "#FECACA"

# Chart-specific tokens (transparent plot on clean canvas + monochrome/cobalt series)
CHART_BG_COLOR = "rgba(0,0,0,0)"
PLOT_BG_COLOR = "rgba(0,0,0,0)"
CHART_GRID_COLOR = BORDER_DEFAULT
CHART_BAR_PRIMARY = "#18181B"
CHART_BAR_MUTED = "#A1A1AA"
CHART_BAR_MUTED_LIGHT = "#D4D4D8"

# ---------------------------------------------------------------------------
# Typography Tokens
# ---------------------------------------------------------------------------

FONT_FAMILY = (
    '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif'
)
FONT_MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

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
# Chart Layout Helper
# ---------------------------------------------------------------------------


def get_base_chart_layout(
    *,
    height: int = 340,
    margin: Dict[str, int] | None = None,
) -> Dict[str, Any]:
    """
    Return base Plotly layout dictionary aligned with Swiss Monochrome tokens.
    """
    return {
        "paper_bgcolor": CHART_BG_COLOR,
        "plot_bgcolor": PLOT_BG_COLOR,
        "height": height,
        "margin": margin or {"l": 8, "r": 24, "t": 12, "b": 16},
        "font": {"color": TEXT_PRIMARY, "family": FONT_FAMILY},
        "hoverlabel": {
            "bgcolor": BG_CARD,
            "bordercolor": BORDER_STRONG,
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
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

            /* Global canvas and typography */
            html, body, .stApp, .stMarkdown, button, input, select, textarea {{
                font-family: {FONT_FAMILY} !important;
            }}
            .stApp {{
                background-color: {BG_APP};
                color: {TEXT_PRIMARY};
                -webkit-font-smoothing: antialiased;
                -moz-osx-font-smoothing: grayscale;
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
                color: {TEXT_PRIMARY} !important;
                font-weight: 600 !important;
                letter-spacing: -0.025em !important;
            }}

            /* Top Navigation Header Bar Container & Buttons */
            div[data-testid="stHorizontalBlock"]:has(.tp-brand) {{
                align-items: center;
                border-bottom: 1px solid {BORDER_DEFAULT};
                padding-bottom: 6px;
                margin-bottom: 22px;
            }}
            div[class*="st-key-nav_btn_"] {{
                display: flex;
                justify-content: center;
            }}
            div[class*="st-key-nav_btn_"] button {{
                background-color: transparent !important;
                border: none !important;
                border-bottom: 2px solid transparent !important;
                border-radius: 0 !important;
                padding: 0.55rem 0.25rem !important;
                font-size: 0.85rem !important;
                box-shadow: none !important;
                min-height: 0 !important;
                white-space: nowrap !important;
                transition: color 0.14s ease, border-color 0.14s ease !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"] {{
                color: {TEXT_MUTED} !important;
                font-weight: 500 !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="secondary"]:hover {{
                color: {TEXT_PRIMARY} !important;
                background-color: transparent !important;
                border-bottom-color: {BORDER_STRONG} !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"] {{
                color: {TEXT_PRIMARY} !important;
                font-weight: 600 !important;
                border-bottom: 2px solid {INK_BLACK} !important;
                background-color: transparent !important;
            }}
            div[class*="st-key-nav_btn_"] button[kind="primary"]:hover {{
                color: {INK_BLACK} !important;
                background-color: transparent !important;
            }}

            /* Main area buttons (Monochrome high-craft controls) */
            .stButton > button {{
                white-space: nowrap;
                min-height: 36px;
                font-size: 0.825rem;
                border-radius: {RADIUS_MD};
                box-shadow: none !important;
            }}
            .stButton > button[kind="secondary"] {{
                background-color: {BG_CARD};
                color: {TEXT_PRIMARY};
                border: 1px solid {BORDER_DEFAULT};
                font-weight: 500;
                transition: background-color 0.14s ease, border-color 0.14s ease;
            }}
            .stButton > button[kind="secondary"]:hover {{
                background-color: {BG_SUBTLE};
                border-color: {BORDER_STRONG};
                color: {TEXT_PRIMARY};
            }}
            .stButton > button[kind="primary"] {{
                background-color: {INK_BLACK};
                color: {BG_CARD};
                border: 1px solid {INK_BLACK};
                font-weight: 500;
                transition: background-color 0.14s ease;
            }}
            .stButton > button[kind="primary"]:hover {{
                background-color: {TEXT_BODY};
                border-color: {TEXT_BODY};
                color: {BG_CARD};
            }}
            a[data-testid="stLinkButton"] {{
                border-radius: {RADIUS_MD} !important;
                background-color: {INK_BLACK} !important;
                border-color: {INK_BLACK} !important;
                color: {BG_CARD} !important;
                font-weight: 500 !important;
                font-size: 0.84rem !important;
            }}

            /* Plotly charts sit directly on the editorial grid with zero nested frames */
            div[data-testid="stPlotlyChart"] {{
                background-color: transparent !important;
                border: none !important;
                border-radius: 0 !important;
                padding: 0 !important;
                box-shadow: none !important;
            }}

            /* Bordered containers (reserved for structured filter bars & tables) */
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                background-color: {BG_CARD};
                border-color: {BORDER_DEFAULT} !important;
                border-radius: {RADIUS_LG} !important;
                box-shadow: none !important;
            }}

            /* Native Streamlit metric cards fallback */
            div[data-testid="stMetric"] {{
                background-color: {BG_CARD};
                border: {CARD_BORDER};
                border-radius: {RADIUS_LG};
                padding: 14px 18px;
                box-shadow: none;
            }}

            /* Inputs & Selectboxes */
            div[data-testid="stTextInput"] label,
            div[data-testid="stSelectbox"] label {{
                font-size: 0.74rem !important;
                font-weight: 600 !important;
                color: {TEXT_SECONDARY} !important;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }}
            div[data-testid="stTextInput"] input,
            div[data-baseweb="select"] > div {{
                background-color: {BG_CARD} !important;
                border-color: {BORDER_DEFAULT} !important;
                border-radius: {RADIUS_MD} !important;
                font-size: 0.85rem !important;
                color: {TEXT_PRIMARY} !important;
                transition: border-color 0.14s ease, box-shadow 0.14s ease;
            }}
            div[data-testid="stTextInput"] input:focus {{
                border-color: {INK_BLACK} !important;
                box-shadow: 0 0 0 2px rgba(17, 17, 17, 0.08) !important;
            }}

            /* DataFrames */
            div[data-testid="stDataFrame"] {{
                border: 1px solid {BORDER_DEFAULT};
                border-radius: {RADIUS_MD};
                overflow: hidden;
                background-color: {BG_CARD};
            }}

            /* Subtle horizontal rule */
            hr {{
                border: none;
                border-top: 1px solid {BORDER_DEFAULT};
                margin: 18px 0;
            }}

            /* Minimal Swiss Underline Tab Bar */
            div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
                gap: 24px;
                border-bottom: 1px solid {BORDER_DEFAULT};
            }}
            div[data-testid="stTabs"] button[role="tab"] {{
                font-size: 0.85rem;
                font-weight: 500;
                color: {TEXT_MUTED};
                padding: 0.5rem 0.1rem;
            }}
            div[data-testid="stTabs"] button[role="tab"]:hover {{
                color: {TEXT_PRIMARY};
            }}
            div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
                color: {INK_BLACK} !important;
                font-weight: 600;
            }}
            div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
                background-color: {INK_BLACK} !important;
                height: 2px !important;
            }}

            /* ---------------------------------------------------------------
               Reusable TechPulse Editorial Component Classes
               --------------------------------------------------------------- */

            .tp-topnav-bar {{
                border-bottom: 1px solid {BORDER_DEFAULT};
                margin-bottom: 22px;
                padding-bottom: 2px;
            }}
            .tp-brand {{
                display: flex;
                align-items: center;
                gap: 9px;
                padding: 6px 0;
                white-space: nowrap;
            }}
            .tp-brand-name {{
                font-size: 0.96rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.025em;
            }}
            .tp-brand-sep {{
                color: {BORDER_STRONG};
                font-size: 0.9rem;
            }}
            .tp-brand-sub {{
                font-size: 0.78rem;
                font-weight: 500;
                color: {TEXT_MUTED};
            }}
            .tp-status-pill {{
                display: inline-flex;
                align-items: center;
                justify-content: flex-end;
                gap: 7px;
                padding: 5px 10px;
                border-radius: {RADIUS_PILL};
                border: 1px solid {BORDER_DEFAULT};
                background-color: {BG_CARD};
                font-size: 0.72rem;
                font-weight: 500;
                color: {TEXT_SECONDARY};
                white-space: nowrap;
            }}
            .tp-page-header {{
                padding-bottom: 4px;
            }}
            .tp-page-eyebrow {{
                font-family: {FONT_MONO};
                font-size: 0.68rem;
                font-weight: 500;
                color: {TEXT_MUTED};
                text-transform: uppercase;
                letter-spacing: 0.08em;
                margin-bottom: 4px;
            }}
            .tp-page-title {{
                font-size: 1.75rem;
                font-weight: 700;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.035em;
                line-height: 1.15;
            }}
            .tp-page-subtitle {{
                font-size: 0.88rem;
                color: {TEXT_SECONDARY};
                margin-top: 5px;
                line-height: 1.45;
            }}
            .tp-page-divider {{
                border-bottom: 1px solid {BORDER_DEFAULT};
                margin-top: 14px;
                margin-bottom: 22px;
                width: 100%;
            }}

            /* Hairline Editorial Metric Block (no boxy icons or heavy shadows) */
            .tp-kpi-card {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER_DEFAULT};
                border-radius: {RADIUS_MD};
                padding: 15px 18px;
                min-height: 100px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                transition: border-color 0.14s ease;
            }}
            .tp-kpi-card:hover {{
                border-color: {BORDER_STRONG};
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
                color: {TEXT_MUTED};
                text-transform: uppercase;
                letter-spacing: 0.06em;
            }}
            .tp-kpi-value {{
                font-family: {FONT_MONO};
                font-size: 1.75rem;
                font-weight: 600;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.03em;
                font-variant-numeric: tabular-nums;
                margin-top: 6px;
                line-height: 1.1;
            }}
            .tp-kpi-delta {{
                font-size: 0.76rem;
                font-weight: 500;
                color: {TEXT_SECONDARY};
                margin-top: 6px;
            }}

            /* Borderless Editorial Section Headings */
            .tp-section-rule {{
                border-top: 1px solid {BORDER_DEFAULT};
                padding-top: 14px;
                margin-bottom: 6px;
            }}
            .tp-section-title {{
                font-size: 0.98rem;
                font-weight: 600;
                color: {TEXT_PRIMARY};
                letter-spacing: -0.015em;
                margin-bottom: 2px;
            }}
            .tp-section-subtitle {{
                font-size: 0.8rem;
                color: {TEXT_MUTED};
                line-height: 1.4;
                margin-bottom: 12px;
            }}

            /* Hairline Editorial Job Row (Feed list without heavy stacked boxes) */
            .tp-job-row {{
                padding: 14px 4px 10px 4px;
            }}
            .tp-job-divider {{
                border-bottom: 1px solid {BORDER_DEFAULT};
                margin-bottom: 4px;
            }}
            .tp-ledger-row {{
                display: flex;
                align-items: baseline;
                justify-content: space-between;
                padding: 11px 0;
                border-bottom: 1px solid {BORDER_DEFAULT};
                gap: 12px;
            }}
            .tp-ledger-row:last-child {{
                border-bottom: none;
            }}
            .tp-ledger-label {{
                font-size: 0.83rem;
                font-weight: 500;
                color: {TEXT_SECONDARY};
            }}
            .tp-ledger-meta {{
                font-size: 0.76rem;
                color: {TEXT_MUTED};
                margin-top: 1px;
            }}
            .tp-ledger-value {{
                font-family: {FONT_MONO};
                font-size: 0.95rem;
                font-weight: 600;
                color: {TEXT_PRIMARY};
                white-space: nowrap;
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
