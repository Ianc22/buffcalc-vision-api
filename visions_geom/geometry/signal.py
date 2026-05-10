# visions_geom/geometry/signal.py

from typing import Optional

from PIL import Image
import numpy as np

from visions_geom.geometry.bounds import Bounds

def horizontal_signal(img, scan_bounds: Optional[Bounds]):
    sample = scan_bounds.crop(img) if scan_bounds else img
    arr = np.array(sample.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=1))   # horizontal diff
    col_strength = grad.sum(axis=0)
    smoothed = np.convolve(col_strength, np.ones(7)/7, mode="same")
    return smoothed


def vertical_signal(img: Image.Image, scan_bounds: Optional[Bounds]):
    sample = scan_bounds.crop(img) if scan_bounds else img
    arr = np.array(sample.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)
    smoothed = np.convolve(row_strength, np.ones(7) / 7, mode="same")
    return smoothed

def cluster_edges(indices, gap=2):
    if len(indices) == 0:
        return []
    clusters = []
    current = [indices[0]]
    for y in indices[1:]:
        if y - current[-1] <= gap:
            current.append(y)
        else:
            clusters.append(current)
            current = [y]
    clusters.append(current)
    return clusters

def scan_region(signal, start, end, thr_ratio):
    region = signal[start:end]
    thr = region.max() * thr_ratio
    strong = np.where(region > thr)[0]
    clusters = cluster_edges(strong)
    return [[start + y for y in c] for c in clusters]
