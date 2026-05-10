# visions_debug/overlays/tab_strip.py

from PIL import ImageDraw
from visions_geom.geometry.bounds import Bounds

def draw_tab_strip_overlay(
    full_img,
    tab_strip_bounds: Bounds,
    button_bounds: Bounds,
    tab_segments_bounds,
    selected_idx: int,
    refined_scan_left: int | None = None,
    fallback_used: bool = False
):
    """
    Draws:
      - tab strip bounds (cyan)
      - refined scan region (orange, optional)
      - button vertical bounds (yellow)
      - per-tab segments (white/red)
      - fallback indicator (text)
    Returns a new PIL image.
    """
    overlay = full_img.copy()
    draw = ImageDraw.Draw(overlay)

    # Tab strip region
    draw.rectangle(
        tab_strip_bounds.inflate(1, 1).as_tuple(),
        outline="cyan",
        width=3
    )

    # Refined scan region
    if refined_scan_left is not None:
        draw.rectangle(
            (
                refined_scan_left,
                tab_strip_bounds.top - 200,
                tab_strip_bounds.right,
                tab_strip_bounds.bottom
            ),
            outline="orange",
            width=2
        )

    # Button bounds
    btn_global = button_bounds.shift(
        dx=tab_strip_bounds.left,
        dy=tab_strip_bounds.top
    )
    draw.rectangle(btn_global.inflate(1, 1).as_tuple(), outline="yellow", width=2)

    # Tab segments
    for i, local_b in enumerate(tab_segments_bounds):
        gb = local_b.shift(
            dx=tab_strip_bounds.left,
            dy=tab_strip_bounds.top
        )
        color = "red" if i == selected_idx else "white"
        draw.rectangle(gb.inflate(1, 1).as_tuple(), outline=color, width=2)

    # Fallback indicator
    if fallback_used:
        draw.text(
            (tab_strip_bounds.left, tab_strip_bounds.top - 20),
            "FALLBACK",
            fill="red"
        )

    return overlay


def draw_tab_brightness_overlay(
    full_img,
    tab_strip_bounds: Bounds,
    seg_bounds,
    brightness,
    selected_idx: int
):
    """
    Draws a heatmap overlay for tab brightness.
    Returns a new PIL image.
    """
    overlay = full_img.copy()
    draw = ImageDraw.Draw(overlay)

    max_b = max(brightness) if brightness else 1
    norm = [b / max_b for b in brightness]

    for i, sb in enumerate(seg_bounds):
        gb = sb.shift(dx=tab_strip_bounds.left, dy=tab_strip_bounds.top)

        intensity = int(norm[i] * 255)
        color = (intensity, 0, 255 - intensity)

        outline = "white" if i == selected_idx else None

        draw.rectangle(gb.as_tuple(), fill=color, outline=outline, width=2)

    return overlay
