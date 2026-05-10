# visions/pipelines/mail_pipeline.py

import numpy as np
from typing import List, Optional, Tuple

from services.paddle_service import run_ocr
from visions.dataclasses.core import MailClassification, OCRBlock, PanelBounds, UILayout
from visions.dataclasses.summary import SummaryResult, TroopStats


# ---------------------------------------------------------
# Entry point
# ---------------------------------------------------------

def process_mail_screenshot(img) -> dict:
    layout: UILayout = detect_ui_layout(img)
    if layout.layout_type == "not_mail":
        return {"type": "error", "reason": "not_mail"}

    bounds: PanelBounds = detect_ui_panel_bounds(img, layout)
    panel_img = extract_section(img, bounds)

    # For now: no next_section_y → full panel
    content_panel = extract_panel_region(panel_img, bounds, next_section_y=None)

    panel_blocks: List[OCRBlock] = ocr_panel(content_panel)
    classification: MailClassification = classify_mail_panel(content_panel, panel_blocks)

    return route_mail_parser(content_panel, panel_blocks, classification)


def process_mail_screenshotOld(img) -> dict:
    """
    Main entry point for processing a mail screenshot.
    Returns structured parsed data.
    """

    # Step 1: detect UI layout
    layout: UILayout = detect_ui_layout(img)

    if layout.layout_type == "not_mail":
        return {
            "type": "error",
            "reason": "not_mail",
        }

    # Step 2: detect panel bounds
    bounds: PanelBounds = detect_ui_panel_bounds(img, layout)

    # Step 3: extract panel
    panel_img = extract_section(img, bounds)

    # Step 4: OCR panel
    panel_blocks: List[OCRBlock] = ocr_panel(panel_img)

    # Step 5: classify mail type
    classification: MailClassification = classify_mail_panel(panel_img, panel_blocks)

    # Step 6: route to parser
    return route_mail_parser(panel_img, panel_blocks, classification)


# ---------------------------------------------------------
# Layout + panel detection
# ---------------------------------------------------------

def detect_ui_layout(img) -> UILayout:
    """
    Detects whether the screenshot contains a mail-like UI and which anchor to use.
    Returns a UILayout object with layout_type and optional anchor position.
    """

    # 1. Look for BACK button (summary mails)
    back_pos = find_back_button(img)
    if back_pos:
        return UILayout(layout_type="mail_back_button", anchor_pos=back_pos)

    # 2. Look for Close X (comparison mails)
    close_pos = find_close_x(img)
    if close_pos:
        return UILayout(layout_type="mail_close_x", anchor_pos=close_pos)

    # 3. Look for mail header bar (system mails, tribe mails, rally reports)
    header_pos = find_mail_header(img)
    if header_pos:
        return UILayout(layout_type="mail_header", anchor_pos=header_pos)

    # 4. No known anchors → not a mail panel
    return UILayout(layout_type="not_mail")

def detect_ui_panel_bounds(img, layout: UILayout) -> PanelBounds:
    w, h = img.size
    anchor_x, anchor_y = layout.anchor_pos

    # -----------------------------
    # 1. Smarter TOP edge detection
    # -----------------------------
    slice_top = max(0, int(anchor_y + 5))
    slice_bottom = min(h, int(anchor_y + 180))

    horizontal_slice = img.crop((0, slice_top, w, slice_bottom))
    arr = np.array(horizontal_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))  # horizontal edges
    strength = diffs.sum(axis=1)
    strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    # First strong horizontal edge
    line_y = int(np.argmax(strength))
    candidate_top = slice_top + line_y

    # Iterative banner-strip scan (robust)
    panel_top = None
    scan_limit = max(0, int(slice_bottom - slice_top - 40))

    for offset in range(0, scan_limit, 10):
        y = slice_top + offset
        test_slice = img.crop((0, y, w, y + 40))
        arr_v = np.array(test_slice.convert("L"))
        v_diffs = np.abs(np.diff(arr_v, axis=1))
        v_strength = v_diffs.sum(axis=0)
        v_strength = np.convolve(v_strength, np.ones(5) / 5, mode="same")

        threshold = np.percentile(v_strength, 90)
        strong_edges = np.where(v_strength > threshold)[0]

        if len(strong_edges) >= 2:
            panel_top = y
            break

    if panel_top is None:
        panel_top = candidate_top

    # -----------------------------
    # 2. LEFT / RIGHT edge detection
    # -----------------------------
    scan_bottom = min(h, panel_top + 260)
    edge_scan = img.crop((0, panel_top, w, scan_bottom))
    arr = np.array(edge_scan.convert("L"))
    v_diffs = np.abs(np.diff(arr, axis=1))
    v_strength = v_diffs.sum(axis=0)
    v_strength = np.convolve(v_strength, np.ones(5) / 5, mode="same")

    ignore = int(w * 0.10)
    mid = len(v_strength) // 2

    left_region = v_strength[ignore:mid]
    panel_left = ignore + int(np.argmax(left_region))

    right_region = v_strength[mid:]
    panel_right = mid + int(np.argmax(right_region))

    # -----------------------------
    # 3. BOTTOM edge detection (left slice only)
    # -----------------------------
    bottom_slice = img.crop((
        panel_left + 10,
        panel_top,
        panel_left + 40,
        h
    ))
    arr = np.array(bottom_slice.convert("L"))
    h_diffs = np.abs(np.diff(arr, axis=0))
    h_strength = h_diffs.sum(axis=1)
    h_strength = np.convolve(h_strength, np.ones(5) / 5, mode="same")

    bottom_offset = int(np.argmax(h_strength))
    panel_bottom = panel_top + bottom_offset

    # Clamp
    panel_left = max(0, panel_left)
    panel_right = min(w, panel_right)
    panel_top = max(0, panel_top)
    panel_bottom = min(h, panel_bottom)

    if panel_right <= panel_left:
        panel_right = w
    if panel_bottom <= panel_top:
        panel_bottom = h

    return PanelBounds(
        top=panel_top,
        left=panel_left,
        right=panel_right,
        bottom=panel_bottom,
    )

