"""Dựng clip demo tổng hợp EdgeFlow AI 5 nút (1920 × 1080, 30 fps, H.264 + AAC).

  FF=$(uv run -q --with imageio-ffmpeg python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
  ~/.cache/edgeflow-venv/bin/python dung_clip.py --ff $FF --repo <vedc-traffic-flow> --cache <thư mục tạm> \
      [--preview]          # chỉ xuất 2 ảnh mỗi cảnh vào <cache>/preview để duyệt, không dựng video

Cảnh sa bàn: khung HUD của ../video_demo/hud_video_5nut.py (YOLO thật trên từng khung, hộp đèn vẽ minh họa) được
dựng trước ở 10 fps vào <cache>/hud, rồi giữ mỗi khung 3 lần ra 30 fps; phóng, khung nhấn và phụ đề vẽ ở 30 fps.
Lời thoại, đoạn cắt, chú thích: kich_ban_clip.py. Thẻ và phụ đề: do_hoa_clip.py. Âm thanh: am_thanh_clip.py.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import zlib
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "video_demo"))
import am_thanh_clip as A  # noqa: E402
import do_hoa_clip as G  # noqa: E402
import hud_video_5nut as HUD  # noqa: E402
from kich_ban_clip import MODEL, MODEL_CLASSES, MODEL_IMGSZ, ROOT, SCENES, SOURCES  # noqa: E402

FPS, SRC_FPS = 30, 10
LINE_GAP, LEAD_IN = 0.45, 0.6
ROIS_PATH = ROOT / "video_demo_5nut/rois_video_5nut.json"
OUT_DIR = HERE


# ---------------------------------------------------------------- HUD: chỉnh cho clip (không sửa file gốc)
def _bottom_pipeline_only(d, sc, t, on, footnote):
    y0 = HUD.VID_Y + 720 + 16
    n, bw, gap = len(HUD.PIPELINE), 268, 46
    x0 = (HUD.OUT_W - (n * bw + (n - 1) * gap)) / 2
    pulse = any(0 <= t - e["t"] < 1.6 for e in sc["events"] if "chuyển sang" in e["text"])
    for i, name in enumerate(HUD.PIPELINE):
        hot = on and pulse and i >= 3
        fill = (242, 170, 40) if hot else (47, 110, 190)
        bx = x0 + i * (bw + gap)
        d.rounded_rectangle((bx, y0, bx + bw, y0 + 40), radius=10, fill=fill)
        d.text((bx + bw / 2, y0 + 20), name, font=HUD.f(17, True), fill=HUD.WHITE, anchor="mm")
        if i < n - 1:
            d.text((bx + bw + gap / 2, y0 + 20), "›", font=HUD.f(30, True), fill=HUD.WHITE, anchor="mm")


_orig_card = HUD.draw_node_card
_orig_active = HUD.active_su_co


def _card_with_offline(d, box, node, st, counts, starve):
    _orig_card(d, box, node, st, counts, starve)
    off, khan = st.get("offline"), st.get("safe_stop")
    if not off and not khan:
        return
    x0, y0, x1, y1 = box
    if khan:
        text, col = (("NÚT KHẨN · nháy vàng", (200, 60, 30)) if khan == "nhay_vang"
                     else ("NHẢ NÚT · vàng › đỏ › xanh", (215, 120, 20)))
    else:
        text, col = (("MẤT KẾT NỐI · giữ pha", (200, 60, 30)) if off == "mat_lenh"
                     else ("DỰ PHÒNG 15 s/pha", (215, 120, 20)))
    d.rounded_rectangle((x0 + 150, y0 + 8, x1 - 120, y0 + 44), radius=10, fill=col)
    d.text(((x0 + 150 + x1 - 120) / 2, y0 + 26), text, font=HUD.f(18, True), fill=HUD.WHITE, anchor="mm")


HUD.draw_bottom = _bottom_pipeline_only
HUD.draw_node_card = _card_with_offline
HUD.active_su_co = lambda sc, t: [e for e in _orig_active(sc, t) if e["loai"] not in ("mat_mang", "nut_khan")]


# ---------------------------------------------------------------- dòng thời gian
def build_timeline(ff: str, cache: Path) -> tuple[list[dict], np.ndarray, float]:
    voices = {}
    for sc in SCENES:
        for key, _sub, say in sc["lines"]:
            voices[key] = A.tts(ff, cache / "tts", key, say)
    t0, plan = 0.0, []
    for sc in SCENES:
        lines, t = [], LEAD_IN
        for key, sub, say in sc["lines"]:
            t = max(t, sc.get("line_at", {}).get(key, t))
            dur = len(voices[key]) / A.SR
            lines.append({"key": key, "sub": sub, "say": say, "t0": t, "t1": t + dur})
            t += dur + LINE_GAP
        need = lines[-1]["t1"] + 0.9
        segs = [list(s) for s in sc.get("segs", [])]
        seg_total = sum((b - a) / sp for _, a, b, sp in segs)
        dur = max(sc.get("min_s", 0.0), seg_total, need)
        if segs and dur > seg_total:
            segs[-1][2] += (dur - seg_total) * segs[-1][3]
        plan.append({**sc, "start": t0, "dur": dur, "lines_t": lines, "segs_t": segs})
        t0 += dur
    total = t0
    voice = np.zeros(int(total * A.SR) + A.SR, np.float32)
    for p in plan:
        for ln in p["lines_t"]:
            v = voices[ln["key"]]
            a = int((p["start"] + ln["t0"]) * A.SR)
            voice[a:a + len(v)] += v
    return plan, voice[: int(total * A.SR)], total


def seg_at(p: dict, ts: float) -> tuple[str, float]:
    """(nguồn, giây trong nguồn) ở giây ts của cảnh."""
    acc = 0.0
    for name, a, b, sp in p["segs_t"]:
        d = (b - a) / sp
        if ts < acc + d or (name, a, b, sp) == tuple(p["segs_t"][-1]):
            return name, a + (ts - acc) * sp
        acc += d
    raise ValueError


# ---------------------------------------------------------------- dựng trước khung HUD (10 fps)
class HudCache:
    def __init__(self, cache: Path, repo: str, model: str):
        self.dir = cache / "hud"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.rois = json.loads(ROIS_PATH.read_text())
        self.lights = HUD.load_light_anchors(HUD.ANCHORS_DEFAULT)
        self.det = HUD.make_detector(repo, model, MODEL_IMGSZ, MODEL_CLASSES)
        self._last: tuple | None = None

    def path(self, src: str, idx: int, title: str) -> Path:
        return self.dir / f"{src}_{zlib.crc32(title.encode()) % 10000:04d}_{idx:05d}.jpg"

    def prepare(self, src: str, i0: int, i1: int, title: str) -> None:
        todo = [i for i in range(i0, i1 + 1) if not self.path(src, i, title).exists()]
        if not todo:
            return
        video, scen, labels = SOURCES[src]
        sc = json.loads(Path(scen).read_text())
        HUD.add_pixel_tracks(sc, str(labels) if labels else "")
        cap = cv2.VideoCapture(str(video))
        cap.set(cv2.CAP_PROP_POS_FRAMES, todo[0])
        for i in range(todo[0], todo[-1] + 1):
            ok, fr = cap.read()
            if not ok:
                break
            if i in todo:
                out = HUD.draw(fr, i, sc, self.rois, self.det, f"EdgeFlow AI · {title}", self.lights)
                cv2.imwrite(str(self.path(src, i, title)), out, [cv2.IMWRITE_JPEG_QUALITY, 93])
        print(f"  HUD {src} {i0}-{i1}: dựng {len(todo)} khung", flush=True)

    def get(self, src: str, idx: int, title: str) -> Image.Image:
        key = (src, idx, title)
        if self._last is None or self._last[0] != key:
            p = self.path(src, idx, title)
            while not p.exists() and idx > 0:          # hết video nguồn: giữ khung cuối
                idx -= 1
                p = self.path(src, idx, title)
            self._last = (key, Image.open(p).convert("RGBA"))
        return self._last[1].copy()


# ---------------------------------------------------------------- một khung ra
def compose(p: dict, ts: float, hud: HudCache | None, still: Image.Image) -> Image.Image:
    if p["kind"] == "the":
        reveal = [ln["t0"] for ln in p["lines_t"]] + [p["dur"]] * 3
        img = G.FULL_CARDS[p["card"]](still, ts, reveal)
        z = G.Zoom()
    else:
        src, st = seg_at(p, ts)
        img = hud.get(src, int(st * SRC_FPS), p["title"])
        z = G.zoom_at(ts, p.get("zoom", []))
        img = z.apply(img).convert("RGBA")
    for a, b, target, text in p.get("notes", []):
        G.note(img, z, target, text, G.fade(ts, a, b), ts)
    lines = p["lines_t"]
    for k, ln in enumerate(lines):
        end = lines[k + 1]["t0"] - 0.05 if k + 1 < len(lines) else p["dur"]
        al = G.fade(ts, ln["t0"] - 0.15, end, 0.2)
        G.caption(img, ln["sub"], al)
    edge = min(ts / 0.25, (p["dur"] - ts) / 0.25, 1.0)     # nháy đen ngắn giữa các cảnh
    if edge < 1.0:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (1 - max(edge, 0))))))
    return img.convert("RGB")


def write_script_md(plan: list[dict], total: float) -> None:
    rows = ["# Lời thoại và phụ đề: clip demo tổng hợp EdgeFlow AI 5 nút", "",
            f"Tổng thời lượng **{int(total // 60)}:{total % 60:04.1f}**. File này do `dung_clip.py` sinh ra từ "
            "`kich_ban_clip.py`; muốn sửa lời thì sửa `kich_ban_clip.py` rồi dựng lại. Giọng: giọng máy "
            f"{A.TTS_NAME}. Toàn bộ hình sa bàn là render 3D mô phỏng.", ""]
    for p in plan:
        src = ", ".join(f"{n} {a:.1f}–{b:.1f} s" + (f" ×{sp}" if sp != 1 else "") for n, a, b, sp in p["segs_t"])
        rows += [f"## {p['id']} · {fmt(p['start'])}–{fmt(p['start'] + p['dur'])} · "
                 f"{p.get('title', p.get('card', ''))}", ""]
        if src:
            rows += [f"Hình: {src}", ""]
        rows += ["| Mốc | Phụ đề (trên hình) | Câu đọc |", "|---|---|---|"]
        for ln in p["lines_t"]:
            rows.append(f"| {fmt(p['start'] + ln['t0'])} | {ln['sub'].replace('*', '**').replace('|', '/')} | "
                        f"{ln['say']} |")
        rows.append("")
    (OUT_DIR / "kich_ban_loi_thoai.md").write_text("\n".join(rows), encoding="utf-8")


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ff", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--model", default="")
    ap.add_argument("--cache", required=True)
    ap.add_argument("--out", default=str(OUT_DIR / "video_demo_edgeflow_5nut.mp4"))
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--chi-am-thanh", action="store_true", help="dùng lại <cache>/video_khong_tieng.mp4, chỉ trộn tiếng")
    args = ap.parse_args()
    cache = Path(args.cache)
    model = args.model or str(Path(args.repo) / "models" / MODEL)
    plan, voice, total = build_timeline(args.ff, cache)
    print(f"tổng {fmt(total)}: " + ", ".join(f"{p['id']} {p['dur']:.1f}s" for p in plan), flush=True)
    write_script_md(plan, total)
    silent = cache / "video_khong_tieng.mp4"
    if args.chi_am_thanh:
        return mux(args, cache, voice, int(round(total * FPS)))
    hud = HudCache(cache, args.repo, model)
    for p in plan:
        if p["kind"] == "sa_ban":
            for name, a, b, _sp in p["segs_t"]:
                hud.prepare(name, int(a * SRC_FPS), int(b * SRC_FPS) + 1, p["title"])
    sc0 = SOURCES["chinh"][0]
    cap = cv2.VideoCapture(str(sc0))
    cap.set(cv2.CAP_PROP_POS_FRAMES, 700)
    still = Image.fromarray(cv2.cvtColor(HUD.grade(cap.read()[1]), cv2.COLOR_BGR2RGB))
    if args.preview:
        pv = cache / "preview"
        pv.mkdir(exist_ok=True)
        for p in plan:
            for frac in (0.3, 0.7):
                compose(p, p["dur"] * frac, hud, still).save(pv / f"{p['id']}_{int(frac * 100)}.jpg", quality=85)
        print("preview ->", pv)
        return 0
    enc = subprocess.Popen([args.ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                            "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    n = 0
    for p in plan:
        for k in range(int(round(p["dur"] * FPS))):
            enc.stdin.write(compose(p, k / FPS, hud, still).tobytes())
            n += 1
        print(f"  {p['id']} xong ({n} khung)", flush=True)
    enc.stdin.close()
    enc.wait()
    return mux(args, cache, voice, n)


def mux(args, cache: Path, voice: np.ndarray, n: int) -> int:
    silent = cache / "video_khong_tieng.mp4"
    mixed, music = A.mix(voice, n / FPS)
    A.save_wav(args.ff, cache / "am_thanh.wav", mixed, 2)
    A.save_wav(args.ff, cache / "nhac_nen.wav", music, 2)
    subprocess.run([args.ff, "-v", "error", "-y", "-i", str(silent), "-i", str(cache / "am_thanh.wav"),
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", args.out], check=True)
    print(f"{n} khung, {fmt(n / FPS)} -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
