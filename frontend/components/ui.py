"""
Reusable UI Components for TechPulse Dashboard.

Provides consistent, token-driven building blocks:
- render_kpi_card: Linear/Stripe-inspired KPI metric card
- render_section_header: Consistent section title and subtitle
- render_chart_card: Standard bordered container with header and Plotly chart
- render_info_card: Tokenized status/informational card with tone variants
"""

from __future__ import annotations

import html
from typing import Any, Callable, Dict, Optional

import streamlit as st

from frontend.styles.theme import (
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_BORDER,
    ACCENT_PRIMARY_DARK,
    ACCENT_PRIMARY_SOFT,
    BG_CARD,
    BORDER_DEFAULT,
    CARD_SHADOW,
    DANGER,
    DANGER_BORDER,
    DANGER_SOFT,
    DANGER_TEXT,
    RADIUS_LG,
    SUCCESS,
    SUCCESS_BORDER,
    SUCCESS_SOFT,
    SUCCESS_TEXT,
    TEXT_BODY,
    TEXT_PRIMARY,
    WARNING,
    WARNING_BORDER,
    WARNING_SOFT,
    WARNING_TEXT,
)

_TONE_STYLES: Dict[str, Dict[str, str]] = {
    "default": {
        "bg": BG_CARD,
        "border": BORDER_DEFAULT,
        "accent": BORDER_DEFAULT,
        "title": TEXT_PRIMARY,
        "body": TEXT_BODY,
    },
    "info": {
        "bg": ACCENT_PRIMARY_SOFT,
        "border": ACCENT_PRIMARY_BORDER,
        "accent": ACCENT_PRIMARY,
        "title": ACCENT_PRIMARY_DARK,
        "body": TEXT_BODY,
    },
    "success": {
        "bg": SUCCESS_SOFT,
        "border": SUCCESS_BORDER,
        "accent": SUCCESS,
        "title": SUCCESS_TEXT,
        "body": TEXT_BODY,
    },
    "warning": {
        "bg": WARNING_SOFT,
        "border": WARNING_BORDER,
        "accent": WARNING,
        "title": WARNING_TEXT,
        "body": TEXT_BODY,
    },
    "danger": {
        "bg": DANGER_SOFT,
        "border": DANGER_BORDER,
        "accent": DANGER,
        "title": DANGER_TEXT,
        "body": TEXT_BODY,
    },
}


