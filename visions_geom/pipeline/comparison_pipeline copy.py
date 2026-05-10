# # visions_geom/classifier/comparison_pipeline.py

# from PIL import Image
# from typing import Any, Dict, Optional
# import cv2
# import numpy as np

# from tests.processing_context import ProcessingContext
# from visions_geom.debug.context import DebugContext
# from visions_geom.debug.draw.registry import generate_debug_assets
# from visions_geom.geometry.pipeline import run_ordered_threshold_pipeline
# from visions_geom.results.debug_info import DebugInfo
# from visions_geom.results.ocr import OCRResult
# from visions_geom.results.parsed import ParsedScreenshotResult

# from visions_geom.geometry.panel_and_tabs import detect_geometry_raw, extract_regions
# from visions_geom.geometry.phases import BrightnessSample, ComparisonSubtypeResult, PhaseSpec
# from visions_geom.geometry.tab_detector import (
#     detect_button_bounds_in_strip,
#     segment_tab_buttons,
# )

# from visions_geom.results.comparison import ComparisonGeometryResult
# from visions_geom.results.geometry import GeometryResult

# from visions_geom.classifier.comparison_subtype_utils import (
#     suppress_white_pixels,
#     boost_yellow_pixels,
#     sample_img_brightness,
# )
# from visions_geom.types.comparison_subtype import (
#     ComparisonSubtype,
#     COMPARISON_SUBTYPES,
# )
# from visions_geom.types.screen_type import ScreenType

# class ComparisonPipeline:
#     def __init__(self, img, phases, debug=False):
#         self.img = img
#         self.phases = phases
#         self.debug = debug

#         self._geom: Optional[Dict[str, Any]] = None
#         self._geom_result: Optional[GeometryResult] = None

#     # ------------------------------------------------------------
#     # STATIC: Rebuild ProcessingContext from Firestore run metadata
#     # ------------------------------------------------------------
#     @staticmethod
#     def build_ctx_from_run(run_meta):
#         return ProcessingContext(
#             panel_top_thr=run_meta.get("panel_top_thr", 0.55),
#             tab_thr=run_meta.get("tab_thr", 0.45),
#             bottom_thr=run_meta.get("bottom_thr", 0.50),
#             use_ocr_assist=run_meta.get("use_ocr_assist", False),
#             save_mode="none",
#             run_prefix="regen"
#         )

#     # ------------------------------------------------------------
#     # MAIN CLASSIFICATION PIPELINE
#     # ------------------------------------------------------------
#     # def run(self) -> tuple[ComparisonGeometryResult, OCRResult]:
#     def run(self) -> tuple[ParsedScreenshotResult, DebugInfo]:
#         geom = self.detect_geometry()
#         ocr = self.parse_content(geom)

#         result = ParsedScreenshotResult(
#             status='success or something, is this even needed?',
#             # subtype=geom.comparison_subtype.subtype,
#             # confidence=geom.final_conf,
#             # parsed_fields=None, # fields,
#         )
#         debug = DebugInfo(
#                 geom=geom, #.build_persist_data(),
#                 ocr=ocr  # future
#             )
        
#         return result, debug
    
#     def parse_content(self, geom):
#         # header = self.ocr_header(geom)
#         # content = self.ocr_content(geom)
#         # fields = self.parse_fields(header, content)

#         return OCRResult(
#             parsed_fields=None, # fields,
#         )

#     def detect_geometry(self) -> ComparisonGeometryResult:
#         # 1. Run geometry detection
#         geom = self._detect_geometry()

#         # Geometry failed
#         if geom is None:
#             if self.debug:
#                 fallback = self._fallback_content_locator()
#                 return ComparisonGeometryResult.empty(
#                     geometry=None,
#                     debug_payload=fallback
#                 )
#             return ComparisonGeometryResult.empty(geometry=None)

#         # 2. Extract slices (raw geometric crops)
#         regions = self._extract_regions(geom)
#         if regions is None:
#             return ComparisonGeometryResult.empty(geometry=geom)

#         tab_row_img = regions.get("tab_row")

