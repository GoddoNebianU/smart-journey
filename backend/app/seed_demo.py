import asyncio
import json
import uuid

from sqlalchemy import select

from app.database import async_session, init_db
from app.models import Attraction, AvatarConfig, Route, RouteAttraction, ScenicArea


DEMO_AREA = {
    "id": "lingshan",
    "name": "灵山胜境",
    "description": "无锡灵山胜境是国家AAAAA级旅游景区，以佛教文化为主题，集自然山水与人文景观于一体。",
    "location": "江苏省无锡市滨湖区马山灵山路",
    "level": "AAAAA",
    "open_hours": "07:30-17:30（冬季至17:00）",
}

DEMO_ATTRACTIONS = [
    {"id": "LS-001", "name": "灵山大佛", "position": "景区核心区域", "parameters": "佛像高88米，青铜铸造", "function": "佛教朝拜、观景", "culture": "世界著名大佛之一，象征和平与智慧", "description": "灵山大佛是世界著名的大佛之一，佛像高88米，连同莲花座总高101.5米。大佛面朝太湖，背靠灵山，庄严慈祥。", "highlights": "88米青铜大佛、抱佛脚祈福", "show_info": "全天开放", "remarks": "建议游览时间1小时", "tags": json.dumps(["宗教", "地标", "观景"], ensure_ascii=False), "sort_order": 1},
    {"id": "LS-002", "name": "九龙灌浴", "position": "大佛广场东侧", "parameters": "大型动态雕塑群", "function": "佛教文化体验", "culture": "再现释迦牟尼诞生时九龙喷水沐浴的传说", "description": "九龙灌浴是中国最大的动态音乐青铜雕塑群，每天定时表演。莲花中的太子佛像缓缓升起，九条龙同时喷水。", "highlights": "动态音乐喷泉表演、太子佛升空", "show_info": "每日10:00、11:30、14:00、16:00表演", "remarks": "表演约6分钟，提前占位", "tags": json.dumps(["宗教", "表演"], ensure_ascii=False), "sort_order": 2},
    {"id": "LS-003", "name": "梵宫", "position": "景区中部", "parameters": "建筑面积7万平方米", "function": "佛教艺术殿堂", "culture": "集佛教文化、建筑艺术于一体", "description": "灵山梵宫是一座集佛教文化、建筑艺术于一体的佛教艺术殿堂，内部金碧辉煌，穹顶壁画精美绝伦。", "highlights": "穹顶壁画、琉璃墙面、大型演出", "show_info": "全天开放，演出请关注当日时刻表", "remarks": "需穿鞋套进入", "tags": json.dumps(["宗教", "艺术", "建筑"], ensure_ascii=False), "sort_order": 3},
    {"id": "LS-004", "name": "五印坛城", "position": "景区北部", "parameters": "藏式建筑", "function": "藏传佛教文化体验", "culture": "展示藏传佛教艺术与文化", "description": "五印坛城是一座精美的藏式建筑，展示了藏传佛教的丰富文化和艺术，内部装饰华丽。", "highlights": "藏族文化展示、转经筒", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["宗教", "文化", "藏式"], ensure_ascii=False), "sort_order": 4},
    {"id": "LS-005", "name": "灵山小镇·拈花湾", "position": "景区东侧", "parameters": "禅意小镇", "function": "休闲度假、禅意体验", "culture": "以禅意文化为主题的度假小镇", "description": "拈花湾是一个以禅意文化为主题的度假小镇，建筑风格独特，集住宿、餐饮、文化体验于一体。", "highlights": "禅意建筑、花海、夜间灯光秀", "show_info": "全天开放，夜间灯光秀20:00", "remarks": "建议下午至夜间游览", "tags": json.dumps(["休闲", "禅意", "夜景"], ensure_ascii=False), "sort_order": 5},
    {"id": "LS-006", "name": "曼飞龙塔", "position": "景区南部", "parameters": "南传佛教风格佛塔", "function": "南传佛教文化展示", "culture": "展示南传上座部佛教建筑风格", "description": "曼飞龙塔以南传上座部佛教建筑风格建造，造型独特，塔身洁白。", "highlights": "南传佛教建筑、白塔", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["宗教", "建筑"], ensure_ascii=False), "sort_order": 6},
    {"id": "LS-007", "name": "天下第一掌", "position": "大佛景区入口", "parameters": "铜铸佛手掌，高11.7米", "function": "祈福", "culture": "按灵山大佛右手1:1复制", "description": "天下第一掌是按灵山大佛右手1:1复制的铜铸佛手掌，高11.7米，游客可触摸祈福。", "highlights": "摸佛手祈福", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["宗教", "祈福"], ensure_ascii=False), "sort_order": 7},
    {"id": "LS-008", "name": "百子戏弥勒", "position": "大佛广场附近", "parameters": "青铜雕塑", "function": "景观观赏", "culture": "百个顽童围绕弥勒佛嬉戏", "description": "百子戏弥勒是一组青铜雕塑，描绘了百个顽童围绕弥勒佛嬉戏的场景，生动有趣。", "highlights": "大型青铜群雕", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["雕塑", "文化"], ensure_ascii=False), "sort_order": 8},
    {"id": "LS-009", "name": "阿育王柱", "position": "景区入口", "parameters": "石柱高16.9米", "function": "佛教文化标志", "culture": "纪念阿育王弘扬佛法", "description": "阿育王柱高16.9米，顶部四只狮子面向四方，象征佛法传播四方。", "highlights": "石柱雕刻、四狮柱头", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["宗教", "历史"], ensure_ascii=False), "sort_order": 9},
    {"id": "LS-010", "name": "佛教文化博览馆", "position": "梵宫地下一层", "parameters": "展览面积3000平方米", "function": "佛教文化展览", "culture": "展示中国佛教发展历程", "description": "佛教文化博览馆展示了中国佛教的发展历程和丰富文化遗产，馆内藏品丰富。", "highlights": "佛教文物展览、多媒体展示", "show_info": "全天开放", "remarks": "", "tags": json.dumps(["宗教", "文化", "展览"], ensure_ascii=False), "sort_order": 10},
    {"id": "LS-011", "name": "灵山精舍", "position": "景区内", "parameters": "禅修中心", "function": "禅修体验、素食用餐", "culture": "提供禅修课程和素食体验", "description": "灵山精舍提供禅修体验课程和素食用餐服务，是游客体验佛教禅修文化的场所。", "highlights": "禅修体验、素食", "show_info": "需提前预约", "remarks": "", "tags": json.dumps(["禅修", "素食", "体验"], ensure_ascii=False), "sort_order": 11},
    {"id": "LS-012", "name": "吉祥颂", "position": "梵宫内", "parameters": "大型室内演出", "function": "文化演出", "culture": "展现佛教经典故事的大型演出", "description": "吉祥颂是梵宫内的大型室内演出，通过现代舞台技术展现佛教经典故事。", "highlights": "大型室内演出、声光电效果", "show_info": "请关注当日演出时刻表", "remarks": "座位有限，建议提前入场", "tags": json.dumps(["演出", "艺术"], ensure_ascii=False), "sort_order": 12},
]

