"""
Analytics routes: leaderboards, performance summaries, and statistical insights.
These endpoints provide analytical views beyond basic CRUD operations.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_
from typing import Optional, List

from app.database import get_db
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get(
    "/league-table",
    summary="Get league table / standings",
    description=(
        "Generate a league table for a given season and competition. "
        "Returns teams ranked by points, goal difference, and goals scored."
    ),
)
def get_league_table(
    season: str = Query(..., description="Season, e.g. 2024-2025"),
    competition: str = Query(..., description="Competition name, e.g. Premier League"),
    db: Session = Depends(get_db),
):
    # Get all completed matches for the season and competition
    matches = db.query(Match).filter(
        Match.season == season,
        Match.competition.ilike(f"%{competition}%"),
        Match.status == "completed",
    ).all()
    
    if not matches:
        return {"season": season, "competition": competition, "standings": [], "message": "No completed matches found"}
    
    # Build standings
    standings = {}
    
    for match in matches:
        for team_id, is_home in [(match.home_team_id, True), (match.away_team_id, False)]:
            if team_id not in standings:
                team = db.query(Team).filter(Team.id == team_id).first()
                standings[team_id] = {
                    "team_id": team_id,
                    "team_name": team.name if team else "Unknown",
                    "played": 0, "wins": 0, "draws": 0, "losses": 0,
                    "goals_for": 0, "goals_against": 0, "goal_difference": 0, "points": 0,
                }
            
            entry = standings[team_id]
            entry["played"] += 1
            
            if is_home:
                gf = match.home_score or 0
                ga = match.away_score or 0
            else:
                gf = match.away_score or 0
                ga = match.home_score or 0
            
            entry["goals_for"] += gf
            entry["goals_against"] += ga
            entry["goal_difference"] = entry["goals_for"] - entry["goals_against"]
            
            if gf > ga:
                entry["wins"] += 1
                entry["points"] += 3
            elif gf == ga:
                entry["draws"] += 1
                entry["points"] += 1
            else:
                entry["losses"] += 1
    
    # Sort by points, then goal difference, then goals scored
    sorted_standings = sorted(
        standings.values(),
        key=lambda x: (x["points"], x["goal_difference"], x["goals_for"]),
        reverse=True,
    )
    
    # Add position
    for i, entry in enumerate(sorted_standings, 1):
        entry["position"] = i
    
    return {
        "season": season,
        "competition": competition,
        "total_matches": len(matches),
        "standings": sorted_standings,
    }


@router.get(
    "/top-scorers",
    summary="Get top scorers",
    description="Retrieve the top goal scorers, optionally filtered by team, nationality, or position.",
)
def get_top_scorers(
    limit: int = Query(10, ge=1, le=50, description="Number of players to return"),
    team_id: Optional[int] = Query(None, description="Filter by team"),
    nationality: Optional[str] = Query(None, description="Filter by nationality"),
    position: Optional[str] = Query(None, description="Filter by position"),
    db: Session = Depends(get_db),
):
    query = db.query(Player).filter(Player.goals > 0)
    
    if team_id:
        query = query.filter(Player.team_id == team_id)
    if nationality:
        query = query.filter(Player.nationality.ilike(f"%{nationality}%"))
    if position:
        query = query.filter(Player.position == position.upper())
    
    players = query.order_by(desc(Player.goals), desc(Player.assists)).limit(limit).all()
    
    result = []
    for p in players:
        result.append({
            "rank": len(result) + 1,
            "player_id": p.id,
            "name": p.name,
            "team_name": p.team.name if p.team else None,
            "nationality": p.nationality,
            "position": p.position,
            "goals": p.goals,
            "assists": p.assists,
            "appearances": p.appearances,
            "goals_per_game": round(p.goals / max(p.appearances, 1), 2),
            "minutes_per_goal": round(p.minutes_played / max(p.goals, 1)),
        })
    
    return {"top_scorers": result, "total": len(result)}


@router.get(
    "/top-assists",
    summary="Get top assist providers",
    description="Retrieve the players with the most assists.",
)
def get_top_assists(
    limit: int = Query(10, ge=1, le=50),
    team_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Player).filter(Player.assists > 0)
    
    if team_id:
        query = query.filter(Player.team_id == team_id)
    
    players = query.order_by(desc(Player.assists), desc(Player.goals)).limit(limit).all()
    
    result = []
    for p in players:
        result.append({
            "rank": len(result) + 1,
            "player_id": p.id,
            "name": p.name,
            "team_name": p.team.name if p.team else None,
            "position": p.position,
            "assists": p.assists,
            "goals": p.goals,
            "appearances": p.appearances,
            "assists_per_game": round(p.assists / max(p.appearances, 1), 2),
        })
    
    return {"top_assists": result, "total": len(result)}


@router.get(
    "/head-to-head",
    summary="Head-to-head comparison",
    description="Compare two teams' historical performance against each other.",
)
def head_to_head(
    team1_id: int = Query(..., description="First team ID"),
    team2_id: int = Query(..., description="Second team ID"),
    db: Session = Depends(get_db),
):
    # Validate teams
    team1 = db.query(Team).filter(Team.id == team1_id).first()
    team2 = db.query(Team).filter(Team.id == team2_id).first()
    
    if not team1:
        raise HTTPException(status_code=404, detail=f"Team with ID {team1_id} not found")
    if not team2:
        raise HTTPException(status_code=404, detail=f"Team with ID {team2_id} not found")
    
    matches = db.query(Match).filter(
        Match.status == "completed",
        or_(
            (Match.home_team_id == team1_id) & (Match.away_team_id == team2_id),
            (Match.home_team_id == team2_id) & (Match.away_team_id == team1_id),
        )
    ).order_by(Match.match_date.desc()).all()
    
    team1_wins = team2_wins = draws = 0
    team1_goals = team2_goals = 0
    
    match_history = []
    for m in matches:
        if m.home_team_id == team1_id:
            t1g = m.home_score or 0
            t2g = m.away_score or 0
        else:
            t1g = m.away_score or 0
            t2g = m.home_score or 0
        
        team1_goals += t1g
        team2_goals += t2g
        
        if t1g > t2g:
            team1_wins += 1
        elif t1g < t2g:
            team2_wins += 1
        else:
            draws += 1
        
        match_history.append({
            "match_id": m.id,
            "date": str(m.match_date),
            "competition": m.competition,
            "home_team": m.home_team.name if m.home_team else None,
            "away_team": m.away_team.name if m.away_team else None,
            "score": f"{m.home_score}-{m.away_score}",
        })
    
    return {
        "team1": {"id": team1_id, "name": team1.name},
        "team2": {"id": team2_id, "name": team2.name},
        "total_matches": len(matches),
        "team1_wins": team1_wins,
        "team2_wins": team2_wins,
        "draws": draws,
        "team1_total_goals": team1_goals,
        "team2_total_goals": team2_goals,
        "match_history": match_history[:10],  # Last 10 matches
    }


@router.get(
    "/season-summary",
    summary="Season summary statistics",
    description="Get aggregate statistics for a specific season and competition.",
)
def season_summary(
    season: str = Query(..., description="Season, e.g. 2024-2025"),
    competition: str = Query(..., description="Competition name"),
    db: Session = Depends(get_db),
):
    matches = db.query(Match).filter(
        Match.season == season,
        Match.competition.ilike(f"%{competition}%"),
        Match.status == "completed",
    ).all()
    
    if not matches:
        return {"season": season, "competition": competition, "message": "No data available"}
    
    total_goals = sum((m.home_score or 0) + (m.away_score or 0) for m in matches)
    total_matches = len(matches)
    home_wins = sum(1 for m in matches if (m.home_score or 0) > (m.away_score or 0))
    away_wins = sum(1 for m in matches if (m.away_score or 0) > (m.home_score or 0))
    draws = total_matches - home_wins - away_wins
    
    highest_scoring = max(matches, key=lambda m: (m.home_score or 0) + (m.away_score or 0))
    
    avg_attendance = None
    attendance_matches = [m for m in matches if m.attendance]
    if attendance_matches:
        avg_attendance = round(sum(m.attendance for m in attendance_matches) / len(attendance_matches))
    
    return {
        "season": season,
        "competition": competition,
        "total_matches": total_matches,
        "total_goals": total_goals,
        "average_goals_per_match": round(total_goals / max(total_matches, 1), 2),
        "home_wins": home_wins,
        "away_wins": away_wins,
        "draws": draws,
        "home_win_percentage": round(home_wins / max(total_matches, 1) * 100, 1),
        "away_win_percentage": round(away_wins / max(total_matches, 1) * 100, 1),
        "draw_percentage": round(draws / max(total_matches, 1) * 100, 1),
        "highest_scoring_match": {
            "match_id": highest_scoring.id,
            "home_team": highest_scoring.home_team.name if highest_scoring.home_team else None,
            "away_team": highest_scoring.away_team.name if highest_scoring.away_team else None,
            "score": f"{highest_scoring.home_score}-{highest_scoring.away_score}",
            "total_goals": (highest_scoring.home_score or 0) + (highest_scoring.away_score or 0),
        },
        "average_attendance": avg_attendance,
    }


@router.get(
    "/player-comparison",
    summary="Compare two players",
    description="Side-by-side statistical comparison of two players.",
)
def compare_players(
    player1_id: int = Query(..., description="First player ID"),
    player2_id: int = Query(..., description="Second player ID"),
    db: Session = Depends(get_db),
):
    p1 = db.query(Player).filter(Player.id == player1_id).first()
    p2 = db.query(Player).filter(Player.id == player2_id).first()
    
    if not p1:
        raise HTTPException(status_code=404, detail=f"Player with ID {player1_id} not found")
    if not p2:
        raise HTTPException(status_code=404, detail=f"Player with ID {player2_id} not found")
    
    def player_stats(p):
        return {
            "id": p.id,
            "name": p.name,
            "team": p.team.name if p.team else None,
            "position": p.position,
            "nationality": p.nationality,
            "age": p.age,
            "appearances": p.appearances,
            "goals": p.goals,
            "assists": p.assists,
            "goals_per_game": round(p.goals / max(p.appearances, 1), 2),
            "assists_per_game": round(p.assists / max(p.appearances, 1), 2),
            "minutes_played": p.minutes_played,
            "yellow_cards": p.yellow_cards,
            "red_cards": p.red_cards,
            "goal_contributions": p.goals + p.assists,
        }
    
    return {
        "player1": player_stats(p1),
        "player2": player_stats(p2),
    }
