# detect_panel.py

from PIL import Image, ImageDraw
import numpy as np

from debug_draw import (
    draw_anchor_scan_region,
    draw_banner_vertical_edges,
    draw_bottom_edge_scan,
    draw_bottom_edges_in_scan_region,
    draw_debug,
    draw_horizontal_edges_in_scan_region,
    draw_vertical_edge_scan,
    draw_vertical_edges_in_scan_region,
    save_out
)
from visions_geom.ui.ui_layout import PanelBounds, UILayout


def detect_content_panel_bounds(img: Image.Image, layout: UILayout) -> PanelBounds:
    """
    Detects the CONTENT PANEL (formerly 'god panel').
    Uses the anchor (BACK/X/header) as the top reference.
    """

    w, h = img.size
    anchor_x, anchor_y = layout.anchor_pos

    # -----------------------------
    # 1. TOP EDGE DETECTION
    # -----------------------------
    scan_left, panel_top = detect_top_edge(img, w, h, anchor_x, anchor_y)

    # -----------------------------
    # 2. LEFT / RIGHT EDGES
    # -----------------------------
    panel_left, panel_right = detect_side_edges(img, w, h, scan_left, panel_top)

    # -----------------------------
    # 3. PRE‑CLAMP BEFORE BOTTOM EDGE
    #    (prevents right < left errors)
    # -----------------------------
    panel_left = max(0, panel_left)
    panel_right = min(w, panel_right)
    panel_top = max(0, panel_top)

    # Safety: ensure left < right
    if panel_right <= panel_left:
        # debug_log(f"panel_right <= panel_left -> panel_left={panel_left}, panel_right={panel_right}")
        print(f"panel_right <= panel_left -> panel_left={panel_left}, panel_right={panel_right}")
        panel_left = 0
        panel_right = w

    # -----------------------------
    # 4. BOTTOM EDGE (now safe)
    # -----------------------------
    panel_bottom = detect_bottom_edge(img, panel_left, panel_right, panel_top, h)

    # Final clamp
    panel_bottom = min(h, panel_bottom)
    if panel_bottom <= panel_top:
        panel_bottom = h

    # -----------------------------
    # 5. BUILD PANEL BOUNDS
    # -----------------------------
    bounds = PanelBounds(
        top=panel_top,
        left=panel_left,
        right=panel_right,
        bottom=panel_bottom
    )

    # -----------------------------
    # 6. DEBUG OVERLAYS
    # -----------------------------
    draw_debug(img, bounds)
    draw_vertical_edge_scan(img)
    draw_banner_vertical_edges(img, panel_top)
    draw_bottom_edge_scan(img, panel_left, panel_top)

    return bounds

# ---------------------------------------------------------
# TOP EDGE
# ---------------------------------------------------------

