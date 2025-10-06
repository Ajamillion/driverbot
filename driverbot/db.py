"""Database session and engine helpers."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from driverbot.config import get_settings

Base = declarative_base()


def _create_engine():
    settings = get_settings()
    connect_args = {}
    if settings.database_url.startswith("sqlite"):  # pragma: no cover - configuration
        connect_args["check_same_thread"] = False
    return create_engine(settings.database_url, future=True, connect_args=connect_args)


def get_engine():
    """Create and cache the SQLAlchemy engine."""

    # Local import avoids circular dependencies when models import this module.
    if not hasattr(get_engine, "_engine"):
        get_engine._engine = _create_engine()  # type: ignore[attr-defined]
    return get_engine._engine  # type: ignore[attr-defined]


SessionLocal = sessionmaker(bind=get_engine(), autoflush=False, autocommit=False, future=True)


@contextmanager
def session_scope() -> Iterator[Session]:
    """Provide a transactional scope around a series of operations."""

    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:  # pragma: no cover - defensive programming
        session.rollback()
        raise
    finally:
        session.close()
