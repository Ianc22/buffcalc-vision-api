# visions_geom/geometry/tab_detector.py

from PIL import Image
import numpy as np
from PIL import ImageFilter

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.panel_bounds import ComparisonRegions, PanelBounds, TabStripGeometry
from visions_geom.geometry.pipeline import OrderedThresholdPipeline



def select_valid_bottom_edge(strong_edges, top_edge, img, expected_tab_height=40):
    """
    Given a list of strong horizontal edges (sorted ascending by y),
    pick the correct bottom edge for the tab row.
    """

    # Geometry constraints
    min_height = expected_tab_height // 2
    max_height = expected_tab_height + (expected_tab_height // 2)

    arr = np.array(img.convert("L"))
    h, w = arr.shape

    # We will scan a vertical strip in the center
    x0 = int(w * 0.4)
    x1 = int(w * 0.6)

    for bottom_edge in strong_edges:
        height = bottom_edge - top_edge

        # Reject too tall (panel top)
        if height > max_height:
            continue

        # Reject too short (text baseline)
        if height < min_height:
            continue

        # Fill consistency check
        strip = arr[top_edge:bottom_edge, x0:x1]
        if strip.size == 0:
            continue

        # Tab fill is fairly uniform
        if strip.std() < 25:   # tweakable
            return bottom_edge

    return None


# visions_geom/geometry/tab_detector.py

from typing import List, Optional, Tuple

import numpy as np
from visions_geom.geometry.signal import vertical_signal

from visions_geom.geometry.phases import PhaseSpec


def detect_button_bounds_in_strip(tab_row_img: Image.Image) -> Optional[Bounds]:
    """
    Detects the top and bottom Y-coordinates of the tab buttons
    inside the tab row using the geometry engine.
    """
    try:
        # signal = vertical_signal(tab_row_img)

        phases = [
            PhaseSpec("button_top", threshold_ratio=0.35, min_width=2, min_strength=0.20, mode="first"),
            PhaseSpec("button_bottom", threshold_ratio=0.25, min_width=2, min_strength=0.20, mode="last"),
        ]

        # geom_result = run_ordered_threshold_pipeline(signal, phases)
        pipeline = OrderedThresholdPipeline(tab_row_img, phases)
        geom_result = pipeline.run()
        geom = geom_result.geom

        top = geom.get("button_top")
        bottom = geom.get("button_bottom")

        if top is None or bottom is None:
            return None

        return Bounds(
            left=int(0),
            top=int(top),
            right=int(tab_row_img.width),
            bottom=int(bottom)
        )

    except Exception as e:
        print("detect_button_bounds_in_strip ERROR:", e)
        return None


def detect_button_bounds_in_strip_v2(tab_strip) -> Bounds | None:
    """
    Detects the top and bottom of the tab buttons inside an already
    cropped tab strip. Returns Bounds (local coords) or None.
    """
    arr = np.array(tab_strip.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)

    kernel = np.ones(7) / 7
    smoothed = np.convolve(row_strength, kernel, mode="same")

    threshold = smoothed.max() * 0.7  # tweakable
    strong = np.where(smoothed > threshold)[0]

    if len(strong) == 0:
        return None

    top = strong[0]
    bottom = strong[-1]

    return Bounds(
        left=0,
        top=top,
        right=tab_strip.width,
        bottom=bottom
    )

def detect_button_bounds_in_strip_v1(tab_strip) -> Bounds | None:
    """
    Detects the top and bottom of the tab buttons inside an already
    cropped tab strip. Returns Bounds (local coords) or None.
    """
    arr = np.array(tab_strip.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)

    kernel = np.ones(7) / 7
    smoothed = np.convolve(row_strength, kernel, mode="same")

    threshold = smoothed.max() * 0.4
    strong = np.where(smoothed > threshold)[0]

    if len(strong) == 0:
        return None

    top = strong[0]

    # Try to validate bottom edge
    bottom = select_valid_bottom_edge(
        strong[1:],     # all edges below top
        top,
        tab_strip,
        expected_tab_height=80
    )

    # Fallback: use last strong edge if validation fails
    if bottom is None:
        bottom = strong[-1]

    return Bounds(
        left=0,
        top=top,
        right=tab_strip.width,
        bottom=bottom
    )


def segment_tab_buttons(tab_strip, button_bounds: Bounds, tabs=4, pad_ratio=0.10):
    if button_bounds is None:
        raise ValueError("segment_tab_buttons: button_bounds is None")

    w = tab_strip.width
    h = tab_strip.height

    tab_width = w // tabs
    inner_width = int(tab_width * (1 - 2 * pad_ratio))
    offset = int(tab_width * pad_ratio)

    segments = []
    bounds = []

    # local vertical bounds (tab_strip is already cropped)
    local_top = 0
    local_bottom = h

    for i in range(tabs):
        x0 = i * tab_width + offset
        x1 = x0 + inner_width

        b = Bounds(
            left=x0,
            top=local_top,
            right=x1,
            bottom=local_bottom
        )

        bounds.append(b)
        segments.append(b.crop(tab_strip))

    return segments, bounds


def detect_tab_row(img, panel):
    """
    Detects the presence of a tab row (e.g., 'Overview | Details | Stats')
    used in battle_records screens.

    Returns True if a tab row is detected, else False.
    """

    # Extract a horizontal band near the top of the content panel
    x0, y0, x1, y1 = panel
    band_height = int((y1 - y0) * 0.08)  # top ~8% of panel
    band = img.crop((x0, y0, x1, y0 + band_height))

    # Convert to grayscale for edge detection
    gray = band.convert("L")

    # Apply a simple edge filter
    edges = gray.filter(ImageFilter.FIND_EDGES)
    arr = np.array(edges)

    # Compute horizontal edge density
    row_strength = arr.mean(axis=1)
    avg_strength = row_strength.mean()

    # Heuristic: tab row produces a strong horizontal band
    if avg_strength > 40:  # tuned threshold; adjust if needed
        return True

    return False


def extract_tab_strips(img, panel_bounds, tabs=4):
    """
    Given the full screenshot and panel bounds, extract:
    - the full tab strip (just above the panel)
    - a stable sampling band near the bottom of the strip
    - per-tab cropped segments for brightness analysis
    """

    x0, y0, x1, y1 = panel_bounds.as_tuple()

    # --- 1. Tab strip region ---
    tab_height = int((y1 - y0) * 0.12)
    tab_strip_bounds = (x0, y0 - tab_height, x1, y0)
    full_strip = img.crop(tab_strip_bounds)

    w = full_strip.width
    h = full_strip.height
    tab_width = w // tabs

    # --- 2. Sampling band (bottom 15%) ---
    band_bottom = h
    band_top = band_bottom - int(h * 0.15)
    sampling_band_bounds = (x0, band_top, x1, band_bottom)
    sampling_band = full_strip.crop((0, band_top, w, band_bottom))

    # --- 3. Per-tab segments ---
    tab_segments = []
    tab_segments_bounds = []

    pad_ratio = 0.10
    inner_width = int(tab_width * (1 - 2 * pad_ratio))
    offset = int(tab_width * pad_ratio)

    for i in range(tabs):
        sx = i * tab_width + offset
        ex = sx + inner_width

        seg = full_strip.crop((sx, band_top, ex, band_bottom))
        tab_segments.append(seg)

        # Convert to global coordinates for overlays
        tab_segments_bounds.append((x0 + sx, band_top, x0 + ex, band_bottom))

    return TabStripGeometry(
        tab_strip_bounds=tab_strip_bounds,
        sampling_band_bounds=sampling_band_bounds,
        tab_segments_bounds=tab_segments_bounds,
        full_strip=full_strip,
        sampling_band=sampling_band,
        tab_segments=tab_segments
    )

# tab_height      ≈ 0.08 * panel_height
# header_height   ≈ 0.12 * panel_height
# header_offset   ≈ 0.02 * panel_height   (gap between header and tab strip)


def get_scaling_factor(content_width, baseline=1218):
    """
    Returns a scaling multiplier based on content width.
    If content_width == baseline → returns 1.0
    If content_width > baseline → returns >1.0
    """
    # return (content_width / baseline) # * 0.7
    return max(1.0, content_width / baseline)

def extract_comparison_regions(img, left: int, right: int):
    """
    Extracts header, tab strip, and panel regions from a comparison screenshot.
    Scales vertical proportions based on content width.
    """

    w, h = img.size
    content_width = right - left
    scale = get_scaling_factor(content_width)
    print(f"Detected content width: {content_width} → scale: {scale:.2f}")

    # Tuned proportions (scaled)
    header_height = int(h * 0.16 * scale)
    tab_height = int(h * 0.08 * scale)

    # Anchors (scaled)
    header_top = int(h * 0.12 * scale)
    header_bottom = header_top + header_height

    tab_gap = int(10 * scale)
    tab_strip_top = header_bottom - tab_gap
    tab_strip_bottom = tab_strip_top + tab_height

    panel_gap = int(10 * scale)
    panel_top = tab_strip_bottom - panel_gap
    panel_bottom = h - int(h * 0.04 * scale)

    # Crops
    header_bounds = (left, header_top, right, header_bottom)
    tab_strip_bounds = (left, tab_strip_top, right, tab_strip_bottom)
    panel_bounds = (left, panel_top, right, panel_bottom)

    header = img.crop(header_bounds)
    tab_strip = img.crop(tab_strip_bounds)
    panel = img.crop(panel_bounds)

    return ComparisonRegions(
        header_bounds=header_bounds,
        tab_strip_bounds=tab_strip_bounds,
        panel_bounds=panel_bounds,
        header=header,
        tab_strip=tab_strip,
        panel=panel
    )

def extract_comparison_regionsTest(img, panel_bounds: PanelBounds):
    """
    Extracts the three structural regions of a comparison screen:
    - header (above tab strip)
    - tab strip (just above panel)
    - panel (already known)
    """

    x0, y0, x1, y1 = panel_bounds.as_tuple()
    # panel_height = y1 - y0
    w, h = img.size

    # --- Tab strip (closer to panel) ---
    tab_height = int(h * 0.08)
    tab_strip_top = h - tab_height
    tab_strip_bounds = (x0, tab_strip_top, x1, y0)
    tab_strip = img.crop(tab_strip_bounds)

    # --- Header (shifted down, not touching top of screen) ---
    header_height = int(h * 0.12)
    header_gap = int(h * 0.02)  # small gap between header and tabs

    header_bottom = tab_strip_top - header_gap
    header_top = header_bottom - header_height

    header_bounds = (x0, header_top, x1, header_bottom)
    header = img.crop(header_bounds)

    # --- Panel ---
    panel = img.crop((x0, y0, x1, y1))

    return ComparisonRegions(
        header_bounds=header_bounds,
        tab_strip_bounds=tab_strip_bounds,
        panel_bounds=(x0, y0, x1, y1),
        header=header,
        tab_strip=tab_strip,
        panel=panel
    )
