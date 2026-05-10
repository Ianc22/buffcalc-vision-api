# visions/row_service.py

from typing import Any, Dict, List, Optional, Tuple

Row = Dict[str, Any]
Block = Dict[str, Any]


def merge_blocks_into_rows(
    blocks: List[Block],
    y_threshold: int = 20
) -> List[Row]:
    """
    Groups OCR blocks into rows based on their vertical (Y) position.
    """

    rows: List[Row] = []

    for block in blocks:
        cx = block["center_x"]
        cy = block["center_y"]
        text = block["text"]
        conf = block["confidence"]

        placed = False

        for row in rows:
            if abs(row["y"] - cy) <= y_threshold:
                row["blocks"].append({
                    "text": text,
                    "confidence": conf,
                    "center_x": cx,
                    "center_y": cy
                })
                row["y"] = (row["y"] + cy) / 2
                placed = True
                break

        if not placed:
            rows.append({
                "y": cy,
                "blocks": [{
                    "text": text,
                    "confidence": conf,
                    "center_x": cx,
                    "center_y": cy
                }]
            })

    return sort_rows_by_y(rows)


def sort_rows_by_y(rows: List[Row]) -> List[Row]:
    """
    Ensures rows are sorted top-to-bottom.
    """
    return sorted(rows, key=lambda r: r["y"])


def detect_orphan_numeric_row(
    rows: List[Row]
) -> Tuple[Optional[int], Optional[str]]:
    """
    Detects rows that contain only a single numeric block (e.g. '160.000').
    These represent right-side Losses rows in Tribe/PvE reports.
    """
    for i, row in enumerate(rows):
        if len(row["blocks"]) == 1:
            b = row["blocks"][0]
            if is_number(b["text"]):
                return i, b["text"]
    return None, None


def is_number(text: str) -> bool:
    clean = text.replace(",", "").replace(".", "")
    return clean.isdigit()
