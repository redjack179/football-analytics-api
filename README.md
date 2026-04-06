# Football Analytics API

A RESTful Web API for football (soccer) match statistics and performance analytics, built with **FastAPI**, **SQLAlchemy**, and **SQLite**. This project provides comprehensive CRUD operations for teams, players, and matches, along with analytical endpoints for league tables, top scorers, head-to-head comparisons, and season summaries.

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Authentication](#authentication)
- [API Endpoints](#api-endpoints)
- [Testing](#testing)
- [Sample Data](#sample-data)
- [Design Decisions](#design-decisions)

## Features

- **Full CRUD Operations** for Teams, Players, and Matches
- **JWT Authentication** with user registration and login
- **Analytical Endpoints**: League tables, top scorers, top assists, head-to-head comparisons, season summaries, and player comparisons
- **Pagination & Filtering** on all list endpoints
- **Search Functionality** across teams and players
- **Input Validation** using Pydantic schemas with comprehensive constraints
- **Auto-generated API Documentation** via Swagger UI and ReDoc
- **Comprehensive Test Suite** with 35 automated tests
- **Sample Data Seeding** with realistic Premier League data

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI 0.115 | High-performance async web framework |
| ORM | SQLAlchemy 2.0 | Database abstraction and modeling |
| Database | SQLite | Lightweight SQL database |
| Authentication | PyJWT + Passlib | JWT tokens and bcrypt password hashing |
| Validation | Pydantic v2 | Request/response data validation |
| Testing | Pytest | Automated test suite |
| Server | Uvicorn | ASGI server |

## Project Structure

```
football-analytics-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── config.py             # Configuration settings
│   ├── database.py           # Database connection setup
│   ├── seed_data.py          # Sample data seeding
│   ├── models/               # SQLAlchemy ORM models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── team.py
│   │   ├── player.py
│   │   └── match.py
│   ├── schemas/              # Pydantic validation schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── team.py
│   │   ├── player.py
│   │   ├── match.py
│   │   └── common.py
│   ├── routes/               # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── teams.py
│   │   ├── players.py
│   │   ├── matches.py
│   │   └── analytics.py
│   └── utils/                # Utility modules
│       ├── __init__.py
│       └── auth.py
├── tests/
│   └── test_api.py           # Comprehensive test suite
├── docs/
│   ├── openapi.json          # OpenAPI specification
│   └── Football_Analytics_API_Documentation.pdf
├── requirements.txt
└── README.md
```

## Installation & Setup

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Steps

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd football-analytics-api
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

Start the development server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

On first startup, the database is automatically created and seeded with sample Premier League data.

## API Documentation

Once the server is running, interactive API documentation is available at:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **OpenAPI JSON**: [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

A PDF version of the API documentation is also available in the `docs/` directory.

## Authentication

The API uses JWT (JSON Web Token) Bearer authentication.

### Register a new account:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "myuser", "email": "user@example.com", "password": "mypassword"}'
```

### Login to get a token:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "myuser", "password": "mypassword"}'
```

### Use the token for authenticated requests:
```bash
curl -X POST http://localhost:8000/api/v1/teams/ \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "New Team", "country": "England", "league": "Premier League"}'
```

### Demo Accounts

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| demo | demo123 | User |

## API Endpoints

### Authentication (`/api/v1/auth`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Login and get JWT token | No |
| GET | `/auth/me` | Get current user profile | Yes |

### Teams (`/api/v1/teams`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/teams/` | List all teams (paginated, filterable) | No |
| GET | `/teams/{id}` | Get team by ID | No |
| POST | `/teams/` | Create a new team | Yes |
| PUT | `/teams/{id}` | Update a team | Yes |
| DELETE | `/teams/{id}` | Delete a team | Yes |
| GET | `/teams/{id}/stats` | Get team statistics | No |
| GET | `/teams/{id}/players` | Get team's players | No |

### Players (`/api/v1/players`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/players/` | List all players (paginated, filterable, sortable) | No |
| GET | `/players/{id}` | Get player by ID | No |
| POST | `/players/` | Create a new player | Yes |
| PUT | `/players/{id}` | Update a player | Yes |
| DELETE | `/players/{id}` | Delete a player | Yes |

### Matches (`/api/v1/matches`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/matches/` | List all matches (paginated, filterable) | No |
| GET | `/matches/{id}` | Get match by ID | No |
| POST | `/matches/` | Create a new match | Yes |
| PUT | `/matches/{id}` | Update a match | Yes |
| DELETE | `/matches/{id}` | Delete a match | Yes |

### Analytics (`/api/v1/analytics`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/analytics/league-table` | Generate league standings | No |
| GET | `/analytics/top-scorers` | Get top goal scorers | No |
| GET | `/analytics/top-assists` | Get top assist providers | No |
| GET | `/analytics/head-to-head` | Compare two teams | No |
| GET | `/analytics/season-summary` | Season aggregate statistics | No |
| GET | `/analytics/player-comparison` | Compare two players | No |

## Testing

Run the full test suite:

```bash
pytest tests/test_api.py -v
```

The test suite includes **35 tests** covering:

- Authentication (register, login, token validation)
- Team CRUD operations
- Player CRUD operations
- Match CRUD operations
- Analytics endpoints
- Edge cases (pagination, search, error handling)

## Sample Data

The application automatically seeds the database with:

- **10 Premier League teams** (Manchester City, Arsenal, Liverpool, etc.)
- **27 players** with realistic statistics
- **20 matches** across 4 matchdays of the 2024-2025 season
- **2 demo user accounts** (admin and demo)

## Design Decisions

1. **FastAPI over Flask/Django**: Chosen for automatic OpenAPI documentation generation, built-in request validation via Pydantic, and high performance with async support.

2. **SQLite over PostgreSQL/MySQL**: Selected for portability and zero-configuration setup, making the project easy to run without external database services.

3. **JWT Authentication**: Provides stateless authentication suitable for RESTful APIs, with token-based access control for write operations while keeping read endpoints public.

4. **Layered Architecture**: Separation of models, schemas, routes, and utilities follows clean architecture principles, improving maintainability and testability.

5. **Analytical Endpoints**: Beyond basic CRUD, the analytics endpoints demonstrate data aggregation capabilities, providing league tables, rankings, and statistical comparisons computed from the underlying data.
