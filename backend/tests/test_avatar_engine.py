from unittest.mock import patch

import pytest

from app.core.avatar.engine import MockAvatarEngine


class TestMockAvatarEngine:
    @pytest.mark.asyncio
    async def test_generate_frames_existing_file(self):
        engine = MockAvatarEngine()
        fake_jpeg = b"\xff\xd8\xff\xe0" + b"\x00" * 100
        with patch("pathlib.Path.exists", return_value=True), \
             patch("pathlib.Path.read_bytes", return_value=fake_jpeg):
            frames = []
            async for frame in engine.generate_frames("test.jpg", b"audio"):
                frames.append(frame)
            assert len(frames) == 1
            assert frames[0][:2] == b"\xff\xd8"

    @pytest.mark.asyncio
    async def test_generate_frames_missing_file(self):
        engine = MockAvatarEngine()
        with patch("pathlib.Path.exists", return_value=False):
            frames = []
            async for frame in engine.generate_frames("missing.jpg", b"audio"):
                frames.append(frame)
            assert frames == []
