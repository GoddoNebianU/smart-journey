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
        voice: str = "alex",
        speed: float = 1.0,
        stream: bool = True,
    ) -> AsyncIterator[bytes]: ...


class TTSClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.siliconflow.cn/v1",
        model: str = "FunAudioLLM/CosyVoice2-0.5B",
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model

    def _resolve_voice(self, voice: str) -> str:
        if "/" in voice:
            return voice
        return f"{self._model}:{voice}"

    async def synthesize(
        self,
        text: str,
        voice: str = "alex",
        speed: float = 1.0,
        stream: bool = True,
    ) -> AsyncIterator[bytes]:
        url = f"{self._base_url}/audio/speech"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self._model,
            "input": text,
            "voice": self._resolve_voice(voice),
            "response_format": "mp3",
            "speed": speed,
            "stream": stream,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                request = client.build_request("POST", url, headers=headers, json=payload)
                response = await client.send(request, stream=stream)
            except httpx.RequestError as exc:
                raise TTSError(f"TTS request failed: {exc}") from exc

            try:
                if response.status_code != 200:
                    body = await response.aread()
                    raise TTSError(
                        f"TTS API returned {response.status_code}: {body.decode(errors='replace')}",
                        status_code=response.status_code,
                    )

                if stream:
                    async for chunk in response.aiter_bytes(chunk_size=4096):
                        yield chunk
                else:
                    yield await response.aread()
            finally:
                await response.aclose()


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
        voice: str = "alex",
        speed: float = 1.0,
        stream: bool = True,
    ) -> AsyncIterator[bytes]:
        if stream:
            chunk_size = len(self._silence) // 3
            for i in range(3):
                yield self._silence[i * chunk_size : (i + 1) * chunk_size]
        else:
            yield self._silence
