# visions_geom\debug\draw\comparison_debug.py
from __future__ import annotations
from typing import TYPE_CHECKING
from PIL import Image
from typing import Dict

from visions_geom.debug.context import DebugContext
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult

from visions_debug.overlays.tab_segmentation import (
    draw_classification_overlay, draw_tab_overlay, draw_yellow_mask_overlay,
)
from visions_debug.overlays.montage import make_segment_montage

from visions_geom.debug.context import DebugContext
from visions_debug.overlays.tab_segmentation import (
    draw_classification_overlay,
    draw_tab_overlay,
    draw_yellow_mask_overlay,
)
from visions_debug.overlays.montage import make_segment_montage

if TYPE_CHECKING:
    from visions_geom.results.comparison import ComparisonGeometryResult

def make_phase_animation(geometry_imgs):
    """
    Produces a list of PIL frames showing the geometry phases in order.
    """
    frames = []

    # Order matters
    phase_keys = [
        "phase_header",
        "phase_tab_row",
        "phase_content",
        "all_phases",
    ]

    for key in phase_keys:
        img = geometry_imgs.get(key)
        if img is not None:
            frames.append(img.copy())

    return frames

def save_phase_animation_gif(frames, duration=500):
    if not frames:
        return None

    gif = io.BytesIO()
    frames[0].save(
        gif,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0
    )
    gif.seek(0)
    return gif

def draw_selected_tab_overlay(tab_row_img, seg_bounds, selected_idx):
    overlay = tab_row_img.copy()
    draw = ImageDraw.Draw(overlay)

    for i, seg in enumerate(seg_bounds):
        color = "red" if i == selected_idx else "white"
        draw.rectangle(seg.as_tuple(), outline=color, width=3)

    return overlay

def draw_brightness_overlay(tab_row_img, seg_bounds, brightness_scores):
    overlay = tab_row_img.copy()
    draw = ImageDraw.Draw(overlay)

    max_b = max(brightness_scores) if brightness_scores else 1

    for i, seg in enumerate(seg_bounds):
        intensity = brightness_scores[i] / max_b
        alpha = int(80 + 120 * intensity)
        color = (255, 255, 0, alpha)

        mask = Image.new("RGBA", overlay.size, (0, 0, 0, 0))
        mdraw = ImageDraw.Draw(mask)
        mdraw.rectangle(seg.as_tuple(), fill=color)

        overlay = Image.alpha_composite(overlay.convert("RGBA"), mask)

    return overlay.convert("RGB")


def make_tab_selection_animation(tab_row_img, seg_bounds, yellow_scores, brightness_scores, selected_idx):
    """
    Produces a list of PIL frames showing the tab selection process:
      1. Original tab row
      2. Yellow mask overlay
      3. Brightness overlay
      4. Selected tab highlight
      5. Final classification frame
    """
    frames = []

    # 1. Original
    frames.append(tab_row_img.copy())

    # 2. Yellow mask overlay
    yellow_overlay = draw_yellow_mask_overlay(
        tab_row_img,
        None,  # segments not needed
        yellow_scores,
        seg_bounds
    )
    frames.append(yellow_overlay)

    # 3. Brightness overlay (if available)
    if brightness_scores:
        brightness_overlay = draw_brightness_overlay(
            tab_row_img,
            seg_bounds,
            brightness_scores
        )
        frames.append(brightness_overlay)

    # 4. Selected tab highlight
    selected_overlay = draw_selected_tab_overlay(
        tab_row_img,
        seg_bounds,
        selected_idx
    )
    frames.append(selected_overlay)

    # 5. Final classification frame
    final_overlay = draw_classification_overlay(
        tab_row_img,
        seg_bounds,
        yellow_scores,
        brightness_scores,
        selected_idx=selected_idx,
        mode="yellow" if brightness_scores is None else "fallback",
        confidence=max(yellow_scores) if yellow_scores else 0
    )
    frames.append(final_overlay)

    return frames


