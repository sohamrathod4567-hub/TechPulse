"""
Interactive Plotly Chart Generators for TechPulse Frontend.

Provides modular, reusable chart generation for:
- Top job titles (horizontal bar chart)
- Top hiring companies (horizontal bar chart)
- Remote work distribution (donut chart)
- Top demanded skills & skill category analytics
- Geographic hiring concentration & city-to-city skill comparison
- Empty / fallback chart states

Dynamically adapts colors, typography, gridlines, and hover tooltips
to the active Light or Dark Swiss Monochrome theme via get_theme_tokens().
"""

from __future__ import annotations

import html
from typing import Any, Dict, List, Optional

import plotly.graph_objects as go

from frontend.styles.theme import (
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_DARK,
    ACCENT_SECONDARY,
    CHART_BAR_MUTED,
    CHART_BAR_MUTED_LIGHT,
    CHART_BAR_PRIMARY,
    CHART_BG_COLOR,
    CHART_GRID_COLOR,
    FONT_FAMILY,
    FONT_MONO,
    PLOT_BG_COLOR,
    TEXT_MUTED,
    TEXT_PRIMARY,
    get_theme_tokens,
)

# Backwards-compatible aliases backed by centralized design tokens
TEXT_COLOR = TEXT_PRIMARY
MUTED_TEXT_COLOR = TEXT_MUTED
GRID_COLOR = CHART_GRID_COLOR
PRIMARY_BLUE = ACCENT_PRIMARY
SECONDARY_BLUE = ACCENT_PRIMARY_DARK
CYAN_ACCENT = ACCENT_SECONDARY
OBSIDIAN_BAR = CHART_BAR_PRIMARY
SLATE_ACCENT = CHART_BAR_MUTED
MUTED_LIGHT = CHART_BAR_MUTED_LIGHT


def _safe_text(val: Any, default: str) -> str:
    """Safely convert a value to string, returning default only when val is None."""
    return default if val is None else str(val)


def _safe_int(val: Any, default: int = 0) -> int:
    """Safely convert a value to int, returning default on None or invalid input."""
    if val is None:
        return default
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def _escape_hover_text(val: Any) -> str:
    """Escape HTML and Plotly template syntax for safe hovertemplate interpolation."""
    return html.escape(str(val)).replace("%", "&#37;")


def _make_unique_y_keys(display_labels: List[str]) -> List[str]:
    """Return unique Plotly y-axis category keys while preserving first-occurrence labels."""
    counts: Dict[str, int] = {}
    keys: List[str] = []
    for label in display_labels:
        seen_count = counts.get(label, 0)
        if seen_count == 0:
            keys.append(label)
        else:
            keys.append(label + ("\u200b" * seen_count))
        counts[label] = seen_count + 1
    return keys


