# visions_debug/overlays/full_debug_sheet.py

from PIL import Image, ImageDraw, ImageFont

from PIL import Image, ImageDraw

TITLE_HEIGHT = 32
CELL_PADDING = 8
BORDER_COLOR = (200, 200, 200)
TITLE_BG = (40, 40, 40)
CELL_BG = (20, 20, 20)

def _draw_title(draw, x, y, w, text):
    draw.rectangle((x, y, x + w, y + TITLE_HEIGHT), fill=TITLE_BG)
    draw.text((x + 6, y + 8), text, fill="white")

def _draw_border(draw, x, y, w, h):
    draw.rectangle((x, y, x + w, y + h), outline=BORDER_COLOR, width=2)

def _draw_confidence_bar(draw, x, y, w, h, value):
    """
    Draws a horizontal confidence bar from 0.0 to 1.0.
    """
    # Background
    draw.rectangle((x, y, x + w, y + h), fill=(60, 60, 60))

    # Filled portion
    fill_w = int(w * max(0.0, min(1.0, value)))
    draw.rectangle((x, y, x + fill_w, y + h), fill=(0, 180, 0))

    # Border
    draw.rectangle((x, y, x + w, y + h), outline="white")

def make_full_debug_sheet(
    geometry_imgs,
    tab_overlay,
    yellow_mask,
    classification,
    segments_montage,
    summary_text,
    final_conf
):
    """
    geometry_imgs: dict from draw_geometry_overlay()
    summary_text: list[str] or a single string
    final_conf: float 0.0–1.0
    """

    # Extract geometry images (new phase names)
    img_A = geometry_imgs["phase_header"]
    img_B = geometry_imgs["phase_tab_row"]
    img_C = geometry_imgs["phase_content"]
    img_all = geometry_imgs["all_phases"]
    img_signal = geometry_imgs["signal"]

    w, h = img_A.size

    # Row heights
    row1_h = TITLE_HEIGHT + h
    row2_h = TITLE_HEIGHT + h
    row3_h = TITLE_HEIGHT + segments_montage.height
    summary_h = 180

    total_h = row1_h + row2_h + row3_h + summary_h
    total_w = w * 3

    sheet = Image.new("RGB", (total_w, total_h), CELL_BG)
    draw = ImageDraw.Draw(sheet)

    # -----------------------------
    # ROW 1 — Geometry Phases
    # -----------------------------
    y = 0

    _draw_title(draw, 0, y, w, "Header Phase")
    _draw_title(draw, w, y, w, "Tab Row Phase")
    _draw_title(draw, w * 2, y, w, "Content Phase")

    sheet.paste(img_A, (0, y + TITLE_HEIGHT))
    sheet.paste(img_B, (w, y + TITLE_HEIGHT))
    sheet.paste(img_C, (w * 2, y + TITLE_HEIGHT))

    _draw_border(draw, 0, y, w, row1_h)
    _draw_border(draw, w, y, w, row1_h)
    _draw_border(draw, w * 2, y, w, row1_h)

    y += row1_h

    # -----------------------------
    # ROW 2 — All Phases + Signal + Tab Overlay
    # -----------------------------
    _draw_title(draw, 0, y, w, "All Phases Overlay")
    _draw_title(draw, w, y, w, "Vertical Signal")
    _draw_title(draw, w * 2, y, w, "Tab Overlay")

    sheet.paste(img_all, (0, y + TITLE_HEIGHT))
    sheet.paste(img_signal, (w, y + TITLE_HEIGHT))
    sheet.paste(tab_overlay, (w * 2, y + TITLE_HEIGHT))

    _draw_border(draw, 0, y, w, row2_h)
    _draw_border(draw, w, y, w, row2_h)
    _draw_border(draw, w * 2, y, w, row2_h)

    y += row2_h

    # -----------------------------
    # ROW 3 — Yellow Mask + Classification + Segments Montage
    # -----------------------------
    _draw_title(draw, 0, y, w, "Yellow Mask")
    _draw_title(draw, w, y, w, "Classification")
    _draw_title(draw, w * 2, y, w, "Segments (Original / Clean / Boosted)")

    sheet.paste(yellow_mask, (0, y + TITLE_HEIGHT))
    sheet.paste(classification, (w, y + TITLE_HEIGHT))
    sheet.paste(segments_montage, (w * 2, y + TITLE_HEIGHT))

    _draw_border(draw, 0, y, w, row3_h)
    _draw_border(draw, w, y, w, row3_h)
    _draw_border(draw, w * 2, y, w, row3_h)

    y += row3_h

    # -----------------------------
    # SUMMARY BLOCK
    # -----------------------------
    summary_y = y + 10

    draw.text((10, summary_y), "Summary", fill="white")

    if isinstance(summary_text, str):
        summary_text = [summary_text]

    for i, line in enumerate(summary_text):
        draw.text((20, summary_y + 25 + i * 20), line, fill="white")

    # Confidence bar
    bar_y = summary_y + 25 + len(summary_text) * 20 + 20
    _draw_confidence_bar(draw, 20, bar_y, total_w - 40, 20, final_conf)
    draw.text((20, bar_y - 20), f"Final Confidence: {final_conf:.3f}", fill="white")

    _draw_border(draw, 0, y, total_w, summary_h)

    return sheet
