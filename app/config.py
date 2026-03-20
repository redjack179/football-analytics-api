"""
Application configuration settings.
"""

import os
from datetime import timedelta


class Settings:
    """Application settings loaded from environment variables with defaults."""
    
    APP_NAME: str = "Football Analytics API"
    APP_VERSION: str = "1.0.0"
    APP_DESCRIPTION: str = (
        "A RESTful API for football match statistics and performance analytics. "
        "Provides CRUD operations for teams, players, and matches, along with "
        "analytical endpoints for leaderboards, performance summaries, and trends."
    )
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./football_analytics.db")
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100


settings = Settings()