def _build_count_xaxis(
    title_text: str,
    counts: List[int],
    tokens: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Build an integer-friendly, zoom-locked count x-axis configuration."""
    t = tokens or get_theme_tokens()
    max_val = max(counts) if counts else 0
    axis: Dict[str, Any] = {
        "title": dict(text=title_text, font=dict(size=11, color=t["TEXT_MUTED"], family=FONT_FAMILY)),
        "gridcolor": t["BORDER_DEFAULT"],
        "griddash": "dot",
        "zeroline": False,
        "fixedrange": True,
        "rangemode": "nonnegative",
        "tickformat": ",d",
        "tickfont": dict(color=t["TEXT_MUTED"], size=11, family=FONT_MONO),
    }
    if max_val <= 0:
        axis["range"] = [0, 1]
        axis["dtick"] = 1
    elif 0 < max_val <= 6:
        axis["dtick"] = 1
    return axis


def _estimate_left_margin(labels: List[str], *, min_px: int = 110, max_px: int = 265) -> int:
    """Estimate pixel left margin needed for left-aligned Y-axis category labels."""
    if not labels:
        return min_px
    widths: List[float] = []
    for label in labels:
        px = 0.0
        for ch in str(label):
            if ch in "MW@%":
                px += 9.6
            elif ch.isupper():
                px += 8.0
            elif ch in "iljtIf.,'`():!| /-":
                px += 3.8
            else:
                px += 6.6
        widths.append(px)
    estimated = int(round(max(widths) + 18))
    return max(min_px, min(estimated, max_px))


def _base_yaxis(tokens: Optional[Dict[str, str]] = None, *, show_labels: bool = False) -> Dict[str, Any]:
    """Build clean, zoom-locked horizontal bar y-axis styling."""
    t = tokens or get_theme_tokens()
    return {
        "automargin": False if not show_labels else True,
        "showticklabels": show_labels,
        "fixedrange": True,
        "gridcolor": "rgba(0,0,0,0)",
        "tickfont": dict(color=t["TEXT_PRIMARY"], size=12, family=FONT_FAMILY),
    }


def _apply_left_aligned_y_labels(
    fig: go.Figure,
    labels: List[str],
    *,
    y_keys: Optional[List[str]] = None,
    tokens: Optional[Dict[str, str]] = None,
    right_margin: int = 36,
    top_margin: int = 8,
    bottom_margin: int = 16,
) -> int:
    """
    Left-align horizontal bar Y-axis category headers flush against the chart's left edge.

    Plotly outside y-axis tick labels are right-aligned against the bars; hiding native
    tick labels and rendering left-anchored annotations at paper x=0 shifted by the exact
    left margin aligns every row header cleanly under the section title.
    """
    t = tokens or get_theme_tokens()
    left_margin = _estimate_left_margin(labels)
    fig.update_layout(
        margin=dict(l=left_margin, r=right_margin, t=top_margin, b=bottom_margin),
    )
    resolved_keys = y_keys if y_keys is not None else labels
    seen: set[str] = set()
    for label, y_key in zip(labels, resolved_keys):
        if y_key in seen:
            continue
        seen.add(y_key)
        fig.add_annotation(
            xref="paper",
            x=0,
            xshift=-(left_margin - 1),
            yref="y",
            y=y_key,
            text=html.escape(str(label)),
            xanchor="left",
            yanchor="middle",
            align="left",
            showarrow=False,
            font=dict(color=t["TEXT_PRIMARY"], size=12, family=FONT_FAMILY),
        )
    return left_margin


def _base_hoverlabel(tokens: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Build crisp monochrome hover tooltip styling."""
    t = tokens or get_theme_tokens()
    return {
        "bgcolor": t["BG_CARD"],
        "bordercolor": t["BORDER_STRONG"],
        "font": dict(color=t["TEXT_PRIMARY"], size=12, family=FONT_FAMILY),
    }


def create_empty_chart(message: str, height: int = 340) -> go.Figure:
    """
    Generate an empty theme-aware chart displaying a centered informational message.
    """
    t = get_theme_tokens()
    fig = go.Figure()
    fig.add_annotation(
        text=html.escape(str(message)),
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=13, color=t["TEXT_MUTED"], family=FONT_FAMILY),
    )
    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=height,
        margin=dict(l=16, r=16, t=16, b=16),
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False, fixedrange=True),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False, fixedrange=True),
    )
    return fig


