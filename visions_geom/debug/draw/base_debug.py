# visions_geom/debug/draw/base_debug.py

from PIL import Image
from typing import Dict

from visions_geom.debug.context import DebugContext
from visions_debug.overlays.geometry import draw_geometry_overlay


def generate_base_debug_assets(ctx: DebugContext) -> Dict[str, Image.Image]:
    img = ctx.original_img.copy()

    return {
        "geometry": draw_geometry_overlay(img, ctx.geom_result),
        "summary": _make_summary_text(ctx),
        "fullSheet": None,
        "thumbnail": None,
        "tabOverlay": None,
        "yellowMask": None,
        "classification": None,
        "segmentsMontage": None,
    }

def _make_summary_text(ctx: DebugContext):
    g = ctx.geom_result

    # Always show final confidence if available
    lines = []
    if hasattr(g, "final_conf"):
        lines.append(f"Final Confidence: {g.final_conf:.3f}")

    # Comparison-specific subtype info
    subtype = getattr(g, "comparison_subtype", None)
    if subtype:
        lines.extend([
            f"Subtype: {subtype.subtype}",
            f"Mode: {subtype.mode_used}",
            f"Subtype Confidence: {subtype.subtype_conf:.3f}",
            f"Selected Index: {subtype.selected_idx}",
            f"Yellow Scores: {subtype.yellow_scores}",
            f"Brightness Scores: {subtype.brightness_scores}",
        ])
        return lines

    # If no subtype and no other screen-specific summary:
    lines.append(f"No subtype for screen_type={ctx.screen_type}")
    return lines

