# visions_geom/classifier/classify_by_geometry.py

import os
from typing import Any, Generator
from PIL import Image

from visions_geom.geometry.cleanup.comparison_cleanup import CleanStrip, prepare_comparison_panel
from visions_geom.pipeline.processing_context import ProcessingContext
from visions_geom.debug.draw.band_debug import save_band_debug
from visions_geom.debug.draw.horizontal_overlay import plot_horizontal_profile

from visions_geom.debug.helpers.emphasize_edges import emphasize_edges
from visions_geom.debug.helpers.mask_dark_pixels import mask_dark_pixels

from visions_geom.debug.profiles.vertical_profile import plot_vertical_profile


from visions_geom.geometry.horizontal_edges import (
    scan_horizontal_edges_in_panel,
    scan_horizontal_edges_partial
)
from visions_geom.geometry.layout_breaks import (
    detect_horizontal_breaks,
    detect_layout_breaks
)
# from visions_geom.geometry.legacy.panel_and_tabs import detect_geometry_raw, detect_panel_geometry_from_profile, extract_regions
from visions_geom.geometry.panel_bounds import PanelBounds
from visions_geom.geometry.tab_detector import detect_tab_row
from visions_geom.geometry.vertical_edges import (
    detect_divider_from_phase,
    detect_edges_global,
    detect_vertical_edges_global,
    compute_vertical_profile,
    determine_container_edges,
    determine_container_geometry,
    extract_panel_bounds
)


from dataclasses import dataclass, asdict

from visions_geom.pipeline.comparison_pipeline import ComparisonPipeline
from visions_geom.pipeline.generic_pipeline import GenericPipeline
from visions_geom.results.classification import ClassifyScreenshotResult
from visions_geom.results.comparison import ComparisonGeometryResult
from visions_geom.results.debug_info import DebugInfo
from visions_geom.results.parsed import ParsedScreenshotResult
from visions_geom.types.screen_type import ScreenType
# from web.routes.sse_manager import stream_with_final

@dataclass
class GeometryThresholds:
    panel_top: float = 0.6
    tab: float = 0.7
    bottom: float = 0.30

# ============================================================
#  SCREEN CLASSIFIER
# ============================================================
def classify_screen(
    ctx: ProcessingContext, screenshot: Image.Image
    ) -> Generator[str, Any, Any | ClassifyScreenshotResult]:

    yield ctx.evt("step_detect_edges")

    # container_bounds, divider = determine_container_edges(screenshot)
    container_geom = determine_container_geometry(screenshot)
    container_bounds = extract_panel_bounds(container_geom)
    divider = detect_divider_from_phase(
        container_geom.get_phase("container_vertical"),
        screenshot.width
    )

    yield ctx.evt("step_detect_shell")

    shell: ScreenType = classify_shell(screenshot, container_bounds, divider)

    result: ClassifyScreenshotResult = None

    match shell:
        case ScreenType.COMPARISON:
            yield ctx.evt("step_crop_content")           
            gen = handle_comparison_screen(ctx, screenshot, container_bounds)
            result = yield from ctx.stream.wrap(gen, f"classify_sub_{shell.name.lower()}")

        case _:
            result = handle_unknown_screen(ctx, screenshot)

    return result


# def handle_comparison_screen(ctx, screenshot, panel_bounds):
#     fw, fh = screenshot.size

#     # Crop using container_top
#     content_slice = screenshot.crop((
#         panel_bounds.left,
#         panel_bounds.top,
#         panel_bounds.right,
#         panel_bounds.bottom
#     ))

#     pipeline = ComparisonPipeline(ctx, content_slice)
#     result = yield from ctx.stream.wrap(pipeline.run())

#     geometry = result.geom.geometry

#     # Update panel bounds using geometry
#     panel_bounds.top = geometry.panel_top
#     panel_bounds.bottom = geometry.panel_bottom

#     result.geom.segmentation["panel_bounds"] = panel_bounds
#     return result

