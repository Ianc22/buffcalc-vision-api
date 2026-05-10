# visions_geom/debug/regenerate.py

from visions_geom.debug.context import DebugContext
# from visions_geom.debug.assets import generate_debug_assets
from visions_geom.debug.draw.registry import generate_debug_assets
from visions_geom.pipeline.comparison_pipeline import ComparisonPipeline
# from visions_geom.geometry.pipeline import ComparisonPipeline
from visions_geom.types.screen_type import ScreenType
from visions_geom.utils.storage import load_image_from_url  # you'll add this helper

# visions_geom/debug/regenerate.py

# from visions_geom.classifier.comparison_pipeline import ComparisonPipeline
# from visions_geom.debug.context import DebugContext
# from visions_geom.services.debug_assets import generate_debug_assets
# from visions_geom.utils.storage import load_image_from_url

def regenerate_from_metadata(ctx, sample_meta):
    """
    Rebuilds context + screenshot + regenerates debug assets.
    """

    # Use camelCase field
    screen_type = ScreenType(sample_meta.get("screenType"))

    if screen_type != ScreenType.COMPARISON:
        return {"error": f"regeneration not supported for screenType={screen_type}"}

    # Load original screenshot (camelCase)
    original_url = sample_meta.get("originalImage")
    if not original_url:
        return {"error": "sample has no original image URL"}

    original_img = load_image_from_url(original_url)
    if original_img is None:
        return {"error": "failed_to_load_original_image"}

    # Rebuild ProcessingContext
    # ctx = ComparisonPipeline.build_ctx_from_run(run_meta)

    # Try stored geometry (camelCase)
    stored_geom = sample_meta.get("geometry")

    if stored_geom:
        regen = {
            "geom": stored_geom,
            "tab_row_img": None,
            "sample": None,
            "subtype": None,
            "final_conf": None
        }
    else:
        # Re-run geometry
        pipeline = ComparisonPipeline(original_img, ctx, debug=False)
        regen = pipeline.regenerate()

        if regen is None or regen.get("geom") is None:
            return {"error": "geometry_missing_and_detection_failed"}

    # Build DebugContext
    debug_ctx = DebugContext(
        original_img=original_img,
        geom_result=regen["geom"],
        # tab_row_img=regen.get("tab_row_img"),
        # brightness=regen.get("sample"),
        # comparison_subtype=regen.get("subtype"),
        # final_conf=regen.get("final_conf")
    )

    # Generate debug assets
    return generate_debug_assets(debug_ctx, screen_type)
