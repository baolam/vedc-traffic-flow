"""Dựng video demo EdgeFlow AI (dọc 1080x1920, 30 fps) từ kich_ban.py.

Chạy:  <venv>/bin/python build_video.py --ff <đường dẫn ffmpeg> [--work <thư mục tạm>] [--only S2]
Giọng: đặt file thu âm ở thu_am/S1_1.m4a, S1_2.m4a ... (cảnh_câu). Thiếu câu nào thì dùng giọng máy tạm.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

import am_thanh as au
import do_hoa as gfx
from kich_ban import SCENES

HERE = Path(__file__).resolve().parent
FPS = 30
W, H = 1080, 1920
WIDE_Y = 640          # mép trên khung video 16:9
WIDE_H = 608
LEAD, GAP, TAIL = 0.35, 0.28, 0.55
GRADE = "eq=contrast=1.08:saturation=1.28:brightness=0.03:gamma=1.06,unsharp=5:5:0.55,vignette=PI/7"


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"Lỗi ffmpeg:\n{' '.join(cmd)}\n{r.stderr[-2500:]}")


def src_path(p: str) -> Path:
    return (HERE / p).resolve()


# ---------------------------------------------------------------- thời gian
def plan_scene(sc: dict, voices: list[np.ndarray]) -> dict:
    starts, t = [], LEAD
    for v in voices:
        starts.append(t)
        t += len(v) / au.SR + GAP
    dur = t - GAP + TAIL
    if sc.get("end_card"):
        dur += sc["end_card"]["hold"]
    return dict(starts=starts, ends=[s + len(v) / au.SR for s, v in zip(starts, voices)], dur=dur)


def shot_durations(shots: list[dict], total: float) -> list[int]:
    """Số khung mỗi shot, tổng đúng bằng round(total*FPS)."""
    n = round(total * FPS)
    ws = np.array([s["w"] for s in shots], dtype=float)
    frames = np.floor(ws / ws.sum() * n).astype(int)
    frames[-1] += n - frames.sum()
    return frames.tolist()


# ---------------------------------------------------------------- video từng shot
def render_shot(ff: str, shot: dict, frames: int, out: Path, work: Path) -> None:
    dur = frames / FPS
    window = shot["t1"] - shot["t0"]
    if shot.get("fit"):
        speed = min(2.5, window / dur)
    else:
        speed = min(1.0, max(0.5, window / dur))
    need = dur * speed + 0.2
    z0, z1 = shot.get("zoom", (1.0, 1.0))
    cx, cy = shot.get("cx", 0.5), shot.get("cy", 0.5)
    zexpr = f"({z0}+({z1}-{z0})*min(t/{dur:.3f}\\,1))"
    pre = f"setpts=(PTS-STARTPTS)/{speed:.4f}"

    stab = ""
    if shot.get("stab"):
        trf = work / f"{out.stem}.trf"
        run([ff, "-v", "error", "-y", "-ss", f"{shot['t0']}", "-t", f"{need:.3f}", "-i", str(src_path(shot["src"])),
             "-vf", f"vidstabdetect=shakiness=7:accuracy=15:result={trf}", "-f", "null", "-"])
        stab = f"vidstabtransform=input={trf}:smoothing=22:zoom=6:optzoom=0:interpol=bicubic,"

    if shot.get("wide"):
        fc = (
            f"[0:v]{stab}framerate=fps={FPS},{pre},split[a][b];"
            f"[a]scale=-2:{H},crop={W}:{H},boxblur=28:3,eq=brightness=-0.18:saturation=1.2[bg];"
            f"[b]scale=w='trunc({W}*{zexpr}/2)*2':h=-2:eval=frame:flags=bicubic,"
            f"crop={W}:{WIDE_H}:x='(iw-{W})*{cx}':y='(ih-{WIDE_H})*{cy}',"
            f"eq=contrast=1.05:saturation=1.15,drawbox=x=0:y=0:w=iw:h=ih:color=white@0.55:t=3[fg];"
            f"[bg][fg]overlay=0:{WIDE_Y},fps={FPS},format=yuv420p[v]"
        )
    else:
        fc = (
            f"[0:v]{stab}{pre},fps={FPS},"
            f"scale=w='trunc({W}*{zexpr}/2)*2':h=-2:eval=frame:flags=lanczos,"
            f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*{cy}',{GRADE},format=yuv420p[v]"
        )
    run([ff, "-v", "error", "-y", "-ss", f"{shot['t0']}", "-t", f"{need:.3f}", "-i", str(src_path(shot["src"])),
         "-filter_complex", fc, "-map", "[v]", "-frames:v", str(frames), "-an",
         "-c:v", "libx264", "-preset", "fast", "-crf", "16", str(out)])


# ---------------------------------------------------------------- phủ đồ họa cho cảnh
def overlays_for(sc: dict, timing: dict, work: Path, shot_frames: list[int]) -> list[tuple[Path, float, float]]:
    """Trả về [(png, bắt đầu, kết thúc)] theo giây trong cảnh."""
    sid = sc["id"]
    dur = timing["dur"]
    items: list[tuple[Path, float, float]] = []
    shade = work / "shade.png"
    if not shade.exists():
        gfx.bottom_shade(shade)
    items.append((shade, 0, dur))
    if sc.get("chip"):
        p = work / f"{sid}_chip.png"
        gfx.chip(sc["chip"], sc["chip_color"], p)
        items.append((p, 0.15, dur))
    for i, (line, s, e) in enumerate(zip(sc["lines"], timing["starts"], timing["ends"])):
        p = work / f"{sid}_sub{i}.png"
        gfx.subtitle(line["text"], p)
        nxt = timing["starts"][i + 1] - 0.05 if i + 1 < len(sc["lines"]) else e + 0.35
        items.append((p, s - 0.05, nxt))
    for j, (a, b, text, x, y) in enumerate(sc.get("labels", [])):
        p = work / f"{sid}_lab{j}.png"
        gfx.label(text, x, y, p)
        items.append((p, a, b))
    # nhãn cho shot 16:9
    t = 0.0
    for k, (shot, fr) in enumerate(zip(sc["shots"], shot_frames)):
        if shot.get("label"):
            p = work / f"{sid}_wl{k}.png"
            gfx.wide_caption(shot["label"], p, y=WIDE_Y + WIDE_H + 22)
            items.append((p, t + 0.1, t + fr / FPS - 0.05))
        t += fr / FPS
    if sc.get("title_card"):
        tc = sc["title_card"]
        p = work / f"{sid}_title.png"
        gfx.title_card(tc["big"], tc["small"], p)
        a = timing["starts"][2]
        items.append((p, a, a + tc["dur"]))
    if sc.get("flow"):
        steps = ["Video", "YOLO · Pi", "MQTT", "ESP32"]
        a, b = timing["starts"][1], timing["ends"][3]
        marks = [a, a + 1.6, timing["starts"][2], timing["starts"][3]]
        for k in range(4):
            p = work / f"{sid}_flow{k}.png"
            gfx.flow_step(steps, k + 1, p)
            items.append((p, marks[k], marks[k + 1] if k < 3 else b + 0.3))
    if sc.get("end_card"):
        ec = sc["end_card"]
        p = work / f"{sid}_end.png"
        gfx.title_card(ec["big"], ec["small"], p, y=760)
        items.append((p, timing["ends"][-1] - 1.2, dur + 1))
    return items


def compose_scene(ff: str, base: Path, items: list[tuple[Path, float, float]], dur: float, out: Path,
                  flash: bool) -> None:
    args = [ff, "-v", "error", "-y", "-i", str(base)]
    fc, last = [], "[0:v]"
    for i, (png, a, b) in enumerate(items):
        a = max(0.0, a)
        b = min(dur, b)
        length = max(0.1, b - a)
        args += ["-loop", "1", "-t", f"{length:.3f}", "-i", str(png)]
        fd = min(0.18, length / 3)
        fc.append(
            f"[{i + 1}:v]format=rgba,fade=t=in:st=0:d={fd:.2f}:alpha=1,"
            f"fade=t=out:st={length - fd:.3f}:d={fd:.2f}:alpha=1,setpts=PTS+{a:.3f}/TB[o{i}]"
        )
        fc.append(f"{last}[o{i}]overlay=0:0:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[v{i}]")
        last = f"[v{i}]"
    post = "fade=t=in:st=0:d=0.22:color=white," if flash else "fade=t=in:st=0:d=0.5,"
    fc.append(f"{last}{post}format=yuv420p[v]")
    args += ["-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{dur:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS), str(out)]
    run(args)


# ---------------------------------------------------------------- âm thanh tổng
def build_audio(ff: str, scenes: list[dict], plans: list[dict], voices: list[list[np.ndarray]], out: Path) -> None:
    total = sum(p["dur"] for p in plans)
    n = int(total * au.SR) + au.SR
    voice = np.zeros(n, dtype=np.float32)
    sfx = np.zeros(n, dtype=np.float32)
    sections = []
    t0 = 0.0
    for k, (sc, p, vs) in enumerate(zip(scenes, plans, voices)):
        for s, v in zip(p["starts"], vs):
            au.place(voice, v, t0 + s)
        if k > 0:
            au.place(sfx, au.whoosh(), t0 - 0.3, 0.55)
        if sc.get("chip"):
            au.place(sfx, au.pop(), t0 + 0.15, 0.6)
        if "impact_line" in sc:
            au.place(sfx, au.impact(), t0 + p["starts"][sc["impact_line"]] - 0.1, 0.8)
        sections.append((t0, t0 + p["dur"], sc["music"]))
        t0 += p["dur"]
    mus = au.music(total + 1, sections)[:n]
    gain = au.duck_gain(voice)[: len(mus)]
    mus = mus * (0.50 * gain)[:, None]
    mix = mus + (voice + sfx)[: len(mus), None]
    mix = mix[: int(total * au.SR)]
    raw = out.with_suffix(".raw.wav")
    au.save_wav(ff, raw, mix, channels=2)
    run([ff, "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000",
         str(out)])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ff", required=True)
    ap.add_argument("--work", default=str(HERE / "_tam"))
    ap.add_argument("--out", default=str(HERE / "EdgeFlowAI_demo_31uF.mp4"))
    ap.add_argument("--only", default="", help="chỉ dựng lại các cảnh này (vd S2,S3), cảnh khác dùng bản cũ")
    a = ap.parse_args()
    ff = a.ff
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    rec = HERE / "thu_am"
    rec.mkdir(exist_ok=True)
    only = set(filter(None, a.only.split(",")))

    voices, plans, report = [], [], []
    for sc in SCENES:
        vs = []
        for i, line in enumerate(sc["lines"]):
            key = f"{sc['id']}_{i + 1}"
            spoken = line.get("say", line["text"].replace("*", ""))
            v, origin = au.voice_line(ff, rec, work, key, spoken)
            vs.append(au.polish_voice(v, recorded=origin == "thu âm"))
            report.append(f"{key}: {len(v) / au.SR:5.2f} s  ({origin})")
        voices.append(vs)
        plans.append(plan_scene(sc, vs))

    parts = []
    for sc, p in zip(SCENES, plans):
        sid = sc["id"]
        final = work / f"{sid}_final.mp4"
        frames = shot_durations(sc["shots"], p["dur"])
        if not only or sid in only or not final.exists():
            shot_files = []
            for k, (shot, fr) in enumerate(zip(sc["shots"], frames)):
                f = work / f"{sid}_shot{k}.mp4"
                render_shot(ff, shot, fr, f, work)
                shot_files.append(f)
            lst = work / f"{sid}_list.txt"
            lst.write_text("".join(f"file '{f}'\n" for f in shot_files))
            base = work / f"{sid}_base.mp4"
            run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(base)])
            items = overlays_for(sc, p, work, frames)
            compose_scene(ff, base, items, p["dur"], final, flash=sid != SCENES[0]["id"])
            print(f"  {sid}: {p['dur']:.1f} s")
        parts.append(final)

    lst = work / "all.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in parts))
    vid = work / "video_only.mp4"
    run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(vid)])
    aud = work / "mix.wav"
    build_audio(ff, SCENES, plans, voices, aud)
    run([ff, "-v", "error", "-y", "-i", str(vid), "-i", str(aud), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out])
    total = sum(p["dur"] for p in plans)
    (work / "timing.json").write_text(json.dumps(
        [dict(id=sc["id"], dur=p["dur"], starts=p["starts"]) for sc, p in zip(SCENES, plans)], indent=1))
    print("\n".join(report))
    print(f"Tổng: {total:.1f} s -> {a.out}")


if __name__ == "__main__":
    main()
