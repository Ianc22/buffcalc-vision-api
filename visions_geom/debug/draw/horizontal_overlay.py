# visions_geom/debug/draw/horizontal_overlay.py


import os
import matplotlib.pyplot as plt

from visions_geom.debug.helpers.smoothing import smooth_signal


def plot_horizontal_profile(scan_results, save_path, hbreaks=None):
    ys = [r[0] for r in scan_results]
    strength = smooth_signal([r[1] for r in scan_results])

    plt.figure(figsize=(10, 6))
    plt.plot(ys, strength, label="Horizontal Edge Strength", color="purple")

    if hbreaks:
        for label, y in hbreaks.items():
            if y is not None:
                plt.axvline(x=y, color="orange", linestyle="--", linewidth=1)
                plt.text(
                    y, max(strength) * 0.95, label,
                    color="orange", fontsize=8, rotation=90,
                    verticalalignment="top"
                )

    plt.xlabel("Y position")
    plt.ylabel("Edge strength")
    plt.title("Horizontal Edge Profile (Panel Only)")
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()
