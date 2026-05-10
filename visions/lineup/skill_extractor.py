# visions/lineup/skill_extractor.py

import re

import numpy as np

from visions.shared.fuzzy_match import fuzzy_match

# ============================================================
# 1. Extract the vertical band containing the skill row
# ============================================================

def extract_skill_band(img, portrait_bottom, left, right):
    """
    Extract a vertical band below the portraits that contains the skill row.
    """
    w, h = img.size

    band_top = portrait_bottom + int(h * 0.01)
    band_bottom = band_top + int(h * 0.22)

    return img.crop((left, band_top, right, band_bottom))


# ============================================================
# 2. Detect top/bottom edges of the skill row
# ============================================================

def detect_skill_row_edges(skill_band):
    """
    Detect the top and bottom edges of the skill row using vertical gradients.
    """
    gray = skill_band.convert("L")
    arr = np.array(gray)

    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)

    mid = len(strength) // 2
    top_edge = int(np.argmax(strength[:mid]))
    bottom_edge = int(np.argmax(strength[mid:])) + mid

    return top_edge, bottom_edge


# ============================================================
# 3. Crop the skill row precisely
# ============================================================

def crop_skill_row(skill_band, top_edge, bottom_edge):
    w, h = skill_band.size
    return skill_band.crop((0, top_edge, w, bottom_edge))


# ============================================================
# 4. Split into 6 skill blocks
# ============================================================

def split_skill_row(skill_row_img):
    W, H = skill_row_img.size
    slot_w = W // 6

    blocks = []
    for i in range(6):
        x1 = i * slot_w
        x2 = (i + 1) * slot_w
        blocks.append(skill_row_img.crop((x1, 0, x2, H)))

    return blocks


# ============================================================
# 5. Extract the text region from each skill block
# ============================================================

def extract_skill_text_region(skill_block):
    w, h = skill_block.size

    text_left = int(w * 0.32)
    text_right = w

    return skill_block.crop((text_left, 0, text_right, h))


# ============================================================
# 6. OCR the text region
# ============================================================

def ocr_skill_text(engine, text_img):
    """
    Run OCR on the text region and return a single cleaned string.
    """
    blocks = engine.extract_blocks(text_img)
    if not blocks:
        return "", 0.0

    text = " ".join(b["text"] for b in blocks).strip()
    conf = sum(b["confidence"] for b in blocks) / len(blocks)

    return text, conf


# ============================================================
# 7. Parse skill name + level
# ============================================================

LEVEL_REGEX = re.compile(r"(?:Lv\.?|Level|L)\s*\.?\s*(\d+)", re.IGNORECASE)

def parse_skill_text(text):
    level_match = LEVEL_REGEX.search(text)
    level = int(level_match.group(1)) if level_match else None

    name = LEVEL_REGEX.sub("", text).strip()

    return name, level

# ============================================================
# 8. High-level extraction function
# ============================================================
def extract_skills_from_image(
    img,
    engine,
    geom,
    icon_hashes,
    skill_names,
    debug: bool = False
):
    portrait_bottom = geom["portrait_bottom"]
    left = geom["left"]
    right = geom["right"]

    skill_band = extract_skill_band(img, portrait_bottom, left, right)
    top_edge, bottom_edge = detect_skill_row_edges(skill_band)
    skill_row = crop_skill_row(skill_band, top_edge, bottom_edge)

    blocks = split_skill_row(skill_row)

    skills = []
    for block in blocks:
        text_region = extract_skill_text_region(block)
        raw_text, ocr_conf = ocr_skill_text(engine, text_region)
        name, level = parse_skill_text(raw_text)

        clean_name = fuzzy_match(name, skill_names)

        skills.append({
            "identity": clean_name,
            "ocr_name": clean_name,
            "level": level,
            "raw": raw_text,
            "ocr_confidence": ocr_conf,
        })

    return skills
# TODO: CLEAN UP
# def extract_skills_from_imageOld(
#         img,
#         engine,
#         portrait_bottom,
#         left,
#         right,
#         debug=False
#     ):
#     """
#     Full pipeline:
#     - extract skill band
#     - detect edges
#     - crop skill row
#     - split into 6 blocks
#     - OCR each block
#     - parse name + level
#     """
#     skill_band = extract_skill_band(img, portrait_bottom, left, right)
#     top_edge, bottom_edge = detect_skill_row_edges(skill_band)
#     skill_row = crop_skill_row(skill_band, top_edge, bottom_edge)

#     blocks = split_skill_row(skill_row)

#     skills = []
#     for block in blocks:
#         # Extract text
#         text_region = extract_skill_text_region(block)
#         raw_text, ocr_conf = ocr_skill_text(engine, text_region)
#         name, level = parse_skill_text(raw_text)

#         clean_name = fuzzy_match(name)

#         # if debug:
#         #     block.show()
#         #     icon.show()
#         #     print(raw_text, icon_name, icon_dist)

#         skills.append({
#             "identity": clean_name,
#             "ocr_name": clean_name,
#             "level": level,
#             "raw": raw_text,
#             "ocr_confidence": ocr_conf,
#         })

#     return skills

# def extract_skills_from_image(
#         img,
#         engine,
#         portrait_bottom,
#         left,
#         right,
#         icon_hashes,
#         skill_names,
#         debug=False
#     ):



#     skill_band = extract_skill_band(img, portrait_bottom, left, right)
#     top_edge, bottom_edge = detect_skill_row_edges(skill_band)
#     skill_row = crop_skill_row(skill_band, top_edge, bottom_edge)

#     blocks = split_skill_row(skill_row)

#     skills = []
#     for block in blocks:
#         # Extract text
#         text_region = extract_skill_text_region(block)
#         raw_text, ocr_conf = ocr_skill_text(engine, text_region)
#         name, level = parse_skill_text(raw_text)

#         # fuzzy match against known skill names (optional)
#         clean_name = fuzzy_match(name)

#         # Extract icon
#         icon = extract_skill_icon(block)
#         icon_name, icon_dist = match_skill_icon(icon, icon_hashes)
#         icon_conf = icon_confidence_from_distance(icon_dist)

#         # --- Identity ---
#         identity = resolve_skill_identity(clean_name, icon_name, icon_dist)

#         # --- Final confidence ---
#         final_conf = combine_confidence(ocr_conf, icon_conf)

#         skills.append({
#             #     "icon": icon,  # PIL image
#             "identity": identity,
#             "ocr_name": clean_name,
#             "level": level,
#             "raw": raw_text,
#             "ocr_confidence": ocr_conf,
#             "icon_match": icon_name,
#             "icon_distance": icon_dist,
#             "icon_confidence": icon_conf,
#             "confidence": final_conf,
#         })

#     return skills


def extract_skill_icon(skill_block):
    """
    Extract the skill icon from the left side of a skill block.
    """
    w, h = skill_block.size

    # Icon is roughly the left 30%
    icon_right = int(w * 0.30)

    icon = skill_block.crop((0, 0, icon_right, h))

    # Make it square (icons are square in-game)
    side = min(icon.size)
    icon = icon.crop((0, 0, side, side))

    return icon

def resolve_skill_identity(ocr_name, icon_name, icon_dist, threshold=10):
    # 1. Strong icon match → trust icon
    if icon_name != "Unknown" and icon_dist <= threshold:
        return icon_name

    # 2. OCR fallback
    if ocr_name and ocr_name != "Unknown":
        return ocr_name

    # 3. Unknown
    return "Unknown"
