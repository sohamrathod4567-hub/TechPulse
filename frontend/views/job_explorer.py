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
    render_page_header,
    render_section_header,
    render_status_badge,
)
from frontend.styles.theme import get_job_detail_scroll_script

logger = logging.getLogger("techpulse.frontend.views.job_explorer")

DEFAULT_PAGE_SIZE = 20
REMOTE_FILTER_OPTIONS = ("All", "Remote", "Non-remote")
MAX_SKILL_FILTERS = 5

# Title, company, location, remote, skills
JobFilters = Tuple[Optional[str], Optional[str], Optional[str], Optional[bool], Tuple[str, ...]]
NO_FILTERS: JobFilters = (None, None, None, None, ())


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
    skills: Tuple[str, ...] = (),
) -> Dict[str, Any]:
    """Retrieve paginated and filtered job listings with 5-minute caching."""
    return _client.get_jobs(
        limit=limit,
        offset=offset,
        title=title,
        company=company,
        location=location,
        remote=remote,
        skills=skills,
    )


@st.cache_data(ttl=300, show_spinner=False)
def fetch_skill_options(_client: TechPulseClient) -> List[str]:
    """Retrieve the skills that jobs ask for, most wanted first, with 5-minute caching."""
    data = _client.get_top_skills(limit=100)
    return [str(item["skill"]) for item in data.get("skills") or [] if item.get("skill")]


@st.cache_data(ttl=300, show_spinner=False)
def fetch_job_detail_data(_client: TechPulseClient, job_id: int) -> Dict[str, Any]:
    """Retrieve a single job posting by ID with 5-minute caching."""
    return _client.get_job_by_id(job_id)


def clear_job_explorer_cache() -> None:
    """Invalidate all cached job listing and job detail responses."""
    fetch_jobs_data.clear()
    fetch_job_detail_data.clear()
    fetch_skill_options.clear()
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


def split_job_type_chips(job_types: Any, max_chips: int = 2) -> Tuple[List[str], int]:
    """Split, deduplicate, and truncate job_types into visible chips and overflow count."""
    if not isinstance(job_types, list):
        return [], 0

    unique: List[str] = []
    seen: set[str] = set()
    for item in job_types:
        for part in str(item).split(","):
            cleaned = part.strip()
            if not cleaned:
                continue
            key = cleaned.casefold()
            if key not in seen:
                seen.add(key)
                unique.append(cleaned)

    limit = max(0, int(max_chips))
    visible = unique[:limit]
    overflow = max(0, len(unique) - len(visible))
    return visible, overflow


def classify_description_blocks(description: Optional[str]) -> List[Tuple[str, str]]:
    """Classify description paragraphs into ('heading'|'bullet'|'prose', text) blocks."""
    blocks: List[Tuple[str, str]] = []
    for paragraph in format_description_paragraphs(description):
        if paragraph.startswith("•"):
            text = paragraph[1:].strip()
            if text:
                blocks.append(("bullet", text))
        elif paragraph.startswith(("- ", "* ", "– ")):
            text = paragraph[2:].strip()
            if text:
                blocks.append(("bullet", text))
        elif len(paragraph) <= 48 and (
            paragraph.endswith(":")
            or (not paragraph.endswith((".", "!", "?")) and len(paragraph.split()) <= 5)
        ):
            blocks.append(("heading", paragraph))
        else:
            blocks.append(("prose", paragraph))
    return blocks


def _render_formatted_description_html(description: Optional[str]) -> str:
    """Build escaped HTML blocks for a structured job description."""
    parts: List[str] = []
    for kind, text in classify_description_blocks(description):
        escaped = html.escape(text)
        if kind == "heading":
            parts.append(f'<div class="tp-je-desc-heading">{escaped}</div>')
        elif kind == "bullet":
            parts.append(
                f'<div class="tp-je-desc-bullet"><span class="tp-je-desc-dot">&bull;</span><span>{escaped}</span></div>'
            )
        else:
            parts.append(f'<p class="tp-je-desc-prose">{escaped}</p>')
    return "".join(parts)


