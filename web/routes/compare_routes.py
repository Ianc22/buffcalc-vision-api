# web/routes/compare_routes.py
from flask import Blueprint, request, jsonify
from ..app_context import repo

compare_bp = Blueprint("compare", __name__)

@compare_bp.get("/compare")
def compare_runs():
    runA = request.args.get("runA")
    runB = request.args.get("runB")

    if not runA or not runB:
        return jsonify({"error": "runA and runB are required"}), 400

    data = repo.load_comparison(runA, runB)
    if not data:
        return jsonify({"error": "One or both runs not found"}), 404

    return jsonify(data)
