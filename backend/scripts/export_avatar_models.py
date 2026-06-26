#!/usr/bin/env python3
"""导出 LiteAvatar 模型为 ONNX（Docker builder 阶段运行，需要 torch）。

用法:
    python scripts/export_avatar_models.py <avatar_data_dir> <output_dir>

将 avatar_data_dir 下的 net_encode.pt / net_decode.pt 转为 ONNX。
paraformer_hidden.onnx 的导出见 WASM 仓库的 utils/export_paraformer_hidden_onnx.py。
"""
import sys
from pathlib import Path

import torch

_REF_SIZE = 384


def export_avatar(data_dir: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    enc = torch.jit.load(str(data_dir / "net_encode.pt")).eval()
    torch.onnx.export(
        enc,
        torch.randn(1, 3, _REF_SIZE, _REF_SIZE),
        str(out_dir / "net_encode.onnx"),
        input_names=["input"],
        output_names=["enc_out"],
        opset_version=14,
        do_constant_folding=False,
    )

    dec = torch.jit.load(str(data_dir / "net_decode.pt")).eval()
    skip_shapes = [(3, 384, 384), (16, 192, 192), (32, 96, 96), (64, 48, 48)]
    skips = [torch.randn(1, *s) for s in skip_shapes]
    param = torch.randn(1, 32)
    torch.onnx.export(
        dec,
        (*skips, param),
        str(out_dir / "net_decode.onnx"),
        input_names=["input", "skip1", "skip0", "skip", "params"],
        output_names=["output"],
        opset_version=14,
        do_constant_folding=False,
    )
    print(f"导出完成: {out_dir}/net_encode.onnx, net_decode.onnx")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python export_avatar_models.py <avatar_data_dir> <output_dir>")
        sys.exit(1)
    export_avatar(Path(sys.argv[1]), Path(sys.argv[2]))
