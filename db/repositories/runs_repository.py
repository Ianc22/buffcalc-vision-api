# db/repositories/runs_repository.py

from db.repositories.firestore_base import FirestoreRepository

class RunsRepository(FirestoreRepository):
    collection_name = "vision_runs"

    def create_run(self, run_id, data):
        self.set(run_id, data)

    def update_run(self, run_id, data):
        self.update(run_id, data)

    # NEW: create a versioned run
    def create_run_version(self, run_id, version_id, data):
        path = f"{self.collection_name}/{run_id}/versions/{version_id}"
        self.set_path(path, data)

    # NEW: get a versioned run
    def get_run_version(self, run_id, version_id):
        path = f"{self.collection_name}/{run_id}/versions/{version_id}"
        return self.get_path(path)

    # NEW: list all versions of a run
    def list_run_versions(self, run_id):
        path = f"{self.collection_name}/{run_id}/versions"
        return [
            {**v.to_dict(), "id": v.id}
            for v in self.db.collection(path).stream()
        ]

    def get_run(self, run_id):
        return self.get(run_id)

    def list_recent(self, limit=20):
        docs = self.col.order_by("timestamp", direction="DESCENDING").limit(limit).stream()
        return [{"id": d.id, **d.to_dict()} for d in docs]
