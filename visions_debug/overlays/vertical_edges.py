# visions_debug/overlays/vertical_edges.py

"""
Vertical-edge visualization overlays for geometry debugging.

This module provides a set of tools for visualizing vertical edge
detection results, cluster groupings, and multi-phase boundary
selection. All functions return new PIL images and perform no file I/O,
making them suitable for UI-side rendering or interactive debugging.
"""

from __future__ import annotations
from typing import List, Optional, Sequence
from PIL import Image, ImageDraw
import numpy as np

from visions_geom.results.geometry import PhaseResult

__all__ = [
    "draw_vertical_edge_scan",
    "add_label",
    "draw_vertical_cluster_overlay",
    "draw_vertical_all_phases_overlay",
    "save_vertical_montage",
]


def draw_vertical_edge_scan(img: Image.Image, num_lines: int = 10) -> Image.Image:
    """
    Draws the top-N strongest vertical edges along a central vertical slice.

    Parameters
    ----------
    img : PIL.Image
        The source image.
    num_lines : int
        Number of strongest edges to visualize.

    Returns
    -------
    PIL.Image
        A new image with overlayed horizontal lines marking strong edges.
    """
    w, h = img.size
    x = w // 2

    slice_img = img.crop((x, 0, x + 1, h))
    arr = np.array(slice_img.convert("L")).squeeze()

    diffs = np.abs(np.diff(arr))
    strength = np.convolve(diffs, np.ones(5) / 5, mode="same")

    top_indices = np.argsort(strength)[-num_lines:]

    out = img.copy()
    draw = ImageDraw.Draw(out)

    for y in sorted(top_indices):
        draw.line((0, y, w, y), fill="orange", width=2)
        draw.text((10, y + 2), f"Y={y}", fill="orange")

    return out


def add_label(img: Image.Image, text: str) -> Image.Image:
    """
    Adds a simple label to the top-left corner of the image.

    Parameters
    ----------
    img : PIL.Image
        The source image.
    text : str
        The label text.

    Returns
    -------
    PIL.Image
        A new image with the label applied.
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)
    draw.text((10, 10), text, fill="white")
    draw.text((11, 11), text, fill="black")
    return out


def draw_vertical_cluster_overlay(
    img: Image.Image,
    clusters: Sequence[Sequence[int]],
    chosen_top: Optional[int] = None,
    chosen_bottom: Optional[int] = None,
) -> Image.Image:
    """
    Draws clustered vertical edge groups and optionally highlights
    chosen top/bottom boundaries.

    Parameters
    ----------
    img : PIL.Image
        The source image.
    clusters : list of lists of int
        Each cluster is a list of Y positions.
    chosen_top : int, optional
        Highlighted top boundary.
    chosen_bottom : int, optional
        Highlighted bottom boundary.

    Returns
    -------
    PIL.Image
        A new image with cluster overlays.
    """
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay)
    w, _ = img.size

    for cluster in clusters:
        for y in cluster:
            draw.line([(0, y), (w, y)], fill="magenta", width=1)

    if chosen_top is not None:
        draw.line([(0, chosen_top), (w, chosen_top)], fill="green", width=2)

    if chosen_bottom is not None:
        draw.line([(0, chosen_bottom), (w, chosen_bottom)], fill="red", width=2)

    return overlay


def draw_vertical_all_phases_overlay(
    img: Image.Image,
    clusters_A: Sequence[Sequence[int]],
    clusters_B: Sequence[Sequence[int]],
    clusters_C: Sequence[Sequence[int]],
    panel_top: int,
    tab_top: int,
    tab_bottom: int,
    panel_bottom: int,
) -> Image.Image:
    """
    Draws phase A/B/C clusters and the selected geometry boundaries.

    Parameters
    ----------
    img : PIL.Image
        The source image.
    clusters_A, clusters_B, clusters_C : list of lists of int
        Cluster groups for each detection phase.
    panel_top, tab_top, tab_bottom, panel_bottom : int
        Final chosen geometry boundaries.

    Returns
    -------
    PIL.Image
        A new image with all phases and boundaries visualized.
    """
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay)
    w, _ = img.size

    # Phase clusters
    for cluster in clusters_A:
        for y in cluster:
            draw.line([(0, y), (w, y)], fill="magenta", width=1)

    for cluster in clusters_B:
        for y in cluster:
            draw.line([(0, y), (w, y)], fill="cyan", width=1)

    for cluster in clusters_C:
        for y in cluster:
            draw.line([(0, y), (w, y)], fill="yellow", width=1)

    # Boundaries
    draw.line([(0, panel_top), (w, panel_top)], fill="green", width=2)
    draw.line([(0, tab_top), (w, tab_top)], fill="cyan", width=2)
    draw.line([(0, tab_bottom), (w, tab_bottom)], fill="blue", width=2)
    draw.line([(0, panel_bottom), (w, panel_bottom)], fill="red", width=2)

    return overlay


def draw_phase_overlay(img: Image.Image, pr: PhaseResult) -> Image.Image:
    """
    Draws a debug overlay for a single PhaseResult.
    Supports:
      - single boundary (int)
      - boundary range (tuple)
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)

    # Color per phase name
    color = {
        "A": (255, 0, 0),
        "B": (0, 255, 0),
        "C": (0, 128, 255),
    }.get(pr.name, (255, 255, 0))

    # Single boundary
    if isinstance(pr.value, int):
        y = pr.value
        draw.line([(0, y), (img.width, y)], fill=color, width=3)

    # Boundary range
    elif isinstance(pr.value, (tuple, list)) and len(pr.value) == 2:
        y1, y2 = pr.value
        draw.rectangle([(0, y1), (img.width, y2)], outline=color, width=3)

    # Label
    draw.text((10, 10), f"Phase {pr.name} (score={pr.score:.2f})", fill=color)

    return out


