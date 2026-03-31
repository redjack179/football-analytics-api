"""
Football Analytics API - Main Application Entry Point

A RESTful API for football match statistics and performance analytics,
built with FastAPI, SQLAlchemy, and SQLite.

Features:
- Full CRUD operations for Teams, Players, and Matches
- JWT-based authentication
- Analytical endpoints: league tables, top scorers, head-to-head comparisons
- Comprehensive API documentation via Swagger UI and ReDoc
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from app.config import settings
from app.database import init_db, SessionLocal
from app.routes import auth, teams, players, matches, analytics
from app.seed_data import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: initialize database and seed data on startup."""
    init_db()
    # Seed sample data
    db = SessionLocal()
    try:
        seeded = seed_database(db)
        if seeded:
            print("Database seeded with sample Premier League data.")
        else:
            print("Database already contains data, skipping seed.")
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    contact={
        "name": "Football Analytics API",
        "email": "support@footballapi.com",
    },
    license_info={
        "name": "MIT License",
    },
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time, 4))
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc) if settings.APP_VERSION == "1.0.0" else "An unexpected error occurred",
        },
    )


# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(teams.router, prefix="/api/v1")
app.include_router(players.router, prefix="/api/v1")
app.include_router(matches.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")


@app.get("/", tags=["Root"])
def root():
    """API root endpoint with welcome message and links."""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "documentation": {
            "swagger_ui": "/docs",
            "redoc": "/redoc",
            "openapi_json": "/openapi.json",
        },
        "endpoints": {
            "auth": "/api/v1/auth",
            "teams": "/api/v1/teams",
            "players": "/api/v1/players",
            "matches": "/api/v1/matches",
            "analytics": "/api/v1/analytics",
        },
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.APP_VERSION}
