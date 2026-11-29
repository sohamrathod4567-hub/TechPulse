"""
Job Explorer View for TechPulse Frontend Dashboard.

Renders:
- Header with Title, Beginner-Friendly Subtitle, and Refresh Data Button
- Collapsible Quick Guide for new users
- Server-side Search and Filter Controls (Title, Company, Location, Remote Status, Clear Filters)
- Paginated Job Listing Cards (20 per page, Previous/Next controls, automatic page reset on filter change)
- Job Details Panel via GET /jobs/{job_id} with formatted description, tags, job types,
  and validated Apply / View Original Posting link

Adheres strictly to the TechPulse light, clean SaaS theme and zero-emoji policy.
"""

from __future__ import annotations

import html
import logging
import math
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseAPIError,
    TechPulseClient,
)

logger = logging.getLogger("techpulse.frontend.views.job_explorer")

DEFAULT_PAGE_SIZE = 20
REMOTE_FILTER_OPTIONS = ("All", "Remote", "Non-remote")


# ---------------------------------------------------------------------------
# Streamlit Cached Data Fetchers
# ---------------------------------------------------------------------------


@st.cache_data(ttl=300, show_spinner=False)
def fetch_jobs_data(
    _client: TechPulseClient,
    limit: int = DEFAULT_PAGE_SIZE,
    offset: int = 0,
    title: Optional[str] = None,
    company: Optional[str] = None,
    location: Optional[str] = None,
    remote: Optional[bool] = None,
) -> Dict[str, Any]:
    """Retrieve paginated and filtered job listings with 5-minute caching."""
    return _client.get_jobs(
        limit=limit,
        offset=offset,
        title=title,
        company=company,
        location=location,
        remote=remote,
    )


@st.cache_data(ttl=300, show_spinner=False)
def fetch_job_detail_data(_client: TechPulseClient, job_id: int) -> Dict[str, Any]:
    """Retrieve a single job posting by ID with 5-minute caching."""
    return _client.get_job_by_id(job_id)


def clear_job_explorer_cache() -> None:
    """Invalidate all cached job listing and job detail responses."""
    fetch_jobs_data.clear()
    fetch_job_detail_data.clear()
    logger.info("Job explorer cache cleared by user.")


# ---------------------------------------------------------------------------
# Pure Formatting, Filter, & Pagination Helpers
# ---------------------------------------------------------------------------


def map_remote_filter(selection: str) -> Optional[bool]:
    """Map UI remote filter choice ('All', 'Remote', 'Non-remote') to API bool/None."""
    if selection == "Remote":
        return True
    if selection == "Non-remote":
        return False
    return None


