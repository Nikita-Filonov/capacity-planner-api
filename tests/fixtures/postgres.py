import asyncio
import os
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from config import settings
from libs.cache.client import CacheClient
from libs.config.postgres import PostgresConfig
from main import app
from services.postgres.repositories import (
    project_settings,
    projects,
    role_tracker_rules,
    roles,
    sprint_tasks,
    sprints,
    user_vacations,
    users,
)

ROOT = Path(__file__).resolve().parents[2]
REPOSITORIES = (
    project_settings,
    projects,
    role_tracker_rules,
    roles,
    sprint_tasks,
    sprints,
    user_vacations,
    users,
)


async def execute_database_ddl(url: URL, statement: str):
    engine = create_async_engine(url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            await connection.exec_driver_sql(statement)
    finally:
        await engine.dispose()


@pytest.fixture(scope="session")
def migrated_postgres():
    dsn = os.environ.get("CAPACITY_TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("Set CAPACITY_TEST_POSTGRES_DSN to run PostgreSQL integration tests")

    admin = make_url(dsn)
    template = f"capacity_test_template_{uuid4().hex}"
    database = PostgresConfig(
        driver=admin.drivername,
        host=admin.host,
        port=admin.port or 5432,
        database=template,
        username=admin.username,
        password=admin.password,
    )
    migration = Config(str(ROOT / "alembic.ini"))
    migration.set_main_option("script_location", str(ROOT / "migrations"))

    asyncio.run(execute_database_ddl(admin, f'CREATE DATABASE "{template}"'))
    try:
        with patch("config.settings", settings.model_copy(update={"postgres": database})):
            command.upgrade(migration, "head")
        yield admin, template
    finally:
        asyncio.run(execute_database_ddl(admin, f'DROP DATABASE "{template}"'))


@pytest.fixture
async def api_database(migrated_postgres):
    admin, template = migrated_postgres
    database = f"capacity_test_{uuid4().hex}"
    # Separate databases let Jira import use concurrent sessions just like production.
    await execute_database_ddl(admin, f'CREATE DATABASE "{database}" TEMPLATE "{template}"')
    engine = create_async_engine(admin.set(database=database))
    try:
        yield engine
    finally:
        await engine.dispose()
        await execute_database_ddl(admin, f'DROP DATABASE "{database}"')


@pytest.fixture
async def api_client(api_database, monkeypatch):
    factory = async_sessionmaker(api_database, expire_on_commit=False, autoflush=False)
    for repository in REPOSITORIES:
        monkeypatch.setattr(repository, "postgres_session_factory", factory)
    monkeypatch.setattr(role_tracker_rules, "cache", CacheClient(ttl_jitter_ratio=0))
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver/api/v1/"
    ) as client:
        yield client
