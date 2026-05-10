# web/routes/best_threshold_routes.py
from flask import Blueprint, request, jsonify

from ..app_context import repo
from ..services.best_threshold_finder import find_best_threshold

best_bp = Blueprint("best", __name__)

@best_bp.post("/best-threshold")
def best_threshold():
    run_ids = request.json.get("runs", [])

    if not run_ids:
        return jsonify({"error": "No runs provided"}), 400

    # Fetch all runs
    runs = []
    for rid in run_ids:
        doc = repo.db.collection("vision_runs").document(rid).get()
        if not doc.exists:
            continue

        samples = repo.db.collection("vision_runs").document(rid) \
            .collection("samples").stream()

        runs.append({
            "id": rid,
            "run": doc.to_dict(),
            "samples": [s.to_dict() for s in samples]
        })

    result = find_best_threshold(runs)

    return jsonify(result)
