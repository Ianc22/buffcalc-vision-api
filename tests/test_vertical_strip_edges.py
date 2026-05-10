# tests/test_vertical_strip_edges.py
import sys
import os
from PIL import Image, ImageDraw
import numpy as np
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from web.app_context import HORIZONTAL_TEST_OUTPUT
from tests.debug_draw import draw_detected_edges_overlay, draw_vertical_edges_overlay, draw_yellow_rows_overlay, draw_yellow_tab_boxes
from visions_geom.debug.draw.horizontal_overlay import plot_horizontal_profile
from visions_geom.geometry.tab_detector import detect_button_bounds_in_strip, segment_tab_buttons

def select_valid_tab_row_bottom(edges, top_edge, img, expected_tab_height=40):
    """
    Given a list of candidate bottom edges (sorted strongest → weakest),
    pick the one that matches expected tab geometry.
    """

    max_gap = expected_tab_height // 2
    min_height = expected_tab_height // 2
    max_height = expected_tab_height + max_gap

    h, w = img.size

    for bottom_edge in edges:
        height = bottom_edge - top_edge

        # Reject if too tall (panel top)
        if height > max_height:
            continue

        # Reject if too short (text baseline)
        if height < min_height:
            continue

        # Optional: fill consistency check
        strip = np.array(img.convert("L"))[top_edge:bottom_edge, int(w*0.4):int(w*0.6)]
        if strip.size == 0:
            continue

        # Check if fill is reasonably uniform
        std = strip.std()
        if std < 25:  # tweakable threshold
            return bottom_edge

    return None

def detect_vertical_edges(img, left, right):
    arr = np.array(img.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))  # vertical gradient
    col_strength = grad.sum(axis=0)

    col_strength = col_strength[left:right]
    xs = np.arange(left, right)

    return xs, col_strength



# ------------------------------------------------------------
# DETECTORS
# ------------------------------------------------------------

def detect_horizontal_edges(img, top, bottom):
    arr = np.array(img.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=1))
    row_strength = grad.sum(axis=1)

    row_strength = row_strength[top:bottom]
    ys = np.arange(top, bottom)

    return ys, row_strength


def plot_profile(ys, strength, save_path):
    plt.figure(figsize=(6, 4))
    plt.plot(ys, strength)
    plt.title("Horizontal Edge Strength")
    plt.xlabel("Y")
    plt.ylabel("Strength")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()

# 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1 1 1 1 1
def detect_yellow_band(img, top, bottom):
    arr = np.array(img.convert("RGB"))
    band = arr[top:bottom]

    # Convert to HSV
    import cv2
    hsv_band = cv2.cvtColor(band, cv2.COLOR_RGB2HSV)

    h = hsv_band[:, :, 0]
    s = hsv_band[:, :, 1]
    v = hsv_band[:, :, 2]

    # Yellow hue range: ~20–40 in OpenCV HSV
    yellow_mask = (h >= 20) & (h <= 40) & (s > 100) & (v > 150)
    yellow_rows = yellow_mask.any(axis=1)

    ys = np.arange(top, bottom)
    yellow_strength = yellow_rows.astype(int)

    return ys, yellow_strength

# def detect_yellow_band(img, top, bottom):
#     arr = np.array(img)
#     band = arr[top:bottom]

#     r = band[:, :, 0]
#     g = band[:, :, 1]
#     b = band[:, :, 2]

#     yellow_mask = (
#         (r > 150) &
#         (g > 150) &
#         (b < 140) &
#         ((r - b) > 50) &
#         ((g - b) > 50)
#     )

#     yellow_rows = yellow_mask.any(axis=1)
#     ys = np.arange(top, bottom)
#     yellow_strength = yellow_rows.astype(int)

#     return ys, yellow_strength

def scan_button_fill_edges(seg: Image):
    arr = np.array(seg.convert("L"), dtype=np.int32)
    h, w = arr.shape

    # Narrow vertical band (center 20%)
    x0 = int(w * 0.4)
    x1 = int(w * 0.6)
    band = arr[:, x0:x1]

    grad = np.abs(np.diff(band, axis=0))
    row_strength = grad.sum(axis=1)

    kernel = np.ones(5) / 5
    smoothed = np.convolve(row_strength, kernel, mode="same")

    # threshold = smoothed.max() * 0.4
    threshold = smoothed.max() * 0.70
    # threshold = np.percentile(smoothed, 90)
    # This keeps only the top 10% strongest edges.
    strong = np.where(smoothed > threshold)[0]

    if len(strong) == 0:
        return None

    top = strong[0]
    bottom = strong[-1]
    return top, bottom

# ------------------------------------------------------------
# MAIN TEST FUNCTION
# ------------------------------------------------------------

