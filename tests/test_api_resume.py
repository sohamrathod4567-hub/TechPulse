"""
Unit tests for stateless resume extraction API endpoints (`POST /resume/extract`
and `POST /resume/extract-text`).
"""

from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import docx
from fastapi.testclient import TestClient

from techpulse.api.dependencies import get_db
from techpulse.api.main import app
from techpulse.matching.resume_parser import MAX_RESUME_BYTES


def _make_docx_bytes(text: str) -> bytes:
    document = docx.Document()
    document.add_paragraph(text)
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


class TestApiResumeEndpoints(unittest.TestCase):
    """Test suite for /resume/extract and /resume/extract-text endpoints."""

    def setUp(self):
        self.mock_db = MagicMock()
        self.mock_db.execute.return_value.all.return_value = []

        def override_get_db():
            yield self.mock_db

        app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        app.dependency_overrides.clear()

    def test_extract_upload_txt_success(self):
        content = (
            b"Senior Software Engineer experienced with Python, FastAPI, PostgreSQL, "
            b"Docker, and AWS cloud deployments."
        )
        self.mock_db.execute.return_value.all.return_value = [
            ("Python", 42),
            ("AWS", 30),
        ]

        response = self.client.post(
            "/resume/extract",
            files={"file": ("my_resume.txt", content, "text/plain")},
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["source"], "upload")
        self.assertEqual(payload["filename"], "my_resume.txt")
        self.assertGreaterEqual(payload["total_skills_detected"], 5)
        skill_map = {s["skill"]: s["market_job_count"] for s in payload["skills"]}
        self.assertEqual(skill_map["Python"], 42)
        self.assertEqual(skill_map["AWS"], 30)
        self.assertEqual(skill_map["FastAPI"], 0)
        self.assertEqual(payload["skills"][0]["skill"], "Python")

    def test_extract_upload_docx_success(self):
        docx_bytes = _make_docx_bytes(
            "Backend Developer skilled in Python, Django, PostgreSQL, and Kubernetes."
        )
        response = self.client.post(
            "/resume/extract",
            files={
                "file": (
                    "cv.docx",
                    docx_bytes,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["source"], "upload")
        self.assertEqual(payload["filename"], "cv.docx")
        detected = {s["skill"] for s in payload["skills"]}
        self.assertTrue({"Python", "Django", "PostgreSQL", "Kubernetes"}.issubset(detected))

    def test_extract_upload_oversized_returns_413(self):
        oversized = b"a" * (MAX_RESUME_BYTES + 1)
        response = self.client.post(
            "/resume/extract",
            files={"file": ("huge.txt", oversized, "text/plain")},
        )
        self.assertEqual(response.status_code, 413)

    def test_extract_upload_unsupported_extension_returns_400(self):
        response = self.client.post(
            "/resume/extract",
            files={"file": ("photo.png", b"\x89PNG\r\n\x1a\n", "image/png")},
        )
        self.assertEqual(response.status_code, 400)

    def test_extract_upload_corrupted_pdf_returns_400(self):
        response = self.client.post(
            "/resume/extract",
            files={"file": ("broken.pdf", b"not actually a pdf", "application/pdf")},
        )
        self.assertEqual(response.status_code, 400)

    def test_extract_upload_empty_file_returns_422(self):
        response = self.client.post(
            "/resume/extract",
            files={"file": ("empty.txt", b"", "text/plain")},
        )
        self.assertEqual(response.status_code, 422)

    def test_extract_text_success_and_market_demand_attachment(self):
        self.mock_db.execute.return_value.all.return_value = [
            ("SQL", 12),
            ("Python", 88),
        ]
        response = self.client.post(
            "/resume/extract-text",
            json={
                "text": (
                    "Data Engineer with strong experience in Python, SQL, Apache Airflow, "
                    "and Docker across production pipelines."
                )
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["source"], "text")
        self.assertIsNone(payload["filename"])
        self.assertEqual(payload["skills"][0]["skill"], "Python")
        self.assertEqual(payload["skills"][0]["market_job_count"], 88)
        self.assertEqual(payload["skills"][1]["skill"], "SQL")
        self.assertEqual(payload["skills"][1]["market_job_count"], 12)

    def test_extract_text_whitespace_only_returns_422(self):
        response = self.client.post(
            "/resume/extract-text",
            json={"text": "   \n\t  "},
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
