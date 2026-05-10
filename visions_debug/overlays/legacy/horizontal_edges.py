# visions_debug/overlays/horizontal_edges.py

import numpy as np
from PIL import ImageDraw

def draw_horizontal_edges_in_scan_region(
    img,
    scan_left,
    slice_top,
    slice_bottom,
    num_lines=12
):
    """
    Draws horizontal edge detections inside a scan region.
    - lime = top N strongest edges
    - yellow = median of top N
    - orange = absolute strongest edge
    """
    w, h = img.size
    half_width = (w // 2) - 50

    slice_img = img.crop((scan_left, slice_top, img.width, slice_bottom))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    top_indices = np.argsort(strength)[-num_lines:]
    median_idx = int(np.median(top_indices))
    strongest_idx = int(np.argmax(strength))

    out = img.copy()
    draw = ImageDraw.Draw(out)

    # Top-N (lime)
    for idx in sorted(top_indices):
        y = slice_top + idx
        draw.line(
            (scan_left, y, scan_left + half_width, y),
            fill="lime",
            width=2
        )
        draw.text((scan_left + 5, y + 2), f"{y}", fill="lime")

    # Median (yellow)
    median_y = slice_top + median_idx
    draw.line(
        (scan_left, median_y, scan_left + half_width, median_y),
        fill="yellow",
        width=3
    )
    draw.text((scan_left + 5, median_y + 2), f"MED {median_y}", fill="yellow")

    # Strongest (orange)
    strongest_y = slice_top + strongest_idx
    draw.line(
        (scan_left, strongest_y, scan_left + half_width, strongest_y),
        fill="orange",
        width=3
    )
    draw.text((scan_left + 5, strongest_y + 2), f"MAX {strongest_y}", fill="orange")

    return out
