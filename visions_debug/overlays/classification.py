# visions_debug/overlays/classification.py

from PIL import Image, ImageDraw

def draw_classification_overlay(
    tab_row_img,
    seg_bounds,
    yellow_scores,
    brightness_scores,
    selected_idx,
    mode,
    confidence
):
    """
    Draws a classification heatmap overlay:
      - yellow density heatmap (primary)
      - brightness heatmap (fallback)
      - selected tab outline
      - mode + confidence labels
      - numeric scores per tab
    """

    overlay = tab_row_img.copy()
    draw = ImageDraw.Draw(overlay)

    # --- Normalise scores safely ---
    max_y = max(yellow_scores) if yellow_scores else 1
    max_b = max(brightness_scores) if brightness_scores else 1

    # --- Determine mode ---
    # If mode is None, default to yellow
    mode = mode or "yellow"

    for i, sb in enumerate(seg_bounds):
        # Convert global Bounds → local tab-row coordinates
        gb = (
            sb.left,
            sb.top,
            sb.right,
            sb.bottom
        )

        # --- Yellow heatmap ---
        y_intensity = int((yellow_scores[i] / max_y) * 255)
        y_color = (y_intensity, y_intensity, 0, 120)

        # --- Brightness heatmap (optional) ---
        if brightness_scores:
            b_intensity = int((brightness_scores[i] / max_b) * 255)
            b_color = (b_intensity, 0, 255 - b_intensity, 120)
        else:
            b_color = (0, 0, 0, 0)

        # --- Choose based on mode ---
        color = y_color if mode == "yellow" else b_color

        # --- Draw heatmap ---
        draw.rectangle(gb, fill=color)

        # --- Selected tab outline ---
        if i == selected_idx:
            draw.rectangle(gb, outline="red", width=3)

        # --- Numeric score ---
        score = yellow_scores[i] if mode == "yellow" else brightness_scores[i]
        draw.text((gb[0] + 4, gb[1] + 4), f"{score:.2f}", fill="white")

    # --- Mode + confidence labels ---
    draw.text((5, 5), f"Mode: {mode}", fill="white")
    draw.text((5, 25), f"Conf: {confidence:.2f}", fill="white")

    return overlay
