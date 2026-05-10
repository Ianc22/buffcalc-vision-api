# visions_geom/debug/context.py

from dataclasses import dataclass
from typing import Any, Optional
from PIL import Image

# from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult
# from visions_geom.results.comparison import ComparisonGeometryResult
# from visions_geom.results.geometry import GeometryResult
from visions_geom.types.screen_type import ScreenType

@dataclass
class DebugContext:
    # Full original screenshot
    original_img: Image.Image
    screen_type: ScreenType
    geom_result: Any # ComparisonGeometryResult or other geometry result
    # raw_geom_result: Optional[GeometryResult] = None
    # @property
    # def geom(self) -> dict | None:
    #     return self.geom_result.geometry

    # # Segmentation (horizontal structure)
    # # {
    # #   "seg_bounds": List[Bounds],
    # #   "segments": List[Image]
    # # }
    # segmentation: Optional[dict] = None

    # # Tab selection result
    # # {
    # #   "selected_idx": int,
    # #   "yellow_scores": List[float],
    # #   "brightness_scores": Optional[List[float]],
    # #   "confidence": float
    # # }
    # tab_selection: Optional[dict] = None

    # # Subtype classification result
    # comparison_subtype: Optional[ComparisonSubtypeResult] = None

    # # Combined confidence (geometry × subtype)
    # final_conf: Optional[float] = None

    # # Optional brightness sample (clean/boosted segments + brightness values)
    # brightness: Optional[BrightnessSample] = None