DEMO_ROUTES = [
    {"id": "R-001", "name": "经典朝拜线", "tags": json.dumps(["宗教", "经典"], ensure_ascii=False), "duration_hours": 4.0, "description": "灵山经典朝拜路线，涵盖大佛、九龙灌浴、梵宫等核心景点。", "key_points": "大佛历史、佛教文化、建筑艺术", "sort_order": 1, "attraction_ids": ["LS-001", "LS-002", "LS-003", "LS-007"]},
    {"id": "R-002", "name": "文化深度游", "tags": json.dumps(["文化", "艺术", "深度"], ensure_ascii=False), "duration_hours": 6.0, "description": "深度体验灵山佛教文化，包含梵宫、博览馆、精舍禅修等。", "key_points": "佛教历史、艺术鉴赏、禅修体验", "sort_order": 2, "attraction_ids": ["LS-001", "LS-003", "LS-010", "LS-012", "LS-011"]},
    {"id": "R-003", "name": "休闲亲子线", "tags": json.dumps(["休闲", "亲子", "夜景"], ensure_ascii=False), "duration_hours": 5.0, "description": "适合家庭出游，涵盖拈花湾、九龙灌浴表演、夜景等。", "key_points": "互动体验、灯光秀、亲子活动", "sort_order": 3, "attraction_ids": ["LS-002", "LS-005", "LS-008", "LS-004"]},
]

DEMO_AVATAR = {
    "id": str(uuid.uuid4()),
    "name": "灵灵",
    "avatar_url": "",
    "voice_id": "bella",
    "voice_speed": 1.0,
}


async def seed():
    await init_db()

    async with async_session() as db:
        existing = await db.execute(select(ScenicArea).where(ScenicArea.id == "lingshan"))
        if existing.scalar():
            print("Demo data already seeded, skipping.")
            return

        area = ScenicArea(**DEMO_AREA)
        db.add(area)

        for a in DEMO_ATTRACTIONS:
            db.add(Attraction(scenic_area_id="lingshan", **a))

        for r in DEMO_ROUTES:
            attraction_ids = r.pop("attraction_ids")
            route = Route(scenic_area_id="lingshan", **r)
            db.add(route)
            await db.flush()
            for i, aid in enumerate(attraction_ids):
                db.add(RouteAttraction(route_id=route.id, attraction_id=aid, sort_order=i))

        avatar = AvatarConfig(scenic_area_id="lingshan", **DEMO_AVATAR)
        db.add(avatar)

        await db.commit()

    print("Demo data seeded successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
