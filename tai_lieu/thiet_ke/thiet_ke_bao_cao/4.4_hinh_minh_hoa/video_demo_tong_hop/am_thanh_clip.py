"""Âm thanh cho clip tổng hợp: giọng đọc edge-tts "vi-VN-NamMinhNeural" +10 % (Hiển chọn 15/11 cho bản chung kết,
cùng công cụ edge-tts dự án Bosch đã dùng) và nhạc nền ambient tự tổng hợp bằng numpy.

Giọng: edge-tts là dịch vụ online của Microsoft; chỉ gửi lời thoại (nội dung dự án công khai), không gửi thông tin cá
nhân. Cache theo (giọng, tốc độ, câu) nên dựng lại không gọi mạng nếu lời không đổi. Đây là giọng máy, không giả giọng
người thật.

Nhạc: pad hợp âm chậm (Am – F – C – G, mỗi hợp âm 6 s) bằng sóng sine + tam giác lệch nhẹ, lọc thông thấp,
thêm vài nốt chuông thưa. Không dùng mẫu âm thanh hay bản nhạc nào bên ngoài, nên không vướng bản quyền.
"""
from __future__ import annotations

import hashlib
import re
import time
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100
TTS_VOICE = "vi-VN-NamMinhNeural"
TTS_RATE = "+10%"       # Linh 195 từ/phút bị chê chậm; +10 % nhanh hơn Linh ~9 % ở câu mẫu
TTS_NAME = f"edge-tts {TTS_VOICE} ({TTS_RATE})"
# Phiên âm từ tiếng Anh / viết tắt cho giọng tiếng Việt (Hiển chọn bộ "B" 16/11; ROI đọc như chữ "roi").
# Chỉ áp vào câu gửi TTS; phụ đề vẫn viết đúng chữ. J1–J5 giữ nguyên (giọng đọc "Di một"... là hợp).
PHAT_AM = [("Raspberry Pi", "Rát bơ ri Pai"), ("EdgeFlow", "ét phờ lâu"), ("YOLO", "dô lô"), ("MQTT", "em kiu ti ti"),
           ("ESP32", "e ét pê ba hai"), ("WiFi", "quai phai"), ("ROI", "roi"), ("AI", "ây ai")]


def phat_am(text: str) -> str:
    for word, spoken in PHAT_AM:
        text = re.sub(rf"(?<![A-Za-z0-9]){re.escape(word)}(?![A-Za-z0-9])", spoken, text)
    return text


