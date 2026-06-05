# API 接口设计

## 一、接口总览

| 模块 | 方法 | 路径 | 说明 |
|---|---|---|---|
| **对话** | WS | `/ws/chat/{session_id}` | 流式对话（文本/语音/视频帧） |
| **路线** | GET | `/api/routes/recommend` | 个性化路线推荐 |
| **景点** | GET | `/api/attractions` | 景点列表 |
| **景点** | GET | `/api/attractions/{id}` | 景点详情 |
| **语音** | POST | `/api/voice/asr` | 语音识别 |
| **语音** | POST | `/api/voice/tts` | 语音合成 |
| **管理-知识库** | GET | `/api/admin/knowledge` | 知识文档列表 |
| **管理-知识库** | POST | `/api/admin/knowledge/upload` | 上传知识文档 |
| **管理-知识库** | DELETE | `/api/admin/knowledge/{id}` | 删除知识文档 |
| **管理-数字人** | GET | `/api/admin/avatar/configs` | 数字人配置列表 |
| **管理-数字人** | POST | `/api/admin/avatar/configs` | 创建数字人配置 |
| **管理-数字人** | PUT | `/api/admin/avatar/configs/{id}` | 更新数字人配置 |
| **管理-大屏** | GET | `/api/admin/dashboard/stats` | 实时统计数据 |
| **管理-大屏** | GET | `/api/admin/dashboard/trends` | 趋势数据 |
| **管理-报告** | GET | `/api/admin/reports/sentiment` | 情感分析报告 |
| **管理-报告** | GET | `/api/admin/reports/summary` | 感受度总结报告 |

---

## 二、核心接口详细设计

### 2.1 WebSocket 对话 `/ws/chat/{session_id}`

**连接参数：**

```
ws://host/ws/chat/{session_id}?token=xxx
```

**消息格式（客户端 → 服务端）：**

```json
{
  "type": "text",
  "content": "灵山大佛有多高？"
}
```

```json
{
  "type": "audio",
  "content": "<base64 encoded audio chunk>",
  "format": "wav",
  "is_final": true
}
```

**消息格式（服务端 → 客户端）：**

```json
{
  "type": "text_delta",
  "content": "灵山大佛",
  "session_id": "sess_xxx",
  "is_final": false
}
```

```json
{
  "type": "audio",
  "content": "<base64 encoded audio chunk>",
  "format": "wav"
}
```

```json
{
  "type": "video_frame",
  "content": "<base64 encoded image>",
  "format": "jpg"
}
```

```json
{
  "type": "done",
  "full_text": "灵山大佛通高88米...",
  "sources": ["LS-007"],
  "response_ms": 1850
}
```

```json
{
  "type": "error",
  "code": "RATE_LIMIT",
  "message": "请求过于频繁，请稍后再试"
}
```

### 2.2 路线推荐 `GET /api/routes/recommend`

**请求参数：**

```json
{
  "interests": ["history", "nature"],
  "duration_hours": 5,
  "group_type": "family",
  "season": "spring"
}
```

**响应：**

```json
{
  "route": {
    "title": "历史文化深度游",
    "duration": "约6小时",
    "description": "适合对佛教文化和历史有浓厚兴趣的游客...",
    "stops": [
      {
        "order": 1,
        "attraction_id": "LS-001",
        "name": "灵山大照壁",
        "stay_minutes": 15,
        "highlight": "华夏第一壁打卡合影",
        "narration": "这里是灵山胜境的入口，照壁全长39.8米..."
      }
    ],
    "tips": ["建议穿舒适步行鞋", "梵宫演出时间为10:00和14:00"]
  }
}
```

### 2.3 景点详情 `GET /api/attractions/{id}`

**响应：**

```json
{
  "id": "LS-007",
  "name": "灵山大佛",
  "area": "灵山胜境",
  "location": "景区中心轴线上，佛前广场北侧",
  "parameters": "通高88米，佛体79米，莲花瓣9米，青铜铸造，重约700吨",
  "core_function": "世界最高露天青铜释迦牟尼立像，景区标志性建筑",
  "culture": "赵朴初'五方五佛'理念之东方佛...",
  "description": "...",
  "highlights": "抱佛脚祈福、登顶俯瞰太湖全景",
  "show_info": "全天开放，建议游览30-45分钟",
  "remarks": "216级台阶，建议慢行"
}
```

### 2.4 上传知识文档 `POST /api/admin/knowledge/upload`

**请求：** `multipart/form-data`

```
file: <docx/pdf/txt/xlsx 文件>
title: "灵山胜境新增导览资料"
```

**响应：**

```json
{
  "id": 15,
  "title": "灵山胜境新增导览资料",
  "file_type": "docx",
  "chunk_count": 28,
  "status": "indexed",
  "message": "文档已解析并入库，共生成 28 个知识块"
}
```

### 2.5 数据大屏统计 `GET /api/admin/dashboard/stats`

**响应：**

```json
{
  "today": {
    "total_interactions": 1234,
    "unique_visitors": 456,
    "avg_response_ms": 1820,
    "avg_satisfaction": 4.3,
    "avg_sentiment": 0.72
  },
  "hot_questions": [
    {"question": "灵山大佛多高？", "count": 89},
    {"question": "九龙灌浴几点开始？", "count": 67}
  ],
  "satisfaction_distribution": {
    "5": 0.42, "4": 0.31, "3": 0.15, "2": 0.08, "1": 0.04
  },
  "online_users": 23,
  "peak_hour_today": "10:00-11:00"
}
```

### 2.6 情感分析报告 `GET /api/admin/reports/sentiment`

**请求参数：** `?period=week&start=2026-05-25&end=2026-06-01`

**响应：**

```json
{
  "period": "2026-05-25 ~ 2026-06-01",
  "summary": {
    "total_interactions": 8920,
    "positive_rate": 0.68,
    "negative_rate": 0.12,
    "neutral_rate": 0.20,
    "trend": "up",
    "trend_change": 0.05
  },
  "daily_sentiment": [
    {"date": "2026-05-25", "avg_score": 0.71, "count": 1230},
    {"date": "2026-05-26", "avg_score": 0.74, "count": 1450}
  ],
  "top_concerns": [
    {"topic": "排队时间", "mention_count": 45, "sentiment": -0.3},
    {"topic": "讲解质量", "mention_count": 38, "sentiment": 0.65}
  ],
  "improvement_suggestions": [
    "游客对九龙灌浴表演的等待时间反馈较多，建议增加表演场次",
    "梵宫讲解获好评率最高，可推广到其他景点"
  ]
}
```

---

## 三、错误码规范

| HTTP 状态码 | 错误码 | 说明 |
|---|---|---|
| 400 | INVALID_PARAMS | 请求参数错误 |
| 401 | UNAUTHORIZED | 未登录或 token 过期 |
| 429 | RATE_LIMIT | 请求过于频繁 |
| 413 | FILE_TOO_LARGE | 上传文件过大（> 50MB） |
| 415 | UNSUPPORTED_TYPE | 不支持的文件类型 |
| 500 | INTERNAL_ERROR | 服务内部错误 |
| 503 | MODEL_UNAVAILABLE | AI 模型服务不可用 |
