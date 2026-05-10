# visions_geom/debug/helpers/analysis.py

import numpy as np


def summarize_clusters(img, signal, clusters):
    arr = np.array(img.convert("L"))

    summary = []
    for cluster in clusters:
        ys = np.array(cluster)
        mean_y = int(ys.mean())
        size = len(ys)

        # brightness around the cluster (±2 pixels)
        y0 = max(0, mean_y - 2)
        y1 = min(arr.shape[0] - 1, mean_y + 2)
        brightness = arr[y0:y1].mean()

        summary.append({
            "mean_y": mean_y,
            "size": size,
            "min": int(ys.min()),
            "max": int(ys.max()),
            "brightness": float(brightness),
            "signal_strength": float(signal[ys].mean())
        })

    return summary
