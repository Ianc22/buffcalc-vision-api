# visions_geom/geometry/cleanup/comparison_cleanup.py

from dataclasses import dataclass
from typing import Dict, Optional
from PIL import Image
import numpy as np

from visions_geom.geometry.bounds import Bounds
from visions_geom.geometry.cleanup.suppressors import suppress_ribbon_trio
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.phase_offset import Offset
from visions_geom.geometry.signal import horizontal_signal, scan_region, vertical_signal
from visions_geom.geometry.pipeline import OrderedThresholdPipeline
from visions_geom.geometry.phases import PhaseSpec
# from visions_geom.geometry.vertical_edges import detect_vertical_edges_global
from visions_geom.results.geometry import GeometryResult, ImageGeometry

# from visions_geom.geometry.scan import scan_region
# from visions_geom.geometry.suppress import suppress_ribbon_trio
# from visions_geom.geometry.edges import detect_vertical_edges_global

@dataclass
class CleanStrip:
    panel: Image.Image
    bounds: PanelBounds




# def detect_geometry_raw(
#         img: Image.Image,
#         phases,
#         offset: Optional[Offset] = None
#     ) -> GeometryResult:
#     """
#     Pure geometry detection.
#     Expects a CLEAN vertical strip (no ribbon, no portrait, no decorative line).
#     """
#     # signal = vertical_signal(img)
#     pipeline = OrderedThresholdPipeline(img, phases, offset)
#     return pipeline.run()

def crop_portrait_detection_region(content_slice):
    W, H = content_slice.size
    region_top = 0
    region_bottom = int(H * 0.115)
    region_left = int(W * 0.70)
    region_right = W
    return content_slice.crop((region_left, region_top, region_right, region_bottom)), region_left

def crop_panel_bottom_detection_region(content_slice):
    W, H = content_slice.size
    region_top = (H * 0.70)
    region_bottom = H
    region_left = 0
    region_right = W
    return content_slice.crop((region_left, region_top, region_right, region_bottom)), region_top

def detect_panel_top_from_portrait_x(content_slice, portrait_x):
    W, H = content_slice.size

    region = content_slice.crop((portrait_x, 0, W, int(H * 0.1)))
    
    signal = vertical_signal(region)

    # 2. Define the PhaseSpec
    panel_top_phase = PhaseSpec(
        name="panel_top",
        direction="up",
        mode="first",
        threshold_ratio=0.35,
        suppress_thin=True,
        min_height=4,
        after=4
    )

    # 3. Run the pipeline
    pipeline = OrderedThresholdPipeline(region, [panel_top_phase])
    result = pipeline.run()

    data = result.geom.data if result.geom.data and result.geom else None
    panel_top = data["panel_top"] or None

    return panel_top


def detect_panel_top_using_top_corner_slice(content_slice, portrait_x):
    W, H = content_slice.size

    region = content_slice.crop((portrait_x, 0, W, int(H * 0.1)))
    
    signal = vertical_signal(region)

    # 2. Define the PhaseSpec
    panel_top_phase = PhaseSpec(
        name="panel_top",
        direction="up",
        mode="first",
        threshold_ratio=0.35,
        suppress_thin=True,
        min_height=4,
        after=4
    )

    # 3. Run the pipeline
    pipeline = OrderedThresholdPipeline(region, [panel_top_phase])
    result = pipeline.run()
    # result = run_ordered_threshold_pipeline(signal, [panel_top_phase])
    data = result.geom.data if result.geom.data and result.geom else None
    panel_top = data["panel_top"] or None

    return panel_top

def detect_panel_top(content_slice):
    W, H = content_slice.size

    region = content_slice.crop((0, 0, W, 30))
    
    # signal = vertical_signal(region)

   
    # 2. Define the PhaseSpec
    panel_top_phase = PhaseSpec(
        name="panel_top",
        direction="down",
        mode="first",
        threshold_ratio=0.35,
        suppress_thin=True,
        min_height=8,
        # after=4
    )

    region = content_slice.crop((0, 0, W, 30))
    pipeline = OrderedThresholdPipeline(region, [panel_top_phase])

    # 3. Run the pipeline
    result = pipeline.run()
    # data = result.geom.data if result.geom.data and result.geom else None
    data = result.phase_results[0] if result.phase_results else None
    return data

def detect_panel_top_using_portrait_crop(
    content_slice: Image.Image,
    # portrait_right,
    # portrait_top
    ):
    W, H = content_slice.size

    # 1. Extract a narrow vertical slice at portrait boundary
    # col_img = content_slice.crop((portrait_right - 1, 0, portrait_right + 2, H))
    col_img = crop_portrait_detection_region(content_slice)

    signal = vertical_signal(col_img[0])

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

    # 3. Run the pipeline
    pipeline = OrderedThresholdPipeline(col_img[0], [panel_top_phase])
    result = pipeline.run()
    # result = run_ordered_threshold_pipeline(signal, [panel_top_phase])
    clusters = result["panel_top"]

    if not clusters:
        return None

    return clusters[0][0]

