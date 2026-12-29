"""
Top Navigation Header Component for TechPulse Dashboard.

Renders a sleek Vercel/Linear-inspired top navigation bar:
- Monochrome TechPulse brand mark and workspace subtitle
- Horizontal underline navigation tabs (Market Overview, Skills, Locations, Job Explorer)
- Compact Light / Dark celestial slider toggle
- Compact live API health status pill

Uses centralized TechPulse dual-theme tokens.
"""

from __future__ import annotations

from typing import Optional, Tuple

import streamlit as st

from frontend.api.client import TechPulseClient
from frontend.styles.theme import (
    THEME_SESSION_KEY,
    VALID_THEMES,
)

_THEME_TOGGLE_WIDGET_KEY = "_theme_toggle_switch"


def _on_theme_toggle_change() -> None:
    """Sync the persisted theme_mode state with the theme slider widget."""
    is_dark = bool(st.session_state.get(_THEME_TOGGLE_WIDGET_KEY, False))
    st.session_state[THEME_SESSION_KEY] = "dark" if is_dark else "light"


def _on_nav_select(page_name: str) -> None:
    """Sync active_page before rerun so navigation triggers a single Streamlit rerun."""
    if st.session_state.get("active_page") != page_name:
        st.session_state["active_page"] = page_name

ANALYTICS_NAV_ITEMS: Tuple[Tuple[str, str], ...] = (
    ("Market Overview", ":material/monitoring:"),
    ("Skills Intelligence", ":material/code:"),
    ("Location Intelligence", ":material/public:"),
)

DISCOVERY_NAV_ITEMS: Tuple[Tuple[str, str], ...] = (
    ("Job Explorer", ":material/work_outline:"),
    ("Resume Skills", ":material/description:"),
)

NAVIGATION_ITEMS: Tuple[Tuple[str, str], ...] = ANALYTICS_NAV_ITEMS + DISCOVERY_NAV_ITEMS
NAVIGATION_PAGES: Tuple[str, ...] = tuple(label for label, _ in NAVIGATION_ITEMS)


def _build_logo_svg(bg_color: str, stroke_color: str) -> str:
    """Build monochrome TechPulse SVG mark adapted to active theme."""
    return (
        f'<svg width="26" height="26" viewBox="0 0 32 32" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg" style="flex-shrink: 0;">'
        f'<rect width="32" height="32" rx="7" fill="{bg_color}"/>'
        f'<path d="M7 17.5H11.5L14.5 10.5L17.5 21L20.5 14.5H25" '
        f'stroke="{stroke_color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f"</svg>"
    )


def render_top_nav(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """
    Render the minimal Swiss Monochrome top navigation bar, theme toggle, and API status pill.

    Args:
        client: Active TechPulseClient instance.
        is_healthy: Optional pre-computed backend health status to avoid
            duplicate /health requests during a single rerun.

    Returns:
        str: Name of the selected navigation page.
    """
    if "active_page" not in st.session_state or st.session_state["active_page"] not in NAVIGATION_PAGES:
        st.session_state["active_page"] = NAVIGATION_PAGES[0]

    if THEME_SESSION_KEY not in st.session_state or st.session_state[THEME_SESSION_KEY] not in VALID_THEMES:
        st.session_state[THEME_SESSION_KEY] = "light"

    if _THEME_TOGGLE_WIDGET_KEY not in st.session_state:
        st.session_state[_THEME_TOGGLE_WIDGET_KEY] = st.session_state[THEME_SESSION_KEY] == "dark"

    active_page = st.session_state["active_page"]
    logo_svg = _build_logo_svg(
        "var(--tp-ink-black, #111111)",
        "var(--tp-ink-on-primary, #FFFFFF)",
    )

    col_brand, col_nav_0, col_nav_1, col_nav_2, col_nav_3, col_nav_4, col_theme, col_status = st.columns(
        [1.95, 1.25, 1.32, 1.46, 1.0, 1.1, 0.68, 1.32],
        gap="small",
    )

    with col_brand:
        st.markdown(
            f"""
            <div class="tp-brand">
                {logo_svg}
                <span class="tp-brand-name">TechPulse</span>
                <span class="tp-brand-sep">/</span>
                <span class="tp-brand-sub">Market Intelligence</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    nav_cols = (col_nav_0, col_nav_1, col_nav_2, col_nav_3, col_nav_4)
    for col, (page_name, _icon_name) in zip(nav_cols, NAVIGATION_ITEMS):
        is_active = page_name == active_page
        nav_key = f"nav_btn_{page_name.lower().replace(' ', '_')}"
        with col:
            st.button(
                page_name,
                key=nav_key,
                type="primary" if is_active else "secondary",
                width="stretch",
                on_click=_on_nav_select,
                args=(page_name,),
            )

    with col_theme:
        st.toggle(
            "Dark theme",
            key=_THEME_TOGGLE_WIDGET_KEY,
            on_change=_on_theme_toggle_change,
            label_visibility="collapsed",
        )

    if is_healthy is None:
        is_healthy = client.check_health()

    if is_healthy:
        dot_color = "var(--tp-success, #16A34A)"
        text_color = "var(--tp-text-secondary, #52525B)"
        status_label = "API Connected"
    else:
        dot_color = "var(--tp-danger, #DC2626)"
        text_color = "var(--tp-danger-text, #B91C1C)"
        status_label = "API Offline"

    with col_status:
        st.markdown(
            f"""
            <div style="display: flex; justify-content: flex-end; align-items: center;">
                <span class="tp-status-pill">
                    <span style="width: 6px; height: 6px; border-radius: 999px; background-color: {dot_color}; display: inline-block; flex-shrink: 0;"></span>
                    <span style="color: {text_color};">{status_label}</span>
                    <span style="color: var(--tp-text-muted, #63636B);">· v1.0</span>
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state["active_page"]


def render_sidebar(
    client: TechPulseClient,
    is_healthy: Optional[bool] = None,
) -> str:
    """Backwards-compatible alias rendering the top navigation bar."""
    return render_top_nav(client, is_healthy=is_healthy)