def generate_comparison_debug_assets(ctx: DebugContext) -> Dict[str, Image.Image]:
    """
    Generates all debug assets for comparison screens using the new pipeline:
      - geometry (vertical)
      - segmentation (horizontal)
      - tab selection (yellow/brightness)
      - optional brightness overlays
    """

    g: ComparisonGeometryResult = ctx.geom_result

    if (
        g.slices.get("tab_row") is None
        or g.segmentation is None
        or g.tab_selection is None
        or g.segmentation.get("tab_row_bounds") is None
    ):
        return {}

    img = ctx.original_img.copy()

    segments = g.segmentation.get("segments")
    seg_bounds = g.segmentation.get("seg_bounds")
    selected_tab_idx = g.tab_selection.get("selected_idx", -1)
    
    panel_bounds: PanelBounds = g.segmentation.get("panel_bounds")
    tab_row_bounds = g.segmentation.get("tab_row_bounds")
    
    header_bounds = g.segmentation.get("header_bounds")
    # fw, fh = img.size
    # content_slice = img.crop((panel_bounds.left, 0, panel_bounds.right, fh))
    assets = {
        # --- Tab overlay (always available) ---
        "tabOverlay": draw_tab_overlay(
            img,
            panel_bounds,
            tab_row_bounds,
            seg_bounds,
            selected_tab_idx
        )
    }

    # --- Optional brightness/yellow overlays ---
    if g.brightness and g.slices.get("tab_row"):
        assets["yellowMask"] = draw_yellow_mask_overlay(
            g.slices.get("tab_row"),
            segments,
            g.tab_selection["yellow_scores"],
            seg_bounds
        )

        assets["classification"] = draw_classification_overlay(
            g.slices.get("tab_row"),
            seg_bounds,
            g.tab_selection["yellow_scores"],
            g.tab_selection.get("brightness_scores"),
            selected_idx=selected_tab_idx,
            mode=g.comparison_subtype.mode_used if g.comparison_subtype else None,
            confidence=g.final_conf
        )

        # [phase_header, phase_tab_row, phase_content, all_phases]
        # geometry_imgs = ctx.geom_result.raw_geom  # or merged["geometry"]

        # frames = make_phase_animation(geometry_imgs)

        # assets["phaseAnimationFrames"] = frames

        # assets["phaseAnimationGif"] = save_phase_animation_gif(frames)

        frames = make_tab_selection_animation(
            g.slices["tab_row"],
            seg_bounds,
            g.tab_selection["yellow_scores"],
            g.tab_selection.get("brightness_scores"),
            selected_tab_idx
        )

        assets["tabSelectionFrames"] = frames

        assets["tabSelectionGif"] = save_phase_animation_gif(frames, duration=400)


        # Segments
        # assets["rawSegments"] = g.brightness.segments
        # assets["cleanSegments"] = g.brightness.clean_segments
        # assets["boostedSegments"] = g.brightness.boosted_segments
        
        # montage
        assets["segmentsMontage"] = make_segment_montage(
            segments,
            g.brightness.clean_segments,
            g.brightness.boosted_segments,
            yellow_scores=g.tab_selection["yellow_scores"],
            brightness_scores=g.tab_selection.get("brightness_scores"),
            selected_idx=selected_tab_idx
        )

    return assets


# def generate_comparison_debug_assets_v1(ctx: DebugContext) -> Dict[str, Image.Image]:
#     if (
#         ctx.tab_row_img is None
#         or ctx.brightness is None
#         or ctx.comparison_subtype is None
#         or ctx.geom_result.get("tab_row_bounds") is None
#         # or ctx.geometry.get("button_bounds") is None
#     ):
#         return {}

#     # if hasattr(ctx.brightness, "seg_bounds"): 
#     #     ctx.geometry["button_bounds"] = ctx.brightness.seg_bounds

#     img = ctx.original_img.copy()
#     geom = ctx.geom_result
    
#     sample: BrightnessSample = ctx.brightness
#     subtype: ComparisonSubtypeResult = ctx.comparison_subtype
#     tab_row_img = ctx.tab_row_img
#     final_conf = ctx.final_conf

#     return {
#         "tabOverlay": _draw_tab_overlay(img, geom, sample, subtype),
#         "yellowMask": _draw_yellow_mask_overlay(sample, subtype, tab_row_img),
#         "classification": _draw_classification_overlay(sample, subtype, tab_row_img, final_conf),
#         "cleanSegments": sample.clean_segments,
#         "boostedSegments": sample.boosted_segments,
#         "segmentsMontage": _make_segment_montage(sample, subtype),
#     }