def _select_job(job_id: int) -> None:
    """Select a job posting for the split-pane preview."""
    st.session_state["je_selected_job_id"] = int(job_id)


def _clear_job_selection() -> None:
    """Close the opened job and return to the listings."""
    st.session_state["je_selected_job_id"] = None


def _go_to_page(page_num: int) -> None:
    """Navigate to a pagination page and reset selection to preview the first job."""
    st.session_state["je_current_page"] = max(1, int(page_num))
    st.session_state["je_selected_job_id"] = None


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
    current_filters: JobFilters,
    last_filters: Optional[JobFilters],
    current_page: int,
) -> Tuple[int, JobFilters]:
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
        subtitle="Search, filter, and inspect job postings, newest first.",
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
    st.session_state["je_filter_skills"] = []
    st.session_state["je_current_page"] = 1
    st.session_state["je_last_filters"] = NO_FILTERS
    st.session_state["je_selected_job_id"] = None


def open_jobs(
    *,
    title: str = "",
    company: str = "",
    location: str = "",
    skill: str = "",
) -> None:
    """
    Switch to Job Explorer with only these filters set. Call from a callback.

    All other filters are cleared, so the result fits the chart bar that was clicked. It can
    hold more jobs than the bar: text filters match part of a name, so "London" also finds
    "London, Paris".
    """
    _reset_job_filters()
    st.session_state["je_filter_title"] = title
    st.session_state["je_filter_company"] = company
    st.session_state["je_filter_location"] = location
    st.session_state["je_filter_skills"] = [skill] if skill else []
    st.session_state["active_page"] = "Job Explorer"


def _render_skill_filter(client: TechPulseClient) -> Tuple[str, ...]:
    """Render the skill picker. Returns the chosen skills in a stable order."""
    chosen = list(st.session_state["je_filter_skills"])
    try:
        options = fetch_skill_options(client)
        placeholder = "e.g. Python, Docker"
    except TechPulseAPIError as exc:
        logger.warning("Error fetching skill options: %s", exc)
        options = []
        placeholder = "Skills could not be loaded"
    # A chosen skill must stay in the options, or Streamlit raises an error.
    options = options + [skill for skill in chosen if skill not in options]
    selected = st.multiselect(
        label="Skills (jobs must ask for all)",
        options=options,
        placeholder=placeholder,
        max_selections=MAX_SKILL_FILTERS,
        disabled=not options,
        select_all=False,  # Enter would pick every match, and no job asks for all of them
        wrap=True,
        key="je_filter_skills",
    )
    return tuple(sorted(selected))


def render_search_filters(client: TechPulseClient) -> JobFilters:
    """
    Render search inputs, remote selector, Clear Filters, and active filter feedback.
    """
    for key, default in (
        ("je_filter_title", ""),
        ("je_filter_company", ""),
        ("je_filter_location", ""),
        ("je_filter_remote", "All"),
        ("je_filter_skills", []),
        ("je_current_page", 1),
        ("je_selected_job_id", None),
    ):
        if key not in st.session_state:
            st.session_state[key] = default

    with st.container(key="je_filter_box"):
        render_section_header("Search & Filters", margin_bottom="8px")
        col1, col2, col3, col4 = st.columns([2, 2, 2, 1.5])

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

        col_skills, col_clear = st.columns([6, 1.5])
        with col_skills:
            skills_val = _render_skill_filter(client)
        with col_clear:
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
                f"<div class='tp-filter-badges' style='display: flex; gap: 8px; flex-wrap: wrap; margin: 6px 0 4px 0;'>{''.join(badges)}</div>",
                unsafe_allow_html=True,
            )

    return (title_val, company_val, location_val, remote_val, skills_val)


