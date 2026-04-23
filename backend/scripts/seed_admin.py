"""Seed script to create default admin user in the database."""

import asyncio
import sys
import os
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.models.base import Base
from app.models.user import User, UserRole


async def seed_database() -> None:
    """Create default admin user if it doesn't exist."""
    settings = get_settings()

    engine = create_async_engine(settings.database_url, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        print("Database tables created/verified.")

    async with async_session() as session:
        stmt = select(User).where(User.email == "admin@example.com", User.is_deleted == False)
        result = await session.execute(stmt)
        existing_user = result.scalar_one_or_none()

        if existing_user:
            print("Admin user already exists.")
        else:
            admin_user = User(
                email="admin@example.com",
                hashed_password=hash_password("admin123456"),
                full_name="System Administrator",
                role=UserRole.SUPER_ADMIN,
                is_active=True,
                tenant_id="00000000-0000-0000-0000-000000000000",
            )
            session.add(admin_user)
            await session.commit()
            print("Default admin user created successfully!")
            print("  Email: admin@example.com")
            print("  Password: admin123456")
            print("  Role: super_admin")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
