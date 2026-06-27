# 智游天下 — 景区导览 AI 数字人平台

> **赛题：** 景区导览服务 AI 数字人  
> **产品：** 7×24 小时在线的智能导游，支持语音/文字多模态对话、数字人口型同步视频、个性化路线推荐

---

## 一、核心功能

| 功能 | 说明 |
|------|------|
| 多模态对话 | 语音 + 文字输入，RAG 知识库问答，语音合成播报 |
| 数字人口型同步 | LiteAvatar 音频驱动视频渲染，纯 CPU 实时 |
| 个性化推荐 | 按游客兴趣（历史/自然/亲子）推荐游览路线 |
| 管理端 | 知识库管理、景区数据 CRUD、数字人配置、数据大屏、感受度报告 |

---

## 二、环境要求

### 硬件
- 单台服务器，**无需 GPU**（数字人 LiteAvatar 纯 CPU 推理）
- 内存 ≥ 8GB（avatar-service 加载 paraformer 模型约 2GB）

### 软件
- Docker 29+ & Docker Compose
- ffmpeg（avatar-service 视频合成）

### 外部 API（必填）
| 服务 | 用途 | 获取地址 |
|------|------|----------|
| SiliconFlow API | LLM 问答 + ASR 语音识别 | https://siliconflow.cn |
| 阿里云 DashScope | TTS 语音合成（Qwen3-TTS） | https://dashscope.aliyun.com |

---

## 三、快速部署（Docker）

### 3.1 配置 Docker 镜像源（国内环境必做）

```bash
sudo tee /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": ["https://docker.1ms.run"]
}
EOF
sudo systemctl restart docker
```

### 3.2 配置环境变量

```bash
cp .env.example backend/.env
```

编辑 `backend/.env`，填入以下三项（必填）：

| 变量 | 说明 |
|------|------|
| `SILICONFLOW_API_KEY` | SiliconFlow API 密钥（LLM + ASR） |
| `DASHSCOPE_API_KEY` | 阿里云 DashScope 密钥（TTS） |
| `ADMIN_API_KEY` | 管理端鉴权密钥（自定义） |

### 3.3 下载 LiteAvatar 模型

```bash
bash backend/scripts/download_avatar_models.sh backend/data
```

> 首次下载约 1GB（paraformer + model_1.onnx + avatar 数据），需联网。

### 3.4 构建并启动

```bash
docker compose up -d --build
```

> avatar-service 首次构建需下载 torch + funasr 等依赖（约 20-30 分钟）。

### 3.5 初始化示范数据

```bash
docker compose exec backend uv run python -m app.seed_demo
```

### 3.6 访问

| 地址 | 说明 |
|------|------|
| http://localhost | 游客端（nginx 反代） |
| http://localhost/admin/login | 管理端（API Key 登录） |

---

## 四、手动部署（非 Docker）

适用于无 Docker 环境或本地开发调试，需手动启动三个进程。

### 4.1 环境准备

| 依赖 | 版本 | 安装方式 |
|------|------|----------|
| Python | 3.14（后端）+ 3.10（avatar-service） | pyenv 或系统包管理器 |
| uv | 最新 | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Node.js | 22+ | https://nodejs.org |
| pnpm | 10+ | `npm install -g pnpm` |
| ffmpeg | 4+ | `apt install ffmpeg` / `brew install ffmpeg` |

### 4.2 配置环境变量

```bash
cp .env.example backend/.env
# 编辑 backend/.env，填入 SILICONFLOW_API_KEY / DASHSCOPE_API_KEY / ADMIN_API_KEY
```

### 4.3 下载 LiteAvatar 模型

```bash
bash backend/scripts/download_avatar_models.sh backend/data
```

> 首次下载约 1GB（paraformer + model_1.onnx + avatar 数据），需联网。

### 4.4 安装依赖

```bash
# 后端（Python 3.14）
cd backend && uv sync && cd ..

# 前端
cd frontend && pnpm install && cd ..

# avatar-service（Python 3.10，首次较慢，装 torch + funasr）
cd backend/vendor/lite-avatar && uv sync --python 3.10 && cd ../../..
```

### 4.5 初始化数据库 + 示范数据

```bash
cd backend
uv run python -m app.seed_demo
cd ..
```

### 4.6 构建 RAG 知识库索引

```bash
cd backend
uv run python -c "import asyncio; from app.services.rag_service import build_index; asyncio.run(build_index())"
cd ..
```

### 4.7 启动三服务（三个终端）

**终端 ① avatar-service（:8001，数字人渲染微服务）**

```bash
cd backend/vendor/lite-avatar
AVATAR_DATA_DIR=../../data \
A2M_MODEL_PATH=../../data/avatar_weights/model_1.onnx \
PARAFORMER_MODEL_PATH=../../data/avatar_weights/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch \
uv run --python 3.10 python -m fastapi run server.py --port 8001
```

