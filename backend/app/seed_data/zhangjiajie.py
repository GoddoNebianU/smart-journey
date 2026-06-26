import json

DATA = {
    'area': {
        'id': 'zhangjiajie',
        'name': '张家界武陵源风景区',
        'description': '张家界以独特的石英砂岩峰林地貌闻名，三千奇峰拔地而起，被誉为「扩大的盆景，缩小的仙境」，是世界自然遗产。',
        'location': '湖南省张家界市',
        'level': 'AAAAA',
        'open_hours': '07:00-18:00（淡季至17:00）',
    },
    'avatar': {'name': '阿凡', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'ZJ-001', 'name': '天门山', 'position': '张家界市区', 'parameters': '主峰海拔1518.6米', 'function': '观景、探险', 'culture': '天门洞为世界最高海拔天然穿山溶洞', 'description': '天门山主峰海拔1518.6米，天门洞高131.5米宽57米，是世界最高海拔天然穿山溶洞，玻璃栈道惊险刺激。', 'highlights': '天门洞、玻璃栈道', 'show_info': '全天开放', 'remarks': '需乘索道或公路上山', 'tags': json.dumps(["山峰", "探险"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'ZJ-002', 'name': '袁家界', 'position': '武陵源核心区', 'parameters': '海拔1100米', 'function': '观景', 'culture': '阿凡达悬浮山取景地', 'description': '袁家界是电影《阿凡达》悬浮山取景地，乾坤柱高约150米，顶部植被郁郁葱葱，宛如仙境。', 'highlights': '乾坤柱、阿凡达取景地', 'show_info': '全天开放', 'remarks': '百龙天梯可达', 'tags': json.dumps(["峰林", "影视"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'ZJ-003', 'name': '金鞭溪', 'position': '张家界国家森林公园', 'parameters': '全长约7.5千米', 'function': '徒步', 'culture': '山水画廊，溪水清澈', 'description': '金鞭溪全长约7.5千米，溪水清澈见底，两岸奇峰耸立，被称为山水画廊，是最美的峡谷溪流。', 'highlights': '清澈溪流、峡谷风光', 'show_info': '全天开放', 'remarks': '徒步约2.5小时', 'tags': json.dumps(["溪流", "徒步"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'ZJ-004', 'name': '天子山', 'position': '武陵源北部', 'parameters': '海拔1262米', 'function': '观景', 'culture': '俯瞰武陵源全景最佳点', 'description': '天子山海拔1262米，云雾缭绕，可俯瞰整个武陵源全景，被誉为扩大的盆景最佳观赏点。', 'highlights': '全景俯瞰、云海奇观', 'show_info': '全天开放', 'remarks': '索道可达山顶', 'tags': json.dumps(["观景", "云海"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'ZJ-005', 'name': '十里画廊', 'position': '索溪峪', 'parameters': '长约5千米', 'function': '观光', 'culture': '两岸奇峰如画，步步皆景', 'description': '十里画廊长约5千米，两岸奇峰异石如画，可步行或乘小火车游览，步步皆景。', 'highlights': '奇峰如画、小火车观光', 'show_info': '全天开放', 'remarks': '建议乘小火车', 'tags': json.dumps(["画廊", "观光"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'ZJ-R01', 'name': '峰林精华线', 'tags': json.dumps(["精华", "峰林"], ensure_ascii=False), 'duration_hours': 6.0, 'description': '涵盖袁家界、天子山等峰林核心景观。', 'key_points': '阿凡达取景地、峰林奇观', 'sort_order': 1, 'attraction_ids': ['ZJ-002', 'ZJ-004']},
        {'id': 'ZJ-R02', 'name': '峡谷探险线', 'tags': json.dumps(["探险", "溪流"], ensure_ascii=False), 'duration_hours': 5.0, 'description': '沿金鞭溪徒步，经十里画廊，体验张家界峡谷之美。', 'key_points': '溪流徒步、画廊风光', 'sort_order': 2, 'attraction_ids': ['ZJ-003', 'ZJ-005']},
    ],
}
