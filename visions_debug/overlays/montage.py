# visions_debug/overlays/montage.py

from PIL import Image, ImageDraw, ImageFont

def make_segment_montage(segments, clean_segments, boosted_segments,
                         yellow_scores=None, brightness_scores=None,
                         selected_idx=None):
    """
    Creates a montage showing:
      - original segments
      - clean segments
      - boosted segments

    Enhancements:
      - tab index labels
      - selected tab highlight
      - yellow + brightness scores under each column
      - thin grid lines

    Layout:
        row 1: original
        row 2: clean
        row 3: boosted

    Returns a PIL.Image or None if empty.
    """
    if not segments:
        return None

    # Dimensions
    w = max(seg.width for seg in segments)
    h = max(seg.height for seg in segments)

    cols = len(segments)
    rows = 3

    label_width = 120
    score_height = 30  # space for score labels under each column

    total_height = rows * h + score_height
    total_width = label_width + cols * w

    montage = Image.new("RGB", (total_width, total_height), "black")
    draw = ImageDraw.Draw(montage)

    # -------------------------
    # 1. Column index labels
    # -------------------------
    for i in range(cols):
        draw.text((label_width + i*w + 4, 4), f"{i}", fill="white")

    # -------------------------
    # 2. Row labels
    # -------------------------
    labels = ["Original", "Clean", "Boosted"]
    for row, text in enumerate(labels):
        y = row * h + 10
        draw.text((10, y), text, fill="white")

    # -------------------------
    # 3. Paste segment rows
    # -------------------------
    # Row 1: original
    for i, seg in enumerate(segments):
        montage.paste(seg, (label_width + i * w, 0))

    # Row 2: clean
    for i, seg in enumerate(clean_segments):
        montage.paste(seg, (label_width + i * w, h))

    # Row 3: boosted
    for i, seg in enumerate(boosted_segments):
        montage.paste(seg, (label_width + i * w, 2 * h))

    # -------------------------
    # 4. Selected tab highlight
    # -------------------------
    if selected_idx is not None:
        x0 = label_width + selected_idx * w
        x1 = x0 + w
        y0 = 0
        y1 = 3 * h
        draw.rectangle([x0, y0, x1, y1], outline="red", width=3)

    # -------------------------
    # 5. Yellow + brightness scores
    # -------------------------
    if yellow_scores or brightness_scores:
        for i in range(cols):
            ys = yellow_scores[i] if yellow_scores else None
            bs = brightness_scores[i] if brightness_scores else None

            score_text = ""
            if ys is not None:
                score_text += f"Y:{ys:.2f}  "
            if bs is not None:
                score_text += f"B:{bs:.2f}"

            draw.text(
                (label_width + i*w + 4, rows*h + 5),
                score_text,
                fill="white"
            )

    # -------------------------
    # 6. Thin grid lines
    # -------------------------
    grid_color = (80, 80, 80)

    # Vertical grid lines
    for i in range(cols + 1):
        x = label_width + i * w
        draw.line([(x, 0), (x, total_height)], fill=grid_color, width=1)

    # Horizontal grid lines
    for r in range(rows + 1):
        y = r * h
        draw.line([(0, y), (total_width, y)], fill=grid_color, width=1)

    # Score row separator
    draw.line([(0, rows*h), (total_width, rows*h)], fill=grid_color, width=1)

    return montage
