import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base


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
        mock.scenic_area_id = "lingshan"
        mock.scenic_area_name = "灵山胜境"
        mock.siliconflow_api_key = "test-key"
        mock.siliconflow_base_url = "https://api.siliconflow.cn/v1"
        mock.admin_api_key = "test-admin-key"
        mock.llm_model = "deepseek-ai/DeepSeek-V3"
        mock.llm_temperature = 0.3
        mock.asr_model = "FunAudioLLM/SenseVoiceSmall"
        mock.tts_model = "FunAudioLLM/CosyVoice2-0.5B"
        mock.embedding_model = "BAAI/bge-large-zh-v1.5"
        mock.musetalk_device = "cpu"
        mock.data_dir = "data"
        yield mock
