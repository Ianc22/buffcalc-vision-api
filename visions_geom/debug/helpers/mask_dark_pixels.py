# visions_geom/debug/helpers/mask_dark_pixels.py

import numpy as np
from PIL import Image


def mask_dark_pixels(img, threshold=180):
    """
    Converts image to grayscale and masks all pixels below `threshold`,
    replacing them with white. Returns a new masked PIL image.
    """
    gray = img.convert("L")
    arr = np.array(gray)

    # Create mask: True where pixel is dark
    mask = arr < threshold

    # Start with a white canvas
    out = np.full_like(arr, 255)

    # Copy dark pixels into output
    out[mask] = arr[mask]

    return Image.fromarray(out)
