# visions_geom/classifier/comparison_subtype.py

import os
from PIL import Image
import numpy as np


from visions_geom.classifier.comparison_subtype_utils import boost_yellow_pixels, sample_img_brightness, suppress_white_pixels
from visions_geom.debug.draw.edge_profile import draw_horizontal_edge_profile
# from visions_geom.debug.draw.full_overlay import draw_full_comparison_overlay
from visions_geom.debug.draw.horizontal_overlay import plot_horizontal_profile
# from visions_geom.debug.draw.tab_overlay import draw_tab_brightness_overlay, draw_tab_strip_overlay
from visions_geom.debug.report.html_report import write_debug_report
from visions_geom.geometry.bounds import Bounds
# from visions_geom.geometry.legacy.panel_and_tabs import detect_geometry_raw, extract_regions
from visions_geom.geometry.panel_and_tabs import detect_geometry_raw, extract_regions
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.horizontal_edges import scan_horizontal_edges_full
from visions_geom.geometry.tab_detector import (
    detect_button_bounds_in_strip,
    segment_tab_buttons,
)
from visions_geom.geometry.tab_strip import detect_tab_strip_bounds

# 🎉 Everything else in your function is correct
# Let me highlight the key wins:

# ✔ Refined scan is active
# You’re no longer overwriting it — perfect.

# ✔ Fallback only triggers when both scans fail
# Exactly what you want.

# ✔ White suppression is applied before brightness sampling
# This is the magic that makes yellow pop.

# ✔ Cleaned segments are saved
# Great for debugging.

# ✔ Overlay receives refined scan + fallback flags
# Your visuals will now tell the whole story.

# ✔ Tab selection logic is airtight
# Tabs 1–3 first, LINEUP only if needed.

# ✔ Confidence metric is stable
# Now that brightness is clean, this will be rock‑solid.


def classify_comparison_subtype(
        content_slice,
        phases,
        results_dir,
        fname
    ):
    """
    Classify which comparison tab is active (lineup/details/stats/buffs)
    using the NEW geometry engine (PhaseSpec + GeometryResult).
    """

    # ------------------------------------------------------------
    # STEP 1 — GEOMETRY DETECTION
    # ------------------------------------------------------------
    geom_result = detect_geometry_raw(content_slice, phases)

    if geom_result is None:
        return "unknown", 0.0, []

    geom = geom_result.geom.to_dict()
    geom_conf = geom_result.confidence

    if geom["panel_top"] is None or geom["panel_bottom"] is None:
        return "unknown", 0.0, []

    # ------------------------------------------------------------
    # STEP 2 — EXTRACT REGIONS
    # ------------------------------------------------------------
    regions = extract_regions(content_slice, geom)

    panel_img = regions["panel"]
    tab_row_img = regions["tab_row"]
    content_img = regions["content"]

    # Debug saves
    panel_img.save(os.path.join(results_dir, f"{fname}_panel_img.png"))
    tab_row_img.save(os.path.join(results_dir, f"{fname}_tab_row.png"))
    content_img.save(os.path.join(results_dir, f"{fname}_content_region.png"))

    # ------------------------------------------------------------
    # STEP 3 — SEGMENT TAB BUTTONS
    # ------------------------------------------------------------
    button_bounds = detect_button_bounds_in_strip(tab_row_img)
    if button_bounds is None:
        return "unknown", 0.0, []

    segments, seg_bounds = segment_tab_buttons(
        tab_row_img,
        button_bounds,
        tabs=4
    )

    # ------------------------------------------------------------
    # STEP 4 — BRIGHTNESS SAMPLING
    # ------------------------------------------------------------
    brightness = []
    for i, seg in enumerate(segments):
        clean_seg = suppress_white_pixels(seg)
        boosted_seg = boost_yellow_pixels(clean_seg)
        sample_b = sample_img_brightness(boosted_seg)
        brightness.append(sample_b)

        # Debug saves
        seg.save(os.path.join(results_dir, f"{fname}_tab_button_{i}.png"))
        clean_seg.save(os.path.join(results_dir, f"{fname}_tab_button_clean_{i}.png"))
        boosted_seg.save(os.path.join(results_dir, f"{fname}_tab_button_boosted_{i}.png"))

    # ------------------------------------------------------------
    # STEP 5 — SUBTYPE DECISION
    # ------------------------------------------------------------
    # Tabs: 0=LINEUP, 1=DETAILS, 2=STATS, 3=BUFFS
    sub = brightness[1:]
    sub_idx = int(np.argmax(sub)) + 1

    if brightness[sub_idx] > brightness[0]:
        selected_idx = sub_idx
    else:
        selected_idx = 0

    subtype = ["lineup", "details", "stats", "buffs"][selected_idx]

    # ------------------------------------------------------------
    # STEP 6 — CONFIDENCE (MERGED WITH GEOMETRY CONFIDENCE)
    # ------------------------------------------------------------
    sorted_b = sorted(brightness, reverse=True)
    max_b = sorted_b[0]
    second_b = sorted_b[1]
    subtype_conf = (max_b - second_b) / max_b if max_b > 0 else 0.0

    final_conf = min(subtype_conf, geom_conf)

    return subtype, final_conf, brightness


