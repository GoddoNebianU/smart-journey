# API 接口设计

> 本文档定义系统所有 REST 和 WebSocket 接口契约。
> 需求映射：T1（多模态交互）、T2（问答）、T3（推荐）、A1-A5（管理端）、N3（安全性）。

---

## 一、接口总览

```mermaid
graph TB
    subgraph 游客端
        scenic_list["GET /api/scenic-areas"]
        tourist_ws["WebSocket /ws/chat"]
        tourist_rest["GET /api/routes"]
    end
    subgraph 管理端
        auth["POST /api/admin/verify"]
        kb[知识库 CRUD]
        data[数据管理 CRUD]
        avatar[数字人配置]
        analytics[分析报表]
    end
    subgraph 运维
        health["GET /health"]
    end
    scenic_list & tourist_rest & tourist_ws --> be[FastAPI 后端]
    auth & kb & data & avatar & analytics --> be
    health --> be
```

---

## 二、运维接口

### 2.0 健康检查

**`GET /health`**

返回服务运行状态，供容器编排（Docker Compose healthcheck）和负载均衡探活使用。

**响应：**

```json
{
  "status": "ok"
}
```

- 无需鉴权
- 始终返回 200（服务存活时）

---

## 三、鉴权设计

### 3.1 管理端鉴权

| 项目 | 方案 | 说明 |
|------|------|------|
| 认证方式 | API Key（静态令牌） | 管理端访问控制 |
| 传递方式 | `Authorization: Bearer <API_KEY>` | Header 传递 |
| 配置 | 环境变量 `ADMIN_API_KEY` | Docker 部署时注入 |
| 游客端 | 无需鉴权 | 公开访问 |

### 3.2 鉴权中间件

- 所有 `/api/admin/*` 路由经过鉴权中间件校验
- 游客端路由 `/ws/chat`、`/api/routes` 不鉴权
- 鉴权失败返回 `401 Unauthorized`

---

## 四、游客端接口

### 4.1 景区列表接口

**`GET /api/scenic-areas`**

返回系统中所有已录入的景区列表，供游客端选择目标景区。选择后，后续请求（对话、路线推荐）均携带对应 `scenic_area_id`。

**响应：**

```json
{
  "areas": [
    {
      "id": "lingshan",
      "name": "灵山胜境",
      "description": "国家5A级旅游景区",
      "attraction_count": 12
    }
  ]
}
```

### 4.2 WebSocket 对话接口

**`WS /ws/chat`**

主通信通道，承载文本、音频的实时双向通信。

**连接参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| scenic_area_id | query | 景区标识（用于隔离数据） |

**握手响应（服务端发送）：**

```json
{
  "type": "connected",
  "capabilities": {
    "asr_available": true,
    "tts_available": true,
    "avatar_active": true
  }
}
```

> P6 降级策略：前端根据 capabilities 决定是否显示语音按钮和数字人。

**会话生命周期：** 连接建立时自动创建 `sessions` 记录；连接断开时自动设置 `ended_at` 并更新 `message_count`（见 P3 §3.7）。

**客户端消息类型：**

| type | 说明 | data 格式 |
|------|------|-----------|
| text | 文本消息 | `{"content": "灵山大佛多高"}` |
| audio | 语音消息 | `{"data": "<base64 WebM>", "duration": 10}` |
| ping | 心跳 | `{}` |

**服务端消息类型：**

| type | 说明 | data 格式 |
|------|------|-----------|
| connected | 连接建立成功（握手响应） | `{"capabilities": {"asr_available": true, ...}}` |
| message | 完整回复（文本 + 音频 + 视频 URL） | `{"full_text": "...", "audio_url": "/api/audio/xxx.wav", "video_url": "/api/video/xxx.mp4"}` |
| error | 错误信息 | `{"code": "ASR_UNAVAILABLE", "message": "..."}` |
| system | 系统通知（仅语音识别结果） | `{"message": "语音识别结果：..."}` |
| pong | 心跳响应 | `{}` |

