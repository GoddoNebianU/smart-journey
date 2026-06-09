# AGENTS.md

## 项目概述

**项目名：** 智游天下——多模态数字人一站式智慧文旅系统

**定位：** 通用多景区 AI 数字人导览平台（灵山胜境为示范数据）

**赛题来源：** `docs/design/赛题说明.md`

## 技术栈

| 层 | 技术 |
|---|------|
| 后端 | Python 3.14 + uv + FastAPI + SQLAlchemy 2.0 async + SQLite |
| 前端 | React 19 + TypeScript 6.0 + pnpm + Vite 8 + Radix UI + Tailwind v4 + shadcn/ui + Zustand + Recharts |
| AI | SiliconFlow API（DeepSeek LLM、SenseVoice ASR、CosyVoice2 TTS、embeddings）|
| 数字人 | MuseTalk（本地，当前 mock）|

## 项目进度

### 设计文档（全部完成 ✅）

| 编号 | 文件 | 标题 | 状态 |
|------|------|------|------|
| P00 | `docs/design/00-项目概述.md` | 产品定位、功能范围、非功能约束 | ✅ |
| P01 | `docs/design/01-需求规格.md` | 12 条需求（T1-T3, A1-A5, N1-N4） | ✅ |
| P02 | `docs/design/02-系统设计.md` | 分层架构、模块划分、技术选型 | ✅ |
| P03 | `docs/design/03-数据设计.md` | 多景区数据模型、ER 图、导入策略 | ✅ |
| P04 | `docs/design/04-RAG管线设计.md` | 检索策略、分块、Prompt 模板 | ✅ |
| P05 | `docs/design/05-推荐与情感分析设计.md` | 路线推荐、情感分析、热词提取 | ✅ |
| P06 | `docs/design/06-语音管线设计.md` | ASR + TTS（非流式整段合成+文件 URL） | ✅ |
| P07 | `docs/design/07-数字人管线设计.md` | 口型同步、帧渲染（mock） | ✅ |
| P08 | `docs/design/08-API接口设计.md` | REST + WebSocket 契约 | ✅ |
| P09a | `docs/design/09-1-前端设计（游客端）.md` | 游客端页面、三布局、AudioPlayer | ✅ |
| P09b | `docs/design/09-2-前端设计（管理端）.md` | 管理端布局与页面 | ✅ |
| P10 | `docs/design/10-部署与项目结构.md` | Docker + 目录规范 + 测试覆盖 | ✅ |

### 代码实现（P11 进行中）

**后端：**

| 模块 | 路径 | 说明 |
|------|------|------|
| API 层 | `backend/app/api/` | 6 个路由文件：chat, routes, admin_auth, admin_data, admin_knowledge, admin_reports |
| 数据模型 | `backend/app/models/` | 7 个模型：ScenicArea, Attraction, Route, RouteAttraction, Session, InteractionLog, DailyStat, KnowledgeDoc, AvatarConfig |
| RAG 核心 | `backend/app/core/rag/` | faiss_index, bm25_index, chunker, prompt |
| 语音核心 | `backend/app/core/voice/` | asr_client (SiliconFlow SenseVoice), tts_client (SiliconFlow CosyVoice2) |
| 数字人 | `backend/app/core/avatar/` | engine.py (mock) |
| 服务层 | `backend/app/services/` | chat_service, rag_service, rec_service, sentiment_service, knowledge_service, avatar_service, analytics_service, voice_service |
| 种子数据 | `backend/app/seed_data/` | 10 个景区独立文件（lingshan, huangshan, jiuzhaigou, zhangjiajie, xihu, gugong, taishan, guilin, emeishan, lijiang）|
| 测试 | `backend/tests/` | 87 个 mock 测试 + 集成测试（Embedding, LLM, ASR, TTS, RAG）|

**前端：**

| 模块 | 路径 | 说明 |
|------|------|------|
| 路由 | `frontend/src/router.tsx` | 三布局路由：HomeLayout / TouristLayout / AdminLayout |
| 页面 | `frontend/src/pages/` | Home, Chat, Routes, RouteDetail, admin/{Dashboard,Knowledge,Data,Reports,Settings,Login} |
| 组件 | `frontend/src/components/` | layout/{AppLayout,Header,Sidebar}, chat/{MessageBubble,MessageList,ChatInput,ChatInputBar,VoiceRecorder,DigitalHuman}, admin/{StatsCard,SentimentChart,KeywordCloud,DataTable} |
| Store | `frontend/src/stores/` | chat.ts (isLoading/isPlaying), scenicArea.ts, admin.ts, ui.ts |
| Hooks | `frontend/src/hooks/` | useChatSocket (WebSocket) |

## 核心架构决策

| 决策 | 选择 | 原因 |
|------|------|------|
| 多景区隔离 | scenic_area_id Query 参数 | 通用平台，所有 API 接受 scenic_area_id |
| TTS 音频方案 | 非流式合成 → 保存 MP3 文件 → 返回 URL | 浏览器 `<audio>` 原生播放，无 base64 解码问题 |
| 消息协议 | 单个 `{type: "message"}` 含 full_text + audio_url | 文本+音频同时呈现，非流式 |
| 前端布局 | 三套独立 Layout | 游客端/管理端侧边栏和头部完全不同 |
| 景区选择 | 首页强制选择 + 路由守卫 | RequireScenicArea / RequireAuthAndArea |
| 知识库 | FAISS 向量检索 + BM25 混合 | RAG 管线，按景区隔离 |
| 情感分析 | SiliconFlow LLM 分类 | fire-and-forget 异步写入 InteractionLog |

## 关键端口与配置

| 项目 | 值 |
|------|-----|
| 后端 dev server | `localhost:8001`（8000 被 Portainer 占用）|
| 前端 dev server | Vite 默认 5173，proxy `/api` → 8001 |
| WebSocket | `ws://localhost:8001/ws/chat?scenic_area_id=xxx` |
| 音频文件 | `GET /api/audio/{filename}`，存储在 `backend/audio_files/` |
| API Key | SiliconFlow API key 在 `.env` 文件中 |

## 编码约束

1. **每个 md 文件 ≤ 400 行**
2. **先改文档再改代码** — 代码必须严格依照文档实现
3. **中文撰写文档**
4. **无 docstring / 注释** — 用户强制规则
5. **无硬编码数据** — 前端所有页面调用后端 API
6. **`verbatimModuleSyntax: true`** + **`erasableSyntaxOnly: true`** — TypeScript 6.0
7. **pytest-asyncio mode=STRICT** — 异步测试
8. **不使用 `as any` / `@ts-ignore`** — 类型安全

## 工作规则

1. **代码严格依照文档** — 不写文档没有要求的功能，文档要求的必须实现
2. **用户要求改功能** → 先改文档，再改代码
3. **写完代码后** → 读相关文档检查对齐
4. **最小改动原则** — 只改必须改的，不顺手重构
