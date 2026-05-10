# tests/test_vertical_edges.py

import os
import sys
from PIL import Image
import numpy as np

# Add project root to PYTHONPATH
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

from tests.debug_draw import draw_detected_edges_overlay
from visions_geom.debug.draw.horizontal_overlay import plot_horizontal_profile
from web.app_context import GEOMETRY_TEST_OUTPUT as OUTPUT_ROOT, SCREENSHOT_DIR

VALID_EXT = {".jpg", ".jpeg", ".png"}

def run_vscan(img, fname, out_path, threshold_ratio=0.50):
    """Perform vertical-only scan and save overlays + plots."""
    w, h = img.size

    arr = np.array(img.convert("L"), dtype=np.int32)
    grad = np.abs(np.diff(arr, axis=0))
    row_strength = grad.sum(axis=1)

    smoothed = np.convolve(row_strength, np.ones(7) / 7, mode="same")

    threshold = smoothed.max() * threshold_ratio
    strong_edges = np.where(smoothed > threshold)[0]

    thr_tag = f"thr{int(threshold_ratio * 100):03d}"

    # Save overlays
    edges_file = f"{fname}_{thr_tag}_vertical_edges.png"
    region_file = f"{fname}_{thr_tag}_vertical_scan_region.png"
    profile_file = f"{fname}_{thr_tag}_profile.png"

    draw_detected_edges_overlay(
        img,
        strong_edges=strong_edges,
        accepted_bottom=None,
        top_edge=None,
        save_path=os.path.join(out_path, edges_file)
    )

    plot_horizontal_profile(
        [(y, s) for y, s in enumerate(smoothed)],
        out_path,
        profile_file,
        hbreaks=None
    )

    img.save(os.path.join(out_path, region_file))

    print(f"Vertical scan complete for {fname} (thr={threshold_ratio:.2f})")
    return {
        "threshold": threshold_ratio,
        "edges_file": edges_file,
        "region_file": region_file,
        "profile_file": profile_file,
    }


# -----------------------------------------
# Web-friendly wrapper for process_image()
# -----------------------------------------
def process_image_file(file_path: str, threshold: float = 0.50):
    """
    Web entry point: run vertical scan on a single uploaded file.
    Saves output under tests/output/horizontal_test/web/<fname>/
    """
    img = Image.open(file_path)
    fname = os.path.splitext(os.path.basename(file_path))[0]

    out_path = os.path.join(OUTPUT_ROOT, "web", fname)
    os.makedirs(out_path, exist_ok=True)

    return run_vscan(img, fname, out_path, threshold_ratio=threshold)






def write_summary_html(summary):
    """Generate a summary HTML page linking all results."""
    html = ["<html><body><h1>Vertical Scan Summary</h1>"]

    for device, entries in summary.items():
        html.append(f"<h2>{device.capitalize()}</h2><ul>")
        for e in entries:
            rel = os.path.relpath(e["path"], OUTPUT_ROOT)
            fname = e["fname"]
            thr = e["threshold"]

            html.append(
                f"<li><b>{fname}</b> (thr={thr:.2f}) "
                f"<a href='{rel}/{e['edges_file']}'>edges</a> | "
                f"<a href='{rel}/{e['region_file']}'>region</a> | "
                f"<a href='{rel}/{e['profile_file']}'>profile</a>"
                "</li>"
            )
        html.append("</ul>")

    html.append("</body></html>")

    with open(os.path.join(OUTPUT_ROOT, "index.html"), "w") as f:
        f.write("\n".join(html))

    print("Summary HTML generated.")


def run_batch():
    files = sorted([
        f for f in os.listdir(SCREENSHOT_DIR)
        if os.path.splitext(f)[1].lower() in VALID_EXT
    ])

    if not files:
        print("No screenshots found in /screenshots")
        return

    print(f"Found {len(files)} screenshot(s):")
    for f in files:
        print("  -", f)

    summary = {"tablet": [], "mobile": []}

    for filename in files:
        img_path = os.path.join(SCREENSHOT_DIR, filename)
        base, _ = os.path.splitext(filename)

        device = "tablet" if "tablet" in base.lower() else "mobile"
        fname = f"{base}_screenshot"

        out_path = os.path.join(OUTPUT_ROOT, device, fname)
        os.makedirs(out_path, exist_ok=True)

        print(f"\nProcessing {filename} → {fname} ({device})")
        img = Image.open(img_path)

        result = run_vscan(img, fname, out_path, threshold_ratio=0.50)

        summary[device].append({
            "fname": fname,
            "path": out_path,
            **result
        })

    write_summary_html(summary)
    print("\nBatch processing complete.")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "--batch":
        img_path = sys.argv[1]
        fname = sys.argv[2]
        vertical_only = "--vertical_only" in sys.argv

        out_path = os.path.join(OUTPUT_ROOT, fname)
        os.makedirs(out_path, exist_ok=True)

        img = Image.open(img_path)
        run_vscan(img, fname, out_path, threshold_ratio=0.50)
    else:
        run_batch()





# import os
# import uuid
# from datetime import datetime
# from google.cloud.firestore import Client
# from db.repositories.vision_test_repository import VisionTestRepository

# # -----------------------------
# # Setup Firestore + Repository
# # -----------------------------
# db = Client()
# repo = VisionTestRepository(db)

# # -----------------------------
# # Create a new test run
# # -----------------------------
# run_id = datetime.utcnow().strftime("%Y%m%d_%H%M%S") + "_local"

# repo.create_run(run_id, {
#     "timestamp": datetime.utcnow().isoformat(),
#     "script_version": "0.1.0",
#     "notes": "Initial geometry telemetry run",
# })

# # -----------------------------
# # Test folder
# # -----------------------------
# TEST_DIR = "test_screenshots"

# # -----------------------------
# # Geometry pipeline placeholder
# # -----------------------------
# def process_image(image_path: str):
#     """
#     Replace this with your actual geometry pipeline.
#     Must return a dict of metrics.
#     """
#     # Example placeholder values
#     return {
#         "image_path": image_path,
#         "timestamp": datetime.utcnow().isoformat(),
#         "input_resolution": [1080, 1920],
#         "device_class": "mobile",
#         "scale_factor": 0.72,
#         "threshold": 0.42,
#         "background_brightness": 0.18,
#         "edge_strength": 0.63,
#         "panel_top_detected": True,
#         "panel_top_offset_px": 3,
#         "panel_width": 860,
#         "panel_height": 1120,
#         "panel_width_ratio": 0.79,
#         "panel_height_ratio": 0.58,
#         "duration_ms": 14,
#     }

# # -----------------------------
# # Run tests
# # -----------------------------
# for filename in os.listdir(TEST_DIR):
#     if not filename.lower().endswith((".png", ".jpg", ".jpeg")):
#         continue

#     sample_id = os.path.splitext(filename)[0]
#     image_path = os.path.join(TEST_DIR, filename)

#     metrics = process_image(image_path)

#     repo.log_sample(run_id, sample_id, metrics)

#     print(f"Logged sample: {sample_id}")

# print(f"\nTest run complete: {run_id}")
