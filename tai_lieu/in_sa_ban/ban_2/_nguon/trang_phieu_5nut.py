"""PHIEU_DAT_IN bản 5 nút: trang 1 đưa tiệm, trang 2 cho đội (kiểm khi nhận, lắp đặt, vận chuyển).

Bố trí theo ve_tam_5nut.py; lắp ráp theo vedc-traffic-flow/src/hardware/HUONG_DAN_LAP_RAP.md (09/11);
chiều dài cáp và vật tư theo muasam_dot3_5nut_vedc.xlsx (08/11).
"""
from __future__ import annotations

import math

import hinh_hoc as G
import trang_phieu
import ve_tam_5nut as V5

NGAY = "10/11/2026"

FILES = {"bat": "SA_BAN_BAT_1800x1200_5nut.pdf", "nhan": "NHAN_DECAL_A4.pdf",
         "poster": "POSTER_GIOI_THIEU_A1.pdf", "phieu": "PHIEU_GIOI_THIEU_A4.pdf"}


def _cut(node: str) -> float:
    """Chiều dài cắt dây nguồn (m): ước tính làm tròn lên 0,1 m rồi cộng 0,1 m."""
    return math.ceil(V5.power_wire_len(node) / 100) / 10 + 0.1


def _vn(v: float) -> str:
    return f"{round(v, 2):g}".replace(".", ",")


def page_order() -> str:
    full_w, full_h = V5.SHEET_W + 2 * G.BLEED, V5.SHEET_H + 2 * G.BLEED
    items = [
        ("1", "Mặt sa bàn (1 tấm bạt)",
         f"In <b>bạt Hiflex</b> mặt <b>mờ</b>, dày ≥ 440 g/m², thành phẩm <b>{V5.SHEET_W:.0f} × {V5.SHEET_H:.0f} mm</b> "
         f"(ngang). <b>Gấp viền {G.BLEED:.0f} mm dán keo</b> (không may), bấm khoen tròn 4 góc nếu tiệm có sẵn. "
         "<b>Không bồi cứng</b>: đội trải lên bàn và cuộn lại khi chở.", "1 tấm", FILES["bat"]),
        ("2", "Tờ nhãn",
         "In màu trên <b>decal nhựa trắng</b> A4, không cần bế (đội tự cắt theo viền xám).", "2 tờ", FILES["nhan"]),
        ("3", "Poster giới thiệu",
         "In <b>decal cán mờ bồi fomex 5 ly</b>, khổ <b>A1 dọc</b> (594 × 841 mm), kèm chân dựng hoặc giá vẽ.",
         "1 bảng", FILES["poster"]),
        ("4", "Phiếu giới thiệu cho ban giám khảo",
         "In màu <b>2 mặt</b> trên giấy couche 150–200 g/m², khổ A4, không gấp. Số lượng theo số giám khảo "
         "(đội sửa nếu cần).", "10 tờ", FILES["phieu"]),
    ]
    rows = "".join(f"<tr><td class='num'>{n}</td><td><b>{name}</b><br>{spec}</td><td>{qty}</td>"
                   f"<td><span class='file'>{f}</span></td><td><div class='blank'></div></td></tr>"
                   for n, name, spec, qty, f in items)
    preview = V5.sheet_svg(bleed=False, css_width="100%")
    return f"""
<section class="page">
  <div class="head"><div><span class="tag">Phiếu đặt in</span>
    <h1 style="margin-top:2mm">Sa bàn EdgeFlow AI</h1>
    <div class="sub">Đội 31µF · VEDC 2026 · 1 tấm bạt {V5.SHEET_W:.0f} × {V5.SHEET_H:.0f} mm, năm ngã tư J1 – J5 + khu dân cư</div></div>
    <div class="meta">Ngày lập {NGAY}<br>2 trang · chỉ trang 1 đưa tiệm</div></div>
  <div class="fill"><div>Người đặt:</div><div>SĐT:</div><div>Ngày lấy hàng:</div></div>
  <h2><span class="n">1</span>Hạng mục</h2>
  <table><tr><th></th><th>Hạng mục và quy cách</th><th>Số lượng</th><th>File</th><th>Giá tiệm báo</th></tr>{rows}</table>
  <div class="warn"><b>Lưu ý cho tiệm.</b> In đúng tỉ lệ 100 %, không co giãn, không “fit to page”. File bạt khổ
    {full_w:.0f} × {full_h:.0f} mm, gồm {G.BLEED:.0f} mm tràn lề mỗi cạnh để gấp viền; thành phẩm
    {V5.SHEET_W:.0f} × {V5.SHEET_H:.0f} mm. Màu mặt đường và bãi cỏ phải <b>đều, không sọc</b>. Không chọn bạt bóng
    (đèn hội trường gây lóa). Poster và phiếu in đúng màu file, không tự chỉnh.</div>
  <h2><span class="n">2</span>Hình xem trước (mép dưới là phía khán giả)</h2>
  <div class="fig" style="width:132mm;margin:1mm auto 0;border:.4pt solid #D5DAE0">{preview}</div>
  <div class="cap">Ô xám nhạt là chỗ đặt thiết bị của đội (ESP32 J1–J5, 2 ô nguồn, Pi 5), có chữ in ngay cạnh ô.</div>
  <div class="foot"><span>EdgeFlow AI · đội 31µF</span><span>Phiếu đặt in · 1/2</span></div>
</section>"""


