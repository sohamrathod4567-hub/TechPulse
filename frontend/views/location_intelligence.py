"""
Location Intelligence View for TechPulse Frontend Dashboard.

Renders:
- Header with Title, Beginner-Friendly Subtitle, and Refresh Data Button
- Collapsible Quick Guide for new users
- Location Overview: 4 KPI Cards and Top 10 Hiring Locations horizontal bar chart
- Location Explorer: Searchable location dropdown, location-specific skill KPIs,
  Top 10 demanded skills chart, and sorted Skills Data Table
- Location Comparison: Side-by-side comparison of two locations showing shared skills,
  exclusive skills, and grouped bar chart

Adheres strictly to the TechPulse light, clean SaaS theme and zero-emoji policy.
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
    create_location_comparison_chart,
    create_skills_by_location_chart,
    create_top_locations_chart,
)

logger = logging.getLogger("techpulse.frontend.views.location_intelligence")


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
    limit: int = 50,
) -> Dict[str, Any]:
    """Retrieve top demanded skills for a specific location with 5-minute caching."""
    return _client.get_skills_by_location(location=location, limit=limit)


def clear_location_intelligence_cache() -> None:
    """Invalidate all cached location intelligence data."""
    fetch_locations_data.clear()
    fetch_location_overview_data.clear()
    fetch_skills_by_location_data.clear()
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

    Returns dict with keys:
    - total_locations (Optional[int])
    - jobs_with_location (Optional[int])
    - top_location (Optional[str])
    - top_location_jobs (Optional[int])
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

    Returns rows with keys: 'Skill', 'Category', 'Jobs Requiring Skill'.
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

    Returns:
        Dict with:
        - 'shared': skills present in both locations with 'count_a' and 'count_b'
        - 'only_a': skills exclusive to Location A
        - 'only_b': skills exclusive to Location B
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
    """Render the view header, plain-English subtitle, and refresh button."""
    col_title, col_action = st.columns([5, 1])

    with col_title:
        st.subheader("Location Intelligence")
        st.caption(
            "Discover where tech jobs are concentrated, which skills each city demands, and how two locations compare."
        )

    with col_action:
        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
        if st.button(
            "Refresh Data",
            key="btn_refresh_location_intelligence",
            use_container_width=True,
            help="Fetch the latest location analytics from the server",
        ):
            clear_location_intelligence_cache()
            st.rerun()


def render_quick_guide() -> None:
    """Render a collapsible quick-start guide for first-time users."""
    with st.expander("New here? How to read Location Intelligence", expanded=False):
        st.markdown(
            """
            - **Location Overview:** Shows the top hiring cities and how many jobs have a known geographic location.
            - **Location Explorer:** Pick any city from the searchable dropdown to see its top demanded skills and skill table.
            - **Location Comparison:** Choose two different cities to see which skills they share and which skills are unique to each.
            """
        )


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
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if locations_err or kpis["total_locations"] is None:
            st.error(f"Total locations unavailable. {locations_err or ''}")
        else:
            st.metric(
                label="Total Locations",
                value=f"{kpis['total_locations']:,}",
                help="Distinct geographic locations with active job postings.",
            )

    with col2:
        if overview_err or kpis["jobs_with_location"] is None:
            st.error(f"Known location jobs unavailable. {overview_err or ''}")
        else:
            st.metric(
                label="Jobs with Known Locations",
                value=f"{kpis['jobs_with_location']:,}",
                help="Total job postings that include a valid geographic location.",
            )

    with col3:
        if locations_err or kpis["top_location"] is None:
            st.error(f"Top location unavailable. {locations_err or ''}")
        else:
            st.metric(
                label="Top Hiring Location",
                value=kpis["top_location"],
                help="City or region with the largest number of open positions.",
            )

    with col4:
        if locations_err or kpis["top_location_jobs"] is None:
            st.error(f"Top location count unavailable. {locations_err or ''}")
        else:
            st.metric(
                label="Jobs in Top Location",
                value=f"{kpis['top_location_jobs']:,}",
                help="Number of open roles in the top hiring location.",
            )


def render_location_explorer_section(
    client: TechPulseClient,
    location_options: List[str],
    locations_err: Optional[str] = None,
) -> None:
    """Render the searchable Location Explorer and location-specific skills breakdown."""
    st.markdown(
        """
        <div style="font-size: 1.1rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
            Location Explorer
        </div>
        <div style="font-size: 0.84rem; color: #64748b; margin-bottom: 12px;">
            Select a location to inspect its most demanded technical skills.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if locations_err:
        st.error(f"Cannot load available locations. {locations_err}")
        return

    if not location_options:
        st.info("No locations are currently available to explore.")
        return

    selected_location = st.selectbox(
        label="Search or select a location",
        options=location_options,
        index=None,
        placeholder="Type to search or choose a location...",
        key="location_explorer_selector",
    )

    if not selected_location:
        st.info(
            "Select a location above to view its active skills, top 10 skill demand chart, and detailed skills table."
        )
        return

    skills_by_loc: Optional[Dict[str, Any]] = None
    skills_err: Optional[str] = None

    with st.spinner(f"Loading skill demand for {selected_location}..."):
        try:
            skills_by_loc = fetch_skills_by_location_data(
                client,
                location=selected_location,
                limit=50,
            )
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            skills_err = str(exc)
            logger.warning("Error fetching skills for %s: %s", selected_location, exc)

    if skills_err or not isinstance(skills_by_loc, dict):
        st.error(f"Failed to load skills for {selected_location}. {skills_err or ''}")
        return

    total_active = int(skills_by_loc.get("total_skills", 0))
    skills_list = skills_by_loc.get("skills", [])

    st.metric(
        label=f"Active Skills in {selected_location}",
        value=f"{total_active:,}",
        help="Distinct technical skills detected in job listings for this location.",
    )
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    if not skills_list:
        st.info(
            f"No technical skills were detected in job postings for {selected_location}."
        )
        return

    col_chart, col_table = st.columns(2, gap="large")

    with col_chart:
        st.markdown(
            f"""
            <div style="font-size: 1.0rem; font-weight: 600; color: #0f172a; margin-bottom: 2px;">
                Top 10 Skills in {selected_location}
            </div>
            <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 10px;">
                Ranked by number of jobs requiring each skill. Hover for category details.
            </div>
            """,
            unsafe_allow_html=True,
        )
        fig_loc_skills = create_skills_by_location_chart(
            skills_list,
            location_name=selected_location,
            max_items=10,
        )
        st.plotly_chart(fig_loc_skills, use_container_width=True, config={"displayModeBar": False})

    with col_table:
        st.markdown(
            f"""
            <div style="font-size: 1.0rem; font-weight: 600; color: #0f172a; margin-bottom: 2px;">
                Skills Breakdown: {selected_location}
            </div>
            <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 10px;">
                Complete list of detected skills sorted by job count descending.
            </div>
            """,
            unsafe_allow_html=True,
        )
        table_rows = prepare_location_skills_table(skills_list)
        st.dataframe(
            table_rows,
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


def render_location_comparison_section(
    client: TechPulseClient,
    location_options: List[str],
    locations_err: Optional[str] = None,
) -> None:
    """Render the two-location skill comparison tool."""
    st.markdown(
        """
        <div style="font-size: 1.1rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
            Location Comparison
        </div>
        <div style="font-size: 0.84rem; color: #64748b; margin-bottom: 6px;">
            Compare technical skill demand side-by-side between two different locations.
        </div>
        <div style="font-size: 0.78rem; color: #64748b; margin-bottom: 14px;">
            Note: This comparison reflects the current indexed dataset and is not statistically representative of the entire job market.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if locations_err:
        st.error(f"Cannot load locations for comparison. {locations_err}")
        return

    if len(location_options) < 2:
        st.info("At least two locations are required to run a comparison.")
        return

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
            data_a = fetch_skills_by_location_data(client, location=location_a, limit=50)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            err_a = str(exc)
            logger.warning("Error fetching skills for %s: %s", location_a, exc)

        try:
            data_b = fetch_skills_by_location_data(client, location=location_b, limit=50)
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

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Shared Skills", f"{len(shared):,}")
    with c2:
        st.metric(f"Exclusive to {location_a}", f"{len(only_a):,}")
    with c3:
        st.metric(f"Exclusive to {location_b}", f"{len(only_b):,}")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    col_chart, col_table = st.columns(2, gap="large")
    with col_chart:
        st.markdown(
            """
            <div style="font-size: 1.0rem; font-weight: 600; color: #0f172a; margin-bottom: 2px;">
                Shared Skill Demand Comparison
            </div>
            <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 10px;">
                Job counts for skills demanded in both locations.
            </div>
            """,
            unsafe_allow_html=True,
        )
        fig_comp = create_location_comparison_chart(
            shared,
            location_a=location_a,
            location_b=location_b,
            max_items=15,
        )
        st.plotly_chart(fig_comp, use_container_width=True, config={"displayModeBar": False})

    with col_table:
        st.markdown(
            """
            <div style="font-size: 1.0rem; font-weight: 600; color: #0f172a; margin-bottom: 2px;">
                Shared Skills Table
            </div>
            <div style="font-size: 0.8rem; color: #64748b; margin-bottom: 10px;">
                Side-by-side job counts for overlapping technical skills.
            </div>
            """,
            unsafe_allow_html=True,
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
            st.dataframe(
                shared_rows,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Skill": st.column_config.TextColumn("Skill", width="medium"),
                    location_a: st.column_config.NumberColumn(location_a, format="%d", width="small"),
                    location_b: st.column_config.NumberColumn(location_b, format="%d", width="small"),
                },
            )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    col_ex_a, col_ex_b = st.columns(2, gap="large")

    with col_ex_a:
        st.markdown(
            f"""
            <div style="font-size: 0.95rem; font-weight: 600; color: #0f172a; margin-bottom: 6px;">
                Skills Exclusive to {location_a}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not only_a:
            st.info(f"No exclusive skills found for {location_a}.")
        else:
            st.dataframe(
                prepare_location_skills_table(only_a),
                use_container_width=True,
                hide_index=True,
                height=240,
            )

    with col_ex_b:
        st.markdown(
            f"""
            <div style="font-size: 0.95rem; font-weight: 600; color: #0f172a; margin-bottom: 6px;">
                Skills Exclusive to {location_b}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not only_b:
            st.info(f"No exclusive skills found for {location_b}.")
        else:
            st.dataframe(
                prepare_location_skills_table(only_b),
                use_container_width=True,
                hide_index=True,
                height=240,
            )


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_location_intelligence(client: TechPulseClient) -> None:
    """
    Render the complete Location Intelligence dashboard page.

    Fetches data from:
    - /analytics/locations?limit=50
    - /analytics/overview
    - /analytics/skills-by-location?location=<loc>&limit=50

    Args:
        client: Configured TechPulseClient instance.
    """
    render_header()
    render_quick_guide()
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    locations_data: Optional[Dict[str, Any]] = None
    overview_data: Optional[Dict[str, Any]] = None
    locations_err: Optional[str] = None
    overview_err: Optional[str] = None

    with st.spinner("Loading location intelligence metrics..."):
        try:
            locations_data = fetch_locations_data(client, limit=50)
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
    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # 2. Top 10 Locations Chart
    st.markdown(
        """
        <div style="font-size: 1.05rem; font-weight: 600; color: #0f172a; letter-spacing: -0.01em; margin-bottom: 2px;">
            Top 10 Hiring Locations
        </div>
        <div style="font-size: 0.82rem; color: #64748b; margin-bottom: 10px;">
            Cities and regions with the highest volume of job postings.
        </div>
        """,
        unsafe_allow_html=True,
    )
    if locations_err:
        st.error(f"Failed to load top locations chart. {locations_err}")
    else:
        locations_list = (locations_data or {}).get("locations", [])
        fig_locations = create_top_locations_chart(locations_list, max_items=10)
        st.plotly_chart(fig_locations, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<hr>", unsafe_allow_html=True)

    # 3. Location Explorer
    location_options = extract_location_options(locations_data)
    render_location_explorer_section(client, location_options, locations_err=locations_err)

    st.markdown("<hr>", unsafe_allow_html=True)

    # 4. Location Comparison
    render_location_comparison_section(client, location_options, locations_err=locations_err)
