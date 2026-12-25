"""
Job Explorer View for TechPulse Frontend Dashboard (Stage 5 Redesign).

Recruitment Intelligence Interface:
- Hero Page Header with workspace eyebrow and Refresh Data action
- Dedicated Filter Panel with active filter feedback badges and Clear Filters
- Scannable Recruitment-Grade Job Cards with prominent titles, company attribution,
  remote/employment-type pills, metadata bar, and integrated View Details action
- Two-column Job Detail View (Description 1.65fr + Role Summary & Tags 1fr)
- Server-side Pagination Controls

Preserves all API calls, caching, filter reset callbacks, and error handling.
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
from frontend.components.ui import (
    render_filter_panel,
    render_page_header,
    render_section_header,
    render_status_badge,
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
    """Render the Job Explorer page header and refresh button."""
    if render_page_header(
        title="Job Explorer",
        subtitle="Search, filter, and inspect job postings from the live database.",
        action_label="Refresh Data",
        action_key="btn_refresh_job_explorer",
        action_help="Fetch the latest job listings while keeping your active filters",
    ):
        clear_job_explorer_cache()
        st.rerun()


def _reset_job_filters() -> None:
    """Callback to reset filter widgets and pagination before rerun."""
    st.session_state["je_filter_title"] = ""
    st.session_state["je_filter_company"] = ""
    st.session_state["je_filter_location"] = ""
    st.session_state["je_filter_remote"] = "All"
    st.session_state["je_current_page"] = 1
    st.session_state["je_last_filters"] = (None, None, None, None)
    st.session_state["je_selected_job_id"] = None


def render_search_filters() -> Tuple[Optional[str], Optional[str], Optional[str], Optional[bool]]:
    """
    Render search inputs, remote selector, Clear Filters, and active filter feedback.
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

    with render_filter_panel("Search & Filters"):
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
            st.markdown("<div class='tp-col-spacer' style='height: 28px;'></div>", unsafe_allow_html=True)
            st.button(
                "Clear Filters",
                key="btn_clear_job_filters",
                width="stretch",
                on_click=_reset_job_filters,
            )

        title_val = normalize_filter_text(st.session_state["je_filter_title"])
        company_val = normalize_filter_text(st.session_state["je_filter_company"])
        location_val = normalize_filter_text(st.session_state["je_filter_location"])
        remote_val = map_remote_filter(st.session_state["je_filter_remote"])

        badges: List[str] = []
        if title_val:
            badges.append(render_status_badge(f"Title: {title_val}", tone="blue"))
        if company_val:
            badges.append(render_status_badge(f"Company: {company_val}", tone="blue"))
        if location_val:
            badges.append(render_status_badge(f"Location: {location_val}", tone="blue"))
        if remote_val is True:
            badges.append(render_status_badge("Remote: Remote", tone="blue"))
        elif remote_val is False:
            badges.append(render_status_badge("Remote: Non-remote", tone="slate"))

        if badges:
            st.markdown(
                f"<div style='display: flex; gap: 8px; flex-wrap: wrap; margin-top: 6px;'>{''.join(badges)}</div>",
                unsafe_allow_html=True,
            )

    return (title_val, company_val, location_val, remote_val)