def create_top_titles_chart(
    titles_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top job titles.
    """
    if not titles_data:
        return create_empty_chart("No job title data available yet.")

    t = get_theme_tokens()
    items = titles_data[:max_items]
    reversed_items = list(reversed(items))
    titles = [_safe_text(item.get("title"), "Unknown") for item in reversed_items]
    counts = [_safe_int(item.get("job_count"), 0) for item in reversed_items]

    display_labels = [title if len(title) <= 38 else title[:36] + "..." for title in titles]
    y_keys = _make_unique_y_keys(display_labels)
    max_count = max(counts) if counts else 0
    bar_colors = [
        t["CHART_BAR_PRIMARY"] if (c == max_count and max_count > 0) else t["CHART_BAR_MUTED"]
        for c in counts
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=y_keys,
            customdata=titles,
            orientation="h",
            marker=dict(color=bar_colors, opacity=0.92),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=340,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Number of Job Openings", counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, display_labels, y_keys=y_keys, tokens=t)

    return fig


def create_top_companies_chart(
    companies_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring companies.
    """
    if not companies_data:
        return create_empty_chart("No company hiring data available yet.")

    t = get_theme_tokens()
    items = companies_data[:max_items]
    reversed_items = list(reversed(items))
    companies = [_safe_text(item.get("company_name"), "Unknown") for item in reversed_items]
    counts = [_safe_int(item.get("job_count"), 0) for item in reversed_items]

    total_items = len(items)
    display_labels = [
        f"#{total_items - idx}  {c if len(c) <= 24 else c[:22] + '...'}"
        for idx, c in enumerate(companies)
    ]
    y_keys = _make_unique_y_keys(display_labels)
    bar_colors = [
        t["ACCENT_PRIMARY"]
        if idx == total_items - 1
        else (t["CHART_BAR_PRIMARY"] if idx >= total_items - 3 else t["CHART_BAR_MUTED"])
        for idx in range(total_items)
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=y_keys,
            customdata=companies,
            orientation="h",
            marker=dict(color=bar_colors, opacity=0.92),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=340,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Number of Job Openings", counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, display_labels, y_keys=y_keys, tokens=t)

    return fig


def create_remote_distribution_chart(remote_data: Optional[Dict[str, Any]]) -> go.Figure:
    """
    Generate an interactive Plotly donut chart illustrating remote vs non-remote distribution.
    """
    if not remote_data:
        return create_empty_chart("No remote distribution data available yet.")

    total_jobs = max(0, _safe_int(remote_data.get("total_jobs"), 0))
    remote_jobs = max(0, _safe_int(remote_data.get("remote_jobs"), 0))
    non_remote_jobs = max(0, _safe_int(remote_data.get("non_remote_jobs"), 0))
    unspecified_jobs = max(0, _safe_int(remote_data.get("unspecified_jobs"), 0))

    if total_jobs <= 0 or (remote_jobs + non_remote_jobs + unspecified_jobs) <= 0:
        return create_empty_chart("No job listings available to analyze remote distribution.")

    t = get_theme_tokens()
    non_remote_color = "#27272A" if t["COLOR_SCHEME"] == "dark" else t["CHART_BAR_PRIMARY"]

    labels: List[str] = ["Remote", "On-Site / Hybrid"]
    values: List[int] = [remote_jobs, non_remote_jobs]
    colors: List[str] = [t["ACCENT_PRIMARY"], non_remote_color]

    if unspecified_jobs > 0:
        labels.append("Unspecified")
        values.append(unspecified_jobs)
        colors.append(t["CHART_BAR_MUTED_LIGHT"])

    fig = go.Figure()
    fig.add_trace(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.66,
            marker=dict(colors=colors, line=dict(color=t["DONUT_BG_BORDER"], width=2)),
            textinfo="percent",
            textfont=dict(color=t["DONUT_TEXT"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{label}</b><br>Jobs: %{value:,}<br>Share: %{percent}<extra></extra>",
            sort=False,
        )
    )

    fig.add_annotation(
        text=f"<b>{total_jobs:,}</b><br><span style='font-size:10px; color:{t['TEXT_MUTED']}; letter-spacing:0.06em;'>TOTAL JOBS</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=18, color=t["TEXT_PRIMARY"], family=FONT_MONO),
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=340,
        margin=dict(l=16, r=16, t=12, b=38),
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.06,
            xanchor="center",
            x=0.5,
            font=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_FAMILY),
        ),
        hoverlabel=_base_hoverlabel(tokens=t),
    )

    return fig


def create_top_skills_chart(
    skills_data: List[Dict[str, Any]],
    max_items: int = 15,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top demanded technical skills.
    """
    if not skills_data:
        return create_empty_chart("No skill demand data available yet.")

    t = get_theme_tokens()
    sorted_items = sorted(
        skills_data,
        key=lambda item: (-_safe_int(item.get("job_count"), 0), _safe_text(item.get("skill"), "")),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [_safe_text(item.get("skill"), "Unknown") for item in reversed_items]
    categories = [_safe_text(item.get("category"), "Uncategorized") for item in reversed_items]
    counts = [_safe_int(item.get("job_count"), 0) for item in reversed_items]
    y_keys = _make_unique_y_keys(skills)
    custom_pairs = list(zip(skills, categories))
    total_bars = len(counts)
    bar_colors = [
        t["ACCENT_PRIMARY"] if idx >= total_bars - 3 else t["CHART_BAR_PRIMARY"]
        for idx in range(total_bars)
    ]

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
                "Jobs Requiring Skill: %{x:,}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=430,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Jobs Requiring Skill", counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, skills, y_keys=y_keys, tokens=t)

    return fig


def create_skills_by_category_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a grouped horizontal bar chart comparing active skills, total associations,
    and unique jobs across technical skill categories.
    """
    if not categories_data:
        return create_empty_chart("No skill category data available yet.")

    t = get_theme_tokens()
    sorted_items = sorted(
        categories_data,
        key=lambda item: (-_safe_int(item.get("unique_jobs"), 0), _safe_text(item.get("category"), "")),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [_safe_text(item.get("category"), "Unknown") for item in reversed_items]
    y_keys = _make_unique_y_keys(categories)
    skill_counts = [_safe_int(item.get("skill_count"), 0) for item in reversed_items]
    associations = [_safe_int(item.get("total_job_associations"), 0) for item in reversed_items]
    unique_jobs = [_safe_int(item.get("unique_jobs"), 0) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Unique Jobs",
            x=unique_jobs,
            y=y_keys,
            orientation="h",
            marker=dict(color=t["CHART_BAR_PRIMARY"], opacity=0.92),
            text=unique_jobs,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{y}</b><br>Unique Jobs: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Total Associations",
            x=associations,
            y=y_keys,
            orientation="h",
            marker=dict(color=t["ACCENT_PRIMARY"], opacity=0.9),
            text=associations,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{y}</b><br>Total Associations: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Active Skills",
            x=skill_counts,
            y=y_keys,
            orientation="h",
            marker=dict(color=t["CHART_BAR_MUTED"], opacity=0.9),
            text=skill_counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{y}</b><br>Active Skills: %{x:,}<extra></extra>",
        )
    )

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=430,
        bargap=0.28,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_FAMILY),
        ),
        xaxis=_build_count_xaxis("Count", associations + unique_jobs + skill_counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, categories, y_keys=y_keys, tokens=t, top_margin=24, bottom_margin=28)

    return fig