def normalize_filter_text(value: Optional[str]) -> Optional[str]:
    """Strip whitespace from text filter and return None if empty."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


def format_remote_status(remote_value: Any) -> str:
    """Clearly distinguish True, False, and None/unspecified remote status."""
    if remote_value is True:
        return "Remote"
    if remote_value is False:
        return "Non-remote"
    return "Unspecified"


def format_posting_date(raw_date: Optional[str]) -> str:
    """Format an ISO timestamp string into a clean YYYY-MM-DD date label."""
    if not raw_date or not isinstance(raw_date, str):
        return "Not specified"
    cleaned = raw_date.strip()
    if not cleaned:
        return "Not specified"
    try:
        parsed = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
        return parsed.strftime("%Y-%m-%d")
    except ValueError:
        return cleaned[:10] if len(cleaned) >= 10 else cleaned


def format_job_types(job_types: Any) -> str:
    """Format job_types list cleanly without inventing missing data."""
    if isinstance(job_types, list):
        valid = [str(item).strip() for item in job_types if str(item).strip()]
        return ", ".join(valid) if valid else "Not specified"
    return "Not specified"


def is_valid_http_url(url: Any) -> bool:
    """Validate that a posting URL is a non-empty http/https link."""
    if not isinstance(url, str):
        return False
    stripped = url.strip().lower()
    return stripped.startswith("http://") or stripped.startswith("https://")


def format_description_paragraphs(description: Optional[str]) -> List[str]:
    """Split a job description into readable non-empty paragraphs."""
    if not description or not isinstance(description, str):
        return []
    raw_paragraphs = description.replace("\r\n", "\n").split("\n")
    return [p.strip() for p in raw_paragraphs if p.strip()]


def compute_pagination_state(
    current_page: int,
    total_items: int,
    page_size: int = DEFAULT_PAGE_SIZE,
) -> Dict[str, Any]:
    """
    Compute server-side pagination bounds and button states.

    Returns dict with:
    - page (1-indexed clamped page)
    - total_pages (at least 1)
    - offset
    - start_item (1-indexed display start, 0 if empty)
    - end_item (1-indexed display end, 0 if empty)
    - disable_prev (bool)
    - disable_next (bool)
    """
    safe_page_size = max(1, int(page_size))
    safe_total = max(0, int(total_items))
    total_pages = max(1, math.ceil(safe_total / safe_page_size)) if safe_total > 0 else 1
    safe_page = min(max(1, int(current_page)), total_pages)
    offset = (safe_page - 1) * safe_page_size

    if safe_total == 0:
        start_item = 0
        end_item = 0
    else:
        start_item = offset + 1
        end_item = min(offset + safe_page_size, safe_total)

    return {
        "page": safe_page,
        "total_pages": total_pages,
        "offset": offset,
        "start_item": start_item,
        "end_item": end_item,
        "disable_prev": safe_page <= 1,
        "disable_next": (offset + safe_page_size) >= safe_total or safe_total == 0,
    }


def apply_filter_change_reset(
    current_filters: Tuple[Optional[str], Optional[str], Optional[str], Optional[bool]],
    last_filters: Optional[Tuple[Optional[str], Optional[str], Optional[str], Optional[bool]]],
    current_page: int,
) -> Tuple[int, Tuple[Optional[str], Optional[str], Optional[str], Optional[bool]]]:
    """Reset page to 1 whenever active filters change."""
    if last_filters is not None and current_filters != last_filters:
        return 1, current_filters
    return current_page, current_filters


# ---------------------------------------------------------------------------
# Component Renderers
# ---------------------------------------------------------------------------


def render_header() -> None:
    """Render the view header, plain-English subtitle, and refresh button."""
    col_title, col_action = st.columns([5, 1])

    with col_title:
        st.subheader("Job Explorer")
        st.caption(
            "Search, filter, and inspect individual technical job postings from the live database."
        )

    with col_action:
        st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
        if st.button(
            "Refresh Data",
            key="btn_refresh_job_explorer",
            use_container_width=True,
            help="Fetch the latest job listings while keeping your active filters",
        ):
            clear_job_explorer_cache()
            st.rerun()


def render_quick_guide() -> None:
    """Render a collapsible quick-start guide for first-time users."""
    with st.expander("New here? How to use Job Explorer", expanded=False):
        st.markdown(
            """
            - **Search & Filter:** Type a job title, company, or city, or filter by remote work status. Filters query the server directly.
            - **Browse Pages:** Results load 20 listings at a time. Use **Previous** and **Next** to move through pages.
            - **Inspect Full Details:** Click **View Details** on any job card to read the full description, tags, and open the original posting link.
            """
        )


def _reset_job_filters() -> None:
    """Callback to reset filter widgets and pagination before rerun."""
    st.session_state["je_filter_title"] = ""
    st.session_state["je_filter_company"] = ""
    st.session_state["je_filter_location"] = ""
    st.session_state["je_filter_remote"] = "All"
    st.session_state["je_current_page"] = 1
    st.session_state["je_last_filters"] = (None, None, None, None)


def render_search_filters() -> Tuple[Optional[str], Optional[str], Optional[str], Optional[bool]]:
    """
    Render search inputs, remote selector, and Clear Filters action.

    Returns:
        Tuple of (title, company, location, remote_bool).
    """
    for key, default in (
        ("je_filter_title", ""),
        ("je_filter_company", ""),
        ("je_filter_location", ""),
        ("je_filter_remote", "All"),
        ("je_current_page", 1),
        ("je_selected_job_id", None),
    ):
        if key not in st.session_state:
            st.session_state[key] = default

    col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1.5, 1.2])

    with col1:
        st.text_input(
            label="Job Title",
            placeholder="e.g. Python, Backend, Data",
            key="je_filter_title",
        )
    with col2:
        st.text_input(
            label="Company",
            placeholder="e.g. Setsales, Bjak",
            key="je_filter_company",
        )
    with col3:
        st.text_input(
            label="Location",
            placeholder="e.g. Paris, Berlin",
            key="je_filter_location",
        )
    with col4:
        st.selectbox(
            label="Remote Work",
            options=REMOTE_FILTER_OPTIONS,
            key="je_filter_remote",
        )
    with col5:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        st.button(
            "Clear Filters",
            key="btn_clear_job_filters",
            use_container_width=True,
            on_click=_reset_job_filters,
        )

    title_val = normalize_filter_text(st.session_state["je_filter_title"])
    company_val = normalize_filter_text(st.session_state["je_filter_company"])
    location_val = normalize_filter_text(st.session_state["je_filter_location"])
    remote_val = map_remote_filter(st.session_state["je_filter_remote"])

    return (title_val, company_val, location_val, remote_val)


def render_job_card(job: Dict[str, Any]) -> None:
    """Render a compact, readable job listing card with View Details button."""
    job_id = job.get("id")
    title = html.escape(str(job.get("title") or "Untitled Position"))
    company = html.escape(str(job.get("company_name") or "Unknown Company"))
    raw_loc = job.get("location")
    location = html.escape(str(raw_loc).strip()) if raw_loc and str(raw_loc).strip() else "Not specified"
    remote_label = format_remote_status(job.get("remote"))
    job_types_label = html.escape(format_job_types(job.get("job_types")))
    posted_label = html.escape(format_posting_date(job.get("created_at") or job.get("inserted_at")))

    if remote_label == "Remote":
        badge_bg, badge_border, badge_fg = "#eff6ff", "#bfdbfe", "#1d4ed8"
    elif remote_label == "Non-remote":
        badge_bg, badge_border, badge_fg = "#f1f5f9", "#cbd5e1", "#334155"
    else:
        badge_bg, badge_border, badge_fg = "#f8fafc", "#e2e8f0", "#64748b"

    col_info, col_action = st.columns([5, 1.2])
    with col_info:
        st.markdown(
            f"""
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px 18px; margin-bottom: 10px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap;">
                    <div>
                        <div style="font-size: 1.02rem; font-weight: 600; color: #0f172a;">{title}</div>
                        <div style="font-size: 0.88rem; font-weight: 500; color: #2563eb; margin-top: 2px;">{company}</div>
                    </div>
                    <span style="background-color: {badge_bg}; border: 1px solid {badge_border}; color: {badge_fg}; font-size: 0.74rem; font-weight: 600; padding: 3px 10px; border-radius: 999px;">
                        {remote_label}
                    </span>
                </div>
                <div style="display: flex; gap: 18px; flex-wrap: wrap; margin-top: 10px; font-size: 0.82rem; color: #64748b;">
                    <div><strong style="color: #334155;">Location:</strong> {location}</div>
                    <div><strong style="color: #334155;">Type:</strong> {job_types_label}</div>
                    <div><strong style="color: #334155;">Posted:</strong> {posted_label}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_action:
        st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)
        if job_id is not None and st.button(
            "View Details",
            key=f"btn_view_job_{job_id}",
            use_container_width=True,
        ):
            st.session_state["je_selected_job_id"] = int(job_id)
            st.rerun()


