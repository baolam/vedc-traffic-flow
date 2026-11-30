"""Sinh 3.3_kien_truc/EdgeFlow_ban_ve_mach_5nut.drawio (5 tờ, Phụ lục A, sa bàn 5 nút, chung kết VEDC 2026).

  A.1  Tổng thể bố trí và đấu nối (mặt bằng bạt 1800 × 1200, chi tiết J2, bảng cáp)   to_5nut_a1_tong_the.py
  A.2  Nguyên lý nút chấp hành (DevKitC-32U, 4 module, nút khẩn NC, dòng LED)          to_5nut_a2_nguyen_ly.py
  A.3  Phân phối nguồn 5 V (2 adapter, WAGO, đi sao V1–V5, sụt áp)                      to_5nut_a3_nguon.py
  A.4  PCB 5 × 7 (đề xuất), mặt cắt lắp trên bạt, cáp dẹt 12P                           to_5nut_a4_pcb.py
  A.5  Khối AI biên, mạng Wi-Fi, topic MQTT, thời gian an toàn                          to_5nut_a5_mang.py

Dữ liệu chung + phép kiểm: ban_ve_5nut_chung.py. Bộ cũ 2 nút (EdgeFlow_ban_ve_mach.drawio) giữ nguyên làm lịch sử.
Dừng (exit 1) nếu chân GPIO, cờ -D của env J1–J5 hoặc đường hàn PCB lệch firmware/platformio.ini.
Không ghi đè file .drawio đã có (đội có thể đã sửa tay), trừ khi chạy với --ghi-de.
  python3 _scripts/tao_drawio_ban_ve_mach_5nut.py
  python3 _scripts/tao_drawio_ban_ve_mach_5nut.py --out /tmp/x.drawio
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import ban_ve_5nut_chung as K
import to_5nut_a1_tong_the
import to_5nut_a2_nguyen_ly
import to_5nut_a3_nguon
import to_5nut_a4_pcb
import to_5nut_a5_mang
from drawio_lib import write_drawio
import xml.etree.ElementTree as ET

OUT = K.ROOT / "3.3_kien_truc" / "EdgeFlow_ban_ve_mach_5nut.drawio"
CAC_TO = (to_5nut_a1_tong_the, to_5nut_a2_nguyen_ly, to_5nut_a3_nguon, to_5nut_a4_pcb, to_5nut_a5_mang)


def kiem_xml(path: Path) -> list[str]:
    """Mỗi trang parse được; source/target của edge trỏ tới id có thật (chép từ tao_drawio_ban_ve_mach.py,
    vì script cũ không import được nữa: to_a1_tong_the.py cần hằng của bo_tri.py bản A0)."""
    loi = []
    for diagram in ET.parse(path).getroot().iter("diagram"):
        cells = list(diagram.iter("mxCell"))
        ids = {c.get("id") for c in cells}
        for c in cells:
            for attr in ("source", "target"):
                ref = c.get(attr)
                if ref and ref not in ids:
                    loi.append(f"{diagram.get('name')}: {c.get('id')}.{attr} -> '{ref}' không tồn tại")
    return loi


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--ghi-de", action="store_true", help="cho phép ghi đè file .drawio đã có")
    args = ap.parse_args()

    loi = K.kiem_nguon_so_lieu()
    if loi:
        print("Bản vẽ lệch firmware/platformio.ini, không vẽ:\n  " + "\n  ".join(loi), file=sys.stderr)
        return 1
    if args.out.exists() and not args.ghi_de:
        print(f"{args.out} đã có (có thể đội đã sửa). Không ghi đè; thêm --ghi-de nếu chắc chắn.", file=sys.stderr)
        return 2
    write_drawio(str(args.out), [to.page() for to in CAC_TO])
    # Giữ đúng màu khi mở file trong giao diện tối (draw.io / VS Code mặc định tự đổi màu cho dark mode)
    text = args.out.read_text(encoding="utf-8").replace("<mxGraphModel ", '<mxGraphModel adaptiveColors="none" ')
    args.out.write_text(text, encoding="utf-8")
    loi = kiem_xml(args.out)
    if loi:
        print("XML lỗi:\n  " + "\n  ".join(loi), file=sys.stderr)
        return 1
    print(f"đã ghi {args.out} ({len(CAC_TO)} tờ)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
