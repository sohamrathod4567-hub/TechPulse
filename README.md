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
   - Server-side search and filtering by Job Title, Company, Location, and Remote Work status (`All`, `Remote`, `Non-remote`).
   - Server-side pagination (20 listings per page) with **Previous** / **Next** controls.
   - Job detail inspection panel with full description, tags, job types, and validated original posting link.

## Available API Endpoints

- `GET /health` — Backend service health check.
- `GET /jobs` — Paginated and filtered job listings (`limit`, `offset`, `title`, `company`, `location`, `remote`).
- `GET /jobs/{job_id}` — Detailed record for a single job listing.
- `GET /analytics/overview` — Aggregate job, company, location, and remote counts.
- `GET /analytics/top-titles` — Most frequent job titles.
- `GET /analytics/top-companies` — Top hiring companies by posting volume.
- `GET /analytics/locations` — Top hiring locations by posting volume.
- `GET /analytics/remote-distribution` — Remote, non-remote, and unspecified job counts and percentages.
- `GET /analytics/top-skills` — Most in-demand canonical technical skills.
- `GET /analytics/skill-categories` — Skill counts, total associations, and unique jobs per category.
- `GET /analytics/skills-by-location` — Top demanded technical skills for a specific location.

## Local Setup

1. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Configure environment variables**:
   Ensure PostgreSQL is running and your database connection environment variables are configured in `.env`. Optionally override the frontend API URL with `TECHPULSE_API_URL` (defaults to `http://127.0.0.1:8000`).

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
.venv\Scripts\python.exe -m unittest discover tests
```

## Planned Future Enhancements

- Resume skill extraction
- Intelligent job matching

## Author

Soham Rathod
