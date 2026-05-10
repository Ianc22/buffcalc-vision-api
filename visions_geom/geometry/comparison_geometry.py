# visions_geom/geometry/comparison_geometry.py

from PIL import Image
from typing import List, Optional, Dict

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.cleanup.comparison_cleanup import (
    prepare_comparison_panel,
    # detect_geometry_raw,
    extract_regions,
)
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.phase_offset import Offset
from visions_geom.geometry.phases import PhaseSpec
from visions_geom.geometry.pipeline import OrderedThresholdPipeline
from visions_geom.results.geometry import GeometryResult, ImageGeometry

BASE_H = 718  # your phone’s working height

# def normalize_slice(slice_img: Image.Image):
#     W, H = slice_img.size
#     scale = H / BASE_H

#     normalized = slice_img.resize(
#         (int(W / scale), BASE_H),
#         Image.LANCZOS
#     )

#     return normalized


# def scale_geometry_back(geom, normalized: Image.Image, original: Image.Image):
#     scale = original.height / normalized.height

#     geom.panel_top = int(geom.panel_top * scale)
#     geom.panel_bottom = int(geom.panel_bottom * scale)
#     geom.header = int(geom.header * scale)
#     geom.tab_row = tuple(int(v * scale) for v in geom.tab_row)
#     geom.content = tuple(int(v * scale) for v in geom.content)

#     return geom

# class ComparisonGeometryV1:
#     def __init__(self, img: Image.Image, panel_bounds: PanelBounds, phases: List[PhaseSpec]):
#         self.img = img
#         self.panel_bounds = panel_bounds
#         self.phases = phases

#         self._geom_result: Optional[GeometryResult] = None
#         self._geom: Optional[ImageGeometry] = None
#         self._regions: Optional[Dict[str, Image.Image]] = None

#     # ------------------------------------------------------------
#     # PUBLIC API
#     # ------------------------------------------------------------
#     def compute(self, debug: bool = False):
#         geom_result = self._detect_geometry(debug)
#         if geom_result is None:
#             return None

#         regions = self._extract_regions(geom_result.geom)
#         if regions is None:
#             return None

#         self._regions = regions
#         return {
#             "geometry": geom_result,
#             "regions": regions,
#         }

#     # ------------------------------------------------------------
#     # INTERNAL STEPS
#     # ------------------------------------------------------------
#     def _detect_geometry(self, debug: bool = False) -> Optional[GeometryResult]:
#         """
#         1. Prepare clean strip (cleanup)
#         2. Run geometry phases on strip
#         3. Store geometry
#         """
#         # container_panel_bounds = self.clean_strip.panel_bounds
#         # container_slice = container_panel_bounds.crop(self.img)
#         panel_slice = self.img
        
#         # W, H = container_slice.size
#         # clean1 = prepare_comparison_strip(container_slice)

#         normalized = self.panel_bounds.normalize_slice(panel_slice)
#         # # 1. Normalize slice height
#         # normalized = normalize_slice(self.img)

#         # # 2. Cleanup (portrait, ribbons, decorative lines)
#         # clean = prepare_comparison_strip(normalized)
#         # content_panel = clean.strip

#         # # # 3. Detect portrait_right
#         # # portrait_right = detect_portrait_right_edge(clean.strip)
#         # portrait_right = content_panel.width - clean.portrait_offset

#         # 4. Crop right strip
#         W, H = normalized.size

#         # #phone - sans mailbox
#         # (1218, 725)
#         # #phone - mailbox
#         # (1218, 738)

#         right_margin = W - int(W * 0.008)
#         right_offset = W - int(W * 0.0213)
#         # right_offset = (self.panel_bounds.width() * 1)
#         # left, upper, right, and lower
#         right_strip = normalized.crop((
#             right_offset,
#             0,
#             right_margin,
#             H,
#             # self.panel_bounds.width(),
#             # self.panel_bounds.height(),
#         ))

#         # 5. Run geometry phases
#         # Geometry: run 3-phase structural walk
#         # geom_result_raw = detect_geometry_raw(panel_slice, self.phases)
#         # geom_result_normalized = detect_geometry_raw(normalized, self.phases)
        
#         geom_result = detect_geometry_raw(right_strip, self.phases)

#          # 6. Scale geometry back to original coordinates
#         scaled_geom = self.panel_bounds.scale_geometry_back(geom_result.geom, normalized)

#         # return ClassifyScreenshotResult(geom=scaled_geom)


#         if geom_result is None:
#             return None
#         right_strip.size
#         geom = geom_result.geom

#         data = geom.data



#         # geom_data = geom.data
#         # header_bottom = geom_data["header"]
#         # header = normalized.crop((0, 0, self.width(), header_bottom))
#         # header.show()

#         # tabs_top, tabs_bottom = geom_data["tab_row"]
#         # tab_row = normalized.crop((0, tabs_top, self.width(), tabs_bottom))
#         # tab_row.show()

