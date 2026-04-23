import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["DEPLOY_MODE"] = "local"

from app.core.config import get_settings, reload_settings

reload_settings()
settings = get_settings()

print(f"DEPLOY_MODE env: {os.getenv('DEPLOY_MODE')}")
print(f"QWEN_API_KEY from env: {os.getenv('QWEN_API_KEY')[:20] if os.getenv('QWEN_API_KEY') else 'NOT SET'}")
print(f"Settings QWEN_API_KEY: {settings.qwen_api_key[:20] if settings.qwen_api_key else 'EMPTY'}")
print(f"QWEN_MODEL: {settings.qwen_model}")