def load_audio(ff: str, path: Path) -> np.ndarray:
    raw = subprocess.run([ff, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def save_wav(ff: str, path: Path, x: np.ndarray, channels: int = 1) -> None:
    subprocess.run([ff, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(channels), "-i", "-",
                    str(path)], input=np.ascontiguousarray(x, dtype=np.float32).tobytes(), check=True)


def trim_silence(x: np.ndarray, thr_db: float = -42.0, pad: float = 0.05) -> np.ndarray:
    win = int(0.02 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same") + 1e-12)
    loud = np.where(20 * np.log10(rms) > thr_db)[0]
    if len(loud) == 0:
        return x
    return x[max(0, loud[0] - int(pad * SR)): min(len(x), loud[-1] + int(pad * SR))]


def _edge_tts(text: str, out: Path, tries: int = 8) -> None:
    """Gọi CLI edge-tts (qua uvx); dịch vụ đôi khi trả NoAudioReceived nên thử lại vài lần."""
    for k in range(tries):
        out.unlink(missing_ok=True)
        r = subprocess.run(["uvx", "-q", "edge-tts", "--voice", TTS_VOICE, f"--rate={TTS_RATE}", "--text", text,
                            "--write-media", str(out)], capture_output=True, text=True)
        if r.returncode == 0 and out.exists() and out.stat().st_size > 1000:
            return
        time.sleep(2 + 2 * k)
    raise RuntimeError(f"edge-tts lỗi sau {tries} lần: {r.stderr.strip()[-300:]}")


def tts(ff: str, cache: Path, key: str, text: str) -> np.ndarray:
    """Câu đọc bằng giọng edge-tts, có cache theo (giọng, tốc độ, nội dung câu)."""
    cache.mkdir(parents=True, exist_ok=True)
    spoken = phat_am(text)
    tag = hashlib.sha1(f"{TTS_VOICE}|{TTS_RATE}|{spoken}".encode()).hexdigest()[:10]
    mp3 = cache / f"{key}_{tag}.mp3"
    if not mp3.exists():
        _edge_tts(spoken, mp3)
    x = trim_silence(load_audio(ff, mp3))
    x = sosfilt(butter(2, 90, "highpass", fs=SR, output="sos"), x)
    return (0.85 * x / (np.max(np.abs(x)) + 1e-9)).astype(np.float32)


def _midi(n: float) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


CHORDS = [[57, 60, 64, 69], [53, 57, 60, 65], [55, 60, 64, 67], [55, 59, 62, 67]]   # Am F C G
CHORD_S = 6.0


def music(total: float) -> np.ndarray:
    """Pad ambient stereo (N, 2), đỉnh chuẩn hoá 1.0; mức nghe được chỉnh ở mix()."""
    n = int(total * SR)
    t = np.arange(n) / SR
    left, right = np.zeros(n), np.zeros(n)
    for b in range(int(np.ceil(total / CHORD_S)) + 1):
        a0 = int(b * CHORD_S * SR)
        a1 = min(n, int((b + 1) * CHORD_S * SR + 2.0 * SR))       # chồng 2 s sang hợp âm sau cho liền
        if a0 >= n:
            break
        tt = t[a0:a1] - t[a0]
        env = np.minimum(1.0, tt / 2.2) * np.clip((CHORD_S + 2.0 - tt) / 2.0, 0, 1)
        for k, note in enumerate(CHORDS[b % 4]):
            f = _midi(note - 12 if k == 0 else note)
            for det, side in ((-0.06, 0), (0.06, 1)):
                ff = f * 2 ** (det / 12)
                tri = 2 * np.abs(2 * ((tt * ff + 0.17 * k) % 1) - 1) - 1
                v = env * (0.6 * np.sin(2 * np.pi * ff * tt) + 0.25 * tri) * (0.9 if k == 0 else 0.55)
                (left if side == 0 else right)[a0:a1] += v
    rng = np.random.default_rng(31)
    for k in range(int(total / 3.0)):                             # chuông thưa, nhẹ
        at = k * 3.0 + rng.uniform(0.2, 1.4)
        a = int(at * SR)
        z = min(n, a + int(2.5 * SR))
        if a >= n:
            break
        te = t[a:z] - t[a]
        note = CHORDS[int(at // CHORD_S) % 4][rng.integers(1, 4)] + 12
        bell = 0.18 * np.exp(-te * 2.2) * np.sin(2 * np.pi * _midi(note) * te)
        left[a:z] += bell * (0.7 if k % 2 else 1.0)
        right[a:z] += bell * (1.0 if k % 2 else 0.7)
    sos = butter(2, 2200, "lowpass", fs=SR, output="sos")
    st = np.stack([sosfilt(sos, left), sosfilt(sos, right)], axis=1)
    edge = np.clip(np.minimum(t / 2.0, (total - t) / 3.0), 0, 1)[:, None]
    st *= edge
    return (st / (np.max(np.abs(st)) + 1e-9)).astype(np.float32)


def duck(voice: np.ndarray, low: float, high: float) -> np.ndarray:
    win = int(0.05 * SR)
    env = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode="same"))
    act = np.minimum(1, np.convolve((env > 0.02).astype(float), np.ones(int(0.6 * SR)), mode="same"))
    act = np.convolve(act, np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    return high - (high - low) * act


def mix(voice: np.ndarray, total: float, music_gain: float = 0.16) -> tuple[np.ndarray, np.ndarray]:
    """(bản trộn stereo, nhạc đã hạ mức) — nhạc nhỏ hơn hẳn giọng, hạ thêm khi đang đọc."""
    m = music(total) * music_gain
    voice = np.pad(voice, (0, max(0, len(m) - len(voice))))[: len(m)]   # làm tròn số khung làm lệch vài mẫu
    g = duck(voice, 0.55, 1.0)[:, None]
    m = m * g
    out = m + voice[:, None] * 0.9
    peak = np.max(np.abs(out))
    if peak > 0.98:
        out = out * (0.98 / peak)
    return out.astype(np.float32), m.astype(np.float32)
