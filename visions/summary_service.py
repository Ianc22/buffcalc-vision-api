# visions/summary_service.py

from visions.postprocess_service import extract_summary, find_remaining_index


def is_valid_report(table):
    # Must have at least 5 rows (troop + 4 summary rows)
    if len(table) < 5:
        return False, "incomplete_table"

    # Troop row must have labels
    if not table[0]["player_label"] or not table[0]["enemy_label"]:
        return False, "missing_troop_row"

    # Must contain Remaining row
    if find_remaining_index(table) is None:
        return False, "missing_remaining"

    # Troop row must have labels
    for row in table:
        label = (row["player_label"] or "") + " " + (row["enemy_label"] or "")
        t = label.lower()
        if "merits totals" in t or "méritos totales" in t:
            return False, "aggregate_report"

    return True, None


def build_summary(table, rows, battle_stats=None):
    """
    Wraps the final interpreted summary into a clean JSON structure.
    """

    summary = extract_summary(table, rows)
    valid, reason = is_valid_report(table)

    # Prefer OCR loss values from header
    player_loss = summary.get("power_change")
    enemy_loss = summary.get("enemy_power_change")

    # Fallback to calculated values
    if battle_stats:
        player_loss = player_loss or battle_stats.get("player_power_change")
        enemy_loss = enemy_loss or battle_stats.get("enemy_power_change")

    summary["player_loss"] = player_loss
    summary["enemy_loss"] = enemy_loss

    return {
        "valid": valid,
        "reason": reason,
        "summary": summary,
        "battle_stats": battle_stats or {},
        "raw_table": table
    }
