import asyncio
import traceback
import sys
import os
os.environ["DEPLOY_MODE"] = "local"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.chat_service import chat_service
from app.db.session import async_session_factory

async def test():
    async with async_session_factory() as db:
        try:
            result = await chat_service.chat(
                db, "你好", language="zh-CN", channel="website"
            )
            print("Success:", result)
            await db.commit()
        except Exception as e:
            print("Error:", e)
            traceback.print_exc()

asyncio.run(test())
