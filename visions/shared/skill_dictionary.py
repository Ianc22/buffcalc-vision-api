# visions/shared/skill_dictionary.py

from typing import List, Optional

from asyncpg import Connection

from visions.shared.fuzzy_match import fuzzy_match

_skill_cache: Optional[List[str]] = None


async def load_skill_names(conn: Connection) -> List[str]:
    global _skill_cache

    if _skill_cache is not None:
        return _skill_cache

    rows = await conn.fetch("SELECT name FROM skills ORDER BY name")
    _skill_cache = [row["name"] for row in rows]
    return _skill_cache


async def identify_skill_name(merged_text: str, conn: Connection):
    skill_names = await load_skill_names(conn)
    match = fuzzy_match(merged_text, skill_names)

    if match:
        return match["canonical"], match["score"]

    return None, 0
