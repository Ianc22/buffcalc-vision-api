# scripts/run_migrations.py

import asyncio
import glob

from db.connection import get_supabase_db


async def run():
    sql_files = sorted(glob.glob("migrations/*.sql"))
    async for conn in get_supabase_db():
        for path in sql_files:
            with open(path, "r", encoding="utf8") as f:
                sql = f.read()
            await conn.execute(sql)
            print(f"Applied {path}")


if __name__ == "__main__":
    asyncio.run(run())

# python scripts/run_migrations.py