def detect_top_edge(img, w, h, anchor_x, anchor_y):
    slice_top = max(0, int(anchor_y + 5))
    slice_bottom = min(h, int(anchor_y + 140))
    scan_left = max(0, int(anchor_x - 40))

    # Debug overlays
    draw_horizontal_edges_in_scan_region(img, scan_left, slice_top, slice_bottom)
    draw_anchor_scan_region(img, anchor_y, slice_top, slice_bottom, scan_left)

    # Extract slice
    horizontal_slice = img.crop((scan_left, slice_top, w, slice_bottom))
    save_scan_region(img, scan_left, slice_top, w, slice_bottom, label="top_scan_region")
    arr = np.array(horizontal_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    # # Median of top N edges
    # N = 12
    # top_indices = np.argsort(strength)[-N:]
    # median_idx = int(np.median(top_indices))

    # panel_top = slice_top + median_idx

    # Use strongest edge (orange line)
    strongest_idx = int(np.argmax(strength))
    panel_top = slice_top + strongest_idx
    
    return scan_left, panel_top


# ---------------------------------------------------------
# SIDE EDGES
# ---------------------------------------------------------

def detect_side_edges(img, w, h, scan_left, panel_top):
    scan_bottom = min(h, panel_top + 260)

    # Narrow scan region to leftmost 20% of screen
    scan_width = int(w * 0.2)
    scan_right = scan_left + scan_width
    left_scan = img.crop((scan_left, panel_top, scan_right, scan_bottom))

    arr = np.array(left_scan.convert("L"))
    diffs = np.abs(np.diff(arr, axis=1))
    strength = diffs.sum(axis=0)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    # Cluster top-N edges
    num_lines = 12
    top_indices = sorted(np.argsort(strength)[-num_lines:])

    def cluster_indices(indices, max_gap=10):
        clusters = []
        current = [indices[0]]
        for i in range(1, len(indices)):
            if indices[i] - indices[i - 1] <= max_gap:
                current.append(indices[i])
            else:
                clusters.append(current)
                current = [indices[i]]
        clusters.append(current)
        return clusters

    clusters = cluster_indices(top_indices)
    first_cluster = clusters[0]
    median_idx = int(np.median(first_cluster))
    panel_left = scan_left + median_idx

    # Right edge: scan from mid to right
    mid = int(w * 0.5)
    right_scan = img.crop((mid, panel_top, w, scan_bottom))
    arr_r = np.array(right_scan.convert("L"))
    diffs_r = np.abs(np.diff(arr_r, axis=1))
    strength_r = diffs_r.sum(axis=0)
    if len(strength_r) > 5:
        strength_r = np.convolve(strength_r, np.ones(5) / 5, mode="same")

    panel_right = mid + int(np.argmax(strength_r))

    draw_vertical_edges_in_scan_region(
        img,
        panel_top,
        scan_bottom,
        scan_left
    )

    return panel_left, panel_right

def detect_side_edges1(img, w, h, scan_left, panel_top):
    scan_bottom = min(h, panel_top + 260)
    left_scan_x1 = scan_left

    # left_scan = img.crop((left_scan_x1, panel_top, w, scan_bottom))
    scan_width = int(w * 0.6)
    scan_right = scan_left + scan_width
    left_scan = img.crop((scan_left, panel_top, scan_right, scan_bottom))

    save_scan_region(img, left_scan_x1, panel_top, w, scan_bottom, label="side_scan_region")
    arr = np.array(left_scan.convert("L"))

    diffs = np.abs(np.diff(arr, axis=1))
    strength = diffs.sum(axis=0)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    mid = len(strength) // 2

    left_region = strength[:mid]
    right_region = strength[mid:]

    panel_left = left_scan_x1 + int(np.argmax(left_region))
    panel_right = left_scan_x1 + mid + int(np.argmax(right_region))

    # Debug overlay
    draw_vertical_edges_in_scan_region(
        img,
        panel_top,
        scan_bottom,
        scan_left
    )

    return panel_left, panel_right


# ---------------------------------------------------------
# BOTTOM EDGE
# ---------------------------------------------------------

def detect_bottom_edge(img, panel_left, panel_right, panel_top, h):
    scan_bottom = min(h, panel_top + 400)
    slice_img = img.crop((panel_left, panel_top, panel_right, scan_bottom))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    # Cluster top-N edges
    num_lines = 12
    top_indices = sorted(np.argsort(strength)[-num_lines:])

    def cluster_indices(indices, max_gap=10):
        clusters = []
        current = [indices[0]]
        for i in range(1, len(indices)):
            if indices[i] - indices[i - 1] <= max_gap:
                current.append(indices[i])
            else:
                clusters.append(current)
                current = [indices[i]]
        clusters.append(current)
        return clusters

    clusters = cluster_indices(top_indices)

    # Reverse clusters to get bottom-up order
    clusters = clusters[::-1]
    first_cluster = clusters[0]
    median_idx = int(np.median(first_cluster))
    panel_bottom = panel_top + median_idx

    draw_bottom_edges_in_scan_region(
        img,
        panel_left,
        panel_right,
        panel_top,
        scan_bottom
    )

    return panel_bottom


def detect_bottom_edge1(img, panel_left, panel_right, panel_top, h):
    scan_bottom = min(h, panel_top + 400)
    slice_img = img.crop((panel_left, panel_top, panel_right, scan_bottom))
    arr = np.array(slice_img.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    # Cluster top-N edges
    num_lines = 12
    top_indices = sorted(np.argsort(strength)[-num_lines:])

    def cluster_indices(indices, max_gap=10):
        clusters = []
        current = [indices[0]]
        for i in range(1, len(indices)):
            if indices[i] - indices[i - 1] <= max_gap:
                current.append(indices[i])
            else:
                clusters.append(current)
                current = [indices[i]]
        clusters.append(current)
        return clusters

    clusters = cluster_indices(top_indices)

    # Reverse clusters to get bottom-up order
    clusters = clusters[::-1]
    first_cluster = clusters[0]
    median_idx = int(np.median(first_cluster))
    panel_bottom = panel_top + median_idx

    draw_bottom_edges_in_scan_region(
        img,
        panel_left,
        panel_right,
        panel_top,
        scan_bottom
    )

    return panel_bottom

def save_scan_region(img, x1, y1, x2, y2, label="scan_region"):
    """
    Saves the exact scan region being used for edge detection.
    Useful for debugging what part of the image is being analyzed.
    """
    cropped = img.crop((x1, y1, x2, y2))
    save_out(f"{label}.png", cropped)


# def detect_horizontal_edges_in_wedge(
#     img, bounds, wedge_offset=120, wedge_width=80,
#     num_lines=12, max_gap=10
# ):
#     """
#     Scans a vertical wedge (full height, narrow width) for horizontal edges.
#     Draws debug overlays: raw edges (purple), cluster spans (orange), medians (green).
#     """

#     scan_left = bounds.left + wedge_offset
#     scan_right = scan_left + wedge_width

#     # Draw wedge outline
#     draw = ImageDraw.Draw(img)
#     draw.rectangle(
#         (scan_left, bounds.top, scan_right, bounds.bottom),
#         outline="lime",
#         width=2
#     )
#     draw.text((scan_left + 2, bounds.top + 5), "WEDGE", fill="lime")

#     # Crop wedge
#     slice_img = img.crop((scan_left, bounds.top, scan_right, bounds.bottom))
#     arr = np.array(slice_img.convert("L"))

#     # Horizontal diffs
#     diffs = np.abs(np.diff(arr, axis=0))
#     strength = diffs.sum(axis=1)
#     if len(strength) > 5:
#         strength = np.convolve(strength, np.ones(5) / 5, mode="same")

#     # Top-N strongest horizontal edges
#     top_indices = sorted(np.argsort(strength)[-num_lines:])

#     # Draw raw edge hits (purple)
#     for idx in top_indices:
#         y = bounds.top + idx
#         draw.line((scan_left, y, scan_right, y), fill="purple", width=1)

#     # Cluster them
#     clusters = []
#     current = [top_indices[0]]
#     for i in range(1, len(top_indices)):
#         if top_indices[i] - top_indices[i - 1] <= max_gap:
#             current.append(top_indices[i])
#         else:
#             clusters.append(current)
#             current = [top_indices[i]]
#     clusters.append(current)

#     # Draw cluster spans + medians
#     for cluster in clusters:
#         top_y = bounds.top + min(cluster)
#         bot_y = bounds.top + max(cluster)
#         med_y = bounds.top + int(np.median(cluster))

#         # Orange span
#         draw.line((scan_left, top_y, scan_right, top_y), fill="orange", width=2)
#         draw.line((scan_left, bot_y, scan_right, bot_y), fill="orange", width=2)

#         # Green median
#         draw.line((scan_left, med_y, scan_right, med_y), fill="green", width=2)

#     return clusters



def extract_summary_rows(img, bounds, clusters, num_rows=3):
    rows = []
    for cluster in clusters[:num_rows]:
        top = bounds.top + min(cluster)
        bottom = bounds.top + max(cluster)
        row_crop = img.crop((bounds.left, top, bounds.right, bottom))
        rows.append(row_crop)
    return rows
