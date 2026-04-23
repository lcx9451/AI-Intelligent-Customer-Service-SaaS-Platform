"""Debug sessions query."""
import asyncio
from app.db.session import async_session


async def debug():
    async with async_session() as db:
        try:
            from app.models.session import Session
            from sqlalchemy import select, func
            from app.models.session import SessionStatus

            conditions = [Session.is_deleted == False]
            # Try simple count first
            total_stmt = select(func.count(Session.id)).where(*conditions)
            result = await db.execute(total_stmt)
            total = result.scalar()
            print(f"Count result: {total}")

            # Try select
            query = select(Session).where(*conditions).order_by(Session.created_at.desc()).limit(5)
            result = await db.execute(query)
            rows = result.scalars().all()
            print(f"Select result: {len(rows)} rows")
            for r in rows:
                print(f"  id={r.id}, channel={r.channel}, status={r.status}")
        except Exception as e:
            print(f"Error: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()


asyncio.run(debug())
