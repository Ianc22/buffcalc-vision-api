# paddle_service.py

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
# Pure OCR function (no cropping, no classification)
# ---------------------------------------------------------
def run_ocr(img, debug: bool = False):
    img_np = np.array(img)

    result = ocr.ocr(img_np, cls=True) or []
    blocks = parse_ocr_result(result)

    if debug:
        debug_log(f"run_ocr → {len(blocks)} blocks")

    return {"raw": result, "blocks": blocks}

# ---------------------------------------------------------
# Parse PaddleOCR output into clean blocks
# ---------------------------------------------------------
def parse_ocr_result(result):
    blocks = []

    for item in result:
        # PaddleOCR format: (quad, (text, conf))
        if (
            isinstance(item, (list, tuple)) and
            len(item) == 2 and
            isinstance(item[0], (list, tuple)) and
            isinstance(item[1], (list, tuple)) and
            len(item[1]) == 2
        ):
            quad = item[0]
            text = item[1][0]
            conf = float(item[1][1])
        else:
            continue

        # Validate quad
        if (
            isinstance(quad, (list, tuple)) and
            len(quad) == 4 and
            all(isinstance(p, (list, tuple)) and len(p) == 2 for p in quad)
        ):
            xs = [p[0] for p in quad]
            ys = [p[1] for p in quad]
            bbox = [min(xs), min(ys), max(xs), max(ys)]
            center_x = sum(xs) / 4
            center_y = sum(ys) / 4
        else:
            # Fallback: skip malformed blocks entirely
            continue

        blocks.append({
            "text": str(text),
            "confidence": conf,
            "quad": quad,
            "bbox": bbox,
            "center_x": center_x,
            "center_y": center_y,
        })

    return blocks