#         # 3. Brightness sampling
#         sample = self._sample_brightness(tab_row_img)
#         if not sample.brightness:
#             # Brightness failed → return minimal result
#             return ComparisonGeometryResult(
#                 geometry=geom,
#                 brightness=None,
#                 comparison_subtype=None,
#                 stats=self._geom_result.stats if self._geom_result else None,
#                 phase_results=self._geom_result.phase_results if self._geom_result else [],
#                 geom_conf=self._geom_result.confidence if self._geom_result else 1.0,
#                 debug_payload=None,
#                 slices=regions
#             )

#         # 4. Subtype classification
#         comparison_subtype = self._decide_subtype(sample.segments)

#         geom_conf = self._geom_result.confidence if self._geom_result else 1.0
#         final_conf = min(comparison_subtype.subtype_conf, geom_conf)

#         # 5. Final structured result
#         result = ComparisonGeometryResult(
#             geometry=geom,
#             brightness=sample,
#             comparison_subtype=comparison_subtype,

#             # Extracted from GeometryResult
#             stats=self._geom_result.stats if self._geom_result else None,
#             phase_results=self._geom_result.phase_results if self._geom_result else [],
#             signal=self._geom_result.signal if self._geom_result else None,
#             geom_conf=geom_conf,

#             # Ephemeral slices for UI debug
#             slices=regions
#         )

#         # 6. Debug overlays
#         if self.debug:
#             debug_ctx = DebugContext(
#                 original_img=self.img,
#                 geometry=geom,
#                 geom_result=self._geom_result,
#                 tab_row_img=tab_row_img,
#                 brightness=sample,
#                 comparison_subtype=comparison_subtype,
#                 final_conf=final_conf,
#             )
#             result.debug_payload = generate_debug_assets(debug_ctx, ScreenType.COMPARISON)

#         return result


#     # ------------------------------------------------------------
#     # LIGHTWEIGHT REGENERATION PIPELINE
#     # ------------------------------------------------------------
#     def regenerate(self):
#         """
#         Re-runs geometry → segmentation → subtype WITHOUT saving anything.
#         Used by the regeneration endpoint.
#         """

#         geom = self._detect_geometry()
#         if geom is None:
#             return None

#         regions = self._extract_regions(geom)
#         if regions is None:
#             return None

#         tab_row_img = regions["tab_row"]

#         sample = self._sample_brightness(tab_row_img)
#         if not sample.brightness:
#             return None

#         subtype = self._decide_subtype(sample.segments)

#         geom_conf = self._geom_result.confidence if self._geom_result else 1.0
#         final_conf = min(subtype.subtype_conf, geom_conf)

#         return {
#             "geom": geom,
#             "regions": regions,
#             "tab_row_img": tab_row_img,
#             "sample": sample,
#             "subtype": subtype,
#             "final_conf": final_conf
#         }


#     # ------------------------------------------------------------
#     # GEOMETRY
#     # ------------------------------------------------------------
#     def _detect_geometry(self) -> Optional[Dict[str, Any]]:
#         geom_result = detect_geometry_raw(self.img, self.phases)
#         if geom_result is None:
#             return None

#         geom = geom_result.geom

#         if geom.get("panel_top") is None or geom.get("panel_bottom") is None:
#             return None

#         self._geom_result = geom_result
#         self._geom = geom
        
#         return geom


#     def _extract_regions(self, geom: Dict[str, Any]) -> Optional[Dict[str, Image.Image]]:
#         return extract_regions(self.img, geom)


#     # ------------------------------------------------------------
#     # BRIGHTNESS SAMPLING
#     # ------------------------------------------------------------
#     def _sample_brightness(self, segments, seg_bounds):
#         """
#         Compute brightness and boosted-yellow brightness for each tab segment.
#         Does NOT detect bounds or segmentation anymore.
#         """

#         try:
#             result = BrightnessSample(
#                 seg_bounds=seg_bounds,
#                 segments=segments,
#             )

#             for seg in segments:
#                 clean_seg = suppress_white_pixels(seg)
#                 boosted_seg = boost_yellow_pixels(clean_seg)

