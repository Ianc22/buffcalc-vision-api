# visions_geom/geometry/panel_bounds.py

BASE_H = 718  # your phone’s working height
BASE_PANEL_WIDTH = 1218  # from your phone baseline

from dataclasses import dataclass
from PIL import Image

from visions_geom.geometry.bounds import Bounds
from visions_geom.results.geometry import PhaseResult

@dataclass
class PanelBounds:
    top: int
    left: int
    right: int
    bottom: int

    def as_tuple(self):
        return self.left, self.top, self.right, self.bottom

    def width(self) -> int:
        return self.right - self.left

    def height(self) -> int:
        return self.bottom - self.top
    
    def crop(self, img) -> Image.Image:
        return img.crop(self.as_tuple())
    
    # def normalize_slice(slice_img: Image.Image):
    #     W, H = slice_img.size
    #     scale = H / BASE_H

    #     normalized = slice_img.resize(
    #         (int(W / scale), BASE_H),
    #         Image.LANCZOS
    #     )

    #     return normalized

    def normalize_slice(self, slice_img: Image.Image, panel_bounds = None):
        
        # panel_slice.size
        # (1218, 738)
        W, H = slice_img.size

        panel_width = self.right - self.left
        scale = panel_width / BASE_PANEL_WIDTH

        new_width = BASE_PANEL_WIDTH
        new_height = int(H / scale)

        return slice_img.resize((new_width, new_height), Image.LANCZOS)

    def scale_phase_results_back(
        self,
        phase_results: list[PhaseResult],
        *,
        strip_left: int,
    ) -> list[PhaseResult]:
        """
        Convert bounds from right-strip coordinates back into normalized panel coordinates.
        Vertical coordinates are unchanged; horizontal coordinates are offset by strip_left.
        """
        scaled = []

        for pr in phase_results:
            # Copy the PhaseResult
            new_pr = PhaseResult(
                name=pr.name,
                value=pr.value,
                score=pr.score,
                axis=pr.axis,
            )

            # Scale main bounds
            if pr.bounds:
                b = pr.bounds
                new_pr.bounds = Bounds(
                    left=b.left + strip_left,
                    right=b.right + strip_left,
                    top=b.top,
                    bottom=b.bottom,
                )

            # Scale range bounds (if any)
            if pr.range_bounds:
                new_pr.range_bounds = []
                for rb in pr.range_bounds:
                    new_pr.range_bounds.append(
                        Bounds(
                            left=rb.left + strip_left,
                            right=rb.right + strip_left,
                            top=rb.top,
                            bottom=rb.bottom,
                        )
                    )

            scaled.append(new_pr)

        return scaled

    
    # def scale_geometry_back(self, geom, normalized: Image.Image, original: Image.Image):
    #     scale = original.height / normalized.height

    #     geom.panel_top = int(geom.panel_top * scale)
    #     geom.panel_bottom = int(geom.panel_bottom * scale)
    #     geom.header = int(geom.header * scale)
    #     geom.tab_row = tuple(int(v * scale) for v in geom.tab_row)
    #     geom.content = tuple(int(v * scale) for v in geom.content)

    #     return geom
   
def make_temp_bounds(left_edge, right_edge, img_height, margin=0):
    """
    Simple fallback bounds: full-height content column.
    Useful when horizontal scan fails.
    """
    if left_edge is None or right_edge is None:
        return None

    return PanelBounds(
        top=margin,
        left=left_edge,
        right=right_edge,
        bottom=img_height - margin
    )

@dataclass
class VerticalEdges:
    left: int | None
    right: int | None
    divider: int | None = None

# Old school
# def detect_content_panel_without_anchor(img, debug_mode=False, results_dir=None, fname=None):
#     vertical = detect_vertical_edges_global(img)

#     if vertical.left is None or vertical.right is None:
#         return None

#     wedge_bounds = make_temp_bounds(vertical.left, vertical.right, img.height)

#     clusters, scan_left, scan_right = detect_horizontal_edges_in_wedge(img, wedge_bounds)

#     if not clusters:
#         return wedge_bounds  # fallback: full height

#     if debug_mode and results_dir and fname:
#         debug_img = img.copy()
#         overlay = draw_wedge_overlay(debug_img, wedge_bounds, clusters, scan_left, scan_right)
#         overlay.save(Path(results_dir) / f"{fname}_wedge_overlay.png")

#     top = wedge_bounds.top + min(clusters[0])
#     bottom = wedge_bounds.top + max(clusters[-1])

#     return PanelBounds(
#         top=top,
#         left=vertical.left,
#         right=vertical.right,
#         bottom=bottom
#     )


from dataclasses import dataclass
@dataclass
class VerticalEdges:
    left: int | None
    right: int | None
    divider: int | None = None

@dataclass
class TabStripGeometry:
    tab_strip_bounds: tuple
    sampling_band_bounds: tuple
    tab_segments_bounds: list
    full_strip: object  # PIL Image
    sampling_band: object  # PIL Image
    tab_segments: list  # list of PIL Images

@dataclass
class ComparisonRegions:
    header_bounds: tuple
    tab_strip_bounds: tuple
    panel_bounds: tuple
    header: object
    tab_strip: object
    panel: object
    