**终端 ② 后端（:8000）**

```bash
cd backend
AVATAR_SERVICE_URL=http://localhost:8001 \
uv run python -m fastapi run app/main.py --port 8000
```

**终端 ③ 前端（:5173）**

```bash
cd frontend
pnpm dev
```

> Vite dev server 已配置 `/api` 代理到 `localhost:8000`，WebSocket 直连 `:8000`，无需额外配置。

### 4.8 访问

| 地址 | 说明 |
|------|------|
| http://localhost:5173 | 游客端 |
| http://localhost:5173/admin/login | 管理端（输入 ADMIN_API_KEY 登录） |

---

## 五、使用说明

### 5.1 游客端

1. **选择景区** — 首页选择目标景区（如"灵山胜境"）
2. **对话** — 文字输入或语音录制提问（如"灵山大佛有多高？"）
3. **数字人视频** — 回答时数字人口型与语音同步
4. **沉浸模式** — 点击右上角按钮全屏显示数字人
5. **路线推荐** — 切换到"路线"页查看推荐游览路线

### 5.2 管理端

1. **登录** — http://localhost:5173/admin/login，输入 ADMIN_API_KEY
2. **知识库管理** — 上传景区文档（DOCX/PDF/TXT），自动分块 + 向量索引
3. **景区数据** — 景点/路线 CRUD，支持 JSON 批量导入
4. **数字人配置** — 选择数字人形象、音色、语速
5. **数据大屏** — 当日服务人次、满意度趋势、热门问题
6. **感受度报告** — 按时间范围生成游客情感分析报告

---

## 六、配置项说明

`backend/.env` 完整配置：

| 变量 | 必填 | 说明 |
|------|------|------|
| `SILICONFLOW_API_KEY` | 是 | SiliconFlow API 密钥 |
| `SILICONFLOW_BASE_URL` | 否 | SiliconFlow API 地址（默认官方） |
| `DASHSCOPE_API_KEY` | 是 | 阿里云 DashScope 密钥（TTS） |
| `ADMIN_API_KEY` | 是 | 管理端鉴权密钥 |
| `CORS_ORIGINS` | 否 | 允许的前端域名（开发默认 localhost:5173） |
| `AVATAR_SERVICE_URL` | 否 | avatar-service 地址（Docker 默认 avatar-service:8001） |

---

## 七、故障排查

| 问题 | 原因 | 解决 |
|------|------|------|
| Docker build 拉取镜像超时 | Docker Hub 国内不可达 | 配置镜像源（§3.1） |
| 对话返回"系统正在初始化知识库" | FAISS 索引未构建 | `docker compose exec backend uv run python -c "import asyncio; from app.services.rag_service import build_index; asyncio.run(build_index())"` |
| 数字人无视频（静态图降级） | avatar-service 未启动或模型缺失 | 检查 :8001/health + data/avatar_weights/ |
| WebSocket 连接失败 | 端口/代理配置错误 | 开发模式确认 Vite proxy → :8000 |
| 数据库列不存在 | 旧数据库 schema 不匹配 | 删除 data/smart_journey.db 后重启 + seed_demo |
| avatar-service build 慢 | torch + funasr 重依赖 | 首次构建约 20-30 分钟，后续有缓存 |

---

## 八、架构概述

```
┌─────────────────────────────────────────────────┐
│  Docker Compose                                 │
│                                                 │
│  frontend (:80)  ──nginx 反代──▶  backend (:8000)
│    React + Vite + Tailwind        FastAPI + SQLite
│    nginx 静态托管 + /api 代理      RAG 问答 + TTS + WS
│                                         │        │
│                                         ▼        ▼
│                            avatar-service  SiliconFlow/DashScope
│                            (:8001)        API（LLM/ASR/TTS）
│                              LiteAvatar
│                              Python 3.10 + torch
│                              音频→口型同步视频
└─────────────────────────────────────────────────┘
```

### 技术栈

| 层 | 技术 |
|----|------|
| 前端 | React 19 + TypeScript + Vite + Tailwind CSS（游客端）/ Ant Design（管理端） |
| 后端 | FastAPI + SQLAlchemy + Pydantic + SQLite + FAISS + BM25 |
| 数字人 | LiteAvatar（vendor 原版，Python 3.10 微服务，paraformer + ONNX + TorchScript） |
| AI | DeepSeek LLM + SenseVoice ASR + Qwen3-TTS |
| 部署 | Docker Compose 三容器 |

---

## 九、设计文档

详细设计文档位于 `docs/` 目录（P00-P13 共 14 个文档），覆盖需求规格、系统设计、数据模型、各管线设计、API 契约、前端设计、部署测试运维。
