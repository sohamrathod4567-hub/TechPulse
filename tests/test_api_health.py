"""
Unit tests for the TechPulse API health endpoint.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# Ensure src is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from techpulse.api.dependencies import get_db
from techpulse.api.main import app


class TestHealthEndpoint(unittest.TestCase):
    """Test suite for GET /health endpoint."""

    @classmethod
    def setUpClass(cls):
        """Initialize FastAPI TestClient."""
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        """Close FastAPI TestClient."""
        cls.client.close()

    def setUp(self):
        """Save existing get_db override and install a healthy mock session."""
        self._has_prev_override = get_db in app.dependency_overrides
        self._prev_override = app.dependency_overrides.get(get_db)
        self.mock_db = MagicMock()
        app.dependency_overrides[get_db] = lambda: self.mock_db

    def tearDown(self):
        """Restore previous get_db dependency override."""
        if self._has_prev_override:
            app.dependency_overrides[get_db] = self._prev_override
        else:
            app.dependency_overrides.pop(get_db, None)

    def test_health_check_status_code(self):
        """Verify that GET /health returns HTTP 200 OK."""
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_health_check_payload(self):
        """Verify that GET /health returns the exact expected JSON response."""
        response = self.client.get("/health")
        expected_payload = {
            "status": "healthy",
            "application": "TechPulse API",
        }
        self.assertEqual(response.json(), expected_payload)

    def test_health_check_content_type(self):
        """Verify that response header has application/json content type."""
        response = self.client.get("/health")
        self.assertIn("application/json", response.headers.get("content-type", ""))

    def test_health_check_returns_503_when_db_unavailable(self):
        """Verify that GET /health returns HTTP 503 when database connectivity fails."""
        self.mock_db.execute.side_effect = OperationalError(
            "SELECT 1", {}, Exception("connection refused")
        )
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json().get("detail"),
            "Database service temporarily unavailable.",
        )


if __name__ == "__main__":
    unittest.main()
