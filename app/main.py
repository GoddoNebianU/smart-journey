from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, voice, routes, attractions
from app.api.admin import knowledge, avatar, dashboard, reports
from app.utils.logging import logger
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Smart Journey API starting...")
    yield
    logger.info("Smart Journey API stopped.")


app = FastAPI(
    title="Smart Journey - 景区导览服务AI数字人",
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

app.include_router(chat.router)
app.include_router(voice.router)
app.include_router(routes.router)
app.include_router(attractions.router)
app.include_router(knowledge.router, prefix="/api/admin/knowledge", tags=["admin-knowledge"])
app.include_router(avatar.router, prefix="/api/admin/avatar", tags=["admin-avatar"])
app.include_router(dashboard.router, prefix="/api/admin/dashboard", tags=["admin-dashboard"])
app.include_router(reports.router, prefix="/api/admin/reports", tags=["admin-reports"])


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.PORT, reload=True)
