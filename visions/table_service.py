# visions/table_service.py

import re

TROOP_KEYWORDS = [
    "immortal", "pikemen", "spearmen", "archer", "bowman",
    "cavalry", "champion", "guard", "swordsman"
]

EXPECTED_LABELS = [
    "Losses",
    "Gravely Wounded",
    "Lightly Wounded",
    "Remaining"
]


def normalize_label(text):
    if not text:
        return None
    t = text.strip().lower()
    if t in ["méritos", "méritos totales"]:
        return "Merits"
    return text.strip()


def is_number(text):
    try:
        float(text.replace(",", "").replace(".", ""))
        return True
    except ValueError:
        return False

def is_rewards(label):
    if not label:
        return False
    t = label.lower()
    return "reward" in t

def is_troop_info(label):
    if not label:
        return False
    t = label.lower()
    return "troop info" in t

def is_merits_obtained(label):
    if not label:
        return False
    t = label.lower()
    return "merits obtained" in t

def normalize_number(text):
    if not text:
        return 0
    return int(text.replace(",", "").replace(".", ""))


def classify_cell(block):
    x = block["center_x"]
    if x < 400:
        return 1
    if x < 600:
        return 2
    if x < 800:
        return 3
    return 4


def extract_cell_value(blocks):
    if not blocks:
        return None, None

    texts = [b["text"].strip() for b in blocks]

    # Single block
    if len(texts) == 1:
        t = texts[0]
        if is_number(t):
            return None, normalize_number(t)
        return normalize_label(t), None

    # Multi-block: last numeric → value
    if is_number(texts[-1]):
        label = " ".join(texts[:-1])
        return normalize_label(label), normalize_number(texts[-1])

    # Otherwise label only
    return normalize_label(" ".join(texts)), None

TROOP_TIER_POWER = {
    "I": 1,
    "II": 2,
    "III": 3,
    "IV": 4,
    "V": 5,
    "VI": 6,
    "VII": 7,
    "VIII": 8,
    "IX": 9,
    "X": 10
}

def calculate_power_from_summary(side):
    losses = side["losses"]
    gravely = side["gravely_wounded"]
    lightly = side["lightly_wounded"]
    tier = side["troop_tier"]

    tier_power = TROOP_TIER_POWER.get(tier, 0)

    return -(losses + gravely + lightly) * tier_power


RATIO_RE = re.compile(r"\d+:\d+\+?")

SUMMARY_LABELS = [
    "losses",
    "gravely wounded",
    "lightly wounded",
    "remaining"
]

def clean_icon_prefix(label):
    if not label:
        return label

    lower = label.lower().strip()

    # If label ends with a known summary label, strip leading single-letter prefix
    for s in SUMMARY_LABELS:
        if lower.endswith(s):
            parts = label.split(" ", 1)
            if len(parts) == 2 and len(parts[0]) == 1 and parts[0].isalpha():
                return parts[1].strip()
            return label.strip()

    return label.strip()

def parse_power_value(text, is_loss=True):
    """
    Normalizes OCR'd power values like:
      "160,000", "160.000", "160 000", "160000", "-160,000", "160000+"
    Ensures the result is always a negative integer when is_loss=True.
    """
    if not text:
        return None

    # Remove all formatting noise
    cleaned = re.sub(r"[^\d+-]", "", text)

    # If OCR dropped the minus, force negative
    if cleaned.isdigit():
        cleaned = "-" + cleaned

    # If it already has + or -, leave it
    if cleaned.lstrip("+-").isdigit():
        val = int(cleaned)
        return -abs(val) if is_loss else val

    return None


def is_header_name_row(player_label, enemy_label, before_troop_row=True):
    """
    Only skip rows BEFORE the troop row.
    After troop row, everything is table content.
    """

    if not before_troop_row:
        return False

    pl = (player_label or "").strip()
    el = (enemy_label or "").strip()

    # Garbage row
    if (pl and not any(c.isalpha() for c in pl)) and (not el or not any(c.isalpha() for c in el)):
        return True

    # Name row
    pl_l = pl.lower()
    el_l = el.lower()

    if pl and el and \
       not any(k in pl_l for k in TROOP_KEYWORDS) and \
       not any(k in el_l for k in TROOP_KEYWORDS):
        return True

    return False


