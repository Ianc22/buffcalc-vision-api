# web/services/ocr_assist.py

from typing import Optional, Dict, Any

def ocr_find_heading(img) -> Optional[Dict[str, Any]]:
    """
    Try to locate the COMPARISON heading.
    Returns { text, bbox, confidence } or None.
    bbox = (x1, y1, x2, y2)
    """
    # placeholder – wire to your OCR lib
    return None


def ocr_find_tab_row(img) -> Optional[Dict[str, Any]]:
    """
    Try to locate the tab row: lineup | details | stats | buffs.
    Returns { tabs: [...], y, confidence } or None.
    y is typically the median of tab bboxes' vertical centers.
    """
    # placeholder – wire to your OCR lib
    return None
