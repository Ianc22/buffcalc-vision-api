# visions_debug/overlays/peaks.py

from PIL import ImageDraw

def draw_peaks(img, peaks):
    out = img.copy()
    draw = ImageDraw.Draw(out)
    w, _ = img.size

    for i, y in enumerate(peaks):
        draw.line([0, y, w, y], fill="magenta", width=2)
        draw.text((10, y + 2), f"P{i}:{y}", fill="magenta")

    return out
