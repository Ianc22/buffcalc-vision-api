# visions/shared/compare_service.py

def compare_summaries(b1: dict, b2: dict) -> dict:
    """
    Compare two battle summaries and return a structured diff.
    This is intentionally simple — expand later as needed.
    """

    comparison = {}

    # Compare numeric fields
    numeric_keys = [
        "kills", "losses", "power_lost", "power_destroyed",
        "healing", "wounded", "dead"
    ]

    for key in numeric_keys:
        v1 = b1.get(key)
        v2 = b2.get(key)

        if isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
            comparison[key] = {
                "battle_1": v1,
                "battle_2": v2,
                "difference": v1 - v2,
            }

    # Compare hero lineups if present
    if "heroes" in b1 and "heroes" in b2:
        comparison["heroes"] = {
            "battle_1": b1["heroes"],
            "battle_2": b2["heroes"],
        }

    return comparison
