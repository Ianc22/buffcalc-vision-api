# visions/shared/side_block_finder.py
# def find_side_block(blocks, side):
#     # Horizontal midpoint
#     xs = [b["center_x"] for b in blocks]
#     mid = (min(xs) + max(xs)) / 2

#     if side == "player":
#         candidates = [b for b in blocks if b["center_x"] < mid]
#     else:
#         candidates = [b for b in blocks if b["center_x"] >= mid]

#     header_keywords = ["[", "]", "Lv", "Common", "Tribe"]

#     # Prefer keyword matches
#     for b in candidates:
#         if any(k in b["text"] for k in header_keywords):
#             return b

#     # Fallback: top-most block on that side
#     if candidates:
#         return min(candidates, key=lambda b: b["center_y"])

#     return None


# def find_side_block(blocks, side):
#     """
#     Returns the best header block for the given side ("player" or "enemy").
#     Filters out numeric-only blocks, coordinates, and troop rows.
#     Prioritizes blocks with header-like text.
#     """

#     # Horizontal midpoint
#     xs = [b["center_x"] for b in blocks if "center_x" in b]
#     if not xs:
#         return None
#     mid = (min(xs) + max(xs)) / 2

#     # Side filter
#     if side == "player":
#         candidates = [b for b in blocks if b.get("center_x", 0) < mid]
#     else:
#         candidates = [b for b in blocks if b.get("center_x", 0) >= mid]

#     # Header keywords
#     header_keywords = [
#         "[", "]", "#", "Lv", "Common", "Tribe", "City", "Fortress", "Empire"
#     ]

#     def is_header_like(b):
#         text = b.get("text", "").strip()
#         if not text:
#             return False
#         if any(k in text for k in header_keywords):
#             return True
#         if text.startswith("[") or text.startswith("Lv"):
#             return True
#         if text.count(" ") >= 1 and any(c.isalpha() for c in text):
#             return True
#         return False

#     # Filter header-like blocks
#     header_blocks = [b for b in candidates if is_header_like(b)]

#     if header_blocks:
#         # Pick top-most header block
#         return min(header_blocks, key=lambda b: b.get("center_y", 9999))

#     # Fallback: top-most block on that side
#     if candidates:
#         return min(candidates, key=lambda b: b.get("center_y", 9999))

#     return None



from visions.anchors import find_back_anchor_y
from visions.shared.logger import debug_log



def detect_summary_vertical_bounds(img, mail_panel_top, mail_panel_left):
    # Crop a vertical slice from mail panel
    w, h = img.size
    slice = img.crop((mail_panel_left, mail_panel_top, w, mail_panel_top + 300))

    gray = slice.convert("L")
    arr = np.array(gray)
    diffs = np.abs(np.diff(arr, axis=0))  # horizontal edges
    strength = diffs.sum(axis=1)

    top_offset = np.argmax(strength[:100])
    bottom_offset = np.argmax(strength[100:]) + 100

    summary_top = mail_panel_top + top_offset
    summary_bottom = mail_panel_top + bottom_offset

    return summary_top, summary_bottom

def detect_banner_inner_edges(img, mail_panel_top):
    # Crop a horizontal slice near top of mail panel
    slice = img.crop((0, mail_panel_top + 10, img.width, mail_panel_top + 40))

    gray = slice.convert("L")
    arr = np.array(gray)
    diffs = np.abs(np.diff(arr, axis=1))  # vertical edges
    strength = diffs.sum(axis=0)

    mid = len(strength) // 2
    left = np.argmax(strength[:mid])
    right = np.argmax(strength[mid:]) + mid

    return left, right



