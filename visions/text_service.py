# visions/text_service.py

from services.paddle_service import run_ocr
from visions.tables.block_merging import merge_ocr_blocks


def extract_text_from_row(row_img):
    """
    Runs OCR on a cropped row image and merges wrapped text blocks.
    Returns a single clean text string.
    """
    ocr_result = run_ocr(row_img)
    blocks = ocr_result["blocks"]

    merged_lines = merge_ocr_blocks(blocks)
    return " ".join(merged_lines)
