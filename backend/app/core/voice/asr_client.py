from __future__ import annotations

from typing import Protocol, runtime_checkable

import httpx


class ASRError(Exception):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


@runtime_checkable
class ASRClientProtocol(Protocol):
    async def transcribe(self, audio_data: bytes, format: str = "wav") -> str: ...


class ASRClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.siliconflow.cn/v1",
        model: str = "FunAudioLLM/SenseVoiceSmall",
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model

    async def transcribe(self, audio_data: bytes, format: str = "wav") -> str:
        url = f"{self._base_url}/audio/transcriptions"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        files = {"file": (f"audio.{format}", audio_data, f"audio/{format}")}
        data = {"model": self._model}

        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.post(url, headers=headers, files=files, data=data)
            except httpx.RequestError as exc:
                raise ASRError(f"ASR request failed: {exc}") from exc

        if response.status_code != 200:
            raise ASRError(
                f"ASR API returned {response.status_code}: {response.text}",
                status_code=response.status_code,
            )

        result = response.json()
        text = result.get("text", "").strip()
        if not text:
            raise ASRError("ASR returned empty result")
        return text


class MockASRClient:
    def __init__(self, preset_text: str = "这是一段模拟的语音识别结果") -> None:
        self._preset_text = preset_text

    async def transcribe(self, audio_data: bytes, format: str = "wav") -> str:
        return self._preset_text
