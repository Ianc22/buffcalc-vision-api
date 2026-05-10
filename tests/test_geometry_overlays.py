# tests/test_geometry_overlays.py

import argparse
from pathlib import Path
import os
import sys
from PIL import Image, ImageDraw

# Add project root to PYTHONPATH
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from web.app_context import SCREENSHOT_DIR, TEST_OUTPUT_ROOT

from visions_geom.overlay import (
    draw_vertical_edges,
    draw_panel_bounds,
    draw_wedge_clusters
)
from visions_geom.panel_detector import detect_content_panel_without_anchor
from visions_geom.vertical_edges import detect_vertical_edges_global
from visions_geom.wedge_scan import detect_horizontal_edges_in_wedge


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("filters", nargs="*", help="Name filters for screenshots")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--overlay", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    return parser.parse_args()


def debug_geometry(img_path, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    img = Image.open(img_path).convert("RGB")
    debug = img.copy()
    draw = ImageDraw.Draw(debug)

    edges = detect_vertical_edges_global(img)
    draw_vertical_edges(draw, edges)

    panel = detect_content_panel_without_anchor(img)
    draw_panel_bounds(draw, panel)

    clusters, wedge_left, wedge_right = detect_horizontal_edges_in_wedge(img, panel)
    draw_wedge_clusters(draw, panel, clusters, wedge_left, wedge_right)

    debug.save(out_path)
    print(f"Saved {out_path}")


def main():
    args = parse_args()

    input_dir = Path(SCREENSHOT_DIR)
    output_dir = Path(TEST_OUTPUT_ROOT)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Collect all screenshots
    all_images = sorted(
        f for f in input_dir.iterdir()
        if f.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )

    # Apply filters
    if args.filters:
        filters = [f.lower() for f in args.filters]
        images = [
            img for img in all_images
            if any(f in img.stem.lower() for f in filters)
        ]
    else:
        images = all_images

    if not images:
        print("No matching screenshots found.")
        return

    print(f"Processing {len(images)} screenshots...\n")

    for src in images:
        out_name = f"debug_{src.stem}.png"
        out_path = output_dir / out_name
        print(f"- {src.name} → {out_name}")
        debug_geometry(str(src), str(out_path))


if __name__ == "__main__":
    main()
