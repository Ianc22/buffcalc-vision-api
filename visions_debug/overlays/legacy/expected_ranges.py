# visions_debug/overlays/expected_ranges.py

from PIL import Image, ImageDraw

def draw_expected_ranges(img, ctx, geom, window=10):
    """
    Draw translucent expected ranges + detected lines.
    """
    w, h = img.size
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Expected pixel positions
    expected_top = int(ctx.panel_top_thr * h)
    expected_tab = int(ctx.tab_thr * h)
    expected_bottom = int(ctx.bottom_thr * h)

    # Colors
    color_top = (0, 255, 0, 80)
    color_tab = (0, 0, 255, 80)
    color_bottom = (255, 0, 0, 80)

    # Expected bands
    draw.rectangle([0, expected_top - window, w, expected_top + window], fill=color_top)
    draw.rectangle([0, expected_tab - window, w, expected_tab + window], fill=color_tab)
    draw.rectangle([0, expected_bottom - window, w, expected_bottom + window], fill=color_bottom)

    # Detected lines
    if geom.get("panel_top") is not None:
        draw.line([0, geom["panel_top"], w, geom["panel_top"]], fill=(0, 255, 0, 255), width=2)

    if geom.get("tab_row") is not None:
        draw.line([0, geom["tab_row"], w, geom["tab_row"]], fill=(0, 0, 255, 255), width=2)

    if geom.get("panel_bottom") is not None:
        draw.line([0, geom["panel_bottom"], w, geom["panel_bottom"]], fill=(255, 0, 0, 255), width=2)

    return overlay
