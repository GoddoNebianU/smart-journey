"""LiteAvatar 渲染微服务（Python 3.10，原版代码直接调用）。

POST /render 接收音频 + avatar_id，返回口型同步 MP4 视频。
模型路径通过环境变量配置（A2M_MODEL_PATH / PARAFORMER_MODEL_PATH）。
"""
import os
import sys
import tempfile
from pathlib import Path

VENDOR_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(VENDOR_DIR))

DATA_DIR = Path(os.environ.get("AVATAR_DATA_DIR", str(VENDOR_DIR.parent.parent / "data"))).resolve()
os.environ.setdefault("A2M_MODEL_PATH", str(DATA_DIR / "avatar_weights" / "model_1.onnx"))
os.environ.setdefault(
    "PARAFORMER_MODEL_PATH",
    str(DATA_DIR / "avatar_weights" / "speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"),
)

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse

_a2m = os.environ.get("A2M_MODEL_PATH", str(DATA_DIR / "avatar_weights" / "model_1.onnx"))
os.environ["A2M_MODEL_PATH"] = str(Path(_a2m).resolve())
_para = os.environ.get("PARAFORMER_MODEL_PATH", str(DATA_DIR / "avatar_weights" / "speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"))
os.environ["PARAFORMER_MODEL_PATH"] = str(Path(_para).resolve())
# funasr_local 的 config 用相对路径（tokens.txt 等），chdir 到 paraformer 模型目录
os.chdir(os.environ["PARAFORMER_MODEL_PATH"])

from lite_avatar import liteAvatar

app = FastAPI(title="LiteAvatar Render Service")
_AVATARS_DIR = DATA_DIR / "avatars"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/render")
async def render(audio: UploadFile = File(...), avatar_id: str = Form(...)):
    audio_bytes = await audio.read()
    data_dir = str(_AVATARS_DIR / avatar_id)
    result_dir = tempfile.mkdtemp()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_audio = tmp.name
    try:
        avatar = liteAvatar(data_dir=data_dir, generate_offline=True)
        avatar.handle(tmp_audio, result_dir)
    finally:
        os.unlink(tmp_audio)
    return FileResponse(Path(result_dir) / "test_demo.mp4", media_type="video/mp4")
