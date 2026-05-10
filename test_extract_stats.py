# from table_service import extract_table, extract_battle_stats

# # Paste full OCR rows here (same as table test)
# from test_extract_table import rows

# -----------------------------------------
# Run table + stats
# -----------------------------------------

from visions.table_service import extract_battle_stats, extract_table

table = extract_table(rows)

# Build summary dict like your pipeline does
summary = {
    "player": {
        "losses": table[1]["player_value"],
        "gravely_wounded": table[2]["player_value"],
        "lightly_wounded": table[3]["player_value"],
        "remaining": table[4]["player_value"],
        "troop_tier": "VII"
    },
    "enemy": {
        "losses": table[1]["enemy_value"],
        "gravely_wounded": table[2]["enemy_value"],
        "lightly_wounded": table[3]["enemy_value"],
        "remaining": table[4]["enemy_value"],
        "troop_tier": "VII"
    }
}

stats = extract_battle_stats(rows, summary)

print("\n=== Parsed Stats ===\n")
for k, v in stats.items():
    print(f"{k}: {v}")
