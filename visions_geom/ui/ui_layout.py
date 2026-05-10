# visions_geom/ui/ui_layout.py

from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass
class UILayout:
    layout_type: str  # "mail_back_button", "mail_close_x", etc.
    anchor_pos: Optional[Tuple[int, int]] = None

@dataclass
class MailClassification:
    mail_type: str
    confidence: float = 1.0
