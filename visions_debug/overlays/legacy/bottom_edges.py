# visions_debug/overlays/bottom_edges.py


import numpy as np
from PIL import ImageDraw

def draw_bottom_edges_in_scan_region(
    img,
    panel_left,
    panel_right,
    panel_top,
    panel_bottom,
    num_lines=12
):
    """
    Visualises horizontal edge detection for the bottom of the mail panel.
    - lime  = top-N strongest edges
    - yellow = median of top-N
    - orange = strongest edge
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)

    # Scan region box
    draw.rectangle(
        (panel_left, panel_top, panel_right, panel_bottom),
        outline="cyan",
        width=2
    )

    slice_img = img.crop((panel_left, panel_top, panel_right, panel_bottom))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    top_indices = np.argsort(strength)[-num_lines:]
    median_idx = int(np.median(top_indices))
    strongest_idx = int(np.argmax(strength))

    half_width = (panel_right - panel_left) // 2

    # Top-N (lime)
    for idx in sorted(top_indices):
        y = panel_top + idx
        draw.line((panel_left, y, panel_left + half_width, y), fill="lime", width=2)
        draw.text((panel_left + 5, y + 2), f"{y}", fill="lime")

    # Median (yellow)
    y_med = panel_top + median_idx
    draw.line((panel_left, y_med, panel_left + half_width, y_med), fill="yellow", width=3)
    draw.text((panel_left + 5, y_med + 2), f"MED {y_med}", fill="yellow")

    # Strongest (orange)
    y_max = panel_top + strongest_idx
    draw.line((panel_left, y_max, panel_left + half_width, y_max), fill="orange", width=3)
    draw.text((panel_left + 5, y_max + 2), f"MAX {y_max}", fill="orange")

    return out


def draw_bottom_edge_scan(img, panel_left, panel_top):
    """
    Simple bottom-edge scan using a narrow vertical strip.
    """
    import numpy as np
    from PIL import ImageDraw

    w, h = img.size

    slice_img = img.crop((panel_left + 10, panel_top, panel_left + 40, h))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = np.convolve(diffs.sum(axis=1), np.ones(5) / 5, mode="same")

    y_offset = int(np.argmax(strength))
    y = panel_top + y_offset

    out = img.copy()
    draw = ImageDraw.Draw(out)
    draw.line((0, y, w, y), fill="blue", width=3)
    draw.text((10, y + 2), f"Bottom Y={y}", fill="blue")

    return out
