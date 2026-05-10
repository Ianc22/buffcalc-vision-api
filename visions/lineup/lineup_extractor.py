# visions/lineup/lineup_extractor.py

import numpy as np

from visions.shared.hashing import compute_phash

# If you want to use your shared hashing module, keep this import.
# Otherwise remove it and use the local compute_phash below.
# from icons.hashing import compute_phash


# ============================================================
#  FRAME DETECTION & PORTRAIT CROPPING
# ============================================================

def detect_frame_bounds(portrait_img):
    gray = portrait_img.convert("L")
    arr = np.array(gray)

    diffs = np.abs(np.diff(arr, axis=1))
    vertical_strength = diffs.sum(axis=0)

    mid = len(vertical_strength) // 2
    left_edge = np.argmax(vertical_strength[:mid])
    right_edge = np.argmax(vertical_strength[mid:]) + mid

    return left_edge, right_edge


def split_portrait_row(portrait_row_img):
    W, H = portrait_row_img.size
    slot_w = W // 6
    return [
        portrait_row_img.crop((i * slot_w, 0, (i + 1) * slot_w, H))
        for i in range(6)
    ]


def extract_clean_headshot(portrait_img):
    w, h = portrait_img.size

    frame_left, frame_right = detect_frame_bounds(portrait_img)
    portrait = portrait_img.crop((frame_left, 0, frame_right, h))

    pw, ph = portrait.size

    left   = int(pw * 0.245)
    right  = int(pw * 0.795)
    top    = int(ph * 0.145)
    bottom = int(ph * 0.97)

    return portrait.crop((left, top, right, bottom))

# ============================================================
#  LINEUP DETECTION (PORTRAIT ROW ONLY)
# ============================================================

def detect_lineup_from_portrait_row(portrait_row_img, hero_hashes, max_distance=18):
    portraits = split_portrait_row(portrait_row_img)
    heroes = []

    for portrait in portraits:
        headshot = extract_clean_headshot(portrait)
        incoming_hash = compute_phash(headshot)

        best_hero = None
        best_dist = float("inf")

        for hero_name, hero_hash in hero_hashes.items():
            dist = abs(incoming_hash - hero_hash)
            if dist < best_dist:
                best_dist = dist
                best_hero = hero_name

        heroes.append(best_hero if best_dist <= max_distance else "Unknown")

    return heroes


def detect_lineup_from_image(img, hero_hashes, max_slots=6, verbose=False):
    # Detect the portrait row + geometry
    row_box, slot_boxes = extract_lineup_portraits(img)

    # Identify heroes
    heroes = detect_lineup_from_portrait_row(img, hero_hashes)
    heroes = heroes[:max_slots]

    lineup = {
        "player": heroes[:3],
        "enemy": heroes[3:6],
        "geometry": {
            "slots": slot_boxes,
            "row": row_box,
            "left": row_box[0],
            "right": row_box[2],
            "portrait_bottom": row_box[3]
        }
    }

    return lineup, heroes



# ============================================================
#  OCR-BASED REGION DETECTION (FULL SCREENSHOTS)
# ============================================================

def find_tab_row_y(blocks):
    tab_keywords = {"LINEUP", "DETAILS", "STATS", "BUFFS"}
    ys = [
        box[0][1]
        for box, (text, conf) in blocks
        if text and text.strip().upper() in tab_keywords
    ]

    if not ys:
        return None

    ys.sort()
    return ys[len(ys) // 2]


def compute_portrait_band(img_h, tab_y):
    portrait_top = int(tab_y + img_h * 0.05)
    portrait_bottom = int(portrait_top + img_h * 0.20)
    return portrait_top, portrait_bottom


def compute_horizontal_bounds(blocks, img_w, img_h):
    tab_keywords = {"LINEUP", "DETAILS", "STATS", "BUFFS"}

    centers = []
    for box, (text, conf) in blocks:
        if text and text.strip().upper() in tab_keywords:
            x1, _ = box[0]
            x2, _ = box[1]
            centers.append((x1 + x2) // 2)

    if len(centers) < 2:
        return int(img_w * 0.10), int(img_w * 0.90)

    centers.sort()

    estimated_width = int(img_h * 0.24)

    left = centers[0] - estimated_width
    right = centers[-1] + estimated_width

    shift = int(estimated_width * -0.7304)
    left += shift
    right += shift

    extra = int(estimated_width * 0.435)
    left -= extra
    right += extra

    return max(0, left), min(img_w, right)


def crop_portrait_region(img, blocks):
    w, h = img.size

    tab_y = find_tab_row_y(blocks)
    if tab_y is None:
        return None

    portrait_top, portrait_bottom = compute_portrait_band(h, tab_y)
    left, right = compute_horizontal_bounds(blocks, w, h)

    return img.crop((left, portrait_top, right, portrait_bottom))


# these two I'll sort later it's still referenced elsewhere where we were testing
def extract_lineup_portraits(img, mode="lineup"):

    # TODO: DELETE FUNCTION
    portraits = []

    return portraits

# delete extract_headshot (old version, replaced by clean extractor)
def extract_headshot(portrait_img):
    w, h = portrait_img.size

    left   = int(w * 0.25)
    right  = int(w * 0.78)
    top    = int(h * 0.14)
    bottom = int(h * 0.78)

    return portrait_img.crop((left, top, right, bottom))

