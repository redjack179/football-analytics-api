"""
Database configuration and session management.
Uses SQLAlchemy with SQLite for lightweight, portable data storage.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL - uses SQLite for portability
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./football_analytics.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Required for SQLite
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency that provides a database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    from app.models import team, player, match, user  # noqa: F401
    Base.metadata.create_all(bind=engine)
