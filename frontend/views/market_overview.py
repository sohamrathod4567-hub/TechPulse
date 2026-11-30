"""
Market Overview View for TechPulse Frontend Dashboard (Stage 3 Redesign).

Layout:
A. Dashboard Header (Title, Subtitle, Refresh Data button)
B. KPI Section (Total Jobs, Remote Jobs, Companies, Locations)
C. Main Analytics Section (2-column: Top Hiring Job Titles & Remote Distribution)
D. Hiring Companies Section (Dedicated full-width ranked horizontal bar chart)
E. Market Intelligence Summary (Compact insight cards + factual summary)

Adheres strictly to the TechPulse design system and zero-emoji policy.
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
from frontend.components.ui import (
    render_chart_card,
    render_info_card,
    render_kpi_card,
    render_page_header,
    render_section_header,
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
    """Render the Market Overview page header and refresh action."""
    if render_page_header(
        title="Market Overview",
        subtitle="Explore hiring activity, workforce demand and market distribution.",
        action_label="Refresh Data",
        action_key="btn_refresh_market_overview",
        action_help="Fetch the latest market metrics from the API",
    ):
        clear_market_overview_cache()
        st.rerun()


def render_kpi_cards(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    overview_err: Optional[str] = None,
) -> None:
    """
    Render 4 KPI cards across the top of Market Overview using render_kpi_card().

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

    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        render_kpi_card(
            label="Total Jobs",
            value=f"{total_jobs:,}",
            delta="Indexed active listings",
            help_text="Total active job listings currently tracked.",
            icon="jobs",
        )
    with col2:
        render_kpi_card(
            label="Remote Jobs",
            value=f"{remote_jobs:,}",
            delta=f"{remote_pct:.1f}% of total" if total_jobs > 0 else "0.0% of total",
            help_text="Positions listed as fully remote.",
            icon="remote",
        )
    with col3:
        render_kpi_card(
            label="Companies",
            value=f"{unique_companies:,}",
            delta="Active hiring employers",
            help_text="Distinct companies with active listings.",
            icon="companies",
        )
    with col4:
        render_kpi_card(
            label="Locations",
            value=f"{unique_locations:,}",
            delta="Geographic markets",
            help_text="Distinct cities or regions with open roles.",
            icon="locations",
        )


