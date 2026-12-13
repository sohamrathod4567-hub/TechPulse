# TechPulse Design System (`.stitch/DESIGN.md`)

**Vibe:** Modern, minimal, high-clarity enterprise analytics inspired by Linear and Vercel.
**Frontend Framework:** Streamlit (Python) with Plotly interactive visualizations.

---

## 1. Color Palette

| Role | Token | Hex | Usage |
| :--- | :--- | :--- | :--- |
| App Canvas | `BG_APP` | `#F8FAFC` | Main page background |
| Elevated Surface | `BG_CARD` | `#FFFFFF` | Cards, sidebar, chart surfaces |
| Subtle Surface | `BG_SUBTLE` | `#F1F5F9` | Hover states, subtle badges, icon wells |
| Primary Ink | `TEXT_PRIMARY` | `#0F172A` | Headings, KPI values, active labels |
| Secondary Ink | `TEXT_SECONDARY` | `#64748B` | Subtitles, metadata, muted labels |
| Hairline Border | `BORDER_DEFAULT` | `#E2E8F0` | Card borders, dividers |
| Strong Border | `BORDER_STRONG` | `#CBD5E1` | Hover borders, secondary buttons |
| Primary Accent | `ACCENT_PRIMARY` | `#2563EB` | Primary CTAs, active nav, primary chart series |
| Secondary Data | `ACCENT_SECONDARY` | `#0EA5E9` | Secondary chart series |
| Success | `SUCCESS` | `#16A34A` | Live API connection dot |
| Warning | `WARNING` | `#D97706` | Empty/partial state notices |
| Danger | `DANGER` | `#EF4444` | Offline/error states |

---

## 2. Typography

- **Font Family:** `"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif`
- **KPI Numerals:** `1.9rem`, `font-weight: 700`, `font-variant-numeric: tabular-nums`, `letter-spacing: -0.025em`
- **Page Title:** `1.65rem`, `font-weight: 700`, `letter-spacing: -0.03em`
- **Section Title:** `1.0rem`, `font-weight: 600`, `letter-spacing: -0.015em`
- **Micro Labels:** `0.72rem`, `font-weight: 600`, `text-transform: uppercase`, `letter-spacing: 0.06em`

---

## 3. Elevation & Borders

- **Minimal Flat Surfaces:** `1px solid #E2E8F0` hairline borders with ultra-subtle shadow (`0 1px 2px rgba(15, 23, 42, 0.03)`).
- **No Heavy Colored Stripes:** KPI cards use clean uniform hairline borders rather than multi-colored top bars.
- **Border Radii:** `8px` (`RADIUS_MD`) for inputs/buttons, `10px` (`RADIUS_LG`) for KPI/info cards, `12px` (`RADIUS_XL`) for chart/table containers, `999px` (`RADIUS_PILL`) for status badges.

---

## 4. Streamlit Component Patterns

- **Sidebar (`frontend/components/sidebar.py`):** Minimal SVG pulse mark + `TechPulse` wordmark, grouped `Analytics` & `Discovery` nav buttons (`type="primary"` for active), minimal dot-status footer.
- **Page Header (`render_page_header`):** Title, concise 1-line subtitle, and right-aligned `Refresh Data` button.
- **KPI Strip (`render_kpi_card`):** Equal-height (`114px`) white cards with subtle slate icon well, tabular numeral, and muted sublabel.
- **Chart Cards (`render_chart_card`):** Unified `st.container(border=True)` wrapping section header and Plotly chart (`griddash="dot"`, `#F1F5F9` gridlines, `#334155` outside bar labels).
- **Filter Panels (`render_filter_panel`) & Tables (`render_data_table`):** Bordered container with clean inputs and `width="stretch"` dataframes.
