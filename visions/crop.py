# visions/crop.py

from typing import List, Tuple

from PIL import Image

from visions.anchors import find_back_anchor_y, find_summary_top_y
from visions.types import OCRBlock


def crop_summary(img: Image.Image, blocks: List[OCRBlock]) -> Image.Image:
    w, h = img.size
    top_y = max(0, find_summary_top_y(blocks, h))
    return img.crop((0, top_y, w, h))


def crop_comparison(img: Image.Image) -> Image.Image:
    w, h = img.size
    # Remove top 12% (header + tabs)
    top = int(h * 0.12)
    return img.crop((0, top, w, h))

def crop_summary_right(
    img: Image.Image,
    blocks: List[OCRBlock]
) -> Tuple[Image.Image, Tuple[int, int, int, int]]:

    w, h = img.size

    # Get BACK anchor Y and left edge
    back_y, back_left = find_back_anchor_y(blocks, return_left=True)

    # Top boundary = BACK
    top_y = max(0, back_y)

    # Shift left slightly to avoid clipping troop stats
    padding = int(w * 0.05)
    left_x = max(0, back_left - padding)

    bounds = (left_x, top_y, w, h)

    # Crop right column only
    cropped = img.crop(bounds)

    return cropped, bounds