def detect_panel_bottom(content_slice):
    # region, offset = crop_panel_bottom_detection_region(content_slice)
    # offset = 0
    # bottom_margin = 0

    region = content_slice
    

    signal = vertical_signal(region)

    # 2. Define the PhaseSpec
    panel_bottom_phase = PhaseSpec(
        name="panel_bottom",
        direction="up",
        mode="first",
        threshold_ratio=0.1,
        suppress_thin=False,
        # min_height=1,
    )
    
    # 3. Run the pipeline
    result = run_ordered_threshold_pipeline(signal, [panel_bottom_phase])
    data = result.geom.data if result.geom.data and result.geom else None
    # panel_bottom_bounds: Bounds = data["panel_bottom_bounds"] if data["panel_bottom_bounds"] is not None else None

    # # panel_bottom = offset + panel_bottom_bounds.bottom + bottom_margin
    # panel_bottom = panel_bottom_bounds.bottom

    # return panel_bottom #836

    # panel_bottom = data["panel_bottom"] # 833 -> pixel perfect

    return data

    # bottom edges of bottom row of text: 817 -> threshold_ratio=0.35

    # panel_bottom = 833 - bottom panel_bottom edge -> threshold_ratio=0.1
    # panel_bottom_bounds = (
    #     bottom = 836
    #     left = 0
    #     right = 860
    #     top = 830
    # )

def detect_portrait_right_edge(content_slice: Image.Image) -> int:
    region, offset = crop_portrait_detection_region(content_slice)
    W, H = region.size

    signal = horizontal_signal(region)

    # 2. Define the PhaseSpec
    portrait_right_edge_phase = PhaseSpec(
        name="right_portrait_right_side",
        direction="left",
        mode="first",
        threshold_ratio=0.35,
        suppress_thin=True,
        min_height=4,
        before=341,
    )


    # 3. Run the pipeline
    pipeline = OrderedThresholdPipeline(region, [portrait_right_edge_phase])
    result = pipeline.run()

    data = result.geom.data if result.geom.data and result.geom else None
    portrait_bounds = data["right_portrait_right_side_bounds"]
    portrait_right = None
    if portrait_bounds:
        portrait_right = offset + portrait_bounds.right

    return portrait_right



def prepare_comparison_panel(container_slice: Image.Image) -> CleanStrip:
    """
    Prepares a CLEAN comparison panel for geometry detection. Detect comparison panel top, which is below container top.
    """


    # container_top_geom = detect_container_top(screenshot, vertical_edges)

    # container_top = container_top_geom["container_top"]
    # # 3. Initialize panel bounds
    # panel_bounds = PanelBounds(
    #     left=vertical_edges.left,
    #     right=vertical_edges.right,
    #     top=container_top,
    #     bottom= H # refined later by geometry
    # )

    # container_slice = panel_bounds.crop(screenshot)
    # panel_bounds.bottom = clean.panel_bounds.bottom # .panel_bottom
    W, H = container_slice.size

    # 1. Detect portrait boundary
    # portrait_right = detect_portrait_right_edge(content_slice)
    

    # right_strip =  content_slice.crop((portrait_right, 0, W, H))

    # 2. Detect panel_top using top-region horizontal scan
    panel_top_geom = detect_panel_top(container_slice)
    # panel_top2 = detect_panel_top_using_portrait_crop(content_slice)

    # panel_top = panel_top_geom["panel_top"] or None
    panel_top = panel_top_geom.value
    # right_strip_panel_top =  content_slice.crop((portrait_right, panel_top, W, H - panel_top))

    # # 3. Detect panel_bottom scanning from bottom with low threshold
    # panel_bottom_data = detect_panel_bottom(container_slice) # + 50
    
    # panel_bottom_bounds: Bounds = panel_bottom_data["panel_bottom_bounds"] # 833 -> pixel perfect

    # left, upper, right, lower
    panel_bounds = PanelBounds(
        left=0,
        top=panel_top or 15,
        right=W,
        bottom=H,

    )
    
    # panel_slice = panel_bounds.crop(container_slice)
    panel_slice = panel_bounds.normalize_slice(panel_bounds.crop(container_slice))
    
    return CleanStrip(
        panel=panel_slice,
        bounds=panel_bounds
    )
 

