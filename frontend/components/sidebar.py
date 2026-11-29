"""
Sidebar Navigation and Status Component for TechPulse Dashboard.

Renders navigation options, system connection status indicator, and environment
details using centralized TechPulse design tokens.
"""

from __future__ import annotations

from typing import Optional

import streamlit as st

from frontend.api.client import TechPulseClient
from frontend.styles.theme import (
    BORDER_DEFAULT,
    DANGER,
    DANGER_BODY,
    DANGER_BORDER,
    DANGER_SOFT,
    DANGER_TEXT,
    RADIUS_MD,
    SUCCESS,
    SUCCESS_BODY,
    SUCCESS_BORDER,
    SUCCESS_SOFT,
    SUCCESS_TEXT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

# Navigation sections
NAVIGATION_PAGES = (
    "Market Overview",
    "Skills Intelligence",
    "Location Intelligence",
    "Job Explorer",
)


def render_sidebar(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """
    Render the dashboard sidebar with navigation and backend status indicator.

    Args:
        client: Active TechPulseClient instance.
        is_healthy: Optional pre-computed backend health status to avoid
            duplicate /health requests during a single rerun.

    Returns:
        str: Name of the selected navigation page.
    """
    with st.sidebar:
        # Application Branding
        st.markdown(
            f"""
            <div style="padding: 8px 0 18px 0; border-bottom: 1px solid {BORDER_DEFAULT};">
                <div style="font-size: 1.3rem; font-weight: 700; letter-spacing: 0.06em; color: {TEXT_PRIMARY};">
                    TECHPULSE
                </div>
                <div style="font-size: 0.78rem; font-weight: 500; color: {TEXT_SECONDARY}; margin-top: 3px;">
                    Job Market Explorer
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        # Backend Connection Status Check
        if is_healthy is None:
            is_healthy = client.check_health()
        api_url = client.base_url

        if is_healthy:
            status_html = f"""
            <div style="padding: 10px 14px; background-color: {SUCCESS_SOFT}; border: 1px solid {SUCCESS_BORDER}; border-left: 4px solid {SUCCESS}; border-radius: {RADIUS_MD}; margin-bottom: 22px;">
                <div style="font-size: 0.74rem; font-weight: 700; color: {SUCCESS_TEXT}; text-transform: uppercase; letter-spacing: 0.05em;">
                    Live Data: Connected
                </div>
                <div style="font-size: 0.78rem; color: {SUCCESS_BODY}; margin-top: 2px;">
                    Server is online and ready
                </div>
            </div>
            """
        else:
            status_html = f"""
            <div style="padding: 10px 14px; background-color: {DANGER_SOFT}; border: 1px solid {DANGER_BORDER}; border-left: 4px solid {DANGER}; border-radius: {RADIUS_MD}; margin-bottom: 22px;">
                <div style="font-size: 0.74rem; font-weight: 700; color: {DANGER_TEXT}; text-transform: uppercase; letter-spacing: 0.05em;">
                    Live Data: Offline
                </div>
                <div style="font-size: 0.78rem; color: {DANGER_BODY}; margin-top: 2px;">
                    Unable to reach the server
                </div>
            </div>
            """

        st.markdown(status_html, unsafe_allow_html=True)

        # Navigation Options
        st.markdown(
            f"""
            <div style="font-size: 0.72rem; font-weight: 700; color: {TEXT_SECONDARY}; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px;">
                Navigation
            </div>
            <div style="font-size: 0.78rem; color: {TEXT_MUTED}; margin-bottom: 10px;">
                Choose a section to explore:
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected_page = st.radio(
            label="Navigation Sections",
            options=NAVIGATION_PAGES,
            index=0,
            label_visibility="collapsed",
        )

        # Sidebar Footer Details
        st.markdown("<div style='height: 36px;'></div>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div style="border-top: 1px solid {BORDER_DEFAULT}; padding-top: 14px; font-size: 0.74rem; color: {TEXT_SECONDARY}; line-height: 1.5;">
                <div>TechPulse v1.0.0</div>
                <div style="word-break: break-all;">API: {api_url}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return selected_page