def handle_comparison_screen(ctx: ProcessingContext, screenshot: Image.Image, container_bounds: PanelBounds):
    fw, fh = screenshot.size
    container_slice = container_bounds.crop(screenshot)
    clean_strip = prepare_comparison_panel(container_slice)
    # return clean


    panel_bounds = clean_strip.bounds
    # Crop using container_bounds    
    # content_slice = container_bounds.crop(screenshot)
    content_slice = clean_strip.panel

    pipeline = ComparisonPipeline(ctx, content_slice, panel_bounds)
    
    gen = pipeline.run()
    result: ClassifyScreenshotResult = yield from ctx.stream.wrap(gen)
    # geometry = result.geom.geometry

    # panel_bounds.top = geometry.panel_top
    # panel_bounds.bottom = geometry.panel_bottom
    result.geom.segmentation["panel_bounds"] = panel_bounds
    return result

    # for event in ComparisonPipeline(
    #     ctx, img, ctx.comparison_phases, ctx.debug_pipeline
    # ).run():
    #     yield event
    # geom, ocr = ComparisonPipeline(img, phases, True).run()
    # parsed = ParsedScreenshotResult(
    #     screen_type=ScreenType.COMPARISON,
    #     subtype=geom.comparison_subtype.subtype,
    #     confidence=geom.final_conf,
    #     parsed_fields=None, # fields,
    #     debug = DebugInfo(
    #         geom=geom, #.build_persist_data(),
    #         ocr=ocr  # future
    #     )
    # )

    # return parsed


def handle_unknown_screen(ctx, img):
    
    return GenericPipeline(img, ctx.comparison_phases, True).run()
    # result = ComparisonPipeline(img, phases).run()
    # return asdict(result)


def classify_screenOld(
    screenshot,
    results_dir=None,
    fname=None,
    panel_top_thr=0.6,
    tab_thr=0.7,
    bottom_thr=0.30
):
    fw, fh = screenshot.size

    edges = detect_vertical_edges_global(screenshot)

    panel_bounds = PanelBounds(
        left=edges.left,
        right=edges.right,
        top=0,
        bottom=fh
    )

    shell = classify_shell(screenshot, edges, panel_bounds)

    classification_result = ComparisonGeometryResult(
        fname=fname,
        screen_type=shell
    )

    thresholds = GeometryThresholds(
        panel_top=panel_top_thr,
        tab=tab_thr,
        bottom=bottom_thr
    )

    if shell == "mailbox":
        return "mailbox", classification_result

    if shell == "comparison":
        content_slice = screenshot.crop((edges.left, 0, edges.right, fh))
        if results_dir:
            content_slice.save(os.path.join(results_dir, f"{fname}_content_slice.png"))

        pipeline = ComparisonPipeline(
            content_slice=content_slice,
            phases=thresholds,
            results_dir=results_dir,
            fname=fname
        )

        result = pipeline.run()

        classification_result.update({
            **result
            # "subtype": result.subtype,
            # "brightness": result.brightness,
            # "confidence": result.confidence,
            # "report": result.report_path,
            # "flag": result.flag,
            # "geometry": result.geometry,
            # "slices": result.slices,
        })

        return f"comparison_{result.subtype}", classification_result

    if shell == "battle_records":
        return "battle_records", classification_result

    return "unknown", classification_result

# ------------------------------------------------------------
# SHELL DETECTORS
# ------------------------------------------------------------

def looks_like_mailbox(img, divider, panel):
    return panel.left is not None and divider is None


def looks_like_comparison(img, divider, panel):
    return divider is not None


def looks_like_battle_records(img, divider, panel):
    tabs = detect_tab_row(img, panel)
    return (
        panel.left is None
        and divider is None
        and detect_tab_row(img, panel)
        and not looks_like_comparison(img, divider, panel)
    )

def classify_shell(screenshot, panel_bounds, divider):
    """
    Classify the screenshot into one of:
    - mailbox
    - comparison
    - battle_records
    - unknown
    """

    if looks_like_mailbox(screenshot, divider, panel_bounds):
        return ScreenType.MAILBOX

    if looks_like_comparison(screenshot, divider, panel_bounds):
        return ScreenType.COMPARISON

    if looks_like_battle_records(screenshot, divider, panel_bounds):
        return ScreenType.BATTLE_RECORDS

    return ScreenType.UNKNOWN


def stream_run(ctx, version_id=None, override_phases=None, assets_only=False):
    # 1. Assets-only mode (no geometry computation)
    if assets_only:
        stored_geom = load_geom_from_db(ctx.run_id, version_id or ctx.idx)
        return regen_assets(stored_geom)

    # 2. Initial run (no version_id, no override phases)
    if version_id is None and override_phases is None:
        phases = ctx.phases  # from run doc
        geom = compute_geometry(phases)
        save_to_samples(ctx.run_id, ctx.idx, geom)
        return generate_assets(geom)

    # 3. Override run (versioning)
    if override_phases is not None:
        phases = override_phases
        geom = compute_geometry(phases)
        version_id = save_to_versions(ctx.run_id, geom, phases)
        return generate_assets(geom)

    # 4. Replay a version (geometry already computed)
    if version_id is not None:
        stored_geom = load_version_geom(ctx.run_id, version_id)
        return regen_assets(stored_geom)
