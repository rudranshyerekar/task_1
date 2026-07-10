"""
Async database engine and session factory for MySQL via aiomysql.

Usage in FastAPI endpoints:
    from app.core.database import get_db

    @router.get("/items")
    async def list_items(db: AsyncSession = Depends(get_db)):
        ...

All SQLAlchemy models inherit from `Base` defined here.
"""

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# ── Async engine (aiomysql) ─────────────────────────────────────────────────
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,  # Set to True for SQL debug logging
    pool_pre_ping=True,  # Verify connections before use (handles MySQL disconnects)
    pool_recycle=3600,  # Recycle connections every hour (MySQL wait_timeout default is 28800)
    pool_size=10,
    max_overflow=20,
)

# ── Session factory ─────────────────────────────────────────────────────────
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent lazy-load issues after commit
)


# ── Declarative Base ────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models in the app."""
    pass


# ── Dependency for FastAPI ──────────────────────────────────────────────────
async def get_db():
    """
    Async generator that yields a database session.
    Automatically closes the session when the request is done.

    Usage:
        db: AsyncSession = Depends(get_db)
    """
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