def render_job_card(job: Dict[str, Any]) -> None:
    """Render a minimal editorial job row with refined badges and View Details action."""
    job_id = job.get("id")
    title = html.escape(str(job.get("title") or "Untitled Position"))
    company = html.escape(str(job.get("company_name") or "Unknown Company"))
    raw_loc = job.get("location")
    location = html.escape(str(raw_loc).strip()) if raw_loc and str(raw_loc).strip() else "Not specified"
    remote_label = format_remote_status(job.get("remote"))
    job_types_label = format_job_types(job.get("job_types"))
    posted_label = html.escape(format_posting_date(job.get("created_at") or job.get("inserted_at")))

    remote_tone = (
        "blue" if remote_label == "Remote"
        else ("slate" if remote_label == "Non-remote" else "neutral")
    )
    remote_badge = render_status_badge(remote_label, tone=remote_tone)
    type_badge = (
        render_status_badge(job_types_label, tone="neutral")
        if job_types_label != "Not specified"
        else ""
    )

    col_info, col_action = st.columns([5.0, 1.1])
    with col_info:
        badges_html = f"{remote_badge}{type_badge}"
        st.markdown(
            "\n".join(
                [
                    '<div class="tp-job-row">',
                    f'<div style="font-size: 1.0rem; font-weight: 600; color: var(--tp-text-primary, #111111); letter-spacing: -0.015em; line-height: 1.3; transition: color 0.32s ease;">{title}</div>',
                    '<div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-top: 5px;">',
                    f'<span style="font-size: 0.84rem; font-weight: 600; color: var(--tp-accent-primary, #2563EB); transition: color 0.32s ease;">{company}</span>',
                    '<span style="color: var(--tp-border-default, #E4E4E7); transition: color 0.32s ease;">&middot;</span>',
                    f'<span style="font-size: 0.78rem; color: var(--tp-text-secondary, #52525B); transition: color 0.32s ease;">{location}</span>',
                    '<span style="color: var(--tp-border-default, #E4E4E7); transition: color 0.32s ease;">&middot;</span>',
                    f'<span style="font-size: 0.78rem; color: var(--tp-text-secondary, #52525B); font-variant-numeric: tabular-nums slashed-zero; font-feature-settings: \'zero\' 1, \'tnum\' 1; transition: color 0.32s ease;">{posted_label}</span>',
                    badges_html,
                    "</div>",
                    "</div>",
                ]
            ),
            unsafe_allow_html=True,
        )

    with col_action:
        st.markdown("<div class='tp-col-spacer' style='height: 14px;'></div>", unsafe_allow_html=True)
        if job_id is not None and st.button(
            "View Details",
            key=f"btn_view_job_{job_id}",
            width="stretch",
        ):
            st.session_state["je_selected_job_id"] = int(job_id)
            st.rerun()

    st.markdown('<div class="tp-job-divider"></div>', unsafe_allow_html=True)


def render_job_details_panel(client: TechPulseClient, job_id: int) -> None:
    """Fetch and render full job details in a two-column recruitment layout."""
    col_back, col_spacer = st.columns([1.4, 5])
    with col_back:
        if st.button("Back to Listings", key="btn_close_job_details", width="stretch"):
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
    remote_tone = (
        "blue" if remote_label == "Remote"
        else ("slate" if remote_label == "Non-remote" else "neutral")
    )
    remote_badge = render_status_badge(remote_label, tone=remote_tone)
    job_types_label = html.escape(format_job_types(job_detail.get("job_types")))
    posted_label = html.escape(
        format_posting_date(job_detail.get("created_at") or job_detail.get("inserted_at"))
    )
    tags = job_detail.get("tags") or []
    tags_html = (
        " ".join(render_status_badge(str(tag), tone="neutral") for tag in tags if str(tag).strip())
        if isinstance(tags, list) and tags
        else "<span style='color: var(--tp-text-secondary, #52525B); transition: color 0.32s ease;'>None listed</span>"
    )

    col_desc, col_meta = st.columns([1.65, 1], gap="large")

    with col_desc:
        st.markdown(
            f"""
            <div style="padding: 12px 0 14px 0; border-bottom: 1px solid var(--tp-border-default, #E4E4E7); margin-bottom: 16px; transition: border-color 0.35s ease;">
                <div style="font-size: 1.35rem; font-weight: 700; color: var(--tp-text-primary, #111111); letter-spacing: -0.025em; transition: color 0.32s ease;">{title}</div>
                <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 6px;">
                    <span style="font-size: 0.94rem; font-weight: 600; color: var(--tp-accent-primary, #2563EB); transition: color 0.32s ease;">{company}</span>
                    {remote_badge}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_section_header("Job Description", margin_bottom="8px")
        paragraphs = format_description_paragraphs(job_detail.get("description"))
        if not paragraphs:
            st.info("No description was provided for this job listing.")
        else:
            escaped_paragraphs = "".join(
                f"<p style='margin-bottom: 10px; line-height: 1.65; color: var(--tp-text-body, #27272A); transition: color 0.32s ease;'>{html.escape(p)}</p>"
                for p in paragraphs
            )
            st.markdown(
                f"<div style='font-size: 0.9rem;'>{escaped_paragraphs}</div>",
                unsafe_allow_html=True,
            )

    with col_meta:
        with st.container(border=True):
            render_section_header("Role Summary", margin_bottom="10px")
            st.markdown(
                f"""
                <div style="display: flex; flex-direction: column; gap: 10px; font-size: 0.85rem; color: var(--tp-text-secondary, #52525B); margin-bottom: 16px; transition: color 0.32s ease;">
                    <div><strong>Location:</strong> <span style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{location}</span></div>
                    <div><strong>Remote Status:</strong> <span style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{remote_label}</span></div>
                    <div><strong>Job Types:</strong> <span style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{job_types_label}</span></div>
                    <div><strong>Posting Date:</strong> <span style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{posted_label}</span></div>
                </div>
                <div style="padding-top: 12px; border-top: 1px solid var(--tp-border-default, #E4E4E7); margin-bottom: 16px; transition: border-color 0.35s ease;">
                    <div style="font-size: 0.75rem; font-weight: 600; color: var(--tp-text-secondary, #52525B); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px; transition: color 0.32s ease;">Tags</div>
                    <div style="display: flex; gap: 6px; flex-wrap: wrap;">{tags_html}</div>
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
                    width="stretch",
                )
            else:
                st.info("Original application URL is not available for this job listing.")


