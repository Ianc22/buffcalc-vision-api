# visions/shared/ocr_engine.py

import numpy as np

from services.paddle_service import ocr, run_ocr

# Fix deprecated NumPy aliases for PaddleOCR
for alias, actual in {"int": int, "float": float, "bool": bool}.items():
    if not hasattr(np, alias):
        setattr(np, alias, actual)


class PaddleOCREngine:
    """
    Shared OCR engine. Loads PaddleOCR once per container.
    """

    def __init__(self):
        self.ocr = ocr

    def run(self, img):
        """
        Run OCR on a PIL image and return raw PaddleOCR output.
        """
        return run_ocr(img)

    def extract_blocks(self, img):
        """
        Convert PaddleOCR output into a list of simple text blocks:
        [
            { "text": "...", "x": int, "y": int, "w": int, "h": int }
        ]
        """
        raw = self.run(img)
        blocks = []

        for line in raw:
            for box, (text, conf) in line:
                xs = [p[0] for p in box]
                ys = [p[1] for p in box]

                x = int(min(xs))
                y = int(min(ys))
                w = int(max(xs) - x)
                h = int(max(ys) - y)

                blocks.append({
                    "text": text,
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                })

        return blocks