def classify_comparison_subtype_v2(
        content_slice,
        thresholds,
        results_dir,
        fname):
    """
    Classify which comparison tab is active (lineup/details/stats/buffs)
    using the new geometry engine.
    """
    panel_top, tab, bottom = thresholds
    # ------------------------------------------------------------
    # STEP 1 — GEOMETRY DETECTION ON CONTENT SLICE
    # ------------------------------------------------------------
    geom, confidence = detect_geometry_raw(
        content_slice,
        top_thr=panel_top,
        tab_thr=tab,
        bottom_thr=bottom,
        out_path=results_dir,
        fname=fname
    )

    if geom["panel_top"] is None or geom["panel_bottom"] is None:
        return "unknown", 0.0, []

    # ------------------------------------------------------------
    # STEP 2 — EXTRACT REGIONS
    # ------------------------------------------------------------
    regions = extract_regions(content_slice, geom)

    panel_img = regions["panel"]
    tab_row_img = regions["tab_row"]
    content_img = regions["content"]

    panel_img.save(os.path.join(results_dir, f"{fname}_panel_img.png"))
    tab_row_img.save(os.path.join(results_dir, f"{fname}_tab_row.png"))
    content_img.save(os.path.join(results_dir, f"{fname}_content_region.png"))

    # ------------------------------------------------------------
    # STEP 3 — SEGMENT TAB BUTTONS
    # ------------------------------------------------------------
    button_bounds = detect_button_bounds_in_strip(tab_row_img)
    if button_bounds is None:
        return "unknown", 0.0, []

    segments, seg_bounds = segment_tab_buttons(
        tab_row_img,
        button_bounds,
        tabs=4
    )

    # ------------------------------------------------------------
    # STEP 4 — BRIGHTNESS SAMPLING
    # ------------------------------------------------------------
    brightness = []
    for i, seg in enumerate(segments):
        clean_seg = suppress_white_pixels(seg)
        boosted_seg = boost_yellow_pixels(clean_seg)
        sample_b = sample_img_brightness(boosted_seg)
        brightness.append(sample_b)

        seg.save(os.path.join(results_dir, f"{fname}_tab_button_{i}.png"))
        clean_seg.save(os.path.join(results_dir, f"{fname}_tab_button_clean_{i}.png"))
        boosted_seg.save(os.path.join(results_dir, f"{fname}_tab_button_boosted_{i}.png"))

    # ------------------------------------------------------------
    # STEP 5 — SUBTYPE DECISION
    # ------------------------------------------------------------
    # Tabs: 0=LINEUP, 1=DETAILS, 2=STATS, 3=BUFFS
    sub = brightness[1:]
    sub_idx = np.argmax(sub) + 1

    if brightness[sub_idx] > brightness[0]:
        selected_idx = sub_idx
    else:
        selected_idx = 0

    subtype = ["lineup", "details", "stats", "buffs"][selected_idx]

    # ------------------------------------------------------------
    # STEP 6 — CONFIDENCE
    # ------------------------------------------------------------
    sorted_b = sorted(brightness, reverse=True)
    max_b = sorted_b[0]
    second_b = sorted_b[1]
    confidence = (max_b - second_b) / max_b if max_b > 0 else 0.0

    return subtype, confidence, brightness

