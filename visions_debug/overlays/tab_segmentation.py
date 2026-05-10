# visions_debug/overlays/tab_segmentation.py

from PIL import Image, ImageDraw

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.panel_bounds import PanelBounds

def draw_tab_overlay(
    full_img,
    panel_bounds: PanelBounds,
    tab_row_bounds: Bounds,
    seg_bounds: list[Bounds],
    selected_idx: int,
    *,
    show_labels=True
):
    """
    Draws:
      - tab row bounds (cyan)
      - per-tab segments (white/red)
      - selected tab (red)
    Coordinates are mapped into FULL screenshot space.
    """
    overlay = full_img.copy()
    draw = ImageDraw.Draw(overlay)

    # ------------------------------------------------------------
    # 1. Draw tab row bounds in FULL screenshot coordinates
    # ------------------------------------------------------------
    tab_left   = panel_bounds.left
    tab_right  = panel_bounds.right
    tab_top    = tab_row_bounds.top
    tab_bottom = tab_row_bounds.bottom

    draw.rectangle(
        (tab_left, tab_top, tab_right, tab_bottom),
        outline="cyan",
        width=3
    )

    # ------------------------------------------------------------
    # 2. Draw each tab segment
    # ------------------------------------------------------------
    for i, seg in enumerate(seg_bounds):
        # seg is local to tab_row image
        seg_left   = tab_left + seg.left
        seg_right  = tab_left + seg.right
        seg_top    = tab_top + seg.top
        seg_bottom = tab_top + seg.bottom

        is_selected = (i == selected_idx)
        color = "red" if is_selected else "white"

        draw.rectangle(
            (seg_left, seg_top, seg_right, seg_bottom),
            outline=color,
            width=2
        )

        if show_labels:
            draw.text((seg_left + 4, seg_top + 4), str(i), fill=color)

    return overlay


def draw_tab_overlay(
    full_img,
    header_bounds: PanelBounds,
    tab_row_bounds: Bounds,
    seg_bounds: list[Bounds],
    selected_idx: int,
    *,
    show_labels=True
):
    """
    Draws:
      - tab row bounds (cyan)
      - per-tab segments (white/red)
      - selected tab (red)
    Returns a new PIL image.
    """
    overlay = full_img.copy()
    draw = ImageDraw.Draw(overlay)
    w, h = full_img.size
    # pad_top = 
    shifted = tab_row_bounds #.shift(header_bounds.left,header_bounds.top)
    # Tab row region
    draw.rectangle(
        shifted.inflate(1, 1).as_tuple(),
        outline="cyan",
        width=3
    )

    # Tab segments
    for i, seg in enumerate(seg_bounds):
        shifted = seg.shift(tab_row_bounds.left,tab_row_bounds.top)
        is_selected = (selected_idx is not None and selected_idx >= 0 and i == selected_idx)
        color = "red" if is_selected else "white"

        draw.rectangle(shifted.inflate(1, 1).as_tuple(), outline=color, width=2)

        if show_labels:
            x, y = shifted.left + 4, shifted.top + 4
            draw.text((x+1, y+1), f"{i}", fill="black")
            draw.text((x, y), f"{i}", fill=color)

    return overlay

def draw_yellow_mask_overlay(tab_row_img, segments, yellow_scores, seg_bounds):
    """
    Overlays yellow detection mask on each tab segment.
    Returns a PIL image.
    """
    import numpy as np
    import cv2
    from PIL import Image, ImageDraw

    overlay = tab_row_img.copy()
    draw = ImageDraw.Draw(overlay)

    for i, seg in enumerate(segments):
        # Convert segment to HSV
        arr = np.array(seg.convert("RGB"))
        hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

        # Yellow mask
        yellow_mask = (
            (hsv[..., 0] >= 20) &
            (hsv[..., 0] <= 60) &
            (hsv[..., 1] > 80)
        )

        # Semi-transparent yellow overlay
        mask_img = Image.fromarray((yellow_mask * 180).astype(np.uint8))
        mask_img = mask_img.convert("RGBA")
        mask_img.putalpha(120)

        # Paste into correct local position
        b = seg_bounds[i]   # Bounds object
        overlay.paste(mask_img, (b.left, b.top), mask_img)

        # Label with yellow score
        draw.text((b.left + 4, b.top + 4), f"{yellow_scores[i]:.2f}", fill="yellow")

    return overlay

def draw_classification_overlay(
    tab_row_img,
    seg_bounds,
    yellow_scores,
    brightness_scores,
    selected_idx,
    mode,
    confidence
):
    """
    Draws a heatmap overlay for classification:
      - yellow density heatmap
      - brightness fallback heatmap
      - selected tab highlight
      - mode label (yellow/fallback)
      - confidence label
    """
    overlay = tab_row_img.copy().convert("RGBA")
    draw = ImageDraw.Draw(overlay)

    # --- Safe normalization ---
    max_y = max(yellow_scores) if yellow_scores else 1
    max_b = max(brightness_scores) if brightness_scores else 1

    # --- Mode fallback ---
    mode = mode or "yellow"

    for i, sb in enumerate(seg_bounds):
        # Bounds are already relative to tab_row_img
        gb = sb.as_tuple()

        # --- Yellow heatmap ---
        y_intensity = int((yellow_scores[i] / max_y) * 255)
        y_color = (y_intensity, y_intensity, 0, 120)

        # --- Brightness heatmap (optional) ---
        if brightness_scores:
            b_intensity = int((brightness_scores[i] / max_b) * 255)
            b_color = (b_intensity, 0, 255 - b_intensity, 120)
        else:
            b_color = (0, 0, 0, 0)

        # --- Choose based on mode ---
        color = y_color if mode == "yellow" else b_color

        # --- Draw heatmap ---
        heat = Image.new("RGBA", overlay.size)
        heat_draw = ImageDraw.Draw(heat)
        heat_draw.rectangle(gb, fill=color)
        overlay = Image.alpha_composite(overlay, heat)

        # --- Selected tab outline ---
        if i == selected_idx:
            draw.rectangle(gb, outline="red", width=3)

    # --- Labels ---
    draw.text((5, 5), f"Mode: {mode}", fill="white")
    draw.text((5, 25), f"Conf: {confidence:.2f}", fill="white")

    return overlay
