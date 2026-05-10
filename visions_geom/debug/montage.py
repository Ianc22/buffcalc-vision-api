# visions_geom/debug/montage.py

from PIL import Image, ImageDraw, ImageFont


def build_montage(montage_path, components):
    """
    components = {
        "original": PIL.Image,
        "geometry_overlay": PIL.Image,
        "tab_strip": PIL.Image,
        "tab_strip_clean": PIL.Image,
        "tab_strip_boosted": PIL.Image,
        "tab_segments": [PIL.Image, ...],
        "brightness_heatmap": PIL.Image,
        "vertical_profile": PIL.Image,
        "horizontal_profile_full": PIL.Image,
        "horizontal_profile_refined": PIL.Image,
        "metadata": { ... },
        "cluster_summary": "text",
        "signal_stats": "text",
    }
    """

    # --- Layout constants ---
    COL_W = 600
    PADDING = 20
    HEADER_H = 140

    # Compute dynamic height based on content
    left_h = (components["original"].height +
              components["vertical_profile"].height +
              components["horizontal_profile_full"].height +
              components["horizontal_profile_refined"].height +
              PADDING * 4)

    center_h = (components["geometry_overlay"].height +
                components["tab_strip"].height +
                components["tab_strip_clean"].height +
                components["tab_strip_boosted"].height +
                sum(seg.height for seg in components["tab_segments"]) +
                PADDING * 6)

    right_h = (components["brightness_heatmap"].height +
               300 +  # space for text blocks
               PADDING * 4)

    canvas_h = HEADER_H + max(left_h, center_h, right_h) + PADDING * 2
    canvas_w = COL_W * 3 + PADDING * 4

    # --- Create canvas ---
    montage = Image.new("RGB", (canvas_w, canvas_h), (255, 255, 255))
    draw = ImageDraw.Draw(montage)

    # --- Fonts ---
    try:
        font = ImageFont.truetype("arial.ttf", 20)
        font_small = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
        font_small = ImageFont.load_default()

    # --- HEADER ---
    header_text = (
        f"File: {components['metadata']['filename']}    "
        f"Screen: {components['metadata']['screen_type']}    "
        f"Subtype: {components['metadata']['subtype']}    "
        f"Conf: {components['metadata']['confidence']:.3f}\n"
        f"Resolution: {components['metadata']['resolution']}\n"
        f"Thresholds: {components['metadata']['thresholds']}\n"
        f"Timestamp: {components['metadata']['timestamp']}"
    )
    draw.text((PADDING, PADDING), header_text, fill=(0, 0, 0), font=font_small)

    # --- Column X positions ---
    x_left = PADDING
    x_center = COL_W + PADDING * 2
    x_right = COL_W * 2 + PADDING * 3

    # --- Y offsets ---
    y_left = HEADER_H
    y_center = HEADER_H
    y_right = HEADER_H

    # --- LEFT COLUMN ---
    for key in ["original", "vertical_profile",
                "horizontal_profile_full", "horizontal_profile_refined"]:
        img = components[key]
        montage.paste(add_border(img), (x_left, y_left))
        y_left += img.height + PADDING

    # --- CENTER COLUMN ---
    for key in ["geometry_overlay", "tab_strip",
                "tab_strip_clean", "tab_strip_boosted"]:
        img = components[key]
        montage.paste(img, (x_center, y_center))
        y_center += img.height + PADDING

    # Tab segments
    for seg in components["tab_segments"]:
        montage.paste(seg, (x_center, y_center))
        y_center += seg.height + PADDING

    # --- RIGHT COLUMN ---
    montage.paste(components["brightness_heatmap"], (x_right, y_right))
    y_right += components["brightness_heatmap"].height + PADDING

    # Text blocks
    draw.text((x_right, y_right),
              "Brightness Values:\n" + components["metadata"]["brightness_text"],
              fill=(0, 0, 0), font=font_small)
    y_right += 200

    draw.text((x_right, y_right),
              "Cluster Summary:\n" + components["cluster_summary"],
              fill=(0, 0, 0), font=font_small)
    y_right += 200

    draw.text((x_right, y_right),
              "Signal Stats:\n" + components["signal_stats"],
              fill=(0, 0, 0), font=font_small)

    # --- Save ---
    montage.save(montage_path)


def add_border(img, color=(200, 200, 200), thickness=2):
    w, h = img.size
    bordered = Image.new("RGB", (w + thickness*2, h + thickness*2), color)
    bordered.paste(img, (thickness, thickness))
    return bordered

