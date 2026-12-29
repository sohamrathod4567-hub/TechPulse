"""Tests that jobs not seen for 30 days are hidden from every list and count."""

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from techpulse.api.dependencies import get_db
from techpulse.api.main import JOB_VISIBLE_DAYS, app
from techpulse.database.models import Base, Job, JobSkill, Skill

# Far in the past, so these tests also prove that the window follows the latest
# collection and not today's date.
LATEST = datetime(2020, 6, 30, 9, 0, tzinfo=timezone.utc)


class TestRecentlySeenJobs(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

        def override_get_db():
            with self.Session() as db:
                yield db

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        app.dependency_overrides.clear()
        self.engine.dispose()

    def _add_jobs(self) -> None:
        """Add one current job, one exactly on the limit, and one just past it."""
        limit = LATEST - timedelta(days=JOB_VISIBLE_DAYS)
        rows = [
            ("current", LATEST, ["Python"]),
            ("on-limit", limit, ["Python"]),
            # Python here too, so its count would be 3 if this job leaked in.
            ("old", limit - timedelta(seconds=1), ["Python", "Cobol"]),
        ]
        with self.Session() as db:
            skills = {
                name: Skill(name=name, category=category)
                for name, category in (("Python", "Languages"), ("Cobol", "Legacy"))
            }
            db.add_all(skills.values())
            for slug, seen, names in rows:
                job = Job(
                    slug=slug, title=f"{slug} title", company_name=f"{slug} company",
                    description="d", location=f"{slug} city", remote=slug == "old",
                    url="https://example.com", tags=[], job_types=[], updated_at=seen,
                )
                db.add(job)
                db.flush()
                db.add_all(JobSkill(job_id=job.id, skill_id=skills[n].id) for n in names)
            db.commit()

    def _get(self, path: str) -> dict:
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_job_list_hides_old_jobs_even_when_searched(self) -> None:
        self._add_jobs()
        data = self._get("/jobs")
        self.assertEqual(data["total"], 2)
        self.assertEqual({j["slug"] for j in data["jobs"]}, {"current", "on-limit"})
        self.assertEqual(self._get("/jobs?title=old")["total"], 0)

    def test_hidden_job_is_still_available_by_id(self) -> None:
        self._add_jobs()
        with self.Session() as db:
            job_id = db.query(Job.id).filter_by(slug="old").scalar()
        self.assertEqual(self._get(f"/jobs/{job_id}")["slug"], "old")

    def test_job_analytics_ignore_old_jobs(self) -> None:
        self._add_jobs()
        overview = self._get("/analytics/overview")
        self.assertEqual(
            (overview["total_jobs"], overview["remote_jobs"], overview["unique_companies"]),
            (2, 0, 2),
        )
        self.assertEqual(self._get("/analytics/remote-distribution")["total_jobs"], 2)
        for path, total, rows in (
            ("top-titles", "total_titles", "titles"),
            ("top-companies", "total_companies", "companies"),
            ("locations", "total_locations", "locations"),
        ):
            with self.subTest(path=path):
                data = self._get(f"/analytics/{path}")
                self.assertEqual(data[total], 2)
                self.assertEqual(len(data[rows]), 2)

    def test_skill_analytics_ignore_old_jobs(self) -> None:
        self._add_jobs()
        skills = self._get("/analytics/top-skills")
        self.assertEqual(skills["total_skills"], 1)
        self.assertEqual([(s["skill"], s["job_count"]) for s in skills["skills"]], [("Python", 2)])
        categories = self._get("/analytics/skill-categories")
        self.assertEqual(categories["total_categories"], 1)
        self.assertEqual([c["unique_jobs"] for c in categories["categories"]], [2])
        by_location = self._get("/analytics/skills-by-location?location=old city")
        self.assertEqual((by_location["total_skills"], by_location["skills"]), (0, []))

    def test_resume_demand_ignores_old_jobs(self) -> None:
        self._add_jobs()
        response = self.client.post("/resume/extract-text", json={"text": "Python developer"})
        self.assertEqual(response.status_code, 200)
        demand = {s["skill"]: s["market_job_count"] for s in response.json()["skills"]}
        self.assertEqual(demand, {"Python": 2})

    def test_empty_database(self) -> None:
        self.assertEqual(self._get("/jobs")["total"], 0)
        self.assertEqual(self._get("/analytics/overview")["total_jobs"], 0)


if __name__ == "__main__":
    unittest.main()
