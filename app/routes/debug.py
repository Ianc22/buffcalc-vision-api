# app/routes/debug.py

import base64
import io
from fastapi import APIRouter, File, UploadFile
from fastapi.responses import StreamingResponse
from PIL import Image

from app.dependencies.engines import pipeline

router = APIRouter()

# ---------------------------------------------------------
# Debug: Raw OCR blocks (full image)
# ---------------------------------------------------------

@router.post("/debug/ocr")
async def debug_ocr(image: UploadFile = File(...)):
    """
    Returns OCR blocks for the full uploaded image.
    """
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    ocr_pass = pipeline.ocr_engine.run(img)

    return {
        "success": True,
        "blocks": ocr_pass["blocks"]
    }


# ---------------------------------------------------------
# Debug: OCR on detected mail panel
# ---------------------------------------------------------

@router.post("/debug/ocr/panel")
async def debug_ocr_panel(image: UploadFile = File(...)):
    """
    Runs OCR on the detected mail panel region.
    """
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

    # Detect panel using the pipeline's mail engine
    layout = pipeline.mail_engine.detect_ui_layout(img)
    bounds = pipeline.mail_engine.detect_ui_panel_bounds(img, layout)
    panel = pipeline.mail_engine.extract_section(img, bounds)

    blocks = pipeline.ocr_engine.run(panel)["blocks"]

    return {
        "success": True,
        "bounds": bounds.as_dict(),
        "blocks": blocks
    }


# ---------------------------------------------------------
# Debug: OCR on summary region
# ---------------------------------------------------------

@router.post("/debug/ocr/summary")
async def debug_ocr_summary(image: UploadFile = File(...)):
    """
    Runs OCR on the summary region inside the mail panel.
    """
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

    layout = pipeline.mail_engine.detect_ui_layout(img)
    bounds = pipeline.mail_engine.detect_ui_panel_bounds(img, layout)
    panel = pipeline.mail_engine.extract_section(img, bounds)
    summary = pipeline.mail_engine.extract_summary_region(panel)

    blocks = pipeline.ocr_engine.run(summary)["blocks"]

    return {
        "success": True,
        "bounds": bounds.as_dict(),
        "summary_size": summary.size,
        "blocks": blocks
    }


# ---------------------------------------------------------
# Debug: OCR on full image (raw)
# ---------------------------------------------------------

@router.post("/debug/ocr/full")
async def debug_ocr_full(image: UploadFile = File(...)):
    """
    Runs OCR on the entire uploaded image.
    """
    img_bytes = await image.read()
    if not img_bytes:
        return {"success": False, "error": "Empty file"}

    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    blocks = pipeline.ocr_engine.run(img)["blocks"]

    return {
        "success": True,
        "blocks": blocks
    }