def detect_ui_panel_bounds2(img, layout: UILayout) -> PanelBounds:
    """
    Uses the detected layout anchor (BACK / X / header) to locate the panel rectangle.
    Anchor is assumed to sit just above the panel.
    """

    w, h = img.size
    anchor_x, anchor_y = layout.anchor_pos

    # -----------------------------
    # 1. Detect TOP edge of panel
    # -----------------------------
    slice_top = max(0, anchor_y + 5)
    slice_bottom = min(h, anchor_y + 140)

    horizontal_slice = img.crop((0, slice_top, w, slice_bottom))
    arr = np.array(horizontal_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))  # horizontal edges
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")

    line_y = int(np.argmax(strength))
    panel_top = slice_top + line_y

    # -----------------------------
    # 2. Detect LEFT / RIGHT edges
    # -----------------------------
    scan_bottom = min(h, panel_top + 260)
    left_scan = img.crop((0, panel_top, w, scan_bottom))

    arr = np.array(left_scan.convert("L"))
    diffs = np.abs(np.diff(arr, axis=1))  # vertical edges
    v_strength = diffs.sum(axis=0)
    if len(v_strength) > 5:
        v_strength = np.convolve(v_strength, np.ones(5) / 5, mode="same")

    # Ignore leftmost 10% (menu area)
    ignore = int(w * 0.10)
    mid = len(v_strength) // 2

    # LEFT: search from ignore → mid
    left_region = v_strength[ignore:mid]
    panel_left = ignore + int(np.argmax(left_region))

    # RIGHT: search from mid → end
    right_region = v_strength[mid:]
    panel_right = mid + int(np.argmax(right_region))

    # -----------------------------
    # 3. Detect BOTTOM edge
    # -----------------------------
    bottom_scan_top = panel_top
    bottom_scan_bottom = h

    bottom_slice = img.crop((panel_left, bottom_scan_top, panel_right, bottom_scan_bottom))
    arr = np.array(bottom_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    b_strength = diffs.sum(axis=1)
    if len(b_strength) > 5:
        b_strength = np.convolve(b_strength, np.ones(5) / 5, mode="same")

    bottom_offset = int(np.argmax(b_strength))
    panel_bottom = bottom_scan_top + bottom_offset

    # Clamp
    panel_left = max(0, panel_left)
    panel_right = min(w, panel_right)
    panel_top = max(0, panel_top)
    panel_bottom = min(h, panel_bottom)

    if panel_right <= panel_left:
        panel_right = w
    if panel_bottom <= panel_top:
        panel_bottom = h

    return PanelBounds(
        top=panel_top,
        left=panel_left,
        right=panel_right,
        bottom=panel_bottom,
    )

def extract_panel_region(panel_img, panel_bounds: PanelBounds, next_section_y: Optional[int] = None):
    """
    Returns the canonical panel (purple) or a truncated 'skinny' panel (green)
    if next_section_y (in full-image coordinates) is provided.
    """

    if next_section_y is None:
        # Full panel
        return panel_img

    # Convert full-image Y → panel-relative height
    max_height = max(0, next_section_y - panel_bounds.top)
    max_height = min(max_height, panel_img.height)

    return panel_img.crop((0, 0, panel_img.width, max_height))



def detect_ui_panel_boundsOld(img, layout: UILayout) -> PanelBounds:
    """
    Uses the detected layout anchor (BACK or X) to locate the panel rectangle.
    """

    w, h = img.size
    anchor_x, anchor_y = layout.anchor_pos

    # -----------------------------
    # 1. Detect TOP edge of panel
    # -----------------------------
    slice_top = anchor_y + 10
    slice_bottom = min(h, anchor_y + 120)  # generous vertical slice

    horizontal_slice = img.crop((0, slice_top, w, slice_bottom))
    arr = np.array(horizontal_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))  # horizontal edges
    horizontal_strength = diffs.sum(axis=1)

    # Smooth to avoid noise spikes
    if len(horizontal_strength) > 5:
        horizontal_strength = np.convolve(horizontal_strength, np.ones(5) / 5, mode="same")

    line_y = int(np.argmax(horizontal_strength))
    panel_top = slice_top + line_y

    # -----------------------------
    # 2. Detect LEFT edge of panel
    # -----------------------------
    scan_bottom = min(h, panel_top + 200)
    left_scan = img.crop((0, panel_top, w, scan_bottom))

    arr = np.array(left_scan.convert("L"))
    diffs = np.abs(np.diff(arr, axis=1))  # vertical edges
    vertical_strength = diffs.sum(axis=0)

    if len(vertical_strength) > 5:
        vertical_strength = np.convolve(vertical_strength, np.ones(5) / 5, mode="same")

    # Only search left half of screen
    mid = len(vertical_strength) // 2
    panel_left = int(np.argmax(vertical_strength[:mid]))

    # -----------------------------
    # 3. Detect RIGHT edge of panel
    # -----------------------------
    # Search right half only
    right_half = vertical_strength[mid:]
    right_offset = int(np.argmax(right_half))
    panel_right = mid + right_offset

    # -----------------------------
    # 4. Detect BOTTOM edge of panel
    # -----------------------------
    # Scan downward from panel_top
    bottom_scan_top = panel_top
    bottom_scan_bottom = h

    bottom_slice = img.crop((panel_left, bottom_scan_top, panel_right, bottom_scan_bottom))
    arr = np.array(bottom_slice.convert("L"))

    diffs = np.abs(np.diff(arr, axis=0))
    bottom_strength = diffs.sum(axis=1)

    if len(bottom_strength) > 5:
        bottom_strength = np.convolve(bottom_strength, np.ones(5) / 5, mode="same")

    bottom_offset = int(np.argmax(bottom_strength))
    panel_bottom = bottom_scan_top + bottom_offset

    # Clamp bounds
    panel_left = max(0, panel_left)
    panel_right = min(w, panel_right)
    panel_top = max(0, panel_top)
    panel_bottom = min(h, panel_bottom)

    if panel_right <= panel_left:
        panel_right = w
    if panel_bottom <= panel_top:
        panel_bottom = h

    return PanelBounds(
        top=panel_top,
        left=panel_left,
        right=panel_right,
        bottom=panel_bottom,
    )


