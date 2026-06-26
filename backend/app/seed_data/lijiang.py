import json

DATA = {
    'area': {
        'id': 'lijiang',
        'name': '丽江古城景区',
        'description': '丽江古城始建于宋末元初，是中国以整座古城申报世界文化遗产获得成功的两座古城之一，纳西族文化底蕴深厚。',
        'location': '云南省丽江市古城区',
        'level': 'AAAAA',
        'open_hours': '全天开放',
    },
    'avatar': {'name': '纳西', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'LJ-001', 'name': '四方街', 'position': '古城中心', 'parameters': '古城核心广场', 'function': '文化体验', 'culture': '茶马古道上重要枢纽', 'description': '四方街是丽江古城的中心广场，曾是茶马古道上的重要贸易集散地，如今是游客集散和文化活动中心。', 'highlights': '古城中心、纳西歌舞', 'show_info': '全天开放', 'remarks': '晚上有篝火打跳', 'tags': json.dumps(["广场", "文化"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'LJ-002', 'name': '木府', 'position': '古城南部', 'parameters': '占地46亩', 'function': '文化游览', 'culture': '纳西族木氏土司府邸，号称南方故宫', 'description': '木府是纳西族木氏土司的府邸，号称南方故宫，建筑宏伟，展示了纳西族的历史文化和权力兴衰。', 'highlights': '南方故宫、纳西土司文化', 'show_info': '08:30-17:30', 'remarks': '需单独购票', 'tags': json.dumps(["古建", "土司"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'LJ-003', 'name': '大水车', 'position': '古城北入口', 'parameters': '古城标志', 'function': '打卡', 'culture': '丽江古城标志性景观', 'description': '大水车位于古城北入口，是丽江古城的标志性景观，两座巨大的水车缓缓转动，是游客必到的打卡点。', 'highlights': '古城标志、打卡必到', 'show_info': '全天开放', 'remarks': '拍照最佳时间为清晨', 'tags': json.dumps(["地标", "打卡"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'LJ-004', 'name': '万古楼', 'position': '狮子山', 'parameters': '木结构观景楼', 'function': '观景', 'culture': '登楼可俯瞰丽江古城全景', 'description': '万古楼位于狮子山上，是丽江古城最高点，登楼可俯瞰古城全貌和远处玉龙雪山。', 'highlights': '古城全景、远眺雪山', 'show_info': '08:30-18:00', 'remarks': '需登狮子山', 'tags': json.dumps(["观景", "古城全景"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'LJ-005', 'name': '黑龙潭公园', 'position': '古城北端', 'parameters': '占地约40公顷', 'function': '游览', 'culture': '以玉龙雪山倒影闻名', 'description': '黑龙潭公园位于古城北端，潭水清澈如镜，天气晴好时可见玉龙雪山倒映水中，景色如画。', 'highlights': '雪山倒影、古桥亭台', 'show_info': '07:00-19:00', 'remarks': '清晨拍照最佳', 'tags': json.dumps(["公园", "雪山倒影"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'LJ-R01', 'name': '古城漫步线', 'tags': json.dumps(["漫步", "文化"], ensure_ascii=False), 'duration_hours': 3.0, 'description': '从大水车入城，经四方街至木府，体验古城纳西风情。', 'key_points': '水车打卡、四方街、木府', 'sort_order': 1, 'attraction_ids': ['LJ-003', 'LJ-001', 'LJ-002']},
        {'id': 'LJ-R02', 'name': '全景观景线', 'tags': json.dumps(["观景", "全景"], ensure_ascii=False), 'duration_hours': 4.0, 'description': '登万古楼俯瞰古城，再至黑龙潭赏雪山倒影。', 'key_points': '古城全景、雪山倒影', 'sort_order': 2, 'attraction_ids': ['LJ-004', 'LJ-005']},
    ],
}
