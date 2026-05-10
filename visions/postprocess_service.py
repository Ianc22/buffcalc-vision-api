# visions/postprocess_service.py

import re

ROMAN_RE = re.compile(r"^(i|ii|iii|iv|v|vi|vii|viii|ix|x)\b", re.IGNORECASE)


# ---------------------------------------------------------
# Tier detection
# ---------------------------------------------------------

def is_icon_tier(label):
    """
    Returns True if the troop tier is shown as an icon instead of Roman numerals.
    """
    if not label:
        return False
    return not bool(ROMAN_RE.match(label.strip()))


def extract_tier(label):
    """
    Extracts Roman numeral tier (I–X) or returns mixed/unknown.
    OCR‑robust version.
    """
    if not label:
        return "mixed_or_unknown"

    clean = label.strip().lower()
    clean = clean.replace("l", "i")  # OCR fix

    m = ROMAN_RE.match(clean)
    return m.group(0).upper() if m else "mixed_or_unknown"


# ---------------------------------------------------------
# PvP detection
# ---------------------------------------------------------

def detect_pvp(rows):
    """
    Detects PvP by checking for two empire IDs in the first row.
    OCR‑robust version.
    """
    if not rows:
        return False

    first = rows[0]

    # Accept both wrapped and flat rows
    blocks = first.get("blocks") if isinstance(first, dict) else [first]

    empire_tags = 0

    for b in blocks:
        text = b["text"]
        clean = re.sub(r"[^#0-9]", "", text)

        if clean.startswith("#") and len(clean) >= 3:
            empire_tags += 1

    return empire_tags >= 2

def detect_pvpOld(rows):
    """
    Detects PvP by checking for two empire IDs in the first row.
    OCR‑robust version.
    """
    if not rows or not rows[0]["blocks"]:
        return False

    empire_tags = 0

    for b in rows[0]["blocks"]:
        text = b["text"]
        clean = re.sub(r"[^#0-9]", "", text)

        if clean.startswith("#") and len(clean) >= 3:
            empire_tags += 1

    return empire_tags >= 2


# ---------------------------------------------------------
# Table helpers
# ---------------------------------------------------------

def find_remaining_index(table):
    for i, row in enumerate(table):
        if row.get("row_label") == "Remaining":
            return i
    return None


def classify_post_remaining_row(table, remaining_index):
    if remaining_index is None or remaining_index + 1 >= len(table):
        return "unknown"

    row = table[remaining_index + 1]
    label = row.get("player_label") or row.get("enemy_label")

    if not label:
        return "unknown"

    t = label.lower()

    if "merits obtained" in t:
        return "merits_obtained"
    if "troop info" in t:
        return "troop_info"
    if "reward" in t:
        return "rewards"

    return "unknown"


def extract_merits(table, remaining_index):
    idx = remaining_index + 2
    if idx >= len(table):
        return 0, 0

    row = table[idx]
    return row.get("player_value", 0), row.get("enemy_value", 0)


# ---------------------------------------------------------
# Summary extraction
# ---------------------------------------------------------

def extract_summary(table, rows):
    """
    Produces a structured summary of the battle table.
    """

    if not table:
        return {"error": "empty_table"}

    report_type = "pvp" if detect_pvp(rows) else "pve"
    remaining_index = find_remaining_index(table)
    post_type = classify_post_remaining_row(table, remaining_index)

    troop_row = table[0]

    # Position‑independent rows
    def get_row(label):
        return next((r for r in table if r.get("row_label") == label), None)

    losses = get_row("Losses")
    gravely = get_row("Gravely Wounded")
    lightly = get_row("Lightly Wounded")
    remaining = get_row("Remaining")

    if not all([losses, gravely, lightly, remaining]):
        return {"error": "incomplete_table", "table": table}

    # Tier detection
    player_label = troop_row.get("player_label")
    enemy_label = troop_row.get("enemy_label")

    player_tier = extract_tier(player_label)
    enemy_tier = extract_tier(enemy_label)

    # Merits
    merits_player = 0
    merits_enemy = 0

    if report_type == "pvp" and post_type == "merits_obtained":
        merits_player, merits_enemy = extract_merits(table, remaining_index)

    # Confidence
    confidence = compute_postprocess_confidence(
        losses, gravely, lightly, remaining,
        player_tier, enemy_tier,
        report_type, post_type
    )

    return {
        "report_type": report_type,
        "troop_tier": player_tier if player_tier == enemy_tier else "mixed",
        "player": {
            "troop_label": player_label,
            "troop_tier": player_tier,
            "is_icon_tier": is_icon_tier(player_label),
            "losses": losses["player_value"],
            "gravely_wounded": gravely["player_value"],
            "lightly_wounded": lightly["player_value"],
            "remaining": remaining["player_value"],
            "merits": merits_player
        },
        "enemy": {
            "troop_label": enemy_label,
            "troop_tier": enemy_tier,
            "is_icon_tier": is_icon_tier(enemy_label),
            "losses": losses["enemy_value"],
            "gravely_wounded": gravely["enemy_value"],
            "lightly_wounded": lightly["enemy_value"],
            "remaining": remaining["enemy_value"],
            "merits": merits_enemy
        },
        "confidence": confidence
    }


# ---------------------------------------------------------
# Confidence scoring
# ---------------------------------------------------------

def compute_postprocess_confidence(losses, gravely, lightly, remaining,
                                   player_tier, enemy_tier,
                                   report_type, post_type):
    """
    Simple heuristic confidence score for postprocess summary.
    """

    score = 1.0

    # Missing values reduce confidence
    if any(v is None for v in [
        losses, gravely, lightly, remaining
    ]):
        score *= 0.5

    # Mixed tiers reduce confidence
    if player_tier != enemy_tier:
        score *= 0.8

    # PvP but no merits row
    if report_type == "pvp" and post_type != "merits_obtained":
        score *= 0.8

    return round(score, 3)
