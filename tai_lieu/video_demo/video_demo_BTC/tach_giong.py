"""Làm sạch bản ghi Ghi_Am_demo.m4a rồi cắt thành từng câu thu_am/S<cảnh>_<câu>.wav.

Mốc cắt lấy từ timestamp từng từ của Whisper (large-v3-turbo) trên bản ghi 13/11.
Chạy: <venv>/bin/python tach_giong.py --ff <ffmpeg>
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 48000

# (mã câu, bắt đầu, kết thúc, [các đoạn bỏ đi bên trong]) - giây trong bản ghi gốc
LINES = [
    ("S1_1", 2.68, 7.28, []),
    ("S1_2", 7.66, 14.88, []),
    ("S1_3", 15.22, 20.16, []),
    ("S1_4", 20.48, 26.02, []),
    ("S2_1", 26.32, 29.52, []),
    ("S2_2", 30.30, 36.06, []),
    ("S2_3", 37.92, 43.78, []),
    ("S2_4", 44.50, 49.72, []),
    ("S3_1", 50.58, 52.70, []),
    ("S3_2", 53.60, 56.98, []),
    ("S3_3", 59.56, 65.66, []),
    ("S4_1", 69.45, 71.95, []),            # bỏ "Tại đó," ở đầu
    ("S4_2", 72.15, 76.68, []),
    ("S4_3", 78.46, 83.18, []),
    ("S5_1", 84.84, 88.20, []),
    ("S5_2", 88.22, 93.98, [(91.62, 92.16)]),  # bỏ chữ "Không" vấp (đã thử nghe lại bằng Whisper)
    ("S6_1", 97.78, 101.76, []),
    ("S6_2", 101.76, 106.40, []),
]

# Chuỗi làm sạch giọng (đo 13/11: -22 LUFS, nền -50 dB, đục 100-500 Hz, thiếu 2-6 kHz, vài đỉnh vỡ)
CHAIN = ",".join([
    "highpass=f=80:p=2",
    "afftdn=nr=16:nf=-50:tn=1",                    # lọc tiếng xì nền, bám theo nền
    "equalizer=f=180:t=q:w=1.0:g=-2",
    "equalizer=f=320:t=q:w=1.2:g=-3.5",            # giảm đục
    "equalizer=f=2800:t=q:w=1.0:g=3.5",            # rõ chữ
    "equalizer=f=5000:t=q:w=1.0:g=4",              # độ sáng
    "highshelf=f=9000:g=2",
    "acompressor=threshold=-22dB:ratio=3:attack=6:release=90:makeup=3",
    "deesser=i=0.35:f=0.55",
    "alimiter=limit=0.89:level=false",
])


def snap(x: np.ndarray, t: float, search: float = 0.12) -> int:
    """Dời điểm cắt về chỗ năng lượng thấp nhất trong ±search giây."""
    c = int(t * SR)
    a, b = max(0, c - int(search * SR)), min(len(x), c + int(search * SR))
    win = int(0.01 * SR)
    e = np.convolve(x[a:b] ** 2, np.ones(win), mode="same")
    return a + int(np.argmin(e))


def fade(y: np.ndarray, ms: float = 12) -> np.ndarray:
    n = min(len(y) // 2, int(ms / 1000 * SR))
    r = np.linspace(0, 1, n)
    y = y.copy()
    y[:n] *= r
    y[-n:] *= r[::-1]
    return y


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ff", required=True)
    ap.add_argument("--src", default=str(HERE / "Ghi_Am_demo.m4a"))
    a = ap.parse_args()
    out_dir = HERE / "thu_am"
    out_dir.mkdir(exist_ok=True)
    clean = out_dir / "_ban_ghi_da_lam_sach.wav"
    subprocess.run([a.ff, "-v", "error", "-y", "-i", a.src, "-af", CHAIN, "-ac", "1", "-ar", str(SR), str(clean)],
                   check=True)
    raw = subprocess.run([a.ff, "-v", "error", "-i", str(clean), "-f", "f32le", "-"], check=True,
                         capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    for key, t0, t1, cuts in LINES:
        a0, a1 = snap(x, t0 - 0.08), snap(x, t1 + 0.12)
        pieces, cur = [], a0
        for c0, c1 in cuts:
            s0, s1 = int(c0 * SR), int(c1 * SR)  # mốc trong câu đã đo tay, không dời
            pieces.append(fade(x[cur:s0]))
            cur = s1
        pieces.append(fade(x[cur:a1]))
        y = np.concatenate([p if i == 0 else np.concatenate([np.zeros(int(0.06 * SR)), p])
                            for i, p in enumerate(pieces)]).astype(np.float32)
        subprocess.run([a.ff, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        str(out_dir / f"{key}.wav")], input=y.tobytes(), check=True)
        print(f"{key}: {len(y) / SR:.2f} s")


if __name__ == "__main__":
    main()
