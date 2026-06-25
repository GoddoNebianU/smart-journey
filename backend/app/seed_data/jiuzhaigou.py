import json

DATA = {
    'area': {
        'id': 'jiuzhaigou',
        'name': '九寨沟风景区',
        'description': '九寨沟以翠海、叠瀑、彩林、雪峰、藏情、蓝冰「六绝」闻名，被誉为「童话世界」，是世界自然遗产。',
        'location': '四川省阿坝藏族羌族自治州九寨沟县',
        'level': 'AAAAA',
        'open_hours': '08:30-17:00（淡季至16:30）',
    },
    'avatar': {'name': '九妹', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'JZ-001', 'name': '五花海', 'position': '日则沟', 'parameters': '色彩最丰富的海子', 'function': '观赏', 'culture': '九寨沟色彩最丰富的海子', 'description': '五花海是九寨沟色彩最丰富的海子，湖水呈鹅黄、翠绿、天蓝等色交织，俯瞰如孔雀开屏，美不胜收。', 'highlights': '五彩湖水、孔雀开屏', 'show_info': '全天可观赏', 'remarks': '秋季色彩最丰富', 'tags': json.dumps(["海子", "色彩"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'JZ-002', 'name': '诺日朗瀑布', 'position': '三条沟交汇处', 'parameters': '宽约300米', 'function': '观赏', 'culture': '中国最宽的高山瀑布之一', 'description': '诺日朗瀑布是中国最宽的高山瀑布之一，宽约300米，水流从钙华滩上飞泻而下，气势磅礴壮观。', 'highlights': '中国最宽瀑布之一', 'show_info': '全天可观赏', 'remarks': '', 'tags': json.dumps(["瀑布", "壮观"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'JZ-003', 'name': '五彩池', 'position': '则查洼沟', 'parameters': '最小最艳丽的海子', 'function': '观赏', 'culture': '九寨之眼，冬季亦不结冰', 'description': '五彩池是九寨沟最小而最艳丽的海子，人称九寨之眼，池水五彩斑斓，冬季亦不结冰，神奇瑰丽。', 'highlights': '九寨之眼、五彩斑斓', 'show_info': '全天可观赏', 'remarks': '', 'tags': json.dumps(["海子", "奇观"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'JZ-004', 'name': '长海', 'position': '则查洼沟尽头', 'parameters': '海拔3101米', 'function': '观赏', 'culture': '九寨沟海拔最高面积最大的海子', 'description': '长海是九寨沟海拔最高、面积最大的海子，海拔3101米，湖水碧蓝深邃，四周雪峰环绕。', 'highlights': '最高海子、雪峰环绕', 'show_info': '全天可观赏', 'remarks': '海拔较高注意高反', 'tags': json.dumps(["海子", "雪山"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'JZ-005', 'name': '珍珠滩瀑布', 'position': '日则沟', 'parameters': '钙华堆积台地', 'function': '观赏', 'culture': '水流溅起无数水珠如珍珠', 'description': '珍珠滩瀑布水流经钙华滩地溅起无数水珠，宛如粒粒洁白珍珠，是九寨沟最具代表性的瀑布之一。', 'highlights': '珍珠般水珠、西游记取景地', 'show_info': '全天可观赏', 'remarks': '', 'tags': json.dumps(["瀑布", "经典"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'JZ-R01', 'name': '日则沟精华线', 'tags': json.dumps(["精华", "瀑布"], ensure_ascii=False), 'duration_hours': 5.0, 'description': '游览五花海、珍珠滩瀑布等日则沟核心景观。', 'key_points': '五彩海子、瀑布群', 'sort_order': 1, 'attraction_ids': ['JZ-001', 'JZ-005']},
        {'id': 'JZ-R02', 'name': '全景环线', 'tags': json.dumps(["全景", "深度"], ensure_ascii=False), 'duration_hours': 8.0, 'description': '覆盖三条沟全部精华景点，适合一整天深度游览。', 'key_points': '海子群、瀑布、雪山', 'sort_order': 2, 'attraction_ids': ['JZ-001', 'JZ-002', 'JZ-003', 'JZ-004']},
    ],
}
