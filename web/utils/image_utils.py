# web/utils/image_utils.py

import base64
from io import BytesIO

def encode_png_base64(pil_image):
    buf = BytesIO()
    pil_image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")
