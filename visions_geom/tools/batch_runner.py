# visions_geom/tools/batch_runner.py

import os
import json
from PIL import Image

from visions_geom.classifier.classify_by_geometry import classify_screenshot

class BatchRunner:
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def run(self):
        for fname in sorted(os.listdir(self.input_dir)):
            if not fname.lower().endswith((".png", ".jpg", ".jpeg")):
                continue

            img_path = os.path.join(self.input_dir, fname)
            img = Image.open(img_path)

            result_type, result_data = classify_screenshot(
                screenshot=img,
                results_dir=self.output_dir,
                fname=os.path.splitext(fname)[0]
            )

            with open(os.path.join(self.output_dir, f"{fname}.json"), "w") as f:
                json.dump({
                    "type": result_type,
                    "data": result_data
                }, f, indent=2)
