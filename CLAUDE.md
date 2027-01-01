# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this is

TechPulse is a tech job-market dashboard. It collects postings from the Arbeitnow API, cleans them, stores them in PostgreSQL, extracts skills with regexes, and shows analytics in Streamlit.

```text
Arbeitnow API -> raw CSV -> cleaned CSV -> PostgreSQL -> FastAPI -> Streamlit
                 (etl/job_collector, data_cleaner, db_loader, skill_backfill)
```

## Commands (PowerShell, from the repo root)

```powershell
# Tests: unittest, not pytest. tests.test_db_loader writes to the database in .env.
.venv\Scripts\python.exe -m unittest discover -s tests
.venv\Scripts\python.exe -m unittest tests.test_api_jobs        # one module

# Create missing tables (does not alter existing ones)
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m techpulse.database.init_db

# Full ETL: calls the live API and writes to the database in .env
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m techpulse.etl.run_pipeline

# Schedule the ETL daily with Windows Task Scheduler (-Time 18:30, or -Remove to stop)
powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1

# Back up the database and test-restore it into a temporary one (needs CREATEDB)
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m techpulse.database.backup --verify

# Re-apply cleaning rules to stored jobs (report only; --apply writes, --remove-non-tech deletes)
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m techpulse.etl.repair_jobs

# Re-extract skills only (run after changing the taxonomy)
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m techpulse.etl.skill_backfill

# API on :8000 (Swagger at /docs)
$env:PYTHONPATH='src'; .venv\Scripts\python.exe -m uvicorn techpulse.api.main:app --port 8000

# Dashboard on :8501 (needs the API running)
$env:PYTHONPATH='src;.'; .venv\Scripts\streamlit.exe run frontend/app.py --server.port 8501
```

CI (`.github/workflows/ci.yml`) runs `ruff check .`, `pip-audit`, a syntax check and the unit tests on Python 3.12. Ruff and pip-audit are pinned in `requirements-dev.txt`. `requirements.txt` lists every installed package, including indirect ones: after changing a dependency, update it from `pip freeze` (without the dev tools).

Configuration comes from `.env` (see `.env.example`). Never print or commit it.

## Layout

| Path | Role |
| --- | --- |
| `src/techpulse/api/main.py` | All FastAPI routes; response models are in `schemas.py` |
| `src/techpulse/api/dependencies.py` | `get_db` session dependency; tests override it |
| `src/techpulse/database/models.py` | `Job`, `Skill`, `JobSkill` (SQLAlchemy 2.x) |
| `src/techpulse/database/backup.py` | Backup, test restore, and restore into a new database |
| `src/techpulse/etl/skill_extractor.py` | `SKILL_TAXONOMY`: 76 skills in 10 categories, plus `extract_skills()` |
| `src/techpulse/etl/location_normalizer.py` | Merges spellings of a place; add new ones to `_CITY_ALIASES` |
| `src/techpulse/etl/run_pipeline.py` | Runs the four ETL stages |
| `src/techpulse/matching/` | Resume parsing (PDF, DOCX, TXT, MD) and skill analysis |
| `frontend/app.py` | Page config, health gate, page routing |
| `frontend/api/client.py` | `TechPulseClient`, the only route from UI to backend |
| `frontend/components/` | `charts.py` (Plotly), `ui.py` (cards, badges), `sidebar.py` (actually the top nav) |
| `frontend/styles/theme.py` | Design tokens, all CSS, and injected JS (about 3,500 lines) |
| `frontend/views/` | One module per page, each with a `render_*` entry point |

## Rules to keep

- **The frontend never touches the database.** New data goes: route and schema -> `TechPulseClient` method -> cached fetcher in the view.
- **Aggregate in SQL**, not Python. Escape user input in `ILIKE` with `_escape_like`.
- **Escape before rendering.** Job and resume text is untrusted. Use `html.escape` for anything passed to `st.markdown(..., unsafe_allow_html=True)`.
- **Use theme tokens** (`var(--tp-*)`, `get_theme_tokens()`) instead of hard-coded colours, and check both light and dark themes.
- **Show errors, not zeros.** Views catch `TechPulseAPIError` per section, so one failed call does not blank the page.
- **Do not log resume text or database credentials.** Resume content is not stored in the database.
- **Bound what a resume expands to.** New resume formats need limits on unpacked size and text length, like those in `resume_parser.py`.
- No emojis in the UI.

## Common changes

**Add a skill:** add a `SkillDefinition` to `SKILL_TAXONOMY`, with positive and false-positive tests. Update the hard-coded counts in `tests/test_skill_extractor.py` and `tests/test_skill_backfill.py`. If business roles often mention the skill, add it to `WEAK_TECH_SKILLS` in `data_cleaner.py`. Then run the backfill. Resume analysis uses the same extractor, so it changes too.

**Add a page:** create `frontend/views/<name>.py`, add it to `NAVIGATION_ITEMS` and the column list in `sidebar.py`, and route it in `app.py`. The nav CSS in `theme.py` and `tests/test_frontend_ui_foundation.py` depend on the nav items.

**Change a table:** there are no migrations. `init_db` only creates missing tables, so an existing database needs a manual `ALTER TABLE`. Back up first, and make changes that the old code can still read (add a column, move the data, drop the old one later), because undoing a commit does not undo the data.

## Gotchas

- API tests use in-memory SQLite. `tests/test_db_loader.py` has an integration class that runs against the real database in `.env`; its cleanup must list exact slugs, never a pattern. Other PostgreSQL-only behaviour (`ON CONFLICT`, `xmax`, JSONB) is not covered, so check it against a real database.
- Each page renders inside `page_slot()` in `app.py`, so content from the previous page cannot linger. The entrance script in `theme.py` looks for its `st-key-tp_page_` class.
- `clean_jobs()` leaves non-tech filtering and content deduplication **off** by default; `run_etl_pipeline()` turns them **on**.
- The backfill inserts new skills but does not update the category of existing ones.
- Jobs are never deleted, but every list and count hides those not seen for `JOB_VISIBLE_DAYS` (30) before the latest collection. New queries on jobs or skills must add `_recently_seen(db)` from `main.py`; `GET /jobs/{id}` is the only exception. The UI copy also says "30 days".
- `updated_at` means "last seen by a collection". Code that edits a job for another reason must keep its value, as `repair_jobs` does. Unseen is not proof of closed, so do not call jobs "active" or "live" in the UI.
- The database keeps only the normalized `location`. Original text is in `data/raw/*.csv` (manual runs) and `data/daily/raw/*.csv` (scheduled runs, kept 30 days).
- Backups named `techpulse_auto_*` are pruned to the newest 14. Name a backup you want to keep differently.
- Uploads over 1 MB are spooled to a temporary file by Starlette, so do not claim resumes never touch disk.
- `maxUploadSize` in `.streamlit/config.toml` must match `MAX_RESUME_BYTES`.
- To make a chart open Job Explorer: set `clickmode="event+select"`, put the full name first in `customdata`, pass `on_click` and a key containing `_link_chart` to `render_chart_card`, and call `open_jobs()` in the callback.
- View fetchers cache for 5 minutes with `st.cache_data`. "Refresh Data" clears that cache; it does not run the ETL.
- `theme.py` relies on Streamlit's internal `data-testid` attributes. Check the UI visually after upgrading Streamlit.
- `.stitch/DESIGN.md` and `docs/dashboard_ui_ux_audit.md` describe earlier versions of the UI. Trust `theme.py`.

See `docs/improvement_report.md` for known problems and priorities, and `docs/runbook.md` for recovery steps.