def render_market_summary(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    companies_data: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Render the Market Intelligence Summary section with compact insight cards.

    Args:
        overview: Data from /analytics/overview.
        remote: Data from /analytics/remote-distribution.
        companies_data: Optional data from /analytics/top-companies for concentration stats.
    """
    render_section_header(
        "Market Intelligence Summary",
        subtitle="Key indicators derived directly from current job market records.",
        margin_bottom="12px",
    )

    if not overview:
        render_info_card(
            title="Summary Unavailable",
            body="Market summary metrics cannot be displayed due to a backend connection error.",
            tone="warning",
        )
        return

    total_jobs = int(overview.get("total_jobs", 0))
    remote_jobs = int(overview.get("remote_jobs", 0))
    unique_companies = int(overview.get("unique_companies", 0))
    unique_locations = int(overview.get("unique_locations", 0))
    jobs_with_location = int(overview.get("jobs_with_location", 0))

    if remote and "remote_percentage" in remote:
        remote_pct = float(remote.get("remote_percentage", 0.0))
        non_remote_pct = float(remote.get("non_remote_percentage", 0.0))
    elif total_jobs > 0:
        remote_pct = round((remote_jobs / total_jobs) * 100, 1)
        non_remote_pct = round(100.0 - remote_pct, 1)
    else:
        remote_pct = 0.0
        non_remote_pct = 0.0

    # Hiring concentration from API data (avg jobs per company + top employer if present)
    avg_per_company = round(total_jobs / unique_companies, 1) if unique_companies > 0 else 0.0
    companies_list = (companies_data or {}).get("companies", [])
    if companies_list and total_jobs > 0:
        top_co = companies_list[0]
        top_name = str(top_co.get("company_name", "Top employer"))
        top_count = int(top_co.get("job_count", 0))
        concentration_val = f"{avg_per_company:.1f} / co"
        concentration_delta = f"Top: {top_name} ({top_count})"
    else:
        concentration_val = f"{avg_per_company:.1f} / co"
        concentration_delta = "Average listings per company"

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        render_kpi_card(
            label="Remote Job Share",
            value=f"{remote_pct:.1f}%",
            delta=f"{non_remote_pct:.1f}% on-site or hybrid",
            icon="remote",
        )
    with c2:
        render_kpi_card(
            label="Hiring Concentration",
            value=concentration_val,
            delta=concentration_delta,
            icon="trend",
        )
    with c3:
        render_kpi_card(
            label="Active Companies",
            value=f"{unique_companies:,}",
            delta=f"Across {total_jobs:,} listings",
            icon="companies",
        )
    with c4:
        render_kpi_card(
            label="Geographic Coverage",
            value=f"{unique_locations:,}",
            delta=f"{jobs_with_location:,} jobs with location",
            icon="locations",
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    render_info_card(
        title="Dataset Snapshot",
        body=(
            f"The live database currently indexes {total_jobs:,} job postings across "
            f"{unique_companies:,} employers and {unique_locations:,} locations. "
            f"Fully remote positions account for {remote_pct:.1f}% of listings, while "
            f"on-site and hybrid roles represent {non_remote_pct:.1f}%."
        ),
        tone="info",
    )


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_market_overview(client: TechPulseClient) -> None:
    """
    Render the redesigned Market Overview dashboard page.

    Fetches data from:
    - /analytics/overview
    - /analytics/remote-distribution
    - /analytics/top-titles
    - /analytics/top-companies
    """
    render_header()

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

    # B. KPI Section
    render_kpi_cards(overview_data, remote_data, overview_err=overview_err)
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # C. Main Analytics Section (2-column: Top Titles & Remote Distribution)
    col_titles, col_remote = st.columns(2, gap="large")

    with col_titles:
        if titles_err:
            with st.container(border=True):
                render_section_header(
                    "Top Hiring Job Titles",
                    subtitle="Most frequently listed technical roles ranked by open positions.",
                )
                st.error(f"Failed to load job titles. {titles_err}")
        else:
            titles_list = (titles_data or {}).get("titles", [])
            fig_titles = create_top_titles_chart(titles_list, max_items=10)
            render_chart_card(
                fig_titles,
                title="Top Hiring Job Titles",
                subtitle="Most frequently listed technical roles ranked by open positions.",
            )

    with col_remote:
        if remote_err:
            with st.container(border=True):
                render_section_header(
                    "Remote vs On-site/Hybrid Distribution",
                    subtitle="Share of fully remote positions compared to on-site or hybrid roles.",
                )
                st.error(f"Failed to load remote distribution. {remote_err}")
        else:
            fig_remote = create_remote_distribution_chart(remote_data)
            render_chart_card(
                fig_remote,
                title="Remote vs On-site/Hybrid Distribution",
                subtitle="Share of fully remote positions compared to on-site or hybrid roles.",
            )

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # D. Dedicated Hiring Companies Section
    if companies_err:
        with st.container(border=True):
            render_section_header(
                "Top Hiring Companies",
                subtitle="Leading organizations ranked by active technical job postings.",
            )
            st.error(f"Failed to load hiring companies. {companies_err}")
    else:
        companies_list = (companies_data or {}).get("companies", [])
        fig_companies = create_top_companies_chart(companies_list, max_items=10)
        render_chart_card(
            fig_companies,
            title="Top Hiring Companies",
            subtitle="Leading organizations ranked by active technical job postings.",
        )

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # E. Market Intelligence Summary
    render_market_summary(overview_data, remote_data, companies_data=companies_data)
