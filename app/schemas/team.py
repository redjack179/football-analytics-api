"""
Pydantic schemas for Team CRUD operations.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class TeamBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Team name")
    short_name: Optional[str] = Field(None, max_length=10, description="Short abbreviation")
    country: str = Field(..., max_length=50, description="Country of origin")
    league: str = Field(..., max_length=100, description="League name")
    founded_year: Optional[int] = Field(None, ge=1800, le=2026, description="Year founded")
    stadium: Optional[str] = Field(None, max_length=100, description="Home stadium")
    description: Optional[str] = Field(None, description="Team description")


class TeamCreate(TeamBase):
    pass


class TeamUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    short_name: Optional[str] = Field(None, max_length=10)
    country: Optional[str] = Field(None, max_length=50)
    league: Optional[str] = Field(None, max_length=100)
    founded_year: Optional[int] = Field(None, ge=1800, le=2026)
    stadium: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None


class TeamResponse(TeamBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TeamWithStats(TeamResponse):
    total_matches: int = 0
    wins: int = 0
    draws: int = 0
    losses: int = 0
    goals_scored: int = 0
    goals_conceded: int = 0
    points: int = 0
    player_count: int = 0
