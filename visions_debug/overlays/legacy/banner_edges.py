# visions_debug/overlays/banner_edges.py

import numpy as np
from PIL import ImageDraw

def draw_banner_vertical_edges(img, panel_top):
    """
    Visualises strong vertical edges in a horizontal band near panel_top.
    Purple vertical lines at strong edge positions.
    """
    w, h = img.size
    y1 = panel_top
    y2 = panel_top + 40

    slice_img = img.crop((0, y1, w, y2))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=1))
    strength = diffs.sum(axis=0)
    strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    threshold = np.percentile(strength, 90)
    strong_edges = np.where(strength > threshold)[0]

    out = img.copy()
    draw = ImageDraw.Draw(out)

    for x in strong_edges:
        draw.line((x, y1, x, y2), fill="purple", width=2)

    return out
