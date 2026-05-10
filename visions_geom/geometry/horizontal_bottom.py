# visions_geom/geometry/horizontal_bottom.py


import numpy as np


def detect_bottom_slice_edges(vprofile, panel_top_y, panel_height, threshold_ratio=0.30):
    """
    Scan only the bottom slice of the panel to find strong edges.
    Returns a list of edge positions (relative to full image).
    """
    h = len(vprofile)

    # Define bottom slice (20% of panel height)
    slice_height = int(panel_height * 0.20)
    slice_start = max(panel_top_y + panel_height - slice_height, 0)
    slice_end = panel_top_y + panel_height

    # Extract slice
    slice_profile = vprofile[slice_start:slice_end]

    # Compute threshold
    threshold = slice_profile.max() * threshold_ratio

    # Find strong edges in slice
    edges_in_slice = np.where(slice_profile > threshold)[0]

    # Convert slice-relative indices to full-image indices
    edges_full = [slice_start + e for e in edges_in_slice]

    return edges_full

# ⭐ How to integrate it into your pipeline
# 1. You already have smoothed_profile
# 2. You already have panel_top_y
# 3. You already have panel_height

# edges = detect_bottom_slice_edges(
#     smoothed_profile,
#     panel_top_y,
#     panel_height,
#     threshold_ratio=0.30
# )
# panel_bottom_y = interpret_bottom_edges(edges, padding=12)


def interpret_bottom_edges(edges, padding=12):
    """
    Given a list of edges in the bottom slice (sorted ascending),
    determine panel bottom using your logic:
      - last strong edge = edge1
      - look for second edge below it
      - if found → text block → panel bottom = text_bottom + padding
      - if not → edge1 is panel bottom
    """
    if not edges:
        return None  # No edges found at all

    # Last strong edge in slice
    edge1 = edges[-1]

    # Look for second edge below edge1
    # (edges are sorted ascending, so check if there's another edge after edge1)
    # In practice, edges[-2] is the next one up, so we reverse logic:
    # We want edges BELOW edge1, but since edge1 is last, we check if there's one just above it.
    if len(edges) >= 2:
        # Two edges → text block
        text_top = edges[-2]
        text_bottom = edge1
        return text_bottom + padding

    # Only one edge → panel bottom
    return edge1


