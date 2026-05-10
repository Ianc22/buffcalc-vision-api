# visions/lineup/skill_geometry.py
import re

import numpy as np


# Extract the skill band
def extract_skill_band(img, portrait_bottom, left, right):
    """
    Extract a vertical band below the portraits that contains the skill row.
    """
    w, h = img.size

    # Start slightly below the portrait row
    band_top = portrait_bottom + int(h * 0.01)

    # Skill row height is roughly 18–22% of screen height
    band_bottom = band_top + int(h * 0.22)

    return img.crop((left, band_top, right, band_bottom))

# Detect the top/bottom edges of the skill row
def detect_skill_row_edges(skill_band):
    """
    Detect the top and bottom edges of the skill row using vertical gradients.
    """
    gray = skill_band.convert("L")
    arr = np.array(gray)

    # Vertical gradients
    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)

    # Strongest edges correspond to:
    # - top of skill icons
    # - bottom of skill text
    top_edge = int(np.argmax(strength[:len(strength)//2]))
    bottom_edge = int(np.argmax(strength[len(strength)//2:])) + len(strength)//2

    return top_edge, bottom_edge

# Crop the skill row precisely
def crop_skill_row(skill_band, top_edge, bottom_edge):
    w, h = skill_band.size
    return skill_band.crop((0, top_edge, w, bottom_edge))

# Split into 6 skill blocks
def split_skill_row(skill_row_img):
    W, H = skill_row_img.size
    slot_w = W // 6

    blocks = []
    for i in range(6):
        x1 = i * slot_w
        x2 = (i + 1) * slot_w
        blocks.append(skill_row_img.crop((x1, 0, x2, H)))

    return blocks

# OCR the text area
def extract_skill_text(skill_block):
    w, h = skill_block.size

    # Icon is left ~30%
    text_left = int(w * 0.32)
    text_right = w

    return skill_block.crop((text_left, 0, text_right, h))

def ocr_skill_text(ocr, text_img):
    result = ocr.ocr(np.array(text_img), cls=True)
    lines = [line[1][0] for line in result[0]] if result else []
    return " ".join(lines)

# Parse skill name + level
def parse_skill_text(text):
    # Extract level
    level_match = re.search(r"(?:Lv\.?|Level|L)\s*\.?\s*(\d+)", text, re.IGNORECASE)
    level = int(level_match.group(1)) if level_match else None

    # Remove level from text to isolate name
    name = re.sub(r"(?:Lv\.?|Level|L)\s*\.?\s*\d+", "", text, flags=re.IGNORECASE).strip()

    return name, level
