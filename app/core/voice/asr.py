import os
import tempfile

from app.config import settings
from app.utils.logging import logger


class ASRService:
    """Speech-to-text using SiliconFlow's SenseVoice API."""

    def __init__(self):
        from openai import AsyncOpenAI

        self.client = AsyncOpenAI(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
        )

    async def transcribe(self, audio_bytes: bytes, format: str = "wav") -> str:
        """Transcribe audio bytes to text. Saves to temp file first."""
        tmp_path = None
        try:
            # Write to temp file — the OpenAI audio API needs a file-like object with a name
            suffix = f".{format}"
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            with open(tmp_path, "rb") as f:
                resp = await self.client.audio.transcriptions.create(
                    model="FunAudioLLM/SenseVoiceSmall",
                    file=f,
                    response_format="text",
                )
                return resp if isinstance(resp, str) else resp.text
        except Exception as exc:
            logger.warning(f"ASR failed: {exc}")
            return ""
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
