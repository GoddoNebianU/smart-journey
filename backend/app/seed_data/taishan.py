import json

DATA = {
    'area': {
        'id': 'taishan',
        'name': '泰山风景区',
        'description': '泰山被古人视为「直通帝座」的天堂，有「五岳之首」「天下第一山」之称，是世界文化与自然双重遗产，历代帝王封禅之地。',
        'location': '山东省泰安市泰山区红门路',
        'level': 'AAAAA',
        'open_hours': '全天开放（红门06:00-18:00）',
    },
    'avatar': {'name': '岱宗', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'TS-001', 'name': '南天门', 'position': '泰山顶部', 'parameters': '海拔1460米', 'function': '登顶标志', 'culture': '泰山登顶标志性建筑', 'description': '南天门位于泰山顶部，是登顶的标志性建筑，门楼巍峨壮观，过此门即入天界。', 'highlights': '登顶标志、天街入口', 'show_info': '全天开放', 'remarks': '十八盘攀登终点', 'tags': json.dumps(["登顶", "标志"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'TS-002', 'name': '十八盘', 'position': '泰山中部', 'parameters': '1633级台阶', 'function': '登山步道', 'culture': '泰山最险峻的登山路段', 'description': '十八盘是泰山最险峻的登山路段，共1633级台阶，蜿蜒盘旋于悬崖峭壁之间，是泰山登山的最大挑战。', 'highlights': '1633级台阶、险峻壮观', 'show_info': '全天开放', 'remarks': '体力要求高，可乘索道替代', 'tags': json.dumps(["登山", "险峻"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'TS-003', 'name': '玉皇顶', 'position': '泰山最高处', 'parameters': '海拔1545米', 'function': '观景', 'culture': '泰山最高峰，历代帝王封禅之地', 'description': '玉皇顶是泰山最高峰，海拔1545米，上有玉皇庙，登顶可「一览众山小」，是观日出的最佳位置。', 'highlights': '泰山之巅、观日出', 'show_info': '全天开放', 'remarks': '日出前需提前到达', 'tags': json.dumps(["主峰", "日出"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'TS-004', 'name': '日观峰', 'position': '玉皇顶东南', 'parameters': '海拔约1500米', 'function': '观日出', 'culture': '泰山观日出最佳位置', 'description': '日观峰位于玉皇顶东南方，是泰山观日出的最佳位置，天气晴好时可看到壮观的旭日东升。', 'highlights': '旭日东升、云海日出', 'show_info': '全天开放', 'remarks': '建议凌晨4点前到达', 'tags': json.dumps(["日出", "云海"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'TS-005', 'name': '岱庙', 'position': '泰安市区', 'parameters': '占地96000平方米', 'function': '文化游览', 'culture': '泰山最大的古建筑群，历代帝王祭祀之所', 'description': '岱庙是泰山最大的古建筑群，与北京故宫、曲阜三孔并称中国三大古建筑群，是历代帝王祭祀泰山神之所。', 'highlights': '三大古建筑群之一、天贶殿', 'show_info': '08:00-17:30', 'remarks': '登山前可先参观', 'tags': json.dumps(["古建", "文化"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'TS-R01', 'name': '经典登顶线', 'tags': json.dumps(["经典", "登山"], ensure_ascii=False), 'duration_hours': 6.0, 'description': '从红门经十八盘登南天门至玉皇顶，体验泰山雄伟。', 'key_points': '十八盘、南天门、玉皇顶', 'sort_order': 1, 'attraction_ids': ['TS-002', 'TS-001', 'TS-003']},
        {'id': 'TS-R02', 'name': '日出观景线', 'tags': json.dumps(["日出", "自然"], ensure_ascii=False), 'duration_hours': 4.0, 'description': '夜登或住山顶，凌晨至日观峰观日出，再游览山顶景点。', 'key_points': '旭日东升、一览众山小', 'sort_order': 2, 'attraction_ids': ['TS-004', 'TS-003', 'TS-001']},
    ],
}
