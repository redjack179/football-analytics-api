"""
Seed data script to populate the database with sample Premier League data.
This provides realistic data for demonstration and testing purposes.
"""

from datetime import date
from sqlalchemy.orm import Session
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.user import User
from app.utils.auth import hash_password


def seed_database(db: Session):
    """Populate database with sample data if tables are empty."""
    
    # Check if data already exists
    if db.query(Team).count() > 0:
        return False
    
    # Create demo admin user
    admin = User(
        username="admin",
        email="admin@footballapi.com",
        hashed_password=hash_password("admin123"),
        is_admin=True,
    )
    demo_user = User(
        username="demo",
        email="demo@footballapi.com",
        hashed_password=hash_password("demo123"),
        is_admin=False,
    )
    db.add_all([admin, demo_user])
    db.flush()
    
    # Create Premier League teams
    teams_data = [
        {"name": "Manchester City", "short_name": "MCI", "country": "England", "league": "Premier League", "founded_year": 1880, "stadium": "Etihad Stadium"},
        {"name": "Arsenal", "short_name": "ARS", "country": "England", "league": "Premier League", "founded_year": 1886, "stadium": "Emirates Stadium"},
        {"name": "Liverpool", "short_name": "LIV", "country": "England", "league": "Premier League", "founded_year": 1892, "stadium": "Anfield"},
        {"name": "Aston Villa", "short_name": "AVL", "country": "England", "league": "Premier League", "founded_year": 1874, "stadium": "Villa Park"},
        {"name": "Tottenham Hotspur", "short_name": "TOT", "country": "England", "league": "Premier League", "founded_year": 1882, "stadium": "Tottenham Hotspur Stadium"},
        {"name": "Chelsea", "short_name": "CHE", "country": "England", "league": "Premier League", "founded_year": 1905, "stadium": "Stamford Bridge"},
        {"name": "Newcastle United", "short_name": "NEW", "country": "England", "league": "Premier League", "founded_year": 1892, "stadium": "St James' Park"},
        {"name": "Manchester United", "short_name": "MUN", "country": "England", "league": "Premier League", "founded_year": 1878, "stadium": "Old Trafford"},
        {"name": "West Ham United", "short_name": "WHU", "country": "England", "league": "Premier League", "founded_year": 1895, "stadium": "London Stadium"},
        {"name": "Brighton", "short_name": "BHA", "country": "England", "league": "Premier League", "founded_year": 1901, "stadium": "Amex Stadium"},
    ]
    
    teams = []
    for td in teams_data:
        team = Team(**td)
        db.add(team)
        teams.append(team)
    db.flush()
    
    # Create players for each team
    players_data = [
        # Manchester City
        {"name": "Erling Haaland", "nationality": "Norway", "position": "FWD", "jersey_number": 9, "age": 24, "height_cm": 194, "weight_kg": 88, "team_id": 1, "goals": 27, "assists": 5, "appearances": 31, "yellow_cards": 3, "red_cards": 0, "minutes_played": 2650},
        {"name": "Kevin De Bruyne", "nationality": "Belgium", "position": "MID", "jersey_number": 17, "age": 33, "height_cm": 181, "weight_kg": 76, "team_id": 1, "goals": 6, "assists": 18, "appearances": 28, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2200},
        {"name": "Phil Foden", "nationality": "England", "position": "MID", "jersey_number": 47, "age": 24, "height_cm": 171, "weight_kg": 69, "team_id": 1, "goals": 14, "assists": 9, "appearances": 33, "yellow_cards": 4, "red_cards": 0, "minutes_played": 2700},
        {"name": "Ederson", "nationality": "Brazil", "position": "GK", "jersey_number": 31, "age": 30, "height_cm": 188, "weight_kg": 86, "team_id": 1, "goals": 0, "assists": 1, "appearances": 34, "yellow_cards": 1, "red_cards": 0, "minutes_played": 3060},
        {"name": "Ruben Dias", "nationality": "Portugal", "position": "DEF", "jersey_number": 3, "age": 27, "height_cm": 187, "weight_kg": 82, "team_id": 1, "goals": 2, "assists": 1, "appearances": 30, "yellow_cards": 5, "red_cards": 0, "minutes_played": 2600},
        
        # Arsenal
        {"name": "Bukayo Saka", "nationality": "England", "position": "FWD", "jersey_number": 7, "age": 22, "height_cm": 178, "weight_kg": 72, "team_id": 2, "goals": 16, "assists": 13, "appearances": 35, "yellow_cards": 3, "red_cards": 0, "minutes_played": 2900},
        {"name": "Martin Odegaard", "nationality": "Norway", "position": "MID", "jersey_number": 8, "age": 25, "height_cm": 178, "weight_kg": 68, "team_id": 2, "goals": 11, "assists": 10, "appearances": 33, "yellow_cards": 4, "red_cards": 0, "minutes_played": 2750},
        {"name": "Kai Havertz", "nationality": "Germany", "position": "FWD", "jersey_number": 29, "age": 25, "height_cm": 193, "weight_kg": 83, "team_id": 2, "goals": 13, "assists": 7, "appearances": 34, "yellow_cards": 6, "red_cards": 0, "minutes_played": 2600},
        {"name": "William Saliba", "nationality": "France", "position": "DEF", "jersey_number": 12, "age": 23, "height_cm": 192, "weight_kg": 85, "team_id": 2, "goals": 2, "assists": 0, "appearances": 35, "yellow_cards": 4, "red_cards": 0, "minutes_played": 3100},
        {"name": "David Raya", "nationality": "Spain", "position": "GK", "jersey_number": 22, "age": 28, "height_cm": 183, "weight_kg": 80, "team_id": 2, "goals": 0, "assists": 0, "appearances": 34, "yellow_cards": 1, "red_cards": 0, "minutes_played": 3060},
        
        # Liverpool
        {"name": "Mohamed Salah", "nationality": "Egypt", "position": "FWD", "jersey_number": 11, "age": 32, "height_cm": 175, "weight_kg": 71, "team_id": 3, "goals": 19, "assists": 12, "appearances": 34, "yellow_cards": 1, "red_cards": 0, "minutes_played": 2800},
        {"name": "Darwin Nunez", "nationality": "Uruguay", "position": "FWD", "jersey_number": 9, "age": 25, "height_cm": 187, "weight_kg": 81, "team_id": 3, "goals": 11, "assists": 8, "appearances": 30, "yellow_cards": 5, "red_cards": 1, "minutes_played": 2100},
        {"name": "Virgil van Dijk", "nationality": "Netherlands", "position": "DEF", "jersey_number": 4, "age": 33, "height_cm": 193, "weight_kg": 92, "team_id": 3, "goals": 3, "assists": 2, "appearances": 33, "yellow_cards": 3, "red_cards": 0, "minutes_played": 2950},
        {"name": "Trent Alexander-Arnold", "nationality": "England", "position": "DEF", "jersey_number": 66, "age": 25, "height_cm": 175, "weight_kg": 69, "team_id": 3, "goals": 2, "assists": 10, "appearances": 31, "yellow_cards": 4, "red_cards": 0, "minutes_played": 2600},
        {"name": "Alisson", "nationality": "Brazil", "position": "GK", "jersey_number": 1, "age": 31, "height_cm": 191, "weight_kg": 91, "team_id": 3, "goals": 0, "assists": 1, "appearances": 30, "yellow_cards": 0, "red_cards": 0, "minutes_played": 2700},
        
        # Aston Villa
        {"name": "Ollie Watkins", "nationality": "England", "position": "FWD", "jersey_number": 11, "age": 28, "height_cm": 180, "weight_kg": 70, "team_id": 4, "goals": 19, "assists": 13, "appearances": 35, "yellow_cards": 4, "red_cards": 0, "minutes_played": 3000},
        {"name": "Leon Bailey", "nationality": "Jamaica", "position": "FWD", "jersey_number": 31, "age": 27, "height_cm": 178, "weight_kg": 74, "team_id": 4, "goals": 10, "assists": 9, "appearances": 32, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2300},
        
        # Tottenham
        {"name": "Son Heung-min", "nationality": "South Korea", "position": "FWD", "jersey_number": 7, "age": 31, "height_cm": 183, "weight_kg": 78, "team_id": 5, "goals": 17, "assists": 10, "appearances": 35, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2900},
        {"name": "James Maddison", "nationality": "England", "position": "MID", "jersey_number": 10, "age": 27, "height_cm": 175, "weight_kg": 73, "team_id": 5, "goals": 7, "assists": 9, "appearances": 28, "yellow_cards": 5, "red_cards": 0, "minutes_played": 2200},
        
        # Chelsea
        {"name": "Cole Palmer", "nationality": "England", "position": "MID", "jersey_number": 20, "age": 22, "height_cm": 185, "weight_kg": 72, "team_id": 6, "goals": 22, "assists": 11, "appearances": 33, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2800},
        {"name": "Nicolas Jackson", "nationality": "Senegal", "position": "FWD", "jersey_number": 15, "age": 23, "height_cm": 182, "weight_kg": 75, "team_id": 6, "goals": 14, "assists": 5, "appearances": 34, "yellow_cards": 4, "red_cards": 0, "minutes_played": 2600},
        
        # Newcastle
        {"name": "Alexander Isak", "nationality": "Sweden", "position": "FWD", "jersey_number": 14, "age": 24, "height_cm": 192, "weight_kg": 80, "team_id": 7, "goals": 21, "assists": 3, "appearances": 30, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2500},
        {"name": "Bruno Guimaraes", "nationality": "Brazil", "position": "MID", "jersey_number": 39, "age": 26, "height_cm": 182, "weight_kg": 77, "team_id": 7, "goals": 7, "assists": 8, "appearances": 34, "yellow_cards": 6, "red_cards": 0, "minutes_played": 2900},
        
        # Manchester United
        {"name": "Marcus Rashford", "nationality": "England", "position": "FWD", "jersey_number": 10, "age": 26, "height_cm": 185, "weight_kg": 76, "team_id": 8, "goals": 8, "assists": 5, "appearances": 33, "yellow_cards": 3, "red_cards": 0, "minutes_played": 2400},
        {"name": "Bruno Fernandes", "nationality": "Portugal", "position": "MID", "jersey_number": 8, "age": 29, "height_cm": 179, "weight_kg": 69, "team_id": 8, "goals": 10, "assists": 8, "appearances": 35, "yellow_cards": 7, "red_cards": 1, "minutes_played": 3050},
        
        # West Ham
        {"name": "Jarrod Bowen", "nationality": "England", "position": "FWD", "jersey_number": 20, "age": 27, "height_cm": 175, "weight_kg": 72, "team_id": 9, "goals": 12, "assists": 6, "appearances": 33, "yellow_cards": 3, "red_cards": 0, "minutes_played": 2700},
        
        # Brighton
        {"name": "Kaoru Mitoma", "nationality": "Japan", "position": "FWD", "jersey_number": 22, "age": 27, "height_cm": 178, "weight_kg": 71, "team_id": 10, "goals": 7, "assists": 5, "appearances": 28, "yellow_cards": 2, "red_cards": 0, "minutes_played": 2100},
    ]
    
    for pd in players_data:
        player = Player(**pd)
        db.add(player)
    db.flush()
    
    # Create sample matches for 2024-2025 season
    matches_data = [
        # Matchday 1
        {"home_team_id": 1, "away_team_id": 6, "match_date": date(2024, 8, 18), "season": "2024-2025", "competition": "Premier League", "venue": "Etihad Stadium", "home_score": 2, "away_score": 0, "status": "completed", "home_possession": 62, "away_possession": 38, "home_shots": 18, "away_shots": 7, "home_shots_on_target": 8, "away_shots_on_target": 2, "home_corners": 7, "away_corners": 3, "home_fouls": 9, "away_fouls": 12, "attendance": 53400},
        {"home_team_id": 2, "away_team_id": 10, "match_date": date(2024, 8, 17), "season": "2024-2025", "competition": "Premier League", "venue": "Emirates Stadium", "home_score": 3, "away_score": 1, "status": "completed", "home_possession": 58, "away_possession": 42, "home_shots": 15, "away_shots": 10, "home_shots_on_target": 7, "away_shots_on_target": 4, "home_corners": 6, "away_corners": 5, "home_fouls": 11, "away_fouls": 8, "attendance": 60260},
        {"home_team_id": 3, "away_team_id": 9, "match_date": date(2024, 8, 17), "season": "2024-2025", "competition": "Premier League", "venue": "Anfield", "home_score": 3, "away_score": 0, "status": "completed", "home_possession": 65, "away_possession": 35, "home_shots": 20, "away_shots": 5, "home_shots_on_target": 9, "away_shots_on_target": 1, "home_corners": 8, "away_corners": 2, "home_fouls": 7, "away_fouls": 14, "attendance": 53394},
        {"home_team_id": 5, "away_team_id": 4, "match_date": date(2024, 8, 18), "season": "2024-2025", "competition": "Premier League", "venue": "Tottenham Hotspur Stadium", "home_score": 1, "away_score": 2, "status": "completed", "home_possession": 52, "away_possession": 48, "home_shots": 14, "away_shots": 12, "home_shots_on_target": 5, "away_shots_on_target": 6, "home_corners": 5, "away_corners": 4, "home_fouls": 10, "away_fouls": 11, "attendance": 62850},
        {"home_team_id": 7, "away_team_id": 8, "match_date": date(2024, 8, 18), "season": "2024-2025", "competition": "Premier League", "venue": "St James' Park", "home_score": 2, "away_score": 1, "status": "completed", "home_possession": 45, "away_possession": 55, "home_shots": 11, "away_shots": 13, "home_shots_on_target": 5, "away_shots_on_target": 4, "home_corners": 4, "away_corners": 6, "home_fouls": 13, "away_fouls": 10, "attendance": 52258},
        
        # Matchday 2
        {"home_team_id": 6, "away_team_id": 3, "match_date": date(2024, 8, 25), "season": "2024-2025", "competition": "Premier League", "venue": "Stamford Bridge", "home_score": 1, "away_score": 1, "status": "completed", "home_possession": 48, "away_possession": 52, "home_shots": 12, "away_shots": 14, "home_shots_on_target": 4, "away_shots_on_target": 5, "home_corners": 5, "away_corners": 6, "home_fouls": 11, "away_fouls": 9, "attendance": 40173},
        {"home_team_id": 4, "away_team_id": 1, "match_date": date(2024, 8, 24), "season": "2024-2025", "competition": "Premier League", "venue": "Villa Park", "home_score": 1, "away_score": 3, "status": "completed", "home_possession": 40, "away_possession": 60, "home_shots": 9, "away_shots": 17, "home_shots_on_target": 3, "away_shots_on_target": 8, "home_corners": 3, "away_corners": 8, "home_fouls": 12, "away_fouls": 7, "attendance": 42682},
        {"home_team_id": 8, "away_team_id": 2, "match_date": date(2024, 8, 25), "season": "2024-2025", "competition": "Premier League", "venue": "Old Trafford", "home_score": 0, "away_score": 2, "status": "completed", "home_possession": 44, "away_possession": 56, "home_shots": 10, "away_shots": 16, "home_shots_on_target": 3, "away_shots_on_target": 7, "home_corners": 4, "away_corners": 7, "home_fouls": 13, "away_fouls": 8, "attendance": 73200},
        {"home_team_id": 9, "away_team_id": 5, "match_date": date(2024, 8, 24), "season": "2024-2025", "competition": "Premier League", "venue": "London Stadium", "home_score": 2, "away_score": 2, "status": "completed", "home_possession": 46, "away_possession": 54, "home_shots": 13, "away_shots": 15, "home_shots_on_target": 5, "away_shots_on_target": 6, "home_corners": 4, "away_corners": 5, "home_fouls": 10, "away_fouls": 11, "attendance": 62500},
        {"home_team_id": 10, "away_team_id": 7, "match_date": date(2024, 8, 25), "season": "2024-2025", "competition": "Premier League", "venue": "Amex Stadium", "home_score": 0, "away_score": 1, "status": "completed", "home_possession": 55, "away_possession": 45, "home_shots": 14, "away_shots": 8, "home_shots_on_target": 4, "away_shots_on_target": 3, "home_corners": 7, "away_corners": 3, "home_fouls": 8, "away_fouls": 12, "attendance": 31800},
        
        # Matchday 3
        {"home_team_id": 1, "away_team_id": 3, "match_date": date(2024, 9, 1), "season": "2024-2025", "competition": "Premier League", "venue": "Etihad Stadium", "home_score": 1, "away_score": 1, "status": "completed", "home_possession": 55, "away_possession": 45, "home_shots": 16, "away_shots": 12, "home_shots_on_target": 6, "away_shots_on_target": 5, "home_corners": 6, "away_corners": 5, "home_fouls": 9, "away_fouls": 10, "attendance": 53400},
        {"home_team_id": 2, "away_team_id": 5, "match_date": date(2024, 9, 1), "season": "2024-2025", "competition": "Premier League", "venue": "Emirates Stadium", "home_score": 2, "away_score": 1, "status": "completed", "home_possession": 60, "away_possession": 40, "home_shots": 17, "away_shots": 9, "home_shots_on_target": 7, "away_shots_on_target": 3, "home_corners": 7, "away_corners": 3, "home_fouls": 8, "away_fouls": 13, "attendance": 60260},
        {"home_team_id": 7, "away_team_id": 4, "match_date": date(2024, 9, 1), "season": "2024-2025", "competition": "Premier League", "venue": "St James' Park", "home_score": 3, "away_score": 0, "status": "completed", "home_possession": 48, "away_possession": 52, "home_shots": 14, "away_shots": 11, "home_shots_on_target": 7, "away_shots_on_target": 3, "home_corners": 5, "away_corners": 6, "home_fouls": 11, "away_fouls": 9, "attendance": 52258},
        {"home_team_id": 6, "away_team_id": 8, "match_date": date(2024, 9, 1), "season": "2024-2025", "competition": "Premier League", "venue": "Stamford Bridge", "home_score": 2, "away_score": 0, "status": "completed", "home_possession": 57, "away_possession": 43, "home_shots": 15, "away_shots": 8, "home_shots_on_target": 6, "away_shots_on_target": 2, "home_corners": 6, "away_corners": 3, "home_fouls": 9, "away_fouls": 14, "attendance": 40173},
        {"home_team_id": 9, "away_team_id": 10, "match_date": date(2024, 9, 1), "season": "2024-2025", "competition": "Premier League", "venue": "London Stadium", "home_score": 1, "away_score": 3, "status": "completed", "home_possession": 42, "away_possession": 58, "home_shots": 10, "away_shots": 16, "home_shots_on_target": 3, "away_shots_on_target": 7, "home_corners": 3, "away_corners": 7, "home_fouls": 12, "away_fouls": 8, "attendance": 62500},
        
        # Matchday 4
        {"home_team_id": 3, "away_team_id": 2, "match_date": date(2024, 9, 14), "season": "2024-2025", "competition": "Premier League", "venue": "Anfield", "home_score": 2, "away_score": 2, "status": "completed", "home_possession": 50, "away_possession": 50, "home_shots": 18, "away_shots": 15, "home_shots_on_target": 7, "away_shots_on_target": 6, "home_corners": 7, "away_corners": 6, "home_fouls": 10, "away_fouls": 10, "attendance": 53394},
        {"home_team_id": 5, "away_team_id": 7, "match_date": date(2024, 9, 15), "season": "2024-2025", "competition": "Premier League", "venue": "Tottenham Hotspur Stadium", "home_score": 2, "away_score": 1, "status": "completed", "home_possession": 54, "away_possession": 46, "home_shots": 14, "away_shots": 11, "home_shots_on_target": 6, "away_shots_on_target": 4, "home_corners": 5, "away_corners": 4, "home_fouls": 9, "away_fouls": 12, "attendance": 62850},
        {"home_team_id": 1, "away_team_id": 4, "match_date": date(2024, 9, 14), "season": "2024-2025", "competition": "Premier League", "venue": "Etihad Stadium", "home_score": 4, "away_score": 1, "status": "completed", "home_possession": 64, "away_possession": 36, "home_shots": 22, "away_shots": 8, "home_shots_on_target": 10, "away_shots_on_target": 3, "home_corners": 9, "away_corners": 2, "home_fouls": 7, "away_fouls": 13, "attendance": 53400},
        {"home_team_id": 10, "away_team_id": 8, "match_date": date(2024, 9, 14), "season": "2024-2025", "competition": "Premier League", "venue": "Amex Stadium", "home_score": 2, "away_score": 1, "status": "completed", "home_possession": 56, "away_possession": 44, "home_shots": 13, "away_shots": 10, "home_shots_on_target": 5, "away_shots_on_target": 4, "home_corners": 6, "away_corners": 4, "home_fouls": 8, "away_fouls": 11, "attendance": 31800},
        {"home_team_id": 6, "away_team_id": 9, "match_date": date(2024, 9, 15), "season": "2024-2025", "competition": "Premier League", "venue": "Stamford Bridge", "home_score": 3, "away_score": 0, "status": "completed", "home_possession": 60, "away_possession": 40, "home_shots": 17, "away_shots": 6, "home_shots_on_target": 8, "away_shots_on_target": 1, "home_corners": 7, "away_corners": 2, "home_fouls": 8, "away_fouls": 15, "attendance": 40173},
    ]
    
    for md in matches_data:
        match = Match(**md)
        db.add(match)
    
    db.commit()
    return True
