"""
Sidebar Navigation and Status Component for TechPulse Dashboard.

Renders:
- Distinctive TechPulse brand card with SVG mark and intelligence badge
- Grouped icon-assisted pill navigation (Analytics vs Discovery)
- Compact bottom backend health indicator and version metadata

Uses centralized TechPulse design tokens.
"""

from __future__ import annotations

import html
from typing import Optional, Tuple

import streamlit as st

from frontend.api.client import TechPulseClient
from frontend.styles.theme import (
    ACCENT_PRIMARY,
    BORDER_DEFAULT,
    DANGER,
    DANGER_TEXT,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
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
    f'<svg width="32" height="32" viewBox="0 0 32 32" fill="none" '
    f'xmlns="http://www.w3.org/2000/svg">'
    f'<rect width="32" height="32" rx="8" fill="{ACCENT_PRIMARY}"/>'
    f'<path d="M7 17.5H11.5L14.5 10.5L17.5 21L20.5 14.5H25" '
    f'stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
    f"</svg>"
)


def _render_nav_group(group_title: str, items: Tuple[Tuple[str, str], ...], active_page: str) -> None:
    """Render a labeled navigation group of icon-assisted sidebar buttons."""
    st.markdown(
        f"""
        <div style="font-size: 0.67rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.08em; padding: 8px 8px 6px 8px;">
            {html.escape(group_title)}
        </div>
        """,
        unsafe_allow_html=True,
    )

    for page_name, icon_name in items:
        is_active = page_name == active_page
        nav_key = f"nav_btn_{page_name.lower().replace(' ', '_')}"
        if st.button(
            page_name,
            key=nav_key,
            icon=icon_name,
            type="primary" if is_active else "secondary",
            width="stretch",
        ):
            if st.session_state["active_page"] != page_name:
                st.session_state["active_page"] = page_name
                st.rerun()


def render_sidebar(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """
    Render the premium SaaS sidebar with grouped navigation and footer status.

    Args:
        client: Active TechPulseClient instance.
        is_healthy: Optional pre-computed backend health status to avoid
            duplicate /health requests during a single rerun.

    Returns:
        str: Name of the selected navigation page.
    """
    if "active_page" not in st.session_state or st.session_state["active_page"] not in NAVIGATION_PAGES:
        st.session_state["active_page"] = NAVIGATION_PAGES[0]

    with st.sidebar:
        # 1. Minimal Brand Header
        st.markdown(
            f"""
            <div style="padding: 4px 4px 16px 4px; border-bottom: 1px solid {BORDER_DEFAULT}; display: flex; align-items: center; gap: 10px; margin-bottom: 14px;">
                {_LOGO_SVG}
                <div>
                    <div style="font-size: 1.05rem; font-weight: 700; letter-spacing: -0.025em; color: {TEXT_PRIMARY}; line-height: 1.15;">
                        TechPulse
                    </div>
                    <div style="font-size: 0.72rem; font-weight: 500; color: {TEXT_SECONDARY}; margin-top: 1px;">
                        Market Intelligence
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 2. Grouped Navigation
        active_page = st.session_state["active_page"]
        _render_nav_group("Analytics", ANALYTICS_NAV_ITEMS, active_page)
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        _render_nav_group("Discovery", DISCOVERY_NAV_ITEMS, active_page)

        # 3. Bottom Section: Backend Connection Status & Version Metadata
        if is_healthy is None:
            is_healthy = client.check_health()

        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)

        if is_healthy:
            dot_color = SUCCESS
            text_color = TEXT_SECONDARY
            status_label = "API Connected"
            status_sublabel = "FastAPI Backend · Live"
        else:
            dot_color = DANGER
            text_color = DANGER_TEXT
            status_label = "API Offline"
            status_sublabel = "FastAPI Backend · Unreachable"

        st.markdown(
            f"""
            <div style="border-top: 1px solid {BORDER_DEFAULT}; padding-top: 12px;">
                <div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 4px 4px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="width: 7px; height: 7px; border-radius: 999px; background-color: {dot_color}; display: inline-block; flex-shrink: 0;"></span>
                        <span style="font-size: 0.76rem; font-weight: 500; color: {text_color};">{status_label}</span>
                    </div>
                    <span style="font-size: 0.7rem; color: {TEXT_MUTED};">v1.0</span>
                </div>
                <div style="margin-top: 3px; padding: 0 4px; font-size: 0.69rem; color: {TEXT_MUTED};">
                    {status_sublabel}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return st.session_state["active_page"]
