# visions_debug/overlays/heatmaps.py

from PIL import Image, ImageDraw

def draw_expected_heatmap(img, expected, window=10):
    out = img.copy()
    draw = ImageDraw.Draw(out, "RGBA")
    w, h = img.size

    for key, y in expected.items():
        draw.rectangle([0, y - window, w, y + window], fill=(255, 255, 0, 60))

    return out
