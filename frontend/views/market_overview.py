"""
Market Overview View for TechPulse Frontend Dashboard (Stage 5 Redesign).

Executive BI Layout:
- Hero Page Header with workspace eyebrow and Refresh Data action
- 4 Accent-Coded KPI Cards (Total Jobs, Remote Jobs, Companies, Locations)
- Primary Asymmetric Analytics Row (Top Hiring Companies 1.25fr + Remote Distribution 1fr)
- Secondary Balanced Row (Top Hiring Job Titles 1fr + Market Intelligence Summary 1fr)

Preserves all API calls, caching, calculations, and error isolation.
"""

from __future__ import annotations

import logging
from datetime import datetime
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
    get_clicked_bar,
    render_chart_card,
    render_info_card,
    render_kpi_card,
    render_page_header,
    render_section_header,
)
from frontend.styles.theme import ACCENT_PRIMARY, ACCENT_SECONDARY, SUCCESS
from frontend.views.job_explorer import open_jobs

logger = logging.getLogger("techpulse.frontend.views.market_overview")

# theme.py shows a pointer cursor on charts whose key contains "_link_chart".
COMPANIES_CHART_KEY = "mo_companies_link_chart"
TITLES_CHART_KEY = "mo_titles_link_chart"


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
    from frontend.views.location_intelligence import fetch_location_overview_data

    fetch_location_overview_data.clear()
    logger.info("Market overview cache cleared by user.")


# ---------------------------------------------------------------------------
# Component Renderers
# ---------------------------------------------------------------------------


def render_header() -> None:
    """Render the Market Overview page header and refresh action."""
    if render_page_header(
        title="Market Overview",
        subtitle="Who is hiring, for which roles, and how much of it is remote.",
        action_label="Refresh Data",
        action_key="btn_refresh_market_overview",
        action_help="Fetch the latest market metrics from the API",
    ):
        clear_market_overview_cache()
        st.rerun()


def _open_clicked_company() -> None:
    """Chart callback: show the jobs behind the clicked company bar."""
    company = get_clicked_bar(COMPANIES_CHART_KEY)
    if company:
        open_jobs(company=company)


def _open_clicked_title() -> None:
    """Chart callback: show the jobs whose title contains the clicked one."""
    title = get_clicked_bar(TITLES_CHART_KEY)
    if title:
        open_jobs(title=title)


