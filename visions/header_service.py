# visions/header_service.py

import re

TRIBE_KEYWORDS = [
    "tribe", "barbarian", "barbarian camp", "common tribe",
    "savage tribe", "elite tribe", "monster"
]

PLAYER_TROOP_KEYWORDS = [
    "immortal", "pikemen", "spearmen", "archer", "bowman",
    "cavalry", "champion", "guard", "swordsman"
]

LOSS_REGEX = re.compile(r"^-?\s*\d{3,}$")


# ---------------------------------------------------------
# Loss extraction (OCR → preferred)
# ---------------------------------------------------------
def extract_loss_value(text):
    """
    Extracts a loss value from OCR text.
    Handles:
      - "17,406"
      - "-17,406"
      - "960,000"
      - "17406"
    Always returns a negative integer.
    """
    if not text:
        return None

    cleaned = text.replace(",", "").strip()

    if LOSS_REGEX.match(cleaned):
        try:
            value = int(cleaned)
            return -abs(value)
        except:
            return None

    return None


# ---------------------------------------------------------
# Existing helpers (unchanged)
# ---------------------------------------------------------
def detect_enemy_type(enemy_name, enemy_guild, enemy_level):
    if enemy_guild:
        return "Player"
    if enemy_level is not None:
        return "Tribe"
    if enemy_name:
        low = enemy_name.lower()
        if any(k in low for k in TRIBE_KEYWORDS):
            return "Tribe"
    return "Player"


def extract_enemy_empire_id(text):
    if not text:
        return None
    m = re.search(r"#\s*(\d{1,4})", text.replace(" ", ""))
    return f"#{m.group(1)}" if m else None


def detect_battle_type(enemy_type):
    return "pvp" if enemy_type == "Player" else "pve"


def sanitize_empire_id(raw):
    if not raw:
        return None

    m = re.search(r"#\s*(\d+)", raw)
    if m:
        return f"#{m.group(1)}"

    digits = re.sub(r"\D", "", raw)
    return f"#{digits}" if digits else None

def extract_guild_tag(text):
    """
    Extracts a 3-letter guild tag from messy OCR.
    Handles:
      - missing leading '['
      - missing trailing ']'
      - glued to player name
      - stray characters before/after
    """

    # Normalize brackets
    t = text.strip()

    # Case 1: Perfect or missing leading bracket: TSL], [TSL], [TSL
    m = re.search(r"\[?([A-Z]{3})\]?", t)
    if m:
        return m.group(1)

    # Case 2: Glued to name: TSLTashen, ITSL]Tashen
    m = re.match(r"([A-Z]{3})[^A-Z]", t)
    if m:
        return m.group(1)

    return None


def split_guild_and_name(text):
    """
    Returns (guild_tag, name)
    """
    t = text.strip()

    guild = extract_guild_tag(t)

    if guild:
        # Remove the guild tag from the text
        t = re.sub(r"\[?%s\]?" % guild, "", t)
        t = t.lstrip("]").lstrip("[")  # clean leftover brackets
        name = t.strip()
        return guild, name

    return None, t


def split_enemy_level_and_name(text):
    if not text:
        return None, None
    t = text.strip()
    m = re.match(r"(lv\.?\s*(\d+))\s*(.*)", t, re.IGNORECASE)
    if m:
        level_num = int(m.group(2))   # the number
        name = m.group(3) or None     # the actual name
        return level_num, name
    return None, text


def normalize_enemy_name(name):
    """
    Cleans OCR'd enemy names like:
      "EliteTribe", "CommonTribe", "BarbarianCamp",
      "ELITETRIBE", "EliteTRIBE", "Commontribe"
    """

    if not name:
        return name

    t = name.strip()

    # 1. Fix ALLCAPS → Title Case
    if t.isupper():
        t = t.title()

    # 2. Insert spaces before capital letters (camelCase / PascalCase)
    t = re.sub(r'(?<=[a-zA-Z])(?=[A-Z])', ' ', t)
    # 3. Normalize multiple spaces
    t = re.sub(r'\s+', ' ', t).strip()
    # 4. Capitalize each word properly
    t = " ".join(w.capitalize() for w in t.split())

    return t


