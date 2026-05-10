# visions_geom/geometry/tab_strip.py
import os
import numpy as np
from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.tab_detector import detect_button_bounds_in_strip

def detect_tab_strip_and_selected_tab(img, edges, results_dir, fname):
    """
    Detects tab strip bounds, segments tab buttons, and identifies selected tab
    using brightness sampling. Ignores header/content segmentation.
    """

    from visions_geom.classifier.comparison_subtype import boost_yellow_pixels, sample_img_brightness, save_brightness_heatmap, suppress_white_pixels
    from visions_geom.debug.draw.tab_overlay import draw_tab_strip_overlay
    from visions_geom.geometry.horizontal_edges import scan_horizontal_edges_partial
    from visions_geom.geometry.tab_detector import detect_button_bounds_in_strip, segment_tab_buttons

    # from utils import (
    #     scan_horizontal_edges_partial,
    #     detect_tab_strip_bounds,
    #     detect_button_bounds_in_strip,
    #     segment_tab_buttons,
    #     suppress_white_pixels,
    #     boost_yellow_pixels,
    #     sample_img_brightness,
    #     draw_tab_strip_overlay,
    #     save_brightness_heatmap
    # )

    fh = img.height
    tab_width = (edges.right - edges.left) // 4
    scan_left = edges.left + tab_width
    scan_right = edges.right

    # Hardcoded vertical scan window across tab strip
    scan_top = int(fh * 0.18)
    scan_bottom = int(fh * 0.38)

    hscan = scan_horizontal_edges_partial(
        img,
        left=scan_left,
        right=scan_right,
        top=scan_top,
        bottom=scan_bottom,
        results_dir=results_dir,
        fname=fname
    )

    tab_strip_bounds = detect_tab_strip_bounds(
        profile=hscan["profile"],
        left=edges.left,
        right=edges.right,
        top_offset=scan_top,   # absolute Y of the scan window
        ratio=0.70
    )

    if tab_strip_bounds is None:
        return "unknown", 0.0, None, None

    tab_strip = tab_strip_bounds.crop(img)
    tab_strip.save(os.path.join(results_dir, f"{fname}_tab_strip.png"))

    clean_tab_strip = suppress_white_pixels(tab_strip)
    boosted_tab_strip = boost_yellow_pixels(clean_tab_strip)

    button_bounds = detect_button_bounds_in_strip(tab_strip)
    if button_bounds is None:
        return "unknown", 0.0, tab_strip_bounds, None

    segments, seg_bounds = segment_tab_buttons(tab_strip, button_bounds, tabs=4)

    brightness = []
    for i, seg in enumerate(segments):
        clean_seg = suppress_white_pixels(seg)
        boosted_seg = boost_yellow_pixels(clean_seg)
        sample_brightness = sample_img_brightness(boosted_seg)
        brightness.append(sample_brightness)

        seg.save(os.path.join(results_dir, f"{fname}_tab_button_{i}.png"))
        boosted_seg.save(os.path.join(results_dir, f"{fname}_tab_button_boosted_{i}.png"))

    sub = brightness[1:]
    sub_idx = np.argmax(sub) + 1
    selected_idx = sub_idx if brightness[sub_idx] > brightness[0] else 0

    brightness_sorted = sorted(brightness, reverse=True)
    max_b = brightness_sorted[0]
    second_b = brightness_sorted[1]
    confidence = (max_b - second_b) / max_b if max_b > 0 else 0.0

    draw_tab_strip_overlay(
        full_img=img,
        tab_strip_bounds=tab_strip_bounds,
        button_bounds=button_bounds,
        tab_segments_bounds=seg_bounds,
        selected_idx=selected_idx,
        save_path=os.path.join(results_dir, f"{fname}_tab_overlay.png"),
        refined_scan_left=scan_left,
        fallback_used=False
    )

    save_brightness_heatmap(
        brightness,
        os.path.join(results_dir, f"{fname}_brightness_heatmap.png")
    )

    subtype = ["lineup", "details", "stats", "buffs"][selected_idx]
    return subtype, confidence, tab_strip_bounds, seg_bounds

