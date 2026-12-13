"""
Reusable Editorial UI Components for TechPulse Dashboard.

Provides minimal Swiss / Vercel Monochrome building blocks:
- render_page_header: Editorial page header with optional eyebrow, title, subtitle, and action
- render_kpi_card: Clean tabular-numeral metric card with hairline border
- render_section_header: Consistent section title and muted subtitle
- render_chart_card: Borderless editorial chart section with top hairline rule
- render_info_card: Restrained monochrome/status informational card
- render_status_badge: Inline HTML pill badge helper
- render_filter_panel: Hairline bordered filter toolbar container
- render_data_table: Standardized Streamlit dataframe wrapper
"""

from __future__ import annotations

import html
from contextlib import contextmanager
from typing import Any, Callable, Dict, Iterator, List, Optional

import streamlit as st

from frontend.styles.theme import (
    RADIUS_MD,
    get_theme_tokens,
)


def _get_tone_styles() -> Dict[str, Dict[str, str]]:
    """Build tone palette mapping for the active light or dark theme."""
    t = get_theme_tokens()
    return {
        "default": {
            "bg": t["BG_CARD"],
            "border": t["BORDER_DEFAULT"],
            "accent": t["BORDER_STRONG"],
            "title": t["TEXT_PRIMARY"],
            "body": t["TEXT_BODY"],
        },
        "info": {
            "bg": t["BG_SUBTLE"],
            "border": t["BORDER_DEFAULT"],
            "accent": t["INK_BLACK"],
            "title": t["TEXT_PRIMARY"],
            "body": t["TEXT_BODY"],
        },
        "success": {
            "bg": t["SUCCESS_SOFT"],
            "border": t["SUCCESS_BORDER"],
            "accent": t["SUCCESS"],
            "title": t["SUCCESS_TEXT"],
            "body": t["TEXT_BODY"],
        },
        "warning": {
            "bg": t["WARNING_SOFT"],
            "border": t["WARNING_BORDER"],
            "accent": t["WARNING"],
            "title": t["WARNING_TEXT"],
            "body": t["TEXT_BODY"],
        },
        "danger": {
            "bg": t["DANGER_SOFT"],
            "border": t["DANGER_BORDER"],
            "accent": t["DANGER"],
            "title": t["DANGER_TEXT"],
            "body": t["TEXT_BODY"],
        },
    }


def _get_badge_styles() -> Dict[str, Dict[str, str]]:
    """Build pill badge palette mapping for the active light or dark theme."""
    t = get_theme_tokens()
    return {
        "blue": {
            "bg": t["ACCENT_PRIMARY_SOFT"],
            "border": t["ACCENT_PRIMARY_BORDER"],
            "fg": t["ACCENT_PRIMARY_DARK"],
        },
        "slate": {"bg": t["BG_SUBTLE"], "border": t["BORDER_DEFAULT"], "fg": t["TEXT_BODY"]},
        "neutral": {"bg": t["BG_APP"], "border": t["BORDER_DEFAULT"], "fg": t["TEXT_BODY"]},
        "ink": {"bg": t["INK_BLACK"], "border": t["INK_BLACK"], "fg": t["INK_ON_PRIMARY"]},
        "green": {"bg": t["SUCCESS_SOFT"], "border": t["SUCCESS_BORDER"], "fg": t["SUCCESS_TEXT"]},
        "amber": {"bg": t["WARNING_SOFT"], "border": t["WARNING_BORDER"], "fg": t["WARNING_TEXT"]},
        "red": {"bg": t["DANGER_SOFT"], "border": t["DANGER_BORDER"], "fg": t["DANGER_TEXT"]},
    }


def _compact_html(markup: str) -> str:
    """Strip line indentation and blank lines so CommonMark never emits code blocks."""
    return "\n".join(line.strip() for line in markup.splitlines() if line.strip())


def render_status_badge(label: str, tone: str = "neutral") -> str:
    """
    Build an HTML pill badge string using centralized tone tokens.

    Args:
        label: Text displayed inside the badge.
        tone: Visual tone ('blue', 'slate', 'neutral', 'ink', 'green', 'amber', 'red').

    Returns:
        str: Safe, escaped HTML span element.
    """
    badge_styles = _get_badge_styles()
    palette = badge_styles.get(tone, badge_styles["neutral"])
    safe_label = html.escape(str(label))
    return (
        f'<span style="background-color: {palette["bg"]}; border: 1px solid {palette["border"]}; '
        f'color: {palette["fg"]}; font-size: 0.71rem; font-weight: 500; '
        f'padding: 2px 9px; border-radius: 999px; white-space: nowrap;">{safe_label}</span>'
    )


