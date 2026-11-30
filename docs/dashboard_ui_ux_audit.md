# TechPulse — Complete Dashboard UI/UX and Feature Audit

> **Audit Scope & Method:** This is a read-only audit of the existing frontend (`frontend/`, `.streamlit/config.toml`, `README.md`, `tests/test_frontend_*.py`) and its backend API contracts (`src/techpulse/api/`). All UI/UX observations below are derived from direct inspection of the Streamlit layout code, CSS overrides, inline HTML, and Plotly configurations; no live browser screenshot inspection was performed in this session.

---

## 1. Executive Summary

TechPulse currently has a **working, well-tested functional MVP** across all four planned v1 dashboard sections (**Market Overview**, **Skills Intelligence**, **Location Intelligence**, and **Job Explorer**), backed by a clean HTTP client (`frontend/api/client.py`) and **313 passing `unittest` tests**.

However, from a **UI/UX and frontend architecture perspective**, the dashboard still looks and feels like a **hand-styled Streamlit prototype** rather than a cohesive modern SaaS analytics product:
- Styling is split across `.streamlit/config.toml`, fragile `[data-testid=...]` CSS selectors in `frontend/app.py`, and duplicated inline HTML `<div style="...">` blocks inside every view.
- Chart titles sit *above* bordered Plotly containers instead of inside unified cards, adjacent charts in 2-column rows have mismatched heights, and white `textposition="auto"` bar labels risk becoming invisible on short bars against white backgrounds.
- In **Job Explorer**, the **View Details** button sits *outside* the job card HTML container in an adjacent column.
- Thread-safety of the global `requests.Session` singleton, sequential API calls, and cross-page cache duplication (`/analytics/overview` cached separately in two views) represent key technical improvements for scale.

---

## 2. Current Dashboard Architecture

```text
frontend/
├── app.py                        # Page config, global CSS, health gate, sidebar + view router
├── config.py                     # Env-based API URL (TECHPULSE_API_URL), 5.0s timeout, app title
├── api/
│   ├── __init__.py               # Package exports
│   └── client.py                 # TechPulseClient (requests.Session), custom exceptions, 11 endpoints
├── components/
│   ├── __init__.py               # Exports render_sidebar
│   ├── sidebar.py                # Branding, Live Data status card, st.radio navigation, footer
│   └── charts.py                 # 9 Plotly figure builders + light-theme color constants
└── views/
    ├── __init__.py
    ├── market_overview.py        # Market Overview v1
    ├── skills_intelligence.py    # Skills Intelligence v1
    ├── location_intelligence.py  # Location Intelligence v1
    └── job_explorer.py           # Job Explorer v1
```

- **Navigation**: Single-page Streamlit app (`st.radio` in `frontend/components/sidebar.py`) switching between 4 view functions in `frontend/app.py`.
- **Data Flow**: Views call `@st.cache_data(ttl=300)` wrappers that invoke `TechPulseClient` over HTTP to FastAPI (`http://127.0.0.1:8000` by default). Zero direct PostgreSQL connections exist in `frontend/`.
- **Error Boundary**: Global backend health check (`GET /health`) in `main()` renders `render_disconnected_state()` if offline; per-endpoint failures inside views are caught individually via `(APIConnectionError, APIResponseError, TechPulseAPIError)`.

---

## 3. Market Overview Audit

Implemented in `frontend/views/market_overview.py` and `frontend/components/charts.py`.

- **KPI Cards (4)**: `Total Jobs`, `Remote Jobs` (with `remote_percentage` delta subtext), `Companies`, and `Locations`.
- **Charts (3)**:
  1. `Most Common Job Titles` (`create_top_titles_chart`, top 10 horizontal bar chart, descending from top, tick truncation at 32 chars, full title in hover).
  2. `Top Hiring Companies` (`create_top_companies_chart`, top 10 horizontal bar chart, tick truncation at 28 chars, full name in hover).
  3. `Remote vs. On-Site Split` (`create_remote_distribution_chart`, donut chart with `hole=0.6`, total jobs center annotation, omits `Unspecified` when count is 0).
