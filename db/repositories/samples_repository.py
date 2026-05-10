# db/repositories/samples_repository.py

from db.repositories.firestore_base import FirestoreRepository

class SamplesRepository(FirestoreRepository):
    collection_name = "vision_runs"

    def log_sample(self, run_id, sample_id, data, version_id=None):
        if version_id is None:
            # Base sample document
            path = f"vision_runs/{run_id}/samples/{sample_id}"
        else:
            # Versioned sample document
            path = f"vision_runs/{run_id}/samples/{sample_id}/versions/{version_id}"

        return self.set_path(path, data)

    def list_samples(self, run_id):
        return [
            {**s.to_dict(), "id": s.id}
            for s in self.db.collection("vision_runs")
                .document(run_id)
                .collection("samples")
                .stream()
        ]

    def map_by_index(self, run_id):
        samples = self.list_samples(run_id)
        # Convert to index → sample map
        return {int(s["index"]): s for s in samples}

    def get_sample(self, run_id, sample_id, version_id=None):
        if version_id is None:
            # Base sample
            path = f"vision_runs/{run_id}/samples/{sample_id}"
        else:
            # Versioned sample
            path = f"vision_runs/{run_id}/samples/{sample_id}/versions/{version_id}"

        return self.get_path(path)

    
    # def get_sample(self, run_id: str, sample_id: str) -> Optional[Dict[str, Any]]:
    #     path = f"{self.collection_name}/{run_id}/samples/{sample_id}"
    #     return self.get_path(path)

# TODO: these pulled from VisionTestRepository
#     # ---------- Sample-level helpers ----------
#     def log_sample(self, run_id: str, sample_id: str, metrics: Dict[str, Any]):
#         """
#         Writes a single sample's metrics:
#           vision_tests/{run_id}/samples/{sample_id}
#         """
#         path = f"{self.collection_name}/{run_id}/samples/{sample_id}"
#         self.set_path(path, metrics)


#     def list_samples(self, run_id: str) -> List[Dict[str, Any]]:
#         """
#         Returns all sample documents for a given run.
#         """
#         col = f"{self.collection_name}/{run_id}/samples"
#         return [doc.to_dict() for doc in self.db.collection(col).stream()]