def extract_table(rows):
    table = []
    structured_rows = []
    troop_row_index = None

    # -----------------------------
    # Pass 0: Filter out non-table rows
    # -----------------------------
    filtered_rows = []
    for r in rows:
        texts = [b["text"] for b in r["blocks"]]
        joined = " ".join(texts).lower()

        if re.search(r"\(\d+[,\.]?\d*\)", joined):
            continue
        if re.search(r"\d+:\d+\+?", joined):
            continue
        if "reward" in joined:
            continue
        if "troop info" in joined:
            continue
        if "merits obtained" in joined:
            continue

        filtered_rows.append(r)

    # -----------------------------
    # Pass 1: classify blocks into cells
    # -----------------------------
    for r in filtered_rows:
        cells = {1: [], 2: [], 3: [], 4: []}
        for b in r["blocks"]:
            cell = classify_cell(b)
            cells[cell].append(b)
        structured_rows.append(cells)

    # -----------------------------
    # Pass 2: extract label/value per cell
    # -----------------------------
    for i, cells in enumerate(structured_rows):
        p_label, p_value = extract_cell_value(cells[1])
        p2_label, p2_value = extract_cell_value(cells[2])
        e_label, e_value = extract_cell_value(cells[3])
        e2_label, e2_value = extract_cell_value(cells[4])

        player_label = clean_icon_prefix(p_label or p2_label)
        player_value = p_value or p2_value or 0
        enemy_label = clean_icon_prefix(e_label or e2_label)
        enemy_value = e_value or e2_value or 0

        # Skip header/name rows BEFORE troop row
        before_troop = troop_row_index is None
        if is_header_name_row(player_label, enemy_label, before_troop):
            continue

        # Detect troop row
        if player_label and enemy_label:
            if any(k in player_label.lower() for k in TROOP_KEYWORDS) or \
               any(k in enemy_label.lower() for k in TROOP_KEYWORDS):
                troop_row_index = i

        # Detect Remaining row even if only one side has the label
        if (player_label and "remaining" in player_label.lower()) or \
        (enemy_label and "remaining" in enemy_label.lower()):
            row_label = "Remaining"
        else:
            # Unified row_label
            if player_label == enemy_label:
                row_label = player_label
            else:
                row_label = "troop"


        table.append({
            "row_label": row_label,
            "player_label": player_label if row_label == "troop" else None,
            "player_value": player_value,
            "enemy_label": enemy_label if row_label == "troop" else None,
            "enemy_value": enemy_value
        })

    # -----------------------------
    # Pass 3: expected label fallback
    # -----------------------------
    if troop_row_index is not None:
        label_index = 0
        for i in range(1, len(table)):
            row = table[i]

            if label_index >= 4:
                break

            # The row Labels
            expected = EXPECTED_LABELS[label_index]

            # Assign row label if missing
            if row["row_label"] is None:
                row["row_label"] = expected

            # Ensure numeric values
            if row["player_value"] is None:
                row["player_value"] = 0
            if row["enemy_value"] is None:
                row["enemy_value"] = 0

            label_index += 1

    return table

def extract_battle_stats(rows, summary=None):
    """
    Extracts:
      - player_power_loss
      - enemy_power_loss
      - casualty_ratio

    OCR is used ONLY for casualty ratio.
    Power loss is ALWAYS computed from the summary table.
    """

    stats = {
        "player_power_loss": None,
        "enemy_power_loss": None,
        "casualty_ratio": None
    }

    for row in rows:
        # Accept both {"blocks": [...]} and flat blocks
        blocks = row.get("blocks") if isinstance(row, dict) else None
        if blocks is None:
            blocks = [row]  # treat row as a single block

        texts = [b["text"] for b in blocks]
        joined = " ".join(texts).lower()

        if re.search(r"\(\d+[,\.]?\d*\)", joined):
            continue

        for t in texts:
            m = RATIO_RE.search(t)
            if m:
                stats["casualty_ratio"] = m.group(0)
                break

        if stats["casualty_ratio"] is not None:
            break

    # Power loss always from summary
    if summary:
        stats["player_power_loss"] = calculate_power_from_summary(summary["player"])
        stats["enemy_power_loss"] = calculate_power_from_summary(summary["enemy"])

    return stats


def extract_battle_statsOld(rows, summary=None):
    stats = {
        "player_power_loss": None,
        "enemy_power_loss": None,
        "casualty_ratio": None
    }

    # -----------------------------
    # Pass 1: Extract casualty ratio from OCR
    # -----------------------------
    for row in rows:
        texts = [b["text"] for b in row["blocks"]]
        joined = " ".join(texts).lower()

        # Skip coordinate rows like "(259,816)"
        if re.search(r"\(\d+[,\.]?\d*\)", joined):
            continue

        # Look for ratio pattern "1:10+"
        for t in texts:
            m = RATIO_RE.search(t)
            if m:
                stats["casualty_ratio"] = m.group(0)
                break

        if stats["casualty_ratio"] is not None:
            break

    # -----------------------------
    # Pass 2: Deterministic power-loss calculation
    # -----------------------------
    if summary:
        player = summary["player"]
        enemy = summary["enemy"]

        # Always compute — OCR is unreliable for power loss
        stats["player_power_loss"] = calculate_power_from_summary(player)
        stats["enemy_power_loss"] = calculate_power_from_summary(enemy)

    return stats
