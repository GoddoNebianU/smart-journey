from __future__ import annotations

import asyncio
import re
import time
from collections.abc import AsyncIterator

from loguru import logger

from app.core.voice.asr_client import ASRClient, ASRError
from app.core.voice.tts_client import TTSClient, TTSError
from app.config import settings

_SENTENCE_END = re.compile(r"[。？！；\n]")
MIN_SENTENCE_LEN = 20
MAX_SENTENCE_LEN = 150
TIMEOUT_MS = 500

_asr_client: ASRClient | None = None
_tts_client: TTSClient | None = None


def _get_asr() -> ASRClient:
    global _asr_client
    if _asr_client is None:
        _asr_client = ASRClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.asr_model,
        )
    return _asr_client


def _get_tts() -> TTSClient:
    global _tts_client
    if _tts_client is None:
        _tts_client = TTSClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.tts_model,
        )
    return _tts_client


async def asr(audio_data: bytes, audio_format: str = "wav") -> str:
    client = _get_asr()
    t0 = time.time()
    try:
        text = await client.transcribe(audio_data, format=audio_format)
        elapsed = time.time() - t0
        logger.info(f"ASR 识别成功: 文本长度={len(text)}, 耗时={elapsed:.3f}s")
        return text
    except ASRError:
        logger.error(f"ASR 识别失败")
        return ""


async def tts_sentence_scheduler(
    text_stream: AsyncIterator[str],
    voice: str = "alex",
    speed: float = 1.0,
) -> AsyncIterator[bytes]:
    buffer = ""
    tts = _get_tts()

    async def _flush(sentence: str) -> AsyncIterator[bytes]:
        if not sentence.strip():
            return
        try:
            audio_size = 0
            async for chunk in tts.synthesize(sentence, voice=voice, speed=speed, stream=True):
                audio_size += len(chunk)
                yield chunk
            logger.info(f"TTS 合成成功: 音频大小={audio_size} 字节")
        except TTSError:
            logger.error(f"TTS 合成失败: sentence='{sentence[:30]}'")
            return

    async for token in text_stream:
        buffer += token

        while True:
            split_pos = -1
            for m in _SENTENCE_END.finditer(buffer):
                if m.end() >= MIN_SENTENCE_LEN:
                    split_pos = m.end()
                    break

            if split_pos > 0:
                sentence = buffer[:split_pos]
                buffer = buffer[split_pos:]

                if len(sentence) > MAX_SENTENCE_LEN:
                    for i in range(0, len(sentence), MAX_SENTENCE_LEN):
                        chunk = sentence[i:i + MAX_SENTENCE_LEN]
                        async for audio_chunk in _flush(chunk):
                            yield audio_chunk
                else:
                    async for audio_chunk in _flush(sentence):
                        yield audio_chunk
            else:
                if len(buffer) >= MAX_SENTENCE_LEN:
                    async for audio_chunk in _flush(buffer):
                        yield audio_chunk
                    buffer = ""
                break

    if buffer.strip():
        async for audio_chunk in _flush(buffer):
            yield audio_chunk
