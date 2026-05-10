# web/routes/batch_routes.py
from flask import Blueprint, request, jsonify
from flask import Blueprint, request, jsonify
from uuid import uuid4
from datetime import datetime, timezone
import tempfile

from ..app_context import repo
from visions_geom.pipeline.processing_context import ProcessingContext


batch_bp = Blueprint("batch", __name__)

@batch_bp.post("/batch")
def create_batch():
    data = request.json
    prefix = data.get("prefix", "unclassified_runs")
    save_mode = data.get("save_mode", "storage")

    batch_id = uuid4().hex

    repo.create_batch(batch_id, {
        "prefix": prefix,
        "save_mode": save_mode,
        "created_at": repo.db.SERVER_TIMESTAMP,
        "sample_count": 0,
        "stats": {}
    })

    return { "batch_id": batch_id }


@batch_bp.post("/batch/sample")
def process_batch_sample():
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify({"error": "No file uploaded"}), 400

    batch_id = request.form["batch_id"]
    sample_index = int(request.form["sample_index"])

    panel_top_threshold = float(request.form.get("panel_top_threshold", 0.55))
    tab_strip_threshold = float(request.form.get("tab_strip_threshold", 0.45))
    panel_bottom_threshold = float(request.form.get("panel_bottom_threshold", 0.50))

    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    save_mode = request.form.get("save_mode", "storage")
    prefix = request.form.get("prefix", "unclassified_runs")
    use_ocr_assist = request.form.get("use_ocr_assist", "false") == "true"

    # Save uploaded file to temp
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
        uploaded.save(tmp.name)
        file_path = tmp.name
        original_name = uploaded.filename

    ctx = ProcessingContext(
        panel_top_thr=panel_top_threshold,
        tab_thr=tab_strip_threshold,
        bottom_thr=panel_bottom_threshold,
        # repo=repo,
        run_id=run_id,
        file_entries=original_name,
        # save_mode=save_mode,
        run_prefix=prefix,
        use_ocr_assist=use_ocr_assist
    )

    result = upload_files(file_path, ctx)

    score = result["stats"]["score"]
    montage_url = result["images"]["E_montage"]
    original_url = result["images"]["original"]

    repo.add_batch_sample(batch_id, str(sample_index), {
        "index": sample_index,
        "run_id": run_id,
        "stats": { "score": score },
        "images": {
            "E_montage": montage_url,
            "original": original_url
        }
    })

    update_batch_stats(batch_id)

    return { "run_id": run_id, "score": score }

def update_batch_stats(batch_id):
    samples = repo.get_batch_samples(batch_id)

    scores = [
        s["stats"]["score"]
        for s in samples
        if "stats" in s and "score" in s["stats"]
    ]

    if scores:
        stats = {
            "avg_score": sum(scores) / len(scores),
            "best_score": max(scores),
            "worst_score": min(scores)
        }
    else:
        stats = {}

    repo.update_batch(batch_id, {
        "sample_count": len(scores),
        "stats": stats
    })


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
from flask import Blueprint, request, jsonify

from ..app_context import repo, construct_ctx

from visions_geom.pipeline.batch_processing import ( 
    run_classification_batch,
    run_threshold_sweep,
    upload_files
)

run_bp = Blueprint("run", __name__)

# ------------------------------------------------------------
# SERVICE HEALTH CHECK
# ------------------------------------------------------------
def check_services():
    try:
        repo.runs.col.limit(1).get()
        repo.storage.bucket.exists()
        return True
    except Exception:
        return False


# ------------------------------------------------------------
# RUN SINGLE OR BATCH
# ------------------------------------------------------------
@run_bp.post("/run")
def run_scan():

    if not check_services():
        return jsonify({
            "status": "error",
            "message": "Backend services unavailable (Firestore/Storage)"
        }), 503

    ctx, run_id, uploaded, tmp_path = construct_ctx(request)

    repo.runs.create_run(run_id, {
        **ctx.comparison_phases,
        "sample_count": 0
    })

    # SINGLE FILE MODE
    if uploaded:
        result = process_files(tmp_path, ctx)

        repo.samples.log_sample(run_id, "0", {
            "index": 0,
            "images": result["images"],
            "geometry": result["geometry"],
            "confidence": result["confidence"]
        })

        repo.runs.update_run(run_id, {"sample_count": 1})


        return jsonify({
            "mode": "single",
            "run_id": run_id,
            "result": result
        })

    # BATCH MODE
    results = run_classification_batch(ctx)

    repo.runs.update_run(run_id, {
        "sample_count": len(results)
    })

    return jsonify({
        "mode": "batch",
        "run_id": run_id,
        "status": "complete",
        "count": len(results)
    })


