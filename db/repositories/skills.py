# db/repositories/skills.py

from typing import Dict, Any
from db.repositories.firestore_base import FirestoreRepository

class SkillRepository(FirestoreRepository):
    collection_name = "skills"

    def get_skill(self, skill_id: str):
        return self.get(skill_id)

    def find_by_hero(self, hero_id: str):
        return self.where("heroId", "==", hero_id)
