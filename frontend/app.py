"""
TechPulse - Job Market Intelligence Platform.

Streamlit frontend communicating with the FastAPI backend via HTTP.
Features:
- Clean, light, easy-to-use SaaS theme.
- Zero emojis.
- Real-time backend connectivity detection and error handling.
- Multi-section sidebar navigation.
- Market Overview v1 and foundation views for Skills, Locations, and Jobs.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseClient,
    get_api_client,
)
from frontend.components.sidebar import render_sidebar
from frontend.config import APP_TITLE
from frontend.views.market_overview import render_market_overview as render_market_overview_page


def configure_page() -> None:
    """Set global Streamlit page configuration and inject custom light CSS."""
    st.set_page_config(
        page_title=APP_TITLE,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Clean light theme styling overrides (airy, high-contrast, no emojis)
    st.markdown(
        """
        <style>
            /* Global background and typography */
            .stApp {
                background-color: #f8fafc;
                color: #0f172a;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            }

            /* Sidebar styling */
            section[data-testid="stSidebar"] {
                background-color: #ffffff;
                border-right: 1px solid #e2e8f0;
            }

            /* Headers */
            h1, h2, h3, h4 {
                color: #0f172a !important;
                font-weight: 600 !important;
                letter-spacing: -0.02em !important;
            }

            /* Metric cards */
            div[data-testid="stMetric"] {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                padding: 16px 20px;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            }
            div[data-testid="stMetricLabel"] {
                color: #64748b !important;
                font-size: 0.78rem !important;
                font-weight: 600 !important;
                text-transform: uppercase;
                letter-spacing: 0.04em;
            }
            div[data-testid="stMetricValue"] {
                color: #0f172a !important;
                font-size: 1.85rem !important;
                font-weight: 700 !important;
            }

            /* Plotly chart container card look */
            div[data-testid="stPlotlyChart"] {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
                padding: 10px 12px 6px 12px;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            }

            /* Buttons */
            .stButton > button {
                background-color: #ffffff;
                color: #1e293b;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                font-weight: 500;
                transition: all 0.15s ease-in-out;
            }
            .stButton > button:hover {
                background-color: #f1f5f9;
                border-color: #94a3b8;
                color: #0f172a;
            }

            /* Expander */
            div[data-testid="stExpander"] {
                background-color: #ffffff;
                border: 1px solid #e2e8f0;
                border-radius: 10px;
            }

            /* Radio navigation in sidebar */
            div[data-testid="stRadio"] > div {
                gap: 6px;
            }
            div[data-testid="stRadio"] label {
                padding: 7px 12px;
                border-radius: 6px;
                transition: background-color 0.1s ease;
            }
            div[data-testid="stRadio"] label:hover {
                background-color: #f1f5f9;
            }

            /* Subtle horizontal rule */
            hr {
                border-color: #e2e8f0;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_disconnected_state(api_url: str) -> None:
    """Render an informative error screen when the backend API is unreachable."""
    st.markdown(
        f"""
        <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-left: 4px solid #ef4444; border-radius: 10px; padding: 24px 28px; margin-top: 20px; box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);">
            <div style="font-size: 1.15rem; font-weight: 700; color: #0f172a; letter-spacing: -0.01em;">
                Unable to Connect to Server
            </div>
            <div style="color: #475569; font-size: 0.92rem; margin-top: 8px; line-height: 1.5;">
                The TechPulse dashboard cannot reach the backend API at 
                <code style="background-color: #f1f5f9; color: #0f172a; padding: 2px 6px; border-radius: 4px;">{api_url}</code>.
            </div>
            <div style="margin-top: 18px; padding-top: 16px; border-top: 1px solid #e2e8f0; font-size: 0.85rem; color: #475569;">
                <div style="font-weight: 600; color: #0f172a; margin-bottom: 6px;">How to fix this:</div>
                <div>1. Make sure the backend server is running:</div>
                <div style="background-color: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px 12px; margin: 6px 0 10px 0; font-family: monospace; color: #2563eb;">
                    python -m uvicorn src.techpulse.api.main:app --reload
                </div>
                <div>2. If it is running on a different address, update the environment variable:</div>
                <div style="background-color: #f1f5f9; border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px 12px; margin: 6px 0 0 0; font-family: monospace; color: #2563eb;">
                    $env:TECHPULSE_API_URL="http://127.0.0.1:8000"
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_market_overview(client: TechPulseClient) -> None:
    """Render Market Overview dashboard view."""
    render_market_overview_page(client)


def render_skills_intelligence(client: TechPulseClient) -> None:
    """Render Skills Intelligence dashboard view."""
    st.subheader("Skills Intelligence")
    st.caption("See which technical skills and tools are most in demand.")

    try:
        skills_data = client.get_top_skills(limit=5)
        categories_data = client.get_skill_categories(limit=5)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Identified Skills", f"{skills_data.get('total_skills', 0):,}")
        with col2:
            st.metric("Skill Categories", f"{categories_data.get('total_categories', 0):,}")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px; font-size: 0.9rem; color: #475569; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
                <div style="color: #0f172a; font-weight: 600; margin-bottom: 6px;">Coming Soon</div>
                TechPulse tracks 66 technical skills across 9 engineering domains.
                Interactive skill charts and category breakdowns will be added in the next update.
            </div>
            """,
            unsafe_allow_html=True,
        )

    except (APIConnectionError, APIResponseError) as exc:
        st.error(f"Error loading skills intelligence: {exc}")


def render_location_intelligence(client: TechPulseClient) -> None:
    """Render Location Intelligence dashboard view."""
    st.subheader("Location Intelligence")
    st.caption("Explore where tech jobs are concentrated and which skills are popular in each city.")

    try:
        locations_data = client.get_locations(limit=5)
        st.metric("Active Locations", f"{locations_data.get('total_locations', 0):,}")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px; font-size: 0.9rem; color: #475569; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
                <div style="color: #0f172a; font-weight: 600; margin-bottom: 6px;">Coming Soon</div>
                Interactive city-by-city job counts and local skill demand comparisons will be added in an upcoming update.
            </div>
            """,
            unsafe_allow_html=True,
        )

    except (APIConnectionError, APIResponseError) as exc:
        st.error(f"Error loading location intelligence: {exc}")


def render_job_explorer(client: TechPulseClient) -> None:
    """Render Job Explorer dashboard view."""
    st.subheader("Job Explorer")
    st.caption("Browse, search, and inspect individual tech job listings.")

    try:
        jobs_data = client.get_jobs(skip=0, limit=5)
        st.metric("Total Indexed Jobs", f"{jobs_data.get('total', 0):,}")

        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
        st.markdown(
            """
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px; font-size: 0.9rem; color: #475569; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
                <div style="color: #0f172a; font-weight: 600; margin-bottom: 6px;">Coming Soon</div>
                Searchable job cards, filters, and detailed listing views will be added in an upcoming update.
            </div>
            """,
            unsafe_allow_html=True,
        )

    except (APIConnectionError, APIResponseError) as exc:
        st.error(f"Error loading job explorer: {exc}")


def main() -> None:
    """Main application lifecycle."""
    configure_page()

    client = get_api_client()
    selected_page = render_sidebar(client)

    # Check backend availability
    is_healthy = client.check_health()
    if not is_healthy:
        render_disconnected_state(client.base_url)
        return

    # Route navigation to respective view
    if selected_page == "Market Overview":
        render_market_overview(client)
    elif selected_page == "Skills Intelligence":
        render_skills_intelligence(client)
    elif selected_page == "Location Intelligence":
        render_location_intelligence(client)
    elif selected_page == "Job Explorer":
        render_job_explorer(client)


if __name__ == "__main__":
    main()