def detect_comparison_subtype_v1(img, panel_bounds, edges, results_dir, fname):
    """
    Uses geometry to find the tab strip and tab buttons, then
    samples brightness to determine which tab is active.
    """

    # 1. Full horizontal scan between left/right edges
    hscan = scan_horizontal_edges_full(img, edges.left, edges.right)

    # Save full-width horizontal profile
    plot_horizontal_profile(
        hscan["bands"],
        os.path.join(results_dir, f"{fname}_edge_profile.png")
    )

    # 1. Full-width detection
    tab_strip_bounds = detect_tab_strip_bounds(
        profile=hscan["profile"],
        left=edges.left,
        right=edges.right,
        top_offset=0,   # full image scan starts at y=0
        ratio=0.70
    )

    fallback_used = False

    # 1b. Refined scan: ignore LINEUP region to avoid background bleed
    tab_width = (edges.right - edges.left) // 4
    scan_left = edges.left + tab_width
    scan_right = edges.right

    refined_hscan = scan_horizontal_edges_full(img, scan_left, scan_right)
    # Save refined horizontal profile
    plot_horizontal_profile(
        refined_hscan["bands"],
        os.path.join(results_dir, f"{fname}_edge_profile_refined.png")
    )

    refined_bounds = detect_tab_strip_bounds(
        profile=refined_hscan["profile"],
        left=edges.left,
        right=edges.right,
        top_offset=0,   # full-height scan
        ratio=0.70
    )

    # If refined detection succeeds, override the full-width result
    if refined_bounds is not None:
        tab_strip_bounds = Bounds(
            left=edges.left,
            top=refined_bounds.top,
            right=edges.right,
            bottom=refined_bounds.bottom
        )
        fallback_used = False

    # If both full-width and refined failed → fallback
    if tab_strip_bounds is None:
        fallback_height = int(panel_bounds.height() * 0.12)
        tab_strip_bounds = Bounds(
            left=edges.left,
            top=panel_bounds.top - fallback_height,
            right=edges.right,
            bottom=panel_bounds.top
        )
        fallback_used = True

    # 3. Crop tab strip
    tab_strip = tab_strip_bounds.crop(img)
    tab_strip.save(os.path.join(results_dir, f"{fname}_tab_strip.png"))
    # Cleaned tab strip (white suppression applied to whole strip)
    clean_tab_strip = suppress_white_pixels(tab_strip)
    clean_tab_strip.save(os.path.join(results_dir, f"{fname}_tab_strip_clean.png"))

    boosted_tab_strip = boost_yellow_pixels(clean_tab_strip)
    boosted_tab_strip.save(os.path.join(results_dir, f"{fname}_tab_strip_boosted.png"))

    # 4. Detect button top/bottom inside strip
    button_bounds = detect_button_bounds_in_strip(tab_strip)
    if button_bounds is None:
        return "unknown", 0.0

    # 5. Segment buttons
    segments, seg_bounds = segment_tab_buttons(
        tab_strip,
        button_bounds,
        tabs=4
    )

    # 6. Brightness sampling
    brightness = []
    for i, seg in enumerate(segments):
        clean_seg = suppress_white_pixels(seg)
        boosted_seg = boost_yellow_pixels(clean_seg)
        sample_brightness = sample_img_brightness(boosted_seg)

        brightness.append(sample_brightness)
        
        seg.save(os.path.join(results_dir, f"{fname}_tab_button_{i}.png"))
        clean_seg.save(os.path.join(results_dir, f"{fname}_tab_button_clean_{i}.png"))
        boosted_seg.save(os.path.join(results_dir, f"{fname}_tab_button_boosted_{i}.png"))

    # Look only at tabs 1–3 (DETAILS, STATS, BUFFS)
    sub = brightness[1:]
    sub_idx = np.argmax(sub) + 1

    # If any of tabs 1–3 is brighter than LINEUP → use it
    if brightness[sub_idx] > brightness[0]:
        selected_idx = sub_idx
    else:
        selected_idx = 0

    brightness_sorted = sorted(brightness, reverse=True)
    max_b = brightness_sorted[0]
    second_b = brightness_sorted[1]

    confidence = (max_b - second_b) / max_b if max_b > 0 else 0.0

    suffix = "_fallback" if fallback_used else ""
    # 7. Draw overlays
    draw_tab_strip_overlay(
        full_img=img,
        tab_strip_bounds=tab_strip_bounds,
        button_bounds=button_bounds,
        tab_segments_bounds=seg_bounds,
        selected_idx=selected_idx,
        save_path=os.path.join(results_dir, f"{fname}_tab_overlay{suffix}.png"),
        refined_scan_left=scan_left,      # NEW
        fallback_used=fallback_used       # NEW
    )

    header_height = int(panel_bounds.height() * 0.12)
    header_bounds = Bounds(
        left=panel_bounds.left,
        top=tab_strip_bounds.top - header_height,
        right=panel_bounds.right,
        bottom=tab_strip_bounds.top
    )

    draw_full_comparison_overlay(
        img,
        header_bounds=header_bounds,
        tab_strip_bounds=tab_strip_bounds,
        panel_bounds=panel_bounds,
        button_bounds=button_bounds,
        tab_segments_bounds=seg_bounds,
        selected_idx=selected_idx,
        save_path=os.path.join(results_dir, f"{fname}_full_overlay.png")
    )

    draw_tab_brightness_overlay(
        full_img=img,
        tab_strip_bounds=tab_strip_bounds,
        seg_bounds=seg_bounds,
        brightness=brightness,
        selected_idx=selected_idx,
        save_path=os.path.join(results_dir, f"{fname}_tab_brightness_heatmap.png")
    )

    save_brightness_heatmap(
        brightness,
        os.path.join(results_dir, f"{fname}_brightness_heatmap.png")
    )


    subtype = ["lineup", "details", "stats", "buffs"][selected_idx]

    overlay_name = f"{fname}_tab_overlay{suffix}.png"
    # 7. Create HTML report
    report_images = {
        "Original": f"{fname}.png",
        "Edge Profile": f"{fname}_edge_profile.png",
        "Tab Strip": f"{fname}_tab_strip.png",
        "Tab Overlay": overlay_name,
        "Full Overlay": f"{fname}_full_overlay.png",
    }

    write_debug_report(
        save_path=os.path.join(results_dir, f"{fname}_report.html"),
        fname=fname,
        subtype=subtype,
        confidence=confidence,
        fallback_used=fallback_used,
        images=report_images,
        brightness=brightness
    )


    return subtype, confidence, brightness


