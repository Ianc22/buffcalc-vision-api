# app/routes/skills.py

from typing import cast

from fastapi import APIRouter

from app.dependencies.engines import pipeline, skill_service
from db.context import DatabaseContext

router = APIRouter()

@router.get("/skill/identify")
async def identify(text: str):
    db = cast(DatabaseContext, pipeline.ctx.db)
    if db is None:
        raise RuntimeError("Database not initialized")

    canonical, score = await skill_service.identify_skill_name(text, db)
    return {"canonical": canonical, "score": score}