def run_vscan(img_path, fname, out_path, vertical_only=False):
    tab_strip = img = Image.open(img_path)
    w, h = tab_strip.size

    if vertical_only:
        # Convert to grayscale array
        arr = np.array(img.convert("L"), dtype=np.int32)

        # Compute vertical gradient (horizontal edges)
        grad = np.abs(np.diff(arr, axis=0))
        row_strength = grad.sum(axis=1)

        # Smooth
        smoothed = np.convolve(row_strength, np.ones(7)/7, mode="same")

        # threshold = smoothed.max() * 0.4
        threshold = smoothed.max() * 0.5
        # threshold = np.percentile(smoothed, 90)
        # This keeps only the top 10% strongest edges.
        strong_edges = np.where(smoothed > threshold)[0]

        draw_detected_edges_overlay(
            img,
            strong_edges=strong_edges,
            accepted_bottom=None,
            top_edge=None,
            save_path=os.path.join(out_path, f"{fname}_vertical_edges.png")
        )

        # Save raw profile plot
        plot_horizontal_profile(
            [(y, s) for y, s in enumerate(smoothed)],
            out_path,
            fname,
            hbreaks=None
        )

        # Also save the cropped region for visual inspection
        img.save(os.path.join(out_path, f"{fname}_vertical_scan_region.png"))

        print("Vertical-only scan complete.")
        return

    # Detect button vertical bounds
    button_bounds = detect_button_bounds_in_strip(tab_strip)
    if button_bounds is None:
        print("No button bounds detected")
        return


    # Re-run the edge detection to get the raw strong edges
    arr = np.array(tab_strip.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)
    smoothed = np.convolve(row_strength, np.ones(7)/7, mode="same")
    # threshold = smoothed.max() * 0.4
    threshold = smoothed.max() * 0.70
    # threshold = np.percentile(smoothed, 90)
    # This keeps only the top 10% strongest edges.
    strong_edges = np.where(smoothed > threshold)[0]

    top_edge = strong_edges[0]
    accepted_bottom = button_bounds.bottom
    
    draw_detected_edges_overlay(
        tab_strip,
        strong_edges,
        accepted_bottom,
        top_edge,
        os.path.join(out_path, f"{fname}_edge_overlay.png")
    )

    # Segment into 4 tabs
    segments, seg_bounds = segment_tab_buttons(
        tab_strip,
        button_bounds,
        tabs=4
    )

    # Yellow detection
    ys, yellow_strength = detect_yellow_band(tab_strip, 0, tab_strip.height)
    yellow_rows = ys[yellow_strength == 1]

    print("ys", ys)
    print("yellow_strength", yellow_strength)

    for i, b in enumerate(seg_bounds):
        count = sum((y >= b.top and y <= b.bottom) for y in yellow_rows)
        print(f"Tab {i}: {count} yellow rows")

    # Draw overlays
    draw_yellow_tab_boxes(
        tab_strip,
        seg_bounds,
        yellow_rows,
        os.path.join(out_path, f"{fname}_yellow_tab_boxes.png")
    )

    draw_yellow_rows_overlay(
        tab_strip,
        ys,
        yellow_strength,
        os.path.join(out_path, f"{fname}_yellow_overlay.png")
    )

    # Which tabs are highlighted?
    highlighted_tabs = [
        i for i, b in enumerate(seg_bounds)
        if any((y >= b.top and y <= b.bottom) for y in yellow_rows)
    ]

    print("Highlighted tab indices:", highlighted_tabs)

    # Save segmented tabs
    # for i, seg in enumerate(segments):
    
    for i, seg in enumerate(segments):
        seg.save(os.path.join(out_path, f"{fname}_tab_button_{i}.png"))
        edges = scan_button_fill_edges(seg)
        if edges:
            top, bottom = edges
            fill_height = bottom - top
            print(f"Tab {i}: fill height = {fill_height}")


    # Horizontal edge tests
    bands = [
        (int(h * 0.12), int(h * 0.20)),
        (int(h * 0.14), int(h * 0.22)),
        (int(h * 0.16), int(h * 0.24)),
    ]

    for i, (top, bottom) in enumerate(bands):
        ys, strength = detect_horizontal_edges(tab_strip, top, bottom)
        plot_profile(ys, strength, os.path.join(out_path, f"profile_band_{i}.png"))

        max_val = strength.max()
        threshold = max_val * 0.4
        strong = ys[strength > threshold]

        print(f"Band {i}: top={top}, bottom={bottom}, strong edges={len(strong)}")
        if len(strong) > 0:
            print(f" → Detected tab strip edges: {strong[0]} → {strong[-1]}")


 
    xs, col_strength = detect_vertical_edges(tab_strip, 0, tab_strip.width)

    threshold = col_strength.max() * 0.5 
    strong_xs = xs[col_strength > threshold]

    # button_bounds = []
    # for i in range(len(strong_xs) - 1):
    #     x0 = strong_xs[i]
    #     x1 = strong_xs[i + 1]
    #     b = Bounds(
    #         left = x0,
    #         top = tab_strip_top,
    #         right = x1,
    #         bottom = tab_strip_bottom
    #     )
    #     button_bounds.append(b)

    draw_vertical_edges_overlay(
        tab_strip,
        xs,
        col_strength,
        threshold_ratio=0.4,
        save_path=os.path.join(out_path, f"{fname}_vertical_edges.png")
    )

# ------------------------------------------------------------
# ENTRY POINT
# ------------------------------------------------------------

if __name__ == "__main__":
    img_path = sys.argv[1]
    fname = sys.argv[2]
    vertical_only = "--vertical_only" in sys.argv
    out_path = os.path.join(HORIZONTAL_TEST_OUTPUT, fname)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    run_vscan(img_path, fname, out_path, vertical_only)
