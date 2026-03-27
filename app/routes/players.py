"""
Player routes: CRUD operations and player statistics.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db
from app.models.player import Player
from app.models.team import Team
from app.models.user import User
from app.schemas.player import PlayerCreate, PlayerUpdate, PlayerResponse, PlayerWithTeam
from app.schemas.common import PaginatedResponse, MessageResponse
from app.utils.auth import get_current_user

router = APIRouter(prefix="/players", tags=["Players"])


@router.post(
    "/",
    response_model=PlayerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new player",
    description="Add a new player to the database. Requires authentication.",
)
def create_player(
    player_data: PlayerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Validate team exists if team_id is provided
    if player_data.team_id:
        team = db.query(Team).filter(Team.id == player_data.team_id).first()
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Team with ID {player_data.team_id} not found",
            )
    
    # Validate position
    valid_positions = ["GK", "DEF", "MID", "FWD"]
    if player_data.position.upper() not in valid_positions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid position. Must be one of: {', '.join(valid_positions)}",
        )
    
    player = Player(**player_data.model_dump())
    player.position = player.position.upper()
    db.add(player)
    db.commit()
    db.refresh(player)
    return player


@router.get(
    "/",
    response_model=PaginatedResponse,
    summary="List all players",
    description="Retrieve a paginated list of players. Supports filtering by team, position, and nationality.",
)
def list_players(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    team_id: Optional[int] = Query(None, description="Filter by team ID"),
    position: Optional[str] = Query(None, description="Filter by position (GK, DEF, MID, FWD)"),
    nationality: Optional[str] = Query(None, description="Filter by nationality"),
    search: Optional[str] = Query(None, description="Search by player name"),
    sort_by: Optional[str] = Query("name", description="Sort by: name, goals, assists, appearances"),
    db: Session = Depends(get_db),
):
    query = db.query(Player)
    
    if team_id:
        query = query.filter(Player.team_id == team_id)
    if position:
        query = query.filter(Player.position == position.upper())
    if nationality:
        query = query.filter(Player.nationality.ilike(f"%{nationality}%"))
    if search:
        query = query.filter(Player.name.ilike(f"%{search}%"))
    
    # Sorting
    sort_mapping = {
        "name": Player.name,
        "goals": Player.goals.desc(),
        "assists": Player.assists.desc(),
        "appearances": Player.appearances.desc(),
    }
    order = sort_mapping.get(sort_by, Player.name)
    query = query.order_by(order)
    
    total = query.count()
    players = query.offset((page - 1) * page_size).limit(page_size).all()
    
    # Enrich with team names
    result = []
    for p in players:
        player_dict = PlayerResponse.model_validate(p).model_dump()
        if p.team:
            player_dict["team_name"] = p.team.name
        result.append(player_dict)
    
    return PaginatedResponse(
        items=result,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get(
    "/{player_id}",
    response_model=PlayerWithTeam,
    summary="Get player by ID",
    description="Retrieve detailed information about a specific player.",
)
def get_player(player_id: int, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player with ID {player_id} not found",
        )
    
    result = PlayerWithTeam.model_validate(player)
    if player.team:
        result.team_name = player.team.name
    return result


@router.put(
    "/{player_id}",
    response_model=PlayerResponse,
    summary="Update a player",
    description="Update an existing player's information. Requires authentication.",
)
def update_player(
    player_id: int,
    player_data: PlayerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player with ID {player_id} not found",
        )
    
    update_data = player_data.model_dump(exclude_unset=True)
    
    # Validate team_id if being updated
    if "team_id" in update_data and update_data["team_id"] is not None:
        team = db.query(Team).filter(Team.id == update_data["team_id"]).first()
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Team with ID {update_data['team_id']} not found",
            )
    
    # Validate position if being updated
    if "position" in update_data:
        valid_positions = ["GK", "DEF", "MID", "FWD"]
        if update_data["position"].upper() not in valid_positions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid position. Must be one of: {', '.join(valid_positions)}",
            )
        update_data["position"] = update_data["position"].upper()
    
    for key, value in update_data.items():
        setattr(player, key, value)
    
    db.commit()
    db.refresh(player)
    return player


@router.delete(
    "/{player_id}",
    response_model=MessageResponse,
    summary="Delete a player",
    description="Remove a player from the database. Requires authentication.",
)
def delete_player(
    player_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Player with ID {player_id} not found",
        )
    
    player_name = player.name
    db.delete(player)
    db.commit()
    return MessageResponse(message=f"Player '{player_name}' deleted successfully")
