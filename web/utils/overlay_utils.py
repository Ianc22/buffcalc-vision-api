from PIL import Image, ImageDraw

def draw_expected_ranges(img, ctx, geom):
    """
    Draws translucent expected ranges + detected lines.
    Returns a new PIL image.
    """
    w, h = img.size
    overlay = img.copy()
    draw = ImageDraw.Draw(overlay, "RGBA")

    # Expected ranges (fractions → pixels)
    expected_top = int(ctx.panel_top_thr * h)
    expected_tab = int(ctx.tab_thr * h)
    expected_bottom = int(ctx.bottom_thr * h)

    # Colors
    color_top = (0, 255, 0, 80)      # green translucent
    color_tab = (0, 0, 255, 80)      # blue translucent
    color_bottom = (255, 0, 0, 80)   # red translucent

    # Draw expected bands
    draw.rectangle([0, expected_top - 10, w, expected_top + 10], fill=color_top)
    draw.rectangle([0, expected_tab - 10, w, expected_tab + 10], fill=color_tab)
    draw.rectangle([0, expected_bottom - 10, w, expected_bottom + 10], fill=color_bottom)

    # Draw detected lines (if present)
    if geom.get("panel_top") is not None:
        y = geom["panel_top"]
        draw.line([0, y, w, y], fill=(0, 255, 0, 255), width=2)

    if geom.get("tab_row") is not None:
        y = geom["tab_row"]
        draw.line([0, y, w, y], fill=(0, 0, 255, 255), width=2)

    if geom.get("panel_bottom") is not None:
        y = geom["panel_bottom"]
        draw.line([0, y, w, y], fill=(255, 0, 0, 255), width=2)

    return overlay
