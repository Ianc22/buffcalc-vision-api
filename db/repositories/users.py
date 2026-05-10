# db/repositories/users.py

from db.repositories.firestore_base import FirestoreRepository

class UserRepository(FirestoreRepository):
    collection_name = "users"

    def get_user(self, uid: str):
        return self.get(uid)

    def save_user(self, uid: str, data: dict):
        self.set(uid, data)