> **消息流程：** 用户发 `text` → 后端等待 LLM 生成完整文本 + TTS 合成完整音频并保存为文件 → 一次性返回 `message`。用户发 `audio` → 后端 ASR 识别 → 返回 `system`（识别结果文本）→ 再走 text 流程返回 `message`。

### 4.3 音频文件接口

**`GET /api/audio/{filename}`**

返回 TTS 生成的音频文件。前端通过 `<audio>` 标签直接播放。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| filename | path | 是 | 音频文件名（UUID.wav） |

**响应：** `Content-Type: audio/wav`，直接返回 WAV 二进制流。

### 4.3.1 视频文件接口

**`GET /api/video/{filename}`**

返回 LiteAvatar 渲染的数字人视频文件。前端通过 `<video>` 标签播放（口型同步）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| filename | path | 是 | 视频文件名（UUID.mp4） |

**响应：** `Content-Type: video/mp4`，直接返回 MP4 二进制流。

### 4.4 路线推荐接口

**`GET /api/routes`**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| scenic_area_id | query | 是 | 景区标识 |
| tags | query | 否 | 偏好标签，逗号分隔，如 `历史,文化` |
| max_duration | query | 否 | 最长时长（小时），如 `4` |

**响应：**

```json
{
  "routes": [
    {
      "route_id": "route-history-6h",
      "name": "历史文化爱好者路线",
      "tags": ["历史", "文化"],
      "duration_hours": 6,
      "description": "...",
      "match_score": 0.8,
      "attractions": [
        {"id": "LS-001", "name": "灵山大照壁", "position": "...", "highlights": "..."}
      ]
    }
  ]
}
```

> **attractions 嵌套：** 每条路线内联其关联景点列表（id、name、position、highlights），前端无需额外请求即可渲染路线卡片。路线详情接口返回完整的景点信息（含 description、culture 等）。

**`GET /api/routes/{route_id}`**

返回单条路线详情（含完整景点列表和讲解重点）。

---

## 五、管理端接口

### 5.1 认证

**`POST /api/admin/verify`**

| 字段 | 类型 | 说明 |
|------|------|------|
| api_key | string | 管理员密钥 |

响应：验证成功返回 `200`，失败返回 `401`。

> 简化设计：管理端在登录页输入 API Key，前端存入 localStorage。后续所有 `/api/admin/*` 请求在 Header 携带 `Authorization: Bearer <API_KEY>`。无需 JWT Token 机制。

### 5.2 知识库管理（A1）

所有管理端接口通过 query 参数 `scenic_area_id` 指定操作的目标景区。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/knowledge | 文档列表 |
| POST | /api/admin/knowledge | 上传文档（multipart） |
| DELETE | /api/admin/knowledge/{doc_id} | 删除文档 |

**上传请求：** `multipart/form-data`，字段 `file`（DOCX/PDF/TXT/MD，≤50MB）

**文档列表响应：**

```json
{
  "docs": [
    {
      "id": "uuid-1",
      "filename": "景区讲解词.docx",
      "file_type": "docx",
      "chunk_count": 42,
      "status": "ready",
      "uploaded_at": "2025-01-01T00:00:00Z"
    }
  ]
}
```

### 5.3 景区数据管理（A5）

**景点 CRUD：**

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/attractions | 景点列表（支持搜索、筛选） |
| POST | /api/admin/attractions | 新增景点 |
| PUT | /api/admin/attractions/{id} | 编辑景点 |
| DELETE | /api/admin/attractions/{id} | 删除景点 |
| POST | /api/admin/attractions/import | JSON 批量导入 |

**路线 CRUD：**

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/routes | 路线列表 |
| POST | /api/admin/routes | 新增路线 |
| PUT | /api/admin/routes/{id} | 编辑路线（含景点关联） |
| DELETE | /api/admin/routes/{id} | 删除路线 |
| POST | /api/admin/routes/import | JSON 批量导入 |