# ------------------------------------------------------------
# RUN DETAILS
# ------------------------------------------------------------
@run_bp.get("/run/<run_id>")
def run_details(run_id):
    run_doc = repo.runs.get_run(run_id)
    if not run_doc:
        return jsonify({"error": "run not found"}), 404

    samples = repo.samples.list_samples(run_id)

    return jsonify({
        "run": run_doc,
        "samples": samples
    })


# ------------------------------------------------------------
# RECENT RUNS
# ------------------------------------------------------------
@run_bp.get("/recent")
def recent_runs():
    return jsonify(repo.runs.list_recent())
# web/routes/sweep_routes.py
from flask import Blueprint, request, jsonify
from ..app_context import repo, construct_ctx
# from tests.test_geometry_batch import run_threshold_sweep

sweep_bp = Blueprint("sweep", __name__)

@sweep_bp.post("/sweep")
def sweep_thresholds():
    ctx, _, _, _ = construct_ctx(request)

    sweep_values = [
        float(x) for x in request.form.get("sweep_values", "").split(",")
        if x.strip()
    ]

    if not sweep_values:
        return jsonify({"error": "No sweep_values provided"}), 400

    run_ids = run_threshold_sweep(ctx, sweep_values)

    return jsonify({
        "mode": "sweep",
        "runs": run_ids,
        "count": len(run_ids)
    })
# web/routes/vertical_debug.py

# from ..app_context import repo

from PIL import Image
from flask import Blueprint, jsonify, request

from visions_geom.pipeline.processing_context import ProcessingContext
from web.services.geometry_engine import detect_comparison_geometry
from web.utils.overlay_utils import draw_expected_ranges
from web.utils.image_utils import encode_png_base64

geom_bp = Blueprint("geom", __name__)

@geom_bp.post("/vertical-debug")
def vertical_debug():
    uploaded = request.files.get("file")
    if not uploaded:
        return jsonify({"error": "No file uploaded"}), 400

    img = Image.open(uploaded.stream)

    save_mode = request.form.get("save_mode", "none")
    inline = request.form.get("inline", "true") == "true"

    # Step 4: tunable window size
    window = int(request.form.get("window", 10))

    ctx = ProcessingContext(
        panel_top_thr=float(request.form.get("panel_top_thr", 0.55)),
        tab_thr=float(request.form.get("tab_thr", 0.45)),
        bottom_thr=float(request.form.get("bottom_thr", 0.50)),
        use_ocr_assist=True,
        # save_mode=save_mode,
        run_prefix="debug"
    )

    geom = detect_comparison_geometry(img, ctx)

    # Step 3: expected numeric ranges
    expected = {
        "panel_top": int(ctx.panel_top_thr * img.height),
        "tab_row": int(ctx.tab_thr * img.height),
        "panel_bottom": int(ctx.bottom_thr * img.height)
    }

    # Build expected-range overlay (with window)
    expected_overlay = draw_expected_ranges(img, ctx, geom, window=window)

    # Inline PNG conversion
    debug_images = {}

    if inline:
        debug_images["expected_ranges"] = (
            "data:image/png;base64," + encode_png_base64(expected_overlay)
        )

        # Include engine-provided debug overlays too
        if "debug" in geom:
            for key, pil_img in geom["debug"].items():
                if pil_img is not None:
                    debug_images[key] = (
                        "data:image/png;base64," + encode_png_base64(pil_img)
                    )

    return jsonify({
        "geometry": geom.get("geometry"),
        "confidence": geom.get("confidence"),
        "vertical_signal": geom.get("vertical_signal"),
        "peaks": geom.get("peaks"),
        "panel_top": geom.get("panel_top"),
        "tab_row": geom.get("tab_row"),
        "panel_bottom": geom.get("panel_bottom"),
        "expected": expected,          # ⭐ Step 3
        "window": window,              # ⭐ Step 4
        "ocr": geom.get("ocr"),
        "debug_images": debug_images,
        "saved": save_mode != "none"
    })
