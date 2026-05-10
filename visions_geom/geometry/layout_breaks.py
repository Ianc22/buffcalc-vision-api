# visions_geom/geometry/layout_breaks.py


import numpy as np
from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.tab_detector import detect_button_bounds_in_strip

def detect_horizontal_breaksNew(scan_results, min_gap=20, ratio=0.60):
    import numpy as np

    ys = np.array([r[0] for r in scan_results])
    strength = np.array([r[1] for r in scan_results])

    # Smooth the strength profile
    kernel = np.ones(7) / 7
    smoothed = np.convolve(strength, kernel, mode="same")

    # Apply your empirically validated threshold
    threshold = smoothed.max() * ratio
    strong_rows = ys[smoothed > threshold]

    if len(strong_rows) < 3:
        return {}

    # Cluster strong rows into structural breaks
    clusters = []
    current = [strong_rows[0]]
    for y in strong_rows[1:]:
        if y - current[-1] <= min_gap:
            current.append(y)
        else:
            clusters.append(current)
            current = [y]
    clusters.append(current)

    breaks = [int(np.median(c)) for c in clusters]

    return {
        "tab_row_bottom": breaks[0] if len(breaks) > 0 else None,
        "panel_top":      breaks[1] if len(breaks) > 1 else None,
        "hero_row_1":     breaks[2] if len(breaks) > 2 else None,
        "panel_bottom":   breaks[-1] if len(breaks) > 3 else None,
    }

def detect_horizontal_breaks(scan_results, min_gap=20, strength_threshold=0.6):
    import numpy as np

    ys = np.array([r[0] for r in scan_results])
    strength = np.array([r[1] for r in scan_results])

    norm = (strength - strength.min()) / (strength.max() - strength.min() + 1e-6)
    strong_rows = ys[norm > strength_threshold]

    if len(strong_rows) < 3:
        return {}

    clusters = []
    current = [strong_rows[0]]
    for y in strong_rows[1:]:
        if y - current[-1] <= min_gap:
            current.append(y)
        else:
            clusters.append(current)
            current = [y]
    clusters.append(current)

    breaks = [int(np.median(c)) for c in clusters]

    return {
        "tab_row_bottom": breaks[0] if len(breaks) > 0 else None,
        "panel_top": breaks[1] if len(breaks) > 1 else None,
        "hero_row_1": breaks[2] if len(breaks) > 2 else None,
        "panel_bottom": breaks[-1] if len(breaks) > 3 else None,
    }

def detect_layout_breaks(scan_results, min_gap=40, strength_threshold=0.6):
    """
    Detects strong vertical edge transitions from scan results.
    Returns a dict of key Y positions: header_bottom, tab_row_y, panel_top_y, panel_bottom_y.
    """
    import numpy as np

    ys = np.array([r[0] for r in scan_results])
    total = np.array([r[4] for r in scan_results])

    # Normalize total strength
    norm = (total - total.min()) / (total.max() - total.min() + 1e-6)

    # Find strong rows
    strong_rows = ys[norm > strength_threshold]

    if len(strong_rows) < 4:
        return {}

    # Cluster by vertical gaps
    clusters = []
    current = [strong_rows[0]]
    for y in strong_rows[1:]:
        if y - current[-1] <= min_gap:
            current.append(y)
        else:
            clusters.append(current)
            current = [y]
    clusters.append(current)

    # Use median of each cluster
    breaks = [int(np.median(c)) for c in clusters]

    return {
        "header_bottom": breaks[0] if len(breaks) > 0 else None,
        "tab_row_y": breaks[1] if len(breaks) > 1 else None,
        "panel_top_y": breaks[2] if len(breaks) > 2 else None,
        "panel_bottom_y": breaks[-1] if len(breaks) > 3 else None,
    }
