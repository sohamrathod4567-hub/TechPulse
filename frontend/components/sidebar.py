"""
Sidebar Navigation and Status Component for TechPulse Dashboard.

Renders:
- TechPulse SVG brand mark, product name, and descriptor
- Icon-assisted pill navigation (without default radio circles)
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
    DANGER_BORDER,
    DANGER_SOFT,
    DANGER_TEXT,
    RADIUS_MD,
    SUCCESS,
    SUCCESS_BORDER,
    SUCCESS_SOFT,
    SUCCESS_TEXT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

NAVIGATION_ITEMS: Tuple[Tuple[str, str], ...] = (
    ("Market Overview", ":material/monitoring:"),
    ("Skills Intelligence", ":material/code:"),
    ("Location Intelligence", ":material/public:"),
    ("Job Explorer", ":material/work_outline:"),
)

NAVIGATION_PAGES: Tuple[str, ...] = tuple(label for label, _ in NAVIGATION_ITEMS)

_LOGO_SVG = (
    f'<svg width="28" height="28" viewBox="0 0 28 28" fill="none" '
    f'xmlns="http://www.w3.org/2000/svg">'
    f'<rect width="28" height="28" rx="7" fill="{ACCENT_PRIMARY}"/>'
    f'<path d="M6 15.5H10L12.5 9.5L15.5 18.5L18 13H22" '
    f'stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    f"</svg>"
)


def render_sidebar(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """
    Render the premium SaaS sidebar with branding, icon navigation, and footer status.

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
        # 1. Branding
        st.markdown(
            f"""
            <div style="display: flex; align-items: center; gap: 10px; padding: 4px 2px 16px 2px; border-bottom: 1px solid {BORDER_DEFAULT};">
                {_LOGO_SVG}
                <div>
                    <div style="font-size: 1.08rem; font-weight: 700; letter-spacing: -0.02em; color: {TEXT_PRIMARY}; line-height: 1.15;">
                        TechPulse
                    </div>
                    <div style="font-size: 0.72rem; font-weight: 500; color: {TEXT_SECONDARY}; margin-top: 1px;">
                        Job Market Intelligence
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        # 2. Navigation
        st.markdown(
            f"""
            <div style="font-size: 0.68rem; font-weight: 700; color: {TEXT_MUTED}; text-transform: uppercase; letter-spacing: 0.08em; padding: 0 6px 6px 6px;">
                Workspace
            </div>
            """,
            unsafe_allow_html=True,
        )

        active_page = st.session_state["active_page"]
        for page_name, icon_name in NAVIGATION_ITEMS:
            is_active = page_name == active_page
            nav_key = f"nav_btn_{page_name.lower().replace(' ', '_')}"
            if st.button(
                page_name,
                key=nav_key,
                icon=icon_name,
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                if st.session_state["active_page"] != page_name:
                    st.session_state["active_page"] = page_name
                    st.rerun()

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
                <div style="display: flex; align-items: center; gap: 8px; padding: 8px 12px; background-color: {bg_color}; border: 1px solid {border_color}; border-radius: {RADIUS_MD};">
                    <span style="width: 8px; height: 8px; border-radius: 999px; background-color: {dot_color}; display: inline-block; flex-shrink: 0;"></span>
                    <span style="font-size: 0.78rem; font-weight: 600; color: {text_color};">{status_label}</span>
                </div>
                <div style="margin-top: 10px; padding: 0 2px; font-size: 0.72rem; color: {TEXT_MUTED}; line-height: 1.45;">
                    <div>TechPulse v1.0.0</div>
                    <div style="word-break: break-all;">{safe_api_url}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return st.session_state["active_page"]
