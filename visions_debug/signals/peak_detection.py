# visions_debug/signals/peak_detection.py

import numpy as np

def detect_peaks(signal, top_n=5):
    if not signal:
        return []

    arr = np.array(signal)
    idx = np.argsort(arr)[-top_n:]
    return sorted(idx.tolist())
