# test_detect_lineup.py
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from visions.shared.hashing import build_hero_hashes

print(sys.executable)

from visions.lineup.lineup_extractor import (
    crop_portrait_region,
    detect_lineup_from_image,
    extract_headshot,
)

DEBUG_DIR = Path("debug_output")
DEBUG_DIR.mkdir(exist_ok=True)

def save_debug_detections(img, detections):
    """
    Saves each detected portrait crop and its headshot.
    """
    for i, (x, y, w, h, hero, dist) in enumerate(detections):
        crop = img.crop((x, y, x + w, y + h))
        crop_path = DEBUG_DIR / f"det_{i}_{hero}_d{dist}.png"
        crop.save(crop_path)
        crop.show()

        # Save headshot too
        head = extract_headshot(crop)
        head.save(DEBUG_DIR / f"head_{i}_{hero}_d{dist}.png")


def draw_debug_boxes(img, detections):
    """
    Draws bounding boxes on a copy of the screenshot.
    """
    debug_img = img.copy()
    draw = ImageDraw.Draw(debug_img)

    for (x, y, w, h, hero, dist) in detections:
        draw.rectangle((x, y, x + w, y + h), outline="red", width=3)
        draw.text((x, y - 12), f"{hero} ({dist})", fill="red")

    return debug_img

def main():
    parser = argparse.ArgumentParser(description="Test hero lineup detection")
    parser.add_argument("image", help="Path to screenshot")
    parser.add_argument("--hashes", default="calibration_output", help="Hero hash directory")
    parser.add_argument("--debug", action="store_true", help="Save debug crops")
    parser.add_argument("--show", action="store_true", help="Show images visually")
    parser.add_argument("--verbose", action="store_true", help="Show sliding-window debug info")

    args = parser.parse_args()

    img_path = Path(args.image)
    hero_hash_dir = Path(args.hashes)

    print("Image path:", img_path.resolve())
    print("Hash dir:", hero_hash_dir.resolve())

    # ---------------------------------------------------------
    # 1. Validate paths BEFORE loading anything
    # ---------------------------------------------------------
    if not img_path.exists():
        print(f"ERROR: Screenshot not found: {img_path}")
        return

    if not hero_hash_dir.exists():
        print(f"ERROR: Hero hash directory not found: {hero_hash_dir}")
        return

    print("Loading screenshot...")
    img = Image.open(img_path).convert("RGB")

    print("Loading hero hashes...")
    hero_hashes = build_hero_hashes(str(hero_hash_dir))


    blocks = [[
        [
            [
            714,
            49
            ],
            [
            949,
            49
            ],
            [
            949,
            79
            ],
            [
            714,
            79
            ]
        ],
        [
            "COMPARISON",
            0.9796121716499329
        ]
        ],
        [
        [
            [
            397,
            125
            ],
            [
            508,
            125
            ],
            [
            508,
            144
            ],
            [
            397,
            144
            ]
        ],
        [
            "TSL]Tashen",
            0.8959490656852722
        ]
        ],
        [
        [
            [
            1079,
            116
            ],
            [
            1273,
            118
            ],
            [
            1273,
            148
            ],
            [
            1079,
            146
            ]
        ],
        [
            "Lv.35 Common Tribe",
            0.9828063249588013
        ]
        ],
        [
        [
            [
            539,
            162
            ],
            [
            620,
            162
            ],
            [
            620,
            188
            ],
            [
            539,
            188
            ]
        ],
        [
            "133100",
            0.9887991547584534
        ]
        ],
        [
        [
            [
            773,
            168
            ],
            [
            875,
            173
            ],
            [
            874,
            204
            ],
            [
            772,
            200
            ]
        ],
        [
            "2 00:00:32",
            0.8564645648002625
        ]
        ],
        [
        [
            [
            1187,
            162
            ],
            [
            1266,
            162
            ],
            [
            1266,
            188
            ],
            [
            1187,
            188
            ]
        ],
        [
            "160.000",
            0.9282331466674805
        ]
        ],
        [
        [
            [
            639,
            227
            ],
            [
            747,
            227
            ],
            [
            747,
            252
            ],
            [
            639,
            252
            ]
        ],
        [
            "DETAILS",
            0.9856452345848083
        ]
        ],
        [
        [
            [
            932,
            227
            ],
            [
            1010,
            227
            ],
            [
            1010,
            252
            ],
            [
            932,
            252
            ]
        ],
        [
            "STATS",
            0.9831962585449219
        ]
        ],
        [
        [
            [
            1213,
            230
            ],
            [
            1285,
            230
            ],
            [
            1285,
            250
            ],
            [
            1213,
            250
            ]
        ],
        [
            "BUFFS",
            0.995347797870636
        ]
        ],
        [
        [
            [
            353,
            623
            ],
            [
            397,
            623
            ],
            [
            397,
            635
            ],
            [
            353,
            635
            ]
        ],
        [
            "thSpir",
            0.8407275080680847
        ]
        ],
        [
        [
            [
            1258,
            633
            ],
            [
            1292,
            633
            ],
            [
            1292,
            646
            ],
            [
            1258,
            646
            ]
        ],
        [
            "ATTAC",
            0.6308865547180176
        ]
        ]
    ]


    portrait_region = crop_portrait_region(img, blocks)
    # portrait_region.show()
    print("Running portrait detector...")
    lineup, detections = detect_lineup_from_image(
        portrait_region,
        hero_hashes,
        verbose=args.verbose
    )

    print("\nDetected lineup:")
    print(lineup)

    if args.debug:
        print("\nSaving debug crops...")
        save_debug_detections(img, detections)

        print("Drawing bounding boxes...")
        debug_img = draw_debug_boxes(img, detections)
        debug_img.save(DEBUG_DIR / "debug_overlay.png")

        if args.show:
            debug_img.show()

    print("\nDone. Check debug_output/ folder.")


if __name__ == "__main__":
    main()
