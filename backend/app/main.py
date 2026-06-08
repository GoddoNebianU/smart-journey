from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import settings
from app.tasks.startup import shutdown, startup


@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    shutdown()


app = FastAPI(
    title="智游天下 - 景区导览 AI 数字人平台",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.admin_auth import router as auth_router
from app.api.admin_data import router as data_router
from app.api.admin_knowledge import router as knowledge_router
from app.api.admin_reports import router as reports_router
from app.api.chat import router as chat_router
from app.api.routes import router as routes_router

app.include_router(chat_router)
app.include_router(routes_router)
app.include_router(auth_router)
app.include_router(knowledge_router)
app.include_router(data_router)
app.include_router(reports_router)


@app.get("/health")
async def health():
    return {"status": "ok", "scenic_area": settings.scenic_area_id}
