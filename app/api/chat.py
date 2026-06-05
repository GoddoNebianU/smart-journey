import base64
import json
import time

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect

from app.api.deps import get_chat_service
from app.services.chat_service import ChatService
from app.utils.logging import logger

router = APIRouter()


@router.websocket("/ws/chat/{session_id}")
async def websocket_chat(
    websocket: WebSocket,
    session_id: str,
    chat_service: ChatService = Depends(get_chat_service),
):
    await websocket.accept()
    logger.info(f"Chat session started: {session_id}")

    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            user_text = msg.get("text", msg.get("content", ""))
            input_type = msg.get("type", "text")

            if input_type == "audio":
                audio_b64 = msg.get("content", "")
                if audio_b64:
                    try:
                        audio_bytes = base64.b64decode(audio_b64)
                        user_text = await chat_service.asr.transcribe(audio_bytes)
                        if not user_text:
                            await websocket.send_text(
                                json.dumps({"type": "error", "message": "语音识别失败"})
                            )
                            continue
                        await websocket.send_text(
                            json.dumps({"type": "asr_result", "text": user_text})
                        )
                    except Exception as exc:
                        logger.warning(f"ASR failed: {exc}")
                        await websocket.send_text(
                            json.dumps({"type": "error", "message": "语音识别失败"})
                        )
                        continue

            if not user_text.strip():
                continue

            start_time = time.time()
            full_text = ""

            # Stage 1: Stream LLM text deltas to frontend immediately
            async for chunk in chat_service.handle_message(
                session_id=session_id,
                user_text=user_text,
                input_type=input_type,
            ):
                full_text += chunk
                await websocket.send_text(
                    json.dumps({"type": "text_delta", "content": chunk})
                )

            # Stage 2: TTS audio — stream chunks as they arrive
            audio_chunks: list[bytes] = []
            try:
                async for audio_chunk in chat_service.tts.synthesize_stream(full_text):
                    audio_chunks.append(audio_chunk)
                    audio_b64 = base64.b64encode(audio_chunk).decode("ascii")
                    await websocket.send_text(
                        json.dumps(
                            {"type": "audio", "content": audio_b64, "format": "mp3"}
                        )
                    )
            except Exception as exc:
                logger.warning(f"TTS failed: {exc}")

            # Stage 3: Avatar video frames from TTS audio
            if audio_chunks and chat_service.avatar_enabled:
                try:
                    await chat_service.avatar.ensure_loaded()
                    full_audio = b"".join(audio_chunks)
                    frames = await chat_service.avatar.drive(full_audio)
                    for frame in frames:
                        frame_b64 = base64.b64encode(frame).decode("ascii")
                        await websocket.send_text(
                            json.dumps(
                                {"type": "video_frame", "content": frame_b64, "format": "jpg"}
                            )
                        )
                except Exception as exc:
                    logger.warning(f"Avatar drive failed: {exc}")

            # Done — send final message with metadata
            elapsed = int((time.time() - start_time) * 1000)
            await websocket.send_text(
                json.dumps(
                    {"type": "done", "full_text": full_text, "response_ms": elapsed}
                )
            )

    except WebSocketDisconnect:
        logger.info(f"Chat session ended: {session_id}")
