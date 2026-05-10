# visions_geom/classifier/comparison_pipeline.py

from typing import Any, Dict, Optional
import cv2
import numpy as np

from visions_geom.geometry.pipeline import OrderedThresholdPipeline
from visions_geom.pipeline.processing_context import ProcessingContext
# from visions_geom.debug.context import DebugContext

from visions_geom.results.debug_info import DebugInfo
from visions_geom.results.parsed import ParsedScreenshotResult

from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult, PhaseSpec
# from visions_geom.geometry.tab_detector import (
#     detect_button_bounds_in_strip,
#     segment_tab_buttons,
# )

from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.results.geometry import GeometryResult

from visions_geom.classifier.comparison_subtype_utils import (
    suppress_white_pixels,
    boost_yellow_pixels,
    sample_img_brightness,
)


class GenericPipeline:
    def __init__(self, img, phases, debug=False):
        self.img = img
        self.phases = phases
        self.debug = debug

        self._geom: Optional[Dict[str, Any]] = None
        self._geom_result: Optional[GeometryResult] = None

    # ------------------------------------------------------------
    # STATIC: Rebuild ProcessingContext from Firestore run metadata
    # ------------------------------------------------------------
    @staticmethod
    def build_ctx_from_run(run_meta):
        return ProcessingContext(
            panel_top_thr=run_meta.get("panel_top_thr", 0.55),
            tab_thr=run_meta.get("tab_thr", 0.45),
            bottom_thr=run_meta.get("bottom_thr", 0.50),
            use_ocr_assist=run_meta.get("use_ocr_assist", False),
            # save_mode="none",
            run_prefix="regen"
        )

    # ------------------------------------------------------------
    # MAIN CLASSIFICATION PIPELINE
    # ------------------------------------------------------------
    def run(self) -> ParsedScreenshotResult:
    
        parsed = self._fallback_content_locator()

        # parsed.debug = DebugInfo(
        #     geom=geom,
        #     ocr=None  # future
        # )

        return parsed
    
    def _fallback_content_locator(self):
        import numpy as np
        from PIL import Image, ImageDraw

        img = self.img
        arr = np.array(img.convert("L"))

        # 1. Vertical projection
        projection = arr.mean(axis=0)
        proj_norm = (projection - projection.min()) / (projection.ptp() + 1e-6)

        # 2. Use existing threshold pipeline
        phases = [
            PhaseSpec(name="top", threshold_ratio=0.15, mode="first"),
            PhaseSpec(name="bottom", threshold_ratio=0.15, mode="last"),
        ]

        # TODO:
        pipeline = OrderedThresholdPipeline(proj_norm, phases)
        geom_result = pipeline.run()
        # geom_result = run_ordered_threshold_pipeline(proj_norm, phases)

        top = geom_result.geom.get("top")
        bottom = geom_result.geom.get("bottom")

        # 3. Draw overlay
        overlay = img.copy()
        draw = ImageDraw.Draw(overlay)
        if top is not None and bottom is not None:
            draw.rectangle([top, 0, bottom, img.height], outline="red", width=4)

        # 4. Projection graph
        proj_img = Image.new("RGB", (len(proj_norm), 100), "white")
        proj_draw = ImageDraw.Draw(proj_img)
        for x, v in enumerate(proj_norm):
            y = int((1 - v) * 100)
            proj_draw.line([(x, 100), (x, y)], fill="blue")

        # 5. Cropped content
        cropped = None
        if top is not None and bottom is not None:
            cropped = img.crop((top, 0, bottom, img.height))

        return {
            "fallback_overlay": overlay,
            "fallback_projection": proj_img,
            "fallback_cropped": cropped,
            "fallback_top": top,
            "fallback_bottom": bottom,
            "fallback_signal": proj_norm.tolist(),
            "fallback_phase_scores": geom_result.phase_scores,
        }
