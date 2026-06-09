from collections.abc import AsyncIterator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio

from app.models import AvatarConfig, ScenicArea
from app.services import avatar_service


class FailingEngine:
    async def generate_frames(self, avatar_image_path, audio_data, fps=25):
        raise RuntimeError("engine crashed")
        yield  # noqa: unreachable


class WorkingEngine:
    async def generate_frames(self, avatar_image_path, audio_data, fps=25):
        yield b"frame1"
        yield b"frame2"
        yield b"frame3"


@pytest_asyncio.fixture
async def seeded_area(db):
    area = ScenicArea(id="test-area", name="测试景区")
    db.add(area)
    await db.flush()

    config = AvatarConfig(
        id="cfg-1",
        scenic_area_id="test-area",
        name="默认形象",
        avatar_url="/static/avatar/test.png",
        voice_id="alex",
        voice_speed=1.0,
        is_active=True,
    )
    db.add(config)
    await db.commit()
    return config


class TestLoadAvatarConfig:
    @pytest.mark.asyncio
    async def test_loads_active_config(self, db, seeded_area):
        config = await avatar_service.load_avatar_config(db, "test-area")
        assert config is not None
        assert config.name == "默认形象"
        assert config.voice_id == "alex"

    @pytest.mark.asyncio
    async def test_returns_none_for_no_config(self, db):
        config = await avatar_service.load_avatar_config(db, "no-area")
        assert config is None


class TestGenerateFramesGraceful:
    @pytest.mark.asyncio
    async def test_fallback_when_engine_fails(self):
        avatar_service.set_engine(FailingEngine())
        results = []
        async for frame in avatar_service.generate_frames_graceful(
            b"audio", "/fake/path.png"
        ):
            results.append(frame)
        assert results == []

    @pytest.mark.asyncio
    async def test_yields_frames_from_working_engine(self):
        avatar_service.set_engine(WorkingEngine())
        results = []
        async for frame in avatar_service.generate_frames_graceful(
            b"audio", "/fake/path.png"
        ):
            results.append(frame)
        assert len(results) == 3
        assert results[0] == b"frame1"
