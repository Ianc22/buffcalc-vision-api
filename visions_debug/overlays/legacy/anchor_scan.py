# visions_debug/overlays/anchor_scan.py

from PIL import ImageDraw

def draw_anchor_scan_region(
    img,
    anchor_y,
    slice_top,
    slice_bottom,
    scan_left=0
):
    """
    Draws the scan region used around an anchor Y, plus the anchor line.
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)

    draw.rectangle(
        (scan_left, slice_top, img.width, slice_bottom),
        outline="cyan",
        width=3
    )

    draw.line((0, anchor_y, img.width, anchor_y), fill="red", width=2)
    draw.text((10, anchor_y + 5), f"ANCHOR Y={anchor_y}", fill="red")

    draw.text((scan_left + 10, slice_top + 5), f"SCAN TOP={slice_top}", fill="cyan")
    draw.text((scan_left + 10, slice_bottom - 20), f"SCAN BOTTOM={slice_bottom}", fill="cyan")

    return out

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
# visions_debug/overlays/expected_ranges.py

from PIL import Image, ImageDraw

def draw_expected_ranges(img, ctx, geom, window=10):
    """
    Draw translucent expected ranges + detected lines.
    """
    w, h = img.size
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Expected pixel positions
    expected_top = int(ctx.panel_top_thr * h)
    expected_tab = int(ctx.tab_thr * h)
    expected_bottom = int(ctx.bottom_thr * h)

    # Colors
    color_top = (0, 255, 0, 80)
    color_tab = (0, 0, 255, 80)
    color_bottom = (255, 0, 0, 80)

    # Expected bands
    draw.rectangle([0, expected_top - window, w, expected_top + window], fill=color_top)
    draw.rectangle([0, expected_tab - window, w, expected_tab + window], fill=color_tab)
    draw.rectangle([0, expected_bottom - window, w, expected_bottom + window], fill=color_bottom)

    # Detected lines
    if geom.get("panel_top") is not None:
        draw.line([0, geom["panel_top"], w, geom["panel_top"]], fill=(0, 255, 0, 255), width=2)

    if geom.get("tab_row") is not None:
        draw.line([0, geom["tab_row"], w, geom["tab_row"]], fill=(0, 0, 255, 255), width=2)

    if geom.get("panel_bottom") is not None:
        draw.line([0, geom["panel_bottom"], w, geom["panel_bottom"]], fill=(255, 0, 0, 255), width=2)

    return overlay
# visions_debug/overlays/heatmaps.py

from PIL import Image, ImageDraw

def draw_expected_heatmap(img, expected, window=10):
    out = img.copy()
    draw = ImageDraw.Draw(out, "RGBA")
    w, h = img.size

    for key, y in expected.items():
        draw.rectangle([0, y - window, w, y + window], fill=(255, 255, 0, 60))

    return out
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
# visions_debug/overlays/multi_column.py

import numpy as np
from PIL import Image, ImageDraw

def draw_multi_column_edges(img, clusters, panel_top, panel_bottom, scan_left):
    out = img.copy()
    draw = ImageDraw.Draw(out)

    colors = ["purple", "blue", "green", "orange", "pink", "red"]

    for ci, cluster in enumerate(clusters):
        color = colors[ci % len(colors)]
        for x in cluster:
            draw.line((x, panel_top, x, panel_bottom), fill=color, width=2)
            draw.text((x + 2, panel_top + 5), f"C{ci+1}", fill=color)

    return out

# (clustered vertical edges)
def draw_vertical_edges_in_scan_region(
    img,
    panel_top,
    panel_bottom,
    scan_left,
    num_lines=12,
    max_gap=10
):
    """
    Visualises vertical edge detection with cluster colouring.
    - Each cluster gets its own colour
    - First cluster = mail panel edge
    - White line = edge actually used
    - Orange = strongest edge
    - Yellow = median of top-N
    """
    w, h = img.size

    slice_img = img.crop((scan_left, panel_top, w, panel_bottom))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=1))
    strength = diffs.sum(axis=0)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    top_indices = sorted(np.argsort(strength)[-num_lines:])

    # Cluster indices
    clusters = []
    current = [top_indices[0]]
    for i in range(1, len(top_indices)):
        if top_indices[i] - top_indices[i - 1] <= max_gap:
            current.append(top_indices[i])
        else:
            clusters.append(current)
            current = [top_indices[i]]
    clusters.append(current)

    first_cluster = clusters[0]
    chosen_idx = int(np.median(first_cluster))
    chosen_x = scan_left + chosen_idx

    out = img.copy()
    draw = ImageDraw.Draw(out)

    # Scan region box
    draw.rectangle(
        (scan_left, panel_top, w, panel_bottom),
        outline="cyan",
        width=2
    )

    cluster_colors = ["purple", "blue", "green", "orange", "pink", "red"]

    # Draw clusters
    half_height = (panel_bottom - panel_top) // 2
    for ci, cluster in enumerate(clusters):
        color = cluster_colors[ci % len(cluster_colors)]
        for idx in cluster:
            x = scan_left + idx
            draw.line((x, panel_top, x, panel_top + half_height), fill=color, width=2)
            draw.text((x + 2, panel_top + 5), f"C{ci+1}:{x}", fill=color)

    # Chosen edge (white)
    draw.line((chosen_x, panel_top, chosen_x, panel_top + half_height),
              fill="white", width=4)
    draw.text((chosen_x + 2, panel_top + 20), f"USED {chosen_x}", fill="white")

    # Strongest edge (orange)
    strongest_idx = int(np.argmax(strength))
    x_max = scan_left + strongest_idx
    draw.line((x_max, panel_top, x_max, panel_top + half_height),
              fill="orange", width=3)
    draw.text((x_max + 2, panel_top + 35), f"MAX {x_max}", fill="orange")

    # Median of top-N (yellow)
    median_idx = int(np.median(top_indices))
    x_med = scan_left + median_idx
    draw.line((x_med, panel_top, x_med, panel_top + half_height),
              fill="yellow", width=3)
    draw.text((x_med + 2, panel_top + 50), f"MED {x_med}", fill="yellow")

    return out
# visions_debug/overlays/ocr_boxes.py

from PIL import ImageDraw

def draw_ocr_boxes(img, blocks):
    out = img.copy()
    draw = ImageDraw.Draw(out)

    for b in blocks:
        x0, y0, x1, y1 = b["bbox"]
        draw.rectangle([x0, y0, x1, y1], outline="orange", width=2)
        draw.text((x0, y0 - 12), b.get("text", ""), fill="orange")

    return out
# visions_debug/overlays/panel_bounds.py

from PIL import ImageDraw

def draw_panel_bounds(img, bounds):
    """
    Draws a magenta rectangle around the detected panel bounds.
    Expects bounds with .left, .top, .right, .bottom.
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)
    draw.rectangle(
        (bounds.left, bounds.top, bounds.right, bounds.bottom),
        outline="magenta",
        width=4
    )
    return out
