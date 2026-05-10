# visions_geom/classifier/comparison_pipeline.py

from PIL import Image
from typing import Any, Dict, Generator, List, Optional
import cv2
import numpy as np

from visions_geom.pipeline.processing_context import ProcessingContext
from visions_geom.debug.context import DebugContext
# from visions_geom.debug.draw.registry import generate_debug_assets
from visions_geom.geometry.pipeline import run_ordered_threshold_pipeline

from visions_geom.pipeline.score_yellow_helper import pick_best, sample_brightness_slice, score_yellow
from visions_geom.results.classification import ClassifyScreenshotResult
# from visions_geom.results.debug_info import DebugInfo
# from visions_geom.results.ocr import OCRResult
# from visions_geom.results.parsed import ParsedScreenshotResult

# from visions_geom.geometry.panel_and_tabs import detect_geometry_raw, extract_regions
from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult, PhaseSpec
from visions_geom.geometry.tab_detector import (
    # detect_button_bounds_in_strip,
    segment_tab_buttons,
)

from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.results.geometry import GeometryResult

from visions_geom.classifier.comparison_subtype_utils import (
    suppress_white_pixels,
    boost_yellow_pixels,
    sample_img_brightness,
)
from visions_geom.types.comparison_subtype import (
    # ComparisonSubtype,
    COMPARISON_SUBTYPES,
)
from visions_geom.types.screen_type import ScreenType
# from web.routes.sse_manager import stream_with_final


def extract_regions(image: Image.Image, geom: ImageGeometry):
    try:
        panel_top = header_top = geom.panel_top
        # header_top, header_bottom = geom.header
        header_bottom = geom.header_bottom
        # header_bottom = geom.header_bottom
        if geom.tab_row:
            tab_top, tab_bottom = geom.tab_row
        else:
            tab_top = header_bottom
            tab_bottom = header_bottom + 60

        panel_bottom = geom.panel_bottom
    except Exception as e:
        raise ValueError(f"Invalid geometry structure: {geom.to_dict()}") from e

    w, h = image.size

    return {
        "panel": image.crop((0, panel_top, w, panel_bottom)),
        "header": image.crop((0, header_top, w, header_bottom)),
        "tab_row": image.crop((0, tab_top, w, tab_bottom)),
        "content": image.crop((0, tab_bottom, w, panel_bottom)),
    }

