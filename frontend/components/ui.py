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
from typing import Any, Dict, Optional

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


def render_kpi_card(
    label: str,
    value: str,
    delta: Optional[str] = None,
    help_text: Optional[str] = None,
) -> None:
    """
    Render a styled KPI metric card using centralized TechPulse tokens.

    Args:
        label: Metric title (e.g. 'Total Jobs').
        value: Formatted primary metric value (e.g. '300').
        delta: Optional secondary badge/subtext (e.g. '4.0% of total').
        help_text: Optional tooltip attribute on the card container.
    """
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    title_attr = f' title="{html.escape(str(help_text))}"' if help_text else ""
    delta_html = (
        f'<div class="tp-kpi-delta">{html.escape(str(delta))}</div>'
        if delta
        else ""
    )

    st.markdown(
        f"""
        <div class="tp-kpi-card"{title_attr}>
            <div class="tp-kpi-label">{safe_label}</div>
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
