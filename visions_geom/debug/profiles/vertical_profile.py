# visions_geom/debug/profiles/vertical_profile.py

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import os

def plot_vertical_profile(scan_results, results_dir, fname, breaks=None):

    # Case 1 — new 1-D profile
    if isinstance(scan_results, np.ndarray):
        ys = list(range(len(scan_results)))
        total = scan_results
        left = center = right = None

    # Case 2 — old band tuples
    else:
        ys = [r[0] for r in scan_results]
        left = [r[1] for r in scan_results]
        center = [r[2] for r in scan_results]
        right = [r[3] for r in scan_results]
        total = [r[4] for r in scan_results]

    plt.figure(figsize=(10, 6))

    # Plot only what exists
    if left is not None:
        plt.plot(ys, left, label="Left", color="red")
        plt.plot(ys, center, label="Center", color="blue")
        plt.plot(ys, right, label="Right", color="green")

    plt.plot(ys, total, label="Total", color="black", linestyle="--")

    if breaks:
        for label, y in breaks.items():
            if y is not None:
                plt.axhline(y, color="purple", linestyle=":", linewidth=1)
                plt.text(ys[-1], y, label, color="purple", fontsize=8, verticalalignment="bottom")

    plt.xlabel("Y position")
    plt.ylabel("Edge strength")
    plt.title("Vertical Edge Profile")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(results_dir, f"{fname}_vertical_profile.png"))
    plt.close()


def plot_vertical_profileOld(scan_results, results_dir, fname, breaks=None):


    ys = [r[0] for r in scan_results]
    left = [r[1] for r in scan_results]
    center = [r[2] for r in scan_results]
    right = [r[3] for r in scan_results]
    total = [r[4] for r in scan_results]

    plt.figure(figsize=(10, 6))
    plt.plot(ys, left, label="Left", color="red")
    plt.plot(ys, center, label="Center", color="blue")
    plt.plot(ys, right, label="Right", color="green")
    plt.plot(ys, total, label="Total", color="black", linestyle="--")

    if breaks:
        for label, y in breaks.items():
            if y is not None:
                plt.axhline(y, color="purple", linestyle=":", linewidth=1)
                plt.text(ys[-1], y, label, color="purple", fontsize=8, verticalalignment="bottom")

    plt.xlabel("Y position")
    plt.ylabel("Edge strength")
    plt.title("Vertical Edge Profile")
    plt.legend()
    plt.grid(True)
    plt.savefig(os.path.join(results_dir, f"{fname}_vertical_profile.png"))
    plt.close()
