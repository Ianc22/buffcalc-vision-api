# db/context.py
from typing import Optional

import asyncpg

from config.settings import REMOTE_DB_URL
from visions.shared.logger import debug_log


class DatabaseContext:
    """
    Centralized database manager.
    Owns connection pooling and provides helpers for one-off connections.
    """

    def __init__(self, dsn: str = REMOTE_DB_URL):
        self.dsn = dsn
        self.pool: Optional[asyncpg.Pool] = None

    # ---------------------------------------------------------
    # Startup / Shutdown
    # ---------------------------------------------------------

    async def startup(self) -> None:
        debug_log(f"DatabaseContext: creating pool → {self.dsn}")
        self.pool = await asyncpg.create_pool(self.dsn)

    async def shutdown(self) -> None:
        if self.pool is not None:
            debug_log("DatabaseContext: closing pool")
            await self.pool.close()

    # ---------------------------------------------------------
    # Internal helper for type narrowing
    # ---------------------------------------------------------

    def _require_pool(self) -> asyncpg.Pool:
        if self.pool is None:
            raise RuntimeError("DatabaseContext not initialized")
        return self.pool

    # ---------------------------------------------------------
    # Connection helpers
    # ---------------------------------------------------------

    async def get(self):
        """
        Acquire a connection from the pool.
        Use with: async with db.get() as conn:
        """
        pool = self._require_pool()
        return pool.acquire()

    async def fetch(self, query: str, *args):
        pool = self._require_pool()
        async with pool.acquire() as conn:
            return await conn.fetch(query, *args)

    async def fetchrow(self, query: str, *args):
        pool = self._require_pool()
        async with pool.acquire() as conn:
            return await conn.fetchrow(query, *args)

    async def execute(self, query: str, *args):
        pool = self._require_pool()
        async with pool.acquire() as conn:
            return await conn.execute(query, *args)
