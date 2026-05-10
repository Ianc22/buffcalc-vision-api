# visions_geom/utils/storage.py

import io
import requests
from PIL import Image

def load_image_from_url(url: str) -> Image.Image:
    """
    Loads an image from:
      - Firebase Storage download URL
      - Any HTTP/HTTPS URL
      - Local filesystem path (fallback)
    Returns a PIL Image.
    """

    # 1. HTTP(S) URL
    if url.startswith("http://") or url.startswith("https://"):
        resp = requests.get(url, stream=True)
        resp.raise_for_status()
        return Image.open(io.BytesIO(resp.content)).convert("RGB")

    # 2. Local path fallback
    return Image.open(url).convert("RGB")
