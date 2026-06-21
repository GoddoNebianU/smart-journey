import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from anyio.to_thread import run_sync

from app.api.admin_auth import verify_api_key
from app.config import settings
from app.database import get_db
from app.models.avatar_config import AvatarConfig
from app.schemas.avatar import AvatarConfigResponse, AvatarConfigUpdate
from app.schemas.report import (
    DashboardResponse,
    GenerateReportResponse,
    KeywordsResponse,
    ReportRequest,
    SentimentResponse,
)
from app.services import analytics_service

router = APIRouter(prefix="/api/admin", tags=["admin-reports"], dependencies=[Depends(verify_api_key)])

MAX_IMAGE_SIZE = 10 * 1024 * 1024


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    return await analytics_service.get_dashboard(db, scenic_area_id)


@router.get("/reports/sentiment", response_model=SentimentResponse)
async def get_sentiment_report(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    return await analytics_service.get_sentiment_trend_default(db, scenic_area_id)


@router.get("/reports/keywords", response_model=KeywordsResponse)
async def get_keywords_report(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    return await analytics_service.get_keywords_report(db, scenic_area_id)


@router.post("/reports/generate", response_model=GenerateReportResponse)
async def generate_report(
    body: ReportRequest,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    report_text = await analytics_service.generate_report(
        db, scenic_area_id, body.start_date, body.end_date
    )
    return GenerateReportResponse(report=report_text)


@router.get("/avatar", response_model=AvatarConfigResponse)
async def get_avatar_config(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,
    ).limit(1)
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()

    if config is None:
        return AvatarConfigResponse(id="default", name=None, avatar_url=None, voice_id=None, voice_speed=1.0, is_active=True)

    return AvatarConfigResponse(
        id=config.id,
        name=config.name,
        avatar_url=config.avatar_url,
        voice_id=config.voice_id,
        voice_speed=config.voice_speed,
        is_active=config.is_active,
    )


@router.put("/avatar")
async def update_avatar_config(
    body: AvatarConfigUpdate,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,
    ).limit(1)
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()

    if config is None:
        config = AvatarConfig(
            id=str(uuid.uuid4()),
            scenic_area_id=scenic_area_id,
        )
        db.add(config)
        await db.flush()

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    await db.commit()
    return {"status": "ok", "id": config.id}


def _write_avatar_image(file_path: str, content: bytes) -> None:
    with open(file_path, "wb") as f:
        f.write(content)


@router.post("/avatar/image")
async def upload_avatar_image(
    file: UploadFile = File(...),
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail={"error": {"code": "NO_FILENAME", "message": "文件名不能为空"}})

    content = await file.read()
    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=413, detail={"error": {"code": "FILE_TOO_LARGE", "message": "图片大小超过 10MB 限制"}})

    _, ext = os.path.splitext(file.filename.lower())
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_FILE_TYPE", "message": "仅支持 JPG/PNG/WebP 图片"}})

    upload_dir = os.path.join(settings.data_dir, "avatar")
    os.makedirs(upload_dir, exist_ok=True)
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(upload_dir, filename)

    await run_sync(_write_avatar_image, file_path, content)

    avatar_url = f"/static/avatar/{filename}"

    stmt = select(AvatarConfig).where(
        AvatarConfig.scenic_area_id == scenic_area_id,
        AvatarConfig.is_active == True,
    ).limit(1)
    result = await db.execute(stmt)
    config = result.scalar_one_or_none()

    if config is not None:
        config.avatar_url = avatar_url
        await db.commit()

    return {"status": "ok", "avatar_url": avatar_url}
