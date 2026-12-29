"""
Resume Skill Extractor View for TechPulse Frontend Dashboard.

Allows users to upload a resume (PDF, DOCX, TXT, MD) or paste plain text
to identify technical skills mapped to TechPulse's skill
taxonomy and job market demand, without persisting resume content.
"""

from __future__ import annotations

import csv
import html
import io
import json
import logging
from typing import Any, Dict, List

import plotly.graph_objects as go
import streamlit as st

from frontend.api.client import TechPulseAPIError, TechPulseClient
from frontend.components.charts import (
    _apply_left_aligned_y_labels,
    _base_hoverlabel,
    _base_yaxis,
    _build_count_xaxis,
    _make_unique_y_keys,
    _safe_int,
    _safe_text,
    create_empty_chart,
)
from frontend.components.ui import (
    render_chart_card,
    render_info_card,
    render_kpi_card,
    render_page_header,
    render_section_header,
    render_status_badge,
)
from frontend.styles.theme import (
    CHART_BG_COLOR,
    FONT_FAMILY,
    FONT_MONO,
    PLOT_BG_COLOR,
    get_theme_tokens,
)

logger = logging.getLogger("techpulse.frontend.views.resume_analyzer")

MAX_RESUME_BYTES = 5 * 1024 * 1024
ALLOWED_UPLOAD_TYPES = ["pdf", "docx", "txt", "md"]

SESSION_RESULT_KEY = "resume_extraction_result"
SESSION_ERROR_KEY = "resume_extraction_error"


def _clear_resume_results() -> None:
    """Reset persisted resume extraction results and errors in session state."""
    st.session_state[SESSION_RESULT_KEY] = None
    st.session_state[SESSION_ERROR_KEY] = None


def format_skills_as_csv(skills: List[Dict[str, Any]]) -> str:
    """
    Serialize extracted resume skills into a clean UTF-8 CSV string.

    Args:
        skills: List of skill dicts with 'skill', 'category', and 'market_job_count'.

    Returns:
        str: Formatted CSV document including header row.
    """
    buf = io.StringIO(newline="")
    writer = csv.writer(buf)
    writer.writerow(["skill", "category", "market_job_count"])
    for item in skills or []:
        writer.writerow(
            [
                _safe_text(item.get("skill"), ""),
                _safe_text(item.get("category"), ""),
                _safe_int(item.get("market_job_count"), 0),
            ]
        )
    return buf.getvalue()


def format_skills_as_json(result: Dict[str, Any]) -> str:
    """
    Serialize a resume extraction response dictionary to pretty-printed JSON.

    Args:
        result: Full extraction response payload.

    Returns:
        str: Indented JSON representation.
    """
    return json.dumps(result or {}, indent=2, ensure_ascii=False)


def build_category_badges_html(
    category: str,
    skill_names: List[str],
    demand_by_skill: Dict[str, int],
) -> str:
    """
    Build safe, compact HTML for a single taxonomy category heading and skill badges.

    Args:
        category: Canonical taxonomy category label.
        skill_names: Ordered skill names belonging to the category.
        demand_by_skill: Mapping of canonical skill name -> active market job count.

    Returns:
        str: Escaped HTML snippet suitable for Streamlit markdown rendering.
    """
    safe_category = html.escape(str(category))
    badges: List[str] = []
    for raw_name in skill_names:
        skill_name = str(raw_name)
        count = _safe_int(demand_by_skill.get(skill_name), 0)
        if count > 0:
            label = f"{skill_name} · {count:,}"
            tone = "blue"
        else:
            label = skill_name
            tone = "slate"
        badges.append(render_status_badge(label, tone=tone))

    badges_markup = "".join(badges)
    return (
        '<div>'
        f'<div style="font-size: 0.78rem; font-weight: 600; color: var(--tp-text-secondary); '
        f'letter-spacing: 0.02em; margin-bottom: 6px;">{safe_category}</div>'
        f'<div style="display: flex; flex-wrap: wrap; gap: 6px;">{badges_markup}</div>'
        "</div>"
    )