def extract_section(img, bounds: PanelBounds):
    """
    Crops the panel region from the full screenshot.
    """
    return img.crop((bounds.left, bounds.top, bounds.right, bounds.bottom))


# ---------------------------------------------------------
# OCR wrapper
# ---------------------------------------------------------

def ocr_panel(panel_img) -> List[OCRBlock]:
    """
    Runs OCR on the panel only and returns a list of OCRBlock objects.
    """

    raw = run_ocr(panel_img)
    blocks_raw = raw["blocks"]

    blocks: List[OCRBlock] = []

    for b in blocks_raw:
        text = (b.get("text") or "").strip()
        if not text:
            continue
        x1, y1, x2, y2 = b["bbox"]
        blocks.append(OCRBlock(text=text, bbox=(x1, y1, x2, y2)))

    return blocks


# ---------------------------------------------------------
# Mail classification
# ---------------------------------------------------------

def classify_mail_panel(panel_img, blocks: List[OCRBlock]) -> MailClassification:
    """
    Determines the type of mail content inside the extracted panel.
    Uses geometry + OCR-lite tokens.
    """

    texts = [b.text.upper() for b in blocks]

    # -------------------------
    # 1. Summary view
    # -------------------------
    if any("CASUALTY RATIO" in t for t in texts):
        return MailClassification(mail_type="summary")

    # -------------------------
    # 2. Comparison view
    # -------------------------
    if any(t in texts for t in ["LINEUP", "DETAILS", "BUFFS"]):
        return MailClassification(mail_type="comparison")

    # -------------------------
    # 3. Rewards section
    # -------------------------
    if any(t.strip() == "REWARDS" for t in texts):
        return MailClassification(mail_type="rewards")

    # -------------------------
    # 4. Tribe mail
    # -------------------------
    if any("COMMON TRIBE" in t or "BATTLE SESSIONS" in t for t in texts):
        return MailClassification(mail_type="tribe_mail")

    # -------------------------
    # 5. Durability report
    # -------------------------
    if any("DESTROYED DURABILITY" in t for t in texts):
        return MailClassification(mail_type="durability_report")

    # -------------------------
    # 6. System mail
    # -------------------------
    if looks_like_system_mail(blocks):
        return MailClassification(mail_type="system_mail")

    # -------------------------
    # 7. Unknown
    # -------------------------
    return MailClassification(mail_type="unknown", confidence=0.2)


