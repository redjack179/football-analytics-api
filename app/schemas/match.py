"""
Pydantic schemas for Match CRUD operations.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import date, datetime


class MatchBase(BaseModel):
    home_team_id: int = Field(..., description="Home team ID")
    away_team_id: int = Field(..., description="Away team ID")
    match_date: date = Field(..., description="Date of the match")
    season: str = Field(..., max_length=20, description="Season, e.g. 2024-2025")
    competition: str = Field(..., max_length=100, description="Competition name")
    venue: Optional[str] = Field(None, max_length=100, description="Match venue")
    home_score: Optional[int] = Field(None, ge=0, description="Home team score")
    away_score: Optional[int] = Field(None, ge=0, description="Away team score")
    status: str = Field("scheduled", description="Match status: scheduled, completed, cancelled")
    home_possession: Optional[int] = Field(None, ge=0, le=100, description="Home possession %")
    away_possession: Optional[int] = Field(None, ge=0, le=100, description="Away possession %")
    home_shots: Optional[int] = Field(None, ge=0)
    away_shots: Optional[int] = Field(None, ge=0)
    home_shots_on_target: Optional[int] = Field(None, ge=0)
    away_shots_on_target: Optional[int] = Field(None, ge=0)
    home_corners: Optional[int] = Field(None, ge=0)
    away_corners: Optional[int] = Field(None, ge=0)
    home_fouls: Optional[int] = Field(None, ge=0)
    away_fouls: Optional[int] = Field(None, ge=0)
    referee: Optional[str] = Field(None, max_length=100)
    attendance: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_teams_different(self):
        if self.home_team_id == self.away_team_id:
            raise ValueError("Home team and away team must be different")
        return self


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    home_team_id: Optional[int] = None
    away_team_id: Optional[int] = None
    match_date: Optional[date] = None
    season: Optional[str] = Field(None, max_length=20)
    competition: Optional[str] = Field(None, max_length=100)
    venue: Optional[str] = Field(None, max_length=100)
    home_score: Optional[int] = Field(None, ge=0)
    away_score: Optional[int] = Field(None, ge=0)
    status: Optional[str] = None
    home_possession: Optional[int] = Field(None, ge=0, le=100)
    away_possession: Optional[int] = Field(None, ge=0, le=100)
    home_shots: Optional[int] = Field(None, ge=0)
    away_shots: Optional[int] = Field(None, ge=0)
    home_shots_on_target: Optional[int] = Field(None, ge=0)
    away_shots_on_target: Optional[int] = Field(None, ge=0)
    home_corners: Optional[int] = Field(None, ge=0)
    away_corners: Optional[int] = Field(None, ge=0)
    home_fouls: Optional[int] = Field(None, ge=0)
    away_fouls: Optional[int] = Field(None, ge=0)
    referee: Optional[str] = Field(None, max_length=100)
    attendance: Optional[int] = Field(None, ge=0)
    notes: Optional[str] = None


class MatchResponse(MatchBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MatchWithTeams(MatchResponse):
    home_team_name: Optional[str] = None
    away_team_name: Optional[str] = None