- **Market Summary**: 2x2 stat grid (`Total Job Listings`, `Remote Job Share`, `Hiring Companies`, `Unique Locations`) + narrative sentence.
- **Controls, Refresh & States**: **Refresh Data** button clears 4 `@st.cache_data` functions and calls `st.rerun()`. Collapsible `"New here? How to read this dashboard"` expander. Uses `st.spinner`, empty-chart annotations, and isolated `st.error` banners (no fake zeros on failure).
- **API Sources**: `GET /analytics/overview`, `GET /analytics/remote-distribution`, `GET /analytics/top-titles?limit=10`, `GET /analytics/top-companies?limit=10`.
- **User Capabilities**: View macro dataset totals, inspect top 10 titles/companies via hover, inspect remote/on-site split, and refresh cached data. No interactive filtering or drill-down from charts.

---

## 4. Skills Intelligence Audit

Implemented in `frontend/views/skills_intelligence.py` and `frontend/components/charts.py`.

- **KPI Cards (3)**: `Total Active Skills` (correctly uses `total_skills` = 57, not taxonomy size 66), `Total Skill Categories` (`total_categories`), and `Total Job-Skill Associations` (summed across returned categories via `compute_total_associations`).
- **Charts (3)**:
  1. `Most Demanded Skills (Top 15)` (`create_top_skills_chart`, horizontal bar chart with category + count hover).
  2. `Category Coverage` (`create_category_coverage_chart`, horizontal bar chart of `unique_jobs` per category).
  3. `Skills by Category` (`create_skills_by_category_chart`, grouped horizontal bar chart comparing `Unique Jobs`, `Total Associations`, and `Active Skills`).
- **Tables & Filters**: `Skills Data Table` (`st.dataframe` with `Skill`, `Category`, `Jobs Requiring Skill`) paired with a client-side `Filter by Category` `st.selectbox`.
- **Refresh, States & APIs**: **Refresh Data** button invalidates both skill caches. Uses `GET /analytics/top-skills?limit=50` and `GET /analytics/skill-categories?limit=50`.
- **User Capabilities**: Inspect top 15 skills, compare category coverage and multi-metric breakdowns, filter the top-50 skills table by category, and refresh data.

---

## 5. Location Intelligence Audit

Implemented in `frontend/views/location_intelligence.py` and `frontend/components/charts.py`.

- **Location Overview**:
  - 4 KPI Cards: `Total Locations`, `Jobs with Known Locations` (from `/analytics/overview`), `Top Hiring Location`, and `Jobs in Top Location`.
  - `Top 10 Hiring Locations` horizontal bar chart (`create_top_locations_chart`).
- **Location Explorer**:
  - Searchable `st.selectbox` populated dynamically from `/analytics/locations?limit=50` (`index=None`, prompts user before selection).
  - Displays `Active Skills in <location>` metric, `Top 10 Skills in <location>` bar chart (`create_skills_by_location_chart`), and sorted `Skills Breakdown` `st.dataframe`. Handles locations with 0 detected skills.
- **Location Comparison**:
  - Dual `st.selectbox` selectors (`Location A`, `Location B`). Warns and skips API calls if identical locations are chosen.
  - Displays 3 overlap KPIs (`Shared Skills`, `Exclusive to A`, `Exclusive to B`), grouped horizontal bar chart (`create_location_comparison_chart`), `Shared Skills Table`, and two side-by-side exclusive-skills tables. Includes explicit dataset-scope disclaimer.
- **API Sources**: `GET /analytics/locations?limit=50`, `GET /analytics/overview`, `GET /analytics/skills-by-location?location=<loc>&limit=50`.

---

## 6. Job Explorer Audit

Implemented in `frontend/views/job_explorer.py` and `frontend/api/client.py`.

