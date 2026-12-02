# 智游天下 · Smart Journey

> 多模态数字人一站式智慧文旅系统 —— 面向景区的 AI 导览数字人平台

[![CI](https://github.com/GoddoNebianU/smart-journey/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/GoddoNebianU/smart-journey/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)

**智游天下** 是一个可部署到任意景区的通用 AI 导览数字人平台。系统以多模态大模型为核心，结合本地景区知识库（RAG），为游客提供 7×24 小时在线的语音/文字智能导览，为管理方提供知识库运营、数字人形象管理和游客感受度数据看板。

平台支持同时管理多个景区，所有景区数据（景点、路线、知识文档）均通过管理端录入或导入，并以 `scenic_area_id` 做数据隔离。仓库内置灵山胜境、黄山、九寨沟、张家界、西湖、故宫、泰山、桂林、峨眉山、丽江等 10 个示范景区的种子数据。

> 本项目源自「软件杯」赛题 **景区导览服务 AI 数字人**，完整设计文档见 [`docs/`](docs/)。

---

## ✨ 功能特性

### 游客端

- **多模态交互**：支持语音输入与文本输入；数字人以语音、口型同步的视频（或静态形象）作答。
- **智能问答与讲解**：基于本地景区知识库的 RAG 检索增强问答，回答景区历史、文化、景点特色等问题。
- **个性化路线推荐**：根据游客兴趣标签（历史 / 自然 / 亲子等）与游览时长推荐路线与讲解重点。
- **沉浸式体验**：数字人视频渲染，微服务不可用时自动降级为静态形象 + 音频。

### 管理端

- **知识库管理**：上传、更新、维护景区讲解词、文史资料、FAQ 等文档，自动切分并建立检索索引。
- **数字人形象管理**：配置数字人形象、声音等，贴合景区文化特色。
- **游客感受度报告**：分析交互记录，生成关注点、情感趋势与服务建议。
- **数据大屏概览**：展示服务人次、热门问答、满意度趋势等核心运营指标。
- **景区数据管理**：录入 / 导入景点、路线等结构化数据，支撑多景区运营。

---

## 🏗️ 系统架构

```mermaid
graph TB
    subgraph 浏览器
        U[游客端<br/>React SPA]
        A[管理端<br/>React + Ant Design]
    end

    subgraph frontend 容器
        N[Nginx :80<br/>静态托管 + 反向代理]
    end

    subgraph backend 容器
        F[FastAPI :8000]
        DB[(SQLite)]
        IDX[(FAISS + BM25 索引)]
        FS[(音频 / 视频文件)]
    end

    subgraph avatar 容器
        L[LiteAvatar 微服务 :8001]
    end

    U --> N
    A --> N
    N -->|/api、/ws| F
    F --> DB
    F --> IDX
    F --> FS
    F -->|HTTP POST /render| L
    F -.->|HTTPS| SF[SiliconFlow<br/>LLM / ASR]
    F -.->|HTTPS| DS[DashScope<br/>TTS]
```

前后端通过 REST 与 WebSocket 通信：REST 负责景区、路线、知识库、报表等常规接口，WebSocket 负责游客端实时对话与流式语音链路。

---

## 🧰 技术栈

| 层次 | 技术 |
|------|------|
| 后端框架 | FastAPI · Uvicorn · Python 3.14 · uv |
| 数据与 ORM | SQLAlchemy 2.x（async）· SQLite · Pydantic v2 |
| 检索增强（RAG） | FAISS · BM25（rank-bm25）· jieba 分词 |
| 大模型 | SiliconFlow · DeepSeek-V3（LLM） |
| 向量嵌入 | `BAAI/bge-large-zh-v1.5` |
| 语音识别（ASR） | SiliconFlow · `FunAudioLLM/SenseVoiceSmall` |
| 语音合成（TTS） | 阿里云百炼 DashScope · `qwen3-tts-flash` |
| 数字人 | [LiteAvatar](https://github.com/HumanAIGC-Engineering/LiteAvatar)（vendor，音频驱动视频渲染） |
| 前端 | React 19 · TypeScript · Vite · pnpm · Tailwind CSS 4 · Ant Design 6 |
| 前端状态 / 图表 | Zustand · Recharts |
| 部署 | Docker Compose · Nginx |
| 测试 | pytest（后端）· Vitest + Testing Library（前端） |

---

## 📁 目录结构

```
smart-journey/
├── backend/                     # FastAPI 后端
│   ├── app/
│   │   ├── api/                 # 路由层（游客端 + 管理端）
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   ├── schemas/             # Pydantic 请求 / 响应模型
│   │   ├── services/            # 业务逻辑（问答、推荐、情感、语音、数字人…）
│   │   ├── core/                # 核心组件（RAG、语音客户端、数字人渲染）
│   │   ├── tasks/               # 定时任务与启动初始化
│   │   ├── seed_data/           # 各景区种子数据
│   │   ├── config.py            # 配置（pydantic-settings）
│   │   ├── database.py          # 异步 SQLite 引擎与会话
│   │   └── main.py              # 应用入口
│   ├── tests/                   # 后端测试
│   ├── vendor/lite-avatar/      # 第三方数字人引擎（MIT，见其 LICENSE）
│   ├── scripts/                 # 模型下载 / 导出脚本
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/                    # React 前端
│   ├── src/
│   │   ├── pages/               # 页面（游客端 + 管理端）
│   │   ├── components/          # 通用组件
│   │   ├── hooks/               # 自定义 Hooks
│   │   ├── stores/              # Zustand 状态
│   │   └── lib/                 # API 客户端与工具
│   ├── Dockerfile
│   └── package.json
├── docs/                        # 中文设计与部署文档
├── docker-compose.yml           # 三容器编排
├── nginx.conf                   # 前端容器 Nginx 配置
├── .env.example                 # 环境变量模板
└── LICENSE
```

---

## 🚀 快速开始

### 方式一：Docker Compose（推荐）

**前置要求**：Docker、Docker Compose。国内环境建议先配置 Docker 镜像源。

```bash
# 1. 配置环境变量
cp .env.example backend/.env
# 编辑 backend/.env，至少填写三项：
#   SILICONFLOW_API_KEY  —— LLM 问答 + ASR
#   DASHSCOPE_API_KEY    —— TTS 语音合成
#   ADMIN_API_KEY        —— 管理端鉴权（请使用强随机字符串）

# 2.（可选）下载 LiteAvatar 数字人模型；不下载则自动降级为静态形象
bash backend/scripts/download_avatar_models.sh backend/data

# 3. 构建并启动（avatar-service 首次构建需下载 torch 等重依赖，耗时较长）
docker compose up -d --build

# 4. 初始化示范景区数据
docker compose exec backend uv run python -m app.seed_demo
```

启动后：

- 游客端 / 管理端：<http://localhost>
- 后端 API 文档（Swagger UI）：容器内 `http://localhost:8000/docs`

### 方式二：本地开发

**前置要求**：Python 3.14 + [uv](https://docs.astral.sh/uv/)、Node.js 20+ + pnpm。

```bash
# 后端
cd backend
uv sync
cp ../.env.example .env          # 填写 API Key
uv run python -m app.seed_demo   # 初始化示范数据（写入 backend/data/）
uv run uvicorn app.main:app --reload --port 8000

# 前端（另开终端）
cd frontend
pnpm install
pnpm dev                         # http://localhost:5173，/api 默认代理到 :8000
```

> 数字人视频渲染依赖独立的 `avatar-service`（LiteAvatar，Python 3.10 + torch）。本地只启动后端与前端时，后端会自动检测微服务不可用并降级为「静态形象 + 音频」，问答与语音链路仍可正常使用。

---

## ⚙️ 环境变量

复制 `.env.example` 为 `backend/.env` 后按需填写：

| 变量 | 必填 | 说明 |
|------|:----:|------|
| `SILICONFLOW_API_KEY` | ✅ | SiliconFlow 密钥，用于 LLM 问答与 ASR 语音识别 |
| `DASHSCOPE_API_KEY` | ✅ | 阿里云百炼 DashScope 密钥，用于 Qwen3-TTS 语音合成 |
| `ADMIN_API_KEY` | ✅ | 管理端鉴权密钥，未配置时管理端接口返回 500 |
| `SILICONFLOW_BASE_URL` | | SiliconFlow 接口地址，默认 `https://api.siliconflow.cn/v1` |
| `LLM_MODEL` | | 对话模型，默认 `deepseek-ai/DeepSeek-V3` |
| `EMBEDDING_MODEL` | | 向量嵌入模型，默认 `BAAI/bge-large-zh-v1.5` |
| `ASR_MODEL` | | 语音识别模型，默认 `FunAudioLLM/SenseVoiceSmall` |
| `TTS_MODEL` | | 语音合成模型，默认 `qwen3-tts-flash` |
| `CORS_ORIGINS` | | 允许的前端来源，多个用逗号分隔 |
| `AVATAR_SERVICE_URL` | | LiteAvatar 微服务地址；容器内默认 `http://avatar-service:8001` |

> 数据库默认为 SQLite，文件位于 `backend/data/smart_journey.db`；可通过 `DATA_DIR` 调整数据目录。`.env` 已被 `.gitignore` 忽略，请勿提交任何真实密钥。

---

## 🧪 测试

```bash
# 后端
cd backend
uv run pytest tests/ -m "not integration" -v

# 前端
cd frontend
pnpm test
```

后端测试覆盖率门槛为 80%（见 `pyproject.toml` 的 `coverage` 配置），CI 在 `master` / `main` / `dev` 分支上运行。

---

## 📚 项目文档

完整的中文设计文档位于 [`docs/`](docs/)，按「需求 → 架构 → 数据/管线 → 接口/前端 → 部署/运维 → 附录」组织：

| 文档 | 内容 |
|------|------|
| [00-项目概述](docs/规范与架构/00-项目概述.md) | 产品定位、功能范围、示范数据 |
| [01-需求规格](docs/规范与架构/01-需求规格.md) | 需求分解与验收标准 |
| [02-系统设计](docs/规范与架构/02-系统设计.md) | 分层架构与技术选型 |
| [03-数据设计](docs/数据与后端管线/03-数据设计.md) | 数据模型与多景区隔离 |
| [04-RAG 管线](docs/数据与后端管线/04-RAG管线设计.md) | 检索策略与 Prompt |
| [05-推荐与情感分析](docs/数据与后端管线/05-推荐与情感分析设计.md) | 路线推荐、情感分析 |
| [06-语音管线](docs/数据与后端管线/06-语音管线设计.md) | ASR + TTS |
| [07-数字人管线](docs/数据与后端管线/07-数字人管线设计.md) | LiteAvatar 音频驱动视频渲染 |
| [08-API 接口设计](docs/接口与前端/08-API接口设计.md) | REST + WebSocket 契约 |
| [10-部署与项目结构](docs/部署与运维/10-部署与项目结构.md) | Docker 部署与目录规范 |
| [11-测试设计](docs/部署与运维/11-测试设计.md) | 测试分层与覆盖要求 |

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源，Copyright (c) 2026 goddonebianu。

### 第三方组件

`backend/vendor/lite-avatar/` 为第三方 vendored 数字人引擎，遵循其自身许可证（**MIT License, Copyright (c) 2025 HumanAIGC**），详见该目录下的 `LICENSE`。其余 Python / 前端依赖各自遵循其上游许可证。使用本项目时请一并遵守上述第三方许可证。

---

## 🙏 致谢

- 赛题主办方与出题企业提供的场景与示范景区公开资料；
- [LiteAvatar](https://github.com/HumanAIGC-Engineering/LiteAvatar) 开源数字人引擎；
- SiliconFlow、阿里云百炼 DashScope 提供的模型 API；
- 以及所有为之付出过贡献的开发者。
