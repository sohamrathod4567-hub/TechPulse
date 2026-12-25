"""
Unit tests for the GET /analytics/skill-categories API endpoint.

Tests skill category counts, association totals, unique job counts, descending sorting,
alphabetical tie-breaking, limit boundaries, empty database behavior, and regression invariance
using an isolated in-memory SQLite database.
"""

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Ensure src is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from techpulse.api.dependencies import get_db
from techpulse.api.main import app
from techpulse.database.models import Base, Job, JobSkill, Skill


class TestApiSkillCategoryAnalytics(unittest.TestCase):
    """Test suite for GET /analytics/skill-categories endpoint."""

    @classmethod
    def setUpClass(cls):
        """Set up an isolated in-memory SQLite test database with dependency overrides."""
        cls.test_engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )

        @event.listens_for(cls.test_engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        Base.metadata.create_all(bind=cls.test_engine)

        cls.TestingSessionLocal = sessionmaker(
            bind=cls.test_engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )

        def override_get_db():
            db = cls.TestingSessionLocal()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        """Clean up test engine and dependency overrides."""
        cls.client.close()
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=cls.test_engine)
        cls.test_engine.dispose()

    def setUp(self):
        """Clear junction and entity tables before each test."""
        with self.TestingSessionLocal() as session:
            session.query(JobSkill).delete()
            session.query(Skill).delete()
            session.query(Job).delete()
            session.commit()

    def _create_job(
        self,
        title: str = "Software Engineer",
        company_name: str = "TestCorp",
        slug: Optional[str] = None,
        remote: bool = False,
        location: str = "Berlin",
    ) -> Job:
        """Helper to create and persist a Job record."""
        slug_value = slug or f"test-job-{title.lower().replace(' ', '-')[:25]}-{id(object())}"
        job = Job(
            slug=slug_value,
            title=title,
            company_name=company_name,
            description=f"Description for {title}",
            location=location,
            remote=remote,
            url=f"https://example.com/jobs/{slug_value}",
            tags=["software"],
            job_types=["full-time"],
            created_at=datetime.now(timezone.utc),
            inserted_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        with self.TestingSessionLocal() as session:
            session.add(job)
            session.commit()
            session.refresh(job)
            return job

    def _create_skill(self, name: str, category: str) -> Skill:
        """Helper to create and persist a Skill record."""
        skill = Skill(name=name, category=category)
        with self.TestingSessionLocal() as session:
            session.add(skill)
            session.commit()
            session.refresh(skill)
            return skill

    def _create_association(self, job_id: int, skill_id: int) -> JobSkill:
        """Helper to create and persist a JobSkill junction association."""
        assoc = JobSkill(job_id=job_id, skill_id=skill_id)
        with self.TestingSessionLocal() as session:
            session.add(assoc)
            session.commit()
            session.refresh(assoc)
            return assoc

    def test_empty_database_returns_zeros(self):
        """Verify GET /analytics/skill-categories safely returns empty list and 0 total on empty database."""
        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 0)
        self.assertEqual(data["categories"], [])

    def test_correct_skill_count_association_and_unique_job_counts(self):
        """Verify accurate aggregation of skill_count, total_job_associations, and unique_jobs per category."""
        job1 = self._create_job(slug="job-1")
        job2 = self._create_job(slug="job-2")

        # Programming Languages: 2 skills (Python, Java)
        # Job 1 has Python and Java -> 2 associations, 1 unique job
        # Job 2 has Python -> 1 association, 1 unique job
        # Total: skill_count=2, total_associations=3, unique_jobs=2
        python = self._create_skill("Python", "Programming Languages")
        java = self._create_skill("Java", "Programming Languages")

        self._create_association(job1.id, python.id)
        self._create_association(job1.id, java.id)
        self._create_association(job2.id, python.id)

        # DevOps and Infrastructure: 1 skill (Docker) on Job 2
        # Total: skill_count=1, total_associations=1, unique_jobs=1
        docker = self._create_skill("Docker", "DevOps and Infrastructure")
        self._create_association(job2.id, docker.id)

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 2)
        self.assertEqual(len(data["categories"]), 2)

        prog_lang = data["categories"][0]
        self.assertEqual(prog_lang["category"], "Programming Languages")
        self.assertEqual(prog_lang["skill_count"], 2)
        self.assertEqual(prog_lang["total_job_associations"], 3)
        self.assertEqual(prog_lang["unique_jobs"], 2)

        devops = data["categories"][1]
        self.assertEqual(devops["category"], "DevOps and Infrastructure")
        self.assertEqual(devops["skill_count"], 1)
        self.assertEqual(devops["total_job_associations"], 1)
        self.assertEqual(devops["unique_jobs"], 1)

    def test_multiple_skills_from_same_category_on_one_job_count_as_one_unique_job(self):
        """Verify multiple skills in the same category on a single job count as 1 unique_job."""
        job = self._create_job(slug="job-multi-skill")

        pg = self._create_skill("PostgreSQL", "Databases")
        mysql = self._create_skill("MySQL", "Databases")
        redis = self._create_skill("Redis", "Databases")

        self._create_association(job.id, pg.id)
        self._create_association(job.id, mysql.id)
        self._create_association(job.id, redis.id)

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 1)
        db_cat = data["categories"][0]
        self.assertEqual(db_cat["category"], "Databases")
        self.assertEqual(db_cat["skill_count"], 3)
        self.assertEqual(db_cat["total_job_associations"], 3)
        self.assertEqual(db_cat["unique_jobs"], 1)

    def test_descending_unique_job_ordering(self):
        """Verify categories are ordered primarily by unique_jobs descending."""
        jobs = [self._create_job(slug=f"job-{i}") for i in range(5)]

        skill_cat_a = self._create_skill("SkillA", "CategoryA")  # 1 unique job
        skill_cat_b = self._create_skill("SkillB", "CategoryB")  # 3 unique jobs
        skill_cat_c = self._create_skill("SkillC", "CategoryC")  # 5 unique jobs
        skill_cat_d = self._create_skill("SkillD", "CategoryD")  # 2 unique jobs

        self._create_association(jobs[0].id, skill_cat_a.id)

        for j in jobs[:3]:
            self._create_association(j.id, skill_cat_b.id)

        for j in jobs:
            self._create_association(j.id, skill_cat_c.id)

        for j in jobs[:2]:
            self._create_association(j.id, skill_cat_d.id)

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        cat_names = [c["category"] for c in data["categories"]]
        unique_counts = [c["unique_jobs"] for c in data["categories"]]

        self.assertEqual(cat_names, ["CategoryC", "CategoryB", "CategoryD", "CategoryA"])
        self.assertEqual(unique_counts, [5, 3, 2, 1])

    def test_alphabetical_tie_breaking(self):
        """Verify categories with matching unique_jobs break ties alphabetically by category name."""
        job1 = self._create_job(slug="job-tie-1")
        job2 = self._create_job(slug="job-tie-2")

        # 3 categories with exactly 2 unique jobs each
        frontend_skill = self._create_skill("React", "Frontend")
        cloud_skill = self._create_skill("AWS", "Cloud")
        backend_skill = self._create_skill("FastAPI", "Backend")

        for s in [frontend_skill, cloud_skill, backend_skill]:
            self._create_association(job1.id, s.id)
            self._create_association(job2.id, s.id)

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        cat_names = [c["category"] for c in data["categories"]]
        self.assertEqual(cat_names, ["Backend", "Cloud", "Frontend"])

    def test_total_categories_independent_of_limit(self):
        """Verify total_categories reflects all populated categories regardless of limit."""
        jobs = [self._create_job(slug=f"job-lim-{i}") for i in range(6)]
        for i, j in enumerate(jobs):
            skill = self._create_skill(f"Skill-{i}", f"Category-{i}")
            self._create_association(j.id, skill.id)

        response = self.client.get("/analytics/skill-categories?limit=3")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 6)
        self.assertEqual(len(data["categories"]), 3)

    def test_exclusion_of_categories_without_associations(self):
        """Verify categories with skills in taxonomy but zero job associations are excluded."""
        job = self._create_job(slug="job-active-cat")
        active_skill = self._create_skill("Python", "Programming Languages")
        unused_skill = self._create_skill("PyTorch", "Data Science and AI")

        self._create_association(job.id, active_skill.id)
        # unused_skill has NO associations

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 1)
        self.assertEqual(len(data["categories"]), 1)
        self.assertEqual(data["categories"][0]["category"], "Programming Languages")

    def test_default_limit_is_10(self):
        """Verify default limit is 10 when query parameter is omitted."""
        jobs = [self._create_job(slug=f"job-def-{i}") for i in range(12)]
        for i, j in enumerate(jobs):
            skill = self._create_skill(f"Skill-{i}", f"Category-{i:02d}")
            self._create_association(j.id, skill.id)

        response = self.client.get("/analytics/skill-categories")
        self.assertEqual(response.status_code, 200)

        data = response.json()
        self.assertEqual(data["total_categories"], 12)
        self.assertEqual(len(data["categories"]), 10)

    def test_limit_boundaries_and_validations(self):
        """Verify limit query parameter constraints (minimum 1, maximum 50, type validation)."""
        job = self._create_job(slug="job-bnd-cat")
        skill = self._create_skill("Python", "Programming Languages")
        self._create_association(job.id, skill.id)

        # Valid boundaries: 1 and 50
        res_1 = self.client.get("/analytics/skill-categories?limit=1")
        self.assertEqual(res_1.status_code, 200)
        self.assertEqual(len(res_1.json()["categories"]), 1)

        res_50 = self.client.get("/analytics/skill-categories?limit=50")
        self.assertEqual(res_50.status_code, 200)

        # Invalid limits: < 1
        res_0 = self.client.get("/analytics/skill-categories?limit=0")
        self.assertEqual(res_0.status_code, 422)

        res_neg = self.client.get("/analytics/skill-categories?limit=-5")
        self.assertEqual(res_neg.status_code, 422)

        # Invalid limits: > 50
        res_51 = self.client.get("/analytics/skill-categories?limit=51")
        self.assertEqual(res_51.status_code, 422)

        res_100 = self.client.get("/analytics/skill-categories?limit=100")
        self.assertEqual(res_100.status_code, 422)

        # Non-integer limit
        res_abc = self.client.get("/analytics/skill-categories?limit=abc")
        self.assertEqual(res_abc.status_code, 422)

    def test_regression_other_analytics_endpoints(self):
        """Verify other analytics endpoints continue to operate without regression."""
        job = self._create_job(
            title="Full Stack Engineer",
            company_name="Google",
            slug="job-reg-cat",
            remote=True,
            location="Berlin",
        )
        skill = self._create_skill("Python", "Programming Languages")
        self._create_association(job.id, skill.id)

        # 1. Overview
        res_overview = self.client.get("/analytics/overview")
        self.assertEqual(res_overview.status_code, 200)
        self.assertEqual(res_overview.json()["total_jobs"], 1)

        # 2. Top titles
        res_titles = self.client.get("/analytics/top-titles")
        self.assertEqual(res_titles.status_code, 200)
        self.assertEqual(res_titles.json()["total_titles"], 1)

        # 3. Top companies
        res_companies = self.client.get("/analytics/top-companies")
        self.assertEqual(res_companies.status_code, 200)
        self.assertEqual(res_companies.json()["total_companies"], 1)

        # 4. Locations
        res_locations = self.client.get("/analytics/locations")
        self.assertEqual(res_locations.status_code, 200)
        self.assertEqual(res_locations.json()["total_locations"], 1)

        # 5. Remote distribution
        res_remote = self.client.get("/analytics/remote-distribution")
        self.assertEqual(res_remote.status_code, 200)
        self.assertEqual(res_remote.json()["total_jobs"], 1)

        # 6. Top skills
        res_skills = self.client.get("/analytics/top-skills")
        self.assertEqual(res_skills.status_code, 200)
        self.assertEqual(res_skills.json()["total_skills"], 1)


if __name__ == "__main__":
    unittest.main()
