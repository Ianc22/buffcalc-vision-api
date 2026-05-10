# web/services/compare_engine.py

# Where you compute final confidence for panel top:
def finalize_panel_top_conf(panel_top):
    base = panel_top.get("confidence", 0.0)
    ocr_align = panel_top.get("ocr_alignment", None)

    if ocr_align is None:
        return base

    # blend primary + OCR alignment
    return 0.7 * base + 0.3 * ocr_align

# Store it in geometry:
# geometry["panel_top_y"] = panel_top["y"]
# geometry["panel_top_confidence"] = finalize_panel_top_conf(panel_top)
# geometry["panel_top_method"] = panel_top["method"]
