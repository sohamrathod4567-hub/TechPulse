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

# Design system color constants (Light Theme)
CHART_BG_COLOR = "#ffffff"
PLOT_BG_COLOR = "#ffffff"
TEXT_COLOR = "#0f172a"
MUTED_TEXT_COLOR = "#64748b"
GRID_COLOR = "#e2e8f0"

# Accent colors
PRIMARY_BLUE = "#2563eb"
SECONDARY_BLUE = "#1d4ed8"
CYAN_ACCENT = "#0ea5e9"
SLATE_ACCENT = "#94a3b8"
MUTED_LIGHT = "#cbd5e1"

FONT_FAMILY = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
)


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
            textposition="auto",
            textfont=dict(color="#ffffff", size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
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

    display_labels = [
        c if len(c) <= 28 else c[:26] + "..." for c in companies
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
            textposition="auto",
            textfont=dict(color="#ffffff", size=12, family=FONT_FAMILY),
            hovertemplate="<b>%{customdata}</b><br>Openings: %{x:,}<extra></extra>",
        )
    )

    chart_height = max(320, 32 * len(items) + 60)

    fig.update_layout(
        paper_bgcolor=CHART_BG_COLOR,
        plot_bgcolor=PLOT_BG_COLOR,
        height=chart_height,
        margin=dict(l=12, r=20, t=16, b=20),
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
        xaxis=dict(
            title=dict(text="Number of Job Openings", font=dict(size=12, color=MUTED_TEXT_COLOR)),
            gridcolor=GRID_COLOR,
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
        height=340,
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
