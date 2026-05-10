# visions_debug/cli.py

import argparse
import json
from pathlib import Path
from PIL import Image

from visions_debug.builder import DebugBuilder
from visions_debug.utils.image import save_image


def run_cli():
    parser = argparse.ArgumentParser(
        description="visions-debug CLI — debug UI-vision pipelines"
    )

    parser.add_argument("image", type=str, help="Path to input image")
    parser.add_argument("--out", type=str, default="debug_output",
                        help="Directory to save overlays")
    parser.add_argument("--all", action="store_true",
                        help="Enable all debug features")

    parser.add_argument("--expected", action="store_true")
    parser.add_argument("--signal", action="store_true")
    parser.add_argument("--peaks", action="store_true")
    parser.add_argument("--ocr", action="store_true")
    parser.add_argument("--multi", action="store_true")

    args = parser.parse_args()

    img = Image.open(args.image).convert("RGB")

    # Minimal context for CLI usage
    class DummyCtx:
        panel_top_thr = 0.55
        tab_thr = 0.45
        bottom_thr = 0.50

    ctx = DummyCtx()

    builder = DebugBuilder(img, ctx)

    # Geometry is optional in CLI mode
    geom = {
        "geometry": {},
        "confidence": None,
        "panel_top": None,
        "tab_row": None,
        "panel_bottom": None,
        "ocr": {"blocks": []},
    }
    builder.add_geometry(geom)

    # Feature selection
    if args.all or args.expected:
        builder.add_expected_ranges()

    if args.all or args.signal:
        builder.add_vertical_signal()

    if args.all or args.peaks:
        builder.add_peaks()

    if args.all or args.ocr:
        builder.add_ocr_boxes([])

    if args.all or args.multi:
        builder.add_multi_column_scan(
            panel_top=0,
            panel_bottom=img.height,
            scan_left=0
        )

    payload = builder.build()

    # Save overlays
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, overlay in payload.overlays.items():
        save_image(out_dir / f"{name}.png", overlay)

    # Print JSON summary
    print(json.dumps(payload.to_json(inline=False), indent=2))
