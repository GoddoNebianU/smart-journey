"""LiteAvatar ONNX 推理引擎（纯 onnxruntime，无 torch 依赖）。

用 onnxruntime 重新实现 LiteAvatar 的音频→视频渲染 pipeline：
  音频 → WavFrontend(fbank+LFR+CMVN) → paraformer_hidden → audio2mouth
       → net_encode/net_decode → 嘴部图像 → 合成到背景帧 → MP4

模型文件布局：
  data/avatar_weights/paraformer_hidden.onnx   (全局，paraformer encoder)
  data/avatar_weights/model_1.onnx             (全局，audio2mouth)
  data/avatars/{avatar_id}/net_encode.onnx     (per-avatar 编码器)
  data/avatars/{avatar_id}/net_decode.onnx     (per-avatar 生成器)
  data/avatars/{avatar_id}/{neutral_pose.npy, bg_video.mp4, face_box.txt, ref_frames/}
"""
from __future__ import annotations

import struct
import subprocess
import tempfile
import wave
from io import BytesIO
from pathlib import Path

import cv2
import kaldi_native_fbank as knf
import numpy as np
import onnxruntime as ort
from loguru import logger
from scipy import signal

_FBANK_DIM = 80
_LFR_M = 7
_LFR_N = 6
_LFR_DIM = _FBANK_DIM * _LFR_M  # 560
_PARAFORMER_MAX_FRAMES = 150  # paraformer_hidden.onnx 固定时间维度
_MOUTH_PARAM_DIM = 32
_FPS = 30
_REF_SIZE = 384
_A2M_WINDOW = 30  # audio2mouth 滑窗（1 秒 = 30 帧）
_A2M_FRAG = 6  # 重叠混合区


