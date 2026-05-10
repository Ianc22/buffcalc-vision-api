# test_full_pipeline.py
from header_service import extract_header
from table_service import extract_battle_stats, extract_table
from test_extract_table import rows

print("\n=== FULL PIPELINE TEST ===\n")

header = extract_header(rows)
table = extract_table(rows)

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

print("Header:")
for k, v in header.items():
    print(f"  {k}: {v}")

print("\nStats:")
for k, v in stats.items():
    print(f"  {k}: {v}")

print("\nTable:")
for i, row in enumerate(table):
    print(f"Row {i+1}: {row}")
