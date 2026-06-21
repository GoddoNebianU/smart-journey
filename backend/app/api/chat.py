import json
import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from loguru import logger

from app.database import async_session
from app.services import chat_service

router = APIRouter(tags=["chat"])


async def _safe_send(ws: WebSocket, data: dict) -> bool:
    try:
        await ws.send_json(data)
        return True
    except Exception:
        return False


@router.websocket("/ws/chat")
async def ws_chat(
    ws: WebSocket,
    scenic_area_id: str = Query(...),
):
    if not scenic_area_id:
        await ws.accept()
        await _safe_send(ws, {"type": "error", "code": "MISSING_AREA", "message": "缺少景区标识"})
        await ws.close()
        return

    await ws.accept()
    session_id = str(uuid.uuid4())
    logger.info(f"WebSocket 连接建立: session_id={session_id}, scenic_area_id={scenic_area_id}")

    try:
        async with async_session() as db:
            session = await chat_service.create_session(db, scenic_area_id)
            session_id = session.id

        await _safe_send(ws, {
            "type": "connected",
            "capabilities": chat_service.get_capabilities(),
        })

        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await _safe_send(ws, {"type": "error", "code": "INVALID_JSON", "message": "无效的 JSON 消息"})
                continue

            msg_type = msg.get("type")

            if msg_type == "ping":
                await _safe_send(ws, {"type": "pong"})

            elif msg_type == "text":
                content = msg.get("content", "")
                if not content:
                    await _safe_send(ws, {"type": "error", "code": "EMPTY_TEXT", "message": "文本内容不能为空"})
                    continue
                try:
                    async for out_msg in chat_service.handle_text_input(session_id, content, scenic_area_id):
                        if not await _safe_send(ws, out_msg):
                            return
                except Exception:
                    logger.exception(f"文本处理异常: session_id={session_id}, scenic_area_id={scenic_area_id}")
                    await _safe_send(ws, {"type": "error", "code": "CHAT_ERROR", "message": "服务暂时不可用，请稍后重试"})

            elif msg_type == "audio":
                import base64
                data = msg.get("data")
                if not data:
                    await _safe_send(ws, {"type": "error", "code": "EMPTY_AUDIO", "message": "音频数据不能为空"})
                    continue
                try:
                    audio_bytes = base64.b64decode(data)
                    async for out_msg in chat_service.handle_audio_input(session_id, audio_bytes, scenic_area_id):
                        if not await _safe_send(ws, out_msg):
                            return
                except Exception:
                    logger.exception(f"音频处理异常: session_id={session_id}, scenic_area_id={scenic_area_id}")
                    await _safe_send(ws, {"type": "error", "code": "AUDIO_ERROR", "message": "服务暂时不可用，请稍后重试"})

            else:
                await _safe_send(ws, {"type": "error", "code": "UNKNOWN_TYPE", "message": f"未知消息类型: {msg_type}"})

    except WebSocketDisconnect:
        logger.info(f"WebSocket 连接断开: session_id={session_id}, scenic_area_id={scenic_area_id}")
    except Exception:
        logger.exception(f"请求处理异常: session_id={session_id}, scenic_area_id={scenic_area_id}")
    finally:
        try:
            async with async_session() as db:
                await chat_service.end_session(db, session_id)
        except Exception:
            pass
