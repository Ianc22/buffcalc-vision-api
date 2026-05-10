# visions_geom/geometry/vertical_edges.py


from typing import Optional

import numpy as np
from PIL import Image, ImageFilter

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.cleanup.comparison_cleanup import CleanStrip, prepare_comparison_panel
from visions_geom.geometry.panel_bounds import PanelBounds, VerticalEdges
from visions_geom.geometry.phases import PhaseSpec

from visions_geom.geometry.pipeline import OrderedThresholdPipeline
from visions_geom.geometry.signal import vertical_signal
from visions_geom.results.geometry import GeometryResult, PhaseResult
# ⭐ detect_vertical_edges_global — solid and consistent
# This function is doing exactly what a global vertical edge detector should:

# grayscale → blur → gradient

# sum along height → 1D column profile

# smooth → threshold → strong edges

# pick leftmost + rightmost

# detect divider near center

# Everything here is clean and deterministic.

# A couple of subtle strengths worth calling out:

# ✔ Gaussian blur before diff
# This reduces noise and prevents false positives from UI texture.

# ✔ Using np.diff along axis=1
# Correct for vertical edges.

# ✔ Summing along height
# Gives a stable, device‑independent signal.

# ✔ Threshold as ratio of max
# Adapts to different brightness levels.

# ✔ Divider detection with ±5% tolerance
# Perfect for comparison screens.

# This function is production‑ready.

def detect_container_top(screenshot: Image.Image, vertical_edges: VerticalEdges) -> PhaseResult:
    W, H = screenshot.size

    region = screenshot.crop((vertical_edges.left, 0, vertical_edges.right, int(H * 0.20)))
    # signal = vertical_signal(region)

    container_top_phase = PhaseSpec(
        name="container_top",
        direction="down",
        mode="first",
        cluster_type="any",
        threshold_ratio=0.8,
        suppress_thin=False,
        min_height=2,
    )

    pipeline = OrderedThresholdPipeline(region, [container_top_phase])
    result = pipeline.run()
    # result = run_ordered_threshold_pipeline(region, [container_top_phase])

    return result.phase_results[0] # container_top

def detect_container_bottom(screenshot: Image.Image):
    # region, offset = crop_panel_bottom_detection_region(content_slice)
    # offset = 0
    # bottom_margin = 0

    region = screenshot
    

    # signal = vertical_signal(region)

    # 2. Define the PhaseSpec
    container_bottom_phase = PhaseSpec(
        name="container_bottom",
        direction="up",
        mode="first",
        threshold_ratio=0.1,
        suppress_thin=False,
        # min_height=1,
    )
    
    # 3. Run the pipeline
    # result = run_ordered_threshold_pipeline(signal, [container_bottom_phase])
    pipeline = OrderedThresholdPipeline(region, [container_bottom_phase])
    result = pipeline.run()
    # data = result.geom.data if result.geom.data and result.geom else None
    data = result.phase_results[0] if result.phase_results else None
    # panel_bottom_bounds: Bounds = data["panel_bottom_bounds"] if data["panel_bottom_bounds"] is not None else None

    # # panel_bottom = offset + panel_bottom_bounds.bottom + bottom_margin
    # panel_bottom = panel_bottom_bounds.bottom

    # return panel_bottom #836

    # panel_bottom = data["panel_bottom"] # 833 -> pixel perfect

    return data

# Mobile (Mailbox)

# container_bottom = 848
# container_bottom_bounds = Bounds(
#   left=0,
#   top=845,
#   right=860,
#   bottom=851
# )


# Tablet - Check

# container_bottom = 1302
# container_bottom_bounds = Bounds(
#   left=0,
#   top=1286,
#   right=1439,
#   bottom=1318
# )












    # bottom edges of bottom row of text: 817 -> threshold_ratio=0.35

    # panel_bottom = 833 - bottom panel_bottom edge -> threshold_ratio=0.1
    # panel_bottom_bounds = (
    #     bottom = 836
    #     left = 0
    #     right = 860
    #     top = 830
    # )



def detect_container_top_v1(screenshot: Image.Image, vertical_edges: VerticalEdges):
    W, H = screenshot.size

    region = screenshot.crop((vertical_edges.left, 0, vertical_edges.right, int(H * 0.20)))
    
    # signal = vertical_signal(region)

    # 2. Define the PhaseSpec
    container_top_phase = PhaseSpec(
        name="container_top",
        direction="down",
        mode="first",
        cluster_type="any",
        threshold_ratio=0.8,
        suppress_thin=False,
        min_height=2,
    )

    # 3. Run the pipeline
    pipeline = OrderedThresholdPipeline(region, [container_top_phase])
    result = pipeline.run()
    # result = run_ordered_threshold_pipeline(signal, [container_top_phase])
    data = result.geom.data if result.geom.data and result.geom else None
    container_top = data["container_top"]

    test = screenshot.crop((vertical_edges.left, container_top, vertical_edges.right, H))
    test.show()

    return container_top