def detect_banner_edges_by_edges(section_img, ratio_y, slice_height=80, threshold=40):
    """
    Detects banner edges using vertical edge detection around the ratio block.
    Returns (left_edge, right_edge) in pixel coordinates.
    """
    w, h = section_img.size
    slice_top = max(0, ratio_y - slice_height // 2)
    slice_bottom = min(h, slice_top + slice_height)

    # Crop vertical band around ratio block
    band = section_img.crop((0, slice_top, w, slice_bottom)).convert("L")
    edges = band.filter(ImageFilter.FIND_EDGES)

    # Convert to numpy and sum vertical gradients
    edge_array = np.array(edges)
    vertical_profile = edge_array.sum(axis=0)

    # Find strong edges left and right of center
    center_x = w // 2
    left_candidates = vertical_profile[:center_x]
    right_candidates = vertical_profile[center_x:]

    left_edge = np.argmax(left_candidates)
    right_edge = center_x + np.argmax(right_candidates)

    # Optional: reject weak edges
    if vertical_profile[left_edge] < threshold or vertical_profile[right_edge] < threshold:
        raise ValueError("Edge detection failed: weak vertical edges")

    return left_edge, right_edge


def detect_banner_edges_by_edgesOld(img, container_top, slice_height=80):
    """
    Uses edge detection on a thin horizontal slice across the full width
    to find the right edge of the left banner (col1) and the left edge
    of the right banner (col5).
    """

    w, h = img.size
    top = max(0, container_top)
    bottom = min(h, container_top + slice_height)

    # 1) Take a thin slice across the full width
    slice_img = img.crop((0, top, w, bottom))

    # 2) Grayscale + slight blur
    gray = slice_img.convert("L")
    blur = gray.filter(ImageFilter.GaussianBlur(1.2))

    # 3) Edge detection (vertical edges)
    edges = blur.filter(ImageFilter.FIND_EDGES)

    # 4) Collapse to 1D edge strength per column
    edge_strength = [
        sum(edges.crop((x, 0, x + 1, edges.height)).getdata())
        for x in range(edges.width)
    ]

    # 5) First strong edge from left → end of col1
    left_banner_right_x = find_first_peak(edge_strength, threshold_factor=0.4, min_x=5)

    # 6) First strong edge from right → start of col5
    reversed_strength = list(reversed(edge_strength))
    right_offset = find_first_peak(reversed_strength, threshold_factor=0.4, min_x=5)
    right_banner_left_x = w - right_offset if right_offset > 0 else int(w * 0.85)

    return left_banner_right_x, right_banner_left_x

def find_first_peak(values, threshold_factor=0.4, min_x=5, max_x=None):
    """
    Finds the first significant peak in a 1D edge-strength array.
    threshold_factor: fraction of max value to consider "strong".
    """
    if not values:
        return 0

    if max_x is None:
        max_x = len(values) - 1

    max_val = max(values)
    if max_val <= 0:
        return 0

    threshold = max_val * threshold_factor

    for i in range(min_x, max_x):
        if values[i] >= threshold:
            return i

    return 0


def detect_ratio_block(blocks):
    """
    Returns the OCR block representing the casualty ratio.
    Looks for either the literal 'Casualty Ratio' label or the numeric ratio itself.
    """
    # 1) Try to find the literal label
    for b in blocks:
        if b["text"].strip().lower() == "casualty ratio":
            return b

    # 2) Fallback: detect numeric ratio patterns
    import re
    ratio_pattern = re.compile(r"^\d+[:.]\d+|\d+(\.\d+)?\+?$")

    for b in blocks:
        if ratio_pattern.match(b["text"].strip()):
            return b

    return None

def detect_banner_edges_from_ratio(ratio_block):
    """
    The left edge of the ratio block is the right edge of the left banner.
    The right edge of the ratio block is the left edge of the right banner.
    """
    x0, _, x1, _ = ratio_block["bbox"]
    return x0, x1



def estimate_banner_edges_from_ratio_center(ratio_block, section_width):
    """
    Estimate banner edges using center_x of ratio block and fixed padding.
    Padding is scaled relative to section width for resolution independence.
    """
    center_x = ratio_block["center_x"]
    banner_gap = section_width * 0.18  # ~18% of summary section width

    left_edge = center_x - banner_gap
    right_edge = center_x + banner_gap

    return int(left_edge), int(right_edge)




import re


def find_side_block(blocks, side):
    """
    Returns the best header block for the given side ("player" or "enemy").
    Filters out numeric-only blocks, coordinates, and troop rows.
    Prioritizes blocks with header-like text.
    """

    xs = [b["center_x"] for b in blocks if "center_x" in b]
    if not xs:
        return None
    mid = (min(xs) + max(xs)) / 2

    if side == "player":
        candidates = [b for b in blocks if b.get("center_x", 0) < mid]
    else:
        candidates = [b for b in blocks if b.get("center_x", 0) >= mid]

    def is_header_like(b):
        text = b.get("text", "").strip()
        if not text:
            return False

        # Exclude numeric-only blocks
        if re.fullmatch(r"[-+]?\d+(\.\d+)?", text.replace(",", "")):
            return False

        # Match header patterns
        if re.search(r"\b(Lv\.?\d+|#\d{1,3}|[A-Z]{3}\]\[?[A-Z]{3}\]?)", text):
            return True

        # Glued guild + name
        if re.match(r"[A-Z]{3}[A-Z][a-z]+", text):
            return True

        # Mixed alpha + space
        if text.count(" ") >= 1 and any(c.isalpha() for c in text):
            return True

        return False

    header_blocks = [b for b in candidates if is_header_like(b)]

    if header_blocks:
        return min(header_blocks, key=lambda b: b.get("center_y", 9999))

    if candidates:
        return min(candidates, key=lambda b: b.get("center_y", 9999))

    return None

def detect_mail_panel_vertical_bounds(img, container_left, threshold=40):
    """
    Scans vertically along container_left to find the top and bottom of the mail panel.
    Returns (top_y, bottom_y) in image coordinates.
    """
    w, h = img.size
    band = img.crop((container_left, 0, container_left + 1, h)).convert("L")
    arr = np.array(band).flatten()

    # Compute vertical gradient
    diffs = np.abs(np.diff(arr))
    strong = diffs > threshold

    # Find contiguous strong edge regions
    indices = np.where(strong)[0]
    if len(indices) == 0:
        raise ValueError("No strong vertical edge found")

    top_y = indices[0]
    bottom_y = indices[-1]

    return top_y, bottom_y

# TODO: Move!
def detect_container_bounds_with_edges(img, blocks):
    # Step 1: Find BACK anchor
    back_y, back_left = find_back_anchor_y(blocks, return_left=True)
    if back_y is None:
        return None, None

    w, h = img.size

    # Step 2: Crop horizontal slice below BACK
    slice_top = back_y + 10
    slice_bottom = back_y + 80
    slice = img.crop((0, slice_top, w, slice_bottom))

    # Step 3: Convert to grayscale and run horizontal edge detection
    gray = slice.convert("L")
    arr = np.array(gray)

    diffs = np.abs(np.diff(arr, axis=0))  # horizontal edges
    horizontal_strength = diffs.sum(axis=1)

    # Step 4: Find strongest horizontal line
    line_y = np.argmax(horizontal_strength)
    container_top = slice_top + line_y

    # # Step 4b: Measure horizontal edge length per row
    # edge_lengths = (diffs > threshold).sum(axis=1)

    # # Step 4c: Combine strength and length
    # combined_score = horizontal_strength * edge_lengths

    # # Step 4d: Pick row with highest combined score
    # line_y = np.argmax(combined_score)
    # container_top = slice_top + line_y

    # debug_log(f"Edge lengths per row → {edge_lengths.tolist()}")
    # debug_log(f"Selected top edge at y={line_y} with length={edge_lengths[line_y]}")

    # Step 5: Scan below that line for left edge of content
    scan_bottom = container_top + 100
    scan = img.crop((0, container_top, w, scan_bottom))

    arr = np.array(scan.convert("L"))
    diffs = np.abs(np.diff(arr, axis=1))  # vertical edges
    vertical_strength = diffs.sum(axis=0)

    mid = len(vertical_strength) // 2
    container_left = np.argmax(vertical_strength[:mid])  # left half only

    debug_log(f"BACK anchor → y={back_y}, left={back_left}")
    debug_log(f"Detected horizontal line at y={line_y} → container_top={container_top}")
    debug_log(f"Detected left edge at x={container_left}")

    return container_top, container_left