def create_resume_skill_demand_chart(
    skills: List[Dict[str, Any]],
    max_items: int = 15,
) -> go.Figure:
    """
    Generate a horizontal Plotly bar chart of active job demand for extracted skills.

    Shows up to ``max_items`` skills with ``market_job_count > 0``, ordered by
    market demand descending and styled with TechPulse's active theme tokens.
    """
    active_skills = [
        item
        for item in (skills or [])
        if _safe_int(item.get("market_job_count"), 0) > 0
    ]
    if not active_skills:
        return create_empty_chart(
            "No job market demand matches found for detected skills.",
            height=260,
        )

    t = get_theme_tokens()
    sorted_items = sorted(
        active_skills,
        key=lambda item: (
            -_safe_int(item.get("market_job_count"), 0),
            _safe_text(item.get("skill"), ""),
        ),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skill_labels = [_safe_text(item.get("skill"), "Unknown") for item in reversed_items]
    categories = [_safe_text(item.get("category"), "Uncategorized") for item in reversed_items]
    counts = [_safe_int(item.get("market_job_count"), 0) for item in reversed_items]
    y_keys = _make_unique_y_keys(skill_labels)
    custom_pairs = list(zip(skill_labels, categories))

    total_bars = len(counts)
    bar_colors = [
        t["ACCENT_PRIMARY"] if idx >= total_bars - 3 else t["CHART_BAR_PRIMARY"]
        for idx in range(total_bars)
    ]
    chart_height = max(260, 32 * len(sorted_items) + 60)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=y_keys,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(color=bar_colors, opacity=0.92),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Category: %{customdata[1]}<br>"
                "Jobs: %{x:,}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=chart_height,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Jobs Requiring Skill", counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, skill_labels, y_keys=y_keys, tokens=t)
    return fig


def _render_input_section(client: TechPulseClient) -> None:
    """Render the tabbed file-upload / plain-text resume input panel."""
    with st.container(border=True, key="tp_panel_resume"):
        tab_upload, tab_text = st.tabs(["Upload File", "Paste Text"])

        with tab_upload:
            uploaded_file = st.file_uploader(
                "Upload Resume (PDF, DOCX, TXT, MD — max 5 MB)",
                type=ALLOWED_UPLOAD_TYPES,
                label_visibility="collapsed",
                key="resume_file_uploader",
            )
            st.caption(
                "Used only to extract skills · not stored after processing · "
                "PDF, DOCX, TXT, MD up to 5 MB."
            )

            file_bytes = b""
            is_oversized = False
            if uploaded_file is not None:
                file_bytes = uploaded_file.getvalue()
                if len(file_bytes) > MAX_RESUME_BYTES:
                    is_oversized = True
                    size_mb = len(file_bytes) / (1024 * 1024)
                    render_info_card(
                        "File Exceeds 5 MB Limit",
                        f"'{uploaded_file.name}' is {size_mb:.2f} MB. "
                        "Please upload a PDF, DOCX, TXT, or MD file under 5 MB.",
                        tone="warning",
                    )

            if st.button(
                "Extract Skills",
                key="resume_extract_file_btn",
                type="primary",
                disabled=(uploaded_file is None or is_oversized),
            ):
                if uploaded_file is not None and not is_oversized:
                    with st.spinner("Finding skills..."):
                        try:
                            payload = client.extract_resume_skills(
                                filename=uploaded_file.name,
                                content=file_bytes,
                                content_type=uploaded_file.type or "application/octet-stream",
                            )
                            st.session_state[SESSION_RESULT_KEY] = payload
                            st.session_state[SESSION_ERROR_KEY] = None
                        except TechPulseAPIError as exc:
                            st.session_state[SESSION_RESULT_KEY] = None
                            st.session_state[SESSION_ERROR_KEY] = exc.message

        with tab_text:
            pasted_text = st.text_area(
                "Resume text",
                height=200,
                placeholder="Paste your resume summary, experience, and technical skills here...",
                label_visibility="collapsed",
                key="resume_paste_text_area",
            )
            if st.button(
                "Extract Skills from Text",
                key="resume_extract_text_btn",
                type="primary",
            ):
                if not pasted_text or not pasted_text.strip():
                    st.session_state[SESSION_RESULT_KEY] = None
                    st.session_state[SESSION_ERROR_KEY] = (
                        "Please paste resume text before running skill extraction."
                    )
                else:
                    with st.spinner("Finding skills..."):
                        try:
                            payload = client.extract_resume_text_skills(pasted_text)
                            st.session_state[SESSION_RESULT_KEY] = payload
                            st.session_state[SESSION_ERROR_KEY] = None
                        except TechPulseAPIError as exc:
                            st.session_state[SESSION_RESULT_KEY] = None
                            st.session_state[SESSION_ERROR_KEY] = exc.message

        if st.session_state.get(SESSION_RESULT_KEY) is not None:
            st.button(
                "Clear Results",
                key="resume_clear_results_btn",
                type="secondary",
                on_click=_clear_resume_results,
            )