def determine_container_edges(screenshot: Image.Image) -> tuple[PanelBounds, Optional[int]]:
    W, H = screenshot.size # base (mobile) -(1818, 861)

    # 1. Detect left/right edges
    vertical_edges = detect_vertical_edges_global(screenshot)

    # 2. Detect container top (decorative line above panel)
    # container_top_geom = detect_container_top(screenshot, vertical_edges)
    container_top_result = detect_container_top(screenshot, vertical_edges)
    # container_bottom_geom = detect_container_bottom(screenshot)
    container_bottom_result = detect_container_bottom(screenshot)

    # container_top: float = container_top_geom["container_top"]
    container_top: float = container_top_result.value
    # container_bottom_bounds: Bounds = container_bottom_geom["container_bottom_bounds"] # 833 -> pixel perfect
    container_bottom_bounds: Bounds = container_bottom_result.bounds # 833 -> pixel perfect
    
    # 3. Initialize container bounds
    container_bounds = PanelBounds(
        left=vertical_edges.left,
        right=vertical_edges.right,
        top=container_top,
        bottom=container_bottom_bounds.bottom
    )

    # container_slice = container_bounds.crop(screenshot)
    # clean = prepare_comparison_strip(container_slice)
    # return clean, vertical_edges

    return container_bounds, vertical_edges.divider

def determine_container_geometry(screenshot: Image.Image) -> GeometryResult:
    # container_vertical = PhaseSpec(
    #     name="container_vertical",
    #     direction="left",
    #     mode="first_last",
    #     threshold_ratio=0.2,
    #     suppress_thin=False,
    # )

    container_vertical = PhaseSpec(
        name="container_vertical",
        direction="left",
        mode="first_last",
        threshold_ratio=0.15,     # more sensitive
        suppress_thin=False,      # keep 1px edges
        min_height=200,           # ***the magic***
        cluster_type="line",
    )


    container_top = PhaseSpec(
        name="container_top",
        direction="down",
        mode="first",
        threshold_ratio=0.8,
        suppress_thin=False,
        min_height=2,
    )

    container_bottom = PhaseSpec(
        name="container_bottom",
        direction="up",
        mode="first",
        threshold_ratio=0.1,
        suppress_thin=False,
    )

    phases = [
        container_vertical,
        container_top,
        container_bottom,
    ]

    pipeline = OrderedThresholdPipeline(screenshot, phases)
    return pipeline.run()

def extract_panel_bounds(container_geom: GeometryResult) -> PanelBounds:
    vert = container_geom.get_phase("container_vertical")
    top  = container_geom.get_phase("container_top")
    bot  = container_geom.get_phase("container_bottom")

    left  = vert.region_bounds.left
    right = vert.region_bounds.right
    top_y = top.value
    bottom_y = bot.region_bounds.bottom

    return PanelBounds(left=left, right=right, top=top_y, bottom=bottom_y)

def detect_divider_from_phase(pr: PhaseResult, width: int) -> Optional[int]:
    strong = pr.cluster_positions  # or pr.mask.nonzero()[1]
    center = width // 2
    tol = int(width * 0.05)

    candidates = [x for x in strong if center - tol <= x <= center + tol]
    return int(np.median(candidates)) if candidates else None



def determine_panel_edges_v1(screenshot: Image.Image) -> PanelBounds:
    W, H = screenshot.size

    # 1. Detect left/right edges
    vertical_edges = detect_vertical_edges_global(screenshot)

    # 2. Detect container top (decorative line)
    container_top = detect_container_top(screenshot, vertical_edges)

    # 3. Initialize panel bounds
    panel_bounds = PanelBounds(
        left=vertical_edges.left,
        right=vertical_edges.right,
        top=container_top,
        bottom=H  # refined later by geometry
    )

    return panel_bounds


    
def detect_edges_global(screenshot, smooth=9, threshold_ratio=0.35):

    edges = detect_vertical_edges_global(screenshot)
    panel_bounds = PanelBounds(left=edges.left, right=edges.right, top=0, bottom=fh)
    return panel_bounds

