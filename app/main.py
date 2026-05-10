from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.compare import router as compare_router
from app.routes.debug import router as debug_router
from app.routes.heroes import router as heroes_router
from app.routes.ocr import router as ocr_router
from app.routes.vision import router as vision_router
from db.context import DatabaseContext
from visions.config import VisionConfig
from visions.pipeline import VisionPipeline

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ocr_router, prefix="/ocr")
app.include_router(vision_router)
app.include_router(compare_router)
app.include_router(debug_router)
app.include_router(heroes_router)

pipeline = VisionPipeline(
    portraits_dir="portraits",
    config=VisionConfig(debug_mode=True)
)

db = DatabaseContext()

pipeline.ctx.db = db

@app.on_event("startup")
async def startup_event():
    await db.startup()

    try:
        conn = await db.pool.acquire()
        await pipeline.load_skill_data(conn)
    except Exception as e:
        print("Error loading skill data:", e)
    finally:
        await db.pool.release(conn)

@app.on_event("shutdown")
async def shutdown_event():
    await db.shutdown()
