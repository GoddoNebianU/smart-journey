from __future__ import annotations

from pathlib import Path

from anyio.to_thread import run_sync
from loguru import logger

# backend/app/core/avatar/renderer.py → backend/
_BACKEND_ROOT = Path(__file__).resolve().parents[3]
_VIDEO_DIR = _BACKEND_ROOT / "app" / "video_files"
_AVATARS_DIR = _BACKEND_ROOT / "data" / "avatars"
_WEIGHTS_DIR = _BACKEND_ROOT / "data" / "avatar_weights"


class AvatarRenderer:
    """音频驱动数字人视频渲染（LiteAvatar ONNX 封装）。

    引擎不可用时 render() 返回 None，触发前端降级（静态图 + 音频）。
    """

    def __init__(self) -> None:
        self._available: bool | None = None
        self._engine = None

    def is_available(self) -> bool:
        if self._available is not None:
            return self._available
        self._available = self._check_available()
        if self._available:
            logger.info("LiteAvatar ONNX 引擎可用，数字人视频渲染已启用")
        return self._available

    def _check_available(self) -> bool:
        try:
            import kaldi_native_fbank  # noqa: F401
            import onnxruntime  # noqa: F401
        except ImportError:
            logger.warning(
                "LiteAvatar 依赖未安装（onnxruntime/kaldi_native_fbank），视频渲染降级为静态图"
            )
            return False
        if not (_WEIGHTS_DIR / "paraformer_hidden.onnx").exists():
            logger.warning("paraformer_hidden.onnx 缺失，视频渲染降级为静态图")
            return False
        if not (_WEIGHTS_DIR / "model_1.onnx").exists():
            logger.warning("model_1.onnx 缺失，视频渲染降级为静态图")
            return False
        return True

    def _get_engine(self):
        if self._engine is None:
            from app.core.avatar.onnx_engine import OnnxAvatarEngine

            self._engine = OnnxAvatarEngine(_WEIGHTS_DIR, _AVATARS_DIR)
        return self._engine

    async def render(self, audio_bytes: bytes, avatar_id: str, audio_filename: str) -> str | None:
        if not self.is_available():
            return None
        video_filename = audio_filename.rsplit(".", 1)[0] + ".mp4"
        if not (_AVATARS_DIR / avatar_id).exists():
            logger.warning(f"形象数据目录不存在: avatar_id={avatar_id}，视频渲染降级")
            return None
        try:
            _VIDEO_DIR.mkdir(parents=True, exist_ok=True)
            engine = self._get_engine()
            await run_sync(
                engine.render_video, audio_bytes, avatar_id, _VIDEO_DIR / video_filename
            )
            return video_filename
        except Exception:
            logger.exception(f"视频渲染失败: avatar_id={avatar_id}")
            return None


_renderer: AvatarRenderer | None = None


def get_avatar_renderer() -> AvatarRenderer:
    global _renderer
    if _renderer is None:
        _renderer = AvatarRenderer()
    return _renderer
