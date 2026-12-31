"""
Unit tests for TechPulseClient POST and Resume Extraction methods
(frontend/api/client.py).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import requests
from requests.exceptions import ConnectionError as ReqConnectionError
from requests.exceptions import Timeout as ReqTimeout

from frontend.api.client import (
    APIConnectionError,
    APIResponseError,
    TechPulseClient,
)


class TestTechPulseClientResumeMethods(unittest.TestCase):
    """Test suite for TechPulseClient.post and resume extraction methods."""

    def setUp(self):
        self.client = TechPulseClient(base_url="http://testbackend:8000", timeout=2.0)

    def tearDown(self):
        self.client.close()

    def test_post_successful_json(self):
        """Verify successful POST request parses and returns JSON payload."""
        mock_response = MagicMock(spec=requests.Response)
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.json.return_value = {"total_skills_detected": 3}

        with patch.object(self.client._session, "post", return_value=mock_response) as mock_post:
            result = self.client.post("/resume/extract-text", json={"text": "Python SQL"})
            self.assertEqual(result, {"total_skills_detected": 3})
            mock_post.assert_called_once_with(
                "http://testbackend:8000/resume/extract-text",
                json={"text": "Python SQL"},
                files=None,
                timeout=2.0,
            )

    def test_post_connection_error_raises_api_connection_error(self):
        """Verify network ConnectionError on POST raises APIConnectionError."""
        with patch.object(
            self.client._session,
            "post",
            side_effect=ReqConnectionError("Connection refused"),
        ):
            with self.assertRaises(APIConnectionError) as ctx:
                self.client.post("/resume/extract-text", json={"text": "Python"})
            self.assertIn("Unable to connect to the TechPulse backend", str(ctx.exception))

    def test_post_timeout_raises_api_connection_error(self):
        """Verify Timeout on POST raises APIConnectionError with effective timeout."""
        with patch.object(
            self.client._session,
            "post",
            side_effect=ReqTimeout("Timed out"),
        ):
            with self.assertRaises(APIConnectionError) as ctx:
                self.client.post("/resume/extract-text", json={"text": "Python"}, timeout=15.0)
            self.assertIn("timed out after 15.0s", str(ctx.exception))

    def test_post_http_400_413_422_raise_api_response_error(self):
        """Verify HTTP 400, 413, and 422 responses raise APIResponseError with status and detail."""
        cases = [
            (400, {"detail": "Unsupported file type"}, "Unsupported file type"),
            (413, {"detail": "File exceeds 5 MB limit"}, "File exceeds 5 MB limit"),
            (
                422,
                {"detail": [{"loc": ["body", "text"], "msg": "String should have at least 1 character"}]},
                "String should have at least 1 character",
            ),
        ]
        for status_code, body, expected_msg in cases:
            mock_response = MagicMock(spec=requests.Response)
            mock_response.ok = False
            mock_response.status_code = status_code
            mock_response.reason = "Error"
            mock_response.json.return_value = body

            with patch.object(self.client._session, "post", return_value=mock_response):
                with self.assertRaises(APIResponseError) as ctx:
                    self.client.post("/resume/extract", files={"file": ("cv.txt", b"abc", "text/plain")})
                self.assertEqual(ctx.exception.status_code, status_code)
                self.assertIn(expected_msg, str(ctx.exception))

    def test_post_invalid_json_raises_api_response_error(self):
        """Verify invalid JSON payload from 2xx POST response raises APIResponseError."""
        mock_response = MagicMock(spec=requests.Response)
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("No JSON")

        with patch.object(self.client._session, "post", return_value=mock_response):
            with self.assertRaises(APIResponseError) as ctx:
                self.client.post("/resume/extract-text", json={"text": "Python"})
            self.assertEqual(ctx.exception.status_code, 200)
            self.assertIn("Invalid data received", str(ctx.exception))

    def test_extract_resume_skills_sends_multipart_file(self):
        """Verify extract_resume_skills posts multipart file to /resume/extract with >= 15s timeout."""
        expected_payload = {"source": "upload", "filename": "resume.pdf", "total_skills_detected": 4}
        with patch.object(self.client, "post", return_value=expected_payload) as mock_post:
            result = self.client.extract_resume_skills(
                filename="resume.pdf",
                content=b"%PDF-1.4 sample",
                content_type="application/pdf",
            )
            self.assertEqual(result, expected_payload)
            mock_post.assert_called_once_with(
                "/resume/extract",
                files={"file": ("resume.pdf", b"%PDF-1.4 sample", "application/pdf")},
                timeout=15.0,
            )

    def test_extract_resume_text_skills_sends_json_text(self):
        """Verify extract_resume_text_skills posts JSON text payload to /resume/extract-text."""
        expected_payload = {"source": "text", "filename": None, "total_skills_detected": 2}
        with patch.object(self.client, "post", return_value=expected_payload) as mock_post:
            result = self.client.extract_resume_text_skills("Experienced with Python and FastAPI")
            self.assertEqual(result, expected_payload)
            mock_post.assert_called_once_with(
                "/resume/extract-text",
                json={"text": "Experienced with Python and FastAPI"},
                timeout=15.0,
            )

    def test_match_jobs_sends_skill_names_and_filters(self):
        """Verify match_jobs posts skill names, the limit and the filters, and nothing else."""
        with patch.object(self.client, "post", return_value={"jobs": []}) as mock_post:
            result = self.client.match_jobs(["Python"], limit=20, location="Berlin", remote=True)
            self.assertEqual(result, {"jobs": []})
            mock_post.assert_called_once_with(
                "/resume/match-jobs",
                json={"skills": ["Python"], "limit": 20, "location": "Berlin", "remote": True},
            )


if __name__ == "__main__":
    unittest.main()
