"""Shared test fixtures.

Tests run against a real local Postgres (the same one `docker compose up -d
postgres` starts) rather than mocks - there is no in-memory substitute for
pgvector/Postgres-specific behavior, and the starter project's schema is
small enough that this stays fast. Each test gets a clean slate: fixtures
commit through the real engine, and every table is truncated afterward.
"""

from __future__ import annotations

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

from app.database.connection import engine
from app.database.models import Base


@pytest.fixture(scope="session", autouse=True)
def _prepare_schema():
    with engine.begin() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    Base.metadata.create_all(engine)
    yield


@pytest.fixture
def db_session():
    session_factory = sessionmaker(bind=engine, future=True)
    session: Session = session_factory()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        with engine.begin() as conn:
            for table in reversed(Base.metadata.sorted_tables):
                conn.execute(table.delete())
