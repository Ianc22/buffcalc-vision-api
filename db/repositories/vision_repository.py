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