def render_job_card(
    job: Dict[str, Any],
    is_active: bool = False,
    is_selected: bool = False,
) -> None:
    """
    Render a compact frosted job feed card with truncated chips and inspect action.

    The first job is previewed (active) by default. Only a job the user opened is
    selected, so on phones the first card can still be opened.
    """
    job_id = job.get("id")
    title = html.escape(str(job.get("title") or "Untitled Position"))
    company = html.escape(str(job.get("company_name") or "Unknown Company"))
    raw_loc = job.get("location")
    location = html.escape(str(raw_loc).strip()) if raw_loc and str(raw_loc).strip() else "Not specified"
    remote_label = format_remote_status(job.get("remote"))
    posted_label = html.escape(format_posting_date(job.get("created_at") or job.get("inserted_at")))

    remote_tone = (
        "blue" if remote_label == "Remote"
        else ("slate" if remote_label == "Non-remote" else "neutral")
    )
    remote_badge = render_status_badge(remote_label, tone=remote_tone)
    visible_types, overflow_count = split_job_type_chips(job.get("job_types"), max_chips=1)
    type_badges = "".join(render_status_badge(chip, tone="neutral") for chip in visible_types)
    if overflow_count > 0:
        type_badges += render_status_badge(f"+{overflow_count}", tone="neutral")

    active_marker = " tp-je-card-active" if is_active else ""

    with st.container(key=f"je_card_{job_id if job_id is not None else 'na'}"):
        st.markdown(
            "\n".join(
                [
                    f'<div class="tp-je-card-inner{active_marker}">',
                    f'<div class="tp-je-card-title" role="heading" aria-level="3">{title}</div>',
                    '<div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap; margin-top: 5px;">',
                    f'<span style="font-size: 0.80rem; font-weight: 600; color: var(--tp-accent-primary-dark, #1D4ED8);">{company}</span>',
                    '<span style="color: var(--tp-border-strong, #D4D4D8);">&middot;</span>',
                    f'<span style="font-size: 0.76rem; color: var(--tp-text-secondary, #52525B);">{location}</span>',
                    '<span style="color: var(--tp-border-strong, #D4D4D8);">&middot;</span>',
                    '<span style="font-size: 0.76rem; color: var(--tp-text-muted, #71717A); font-variant-numeric: tabular-nums slashed-zero; font-feature-settings: \'zero\' 1, \'tnum\' 1;">'
                    f'{posted_label}</span>',
                    "</div>",
                    "</div>",
                ]
            ),
            unsafe_allow_html=True,
        )

        col_chips, col_action = st.columns([3.8, 1.3], gap="small")
        with col_chips:
            st.markdown(
                f'<div class="tp-je-badges" style="padding-top: 4px;">{remote_badge}{type_badges}</div>',
                unsafe_allow_html=True,
            )
        with col_action:
            if job_id is not None:
                st.button(
                    "Viewing" if is_selected else "Inspect",
                    key=f"btn_view_job_{job_id}",
                    disabled=is_selected,
                    width="stretch",
                    on_click=_select_job,
                    args=(int(job_id),),
                )


