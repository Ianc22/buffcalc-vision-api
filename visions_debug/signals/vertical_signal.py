# visions_debug/signals/vertical_signal.py

import numpy as np

def compute_vertical_signal(img):
    arr = np.array(img.convert("L"))
    diffs = np.abs(np.diff(arr, axis=0))
    strength = diffs.sum(axis=1)
    if len(strength) > 5:
        strength = np.convolve(strength, np.ones(5) / 5, mode="same")
    return strength.tolist()