#                 result.clean_segments.append(clean_seg)
#                 result.boosted_segments.append(boosted_seg)
#                 result.brightness.append(sample_img_brightness(boosted_seg))

#             return result

#         except Exception as e:
#             return BrightnessSample(error=str(e))

#     # ------------------------------------------------------------
#     # SUBTYPE DECISION
#     # ------------------------------------------------------------
#     def _decide_subtype(self, segments):
#         result = ComparisonSubtypeResult()

#         # YELLOW SCORES
#         for seg in segments:
#             arr = np.array(seg.convert("RGB"))
#             hsv = cv2.cvtColor(arr, cv2.COLOR_RGB2HSV)

#             yellow_mask = (
#                 (hsv[...,0] >= 20) &
#                 (hsv[...,0] <= 60) &
#                 (hsv[...,1] > 80)
#             )
#             result.yellow_scores.append(yellow_mask.mean())

#         max_yellow = max(result.yellow_scores)

#         # PRIMARY MODE
#         if max_yellow >= 0.02:
#             result.selected_idx = int(np.argmax(result.yellow_scores))


#             result.subtype = COMPARISON_SUBTYPES[result.selected_idx]

#             sorted_y = sorted(result.yellow_scores, reverse=True)
#             result.subtype_conf = (
#                 (sorted_y[0] - sorted_y[1]) / sorted_y[0]
#                 if sorted_y[0] > 0 else 0.0
#             )

#             result.brightness_scores = [0.0] * 4
#             result.mode_used = "yellow"
#             return result

#         # FALLBACK MODE
#         for seg in segments:
#             clean_seg = suppress_white_pixels(seg)
#             boosted_seg = boost_yellow_pixels(clean_seg)
#             result.brightness_scores.append(sample_img_brightness(boosted_seg))

#         sub = result.brightness_scores[1:]
#         sub_idx = int(np.argmax(sub)) + 1
#         result.selected_idx = sub_idx if result.brightness_scores[sub_idx] > result.brightness_scores[0] else 0

#         result.subtype = COMPARISON_SUBTYPES[result.selected_idx]

#         sorted_b = sorted(result.brightness_scores, reverse=True)
#         result.subtype_conf = (
#             (sorted_b[0] - sorted_b[1]) / sorted_b[0]
#             if sorted_b[0] > 0 else 0.0
#         )

#         result.mode_used = "fallback"
#         return result

#     def _fallback_content_locator(self):
#         import numpy as np
#         from PIL import Image, ImageDraw

#         img = self.img
#         arr = np.array(img.convert("L"))

#         # 1. Vertical projection
#         projection = arr.mean(axis=0)
#         proj_norm = (projection - projection.min()) / (projection.ptp() + 1e-6)

#         # 2. Use existing threshold pipeline
#         phases = [
#             PhaseSpec(name="top", threshold=0.15, mode="first"),
#             PhaseSpec(name="bottom", threshold=0.15, mode="last"),
#         ]

#         geom_result = run_ordered_threshold_pipeline(proj_norm, phases)

#         top = geom_result.geom.get("top")
#         bottom = geom_result.geom.get("bottom")

#         # 3. Draw overlay
#         overlay = img.copy()
#         draw = ImageDraw.Draw(overlay)
#         if top is not None and bottom is not None:
#             draw.rectangle([top, 0, bottom, img.height], outline="red", width=4)

#         # 4. Projection graph
#         proj_img = Image.new("RGB", (len(proj_norm), 100), "white")
#         proj_draw = ImageDraw.Draw(proj_img)
#         for x, v in enumerate(proj_norm):
#             y = int((1 - v) * 100)
#             proj_draw.line([(x, 100), (x, y)], fill="blue")

#         # 5. Cropped content
#         cropped = None
#         if top is not None and bottom is not None:
#             cropped = img.crop((top, 0, bottom, img.height))

#         return {
#             "fallback_overlay": overlay,
#             "fallback_projection": proj_img,
#             "fallback_cropped": cropped,
#             "fallback_top": top,
#             "fallback_bottom": bottom,
#             "fallback_signal": proj_norm.tolist(),
#             "fallback_phase_scores": geom_result.phase_scores,
#         }

    
