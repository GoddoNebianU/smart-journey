import json

DATA = {
    'area': {
        'id': 'guilin',
        'name': '桂林漓江风景区',
        'description': '桂林山水甲天下，漓江两岸奇峰如画、碧水萦回，是世界上规模最大、风景最美的岩溶山水游览区，被誉为「百里画廊」。',
        'location': '广西壮族自治区桂林市',
        'level': 'AAAAA',
        'open_hours': '08:00-17:30（游船班次不同）',
    },
    'avatar': {'name': '漓漓', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'GL-001', 'name': '象鼻山', 'position': '桂林市区', 'parameters': '海拔200米', 'function': '标志景观', 'culture': '桂林城徽和标志', 'description': '象鼻山是桂林城徽，因山形酷似一头在江边饮水的大象而得名，是桂林山水的象征。', 'highlights': '桂林城徽、象山水月', 'show_info': '06:30-19:00', 'remarks': '可登顶俯瞰桂林', 'tags': json.dumps(["地标", "奇峰"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'GL-002', 'name': '九马画山', 'position': '漓江中段', 'parameters': '高400余米', 'function': '观赏', 'culture': '天然壁画，据说能看出九匹骏马', 'description': '九马画山高400余米，临江绝壁上天然形成斑驳色彩，形似九匹骏马，民间传说能看出九匹者为状元之才。', 'highlights': '天然壁画、九马传说', 'show_info': '游船上观赏', 'remarks': '需仔细观察', 'tags': json.dumps(["奇峰", "传说"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'GL-003', 'name': '兴坪古镇', 'position': '阳朔县兴坪镇', 'parameters': '千年古镇', 'function': '文化游览', 'culture': '20元人民币背面图案取景地', 'description': '兴坪古镇有千年历史，周边漓江风光是20元人民币背面图案的取景地，是漓江精华段。', 'highlights': '20元图案取景地、古镇风情', 'show_info': '全天开放', 'remarks': '可乘竹筏游览', 'tags': json.dumps(["古镇", "人民币图案"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'GL-004', 'name': '阳朔西街', 'position': '阳朔县城', 'parameters': '全长约800米', 'function': '休闲购物', 'culture': '中西文化交融的老街', 'description': '阳朔西街全长约800米，是中西文化交融的老街，酒吧、手工艺品店林立，是背包客天堂。', 'highlights': '中西文化、酒吧街', 'show_info': '全天开放', 'remarks': '晚间最热闹', 'tags': json.dumps(["老街", "休闲"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'GL-005', 'name': '十里画廊', 'position': '阳朔县城南', 'parameters': '长约10千米', 'function': '骑行观光', 'culture': '田园风光与喀斯特峰林交融', 'description': '十里画廊长约10千米，沿途田园风光与喀斯特峰林交相辉映，是骑行观光的绝佳路线。', 'highlights': '田园风光、骑行胜地', 'show_info': '全天开放', 'remarks': '建议租自行车游览', 'tags': json.dumps(["田园", "骑行"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'GL-R01', 'name': '漓江精华线', 'tags': json.dumps(["精华", "水路"], ensure_ascii=False), 'duration_hours': 5.0, 'description': '乘游船从桂林至阳朔，全程欣赏漓江百里画廊。', 'key_points': '象鼻山、九马画山、兴坪', 'sort_order': 1, 'attraction_ids': ['GL-001', 'GL-002', 'GL-003']},
        {'id': 'GL-R02', 'name': '阳朔休闲线', 'tags': json.dumps(["休闲", "田园"], ensure_ascii=False), 'duration_hours': 4.0, 'description': '骑行十里画廊，逛阳朔西街，体验桂林山水田园。', 'key_points': '田园骑行、西街夜生活', 'sort_order': 2, 'attraction_ids': ['GL-005', 'GL-004']},
    ],
}
