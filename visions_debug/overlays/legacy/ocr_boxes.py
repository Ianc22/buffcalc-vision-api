# visions_debug/overlays/ocr_boxes.py

from PIL import ImageDraw

def draw_ocr_boxes(img, blocks):
    out = img.copy()
    draw = ImageDraw.Draw(out)

    for b in blocks:
        x0, y0, x1, y1 = b["bbox"]
        draw.rectangle([x0, y0, x1, y1], outline="orange", width=2)
        draw.text((x0, y0 - 12), b.get("text", ""), fill="orange")

    return out
