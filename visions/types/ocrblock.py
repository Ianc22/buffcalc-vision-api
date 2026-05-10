# visions/types/orcblock.py

from typing import TypedDict


class OCRBlock(TypedDict):
    text: str
    confidence: float
    center_x: float
    center_y: float