def draw_all_phases_overlay(img: Image.Image, phase_results: List[PhaseResult], geom: dict) -> Image.Image:
    """
    Draws:
      - all phase boundaries (A/B/C/etc.)
      - final geometry boundaries (panel_top, tab_top, tab_bottom, panel_bottom)
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)

    # Phase colours
    phase_colors = {
        "A": (255, 0, 0),
        "B": (0, 255, 0),
        "C": (0, 128, 255),
    }

    # 1. Draw each phase result
    for pr in phase_results:
        color = phase_colors.get(pr.name, (255, 255, 0))
        if pr.value is None:
            continue
        
        if isinstance(pr.value, int):
            draw.line([(0, pr.value), (img.width, pr.value)], fill=color, width=2)

        elif isinstance(pr.value, (tuple, list)) and len(pr.value) == 2:
            y1, y2 = pr.value
            draw.rectangle([(0, y1), (img.width, y2)], outline=color, width=2)

    # 2. Draw final geometry boundaries
    boundary_color = (255, 255, 255)
    final_keys = ["panel_top", "tab_top", "tab_bottom", "panel_bottom"]

    for key in final_keys:
        y = geom.get(key)
        if isinstance(y, int):
            draw.line([(0, y), (img.width, y)], fill=boundary_color, width=3)

    # 3. Label
    draw.text((10, 10), "All Phases + Final Geometry", fill=(255, 255, 255))

    return out

def save_vertical_montage(
    img_A: Optional[Image.Image],
    img_B: Optional[Image.Image],
    img_C: Optional[Image.Image],
    img_D: Optional[Image.Image],
    # img_E: Optional[Image.Image],
    # img_F: Optional[Image.Image],
    img_all: Optional[Image.Image],
    img_signal: Optional[Image.Image],
) -> Optional[Image.Image]:
    """
    Creates a 3×2 montage of vertical-edge debug images.

    Parameters
    ----------
    img_A, img_B, img_C, img_all, img_signal : PIL.Image or None
        Images to include in the montage.

    Returns
    -------
    PIL.Image or None
        The montage image, or None if no valid images were provided.
    """
    imgs = [img_A, img_B, img_C, img_all, img_signal]
    valid = [im for im in imgs if im is not None]

    if not valid:
        return None

    ref = valid[0]
    w, h = ref.size

    montage = Image.new("RGB", (w * 3, h * 2), "black")

    # Row 1
    if img_A: montage.paste(img_A, (0, 0))
    if img_B: montage.paste(img_B, (w, 0))
    if img_C: montage.paste(img_C, (w * 2, 0))

    # Row 2
    if img_all: montage.paste(img_all, (0, h))
    if img_signal: montage.paste(img_signal, (w, h))

    return montage
