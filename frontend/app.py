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
    TechPulseClient,
    get_api_client,
)
from frontend.components.sidebar import render_sidebar
from frontend.config import APP_TITLE
from frontend.styles.theme import get_global_css
from frontend.views.job_explorer import (
    render_job_explorer as render_job_explorer_page,
)
from frontend.views.location_intelligence import (
    render_location_intelligence as render_location_intelligence_page,
)
from frontend.views.market_overview import render_market_overview as render_market_overview_page
from frontend.views.skills_intelligence import (
    render_skills_intelligence as render_skills_intelligence_page,
)


def configure_page() -> None:
    """Set global Streamlit page configuration and inject centralized TechPulse CSS."""
    st.set_page_config(
        page_title=APP_TITLE,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(get_global_css(), unsafe_allow_html=True)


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
    render_skills_intelligence_page(client)


def render_location_intelligence(client: TechPulseClient) -> None:
    """Render Location Intelligence dashboard view."""
    render_location_intelligence_page(client)


def render_job_explorer(client: TechPulseClient) -> None:
    """Render Job Explorer dashboard view."""
    render_job_explorer_page(client)


def main() -> None:
    """Main application lifecycle."""
    configure_page()

    client = get_api_client()
    is_healthy = client.check_health()
    selected_page = render_sidebar(client, is_healthy=is_healthy)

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
