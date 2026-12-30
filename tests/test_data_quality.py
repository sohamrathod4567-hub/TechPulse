"""
Regression tests for data-quality fixes: location names, twice-escaped HTML,
non-tech filtering, skill detection gaps, multi-page collection, and repair.
"""

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _path in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import pandas as pd
import requests
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from frontend.views.market_overview import format_last_updated
from techpulse.database.models import Base, Job
from techpulse.etl.data_cleaner import (
    _is_tech_or_relevant_job,
    clean_html_text,
    clean_residual_markup,
    normalize_locations,
)
from techpulse.etl.job_collector import JobCollector, _parse_max_pages
from techpulse.etl.location_normalizer import is_remote_location, normalize_location
from techpulse.etl.repair_jobs import repair_jobs
from techpulse.etl.skill_extractor import extract_skills


class TestLocationNormalizer(unittest.TestCase):
    def test_spellings_merge(self):
        cases = {
            "Zurich": [
                "Zurich HQ", "Zürich", "Zurich, Zürich, Switzerland", "Zürich, Switzerland",
                "Zürich, Zürich, Schweiz",
            ],
            "Munich": ["München, Bayern, Germany", "Munich Office", "🇩🇪 Munich (hybrid)"],
            "London": [
                "London, UK", "London (Shoreditch)", "London Office - Hybrid",
                "UK London, United Kingdom", "Battersea Power Station",
            ],
            "Paris": ["Paris La Défense", "Paris - La Défense", "Paris office", "Paris, France"],
            "Utrecht": ["Utrecht , Utrecht, Netherlands"],
            "'s-Hertogenbosch": ["Den Bosch ", "'s-Hertogenbosch, Noord-Brabant, Nederland"],
            "Remote": ["Remote", "Remote job", "Homeoffice", "Poste à distance", "Werken op afstand"],
            "Germany": ["Germany", "Remote - Germany", "Flexible - Germany", "Germany - Remote"],
            "Lesquin": ["LESQUIN, Hauts-de-France, France"],
            "Nordrhein-Westfalen": ["33100, Nordrhein-Westfalen, Deutschland"],
        }
        for expected, raws in cases.items():
            for raw in raws:
                with self.subTest(raw=raw):
                    self.assertEqual(normalize_location(raw), expected)

    def test_distinct_and_unusual_names_are_kept(self):
        for name in (
            "Issy-les-Moulineaux", "Neuilly-sur-Seine", "St. Gallen", "Biel/Bienne",
            "Saint-Denis", "Frankfurt am Main", "Garching bei München",
        ):
            with self.subTest(name=name):
                self.assertEqual(normalize_location(name), name)
        self.assertEqual(normalize_location("Dietikon, Zurich"), "Dietikon")
        for missing in (None, "", "  ", float("nan"), pd.NA):
            self.assertIsNone(normalize_location(missing))

    def test_normalizing_twice_changes_nothing(self):
        for raw in ("Zurich HQ", "Remote job", "Paris - La Défense", "Den Bosch"):
            once = normalize_location(raw)
            self.assertEqual(normalize_location(once), once)

    def test_remote_flag_only_for_untied_locations(self):
        for raw in ("Remote", "Homeoffice", "Remote - Germany"):
            self.assertTrue(is_remote_location(raw), raw)
        for raw in ("Remote – South England", "Berlin", "Berlin (remote possible)", None):
            self.assertFalse(is_remote_location(raw), raw)

    def test_dataframe_step(self):
        df = pd.DataFrame(
            {"location": ["Zurich HQ", "Homeoffice", None], "remote": [False, False, True]}
        )
        out = normalize_locations(df)
        self.assertEqual(out["location"].tolist()[:2], ["Zurich", "Remote"])
        self.assertTrue(pd.isna(out["location"].iloc[2]))
        self.assertEqual(out["remote"].tolist(), [False, True, True])


class TestResidualMarkup(unittest.TestCase):
    def test_double_escaped_html_is_cleaned(self):
        self.assertEqual(
            clean_html_text("<p>Go Above &amp;amp; Beyond:&amp;nbsp;now</p>"),
            "Go Above & Beyond: now",
        )
        self.assertEqual(
            clean_html_text("&lt;p&gt;Hello&lt;/p&gt;&lt;ul&gt;&lt;li&gt;One&lt;/li&gt;&lt;/ul&gt;"),
            "Hello\n\n• One",
        )

    def test_code_like_text_is_kept(self):
        for text in ("Use List<T> & generics", "AT&T; R&D", "a < b > c"):
            self.assertEqual(clean_residual_markup(text), text)


