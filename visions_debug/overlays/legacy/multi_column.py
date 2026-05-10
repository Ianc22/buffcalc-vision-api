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
