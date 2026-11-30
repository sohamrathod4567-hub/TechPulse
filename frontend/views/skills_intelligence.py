"""
Skills Intelligence View for TechPulse Frontend Dashboard.

Renders:
- Standardized Page Header with Refresh Data action
- 3 KPI Cards (Total Active Skills, Total Skill Categories, Total Job-Skill Associations)
- Unified Chart Cards for Top 15 Most Demanded Skills, Category Coverage,
  and Skills by Category Breakdown
- Bordered Skills Data Table with category filtering

Adheres strictly to the TechPulse design system and zero-emoji policy.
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
    render_kpi_card,
    render_page_header,
    render_section_header,
)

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
) -> List[Dict[str, Any]]:
    """
    Transform raw skill items from /analytics/top-skills into clean table rows.

    Args:
        skills_list: List of skill dicts with 'skill', 'category', and 'job_count'.
        selected_category: Optional category filter; 'All Categories' returns all rows.

    Returns:
        List[Dict[str, Any]]: Formatted table rows sorted by job count descending.
    """
    if not skills_list:
        return []

    filtered = [
        item
        for item in skills_list
        if selected_category == "All Categories"
        or str(item.get("category", "")) == selected_category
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
        title="Skills Intelligence",
        subtitle="Explore which technical skills are most in demand and how they group across categories.",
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

    Args:
        skills_data: Data from /analytics/top-skills.
        categories_data: Data from /analytics/skill-categories.
        skills_err: Error message if /analytics/top-skills failed.
        categories_err: Error message if /analytics/skill-categories failed.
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
            )


def render_skills_table(
    skills_data: Optional[Dict[str, Any]],
    skills_err: Optional[str] = None,
) -> None:
    """Render a clean, filterable table of skills, categories, and job counts."""
    with st.container(border=True):
        render_section_header(
            "Skills Data Table",
            subtitle="Detailed breakdown of detected technical skills and their job posting counts.",
            margin_bottom="10px",
        )

        if skills_err:
            st.error(f"Failed to load skills table. {skills_err}")
            return

        skills_list = (skills_data or {}).get("skills", [])
        if not skills_list:
            st.info("No skill records available to display.")
            return

        categories = sorted({str(item.get("category", "Uncategorized")) for item in skills_list})
        filter_options = ["All Categories"] + categories

        selected_category = st.selectbox(
            label="Filter by Category",
            options=filter_options,
            index=0,
            key="skills_table_category_filter",
        )

        rows = prepare_skills_table_rows(skills_list, selected_category=selected_category)
        if not rows:
            st.info("No skills match the selected category.")
            return

        st.dataframe(
            rows,
            use_container_width=True,
            hide_index=True,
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
    Render the complete Skills Intelligence dashboard page.

    Fetches data from:
    - /analytics/top-skills?limit=50
    - /analytics/skill-categories?limit=50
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

    # 1. KPI Cards
    render_kpi_cards(
        skills_data,
        categories_data,
        skills_err=skills_err,
        categories_err=categories_err,
    )
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # 2. Row 1: Most Demanded Skills (Top 15) and Category Coverage
    col_skills, col_coverage = st.columns(2, gap="large")

    with col_skills:
        if skills_err:
            with st.container(border=True):
                render_section_header(
                    "Most Demanded Skills (Top 15)",
                    subtitle="Top 15 technical skills ranked by number of jobs requiring them.",
                )
                st.error(f"Failed to load top skills. {skills_err}")
        else:
            skills_list = (skills_data or {}).get("skills", [])
            fig_skills = create_top_skills_chart(skills_list, max_items=15)
            render_chart_card(
                fig_skills,
                title="Most Demanded Skills (Top 15)",
                subtitle="Top 15 technical skills ranked by number of jobs requiring them.",
            )

    with col_coverage:
        if categories_err:
            with st.container(border=True):
                render_section_header(
                    "Category Coverage",
                    subtitle="Comparison of unique job listings covered by each technical skill category.",
                )
                st.error(f"Failed to load category coverage. {categories_err}")
        else:
            categories_list = (categories_data or {}).get("categories", [])
            fig_coverage = create_category_coverage_chart(categories_list)
            render_chart_card(
                fig_coverage,
                title="Category Coverage",
                subtitle="Comparison of unique job listings covered by each technical skill category.",
            )

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # 3. Row 2: Skills by Category (Grouped Breakdown) and Skills Data Table
    col_breakdown, col_table = st.columns(2, gap="large")

    with col_breakdown:
        if categories_err:
            with st.container(border=True):
                render_section_header(
                    "Skills by Category",
                    subtitle="Unique jobs, total associations, and active skill counts for each category.",
                )
                st.error(f"Failed to load category breakdown. {categories_err}")
        else:
            categories_list = (categories_data or {}).get("categories", [])
            fig_breakdown = create_skills_by_category_chart(categories_list)
            render_chart_card(
                fig_breakdown,
                title="Skills by Category",
                subtitle="Unique jobs, total associations, and active skill counts for each category.",
            )

    with col_table:
        render_skills_table(skills_data, skills_err=skills_err)
