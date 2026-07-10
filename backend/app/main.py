"""
FastAPI application entry point.

Configures the app instance, CORS, routers, and startup/shutdown lifecycle.
Run with:  uvicorn app.main:app --reload --port 8000
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import engine

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


# ── Lifespan (startup / shutdown) ───────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup: log config, verify DB connection pool is ready.
    Shutdown: dispose the async engine cleanly.
    """
    logger.info("=" * 60)
    logger.info("  AI-First CRM — HCP Module — Starting Up")
    logger.info("=" * 60)
    logger.info(f"  Database : {settings.DATABASE_URL.split('@')[-1]}")  # Log host only, not creds
    logger.info(f"  LLM Model: {settings.GROQ_MODEL_NAME}")
    logger.info(f"  CORS     : {settings.cors_origins_list}")
    logger.info("=" * 60)

    yield  # App is running

    # Shutdown: clean up DB connections
    logger.info("Shutting down — disposing database engine...")
    await engine.dispose()
    logger.info("Shutdown complete.")


# ── App Instance ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI-First CRM — HCP Module",
    description=(
        "Log Interaction Screen for pharma field reps. "
        "Supports structured form entry and conversational AI-driven logging "
        "via a LangGraph agent backed by Groq LLM."
    ),
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS Middleware ──────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"] + settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routers ──────────────────────────────────────────────────────────────────
from app.api import hcp, product, interaction
app.include_router(hcp.router,         prefix="/api", tags=["HCPs"])
app.include_router(product.router,     prefix="/api", tags=["Products"])
app.include_router(interaction.router, prefix="/api", tags=["Interactions"])

# Agent router — will be enabled in Phase 4
from app.api import agent
app.include_router(agent.router,       prefix="/api/agent", tags=["Agent"])

# Insights router — AI summaries, next best actions, follow-up management
from app.api import insights
app.include_router(insights.router,    prefix="/api", tags=["Insights"])


# ── Health Check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["System"])
async def health_check():
    """Basic health check endpoint."""
    return {
        "status": "healthy",
        "service": "ai-crm-hcp-module",
        "model": settings.GROQ_MODEL_NAME,
    }


@app.get("/", tags=["System"])
async def root():
    """Root redirect info."""
    return {
        "message": "AI-First CRM — HCP Module API",
        "docs": "/docs",
        "health": "/health",
    }
