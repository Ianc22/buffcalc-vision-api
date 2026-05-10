# # visions_geom/geometry/panel_and_tabs.py

# from PIL import Image
# from visions_geom.geometry.signal import vertical_signal
# from visions_geom.geometry.pipeline import run_ordered_threshold_pipeline
# from visions_geom.geometry.phases import PhaseSpec
# from visions_geom.results.geometry import GeometryResult, ImageGeometry

# def detect_geometry_raw(img, phases: list[PhaseSpec]) -> GeometryResult:
#     signal = vertical_signal(img)
#     return run_ordered_threshold_pipeline(signal, phases)

# def extract_regions(image: Image.Image, geom: ImageGeometry):
#     try:
#         panel_top = header_top = geom.panel_top
#         # header_top, header_bottom = geom.header
#         header_bottom = geom.header_bottom
#         # header_bottom = geom.header_bottom
#         if geom.tab_row:
#             tab_top, tab_bottom = geom.tab_row
#         else:
#             tab_top = header_bottom
#             tab_bottom = header_bottom + 60

#         panel_bottom = geom.panel_bottom
#     except Exception as e:
#         raise ValueError(f"Invalid geometry structure: {geom.to_dict()}") from e

#     w, h = image.size

#     return {
#         "panel": image.crop((0, panel_top, w, panel_bottom)),
#         "header": image.crop((0, header_top, w, header_bottom)),
#         "tab_row": image.crop((0, tab_top, w, tab_bottom)),
#         "content": image.crop((0, tab_bottom, w, panel_bottom)),
#     }
