# TechPulse

**Technology Job Market Intelligence Platform**

## Overview

TechPulse is a data-driven platform that collects, cleans, stores, and analyzes technology job postings. It extracts canonical technical skills from job descriptions, aggregates market trends by role, company, location, and remote status, and presents the results in an interactive web dashboard.

## Architecture

```text
Job Collection -> ETL Pipeline -> PostgreSQL -> FastAPI REST API -> Streamlit Dashboard
```

- **ETL & Skill Extraction**: Normalizes raw job listings, populates PostgreSQL via SQLAlchemy ORM, and extracts canonical technical skills from job descriptions.
- **FastAPI Backend (`src/techpulse/api/`)**: Exposes typed REST endpoints with Pydantic response schemas and SQLAlchemy queries.
- **Streamlit Frontend (`frontend/`)**: Communicates exclusively with FastAPI over HTTP via `TechPulseClient` (no direct database connections).

## Technology Stack

- **Language**: Python
- **Backend**: FastAPI, Uvicorn, Pydantic
- **Database & ORM**: PostgreSQL, SQLAlchemy, psycopg
- **Frontend & Visualization**: Streamlit, Plotly
- **Data Processing**: Pandas, Requests
- **Testing**: `unittest` (standard library)

## Dashboard Sections

The Streamlit UI features a floating oval glass top navigation bar, dual Light / Obsidian Dark themes with a radial spill theme toggle, and a responsive layout for desktop, tablet, and mobile viewports:

1. **Market Overview** (`frontend/views/market_overview.py`)
   - KPI cards for Total Jobs, Remote Jobs (with percentage), Companies, and Locations.
   - Interactive horizontal bar charts for Top 10 Job Titles and Top 10 Hiring Companies.
   - Interactive donut chart for Remote vs. On-Site / Hybrid distribution.
   - At-a-Glance Market Summary and cache-invalidating **Refresh Data** control.
2. **Skills Intelligence** (`frontend/views/skills_intelligence.py`)
   - KPI cards for Total Active Skills, Total Skill Categories, and Total Job-Skill Associations.
   - Top 15 Most Demanded Skills bar chart, Category Coverage chart, and Skills by Category grouped breakdown.
   - Filterable Skills Data Table (`Skill`, `Category`, `Jobs Requiring Skill`).
3. **Location Intelligence** (`frontend/views/location_intelligence.py`)
   - Location Overview KPIs and Top 10 Hiring Locations chart.
   - Searchable Location Explorer showing active skills, top 10 skills chart, and skill table per city.
   - Side-by-side Location Comparison highlighting shared skills, exclusive skills, and grouped demand charts.
4. **Job Explorer** (`frontend/views/job_explorer.py`)
   - Split-Pane Master–Detail layout for browsing listings alongside full job details.
   - Server-side search and filtering by Job Title, Company, Location, Remote Work status (`All`, `Remote`, `Non-remote`), and Skills (jobs must ask for all chosen skills).
   - Clicking a bar for a skill, company, job title, or location on the other pages opens the matching jobs here. Title, company, and location match part of a name, so the list can be longer than the bar's count.
   - Server-side pagination (20 listings per page) with **Previous** / **Next** controls.
   - Job detail inspection panel with full description, tags, job types, and validated original posting link.
5. **Resume Skills** (`frontend/views/resume_analyzer.py`)
   - Extracts skills from a PDF, DOCX, TXT, or Markdown resume (up to 5 MB) or pasted text, with market demand for each skill.
   - Shows the jobs that fit those skills best, which skills each job asks for that are missing, and the most common gaps. Matches can be filtered by location and remote work.
   - Resumes are not stored after processing.

## Available API Endpoints

- `GET /health` — Backend service health check verifying PostgreSQL connectivity (`200` healthy / `503` unavailable).
- `GET /jobs` — Paginated and filtered job listings (`limit`, `offset`, `title`, `company`, `location`, `remote`, and `skill`, which can be repeated).
- `GET /jobs/{job_id}` — Detailed record for a single job listing.
- `GET /analytics/overview` — Aggregate job, company, location, and remote counts.
- `GET /analytics/top-titles` — Most frequent job titles.
- `GET /analytics/top-companies` — Top hiring companies by posting volume.
- `GET /analytics/locations` — Top hiring locations by posting volume.
- `GET /analytics/remote-distribution` — Remote, non-remote, and unspecified job counts and percentages.
- `GET /analytics/top-skills` — Most in-demand canonical technical skills.
- `GET /analytics/skill-categories` — Skill counts, total associations, and unique jobs per category.
- `GET /analytics/skills-by-location` — Top demanded technical skills for a specific location.
- `POST /resume/extract` — Extract skills from an uploaded resume file.
- `POST /resume/extract-text` — Extract skills from pasted resume text.
- `POST /resume/match-jobs` — Rank jobs by how many of the skills they ask for are in a given list.

