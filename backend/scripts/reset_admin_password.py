"""Reset admin password to admin123456."""

import asyncio
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import text

from app.core.config import get_settings
from app.core.security import hash_password


async def reset_password() -> None:
    settings = get_settings()
    engine = create_async_engine(settings.database_url, echo=True)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    new_hash = hash_password("admin123456")
    print(f"New hash: {new_hash}")

    async with async_session() as session:
        await session.execute(
            text("UPDATE users SET hashed_password = :pwd WHERE email = :email"),
            {"pwd": new_hash, "email": "admin@example.com"},
        )
        await session.commit()
        print("Admin password reset to: admin123456")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(reset_password())
