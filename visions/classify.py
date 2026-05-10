# visions/classify.py

# ✔ classify_screenshot(blocks)
# ✔ find_header_anchor_y(blocks)
# ✔ crop_body(img, anchor_y)

from dataclasses import dataclass

from visions.shared.side_block_finder import detect_container_bounds_with_edges
# from visions.pipeline.vision_pipeline import detect_container_bounds_with_edges


@dataclass
class ClassificationResult:
    type: str
    container_top: int | None = None
    container_left: int | None = None


def classify_screenshot(img, blocks):
    text = " ".join(b["text"].lower() for b in blocks)

    mailbox_shell_keys = [
        "military", "scout", "alliance", "imperial decree",
        "govt decree", "system", "favorites"
    ]

    summary_keys = [
        "casualty ratio", "remaining", "losses",
        "gravely wounded", "lightly wounded", "rewards"
    ]

    comparison_keys = [
        "comparison", "attack", "defense", "buff",
        "skill", "stats", "battle duration"
    ]

    has_mailbox_shell = any(k in text for k in mailbox_shell_keys)

    # -----------------------------
    # MAILBOX BRANCH
    # -----------------------------
    if has_mailbox_shell:

        # Mailbox can contain SUMMARY but never COMPARISON
        if any(k in text for k in summary_keys):
            top, left = detect_container_bounds_with_edges(img, blocks)
            return ClassificationResult("summary", top, left)

        # Otherwise it's just mailbox list view
        return ClassificationResult("mailbox")

    # -----------------------------
    # NON-MAILBOX BRANCH
    # -----------------------------
    # Comparison only valid outside mailbox
    if any(k in text for k in comparison_keys):
        top, left = detect_container_bounds_with_edges(img, blocks)
        return ClassificationResult("comparison", top, left)

    # Summary can also appear outside mailbox (arena, battle records)
    if any(k in text for k in summary_keys):
        top, left = detect_container_bounds_with_edges(img, blocks)
        return ClassificationResult("summary", top, left)

    return ClassificationResult("unknown")