- **Search & Filters**: `Job Title`, `Company`, `Location` text inputs, `Remote Work` selectbox (`All`, `Remote`, `Non-remote`), and **Clear Filters** (`on_click=_reset_job_filters` callback). Queries `GET /jobs` server-side; resets page to 1 whenever filters change.
- **Job Cards**: Displays Title, Company, Location (`Not specified` if null/empty), Remote badge (`Remote`, `Non-remote`, `Unspecified`), Job Type, Posting Date, and **View Details** button.
- **Pagination**: Server-side (`limit=20`, `offset=(page-1)*20`), showing `Showing X-Y of Total`, `Page A of B`, and **Previous** / **Next** buttons disabled at bounds.
- **Job Detail View**: Calls `GET /jobs/{job_id}`; displays full metadata, tags, paragraph-formatted description, **Back to Listings** button, and **Apply / View Original Posting** `st.link_button` (only rendered when URL passes `is_valid_http_url`).
- **Refresh & Error States**: **Refresh Data** clears job list/detail caches while preserving active filters; handles empty results, missing fields/URLs, and list/detail API errors.

---

## 7. Visual Design Audit

Specific code-level causes making the dashboard look basic or inconsistent:

1. **Disjointed Chart Cards**: `frontend/app.py` puts a white bordered box around `div[data-testid="stPlotlyChart"]`, while every view renders its chart title and subtitle *outside* and *above* that container in raw `st.markdown`. In a modern SaaS UI, the title, subtitle, and chart belong inside one unified card.
2. **Mismatched Adjacent Chart Heights**: In Skills Intelligence, `create_top_skills_chart` (15 items -> `490px` height) sits beside `create_category_coverage_chart` (9 items -> `376px` height). In Market Overview, `create_remote_distribution_chart` (`340px`) sits beside the HTML summary card (variable height). Rows look uneven.
3. **Bar Label Contrast Risk**: Horizontal bar charts in `frontend/components/charts.py` use `textposition="auto"` with `textfont=dict(color="#ffffff")`. When a bar is very short (e.g., count `1` next to `44`), Plotly places `"auto"` text *outside* the bar—rendering `#ffffff` white text on a `#ffffff` white background (effectively invisible).
4. **Job Card Action Button Detachment**: In `frontend/views/job_explorer.py`, `render_job_card` uses `st.columns([5, 1.2])` with a `<div style='height: 18px;'></div>` spacer to align **View Details** beside the HTML card. The button sits outside the card's border and shifts vertically on narrower viewports.
5. **Default Streamlit Radio & Table Chrome**: Sidebar navigation (`st.radio`) retains standard radio circles instead of clean button/pill navigation, and `st.dataframe` uses unstyled Streamlit table chrome that clashes visually with the custom-styled HTML summary and job cards.
6. **Repetitive Onboarding Expanders**: Every page renders a `New here? How to read...` `st.expander` directly under the header, pushing primary KPIs and charts downward for returning users.
7. **Inline Style Duplication**: Colors (`#0f172a`, `#64748b`, `#e2e8f0`, `#2563eb`) and border radii (`10px`) are hardcoded across ~25 inline HTML blocks in 5 files instead of centralized design tokens.
8. **Empty States & Spinners**: `st.info` / `st.error` use Streamlit's default alert banners; empty chart placeholders look identical in height/border to active charts without subtle empty-state styling.

---

## 8. Technical Frontend Audit

