# visions_debug/overlays/comparison_full.py

from PIL import ImageDraw
from visions_geom.geometry.bounds import Bounds

def draw_full_comparison_overlay(
    img,
    header_bounds: Bounds,
    tab_strip_bounds: Bounds,
    panel_bounds: Bounds,
    button_bounds: Bounds,
    tab_segments_bounds,
    selected_idx: int
):
    """
    Draws a full comparison overlay showing:
      - header region
      - tab strip region
      - panel region
      - button vertical bounds
      - tab segments (highlighting selected tab)
    Returns a new PIL image.
    """
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay)

    # Header
    draw.rectangle(header_bounds.as_tuple(), outline="blue", width=3)

    # Tab strip
    draw.rectangle(tab_strip_bounds.as_tuple(), outline="cyan", width=3)

    # Panel
    draw.rectangle(panel_bounds.as_tuple(), outline="green", width=3)

    # Button bounds (local → global)
    btn_global = button_bounds.shift(
        dx=tab_strip_bounds.left,
        dy=tab_strip_bounds.top
    )
    draw.rectangle(btn_global.as_tuple(), outline="yellow", width=2)

    # Tab segments
    for i, local_b in enumerate(tab_segments_bounds):
        gb = local_b.shift(
            dx=tab_strip_bounds.left,
            dy=tab_strip_bounds.top
        )
        color = "red" if i == selected_idx else "white"
        draw.rectangle(gb.inflate(1, 1).as_tuple(), outline=color, width=2)

    return overlay
