import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Check before loading config
print("BEFORE loading config:")
print(f"  DEPLOY_MODE: {os.environ.get('DEPLOY_MODE')}")
print(f"  DATABASE_URL: {os.environ.get('DATABASE_URL', 'NOT SET')}")
print(f"  CWD: {os.getcwd()}")

os.environ["DEPLOY_MODE"] = "local"

from app.core.config import get_settings

settings = get_settings()

print("\nAFTER loading config:")
print(f"  deploy_mode: {settings.deploy_mode}")
print(f"  is_local: {settings.is_local}")
print(f"  database_url: {settings.database_url}")
