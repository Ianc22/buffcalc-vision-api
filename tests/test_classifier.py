# tests/test_classifier.py

import sys
import os
import time
from PIL import Image
import csv


from visions_geom.debug.report.batch_index import write_batch_index

# from visions_geom import classify_by_geometry

# from visions_geom.classifier import classify_by_geometry
# from visions_geom.classify_by_geometry import classify_by_geometry
# from visions.classify import classify_screenshot  # your OCR fallback
from visions_geom.classifier.classify_by_geometry import classify_screenshot




def save_image(img):
    # Your actual classifier logic here
    return "comparison_stats"  # placeholder

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_classifier.py <folder> [mask] [expected_type] [--verbose] [--strict]")
        return
    
    for root, dirs, files in os.walk("visions_geom"):
        level = root.count(os.sep)
        indent = "    " * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = "    " * (level + 1)
        for f in files:
            print(f"{subindent}{f}")

    folder = sys.argv[1]
    mask = sys.argv[2] if len(sys.argv) > 2 else ""
    expected_type = sys.argv[3] if len(sys.argv) > 3 else None

    verbose = "--verbose" in sys.argv
    strict = "--strict" in sys.argv

    if not os.path.isdir(folder):
        print(f"❌ Folder not found: {folder}")
        return

    files = [
        f for f in os.listdir(folder)
        if f.lower().endswith((".png", ".jpg", ".jpeg")) and mask in f
    ]

    if not files:
        print(f"❌ No screenshots found in {folder} matching mask '{mask}'")
        return
    
    # Determine category folder based on expected type
    category = expected_type if expected_type else "unknown"

    timestamp = time.strftime("%Y%m%d_%H%M%S")

    results_dir = os.path.join(
        "test_results",
        "classification",
        category,
        f"run_{timestamp}"
    )

    os.makedirs(results_dir, exist_ok=True)

    # Global CSV for accumulating all runs of this category
    global_csv_path = os.path.join(
        "test_results",
        "classification",
        category,
        "all_results.csv"
    )

    # Create file if missing, otherwise append
    global_exists = os.path.isfile(global_csv_path)
    global_csv = open(global_csv_path, "a", newline="")
    global_writer = csv.writer(global_csv)

    if not global_exists:
        global_writer.writerow(["timestamp", "filename", "detected_type", "expected_type", "match"])

    csv_path = os.path.join(results_dir, "results.csv")
    csv_file = open(csv_path, "w", newline="")
    csv_writer = csv.writer(csv_file)
    csv_writer.writerow(["filename", "detected_type", "expected_type", "match"])

    total = len(files)
    passed = 0
    confidence_scores = []

    print(f"\n=== Batch Test Started ===")
    print(f"Folder: {folder}")
    print(f"Mask: '{mask}'")
    print(f"Expected: {expected_type}")
    print(f"Output: {results_dir}")
    print(f"Total screenshots: {total}\n")

    batch_results = []

    for fname in sorted(files):
        path = os.path.join(folder, fname)
        img = Image.open(path)

        base_name, _ = os.path.splitext(fname)

        # ✅ use base_name as fname for classifier
        screen_type, classification_result = classify_screenshot(
            img,
            results_dir,
            base_name
        )

        batch_results.append(classification_result)
        
        match = (screen_type == expected_type) if expected_type else ""
        csv_writer.writerow([fname, screen_type, expected_type, match])

        if verbose:
            print(f"{fname}: {screen_type}")

        # Save per-image result
        with open(os.path.join(results_dir, f"{fname}.txt"), "w") as f:
            f.write(f"Detected: {screen_type}\n")

        global_writer.writerow([timestamp, fname, screen_type, expected_type, match])

        if expected_type:
            if screen_type == expected_type:
                passed += 1
            else:
                print(f"❌ {fname}: expected {expected_type}, got {screen_type}")
                if strict:
                    print("Strict mode enabled — stopping early.")
                    break


    # lowest‑confidence cases at the top:
    # batch_results.sort(key=lambda r: r["confidence"])
    # Highest‑confidence cases at the top:
    batch_results.sort(key=lambda r: r["confidence"], reverse=True)
    write_batch_index(
        save_path=os.path.join(results_dir, "index.html"),
        batch_results=batch_results
    )
    csv_file.close()
    global_csv.close()

    # Summary
    print("\n=== Summary ===")
    if expected_type:
        print(f"Matched expected type: {passed}/{total}")
    else:
        print("No expected type provided — summary skipped.")

    # Confidence histogram (text-based)
    if confidence_scores:
        print("\nConfidence histogram:")
        buckets = [0, 0, 0, 0, 0]
        for c in confidence_scores:
            if c < 1: buckets[0] += 1
            elif c < 2: buckets[1] += 1
            elif c < 3: buckets[2] += 1
            elif c < 5: buckets[3] += 1
            else: buckets[4] += 1

        print(f"<1  : {buckets[0]}")
        print(f"1-2 : {buckets[1]}")
        print(f"2-3 : {buckets[2]}")
        print(f"3-5 : {buckets[3]}")
        print(f">5  : {buckets[4]}")

    print("\nDone.\n")

if __name__ == "__main__":
    main()
