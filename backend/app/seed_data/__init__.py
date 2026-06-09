from typing import Any

from app.seed_data.lingshan import DATA as lingshan
from app.seed_data.huangshan import DATA as huangshan
from app.seed_data.jiuzhaigou import DATA as jiuzhaigou
from app.seed_data.zhangjiajie import DATA as zhangjiajie
from app.seed_data.xihu import DATA as xihu
from app.seed_data.gugong import DATA as gugong
from app.seed_data.taishan import DATA as taishan
from app.seed_data.guilin import DATA as guilin
from app.seed_data.emeishan import DATA as emeishan
from app.seed_data.lijiang import DATA as lijiang

ALL_AREAS: list[dict[str, Any]] = [
    lingshan, huangshan, jiuzhaigou, zhangjiajie, xihu,
    gugong, taishan, guilin, emeishan, lijiang,
]