1. **Non-Thread-Safe Global `requests.Session`**: `_default_client` in `frontend/api/client.py` stores a single `requests.Session()` in a module-level global shared across all concurrent Streamlit sessions. `requests.Session` is not guaranteed thread-safe under concurrent multi-user requests.
2. **Sequential Blocking API Calls**: Market Overview makes 4 sequential synchronous HTTP calls inside `st.spinner`; Location Comparison makes 2 sequential calls. Concurrent fetching (`ThreadPoolExecutor`) or combined page fetchers would cut cold-cache load time.
3. **Duplicated Cache Entries**: `fetch_overview_data` (`frontend/views/market_overview.py`) and `fetch_location_overview_data` (`frontend/views/location_intelligence.py`) both wrap `client.get_analytics_overview()` under separate `@st.cache_data` functions, so refreshing Market Overview does not invalidate Location Intelligence's cached overview.
4. **Global Cache Key Ignores `base_url`**: Because `_client` is prefixed with `_`, Streamlit's `@st.cache_data` excludes `client.base_url` from the cache key.
5. **Fragile CSS Selectors**: Styling relies on Streamlit internal `data-testid` attributes (`stMetric`, `stPlotlyChart`, `stRadio`, `stExpander`) and `:has(input:checked)`, which can silently break across Streamlit version upgrades.
6. **Backend `limit <= 50` Truncation**: `/analytics/top-skills` (57 active skills) and `/analytics/locations` (108 active locations) cap responses at 50 items, silently omitting lower-ranked skills/locations from the Skills Table and Location Explorer dropdown.
7. **Test Coverage Gap**: Unit tests (`tests/test_frontend_*.py`) mock `st.*` functions and test pure helpers, which is fast and reliable, but none use `streamlit.testing.v1.AppTest` to verify full widget/rerun integration.

---

## 9. Feature Gap Analysis

### A. Existing and Working Features
- Multi-page navigation with live backend health status.
- Market Overview KPIs, top titles/companies charts, remote donut chart, market summary.
- Skills Intelligence KPIs (active skills, categories, associations), top 15 skills chart, category coverage & grouped breakdown, category-filtered skills table.
- Location Intelligence KPIs, top 10 locations chart, searchable Location Explorer, two-location skill comparison (shared vs. exclusive).
- Job Explorer server-side search/filters, server-side pagination (20/page), job detail panel with validated external links.
- Per-page **Refresh Data** cache invalidation and component-isolated error handling.

### B. Existing but Limited Features
- **Skills Table & Location Dropdown Coverage**: Capped at top 50 due to backend `limit <= 50` constraint.
- **Job Explorer Search UX**: Text inputs require pressing Enter/blurring to trigger search, and there is no sort selector (e.g., newest first) or skill-tag filter.
- **Cross-Page Linking**: Users cannot click a company, title, skill, or location in analytics charts to jump straight to filtered results in Job Explorer.

### C. Missing Features Worth Considering
- **Essential Improvements (UX & Core Polish)**:
  - Unified card component (header + body inside one container) and synchronized row heights.
  - Persistent "Last updated" timestamp in page headers.
  - CSV export / download button on data tables (`Skills Data Table`, `Location Breakdown`, `Shared Skills`).
  - Cross-navigation shortcuts (e.g., "View jobs in this location" -> Job Explorer pre-filtered).
- **Optional Enhancements**:
  - Multi-page URL query-param state (`st.query_params`) so browser refresh/back-button preserves the active page and selected job/location.
  - Global dark/light theme toggle (currently light-only).
  - Planned AI features noted in `README.md` (Resume skill extraction, Intelligent job matching) — out of scope until backend support exists.

---

## 10. Recommended TechPulse Design Direction

- **Visual Identity**: Clean, high-clarity **Editorial Light Analytics** ("Linear / Stripe-inspired" light workspace): crisp off-white canvas (`#f8fafc`), pure white elevated cards (`#ffffff`) with hairline borders (`#e2e8f0`), deep slate ink (`#0f172a`), and restrained electric-blue (`#2563eb`) + teal/sky (`#0ea5e9`) data accents.
- **Centralized Design Tokens**: Create `frontend/styles/theme.py` holding all colors, spacing, shadows, and reusable HTML/CSS component builders (`render_card_header`, `render_kpi_card`, `render_badge`).
- **Unified Card Architecture**: Every chart, table, and summary lives inside a single bordered card (`border: 1px solid #e2e8f0; border-radius: 12px; background: #ffffff`) with its title, subtitle, and optional metric badge inside the card header.
- **Sidebar**: Replace default radio circles with clean full-width navigation buttons or CSS-hidden radio indicators, compact status pill (`Online` / `Offline`), and subtle active-state bar.
- **Typography & Hierarchy**: Consistent page header bar (`Page Title`, `1-line description`, `Last synced` + `Refresh Data` button); move onboarding help into a single subtle `?` popover or sidebar help link instead of repeating expanders on every page.
- **Charts**: Switch bar value labels to `textposition="outside"` with `#334155` text and `cliponaxis=False` (or hover-only for dense grouped bars), enforce consistent card/chart heights per row, and use clean hover cards.

