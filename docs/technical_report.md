# Technical Report: Football Analytics API

**Module**: XJCO3011 — Web Services and Web Data  
**Project**: Football Analytics API — A RESTful Web Service for Football Statistics  
**GitHub Repository**: https://github.com/username/football-analytics-api  
**API Documentation**: Available at `/docs` (Swagger UI) and as PDF in `docs/` directory  

---

## 1. Introduction

This project implements a RESTful Web API for football match statistics and performance analytics. The API enables users to manage teams, players, and match data while providing analytical endpoints for league tables, top scorers, head-to-head comparisons, and season summaries. It is designed to serve as a backend data service for football analytics applications, sports journalism platforms, or fantasy football tools.

## 2. Architecture and Design Decisions

### 2.1 Technology Stack

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Framework | FastAPI 0.115 | Auto OpenAPI docs; built-in Pydantic validation; async ASGI performance |
| ORM | SQLAlchemy 2.0 | Industry-standard; supports complex queries and relationships |
| Database | SQLite | Zero-configuration; portable single-file database; full SQL compliance |
| Auth | PyJWT + bcrypt | Stateless JWT tokens; secure password hashing; no session storage |
| Validation | Pydantic v2 | Declarative schemas; automatic request/response serialisation |
| Testing | Pytest | Isolated test database; comprehensive assertions; industry standard |

FastAPI was preferred over Django REST Framework for its lower boilerplate and native OpenAPI generation, and over Flask for its built-in validation without additional extensions.

### 2.2 Application Architecture

The application follows a **layered architecture** with four layers. The **Models Layer** defines SQLAlchemy ORM models (User, Team, Player, Match) with foreign key relationships. The **Schemas Layer** uses Pydantic for request validation and response serialisation, with separate Create, Update, and Response schemas per entity. The **Routes Layer** organises 22 endpoints across five router modules (Auth, Teams, Players, Matches, Analytics), all prefixed under `/api/v1/`. The **Utilities Layer** centralises authentication logic, password hashing, and JWT management.

### 2.3 Database Design

The schema comprises four normalised tables: **Users** (credentials with bcrypt hashing and role flags), **Teams** (name, country, league, stadium), **Players** (linked to Teams via FK; stores goals, assists, appearances, cards), and **Matches** (references two Teams; stores scores, possession, shots, corners, fouls, attendance). This design avoids redundancy and enables efficient analytical queries.

## 3. API Design and Implementation

The API exposes 22 endpoints: 15 CRUD endpoints for Teams, Players, and Matches with pagination, filtering, searching, and sorting; 6 analytics endpoints (league table, top scorers, top assists, head-to-head, season summary, player comparison); and 3 authentication endpoints (register, login, profile). All follow RESTful conventions with appropriate HTTP methods and status codes.

The authentication system uses JWT Bearer tokens. Upon login, the server issues a signed token with username and expiration. Protected endpoints validate tokens via a FastAPI dependency. Write operations require authentication while read operations remain public. Security includes bcrypt hashing, token expiration, and Pydantic field-level constraints.

Error handling operates at multiple levels: Pydantic validation (422), route-level business logic checks (400, 404, 409), and a global exception handler (500). All errors return consistent JSON with a `detail` field.

## 4. Testing

The test suite comprises **35 automated tests** across six classes:

| Test Class | Tests | Coverage |
|------------|-------|----------|
| TestAuthentication | 9 | Registration, login, token validation, profile access |
| TestTeams | 8 | CRUD, duplicate detection, filtering, search |
| TestPlayers | 5 | CRUD, position validation, sorting |
| TestMatches | 4 | CRUD, same-team validation, filtering |
| TestAnalytics | 4 | League table, top scorers, season summary, comparison |
| TestEdgeCases | 4 | Pagination, search, root/health endpoints |

Tests use an isolated in-memory SQLite database for independence between runs.

## 5. Challenges, Limitations, and Future Improvements

The primary challenge was designing analytics endpoints to compute league tables efficiently from normalised match data. The solution iterates through completed matches and aggregates per-team results, acceptable for current scale but requiring caching for production. A bcrypt version compatibility issue was resolved by pinning to version 4.0.1.

**Limitations** include SQLite's lack of concurrent write support, absence of rate limiting, static player statistics (not derived from match events), and no caching layer. **Future improvements** would include WebSocket real-time updates, a match events model for dynamic statistics, external data source integration, cloud deployment with PostgreSQL and Redis, and GraphQL support.

## 6. GenAI Declaration

Generative AI tools were used as a primary development aid in accordance with the GREEN GenAI policy. AI assisted with code scaffolding, debugging, test generation, and documentation drafting. All generated code was reviewed, tested, and adapted. The developer maintains full understanding of all implemented functionality.

---

*Report prepared for XJCO3011 Web Services and Web Data, 2025-2026.*
