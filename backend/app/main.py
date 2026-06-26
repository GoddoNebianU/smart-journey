from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from loguru import logger
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.attraction import Attraction
from app.models.scenic_area import ScenicArea
from app.tasks.startup import shutdown, startup

AUDIO_DIR = Path(__file__).parent / "audio_files"
VIDEO_DIR = Path(__file__).parent / "video_files"


@asynccontextmanager
async def lifespan(app: FastAPI):
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    await startup()
    yield
    shutdown()


app = FastAPI(
    title="智游天下 - 多模态数字人一站式智慧文旅系统",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.admin_auth import router as auth_router
from app.api.admin_data import router as data_router
from app.api.admin_knowledge import router as knowledge_router
from app.api.admin_reports import router as reports_router
from app.api.chat import router as chat_router
from app.api.routes import router as routes_router

app.include_router(chat_router)
app.include_router(routes_router)
app.include_router(auth_router)
app.include_router(knowledge_router)
app.include_router(data_router)
app.include_router(reports_router)


@app.get("/api/audio/{filename}")
async def serve_audio(filename: str):
    file_path = AUDIO_DIR / filename
    if not file_path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Audio file not found")
    return FileResponse(file_path, media_type="audio/wav")


@app.get("/api/video/{filename}")
async def serve_video(filename: str):
    file_path = VIDEO_DIR / filename
    if not file_path.exists():
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Video file not found")
    return FileResponse(file_path, media_type="video/mp4")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/scenic-areas")
async def list_scenic_areas(db: AsyncSession = Depends(get_db)):
    stmt = (
        select(ScenicArea, func.count(Attraction.id).label("attraction_count"))
        .outerjoin(Attraction, Attraction.scenic_area_id == ScenicArea.id)
        .group_by(ScenicArea.id)
        .order_by(ScenicArea.id)
    )
    result = await db.execute(stmt)
    area_list = [
        {
            "id": area.id,
            "name": area.name,
            "description": area.description,
            "attraction_count": count,
        }
        for area, count in result.all()
    ]
    return {"areas": area_list}
