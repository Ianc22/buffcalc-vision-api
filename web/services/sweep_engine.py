# web/services/sweep_engine.py


from flask import Blueprint, request
from web.app_context import construct_ctx

sweep_bp = Blueprint("sweep", __name__)

# ------------------------------------------------------------
# SWEEP
# ------------------------------------------------------------
@sweep_bp.post("/sweep")
def sweep_thresholds():

    ctx, _, _, _ = construct_ctx(request)

    # Example: sweep panel_top from 0.40 → 0.70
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