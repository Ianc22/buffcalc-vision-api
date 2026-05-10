# visions/anchor.py

from visions.shared.logger import debug_log

HEADER_ANCHOR_KEYS = [
    "casualty ratio",
    "remaining",
    "losses",
    "gravely wounded",
    "lightly wounded",
    "rewards",
    "lv.",      # enemy level
    "["         # guild tag
]

def find_header_anchor_y(blocks):
    anchors = []

    for b in blocks:
        text = b["text"].lower()

        if any(k in text for k in HEADER_ANCHOR_KEYS):
            anchors.append(b["center_y"])

    if not anchors:
        return None

    # The header is always the highest (smallest Y)
    return min(anchors)

BACK_PATTERNS = [
    "back",      # catches BACK, <BACK, BACK>, etc.
    "<back",     # common OCR form
    "8ack",      # OCR sometimes reads B as 8
    "<8ack",
]

def find_back_anchor_y(blocks, return_left=False):
    """
    Detects the BACK button above the scrollable mail content.
    Returns:
        - center_y (default)
        - (center_y, left_x) if return_left=True
    """
    candidates = []

    for b in blocks:
        text = b["text"].lower().replace(" ", "")
        cleaned = "".join(ch for ch in text if ch.isalnum() or ch in "<>")

        if any(p in cleaned for p in BACK_PATTERNS):
            if b.get("center_y") is not None:
                candidates.append(b)

    if not candidates:
        return None if not return_left else (None, None)

    # Pick the topmost BACK block
    best = min(candidates, key=lambda b: b["center_y"])

    if return_left:
        left_x = block_left(best)
        # // TODO: poly not avail
        debug_log("BACK anchor → poly", best.get("poly") or best.get("points"))
        debug_log("BACK anchor → left_x", left_x)
        return best["center_y"], left_x

    return best["center_y"]


def block_left(b):
    """
    Returns the leftmost x‑coordinate of an OCR block.
    Uses polygon points if available, otherwise falls back to center_x.
    """
    poly = b.get("poly") or b.get("points")
    if poly:
        return min(p[0] for p in poly)
    return b["center_x"]


def block_right(b):
    """
    Returns the rightmost x‑coordinate of an OCR block.
    Uses polygon points if available, otherwise falls back to center_x.
    """
    poly = b.get("poly") or b.get("points")
    if poly:
        return max(p[0] for p in poly)
    return b["center_x"]


def block_top(b):
    """
    Returns the topmost y‑coordinate of an OCR block.
    Uses polygon points if available, otherwise falls back to center_y.
    """
    poly = b.get("poly") or b.get("points")
    if poly:
        return min(p[1] for p in poly)
    return b["center_y"]


def block_bottom(b):
    """
    Returns the bottommost y‑coordinate of an OCR block.
    Uses polygon points if available, otherwise falls back to center_y.
    """
    poly = b.get("poly") or b.get("points")
    if poly:
        return max(p[1] for p in poly)
    return b["center_y"]


def block_bbox(b):
    """
    Returns (left, top, right, bottom) bounding box for an OCR block.
    Always polygon‑driven when available.
    """
    poly = b.get("poly") or b.get("points")
    if poly:
        xs = [p[0] for p in poly]
        ys = [p[1] for p in poly]
        return min(xs), min(ys), max(xs), max(ys)

    # Fallback: treat center as a point‑box
    cx = b["center_x"]
    cy = b["center_y"]
    return cx, cy, cx, cy


def find_summary_top_y(blocks, img_height):
    """
    Determines the correct Y coordinate to crop from.
    Priority:
    1. BACK anchor (top of scroll container)
    2. Header row (guild tag, Lv., empire ID)
    3. Summary header (Casualty Ratio, Remaining)
    """
    # 1. BACK anchor → always correct if present
    back_y = find_back_anchor_y(blocks)
    if back_y:
        return back_y + int(img_height * 0.02)

    # 2. Header row fallback
    header_row_y = find_header_row_y(blocks)
    if header_row_y:
        return header_row_y - int(img_height * 0.01)

    # 3. Summary header fallback
    from visions.anchors import find_header_anchor_y
    summary_y = find_header_anchor_y(blocks)
    if summary_y:
        return summary_y - int(img_height * 0.02)

    # Final fallback (should rarely happen)
    return int(img_height * 0.10)

HEADER_ROW_KEYS = [
    "[",          # guild tag
    "lv.",        # enemy level
    "#",          # empire ID
    "battle",     # BattleSessions
]

def find_header_row_y(blocks):
    candidates = []
    for b in blocks:
        t = b["text"].lower()
        if any(k in t for k in HEADER_ROW_KEYS):
            if b.get("center_y") is not None:
                candidates.append(b["center_y"])
    return min(candidates) if candidates else None

