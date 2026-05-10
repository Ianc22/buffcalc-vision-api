# visions_geom/classifier/comparison_pipeline.py

from PIL import Image
from typing import Any, Dict, Generator, List, Optional
import cv2
import numpy as np

# from visions_geom.geometry.cleanup.comparison_cleanup import CleanStrip, detect_portrait_right_edge, prepare_comparison_panel
from visions_geom.geometry.comparison_geometry import ComparisonGeometry
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.tab_detector import segment_tab_buttons
from visions_geom.pipeline.processing_context import ProcessingContext
# from visions_geom.geometry.panel_and_tabs import detect_geometry_raw, extract_regions


from visions_geom.pipeline.score_yellow_helper import pick_best, sample_brightness_slice, score_blue, score_yellow
from visions_geom.results.classification import ClassifyScreenshotResult

from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult, PhaseSpec

from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.results.geometry import GeometryResult

from visions_geom.classifier.comparison_subtype_utils import (
    suppress_white_pixels,
    boost_yellow_pixels,
    sample_img_brightness,
)
from visions_geom.types.comparison_subtype import (
    COMPARISON_SUBTYPES,
)
from visions_geom.types.screen_type import ScreenType

# 1. Define geometry phases
PHASES_COMPARISON = [
    PhaseSpec(
        name="header",
        direction="down",
        threshold_ratio=0.20,
        mode="first",
        cluster_type="line",
        after=90,
        min_height=5,
        min_strength=0.10,
    ),
    PhaseSpec(
        name="tab_row",
        direction="down",
        threshold_ratio=0.20,
        mode="first_next",
        cluster_type="line",
        min_height=5,
        min_strength=0.10,
        min_dist=20,
        max_dist=140,
    ),
    PhaseSpec(
        name="content",
        direction="down",
        threshold_ratio=0.05,
        mode="first_last",
        cluster_type="line",
        min_height=2,
        min_strength=0.05,
    ),
]
class ComparisonPipeline:
    def __init__(self, ctx: ProcessingContext, img: Image.Image, panel_bounds: PanelBounds):
        self.ctx = ctx
        self.img = img
        self.panel_bounds = panel_bounds
        self.phases = ctx.comparison_phases
        self.debug = ctx.debug_pipeline
        self.comp = ComparisonGeometry(
            img=self.img,
            panel_bounds=self.panel_bounds,
            phases=PHASES_COMPARISON
        )

        # self._geom: Optional[Dict[str, Any]] = None
        # self._geom_result: Optional[GeometryResult] = None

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
    # def run_del(self):
    #     # 1. Normalize slice height
    #     normalized = normalize_slice(self.img)

    #     # 2. Cleanup (portrait, ribbons, decorative lines)
    #     clean = prepare_comparison_strip(normalized)

    #     # 3. Detect portrait_right
    #     portrait_right = detect_portrait_right_edge(clean.strip)

    #     # 4. Crop right strip
    #     right_strip = clean.strip.crop((
    #         portrait_right,
    #         0,
    #         clean.strip.width,
    #         clean.strip.height
    #     ))

    #     # 5. Run geometry phases
    #     geom_result = detect_geometry_raw(right_strip, self.phases)

    #     # 6. Scale geometry back to original coordinates
    #     scaled_geom = scale_geometry_back(geom_result.geom, normalized, self.img)

    #     return ClassifyScreenshotResult(geom=scaled_geom)

    def run(self) -> Generator[str, Any, Any | ClassifyScreenshotResult]:

        # # 1. Normalize slice height
        # normalized = normalize_slice(self.img)
        # # 2. Cleanup (portrait, ribbons, decorative lines)
        # clean = prepare_comparison_strip(normalized)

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

        geom_result: GeometryResult = self._compute_geometry(debug=self.debug)

        if geom_result is None:
            yield self.ctx.evt("comp_geometry_none")
            return ComparisonGeometryResult.empty(geometry=None)
        
        comparison_geom_result: ComparisonGeometryResult = self._detect_subtype(debug=self.debug)

        yield self.ctx.evt("comp_geometry_done", geom_result.build_persist_data())

        return comparison_geom_result


    # ------------------------------------------------------------
    # PURE GEOMETRY ENGINE (authoritative)
    # ------------------------------------------------------------
    def _compute_geometry(self, *, debug: bool) -> GeometryResult | None:
        # 1. Run geometry engine
        # self.comp = ComparisonGeometry(
        #     img=self.img,
        #     panel_bounds=self.panel_bounds,
        #     phases=PHASES_COMPARISON
        # )
        geom_result = self.comp.compute(debug=debug)
        if geom_result is None:
            return None

        return geom_result
        # # 2. Extract phases
        # header_pr  = geom_result.get("header")
        # tab_pr     = geom_result.get("tab_row")
        # content_pr = geom_result.get("content")

        # if not header_pr or not tab_pr or not content_pr:
        #     return None

        # W = self.panel_bounds.width()

        # # 3. Build segmentation bounds
        # header_bounds = PanelBounds(0, header_pr.value, 0, W)

        # tab_top, tab_bottom = tab_pr.value
        # tab_bounds = PanelBounds(0, tab_top, 0, W)

        # content_top, content_bottom = content_pr.value
        # content_bounds = PanelBounds(0, content_top, 0, W)

        # # 4. Slice tab row into segments
        
        # try:
        #     # tab_row_bounds = detect_button_bounds_in_strip(tab_row_img)
        #     tab_row_bounds = tab_bounds # geom.tab_row_bounds
        #     tab_row_img = tab_pr # regions.get("tab_row")
        #     tab_segments, tab_seg_bounds = segment_tab_buttons(
        #         tab_row_img,
        #         tab_row_bounds,
        #         tabs=4
        #     )
        # except Exception:
        #     return ComparisonGeometryResult.empty(
        #         # geometry=geom,
        #         # # debug_payload=None
        #     )
        # # tab_row_img = self.img.crop(tab_bounds.as_tuple())
        # # segments = slice_tab_row(tab_row_img)

        # yellow_scores = [score_yellow(seg) for seg in tab_segments]
        # selected_idx, yellow_conf = pick_best(yellow_scores)

        # brightness_scores = None
        # if yellow_conf < 0.5:
        #     brightness_scores = [sample_brightness_slice(seg) for seg in tab_segments]
        #     selected_idx = int(np.argmax(brightness_scores))

        # comparison_subtype = self._decide_subtype(tab_segments)
        # comparison_subtype.selected_idx = selected_idx

        # brightness_sample = self.compute_brightness_sample(tab_segments)
        
        # # 5. Subtype classification (yellow or brightness)
        # subtype_result = self._decide_subtype(tab_segments)

        # geom_result
        # # 6. Build final result
        # return ComparisonGeometryResult(
        #     comparison_subtype=subtype_result.subtype,
        #     segmentation={
        #         "header_bounds": header_bounds,
        #         "tab_row_bounds": tab_bounds,
        #         "content_bounds": content_bounds,
        #         "panel_bounds": self.panel_bounds,

        #         "seg_bounds": tab_seg_bounds,
        #         "segments": tab_segments
        #     },
        #     tab_selection={
        #         "selected_idx": selected_idx,
        #         "yellow_scores": yellow_scores,
        #         "brightness_scores": brightness_scores,
        #         "confidence": yellow_conf,
        #     },
        #     # tab_selection=subtype_result.selected_idx,
        #     raw_geom=None,
        #     brightness=subtype_result.brightness_scores,
        #     slices=tab_segments,
        # )


    # ------------------------------------------------------------
    # PURE GEOMETRY ENGINE (authoritative)
    # ------------------------------------------------------------
    def _detect_subtype(self, *, debug: bool) -> ComparisonGeometryResult | None:
        geom = self.comp._geom_result
        if geom is None:
            return None

        # Fetch phase results
        header_pr  = geom.get_phase("header")
        tab_pr     = geom.get_phase("tab_row")
        content_pr = geom.get_phase("content")

        if not header_pr or not tab_pr or not content_pr:
            return None

        # Extract images
        header_img  = header_pr.extract_region(self.img)
        tab_img     = tab_pr.extract_region(self.img)
        content_img = content_pr.extract_region(self.img)

        if header_img is None or tab_img is None or content_img is None:
            return None

        # Extract geometry
        header_bounds  = header_pr.region_bounds
        tab_bounds     = tab_pr.region_bounds
        content_bounds = content_pr.region_bounds

        if not header_bounds or not tab_bounds or not content_bounds:
            return None

        # Segment tabs
        tab_segments, tab_seg_bounds = segment_tab_buttons(
            tab_img,
            tab_bounds,
            tabs=4
        )

        # Subtype classification
        subtype_result = self._decide_subtype(tab_segments)

        # Build final result
        return ComparisonGeometryResult(
            comparison_subtype=subtype_result.subtype,
            segmentation={
                "header_bounds": header_bounds,
                "tab_row_bounds": tab_bounds,
                "content_bounds": content_bounds,
                "panel_bounds": self.panel_bounds,
                "seg_bounds": tab_seg_bounds,
                "segments": tab_segments,
            },
            tab_selection={
                "selected_idx": subtype_result.selected_idx,
                "yellow_scores": subtype_result.yellow_scores,
                "blue_scores": getattr(subtype_result, "blue_scores", None),
                "brightness_scores": subtype_result.brightness_scores,
                "confidence": subtype_result.subtype_conf,
                "mode_used": subtype_result.mode_used,
            },
            geom_result=self.comp._geom_result,
            brightness=subtype_result.brightness_scores,
            slices=tab_segments,
        )

    # ------------------------------------------------------------
    # SUBTYPE DECISION
    # ------------------------------------------------------------
    def _decide_subtype(self, segments):
        result = ComparisonSubtypeResult()

        # ------------------------------------------------------------
        # 1. YELLOW DETECTION (BUFFS)
        # ------------------------------------------------------------
        yellow_scores = [score_yellow(seg) for seg in segments]
        result.yellow_scores = yellow_scores

        yellow_idx, yellow_conf = pick_best(yellow_scores)

        if yellow_conf >= 0.5:
            result.selected_idx = yellow_idx
            result.subtype = COMPARISON_SUBTYPES[yellow_idx]
            result.subtype_conf = yellow_conf
            result.blue_scores = [0.0] * len(segments)
            result.brightness_scores = [0.0] * len(segments)
            result.mode_used = "yellow"
            return result

        # ------------------------------------------------------------
        # 2. BLUE DETECTION (STATS)
        # ------------------------------------------------------------
        blue_scores = [score_blue(seg) for seg in segments]
        result.blue_scores = blue_scores

        blue_idx, blue_conf = pick_best(blue_scores)

        if blue_conf >= 0.5:
            result.selected_idx = blue_idx
            result.subtype = COMPARISON_SUBTYPES[blue_idx]
            result.subtype_conf = blue_conf
            result.brightness_scores = [0.0] * len(segments)
            result.mode_used = "blue"
            return result

        # ------------------------------------------------------------
        # 3. BRIGHTNESS FALLBACK (DETAILS vs LINEUP)
        # ------------------------------------------------------------
        brightness_scores = [sample_brightness_slice(seg) for seg in segments]
        result.brightness_scores = brightness_scores

        selected_idx = int(np.argmax(brightness_scores))
        result.selected_idx = selected_idx
        result.subtype = COMPARISON_SUBTYPES[selected_idx]

        # Confidence
        sorted_b = sorted(brightness_scores, reverse=True)
        result.subtype_conf = (
            (sorted_b[0] - sorted_b[1]) / sorted_b[0]
            if sorted_b[0] > 0 else 0.0
        )

        result.mode_used = "brightness"
        return result

    def _detect_subtype_v1(self, *, debug: bool) -> ComparisonGeometryResult | None:
        # 1. Grab geometry engine
        # geom_result = self.comp._geom_result
        regions = None # self.comp._regions
        if regions is None:
            return None

        # 2. Extract phases
        header_pr  = regions.get("header")
        tab_pr     = regions.get("tab_row")
        content_pr = regions.get("content")

        if not header_pr or not tab_pr or not content_pr:
            return None

        W = self.panel_bounds.width()

        # 3. Build segmentation bounds
        header_bounds = PanelBounds(0, header_pr.value, 0, W)

        tab_top, tab_bottom = tab_pr.value
        tab_bounds = PanelBounds(0, tab_top, 0, W)

        content_top, content_bottom = content_pr.value
        content_bounds = PanelBounds(0, content_top, 0, W)

        # 4. Slice tab row into segments
        
        try:
            # tab_row_bounds = detect_button_bounds_in_strip(tab_row_img)
            tab_row_bounds = tab_bounds # geom.tab_row_bounds
            tab_row_img = tab_pr # regions.get("tab_row")
            tab_segments, tab_seg_bounds = segment_tab_buttons(
                tab_row_img,
                tab_row_bounds,
                tabs=4
            )
        except Exception:
            return ComparisonGeometryResult.empty(
                # geometry=geom,
                # # debug_payload=None
            )
        # tab_row_img = self.img.crop(tab_bounds.as_tuple())
        # segments = slice_tab_row(tab_row_img)

        yellow_scores = [score_yellow(seg) for seg in tab_segments]
        selected_idx, yellow_conf = pick_best(yellow_scores)

        brightness_scores = None
        if yellow_conf < 0.5:
            brightness_scores = [sample_brightness_slice(seg) for seg in tab_segments]
            selected_idx = int(np.argmax(brightness_scores))

        comparison_subtype = self._decide_subtype(tab_segments)
        comparison_subtype.selected_idx = selected_idx

        brightness_sample = self.compute_brightness_sample(tab_segments)
        
        # 5. Subtype classification (yellow or brightness)
        subtype_result = self._decide_subtype(tab_segments)

        # 6. Build final result
        return ComparisonGeometryResult(
            comparison_subtype=subtype_result.subtype,
            segmentation={
                "header_bounds": header_bounds,
                "tab_row_bounds": tab_bounds,
                "content_bounds": content_bounds,
                "panel_bounds": self.panel_bounds,

                "seg_bounds": tab_seg_bounds,
                "segments": tab_segments
            },
            tab_selection={
                "selected_idx": selected_idx,
                "yellow_scores": yellow_scores,
                "brightness_scores": brightness_scores,
                "confidence": yellow_conf,
            },
            # tab_selection=subtype_result.selected_idx,
            geom_result=self._geom_result,
            brightness=subtype_result.brightness_scores,
            slices=tab_segments,
        )


    def _compute_geometry_v1(self, *, debug: bool) -> ComparisonGeometryResult | None:
        # 2. Define the PhaseSpec
        panel_top_phase = PhaseSpec(
            name="panel_top",
            direction="up",
            mode="first",
            threshold_ratio=0.35,
            suppress_thin=True,
            min_height=4,
            # after=portrait_top + 5,
        )
        PHASES_COMPARISON = [
            # PhaseSpec(
            #     name="header", 
            #     threshold_ratio=0.2,
            #     mode="first",
            #     cluster_type="line",
            #     after=90,
            #     # min_width=1, min_strength=0.08
            #     suppress_thin=False,
            #     min_height=1,
            # ),
            # PhaseSpec(name="tab_row", threshold_ratio=0.35, mode="first_next", min_width=6, min_strength=0.2),
            PhaseSpec(
                name="header",
                threshold_ratio=0.20,
                mode="first",
                cluster_type="line",

                # structural filters
                after=90,
                min_height=5,          # text is 2–4px tall
                # min_span_ratio=0.60,   # must span 60% of strip width
                min_strength=0.10,     # mailbox BG noise is weaker
            ),
            # PhaseSpec (
            #     name="tab_row",
            #     threshold_ratio=0.2,
            #     cluster_type='line',
            #     mode='first_next',
            #     min_width=4,
            #     min_strength=0.08,
            #     min_dist=20,
            #     max_dist=140,
            #     direction='down'
            # ),
            PhaseSpec(
                name="tab_row",
                threshold_ratio=0.20,
                mode="first_next",
                cluster_type="line",
                direction="down",

                # structural filters
                min_height=5,
                # min_span_ratio=0.60,
                min_strength=0.10,

                # spacing constraints
                min_dist=20,
                max_dist=140,
            ),
            # PhaseSpec(name="content", threshold_ratio=0.05, mode="first_last", min_width=1, min_strength=0.1),
            PhaseSpec(
                name="content",
                threshold_ratio=0.05,
                mode="first_last",
                cluster_type="line",

                # faint edges
                min_height=2,
                min_strength=0.05,
                # allow_faint=True,
            )
        ]
  
        try:
            # ------------------------------------------------------------
            # 1. Run the unified ComparisonGeometry engine
            # ------------------------------------------------------------
            comp = ComparisonGeometry(img=self.img, panel_bounds=self.panel_bounds, phases=PHASES_COMPARISON)
            geom_result = comp.compute(debug=debug)

            if geom_result is None:
                return None

            # ------------------------------------------------------------
            # 2. Extract geometry + segmentation + tab selection
            # ------------------------------------------------------------
            geom = geom_result.geom
            regions = geom_result.slices
            clean = comp._clean  # strip info

            seg = geom_result.segmentation
            segments = seg["segments"]
            seg_bounds = seg["seg_bounds"]
            tab_row_bounds = seg["tab_row_bounds"]

            tab_sel = geom_result.tab_selection
            selected_idx = tab_sel["selected_idx"]
            yellow_scores = tab_sel["yellow_scores"]
            brightness_scores = tab_sel.get("brightness_scores")

            comparison_subtype = geom_result.comparison_subtype
            brightness_sample = geom_result.brightness

            # ------------------------------------------------------------
            # 3. HEADER BOUNDS (horizontal from strip, vertical from geom)
            # ------------------------------------------------------------
            header_bounds = PanelBounds(
                left=clean.strip_left,
                right=clean.strip_right,
                top=geom.panel_top,
                bottom=geom.header_bottom,
            )

            # ------------------------------------------------------------
            # 4. Build final ComparisonGeometryResult
            # ------------------------------------------------------------
            result = ComparisonGeometryResult(
                comparison_subtype=comparison_subtype,
                segmentation={
                    "header_bounds": header_bounds,
                    "tab_row_bounds": tab_row_bounds,
                    "seg_bounds": seg_bounds,
                    "segments": segments,
                    "panel_bounds": PanelBounds(
                        left=clean.strip_left,
                        right=clean.strip_right,
                        top=geom.panel_top,
                        bottom=geom.panel_bottom,
                    )
                },
                tab_selection=tab_sel,
                geom_result=geom_result.raw_geom,
                brightness=brightness_sample,
                slices=regions
            )

            return result

        except Exception as e:
            print("Comparison geometry failed:", e)
            return ComparisonGeometryResult.empty(raw_geom=self._geom_result)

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


    # def _detect_geometry(self) -> Optional[GeometryResult]:

    #     content_slice = self.img
    #     clean = prepare_comparison_strip(content_slice)  

    #     geom_result = detect_geometry_raw(clean.strip, self.phases)
    #     if geom_result is None:
    #         return None
        
    #     geom = geom_result.geom
    #     if geom.panel_top is None or geom.panel_bottom is None:
    #         return None

    #     self._geom_result = geom_result
    #     self._geom = geom
    #     return geom_result

    # def _extract_regions(self, geom: Dict[str, Any]) -> Optional[Dict[str, Image.Image]]:
    #     return extract_regions(self.img, geom)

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
        # sample.segments = segments
        return sample


    def _decide_subtype_latest(self, segments):
        result = ComparisonSubtypeResult()

        # ------------------------------------------------------------
        # 1. YELLOW DETECTION (BUFFS)
        # ------------------------------------------------------------
        yellow_scores = []
        for seg in segments:
            arr = np.array(seg.convert("RGB"))
            hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

            yellow_mask = (
                (hsv[...,0] >= 20) &
                (hsv[...,0] <= 60) &
                (hsv[...,1] > 80)
            )
            yellow_scores.append(float(yellow_mask.mean()))

        result.yellow_scores = yellow_scores
        max_yellow = max(yellow_scores)
        yellow_idx = int(np.argmax(yellow_scores))

        if max_yellow >= 0.02:
            # BUFFS detected
            result.selected_idx = yellow_idx
            result.subtype = COMPARISON_SUBTYPES[yellow_idx]

            sorted_y = sorted(yellow_scores, reverse=True)
            result.subtype_conf = (
                (sorted_y[0] - sorted_y[1]) / sorted_y[0]
                if sorted_y[0] > 0 else 0.0
            )

            result.brightness_scores = [0.0] * len(segments)
            result.mode_used = "yellow"
            return result

        # ------------------------------------------------------------
        # 2. BLUE DETECTION (STATS)
        # ------------------------------------------------------------
        blue_scores = []
        for seg in segments:
            arr = np.array(seg.convert("RGB"))
            hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

            blue_mask = (
                (hsv[...,0] >= 100) &
                (hsv[...,0] <= 130) &
                (hsv[...,1] > 60)
            )
            blue_scores.append(float(blue_mask.mean()))

        result.blue_scores = blue_scores
        max_blue = max(blue_scores)
        blue_idx = int(np.argmax(blue_scores))

        if max_blue >= 0.02:
            # STATS detected
            result.selected_idx = blue_idx
            result.subtype = COMPARISON_SUBTYPES[blue_idx]

            sorted_b = sorted(blue_scores, reverse=True)
            result.subtype_conf = (
                (sorted_b[0] - sorted_b[1]) / sorted_b[0]
                if sorted_b[0] > 0 else 0.0
            )

            result.brightness_scores = [0.0] * len(segments)
            result.mode_used = "blue"
            return result

        # ------------------------------------------------------------
        # 3. BRIGHTNESS FALLBACK (DETAILS vs LINEUP)
        # ------------------------------------------------------------
        brightness_scores = [sample_brightness_slice(seg) for seg in segments]
        result.brightness_scores = brightness_scores

        selected_idx = int(np.argmax(brightness_scores))
        result.selected_idx = selected_idx
        result.subtype = COMPARISON_SUBTYPES[selected_idx]

        sorted_b = sorted(brightness_scores, reverse=True)
        result.subtype_conf = (
            (sorted_b[0] - sorted_b[1]) / sorted_b[0]
            if sorted_b[0] > 0 else 0.0
        )

        result.mode_used = "brightness"
        return result

    def _decide_subtype_v1(self, segments):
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
            PhaseSpec(name="top", threshold_ratio=0.15, mode="first"),
            PhaseSpec(name="bottom", threshold_ratio=0.15, mode="last"),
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
