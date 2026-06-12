import asyncio

import pytest

from app.config import settings


def _has_api_key():
    return bool(settings.siliconflow_api_key)


skip_no_key = pytest.mark.skipif(
    not _has_api_key(),
    reason="No SILICONFLOW_API_KEY in .env",
)


@skip_no_key
@pytest.mark.integration
class TestEmbeddingAPI:
    @pytest.mark.asyncio
    async def test_embedding_returns_correct_dimension(self):
        import httpx

        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{settings.siliconflow_base_url}/embeddings",
                headers={"Authorization": f"Bearer {settings.siliconflow_api_key}"},
                json={
                    "model": settings.embedding_model,
                    "input": ["测试文本"],
                    "encoding_format": "float",
                },
            )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) == 1
        embedding = data[0]["embedding"]
        assert len(embedding) == 1024

    @pytest.mark.asyncio
    async def test_embedding_batch(self):
        import httpx

        texts = ["黄山", "九寨沟", "西湖"]
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{settings.siliconflow_base_url}/embeddings",
                headers={"Authorization": f"Bearer {settings.siliconflow_api_key}"},
                json={
                    "model": settings.embedding_model,
                    "input": texts,
                    "encoding_format": "float",
                },
            )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert len(data) == 3


@skip_no_key
@pytest.mark.integration
class TestLLMStreamingAPI:
    @pytest.mark.asyncio
    async def test_streaming_returns_tokens(self):
        import httpx

        url = f"{settings.siliconflow_base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.siliconflow_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.llm_model,
            "messages": [{"role": "user", "content": "用一句话介绍黄山"}],
            "temperature": 0.3,
            "stream": True,
        }

        tokens = []
        async with httpx.AsyncClient(timeout=30.0) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as resp:
                assert resp.status_code == 200
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    import json
                    chunk = json.loads(data_str)
                    delta = chunk.get("choices", [{}])[0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        tokens.append(content)

        full = "".join(tokens)
        assert len(full) > 10, f"LLM returned too short: {full!r}"

    @pytest.mark.asyncio
    async def test_non_streaming_returns_content(self):
        import httpx

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{settings.siliconflow_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.siliconflow_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.llm_model,
                    "messages": [{"role": "user", "content": "说一个字"}],
                    "temperature": 0,
                },
            )
        assert resp.status_code == 200
        content = resp.json()["choices"][0]["message"]["content"]
        assert len(content) > 0


@skip_no_key
@pytest.mark.integration
class TestASRRealAPI:
    @pytest.mark.asyncio
    async def test_asr_with_silent_audio(self):
        import struct
        import wave
        import io

        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            samples = struct.pack("<" + "h" * 16000, *([0] * 16000))
            wf.writeframes(samples)
        wav_bytes = buf.getvalue()

        from app.core.voice.asr_client import ASRClient, ASRError

        client = ASRClient(
            api_key=settings.siliconflow_api_key,
            base_url=settings.siliconflow_base_url,
            model=settings.asr_model,
        )
        try:
            text = await client.transcribe(wav_bytes, format="wav")
            assert isinstance(text, str)
        except ASRError as e:
            assert "empty" in str(e).lower() or e.status_code is not None

    @pytest.mark.asyncio
    async def test_asr_with_espeak_audio(self):
        """用 espeak 生成中文语音 → ASR 识别 → 验证转写结果"""
        import subprocess
        import tempfile
        from pathlib import Path

        from app.core.voice.asr_client import ASRClient

        spoken_text = "你好世界"
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as raw_f:
            raw_path = raw_f.name
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as resampled_f:
            resampled_path = resampled_f.name

        try:
            # espeak-ng 生成语音（22050 Hz）
            subprocess.run(
                ["espeak-ng", "-v", "zh", spoken_text, "-w", raw_path],
                check=True, capture_output=True,
            )
            # ffmpeg resample 到 16000 Hz mono pcm_s16le
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", raw_path,
                    "-ar", "16000", "-ac", "1", "-sample_fmt", "s16",
                    resampled_path,
                ],
                check=True, capture_output=True,
            )
            wav_bytes = Path(resampled_path).read_bytes()

            client = ASRClient(
                api_key=settings.siliconflow_api_key,
                base_url=settings.siliconflow_base_url,
                model=settings.asr_model,
            )
            text = await client.transcribe(wav_bytes, format="wav")
            # ASR 识别结果可能不完全匹配，检查非空即可
            assert isinstance(text, str)
            assert len(text.strip()) > 0, f"ASR returned empty for: {spoken_text}"
        finally:
            Path(raw_path).unlink(missing_ok=True)
            Path(resampled_path).unlink(missing_ok=True)


@skip_no_key
@pytest.mark.integration
class TestRAGEndToEnd:
    @pytest.mark.asyncio
    async def test_rag_query_with_seed_data(self):
        from app.database import init_db, async_session
        from app.services.rag_service import query

        await init_db()

        full_text = ""
        async for token in query("灵山大佛有多高", scenic_area_id="lingshan"):
            full_text += token

        assert len(full_text) > 10, f"RAG returned too short: {full_text!r}"

    @pytest.mark.asyncio
    async def test_rag_fallback_to_general_chat(self):
        from app.database import init_db
        from app.services.rag_service import query

        await init_db()

        full_text = ""
        async for token in query("你好", scenic_area_id="lingshan"):
            full_text += token

        assert len(full_text) > 0, "General chat should return something"
