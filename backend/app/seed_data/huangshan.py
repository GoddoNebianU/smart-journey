import json

DATA = {
    'area': {
        'id': 'huangshan',
        'name': '黄山风景区',
        'description': '黄山以奇松、怪石、云海、温泉、冬雪「五绝」著称于世，素有「五岳归来不看山，黄山归来不看岳」之美誉，是世界文化与自然双重遗产。',
        'location': '安徽省黄山市',
        'level': 'AAAAA',
        'open_hours': '06:00-17:30（淡季至16:30）',
    },
    'avatar': {'name': '小松', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'HS-001', 'name': '迎客松', 'position': '玉屏楼东侧', 'parameters': '树龄逾千年', 'function': '标志景观', 'culture': '黄山标志性景观，枝叶侧伸如展臂迎客', 'description': '迎客松挺立于玉屏峰前青狮石旁，树龄逾千年，枝叶侧伸如展臂迎客，是黄山最著名的标志性景观。', 'highlights': '千年古松、黄山标志', 'show_info': '全天可观赏', 'remarks': '玉屏索道可达附近', 'tags': json.dumps(["奇松", "地标"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'HS-002', 'name': '光明顶', 'position': '黄山中部', 'parameters': '海拔1860米', 'function': '观景平台', 'culture': '黄山第二高峰，观日出云海最佳位置', 'description': '光明顶是黄山第二高峰，顶部平坦开阔，视野极佳，是观赏日出、日落和云海的最佳位置之一。', 'highlights': '日出云海、360度观景', 'show_info': '全天开放', 'remarks': '建议日出前1小时到达', 'tags': json.dumps(["观景", "日出", "云海"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'HS-003', 'name': '飞来石', 'position': '光明顶与排云亭之间', 'parameters': '高12米重600吨', 'function': '地质奇观', 'culture': '底部与山石接触面极小，摇摇欲坠却屹立不倒', 'description': '飞来石高12米重约600吨，底部与山石接触面极小，看似摇摇欲坠却屹立千年，是黄山最著名的怪石。', 'highlights': '奇石、地质奇观', 'show_info': '全天可观赏', 'remarks': '', 'tags': json.dumps(["怪石", "奇观"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'HS-004', 'name': '西海大峡谷', 'position': '黄山西部', 'parameters': '纵深千米', 'function': '峡谷探险', 'culture': '黄山最壮丽的峡谷，被誉为梦幻景区', 'description': '西海大峡谷是黄山最壮丽的峡谷，谷深壁峭，云雾缭绕，栈道蜿蜒于绝壁之上，被誉为梦幻景区。', 'highlights': '绝壁栈道、云雾缭绕', 'show_info': '全天开放', 'remarks': '体力要求较高', 'tags': json.dumps(["峡谷", "探险"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'HS-005', 'name': '莲花峰', 'position': '黄山南部', 'parameters': '海拔1864米', 'function': '登高望远', 'culture': '黄山最高峰，峻峭高耸气势雄伟', 'description': '莲花峰是黄山最高峰，海拔1864米，因其形似莲花而得名，登顶可俯瞰群峰竞秀的壮丽景色。', 'highlights': '黄山之巅、群峰竞秀', 'show_info': '视天气开放', 'remarks': '每年轮休可能关闭', 'tags': json.dumps(["主峰", "登高"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'HS-R01', 'name': '经典登山线', 'tags': json.dumps(["经典", "登山"], ensure_ascii=False), 'duration_hours': 8.0, 'description': '涵盖迎客松、光明顶、飞来石等黄山经典景点，适合体力较好的游客。', 'key_points': '迎客松、云海日出、奇石', 'sort_order': 1, 'attraction_ids': ['HS-001', 'HS-002', 'HS-003']},
        {'id': 'HS-R02', 'name': '西海探秘线', 'tags': json.dumps(["探险", "深度"], ensure_ascii=False), 'duration_hours': 6.0, 'description': '深入西海大峡谷，体验黄山最壮丽的峡谷风光与绝壁栈道。', 'key_points': '峡谷奇观、绝壁栈道', 'sort_order': 2, 'attraction_ids': ['HS-004', 'HS-002', 'HS-005']},
    ],
}