class WavFrontend:
    """音频前端：fbank + LFR + CMVN（移植自 funasr，无 torch）。"""

    def __init__(self, cmvn_file: str, fs: int = 16000) -> None:
        opts = knf.FbankOptions()
        opts.frame_opts.samp_freq = fs
        opts.frame_opts.dither = 1.0
        opts.frame_opts.window_type = "hamming"
        opts.frame_opts.frame_shift_ms = 10.0
        opts.frame_opts.frame_length_ms = 25.0
        opts.mel_opts.num_bins = _FBANK_DIM
        opts.energy_floor = 0
        opts.frame_opts.snip_edges = True
        self.opts = opts
        self.cmvn = self._load_cmvn(cmvn_file)

    def _load_cmvn(self, cmvn_file: str) -> np.ndarray:
        with open(cmvn_file, encoding="utf-8") as f:
            lines = f.readlines()
        means_list: list[str] = []
        vars_list: list[str] = []
        for i, line in enumerate(lines):
            item = line.split()
            if not item:
                continue
            if item[0] == "<AddShift>":
                nxt = lines[i + 1].split()
                if nxt and nxt[0] == "<LearnRateCoef>":
                    means_list = nxt[3:-1]
            elif item[0] == "<Rescale>":
                nxt = lines[i + 1].split()
                if nxt and nxt[0] == "<LearnRateCoef>":
                    vars_list = nxt[3:-1]
        means = np.array(means_list, dtype=np.float64)
        vars_ = np.array(vars_list, dtype=np.float64)
        return np.array([means, vars_])

    def fbank(self, waveform: np.ndarray) -> np.ndarray:
        waveform = waveform * (1 << 15)
        fbank_fn = knf.OnlineFbank(self.opts)
        fbank_fn.accept_waveform(self.opts.frame_opts.samp_freq, waveform.tolist())
        frames = fbank_fn.num_frames_ready
        mat = np.empty([frames, _FBANK_DIM], dtype=np.float32)
        for i in range(frames):
            mat[i, :] = fbank_fn.get_frame(i)
        return mat

    @staticmethod
    def apply_lfr(inputs: np.ndarray, lfr_m: int, lfr_n: int) -> np.ndarray:
        t = inputs.shape[0]
        t_lfr = int(np.ceil(t / lfr_n))
        left_padding = np.tile(inputs[0], ((lfr_m - 1) // 2, 1))
        padded = np.vstack((left_padding, inputs))
        t_pad = t + (lfr_m - 1) // 2
        outputs: list[np.ndarray] = []
        for i in range(t_lfr):
            if lfr_m <= t_pad - i * lfr_n:
                outputs.append(padded[i * lfr_n : i * lfr_n + lfr_m].reshape(1, -1))
            else:
                num_padding = lfr_m - (t_pad - i * lfr_n)
                frame = padded[i * lfr_n :].reshape(-1)
                for _ in range(num_padding):
                    frame = np.hstack((frame, padded[-1]))
                outputs.append(frame)
        return np.vstack(outputs).astype(np.float32)

    def lfr_cmvn(self, feat: np.ndarray) -> np.ndarray:
        feat = self.apply_lfr(feat, _LFR_M, _LFR_N)
        frame, dim = feat.shape
        means = np.tile(self.cmvn[0:1, :dim], (frame, 1))
        vars_ = np.tile(self.cmvn[1:2, :dim], (frame, 1))
        return ((feat + means) * vars_).astype(np.float32)


def _linear_interpolate(features: np.ndarray, output_len: int) -> np.ndarray:
    """numpy 版线性插值（替代 torch F.interpolate）。"""
    t_in = features.shape[0]
    if t_in == output_len:
        return features
    x_old = np.linspace(0, t_in - 1, t_in)
    x_new = np.linspace(0, t_in - 1, output_len)
    return np.stack(
        [np.interp(x_new, x_old, features[:, d]) for d in range(features.shape[1])], axis=1
    ).astype(np.float32)


def _butter_lowpass_filtfilt(data: np.ndarray, order: int = 4, cutoff: float = 7, fs: int = 30) -> np.ndarray:
    wn = 2 * cutoff / fs
    b, a = signal.butter(order, wn, "lowpass", analog=False)
    return signal.filtfilt(b, a, data, padtype=None, axis=0)


def _to_wav_bytes(audio_bytes: bytes) -> bytes:
    """若输入已是 WAV 则原样返回，否则封装 WAV 头（16kHz/16bit/单声道）。"""
    if audio_bytes[:4] == b"RIFF":
        return audio_bytes
    head = _gene_wav_head(16000, 16, len(audio_bytes) // 2)
    return head + audio_bytes


def _gene_wav_head(sample_rate: int, bits: int, sample_num: int) -> bytes:
    head = b"\x52\x49\x46\x46"
    head += struct.pack("i", sample_num + 36)
    head += b"\x57\x41\x56\x45\x66\x6D\x74\x20\x10\x00\x00\x00\x01\x00\x01\x00"
    head += struct.pack("i", sample_rate)
    head += struct.pack("i", int(sample_rate * bits / 8))
    head += b"\x02\x00"
    head += struct.pack("H", bits)
    head += b"\x64\x61\x74\x61"
    head += struct.pack("i", sample_num)
    return head


class OnnxAvatarEngine:
    """纯 onnxruntime 的 LiteAvatar 推理引擎。"""

    def __init__(self, weights_dir: Path, avatars_dir: Path) -> None:
        self.weights_dir = weights_dir
        self.avatars_dir = avatars_dir
        self._paraformer: ort.InferenceSession | None = None
        self._audio2mouth: ort.InferenceSession | None = None
        self._ref_cache: dict[str, list[list[np.ndarray]]] = {}
        self._w = np.array([1.0], dtype=np.float32)
        self._sp = np.array([2], dtype=np.int64)

    def _ensure_models(self) -> None:
        if self._paraformer is None:
            pf_path = self.weights_dir / "paraformer_hidden.onnx"
            a2m_path = self.weights_dir / "model_1.onnx"
            self._paraformer = ort.InferenceSession(str(pf_path), providers=["CPUExecutionProvider"])
            self._audio2mouth = ort.InferenceSession(str(a2m_path), providers=["CPUExecutionProvider"])

    def _get_avatar_dir(self, avatar_id: str) -> Path:
        d = self.avatars_dir / avatar_id
        if not d.exists():
            raise FileNotFoundError(f"avatar 目录不存在: {d}")
        return d

    def _get_ref_features(self, avatar_dir: Path) -> list[list[np.ndarray]]:
        """预计算所有 ref_frame 的 encoder 特征（缓存）。"""
        key = str(avatar_dir)
        if key in self._ref_cache:
            return self._ref_cache[key]
        enc_session = ort.InferenceSession(
            str(avatar_dir / "net_encode.onnx"), providers=["CPUExecutionProvider"]
        )
        ref_dir = avatar_dir / "ref_frames"
        ref_files = sorted(ref_dir.glob("ref_*.jpg"))
        features: list[list[np.ndarray]] = []
        for rf in ref_files:
            img = cv2.imread(str(rf))[:, :, :3]
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (_REF_SIZE, _REF_SIZE), interpolation=cv2.INTER_LINEAR)
            tensor = _preprocess_ref_image(img).astype(np.float32)
            enc_out = enc_session.run(None, {enc_session.get_inputs()[0].name: tensor})
            features.append([o for o in enc_out])
        self._ref_cache[key] = features
        return features

    def _extract_audio_features(
        self, wav_bytes: bytes, frame_cnt: int, cmvn_file: Path
    ) -> np.ndarray:
        import soundfile as sf

        audio, sr = sf.read(BytesIO(wav_bytes))
        if audio.ndim > 1:
            audio = audio[:, 0]
        frontend = WavFrontend(str(cmvn_file), fs=sr)
        feat = frontend.fbank(audio.astype(np.float32))
        feat = frontend.lfr_cmvn(feat)
        if feat.shape[0] > _PARAFORMER_MAX_FRAMES:
            feat = feat[:_PARAFORMER_MAX_FRAMES]
        elif feat.shape[0] < _PARAFORMER_MAX_FRAMES:
            pad = np.tile(feat[-1:], (_PARAFORMER_MAX_FRAMES - feat.shape[0], 1))
            feat = np.vstack([feat, pad])
        hidden = self._paraformer.run(  # type: ignore[union-attr]
            None, {self._paraformer.get_inputs()[0].name: feat[np.newaxis, :, :]}  # type: ignore[union-attr]
        )[0]
        return _linear_interpolate(hidden[0], frame_cnt)

    def _audio2param(self, au_data: np.ndarray, audio_length_sec: float) -> list[dict[str, float]]:
        ph_data = np.zeros((au_data.shape[0], 2), dtype=np.float32)
        p_list = [str(i) for i in range(_MOUTH_PARAM_DIM)]
        param_res: list[dict[str, float]] = []
        interval = 1.0
        start_time = 0.0
        is_end = False
        while True:
            end_time = start_time + interval
            start = int(start_time * 16000)
            end = start + 16000
            if end_time >= audio_length_sec:
                is_end = True
                end = int(audio_length_sec * 16000)
                start = max(0, end - 16000)
            start_frame = int(start_time * _FPS)
            in_au = au_data[start_frame : start_frame + _A2M_WINDOW][np.newaxis, :].astype(np.float32)
            in_ph = ph_data[start_frame : start_frame + _A2M_WINDOW][np.newaxis, :].astype(np.float32)
            if in_au.shape[1] == 0:
                break
            output = self._audio2mouth.run(  # type: ignore[union-attr]
                ["output"],
                {"input_au": in_au, "input_ph": in_ph, "input_sp": self._sp, "w": self._w},
            )[0]
            tt_range = range(_A2M_WINDOW) if (start_time == 0.0 or is_end) else range(_A2M_FRAG, _A2M_WINDOW)
            for tt in tt_range:
                frame_id = start_frame + tt
                param_frame = {
                    key: round(float(output[0, tt, ii]), 3)
                    for ii, key in enumerate(p_list)
                }
                if frame_id < len(param_res) and start_time != 0.0 and not is_end:
                    scale = min((len(param_res) - frame_id) / _A2M_FRAG, 1.0)
                    for key in param_frame:
                        param_frame[key] = round(
                            (1 - scale) * param_frame[key] + scale * param_res[frame_id][key], 3
                        )
                    param_res[frame_id] = param_frame
                elif frame_id >= len(param_res):
                    param_res.append(param_frame)
            start_time = end_time - (_A2M_FRAG / 10)
            if is_end:
                break
        return _mouth_smooth(param_res)

    def _render_mouth(
        self,
        param_res: list[dict[str, float]],
        ref_features: list[list[np.ndarray]],
        avatar_dir: Path,
    ) -> list[np.ndarray]:
        dec_session = ort.InferenceSession(
            str(avatar_dir / "net_decode.onnx"), providers=["CPUExecutionProvider"]
        )
        input_names = [i.name for i in dec_session.get_inputs()]
        neutral_pose = np.load(avatar_dir / "neutral_pose.npy")
        bg_cap = cv2.VideoCapture(str(avatar_dir / "bg_video.mp4"))
        bg_frames: list[np.ndarray] = []
        while True:
            ret, img = bg_cap.read()
            if not ret:
                break
            bg_frames.append(img)
        bg_cap.release()
        bg_count = min(150, len(bg_frames))
        y1, y2, x1, x2 = (
            int(v) for v in open(avatar_dir / "face_box.txt").readlines()[0].split()
        )
        merge_mask = (np.ones((y2 - y1, x2 - x1, 3)) * 255).astype(np.uint8)
        merge_mask[10:-10, 10:-10, :] *= 0
        merge_mask = cv2.GaussianBlur(merge_mask, (21, 21), 15) / 255

        frames: list[np.ndarray] = []
        for ii, params in enumerate(param_res):
            frame_id = ii % bg_count if int(ii / bg_count) % 2 == 0 else bg_count - 1 - ii % bg_count
            param_arr = np.array(
                [params[str(k)] for k in range(_MOUTH_PARAM_DIM)], dtype=np.float32
            )[np.newaxis, :]
            feeds = {input_names[j]: ref_features[frame_id][j] for j in range(4)}
            feeds[input_names[4]] = param_arr
            mouth = dec_session.run(None, feeds)[0][0]
            mouth = ((mouth / 2 + 0.5).clip(0, 1).transpose(1, 2, 0) * 255).astype(np.uint8)
            mouth = cv2.resize(mouth[:, :, ::-1], (x2 - x1, y2 - y1))
            bg = bg_frames[frame_id].copy()
            bg[y1:y2, x1:x2, :] = mouth * (1 - merge_mask) + bg[y1:y2, x1:x2, :] * merge_mask
            frames.append(bg.astype(np.uint8))
        return frames

    def render_video(self, audio_bytes: bytes, avatar_id: str, output_path: Path) -> None:
        self._ensure_models()
        avatar_dir = self._get_avatar_dir(avatar_id)
        cmvn_file = self.weights_dir / "am.mvn"
        wav_bytes = _to_wav_bytes(audio_bytes)
        with wave.open(BytesIO(wav_bytes)) as wf:
            audio_len_sec = wf.getnframes() / wf.getframerate()
        frame_cnt = int(audio_len_sec * _FPS)
        au_data = self._extract_audio_features(wav_bytes, frame_cnt, cmvn_file)
        param_res = self._audio2param(au_data, audio_len_sec)
        param_res = _apply_silence(param_res, wav_bytes, neutral=np.load(avatar_dir / "neutral_pose.npy"))
        ref_features = self._get_ref_features(avatar_dir)
        frames = self._render_mouth(param_res, ref_features, avatar_dir)
        _frames_to_mp4(frames, output_path, _FPS)
        logger.info(f"视频渲染完成: {len(frames)} 帧 → {output_path}")


def _mouth_smooth(param_res: list[dict[str, float]]) -> list[dict[str, float]]:
    for key in param_res[0]:
        val_list = np.array([p[key] for p in param_res])
        val_list = _butter_lowpass_filtfilt(val_list, order=4, cutoff=10, fs=30)
        for ii, p in enumerate(param_res):
            p[key] = round(float(val_list[ii]), 3)
    return param_res


def _detect_silence(audio: np.ndarray, sr: int = 16000, min_len_ms: int = 500, thresh_db: float = -50):
    frame_len = int(sr * 0.01)
    n_frames = len(audio) // frame_len
    if n_frames == 0:
        return []
    frames = audio[: n_frames * frame_len].reshape(n_frames, frame_len).astype(np.float64)
    rms = np.sqrt(np.mean(frames**2, axis=1))
    thresh = 10 ** (thresh_db / 20)
    is_sil = rms < thresh
    min_frames = min_len_ms // 10
    segments: list[tuple[int, int]] = []
    start = None
    for i, s in enumerate(is_sil):
        if s and start is None:
            start = i
        elif not s and start is not None:
            if i - start >= min_frames:
                segments.append((start * 10, i * 10))
            start = None
    if start is not None and n_frames - start >= min_frames:
        segments.append((start * 10, n_frames * 10))
    return segments


def _apply_silence(
    param_res: list[dict[str, float]], wav_bytes: bytes, neutral: np.ndarray
) -> list[dict[str, float]]:
    import soundfile as sf

    audio, sr = sf.read(BytesIO(wav_bytes))
    if audio.ndim > 1:
        audio = audio[:, 0]
    sil_scale = np.zeros(len(param_res))
    for start_ms, end_ms in _detect_silence(audio.astype(np.float32), sr):
        sf_ = int(start_ms / 1000 * _FPS)
        ef_ = int(end_ms / 1000 * _FPS)
        sil_scale[sf_:ef_] = 1
    sil_scale = np.pad(sil_scale, 2, mode="edge")
    kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
    sil_scale = np.convolve(sil_scale, kernel, "same")[2:-2]
    for ii, p in enumerate(param_res):
        for key in p:
            neu = float(neutral[int(key)])
            p[key] = round(p[key] * (1 - sil_scale[ii]) + neu * sil_scale[ii], 3)
    return param_res


def _frames_to_mp4(frames: list[np.ndarray], output_path: Path, fps: int) -> None:
    h, w = frames[0].shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (w, h))
    for f in frames:
        writer.write(f)
    writer.release()


def _preprocess_ref_image(img: np.ndarray) -> np.ndarray:
    """ref_frame 预处理：/255 + Normalize(0.5) + CHW + batch 维（numpy 实现，无 torchvision）。"""
    t = img.astype(np.float32) / 255.0
    t = (t - 0.5) / 0.5
    return np.transpose(t, (2, 0, 1))[np.newaxis, :, :, :]
