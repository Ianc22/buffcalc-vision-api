# visions_debug/overlays/vertical_signal.py

import io
import base64
import matplotlib.pyplot as plt
from PIL import Image

def draw_vertical_signal(signal):
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.plot(signal)
    ax.set_title("Vertical Signal")
    ax.set_xlabel("Y")
    ax.set_ylabel("Strength")

    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)

    return Image.open(buf)
