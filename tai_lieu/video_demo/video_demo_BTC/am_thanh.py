"""Âm thanh cho video demo: giọng đọc (thu âm thật hoặc giọng máy tạm), nhạc nền tự tổng hợp, hiệu ứng.

Nhạc nền được tổng hợp bằng numpy nên không vướng bản quyền.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter, sosfilt

SR = 44100
BPM = 100.0
BEAT = 60.0 / BPM


# ---------------------------------------------------------------- đọc / ghi
def load_audio(ff: str, path: Path) -> np.ndarray:
    raw = subprocess.run(
        [ff, "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        check=True, capture_output=True,
    ).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def save_wav(ff: str, path: Path, x: np.ndarray, channels: int = 1) -> None:
    subprocess.run(
        [ff, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(channels), "-i", "-", str(path)],
        input=np.ascontiguousarray(x, dtype=np.float32).tobytes(), check=True,
    )


def trim_silence(x: np.ndarray, thr_db: float = -42.0, pad: float = 0.06) -> np.ndarray:
    win = int(0.02 * SR)
    if len(x) < win:
        return x
    rms = np.sqrt(np.convolve(x**2, np.ones(win) / win, mode="same") + 1e-12)
    loud = np.where(20 * np.log10(rms) > thr_db)[0]
    if len(loud) == 0:
        return x
    a = max(0, loud[0] - int(pad * SR))
    b = min(len(x), loud[-1] + int(pad * SR))
    return x[a:b]


# ---------------------------------------------------------------- giọng
def voice_line(ff: str, rec_dir: Path, cache: Path, key: str, text: str) -> tuple[np.ndarray, str]:
    """Trả về (âm thanh, nguồn). Ưu tiên file thu âm `thu_am/<key>.*`, không có thì dùng giọng máy Linh."""
    for ext in ("wav", "m4a", "mp3", "aac", "aiff", "ogg", "flac"):
        p = rec_dir / f"{key}.{ext}"
        if p.exists():
            return trim_silence(load_audio(ff, p)), "thu âm"
    aiff = cache / f"tts_{key}.aiff"
    stamp = aiff.with_suffix(".txt")
    if not (aiff.exists() and stamp.exists() and stamp.read_text() == text):
        subprocess.run(["say", "-v", "Linh", "-r", "200", "-o", str(aiff), text], check=True)
        aiff.with_suffix(".txt").write_text(text)
    return trim_silence(load_audio(ff, aiff)), "giọng máy tạm"


def polish_voice(x: np.ndarray, recorded: bool = False) -> np.ndarray:
    """Lọc rè thấp, nén nhẹ, chuẩn hoá đỉnh. Bản thu thật đã nén ở tach_giong.py nên chỉ chuẩn hoá."""
    sos = butter(2, 80, "highpass", fs=SR, output="sos")
    y = sosfilt(sos, x)
    peak = np.max(np.abs(y)) + 1e-9
    y = y / peak
    if not recorded:
        y = np.tanh(1.6 * y) / np.tanh(1.6)  # nén mềm
    return (0.9 * y).astype(np.float32)


# ---------------------------------------------------------------- nhạc
def midi(n: float) -> float:
    return 440.0 * 2 ** ((n - 69) / 12)


CHORDS = [  # Am - F - C - G
    [57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62],
]
ROOTS = [45, 41, 48, 43]


def _saw(f: float, t: np.ndarray) -> np.ndarray:
    return 2 * ((t * f) % 1.0) - 1


def _lp(x: np.ndarray, fc: float) -> np.ndarray:
    b, a = butter(2, fc, "lowpass", fs=SR)
    return lfilter(b, a, x)


def music(total: float, sections: list[tuple[float, float, str]]) -> np.ndarray:
    """sections: (bắt đầu, kết thúc, kiểu) với kiểu ∈ intro|groove|break|outro. Trả stereo (N, 2)."""
    n = int(total * SR)
    t = np.arange(n) / SR
    bar = 4 * BEAT
    pad = np.zeros(n)
    bass = np.zeros(n)
    arp = np.zeros(n)
    kick = np.zeros(n)
    hat = np.zeros(n)
    rng = np.random.default_rng(7)

    nbars = int(np.ceil(total / bar)) + 1
    for b in range(nbars):
        t0 = b * bar
        i0, i1 = int(t0 * SR), min(n, int((t0 + bar) * SR))
        if i0 >= n:
            break
        tt = t[i0:i1] - t0
        ch = CHORDS[b % 4]
        env = np.minimum(1, tt / 0.4) * np.minimum(1, (bar - tt) / 0.3 + 0.2)
        for k, note in enumerate(ch):
            for det in (-0.08, 0.08):
                pad[i0:i1] += 0.10 * env * _saw(midi(note + det), t[i0:i1] + k * 0.13)
        # bass: nốt móc đơn
        for e in range(8):
            a = i0 + int(e * BEAT / 2 * SR)
            z = min(i1, a + int(BEAT / 2 * SR))
            if a >= n:
                break
            te = t[a:z] - t[a]
            f = midi(ROOTS[b % 4])
            bass[a:z] += 0.45 * np.exp(-te * 5) * (np.sin(2 * np.pi * f * te) + 0.3 * np.sign(np.sin(2 * np.pi * f * te)))
        # arp: nốt móc kép
        seq = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 24]
        for e in range(16):
            a = i0 + int(e * BEAT / 4 * SR)
            z = min(n, a + int(0.35 * SR))
            if a >= n:
                break
            te = t[a:z] - t[a]
            f = midi(seq[e % 4])
            arp[a:z] += 0.18 * np.exp(-te * 9) * (2 * np.abs(2 * ((te * f) % 1) - 1) - 1)
        # trống
        for e in range(4):
            a = i0 + int(e * BEAT * SR)
            z = min(n, a + int(0.35 * SR))
            if a >= n:
                break
            te = t[a:z] - t[a]
            kick[a:z] += np.sin(2 * np.pi * (45 * te + 80 / 18 * (1 - np.exp(-te * 18)))) * np.exp(-te * 9)
            h = a + int(BEAT / 2 * SR)
            hz = min(n, h + int(0.05 * SR))
            if h < n:
                hat[h:hz] += rng.standard_normal(hz - h) * np.exp(-np.arange(hz - h) / SR * 70)

    pad = _lp(pad, 1800)
    sos = butter(2, 7000, "highpass", fs=SR, output="sos")
    hat = sosfilt(sos, hat)

    # mức từng lớp theo đoạn
    lv = {k: np.zeros(n) for k in ("pad", "bass", "arp", "kick", "hat")}
    table = {
        "intro": dict(pad=0.8, bass=0.0, arp=0.6, kick=0.0, hat=0.3),
        "groove": dict(pad=0.7, bass=0.8, arp=0.7, kick=0.9, hat=0.6),
        "break": dict(pad=0.9, bass=0.4, arp=0.0, kick=0.0, hat=0.0),
        "outro": dict(pad=0.9, bass=0.6, arp=0.8, kick=0.6, hat=0.4),
    }
    for s0, s1, kind in sections:
        a, z = int(s0 * SR), min(n, int(s1 * SR))
        for k in lv:
            lv[k][a:z] = table[kind][k]
    sm = np.ones(int(0.35 * SR)) / int(0.35 * SR)
    for k in lv:
        lv[k] = np.convolve(lv[k], sm, mode="same")

    # nhún theo phách (sidechain giả)
    phase = (t % BEAT) / BEAT
    pump = 1 - 0.45 * np.exp(-phase * 7) * (lv["kick"] > 0.1)
    mono_pad = pad * lv["pad"] * pump
    mono_bass = _lp(bass, 400) * lv["bass"] * pump
    a = arp * lv["arp"]
    left = mono_pad + mono_bass + 0.8 * a + 0.55 * kick * lv["kick"] + 0.12 * hat * lv["hat"]
    a_r = np.concatenate([np.zeros(int(0.012 * SR)), a])[:n]  # lệch nhẹ cho rộng âm trường
    right = mono_pad + mono_bass + 0.8 * a_r + 0.55 * kick * lv["kick"] + 0.12 * hat * lv["hat"]
    st = np.stack([left, right], axis=1)
    fade = np.minimum(1, np.minimum(t / 1.0, (total - t) / 2.5))[:, None]
    st = st * np.clip(fade, 0, 1)
    return (st / (np.max(np.abs(st)) + 1e-9)).astype(np.float32)


# ---------------------------------------------------------------- hiệu ứng
def whoosh(dur: float = 0.55) -> np.ndarray:
    m = int(dur * SR)
    rng = np.random.default_rng(3)
    x = rng.standard_normal(m)
    tt = np.arange(m) / m
    out = np.zeros(m)
    # quét bộ lọc thông dải theo 8 đoạn
    for k in range(8):
        a, z = k * m // 8, (k + 1) * m // 8
        fc = 400 + 5000 * np.sin(np.pi * (k + 0.5) / 8)
        sos = butter(2, [fc * 0.6, fc * 1.4], "bandpass", fs=SR, output="sos")
        out[a:z] = sosfilt(sos, x)[a:z]
    env = np.sin(np.pi * tt) ** 2
    return (0.5 * out * env / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


def impact() -> np.ndarray:
    m = int(1.4 * SR)
    te = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (40 * te + 60 / 6 * (1 - np.exp(-te * 6)))) * np.exp(-te * 3.2)
    rng = np.random.default_rng(5)
    hit = _lp(rng.standard_normal(m), 2500) * np.exp(-te * 25)
    x = boom + 0.4 * hit / (np.max(np.abs(hit)) + 1e-9)
    return (0.9 * x / np.max(np.abs(x))).astype(np.float32)


def pop() -> np.ndarray:
    m = int(0.09 * SR)
    te = np.arange(m) / SR
    return (0.35 * np.sin(2 * np.pi * (900 + 2500 * te) * te) * np.exp(-te * 45)).astype(np.float32)


def place(dst: np.ndarray, src: np.ndarray, at: float, gain: float = 1.0) -> None:
    a = int(at * SR)
    if a >= len(dst):
        return
    z = min(len(dst), a + len(src))
    if dst.ndim == 2:
        dst[a:z] += gain * src[: z - a, None]
    else:
        dst[a:z] += gain * src[: z - a]


def duck_gain(voice: np.ndarray, low: float = 0.42, high: float = 0.8) -> np.ndarray:
    """Hạ nhạc khi có giọng: mức `low` lúc nói, `high` lúc nghỉ, chuyển mượt."""
    win = int(0.05 * SR)
    env = np.sqrt(np.convolve(voice**2, np.ones(win) / win, mode="same"))
    active = (env > 0.02).astype(float)
    hold = np.ones(int(0.5 * SR))
    active = np.minimum(1, np.convolve(active, hold, mode="same"))
    sm = np.ones(int(0.25 * SR)) / int(0.25 * SR)
    active = np.convolve(active, sm, mode="same")
    return high - (high - low) * active