def render_pagination_controls(pagination: Dict[str, Any]) -> None:
    """Render Previous / Next pagination buttons and page summary."""
    col_prev, col_status, col_next = st.columns([1.2, 3.6, 1.2])

    with col_prev:
        if st.button(
            "Previous",
            key="btn_je_prev_page",
            disabled=pagination["disable_prev"],
            width="stretch",
        ):
            st.session_state["je_current_page"] = max(1, pagination["page"] - 1)
            st.rerun()

    with col_status:
        st.markdown(
            f"""
            <div style="text-align: center; padding-top: 8px; font-size: 0.86rem; color: var(--tp-text-secondary, #52525B); transition: color 0.32s ease;">
                Page <strong style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{pagination['page']}</strong> of
                <strong style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{pagination['total_pages']}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_next:
        if st.button(
            "Next",
            key="btn_je_next_page",
            disabled=pagination["disable_next"],
            width="stretch",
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
    Render the Stage 5 Job Explorer dashboard page.
    """
    render_header()

    active_filters = render_search_filters()
    prev_filters = st.session_state.get("je_last_filters")
    if prev_filters is not None and active_filters != prev_filters:
        st.session_state["je_selected_job_id"] = None

    current_page, updated_last_filters = apply_filter_change_reset(
        current_filters=active_filters,
        last_filters=prev_filters,
        current_page=int(st.session_state.get("je_current_page", 1)),
    )
    st.session_state["je_current_page"] = current_page
    st.session_state["je_last_filters"] = updated_last_filters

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

    if total_results > 0 and not jobs_list and pagination["page"] != current_page:
        st.session_state["je_current_page"] = pagination["page"]
        st.rerun()

    if total_results == 0 or not jobs_list:
        st.info(
            "No job listings matched your current search or filter criteria. Try clearing or broadening your filters."
        )
        return

    st.markdown(
        f"""
        <div style="font-size: 0.86rem; color: var(--tp-text-secondary, #52525B); margin: 10px 0 12px 0; transition: color 0.32s ease;">
            Showing <strong style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{pagination['start_item']}-{pagination['end_item']}</strong>
            of <strong style="color: var(--tp-text-primary, #111111); transition: color 0.32s ease;">{total_results:,}</strong> matching jobs
        </div>
        """,
        unsafe_allow_html=True,
    )

    for job in jobs_list:
        render_job_card(job)

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    render_pagination_controls(pagination)