def looks_like_system_mail(blocks: List[OCRBlock]) -> bool:
    long_blocks = [b for b in blocks if len(b.text) > 80]
    return len(long_blocks) > 0


# ---------------------------------------------------------
# Routing
# ---------------------------------------------------------

def route_mail_parser(panel_img, blocks, classification: MailClassification) -> dict:
    """
    Routes to the correct parser based on mail type.
    """
    if classification.mail_type == "summary":
        region = extract_summary_region(panel_img)
        result = parse_summary(region)
        return {
            "type": "summary",
            "summary": result,
        }

    # Future:
    # if classification.mail_type == "comparison":
    #     region = extract_comparison_region(panel_img)
    #     return parse_comparison(region)

    # if classification.mail_type == "rewards":
    #     region = extract_rewards_region(panel_img)
    #     return parse_rewards(region)

    return {
        "type": "error",
        "reason": "unsupported_mail_type",
        "mail_type": classification.mail_type,
    }


# ---------------------------------------------------------
# Summary region extraction
# ---------------------------------------------------------

def extract_summary_region(panel_img):
    """
    Extracts the summary block from the panel.
    Finds the top of the summary and the divider above REWARDS.
    Returns a cropped image region.
    """

    w, h = panel_img.size

    # -----------------------------------
    # 1. Detect REWARDS header (bottom)
    # -----------------------------------
    rewards_y = find_rewards_header_y(panel_img)
    if rewards_y is None:
        # fallback: scan for strong horizontal divider near bottom
        rewards_y = detect_bottom_divider(panel_img)

    # -----------------------------------
    # 2. Detect summary top
    # -----------------------------------
    summary_top = find_summary_top(panel_img)
    if summary_top is None:
        # fallback: first strong horizontal edge after header
        summary_top = detect_first_content_line(panel_img)

    # Ensure minimum height
    if rewards_y - summary_top < 80:
        rewards_y = min(h, summary_top + 200)

    return panel_img.crop((0, summary_top, w, rewards_y))


def find_rewards_header_y(panel_img) -> Optional[int]:
    blocks = ocr_panel(panel_img)
    for b in blocks:
        if b.text.strip().upper() == "REWARDS":
            return b.bbox[1]  # y1
    return None


def find_summary_top(panel_img) -> Optional[int]:
    blocks = ocr_panel(panel_img)
    for b in blocks:
        t = b.text.upper()
        if "CASUALTY RATIO" in t:
            # start just below the ratio label
            return b.bbox[3]
        if "TOTAL TROOPS" in t or "LOSSES" in t:
            return b.bbox[1]
    return None


def detect_first_content_line(panel_img) -> int:
    arr = np.array(panel_img.convert("L"))
    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")
    return int(np.argmax(strength))


def detect_bottom_divider(panel_img) -> int:
    arr = np.array(panel_img.convert("L"))
    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    # search lower half only
    mid = len(strength) // 2
    lower = strength[mid:]
    if len(lower) > 5:
        lower = np.convolve(lower, np.ones(5) / 5, mode="same")
    offset = np.argmax(lower)
    return mid + offset


# ---------------------------------------------------------
# Anchor detection
# ---------------------------------------------------------

