# visions_geom/results/parsed.py

from dataclasses import dataclass, field
from PIL import Image
from typing import Any, Dict, List, Optional

from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.results.debug_info import DebugInfo, OCRDebugInfo
from visions_geom.types.screen_type import ScreenType

@dataclass
class ParsedScreenshotResult:
    # Final output (today trivial, future OCR)
    screen_type: Optional[ScreenType]
    status: str
    geom: ComparisonGeometryResult | None = None
    parsed: OCRDebugInfo | None = None
    # subtype: str
    # final_conf: float
    parsed_fields: dict | None = None   # future OCR output

    # # Debug domains (always optional)
    # debug: DebugInfo| None = None

# @dataclass
# class ParsedScreenshotResult:
#     screen_type: str
#     geometry: dict | None
#     subtype: str | None
#     confidence: float
#     debug_images: dict[str, Image.Image] | None
#     extra: dict | None
