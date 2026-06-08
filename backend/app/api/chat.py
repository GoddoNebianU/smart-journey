import json
import uuid
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.config import settings

router = APIRouter(tags=["chat"])


async def _create_session(scenic_area_id: str) -> str:
    raise NotImplementedError("chat_service not wired yet")


async def _close_session(session_id: str) -> None:
    raise NotImplementedError("chat_service not wired yet")


async def _handle_text(session_id: str, content: str, ws: WebSocket) -> None:
    raise NotImplementedError("chat_service not wired yet")


async def _handle_audio(session_id: str, data: str, duration: float, ws: WebSocket) -> None:
    raise NotImplementedError("chat_service not wired yet")


@router.websocket("/ws/chat")
async def ws_chat(
    ws: WebSocket,
    scenic_area_id: str = Query(...),
):
    await ws.accept()
    session_id = str(uuid.uuid4())

    try:
        await _create_session(scenic_area_id)
    except NotImplementedError:
        pass

    await ws.send_json({
        "type": "connected",
        "capabilities": {
            "asr_available": True,
            "tts_available": True,
            "avatar_active": True,
        },
    })

    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await ws.send_json({"type": "error", "code": "INVALID_JSON", "message": "无效的 JSON 消息"})
                continue

            msg_type = msg.get("type")

            if msg_type == "ping":
                await ws.send_json({"type": "pong"})

            elif msg_type == "text":
                content = msg.get("content", "")
                if not content:
                    await ws.send_json({"type": "error", "code": "EMPTY_TEXT", "message": "文本内容不能为空"})
                    continue
                try:
                    await _handle_text(session_id, content, ws)
                except NotImplementedError:
                    await ws.send_json({"type": "text_delta", "content": "[chat service placeholder]", "index": 0})
                    await ws.send_json({"type": "text_done", "full_text": "[chat service placeholder]"})

            elif msg_type == "audio":
                data = msg.get("data")
                duration = msg.get("duration", 0.0)
                if not data:
                    await ws.send_json({"type": "error", "code": "EMPTY_AUDIO", "message": "音频数据不能为空"})
                    continue
                try:
                    await _handle_audio(session_id, data, duration, ws)
                except NotImplementedError:
                    await ws.send_json({"type": "error", "code": "ASR_UNAVAILABLE", "message": "语音服务暂未接入"})

            else:
                await ws.send_json({"type": "error", "code": "UNKNOWN_TYPE", "message": f"未知消息类型: {msg_type}"})

    except WebSocketDisconnect:
        pass
    finally:
        try:
            await _close_session(session_id)
        except NotImplementedError:
            pass
