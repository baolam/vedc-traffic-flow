"""PHIEU_DAT_IN: trang 1 phiếu đặt in cho tiệm, trang 2 bảng kiểm khớp thiết bị, trang 3 lắp đặt + vận chuyển (cho đội)."""
from __future__ import annotations

from html import escape

import hinh_hoc as G
import ve_tam

NGAY = "05/11/2026"
INK, INK2, INK3, RULE = "#1E2329", "#5B6470", "#A3ABB5", "#D5DAE0"

CSS = """
@page { size: A4; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; background: #fff }
body { font-family: 'Avenir Next', Arial, sans-serif; color: #1E2329; font-size: 9.6pt; line-height: 1.38 }
.page { width: 210mm; height: 297mm; padding: 13mm 14mm 11mm; position: relative; page-break-after: always;
        overflow: hidden }
.page:last-child { page-break-after: auto }
.head { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.2pt solid #1E2329;
        padding-bottom: 2.4mm; margin-bottom: 4mm }
.head h1 { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 23pt; margin: 0;
           letter-spacing: .3pt; line-height: 1 }
.head .sub { font-size: 9pt; color: #5B6470; margin-top: 1.2mm }
.head .meta { text-align: right; font-size: 8.4pt; color: #5B6470 }
.tag { display: inline-block; font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 8pt;
       letter-spacing: .6pt; text-transform: uppercase; color: #fff; background: #3E4044; padding: .5mm 2mm;
       border-radius: 1mm }
h2 { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 12.5pt; margin: 4mm 0 1.8mm;
     letter-spacing: .2pt }
h2 .n { display: inline-block; width: 6mm; height: 6mm; line-height: 6mm; text-align: center; border-radius: 50%;
        background: #1E2329; color: #fff; font-size: 9pt; margin-right: 2mm; vertical-align: 1px }
.fill { display: grid; grid-template-columns: 1.3fr 1fr 1fr; gap: 4mm; font-size: 9pt; margin-bottom: 1mm }
.fill div { border-bottom: .6pt solid #A3ABB5; padding-bottom: 4.5mm; color: #5B6470 }
table { width: 100%; border-collapse: collapse; font-size: 8.8pt }
th { text-align: left; font-weight: 600; font-size: 7.6pt; letter-spacing: .4pt; text-transform: uppercase;
     color: #5B6470; border-bottom: 1pt solid #1E2329; padding: 1.4mm 1.6mm }
td { border-bottom: .5pt solid #D5DAE0; padding: 1.8mm 1.6mm; vertical-align: top }
td.num { font-family: 'Avenir Next Condensed', sans-serif; font-weight: 700; font-size: 12pt; width: 7mm }
td b { font-weight: 600 }
.file { font-family: Menlo, monospace; font-size: 7.4pt; color: #1E2329; background: #F1F3F5; padding: .2mm 1mm;
        border-radius: .8mm; white-space: nowrap }
.blank { border-bottom: .6pt solid #A3ABB5; min-width: 22mm; height: 6mm }
ul { margin: 0; padding-left: 4.5mm }
li { margin: .6mm 0 }
.warn { border-left: 2.4pt solid #D9480F; background: #FFF4E6; padding: 2.2mm 3mm; margin-top: 3mm; font-size: 9pt }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm }
.check { row-gap: 0 }
.check li { list-style: none; position: relative; padding-left: 5mm }
.check li::before { content: ''; position: absolute; left: 0; top: 1mm; width: 2.8mm; height: 2.8mm;
                    border: .8pt solid #1E2329; border-radius: .6mm }
.fig { margin-top: 2mm }
.cap { font-size: 8pt; color: #5B6470; margin-top: 1.4mm }
.ok { color: #2B8A3E; font-weight: 600 } .bad { color: #C92A2A; font-weight: 600 }
.foot { position: absolute; left: 14mm; right: 14mm; bottom: 7mm; font-size: 7.4pt; color: #A3ABB5;
        display: flex; justify-content: space-between }
.dense td { padding: 1mm 1.6mm; font-size: 8.2pt } .dense th { padding: .9mm 1.6mm }
.dense h2 { margin: 3.2mm 0 1.4mm } .dense li { margin: .3mm 0; font-size: 8.7pt }
"""


def _fmt(v: float) -> str:
    return f"{v:.0f}"


