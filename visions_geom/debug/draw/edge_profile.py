# visions_geom/debug/draw/edge_profile.py

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw


def draw_horizontal_edge_profile(profile, save_path, height=200):
    """
    Saves a visualization of the horizontal edge profile.
    Useful for debugging tab strip detection.
    """

    w = len(profile)
    img = Image.new("RGB", (w, height), "black")
    draw = ImageDraw.Draw(img)

    # Normalize profile to [0, height]
    p = np.array(profile)
    p = p / p.max() if p.max() > 0 else p
    p = (p * (height - 1)).astype(int)

    for x, y in enumerate(p):
        draw.line([(x, height), (x, height - y)], fill="white")

    img.save(save_path)



def plot_vertical_signal(
    signal,
    clusters_A,
    clusters_B,
    clusters_C,
    panel_top,
    tab_top,
    tab_bottom,
    panel_bottom,
    save_path
):
    plt.figure(figsize=(10, 6))
    plt.plot(signal, color="white")

    # Phase A clusters
    for cluster in clusters_A:
        ys = cluster
        plt.scatter(ys, signal[ys], color="magenta", s=8)

    # Phase B clusters
    for cluster in clusters_B:
        ys = cluster
        plt.scatter(ys, signal[ys], color="cyan", s=8)

    # Phase C clusters
    for cluster in clusters_C:
        ys = cluster
        plt.scatter(ys, signal[ys], color="yellow", s=8)

    # Chosen boundaries
    plt.axvline(panel_top, color="green", linewidth=2, label="panel_top")
    plt.axvline(tab_top, color="cyan", linewidth=2, label="tab_top")
    plt.axvline(tab_bottom, color="blue", linewidth=2, label="tab_bottom")
    plt.axvline(panel_bottom, color="red", linewidth=2, label="panel_bottom")

    plt.title("Vertical Edge Signal")
    plt.xlabel("Y position")
    plt.ylabel("Edge strength")
    plt.grid(True)
    plt.legend()
    plt.savefig(save_path)
    plt.close()
