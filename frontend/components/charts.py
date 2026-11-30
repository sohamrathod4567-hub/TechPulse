"""
Interactive Plotly Chart Generators for TechPulse Frontend.

Provides modular, reusable chart generation for:
- Top job titles (horizontal bar chart)
- Top hiring companies (horizontal bar chart)
- Remote work distribution (donut chart)
- Empty / fallback chart states

Adheres to TechPulse clean, light, easy-to-read SaaS aesthetic:
- Crisp white chart surfaces (#ffffff)
- High-contrast slate typography (#0f172a, #64748b)
- Subtle blue and sky accents (#2563eb, #0ea5e9)
- Strict zero-emoji policy
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import plotly.graph_objects as go

from frontend.styles.theme import (
    ACCENT_PRIMARY,
    ACCENT_PRIMARY_DARK,
    ACCENT_SECONDARY,
    CHART_BG_COLOR,
    CHART_GRID_COLOR,
    CHART_BAR_MUTED,
    CHART_BAR_MUTED_LIGHT,
    FONT_FAMILY,
    PLOT_BG_COLOR,
    TEXT_BODY,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

# Backwards-compatible aliases backed by centralized design tokens
TEXT_COLOR = TEXT_PRIMARY
MUTED_TEXT_COLOR = TEXT_SECONDARY
GRID_COLOR = CHART_GRID_COLOR
PRIMARY_BLUE = ACCENT_PRIMARY
SECONDARY_BLUE = ACCENT_PRIMARY_DARK
CYAN_ACCENT = ACCENT_SECONDARY
SLATE_ACCENT = CHART_BAR_MUTED
MUTED_LIGHT = CHART_BAR_MUTED_LIGHT


def create_empty_chart(message: str, height: int = 340) -> go.Figure:
    """
    Generate an empty light-themed chart displaying a centered informational message.

    Args:
        message: Concise text explaining the absence of data.
        height: Pixel height of the placeholder figure.

    Returns:
        go.Figure: Styled empty Plotly figure.
    """
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=13, color=MUTED_TEXT_COLOR, family=FONT_FAMILY),
    )
    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=height,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
        yaxis=dict(showgrid=False, showticklabels=False, zeroline=False),
    )
    return fig


def create_top_titles_chart(
    titles_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top job titles.

    Args:
        titles_data: List of dicts with 'title' and 'job_count' keys.
        max_items: Maximum number of titles to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart.
    """
    if not titles_data:
        return create_empty_chart("No job title data available yet.")

    items = titles_data[:max_items]

    # Reverse list so highest job count appears at the top of the horizontal bar chart
    reversed_items = list(reversed(items))
    titles = [item.get("title", "Unknown") for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]

    display_labels = [
        t if len(t) <= 32 else t[:30] + "..." for t in titles
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=display_labels,
            customdata=titles,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = 380

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_skills_chart(
    skills_data: List[Dict[str, Any]],
    max_items: int = 15,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top demanded technical skills.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        max_items: Maximum number of skills to display (default 15).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        return create_empty_chart("No skill demand data available yet.")

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    # Reverse so the highest-demand skill is placed at the top of the chart
    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Category: %{customdata[1]}<br>"
                "Jobs Requiring Skill: %{x:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 28 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_category_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a grouped horizontal bar chart comparing active skills, total associations,
    and unique jobs across technical skill categories.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not categories_data:
        return create_empty_chart("No skill category data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Unique Jobs",
            x=unique_jobs,
            y=categories,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate="<b>%{y}</b><br>Unique Jobs: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Total Associations",
            x=associations,
            y=categories,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Total Associations: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Active Skills",
            x=skill_counts,
            y=categories,
            orientation="h",
            marker=dict(color=SLATE_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Active Skills: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(380, 40 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Count", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_category_coverage_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a horizontal bar chart comparing unique job coverage per skill category.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured horizontal bar chart sorted by unique_jobs descending.
    """
    if not categories_data:
        return create_empty_chart("No category coverage data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    custom_info = list(zip(categories, associations, skill_counts))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=unique_jobs,
            y=categories,
            customdata=custom_info,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=unique_jobs,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Unique Jobs: %{x:,}<br>"
                "Total Associations: %{customdata[1]:,}<br>"
                "Active Skills: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 34 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Unique Jobs Covered", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_locations_chart(
    locations_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring locations.

    Args:
        locations_data: List of dicts with 'location' and 'job_count' keys.
        max_items: Maximum number of locations to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not locations_data:
        return create_empty_chart("No location data available yet.")

    sorted_items = sorted(
        locations_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("location", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    locations = [str(item.get("location", "Unknown")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    display_labels = [
        loc if len(loc) <= 30 else loc[:28] + "..." for loc in locations
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=display_labels,
            customdata=locations,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(sorted_items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_location_chart(
    skills_data: List[Dict[str, Any]],
    location_name: str = "",
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of top demanded skills in a location.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        location_name: Selected geographic location label for empty state messaging.
        max_items: Maximum number of skills to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        msg = (
            f"No detected skills found for {location_name}."
            if location_name
            else "No detected skills found for this location."
        )
        return create_empty_chart(msg)

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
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
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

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

    Args:
        shared_skills: List of dicts with 'skill', 'category', 'count_a', and 'count_b'.
        location_a: Name of the first location.
        location_b: Name of the second location.
        max_items: Maximum number of shared skills to display (default 15).

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not shared_skills:
        return create_empty_chart(
            f"No shared technical skills found between {location_a} and {location_b}."
        )

    sorted_items = sorted(
        shared_skills,
        key=lambda item: (
            -(int(item.get("count_a", 0)) + int(item.get("count_b", 0))),
            str(item.get("skill", "")),
        ),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    counts_a = [int(item.get("count_a", 0)) for item in reversed_items]
    counts_b = [int(item.get("count_b", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=location_a,
            x=counts_a,
            y=skills,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate=f"<b>%{{y}}</b><br>{location_a}: %{{x:,}} jobs<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name=location_b,
            x=counts_b,
            y=skills,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate=f"<b>%{{y}}</b><br>{location_b}: %{{x:,}} jobs<extra></extra>",
        )
    )

    chart_height = max(340, 36 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_companies_chart(
    companies_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring companies.

    Args:
        companies_data: List of dicts with 'company_name' and 'job_count' keys.
        max_items: Maximum number of companies to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart.
    """
    if not companies_data:
        return create_empty_chart("No company hiring data available yet.")

    items = companies_data[:max_items]

    reversed_items = list(reversed(items))
    companies = [item.get("company_name", "Unknown") for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]

    # Handle long company names cleanly and display rank prefix (#1, #2, ...)
    total_items = len(items)
    display_labels = [
        f"#{total_items - idx}  {c if len(c) <= 24 else c[:22] + '...'}"
        for idx, c in enumerate(companies)
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=display_labels,
            customdata=companies,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = 380

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_skills_chart(
    skills_data: List[Dict[str, Any]],
    max_items: int = 15,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top demanded technical skills.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        max_items: Maximum number of skills to display (default 15).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        return create_empty_chart("No skill demand data available yet.")

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    # Reverse so the highest-demand skill is placed at the top of the chart
    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Category: %{customdata[1]}<br>"
                "Jobs Requiring Skill: %{x:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 28 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_category_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a grouped horizontal bar chart comparing active skills, total associations,
    and unique jobs across technical skill categories.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not categories_data:
        return create_empty_chart("No skill category data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Unique Jobs",
            x=unique_jobs,
            y=categories,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate="<b>%{y}</b><br>Unique Jobs: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Total Associations",
            x=associations,
            y=categories,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Total Associations: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Active Skills",
            x=skill_counts,
            y=categories,
            orientation="h",
            marker=dict(color=SLATE_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Active Skills: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(380, 40 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Count", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_category_coverage_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a horizontal bar chart comparing unique job coverage per skill category.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured horizontal bar chart sorted by unique_jobs descending.
    """
    if not categories_data:
        return create_empty_chart("No category coverage data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    custom_info = list(zip(categories, associations, skill_counts))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=unique_jobs,
            y=categories,
            customdata=custom_info,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=unique_jobs,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Unique Jobs: %{x:,}<br>"
                "Total Associations: %{customdata[1]:,}<br>"
                "Active Skills: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 34 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Unique Jobs Covered", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_locations_chart(
    locations_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring locations.

    Args:
        locations_data: List of dicts with 'location' and 'job_count' keys.
        max_items: Maximum number of locations to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not locations_data:
        return create_empty_chart("No location data available yet.")

    sorted_items = sorted(
        locations_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("location", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    locations = [str(item.get("location", "Unknown")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    display_labels = [
        loc if len(loc) <= 30 else loc[:28] + "..." for loc in locations
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=display_labels,
            customdata=locations,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(sorted_items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_location_chart(
    skills_data: List[Dict[str, Any]],
    location_name: str = "",
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of top demanded skills in a location.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        location_name: Selected geographic location label for empty state messaging.
        max_items: Maximum number of skills to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        msg = (
            f"No detected skills found for {location_name}."
            if location_name
            else "No detected skills found for this location."
        )
        return create_empty_chart(msg)

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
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
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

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

    Args:
        shared_skills: List of dicts with 'skill', 'category', 'count_a', and 'count_b'.
        location_a: Name of the first location.
        location_b: Name of the second location.
        max_items: Maximum number of shared skills to display (default 15).

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not shared_skills:
        return create_empty_chart(
            f"No shared technical skills found between {location_a} and {location_b}."
        )

    sorted_items = sorted(
        shared_skills,
        key=lambda item: (
            -(int(item.get("count_a", 0)) + int(item.get("count_b", 0))),
            str(item.get("skill", "")),
        ),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    counts_a = [int(item.get("count_a", 0)) for item in reversed_items]
    counts_b = [int(item.get("count_b", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=location_a,
            x=counts_a,
            y=skills,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate=f"<b>%{{y}}</b><br>{location_a}: %{{x:,}} jobs<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name=location_b,
            x=counts_b,
            y=skills,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate=f"<b>%{{y}}</b><br>{location_b}: %{{x:,}} jobs<extra></extra>",
        )
    )

    chart_height = max(340, 36 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_remote_distribution_chart(remote_data: Optional[Dict[str, Any]]) -> go.Figure:
    """
    Generate an interactive Plotly donut chart illustrating remote vs non-remote distribution.

    Args:
        remote_data: Dictionary containing 'remote_jobs', 'non_remote_jobs',
            'unspecified_jobs', and 'total_jobs'.

    Returns:
        go.Figure: Styled donut chart figure.
    """
    if not remote_data:
        return create_empty_chart("No remote distribution data available yet.")

    total_jobs = int(remote_data.get("total_jobs", 0))
    remote_jobs = int(remote_data.get("remote_jobs", 0))
    non_remote_jobs = int(remote_data.get("non_remote_jobs", 0))
    unspecified_jobs = int(remote_data.get("unspecified_jobs", 0))

    if total_jobs <= 0 and (remote_jobs + non_remote_jobs + unspecified_jobs) <= 0:
        return create_empty_chart("No job listings available to analyze remote distribution.")

    labels: List[str] = ["Remote", "On-Site / Hybrid"]
    values: List[int] = [remote_jobs, non_remote_jobs]
    colors: List[str] = [PRIMARY_BLUE, SLATE_ACCENT]

    if unspecified_jobs > 0:
        labels.append("Unspecified")
        values.append(unspecified_jobs)
        colors.append(MUTED_LIGHT)

    fig = go.Figure()
    fig.add_trace(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.6,
            marker=dict(colors=colors, line=dict(color=CHART_BG_COLOR, width=2)),
            textinfo="percent",
            textfont=dict(color="#ffffff", size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{label}</b><br>Jobs: %{value:,}<br>Share: %{percent}<extra></extra>",
            sort=False,
        )
    )

    fig.add_annotation(
        text=f"<b>{total_jobs:,}</b><br><span style='font-size:10px; color:{MUTED_TEXT_COLOR};'>TOTAL JOBS</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=16, color=TEXT_COLOR, family=FONT_FAMILY),
    )

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=380,
        margin=dict(l=20, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.05,
            xanchor="center",
            x=0.5,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_skills_chart(
    skills_data: List[Dict[str, Any]],
    max_items: int = 15,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top demanded technical skills.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        max_items: Maximum number of skills to display (default 15).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        return create_empty_chart("No skill demand data available yet.")

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    # Reverse so the highest-demand skill is placed at the top of the chart
    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Category: %{customdata[1]}<br>"
                "Jobs Requiring Skill: %{x:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 28 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_category_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a grouped horizontal bar chart comparing active skills, total associations,
    and unique jobs across technical skill categories.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not categories_data:
        return create_empty_chart("No skill category data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Unique Jobs",
            x=unique_jobs,
            y=categories,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate="<b>%{y}</b><br>Unique Jobs: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Total Associations",
            x=associations,
            y=categories,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Total Associations: %{x:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Active Skills",
            x=skill_counts,
            y=categories,
            orientation="h",
            marker=dict(color=SLATE_ACCENT, opacity=0.9),
            hovertemplate="<b>%{y}</b><br>Active Skills: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(380, 40 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Count", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_category_coverage_chart(
    categories_data: List[Dict[str, Any]],
) -> go.Figure:
    """
    Generate a horizontal bar chart comparing unique job coverage per skill category.

    Args:
        categories_data: List of dicts with 'category', 'skill_count',
            'total_job_associations', and 'unique_jobs' keys.

    Returns:
        go.Figure: Configured horizontal bar chart sorted by unique_jobs descending.
    """
    if not categories_data:
        return create_empty_chart("No category coverage data available yet.")

    sorted_items = sorted(
        categories_data,
        key=lambda item: (-int(item.get("unique_jobs", 0)), str(item.get("category", ""))),
    )
    reversed_items = list(reversed(sorted_items))

    categories = [str(item.get("category", "Unknown")) for item in reversed_items]
    unique_jobs = [int(item.get("unique_jobs", 0)) for item in reversed_items]
    associations = [int(item.get("total_job_associations", 0)) for item in reversed_items]
    skill_counts = [int(item.get("skill_count", 0)) for item in reversed_items]
    custom_info = list(zip(categories, associations, skill_counts))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=unique_jobs,
            y=categories,
            customdata=custom_info,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=unique_jobs,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Unique Jobs: %{x:,}<br>"
                "Total Associations: %{customdata[1]:,}<br>"
                "Active Skills: %{customdata[2]:,}<extra></extra>"
            ),
        )
    )

    chart_height = max(360, 34 * len(sorted_items) + 70)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Unique Jobs Covered", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_top_locations_chart(
    locations_data: List[Dict[str, Any]],
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of the top hiring locations.

    Args:
        locations_data: List of dicts with 'location' and 'job_count' keys.
        max_items: Maximum number of locations to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not locations_data:
        return create_empty_chart("No location data available yet.")

    sorted_items = sorted(
        locations_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("location", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    locations = [str(item.get("location", "Unknown")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    display_labels = [
        loc if len(loc) <= 30 else loc[:28] + "..." for loc in locations
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=display_labels,
            customdata=locations,
            orientation="h",
            marker=dict(
                color=PRIMARY_BLUE,
                line=dict(color=SECONDARY_BLUE, width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(sorted_items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig


def create_skills_by_location_chart(
    skills_data: List[Dict[str, Any]],
    location_name: str = "",
    max_items: int = 10,
) -> go.Figure:
    """
    Generate an interactive horizontal bar chart of top demanded skills in a location.

    Args:
        skills_data: List of dicts with 'skill', 'category', and 'job_count' keys.
        location_name: Selected geographic location label for empty state messaging.
        max_items: Maximum number of skills to display (default 10).

    Returns:
        go.Figure: Configured horizontal bar chart sorted descending from top.
    """
    if not skills_data:
        msg = (
            f"No detected skills found for {location_name}."
            if location_name
            else "No detected skills found for this location."
        )
        return create_empty_chart(msg)

    sorted_items = sorted(
        skills_data,
        key=lambda item: (-int(item.get("job_count", 0)), str(item.get("skill", ""))),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    categories = [str(item.get("category", "Uncategorized")) for item in reversed_items]
    counts = [int(item.get("job_count", 0)) for item in reversed_items]
    custom_pairs = list(zip(skills, categories))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=counts,
            y=skills,
            customdata=custom_pairs,
            orientation="h",
            marker=dict(
                color=CYAN_ACCENT,
                line=dict(color="#0284c7", width=1),
                opacity=0.9,
            ),
            text=counts,
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color=TEXT_BODY, size=12, family=FONT_FAMILY),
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
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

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

    Args:
        shared_skills: List of dicts with 'skill', 'category', 'count_a', and 'count_b'.
        location_a: Name of the first location.
        location_b: Name of the second location.
        max_items: Maximum number of shared skills to display (default 15).

    Returns:
        go.Figure: Configured grouped horizontal bar chart.
    """
    if not shared_skills:
        return create_empty_chart(
            f"No shared technical skills found between {location_a} and {location_b}."
        )

    sorted_items = sorted(
        shared_skills,
        key=lambda item: (
            -(int(item.get("count_a", 0)) + int(item.get("count_b", 0))),
            str(item.get("skill", "")),
        ),
    )[:max_items]

    reversed_items = list(reversed(sorted_items))
    skills = [str(item.get("skill", "Unknown")) for item in reversed_items]
    counts_a = [int(item.get("count_a", 0)) for item in reversed_items]
    counts_b = [int(item.get("count_b", 0)) for item in reversed_items]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name=location_a,
            x=counts_a,
            y=skills,
            orientation="h",
            marker=dict(color=PRIMARY_BLUE, opacity=0.92),
            hovertemplate=f"<b>%{{y}}</b><br>{location_a}: %{{x:,}} jobs<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name=location_b,
            x=counts_b,
            y=skills,
            orientation="h",
            marker=dict(color=CYAN_ACCENT, opacity=0.9),
            hovertemplate=f"<b>%{{y}}</b><br>{location_b}: %{{x:,}} jobs<extra></extra>",
        )
    )

    chart_height = max(340, 36 * len(sorted_items) + 80)

    fig.update_layout(
        barmode="group",
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=20, b=40),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(color=MUTED_TEXT_COLOR, size=11, family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Jobs Requiring Skill", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
            griddash="dot",
            zeroline=False,
            tickfont=dict(color=MUTED_TEXT_COLOR, size=11),
        ),
        yaxis=dict(
            automargin=True,
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=TEXT_COLOR, size=12),
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor=GRID_COLOR,
            font=dict(color=TEXT_COLOR, size=12, family=FONT_FAMILY),
        ),
    )

    return fig
