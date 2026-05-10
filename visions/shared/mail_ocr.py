# visions/mail/mail_ocr.py

import re

EMPIRE_ID_RE = re.compile(r"#\s*[0-9O]{1,4}")

def find_empire_id_y(blocks):
    for b in blocks:
        clean = b["text"].replace("O", "0")
        if EMPIRE_ID_RE.search(clean):
            return b["center_y"]
    return None


def is_comparison_screenshot(blocks):
    keywords = [
        "comparison", "attack", "defense", "hp", "buff", "skill",
        "damage", "%", "crit", "speed", "armor", "resistance",
        "details", "stats", "lineup"
    ]
    text = " ".join(b["text"].lower() for b in blocks)
    return any(k in text for k in keywords)


def crop_mail_screenshot(img):
    w, h = img.size
    return img.crop((500, 200, w, h))