def render_job_details_panel(client: TechPulseClient, job_id: int) -> None:
    """Fetch and render full job details for the selected job_id."""
    col_back, col_spacer = st.columns([1.4, 5])
    with col_back:
        if st.button("Back to Listings", key="btn_close_job_details", use_container_width=True):
            st.session_state["je_selected_job_id"] = None
            st.rerun()

    job_detail: Optional[Dict[str, Any]] = None
    detail_err: Optional[str] = None

    with st.spinner(f"Loading details for job #{job_id}..."):
        try:
            job_detail = fetch_job_detail_data(client, job_id)
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            detail_err = str(exc)
            logger.warning("Error fetching job detail %s: %s", job_id, exc)

    if detail_err or not isinstance(job_detail, dict):
        st.error(f"Unable to load job details. {detail_err or 'No data returned.'}")
        return

    title = html.escape(str(job_detail.get("title") or "Untitled Position"))
    company = html.escape(str(job_detail.get("company_name") or "Unknown Company"))
    raw_loc = job_detail.get("location")
    location = html.escape(str(raw_loc).strip()) if raw_loc and str(raw_loc).strip() else "Not specified"
    remote_label = format_remote_status(job_detail.get("remote"))
    job_types_label = html.escape(format_job_types(job_detail.get("job_types")))
    posted_label = html.escape(
        format_posting_date(job_detail.get("created_at") or job_detail.get("inserted_at"))
    )
    tags = job_detail.get("tags") or []
    tags_label = (
        ", ".join(html.escape(str(t)) for t in tags if str(t).strip())
        if isinstance(tags, list) and tags
        else "None listed"
    )

    st.markdown(
        f"""
        <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 22px 24px; margin-top: 8px; margin-bottom: 16px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);">
            <div style="font-size: 1.25rem; font-weight: 700; color: #0f172a;">{title}</div>
            <div style="font-size: 0.98rem; font-weight: 600; color: #2563eb; margin-top: 4px;">{company}</div>
            <div style="display: grid; grid-template-columns: repeat(2, minmax(180px, 1fr)); gap: 10px; margin-top: 16px; padding-top: 14px; border-top: 1px solid #e2e8f0; font-size: 0.86rem; color: #475569;">
                <div><strong style="color: #0f172a;">Location:</strong> {location}</div>
                <div><strong style="color: #0f172a;">Remote Status:</strong> {remote_label}</div>
                <div><strong style="color: #0f172a;">Job Types:</strong> {job_types_label}</div>
                <div><strong style="color: #0f172a;">Posting Date:</strong> {posted_label}</div>
                <div style="grid-column: 1 / -1;"><strong style="color: #0f172a;">Tags:</strong> {tags_label}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    raw_url = job_detail.get("url")
    if is_valid_http_url(raw_url):
        st.link_button(
            "Apply / View Original Posting",
            url=str(raw_url).strip(),
            type="primary",
        )
    else:
        st.info("Original application URL is not available for this job listing.")

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="font-size: 1.0rem; font-weight: 600; color: #0f172a; margin-bottom: 8px;">
            Job Description
        </div>
        """,
        unsafe_allow_html=True,
    )

    paragraphs = format_description_paragraphs(job_detail.get("description"))
    if not paragraphs:
        st.info("No description was provided for this job listing.")
    else:
        escaped_paragraphs = "".join(
            f"<p style='margin-bottom: 10px; line-height: 1.6; color: #334155;'>{html.escape(p)}</p>"
            for p in paragraphs
        )
        st.markdown(
            f"""
            <div style="background-color: #ffffff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 20px 24px; font-size: 0.9rem;">
                {escaped_paragraphs}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_pagination_controls(pagination: Dict[str, Any]) -> None:
    """Render Previous / Next pagination buttons and page summary."""
    col_prev, col_status, col_next = st.columns([1.2, 3.6, 1.2])

    with col_prev:
        if st.button(
            "Previous",
            key="btn_je_prev_page",
            disabled=pagination["disable_prev"],
            use_container_width=True,
        ):
            st.session_state["je_current_page"] = max(1, pagination["page"] - 1)
            st.rerun()

    with col_status:
        st.markdown(
            f"""
            <div style="text-align: center; padding-top: 8px; font-size: 0.86rem; color: #475569;">
                Page <strong style="color: #0f172a;">{pagination['page']}</strong> of
                <strong style="color: #0f172a;">{pagination['total_pages']}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_next:
        if st.button(
            "Next",
            key="btn_je_next_page",
            disabled=pagination["disable_next"],
            use_container_width=True,
        ):
            st.session_state["je_current_page"] = min(
                pagination["total_pages"],
                pagination["page"] + 1,
            )
            st.rerun()


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_job_explorer(client: TechPulseClient) -> None:
    """
    Render the complete Job Explorer dashboard page.

    Uses:
    - GET /jobs (server-side filtering and pagination)
    - GET /jobs/{job_id} (individual job detail view)
    """
    render_header()
    render_quick_guide()
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    active_filters = render_search_filters()
    current_page, updated_last_filters = apply_filter_change_reset(
        current_filters=active_filters,
        last_filters=st.session_state.get("je_last_filters"),
        current_page=int(st.session_state.get("je_current_page", 1)),
    )
    st.session_state["je_current_page"] = current_page
    st.session_state["je_last_filters"] = updated_last_filters

    # If a specific job is selected for inspection, render its detail view
    selected_job_id = st.session_state.get("je_selected_job_id")
    if selected_job_id is not None:
        render_job_details_panel(client, int(selected_job_id))
        return

    title_f, company_f, location_f, remote_f = active_filters
    offset = max(0, (current_page - 1) * DEFAULT_PAGE_SIZE)

    jobs_data: Optional[Dict[str, Any]] = None
    jobs_err: Optional[str] = None

    with st.spinner("Loading job listings..."):
        try:
            jobs_data = fetch_jobs_data(
                client,
                limit=DEFAULT_PAGE_SIZE,
                offset=offset,
                title=title_f,
                company=company_f,
                location=location_f,
                remote=remote_f,
            )
        except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
            jobs_err = str(exc)
            logger.warning("Error fetching jobs list: %s", exc)

    if jobs_err or not isinstance(jobs_data, dict):
        st.error(f"Failed to load job listings. {jobs_err or 'No data returned.'}")
        return

    total_results = int(jobs_data.get("total", 0))
    jobs_list = jobs_data.get("jobs", [])
    pagination = compute_pagination_state(
        current_page=current_page,
        total_items=total_results,
        page_size=DEFAULT_PAGE_SIZE,
    )

    if total_results == 0 or not jobs_list:
        st.info(
            "No job listings matched your current search or filter criteria. Try clearing or broadening your filters."
        )
        return

    st.markdown(
        f"""
        <div style="font-size: 0.86rem; color: #475569; margin: 6px 0 12px 0;">
            Showing <strong style="color: #0f172a;">{pagination['start_item']}-{pagination['end_item']}</strong>
            of <strong style="color: #0f172a;">{total_results:,}</strong> matching jobs
        </div>
        """,
        unsafe_allow_html=True,
    )

    for job in jobs_list:
        render_job_card(job)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    render_pagination_controls(pagination)
