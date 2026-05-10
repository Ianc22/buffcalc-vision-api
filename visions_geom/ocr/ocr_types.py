# visions_geom/ocr/ocr_types.py

from dataclasses import dataclass
from typing import Tuple

@dataclass
class OCRBlock:
    text: str
    bbox: Tuple[int, int, int, int]   # (x1, y1, x2, y2)