def render_page_header(
    title: str,
    subtitle: Optional[str] = None,
    action_label: Optional[str] = None,
    action_key: Optional[str] = None,
    action_help: Optional[str] = None,
    on_action: Optional[Callable[[], None]] = None,
    eyebrow: Optional[str] = None,
) -> bool:
    """
    Render a standardized Swiss editorial page header with optional action button.

    Returns:
        bool: True if the optional action button was clicked, False otherwise.
    """
    safe_title = html.escape(str(title))
    eyebrow_html = (
        f'<div class="tp-page-eyebrow">{html.escape(str(eyebrow))}</div>'
        if eyebrow
        else ""
    )
    subtitle_html = (
        f'<div class="tp-page-subtitle">{html.escape(str(subtitle))}</div>'
        if subtitle
        else ""
    )

    clicked = False
    if action_label:
        col_title, col_action = st.columns([5.2, 1.1])
        with col_title:
            st.markdown(
                _compact_html(
                    f"""
                    <div class="tp-page-header">
                        {eyebrow_html}
                        <div class="tp-page-title">{safe_title}</div>
                        {subtitle_html}
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
        with col_action:
            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            clicked = st.button(
                action_label,
                key=action_key,
                help=action_help,
                on_click=on_action,
                width="stretch",
            )
    else:
        st.markdown(
            _compact_html(
                f"""
                <div class="tp-page-header">
                    {eyebrow_html}
                    <div class="tp-page-title">{safe_title}</div>
                    {subtitle_html}
                </div>
                """
            ),
            unsafe_allow_html=True,
        )

    st.markdown('<div class="tp-page-divider"></div>', unsafe_allow_html=True)
    return clicked


def render_kpi_card(
    label: str,
    value: str,
    delta: Optional[str] = None,
    help_text: Optional[str] = None,
    icon: Optional[str] = None,
    accent_color: Optional[str] = None,
) -> None:
    """
    Render a minimal editorial KPI metric block using Swiss Monochrome tokens.

    Args:
        label: Metric title (e.g. 'Total Jobs').
        value: Formatted primary metric value (e.g. '300').
        delta: Optional secondary subtext (e.g. '4.0% of total').
        help_text: Optional tooltip attribute on the card container.
        icon: Retained for caller compatibility (intentionally omitted in minimal layout).
        accent_color: Retained for caller compatibility.
    """
    _ = (icon, accent_color)
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    title_attr = f' title="{html.escape(str(help_text))}"' if help_text else ""
    delta_html = (
        f'<div class="tp-kpi-delta">{html.escape(str(delta))}</div>'
        if delta
        else ""
    )

    st.markdown(
        _compact_html(
            f"""
            <div class="tp-kpi-card"{title_attr}>
                <div class="tp-kpi-header">
                    <div class="tp-kpi-label">{safe_label}</div>
                </div>
                <div class="tp-kpi-value">{safe_value}</div>
                {delta_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_section_header(
    title: str,
    subtitle: Optional[str] = None,
    margin_bottom: str = "10px",
    with_rule: bool = False,
) -> None:
    """
    Render a consistent section heading and optional muted subtitle.
    """
    safe_title = html.escape(str(title))
    subtitle_html = (
        f'<div class="tp-section-subtitle" style="margin-bottom: {margin_bottom};">'
        f"{html.escape(str(subtitle))}</div>"
        if subtitle
        else f'<div style="height: {margin_bottom};"></div>'
    )
    wrapper_cls = "tp-section-rule" if with_rule else ""

    st.markdown(
        _compact_html(
            f"""
            <div class="{wrapper_cls}">
                <div class="tp-section-title">{safe_title}</div>
                {subtitle_html}
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


def render_chart_card(
    fig: Any,
    title: str,
    subtitle: Optional[str] = None,
    config: Optional[Dict[str, Any]] = None,
) -> None:
    """
    Render a Plotly figure as a borderless editorial section with top hairline rule.
    """
    render_section_header(title, subtitle=subtitle, margin_bottom="6px", with_rule=True)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config=config or {"displayModeBar": False, "scrollZoom": False, "doubleClick": False},
    )


def render_info_card(
    title: str,
    body: str,
    tone: str = "default",
) -> None:
    """
    Render a clean, quiet informational or status notice with hairline styling.
    """
    tone_styles = _get_tone_styles()
    palette = tone_styles.get(tone, tone_styles["default"])
    safe_title = html.escape(str(title))
    safe_body = html.escape(str(body))
    left_border = (
        f"border-left: 2px solid {palette['accent']};"
        if tone != "default"
        else ""
    )

    st.markdown(
        _compact_html(
            f"""
            <div style="background-color: {palette['bg']}; border: 1px solid {palette['border']}; {left_border} border-radius: {RADIUS_MD}; padding: 14px 16px;">
                <div style="color: {palette['title']}; font-weight: 600; font-size: 0.86rem; margin-bottom: 4px;">
                    {safe_title}
                </div>
                <div style="color: {palette['body']}; font-size: 0.82rem; line-height: 1.5;">
                    {safe_body}
                </div>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )


@contextmanager
def render_filter_panel(
    title: str = "Filters",
    subtitle: Optional[str] = None,
) -> Iterator[None]:
    """
    Context manager rendering a clean hairline filter bar with consistent header.
    """
    with st.container(border=True):
        render_section_header(title, subtitle=subtitle, margin_bottom="8px")
        yield


def render_data_table(
    rows: List[Dict[str, Any]],
    *,
    column_config: Optional[Dict[str, Any]] = None,
    height: Optional[int] = None,
) -> None:
    """
    Render a standardized Streamlit dataframe with consistent styling and width.
    """
    kwargs: Dict[str, Any] = {
        "width": "stretch",
        "hide_index": True,
    }
    if column_config is not None:
        kwargs["column_config"] = column_config
    if height is not None:
        kwargs["height"] = height
    st.dataframe(rows, **kwargs)
