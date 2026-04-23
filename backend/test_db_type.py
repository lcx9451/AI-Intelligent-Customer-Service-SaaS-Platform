import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["DEPLOY_MODE"] = "local"

from app.core.config import get_settings, reload_settings

reload_settings()
s = get_settings()

print(f"deploy_mode: {s.deploy_mode}")
print(f"is_local: {s.is_local}")
print(f"database_url: {s.database_url}")
print(f"database_url starts with sqlite: {s.database_url.startswith('sqlite')}")

# Now test the type adapters
from app.db.types import DbEnum, UUID, JSONB
from enum import Enum as PyEnum

class TestStatus(str, PyEnum):
    ACTIVE = "active"

col = DbEnum(TestStatus, name="test_enum")
print(f"DbEnum result: {col}")
print(f"DbEnum type: {type(col)}")
