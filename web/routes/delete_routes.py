# web/routes/delete_routes.py
from flask import Blueprint, jsonify
import os, shutil

from web.app_context import TEST_OUTPUT_ROOT, GEOMETRY_TEST_OUTPUT, repo

delete_bp = Blueprint("delete", __name__)

TESTS_OUTPUT_ROOT = TEST_OUTPUT_ROOT

# ------------------------------------------------------------
# DELETE RUN
# ------------------------------------------------------------
@delete_bp.delete("/delete/<run_id>")
def delete_run(run_id):
    # Load run metadata
    run_doc = repo.runs.get_run(run_id)
    if not run_doc:
        return jsonify({"error": "run not found"}), 404

    prefix = run_doc.get("run_prefix", "unclassified_runs")

    # Delete local debug folder (if exists)
    run_path = os.path.join(GEOMETRY_TEST_OUTPUT, "web", run_id)
    if os.path.exists(run_path):
        shutil.rmtree(run_path)

    # Delete Storage + Firestore
    repo.delete_run(prefix, run_id)

    return jsonify({
        "status": "deleted",
        "run_id": run_id
    })


# ------------------------------------------------------------
# NUKE TEST OUTPUT
# ------------------------------------------------------------
@delete_bp.delete("/nuke/<test_id>")
def nuke(test_id):
    tests_root = TESTS_OUTPUT_ROOT

    if test_id == "all":
        deleted = []
        for tid in os.listdir(tests_root):
            full_path = os.path.join(tests_root, tid)
            if os.path.isdir(full_path):
                _nuke_single_test(tid, full_path)
                deleted.append(tid)

        return jsonify({
            "status": "nuked_all",
            "deleted_tests": deleted
        })

    test_root = os.path.join(tests_root, test_id)
    if not os.path.exists(test_root):
        return jsonify({
            "status": "error",
            "message": f"Test id '{test_id}' does not exist"
        }), 404

    _nuke_single_test(test_id, test_root)

    return jsonify({
        "status": "nuked",
        "test_id": test_id
    })


def _nuke_single_test(test_id, test_root):
    # Delete local test artifacts
    for entry in os.listdir(test_root):
        full_path = os.path.join(test_root, entry)
        if os.path.isdir(full_path):
            shutil.rmtree(full_path)
        else:
            os.remove(full_path)

    # Delete only runs that belong to this prefix
    run_ids = repo.runs.list_runs()
    for run_id in run_ids:
        run_doc = repo.runs.get_run(run_id)
        if not run_doc:
            continue

        prefix = run_doc.get("run_prefix", "unclassified_runs")

        if prefix == test_id:
            repo.delete_run(prefix, run_id)
