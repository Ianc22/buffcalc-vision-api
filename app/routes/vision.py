# app/routes/vision.py

import io

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from app.dependencies.engines import pipeline
from visions.classify import classify_screenshot

router = APIRouter()

# ---------------------------------------------------------
# Helper: load and decode image
# ---------------------------------------------------------

def load_image(upload: UploadFile):
    img_bytes = upload.file.read()
    if not img_bytes:
        return None
    return Image.open(io.BytesIO(img_bytes)).convert("RGB")


# ---------------------------------------------------------
# 1. Full Vision Pipeline
# ---------------------------------------------------------

@router.post("/vision")
async def vision_endpoint(image: UploadFile = File(...)):
    img = load_image(image)
    if img is None:
        return {"success": False, "error": "Empty file"}

    result = pipeline.process(img)
    return {"success": True, "result": result}


# ---------------------------------------------------------
# 2. Summary‑only (battle report)
# ---------------------------------------------------------

@router.post("/vision/summary")
async def summary_endpoint(image: UploadFile = File(...)):
    img = load_image(image)
    if img is None:
        return {"success": False, "error": "Empty file"}

    result = pipeline.process(img)

    return {
        "success": True,
        "type": result.get("type"),
        "summary": result.get("battle"),
        "header": result.get("header"),
        "postprocess": result.get("post"),
    }


# ---------------------------------------------------------
# 3. Comparison‑only (lineup / hero detection)
# ---------------------------------------------------------

@router.post("/vision/comparison")
async def comparison_endpoint(image: UploadFile = File(...)):
    img = load_image(image)
    if img is None:
        return {"success": False, "error": "Empty file"}

    result = pipeline.process(img)

    return {
        "success": True,
        "type": result.get("type"),
        "lineup": result.get("lineup"),
        "heroes": result.get("heroes"),
        "skills": result.get("skills"),
        "blocks": result.get("blocks"),
    }


# ---------------------------------------------------------
# 4. Classification‑only
# ---------------------------------------------------------

@router.post("/vision/classify")
async def classify_endpoint(image: UploadFile = File(...)):
    img = load_image(image)
    if img is None:
        return {"success": False, "error": "Empty file"}

    first = pipeline.ocr_engine.run(img)
    blocks = first["blocks"]
    kind = classify_screenshot(blocks)

    return {"success": True, "kind": kind, "blocks": blocks}


# ---------------------------------------------------------
# 5. Mailbox detection (optional)
# ---------------------------------------------------------

@router.post("/vision/mailbox")
async def mailbox_endpoint(image: UploadFile = File(...)):
    img = load_image(image)
    if img is None:
        return {"success": False, "error": "Empty file"}

    result = pipeline.process(img)

    return {
        "success": True,
        "type": result.get("type"),
    }
