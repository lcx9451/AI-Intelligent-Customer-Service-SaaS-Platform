"""Async SQLAlchemy engine and session management with auto environment detection."""

from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import get_settings

from app.core.logging import get_logger
logger = get_logger()

settings = get_settings()

def _create_engine():
    """Create engine with environment-specific parameters."""
    common_params = {
        "pool_pre_ping": True,
        "pool_recycle": 3600,
        "echo": settings.debug,
    }
    
    if settings.is_local:
        # SQLite doesn't support pool_size/max_overflow
        engine = create_async_engine(
            settings.database_url,
            **common_params,
        )
        logger.info(f"📦 Local mode: Using SQLite database")
    else:
        engine = create_async_engine(
            settings.database_url,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            **common_params,
        )
        logger.info(f"🚀 Production mode: Using PostgreSQL (pool_size={settings.database_pool_size})")
    
    return engine

engine = _create_engine()

async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency that provides an async database session."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
