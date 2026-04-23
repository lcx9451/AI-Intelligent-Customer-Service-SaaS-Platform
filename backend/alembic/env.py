"""Alembic environment configuration."""

import asyncio
import sys
from pathlib import Path
from logging.config import fileConfig

# Add project root to path so 'app' module can be imported
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config
from alembic import context

from app.core.config import get_settings
from app.db.session import Base
from app.models.user import User  # noqa: F401
from app.models.session import Session  # noqa: F401
from app.models.message import Message  # noqa: F401
from app.models.ticket import Ticket  # noqa: F401
from app.models.customer import Customer  # noqa: F401
from app.models.template import Template  # noqa: F401
from app.models.prompt import PromptTemplate  # noqa: F401
from app.models.audit_log import AuditLog  # noqa: F401
from app.models.api_key import APIKey  # noqa: F401
from app.models.marketing import MarketingStrategy  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_url() -> str:
    settings = get_settings()
    return settings.database_url


def run_migrations_offline() -> None:
    url = get_url()
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = get_url()
    connectable = async_engine_from_config(
        configuration, prefix="sqlalchemy.", poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
