"""
Sidebar Navigation and Status Component for TechPulse Dashboard.

Renders navigation options, system connection status indicator, and environment
details adhering to a clean, light, user-friendly SaaS aesthetic.
"""

from __future__ import annotations

from typing import Optional

import streamlit as st

from frontend.api.client import TechPulseClient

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
            """
            <div style="padding: 8px 0 18px 0; border-bottom: 1px solid #e2e8f0;">
                <div style="font-size: 1.3rem; font-weight: 700; letter-spacing: 0.06em; color: #0f172a;">
                    TECHPULSE
                </div>
                <div style="font-size: 0.78rem; font-weight: 500; color: #64748b; margin-top: 3px;">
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
            status_html = """
            <div style="padding: 10px 14px; background-color: #ecfdf5; border: 1px solid #a7f3d0; border-left: 4px solid #10b981; border-radius: 8px; margin-bottom: 22px;">
                <div style="font-size: 0.74rem; font-weight: 700; color: #047857; text-transform: uppercase; letter-spacing: 0.05em;">
                    Live Data: Connected
                </div>
                <div style="font-size: 0.78rem; color: #065f46; margin-top: 2px;">
                    Server is online and ready
                </div>
            </div>
            """
        else:
            status_html = """
            <div style="padding: 10px 14px; background-color: #fef2f2; border: 1px solid #fecaca; border-left: 4px solid #ef4444; border-radius: 8px; margin-bottom: 22px;">
                <div style="font-size: 0.74rem; font-weight: 700; color: #b91c1c; text-transform: uppercase; letter-spacing: 0.05em;">
                    Live Data: Offline
                </div>
                <div style="font-size: 0.78rem; color: #991b1b; margin-top: 2px;">
                    Unable to reach the server
                </div>
            </div>
            """

        st.markdown(status_html, unsafe_allow_html=True)

        # Navigation Options
        st.markdown(
            """
            <div style="font-size: 0.72rem; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 4px;">
                Navigation
            </div>
            <div style="font-size: 0.78rem; color: #94a3b8; margin-bottom: 10px;">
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
            <div style="border-top: 1px solid #e2e8f0; padding-top: 14px; font-size: 0.74rem; color: #64748b; line-height: 1.5;">
                <div>TechPulse v1.0.0</div>
                <div style="word-break: break-all;">API: {api_url}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        return selected_page
