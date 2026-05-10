# visions_geom/debug/draw/registry.py

from visions_geom.debug.context import DebugContext

from visions_geom.debug.draw.base_debug import generate_base_debug_assets
from visions_geom.debug.draw.buffs_debug import generate_buffs_debug_assets
from visions_geom.debug.draw.comparison_debug import generate_comparison_debug_assets
from visions_geom.debug.draw.details_debug import generate_details_debug_assets
from visions_geom.debug.draw.lineup_debug import generate_lineup_debug_assets
from visions_geom.debug.draw.manifest import get_manifest_for_screen
from visions_geom.debug.draw.stats_debug import generate_stats_debug_assets

from visions_debug.overlays.full_debug_sheet import make_full_debug_sheet
from visions_debug.overlays.thumbnail import make_thumbnail


from visions_geom.types.screen_type import ScreenType

DEBUG_GENERATORS = {
    ScreenType.COMPARISON: generate_comparison_debug_assets,
    # ScreenType.MAILBOX: generate_mailbox_debug_assets,
    # ScreenType.BATTLE_RECORDS: generate_battle_records_debug_assets,
    # ScreenType.UNKNOWN: generate_unknown_debug_assets,
}



def generate_debug_assets(ctx: DebugContext):
    """
    Unified debug entry point.
    Produces:
      - base debug assets
      - screen-specific debug assets
      - merged full sheet
      - merged thumbnail
    """

    # 1. Base assets
    base = generate_base_debug_assets(ctx)

    # 2. Screen-specific assets
    specific_fn = DEBUG_GENERATORS.get(ctx.screen_type)
    specific = specific_fn(ctx) if specific_fn else {}

    # 3. Merge
    merged = {**base, **specific}

    # 4. Build full sheet + thumbnail
    merged["fullSheet"] = _make_full_debug_sheet(merged, ctx.geom_result.final_conf)
    merged["thumbnail"] = _make_thumbnail(merged)

    return {
        "assets": merged,
        "manifest": get_manifest_for_screen(ctx.screen_type),
    }


def _make_thumbnail(merged):
    return make_thumbnail(
        tab_overlay=merged.get("tabOverlay"),
        classification=merged.get("classification"),
        yellow_mask=merged.get("yellowMask"),
        segments_montage=merged.get("segmentsMontage"),
    )


def _make_full_debug_sheet(merged, final_conf):
    return make_full_debug_sheet(
        geometry_imgs=merged.get("geometry"),
        tab_overlay=merged.get("tabOverlay"),
        yellow_mask=merged.get("yellowMask"),
        classification=merged.get("classification"),
        segments_montage=merged.get("segmentsMontage"),
        summary_text=merged.get("summary"),
        final_conf=final_conf,
    )
