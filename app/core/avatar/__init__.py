from __future__ import annotations

import os

import cv2
import numpy as np

from app.config import settings
from app.utils.logging import logger


class AvatarEngine:
    def __init__(self) -> None:
        self._loaded = False
        self._avatar_image: np.ndarray | None = None
        self._avatar_jpeg: bytes | None = None

    async def ensure_loaded(self) -> None:
        if self._loaded:
            return
        self._loaded = True
        avatar_path = settings.AVATAR_IMAGE_PATH
        if avatar_path and os.path.exists(avatar_path):
            self._avatar_image = cv2.imread(avatar_path)
        if self._avatar_image is None:
            logger.info("No avatar image found, avatar disabled")
            return
        logger.info(f"Avatar loaded from {avatar_path}")
        _, jpg = cv2.imencode(".jpg", self._avatar_image, [cv2.IMWRITE_JPEG_QUALITY, 90])
        self._avatar_jpeg = bytes(jpg)

    async def drive(self, audio_bytes: bytes, format: str = "mp3") -> list[bytes]:
        if not settings.AVATAR_ENABLED or self._avatar_jpeg is None:
            return []
        return [self._avatar_jpeg]

    async def close(self) -> None:
        pass
