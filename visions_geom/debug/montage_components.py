# visions_geom/debug/montage_components.py

from PIL import Image
import os
from datetime import datetime


def load_img(path):
    return Image.open(path)


def build_components_dict(results_dir, fname, classification_result, screenshot):
    """
    Builds the components dict required by build_montage().
    """

    def p(name):
        return os.path.join(results_dir, f"{fname}_{name}.png")

    # --- Load images ---
    original = load_img(os.path.join(results_dir, f"{fname}.png"))
    geometry_overlay = load_img(p("full_overlay"))
    tab_strip = load_img(p("tab_strip"))
    tab_strip_clean = load_img(p("tab_strip_clean"))
    tab_strip_boosted = load_img(p("tab_strip_boosted"))

    vertical_profile = load_img(p("vertical_profile"))
    horizontal_profile_full = load_img(p("edge_profile"))
    horizontal_profile_refined = load_img(p("edge_profile_refined"))

    brightness_heatmap = load_img(p("brightness_heatmap"))

    # Tab segments (raw only for now)
    tab_segments = []
    for i in range(4):
        seg_path = p(f"tab_button_{i}")
        if os.path.exists(seg_path):
            tab_segments.append(load_img(seg_path))

    # --- Metadata ---
    brightness = classification_result.get("brightness", [])
    brightness_text = "\n".join(
        f"Tab {i}: {b:.2f}" for i, b in enumerate(brightness)
    )

    metadata = {
        "filename": fname,
        "screen_type": "comparison",  # for now
        "subtype": classification_result.get("subtype"),
        "confidence": classification_result.get("confidence"),
        "resolution": f"{screenshot.width}x{screenshot.height}",
        "thresholds": classification_result.get("thresholds", {}),
        "timestamp": datetime.utcnow().isoformat(),
        "brightness_text": brightness_text,
    }

    # --- Cluster summary + signal stats ---
    cluster_summary = classification_result.get("cluster_summary", "(none)")
    signal_stats = classification_result.get("signal_stats", "(none)")

    # --- Final dict ---
    return {
        "original": original,
        "geometry_overlay": geometry_overlay,
        "tab_strip": tab_strip,
        "tab_strip_clean": tab_strip_clean,
        "tab_strip_boosted": tab_strip_boosted,
        "tab_segments": tab_segments,
        "brightness_heatmap": brightness_heatmap,
        "vertical_profile": vertical_profile,
        "horizontal_profile_full": horizontal_profile_full,
        "horizontal_profile_refined": horizontal_profile_refined,
        "metadata": metadata,
        "cluster_summary": cluster_summary,
        "signal_stats": signal_stats,
    }