def page_order() -> str:
    full_w, full_h = G.SHEET_W + 2 * G.BLEED, G.SHEET_H + 2 * G.BLEED
    items = [
        ("1", "Mặt sa bàn (1 tấm bạt)",
         f"In <b>bạt Hiflex</b> (bạt khổ in phun), mặt <b>mờ</b>, thành phẩm <b>{G.SHEET_W:.0f} × {G.SHEET_H:.0f} mm</b>. "
         f"<b>Gấp viền {G.BLEED:.0f} mm dán keo</b> (không may). Bấm khoen tròn 4 góc nếu tiệm có sẵn. "
         "<b>Không bồi cứng</b>: đội trải lên bàn và cuộn lại khi chở.",
         "1 tấm", '<span class="file">SA_BAN_BAT_1200x1200.pdf</span>'),
        ("2", "Tờ nhãn",
         "In màu trên <b>decal nhựa trắng</b> A4, không cần bế (đội tự cắt theo viền xám).",
         "2 tờ", '<span class="file">NHAN_DECAL_A4.pdf</span>'),
        ("3", "Bảng giới thiệu",
         "In <b>decal cán mờ bồi fomex 5 ly</b> (A1 bồi 3 ly dễ cong), khổ <b>A1 dọc</b> (594 × 841 mm), kèm chân dựng hoặc giá vẽ.",
         "1 bảng", '<span class="file">BANG_GIOI_THIEU_A1.pdf</span>'),
    ]
    rows = "".join(f"<tr><td class='num'>{n}</td><td><b>{name}</b><br>{spec}</td><td>{qty}</td><td>{f}</td>"
                   f"<td><div class='blank'></div></td></tr>" for n, name, spec, qty, f in items)
    preview = ve_tam.pair_svg(marks=True)
    return f"""
<section class="page">
  <div class="head"><div><span class="tag">Phiếu đặt in</span>
    <h1 style="margin-top:2mm">Sa bàn EdgeFlow AI</h1>
    <div class="sub">Đội 31µF · VEDC 2026 · 1 tấm bạt {G.SHEET_W:.0f} × {G.SHEET_H:.0f} mm, bốn ngã tư J1 – J4 (lưới 2 × 2)</div></div>
    <div class="meta">Ngày lập {NGAY}<br>3 trang · chỉ trang 1 đưa tiệm</div></div>
  <div class="fill"><div>Người đặt:</div><div>SĐT:</div><div>Ngày lấy hàng:</div></div>
  <h2><span class="n">1</span>Hạng mục</h2>
  <table><tr><th></th><th>Hạng mục và quy cách</th><th>Số lượng</th><th>File</th><th>Giá tiệm báo</th></tr>{rows}</table>
  <div class="warn"><b>Lưu ý cho tiệm.</b> In đúng tỉ lệ 100 %, không co giãn, không “fit to page”. File PDF khổ
    {full_w:.0f} × {full_h:.0f} mm, gồm {G.BLEED:.0f} mm tràn lề mỗi cạnh để gấp viền; thành phẩm
    {G.SHEET_W:.0f} × {G.SHEET_H:.0f} mm. Màu mặt đường và vỉa hè phải <b>đều, không sọc ngang</b> (bạt khổ rộng dễ
    ra sọc). Chọn bạt <b>mờ, dày ≥ 440 g/m²</b>, không chọn bạt bóng (đèn hội trường gây lóa).</div>
  <h2><span class="n">2</span>Hình xem trước (J1 J2 hàng trên, J3 J4 hàng dưới, mép trước ở dưới)</h2>
  <div class="fig" style="width:58mm;margin:1mm auto 0">{preview}</div>
  <div class="cap">Ô xám là chỗ đặt đế ra chân ESP32, hub USB (giữa mép trước) và Pi 5. Ô vuông nhỏ “TRỤ” là chỗ dán chân 4 trụ đèn (trụ che hết khi lắp); nét đứt tím là tuyến cáp USB từ hub lên ESP32 J1, J2.</div>
  <h2><span class="n">3</span>Đội kiểm khi nhận hàng</h2>
  <ul class="check cols" style="padding-left:0">
    <li>Thước in ở góc trước-trái đo đúng 100 mm ±1</li>
    <li>Bạt {G.SHEET_W:.0f} × {G.SHEET_H:.0f} mm (±3 mm), góc vuông</li>
    <li>2 đường Đông–Tây, 2 đường Bắc–Nam và vạch tim liền, không lệch màu</li>
    <li>Mặt mờ, màu đều, viền gấp phẳng, không bong keo</li>
    <li>Trải trên bàn: bạt không gợn sóng, không cong mép</li>
  </ul>
  <div class="foot"><span>EdgeFlow AI · đội 31µF</span><span>Phiếu đặt in · 1/3</span></div>
</section>"""


