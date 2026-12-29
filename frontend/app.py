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

import html
from typing import Any

import streamlit as st

from frontend.api.client import (
    TechPulseClient,
    get_api_client,
)
from frontend.components.sidebar import NAVIGATION_PAGES, render_top_nav
from frontend.config import APP_TITLE
from frontend.styles.theme import (
    FONT_MONO,
    RADIUS_LG,
    RADIUS_SM,
    get_entrance_animation_script,
    get_static_css,
    get_theme_tokens,
    get_theme_vars_css,
    get_toggle_drag_script,
)
from frontend.views.job_explorer import (
    render_job_explorer as render_job_explorer_page,
)
from frontend.views.location_intelligence import (
    render_location_intelligence as render_location_intelligence_page,
)
from frontend.views.market_overview import render_market_overview as render_market_overview_page
from frontend.views.resume_analyzer import (
    render_resume_analyzer as render_resume_analyzer_page,
)
from frontend.views.skills_intelligence import (
    render_skills_intelligence as render_skills_intelligence_page,
)


def configure_page() -> None:
    """Set global Streamlit page configuration and inject centralized TechPulse CSS."""
    st.set_page_config(
        page_title=APP_TITLE,
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(get_static_css(), unsafe_allow_html=True)
    st.markdown(get_theme_vars_css(), unsafe_allow_html=True)
    st.html(get_toggle_drag_script(), unsafe_allow_javascript=True)
    st.html(get_entrance_animation_script(), unsafe_allow_javascript=True)


def render_disconnected_state(api_url: str) -> None:
    """Render an informative error screen when the backend API is unreachable."""
    safe_url = html.escape(str(api_url))
    st.markdown(
        f"""
        <div class="tp-disconnected-state" style="background-color: var(--tp-bg-card); border: 1px solid var(--tp-border-default); border-left: 4px solid var(--tp-danger); border-radius: {RADIUS_LG}; padding: 24px 28px; margin-top: 20px;">
            <div style="font-size: 1.15rem; font-weight: 700; color: var(--tp-text-primary); letter-spacing: -0.01em;">
                Unable to Connect to Server
            </div>
            <div style="color: var(--tp-text-secondary); font-size: 0.92rem; margin-top: 8px; line-height: 1.5;">
                The TechPulse dashboard cannot reach the backend API at
                <code style="background-color: var(--tp-bg-subtle); color: var(--tp-text-primary); padding: 2px 6px; border-radius: 4px;">{safe_url}</code>.
            </div>
            <div style="margin-top: 18px; padding-top: 16px; border-top: 1px solid var(--tp-border-default); font-size: 0.85rem; color: var(--tp-text-body);">
                <div style="font-weight: 600; color: var(--tp-text-primary); margin-bottom: 6px;">How to fix this:</div>
                <div>1. Make sure the backend server is running:</div>
                <div style="background-color: var(--tp-bg-subtle); border: 1px solid var(--tp-border-default); border-radius: {RADIUS_SM}; padding: 8px 12px; margin: 6px 0 10px 0; font-family: {FONT_MONO}; color: var(--tp-accent-primary);">
                    python -m uvicorn src.techpulse.api.main:app --reload
                </div>
                <div>2. If it is running on a different address, update the environment variable:</div>
                <div style="background-color: var(--tp-bg-subtle); border: 1px solid var(--tp-border-default); border-radius: {RADIUS_SM}; padding: 8px 12px; margin: 6px 0 0 0; font-family: {FONT_MONO}; color: var(--tp-accent-primary);">
                    $env:TECHPULSE_API_URL="http://127.0.0.1:8000"
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(ttl=10, show_spinner=False)
def check_backend_health(_client: TechPulseClient) -> bool:
    """Check backend health with a short 10-second TTL cache."""
    return _client.check_health()


def is_backend_healthy(client: TechPulseClient) -> bool:
    """
    Return cached backend health status, immediately clearing cache on failure
    so retries are never blocked by a stale negative health result.
    """
    healthy = check_backend_health(client)
    if not healthy:
        check_backend_health.clear()
    return healthy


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


def render_resume_skills(client: TechPulseClient) -> None:
    """Render Resume Skill Extractor dashboard view."""
    render_resume_analyzer_page(client)


def page_slot(selected_page: str) -> Any:
    """
    Return the container for the selected page, emptying every other page's slot.

    Streamlit keeps old elements on screen until a run finishes. With one shared
    area, parts of the previous page stayed visible while the next one loaded.
    """
    active: Any = None
    for page_name in NAVIGATION_PAGES:
        if page_name == selected_page:
            active = st.container(key=f"tp_page_{page_name.lower().replace(' ', '_')}")
        else:
            st.empty()
    return active


def main() -> None:
    """Main application lifecycle."""
    configure_page()

    client = get_api_client()
    is_healthy = is_backend_healthy(client)
    selected_page = render_top_nav(client, is_healthy=is_healthy)

    if not is_healthy:
        render_disconnected_state(client.base_url)
        return

    with page_slot(selected_page):
        if selected_page == "Market Overview":
            render_market_overview(client)
        elif selected_page == "Skills Intelligence":
            render_skills_intelligence(client)
        elif selected_page == "Location Intelligence":
            render_location_intelligence(client)
        elif selected_page == "Job Explorer":
            render_job_explorer(client)
        elif selected_page == "Resume Skills":
            render_resume_skills(client)


if __name__ == "__main__":
    main()
