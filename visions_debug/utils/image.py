# utils/image.py

import base64
from io import BytesIO
from PIL import Image

def encode_png_base64(img: Image.Image) -> str:
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def save_image(path, img: Image.Image):
    img.save(str(path))
