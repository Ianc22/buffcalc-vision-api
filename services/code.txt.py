# paddle_service.py
import re

import numpy as np
from paddleocr import PaddleOCR

from visions.shared.logger import debug_log

# Fix deprecated NumPy aliases for PaddleOCR
deprecated_aliases = {
    "int": int,
    "float": float,
    "bool": bool,
}

for alias, actual in deprecated_aliases.items():
    if not hasattr(np, alias):
        setattr(np, alias, actual)

# ---------------------------------------------------------
# Shared OCR instance (models loaded once per container)
# ---------------------------------------------------------
ocr = PaddleOCR(
    use_angle_cls=True,
    lang='ch',
    det_model_dir="/app/models/det/ch_PP-OCRv2_det_infer",
    rec_model_dir="/app/models/rec/ch_PP-OCRv2_rec_infer",
    cls_model_dir="/app/models/cls/ch_ppocr_mobile_v2.0_cls_infer",
    ocr_version='PP-OCRv2',
    use_gpu=False
)

# ---------------------------------------------------------
# High-level OCR pipeline
# ---------------------------------------------------------

def run_ocr(img, debug: bool = False):
    img_np = np.array(img)

    # First pass
    result = ocr.ocr(img_np, cls=True) or []
    blocks = parse_ocr_result(result)

    if debug:
        print("Initial OCR:", len(blocks), "blocks")

    # Comparison screenshots skip cropping
    if is_comparison_screenshot(blocks):
        if debug:
            print("Comparison Section Screenshot:", len(blocks), "blocks")
        return {"raw": result, "blocks": blocks}

    # -----------------------------
    # Dynamic crop using empire ID
    # -----------------------------
    empire_y = find_empire_id_y(blocks)

    if empire_y:
        w, h = img.size

        # Crop from slightly above the empire ID row
        y_top = max(0, int(empire_y - 50)) #TODO: delete line
        # y_top = int(empire_y + 40)

        # Ensure minimum crop height
        if h - y_top < 300:
            y_top = max(0, h - 300)

        x_left = int(w * 0.15)
        cropped = img.crop((x_left, y_top, w, h))

        if debug:
            print(f"Cropping using empire ID at y={empire_y}")

        # Second OCR pass
        result = ocr.ocr(np.array(cropped), cls=True) or []
        blocks = parse_ocr_result(result)

        if debug:
            print("Mail Body Screenshot:", len(blocks), "blocks")

        return {"raw": result, "blocks": blocks}

    # -----------------------------
    # Fallback: old crop method
    # -----------------------------
    if debug:
        print("Empire ID not found, using fallback crop")

    cropped = crop_mail_screenshot(img)
    result = ocr.ocr(np.array(cropped), cls=True) or []
    blocks = parse_ocr_result(result)

    return {"raw": result, "blocks": blocks}

# EMPIRE_ID_RE = re.compile(r"#\s*[0-9O]{1,4}")
EMPIRE_ID_RE = re.compile(r"^#\s*[0-9O]{1,4}$")


def find_empire_id_y(blocks):
    for b in blocks:
        clean = b["text"].replace("O", "0")
        debug_log("find_empire_id_y → clean", clean)
        if EMPIRE_ID_RE.search(clean):
            debug_log("EMPIRE_ID_RE found")
            return b["center_y"]
    return None

# ---------------------------------------------------------
# Parse PaddleOCR output into clean blocks
# ---------------------------------------------------------
def parse_ocr_result(result):
    blocks = []

    for item in result:
        if (
            isinstance(item, (list, tuple)) and
            len(item) == 2 and
            isinstance(item[0], (list, tuple)) and
            isinstance(item[1], (list, tuple)) and
            len(item[1]) == 2
        ):
            box = item[0]
            text = item[1][0]
            conf = item[1][1]
        else:
            continue

        if (
            isinstance(box, (list, tuple)) and
            len(box) == 4 and
            all(isinstance(p, (list, tuple)) and len(p) == 2 for p in box)
        ):
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            center_x = sum(xs) / 4
            center_y = sum(ys) / 4
        else:
            center_x = None
            center_y = None

        blocks.append({
            "text": str(text),
            "confidence": float(conf),
            "center_x": center_x,
            "center_y": center_y
        })

    return blocks

# ---------------------------------------------------------
# Detect if screenshot is a comparison screen
# ---------------------------------------------------------
def is_comparison_screenshot(blocks):
    if not blocks:
        return False

    keywords = [
        "comparison", "attack", "defense", "hp", "buff", "skill",
        "damage", "%", "crit", "speed", "armor", "resistance",
        "details", "stats", "lineup"
    ]

    text = " ".join(b.get("text", "").lower() for b in blocks if "text" in b)
    return any(k in text for k in keywords)


# ---------------------------------------------------------
# Crop mail screenshots
# ---------------------------------------------------------
def crop_mail_screenshot(img):
    w, h = img.size
    return img.crop((500, 200, w, h))

def is_mail_screenshot(blocks):
    text = " ".join(b["text"].lower() for b in blocks)

    keywords = [
        "military",
        "scout",
        "alliance",
        "govt decree",
        "imperial decree",
        "battle session",
        "casualty ratio",
        "remaining",
        "losses",
        "gravely wounded",
        "lightly wounded"
    ]

    return any(k in text for k in keywords)
