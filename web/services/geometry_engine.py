# web/services/geometry_engine.py

def detect_comparison_geometry(img, x_positions, use_ocr=False):

    # 1) Primary: heading bottom via vertical scan
    heading_bottom = detect_heading_bottom(img, x_positions)

    # 2) Primary: panel top via constrained scan
    panel_top = detect_edge_in_range(
        img,
        x_positions,
        expected_min=heading_bottom + 10,
        expected_max=heading_bottom + 120,
        reject_text=True,
    )

    # 3) Primary: tab row via constrained scan
    tab_row = detect_edge_in_range(
        img,
        x_positions,
        expected_min=panel_top["y"] + 20,
        expected_max=panel_top["y"] + 150,
        reject_text=True,
    )

    # 4) Optional OCR assist
    ocr_info = None
    if use_ocr:
        ocr_heading = ocr_find_heading(img)
        ocr_tabs = ocr_find_tab_row(img)

        if ocr_heading and ocr_tabs:
            ocr_heading_bottom = ocr_heading["bbox"][3]
            ocr_tab_y = ocr_tabs["y"]

            ocr_panel_top_est = ocr_heading_bottom + 10

            ocr_info = {
                "heading_bottom": ocr_heading_bottom,
                "tab_row_y": ocr_tab_y,
                "panel_top_est": ocr_panel_top_est,
            }

            # alignment scoring
            panel_top["ocr_alignment"] = 1.0 - min(
                abs(panel_top["y"] - ocr_panel_top_est) / 50.0, 1.0
            )

            # optional fallback if primary is weak
            if panel_top["confidence"] < 0.4:
                panel_top["y"] = int(ocr_panel_top_est)
                panel_top["method"] = "ocr_fallback"

    return {
        "heading_bottom": heading_bottom,
        "panel_top": panel_top,
        "tab_row": tab_row,
        "ocr": ocr_info,
    }


def detect_panel_top_comparison(img, x_positions, tab_row_y):

    expected_min = tab_row_y + 10
    expected_max = tab_row_y + 80

    threshold = 0.5

    for attempt in range(3):
        y, conf, grad = detect_edge_multi(img, x_positions, threshold)

        # Reject edges above tab row (COMPARISON text)
        if y < tab_row_y:
            threshold *= 0.8
            continue

        # Reject edges far below expected range (overshoot)
        if y > expected_max:
            threshold *= 0.8
            continue

        # Accept if inside expected range
        if expected_min <= y <= expected_max:
            return {
                "y": y,
                "confidence": conf,
                "method": "primary",
                "attempts": attempt + 1
            }

    # Fallback
    y_fallback = int((expected_min + expected_max) / 2)
    return {
        "y": y_fallback,
        "confidence": 0.3,
        "method": "fallback",
        "attempts": 3
    }


def classify_edge(grad_window):
    """
    Returns 'text' or 'panel' based on gradient shape.
    """
    import numpy as np

    width = len(grad_window)
    peak = np.max(grad_window)
    mean = np.mean(grad_window)
    std = np.std(grad_window)

    # Text edges are sharp spikes
    if peak > mean * 3 and std > mean * 2:
        return "text"

    # Panel edges are broader and smoother
    return "panel"


def find_vertical_edge(img, x_positions, fallback=True):
    y, conf = detect_edge_multi(img, x_positions)

    if conf < 0.4 and fallback:
        fb = fallback_edge(img)
        return fb

    return {
        "y": y,
        "confidence": conf,
        "method": "primary"
    }

def fallback_edge(img):
    # Example: look for known color band, or use template matching
    return {
        "y": img.shape[0] // 3,
        "confidence": 0.2,
        "method": "fallback"
    }

def detect_edge_multi(img, x_positions):
    columns = sample_columns(img, x_positions)

    ys = []
    confs = []

    for col in columns:
        y, c = detect_edge(col)
        ys.append(y)
        confs.append(c)

    # Median is more robust than mean
    y_final = int(np.median(ys))
    confidence = float(sum(confs) / len(confs))

    return y_final, confidence

def detect_edge(brightness):
    """
    Returns (y, confidence) for the strongest vertical gradient.
    """
    import numpy as np

    # 1. Compute gradient
    grad = np.abs(np.diff(brightness))

    # 2. Smooth
    kernel = np.ones(5) / 5
    grad_smooth = np.convolve(grad, kernel, mode='same')

    # 3. Find strongest edge
    y = int(np.argmax(grad_smooth))
    strength = grad_smooth[y]

    # 4. Normalize confidence
    confidence = float(strength / (np.max(grad_smooth) + 1e-6))

    return y, confidence

def sample_columns(img, x_positions):
    """
    Extracts vertical brightness arrays from multiple x positions.
    Returns a list of 1D arrays.
    """
    columns = []
    for x in x_positions:
        col = img[:, x]  # all rows at column x
        brightness = col.mean(axis=1)  # convert to grayscale
        columns.append(brightness)
    return columns