def detect_tab_strip_bounds_fix(tab_strip):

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
    
    # draw_detected_edges_overlay(
    #     tab_strip,
    #     strong_edges,
    #     accepted_bottom,
    #     top_edge,
    #     os.path.join(out_path, f"{fname}_edge_overlay.png")
    # )
    w, h = tab_strip.size
    return Bounds(0, top_edge, w, accepted_bottom)


def detect_tab_strip_bounds(profile, left, right, top_offset, ratio=0.70, min_gap=8):
    """
    Detects the tab strip top/bottom using strong horizontal edges.
    Supports both:
        - [(y, strength), ...]   (old format)
        - [strength, strength, ...] (new 1D format)

    Returns absolute Bounds(left, abs_top, right, abs_bottom).
    """

    if profile is None or len(profile) == 0:
        return None

    first = profile[0]

    # --- Handle both formats ---
    if isinstance(first, (tuple, list)) and len(first) == 2:
        ys = np.array([p[0] for p in profile], dtype=float)
        vals = np.array([p[1] for p in profile], dtype=float)
    else:
        ys = np.arange(len(profile), dtype=float)
        vals = np.array(profile, dtype=float)

    # --- Smooth ---
    kernel = np.ones(7) / 7
    smoothed = np.convolve(vals, kernel, mode="same")

    # --- Threshold ---
    threshold = smoothed.max() * ratio
    strong = ys[smoothed > threshold]

    if len(strong) < 1:
        return None

    # --- Cluster strong rows ---
    clusters = []
    current = [strong[0]]

    for y in strong[1:]:
        if y - current[-1] <= min_gap:
            current.append(y)
        else:
            clusters.append(current)
            current = [y]

    clusters.append(current)

    edges = [int(np.median(c)) for c in clusters]

    # --- Top edge ---
    local_top = edges[0]

    # --- Bottom edge ---
    if len(edges) > 1:
        local_bottom = edges[1]
    else:
        local_bottom = local_top + 80  # fallback height

    # --- Convert to absolute ---
    abs_top = top_offset + local_top
    abs_bottom = top_offset + local_bottom

    return Bounds(left, abs_top, right, abs_bottom)


def detect_tab_strip_boundsOld(profile, left, right):
    """
    Detects the top and bottom of the tab strip by finding
    the strongest pair of horizontal edges that enclose a dark band.
    Expects profile = [(y, strength), ...]
    """

    if not profile:
        return None

    ys = np.array([p[0] for p in profile])
    vals = np.array([p[1] for p in profile])

    threshold = vals.max() * 0.35
    strong = ys[vals > threshold]

    if len(strong) < 2:
        return None

    # --- Group strong indices into clusters ---
    clusters = []
    current = [strong[0]]

    for idx in strong[1:]:
        if idx - current[-1] < 8:
            current.append(idx)
        else:
            clusters.append(current)
            current = [idx]

    clusters.append(current)

    # Each cluster ≈ one horizontal edge
    edges = [int(np.mean(c)) for c in clusters]

    # --- Find pair of edges enclosing darkest band ---
    best_pair = None
    best_darkness = None

    for i in range(len(edges) - 1):
        top = edges[i]
        bottom = edges[i + 1]

        # Extract values between top and bottom
        mask = (ys >= top) & (ys <= bottom)
        band_vals = vals[mask]

        if len(band_vals) == 0:
            continue

        band_darkness = band_vals.mean()

        if best_pair is None or band_darkness < best_darkness:
            best_darkness = band_darkness
            best_pair = (top, bottom)

    if best_pair is None:
        return None

    top, bottom = best_pair
    return Bounds(left, top, right, bottom)
