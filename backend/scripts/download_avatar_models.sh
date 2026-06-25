#!/bin/bash
# 下载并准备 LiteAvatar ONNX 模型文件（首次部署运行，需网络 + 临时 torch 环境）。
#
# 产出：
#   data/avatar_weights/paraformer_hidden.onnx  (paraformer encoder, 全局)
#   data/avatar_weights/model_1.onnx            (audio2mouth, 全局)
#   data/avatar_weights/am.mvn                   (CMVN 统计量, 全局)
#   data/avatars/{avatar_id}/net_encode.onnx    (per-avatar)
#   data/avatars/{avatar_id}/net_decode.onnx    (per-avatar)
#   data/avatars/{avatar_id}/{neutral_pose.npy, bg_video.mp4, face_box.txt, ref_frames/}
#
# 用法: bash scripts/download_avatar_models.sh [data_dir]
set -euo pipefail

DATA_DIR="${1:-data}"
WEIGHTS_DIR="$DATA_DIR/avatar_weights"
AVATARS_DIR="$DATA_DIR/avatars"
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

mkdir -p "$WEIGHTS_DIR" "$AVATARS_DIR"

echo "=== [1/4] 下载 model_1.onnx（audio2mouth，ModelScope LiteAvatarGallery）==="
uv run --with modelscope python -c "
from modelscope import snapshot_download
p = snapshot_download('HumanAIGC-Engineering/LiteAvatarGallery', allow_patterns=['lite_avatar_weights/model_1.onnx'])
import shutil; shutil.copy(f'{p}/lite_avatar_weights/model_1.onnx', '$WEIGHTS_DIR/model_1.onnx')
print('model_1.onnx 已下载')
"

echo "=== [2/4] 导出 paraformer_hidden.onnx（clone WASM 仓库用其 export 脚本）==="
git clone --depth 1 https://github.com/fusheng-ji/lite-avatar-WASM.git "$TMP_DIR/wasm"
uv run --with torch --with funasr --with kaldi-native-fbank --with soundfile --with numpy \
    bash -c "cd '$TMP_DIR/wasm' && \
    uv run --with modelscope python -c \"from modelscope import snapshot_download; snapshot_download('iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch', local_dir='./weights/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch')\" && \
    python utils/export_paraformer_hidden_onnx.py"
cp "$TMP_DIR/wasm/weights/paraformer_hidden.onnx" "$WEIGHTS_DIR/"
cp "$TMP_DIR/wasm/weights/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch/am.mvn" "$WEIGHTS_DIR/"
echo "paraformer_hidden.onnx + am.mvn 已导出"

echo "=== [3/4] 下载 avatar 数据 + 导出 net_encode/decode.onnx ===="
# 每个 avatar 从 LiteAvatarGallery 下载（含 .pt），再用 export_avatar_models.py 转 onnx
# 示例：下载 female-guide 形象
uv run --with modelscope python -c "
from modelscope import snapshot_download
import shutil, os
p = snapshot_download('HumanAIGC-Engineering/LiteAvatarGallery', allow_patterns=['female-guide/*'])
dst = '$AVATARS_DIR/female-guide'
os.makedirs(dst, exist_ok=True)
for f in os.listdir(f'{p}/female-guide'):
    shutil.copy(f'{p}/female-guide/{f}', dst)
print('female-guide avatar 数据已下载')
"

# .pt → .onnx（需要临时 torch）
for avatar_dir in "$AVATARS_DIR"/*/; do
    if [ -f "${avatar_dir}net_encode.pt" ] && [ ! -f "${avatar_dir}net_encode.onnx" ]; then
        echo "导出 ${avatar_dir}net_encode/decode.onnx ..."
        uv run --with torch python scripts/export_avatar_models.py "${avatar_dir}" "${avatar_dir}"
    fi
done

echo "=== [4/4] 完成 ==="
echo "模型文件位置："
echo "  全局权重: $WEIGHTS_DIR/"
echo "  形象数据: $AVATARS_DIR/"
ls -la "$WEIGHTS_DIR/"
ls -la "$AVATARS_DIR/"
