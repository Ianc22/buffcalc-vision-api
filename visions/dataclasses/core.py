# visions/dataclasses/core.py

from dataclasses import dataclass
from typing import List, Tuple, Optional


@dataclass
class OCRBlock:
    text: str
    bbox: Tuple[int, int, int, int]   # (x1, y1, x2, y2)


@dataclass
class PanelBounds:
    top: int
    left: int
    right: int
    bottom: int

    def width(self) -> int:
        return self.right - self.left

    def height(self) -> int:
        return self.bottom - self.top


@dataclass
class UILayout:
    layout_type: str  # "mail_back_button", "mail_close_x", "mail_header", "not_mail"
    anchor_pos: Optional[Tuple[int, int]] = None  # e.g. (x, y) of BACK or X


@dataclass
class MailClassification:
    mail_type: str  # "summary", "comparison", "rewards", "system", etc.
    confidence: float = 1.0
