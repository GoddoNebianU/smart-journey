from typing import Protocol, AsyncIterator


class AvatarEngine(Protocol):
    async def generate_frames(
        self, avatar_image_path: str, audio_data: bytes, fps: int = 25
    ) -> AsyncIterator[bytes]: ...


class MockAvatarEngine:
    async def generate_frames(
        self, avatar_image_path: str, audio_data: bytes, fps: int = 25
    ) -> AsyncIterator[bytes]:
        import pathlib

        static = pathlib.Path(avatar_image_path)
        if static.exists():
            yield static.read_bytes()
        return
