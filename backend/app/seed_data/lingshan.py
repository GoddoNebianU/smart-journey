import json

DATA = {
    'area': {
        'id': 'lingshan',
        'name': '灵山胜境',
        'description': '无锡灵山胜境是国家AAAAA级旅游景区，以佛教文化为主题，集自然山水与人文景观于一体。',
        'location': '江苏省无锡市滨湖区马山灵山路',
        'level': 'AAAAA',
        'open_hours': '07:30-17:30（冬季至17:00）',
    },
    'avatar': {'name': '灵灵', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'LS-001', 'name': '灵山大佛', 'position': '景区核心区域', 'parameters': '佛像高88米，青铜铸造', 'function': '佛教朝拜、观景', 'culture': '世界著名大佛之一，象征和平与智慧', 'description': '灵山大佛是世界著名的大佛之一，佛像高88米，连同莲花座总高101.5米。大佛面朝太湖，背靠灵山，庄严慈祥。', 'highlights': '88米青铜大佛、抱佛脚祈福', 'show_info': '全天开放', 'remarks': '建议游览时间1小时', 'tags': json.dumps(["宗教", "地标", "观景"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'LS-002', 'name': '九龙灌浴', 'position': '大佛广场东侧', 'parameters': '大型动态雕塑群', 'function': '佛教文化体验', 'culture': '再现释迦牟尼诞生时九龙喷水沐浴的传说', 'description': '九龙灌浴是中国最大的动态音乐青铜雕塑群，每天定时表演。莲花中的太子佛像缓缓升起，九条龙同时喷水。', 'highlights': '动态音乐喷泉表演、太子佛升空', 'show_info': '每日10:00、11:30、14:00、16:00表演', 'remarks': '表演约6分钟，提前占位', 'tags': json.dumps(["宗教", "表演"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'LS-003', 'name': '梵宫', 'position': '景区中部', 'parameters': '建筑面积7万平方米', 'function': '佛教艺术殿堂', 'culture': '集佛教文化、建筑艺术于一体', 'description': '灵山梵宫是一座集佛教文化、建筑艺术于一体的佛教艺术殿堂，内部金碧辉煌，穹顶壁画精美绝伦。', 'highlights': '穹顶壁画、琉璃墙面、大型演出', 'show_info': '全天开放，演出请关注当日时刻表', 'remarks': '需穿鞋套进入', 'tags': json.dumps(["宗教", "艺术", "建筑"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'LS-004', 'name': '五印坛城', 'position': '景区北部', 'parameters': '藏式建筑', 'function': '藏传佛教文化体验', 'culture': '展示藏传佛教艺术与文化', 'description': '五印坛城是一座精美的藏式建筑，展示了藏传佛教的丰富文化和艺术，内部装饰华丽。', 'highlights': '藏族文化展示、转经筒', 'show_info': '全天开放', 'remarks': '', 'tags': json.dumps(["宗教", "文化", "藏式"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'LS-005', 'name': '灵山小镇·拈花湾', 'position': '景区东侧', 'parameters': '禅意小镇', 'function': '休闲度假、禅意体验', 'culture': '以禅意文化为主题的度假小镇', 'description': '拈花湾是一个以禅意文化为主题的度假小镇，建筑风格独特，集住宿、餐饮、文化体验于一体。', 'highlights': '禅意建筑、花海、夜间灯光秀', 'show_info': '全天开放，夜间灯光秀20:00', 'remarks': '建议下午至夜间游览', 'tags': json.dumps(["休闲", "禅意", "夜景"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'LS-R01', 'name': '经典朝拜线', 'tags': json.dumps(["宗教", "经典"], ensure_ascii=False), 'duration_hours': 4.0, 'description': '灵山经典朝拜路线，涵盖大佛、九龙灌浴、梵宫等核心景点。', 'key_points': '大佛历史、佛教文化、建筑艺术', 'sort_order': 1, 'attraction_ids': ['LS-001', 'LS-002', 'LS-003']},
        {'id': 'LS-R02', 'name': '文化深度游', 'tags': json.dumps(["文化", "艺术"], ensure_ascii=False), 'duration_hours': 6.0, 'description': '深度体验灵山佛教文化，包含梵宫、五印坛城等。', 'key_points': '佛教历史、艺术鉴赏', 'sort_order': 2, 'attraction_ids': ['LS-001', 'LS-003', 'LS-004']},
    ],
}