def format_last_updated(raw_date: Any) -> Optional[str]:
    """Format an ISO timestamp as '25 Dec 2026', or None when missing or invalid."""
    if not isinstance(raw_date, str) or not raw_date.strip():
        return None
    try:
        parsed = datetime.fromisoformat(raw_date.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return f"{parsed.day} {parsed.strftime('%b %Y')}"


def render_kpi_cards(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    overview_err: Optional[str] = None,
) -> None:
    """
    Render 4 accent-coded KPI cards across the top of Market Overview.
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
            delta="Collected listings",
            help_text="Jobs found in the last 30 days of collection. Older listings are hidden.",
            icon="jobs",
            accent_color=ACCENT_PRIMARY,
        )
    with col2:
        render_kpi_card(
            label="Remote Jobs",
            value=f"{remote_jobs:,}",
            delta=f"{remote_pct:.1f}% of total" if total_jobs > 0 else "0.0% of total",
            help_text="Positions listed as fully remote.",
            icon="remote",
            accent_color=ACCENT_SECONDARY,
        )
    with col3:
        render_kpi_card(
            label="Companies",
            value=f"{unique_companies:,}",
            delta="Hiring employers",
            help_text="Distinct companies with collected listings.",
            icon="companies",
            accent_color=ACCENT_PRIMARY,
        )
    with col4:
        render_kpi_card(
            label="Locations",
            value=f"{unique_locations:,}",
            delta="Cities and regions",
            help_text="Distinct cities or regions with collected listings.",
            icon="locations",
            accent_color=SUCCESS,
        )


def render_market_summary(
    overview: Optional[Dict[str, Any]],
    remote: Optional[Dict[str, Any]],
    companies_data: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Render the Market Intelligence Summary section with a 2x2 insight grid and snapshot.
    """
    render_section_header(
        "Market Intelligence Summary",
        subtitle="Key figures from jobs found in the last 30 days of collection.",
        margin_bottom="14px",
        with_rule=True,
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

    avg_per_company = round(total_jobs / unique_companies, 1) if unique_companies > 0 else 0.0
    loc_coverage_pct = round((jobs_with_location / total_jobs) * 100, 1) if total_jobs > 0 else 0.0
    non_remote_jobs = max(0, total_jobs - remote_jobs)
    companies_list = (companies_data or {}).get("companies", [])
    if companies_list and total_jobs > 0:
        top_co = companies_list[0]
        top_name = str(top_co.get("company_name", "Top employer"))
        top_count = int(top_co.get("job_count", 0))
        top_share_pct = round((top_count / total_jobs) * 100, 1)
        concentration_val = f"{avg_per_company:.1f}"
        concentration_delta = f"Top: {top_name} ({top_count})"
        top_share_val = f"{top_share_pct:.1f}%"
        top_share_delta = f"{top_name} ({top_count} roles)"
    else:
        concentration_val = f"{avg_per_company:.1f}"
        concentration_delta = "Average listings per company"
        top_share_val = "0.0%"
        top_share_delta = "No top employer data"

    r1_c1, r1_c2 = st.columns(2, gap="small")
    with r1_c1:
        render_kpi_card(
            label="On-Site / Hybrid",
            value=f"{non_remote_pct:.1f}%",
            delta=f"{non_remote_jobs:,} of {total_jobs:,} listings",
            icon="remote",
            accent_color=ACCENT_SECONDARY,
        )
    with r1_c2:
        render_kpi_card(
            label="Jobs per Company",
            value=concentration_val,
            delta=concentration_delta,
            icon="trend",
            accent_color=ACCENT_PRIMARY,
        )

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    r2_c1, r2_c2 = st.columns(2, gap="small")
    with r2_c1:
        render_kpi_card(
            label="Top Employer Share",
            value=top_share_val,
            delta=top_share_delta,
            icon="companies",
            accent_color=ACCENT_PRIMARY,
        )
    with r2_c2:
        render_kpi_card(
            label="Location Coverage",
            value=f"{loc_coverage_pct:.1f}%",
            delta=f"{jobs_with_location:,} jobs with a location",
            icon="locations",
            accent_color=SUCCESS,
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    render_info_card(
        title="Dataset Snapshot",
        body=(
            f"TechPulse shows {total_jobs:,} job postings across "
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
    Render the Stage 5 Market Overview dashboard page.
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

    # 1. KPI Strip
    render_kpi_cards(overview_data, remote_data, overview_err=overview_err)
    last_updated = format_last_updated((overview_data or {}).get("last_updated"))
    collected_label = f"Last collected {last_updated} · " if last_updated else ""
    st.caption(
        f"{collected_label}Jobs not seen for 30 days are hidden · "
        "Job data from [Arbeitnow](https://www.arbeitnow.com)"
    )
    st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)

    # 2. Primary Executive Row: Prominent Top Hiring Companies + Remote Distribution
    col_companies, col_remote = st.columns([1.25, 1], gap="large")

    with col_companies:
        if companies_err:
            render_section_header(
                "Top Hiring Companies",
                subtitle="Leading organizations ranked by technical job postings.",
                with_rule=True,
            )
            st.error(f"Failed to load hiring companies. {companies_err}")
        else:
            companies_list = (companies_data or {}).get("companies", [])
            fig_companies = create_top_companies_chart(companies_list, max_items=10)
            render_chart_card(
                fig_companies,
                title="Top Hiring Companies",
                subtitle="Ranked by technical job postings. Click a bar to see those jobs.",
                on_click=_open_clicked_company if companies_list else None,
                key=COMPANIES_CHART_KEY,
            )

    with col_remote:
        if remote_err:
            render_section_header(
                "Remote vs On-site/Hybrid Distribution",
                subtitle="Share of fully remote positions compared to on-site or hybrid roles.",
                with_rule=True,
            )
            st.error(f"Failed to load remote distribution. {remote_err}")
        else:
            fig_remote = create_remote_distribution_chart(remote_data)
            render_chart_card(
                fig_remote,
                title="Remote vs On-site/Hybrid Distribution",
                subtitle="Share of fully remote positions compared to on-site or hybrid roles.",
            )

    st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)

    # 3. Secondary Row: Top Hiring Job Titles + Market Intelligence Summary
    col_titles, col_summary = st.columns(2, gap="large")

    with col_titles:
        if titles_err:
            render_section_header(
                "Top Hiring Job Titles",
                subtitle="Most frequently listed job titles ranked by number of postings.",
                with_rule=True,
            )
            st.error(f"Failed to load job titles. {titles_err}")
        else:
            titles_list = (titles_data or {}).get("titles", [])
            fig_titles = create_top_titles_chart(titles_list, max_items=10)
            render_chart_card(
                fig_titles,
                title="Top Hiring Job Titles",
                subtitle=(
                    "Most common exact titles. "
                    "Click a bar to see every job with those words in its title."
                ),
                on_click=_open_clicked_title if titles_list else None,
                key=TITLES_CHART_KEY,
            )

    with col_summary:
        render_market_summary(overview_data, remote_data, companies_data=companies_data)
