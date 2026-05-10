# visions_geom/results/classification.py

from dataclasses import dataclass, field
from typing import Any, Optional

@dataclass
class OCRResult:
    parsed_fields: list[Any] = field(default_factory=list)
