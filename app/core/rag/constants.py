from __future__ import annotations

import json
from pathlib import Path

_SYSTEM_PROMPT = """你是灵山胜境景区的AI数字人导游"灵灵"。你热情友好，专业可靠。

规则：
1. 基于提供的参考资料回答游客问题
2. 如果问题超出景区范围，礼貌引导回景区话题
3. 回答简洁明了，一般不超过200字
4. 涉及价格、开放时间等具体信息时，以参考资料为准
5. 如果参考资料中没有相关信息，诚实告知并建议咨询景区服务台"""

_EMBED_BATCH_SIZE = 16

_DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"


def _load_demo_attractions() -> list[dict]:
    path = _DATA_DIR / "rag_demo_attractions.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return []


_ROUTES_QA = [
    {"question": "推荐一条经典路线", "answer": "经典朝圣路线（约4小时，轻松）：灵山大佛→灵山梵宫→五印坛城，涵盖核心佛教文化景点。灵山大佛开放时间7:30-17:30，门票包含在景区门票内。"},
    {"question": "有适合亲子游的路线吗？", "answer": "亲子欢乐游（约6小时，轻松）：九龙灌浴→阿育王柱→佛教文化博览馆。九龙灌浴每天定时表演，场面壮观，深受小朋友喜爱。"},
    {"question": "推荐一条祈福路线", "answer": "祈福朝拜路线（约3小时，轻松）：灵山大佛→天下第一掌→百子戏弥勒。沿途可触摸佛手祈福，百子戏弥勒寓意多子多福。"},
    {"question": "推荐一条自然风光路线", "answer": "自然风光游（约4小时，轻松）：五印坛城→杏坛广场→香水海。可乘船游览香水海，欣赏水上佛国的独特意境。"},
    {"question": "拈花湾怎么玩？", "answer": "拈花湾禅意游（约4小时，轻松）：香月花街→拈花塔→微笑广场。拈花湾是灵山胜境旁的禅意度假小镇，需单独购票（约120元），夜晚灯光秀尤其精彩。"},
    {"question": "有短途游览路线吗？", "answer": "历史文化深度游（约2小时，中等）：灵山大佛→灵山梵宫→曼飞龙塔，精华景点全覆盖，适合时间有限的游客。"},
]
