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
