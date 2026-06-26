import json

DATA = {
    'area': {
        'id': 'xihu',
        'name': '杭州西湖风景区',
        'description': '西湖三面环山，湖光山色相映成趣，「西湖十景」自南宋闻名于世，是中国最具代表性的自然与人文景观融合典范，2011年列入世界文化遗产。',
        'location': '浙江省杭州市西湖区',
        'level': 'AAAAA',
        'open_hours': '全天开放（部分景点08:00-17:00）',
    },
    'avatar': {'name': '苏小', 'avatar_id': 'female-guide', 'voice_id': 'Cherry', 'voice_speed': 1.0},
    'attractions': [
        {'id': 'XH-001', 'name': '断桥残雪', 'position': '白堤东端', 'parameters': '西湖十景之一', 'function': '观景', 'culture': '白娘子与许仙相会之处', 'description': '断桥残雪是西湖十景之一，冬日雪后桥面残雪斑驳，远望若断若连，也是白娘子传说的发生地。', 'highlights': '西湖十景、白蛇传说', 'show_info': '全天可观赏', 'remarks': '冬雪后最佳', 'tags': json.dumps(["文化", "传说"], ensure_ascii=False), 'sort_order': 1},
        {'id': 'XH-002', 'name': '三潭印月', 'position': '西湖中央', 'parameters': '西湖中最大岛屿', 'function': '游览', 'culture': '人民币壹圆背面图案', 'description': '三潭印月是西湖中最大的岛屿，三座石塔立于湖中，中秋月夜塔中点烛，洞口糊薄纸灯光透出如月，是人民币壹圆背面图案。', 'highlights': '三塔映月、壹圆图案', 'show_info': '08:00-17:00需乘船', 'remarks': '需购船票上岛', 'tags': json.dumps(["岛屿", "标志性"], ensure_ascii=False), 'sort_order': 2},
        {'id': 'XH-003', 'name': '雷峰塔', 'position': '西湖南岸', 'parameters': '原塔建于977年', 'function': '观景、文化', 'culture': '白蛇传中法海镇压白娘子之处', 'description': '雷峰塔位于西湖南岸夕照山上，因白蛇传说闻名，登塔可俯瞰西湖全景，夕照时分景色最美。', 'highlights': '白蛇传说、夕照美景', 'show_info': '08:00-20:30', 'remarks': '夕阳时分最佳', 'tags': json.dumps(["古塔", "传说"], ensure_ascii=False), 'sort_order': 3},
        {'id': 'XH-004', 'name': '苏堤春晓', 'position': '西湖西侧', 'parameters': '全长2.8千米', 'function': '漫步', 'culture': '苏东坡任杭州知州时修建', 'description': '苏堤全长2.8千米，由苏东坡任杭州知州时修建，堤上桃柳成行，春日晨曦中最美，是西湖十景之首。', 'highlights': '桃柳成行、春晓美景', 'show_info': '全天开放', 'remarks': '骑行或步行均可', 'tags': json.dumps(["堤岸", "春景"], ensure_ascii=False), 'sort_order': 4},
        {'id': 'XH-005', 'name': '花港观鱼', 'position': '苏堤南端', 'parameters': '占地20余公顷', 'function': '游览', 'culture': '西湖十景之一，以赏花观鱼闻名', 'description': '花港观鱼是西湖十景之一，园内牡丹园色彩缤纷，红鱼池中锦鲤成群，游客可投喂观赏。', 'highlights': '锦鲤成群、牡丹花海', 'show_info': '全天开放', 'remarks': '可购买鱼食投喂', 'tags': json.dumps(["园林", "观鱼"], ensure_ascii=False), 'sort_order': 5},
    ],
    'routes': [
        {'id': 'XH-R01', 'name': '西湖十景线', 'tags': json.dumps(["经典", "文化"], ensure_ascii=False), 'duration_hours': 5.0, 'description': '环湖游览断桥、三潭印月、雷峰塔、苏堤等经典景点。', 'key_points': '西湖十景、白蛇传说', 'sort_order': 1, 'attraction_ids': ['XH-001', 'XH-002', 'XH-003', 'XH-004']},
        {'id': 'XH-R02', 'name': '休闲环湖线', 'tags': json.dumps(["休闲", "漫步"], ensure_ascii=False), 'duration_hours': 3.0, 'description': '沿苏堤漫步，经花港观鱼，享受西湖悠闲时光。', 'key_points': '苏堤漫步、花港观鱼', 'sort_order': 2, 'attraction_ids': ['XH-004', 'XH-005']},
    ],
}