#         # content_top, content_bottom = geom_data["content"]
#         # content = normalized.crop((0, content_top, self.width(), content_bottom))
#         # content.show()



#         header_bounds = data["header_bounds"]
#         test_header_bounds = self.panel_bounds.crop((
#             0,
#             header_bounds.top,
#             self.panel_bounds.width(),
#             header_bounds.bottom,
#         ))

#         header = data["header"]
#         header_crop = self.panel_bounds.crop((
#             0,
#             0,
#             self.panel_bounds.width(),
#             header,
#         ))
        
#         tab_row_bounds = data["tab_row_bounds"]
#         tab_row_top, tab_row_bottom = data["tab_row"]
#         tab_row_crop = self.panel_bounds.crop((
#             0,
#             tab_row_top,
#             self.panel_bounds.width(),
#             tab_row_bottom,
#         ))

#         content_panel_bounds = data["content_bounds"]
#         # content_panel_crop = content_panel.crop((
#         #     0,
#         #     content_panel_bounds.top,
#         #     content_panel.width,
#         #     content_panel_bottom,
#         # ))
#         content_panel_top, content_panel_bottom = data["content"]
#         content_panel_crop = self.panel_bounds.crop((
#             0,
#             content_panel_top,
#             self.panel_bounds.width(),
#             content_panel_bottom,
#             # content_panel_bounds.bottom,
#         ))


#         # Must have panel_top and panel_bottom
#         # if geom.data.tab_row is None or geom.panel_bottom is None:
#         #     return None

#         # Store for later
#         self._geom_result = geom_result
#         self._geom = scaled_geom # geom
#         # self._clean = container_slice # clean  # store strip info for horizontal bounds

#         return geom_result

#     def _extract_regions(self, geom: ImageGeometry) -> Optional[Dict[str, Image.Image]]:
#         """
#         Extract header, tab row, content using vertical geometry + strip horizontal bounds.
#         """
#         if not hasattr(self, "_clean"):
#             return None

#         return extract_regions(self.img, geom, self.panel_bounds)


class ComparisonGeometry:
    def __init__(self, img: Image.Image, panel_bounds: PanelBounds, phases: List[PhaseSpec]):
        self.img = img
        self.panel_bounds = panel_bounds
        self.phases = phases

        self._geom_result: Optional[GeometryResult] = None
        # self._regions: Optional[Dict[str, Image.Image]] = None

    # ------------------------------------------------------------
    # PUBLIC API
    # ------------------------------------------------------------
    def compute(self, debug: bool = False):
        # geom_result = 
        return self._detect_geometry(debug)
        # if geom_result is None:
        #     return None

        # regions = self._extract_regions(geom_result)
        # if regions is None:
        #     return None

        # self._regions = regions
        # return {
        #     "geometry": geom_result,
        #     "regions": regions,
        # }

    # ------------------------------------------------------------
    # INTERNAL STEPS
    # ------------------------------------------------------------
    def _detect_geometry(self, debug: bool = False) -> Optional[GeometryResult]:
        """
        1. Crop right strip
        2. Run ordered threshold pipeline
        3. Store
        """

        normalized = self.img
        W, H = normalized.size

        # 1. Crop right strip
        right_margin = W - int(W * 0.008)
        right_offset = W - int(W * 0.0213)

        # crop(left, upper, right, lower)
        # right_strip = normalized.crop((right_offset, 0, right_margin, H))

   
        # 2. Run geometry phases
        # offset = Offset(left=right_offset, right=W - right_margin)
        # pipeline = OrderedThresholdPipeline(right_strip, self.phases, offset=offset)
        scan_bounds = Bounds(
            left=right_offset,
            top=0,
            right=right_margin,
            bottom=H,

        )
        pipeline = OrderedThresholdPipeline(normalized, self.phases, scan_bounds=scan_bounds)

        geom_result = pipeline.run()
        if geom_result is None:
            return None

        # 3. Store
        self._geom_result = geom_result

        return geom_result

    # ------------------------------------------------------------
    # REGION EXTRACTION
    # ------------------------------------------------------------
    def _extract_regions(self, geom_result: GeometryResult) -> Optional[Dict[str, Image.Image]]:
        regions = {}
        W = self.panel_bounds.width()

        def get(name):
            for r in geom_result.phase_results:
                if r.name == name:
                    return r
            return None

        header = get("header")
        tab_row = get("tab_row")
        content = get("content")

        if not header or not tab_row or not content:
            return None

        # HEADER
        if header.range_bounds:
            # region above header line
            regions["header"] = header.range_bounds[0].crop(self.img)

        # TAB ROW
        if tab_row.range_bounds:
            regions["tab_row"] = tab_row.range_bounds[0].crop(self.img)

        # CONTENT
        if content.range_bounds:
            regions["content"] = content.range_bounds[0].crop(self.img)

        return regions
