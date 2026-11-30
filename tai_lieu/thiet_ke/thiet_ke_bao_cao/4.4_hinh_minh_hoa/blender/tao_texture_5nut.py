"""Texture mặt bạt 5 nút cho cảnh Blender: rasterize ĐÚNG SVG của file in (in_sa_ban/_nguon/ve_tam_5nut.sheet_svg),
bỏ phần tràn lề, nên hình 3D giống hệt tấm bạt sẽ in.

Chạy (từ thư mục này):
  uv run -q --with pillow python tao_texture_5nut.py [--px-per-mm 3]
Ra: textures/decal_bat_5nut.png (1800 × 1200 mm, mặc định 3 px/mm = 5400 × 3600). Cần rsvg-convert (Homebrew).
Sau khi rasterize, script lấy mẫu màu ở vài điểm đã biết (tâm ngã tư = nhựa đường, vỉa hè, cỏ, bãi đỗ) để chắc
ảnh không bị lật/lệch so với tọa độ của bo_tri_5nut.py.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "in_sa_ban" / "_nguon"))
import bo_tri_5nut as B  # noqa: E402
import ve_tam  # noqa: E402
import ve_tam_5nut as V5  # noqa: E402

OUT = HERE / "textures" / "decal_bat_5nut.png"
COLOR_TOL = 40


def _rgb(h: str) -> tuple[int, int, int]:
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def rasterize(px_per_mm: float) -> Image.Image:
    svg = OUT.with_name("_decal_bat_5nut.svg")
    svg.write_text(V5.sheet_svg(bleed=False), encoding="utf-8")
    try:
        subprocess.run(["rsvg-convert", "-w", str(round(B.SHEET_W * px_per_mm)), "-h", str(round(B.SHEET_H * px_per_mm)),
                        "-b", ve_tam.GRASS, "-o", str(OUT), str(svg)], check=True)
    finally:
        svg.unlink(missing_ok=True)
    return Image.open(OUT).convert("RGB")


def sample_checks(im: Image.Image) -> list[tuple[str, bool, str]]:
    sx, sy = im.width / B.SHEET_W, im.height / B.SHEET_H

    def px(x: float, y: float) -> tuple[int, int, int]:
        return im.getpixel((int((x - B.XL) * sx), int((B.YT - y) * sy)))

    def near(c, ref) -> bool:
        return all(abs(a - b) <= COLOR_TOL for a, b in zip(c, _rgb(ref)))

    pts = []
    for n, (x, y) in B.JUNCTIONS.items():
        pts.append((f"tâm {n} là nhựa đường", (x + 3, y + 3), ve_tam.ASPHALT))
        pts.append((f"vỉa hè cạnh {n}", (x + 150, y + B.ROAD_HALF + 8), ve_tam.SIDEWALK))
    pts.append(("bãi đỗ là nhựa đường", (B.LOT[0] + 20, B.LOT[3] - 10), V5.LANE))
    pts.append(("đường nội bộ J5 → bãi đỗ", (420, -300 + 30), V5.LANE))
    return [(name, near(px(*p), ref), f"{px(*p)} ~ {ref}") for name, p, ref in pts]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--px-per-mm", type=float, default=3.0)
    args = ap.parse_args()
    OUT.parent.mkdir(exist_ok=True)
    im = rasterize(args.px_per_mm)
    res = sample_checks(im)
    for name, ok, val in res:
        print(f"{'ĐẠT' if ok else 'LỖI'}  {name}: {val}")
    print(f"{OUT} {im.width} × {im.height}")
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())
