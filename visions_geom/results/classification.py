# visions_geom/results/classification.py

from dataclasses import dataclass
from PIL import Image
from typing import Optional

from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.types.screen_type import ScreenType

# @dataclass
# class ClassificationResult:
#     type: str
#     container_top: Optional[int] = None
#     container_left: Optional[int] = None

@dataclass
class ClassifyScreenshotResult:
    status: str
    screen_type: ScreenType
    geom: Optional[ComparisonGeometryResult] = None
    content_slice: Optional[Image.Image] = None
