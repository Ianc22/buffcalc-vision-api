# visions_geom/tools/json_aggregator.py

import os
import json

class JSONAggregator:
    def __init__(self, results_dir):
        self.results_dir = results_dir

    def aggregate(self, output_name="aggregate.json"):
        aggregated = []

        for fname in sorted(os.listdir(self.results_dir)):
            if not fname.lower().endswith(".json"):
                continue

            path = os.path.join(self.results_dir, fname)
            try:
                with open(path, "r") as f:
                    data = json.load(f)
                    aggregated.append(data)
            except Exception as e:
                aggregated.append({
                    "type": "error",
                    "file": fname,
                    "error": str(e)
                })

        out_path = os.path.join(self.results_dir, output_name)
        with open(out_path, "w") as f:
            json.dump(aggregated, f, indent=2)

        return out_path