class TestTechFilter(unittest.TestCase):
    def test_non_tech_dropped_and_tech_kept(self):
        for title in ("Barista", "Finance Manager (m/w/d)", "Marketing Manager", "Head of Tax"):
            self.assertFalse(_is_tech_or_relevant_job(title, "Join our team."), title)
        for title in (
            "SAP ABAP-Entwickler:in", "Fachinformatiker Systemintegration (m/w/d)",
            "Senior UX Designer", "SPS-Programmierer", "Software Engineer",
            "Engineering Manager - Stock Trading App", "Senior Product Designer",
            "Technical Project Manager - Dach (m/f/d)", "Cybersecurity & Risk Consultant",
            "Administrateur système réseau", "Member of Technical Staff", "Business Analyst",
            "Technicien Support Informatique H/F", "Informationssicherheit - Junior",
        ):
            self.assertTrue(_is_tech_or_relevant_job(title, "Join our team."), title)

    def test_borderline_digital_roles_are_kept(self):
        """Judged relevant by the project owner; similar business roles stay out."""
        for title in (
            "Unit Lead (m/w/d) Digitale Produkte & Services",
            "Werkstudent:in digitales Produktmanagement (w/m/d)",
            "Senior Solutions Consultant (f/m/d)",
            "INTESCIA - Senior RevOps (H/F) - CDI",
            "Meewerk Stage Continuous Improvement (Power BI & Power Automate)",
        ):
            self.assertTrue(_is_tech_or_relevant_job(title, "Join our team."), title)
        for title in ("Senior Management Consultant", "Digital Media Sales", "Product Marketing Manager"):
            self.assertFalse(_is_tech_or_relevant_job(title, "Join our team."), title)

    def test_untitled_tech_needs_two_specific_skills(self):
        self.assertTrue(_is_tech_or_relevant_job("Member of Staff", "Python and Docker"))
        self.assertFalse(_is_tech_or_relevant_job("Member of Staff", "Python"))
        self.assertFalse(_is_tech_or_relevant_job("Account Lead", "Salesforce, Jira and Power BI"))


class TestSkillGaps(unittest.TestCase):
    def test_go_is_found_in_lists(self):
        for text in (
            "Languages: Go", "Skills\n- Go\n- Git", "• Go", "Kubernetes, Go et réseau",
            "knowledge of TS, Python, or Go, with", "testable code (mostly Go) that",
            "we mostly use Go, Postgres", "développement Go.",
        ):
            with self.subTest(text=text):
                self.assertIn("Go", extract_skills(text))

    def test_go_the_verb_is_ignored(self):
        for text in (
            "• Go-to-market: research", "bis zum Go-Live.", "• Go where coverage is thin",
            "• Go to market with partners", "Go/No-Go decision", "Go Above & Beyond",
        ):
            with self.subTest(text=text):
                self.assertNotIn("Go", extract_skills(text))

    def test_other_fixed_gaps(self):
        self.assertIn("Spring Boot", extract_skills("Spring, Hibernate"))
        self.assertIn("Swift", extract_skills("Swift, UIKit"))
        self.assertIn("Elasticsearch", extract_skills("ELK stack"))
        self.assertEqual(extract_skills("an elk in the forest"), [])
        self.assertEqual(extract_skills("spring, summer; tableau de bord; Tableau de bord"), [])

    def test_new_skills(self):
        text = "SAP, Jira, Figma, Rust, Ansible, Power BI, Tableau, Salesforce, GraphQL, Grafana"
        self.assertEqual(
            extract_skills(text),
            sorted(text.split(", ")),
        )


