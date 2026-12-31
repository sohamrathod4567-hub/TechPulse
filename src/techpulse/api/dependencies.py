"""
FastAPI Dependencies for TechPulse.

Provides reusable dependencies for FastAPI request handling, including
SQLAlchemy database session lifecycle management.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Generator, Optional

# Ensure 'src' is in sys.path
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from sqlalchemy.orm import Session, sessionmaker

from techpulse.database.connection import get_engine


class _LazySessionMaker:
    """Lazily initializes sessionmaker on first call to avoid DB config lookup at import time."""

    def __init__(self) -> None:
        self._factory: Optional[sessionmaker] = None

    def _get_factory(self) -> sessionmaker:
        if self._factory is None:
            self._factory = sessionmaker(
                bind=get_engine(),
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )
        return self._factory

    def __call__(self, *args, **kwargs) -> Session:
        return self._get_factory()(*args, **kwargs)


# Factory for creating database sessions bound to the existing singleton engine
# Reuses the engine without creating a duplicate engine instance
SessionLocal = _LazySessionMaker()


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that provides a dedicated SQLAlchemy database session per request.

    Yields:
        Session: An active SQLAlchemy Session object.

    Ensures:
        The session is closed cleanly in a finally block after the request is finished,
        releasing the underlying connection back to the connection pool.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
