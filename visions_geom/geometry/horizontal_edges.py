# visions_geom/geometry/horizontal_edges.py

import os
import numpy as np
from visions_geom.geometry.bounds import Bounds


# ------------------------------------------------------------
# HORIZONTAL EDGE SCANS (Unified Format)
# ------------------------------------------------------------

def compute_horizontal_profile(img, step=4):
    """
    Scans the image left→right in vertical bands.
    Returns:
      - bands: list of (x, strength)
      - profile: 1-D array of strengths
    """
    w, h = img.size
    gray = img.convert("L")
    arr = np.array(gray)

    bands = []

    for x in range(0, w - step, step):
        band = arr[:, x:x+step]  # vertical slice

        grad = np.abs(np.diff(band, axis=0))
        row_strength = grad.sum(axis=1)

        total_strength = row_strength.sum()
        bands.append((x, total_strength))

    profile = np.array([row[1] for row in bands], dtype=np.float32)

    return {
        "bands": bands,
        "profile": profile
    }


def scan_horizontal_edges_in_panel(panel_img, step=10):
    """
    Legacy-style scan: top→bottom inside a panel.
    Modernized to return unified structure.
    """
    arr = np.array(panel_img.convert("L"))
    h = panel_img.height

    bands = []

    for y in range(0, h - step, step):
        band = arr[y:y+step, :]
        grad = np.abs(np.diff(band, axis=0))
        strength = grad.sum()
        bands.append((y, strength))

    profile = np.array([row[1] for row in bands], dtype=np.float32)

    return {
        "bands": bands,
        "profile": profile
    }


def scan_horizontal_edges_full(img, left: int, right: int):
    """
    Scans a vertical slice between left/right edges and returns
    a unified horizontal profile.
    """
    slice_x = (left + right) // 2
    col = img.crop((slice_x, 0, slice_x + 1, img.height))

    arr = np.array(col.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0)).flatten()

    # Smooth
    kernel = np.ones(15) / 15
    smoothed = np.convolve(grad, kernel, mode="same")

    bands = [(y, smoothed[y]) for y in range(len(smoothed))]
    profile = np.array(smoothed, dtype=np.float32)

    return {
        "bands": bands,
        "profile": profile
    }


def scan_horizontal_edges_partial(img, left, right, top, bottom, results_dir, fname):
    """
    Horizontal edge scan restricted to a rectangular region.
    Returns unified structure.
    """
    region = img.crop((left, top, right, bottom))
    region.save(os.path.join(results_dir, f"{fname}_region.png"))

    arr = np.array(region.convert("L"))
    grad = np.abs(np.diff(arr.astype(float), axis=1))
    row_strength = grad.mean(axis=1)

    bands = [(y, row_strength[y - top]) for y in range(top, bottom)]
    profile = np.array([row[1] for row in bands], dtype=np.float32)

    return {
        "bands": bands,
        "profile": profile
    }
