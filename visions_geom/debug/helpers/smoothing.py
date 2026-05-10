# visions_geom/debug/helpers/smoothing.py

import numpy as np


def smooth_signal(values, window=5):
    return np.convolve(values, np.ones(window)/window, mode='same')