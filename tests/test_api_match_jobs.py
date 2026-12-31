"""Tests for POST /resume/match-jobs."""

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
from techpulse.api.main import SKILL_GAP_JOBS, app
from techpulse.database.models import Base, Job, JobSkill, Skill

NOW = datetime(2026, 12, 30, 9, 0, tzinfo=timezone.utc)


class TestMatchJobs(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.skills: dict[str, int] = {}

        def override_get_db():
            with self.Session() as db:
                yield db

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self.client.close()
        app.dependency_overrides.clear()
        self.engine.dispose()

    def _add_job(self, slug: str, skills: str, posted_days_ago: int = 0, seen_days_ago: int = 0,
                 location: str | None = "Berlin", remote: bool = False):
        with self.Session() as db:
            job = Job(
                slug=slug, title=slug, company_name="Acme", description="secret text",
                location=location, remote=remote, url="https://example.com", tags=[], job_types=[],
                created_at=NOW - timedelta(days=posted_days_ago),
                updated_at=NOW - timedelta(days=seen_days_ago),
            )
            db.add(job)
            db.flush()
            for name in skills.split():
                if name not in self.skills:
                    skill = Skill(name=name, category="Any")
                    db.add(skill)
                    db.flush()
                    self.skills[name] = skill.id
                db.add(JobSkill(job_id=job.id, skill_id=self.skills[name]))
            db.commit()

    def _match(self, *skills: str, **extra) -> dict:
        response = self.client.post("/resume/match-jobs", json={"skills": list(skills), **extra})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_ranks_by_coverage_but_prefers_more_evidence(self) -> None:
        self._add_job("one-of-one", "Python")
        self._add_job("two-of-four", "Python SQL Go Rust")
        self._add_job("four-of-five", "Python SQL AWS Docker Go")
        self._add_job("none", "Rust")
        self._add_job("no-skills", "")
        data = self._match("Python", "SQL", "AWS", "Docker")
        # Scores: 4/9, 2/8 and 1/5.
        self.assertEqual(
            [job["title"] for job in data["jobs"]], ["four-of-five", "two-of-four", "one-of-one"]
        )
        self.assertEqual(data["total_matches"], 3)

    def test_reports_matched_and_missing_skills(self) -> None:
        self._add_job("job", "SQL Python Go")
        job = self._match("Python", "SQL", " SQL ", "Unrelated")["jobs"][0]
        self.assertEqual(job["matched_skills"], ["Python", "SQL"])
        self.assertEqual(job["missing_skills"], ["Go"])
        self.assertNotIn("description", job)

    def test_equal_scores_are_newest_first(self) -> None:
        self._add_job("new", "Python Go", posted_days_ago=1)
        self._add_job("old", "Python Go", posted_days_ago=9)
        self.assertEqual([j["title"] for j in self._match("Python")["jobs"]], ["new", "old"])

    def test_hides_jobs_not_seen_recently(self) -> None:
        self._add_job("current", "Python Go")
        self._add_job("gone", "Python Rust", seen_days_ago=31)
        data = self._match("Python")
        self.assertEqual([j["title"] for j in data["jobs"]], ["current"])
        self.assertEqual(data["total_matches"], 1)
        self.assertEqual([g["skill"] for g in data["skill_gaps"]], ["Go"])

    def test_skill_gaps_do_not_depend_on_the_limit(self) -> None:
        self._add_job("a", "Python Go Rust")
        self._add_job("b", "Python Go")
        self._add_job("c", "Python Go")
        data = self._match("Python", limit=1)
        self.assertEqual(len(data["jobs"]), 1)
        self.assertEqual((data["total_matches"], data["compared_jobs"]), (3, 3))
        self.assertEqual(
            [(g["skill"], g["job_count"]) for g in data["skill_gaps"]], [("Go", 3), ("Rust", 1)]
        )

    def test_compares_only_the_best_jobs_for_gaps(self) -> None:
        for n in range(SKILL_GAP_JOBS):
            self._add_job(f"good-{n}", "Python SQL")
        self._add_job("weak", "Python Go Rust")
        data = self._match("Python", "SQL")
        self.assertEqual((data["compared_jobs"], data["skill_gaps"]), (SKILL_GAP_JOBS, []))

    def test_filters_apply_to_jobs_total_and_gaps(self) -> None:
        self._add_job("berlin", "Python Go")
        self._add_job("munich", "Python Rust", location="Munich")
        self._add_job("munich-remote", "Python Java", location="Munich", remote=True)
        self._add_job("nowhere", "Python SQL", location=None, remote=True)
        for filters, titles in (
            ({"location": " BERL "}, {"berlin"}),
            ({"location": "München"}, {"munich", "munich-remote"}),
            ({"location": "Munich", "remote": True}, {"munich-remote"}),
            ({"remote": True}, {"munich-remote", "nowhere"}),
            ({"remote": False}, {"berlin", "munich"}),
            ({"location": "  ", "remote": None}, {"berlin", "munich", "munich-remote", "nowhere"}),
            ({"location": "%"}, set()),
        ):
            with self.subTest(filters=filters):
                data = self._match("Python", **filters)
                self.assertEqual({j["title"] for j in data["jobs"]}, titles)
                self.assertEqual(data["total_matches"], len(titles))
                self.assertEqual(len(data["skill_gaps"]), len(titles))

    def test_job_list_also_understands_local_city_names(self) -> None:
        self._add_job("munich", "Python", location="Munich")
        self.assertEqual(self.client.get("/jobs", params={"location": "München"}).json()["total"], 1)

    def test_job_list_filters_by_every_given_skill(self) -> None:
        self._add_job("both", "Python SQL Go")
        self._add_job("python", "Python")
        self._add_job("gone", "Python SQL", seen_days_ago=31)
        self._add_job("none", "")
        for skills, titles in (
            (["Python"], {"both", "python"}),
            (["python", " SQL ", "SQL"], {"both"}),
            (["Python", "Rust"], set()),
            (["Pyth"], set()),
            ([""], {"both", "python", "none"}),
        ):
            with self.subTest(skills=skills):
                data = self.client.get("/jobs", params={"skill": skills}).json()
                self.assertEqual({j["title"] for j in data["jobs"]}, titles)
                self.assertEqual(data["total"], len(titles))
        self.assertEqual(self.client.get("/jobs?skill=" + "x" * 101).status_code, 422)
        self.assertEqual(self.client.get("/jobs", params={"skill": ["a"] * 21}).status_code, 422)

    def test_no_match_and_empty_database(self) -> None:
        empty = {"total_matches": 0, "jobs": [], "compared_jobs": 0, "skill_gaps": []}
        self.assertEqual(self._match("Python"), empty)
        self._add_job("other", "Rust")
        self.assertEqual(self._match("Python"), empty)

    def test_rejects_invalid_requests(self) -> None:
        for body in (
            {"skills": []}, {}, {"skills": ["a" * 101]}, {"skills": ["Python"] * 201},
            {"skills": ["Python"], "limit": 0}, {"skills": ["Python"], "limit": 51},
            {"skills": ["Python"], "location": "x" * 101},
        ):
            with self.subTest(body=str(body)[:50]):
                response = self.client.post("/resume/match-jobs", json=body)
                self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
