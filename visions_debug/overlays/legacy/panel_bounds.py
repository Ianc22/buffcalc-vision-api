# visions_debug/overlays/panel_bounds.py

from PIL import ImageDraw

def draw_panel_bounds(img, bounds):
    """
    Draws a magenta rectangle around the detected panel bounds.
    Expects bounds with .left, .top, .right, .bottom.
    """
    out = img.copy()
    draw = ImageDraw.Draw(out)
    draw.rectangle(
        (bounds.left, bounds.top, bounds.right, bounds.bottom),
        outline="magenta",
        width=4
    )
    return out
