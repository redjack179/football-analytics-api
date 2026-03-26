"""
Team routes: CRUD operations and team statistics.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, or_
from typing import Optional, List

from app.database import get_db
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.user import User
from app.schemas.team import TeamCreate, TeamUpdate, TeamResponse, TeamWithStats
from app.schemas.common import PaginatedResponse, MessageResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/teams", tags=["Teams"])


@router.post(
    "/",
    response_model=TeamResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new team",
    description="Create a new football team. Requires authentication.",
)
def create_team(
    team_data: TeamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Check for duplicate team name
    existing = db.query(Team).filter(Team.name == team_data.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Team '{team_data.name}' already exists",
        )
    
    team = Team(**team_data.model_dump())
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


@router.get(
    "/",
    response_model=PaginatedResponse,
    summary="List all teams",
    description="Retrieve a paginated list of all teams. Supports filtering by country and league.",
)
def list_teams(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    country: Optional[str] = Query(None, description="Filter by country"),
    league: Optional[str] = Query(None, description="Filter by league"),
    search: Optional[str] = Query(None, description="Search by team name"),
    db: Session = Depends(get_db),
):
    query = db.query(Team)
    
    if country:
        query = query.filter(Team.country.ilike(f"%{country}%"))
    if league:
        query = query.filter(Team.league.ilike(f"%{league}%"))
    if search:
        query = query.filter(Team.name.ilike(f"%{search}%"))
    
    total = query.count()
    teams = query.order_by(Team.name).offset((page - 1) * page_size).limit(page_size).all()
    
    return PaginatedResponse(
        items=[TeamResponse.model_validate(t) for t in teams],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get(
    "/{team_id}",
    response_model=TeamResponse,
    summary="Get team by ID",
    description="Retrieve detailed information about a specific team.",
)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found",
        )
    return team


@router.put(
    "/{team_id}",
    response_model=TeamResponse,
    summary="Update a team",
    description="Update an existing team's information. Requires authentication.",
)
def update_team(
    team_id: int,
    team_data: TeamUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found",
        )
    
    update_data = team_data.model_dump(exclude_unset=True)
    
    # Check for duplicate name if name is being updated
    if "name" in update_data and update_data["name"] != team.name:
        existing = db.query(Team).filter(Team.name == update_data["name"]).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Team '{update_data['name']}' already exists",
            )
    
    for key, value in update_data.items():
        setattr(team, key, value)
    
    db.commit()
    db.refresh(team)
    return team


@router.delete(
    "/{team_id}",
    response_model=MessageResponse,
    summary="Delete a team",
    description="Delete a team and all associated players. Requires authentication.",
)
def delete_team(
    team_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found",
        )
    
    team_name = team.name
    db.delete(team)
    db.commit()
    return MessageResponse(message=f"Team '{team_name}' deleted successfully")


@router.get(
    "/{team_id}/stats",
    response_model=TeamWithStats,
    summary="Get team statistics",
    description="Retrieve comprehensive statistics for a team including win/draw/loss record and goals.",
)
def get_team_stats(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found",
        )
    
    # Calculate match statistics
    completed_matches = db.query(Match).filter(
        Match.status == "completed",
        or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
    ).all()
    
    wins = draws = losses = goals_scored = goals_conceded = 0
    
    for match in completed_matches:
        if match.home_team_id == team_id:
            gs = match.home_score or 0
            gc = match.away_score or 0
        else:
            gs = match.away_score or 0
            gc = match.home_score or 0
        
        goals_scored += gs
        goals_conceded += gc
        
        if gs > gc:
            wins += 1
        elif gs == gc:
            draws += 1
        else:
            losses += 1
    
    player_count = db.query(Player).filter(Player.team_id == team_id).count()
    
    return TeamWithStats(
        **TeamResponse.model_validate(team).model_dump(),
        total_matches=len(completed_matches),
        wins=wins,
        draws=draws,
        losses=losses,
        goals_scored=goals_scored,
        goals_conceded=goals_conceded,
        points=wins * 3 + draws,
        player_count=player_count,
    )


@router.get(
    "/{team_id}/players",
    response_model=List[dict],
    summary="Get team players",
    description="Retrieve all players belonging to a specific team.",
)
def get_team_players(team_id: int, db: Session = Depends(get_db)):
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Team with ID {team_id} not found",
        )
    
    players = db.query(Player).filter(Player.team_id == team_id).order_by(Player.jersey_number).all()
    from app.schemas.player import PlayerResponse
    return [PlayerResponse.model_validate(p).model_dump() for p in players]
