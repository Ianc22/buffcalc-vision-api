# visions_geom/results/debug_info.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from visions_debug.utils import image
from visions_geom.results.comparison import ComparisonGeometryResult

@dataclass
class DebugInfo:
    geom: ComparisonGeometryResult | None = None
    ocr: OCRDebugInfo | None = None


@dataclass
class OCRDebugInfo:
    # header_crop: Image | None = None
    # content_crop: Image | None = None
    header_tokens: list | None = None
    content_tokens: list | None = None
    # confidence_map: image | None = None