### 5.4 数字人配置（A2）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/avatar | 获取当前配置 |
| PUT | /api/admin/avatar | 更新配置 |
| GET | /api/admin/avatar/avatars | 获取可用形象列表 |

**配置更新请求：**

```json
{
  "name": "小灵",
  "avatar_id": "female-guide",
  "voice_id": "Cherry",
  "voice_speed": 1.0,
  "is_active": true
}
```

| 字段 | 说明 |
|------|------|
| name | 数字人名称 |
| avatar_id | 形象标识（从形象列表接口获取可选值） |
| voice_id | 音色（Cherry / Ethan / Katerina / Neil） |
| voice_speed | 语速 0.5 ~ 2.0 |
| is_active | 启用 / 禁用 |

**形象列表响应：**

`GET /api/admin/avatar/avatars` 返回 `data/avatars/` 目录下可选形象：

```json
{
  "avatars": [
    {"avatar_id": "female-guide", "name": "女声导览员"},
    {"avatar_id": "male-guide", "name": "男声导览员"}
  ]
}
```

### 5.5 分析报表（A3/A4）

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/dashboard | 数据大屏指标 |
| GET | /api/admin/reports/sentiment | 情感趋势数据 |
| GET | /api/admin/reports/keywords | 热词统计 |
| POST | /api/admin/reports/generate | 生成感受度报告 |

**数据大屏响应：**

```json
{
  "today": {
    "sessions": 128,
    "online_visitors": 5,
    "satisfaction": 0.87,
    "top_keywords": [{"word": "灵山大佛", "count": 42}]
  },
  "trend": [
    {"date": "2025-01-01", "satisfaction": 0.85, "sessions": 95}
  ]
}
```

**报告生成请求：**

```json
{
  "start_date": "2025-01-01",
  "end_date": "2025-01-07"
}
```

---

## 六、错误响应格式

所有接口统一错误格式：

```json
{
  "error": {
    "code": "DOCUMENT_NOT_FOUND",
    "message": "文档不存在"
  }
}
```

| HTTP 状态码 | 含义 |
|-------------|------|
| 400 | 请求参数错误 |
| 401 | 未授权（API Key 缺失或错误） |
| 404 | 资源不存在 |
| 413 | 文件过大 |
| 500 | 服务端内部错误 |

---

## 七、跨域与安全

| 项目 | 方案 | 说明 |
|------|------|------|
| CORS | 环境变量 `CORS_ORIGINS` 配置允许的前端域名 | 开发环境默认 `http://localhost:5173`，逗号分隔多个域名 |
| 限流 | WebSocket 30 条/秒/连接 | 防止消息洪泛 |
| 输入校验 | Pydantic 模型校验 | 所有请求体经过 schema 验证 |
| 文件校验 | 格式 + 大小检查 | 上传接口限制文件类型和大小 |
| SQL 注入 | SQLAlchemy ORM 参数化 | 不拼接 SQL |

---

## 八、与上下游文档的关联

| 本文档接口 | 依赖上游设计 | 说明 |
|------------|-------------|------|
| GET /health | P12 运维监控 | 容器探活、健康检查 |
| GET /api/scenic-areas | P3 数据设计 | 景区表查询 |
| WS /ws/chat | P4 RAG + P6 语音 + P7 数字人 | 三管线消息汇聚 |
| GET /api/routes | P5 推荐引擎 | 标签匹配算法 |
| /api/admin/knowledge | P3 知识库构建 | 文档状态机 |
| /api/admin/avatar | P7 形象配置 | avatar_configs 表 |
| /api/admin/dashboard | P5 数据大屏 | daily_stats 聚合 |
| /api/admin/reports | P5 感受度报告 | LLM 生成建议 |
