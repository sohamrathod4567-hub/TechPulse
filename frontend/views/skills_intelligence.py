"""
Skills Intelligence View for TechPulse Frontend Dashboard (Stage 5 Redesign).

Layout:
- Header with workspace eyebrow and Refresh Data action
- 3 Accent-Coded KPI Cards (Total Active Skills, Total Skill Categories, Total Associations)
- Primary Asymmetric Row (Top 15 Demanded Skills with top-3 highlights + Category Coverage)
- Full-width Skills by Category grouped bar chart
- Structured Skill Exploration Section with search input, category filter, and data table

Preserves all API calls, caching, calculations, and error isolation.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

import streamlit as st

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseAPIError,
    TechPulseClient,
)
from frontend.components.charts import (
    create_category_coverage_chart,
    create_skills_by_category_chart,
    create_top_skills_chart,
)
from frontend.components.ui import (
    render_chart_card,
    render_data_table,
    render_filter_panel,
    render_kpi_card,
    render_page_header,
    render_section_header,
    render_status_badge,
)
from frontend.styles.theme import ACCENT_PRIMARY, ACCENT_SECONDARY, SUCCESS

logger = logging.getLogger("techpulse.frontend.views.skills_intelligence")


# ---------------------------------------------------------------------------
# Streamlit Cached Data Fetchers
# ---------------------------------------------------------------------------


@st.cache_data(ttl=300, show_spinner=False)
def fetch_top_skills_data(_client: TechPulseClient, limit: int = 50) -> Dict[str, Any]:
    """Retrieve top demanded technical skills with 5-minute caching."""
    return _client.get_top_skills(limit=limit)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_skill_categories_data(_client: TechPulseClient, limit: int = 50) -> Dict[str, Any]:
    """Retrieve skill category analytics with 5-minute caching."""
    return _client.get_skill_categories(limit=limit)


def clear_skills_intelligence_cache() -> None:
    """Invalidate all cached skills intelligence data."""
    fetch_top_skills_data.clear()
    fetch_skill_categories_data.clear()
    logger.info("Skills intelligence cache cleared by user.")


# ---------------------------------------------------------------------------
# Data Transformation Helpers
# ---------------------------------------------------------------------------


def compute_total_associations(
    categories_data: Optional[Dict[str, Any]],
) -> Optional[int]:
    """
    Compute total job-skill associations across all returned skill categories.

    Returns None when categories_data is missing to avoid misleading zero values.
    """
    if not isinstance(categories_data, dict):
        return None
    categories = categories_data.get("categories")
    if not isinstance(categories, list):
        return None
    return sum(int(item.get("total_job_associations", 0)) for item in categories)


def prepare_skills_table_rows(
    skills_list: Optional[List[Dict[str, Any]]],
    selected_category: str = "All Categories",
    search_query: str = "",
) -> List[Dict[str, Any]]:
    """
    Transform raw skill items from /analytics/top-skills into clean table rows.

    Args:
        skills_list: List of skill dicts with 'skill', 'category', and 'job_count'.
        selected_category: Optional category filter; 'All Categories' returns all rows.
        search_query: Optional case-insensitive substring filter on skill name.

    Returns:
        List[Dict[str, Any]]: Formatted table rows sorted by job count descending.
    """
    if not skills_list:
        return []

    query = (search_query or "").strip().lower()

    filtered = [
        item
        for item in skills_list
        if (
            selected_category == "All Categories"
            or str(item.get("category", "")) == selected_category
        )
        and (not query or query in str(item.get("skill", "")).lower())
    ]

    sorted_items = sorted(
        filtered,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )

    return [
        {
            "Skill": str(item.get("skill", "Unknown")),
            "Category": str(item.get("category", "Uncategorized")),
            "Jobs Requiring Skill": int(item.get("job_count", 0)),
        }
        for item in sorted_items
    ]


# ---------------------------------------------------------------------------
# Component Renderers
# ---------------------------------------------------------------------------


def render_header() -> None:
    """Render the Skills Intelligence page header and refresh button."""
    if render_page_header(
        eyebrow="Analytics / Taxonomy & Demand",
        title="Skills Intelligence",
        subtitle="Canonical technical skill demand rankings, category coverage, and searchable skill explorer.",
        action_label="Refresh Data",
        action_key="btn_refresh_skills_intelligence",
        action_help="Fetch the latest skill analytics from the server",
    ):
        clear_skills_intelligence_cache()
        st.rerun()


def render_kpi_cards(
    skills_data: Optional[Dict[str, Any]],
    categories_data: Optional[Dict[str, Any]],
    skills_err: Optional[str] = None,
    categories_err: Optional[str] = None,
) -> None:
    """
    Render 3 KPI cards for Skills Intelligence without displaying fake zeros on error.
    """
    if skills_err and categories_err:
        st.error(
            f"Skills KPI metrics unavailable. Skills error: {skills_err} | Categories error: {categories_err}"
        )
        return

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        if skills_err or not isinstance(skills_data, dict):
            st.error(f"Active skills unavailable. {skills_err or 'No data returned.'}")
        else:
            total_active_skills = int(skills_data.get("total_skills", 0))
            render_kpi_card(
                label="Total Active Skills",
                value=f"{total_active_skills:,}",
                delta="Detected in active listings",
                help_text="Distinct technical skills detected in at least one job listing.",
                icon="trend",
                accent_color=ACCENT_PRIMARY,
            )

    with col2:
        if categories_err or not isinstance(categories_data, dict):
            st.error(f"Skill categories unavailable. {categories_err or 'No data returned.'}")
        else:
            total_categories = int(categories_data.get("total_categories", 0))
            render_kpi_card(
                label="Total Skill Categories",
                value=f"{total_categories:,}",
                delta="Engineering domains",
                help_text="Distinct skill domains represented in active job postings.",
                icon="companies",
                accent_color=ACCENT_SECONDARY,
            )

    with col3:
        total_associations = compute_total_associations(categories_data)
        if categories_err or total_associations is None:
            st.error(f"Job-skill associations unavailable. {categories_err or 'No data returned.'}")
        else:
            render_kpi_card(
                label="Total Job-Skill Associations",
                value=f"{total_associations:,}",
                delta="Mapped skill requirements",
                help_text="Total skill requirements detected across all indexed job listings.",
                icon="jobs",
                accent_color=SUCCESS,
            )


def render_skills_table(
    skills_data: Optional[Dict[str, Any]],
    skills_err: Optional[str] = None,
) -> None:
    """Render a structured skill exploration section with search, category filter, and table."""
    if skills_err:
        with st.container(border=True):
            render_section_header(
                "Skills Explorer",
                subtitle="Search and filter detected technical skills by category.",
                margin_bottom="10px",
            )
            st.error(f"Failed to load skills table. {skills_err}")
        return

    skills_list = (skills_data or {}).get("skills", [])
    if not skills_list:
        with st.container(border=True):
            render_section_header(
                "Skills Explorer",
                subtitle="Search and filter detected technical skills by category.",
                margin_bottom="10px",
            )
            st.info("No skill records available to display.")
        return

    categories = sorted({str(item.get("category", "Uncategorized")) for item in skills_list})
    filter_options = ["All Categories"] + categories

    with render_filter_panel(
        title="Skills Explorer",
        subtitle="Filter top detected skills by name or engineering category.",
    ):
        col_search, col_cat = st.columns([1.4, 1], gap="medium")
        with col_search:
            search_query = st.text_input(
                label="Search Skill",
                placeholder="e.g. Python, Docker, SQL",
                key="skills_table_search_input",
            )
        with col_cat:
            selected_category = st.selectbox(
                label="Category",
                options=filter_options,
                index=0,
                key="skills_table_category_filter",
            )

        rows = prepare_skills_table_rows(
            skills_list,
            selected_category=selected_category,
            search_query=search_query,
        )

        badge_html = render_status_badge(
            f"Showing {len(rows)} of {len(skills_list)} skills",
            tone="blue" if rows else "amber",
        )
        st.markdown(f"<div style='margin: 4px 0 10px 0;'>{badge_html}</div>", unsafe_allow_html=True)

        if not rows:
            st.info("No skills match the selected search or category filter.")
            return

        render_data_table(
            rows,
            height=360,
            column_config={
                "Skill": st.column_config.TextColumn("Skill", width="medium"),
                "Category": st.column_config.TextColumn("Category", width="medium"),
                "Jobs Requiring Skill": st.column_config.NumberColumn(
                    "Jobs Requiring Skill",
                    format="%d",
                    width="small",
                ),
            },
        )


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_skills_intelligence(client: TechPulseClient) -> None:
    """
    Render the Stage 5 Skills Intelligence dashboard page.
    """
    render_header()

    skills_data: Optional[Dict[str, Any]] = None
    categories_data: Optional[Dict[str, Any]] = None
    skills_err: Optional[str] = None
    categories_err: Optional[str] = None

    with st.spinner("Loading skills intelligence metrics..."):
        try:
            skills_data = fetch_top_skills_data(client, limit=50)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            skills_err = str(exc)
            logger.warning("Error fetching top skills: %s", exc)

        try:
            categories_data = fetch_skill_categories_data(client, limit=50)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            categories_err = str(exc)
            logger.warning("Error fetching skill categories: %s", exc)

    # 1. Skills Overview KPI Strip
    render_kpi_cards(
        skills_data,
        categories_data,
        skills_err=skills_err,
        categories_err=categories_err,
    )
    st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)

    # 2. Primary Asymmetric Row: Most Demanded Skills (Top 15) + Category Coverage
    col_skills, col_coverage = st.columns([1.25, 1], gap="large")

    with col_skills:
        if skills_err:
            with st.container(border=True):
                render_section_header(
                    "Most Demanded Skills (Top 15)",
                    subtitle="Top 3 skills highlighted; ranked by jobs requiring each skill.",
                )
                st.error(f"Failed to load top skills. {skills_err}")
        else:
            skills_list = (skills_data or {}).get("skills", [])
            fig_skills = create_top_skills_chart(skills_list, max_items=15)
            render_chart_card(
                fig_skills,
                title="Most Demanded Skills (Top 15)",
                subtitle="Top 3 skills highlighted; ranked by jobs requiring each skill.",
            )

    with col_coverage:
        if categories_err:
            with st.container(border=True):
                render_section_header(
                    "Category Coverage",
                    subtitle="Unique job listings covered by each technical skill category.",
                )
                st.error(f"Failed to load category coverage. {categories_err}")
        else:
            categories_list = (categories_data or {}).get("categories", [])
            fig_coverage = create_category_coverage_chart(categories_list)
            render_chart_card(
                fig_coverage,
                title="Category Coverage",
                subtitle="Unique job listings covered by each technical skill category.",
            )

    st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)

    # 3. Full-Width Category Distribution Breakdown
    if categories_err:
        with st.container(border=True):
            render_section_header(
                "Skills by Category",
                subtitle="Unique jobs, total associations, and active skill counts across categories.",
            )
            st.error(f"Failed to load category breakdown. {categories_err}")
    else:
        categories_list = (categories_data or {}).get("categories", [])
        fig_breakdown = create_skills_by_category_chart(categories_list)
        render_chart_card(
            fig_breakdown,
            title="Skills by Category",
            subtitle="Unique jobs, total associations, and active skill counts across categories.",
        )

    st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)

    # 4. Structured Skill Exploration Table
    render_skills_table(skills_data, skills_err=skills_err)
