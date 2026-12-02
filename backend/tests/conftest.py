import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings as app_settings
from app.database import Base

# 测试环境隔离：所有测试都使用固定的假配置，避免依赖外部 .env 或环境变量。
# 尤其 ADMIN_API_KEY 为空时管理端鉴权会返回 500 而非 401，导致测试在干净 CI 上失败。
app_settings.admin_api_key = "test-admin-key"
app_settings.siliconflow_api_key = "test-key"
app_settings.dashscope_api_key = "test-dashscope-key"


TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DB_URL, echo=False)
TestSession = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db():
    async with TestSession() as session:
        yield session


@pytest.fixture
def mock_settings():
    with patch("app.config.settings") as mock:
        mock.siliconflow_api_key = "test-key"
        mock.siliconflow_base_url = "https://api.siliconflow.cn/v1"
        mock.admin_api_key = "test-admin-key"
        mock.llm_model = "deepseek-ai/DeepSeek-V3"
        mock.llm_temperature = 0.3
        mock.asr_model = "FunAudioLLM/SenseVoiceSmall"
        mock.tts_model = "qwen3-tts-flash"
        mock.dashscope_api_key = "test-dashscope-key"
        mock.dashscope_base_url = "https://dashscope.aliyuncs.com/api/v1"
        mock.embedding_model = "BAAI/bge-large-zh-v1.5"
        mock.data_dir = "data"
        yield mock
