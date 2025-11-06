import logging
from collections.abc import AsyncIterator
import sys
from pathlib import Path

import pytest_asyncio
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import main as app_main  # noqa: E402
from app.config import settings  # noqa: E402
from app.db import Base, get_session  # noqa: E402

logging.basicConfig(level=logging.INFO)


async def _reset_products(session_factory: async_sessionmaker[AsyncSession]) -> None:
    async with session_factory() as session:
        await session.execute(text("TRUNCATE TABLE products RESTART IDENTITY CASCADE"))
        await session.commit()

@pytest_asyncio.fixture
async def test_app() -> AsyncIterator[tuple[FastAPI, async_sessionmaker[AsyncSession]]]:
    engine = create_async_engine(settings.database_url, future=True)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    # ensure clean slate before each test run
    # await _reset_products(session_factory)

    app = app_main.create_app()
    app.dependency_overrides[get_session] = override_get_session

    yield app, session_factory

    # await _reset_products(session_factory)

    await engine.dispose()
