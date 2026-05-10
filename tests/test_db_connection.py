
import pytest

from db.connection import get_supabase_db


@pytest.mark.asyncio
async def test_db_connection():
    async for conn in get_supabase_db():
        result = await conn.fetch("SELECT 1 AS ok")
        assert result[0]["ok"] == 1
