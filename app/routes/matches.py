"""
Match routes: CRUD operations for football matches.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import date

from app.database import get_db
from app.models.match import Match
from app.models.team import Team
from app.models.user import User
from app.schemas.match import MatchCreate, MatchUpdate, MatchResponse, MatchWithTeams
from app.schemas.common import PaginatedResponse, MessageResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.post(
    "/",
    response_model=MatchWithTeams,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new match",
    description="Schedule a new match between two teams. Requires authentication.",
)
def create_match(
    match_data: MatchCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate teams exist
    home_team = db.query(Team).filter(Team.id == match_data.home_team_id).first()
    if not home_team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Home team with ID {match_data.home_team_id} not found",
        )
    
    away_team = db.query(Team).filter(Team.id == match_data.away_team_id).first()
    if not away_team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Away team with ID {match_data.away_team_id} not found",
        )
    
    # Validate status
    valid_statuses = ["scheduled", "completed", "cancelled"]
    if match_data.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}",
        )
    
    match = Match(**match_data.model_dump())
    db.add(match)
    db.commit()
    db.refresh(match)
    
    result = MatchWithTeams.model_validate(match)
    result.home_team_name = home_team.name
    result.away_team_name = away_team.name
    return result


@router.get(
    "/",
    response_model=PaginatedResponse,
    summary="List all matches",
    description="Retrieve a paginated list of matches. Supports filtering by team, season, competition, and status.",
)
def list_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    team_id: Optional[int] = Query(None, description="Filter by team ID (home or away)"),
    season: Optional[str] = Query(None, description="Filter by season"),
    competition: Optional[str] = Query(None, description="Filter by competition"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    date_from: Optional[date] = Query(None, description="Filter matches from this date"),
    date_to: Optional[date] = Query(None, description="Filter matches until this date"),
    db: Session = Depends(get_db),
):
    query = db.query(Match)
    
    if team_id:
        query = query.filter(
            (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
        )
    if season:
        query = query.filter(Match.season == season)
    if competition:
        query = query.filter(Match.competition.ilike(f"%{competition}%"))
    if status_filter:
        query = query.filter(Match.status == status_filter)
    if date_from:
        query = query.filter(Match.match_date >= date_from)
    if date_to:
        query = query.filter(Match.match_date <= date_to)
    
    total = query.count()
    matches = query.order_by(Match.match_date.desc()).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for m in matches:
        match_dict = MatchResponse.model_validate(m).model_dump()
        match_dict["home_team_name"] = m.home_team.name if m.home_team else None
        match_dict["away_team_name"] = m.away_team.name if m.away_team else None
        result.append(match_dict)
    
    return PaginatedResponse(
        items=result,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get(
    "/{match_id}",
    response_model=MatchWithTeams,
    summary="Get match by ID",
    description="Retrieve detailed information about a specific match.",
)
def get_match(match_id: int, db: Session = Depends(get_db)):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found",
        )
    
    result = MatchWithTeams.model_validate(match)
    result.home_team_name = match.home_team.name if match.home_team else None
    result.away_team_name = match.away_team.name if match.away_team else None
    return result


@router.put(
    "/{match_id}",
    response_model=MatchWithTeams,
    summary="Update a match",
    description="Update match details such as scores and statistics. Requires authentication.",
)
def update_match(
    match_id: int,
    match_data: MatchUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found",
        )
    
    update_data = match_data.model_dump(exclude_unset=True)
    
    # Validate teams if being updated
    if "home_team_id" in update_data:
        if not db.query(Team).filter(Team.id == update_data["home_team_id"]).first():
            raise HTTPException(status_code=404, detail="Home team not found")
    if "away_team_id" in update_data:
        if not db.query(Team).filter(Team.id == update_data["away_team_id"]).first():
            raise HTTPException(status_code=404, detail="Away team not found")
    
    # Ensure teams are different
    new_home = update_data.get("home_team_id", match.home_team_id)
    new_away = update_data.get("away_team_id", match.away_team_id)
    if new_home == new_away:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Home team and away team must be different",
        )
    
    for key, value in update_data.items():
        setattr(match, key, value)
    
    db.commit()
    db.refresh(match)
    
    result = MatchWithTeams.model_validate(match)
    result.home_team_name = match.home_team.name if match.home_team else None
    result.away_team_name = match.away_team.name if match.away_team else None
    return result


@router.delete(
    "/{match_id}",
    response_model=MessageResponse,
    summary="Delete a match",
    description="Remove a match from the database. Requires authentication.",
)
def delete_match(
    match_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Match with ID {match_id} not found",
        )
    
    db.delete(match)
    db.commit()
    return MessageResponse(message=f"Match ID {match_id} deleted successfully")