def page_fit() -> str:
    rows = "".join(f"<tr><td>{escape(c.item)}</td><td>{escape(c.rule)}</td><td>{escape(c.value)}</td>"
                   f"<td class='{'ok' if c.ok else 'bad'}'>{'Đạt' if c.ok else 'Không đạt'}</td></tr>"
                   for c in G.checks())
    devs = [G.EXPANSION_BOARD, G.ESP32, G.PI_CASE, G.USB_HUB, G.POLE, G.BRACKET, G.SIGNAL]
    dev_rows = "".join(f"<tr><td>{escape(d.name)}</td><td>{G.vn(d.w)} × {G.vn(d.d)} × {G.vn(d.h)}</td>"
                       f"<td>{escape(d.source)}</td></tr>" for d in devs)
    cab = G.cable_lengths()
    return f"""
<section class="page dense">
  <div class="head"><div><span class="tag" style="background:#2B8A3E">Dành cho đội</span>
    <h1 style="margin-top:2mm">Kiểm khớp thiết bị</h1>
    <div class="sub">Số tính bằng <span class="file">_nguon/hinh_hoc.py</span>; đổi số đo ở đó rồi chạy lại để sinh mọi file</div>
    </div><div class="meta">Ngày lập {NGAY}<br>Không cần đưa tiệm</div></div>
  <h2><span class="n">1</span>Kiểm khớp từng thiết bị</h2>
  <table><tr><th>Hạng mục</th><th>Điều kiện</th><th>Còn dư</th><th></th></tr>{rows}</table>
  <h2><span class="n">2</span>Kích thước thiết bị đã dùng để tính (ngang × dọc × cao, mm)</h2>
  <table><tr><th>Thiết bị</th><th>Kích thước</th><th>Nguồn số đo</th></tr>{dev_rows}</table>
  <div class="foot"><span>EdgeFlow AI · đội 31µF</span><span>Phiếu đặt in · 2/3</span></div>
</section>
<section class="page">
  <div class="head"><div><span class="tag" style="background:#2B8A3E">Dành cho đội</span>
    <h1 style="margin-top:2mm">Lắp đặt và vận chuyển</h1>
    <div class="sub">Sa bàn 4 nút J1 – J4 · mã dây theo nhãn decal</div>
    </div><div class="meta">Ngày lập {NGAY}<br>Không cần đưa tiệm</div></div>
  <div class="cols" style="margin-top:1mm">
    <div><h2><span class="n">3</span>Lắp đặt</h2><ul>
      <li>Trải bạt lên bàn phẳng, cứng; dán băng keo giấy 4 góc. Dán 4 trụ thẳng xuống bạt ở ô “TRỤ”
          (trụ cách tâm ngã tư {G.POLE_U:.0f} mm mỗi trục) bằng 2 ke góc + băng keo hai mặt, như bán kết. Lắc thử.</li>
      <li>ESP32-32U cắm trên đế ra chân, cổng USB quay ra mép bạt gần nhất. ESP32 lấy nguồn <b>qua cổng USB
          của board</b>; không cắm gì vào jack DC của đế ra chân.</li>
      <li>Ăng-ten: loại dán FPC có sẵn đầu IPEX, cắm vào ESP32, dán phẳng xuống bạt cạnh đế ra chân,
          cách dây W và kim loại ≥ 2 cm.</li>
      <li>Cáp W đi dọc rãnh nhôm ở mặt ngoài trụ, xuống đế, rồi <b>dán băng keo vải sát mặt bạt</b> tới đế ra chân
          (băng qua đường Đông–Tây). Ước tính {G.vn(cab['W'] / 1000, 2)} m: cắt 1,0 m mỗi sợi.</li>
      <li>Nguồn: hub USB có nguồn riêng (P2: adapter → hub) đặt ở ô in giữa mép trước. Mỗi ESP32 một cáp:
          U3, U4 sang J3, J4 (~{G.vn(cab['USB_J3'] / 1000, 2)} m, cáp 1 m); U1, U2 theo nét đứt tím
          đi giữa khe các đế lên J1, J2 (~{G.vn(cab['USB_J1'] / 1000, 2)} m, cáp 2 m). Cáp cũng dùng để nạp
          firmware và xem log.</li>
      <li>Pi 5 ở ô ngoài–ngoài J4, nguồn USB-C riêng (P1); U5 từ hub sang Pi nếu cần đọc log ESP32 trên Pi.</li>
    </ul></div>
    <div><h2><span class="n">4</span>Mang đi bằng xe máy</h2><ul>
      <li>Cuộn bạt quanh ống PVC Ø ≥ 10 cm (mặt in hướng ra ngoài), buộc 2 đầu. Dài 1,2 m, nặng chưa tới 1 kg.</li>
      <li>4 trụ có cần đèn, mạch: bỏ vào 1 thùng nhỏ, giữ nguyên dây W. Gỡ trụ khỏi bạt trước khi cuộn.</li>
      <li>Ở hội trường: trải bạt, dán góc, dán trụ vào ô “TRỤ”, cắm lại hub và U1–U4 theo nhãn, lắc thử 4 trụ.</li>
      <li>Tránh gấp bạt: vết gấp làm đứt màu mặt đường. Cuộn lỏng, không siết dây.</li>
    </ul>
    <div class="warn" style="border-color:#1C7ED6;background:#E7F5FF">Vị trí và kích thước giữ như bạt bán kết (đội đã dùng thực tế). Chỉ đế ra chân và hub USB là ước tính (đo hàng thật rồi chạy lại); ô in trên bạt rộng hơn thiết bị {G.PAD_MARGIN:.0f} mm mỗi bên nên lệch vài mm vẫn vừa.</div></div>
  </div>
  <div class="foot"><span>EdgeFlow AI · đội 31µF</span><span>Phiếu đặt in · 3/3</span></div>
</section>"""


def html() -> str:
    return (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu đặt in</title>'
            f"<style>{CSS}</style></head><body>{page_order()}{page_fit()}</body></html>")
