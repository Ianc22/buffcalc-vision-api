# visions/context.py

from typing import Dict, List, Optional

import imagehash

from db.context import DatabaseContext
from visions.config import VisionConfig
from visions.shared.hashing import build_hero_hashes
from visions.shared.logger import debug_log


class VisionContext:
    """
    Central shared state for all vision operations.
    Owns OCR engine, hero hashes, skill data, and pipelines.
    """

    def __init__(self, portraits_dir: str, config: Optional[VisionConfig] = None):
        debug_log("VisionContext: initializing shared resources")

        self.config = config or VisionConfig()
        self.portraits_dir = portraits_dir

        # Core shared resources
        self.hero_hashes = build_hero_hashes(portraits_dir)

        # Database (assigned later)
        self.db: Optional[DatabaseContext] = None

        # Skill data (loaded at startup)
        self.skill_names: Optional[List[str]] = None
        self.skill_icon_hashes: Optional[Dict[str, imagehash.ImageHash]] = None

    # ---------------------------------------------------------
    # Skill data loading
    # ---------------------------------------------------------

    async def load_skill_data(self, db):
        """
        Loads skill names + icon hashes once at startup.
        Updates pipelines that depend on this data.
        """
        from app.dependencies.engines import skill_service

        debug_log("VisionContext: loading skill names")
        self.skill_names = await skill_service.load_skill_names(db)

        debug_log("VisionContext: loading skill icon hashes")
        self.skill_icon_hashes = await skill_service.load_skill_icon_hashes(db)

        debug_log("VisionContext: skill data loaded")

        # TODO: Move below to pipeline?
        # # Update comparison pipeline now that data is available
        # self.comparison.skill_names = self.skill_names
        # self.comparison.skill_icon_hashes = self.skill_icon_hashes

        # debug_log("VisionContext: skill data loaded and pipelines updated")
