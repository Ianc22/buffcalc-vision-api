# db/repositories/batches_repository.py

from db.repositories.firestore_base import FirestoreRepository

class BatchesRepository(FirestoreRepository):
    collection_name = "vision_batches"

    def create_batch(self, batch_id, data):
        self.set(batch_id, data)

    def add_sample(self, batch_id, sample_id, data):
        path = f"vision_batches/{batch_id}/samples/{sample_id}"
        self.set_path(path, data)

    def list_samples(self, batch_id):
        return [
            s.to_dict()
            for s in self.db.collection("vision_batches")
                .document(batch_id)
                .collection("samples")
                .stream()
        ]

    def update_batch(self, batch_id, data):
        self.update(batch_id, data)


# db/repositories/buffs.py

from db.repositories.firestore_base import FirestoreRepository

class BuffRepository(FirestoreRepository):
    collection_name = "buffs"

    def find_by_type(self, buff_type: str):
        return self.where("type", "==", buff_type)
# db/repositories/runs_repository.py

from db.repositories.firestore_base import FirestoreRepository

class RunsRepository(FirestoreRepository):
    collection_name = "vision_runs"

    def create_run(self, run_id, data):
        self.set(run_id, data)

    def update_run(self, run_id, data):
        self.update(run_id, data)

    def get_run(self, run_id):
        return self.get(run_id)

    def list_recent(self, limit=20):
        docs = self.col.order_by("timestamp", direction="DESCENDING").limit(limit).stream()
        return [{"id": d.id, **d.to_dict()} for d in docs]
# db/repositories/samples_repository.py

from db.repositories.firestore_base import FirestoreRepository

class SamplesRepository(FirestoreRepository):
    collection_name = "vision_runs"

    def log_sample(self, run_id, sample_id, data):
        path = f"vision_runs/{run_id}/samples/{sample_id}"
        self.set_path(path, data)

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
# db/repositories/vision_repository.py

from db.repositories.runs_repository import RunsRepository
from db.repositories.samples_repository import SamplesRepository
from db.repositories.batches_repository import BatchesRepository
from db.repositories.storage_repository import StorageRepository

