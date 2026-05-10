# app/routes/ocr.py

import base64
import io

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from app.dependencies.engines import pipeline
from services.vision_service import analyze_image

router = APIRouter()

# ---------------------------------------------------------
# OCR Debug Endpoint
# ---------------------------------------------------------

@router.post("/debug")
async def ocr_debug(image: UploadFile = File(...)):
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    try:
        img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    except Exception as e:
        return {"success": False, "error": f"Invalid image: {e}"}

    # Use the OCR engine from the pipeline (not from ctx)
    try:
        blocks = pipeline.ocr_engine.extract_blocks(img)
        return {"success": True, "blocks": blocks}
    except Exception as e:
        return {"success": False, "error": f"OCR failed: {e}"}


# ---------------------------------------------------------
# OCR Crop Endpoint (for testing skill rows, portrait labels)
# ---------------------------------------------------------

@router.post("/crop")
async def ocr_crop(
    image: UploadFile = File(...),
    left: int = 0,
    top: int = 0,
    right: int = 0,
    bottom: int = 0,
):
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    crop = img.crop((left, top, right, bottom))

    # OCR on the cropped region
    blocks = pipeline.ocr_engine.extract_blocks(crop)

    # Encode cropped image for download
    buf = io.BytesIO()
    crop.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")

    return {
        "success": True,
        "crop_bounds": [left, top, right, bottom],
        "blocks": blocks,
        "cropped_image_base64": encoded,
    }



# TODO: below

@router.post("/portrait-levels")
async def ocr_portrait_levels(image: UploadFile = File(...)):

    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    w, h = img.size
    slot_w = w // 6

    results = []

    for i in range(6):
        left = i * slot_w
        right = (i + 1) * slot_w
        top = int(h * 0.80)
        bottom = h

        crop = img.crop((left, top, right, bottom))
        blocks = pipeline.ocr_engine.extract_blocks(crop)

        level = None
        stars = 0

        for b in blocks:
            text = b["text"].replace(" ", "").lower()
            # conf = b["confidence"]

            if "lv" in text:
                digits = "".join(ch for ch in text if ch.isdigit())
                if digits:
                    level = int(digits)

            stars += text.count("★")

        results.append({
            "slot": i + 1,
            "level": level,
            "stars": stars,
            "raw_blocks": blocks
        })

    return {
        "success": True,
        "portraits": results
    }

# ocr_legacy.py
@router.post("/")
async def ocr_endpoint(
    image: UploadFile = File(...),
    debug: bool = False,
    raw: bool = False
):
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Uploaded file is empty"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

    result = analyze_image(img, debug=debug, returnRaw=raw)

    return result
