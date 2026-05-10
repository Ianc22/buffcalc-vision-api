# Load your saved crop_blocks from a JSON or inline
# Example: from a file
import json

from visions.header_service import extract_header
from visions.postprocess_service import extract_summary
from visions.row_service import merge_blocks_into_rows
from visions.shared.logger import debug_log
from visions.table_service import extract_battle_stats, extract_table

with open("test_crop_blocks.json", "r") as f:
    crop_blocks = json.load(f)

# Or paste inline for quick testing
crop_blocks =  [
        {
                "text": "￥#076",
                "confidence": 0.8160734176635742,
                "center_x": 189.0,
                "center_y": 54.75,
                "bbox": [
                        155.0,
                        42.0,
                        223.0,
                        68.0
                ],
                "quad": [
                        [
                                155.0,
                                45.0
                        ],
                        [
                                222.0,
                                42.0
                        ],
                        [
                                223.0,
                                64.0
                        ],
                        [
                                156.0,
                                68.0
                        ]
                ]
        },
        {
                "text": "ITSLTashen",
                "confidence": 0.9379116296768188,
                "center_x": 215.5,
                "center_y": 90.0,
                "bbox": [
                        151.0,
                        77.0,
                        280.0,
                        103.0
                ],
                "quad": [
                        [
                                151.0,
                                77.0
                        ],
                        [
                                280.0,
                                77.0
                        ],
                        [
                                280.0,
                                103.0
                        ],
                        [
                                151.0,
                                103.0
                        ]
                ]
        },
        {
                "text": "LV.35CommonTribe",
                "confidence": 0.9633356332778931,
                "center_x": 795.5,
                "center_y": 89.5,
                "bbox": [
                        691.0,
                        79.0,
                        900.0,
                        100.0
                ],
                "quad": [
                        [
                                691.0,
                                79.0
                        ],
                        [
                                900.0,
                                79.0
                        ],
                        [
                                900.0,
                                100.0
                        ],
                        [
                                691.0,
                                100.0
                        ]
                ]
        },
        {
                "text": "-17.406",
                "confidence": 0.9588032364845276,
                "center_x": 231.5,
                "center_y": 132.0,
                "bbox": [
                        187.0,
                        121.0,
                        276.0,
                        143.0
                ],
                "quad": [
                        [
                                187.0,
                                121.0
                        ],
                        [
                                276.0,
                                121.0
                        ],
                        [
                                276.0,
                                143.0
                        ],
                        [
                                187.0,
                                143.0
                        ]
                ]
        },
        {
                "text": "1:10+",
                "confidence": 0.9756594896316528,
                "center_x": 525.5,
                "center_y": 135.5,
                "bbox": [
                        493.0,
                        124.0,
                        558.0,
                        147.0
                ],
                "quad": [
                        [
                                493.0,
                                124.0
                        ],
                        [
                                558.0,
                                124.0
                        ],
                        [
                                558.0,
                                147.0
                        ],
                        [
                                493.0,
                                147.0
                        ]
                ]
        },
        {
                "text": "C000°096",
                "confidence": 0.8410818576812744,
                "center_x": 835.5,
                "center_y": 131.5,
                "bbox": [
                        767.0,
                        118.0,
                        904.0,
                        145.0
                ],
                "quad": [
                        [
                                767.0,
                                118.0
                        ],
                        [
                                904.0,
                                118.0
                        ],
                        [
                                904.0,
                                145.0
                        ],
                        [
                                767.0,
                                145.0
                        ]
                ]
        },
        {
                "text": "259.816)",
                "confidence": 0.8716663122177124,
                "center_x": 83.5,
                "center_y": 156.0,
                "bbox": [
                        46.0,
                        147.0,
                        121.0,
                        165.0
                ],
                "quad": [
                        [
                                46.0,
                                147.0
                        ],
                        [
                                121.0,
                                147.0
                        ],
                        [
                                121.0,
                                165.0
                        ],
                        [
                                46.0,
                                165.0
                        ]
                ]
        },
        {
                "text": "Casualty Ratio",
                "confidence": 0.9446930289268494,
                "center_x": 526.0,
                "center_y": 165.25,
                "bbox": [
                        457.0,
                        154.0,
                        595.0,
                        177.0
                ],
                "quad": [
                        [
                                457.0,
                                155.0
                        ],
                        [
                                595.0,
                                154.0
                        ],
                        [
                                595.0,
                                175.0
                        ],
                        [
                                457.0,
                                177.0
                        ]
                ]
        },
        {
                "text": "261826)",
                "confidence": 0.9678876996040344,
                "center_x": 973.5,
                "center_y": 156.0,
                "bbox": [
                        936.0,
                        147.0,
                        1011.0,
                        165.0
                ],
                "quad": [
                        [
                                936.0,
                                147.0
                        ],
                        [
                                1011.0,
                                147.0
                        ],
                        [
                                1011.0,
                                165.0
                        ],
                        [
                                936.0,
                                165.0
                        ]
                ]
        },
        {
                "text": "PersianImmortal",
                "confidence": 0.9248817563056946,
                "center_x": 212.0,
                "center_y": 235.5,
                "bbox": [
                        125.0,
                        225.0,
                        299.0,
                        246.0
                ],
                "quad": [
                        [
                                125.0,
                                225.0
                        ],
                        [
                                299.0,
                                225.0
                        ],
                        [
                                299.0,
                                246.0
                        ],
                        [
                                125.0,
                                246.0
                        ]
                ]
        },
        {
                "text": "133100",
                "confidence": 0.9971950650215149,
                "center_x": 457.0,
                "center_y": 233.5,
                "bbox": [
                        417.0,
                        222.0,
                        497.0,
                        245.0
                ],
                "quad": [
                        [
                                417.0,
                                222.0
                        ],
                        [
                                497.0,
                                222.0
                        ],
                        [
                                497.0,
                                245.0
                        ],
                        [
                                417.0,
                                245.0
                        ]
                ]
        },
        {
                "text": "VII Champion Pikemen",
                "confidence": 0.9631943702697754,
                "center_x": 725.0,
                "center_y": 233.75,
                "bbox": [
                        602.0,
                        220.0,
                        848.0,
                        248.0
                ],
                "quad": [
                        [
                                602.0,
                                220.0
                        ],
                        [
                                848.0,
                                221.0
                        ],
                        [
                                848.0,
                                248.0
                        ],
                        [
                                602.0,
                                246.0
                        ]
                ]
        },
        {
                "text": "160.000",
                "confidence": 0.9845430254936218,
                "center_x": 970.5,
                "center_y": 233.5,
                "bbox": [
                        930.0,
                        222.0,
                        1011.0,
                        245.0
                ],
                "quad": [
                        [
                                930.0,
                                222.0
                        ],
                        [
                                1011.0,
                                222.0
                        ],
                        [
                                1011.0,
                                245.0
                        ],
                        [
                                930.0,
                                245.0
                        ]
                ]
        },
        {
                "text": "Losses",
                "confidence": 0.9950849413871765,
                "center_x": 119.5,
                "center_y": 324.0,
                "bbox": [
                        86.0,
                        311.0,
                        153.0,
                        337.0
                ],
                "quad": [
                        [
                                87.0,
                                311.0
                        ],
                        [
                                153.0,
                                314.0
                        ],
                        [
                                152.0,
                                337.0
                        ],
                        [
                                86.0,
                                334.0
                        ]
                ]
        },
        {
                "text": "160.000",
                "confidence": 0.9178539514541626,
                "center_x": 969.5,
                "center_y": 323.5,
                "bbox": [
                        932.0,
                        312.0,
                        1007.0,
                        335.0
                ],
                "quad": [
                        [
                                932.0,
                                312.0
                        ],
                        [
                                1007.0,
                                312.0
                        ],
                        [
                                1007.0,
                                335.0
                        ],
                        [
                                932.0,
                                335.0
                        ]
                ]
        },
        {
                "text": "Gravely Wounded",
                "confidence": 0.9583147168159485,
                "center_x": 172.5,
                "center_y": 379.0,
                "bbox": [
                        80.0,
                        368.0,
                        265.0,
                        390.0
                ],
                "quad": [
                        [
                                80.0,
                                368.0
                        ],
                        [
                                265.0,
                                368.0
                        ],
                        [
                                265.0,
                                390.0
                        ],
                        [
                                80.0,
                                390.0
                        ]
                ]
        },
        {
                "text": "580",
                "confidence": 0.9967846870422363,
                "center_x": 481.0,
                "center_y": 380.5,
                "bbox": [
                        462.0,
                        367.0,
                        500.0,
                        394.0
                ],
                "quad": [
                        [
                                462.0,
                                367.0
                        ],
                        [
                                500.0,
                                367.0
                        ],
                        [
                                500.0,
                                394.0
                        ],
                        [
                                462.0,
                                394.0
                        ]
                ]
        },
        {
                "text": "Gravely Wounded",
                "confidence": 0.9913274049758911,
                "center_x": 692.5,
                "center_y": 379.0,
                "bbox": [
                        598.0,
                        368.0,
                        787.0,
                        390.0
                ],
                "quad": [
                        [
                                598.0,
                                368.0
                        ],
                        [
                                787.0,
                                368.0
                        ],
                        [
                                787.0,
                                390.0
                        ],
                        [
                                598.0,
                                390.0
                        ]
                ]
        },
        {
                "text": "M Lightly Wounded",
                "confidence": 0.9183419346809387,
                "center_x": 148.0,
                "center_y": 432.5,
                "bbox": [
                        38.0,
                        419.0,
                        258.0,
                        446.0
                ],
                "quad": [
                        [
                                38.0,
                                419.0
                        ],
                        [
                                258.0,
                                419.0
                        ],
                        [
                                258.0,
                                446.0
                        ],
                        [
                                38.0,
                                446.0
                        ]
                ]
        },
        {
                "text": "2.321",
                "confidence": 0.9375272989273071,
                "center_x": 470.0,
                "center_y": 435.0,
                "bbox": [
                        441.0,
                        421.0,
                        499.0,
                        449.0
                ],
                "quad": [
                        [
                                441.0,
                                421.0
                        ],
                        [
                                499.0,
                                421.0
                        ],
                        [
                                499.0,
                                449.0
                        ],
                        [
                                441.0,
                                449.0
                        ]
                ]
        },
        {
                "text": "M Lightly Wounded",
                "confidence": 0.9089417457580566,
                "center_x": 670.0,
                "center_y": 433.5,
                "bbox": [
                        560.0,
                        420.0,
                        780.0,
                        447.0
                ],
                "quad": [
                        [
                                560.0,
                                420.0
                        ],
                        [
                                780.0,
                                420.0
                        ],
                        [
                                780.0,
                                447.0
                        ],
                        [
                                560.0,
                                447.0
                        ]
                ]
        },
        {
                "text": "Remaining",
                "confidence": 0.9964365363121033,
                "center_x": 137.25,
                "center_y": 489.5,
                "bbox": [
                        77.0,
                        475.0,
                        197.0,
                        504.0
                ],
                "quad": [
                        [
                                78.0,
                                475.0
                        ],
                        [
                                197.0,
                                478.0
                        ],
                        [
                                197.0,
                                504.0
                        ],
                        [
                                77.0,
                                501.0
                        ]
                ]
        },
        {
                "text": "130,199",
                "confidence": 0.9637232422828674,
                "center_x": 458.5,
                "center_y": 489.5,
                "bbox": [
                        417.0,
                        476.0,
                        500.0,
                        503.0
                ],
                "quad": [
                        [
                                417.0,
                                476.0
                        ],
                        [
                                500.0,
                                476.0
                        ],
                        [
                                500.0,
                                503.0
                        ],
                        [
                                417.0,
                                503.0
                        ]
                ]
        },
        {
                "text": "Remaining",
                "confidence": 0.9960787892341614,
                "center_x": 661.25,
                "center_y": 489.5,
                "bbox": [
                        603.0,
                        475.0,
                        720.0,
                        504.0
                ],
                "quad": [
                        [
                                603.0,
                                475.0
                        ],
                        [
                                720.0,
                                478.0
                        ],
                        [
                                719.0,
                                504.0
                        ],
                        [
                                603.0,
                                501.0
                        ]
                ]
        },
        {
                "text": "REWARDS",
                "confidence": 0.9861599802970886,
                "center_x": 113.0,
                "center_y": 568.5,
                "bbox": [
                        48.0,
                        556.0,
                        178.0,
                        581.0
                ],
                "quad": [
                        [
                                48.0,
                                556.0
                        ],
                        [
                                178.0,
                                556.0
                        ],
                        [
                                178.0,
                                581.0
                        ],
                        [
                                48.0,
                                581.0
                        ]
                ]
        }
]

