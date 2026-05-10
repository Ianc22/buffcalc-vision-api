# app/routes/compare.py

import io

from fastapi import APIRouter, File, UploadFile
from PIL import Image

from app.dependencies.engines import pipeline
from visions.shared.compare_service import compare_summaries

router = APIRouter()
# ---------------------------------------------------------
# Compare Two Battles
# ---------------------------------------------------------

@router.post("/compare")
async def compare_endpoint(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
):
    img1 = Image.open(io.BytesIO(await image1.read())).convert("RGB")
    img2 = Image.open(io.BytesIO(await image2.read())).convert("RGB")

    result1 = pipeline.process(img1)
    result2 = pipeline.process(img2)

    comparison = compare_summaries(result1["battle"], result2["battle"])

    return {
        "success": True,
        "battle_1": result1["battle"],
        "battle_2": result2["battle"],
        "comparison": comparison,
    }
