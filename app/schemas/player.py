"""
Pydantic schemas for Player CRUD operations.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PlayerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Player full name")
    nationality: str = Field(..., max_length=50, description="Player nationality")
    position: str = Field(..., description="Position: GK, DEF, MID, FWD")
    jersey_number: Optional[int] = Field(None, ge=1, le=99, description="Jersey number")
    age: Optional[int] = Field(None, ge=15, le=50, description="Player age")
    height_cm: Optional[float] = Field(None, ge=140, le=220, description="Height in cm")
    weight_kg: Optional[float] = Field(None, ge=40, le=130, description="Weight in kg")
    team_id: Optional[int] = Field(None, description="Associated team ID")
    goals: int = Field(0, ge=0, description="Total goals scored")
    assists: int = Field(0, ge=0, description="Total assists")
    appearances: int = Field(0, ge=0, description="Total appearances")
    yellow_cards: int = Field(0, ge=0, description="Total yellow cards")
    red_cards: int = Field(0, ge=0, description="Total red cards")
    minutes_played: int = Field(0, ge=0, description="Total minutes played")


class PlayerCreate(PlayerBase):
    pass


class PlayerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    nationality: Optional[str] = Field(None, max_length=50)
    position: Optional[str] = None
    jersey_number: Optional[int] = Field(None, ge=1, le=99)
    age: Optional[int] = Field(None, ge=15, le=50)
    height_cm: Optional[float] = Field(None, ge=140, le=220)
    weight_kg: Optional[float] = Field(None, ge=40, le=130)
    team_id: Optional[int] = None
    goals: Optional[int] = Field(None, ge=0)
    assists: Optional[int] = Field(None, ge=0)
    appearances: Optional[int] = Field(None, ge=0)
    yellow_cards: Optional[int] = Field(None, ge=0)
    red_cards: Optional[int] = Field(None, ge=0)
    minutes_played: Optional[int] = Field(None, ge=0)


class PlayerResponse(PlayerBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PlayerWithTeam(PlayerResponse):
    team_name: Optional[str] = None