def create_category_coverage_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a horizontal bar chart comparing unique job coverage per skill category.
    """
    if not categories_data:
        return create_empty_chart("No category coverage data available yet.")

    t = get_theme_tokens()
    sorted_items = sorted(
        categories_data,
        key=lambda item: (-_safe_int(item.get("unique_jobs"), 0), _safe_text(item.get("category"), "")),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [_safe_text(item.get("category"), "Unknown") for item in reversed_items]
    y_keys = _make_unique_y_keys(categories)
    unique_jobs = [_safe_int(item.get("unique_jobs"), 0) for item in reversed_items]
    associations = [_safe_int(item.get("total_job_associations"), 0) for item in reversed_items]
    skill_counts = [_safe_int(item.get("skill_count"), 0) for item in reversed_items]
    custom_info = list(zip(categories, associations, skill_counts))
    total_cats = len(unique_jobs)
    bar_colors = [
        t["CHART_BAR_PRIMARY"] if idx >= total_cats - 3 else t["CHART_BAR_MUTED"]
        for idx in range(total_cats)
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=unique_jobs,
            y=y_keys,
            customdata=custom_info,
            orientation="h",
            marker=dict(color=bar_colors, opacity=0.92),
            text=unique_jobs,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Unique Jobs: %{x:,}<br>"
                "Total Associations: %{customdata[1]:,}<br>"
                "Active Skills: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=430,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Unique Jobs Covered", unique_jobs, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, categories, y_keys=y_keys, tokens=t)

    return fig


def create_top_locations_chart(
    locations_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring locations.
    """
    if not locations_data:
        return create_empty_chart("No location data available yet.")

    t = get_theme_tokens()
    sorted_items = sorted(
        locations_data,
        key=lambda item: (-_safe_int(item.get("job_count"), 0), _safe_text(item.get("location"), "")),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    locations = [_safe_text(item.get("location"), "Unknown") for item in reversed_items]
    counts = [_safe_int(item.get("job_count"), 0) for item in reversed_items]
    display_labels = [loc if len(loc) <= 34 else loc[:32] + "..." for loc in locations]
    y_keys = _make_unique_y_keys(display_labels)
    total_locs = len(counts)
    bar_colors = [
        t["ACCENT_PRIMARY"]
        if idx == total_locs - 1
        else (t["CHART_BAR_PRIMARY"] if idx >= total_locs - 3 else t["CHART_BAR_MUTED"])
        for idx in range(total_locs)
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=y_keys,
            customdata=locations,
            orientation="h",
            marker=dict(color=bar_colors, opacity=0.92),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_MONO),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(sorted_items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=chart_height,
        bargap=0.34,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        xaxis=_build_count_xaxis("Number of Job Openings", counts, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, display_labels, y_keys=y_keys, tokens=t)

    return fig


def create_skills_by_location_chart(
    skills_data: List[Dict[str, Any]],
    location_name: str = "",
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of top demanded skills in a location.
    """
    if not skills_data:
        msg = (
            f"No detected skills found for {location_name}."
            if location_name
            else "No detected skills found for this location."
        )
        return create_empty_chart(msg)

    t = get_theme_tokens()
    sorted_items = sorted(
        skills_data,
        key=lambda item: (-_safe_int(item.get("job_count"), 0), _safe_text(item.get("skill"), "")),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [_safe_text(item.get("skill"), "Unknown") for item in reversed_items]
    categories = [_safe_text(item.get("category"), "Uncategorized") for item in reversed_items]
    counts = [_safe_int(item.get("job_count"), 0) for item in reversed_items]
    y_keys = _make_unique_y_keys(skills)
    custom_pairs = list(zip(skills, categories))
    total_bars = len(counts)
    bar_colors = [
        t["ACCENT_PRIMARY"] if idx >= total_bars - 3 else t["CHART_BAR_PRIMARY"]
        for idx in range(total_bars)
    ]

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
                "Jobs Requiring Skill: %{x:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(320, 32 * len(sorted_items) + 60)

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
    _apply_left_aligned_y_labels(fig, skills, y_keys=y_keys, tokens=t)

    return fig


def create_location_comparison_chart(
    shared_skills: List[Dict[str, Any]],
    location_a: str,
    location_b: str,
    max_items: int = 15,
) -> go.Figure:
    """
    Generate a grouped horizontal bar chart comparing shared skill demand
    between two locations.
    """
    safe_loc_a = _safe_text(location_a, "Location A")
    safe_loc_b = _safe_text(location_b, "Location B")
    if not shared_skills:
        return create_empty_chart(
            f"No shared technical skills found between {safe_loc_a} and {safe_loc_b}."
        )

    t = get_theme_tokens()
    sorted_items = sorted(
        shared_skills,
        key=lambda item: (
            -(_safe_int(item.get("count_a"), 0) + _safe_int(item.get("count_b"), 0)),
            _safe_text(item.get("skill"), ""),
        ),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [_safe_text(item.get("skill"), "Unknown") for item in reversed_items]
    y_keys = _make_unique_y_keys(skills)
    counts_a = [_safe_int(item.get("count_a"), 0) for item in reversed_items]
    counts_b = [_safe_int(item.get("count_b"), 0) for item in reversed_items]
    hover_loc_a = _escape_hover_text(safe_loc_a)
    hover_loc_b = _escape_hover_text(safe_loc_b)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=safe_loc_a,
            x=counts_a,
            y=y_keys,
            orientation="h",
            marker=dict(color=t["CHART_BAR_PRIMARY"], opacity=0.92),
            text=counts_a,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=10, family=FONT_MONO),
            hovertemplate=f"<b>%{{y}}</b><br>{hover_loc_a}: %{{x:,}} jobs<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name=safe_loc_b,
            x=counts_b,
            y=y_keys,
            orientation="h",
            marker=dict(color=t["ACCENT_PRIMARY"], opacity=0.9),
            text=counts_b,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=t["TEXT_SECONDARY"], size=10, family=FONT_MONO),
            hovertemplate=f"<b>%{{y}}</b><br>{hover_loc_b}: %{{x:,}} jobs<extra></extra>",
        )
    )

    chart_height = max(340, 36 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        dragmode=False,
        clickmode="none",
        height=chart_height,
        bargap=0.28,
        font=dict(color=t["TEXT_PRIMARY"], family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=t["TEXT_SECONDARY"], size=11, family=FONT_FAMILY),
        ),
        xaxis=_build_count_xaxis("Jobs Requiring Skill", counts_a + counts_b, tokens=t),
        yaxis=_base_yaxis(tokens=t),
        hoverlabel=_base_hoverlabel(tokens=t),
    )
    _apply_left_aligned_y_labels(fig, skills, y_keys=y_keys, tokens=t, right_margin=32, top_margin=24, bottom_margin=28)

    return fig
