# db/repositories/heroes.py

from typing import Dict, Any, Optional
from db.repositories.firestore_base import FirestoreRepository

class HeroRepository(FirestoreRepository):
    collection_name = "heroes"

    def get_hero(self, hero_id: str) -> Optional[Dict[str, Any]]:
        return self.get(hero_id)

    def save_hero(self, hero_id: str, data: Dict[str, Any]):
        self.set(hero_id, data)

    def find_by_faction(self, faction: str):
        return self.where("faction", "==", faction)
