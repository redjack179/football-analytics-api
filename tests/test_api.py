"""
Comprehensive test suite for the Football Analytics API.
Tests cover authentication, CRUD operations, analytics endpoints,
error handling, and edge cases.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    """Create tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def get_auth_token(username="testadmin", password="password123", is_admin=True):
    """Helper to register a user and get auth token."""
    client.post("/api/v1/auth/register", json={
        "username": username,
        "email": f"{username}@test.com",
        "password": password,
    })
    # If admin, we need to manually set it (in real app, this would be done via DB)
    resp = client.post("/api/v1/auth/login", json={
        "username": username,
        "password": password,
    })
    return resp.json()["access_token"]


class TestAuthentication:
    """Test suite for authentication endpoints."""

    def test_register_success(self):
        resp = client.post("/api/v1/auth/register", json={
            "username": "newuser",
            "email": "new@test.com",
            "password": "password123",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == "newuser"
        assert data["email"] == "new@test.com"
        assert "hashed_password" not in data

    def test_register_duplicate_username(self):
        client.post("/api/v1/auth/register", json={
            "username": "dupuser",
            "email": "dup1@test.com",
            "password": "password123",
        })
        resp = client.post("/api/v1/auth/register", json={
            "username": "dupuser",
            "email": "dup2@test.com",
            "password": "password123",
        })
        assert resp.status_code == 409

    def test_register_duplicate_email(self):
        client.post("/api/v1/auth/register", json={
            "username": "user1",
            "email": "same@test.com",
            "password": "password123",
        })
        resp = client.post("/api/v1/auth/register", json={
            "username": "user2",
            "email": "same@test.com",
            "password": "password123",
        })
        assert resp.status_code == 409

    def test_login_success(self):
        client.post("/api/v1/auth/register", json={
            "username": "loginuser",
            "email": "login@test.com",
            "password": "password123",
        })
        resp = client.post("/api/v1/auth/login", json={
            "username": "loginuser",
            "password": "password123",
        })
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self):
        client.post("/api/v1/auth/register", json={
            "username": "wrongpw",
            "email": "wrongpw@test.com",
            "password": "password123",
        })
        resp = client.post("/api/v1/auth/login", json={
            "username": "wrongpw",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401

    def test_login_nonexistent_user(self):
        resp = client.post("/api/v1/auth/login", json={
            "username": "nonexistent",
            "password": "password123",
        })
        assert resp.status_code == 401

    def test_get_profile(self):
        token = get_auth_token("profileuser", "password123")
        resp = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["username"] == "profileuser"

    def test_get_profile_no_token(self):
        resp = client.get("/api/v1/auth/me")
        assert resp.status_code in [401, 403]

    def test_invalid_token(self):
        resp = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalidtoken"})
        assert resp.status_code == 401


class TestTeams:
    """Test suite for team CRUD operations."""

    def test_create_team(self):
        token = get_auth_token()
        resp = client.post("/api/v1/teams/", json={
            "name": "Test FC",
            "country": "England",
            "league": "Premier League",
            "founded_year": 2000,
            "stadium": "Test Stadium",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 201
        assert resp.json()["name"] == "Test FC"

    def test_create_team_unauthorized(self):
        resp = client.post("/api/v1/teams/", json={
            "name": "Unauth FC",
            "country": "England",
            "league": "Premier League",
        })
        assert resp.status_code in [401, 403]

    def test_create_duplicate_team(self):
        token = get_auth_token()
        client.post("/api/v1/teams/", json={
            "name": "Dup FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        resp = client.post("/api/v1/teams/", json={
            "name": "Dup FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 409

    def test_list_teams(self):
        token = get_auth_token()
        for i in range(3):
            client.post("/api/v1/teams/", json={
                "name": f"Team {i}",
                "country": "England",
                "league": "Premier League",
            }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get("/api/v1/teams/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_list_teams_with_filters(self):
        token = get_auth_token()
        client.post("/api/v1/teams/", json={
            "name": "English Team",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        client.post("/api/v1/teams/", json={
            "name": "Spanish Team",
            "country": "Spain",
            "league": "La Liga",
        }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get("/api/v1/teams/?country=England")
        assert resp.json()["total"] == 1
        
        resp = client.get("/api/v1/teams/?league=La Liga")
        assert resp.json()["total"] == 1

    def test_get_team(self):
        token = get_auth_token()
        create_resp = client.post("/api/v1/teams/", json={
            "name": "Get FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        team_id = create_resp.json()["id"]
        
        resp = client.get(f"/api/v1/teams/{team_id}")
        assert resp.status_code == 200
        assert resp.json()["name"] == "Get FC"

    def test_get_team_not_found(self):
        resp = client.get("/api/v1/teams/999")
        assert resp.status_code == 404

    def test_update_team(self):
        token = get_auth_token()
        create_resp = client.post("/api/v1/teams/", json={
            "name": "Update FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        team_id = create_resp.json()["id"]
        
        resp = client.put(f"/api/v1/teams/{team_id}", json={
            "stadium": "New Stadium",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["stadium"] == "New Stadium"

    def test_delete_team(self):
        token = get_auth_token()
        create_resp = client.post("/api/v1/teams/", json={
            "name": "Delete FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        team_id = create_resp.json()["id"]
        
        resp = client.delete(f"/api/v1/teams/{team_id}", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        
        resp = client.get(f"/api/v1/teams/{team_id}")
        assert resp.status_code == 404


class TestPlayers:
    """Test suite for player CRUD operations."""

    def _create_team(self, token):
        resp = client.post("/api/v1/teams/", json={
            "name": "Player Test FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        return resp.json()["id"]

    def test_create_player(self):
        token = get_auth_token()
        team_id = self._create_team(token)
        resp = client.post("/api/v1/players/", json={
            "name": "Test Player",
            "nationality": "England",
            "position": "FWD",
            "jersey_number": 9,
            "age": 25,
            "team_id": team_id,
            "goals": 10,
            "assists": 5,
            "appearances": 20,
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 201
        assert resp.json()["name"] == "Test Player"

    def test_create_player_invalid_position(self):
        token = get_auth_token()
        resp = client.post("/api/v1/players/", json={
            "name": "Bad Position",
            "nationality": "England",
            "position": "INVALID",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 400

    def test_list_players_sorted(self):
        token = get_auth_token()
        team_id = self._create_team(token)
        for i, goals in enumerate([5, 15, 10]):
            client.post("/api/v1/players/", json={
                "name": f"Player {i}",
                "nationality": "England",
                "position": "FWD",
                "team_id": team_id,
                "goals": goals,
                "appearances": 10,
            }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get("/api/v1/players/?sort_by=goals")
        items = resp.json()["items"]
        assert items[0]["goals"] >= items[1]["goals"]

    def test_update_player(self):
        token = get_auth_token()
        team_id = self._create_team(token)
        create_resp = client.post("/api/v1/players/", json={
            "name": "Update Player",
            "nationality": "England",
            "position": "MID",
            "team_id": team_id,
        }, headers={"Authorization": f"Bearer {token}"})
        player_id = create_resp.json()["id"]
        
        resp = client.put(f"/api/v1/players/{player_id}", json={
            "goals": 20,
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["goals"] == 20

    def test_delete_player(self):
        token = get_auth_token()
        team_id = self._create_team(token)
        create_resp = client.post("/api/v1/players/", json={
            "name": "Delete Player",
            "nationality": "England",
            "position": "DEF",
            "team_id": team_id,
        }, headers={"Authorization": f"Bearer {token}"})
        player_id = create_resp.json()["id"]
        
        resp = client.delete(f"/api/v1/players/{player_id}", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200


class TestMatches:
    """Test suite for match CRUD operations."""

    def _setup_teams(self, token):
        r1 = client.post("/api/v1/teams/", json={
            "name": "Home FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        r2 = client.post("/api/v1/teams/", json={
            "name": "Away FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        return r1.json()["id"], r2.json()["id"]

    def test_create_match(self):
        token = get_auth_token()
        t1, t2 = self._setup_teams(token)
        resp = client.post("/api/v1/matches/", json={
            "home_team_id": t1,
            "away_team_id": t2,
            "match_date": "2024-09-01",
            "season": "2024-2025",
            "competition": "Premier League",
            "home_score": 2,
            "away_score": 1,
            "status": "completed",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 201

    def test_create_match_same_teams(self):
        token = get_auth_token()
        t1, _ = self._setup_teams(token)
        resp = client.post("/api/v1/matches/", json={
            "home_team_id": t1,
            "away_team_id": t1,
            "match_date": "2024-09-01",
            "season": "2024-2025",
            "competition": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 422

    def test_list_matches_with_filters(self):
        token = get_auth_token()
        t1, t2 = self._setup_teams(token)
        client.post("/api/v1/matches/", json={
            "home_team_id": t1,
            "away_team_id": t2,
            "match_date": "2024-09-01",
            "season": "2024-2025",
            "competition": "Premier League",
            "status": "completed",
            "home_score": 1,
            "away_score": 0,
        }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get(f"/api/v1/matches/?team_id={t1}")
        assert resp.json()["total"] >= 1

    def test_update_match_score(self):
        token = get_auth_token()
        t1, t2 = self._setup_teams(token)
        create_resp = client.post("/api/v1/matches/", json={
            "home_team_id": t1,
            "away_team_id": t2,
            "match_date": "2024-09-01",
            "season": "2024-2025",
            "competition": "Premier League",
            "status": "scheduled",
        }, headers={"Authorization": f"Bearer {token}"})
        match_id = create_resp.json()["id"]
        
        resp = client.put(f"/api/v1/matches/{match_id}", json={
            "home_score": 3,
            "away_score": 2,
            "status": "completed",
        }, headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200
        assert resp.json()["home_score"] == 3


class TestAnalytics:
    """Test suite for analytics endpoints."""

    def _setup_data(self, token):
        t1 = client.post("/api/v1/teams/", json={
            "name": "Analytics FC",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"}).json()["id"]
        t2 = client.post("/api/v1/teams/", json={
            "name": "Stats United",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"}).json()["id"]
        
        client.post("/api/v1/matches/", json={
            "home_team_id": t1,
            "away_team_id": t2,
            "match_date": "2024-09-01",
            "season": "2024-2025",
            "competition": "Premier League",
            "home_score": 2,
            "away_score": 1,
            "status": "completed",
        }, headers={"Authorization": f"Bearer {token}"})
        
        client.post("/api/v1/players/", json={
            "name": "Top Scorer",
            "nationality": "England",
            "position": "FWD",
            "team_id": t1,
            "goals": 20,
            "assists": 10,
            "appearances": 30,
            "minutes_played": 2500,
        }, headers={"Authorization": f"Bearer {token}"})
        
        return t1, t2

    def test_league_table(self):
        token = get_auth_token()
        self._setup_data(token)
        resp = client.get("/api/v1/analytics/league-table?season=2024-2025&competition=Premier League")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["standings"]) == 2

    def test_top_scorers(self):
        token = get_auth_token()
        self._setup_data(token)
        resp = client.get("/api/v1/analytics/top-scorers?limit=5")
        assert resp.status_code == 200

    def test_season_summary(self):
        token = get_auth_token()
        self._setup_data(token)
        resp = client.get("/api/v1/analytics/season-summary?season=2024-2025&competition=Premier League")
        assert resp.status_code == 200
        assert resp.json()["total_matches"] >= 1

    def test_player_comparison(self):
        token = get_auth_token()
        t1, _ = self._setup_data(token)
        p2 = client.post("/api/v1/players/", json={
            "name": "Compare Player",
            "nationality": "Spain",
            "position": "MID",
            "team_id": t1,
            "goals": 10,
            "assists": 15,
            "appearances": 25,
            "minutes_played": 2000,
        }, headers={"Authorization": f"Bearer {token}"}).json()["id"]
        
        resp = client.get(f"/api/v1/analytics/player-comparison?player1_id=1&player2_id={p2}")
        assert resp.status_code == 200


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_pagination(self):
        token = get_auth_token()
        for i in range(5):
            client.post("/api/v1/teams/", json={
                "name": f"Page Team {i}",
                "country": "England",
                "league": "Premier League",
            }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get("/api/v1/teams/?page=1&page_size=2")
        data = resp.json()
        assert len(data["items"]) == 2
        assert data["total"] == 5
        assert data["total_pages"] == 3

    def test_search_functionality(self):
        token = get_auth_token()
        client.post("/api/v1/teams/", json={
            "name": "Manchester United",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        client.post("/api/v1/teams/", json={
            "name": "Liverpool",
            "country": "England",
            "league": "Premier League",
        }, headers={"Authorization": f"Bearer {token}"})
        
        resp = client.get("/api/v1/teams/?search=Manchester")
        assert resp.json()["total"] == 1

    def test_root_endpoint(self):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "endpoints" in resp.json()

    def test_health_endpoint(self):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "healthy"