def page_team() -> str:
    return f"""
<section class="page dense">
  <div class="head"><div><span class="tag" style="background:#2B8A3E">Dành cho đội</span>
    <h1 style="margin-top:2mm">Nhận hàng, lắp đặt, vận chuyển</h1>
    <div class="sub">Sa bàn 5 nút J1 – J5 · mã dây theo <span class="file">{FILES['nhan']}</span> · nối chân theo
      <span class="file">src/hardware/HUONG_DAN_LAP_RAP.md</span></div>
    </div><div class="meta">Ngày lập {NGAY}<br>Không cần đưa tiệm</div></div>
  <h2><span class="n">1</span>Kiểm khi nhận hàng</h2>
  <ul class="check cols" style="padding-left:0">
    <li>Thước in ở góc trước-trái đo đúng 100 mm ±1</li>
    <li>Bạt {V5.SHEET_W:.0f} × {V5.SHEET_H:.0f} mm (±3 mm), góc vuông</li>
    <li>Vạch tim liền nhịp, không lệch màu giữa các đường</li>
    <li>Mặt mờ, màu đều, viền gấp phẳng, không bong keo</li>
    <li>Chữ J1–J5 và chữ ở 7 ô thiết bị đọc rõ</li>
    <li>Poster A1 phẳng, không cong; phiếu A4 in đủ 2 mặt</li>
  </ul>
  <div class="cols" style="margin-top:1mm">
    <div><h2><span class="n">2</span>Lắp đặt</h2><ul>
      <li>Trải bạt lên bàn phẳng, cứng, <b>tối thiểu 1,8 × 1,2 m</b>; dán băng keo giấy 4 góc. Mép có chữ đội và thước
          là phía khán giả.</li>
      <li>ESP32-32U cắm trên đế ra chân, đặt vào ô “ESP32 · Jn”, cổng USB quay ra mép bạt gần nhất. Cấp nguồn
          <b>qua cổng USB của board</b>; không cắm gì vào jack DC của đế.</li>
      <li>Ăng-ten FPC đầu IPEX-1: cắm vào ESP32, dán phẳng cạnh đế, cách dây và kim loại ≥ 2 cm.</li>
      <li><b>4 module đèn mỗi nút dán thẳng xuống bạt</b> ở 4 góc cỏ sát ngã tư (góc để trống, không vẽ nhà) bằng
          keo 2 mặt loại xốp dày. Không trụ, không ốc. Bắc/Nam/Đông/Tây và chân nối theo HUONG_DAN_LAP_RAP.md
          mục 3.</li>
      <li>Dây W1–W5 (CAT5e) từ đế tới 4 module: <b>dán băng keo vải sát mặt bạt</b>; cắt theo đo thực tế sau khi
          chốt chỗ dán đèn.</li>
      <li>Nút dừng khẩn mỗi nút: tiếp điểm <b>NC</b> vào IO4 + GND. Board chưa gắn nút sẽ kẹt ở dừng khẩn
          (muốn chạy thử thì nối tắt IO4 xuống GND).</li>
    </ul></div>
    <div><h2><span class="n">3</span>Nạp Wi-Fi và cấp nguồn</h2><ul>
      <li>Ở nhà: nạp firmware + Wi-Fi cho từng ESP32 qua USB, lần lượt J1 … J5
          (<span class="file">set_network.sh</span>). Không dùng hub USB.</li>
      <li><b>Nguồn A</b> (adapter có sẵn, 5 V 4 A) ở ô “NGUỒN A” mép trước → <b>J4, J5</b>.
          <b>Nguồn B</b> (adapter mới, 5 V ≥ 2 A, cùng đầu 5.5×2.1) ở ô “NGUỒN B” mép sau → <b>J1, J2, J3</b>.</li>
      <li>Mỗi nguồn: jack DC cái → 2 cút nối 5 lỗ (5V, GND) → <b>mỗi board 1 cặp dây riêng</b> (hình sao) vào chân 5V và GND của đế.
          Dùng CAT5e dư, gộp 2 sợi cho 5V, 2 sợi cho GND. Dây V4, V5, V1, V2 ≈ {_vn(_cut('J4'))} m;
          V3 → J3 chạy dọc mép sau, ≈ {_vn(_cut('J3'))} m.</li>
      <li><b>Không nối 2 nguồn với nhau</b> (kể cả GND). Không cắm vào jack DC trên đế.</li>
      <li><b>Không bao giờ cắm USB và adapter vào cùng một board.</b> Cần nạp lại ở hội trường: tháo dây V của board
          đó khỏi cút nối trước khi cắm USB.</li>
      <li>Thử trước khi đi: bật cả 5 board + đèn, đo 5V–GND tại J3 phải ≥ 4,75 V; chạy 30 phút, dashboard không có
          board nào khởi động lại (BROWNOUT).</li>
      <li>Pi 5 ở ô “AI BIÊN · PI 5”, nguồn USB-C riêng (P1). Ổ cắm nối dài ≥ 4 lỗ dưới bàn cho 2 adapter, Pi, điện
          thoại phát hotspot.</li>
    </ul>
    <h2><span class="n">4</span>Mang đi</h2><ul>
      <li>Cuộn bạt theo chiều dài quanh ống PVC Ø ≥ 10 cm, mặt in hướng ra ngoài; cuộn dài 1,2 m. Không gấp: vết gấp
          làm đứt màu mặt đường.</li>
      <li>Gỡ module đèn và dây khỏi bạt trước khi cuộn; giữ dây theo nút, dán nhãn W/V ở 2 đầu.</li>
      <li>Ở hội trường: trải bạt, dán góc, đặt thiết bị theo ô, đấu dây V1–V5 theo nhãn, rồi kiểm từng nút theo
          HUONG_DAN_LAP_RAP.md mục 6.</li>
    </ul>
    <div class="warn" style="border-color:#1C7ED6;background:#E7F5FF">Mạng: 7 thiết bị (5 ESP32 + Pi + laptop).
      Thử nối cả 7 vào hotspot thi trước; ESP32 chỉ bắt Wi-Fi 2,4 GHz.</div></div>
  </div>
  <div class="foot"><span>EdgeFlow AI · đội 31µF</span><span>Phiếu đặt in · 2/2</span></div>
</section>"""


def html() -> str:
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu đặt in 5 nút</title>'
            f"<style>{trang_phieu.CSS}</style></head><body>{page_order()}{page_team()}</body></html>")