def render_job_preview_pane(
    client: TechPulseClient,
    job_data: Optional[Dict[str, Any]],
    job_id: Optional[int] = None,
) -> None:
    """Render the sticky right-hand reading pane for the selected job posting."""
    resolved_detail: Optional[Dict[str, Any]] = None
    if isinstance(job_data, dict):
        resolved_detail = job_data
    elif job_id is not None:
        detail_err: Optional[str] = None
        with st.spinner(f"Loading details for job #{job_id}..."):
            try:
                fetched = fetch_job_detail_data(client, int(job_id))
                if isinstance(fetched, dict):
                    resolved_detail = fetched
            except (APIConnectionError, APIResponseError, TechPulseAPIError) as exc:
                detail_err = str(exc)
                logger.warning("Error fetching job detail %s: %s", job_id, exc)
        if detail_err:
            st.error(f"Unable to load job details. {detail_err}")
            return

    if not isinstance(resolved_detail, dict):
        st.info("Select a job listing to inspect its details.")
        return

    title = html.escape(str(resolved_detail.get("title") or "Untitled Position"))
    company = html.escape(str(resolved_detail.get("company_name") or "Unknown Company"))
    raw_loc = resolved_detail.get("location")
    location = html.escape(str(raw_loc).strip()) if raw_loc and str(raw_loc).strip() else "Not specified"
    remote_label = format_remote_status(resolved_detail.get("remote"))
    remote_tone = (
        "blue" if remote_label == "Remote"
        else ("slate" if remote_label == "Non-remote" else "neutral")
    )
    remote_badge = render_status_badge(remote_label, tone=remote_tone)
    job_types_label = html.escape(format_job_types(resolved_detail.get("job_types")))
    posted_label = html.escape(
        format_posting_date(resolved_detail.get("created_at") or resolved_detail.get("inserted_at"))
    )
    tags = resolved_detail.get("tags") or []
    tags_html = (
        " ".join(render_status_badge(str(tag), tone="neutral") for tag in tags if str(tag).strip())
        if isinstance(tags, list) and tags
        else "<span style='font-size: 0.80rem; color: var(--tp-text-muted, #71717A);'>None listed</span>"
    )

    with st.container(key="je_detail_box"):
        st.markdown(
            f"""
            <div style="margin-bottom: 12px;">
                <div role="heading" aria-level="2" style="font-size: 1.28rem; font-weight: 700; color: var(--tp-text-primary, #111111); letter-spacing: -0.025em; line-height: 1.25;">{title}</div>
                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-top: 7px;">
                    <span style="font-size: 0.90rem; font-weight: 600; color: var(--tp-accent-primary-dark, #1D4ED8);">{company}</span>
                    {remote_badge}
                    <span style="font-size: 0.78rem; color: var(--tp-text-muted, #71717A); font-variant-numeric: tabular-nums slashed-zero; font-feature-settings: 'zero' 1, 'tnum' 1;">Posted {posted_label}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        raw_url = resolved_detail.get("url")
        if is_valid_http_url(raw_url):
            st.link_button(
                "Apply / View Original Posting",
                url=str(raw_url).strip(),
                type="primary",
                width="stretch",
            )
        else:
            st.info("Original application URL is not available for this job listing.")

        st.markdown(
            f"""
            <div class="tp-je-meta-grid">
                <div class="tp-je-meta-cell">
                    <div class="tp-je-meta-label">Location</div>
                    <div class="tp-je-meta-value">{location}</div>
                </div>
                <div class="tp-je-meta-cell">
                    <div class="tp-je-meta-label">Work Model</div>
                    <div class="tp-je-meta-value">{remote_label}</div>
                </div>
                <div class="tp-je-meta-cell">
                    <div class="tp-je-meta-label">Employment Type</div>
                    <div class="tp-je-meta-value">{job_types_label}</div>
                </div>
                <div class="tp-je-meta-cell">
                    <div class="tp-je-meta-label">Posted Date</div>
                    <div class="tp-je-meta-value">{posted_label}</div>
                </div>
            </div>
            <div style="margin-bottom: 14px;">
                <div class="tp-je-meta-label" style="margin-bottom: 6px;">Tags</div>
                <div style="display: flex; gap: 6px; flex-wrap: wrap;">{tags_html}</div>
            </div>
            <div style="border-top: 1px solid var(--tp-border-default, #E4E4E7); margin: 8px 0 12px 0;"></div>
            """,
            unsafe_allow_html=True,
        )

        render_section_header("Job Description", margin_bottom="8px")
        desc_html = _render_formatted_description_html(resolved_detail.get("description"))
        if not desc_html:
            st.info("No description was provided for this job listing.")
        else:
            st.markdown(
                f'<div class="tp-je-detail-scroll">{desc_html}</div>',
                unsafe_allow_html=True,
            )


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
                <div role="heading" aria-level="2" style="font-size: 1.35rem; font-weight: 700; color: var(--tp-text-primary, #111111); letter-spacing: -0.025em; transition: color 0.32s ease;">{title}</div>
                <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 6px;">
                    <span style="font-size: 0.94rem; font-weight: 600; color: var(--tp-accent-primary-dark, #1D4ED8); transition: color 0.32s ease;">{company}</span>
                    {remote_badge}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_section_header("Job Description", margin_bottom="8px")
        desc_html = _render_formatted_description_html(job_detail.get("description"))
        if not desc_html:
            st.info("No description was provided for this job listing.")
        else:
            st.markdown(
                f"<div>{desc_html}</div>",
                unsafe_allow_html=True,
            )

    with col_meta:
        with st.container(border=True):
            render_section_header("Role Summary", margin_bottom="10px")
            st.markdown(
                f"""
                <div class="tp-je-meta-grid" style="margin-top: 4px;">
                    <div class="tp-je-meta-cell">
                        <div class="tp-je-meta-label">Location</div>
                        <div class="tp-je-meta-value">{location}</div>
                    </div>
                    <div class="tp-je-meta-cell">
                        <div class="tp-je-meta-label">Remote Status</div>
                        <div class="tp-je-meta-value">{remote_label}</div>
                    </div>
                    <div class="tp-je-meta-cell">
                        <div class="tp-je-meta-label">Job Types</div>
                        <div class="tp-je-meta-value">{job_types_label}</div>
                    </div>
                    <div class="tp-je-meta-cell">
                        <div class="tp-je-meta-label">Posting Date</div>
                        <div class="tp-je-meta-value">{posted_label}</div>
                    </div>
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
    """Render compact pill pagination controls and page summary."""
    col_prev, col_status, col_next = st.columns([1.1, 2.0, 1.1])

    with col_prev:
        st.button(
            "← Prev",
            key="btn_je_prev_page",
            disabled=pagination["disable_prev"],
            width="stretch",
            on_click=_go_to_page,
            args=(max(1, pagination["page"] - 1),),
        )

    with col_status:
        st.markdown(
            f"""
            <div style="text-align: center; padding-top: 8px; font-size: 0.82rem; color: var(--tp-text-secondary, #52525B); font-variant-numeric: tabular-nums slashed-zero; font-feature-settings: 'zero' 1, 'tnum' 1;">
                Page <strong style="color: var(--tp-text-primary, #111111);">{pagination['page']}</strong> /
                <strong style="color: var(--tp-text-primary, #111111);">{pagination['total_pages']}</strong>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_next:
        st.button(
            "Next →",
            key="btn_je_next_page",
            disabled=pagination["disable_next"],
            width="stretch",
            on_click=_go_to_page,
            args=(min(pagination["total_pages"], pagination["page"] + 1),),
        )


# ---------------------------------------------------------------------------
# Main View Orchestrator
# ---------------------------------------------------------------------------


def render_job_explorer(client: TechPulseClient) -> None:
    """
    Render the Stage 5 Job Explorer dashboard page.
    """
    st.html(get_job_detail_scroll_script(), unsafe_allow_javascript=True)
    render_header()

    active_filters = render_search_filters(client)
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

    title_f, company_f, location_f, remote_f, skills_f = active_filters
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
                skills=skills_f,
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
        <div style="font-size: 0.84rem; color: var(--tp-text-secondary, #52525B); margin: 10px 0 12px 0; font-variant-numeric: tabular-nums slashed-zero; font-feature-settings: 'zero' 1, 'tnum' 1; transition: color 0.32s ease;">
            Showing <strong style="color: var(--tp-text-primary, #111111);">{pagination['start_item']}&ndash;{pagination['end_item']}</strong>
            of <strong style="color: var(--tp-text-primary, #111111);">{total_results:,}</strong> matching jobs
        </div>
        """,
        unsafe_allow_html=True,
    )

    preview_job = next(
        (j for j in jobs_list if isinstance(j, dict) and j.get("id") == selected_job_id),
        jobs_list[0],
    )
    preview_job_id = preview_job.get("id") if isinstance(preview_job, dict) else None

    is_opened = selected_job_id is not None and preview_job_id == selected_job_id

    col_list, col_detail = st.columns([1.0, 1.38], gap="medium")
    with col_list:
        for job in jobs_list:
            is_active = job.get("id") == preview_job_id
            render_job_card(job, is_active=is_active, is_selected=is_active and is_opened)
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        render_pagination_controls(pagination)

    with col_detail:
        if is_opened:
            st.button("Back to listings", key="btn_je_back", on_click=_clear_job_selection)
        render_job_preview_pane(client, preview_job, job_id=preview_job_id)
