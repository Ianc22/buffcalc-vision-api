# visions_geom/services/debug_assets.py

from PIL import Image
from typing import Any, Dict
from visions_geom.debug.context import DebugContext

from visions_debug.overlays.full_debug_sheet import make_full_debug_sheet
from visions_debug.overlays.geometry import draw_geometry_overlay
from visions_debug.overlays.montage import make_segment_montage
from visions_debug.overlays.tab_segmentation import (
    draw_classification_overlay,
    draw_tab_overlay,
    draw_yellow_mask_overlay
)
from visions_debug.overlays.thumbnail import make_thumbnail
from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult

# def generate_debug_assets(original_img, sample_meta, run_meta):
def generate_debug_assets_org(original_img, geom, tab_row_img, sample, comparison_subtype, final_conf):
    # 1. Geometry overlay
    original_img.debug_images["geometry"] = draw_geometry_overlay(
        original_img,
        original_img._geom_result
    )

    # 2. Tab overlay (structure)
    original_img.debug_images["tab_overlay"] = draw_tab_overlay(
        original_img,
        geom["tab_strip_bounds"],
        geom["button_bounds"],
        sample.seg_bounds,
        selected_idx=comparison_subtype.selected_idx
    )

    # 3. Yellow mask overlay (signal)
    original_img.debug_images["yellow_mask"] = draw_yellow_mask_overlay(
        tab_row_img,
        sample.segments,
        comparison_subtype.yellow_scores
    )

    # 4. Classification overlay (decision)
    original_img.debug_images["classification"] = draw_classification_overlay(
        tab_row_img,
        sample.seg_bounds,
        comparison_subtype.yellow_scores,
        comparison_subtype.brightness_scores,
        selected_idx=comparison_subtype.selected_idx,
        mode=comparison_subtype.mode_used,
        confidence=final_conf
    )

    original_img.debug_images["clean_segments"] = sample.clean_segments
    original_img.debug_images["boosted_segments"] = sample.boosted_segments

    original_img.debug_images["segments_montage"] = make_segment_montage(
        sample.segments,
        sample.clean_segments,
        sample.boosted_segments
    )

    summary = [
        f"Subtype: {comparison_subtype.subtype}",
        f"Mode: {comparison_subtype.mode_used}",
        f"Subtype Confidence: {comparison_subtype.subtype_conf:.3f}",
        f"Final Confidence: {final_conf:.3f}",
        f"Selected Index: {comparison_subtype.selected_idx}",
        f"Yellow Scores: {comparison_subtype.yellow_scores}",
        f"Brightness Scores: {comparison_subtype.brightness_scores}",
    ]

    original_img.debug_images["full_sheet"] = make_full_debug_sheet(
        geometry_imgs=original_img.debug_images["geometry"],
        tab_overlay=original_img.debug_images["tab_overlay"],
        yellow_mask=original_img.debug_images["yellow_mask"],
        classification=original_img.debug_images["classification"],
        segments_montage=original_img.debug_images["segments_montage"],
        summary_text=summary,
    )

    original_img.debug_images["thumbnail"] = make_thumbnail(
        tab_overlay=original_img.debug_images["tab_overlay"],
        classification=original_img.debug_images["classification"],
        yellow_mask=original_img.debug_images["yellow_mask"],
        segments_montage=original_img.debug_images["segments_montage"],
    )


# def generate_debug_assets(ctx: DebugContext) -> Dict[str, Any]:
#     """
#     Generate all debug images for a sample.
#     Returns a dict: { key: PIL.Image }
#     """

#     img = ctx.original_img.copy()
#     geom = ctx.geom

#     debug_images: Dict[str, Image.Image] = {}

#     # ------------------------------------------------------------
#     # GEOMETRY OVERLAY (always generated)
#     # ------------------------------------------------------------
#     # debug_images["geometry"] = draw_geometry_overlay(
#     #     img,
#     #     img._geom_result
#     # )

#     # ------------------------------------------------------------
#     # COMPARISON-SPECIFIC OVERLAYS
#     # ------------------------------------------------------------
#     if (
#         ctx.screen_type == "comparison"
#         and ctx.tab_row_img is not None
#         and ctx.sample is not None
#         and ctx.comparison_subtype is not None
#         and geom.get("tab_strip_bounds") is not None
#         and geom.get("button_bounds") is not None
#     ):
#         sample: BrightnessSample = ctx.sample
#         subtype: ComparisonSubtype = ctx.comparison_subtype
#         tab_row_img = ctx.tab_row_img
#         final_conf = ctx.final_conf

#         # debug_images["tab_overlay"] = draw_tab_overlay(
#         #     img,
#         #     geom.get("tab_strip_bounds"),
#         #     geom.get("button_bounds"),
#         #     sample.seg_bounds,
#         #     selected_idx=subtype.selected_idx
#         # )

#         # debug_images["yellow_mask"] = draw_yellow_mask_overlay(
#         #     tab_row_img,
#         #     sample.segments,
#         #     subtype.yellow_scores
#         # )

#         # debug_images["classification"] = draw_classification_overlay(
#         #     tab_row_img,
#         #     sample.seg_bounds,
#         #     subtype.yellow_scores,
#         #     subtype.brightness_scores,
#         #     selected_idx=subtype.selected_idx,
#         #     mode=subtype.mode_used,
#         #     confidence=final_conf
#         # )

#         # debug_images["clean_segments"] = sample.clean_segments
#         # debug_images["boosted_segments"] = sample.boosted_segments

#         # debug_images["segments_montage"] = make_segment_montage(
#         #     sample.segments,
#         #     sample.clean_segments,
#         #     sample.boosted_segments
#         # )

#     else:
#         # Provide empty placeholders so full_sheet doesn't crash
#         debug_images["tab_overlay"] = None
#         debug_images["yellow_mask"] = None
#         debug_images["classification"] = None
#         debug_images["segments_montage"] = None

#     # ------------------------------------------------------------
#     # SUMMARY TEXT
#     # ------------------------------------------------------------
#     subtype = ctx.comparison_subtype

#     if subtype:
#         summary = [
#             f"Subtype: {subtype.subtype}",
#             f"Mode: {subtype.mode_used}",
#             f"Subtype Confidence: {subtype.subtype_conf:.3f}",
#             f"Final Confidence: {ctx.final_conf:.3f}",
#             f"Selected Index: {subtype.selected_idx}",
#             f"Yellow Scores: {subtype.yellow_scores}",
#             f"Brightness Scores: {subtype.brightness_scores}",
#         ]
#     else:
#         summary = [f"No subtype for screen_type={ctx.screen_type}"]

#     # ------------------------------------------------------------
#     # FULL SHEET + THUMBNAIL
#     # ------------------------------------------------------------
#     # debug_images["full_sheet"] = make_full_debug_sheet(
#     #     geometry_imgs=debug_images["geometry"],
#     #     tab_overlay=debug_images["tab_overlay"],
#     #     yellow_mask=debug_images["yellow_mask"],
#     #     classification=debug_images["classification"],
#     #     segments_montage=debug_images["segments_montage"],
#     #     summary_text=summary,
#     # )

#     # debug_images["thumbnail"] = make_thumbnail(
#     #     tab_overlay=debug_images["tab_overlay"],
#     #     classification=debug_images["classification"],
#     #     yellow_mask=debug_images["yellow_mask"],
#     #     segments_montage=debug_images["segments_montage"],
#     # )

#     return debug_images
