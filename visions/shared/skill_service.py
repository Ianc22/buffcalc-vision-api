# visions/shared/skill_service.py

from typing import Dict, List, Optional, Tuple

import imagehash

from db.context import DatabaseContext
from visions.shared.fuzzy_match import FuzzyMatchResult, fuzzy_match
from visions.shared.logger import debug_log


class SkillService:
    """
    Loads skill names + icon hashes once per container.
    Provides fuzzy matching and lookup helpers.
    """

    def __init__(self) -> None:
        self._names: Optional[List[str]] = None
        self._icon_hashes: Optional[Dict[str, imagehash.ImageHash]] = None

    # ---------------------------------------------------------
    # Loaders
    # ---------------------------------------------------------

    async def load_skill_names(self, db: DatabaseContext) -> List[str]:
        if self._names is not None:
            return self._names

        try:
            rows = await db.fetch("SELECT name FROM skills ORDER BY name")
        except Exception as e:
            debug_log(
                f"SkillService.load_skill_names → table missing or query failed: {e}"
            )
            self._names = []
            return self._names

        # rows: List[Record] → row["name"] is str
        self._names = [row["name"] for row in rows]
        return self._names

    async def load_skill_icon_hashes(
        self, db: DatabaseContext
    ) -> Dict[str, imagehash.ImageHash]:
        if self._icon_hashes is not None:
            return self._icon_hashes

        rows = await db.fetch(
            "SELECT name, phash FROM icon_hashes WHERE icon_type='skill'"
        )

        self._icon_hashes = {
            row["name"]: imagehash.hex_to_hash(row["phash"])
            for row in rows
        }

        return self._icon_hashes

    # ---------------------------------------------------------
    # Matching
    # ---------------------------------------------------------

    async def identify_skill_name(
        self,
        merged_text: str,
        db: DatabaseContext
    ) -> Tuple[Optional[str], float]:

        names = await self.load_skill_names(db)
        match: Optional[FuzzyMatchResult] = fuzzy_match(merged_text, names)

        if match:
            return match["canonical"], float(match["score"])

        return None, 0.0

    # ---------------------------------------------------------
    # Icon lookup
    # ---------------------------------------------------------

    async def get_icon_hash(
        self,
        skill_name: str,
        db: DatabaseContext
    ) -> Optional[imagehash.ImageHash]:

        hashes = await self.load_skill_icon_hashes(db)
        return hashes.get(skill_name)
