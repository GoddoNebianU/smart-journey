import json

DATA = {
    'area': {
        'id': 'emeishan',
        'name': '峨眉山风景区',
        'description': '峨眉山是中国四大佛教名山之一，被誉为「峨眉天下秀」，最高峰万佛顶海拔3099米，是世界文化与自然双重遗产。',
        'location': '四川省乐山市峨眉山市',
        'level': 'AAAAA',
        'open_hours': '06:00-18:00（淡季07:00-17:30）',
    },
    'avatar': {'name': '峨眉仙', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'EM-001', 'name': '金顶', 'position': '峨眉山主峰', 'parameters': '海拔3077米', 'function': '朝拜观景', 'culture': '峨眉山精华所在，四面十方普贤金像', 'description': '金顶是峨眉山的精华所在，海拔3077米，四面十方普贤金像庄严矗立，可观云海、日出、佛光三大奇观。', 'highlights': '四面十方普贤、佛光奇观', 'show_info': '全天开放', 'remarks': '索道可达，注意高反', 'tags': json.dumps(["金顶", "佛教"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'EM-002', 'name': '万年寺', 'position': '峨眉山中部', 'parameters': '始建于东晋', 'function': '佛教朝拜', 'culture': '峨眉山历史最悠久的寺庙之一', 'description': '万年寺始建于东晋，是峨眉山历史最悠久的寺庙之一，寺内无梁砖殿造型独特，供奉普贤菩萨铜像。', 'highlights': '无梁砖殿、普贤铜像', 'show_info': '07:00-18:00', 'remarks': '', 'tags': json.dumps(["寺庙", "古建"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'EM-003', 'name': '清音阁', 'position': '峨眉山中山区', 'parameters': '海拔710米', 'function': '观景', 'culture': '峨眉山十景之一双桥清音', 'description': '清音阁是峨眉山十景之一，两江交汇处水声清越如琴，双桥清音为峨眉山最美景观之一。', 'highlights': '双桥清音、溪流交汇', 'show_info': '全天开放', 'remarks': '徒步可达', 'tags': json.dumps(["山水", "十景"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'EM-004', 'name': '自然生态猴区', 'position': '峨眉山中山区', 'parameters': '面积数百公顷', 'function': '观赏', 'culture': '中国最大的自然生态猴区', 'description': '峨眉山自然生态猴区是中国最大的野生猕猴栖息地，猴群活泼可爱，与游客互动有趣。', 'highlights': '野生猕猴、互动体验', 'show_info': '全天开放', 'remarks': '注意保管随身物品', 'tags': json.dumps(["猕猴", "生态"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'EM-005', 'name': '报国寺', 'position': '峨眉山脚', 'parameters': '海拔533米', 'function': '佛教朝拜', 'culture': '峨眉山入山第一大寺', 'description': '报国寺是峨眉山入山第一大寺，建于明代，寺内供奉普贤菩萨，是登山的起点。', 'highlights': '入山第一寺、明代古刹', 'show_info': '07:00-18:00', 'remarks': '登山起点', 'tags': json.dumps(["寺庙", "起点"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'EM-R01', 'name': '金顶朝拜线', 'tags': json.dumps(["朝拜", "经典"], ensure_ascii=False), 'duration_hours': 6.0, 'description': '从报国寺乘车上金顶，朝拜四面十方普贤金像，观云海佛光。', 'key_points': '普贤金像、云海佛光', 'sort_order': 1, 'attraction_ids': ['EM-005', 'EM-001']},
        {'id': 'EM-R02', 'name': '中山徒步线', 'tags': json.dumps(["徒步", "生态"], ensure_ascii=False), 'duration_hours': 5.0, 'description': '徒步中山区清音阁至猴区，体验峨眉山水生态之美。', 'key_points': '双桥清音、野生猕猴', 'sort_order': 2, 'attraction_ids': ['EM-003', 'EM-004', 'EM-002']},
    ],
}