def extract_regions(
        full_img: Image.Image,
        geom: ImageGeometry,
        panel_bounds: PanelBounds,
    ) -> dict:
    """
    Extracts panel, header, tab row, and content regions
    using vertical geometry + horizontal strip bounds.
    """

    panel_left  = panel_bounds.left
    panel_right = panel_bounds.right

    panel_top    = geom.panel_top
    header_top   = panel_top
    header_bottom = geom.header_bottom

    if geom.tab_row:
        tab_top, tab_bottom = geom.tab_row
    else:
        tab_top = header_bottom
        tab_bottom = header_bottom + 60

    content_top    = tab_bottom
    content_bottom = geom.panel_bottom

    return {
        "panel": full_img.crop((panel_left, panel_top, panel_right, content_bottom)),
        "header": full_img.crop((panel_left, header_top, panel_right, header_bottom)),
        "tab_row": full_img.crop((panel_left, tab_top, panel_right, tab_bottom)),
        "content": full_img.crop((panel_left, content_top, panel_right, content_bottom)),
    }


# def extract_regions(image: Image.Image, geom: ImageGeometry):
#     """
#     Extracts panel, header, tab row, and content regions
#     from the FULL cleaned screenshot using geometry.
#     """
#     try:
#         panel_top = geom.panel_top
#         header_top = panel_top
#         header_bottom = geom.header_bottom

#         if geom.tab_row:
#             tab_top, tab_bottom = geom.tab_row
#         else:
#             # fallback if tab row missing
#             tab_top = header_bottom
#             tab_bottom = header_bottom + 60

#         panel_bottom = geom.panel_bottom

#     except Exception as e:
#         raise ValueError(f"Invalid geometry structure: {geom.to_dict()}") from e

#     w, h = image.size

#     return {
#         "panel":   image.crop((0, panel_top, w, panel_bottom)),
#         "header":  image.crop((0, header_top, w, header_bottom)),
#         "tab_row": image.crop((0, tab_top, w, tab_bottom)),
#         "content": image.crop((0, tab_bottom, w, panel_bottom)),
#     }



# WIP DELETE


# def detect_portrait_right_edge_v3(content_slice: Image.Image) -> int:
#     """
#     Detects the rightmost x-coordinate of the portrait/hero column
#     INSIDE the content_slice (already cropped by vertical edges).
#     """

#     W, H = content_slice.size
  
#     gray = np.array(content_slice.convert("L"), dtype=float)

#     # Vertical gradient
#     grad = np.abs(np.diff(gray, axis=1)).mean(axis=0)
#     grad = np.array(grad, dtype=float)

#     # Normalize + smooth
#     gmin, gmax = grad.min(), grad.max()
#     grad = (grad - gmin) / (gmax - gmin + 1e-6)
#     grad = np.convolve(grad, np.ones(9) / 9, mode="same")

#     # Scan RIGHT → LEFT, skip last 15px (tab divider + inner panel)
#     scan_end = W - 15
#     scan_start = max(0, scan_end - int(W * 0.40))
#     window = grad[scan_start:scan_end]

#     threshold = window.mean() + window.std() * 1.0
#     strong = np.where(window > threshold)[0]

#     if len(strong) == 0:
#         return int(W * 0.25)

#     # First strong edge from the RIGHT
#     local_idx = strong[-1]
#     portrait_right = scan_start + local_idx

#     return portrait_right + 2

# def detect_panel_top_from_top_region(content_slice: Image.Image) -> int:
#     """
#     Detects panel_top by scanning only the top ~20% of the content slice.
#     """

#     W, H = content_slice.size
#     top_h = int(H * 0.20)

#     region = content_slice.crop((0, 0, W, top_h))
#     gray = np.array(region.convert("L"), dtype=float)

#     grad_y = np.abs(np.diff(gray, axis=0)).mean(axis=1)
#     grad_y = np.array(grad_y, dtype=float)

#     gmin, gmax = grad_y.min(), grad_y.max()
#     grad_y = (grad_y - gmin) / (gmax - gmin + 1e-6)
#     grad_y = np.convolve(grad_y, np.ones(7) / 7, mode="same")

#     threshold = grad_y.mean() + grad_y.std() * 1.0
#     strong = np.where(grad_y > threshold)[0]

#     if len(strong) == 0:
#         return int(H * 0.05)

#     # Group into clusters
#     clusters = []
#     current = [strong[0]]

#     for y in strong[1:]:
#         if y == current[-1] + 1:
#             current.append(y)
#         else:
#             clusters.append(current)
#             current = [y]
#     clusters.append(current)

#     # panel_top = last pixel of cluster[1]
#     if len(clusters) >= 2:
#         return int(clusters[1][-1])

#     return int(clusters[-1][-1])
