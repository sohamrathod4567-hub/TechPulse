"""
Top Navigation Header Component for TechPulse Dashboard.

Renders a sleek Vercel/Linear-inspired top navigation bar:
- Monochrome TechPulse brand mark and workspace subtitle
- Horizontal underline navigation tabs (Market Overview, Skills, Locations, Job Explorer)
- Compact live API health status pill

Uses centralized TechPulse Swiss Monochrome tokens.
"""

from __future__ import annotations

from typing import Optional, Tuple

import streamlit as st

from frontend.api.client import TechPulseClient
from frontend.styles.theme import (
    DANGER,
    DANGER_TEXT,
    INK_BLACK,
    SUCCESS,
    TEXT_SECONDARY,
)

ANALYTICS_NAV_ITEMS: Tuple[Tuple[str, str], ...] = (
    ("Market Overview", ":material/monitoring:"),
    ("Skills Intelligence", ":material/code:"),
    ("Location Intelligence", ":material/public:"),
)

DISCOVERY_NAV_ITEMS: Tuple[Tuple[str, str], ...] = (
    ("Job Explorer", ":material/work_outline:"),
)

NAVIGATION_ITEMS: Tuple[Tuple[str, str], ...] = ANALYTICS_NAV_ITEMS + DISCOVERY_NAV_ITEMS
NAVIGATION_PAGES: Tuple[str, ...] = tuple(label for label, _ in NAVIGATION_ITEMS)

_LOGO_SVG = (
    f'<svg width="26" height="26" viewBox="0 0 32 32" fill="none" '
    f'xmlns="http://www.w3.org/2000/svg" style="flex-shrink: 0;">'
    f'<rect width="32" height="32" rx="7" fill="{INK_BLACK}"/>'
    f'<path d="M7 17.5H11.5L14.5 10.5L17.5 21L20.5 14.5H25" '
    f'stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    f"</svg>"
)


def render_top_nav(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """
    Render the minimal Swiss Monochrome top navigation bar and API status pill.

    Args:
        client: Active TechPulseClient instance.
        is_healthy: Optional pre-computed backend health status to avoid
            duplicate /health requests during a single rerun.

    Returns:
        str: Name of the selected navigation page.
    """
    if "active_page" not in st.session_state or st.session_state["active_page"] not in NAVIGATION_PAGES:
        st.session_state["active_page"] = NAVIGATION_PAGES[0]

    active_page = st.session_state["active_page"]

    col_brand, col_nav_0, col_nav_1, col_nav_2, col_nav_3, col_status = st.columns(
        [2.2, 1.35, 1.4, 1.55, 1.15, 1.45],
        gap="small",
    )

    with col_brand:
        st.markdown(
            f"""
            <div class="tp-brand">
                {_LOGO_SVG}
                <span class="tp-brand-name">TechPulse</span>
                <span class="tp-brand-sep">/</span>
                <span class="tp-brand-sub">Market Intelligence</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    nav_cols = (col_nav_0, col_nav_1, col_nav_2, col_nav_3)
    for col, (page_name, _icon_name) in zip(nav_cols, NAVIGATION_ITEMS):
        is_active = page_name == active_page
        nav_key = f"nav_btn_{page_name.lower().replace(' ', '_')}"
        with col:
            if st.button(
                page_name,
                key=nav_key,
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                if st.session_state["active_page"] != page_name:
                    st.session_state["active_page"] = page_name
                    st.rerun()

    if is_healthy is None:
        is_healthy = client.check_health()

    if is_healthy:
        dot_color = SUCCESS
        text_color = TEXT_SECONDARY
        status_label = "API Connected"
    else:
        dot_color = DANGER
        text_color = DANGER_TEXT
        status_label = "API Offline"

    with col_status:
        st.markdown(
            f"""
            <div style="display: flex; justify-content: flex-end; padding: 3px 0;">
                <span class="tp-status-pill">
                    <span style="width: 6px; height: 6px; border-radius: 999px; background-color: {dot_color}; display: inline-block; flex-shrink: 0;"></span>
                    <span style="color: {text_color};">{status_label}</span>
                    <span style="opacity: 0.55;">· v1.0</span>
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state["active_page"]


def render_sidebar(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """Backwards-compatible alias rendering the top navigation bar."""
    return render_top_nav(client, is_healthy=is_healthy)
