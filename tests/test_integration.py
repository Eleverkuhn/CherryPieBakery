from collections.abc import AsyncGenerator

import pytest, pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from data.db_connection import get_async_session


@pytest_asyncio.fixture
async def session() -> AsyncGenerator[AsyncSession]:
    async for session in get_async_session():
        yield session


class TestPostgreSQLConnection:
    @pytest.mark.asyncio
    async def test_get_session(self, session: AsyncSession) -> None:
        result = await session.execute(text("SELECT 1;"))
        value = result.one()
        assert value == (1,)
