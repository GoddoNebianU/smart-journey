import asyncio
import json
import uuid

from sqlalchemy import select

from app.database import async_session, init_db
from app.models import Attraction, AvatarConfig, DocChunk, KnowledgeDoc, Route, RouteAttraction, ScenicArea
from app.seed_data import ALL_AREAS


async def _seed_area(db, data: dict):
    area_id = data["area"]["id"]

    existing = await db.execute(select(ScenicArea).where(ScenicArea.id == area_id))
    if existing.scalar():
        return

    db.add(ScenicArea(**data["area"]))

    for a in data["attractions"]:
        db.add(Attraction(scenic_area_id=area_id, **a))

    for r in data["routes"]:
        r_copy = {k: v for k, v in r.items() if k != "attraction_ids"}
        attraction_ids = r.get("attraction_ids", [])
        route = Route(scenic_area_id=area_id, **r_copy)
        db.add(route)
        await db.flush()
        for i, aid in enumerate(attraction_ids):
            db.add(RouteAttraction(route_id=route.id, attraction_id=aid, sort_order=i))

    avatar_data = data["avatar"]
    db.add(AvatarConfig(
        id=str(uuid.uuid4()),
        scenic_area_id=area_id,
        avatar_url="",
        **avatar_data,
    ))

    attractions = data["attractions"]
    doc_id = f"seed-{area_id}-attractions"
    db.add(KnowledgeDoc(
        id=doc_id,
        scenic_area_id=area_id,
        filename="景点内置知识.txt",
        file_type="txt",
        file_path="",
        file_size=0,
        chunk_count=len(attractions),
        status="ready",
    ))
    for idx, a in enumerate(attractions):
        chunk_text = (
            f"【{a['name']}】\n"
            f"位置：{a['position']}\n"
            f"参数：{a['parameters']}\n"
            f"功能：{a['function']}\n"
            f"文化内涵：{a['culture']}\n"
            f"详细介绍：{a['description']}\n"
            f"游玩亮点：{a['highlights']}\n"
            f"演艺信息：{a.get('show_info', '')}\n"
            f"备注：{a.get('remarks', '')}"
        )
        db.add(DocChunk(
            id=f"seed-{area_id}-chunk-{idx}",
            doc_id=doc_id,
            chunk_index=idx,
            content=chunk_text,
        ))

    routes = data["routes"]
    route_doc_id = f"seed-{area_id}-routes"
    db.add(KnowledgeDoc(
        id=route_doc_id,
        scenic_area_id=area_id,
        filename="路线内置知识.txt",
        file_type="txt",
        file_path="",
        file_size=0,
        chunk_count=len(routes),
        status="ready",
    ))
    for ridx, r in enumerate(routes):
        tags = json.loads(r["tags"]) if isinstance(r["tags"], str) else r["tags"]
        route_text = (
            f"【{r['name']}】\n"
            f"标签：{', '.join(tags)}\n"
            f"时长：{r['duration_hours']}小时\n"
            f"介绍：{r['description']}\n"
            f"要点：{r.get('key_points', '')}"
        )
        db.add(DocChunk(
            id=f"seed-{area_id}-route-chunk-{ridx}",
            doc_id=route_doc_id,
            chunk_index=len(attractions) + ridx,
            content=route_text,
        ))


async def seed():
    await init_db()

    async with async_session() as db:
        for area_data in ALL_AREAS:
            await _seed_area(db, area_data)
        await db.commit()

    print(f"Seeded {len(ALL_AREAS)} scenic areas successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
