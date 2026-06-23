from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

import httpx


class TTSError(Exception):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


@runtime_checkable
class TTSClientProtocol(Protocol):
    async def synthesize(
        self,
        text: str,
        voice: str = "Katerina",
        speed: float = 1.0,
    ) -> AsyncIterator[bytes]: ...


class TTSClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://dashscope.aliyuncs.com/api/v1",
        model: str = "qwen3-tts-flash",
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model

    async def synthesize(
        self,
        text: str,
        voice: str = "Katerina",
        speed: float = 1.0,
    ) -> AsyncIterator[bytes]:
        url = f"{self._base_url}/services/aigc/multimodal-generation/generation"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self._model,
            "input": {
                "text": text,
                "voice": voice,
                "language_type": "Chinese",
            },
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(url, headers=headers, json=payload)
            except httpx.RequestError as exc:
                raise TTSError(f"TTS request failed: {exc}") from exc

            if response.status_code != 200:
                raise TTSError(
                    f"TTS API returned {response.status_code}: {response.text}",
                    status_code=response.status_code,
                )

            data = response.json()
            audio_url = data.get("output", {}).get("audio", {}).get("url")
            if not audio_url:
                raise TTSError(f"TTS API returned no audio URL: {data}")

            audio_response = await client.get(audio_url)
            if audio_response.status_code != 200:
                raise TTSError(
                    f"Audio download failed: {audio_response.status_code}",
                    status_code=audio_response.status_code,
                )
            yield audio_response.content


class MockTTSClient:
    _SILENT_MP3_FRAME = (
        b"\xff\xfb\x90\x00"
        + b"\x00" * 417
    )

    def __init__(self) -> None:
        self._silence = self._SILENT_MP3_FRAME * 3

    async def synthesize(
        self,
        text: str,
        voice: str = "Katerina",
        speed: float = 1.0,
        stream: bool = True,
    ) -> AsyncIterator[bytes]:
        if stream:
            chunk_size = len(self._silence) // 3
            for i in range(3):
                yield self._silence[i * chunk_size : (i + 1) * chunk_size]
        else:
            yield self._silence