class ComparisonPipeline:
    def __init__(self, ctx: ProcessingContext, img: Image.Image):
        self.ctx = ctx
        self.img = img
        self.phases = ctx.comparison_phases
        self.debug = ctx.debug_pipeline

        self._geom: Optional[Dict[str, Any]] = None
        self._geom_result: Optional[GeometryResult] = None

    # ------------------------------------------------------------
    # STATIC: Rebuild ProcessingContext from Firestore run metadata
    # ------------------------------------------------------------
    # @staticmethod
    # def build_ctx_from_run(run_meta):
    #     return ProcessingContext(
    #         phases=run_meta.get("phases", 0.55),
    #         use_ocr_assist=run_meta.get("use_ocr_assist", False),
    #         run_prefix="regen"
    #     )

    # ------------------------------------------------------------
    # MAIN CLASSIFICATION PIPELINE
    # ------------------------------------------------------------
    def run(self) -> Generator[str, Any, Any | ClassifyScreenshotResult]:
        gen = self.detect_geometry()
        geom: ComparisonGeometryResult = yield from self.ctx.stream.wrap(gen, "comp_geometry")

        return ClassifyScreenshotResult(
            status="success",
            screen_type=ScreenType.COMPARISON,
            geom=geom,
            content_slice=self.img
        )

    # ------------------------------------------------------------
    # SSE WRAPPER AROUND PURE GEOMETRY CORE
    # ------------------------------------------------------------
    def detect_geometry(self) -> Generator[Any, Any, ComparisonGeometryResult]:
        yield self.ctx.evt("comp_detect_geometry_raw")

        geom_result: ComparisonGeometryResult = self._compute_geometry(debug=self.debug)

        if geom_result is None:
            yield self.ctx.evt("comp_geometry_none")
            return ComparisonGeometryResult.empty(geometry=None)

        yield self.ctx.evt("comp_geometry_done", geom_result.build_persist_data())
        return geom_result

    # ------------------------------------------------------------
    # PURE GEOMETRY ENGINE (authoritative)
    # ------------------------------------------------------------
    def _compute_geometry(self, *, debug: bool) -> ComparisonGeometryResult | None:
        geom_result = self._detect_geometry()
        if geom_result is None:
            return None

        geom = geom_result.geom

        regions = self._extract_regions(geom)
        if regions is None:
            return None

        tab_row_img = regions.get("tab_row")
        if tab_row_img is None:
            return None

        try:
            # tab_row_bounds = detect_button_bounds_in_strip(tab_row_img)
            tab_row_bounds = geom.tab_row_bounds

            segments, seg_bounds = segment_tab_buttons(
                tab_row_img,
                tab_row_bounds,
                tabs=4
            )
        except Exception:
            return ComparisonGeometryResult.empty(
                geometry=geom,
                # debug_payload=None
            )

        yellow_scores = [score_yellow(seg) for seg in segments]
        selected_idx, yellow_conf = pick_best(yellow_scores)

        brightness_scores = None
        if yellow_conf < 0.5:
            brightness_scores = [sample_brightness_slice(seg) for seg in segments]
            selected_idx = int(np.argmax(brightness_scores))

        comparison_subtype = self._decide_subtype(segments)
        comparison_subtype.selected_idx = selected_idx

        brightness_sample = self.compute_brightness_sample(segments)

        result = ComparisonGeometryResult(
            comparison_subtype=comparison_subtype,
            segmentation={
                "tab_row_bounds": tab_row_bounds,
                "seg_bounds": seg_bounds,
                "segments": segments
            },
            tab_selection={
                "selected_idx": selected_idx,
                "yellow_scores": yellow_scores,
                "brightness_scores": brightness_scores,
                "confidence": yellow_conf,
            },
            geom_result=geom_result,
            brightness=brightness_sample,
            slices=regions
        )

        # if debug:
        #     debug_ctx = DebugContext(
        #         original_img=self.img,
        #         screen_type=ScreenType.COMPARISON,
        #         geom_result=result,
        #     )
        #     result.debug_payload = generate_debug_assets(debug_ctx)

        return result

    # ------------------------------------------------------------
    # GEOMETRY HELPERS
    # ------------------------------------------------------------
    def _get_geometry(self, stored_geom: Optional[dict], *, debug: bool) -> ComparisonGeometryResult | None:
        """
        Smart geometry loader:
        - If stored geometry exists AND no override is active → reuse it.
        - Otherwise → recompute geometry using the pure core.
        """

        # 1. If override is active, always recompute
        if getattr(self.ctx, "override_active", False):
            return self._compute_geometry(debug=debug)

        # 2. If stored geometry exists, reuse it
        if stored_geom:
            try:
                return ComparisonGeometryResult.from_stored(stored_geom)
            except Exception:
                # If stored data is corrupted, recompute
                return self._compute_geometry(debug=debug)

        # 3. No stored geometry → recompute
        return self._compute_geometry(debug=debug)


    def _detect_geometry(self) -> Optional[GeometryResult]:
        geom_result = detect_geometry_raw(self.img, self.phases)
        if geom_result is None:
            return None

        geom = geom_result.geom
        if geom.panel_top is None or geom.panel_bottom is None:
            return None

        self._geom_result = geom_result
        self._geom = geom
        return geom_result

    def _extract_regions(self, geom: Dict[str, Any]) -> Optional[Dict[str, Image.Image]]:
        return extract_regions(self.img, geom)
    


    # ------------------------------------------------------------
    # BRIGHTNESS SAMPLING
    # ------------------------------------------------------------
    def compute_brightness_sample(self, segments: List[Image.Image]):
        sample = BrightnessSample()
        for seg in segments:
            clean = suppress_white_pixels(seg)
            boosted = boost_yellow_pixels(clean)
            bright = float(sample_img_brightness(boosted))

            sample.clean_segments.append(clean)
            sample.boosted_segments.append(boosted)
            sample.brightness.append(bright)

        # TODO: re-enabled as needed get_debug_image_meta -> clean_tab_slices
        sample.segments = segments
        return sample

    # ------------------------------------------------------------
    # SUBTYPE DECISION
    # ------------------------------------------------------------
    def _decide_subtype(self, segments):
        result = ComparisonSubtypeResult()

        # YELLOW SCORES
        for seg in segments:
            arr = np.array(seg.convert("RGB"))
            hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

            yellow_mask = (
                (hsv[...,0] >= 20) &
                (hsv[...,0] <= 60) &
                (hsv[...,1] > 80)
            )
            result.yellow_scores.append(yellow_mask.mean())

        max_yellow = max(result.yellow_scores)

        # PRIMARY MODE
        if max_yellow >= 0.02:
            result.selected_idx = int(np.argmax(result.yellow_scores))
            result.subtype = COMPARISON_SUBTYPES[result.selected_idx]

            sorted_y = sorted(result.yellow_scores, reverse=True)
            result.subtype_conf = (
                (sorted_y[0] - sorted_y[1]) / sorted_y[0]
                if sorted_y[0] > 0 else 0.0
            )

            result.brightness_scores = [0.0] * 4
            result.mode_used = "yellow"
            return result

        # FALLBACK MODE
        for seg in segments:
            clean_seg = suppress_white_pixels(seg)
            boosted_seg = boost_yellow_pixels(clean_seg)
            result.brightness_scores.append(sample_img_brightness(boosted_seg))

        sub = result.brightness_scores[1:]
        sub_idx = int(np.argmax(sub)) + 1
        result.selected_idx = sub_idx if result.brightness_scores[sub_idx] > result.brightness_scores[0] else 0

        result.subtype = COMPARISON_SUBTYPES[result.selected_idx]

        sorted_b = sorted(result.brightness_scores, reverse=True)
        result.subtype_conf = (
            (sorted_b[0] - sorted_b[1]) / sorted_b[0]
            if sorted_b[0] > 0 else 0.0
        )

        result.mode_used = "fallback"
        return result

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
            PhaseSpec(name="top", threshold=0.15, mode="first"),
            PhaseSpec(name="bottom", threshold=0.15, mode="last"),
        ]

        geom_result = run_ordered_threshold_pipeline(proj_norm, phases)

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
