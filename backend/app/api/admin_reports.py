import json
import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.admin_auth import verify_api_key
from app.config import settings
from app.database import get_db
from app.models.avatar_config import AvatarConfig
from app.models.daily_stat import DailyStat
from app.models.interaction_log import InteractionLog
from app.models.session import Session
from app.schemas.avatar import AvatarConfigResponse, AvatarConfigUpdate
from app.schemas.report import (
    DashboardResponse,
    GenerateReportResponse,
    KeywordItem,
    KeywordsResponse,
    ReportRequest,
    SentimentResponse,
    SentimentTrendItem,
    TrendItem,
)

router = APIRouter(prefix="/api/admin", tags=["admin-reports"], dependencies=[Depends(verify_api_key)])

MAX_IMAGE_SIZE = 10 * 1024 * 1024


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    from datetime import date

    today = date.today()

    sessions_stmt = select(func.count()).select_from(Session).where(
        Session.scenic_area_id == scenic_area_id,
        func.date(Session.started_at) == today,
    )
    sessions_result = await db.execute(sessions_stmt)
    today_sessions = sessions_result.scalar() or 0

    online_stmt = select(func.count()).select_from(Session).where(
        Session.scenic_area_id == scenic_area_id,
        Session.ended_at.is_(None),
    )
    online_result = await db.execute(online_stmt)
    online_visitors = online_result.scalar() or 0

    stat_stmt = select(DailyStat).where(
        DailyStat.scenic_area_id == scenic_area_id,
        DailyStat.date == today,
    )
    stat_result = await db.execute(stat_stmt)
    today_stat = stat_result.scalar_one_or_none()

    satisfaction = 0.0
    top_keywords = []
    if today_stat and (today_stat.positive_count + today_stat.negative_count) > 0:
        satisfaction = round(
            today_stat.positive_count / (today_stat.positive_count + today_stat.negative_count), 2
        )
    if today_stat and today_stat.top_keywords:
        top_keywords = [KeywordItem(**kw) for kw in json.loads(today_stat.top_keywords)]

    trend_stmt = (
        select(DailyStat)
        .where(DailyStat.scenic_area_id == scenic_area_id)
        .order_by(DailyStat.date.desc())
        .limit(30)
    )
    trend_result = await db.execute(trend_stmt)
    trend_stats = trend_result.scalars().all()

    trend_items = []
    for s in reversed(trend_stats):
        sat = 0.0
        if (s.positive_count + s.negative_count) > 0:
            sat = round(s.positive_count / (s.positive_count + s.negative_count), 2)
        trend_items.append(TrendItem(
            date=s.date.isoformat(),
            sessions=s.total_sessions,
            satisfaction=sat,
        ))

    return DashboardResponse(
        today={
            "sessions": today_sessions,
            "online_visitors": online_visitors,
            "satisfaction": satisfaction,
            "top_keywords": [kw.model_dump() for kw in top_keywords],
        },
        trend=trend_items,
    )


@router.get("/reports/sentiment", response_model=SentimentResponse)
async def get_sentiment_report(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    from datetime import date, timedelta

    end_date = date.today()
    start_date = end_date - timedelta(days=29)

    stmt = (
        select(DailyStat)
        .where(
            DailyStat.scenic_area_id == scenic_area_id,
            DailyStat.date >= start_date,
            DailyStat.date <= end_date,
        )
        .order_by(DailyStat.date)
    )
    result = await db.execute(stmt)
    stats = result.scalars().all()

    trend = []
    for s in stats:
        neutral = s.total_messages - s.positive_count - s.negative_count
        trend.append(SentimentTrendItem(
            date=s.date.isoformat(),
            positive=s.positive_count,
            neutral=max(neutral, 0),
            negative=s.negative_count,
        ))
    return SentimentResponse(trend=trend)


@router.get("/reports/keywords", response_model=KeywordsResponse)
async def get_keywords_report(
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(DailyStat)
        .where(DailyStat.scenic_area_id == scenic_area_id)
        .order_by(DailyStat.date.desc())
        .limit(30)
    )
    result = await db.execute(stmt)
    stats = result.scalars().all()

    word_counts: dict[str, int] = {}
    for s in stats:
        if s.top_keywords:
            for kw in json.loads(s.top_keywords):
                word = kw.get("word", "")
                count = kw.get("count", 0)
                word_counts[word] = word_counts.get(word, 0) + count

    sorted_keywords = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:50]
    keywords = [KeywordItem(word=w, count=c).model_dump() for w, c in sorted_keywords]
    return {"keywords": keywords}


@router.post("/reports/generate", response_model=GenerateReportResponse)
async def generate_report(
    body: ReportRequest,
    scenic_area_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    from app.services.analytics_service import generate_report as _generate

    report_text = await _generate(db, scenic_area_id, body.start_date, body.end_date)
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

    import uuid as _uuid
    _, ext = os.path.splitext(file.filename.lower())
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise HTTPException(status_code=400, detail={"error": {"code": "INVALID_FILE_TYPE", "message": "仅支持 JPG/PNG/WebP 图片"}})

    upload_dir = os.path.join(settings.data_dir, "avatar")
    os.makedirs(upload_dir, exist_ok=True)
    filename = f"{_uuid.uuid4()}{ext}"
    file_path = os.path.join(upload_dir, filename)

    with open(file_path, "wb") as f:
        f.write(content)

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