# def detect_comparison_subtypeOld(img, panel_bounds: PanelBounds, results_dir, fname):
#     """
#     Determines which comparison tab is active by sampling a stable,
#     opaque band near the bottom of each tab button.
#     """
#     img.save(os.path.join(results_dir, f"{fname}_subtype_img.png"))
#     # regions = extract_comparison_regions(img, panel_bounds)
#     edges = detect_vertical_edges_global(img)
#     regions = extract_comparison_regions(img, edges.left, edges.right)

#     regions.header.save(os.path.join(results_dir, f"{fname}_header.png"))
#     regions.tab_strip.save(os.path.join(results_dir, f"{fname}_tabstrip.png"))
#     regions.panel.save(os.path.join(results_dir, f"{fname}_panel.png"))

#     geom = extract_tab_strips(regions.tab_strip, panel_bounds)

#     brightness = []
#     # brightness = [sample_img_brightness(seg) for seg in geom.tab_segments]
#     for i, seg in enumerate(geom.tab_segments):
#         sample_brightness = sample_img_brightness(seg)
#         seg.save(os.path.join(results_dir, f"{fname}_tab_segment_{i}.png"))
#         brightness.append(sample_brightness)

#     idx = int(np.argmax(brightness))
#     return ["lineup", "details", "stats", "buffs"][idx]




# def detect_comparison_subtype(img, panel: PanelBounds, results_dir, fname):
#     """
#     Determines which comparison tab is active by sampling a stable,
#     opaque band near the *bottom* of each tab button (cleanest region).
#     Saves debug crops into results_dir for visual inspection.
#     """

#     # --- Panel geometry ---
#     x0, y0, x1, y1 = panel.as_tuple()

#     save_panel_overlay(img, panel, results_dir, fname)

#     # --- Extract full tab strip (just above the panel) ---
#     # Tab strip bounds 
#     tab_height = int((y1 - y0) * 0.12)
#     tab_strip_bounds = (x0, y0 - tab_height, x1, y0)
#     full_strip = img.crop(tab_strip_bounds)
#     # Save full strip
#     full_strip.save(os.path.join(results_dir, f"{fname}_tabstrip.png"))

#     w = full_strip.width
#     h = full_strip.height
#     tab_width = w // 4

#     # --- Bottom-anchored sampling band ---
#     # Bottom 10% → bottom 30% of the tab strip
#     band_bottom = h # - int(h * 0.10)
#     band_top = band_bottom - int(h * 0.15)
#     sampling_band = (x0, band_top, x1, band_bottom)

#     # Tab segments 
#     tab_width = (x1 - x0) // 4
#     # --- Exclude ribbons/padding ---
#     pad_ratio = 0.10
#     inner_width = int(tab_width * (1 - 2 * pad_ratio))
#     offset = int(tab_width * pad_ratio)

#     brightness = []
#     tab_segments = []

#     # --- Per-tab sampling ---
#     for i in range(4):
#         x_start = i * tab_width + offset
#         x_end = x_start + inner_width

#         seg = full_strip.crop((x_start, band_top, x_end, band_bottom))

#         # Save segment crop
#         seg.save(os.path.join(results_dir, f"{fname}_tab_segment_{i}.png"))

#         arr = np.array(seg.convert("L"))
#         brightness.append(arr.mean())

#         sx = x0 + i * tab_width + offset
#         ex = sx + inner_width
#         tab_segments.append((sx, band_top, ex, band_bottom))

#     # Draw overlay
#     draw_geometry_overlay(img, panel, tab_strip_bounds, tab_segments, sampling_band, results_dir, fname)

#     # --- Determine selected tab ---
#     idx = int(np.argmax(brightness))
#     sorted_vals = sorted(brightness, reverse=True)
#     confidence = sorted_vals[0] - sorted_vals[1]

#     print("Tab brightness:", brightness)
#     print(f"Selected tab: {['lineup','details','stats','buffs'][idx]}  confidence={confidence:.2f}")

#     return ["lineup", "details", "stats", "buffs"][idx]
