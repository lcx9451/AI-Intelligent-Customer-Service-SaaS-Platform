import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ["DEPLOY_MODE"] = "local"

from dotenv import load_dotenv
load_dotenv()

import openai
from app.core.config import get_settings

settings = get_settings()
print(f"QWEN_API_KEY loaded: {'YES' if settings.qwen_api_key else 'NO'}")
print(f"QWEN_MODEL: {settings.qwen_model}")
print(f"QWEN_BASE_URL: {settings.qwen_base_url}")

import asyncio

async def test():
    client = openai.AsyncOpenAI(
        api_key=settings.qwen_api_key,
        base_url=settings.qwen_base_url,
    )
    try:
        r = await client.chat.completions.create(
            model=settings.qwen_model,
            messages=[{"role": "user", "content": "有什么好的产品推荐？请用中文回答。"}],
            temperature=0.3,
            max_tokens=200,
            timeout=15,
        )
        print("Response:", r.choices[0].message.content)
    except Exception as e:
        print(f"Error: {e}")

asyncio.run(test())
