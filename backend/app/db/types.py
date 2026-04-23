"""Cross-database compatibility types (SQLite <-> PostgreSQL)."""

import uuid as _uuid
from sqlalchemy import String, JSON as SA_JSON, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB as PG_JSONB, ENUM as PG_ENUM


from app.core.config import get_settings


def _is_local():
    """Check if running in local (SQLite) mode."""
    return get_settings().is_local


def UUID(as_uuid=True):
    """Environment-aware UUID: PostgreSQL UUID / SQLite String."""
    if _is_local():
        return String(36)
    return PG_UUID(as_uuid=as_uuid)


def JSONB():
    """Environment-aware JSON: PostgreSQL JSONB / SQLite JSON."""
    if _is_local():
        return SA_JSON
    return PG_JSONB()


def JSON(default=None):
    """Environment-aware JSON column (alias for JSONB)."""
    if _is_local():
        return SA_JSON
    return PG_JSONB()


def DbEnum(enum_class, name=None, **kwargs):
    """Environment-aware ENUM: PostgreSQL ENUM / SQLite String."""
    if _is_local():
        return String(50)
    return PG_ENUM(enum_class, name=name, values_callable=lambda x: [e.value for e in x], **kwargs)


def ARRAY(item_type):
    """Environment-aware ARRAY: PostgreSQL ARRAY / SQLite JSON (stored as JSON array)."""
    if _is_local():
        return SA_JSON
    from sqlalchemy.dialects.postgresql import ARRAY as PG_ARRAY
    return PG_ARRAY(item_type)
