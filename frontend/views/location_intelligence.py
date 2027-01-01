"""
Location Intelligence View for TechPulse Frontend Dashboard (Stage 5 Redesign).

Layout:
- Hero Page Header with workspace eyebrow and Refresh Data action
- 4 Accent-Coded Location Overview KPI Cards
- Tabbed Geographic Workspace:
  1. Overview & City Explorer (Top 10 Hiring Locations + interactive City Skills Explorer)
  2. City-to-City Comparison (Dual selectors, overlap KPIs, grouped comparison chart,
     shared & exclusive skill tables)

Preserves all API calls, caching, calculations, and error isolation.
"""

from __future__ import annotations

import logging
from functools import partial
from typing import Any, Dict, List, Optional

import streamlit as st

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseAPIError,
    TechPulseClient,
)
from frontend.components.charts import (
    create_location_comparison_chart,
    create_skills_by_location_chart,
    create_top_locations_chart,
)
from frontend.components.ui import (
    get_clicked_bar,
    render_chart_card,
    render_data_table,
    render_filter_panel,
    render_kpi_card,
    render_page_header,
    render_section_header,
)
from frontend.styles.theme import ACCENT_PRIMARY, ACCENT_SECONDARY, SUCCESS
from frontend.views.job_explorer import open_jobs

logger = logging.getLogger("techpulse.frontend.views.location_intelligence")

# theme.py shows a pointer cursor on charts whose key contains "_link_chart".
LOCATIONS_CHART_KEY = "li_locations_link_chart"
LOCATION_SKILLS_CHART_KEY = "li_location_skills_link_chart"


# ---------------------------------------------------------------------------
# Streamlit Cached Data Fetchers
# ---------------------------------------------------------------------------


@st.cache_data(ttl=300, show_spinner=False)
def fetch_locations_data(_client: TechPulseClient, limit: int = 50) -> Dict[str, Any]:
    """Retrieve top job locations with 5-minute caching."""
    return _client.get_locations(limit=limit)


@st.cache_data(ttl=300, show_spinner=False)
def fetch_location_overview_data(_client: TechPulseClient) -> Dict[str, Any]:
    """Retrieve aggregate overview metrics (for jobs_with_location) with 5-minute caching."""
    return _client.get_analytics_overview()


@st.cache_data(ttl=300, show_spinner=False)
def fetch_skills_by_location_data(
    _client: TechPulseClient,
    location: str,
    limit: int = 100,
) -> Dict[str, Any]:
    """Retrieve top demanded skills for a specific location with 5-minute caching."""
    return _client.get_skills_by_location(location=location, limit=limit)


def clear_location_intelligence_cache() -> None:
    """Invalidate all cached location intelligence data."""
    fetch_locations_data.clear()
    fetch_location_overview_data.clear()
    fetch_skills_by_location_data.clear()
    from frontend.views.market_overview import fetch_overview_data

    fetch_overview_data.clear()
    logger.info("Location intelligence cache cleared by user.")


# ---------------------------------------------------------------------------
# Pure Data Preparation & Comparison Helpers
# ---------------------------------------------------------------------------


def extract_location_options(locations_data: Optional[Dict[str, Any]]) -> List[str]:
    """
    Extract an ordered list of available location names from /analytics/locations response.
    """
    if not isinstance(locations_data, dict):
        return []
    locations = locations_data.get("locations")
    if not isinstance(locations, list):
        return []
    seen = set()
    options: List[str] = []
    for item in locations:
        loc_name = str(item.get("location", "")).strip()
        if loc_name and loc_name not in seen:
            seen.add(loc_name)
            options.append(loc_name)
    return options