## Local Setup

1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install --only-binary :all: -r requirements.txt
   ```
3. **Configure environment variables**:
   Ensure PostgreSQL is running, then copy `.env.example` to `.env` and fill in your local credentials:
   ```powershell
   Copy-Item .env.example .env
   ```

### Environment Variables

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `DB_USER` | Yes | `postgres` | PostgreSQL username |
| `DB_PASSWORD` | Yes | — | PostgreSQL password |
| `DB_HOST` | Yes | `127.0.0.1` | PostgreSQL host |
| `DB_PORT` | Yes | `5432` | PostgreSQL port |
| `DB_NAME` | Yes | `techpulse` | PostgreSQL database name |
| `ARBEITNOW_API_URL` | No | `https://www.arbeitnow.com/api/job-board-api` | Arbeitnow API endpoint override |
| `ARBEITNOW_MAX_PAGES` | No | `50` | Safety limit on API pages per run. Collection stops at the last page, which is usually well before this |
| `REQUEST_TIMEOUT` | No | `15` | HTTP timeout (seconds) for ETL requests |
| `BACKUP_COPY_DIR` | No | — | Folder that gets a second copy of each backup |
| `PG_BIN` | No | — | PostgreSQL `bin` folder, if `pg_dump` is not found automatically |
| `TECHPULSE_API_URL` | No | `http://127.0.0.1:8000` | FastAPI base URL for the Streamlit client |

## Database Initialization & ETL Pipeline

Initialize the PostgreSQL schema:
```powershell
$env:PYTHONPATH='src'
.venv\Scripts\python.exe -m techpulse.database.init_db
```

Run the end-to-end ETL pipeline (fetch, clean, load, and extract skills):
```powershell
$env:PYTHONPATH='src'
.venv\Scripts\python.exe -m techpulse.etl.run_pipeline
```

To collect jobs automatically every day (09:00 by default) on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1              # add -Time 18:30 to change the time
powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1 -Remove      # stop it
```

If the computer is off or asleep at that time, the run starts once it is back on. Results are written to `data/logs/daily_collect.log`. Each successful run also backs up the database to `data/backups/`, keeping the newest 14.

To back up by hand and prove that the backup can be restored:
```powershell
$env:PYTHONPATH='src'
.venv\Scripts\python.exe -m techpulse.database.backup --verify
```

See [docs/runbook.md](docs/runbook.md) for restoring data, undoing a release, and other recovery steps.

Optional pipeline flags:
- `--input-raw-csv <path>` — Load from a local raw CSV instead of fetching from the API.
- `--max-pages <n>` — Limit how many API pages are collected.
- `--conflict-strategy <update|skip>` — Control duplicate handling during database load.
- `--no-filter-non-tech` — Disable filtering out non-technical job postings.
- `--no-dedup-content` — Disable content-based deduplication.
- `--skip-backfill` — Skip skill extraction backfill for existing jobs.

After changing cleaning rules, preview their effect on stored jobs (add `--apply` to write):
```powershell
$env:PYTHONPATH='src'
.venv\Scripts\python.exe -m techpulse.etl.repair_jobs
```

## Running the Application

### 1. Start the FastAPI Backend
```powershell
$env:PYTHONPATH='src'
.venv\Scripts\python.exe -m uvicorn techpulse.api.main:app --host 127.0.0.1 --port 8000
```

### 2. Start the Streamlit Frontend
In a separate terminal:
```powershell
$env:PYTHONPATH='src;.'
.venv\Scripts\streamlit.exe run frontend/app.py --server.port 8501
```

### 3. Open in Browser
- **Dashboard UI**: `http://localhost:8501`
- **Backend API**: `http://127.0.0.1:8000`
- **Swagger API Docs**: `http://127.0.0.1:8000/docs`

## Running Tests

Run the complete automated test suite using Python's `unittest` runner:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests
```

Lint the code and check the dependencies for known vulnerabilities, as CI does:

```powershell
pip install -r requirements-dev.txt
ruff check .
pip-audit -r requirements.txt --no-deps
```

## Planned Future Enhancements

- Intelligent job matching
- Closing jobs that are no longer listed

## Author

Soham Rathod