def find_back_button(img) -> Optional[Tuple[int, int]]:
    """
    Detects the BACK button using OCR blocks.
    Returns (x, y) of the BACK text anchor.
    """

    raw = run_ocr(img)
    blocks_raw = raw["blocks"]

    for b in blocks_raw:
        text = (b.get("text") or "").upper().replace(" ", "")
        if "BACK" in text:
            x1, y1, x2, y2 = b["bbox"]
            return (x1, y1)

    return None


def find_close_x(img) -> Optional[Tuple[int, int]]:
    """
    Detects the close X button in the top-right region.
    """

    w, h = img.size

    # Only scan the top-right 20% of the image
    scan_region = img.crop((int(w * 0.7), 0, w, int(h * 0.2)))
    raw = run_ocr(scan_region)
    blocks_raw = raw["blocks"]

    for b in blocks_raw:
        text = (b.get("text") or "").strip().upper()
        if text in {"X", "×"}:
            x1, y1, x2, y2 = b["bbox"]
            return (x1 + int(w * 0.7), y1)

    return None


MAIL_TABS = [
    "MAIL", "MILITARY", "SCOUT", "ALLIANCE",
    "SYSTEM", "FAVORITES", "IMPERIAL DECREE"
]


def find_mail_header(img) -> Optional[Tuple[int, int]]:
    """
    Detects the mail header tab bar.
    Returns the (x, y) of the first tab found.
    """

    w, h = img.size
    header_region = img.crop((0, 0, w, int(h * 0.15)))

    raw = run_ocr(header_region)
    blocks_raw = raw["blocks"]

    for b in blocks_raw:
        text = (b.get("text") or "").strip().upper()
        if any(tab in text for tab in MAIL_TABS):
            x1, y1, x2, y2 = b["bbox"]
            return (x1, y1)

    return None


# ---------------------------------------------------------
# Summary parsing
# ---------------------------------------------------------

def parse_summary(region_img) -> SummaryResult:
    """
    Parses the summary block and returns structured troop stats.
    """

    blocks = ocr_panel(region_img)
    blocks = [b for b in blocks if b.text.strip()]

    # 1. Extract casualty ratio
    lines = [b.text.strip() for b in blocks]
    ratio = extract_casualty_ratio(lines)

    # 2. Extract attacker / defender using geometry
    attacker = extract_troop_block(blocks, side="attacker")
    defender = extract_troop_block(blocks, side="defender")

    return SummaryResult(
        attacker=attacker,
        defender=defender,
        casualty_ratio=ratio,
    )


def extract_casualty_ratio(lines: List[str]) -> str:
    for line in lines:
        if "CASUALTY RATIO" in line.upper():
            parts = line.split()
            return parts[-1] if parts else "unknown"
    return "unknown"


def extract_troop_block(blocks: List[OCRBlock], side: str) -> TroopStats:
    """
    Extracts troop stats for attacker or defender using X position.
    """

    if not blocks:
        return TroopStats(
            troop_type="",
            total=0,
            losses=0,
            gravely_wounded=0,
            lightly_wounded=0,
            remaining=0,
            casualty=0,
        )

    xs = [b.bbox[0] for b in blocks]
    mid = (min(xs) + max(xs)) / 2

    if side == "attacker":
        relevant_blocks = [b for b in blocks if b.bbox[0] <= mid]
    else:
        relevant_blocks = [b for b in blocks if b.bbox[0] > mid]

    lines = [b.text for b in relevant_blocks]

    troop_type = extract_field(lines, "TROOP TYPE")
    total = extract_int_field(lines, "TOTAL TROOPS")
    losses = extract_int_field(lines, "LOSSES")
    gravely = extract_int_field(lines, "GRAVELY WOUNDED")
    lightly = extract_int_field(lines, "LIGHTLY WOUNDED")
    remaining = extract_int_field(lines, "REMAINING")
    casualty = extract_int_field(lines, "CASUALTY")

    return TroopStats(
        troop_type=troop_type,
        total=total,
        losses=losses,
        gravely_wounded=gravely,
        lightly_wounded=lightly,
        remaining=remaining,
        casualty=casualty,
    )


def extract_field(lines: List[str], key: str) -> str:
    key_upper = key.upper()
    for line in lines:
        if key_upper in line.upper():
            return line.upper().split(key_upper)[-1].strip()
    return ""


def extract_int_field(lines: List[str], key: str) -> int:
    key_upper = key.upper()
    for line in lines:
        if key_upper in line.upper():
            parts = line.replace(",", " ").split()
            for p in reversed(parts):
                if p.isdigit():
                    return int(p)
    return 0
