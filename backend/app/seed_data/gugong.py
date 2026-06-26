import json

DATA = {
    'area': {
        'id': 'gugong',
        'name': '故宫博物院',
        'description': '故宫旧称紫禁城，是明清两代皇宫，占地72万平方米，拥有宫殿建筑9千余间，是世界上现存规模最大、保存最完整的木质结构古建筑群。',
        'location': '北京市东城区景山前街4号',
        'level': 'AAAAA',
        'open_hours': '08:30-17:00（周一闭馆）',
    },
    'avatar': {'name': '小宫', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'GG-001', 'name': '太和殿', 'position': '中轴线核心', 'parameters': '面积2377平方米', 'function': '皇家大典', 'culture': '中国现存最大的木结构殿宇', 'description': '太和殿俗称金銮殿，是中国现存最大的木结构殿宇，明清两代皇帝举行盛大典礼之所，建筑庄严宏伟。', 'highlights': '金銮殿、龙椅宝座', 'show_info': '随故宫开放', 'remarks': '殿内不可进入', 'tags': json.dumps(["宫殿", "地标"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'GG-002', 'name': '乾清宫', 'position': '内廷正殿', 'parameters': '明代建筑', 'function': '皇帝寝宫', 'culture': '清代皇帝处理日常政务之处', 'description': '乾清宫是内廷后三宫之首，明代为皇帝寝宫，清代为处理日常政务和举行宴饮之所。', 'highlights': '正大光明匾、皇帝寝宫', 'show_info': '随故宫开放', 'remarks': '', 'tags': json.dumps(["宫殿", "历史"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'GG-003', 'name': '御花园', 'position': '中轴线最北端', 'parameters': '面积12000平方米', 'function': '皇家园林', 'culture': '明清帝后休憩游赏之所', 'description': '御花园位于故宫最北端，园内古柏苍松、奇石罗布，是明清帝后休憩游赏的御苑。', 'highlights': '古树奇石、堆秀山', 'show_info': '随故宫开放', 'remarks': '', 'tags': json.dumps(["园林", "古树"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'GG-004', 'name': '珍宝馆', 'position': '东部区域', 'parameters': '需另购门票', 'function': '文物展览', 'culture': '展示皇家珍贵文物收藏', 'description': '珍宝馆展出皇家珍藏的金银珠宝、玉器翡翠等珍贵文物，工艺精湛，令人叹为观止。', 'highlights': '金银珠宝、皇家珍藏', 'show_info': '08:30-16:00', 'remarks': '需另购珍宝馆门票', 'tags': json.dumps(["珍宝", "展览"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'GG-005', 'name': '钟表馆', 'position': '奉先殿区域', 'parameters': '需另购门票', 'function': '钟表展览', 'culture': '展示中外精美钟表收藏', 'description': '钟表馆展出清代宫廷收藏的中外精美钟表，造型精巧、工艺复杂，定时还有钟表演示。', 'highlights': '机械钟表、定时演示', 'show_info': '08:30-16:00', 'remarks': '需另购钟表馆门票', 'tags': json.dumps(["钟表", "展览"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'GG-R01', 'name': '中轴线经典线', 'tags': json.dumps(["经典", "宫殿"], ensure_ascii=False), 'duration_hours': 3.0, 'description': '沿中轴线从午门到御花园，领略紫禁城宏伟建筑。', 'key_points': '三大殿、内廷、御花园', 'sort_order': 1, 'attraction_ids': ['GG-001', 'GG-002', 'GG-003']},
        {'id': 'GG-R02', 'name': '珍宝探秘线', 'tags': json.dumps(["珍宝", "展览"], ensure_ascii=False), 'duration_hours': 4.0, 'description': '中轴线加珍宝馆、钟表馆，深度领略皇家珍藏。', 'key_points': '宫殿建筑、皇家珍藏', 'sort_order': 2, 'attraction_ids': ['GG-001', 'GG-004', 'GG-005']},
    ],
}
