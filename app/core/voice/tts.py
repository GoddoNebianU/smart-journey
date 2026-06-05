from app.config import settings


class TTSService:
    """Text-to-speech using SiliconFlow CosyVoice2."""

    def __init__(self):
        from openai import AsyncOpenAI

        self.client = AsyncOpenAI(
            api_key=settings.SILICONFLOW_API_KEY,
            base_url=settings.SILICONFLOW_BASE_URL,
        )
        self.model = "FunAudioLLM/CosyVoice2-0.5B"
        self.voice = "FunAudioLLM/CosyVoice2-0.5B:alex"

    async def synthesize(self, text: str, voice: str | None = None) -> bytes:
        """Synthesize text to audio bytes (MP3). Returns raw bytes."""
        resp = await self.client.audio.speech.create(
            model=self.model,
            voice=voice or self.voice,
            input=text,
            response_format="mp3",
        )
        return resp.content

    async def synthesize_stream(self, text: str, voice: str | None = None):
        """Stream TTS audio chunks. Yields mp3 audio bytes chunks."""
        resp = await self.client.audio.speech.create(
            model=self.model,
            voice=voice or self.voice,
            input=text,
            response_format="mp3",
        )
        # OpenAI SDK returns bytes; yield in chunks for streaming
        data = resp.content
        chunk_size = 4096
        for i in range(0, len(data), chunk_size):
            yield data[i : i + chunk_size]
