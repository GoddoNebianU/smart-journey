from fastapi import APIRouter, UploadFile, File
from fastapi.responses import StreamingResponse

from app.core.voice import ASRService, TTSService
from app.utils.logging import logger

router = APIRouter(prefix="/api/voice", tags=["voice"])

_asr = ASRService()
_tts = TTSService()


@router.post("/asr")
async def speech_to_text(file: UploadFile = File(...)):
    audio_bytes = await file.read()
    logger.info(f"ASR request: {len(audio_bytes)} bytes")
    try:
        text = await _asr.transcribe(audio_bytes)
        return {"text": text, "language": "zh"}
    except Exception as exc:
        logger.warning(f"ASR failed: {exc}")
        return {"text": "", "error": str(exc)}


@router.post("/tts")
async def text_to_speech(text: str, voice: str | None = None):
    logger.info(f"TTS request: {text[:50]}")
    try:
        audio_bytes = await _tts.synthesize(text, voice=voice)
        return StreamingResponse(
            iter([audio_bytes]),
            media_type="audio/mp3",
            headers={"Content-Disposition": "inline; filename=tts.mp3"},
        )
    except Exception as exc:
        logger.warning(f"TTS failed: {exc}")
        return {"error": str(exc)}


@router.post("/tts-stream")
async def text_to_speech_stream(text: str, voice: str | None = None):
    """Streaming TTS endpoint for real-time audio generation."""

    async def generate():
        async for chunk in _tts.synthesize_stream(text, voice=voice):
            yield chunk

    return StreamingResponse(generate(), media_type="audio/mp3")
