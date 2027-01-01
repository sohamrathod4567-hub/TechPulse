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
import re
from contextlib import contextmanager
from typing import Any, Callable, Dict, Iterator, List, Optional

import streamlit as st

from frontend.styles.theme import RADIUS_MD


def _get_tone_styles() -> Dict[str, Dict[str, str]]:
    """Build tone palette mapping backed by --tp-* CSS custom properties."""
    return {
        "default": {
            "bg": "var(--tp-bg-card, #FFFFFF)",
            "border": "var(--tp-border-default, #E4E4E7)",
            "accent": "var(--tp-border-strong, #D4D4D8)",
            "title": "var(--tp-text-primary, #111111)",
            "body": "var(--tp-text-body, #27272A)",
        },
        "info": {
            "bg": "var(--tp-bg-subtle, #F4F4F5)",
            "border": "var(--tp-border-default, #E4E4E7)",
            "accent": "var(--tp-ink-black, #111111)",
            "title": "var(--tp-text-primary, #111111)",
            "body": "var(--tp-text-body, #27272A)",
        },
        "success": {
            "bg": "var(--tp-success-soft, #F0FDF4)",
            "border": "var(--tp-success-border, #BBF7D0)",
            "accent": "var(--tp-success, #16A34A)",
            "title": "var(--tp-success-text, #15803D)",
            "body": "var(--tp-text-body, #27272A)",
        },
        "warning": {
            "bg": "var(--tp-warning-soft, #FFFBEB)",
            "border": "var(--tp-warning-border, #FDE68A)",
            "accent": "var(--tp-warning, #D97706)",
            "title": "var(--tp-warning-text, #B45309)",
            "body": "var(--tp-text-body, #27272A)",
        },
        "danger": {
            "bg": "var(--tp-danger-soft, #FEF2F2)",
            "border": "var(--tp-danger-border, #FECACA)",
            "accent": "var(--tp-danger, #DC2626)",
            "title": "var(--tp-danger-text, #B91C1C)",
            "body": "var(--tp-text-body, #27272A)",
        },
    }


def _get_badge_styles() -> Dict[str, Dict[str, str]]:
    """Build pill badge palette mapping backed by --tp-* CSS custom properties."""
    return {
        "blue": {
            "bg": "var(--tp-accent-primary-soft, #EFF6FF)",
            "border": "var(--tp-accent-primary-border, #BFDBFE)",
            "fg": "var(--tp-accent-primary-dark, #1D4ED8)",
        },
        "slate": {
            "bg": "var(--tp-bg-subtle, #F4F4F5)",
            "border": "var(--tp-border-default, #E4E4E7)",
            "fg": "var(--tp-text-body, #27272A)",
        },
        "neutral": {
            "bg": "var(--tp-bg-app, #FAFAFA)",
            "border": "var(--tp-border-default, #E4E4E7)",
            "fg": "var(--tp-text-body, #27272A)",
        },
        "ink": {
            "bg": "var(--tp-ink-black, #111111)",
            "border": "var(--tp-ink-black, #111111)",
            "fg": "var(--tp-ink-on-primary, #FFFFFF)",
        },
        "green": {
            "bg": "var(--tp-success-soft, #F0FDF4)",
            "border": "var(--tp-success-border, #BBF7D0)",
            "fg": "var(--tp-success-text, #15803D)",
        },
        "amber": {
            "bg": "var(--tp-warning-soft, #FFFBEB)",
            "border": "var(--tp-warning-border, #FDE68A)",
            "fg": "var(--tp-warning-text, #B45309)",
        },
        "red": {
            "bg": "var(--tp-danger-soft, #FEF2F2)",
            "border": "var(--tp-danger-border, #FECACA)",
            "fg": "var(--tp-danger-text, #B91C1C)",
        },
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
        f'padding: 2px 9px; border-radius: 999px; white-space: nowrap; '
        f'transition: background-color 0.38s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.32s ease, color 0.3s ease;">'
        f"{safe_label}</span>"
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
                        <div class="tp-page-title" role="heading" aria-level="1">{safe_title}</div>
                        {subtitle_html}
                    </div>
                    """
                ),
                unsafe_allow_html=True,
            )
        with col_action:
            st.markdown("<div class='tp-col-spacer' style='height: 12px;'></div>", unsafe_allow_html=True)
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
                    <div class="tp-page-title" role="heading" aria-level="1">{safe_title}</div>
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
        f'<div class="tp-kpi-delta" data-tp-target="{html.escape(str(delta))}">{html.escape(str(delta))}</div>'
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
                <div class="tp-kpi-value" data-tp-target="{safe_value}">{safe_value}</div>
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
                <div class="tp-section-title" role="heading" aria-level="2">{safe_title}</div>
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
    on_click: Optional[Callable[[], None]] = None,
    key: Optional[str] = None,
) -> None:
    """
    Render a Plotly figure as a borderless editorial section with top hairline rule.

    With on_click, bars can be clicked; the callback gets the bar with
    get_clicked_bar(key). The figure also needs clickmode="event+select".
    """
    clickable: Dict[str, Any] = (
        {"on_select": on_click, "selection_mode": "points", "key": key} if on_click else {}
    )
    render_section_header(title, subtitle=subtitle, margin_bottom="6px", with_rule=True)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config=config or {"displayModeBar": False, "scrollZoom": False, "doubleClick": False},
        **clickable,
    )


def get_clicked_bar(key: str) -> Optional[str]:
    """Return the full name behind the clicked bar of a chart, or None if nothing is selected."""
    event = st.session_state.get(key) or {}
    points = (event.get("selection") or {}).get("points") or []
    details = points[0].get("customdata") if points else None
    # Some charts attach only the name; others attach a list that starts with it.
    if isinstance(details, (list, tuple)):
        details = details[0] if details else None
    return str(details) if details else None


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
            <div class="tp-info-card" style="background-color: {palette['bg']}; border: 1px solid {palette['border']}; {left_border} border-radius: {RADIUS_MD}; padding: 14px 16px;">
                <div style="color: {palette['title']}; font-weight: 600; font-size: 0.86rem; margin-bottom: 4px; transition: color 0.32s ease;">
                    {safe_title}
                </div>
                <div style="color: {palette['body']}; font-size: 0.82rem; line-height: 1.5; transition: color 0.32s ease;">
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
    slug = re.sub(r"\W+", "_", title.lower()).strip("_")
    with st.container(border=True, key=f"tp_panel_{slug}"):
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
