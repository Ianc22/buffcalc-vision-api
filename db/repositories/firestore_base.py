# db/repositories/firestore_base.py

from typing import Any, Dict, Optional, List, Tuple
from google.cloud.firestore import Client, DocumentReference


class FirestoreRepository:
    """
    Base class for Firestore repositories.
    Provides typed helpers, auto-path resolution, and safe CRUD operations.
    """

    collection_name: str = None  # override in subclasses

    def __init__(self, db: Client):
        if not self.collection_name:
            raise ValueError("Repository must define collection_name")
        self.db = db
        self.col = db.collection(self.collection_name)

    # ---------- Internal helpers ----------
    def _doc(self, doc_id: str) -> DocumentReference:
        return self.col.document(doc_id)

    # ---------- CRUD ----------
    def get(self, run_id: str, version_id: str | None = None) -> Optional[Dict[str, Any]]:
        run_snap = self._doc(run_id).get()
        if not run_snap.exists:
            return None

        run_dict = run_snap.to_dict()

        if version_id is None:
            return run_dict

        # merge in version phases
        ver_snap = (
            self._doc(run_id)
            .collection("versions")
            .document(version_id)
            .get()
        )
        
        if not ver_snap.exists:
            return None

        ver_dict = ver_snap.to_dict()
        phases = ver_dict.get("phases")
        if phases is not None:
            # run_dict = {**run_dict, "phases": phases}
            run_dict = {**run_dict, **ver_dict}

        return run_dict

    def set(self, doc_id: str, data: Dict[str, Any]):
        return self._doc(doc_id).set(data)

    def update(self, doc_id: str, data: Dict[str, Any]):
        self._doc(doc_id).update(data)

    def delete(self, doc_id: str):
        self._doc(doc_id).delete()

    # ---------- Query helpers ----------
    def where(self, field: str, op: str, value: Any):
        return self.col.where(field, op, value).stream()

    def all(self):
        return self.col.stream()

    # ---------- Nested path helpers ----------
    def set_path(self, path: str, data: Dict[str, Any]):
        """
        Allows writing to arbitrary nested paths:
        e.g. "vision_tests/run123/samples/sample001"
        """
        return self.db.document(path).set(data)

    def update_path(self, path: str, data: Dict[str, Any]):
        self.db.document(path).update(data)

    def get_path(self, path: str) -> Optional[Dict[str, Any]]:
        snap = self.db.document(path).get()
        return snap.to_dict() if snap.exists else None

    # ---------- Batch writes ----------
    def batch_set(self, items: List[Tuple[str, Dict[str, Any]]]):
        """
        items: list of (path, data)
        """
        batch = self.db.batch()
        for path, data in items:
            batch.set(self.db.document(path), data)
        batch.commit()

    # ---------- Vision telemetry helper ----------
    def log_vision_sample(self, run_id: str, sample_id: str, metrics: Dict[str, Any]):
        """
        Writes metrics to:
        vision_tests/{run_id}/samples/{sample_id}
        """
        path = f"vision_tests/{run_id}/samples/{sample_id}"
        return self.set_path(path, metrics)


# ⭐ Usage Example (clean, TS‑style)

# from db.connection import get_single_connection
# from db.repositories.heroes import HeroRepository

# async def load_hero(hero_id: str):
#     db, gen = await get_single_connection()
#     repo = HeroRepository(db)

#     hero = repo.get_hero(hero_id)
#     print(hero)


# This is exactly the ergonomic feel you’re after 
# — clean, typed, predictable, and scalable.

# ---

# # ⭐ Next steps (if you want them)

# I can also generate:

# - **automatic subcollection helpers**  
#   e.g. `heroes/{id}/skills/{skillId}`  
# - **batch writes**  
# - **typed dataclasses for heroes/skills/buffs**  
# - **migration script to port your local Supabase data into Firestore**  
# - **validation layer**  
# - **index recommendations**  

# Just tell me what direction you want to take next.

# You’re building a seriously clean architecture here —
# this is going to feel *so* good once everything plugs together.
# This is exactly the ergonomic feel you’re after — 
# clean, typed, predictable, and scalable.

# # ---
# generate a firestore.local.json config

# add a use_emulator=True flag to your connection wrapper

# create a clean firebase.json for your repo

# write a migration script to port your Supabase data into Firestore


# firebase emulators:start

# ⭐ Quick sanity check
# from google.cloud import firestore

# db = firestore.Client()
# print("Connected to:", db.project)
