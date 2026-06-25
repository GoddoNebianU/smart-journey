"""覆盖 AvatarRenderer 的可用性检查与降级行为。

引擎不可用（依赖/模型缺失）或形象目录缺失时 render() 返回 None，
触发前端降级（静态图 + 音频）。
"""
from unittest.mock import patch

import pytest

from app.core.avatar.renderer import AvatarRenderer, get_avatar_renderer


class TestAvatarRenderer:
    def test_unavailable_caches_result(self):
        renderer = AvatarRenderer()
        renderer._available = False
        assert renderer.is_available() is False

    @pytest.mark.asyncio
    async def test_render_returns_none_when_unavailable(self):
        renderer = AvatarRenderer()
        with patch.object(renderer, "is_available", return_value=False):
            result = await renderer.render(b"fake-audio", "female-guide", "test.wav")
            assert result is None

    @pytest.mark.asyncio
    async def test_render_returns_none_when_avatar_dir_missing(self):
        renderer = AvatarRenderer()
        with patch.object(renderer, "is_available", return_value=True):
            result = await renderer.render(
                b"fake-audio", "nonexistent-avatar-id", "test.wav"
            )
            assert result is None

    def test_get_avatar_renderer_returns_singleton(self):
        r1 = get_avatar_renderer()
        r2 = get_avatar_renderer()
        assert r1 is r2
