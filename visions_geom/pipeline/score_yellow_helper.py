import numpy as np
import cv2
from PIL import Image

def score_yellow(seg: Image.Image) -> float:
    """
    Computes a yellow-density score for a tab segment.
    Returns a float in [0, 1].
    """

    # Convert to HSV
    arr = np.array(seg.convert("RGB"))
    if arr.size == 0:
        return 0.0

    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

    # Yellow mask (same as overlay)
    yellow_mask = (
        (hsv[..., 0] >= 20) &
        (hsv[..., 0] <= 60) &
        (hsv[..., 1] > 80)
    )

    # Score = density of yellow pixels
    total = yellow_mask.size
    count = yellow_mask.sum()

    if total == 0:
        return 0.0

    return float(count) / float(total)

def score_blue(seg: Image.Image) -> float:
    arr = np.array(seg.convert("RGB"))
    hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

    # Blue hue range (OpenCV hue 100–130)
    blue_mask = (
        (hsv[...,0] >= 100) &
        (hsv[...,0] <= 130) &
        (hsv[...,1] > 60)
    )

    return float(blue_mask.mean())


def pick_best(scores):
    """
    Given a list of scores (e.g., yellow density per tab),
    returns:
      - best_idx: index of highest score
      - confidence: separation between best and second-best in [0, 1]
    """

    if not scores or all(s == 0 for s in scores):
        return 0, 0.0

    arr = np.array(scores, dtype=float)

    # Handle NaNs gracefully
    arr = np.nan_to_num(arr, nan=0.0)

    # Index of best score
    best_idx = int(np.argmax(arr))
    best = arr[best_idx]

    # Compute second-best
    if len(arr) > 1:
        # Remove the best element and find next highest
        second_best = float(np.max(np.delete(arr, best_idx)))
    else:
        second_best = 0.0

    # Confidence = how much better the best is than the second-best
    # Normalized to [0, 1]
    denom = best + second_best
    if denom == 0:
        confidence = 0.0
    else:
        confidence = float((best - second_best) / denom)

    # Clamp to [0, 1]
    confidence = max(0.0, min(1.0, confidence))

    return best_idx, confidence


def sample_brightness_slice(seg: Image.Image, slice_height: int = 6) -> float:
    """
    Samples brightness from a thin horizontal slice at the top of the segment.
    Returns a float in [0, 1].
    """

    w, h = seg.size
    if h == 0 or w == 0:
        return 0.0

    # Clamp slice height
    slice_height = min(slice_height, h)

    # Crop top slice
    slice_img = seg.crop((0, 0, w, slice_height))

    # Convert to grayscale
    gray = slice_img.convert("L")
    arr = np.array(gray, dtype=float)

    if arr.size == 0:
        return 0.0

    # Normalize brightness to [0, 1]
    return float(arr.mean() / 255.0)
