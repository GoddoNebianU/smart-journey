#!/bin/bash
# 下载并准备 LiteAvatar 模型文件（首次部署运行，需网络）。
#
# 关键：config.yaml/tokens.txt/lm/ 必须用 HumanAIGC 原版仓库预置的版本
# （和 funasr_local 0.4.4 兼容），不能用 iic modelscope 最新 paraformer 的 config。
#
# 产出：
#   data/avatar_weights/paraformer_hidden...（原版 config + model.pb + am.mvn + tokens.txt + lm/）
#   data/avatar_weights/model_1.onnx
#   data/avatars/sample/（avatar 数据）
set -euo pipefail

export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
DATA_DIR="${1:-data}"
WEIGHTS_DIR="$DATA_DIR/avatar_weights"
AVATARS_DIR="$DATA_DIR/avatars"
PARA_DIR="$WEIGHTS_DIR/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$WEIGHTS_DIR" "$AVATARS_DIR"

echo "=== [1/3] 原版 config（HumanAIGC 仓库预置，兼容 funasr_local 0.4.4）==="
git clone --depth 1 https://github.com/HumanAIGC/lite-avatar.git "$TMP/la"
cp -r "$TMP/la/weights/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch" "$WEIGHTS_DIR/"
echo "✅ 原版 config.yaml + tokens.txt + am.mvn + lm/ + seg_dict 已就位"

echo "=== [2/3] 下载 model.pb + lm.pb + model_1.onnx（ModelScope LiteAvatarGallery）==="
uv run --with modelscope python -c "
from modelscope import snapshot_download
import shutil, os
p = snapshot_download('HumanAIGC-Engineering/LiteAvatarGallery', allow_patterns=['lite_avatar_weights/*'])
src = f'{p}/lite_avatar_weights'
shutil.copy(f'{src}/model.pb', '$PARA_DIR/model.pb')
os.makedirs('$PARA_DIR/lm', exist_ok=True)
shutil.copy(f'{src}/lm.pb', '$PARA_DIR/lm/lm.pb')
shutil.copy(f'{src}/model_1.onnx', '$WEIGHTS_DIR/model_1.onnx')
print('✅ model.pb + lm.pb + model_1.onnx 已下载')
"

echo "=== [3/3] avatar 数据（sample_data.zip 解压）==="
if [ -f "$TMP/la/data/sample_data.zip" ]; then
    unzip -o "$TMP/la/data/sample_data.zip" -d "$AVATARS_DIR/" >/dev/null
    for d in "$AVATARS_DIR"/*/; do
        if [ -f "${d}net_encode.pt" ]; then
            mv "$d" "$AVATARS_DIR/female-guide" 2>/dev/null
        fi
    done
    echo "✅ avatar 数据 → $AVATARS_DIR/female-guide/"
else
    echo "⚠️ sample_data.zip 不在仓库，请手动获取 avatar 数据放入 $AVATARS_DIR/"
fi

echo "=== 完成 ==="
echo "全局权重:" && ls "$WEIGHTS_DIR/"
echo "paraformer:" && ls "$PARA_DIR/"
echo "avatars:" && ls "$AVATARS_DIR/"