def compute_location_kpis(
    locations_data: Optional[Dict[str, Any]],
    overview_data: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Compute Location Overview KPI values from API responses without hardcoding.
    """
    total_locations: Optional[int] = None
    top_location: Optional[str] = None
    top_location_jobs: Optional[int] = None

    if isinstance(locations_data, dict):
        total_locations = int(locations_data.get("total_locations", 0))
        locations = locations_data.get("locations", [])
        if isinstance(locations, list) and locations:
            sorted_locs = sorted(
                locations,
                key=lambda item: (-int(item.get("job_count", 0)), str(item.get("location", ""))),
            )
            top_location = str(sorted_locs[0].get("location", "Unknown"))
            top_location_jobs = int(sorted_locs[0].get("job_count", 0))
        elif isinstance(locations, list):
            top_location = "None"
            top_location_jobs = 0

    jobs_with_location: Optional[int] = None
    if isinstance(overview_data, dict) and "jobs_with_location" in overview_data:
        jobs_with_location = int(overview_data.get("jobs_with_location", 0))

    return {
        "total_locations": total_locations,
        "jobs_with_location": jobs_with_location,
        "top_location": top_location,
        "top_location_jobs": top_location_jobs,
    }


def prepare_location_skills_table(
    skills_list: Optional[List[Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    """
    Transform raw skill items from /analytics/skills-by-location into sorted table rows.
    """
    if not skills_list:
        return []

    sorted_items = sorted(
        skills_list,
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


def compare_location_skills(
    skills_a: Optional[List[Dict[str, Any]]],
    skills_b: Optional[List[Dict[str, Any]]],
) -> Dict[str, List[Dict[str, Any]]]:
    """
    Compare skill demand between Location A and Location B.
    """
    map_a: Dict[str, Dict[str, Any]] = {}
    for item in skills_a or []:
        name = str(item.get("skill", "")).strip()
        if name:
            map_a[name] = {
                "skill": name,
                "category": str(item.get("category", "Uncategorized")),
                "job_count": int(item.get("job_count", 0)),
            }

    map_b: Dict[str, Dict[str, Any]] = {}
    for item in skills_b or []:
        name = str(item.get("skill", "")).strip()
        if name:
            map_b[name] = {
                "skill": name,
                "category": str(item.get("category", "Uncategorized")),
                "job_count": int(item.get("job_count", 0)),
            }

    shared: List[Dict[str, Any]] = []
    only_a: List[Dict[str, Any]] = []
    only_b: List[Dict[str, Any]] = []

    for name, info_a in map_a.items():
        if name in map_b:
            shared.append(
                {
                    "skill": name,
                    "category": info_a["category"],
                    "count_a": info_a["job_count"],
                    "count_b": map_b[name]["job_count"],
                }
            )
        else:
            only_a.append(info_a)

    for name, info_b in map_b.items():
        if name not in map_a:
            only_b.append(info_b)

    shared.sort(key=lambda x: (-(x["count_a"] + x["count_b"]), x["skill"]))
    only_a.sort(key=lambda x: (-x["job_count"], x["skill"]))
    only_b.sort(key=lambda x: (-x["job_count"], x["skill"]))

    return {
        "shared": shared,
        "only_a": only_a,
        "only_b": only_b,
    }


# ---------------------------------------------------------------------------
# Component Renderers
# ---------------------------------------------------------------------------


def render_header() -> None:
    """Render the Location Intelligence page header and refresh button."""
    if render_page_header(
        title="Location Intelligence",
        subtitle="Explore hiring concentration by city, inspect local skill demand, and compare markets.",
        action_label="Refresh Data",
        action_key="btn_refresh_location_intelligence",
        action_help="Fetch the latest location analytics from the server",
    ):
        clear_location_intelligence_cache()
        st.rerun()


def render_location_kpis(
    locations_data: Optional[Dict[str, Any]],
    overview_data: Optional[Dict[str, Any]],
    locations_err: Optional[str] = None,
    overview_err: Optional[str] = None,
) -> None:
    """Render 4 Location Overview KPI cards without displaying fake zeros on error."""
    if locations_err and overview_err:
        st.error(
            f"Location KPI metrics unavailable. Locations error: {locations_err} | Overview error: {overview_err}"
        )
        return

    kpis = compute_location_kpis(locations_data, overview_data)
    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        if locations_err or kpis["total_locations"] is None:
            st.error(f"Total locations unavailable. {locations_err or ''}")
        else:
            render_kpi_card(
                label="Total Locations",
                value=f"{kpis['total_locations']:,}",
                delta="Cities and regions",
                help_text="Distinct geographic locations with collected job postings.",
                icon="locations",
                accent_color=ACCENT_PRIMARY,
            )

    with col2:
        if overview_err or kpis["jobs_with_location"] is None:
            st.error(f"Known location jobs unavailable. {overview_err or ''}")
        else:
            render_kpi_card(
                label="Jobs with Known Locations",
                value=f"{kpis['jobs_with_location']:,}",
                delta="Listings with a location",
                help_text="Total job postings that include a valid geographic location.",
                icon="jobs",
                accent_color=ACCENT_SECONDARY,
            )

    with col3:
        if locations_err or kpis["top_location"] is None:
            st.error(f"Top location unavailable. {locations_err or ''}")
        else:
            render_kpi_card(
                label="Top Hiring Location",
                value=kpis["top_location"],
                delta="Most jobs collected",
                help_text="City or region with the largest number of job postings.",
                icon="trend",
                accent_color=ACCENT_PRIMARY,
            )

    with col4:
        if locations_err or kpis["top_location_jobs"] is None:
            st.error(f"Top location count unavailable. {locations_err or ''}")
        else:
            render_kpi_card(
                label="Jobs in Top Location",
                value=f"{kpis['top_location_jobs']:,}",
                delta="Collected postings",
                help_text="Number of job postings in the top hiring location.",
                icon="companies",
                accent_color=SUCCESS,
            )


def _open_clicked_location() -> None:
    """Chart callback: show the jobs in the clicked location."""
    location = get_clicked_bar(LOCATIONS_CHART_KEY)
    if location:
        open_jobs(location=location)


def _open_clicked_location_skill(location: str) -> None:
    """Chart callback: show the jobs in a location that ask for the clicked skill."""
    skill = get_clicked_bar(LOCATION_SKILLS_CHART_KEY)
    if skill:
        open_jobs(location=location, skill=skill)


def render_location_explorer_section(
    client: TechPulseClient,
    location_options: List[str],
    locations_err: Optional[str] = None,
) -> None:
    """Render the searchable Location Explorer and location-specific skills breakdown."""
    render_section_header(
        "Location Explorer",
        subtitle="Select any hiring location to inspect its demanded technical skills.",
        margin_bottom="12px",
        with_rule=True,
    )

    if locations_err:
        st.error(f"Cannot load available locations. {locations_err}")
        return

    if not location_options:
        st.info("No locations are currently available to explore.")
        return

    col_sel_bar, col_kpi_bar = st.columns([2.2, 1], gap="large")
    with col_sel_bar:
        selected_location = st.selectbox(
            label="Search or select a location",
            options=location_options,
            index=None,
            placeholder="Type to search or choose a location...",
            key="location_explorer_selector",
        )

    if not selected_location:
        st.info(
            "Select a location above to view its skills, top 10 skill demand chart, and detailed skills table."
        )
        return

    skills_by_loc: Optional[Dict[str, Any]] = None
    skills_err: Optional[str] = None

    with st.spinner(f"Loading skill demand for {selected_location}..."):
        try:
            skills_by_loc = fetch_skills_by_location_data(
                client,
                location=selected_location,
                limit=100,
            )
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            skills_err = str(exc)
            logger.warning("Error fetching skills for %s: %s", selected_location, exc)

    if skills_err or not isinstance(skills_by_loc, dict):
        st.error(f"Failed to load skills for {selected_location}. {skills_err or ''}")
        return

    total_active = int(skills_by_loc.get("total_skills", 0))
    skills_list = skills_by_loc.get("skills", [])

    with col_kpi_bar:
        render_kpi_card(
            label=f"Skills in {selected_location}",
            value=f"{total_active:,}",
            delta="Detected technical skills",
            help_text="Distinct technical skills detected in job listings for this location.",
            icon="trend",
            accent_color=ACCENT_PRIMARY,
        )
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    if not skills_list:
        st.info(
            f"No technical skills were detected in job postings for {selected_location}."
        )
        return

    col_chart, col_table = st.columns(2, gap="large")

    with col_chart:
        fig_loc_skills = create_skills_by_location_chart(
            skills_list,
            location_name=selected_location,
            max_items=10,
        )
        render_chart_card(
            fig_loc_skills,
            title=f"Top 10 Skills in {selected_location}",
            subtitle="Ranked by jobs requiring each skill. Click a bar to see those jobs.",
            on_click=partial(_open_clicked_location_skill, selected_location),
            key=LOCATION_SKILLS_CHART_KEY,
        )

    with col_table:
        render_section_header(
            f"Skills Breakdown: {selected_location}",
            subtitle="Complete list of detected skills sorted by job count descending.",
            margin_bottom="10px",
            with_rule=True,
        )
        table_rows = prepare_location_skills_table(skills_list)
        render_data_table(
            table_rows,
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


def render_location_comparison_section(
    client: TechPulseClient,
    location_options: List[str],
    locations_err: Optional[str] = None,
) -> None:
    """Render the two-location skill comparison studio."""
    render_section_header(
        "Location Comparison",
        subtitle=(
            "Compare technical skill demand side-by-side between two different locations. "
            "Jobs not seen for 30 days are left out."
        ),
        margin_bottom="12px",
    )

    if locations_err:
        st.error(f"Cannot load locations for comparison. {locations_err}")
        return

    if len(location_options) < 2:
        st.info("At least two locations are required to run a comparison.")
        return

    with render_filter_panel("Select Locations to Compare"):
        col_sel_a, col_sel_b = st.columns(2, gap="large")
        with col_sel_a:
            location_a = st.selectbox(
                label="Location A",
                options=location_options,
                index=0,
                key="location_compare_a",
            )
        with col_sel_b:
            location_b = st.selectbox(
                label="Location B",
                options=location_options,
                index=1,
                key="location_compare_b",
            )

    if location_a == location_b:
        st.warning("Please select two different locations to compare their skill demand.")
        return

    data_a: Optional[Dict[str, Any]] = None
    data_b: Optional[Dict[str, Any]] = None
    err_a: Optional[str] = None
    err_b: Optional[str] = None

    with st.spinner(f"Comparing {location_a} and {location_b}..."):
        try:
            data_a = fetch_skills_by_location_data(client, location=location_a, limit=100)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            err_a = str(exc)
            logger.warning("Error fetching skills for %s: %s", location_a, exc)

        try:
            data_b = fetch_skills_by_location_data(client, location=location_b, limit=100)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            err_b = str(exc)
            logger.warning("Error fetching skills for %s: %s", location_b, exc)

    if err_a or err_b:
        if err_a:
            st.error(f"Failed to load skills for {location_a}. {err_a}")
        if err_b:
            st.error(f"Failed to load skills for {location_b}. {err_b}")
        return

    skills_a = (data_a or {}).get("skills", [])
    skills_b = (data_b or {}).get("skills", [])

    if not skills_a and not skills_b:
        st.info(
            f"Neither {location_a} nor {location_b} has detected skills in the current dataset."
        )
        return

    comparison = compare_location_skills(skills_a, skills_b)
    shared = comparison["shared"]
    only_a = comparison["only_a"]
    only_b = comparison["only_b"]

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        render_kpi_card(
            "Shared Skills",
            f"{len(shared):,}",
            delta="Present in both markets",
            icon="trend",
            accent_color=ACCENT_PRIMARY,
        )
    with c2:
        render_kpi_card(
            f"Exclusive to {location_a}",
            f"{len(only_a):,}",
            delta="Unique to Location A",
            icon="locations",
            accent_color=ACCENT_SECONDARY,
        )
    with c3:
        render_kpi_card(
            f"Exclusive to {location_b}",
            f"{len(only_b):,}",
            delta="Unique to Location B",
            icon="locations",
            accent_color=ACCENT_PRIMARY,
        )

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    col_chart, col_table = st.columns(2, gap="large")
    with col_chart:
        fig_comp = create_location_comparison_chart(
            shared,
            location_a=location_a,
            location_b=location_b,
            max_items=15,
        )
        render_chart_card(
            fig_comp,
            title="Shared Skill Demand Comparison",
            subtitle="Job counts for skills demanded in both locations.",
        )

    with col_table:
        render_section_header(
            "Shared Skills Table",
            subtitle="Side-by-side job counts for overlapping technical skills.",
            margin_bottom="10px",
            with_rule=True,
        )
        if not shared:
            st.info(f"No shared skills found between {location_a} and {location_b}.")
        else:
            shared_rows = [
                {
                    "Skill": item["skill"],
                    location_a: item["count_a"],
                    location_b: item["count_b"],
                }
                for item in shared
            ]
            render_data_table(
                shared_rows,
                height=360,
                column_config={
                    "Skill": st.column_config.TextColumn("Skill", width="medium"),
                    location_a: st.column_config.NumberColumn(location_a, format="%d", width="small"),
                    location_b: st.column_config.NumberColumn(location_b, format="%d", width="small"),
                },
            )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    col_ex_a, col_ex_b = st.columns(2, gap="large")

    with col_ex_a:
        render_section_header(f"Skills Exclusive to {location_a}", margin_bottom="8px", with_rule=True)
        if not only_a:
            st.info(f"No exclusive skills found for {location_a}.")
        else:
            render_data_table(prepare_location_skills_table(only_a), height=240)

    with col_ex_b:
        render_section_header(f"Skills Exclusive to {location_b}", margin_bottom="8px", with_rule=True)
        if not only_b:
            st.info(f"No exclusive skills found for {location_b}.")
        else:
            render_data_table(prepare_location_skills_table(only_b), height=240)


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_location_intelligence(client: TechPulseClient) -> None:
    """
    Render the Stage 5 Location Intelligence dashboard page.
    """
    render_header()

    locations_data: Optional[Dict[str, Any]] = None
    overview_data: Optional[Dict[str, Any]] = None
    locations_err: Optional[str] = None
    overview_err: Optional[str] = None

    with st.spinner("Loading location intelligence metrics..."):
        try:
            locations_data = fetch_locations_data(client, limit=500)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            locations_err = str(exc)
            logger.warning("Error fetching locations: %s", exc)

        try:
            overview_data = fetch_location_overview_data(client)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            overview_err = str(exc)
            logger.warning("Error fetching overview for location KPIs: %s", exc)

    # 1. Location Overview KPIs
    render_location_kpis(
        locations_data,
        overview_data,
        locations_err=locations_err,
        overview_err=overview_err,
    )
    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    location_options = extract_location_options(locations_data)

    # 2. Tabbed Geographic Workspace
    tab_overview, tab_compare = st.tabs(
        ["Overview & City Explorer", "City-to-City Comparison"]
    )

    with tab_overview:
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        if locations_err:
            render_section_header(
                "Top 10 Hiring Locations",
                subtitle="Cities and regions with the highest volume of job postings.",
                with_rule=True,
            )
            st.error(f"Failed to load top locations chart. {locations_err}")
        else:
            locations_list = (locations_data or {}).get("locations", [])
            fig_locations = create_top_locations_chart(locations_list, max_items=10)
            render_chart_card(
                fig_locations,
                title="Top 10 Hiring Locations",
                subtitle="Cities and regions with the most job postings. Click a bar to see those jobs.",
                on_click=_open_clicked_location if locations_list else None,
                key=LOCATIONS_CHART_KEY,
            )

        st.markdown("<div style='height: 22px;'></div>", unsafe_allow_html=True)
        render_location_explorer_section(client, location_options, locations_err=locations_err)

    with tab_compare:
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        render_location_comparison_section(client, location_options, locations_err=locations_err)