class VisionRepository:
    def __init__(self, firestore, storage, bucket_name):
        self.runs = RunsRepository(firestore)
        self.samples = SamplesRepository(firestore)
        self.batches = BatchesRepository(firestore)
        self.storage = StorageRepository(storage, bucket_name)

    # ------------------------------------------------------------
    # Load samples and map by index
    # ------------------------------------------------------------
    def map_samples_by_index(self, run_id: str):
        samples = self.samples.list_samples(run_id)
        return {int(s["index"]): s for s in samples}

    # ------------------------------------------------------------
    # Align two runs by sample index
    # ------------------------------------------------------------
    def align_runs(self, runA: str, runB: str):
        docA = self.runs.get_run(runA)
        docB = self.runs.get_run(runB)

        if not docA or not docB:
            return None

        mapA = self.map_samples_by_index(runA)
        mapB = self.map_samples_by_index(runB)

        all_indices = sorted(set(mapA.keys()) | set(mapB.keys()))

        return {
            "runA": docA,
            "runB": docB,
            "mapA": mapA,
            "mapB": mapB,
            "all_indices": all_indices
        }

    # ------------------------------------------------------------
    # Full comparison object for API routes
    # ------------------------------------------------------------
    def load_comparison(self, runA: str, runB: str):
        aligned = self.align_runs(runA, runB)
        if not aligned:
            return None

        samples = [{
            "index": idx,
            "A": aligned["mapA"].get(idx),
            "B": aligned["mapB"].get(idx)
        } for idx in aligned["all_indices"]]

        return {
            "runA": aligned["runA"],
            "runB": aligned["runB"],
            "samples": samples
        }

    # ------------------------------------------------------------
    # Load samples and map by index
    # ------------------------------------------------------------
    def map_samples_by_index(self, run_id: str):
        samples = self.samples.list_samples(run_id)
        return {int(s["index"]): s for s in samples}

    # ------------------------------------------------------------
    # Align two runs by sample index
    # ------------------------------------------------------------
    def align_runs(self, runA: str, runB: str):
        docA = self.runs.get_run(runA)
        docB = self.runs.get_run(runB)

        if not docA or not docB:
            return None

        mapA = self.map_samples_by_index(runA)
        mapB = self.map_samples_by_index(runB)

        all_indices = sorted(set(mapA.keys()) | set(mapB.keys()))

        return {
            "runA": docA,
            "runB": docB,
            "mapA": mapA,
            "mapB": mapB,
            "all_indices": all_indices
        }

    # ------------------------------------------------------------
    # Full comparison object for API routes
    # ------------------------------------------------------------
    def load_comparison(self, runA: str, runB: str):
        aligned = self.align_runs(runA, runB)
        if not aligned:
            return None

        samples = [{
            "index": idx,
            "A": aligned["mapA"].get(idx),
            "B": aligned["mapB"].get(idx)
        } for idx in aligned["all_indices"]]

        return {
            "runA": aligned["runA"],
            "runB": aligned["runB"],
            "samples": samples
        }

    # ------------------------------------------------------------
    # Geometry diff for a single sample index
    # ------------------------------------------------------------
    def diff_geometry(self, sampleA, sampleB):
        if not sampleA or not sampleB:
            return None

        geomA = sampleA.get("geometry") or {}
        geomB = sampleB.get("geometry") or {}

        diffs = {}
        for key in sorted(set(geomA.keys()) | set(geomB.keys())):
            diffs[key] = {
                "A": geomA.get(key),
                "B": geomB.get(key),
                "delta": (
                    None if geomA.get(key) is None or geomB.get(key) is None
                    else geomB.get(key) - geomA.get(key)
                )
            }

        return diffs

    # ------------------------------------------------------------
    # Confidence delta for a single sample index
    # ------------------------------------------------------------
    def diff_confidence(self, sampleA, sampleB):
        if not sampleA or not sampleB:
            return None

        confA = sampleA.get("confidence")
        confB = sampleB.get("confidence")

        if confA is None or confB is None:
            return None

        return {
            "A": confA,
            "B": confB,
            "delta": confB - confA
        }

    # ------------------------------------------------------------
    # Threshold diff for a single sample index
    # ------------------------------------------------------------
    def diff_thresholds(self, sampleA, sampleB):
        if not sampleA or not sampleB:
            return None

        thrA = sampleA.get("thresholds") or {}
        thrB = sampleB.get("thresholds") or {}

        diffs = {}
        for key in sorted(set(thrA.keys()) | set(thrB.keys())):
            diffs[key] = {
                "A": thrA.get(key),
                "B": thrB.get(key),
                "delta": (
                    None if thrA.get(key) is None or thrB.get(key) is None
                    else thrB.get(key) - thrA.get(key)
                )
            }

        return diffs

    # ------------------------------------------------------------
    # Full detailed comparison for two runs
    # ------------------------------------------------------------
    def load_comparison_detailed(self, runA: str, runB: str):
        aligned = self.align_runs(runA, runB)
        if not aligned:
            return None

        detailed = []

        for idx in aligned["all_indices"]:
            sampleA = aligned["mapA"].get(idx)
            sampleB = aligned["mapB"].get(idx)

            detailed.append({
                "index": idx,
                "A": sampleA,
                "B": sampleB,
                "geometry_diff": self.diff_geometry(sampleA, sampleB),
                "confidence_diff": self.diff_confidence(sampleA, sampleB),
                "threshold_diff": self.diff_thresholds(sampleA, sampleB),
            })

        return {
            "runA": aligned["runA"],
            "runB": aligned["runB"],
            "samples": detailed
        }

    # ------------------------------------------------------------
    # Confidence stability report
    # ------------------------------------------------------------
    def confidence_report(self, run_id: str):
        samples = self.samples.list_samples(run_id)

        values = [
            s.get("confidence")
            for s in samples
            if s.get("confidence") is not None
        ]

        if not values:
            return None

        mean_val = sum(values) / len(values)
        min_val = min(values)
        max_val = max(values)
        variance = sum((v - mean_val) ** 2 for v in values) / len(values)

        # Identify outliers (simple z-score > 2)
        outliers = [
            {"index": s["index"], "confidence": s["confidence"]}
            for s in samples
            if s.get("confidence") is not None
            and abs(s["confidence"] - mean_val) > 2 * (variance ** 0.5)
        ]

        return {
            "count": len(values),
            "mean": mean_val,
            "min": min_val,
            "max": max_val,
            "variance": variance,
            "outliers": outliers,
        }

    # ------------------------------------------------------------
    # Geometry drift report between two runs
    # ------------------------------------------------------------
    def geometry_drift_report(self, runA: str, runB: str):
        aligned = self.align_runs(runA, runB)
        if not aligned:
            return None

        drift = {}

        for idx in aligned["all_indices"]:
            A = aligned["mapA"].get(idx)
            B = aligned["mapB"].get(idx)

            if not A or not B:
                continue

            geomA = A.get("geometry") or {}
            geomB = B.get("geometry") or {}

            for key in set(geomA.keys()) | set(geomB.keys()):
                if key not in drift:
                    drift[key] = []

                a = geomA.get(key)
                b = geomB.get(key)

                if a is not None and b is not None:
                    drift[key].append(b - a)

        # Summaries per geometry field
        summary = {}
        for key, deltas in drift.items():
            if not deltas:
                continue
            summary[key] = {
                "mean_delta": sum(deltas) / len(deltas),
                "min_delta": min(deltas),
                "max_delta": max(deltas),
                "count": len(deltas),
            }

        return summary

    # ------------------------------------------------------------
    # Threshold sweep summary
    # ------------------------------------------------------------
    def sweep_summary(self, sweep_run_ids: list[str]):
        results = []

        for run_id in sweep_run_ids:
            run = self.runs.get_run(run_id)
            if not run:
                continue

            samples = self.samples.list_samples(run_id)
            scores = [
                s.get("confidence")
                for s in samples
                if s.get("confidence") is not None
            ]

            if not scores:
                continue

            avg_score = sum(scores) / len(scores)

            results.append({
                "run_id": run_id,
                "sweep_value": run.get("sweep_value"),
                "avg_score": avg_score,
                "min_score": min(scores),
                "max_score": max(scores),
                "count": len(scores),
            })

        # Sort by sweep_value
        results.sort(key=lambda r: r["sweep_value"])

        return {
            "runs": results,
            "best": max(results, key=lambda r: r["avg_score"]) if results else None
        }

    # ------------------------------------------------------------
    # Regression dashboard dataset
    # ------------------------------------------------------------
    def regression_dashboard(self, runA: str, runB: str):
        aligned = self.align_runs(runA, runB)
        if not aligned:
            return None

        return {
            "runs": {
                "A": aligned["runA"],
                "B": aligned["runB"],
            },
            "confidence": {
                "A": self.confidence_report(runA),
                "B": self.confidence_report(runB),
            },
            "geometry_drift": self.geometry_drift_report(runA, runB),
            "samples": [
                {
                    "index": idx,
                    "A": aligned["mapA"].get(idx),
                    "B": aligned["mapB"].get(idx),
                    "confidence_diff": self.diff_confidence(
                        aligned["mapA"].get(idx),
                        aligned["mapB"].get(idx)
                    ),
                    "geometry_diff": self.diff_geometry(
                        aligned["mapA"].get(idx),
                        aligned["mapB"].get(idx)
                    ),
                }
                for idx in aligned["all_indices"]
            ]
        }

    def delete_run_firestore(self, run_id: str):
        self.runs.delete_run(run_id)

    def delete_run_storage(self, prefix: str, run_id: str):
        self.storage.delete_run_storage(prefix, run_id)

    def delete_run(self, prefix: str, run_id: str):
        self.storage.delete_run_storage(prefix, run_id)
        self.runs.delete_run(run_id)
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