def detect_vertical_edges_global(img, smooth=9, threshold_ratio=0.35):
    """
    Detects strong vertical edges across the entire image.
    Returns:
        left   = left boundary of content panel
        right  = right boundary of content panel
        divider = central divider (comparison only)
    """

    # Convert to grayscale
    gray = img.convert("L")

    # Apply slight blur to reduce noise
    gray = gray.filter(ImageFilter.GaussianBlur(1))

    arr = np.array(gray, dtype=np.int32)

    # Compute vertical gradient (difference between adjacent columns)
    # shape: (H, W-1)
    grad = np.abs(np.diff(arr, axis=1))

    # Sum gradient along height → 1D edge strength per column
    col_strength = grad.sum(axis=0)

    # Smooth the signal
    kernel = np.ones(smooth) / smooth
    smoothed = np.convolve(col_strength, kernel, mode="same")

    # Threshold for strong edges
    max_val = smoothed.max()
    threshold = max_val * threshold_ratio

    strong = np.where(smoothed > threshold)[0]

    if len(strong) == 0:
        return VerticalEdges(None, None, None)

    # --- Identify left and right edges ---
    left_edge = strong[0]
    right_edge = strong[-1]

    # --- Identify central divider (comparison only) ---
    divider = None
    width = img.width

    # Look for strong edge near center (±5% tolerance)
    center = width // 2
    tolerance = int(width * 0.05)

    candidates = strong[(strong > center - tolerance) & (strong < center + tolerance)]
    if len(candidates) > 0:
        divider = int(np.median(candidates))

    return VerticalEdges(left=left_edge, right=right_edge, divider=divider)


def suppress_ribbon_and_decorative_line(clusters):
    """
    Remove the ribbon top, decorative line, and ribbon bottom.
    These appear as three consecutive thin clusters before the first wide band.
    """
    cleaned = []
    i = 0

    while i < len(clusters):
        if i + 2 < len(clusters):
            c1, c2, c3 = clusters[i], clusters[i+1], clusters[i+2]

            h1 = c1[-1] - c1[0] + 1
            h2 = c2[-1] - c2[0] + 1
            h3 = c3[-1] - c3[0] + 1

            gap12 = c2[0] - c1[-1]
            gap23 = c3[0] - c2[-1]

            thin = (h1 <= 8 and h2 <= 8 and h3 <= 8)
            close = (0 <= gap12 <= 10 and 0 <= gap23 <= 10)

            if thin and close:
                i += 3
                continue

        cleaned.append(clusters[i])
        i += 1

    return cleaned


# ⭐ scan_vertical_structure — also correct and consistent
# This one is doing:

# horizontal bands (top→bottom)

# vertical gradient inside each band

# splitting into left/center/right thirds

# returning (y, left, center, right, total)

# This is exactly what your layout‑break detector expects.

# A few strengths:

# ✔ Using step=4
# Good balance between resolution and speed.

# ✔ Using col_strength.max() per region
# This is robust to noise and UI variation.

# ✔ Returning tuples
# Matches your horizontal scanners now that you’ve unified them.

# ✔ Includes total_strength
# Useful for debugging and fallback logic.

# This function is also in great shape.

# ⭐ One tiny optional improvement (not required) TODO:
# If you want to make the vertical scanner even more consistent with the horizontal ones, you could add a smoothing pass to col_strength before taking max values. But honestly, your current version is already stable.
def compute_vertical_profile(img, step=4):
    """
    Scans the image top→bottom in horizontal bands.
    For each band, computes vertical edge strength.
    Returns a list of (y, left_strength, center_strength, right_strength, total_strength).
    """
    w, h = img.size
    gray = img.convert("L")
    arr = np.array(gray)

    results = []

    for y in range(0, h - step, step):
        band = arr[y:y+step, :]  # horizontal slice

        grad = np.abs(np.diff(band, axis=1))
        col_strength = grad.sum(axis=0)

        left_strength = col_strength[:w//3].max()
        center_strength = col_strength[w//3:2*w//3].max()
        right_strength = col_strength[2*w//3:].max()
        total_strength = col_strength.sum()

        results.append((y, left_strength, center_strength, right_strength, total_strength))

    profile_1d = np.array([row[4] for row in results], dtype=np.float32)

    return {
        "bands": results,          # list of tuples for debug
        "profile": profile_1d      # 1-D array for geometry
    }



# 🎉 Final verdict TODO:
# These two functions are correct, consistent, and ready for production.
# You don’t need to change anything here.

# If you want, we can now:

# unify horizontal + vertical profile utilities

# add smoothing/denoising helpers

# add peak detection for layout breaks

# add a vertical heatmap overlay

# or build a combined “geometry debug panel” that shows all profiles together

# Just tell me where you want to take it next.

def cluster_edges(edge_positions, max_gap=8):
    """
    Group nearby edges into clusters.
    Returns a list of (cluster_center, cluster_members).
    """
    if not edge_positions:
        return []

    clusters = []
    current = [edge_positions[0]]

    for e in edge_positions[1:]:
        if e - current[-1] <= max_gap:
            current.append(e)
        else:
            clusters.append(current)
            current = [e]

    clusters.append(current)

    # Convert to (center, members)
    return [(int(sum(c)/len(c)), c) for c in clusters]
