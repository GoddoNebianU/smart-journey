from __future__ import annotations

import os
from pathlib import Path

import httpx
from anyio.to_thread import run_sync
from loguru import logger

# backend/app/core/avatar/renderer.py → backend/
_BACKEND_ROOT = Path(__file__).resolve().parents[3]
_VIDEO_DIR = _BACKEND_ROOT / "app" / "video_files"
_AVATAR_SERVICE_URL = os.environ.get("AVATAR_SERVICE_URL", "http://avatar-service:8001")


class AvatarRenderer:
    """通过 LiteAvatar 微服务渲染数字人视频（原版 vendor，Python 3.10 独立容器）。

    微服务不可用时 render() 返回 None，触发前端降级（静态图 + 音频）。
    """

    def __init__(self) -> None:
        self._available: bool | None = None

    def is_available(self) -> bool:
        if self._available is not None:
            return self._available
        try:
            r = httpx.get(f"{_AVATAR_SERVICE_URL}/health", timeout=2.0)
            self._available = r.status_code == 200
        except Exception:
            self._available = False
        if self._available:
            logger.info(f"LiteAvatar 微服务可达 ({_AVATAR_SERVICE_URL})，视频渲染已启用")
        return self._available

    async def render(self, audio_bytes: bytes, avatar_id: str, audio_filename: str) -> str | None:
        if not self.is_available():
            return None
        video_filename = audio_filename.rsplit(".", 1)[0] + ".mp4"
        try:
            _VIDEO_DIR.mkdir(parents=True, exist_ok=True)
            await run_sync(
                self._render_sync, audio_bytes, avatar_id, _VIDEO_DIR / video_filename
            )
            return video_filename
        except Exception:
            logger.exception(f"视频渲染失败: avatar_id={avatar_id}")
            return None

    def _render_sync(self, audio_bytes: bytes, avatar_id: str, output_path: Path) -> None:
        r = httpx.post(
            f"{_AVATAR_SERVICE_URL}/render",
            files={"audio": ("audio.wav", audio_bytes, "audio/wav")},
            data={"avatar_id": avatar_id},
            timeout=300.0,
        )
        r.raise_for_status()
        output_path.write_bytes(r.content)


_renderer: AvatarRenderer | None = None


def get_avatar_renderer() -> AvatarRenderer:
    global _renderer
    if _renderer is None:
        _renderer = AvatarRenderer()
    return _renderer
