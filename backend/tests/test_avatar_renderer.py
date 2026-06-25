"""覆盖 AvatarRenderer 的微服务调用与降级行为。"""
from unittest.mock import MagicMock, patch

import pytest

from app.core.avatar.renderer import AvatarRenderer, get_avatar_renderer


class TestAvatarRenderer:
    def test_unavailable_when_service_down(self):
        renderer = AvatarRenderer()
        with patch("app.core.avatar.renderer.httpx.get", side_effect=Exception("refused")):
            assert renderer.is_available() is False

    def test_available_when_service_healthy(self):
        renderer = AvatarRenderer()
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        with patch("app.core.avatar.renderer.httpx.get", return_value=mock_resp):
            assert renderer.is_available() is True

    @pytest.mark.asyncio
    async def test_render_returns_none_when_unavailable(self):
        renderer = AvatarRenderer()
        with patch.object(renderer, "is_available", return_value=False):
            result = await renderer.render(b"audio", "female-guide", "test.wav")
            assert result is None

    def test_get_avatar_renderer_returns_singleton(self):
        r1 = get_avatar_renderer()
        r2 = get_avatar_renderer()
        assert r1 is r2
