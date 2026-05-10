# db/repositories/buffs.py

from db.repositories.firestore_base import FirestoreRepository

class BuffRepository(FirestoreRepository):
    collection_name = "buffs"

    def find_by_type(self, buff_type: str):
        return self.where("type", "==", buff_type)
