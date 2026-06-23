import pytest
import pytest_asyncio

from app.models import AvatarConfig, ScenicArea
from app.services import avatar_service


@pytest_asyncio.fixture
async def seeded_area(db):
    area = ScenicArea(id="test-area", name="测试景区")
    db.add(area)
    await db.flush()

    config = AvatarConfig(
        id="cfg-1",
        scenic_area_id="test-area",
        name="默认形象",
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