def render_page_header(
    title: str,
    subtitle: Optional[str] = None,
    action_label: Optional[str] = None,
    action_key: Optional[str] = None,
    action_help: Optional[str] = None,
    on_action: Optional[Callable[[], None]] = None,
) -> bool:
    """
    Render a standardized SaaS page header with title, subtitle, and optional right action.

    Args:
        title: Primary page title.
        subtitle: Optional short descriptive subtitle.
        action_label: Optional label for right-aligned action button.
        action_key: Optional Streamlit widget key for the action button.
        action_help: Optional tooltip for the action button.
        on_action: Optional callback invoked when the action button is clicked.

    Returns:
        bool: True if the optional action button was clicked, False otherwise.
    """
    safe_title = html.escape(str(title))
    subtitle_html = (
        f'<div class="tp-page-subtitle">{html.escape(str(subtitle))}</div>'
        if subtitle
        else ""
    )

    clicked = False
    if action_label:
        col_title, col_action = st.columns([5, 1.1])
        with col_title:
            st.markdown(
                f"""
                <div class="tp-page-header">
                    <div class="tp-page-title">{safe_title}</div>
                    {subtitle_html}
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_action:
            st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
            clicked = st.button(
                action_label,
                key=action_key,
                help=action_help,
                on_click=on_action,
                use_container_width=True,
            )
    else:
        st.markdown(
            f"""
            <div class="tp-page-header">
                <div class="tp-page-title">{safe_title}</div>
                {subtitle_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    return clicked


_KPI_ICONS: Dict[str, str] = {
    "jobs": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/></svg>',
    "remote": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "companies": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V7l8-4v18"/><path d="M19 21V11l-6-4"/><path d="M9 9v.01"/><path d="M9 12v.01"/><path d="M9 15v.01"/></svg>',
    "locations": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "trend": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/></svg>',
}


def render_kpi_card(
    label: str,
    value: str,
    delta: Optional[str] = None,
    help_text: Optional[str] = None,
    icon: Optional[str] = None,
) -> None:
    """
    Render a styled KPI metric card using centralized TechPulse tokens.

    Args:
        label: Metric title (e.g. 'Total Jobs').
        value: Formatted primary metric value (e.g. '300').
        delta: Optional secondary badge/subtext (e.g. '4.0% of total').
        help_text: Optional tooltip attribute on the card container.
        icon: Optional icon key ('jobs', 'remote', 'companies', 'locations', 'trend').
    """
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    title_attr = f' title="{html.escape(str(help_text))}"' if help_text else ""
    delta_html = (
        f'<div class="tp-kpi-delta">{html.escape(str(delta))}</div>'
        if delta
        else ""
    )
    svg = _KPI_ICONS.get(icon or "", "")
    icon_html = (
        f'<span style="color: {ACCENT_PRIMARY}; display: inline-flex; align-items: center;">{svg}</span>'
        if svg
        else ""
    )

    st.markdown(
        f"""
        <div class="tp-kpi-card"{title_attr}>
            <div class="tp-kpi-header">
                <div class="tp-kpi-label">{safe_label}</div>
                {icon_html}
            </div>
            <div class="tp-kpi-value">{safe_value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(
    title: str,
    subtitle: Optional[str] = None,
    margin_bottom: str = "12px",
) -> None:
    """
    Render a consistent section heading and optional muted subtitle.

    Args:
        title: Section heading text.
        subtitle: Optional concise explanatory line.
        margin_bottom: Bottom spacing CSS value.
    """
    safe_title = html.escape(str(title))
    subtitle_html = (
        f'<div class="tp-section-subtitle" style="margin-bottom: {margin_bottom};">'
        f"{html.escape(str(subtitle))}</div>"
        if subtitle
        else f'<div style="height: {margin_bottom};"></div>'
    )

    st.markdown(
        f"""
        <div class="tp-section-title">{safe_title}</div>
        {subtitle_html}
        """,
        unsafe_allow_html=True,
    )


def render_chart_card(
    fig: Any,
    title: str,
    subtitle: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Render a Plotly figure inside a standard bordered card with integrated header.

    Args:
        fig: Plotly Figure instance.
        title: Card heading.
        subtitle: Optional muted description.
        config: Optional Plotly display config (defaults to displayModeBar=False).
    """
    with st.container(border=True):
        render_section_header(title, subtitle=subtitle, margin_bottom="8px")
        st.plotly_chart(
            fig,
            use_container_width=True,
            config=config or {"displayModeBar": False},
        )


def render_info_card(
    title: str,
    body: str,
    tone: str = "default",
) -> None:
    """
    Render a clean informational or status card with centralized tone styling.

    Args:
        title: Card heading text.
        body: Card body text (escaped safely).
        tone: Visual tone ('default', 'info', 'success', 'warning', 'danger').
    """
    palette = _TONE_STYLES.get(tone, _TONE_STYLES["default"])
    safe_title = html.escape(str(title))
    safe_body = html.escape(str(body))
    left_border = (
        f"border-left: 4px solid {palette['accent']};"
        if tone != "default"
        else ""
    )

    st.markdown(
        f"""
        <div style="background-color: {palette['bg']}; border: 1px solid {palette['border']}; {left_border} border-radius: {RADIUS_LG}; padding: 18px 20px; box-shadow: {CARD_SHADOW};">
            <div style="color: {palette['title']}; font-weight: 600; font-size: 0.96rem; margin-bottom: 6px;">
                {safe_title}
            </div>
            <div style="color: {palette['body']}; font-size: 0.88rem; line-height: 1.55;">
                {safe_body}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
