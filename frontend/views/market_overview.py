"""
Market Overview View for TechPulse Frontend Dashboard.

Renders:
- Header with Title, Beginner-Friendly Subtitle, and Refresh Data Button
- Optional Quick Guide for new users
- 4 High-level KPI Cards (Total Jobs, Remote Jobs %, Companies, Locations)
- Top 10 Job Titles (Interactive horizontal bar chart)
- Top 10 Hiring Companies (Interactive horizontal bar chart)
- Remote Work Distribution (Interactive donut chart)
- Compact Market Summary section

Adheres strictly to the TechPulse light, clean SaaS theme and zero-emoji policy.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

import streamlit as st

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseAPIError,
    TechPulseClient,
)
from frontend.components.charts import (
    create_remote_distribution_chart,
    create_top_companies_chart,
    create_top_titles_chart,
)

logger = logging.getLogger("techpulse.frontend.views.market_overview")


# ---------------------------------------------------------------------------
# Streamlit Cached Data Fetchers
# ---------------------------------------------------------------------------


@st.cache_data(ttl=300, show_spinner=False)
def fetch_overview_data(_client: TechPulseClient) -> Dict[str, Any]:
    """Retrieve aggregate overview metrics with 5-minute caching."""
    return _client.get_analytics_overview()


@st.cache_data(ttl=300, show_spinner=False)
def fetch_remote_data(_client: TechPulseClient) -> Dict[str, Any]:
    """Retrieve remote work distribution metrics with 5-minute caching."""
    return _client.get_remote_distribution()


@st.cache_data(ttl=300, show_spinner=False)
def fetch_top_titles_data(_client: TechPulseClient, limit: int = 10) -> Dict[str, Any]:
    """Retrieve top job titles with 5-minute caching."""
    return _client.get_top_titles(limit=limit)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_top_companies_data(_client: TechPulseClient, limit: int = 10) -> Dict[str, Any]:
    """Retrieve top hiring companies with 5-minute caching."""
    return _client.get_top_companies(limit=limit)


def clear_market_overview_cache() -> None:
    """Invalidate all cached market overview data."""
    fetch_overview_data.clear()
    fetch_remote_data.clear()
    fetch_top_titles_data.clear()
    fetch_top_companies_data.clear()
    logger.info("Market overview cache cleared by user.")


# ---------------------------------------------------------------------------
# Component Renderers
# ---------------------------------------------------------------------------


def render_header() -> None:
    """Render the view header, plain-English subtitle, and refresh button."""
    col_title, col_action = st.columns([5, 1])

    with col_title:
        st.subheader("Market Overview")
        st.caption(
            "A simple snapshot of active tech job listings, top hiring companies, and remote work options."
        )

    with col_action:
        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
        if st.button(
            "Refresh Data",
            key="btn_refresh_market_overview",
            use_container_width=True,
            help="Fetch the latest numbers from the server",
        ):
            clear_market_overview_cache()
            st.rerun()


def render_quick_guide() -> None:
    """Render a collapsible quick-start guide for first-time users."""
    with st.expander("New here? How to read this dashboard", expanded=False):
        st.markdown(
            """
            - **Key Metrics (Top Row):** Quick totals showing how many jobs, remote roles, companies, and locations are currently tracked.
            - **Top Titles & Companies:** Hover over any bar to view the full name and exact number of open positions.
            - **Remote vs. On-Site Split:** Shows the share of fully remote jobs compared to on-site or hybrid roles.
            - **Fresh Data:** Numbers are cached for speed. Click **Refresh Data** in the top right anytime to pull the latest updates.
            """
        )


def render_kpi_cards(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    overview_err: Optional[str] = None,
) -> None:
    """
    Render 4 KPI metric cards across the top of the dashboard.

    Args:
        overview: Data from /analytics/overview.
        remote: Data from /analytics/remote-distribution.
        overview_err: Error message if overview retrieval failed.
    """
    if overview_err or not overview:
        st.error(
            f"Market KPI metrics unavailable. {overview_err or 'No data returned from backend.'}"
        )
        return

    total_jobs = int(overview.get("total_jobs", 0))
    remote_jobs = int(overview.get("remote_jobs", 0))
    unique_companies = int(overview.get("unique_companies", 0))
    unique_locations = int(overview.get("unique_locations", 0))

    if remote and "remote_percentage" in remote:
        remote_pct = float(remote.get("remote_percentage", 0.0))
    elif total_jobs > 0:
        remote_pct = round((remote_jobs / total_jobs) * 100, 1)
    else:
        remote_pct = 0.0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Jobs",
            value=f"{total_jobs:,}",
            help="Total active job listings currently tracked.",
        )
    with col2:
        st.metric(
            label="Remote Jobs",
            value=f"{remote_jobs:,}",
            delta=f"{remote_pct:.1f}% of total" if total_jobs > 0 else None,
            delta_color="off",
            help="Positions listed as fully remote.",
        )
    with col3:
        st.metric(
            label="Companies",
            value=f"{unique_companies:,}",
            help="Number of different companies actively hiring.",
        )
    with col4:
        st.metric(
            label="Locations",
            value=f"{unique_locations:,}",
            help="Number of distinct cities or regions with open roles.",
        )


def render_market_summary(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    has_errors: bool = False,
) -> None:
    """
    Render a compact market summary section synthesizing aggregate market metrics.

    Args:
        overview: Data from /analytics/overview.
        remote: Data from /analytics/remote-distribution.
        has_errors: Whether any component errors occurred during load.
    """
    st.markdown(
        """
        <div style="font-size: 1.05rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
            At-a-Glance Summary
        </div>
        <div style="font-size: 0.82rem; color: #64748b; margin-bottom: 14px;">
            Key takeaways from the current job market dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not overview:
        st.info("Market summary metrics are unavailable due to backend connection issues.")
        return

    total_jobs = int(overview.get("total_jobs", 0))
    unique_companies = int(overview.get("unique_companies", 0))
    unique_locations = int(overview.get("unique_locations", 0))

    if remote and "remote_percentage" in remote:
        remote_pct = float(remote.get("remote_percentage", 0.0))
        non_remote_pct = float(remote.get("non_remote_percentage", 0.0))
    elif total_jobs > 0:
        remote_jobs = int(overview.get("remote_jobs", 0))
        remote_pct = round((remote_jobs / total_jobs) * 100, 1)
        non_remote_pct = round(100.0 - remote_pct, 1)
    else:
        remote_pct = 0.0
        non_remote_pct = 0.0

    st.markdown(
        f"""
        <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-bottom: 16px;">
                <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px;">
                    <div style="font-size: 0.72rem; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em;">Total Job Listings</div>
                    <div style="font-size: 1.35rem; font-weight: 700; color: #0f172a; margin-top: 2px;">{total_jobs:,}</div>
                </div>
                <div style="background-color: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 12px 14px;">
                    <div style="font-size: 0.72rem; font-weight: 600; color: #1d4ed8; text-transform: uppercase; letter-spacing: 0.04em;">Remote Job Share</div>
                    <div style="font-size: 1.35rem; font-weight: 700; color: #2563eb; margin-top: 2px;">{remote_pct:.1f}%</div>
                </div>
                <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px;">
                    <div style="font-size: 0.72rem; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em;">Hiring Companies</div>
                    <div style="font-size: 1.35rem; font-weight: 700; color: #0f172a; margin-top: 2px;">{unique_companies:,}</div>
                </div>
                <div style="background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px;">
                    <div style="font-size: 0.72rem; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.04em;">Unique Locations</div>
                    <div style="font-size: 1.35rem; font-weight: 700; color: #0f172a; margin-top: 2px;">{unique_locations:,}</div>
                </div>
            </div>
            <div style="border-top: 1px solid #e2e8f0; padding-top: 14px; font-size: 0.88rem; color: #475569; line-height: 1.6;">
                There are currently <strong style="color: #0f172a;">{total_jobs:,}</strong> open tech jobs listed 
                across <strong style="color: #0f172a;">{unique_companies:,}</strong> companies in 
                <strong style="color: #0f172a;">{unique_locations:,}</strong> locations. 
                About <strong style="color: #2563eb;">{remote_pct:.1f}%</strong> of these roles are fully remote, 
                while <strong style="color: #334155;">{non_remote_pct:.1f}%</strong> are on-site or hybrid.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_market_overview(client: TechPulseClient) -> None:
    """
    Render the complete Market Overview dashboard page.

    Fetches data from:
    - /analytics/overview
    - /analytics/remote-distribution
    - /analytics/top-titles
    - /analytics/top-companies

    Handles loading indicators, component-isolated errors, and cache invalidation.

    Args:
        client: Configured TechPulseClient instance.
    """
    render_header()
    render_quick_guide()
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    overview_data: Optional[Dict[str, Any]] = None
    remote_data: Optional[Dict[str, Any]] = None
    titles_data: Optional[Dict[str, Any]] = None
    companies_data: Optional[Dict[str, Any]] = None

    overview_err: Optional[str] = None
    remote_err: Optional[str] = None
    titles_err: Optional[str] = None
    companies_err: Optional[str] = None

    with st.spinner("Loading the latest job market data..."):
        try:
            overview_data = fetch_overview_data(client)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            overview_err = str(exc)
            logger.warning("Error fetching overview: %s", exc)

        try:
            remote_data = fetch_remote_data(client)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            remote_err = str(exc)
            logger.warning("Error fetching remote distribution: %s", exc)

        try:
            titles_data = fetch_top_titles_data(client, limit=10)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            titles_err = str(exc)
            logger.warning("Error fetching top titles: %s", exc)

        try:
            companies_data = fetch_top_companies_data(client, limit=10)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            companies_err = str(exc)
            logger.warning("Error fetching top companies: %s", exc)

    # 1. Render KPI Cards
    render_kpi_cards(overview_data, remote_data, overview_err=overview_err)
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # 2. Charts Row 1: Top Job Titles and Top Hiring Companies
    col_titles, col_companies = st.columns(2, gap="large")

    with col_titles:
        st.markdown(
            """
            <div style="font-size: 1.05rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
                Most Common Job Titles
            </div>
            <div style="font-size: 0.82rem; color: #64748b; margin-bottom: 10px;">
                The 10 most frequently posted roles. Hover over a bar for the full title.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if titles_err:
            st.error(f"Failed to load job titles. {titles_err}")
        else:
            titles_list = (titles_data or {}).get("titles", [])
            fig_titles = create_top_titles_chart(titles_list, max_items=10)
            st.plotly_chart(fig_titles, use_container_width=True, config={"displayModeBar": False})

    with col_companies:
        st.markdown(
            """
            <div style="font-size: 1.05rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
                Top Hiring Companies
            </div>
            <div style="font-size: 0.82rem; color: #64748b; margin-bottom: 10px;">
                Companies with the most open positions. Hover for the full company name.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if companies_err:
            st.error(f"Failed to load hiring companies. {companies_err}")
        else:
            companies_list = (companies_data or {}).get("companies", [])
            fig_companies = create_top_companies_chart(companies_list, max_items=10)
            st.plotly_chart(fig_companies, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # 3. Charts Row 2: Remote Work Distribution and Market Summary
    col_remote, col_summary = st.columns(2, gap="large")

    with col_remote:
        st.markdown(
            """
            <div style="font-size: 1.05rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
                Remote vs. On-Site Split
            </div>
            <div style="font-size: 0.82rem; color: #64748b; margin-bottom: 10px;">
                Share of jobs that allow full-time remote work compared to on-site or hybrid roles.
            </div>
            """,
            unsafe_allow_html=True,
        )
        if remote_err:
            st.error(f"Failed to load remote distribution. {remote_err}")
        else:
            fig_remote = create_remote_distribution_chart(remote_data)
            st.plotly_chart(fig_remote, use_container_width=True, config={"displayModeBar": False})

    with col_summary:
        has_any_errors = bool(overview_err or remote_err or titles_err or companies_err)
        render_market_summary(overview_data, remote_data, has_errors=has_any_errors)