def extract_header(rows):
    """
    Extracts header information from the first few OCR rows.
    Handles:
      - empire ID (#076, ##076)
      - player name + guild
      - enemy name + level
      - power loss values
      - casualty ratio
    """

    header = {
        "empire_id": None,
        "player_name": None,
        "enemy_name": None,
        "power_change": None,
        "enemy_power_change": None,
        "guild_tag": None,
        "enemy_guild_tag": None,
        "enemy_level": None,
        "enemy_type": None,
        "battle_type": None,
        "enemy_empire_id": None,
        "casualty_ratio": None
    }

    header_rows = rows[:4]

    for row in header_rows:
        texts = [b["text"] for b in row.get("blocks", [])]
        if not texts:
            continue

        t = texts[0].strip()

        # ---------------------------------------------------------
        # Skip coordinate noise
        # ---------------------------------------------------------
        if len(texts) == 1 and re.match(r"\(?\d{3,},\d{3,}\)?", t):
            continue

        # ---------------------------------------------------------
        # Empire ID row (#076, ##076)
        # ---------------------------------------------------------
        if len(texts) == 1 and re.fullmatch(r"#{1,2}\d{1,3}", t):
            header["empire_id"] = t.lstrip("#")
            continue

        # ---------------------------------------------------------
        # Power loss row (player or enemy)
        # e.g. "-17.406", "960.000"
        # ---------------------------------------------------------
        if len(texts) == 1:
            loss = extract_loss_value(t)
            if loss is not None:
                if header["power_change"] is None:
                    header["power_change"] = loss
                else:
                    header["enemy_power_change"] = loss
                continue

        # ---------------------------------------------------------
        # Player / Enemy name row (2-block format)
        # ---------------------------------------------------------
        if len(texts) == 2:
            left_raw, right_raw = texts

            # Fix missing leading '[' in guild tags
            if "]" in left_raw and "[" not in left_raw:
                left_raw = "[" + left_raw
            if "]" in right_raw and "[" not in right_raw:
                right_raw = "[" + right_raw

            guild, player_name = split_guild_and_name(left_raw)
            enemy_guild, enemy_name_raw = split_guild_and_name(right_raw)

            level, enemy_name_clean = split_enemy_level_and_name(enemy_name_raw)

            if enemy_guild is None:
                enemy_name_clean = normalize_enemy_name(enemy_name_clean)

            header["guild_tag"] = guild
            header["player_name"] = player_name
            header["enemy_guild_tag"] = enemy_guild
            header["enemy_level"] = level
            header["enemy_name"] = enemy_name_clean

            enemy_type = detect_enemy_type(enemy_name_clean, enemy_guild, level)
            header["enemy_type"] = enemy_type
            header["battle_type"] = detect_battle_type(enemy_type)

            if enemy_type == "Player":
                header["enemy_empire_id"] = extract_enemy_empire_id(right_raw)

            continue

        # ---------------------------------------------------------
        # Single-block enemy name row (Lv.35CommonTribe)
        # ---------------------------------------------------------
        if len(texts) == 1 and t.lower().startswith("lv."):
            level, name = split_enemy_level_and_name(t)
            header["enemy_level"] = level
            header["enemy_name"] = normalize_enemy_name(name)

            enemy_type = detect_enemy_type(name, None, level)
            header["enemy_type"] = enemy_type
            header["battle_type"] = detect_battle_type(enemy_type)
            continue

        # ---------------------------------------------------------
        # Casualty ratio row
        # ---------------------------------------------------------
        m = re.search(r"\b\d+:\d+\+?\b", t)
        if m:
            header["casualty_ratio"] = m.group(0)
            continue

    return header