# Step 1: Merge rows
try:
    rows = merge_blocks_into_rows(crop_blocks)
    debug_log(f"Row merge → {len(rows)} rows")
except Exception as e:
    debug_log(f"Row merge failed: {e}")
    rows = []

# Step 2: Extract header
try:
    header = extract_header(rows)
    debug_log("Header extracted:", header)
except Exception as e:
    debug_log(f"Header extraction failed: {e}")
    header = {}

# Step 3: Extract table
try:
    table = extract_table(rows)
    debug_log("Table extracted:", table)
except Exception as e:
    debug_log(f"Table extraction failed: {e}")
    table = []

# Step 4: Extract summary
try:
    summary = extract_summary(table, rows)
    debug_log("Summary extracted:", summary)
except Exception as e:
    debug_log(f"Summary extraction failed: {e}")
    summary = {}

# Step 5: Extract stats
try:
    stats = extract_battle_stats(rows, summary)
    debug_log("Battle stats extracted:", stats)
except Exception as e:
    debug_log(f"Stats extraction failed: {e}")
    stats = {}

# Final output
print("\n=== Final Test Output ===")
print("Header:", header)
print("Table:", table)
print("Summary:", summary)
print("Stats:", stats)


# 🧩 Notes
# You can save crop_blocks from any pipeline run using json.dump() and load them here.

# This lets you test parsing stages in isolation without needing to re-run OCR or cropping.

# You can also inject mock blocks manually to test edge cases.
