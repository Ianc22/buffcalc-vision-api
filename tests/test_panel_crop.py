# test_panel_crop.py

import argparse
from PIL import Image

from debug_draw import draw_banner_vertical_edges, draw_bottom_edge_scan, draw_debug, draw_vertical_edge_scan, save_out
from detect_panel import detect_content_panel_bounds, save_scan_region
from visions_geom.ui.ui_layout import UILayout


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("image_path", type=str)
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--overlay", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    return parser.parse_args()


# Hardcode anchor for testing
ANCHOR = (572.0, 165.0)


def test_geometry(path, debug=False, overlay=False, verbose=False):
    if ANCHOR == (0, 0):
        print("⚠️  Set ANCHOR = (x, y) from logs before running.")
        return

    img = Image.open(path).convert("RGB")
    # TEMP: hard‑coded box to test draw_debug
    from visions_geom.ui.ui_layout import PanelBounds

    # test_bounds = PanelBounds(
    #     top=100,
    #     left=100,
    #     right=500,
    #     bottom=400,
    # )
    # draw_debug(img, test_bounds, out_path="debug_draw_test.png")

    layout = UILayout(
        layout_type="battle_report",
        anchor_pos=ANCHOR
    )

    bounds = detect_content_panel_bounds(img, layout)

    save_scan_region(img, bounds.left, bounds.top, bounds.right, bounds.bottom, label="panel_crop_region")
    
    if verbose:
        print("TOP:", bounds.top)
        print("LEFT:", bounds.left)
        print("RIGHT:", bounds.right)
        print("BOTTOM:", bounds.bottom)
    
    if overlay:
        # draw_debug(img, bounds)
        draw_vertical_edge_scan(img)
        draw_banner_vertical_edges(img, bounds.top)
        draw_bottom_edge_scan(img, bounds.left, bounds.top)

    # Save cropped panel
    panel = img.crop((bounds.left, bounds.top, bounds.right, bounds.bottom))
    # panel.save("panel_debug.png")
    save_out("wip/panel_debug.png", panel)
    # if overlay:
    #     draw_debug(img, bounds)

    if debug:
        print("Saved panel_debug.png and debug_overlay.png")


if __name__ == "__main__":
    args = parse_args()
    test_geometry(
        args.image_path,
        debug=args.debug,
        overlay=args.overlay,
        verbose=args.verbose
    )

