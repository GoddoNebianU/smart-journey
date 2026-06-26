import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin_auth import verify_api_key
from app.database import get_db
from app.models.avatar_config import AvatarConfig
from app.schemas.avatar import (
    AvatarConfigResponse,
    AvatarConfigUpdate,
    AvatarListResponse,
)
from app.schemas.report import (
    DashboardResponse,
    GenerateReportResponse,
    KeywordsResponse,
    ReportRequest,
    SentimentResponse,
)
from app.services import analytics_service

router = APIRouter(prefix="/api/admin", tags=["admin-reports"], dependencies=[Depends(verify_api_key)])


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
        return AvatarConfigResponse(id="default", name=None, avatar_id=None, voice_id=None, voice_speed=1.0, is_active=True)

    return AvatarConfigResponse(
        id=config.id,
        name=config.name,
        avatar_id=config.avatar_id,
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


@router.get("/avatar/avatars", response_model=AvatarListResponse)
async def list_avatars():
    """返回可用数字人形象列表（扫描 data/avatars/ 目录）。"""
    from app.services import avatar_service

    return AvatarListResponse(avatars=avatar_service.list_avatars())
