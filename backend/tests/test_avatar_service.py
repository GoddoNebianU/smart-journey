import json
from unittest.mock import patch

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


class TestListAvatars:
    def test_returns_empty_when_dir_missing(self, tmp_path):
        with patch("app.services.avatar_service._AVATARS_DIR", tmp_path / "nonexistent"):
            assert avatar_service.list_avatars() == []

    def test_returns_avatars_with_net_encode(self, tmp_path):
        (tmp_path / "female-guide").mkdir()
        (tmp_path / "female-guide" / "net_encode.pt").write_bytes(b"fake")
        (tmp_path / "invalid").mkdir()
        with patch("app.services.avatar_service._AVATARS_DIR", tmp_path):
            result = avatar_service.list_avatars()
            assert len(result) == 1
            assert result[0]["avatar_id"] == "female-guide"

    def test_reads_avatar_meta_name(self, tmp_path):
        d = tmp_path / "female-guide"
        d.mkdir()
        (d / "net_encode.pt").write_bytes(b"fake")
        (d / "avatar_meta.json").write_text(
            json.dumps({"name": "女声导览员"}, ensure_ascii=False)
        )
        with patch("app.services.avatar_service._AVATARS_DIR", tmp_path):
            result = avatar_service.list_avatars()
            assert result[0]["name"] == "女声导览员"
