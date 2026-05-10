# visions_geom/debug/helpers/emphasize_edges.py

import numpy as np
from PIL import Image, ImageFilter


def emphasize_edges(img, brightness_threshold=180):
    """
    Emphasizes structural edges by masking bright pixels, applying edge detection,
    and thinning the result. Returns a debug-friendly edge image.
    """
    # Step 1: Mask bright pixels
    gray = img.convert("L")
    arr = np.array(gray)
    mask = arr < brightness_threshold
    masked = np.full_like(arr, 255)
    masked[mask] = arr[mask]

    # Step 2: Apply vertical + horizontal edge detection
    from scipy.ndimage import sobel
    vertical_edges = sobel(masked, axis=1)
    horizontal_edges = sobel(masked, axis=0)

    # Combine edges
    edge_map = np.hypot(vertical_edges, horizontal_edges)
    edge_map = (edge_map / edge_map.max()) * 255
    edge_map = edge_map.astype(np.uint8)

    # Step 3: Optional thinning (basic)
    edge_map = Image.fromarray(edge_map).convert("L")
    edge_map = edge_map.filter(ImageFilter.MinFilter(3))  # crude thinning

    return edge_map