def _render_results_section(result: Dict[str, Any]) -> None:
    """Render extraction advisories, KPI summary, categorized skills, demand chart, and exports."""
    for warning in result.get("warnings") or []:
        render_info_card("Advisory", str(warning), tone="warning")

    skills: List[Dict[str, Any]] = list(result.get("skills") or [])
    skills_by_category: Dict[str, List[str]] = dict(result.get("skills_by_category") or {})

    total_skills_detected = _safe_int(result.get("total_skills_detected"), len(skills))
    total_taxonomy_skills = _safe_int(result.get("total_taxonomy_skills"), 0)
    categories_detected = _safe_int(result.get("categories_detected"), len(skills_by_category))
    total_categories = _safe_int(result.get("total_categories"), 0)
    top_skill_name = "—"
    top_skill_delta = "No matches"
    active_sorted = sorted(
        (s for s in skills if _safe_int(s.get("market_job_count"), 0) > 0),
        key=lambda item: (
            -_safe_int(item.get("market_job_count"), 0),
            _safe_text(item.get("skill"), ""),
        ),
    )
    if active_sorted:
        top_item = active_sorted[0]
        top_count = _safe_int(top_item.get("market_job_count"), 0)
        top_skill_name = _safe_text(top_item.get("skill"), "—")
        top_skill_delta = f"{top_count:,} jobs"

    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
    col_k1, col_k2, col_k3 = st.columns(3, gap="medium")
    with col_k1:
        render_kpi_card(
            label="Skills Detected",
            value=f"{total_skills_detected:,}",
            delta=f"of {total_taxonomy_skills:,} tracked",
        )
    with col_k2:
        render_kpi_card(
            label="Skill Categories",
            value=f"{categories_detected:,}",
            delta=f"of {total_categories:,} categories",
        )
    with col_k3:
        render_kpi_card(
            label="Top Market Demand",
            value=top_skill_name,
            delta=top_skill_delta,
        )

    # Categorized Skills Panel
    render_section_header(
        "Extracted Skills by Category",
        subtitle=(
            f"{total_skills_detected:,} skills in {categories_detected:,} categories. "
            "The number after each skill is how many collected jobs ask for it."
        ),
        with_rule=True,
    )
    if skills_by_category:
        demand_by_skill = {
            _safe_text(item.get("skill"), ""): _safe_int(item.get("market_job_count"), 0)
            for item in skills
        }
        category_blocks = [
            build_category_badges_html(category, cat_skills, demand_by_skill)
            for category, cat_skills in skills_by_category.items()
            if cat_skills
        ]
        if category_blocks:
            st.markdown(
                f'<div class="tp-skill-groups">{"".join(category_blocks)}</div>',
                unsafe_allow_html=True,
            )
    else:
        render_info_card(
            "No Skills Found",
            "This text does not mention any of the technical skills TechPulse tracks. Try adding a skills section.",
            tone="info",
        )

    # Market Demand Chart
    if active_sorted:
        fig = create_resume_skill_demand_chart(skills)
        render_chart_card(
            fig,
            title="Market Demand for Extracted Skills",
            subtitle="TechPulse job postings matching your top detected skills (up to 15).",
        )
    else:
        render_section_header(
            "Market Demand for Extracted Skills",
            subtitle="TechPulse job postings matching your detected skills.",
            with_rule=True,
        )
        render_info_card(
            "No Market Matches",
            "None of the detected skills appear in job postings in the TechPulse database.",
            tone="info",
        )

    # Export & Preview Row
    render_section_header(
        "Export & Extracted Text",
        subtitle="Download structured skill results or inspect the normalized text preview.",
        with_rule=True,
    )
    csv_payload = format_skills_as_csv(skills)
    json_payload = format_skills_as_json(result)

    col_dl_csv, col_dl_json, _ = st.columns([1.1, 1.1, 3.8], gap="small")
    with col_dl_csv:
        st.download_button(
            label="Download CSV",
            data=csv_payload,
            file_name="resume_skills.csv",
            mime="text/csv",
            key="resume_download_csv_btn",
            use_container_width=True,
        )
    with col_dl_json:
        st.download_button(
            label="Download JSON",
            data=json_payload,
            file_name="resume_skills.json",
            mime="application/json",
            key="resume_download_json_btn",
            use_container_width=True,
        )

    with st.expander("Preview Extracted Text", expanded=False):
        preview_text = _safe_text(result.get("text_preview"), "")
        st.code(preview_text or "(No extracted text preview available.)", language="text")


def render_resume_analyzer(client: TechPulseClient) -> None:
    """Render the complete Resume Skill Extractor view."""
    if SESSION_RESULT_KEY not in st.session_state:
        st.session_state[SESSION_RESULT_KEY] = None
    if SESSION_ERROR_KEY not in st.session_state:
        st.session_state[SESSION_ERROR_KEY] = None

    render_page_header(
        eyebrow="Skill Analysis",
        title="Resume Skill Extractor",
        subtitle=(
            "Upload a resume or paste its text to see which technical skills it mentions "
            "and how many collected jobs ask for them."
        ),
    )

    _render_input_section(client)

    error_msg = st.session_state.get(SESSION_ERROR_KEY)
    result = st.session_state.get(SESSION_RESULT_KEY)

    if error_msg:
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        render_info_card("Unable to Extract Skills", str(error_msg), tone="danger")
    elif isinstance(result, dict):
        _render_results_section(result)
    else:
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        render_info_card(
            "Ready to Analyze",
            "Upload a PDF, DOCX, TXT, or Markdown resume above — or paste plain text — "
            "to map your skills against TechPulse job market demand.",
            tone="info",
        )
