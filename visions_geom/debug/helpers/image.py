import base64
import io
from PIL import Image

def convert_pil_to_url(img: Image.Image):
    """
    Converts a PIL.Image into a data URL (PNG).
    Returns: "data:image/png;base64,<...>"
    """
    if img is None:
        return None

    with io.BytesIO() as buf:
        img.save(buf, format="PNG")
        encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
        return f"data:image/png;base64,{encoded}"



def convert_pil_to_url_jpeg(img, quality=90):
    if img is None:
        return None
    
    with io.BytesIO() as buf:
        img.save(buf, format="JPEG", quality=quality)
        encoded = base64.b64encode(buf.getvalue()).decode("utf-8")
        return f"data:image/jpeg;base64,{encoded}"