# visions_debug/overlays/peaks.py

from PIL import ImageDraw

def draw_peaks(img, peaks):
    out = img.copy()
    draw = ImageDraw.Draw(out)
    w, _ = img.size

    for i, y in enumerate(peaks):
        draw.line([0, y, w, y], fill="magenta", width=2)
        draw.text((10, y + 2), f"P{i}:{y}", fill="magenta")

    return out
# visions_debug/overlays/vertical_edges.py

import numpy as np
from PIL import ImageDraw

def draw_vertical_edge_scan(img, num_lines=10):
    """
    Draws top-N strongest vertical edges along a central vertical slice.
    Orange lines + labels at Y positions.
    """
    w, h = img.size
    x = w // 2

    slice_img = img.crop((x, 0, x + 1, h))
    arr = np.array(slice_img.convert("L")).squeeze()

    diffs = np.abs(np.diff(arr))
    strength = np.convolve(diffs, np.ones(5) / 5, mode="same")

    top_indices = np.argsort(strength)[-num_lines:]

    out = img.copy()
    draw = ImageDraw.Draw(out)

    for y in sorted(top_indices):
        draw.line((0, y, w, y), fill="orange", width=2)
        draw.text((10, y + 2), f"Y={y}", fill="orange")

    return out
# visions_debug/overlays/vertical_signal.py

import io
import base64
import matplotlib.pyplot as plt
from PIL import Image

def draw_vertical_signal(signal):
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.plot(signal)
    ax.set_title("Vertical Signal")
    ax.set_xlabel("Y")
    ax.set_ylabel("Strength")

    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)

    return Image.open(buf)