---

## 11. Prioritised Redesign Roadmap

### Priority 1: Essential Visual & UX Fixes (Immediate)
- **Fix bar label visibility (`textposition="outside"`, `#334155`)** in `frontend/components/charts.py` — prevents invisible white-on-white labels on short bars.
- **Unify chart titles inside card containers & equalize row heights** across `market_overview.py`, `skills_intelligence.py`, `location_intelligence.py` — eliminates floating headers and uneven 2-column rows.
- **Integrate **View Details** inside job cards** in `frontend/views/job_explorer.py` — fixes detached button alignment and mobile wrapping.
- **Centralize CSS & design tokens** (`frontend/styles/theme.py`) — removes duplicated inline styles across 5 files.

### Priority 2: Major Dashboard & Navigation Improvements
- **Modernize sidebar navigation** in `frontend/components/sidebar.py` & `frontend/app.py` (hide radio circles, clean pill active states, move quick-guide tips to a single compact popover).
- **Consolidate shared data fetchers** (single shared cached `/analytics/overview` fetcher, thread-safe per-session `TechPulseClient` via `@st.cache_resource` or factory).
- **Add "Last updated" timestamp & CSV download buttons** on Skills and Location tables.

### Priority 3: Advanced Interactions & Performance
- **Parallelize multi-endpoint fetches** (`ThreadPoolExecutor`) during cold cache loads.
- **Cross-page deep linking** via `st.session_state` + `st.query_params` (e.g., jump from Location Explorer or Top Companies to filtered Job Explorer).
- **Add `AppTest` integration tests** (`streamlit.testing.v1.AppTest`) alongside existing `unittest` mocks.

### Priority 4: Optional Future Features (Requires Backend Work)
- **Full-list pagination or `limit > 50` support** on `/analytics/top-skills` and `/analytics/locations` if full tail exploration is needed.
- **Skill-tag filtering & sorting** on `GET /jobs`.
- **Resume Intelligence & Job Matching** (future milestone per `README.md`).

---

## 12. Files and Components Likely to Require Changes

- **New**: `frontend/styles/theme.py` (centralized CSS, design tokens, card/badge helpers), `frontend/data/fetchers.py` (shared cached API fetchers).
- **Modified**:
  - `frontend/app.py` (load centralized CSS, `st.query_params` routing).
  - `frontend/api/client.py` (session-safe client creation).
  - `frontend/components/sidebar.py` (modern nav pills, compact help popover).
  - `frontend/components/charts.py` (bar label contrast fix, unified heights, token colors).
  - `frontend/views/market_overview.py`, `skills_intelligence.py`, `location_intelligence.py`, `job_explorer.py` (unified card wrappers, integrated job-card action button, CSV downloads).
  - `tests/test_frontend_*.py` (updated assertions + `AppTest` coverage).

---

## 13. Risks and Technical Considerations

- **Streamlit CSS Fragility**: Streamlit upgrades frequently alter `data-testid` DOM wrappers. Relying less on deep CSS selector hacks and more on native Streamlit containers (`st.container(border=True)`) reduces upgrade breakage.
- **Cross-Browser `:has()` Support**: `label:has(input:checked)` works in modern Chromium/Firefox/Safari, but native `st.button` / `st.page_link` (or Streamlit multipage `st.navigation`) is more robust than styling `st.radio`.
- **Caching & Concurrency**: Moving to `ThreadPoolExecutor` for parallel API calls requires care because Streamlit's `@st.cache_data` and `st.session_state` must only be accessed on the main script thread (worker threads should call `client.*` methods directly, not `st.*`).
- **No Unintended Backend Coupling**: All redesign work should preserve the strict `Streamlit -> FastAPI -> SQLAlchemy -> PostgreSQL` boundary and keep backend contracts intact unless explicitly scoped.
