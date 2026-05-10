# db/repositories/vision_test_repository.py

import os
from typing import Dict, Any, Optional, List
from google.cloud.firestore import Client as FirestoreClient
from google.cloud.storage import Client as StorageClient


class VisionTestRepository:
    """
    Production repository for geometry/classifier telemetry.
    Stores:
      - run metadata in Firestore
      - sample metadata in Firestore
      - images in Cloud Storage
    Schema:
      vision_runs/{run_id}
      vision_runs/{run_id}/samples/{sample_id}
    """

    def __init__(self, firestore, storage, bucket_name):
        self.db = firestore
        self.storage = storage
        self.bucket = self.storage.bucket(bucket_name)

    # ---------- Helpers ----------

    def _blob_path(self, prefix, run_id, sample_id, kind, ext):
        return f"{prefix}/{run_id}/{sample_id}/{kind}.{ext}"

    def upload_file(self, prefix, run_id, sample_id, local_path, kind, ext):
        blob_path = self._blob_path(prefix, run_id, sample_id, kind, ext)
        blob = self.bucket.blob(blob_path)
        blob.upload_from_filename(local_path)
        return blob.public_url

    # ---------- Uploads ----------

    def upload_image(self, prefix, run_id, sample_id, local_path, kind):
        return self.upload_file(prefix, run_id, sample_id, local_path, kind, "png")

    def upload_text(self, prefix, run_id, sample_id, local_path, kind):
        return self.upload_file(prefix, run_id, sample_id, local_path, kind, "txt")

    # ---------- Firestore ----------

    def create_run(self, run_id, data):
        self.db.collection("vision_runs").document(run_id).set(data)

    def update_run(self, run_id, data):
        self.db.collection("vision_runs").document(run_id).update(data)

    def log_sample(self, run_id, sample_id, data):
        self.db.collection("vision_runs").document(run_id) \
            .collection("samples").document(sample_id).set(data)

    # ---------- Deletion ----------

    def delete_run_storage(self, prefix, run_id):
        prefix = f"{prefix}/{run_id}/"
        blobs = self.bucket.list_blobs(prefix=prefix)
        for b in blobs:
            b.delete()

    def delete_run_firestore(self, run_id):
        run_ref = self.db.collection("vision_runs").document(run_id)
        samples = run_ref.collection("samples").stream()
        for s in samples:
            s.reference.delete()
        run_ref.delete()

    def delete_run(self, prefix, run_id):
        self.delete_run_storage(prefix, run_id)
        self.delete_run_firestore(run_id)

    # ---------- Listing ----------

    def list_runs(self) -> List[str]:
        docs = self.db.collection("vision_runs").stream()
        return [d.id for d in docs]

    # ---------- Batch operations ----------

    def create_batch(self, batch_id, data):
        self.db.collection("vision_batches").document(batch_id).set(data)

    def add_batch_sample(self, batch_id, sample_id, data):
        self.db.collection("vision_batches") \
            .document(batch_id) \
            .collection("samples") \
            .document(sample_id) \
            .set(data)

    def get_batch_samples(self, batch_id):
        samples = self.db.collection("vision_batches") \
            .document(batch_id) \
            .collection("samples") \
            .stream()
        return [s.to_dict() for s in samples]

    def update_batch(self, batch_id, data):
        self.db.collection("vision_batches").document(batch_id).update(data)

    # TODO: Legacy?
    def get_batch_files(self, prefix):
        """
        Returns a list of file paths for batch processing.
        Assumes files are stored under ./batch_inputs/<prefix>/
        """
        folder = os.path.join("batch_inputs", prefix)

        if not os.path.exists(folder):
            return []

        files = []
        for name in os.listdir(folder):
            if name.lower().endswith((".png", ".jpg", ".jpeg")):
                files.append(os.path.join(folder, name))

        return sorted(files)











# class VisionTestRepositoryOld():
#     """
#     Production repository for geometry/classifier telemetry.
#     Stores:
#       - run metadata in Firestore
#       - sample metadata in Firestore
#       - images in Cloud Storage
#     Schema:
#       vision_runs/{run_id}
#       vision_runs/{run_id}/samples/{sample_id}
#     """

#     def __init__(self, firestore: FirestoreClient, storage: StorageClient, bucket_name: str, run_prefix="geometry_test"):
#         self.db = firestore
#         self.storage = storage
#         self.bucket = self.storage.bucket(bucket_name)
#         self.run_prefix = run_prefix  # <--- configurable path root

#     # ---------- RUNS ----------

#     def create_run(self, run_id: str, data: dict):
#         self.db.collection("vision_runs").document(run_id).set(data)

#     def update_run(self, run_id: str, data: dict):
#         self.db.collection("vision_runs").document(run_id).update(data)

#     # ---------- SAMPLES ----------

#     def log_sample(self, run_id: str, sample_id: str, data: dict):
#         self.db.collection("vision_runs").document(run_id) \
#             .collection("samples").document(sample_id).set(data)

#     # ---------- STORAGE ----------

#     def upload_image(self, run_id: str, sample_id: str, local_path: str, kind: str) -> str:
#         """
#         Uploads a PNG to Cloud Storage and returns a public URL.
#         kind: 'panel', 'tab_row', 'content', 'overlay', etc.
#         """
#         blob_path = f"{self.run_prefix}/{run_id}/{sample_id}/{kind}.png"
#         blob = self.bucket.blob(blob_path)
#         blob.upload_from_filename(local_path)
#         return blob.public_url

#     def upload_text(self, run_id: str, sample_id: str, local_path: str, kind: str) -> str:
#         """
#         Uploads a text file to Cloud Storage and returns a public URL.
#         kind: 'cluster_summary', 'signal_stats', etc.
#         """
#         blob_path = f"{self.run_prefix}/{run_id}/{sample_id}/{kind}.txt"
#         blob = self.bucket.blob(blob_path)
#         blob.upload_from_filename(local_path)
#         return blob.public_url


# class VisionTestRepositoryOrg(FirestoreRepository):
#     """
#     Repository for storing and retrieving geometry/vision test telemetry.
#     Structure:
#       vision_tests/{run_id}/samples/{sample_id}
#     """
#     collection_name = "vision_tests"

#     # ---------- Run-level helpers ----------
#     def create_run(self, run_id: str, metadata: Dict[str, Any]):
#         """
#         Creates or overwrites the run document.
#         Useful for storing run metadata:
#           - timestamp
#           - device info
#           - script version
#           - notes
#         """
#         self.set(run_id, metadata)

#     def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
#         return self.get(run_id)

#     # ---------- Sample-level helpers ----------
#     def log_sample(self, run_id: str, sample_id: str, metrics: Dict[str, Any]):
#         """
#         Writes a single sample's metrics:
#           vision_tests/{run_id}/samples/{sample_id}
#         """
#         path = f"{self.collection_name}/{run_id}/samples/{sample_id}"
#         self.set_path(path, metrics)

#     def get_sample(self, run_id: str, sample_id: str) -> Optional[Dict[str, Any]]:
#         path = f"{self.collection_name}/{run_id}/samples/{sample_id}"
#         return self.get_path(path)

#     def list_samples(self, run_id: str) -> List[Dict[str, Any]]:
#         """
#         Returns all sample documents for a given run.
#         """
#         col = f"{self.collection_name}/{run_id}/samples"
#         return [doc.to_dict() for doc in self.db.collection(col).stream()]