class TestMultiPageCollection(unittest.TestCase):
    def setUp(self):
        patcher = patch("techpulse.etl.job_collector.time.sleep")
        self.sleep = patcher.start()
        self.addCleanup(patcher.stop)

    @staticmethod
    def _jobs(*slugs):
        return [{"slug": slug} for slug in slugs]

    def test_collects_pages_and_drops_repeats(self):
        collector = JobCollector(max_pages=3)
        pages = [self._jobs("a", "b"), self._jobs("b", "c"), self._jobs("d")]
        with patch.object(collector, "fetch_jobs", side_effect=pages) as fetch:
            jobs = collector.fetch_all_jobs()
        self.assertEqual([j["slug"] for j in jobs], ["a", "b", "c", "d"])
        self.assertEqual([c.kwargs["page"] for c in fetch.call_args_list], [1, 2, 3])

    def test_stops_on_empty_page(self):
        collector = JobCollector(max_pages=9)
        with patch.object(collector, "fetch_jobs", side_effect=[self._jobs("a"), []]) as fetch:
            self.assertEqual(len(collector.fetch_all_jobs()), 1)
        self.assertEqual(fetch.call_count, 2)

    def test_warns_only_when_the_page_limit_cuts_collection_short(self):
        collector = JobCollector(max_pages=2)
        logger_name = "techpulse.etl.job_collector"
        with patch.object(collector, "fetch_jobs", side_effect=[self._jobs("a"), self._jobs("b")]):
            with self.assertLogs(logger_name, level="WARNING") as logs:
                self.assertEqual(len(collector.fetch_all_jobs()), 2)
        self.assertIn("limit of 2 pages", logs.output[0])
        with patch.object(collector, "fetch_jobs", side_effect=[self._jobs("a"), []]):
            with self.assertNoLogs(logger_name, level="WARNING"):
                collector.fetch_all_jobs()

    def test_temporary_error_is_retried(self):
        collector = JobCollector(max_pages=1)
        effects = [requests.exceptions.Timeout("slow"), self._jobs("a")]
        with patch.object(collector, "fetch_jobs", side_effect=effects):
            self.assertEqual(len(collector.fetch_all_jobs()), 1)

    def test_waits_longer_when_rate_limited(self):
        for header, expected in (
            ({}, 60), ({"Retry-After": "90"}, 90), ({"Retry-After": "0"}, 3),
            ({"Retry-After": "99999"}, 300), ({"Retry-After": "soon"}, 60),
        ):
            with self.subTest(header=header):
                self.sleep.reset_mock()
                refused = requests.exceptions.HTTPError(
                    response=MagicMock(status_code=429, headers=header)
                )
                collector = JobCollector(max_pages=1)
                with patch.object(collector, "fetch_jobs", side_effect=[refused, self._jobs("a")]):
                    self.assertEqual(len(collector.fetch_all_jobs()), 1)
                self.sleep.assert_called_once_with(expected)

    def test_later_failure_keeps_earlier_pages_but_first_failure_raises(self):
        not_found = requests.exceptions.HTTPError(response=MagicMock(status_code=404))
        collector = JobCollector(max_pages=3)
        with patch.object(
            collector, "fetch_jobs", side_effect=[self._jobs("a"), not_found]
        ) as fetch:
            self.assertEqual(len(collector.fetch_all_jobs()), 1)
        self.assertEqual(fetch.call_count, 2)  # 404 is permanent, so no retry
        with patch.object(collector, "fetch_jobs", side_effect=not_found):
            with self.assertRaises(requests.exceptions.HTTPError):
                collector.fetch_all_jobs()

    def test_parse_max_pages(self):
        self.assertEqual(_parse_max_pages("3"), 3)
        for bad in (None, "", "0", "-1", "many"):
            self.assertEqual(_parse_max_pages(bad), 50)


class TestRepairJobs(unittest.TestCase):
    COLLECTED = datetime(2026, 1, 2, tzinfo=timezone.utc)

    def setUp(self):
        self.engine = create_engine("sqlite:///:memory:")
        self.addCleanup(self.engine.dispose)
        Base.metadata.create_all(self.engine)
        with Session(self.engine) as session, session.begin():
            for slug, title, location in (
                ("dev", "Software Engineer", "Zurich HQ"),
                ("cafe", "Barista", "Homeoffice"),
            ):
                session.add(
                    Job(
                        slug=slug, title=title, company_name="A &amp; B", location=location,
                        description="Hi&nbsp;there", url="https://example.com", remote=False,
                        tags=[], job_types=[], updated_at=self.COLLECTED,
                    )
                )

    def _jobs(self):
        with Session(self.engine) as session:
            return {job.slug: job for job in session.scalars(select(Job))}

    def test_report_only_changes_nothing(self):
        report = repair_jobs(engine=self.engine, remove_non_tech=True)
        self.assertEqual((report.text_fixed, report.locations_fixed, report.removed), (2, 2, 0))
        self.assertEqual(self._jobs()["dev"].location, "Zurich HQ")

    def test_apply_cleans_but_only_deletes_when_asked(self):
        repair_jobs(engine=self.engine, apply=True)
        jobs = self._jobs()
        self.assertEqual(set(jobs), {"dev", "cafe"})
        self.assertEqual(
            (jobs["dev"].location, jobs["dev"].description, jobs["dev"].company_name),
            ("Zurich", "Hi there", "A & B"),
        )
        self.assertTrue(jobs["cafe"].remote)
        self.assertEqual(jobs["dev"].updated_at.replace(tzinfo=timezone.utc), self.COLLECTED)

        report = repair_jobs(engine=self.engine, apply=True, remove_non_tech=True)
        self.assertEqual((report.text_fixed, report.removed), (0, 1))
        self.assertEqual(set(self._jobs()), {"dev"})


class TestLastUpdatedLabel(unittest.TestCase):
    def test_format(self):
        self.assertEqual(format_last_updated("2026-12-05T18:25:18Z"), "5 Dec 2026")
        for bad in (None, "", "not a date", 5):
            self.assertIsNone(format_last_updated(bad))


if __name__ == "__main__":
    unittest.main()
