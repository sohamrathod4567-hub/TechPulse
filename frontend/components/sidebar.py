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
    ACCENT_PRIMARY_BORDER,
    ACCENT_PRIMARY_DARK,
    ACCENT_PRIMARY_SOFT,
    BG_APP,
    BORDER_DEFAULT,
    DANGER,
    DANGER_BORDER,
    DANGER_SOFT,
    DANGER_TEXT,
    RADIUS_LG,
    RADIUS_MD,
    SUCCESS,
    SUCCESS_BORDER,
    SUCCESS_SOFT,
    SUCCESS_TEXT,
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
        # 1. Distinctive Brand Card
        st.markdown(
            f"""
            <div style="background-color: {BG_APP}; border: 1px solid {BORDER_DEFAULT}; border-radius: {RADIUS_LG}; padding: 12px 14px; display: flex; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 14px;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    {_LOGO_SVG}
                    <div>
                        <div style="font-size: 1.06rem; font-weight: 700; letter-spacing: -0.025em; color: {TEXT_PRIMARY}; line-height: 1.15;">
                            TechPulse
                        </div>
                        <div style="font-size: 0.7rem; font-weight: 500; color: {TEXT_SECONDARY}; margin-top: 2px;">
                            Market Intelligence
                        </div>
                    </div>
                </div>
                <span style="background-color: {ACCENT_PRIMARY_SOFT}; border: 1px solid {ACCENT_PRIMARY_BORDER}; color: {ACCENT_PRIMARY_DARK}; font-size: 0.64rem; font-weight: 700; padding: 2px 7px; border-radius: 999px; letter-spacing: 0.04em;">
                    LIVE
                </span>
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
        safe_api_url = html.escape(client.base_url)

        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)

        if is_healthy:
            dot_color = SUCCESS
            bg_color = SUCCESS_SOFT
            border_color = SUCCESS_BORDER
            text_color = SUCCESS_TEXT
            status_label = "API Connected"
        else:
            dot_color = DANGER
            bg_color = DANGER_SOFT
            border_color = DANGER_BORDER
            text_color = DANGER_TEXT
            status_label = "API Offline"

        st.markdown(
            f"""
            <div style="border-top: 1px solid {BORDER_DEFAULT}; padding-top: 14px;">
                <div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 8px 12px; background-color: {bg_color}; border: 1px solid {border_color}; border-radius: {RADIUS_MD};">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="width: 8px; height: 8px; border-radius: 999px; background-color: {dot_color}; display: inline-block; flex-shrink: 0;"></span>
                        <span style="font-size: 0.78rem; font-weight: 600; color: {text_color};">{status_label}</span>
                    </div>
                    <span style="font-size: 0.68rem; font-weight: 600; color: {text_color}; opacity: 0.8;">v1.0</span>
                </div>
                <div style="margin-top: 8px; padding: 0 4px; font-size: 0.7rem; color: {TEXT_MUTED}; word-break: break-all;">
                    {safe_api_url}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return st.session_state["active_page"]
