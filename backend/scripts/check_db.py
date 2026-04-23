"""Check database tables."""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine


async def check():
    engine = create_async_engine(
        "postgresql+asyncpg://postgres:postgres@localhost:5432/ai_customer"
    )
    async with engine.connect() as conn:
        result = await conn.execute(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"
        )
        tables = [row[0] for row in result]
        print("Tables in database:", tables)
    await engine.dispose()


asyncio.run(check())
