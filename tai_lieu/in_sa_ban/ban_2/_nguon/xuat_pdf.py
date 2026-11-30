"""In HTML ra PDF bằng Chrome headless, và PDF ra JPG bằng pdftoppm."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def html_to_pdf(html: Path, pdf: Path) -> None:
    """Khổ trang lấy từ @page trong HTML. Dùng profile tạm để không đụng Chrome đang mở."""
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={profile}", "--virtual-time-budget=3000",
                        f"--print-to-pdf={pdf}", html.resolve().as_uri()],
                       check=True, capture_output=True, timeout=180)
    if not pdf.exists() or pdf.stat().st_size == 0:
        raise RuntimeError(f"Chrome không xuất được {pdf}")


def pdf_to_jpg(pdf: Path, jpg: Path, dpi: int) -> None:
    stem = jpg.with_suffix("")
    subprocess.run(["pdftoppm", "-r", str(dpi), "-jpeg", "-jpegopt", "quality=92", "-singlefile",
                    str(pdf), str(stem)], check=True, timeout=300)


def page_size_mm(pdf: Path) -> list[tuple[float, float]]:
    """Kích thước từng trang (mm) đọc bằng pdfinfo."""
    out = subprocess.run(["pdfinfo", "-f", "1", "-l", "99", str(pdf)], check=True, capture_output=True,
                         text=True).stdout
    sizes = []
    for line in out.splitlines():
        if line.startswith("Page") and "size:" in line:
            w, h = line.split("size:")[1].split("pts")[0].split("x")
            sizes.append((float(w) * 25.4 / 72, float(h) * 25.4 / 72))
    return sizes


# Đo bố cục trong Chrome: mỗi dòng chữ (HTML và <text> SVG, trừ hình bạt .map) phải nằm trong trang trừ lề an toàn
# (data-safe, mm), không xuống dưới vùng cấm đáy (data-floor, mm), không đè dòng chữ khác, và chữ không bị cắt
# ngang trong hộp (scrollWidth/scrollHeight > khung). Kết quả ghi vào <pre id="__lay"> rồi đọc qua --dump-dom.
_LAYOUT_JS = r"""
<script>
(() => {
  const PX = 96 / 25.4, out = [];
  const name = el => (el.closest('[data-k]') || el).dataset?.k || el.tagName.toLowerCase();
  const txt = s => s.replace(/\s+/g, ' ').trim().slice(0, 40);
  document.querySelectorAll('.page').forEach((pg, pi) => {
    const P = pg.getBoundingClientRect(), safe = (+pg.dataset.safe || 0) * PX, floor = (+pg.dataset.floor || 0) * PX;
    const lines = [];
    const walker = document.createTreeWalker(pg, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (!n.textContent.trim() || n.parentElement.closest('.map, .ic, style, script')) continue;
      const el = n.parentElement, fs = parseFloat(getComputedStyle(el).fontSize)
                 * (el instanceof SVGElement ? el.getScreenCTM().a : 1);
      const r = document.createRange(); r.selectNodeContents(n);
      for (const b of r.getClientRects()) if (b.width > 0.5 && b.height > 0.5) {
        const mid = (b.top + b.bottom) / 2, h = Math.min(b.height, fs);  // hộp 1 em để so đè nhau
        lines.push({b, n, t: txt(n.textContent), e: {left: b.left, right: b.right, top: mid - h / 2, bottom: mid + h / 2, height: h}});
      }
    }
    const minpt = +pg.dataset.minpt || 0;  // cỡ chữ tối thiểu (pt), tính cả phép thu phóng viewBox của SVG
    if (minpt) for (const {n, t} of lines) {
      const el = n.parentElement, px = parseFloat(getComputedStyle(el).fontSize);
      const k = el instanceof SVGElement ? el.getScreenCTM().a : 1;
      if (px * k * 0.75 < minpt - 0.05) out.push(`trang ${pi + 1}: chữ ${(px * k * 0.75).toFixed(1)} pt < ${minpt} pt: "${t}"`);
    }
    for (const {b, t} of lines) {
      if (b.left < P.left + safe - 0.5 || b.right > P.right - safe + 0.5 || b.top < P.top + safe - 0.5)
        out.push(`trang ${pi + 1}: chữ sát/tràn mép (lề ${safe / PX} mm): "${t}"`);
      if (b.bottom > P.bottom - Math.max(floor, safe) + 0.5)
        out.push(`trang ${pi + 1}: chữ xuống vùng cấm đáy ${Math.max(floor, safe) / PX} mm: "${t}"`);
    }
    for (let i = 0; i < lines.length; i++) for (let j = i + 1; j < lines.length; j++) {
      const a = lines[i].e, c = lines[j].e;
      const w = Math.min(a.right, c.right) - Math.max(a.left, c.left), h = Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top);
      if (w > 1 && h > Math.min(a.height, c.height) * 0.25)
        out.push(`trang ${pi + 1}: chữ đè nhau: "${lines[i].t}" × "${lines[j].t}"`);
    }
    pg.querySelectorAll('*').forEach(el => {
      if (el instanceof SVGElement || el.closest('.map, .ic') || ['STYLE', 'SCRIPT'].includes(el.tagName)) return;
      const cs = getComputedStyle(el);
      if (el === pg || cs.display === 'inline' || el.clientWidth === 0 || !el.textContent.trim()) return;
      const wide = el.scrollWidth > el.clientWidth + 2;                               // chữ dài hơn khung
      const tall = cs.overflow !== 'visible' && el.scrollHeight > el.clientHeight + 2; // bị cắt trong hộp ẩn tràn
      if (wide || tall)
        out.push(`trang ${pi + 1}: nội dung tràn khung <${el.tagName.toLowerCase()} class="${el.className}">: "${txt(el.textContent)}"`);
    });
  });
  const pre = document.createElement('pre'); pre.id = '__lay'; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>"""


def layout_issues(html_text: str) -> list[str]:
    """Danh sách lỗi bố cục (rỗng = sạch). Trang cần class .page; lề an toàn/vùng cấm đáy đặt bằng data-safe/data-floor."""
    import html as _html
    import json
    import re
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "do.html"
        src.write_text(html_text.replace("</body>", _LAYOUT_JS + "</body>"), encoding="utf-8")
        dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/p",
                              "--virtual-time-budget=3000", "--window-size=1600,1200", "--dump-dom", src.as_uri()],
                             check=True, capture_output=True, text=True, timeout=180).stdout
    m = re.search(r'<pre id="__lay">(.*?)</pre>', dom, re.S)
    if not m:
        return ["không đo được bố cục (Chrome không chạy script đo)"]
    return list(dict.fromkeys(json.loads(_html.unescape(m.group(1)))))


# 16/11: Avenir Next (Condensed) Heavy thiếu glyph ơ/ư có thanh; Chrome mượn dấu móc từ Helvetica/Times nên chữ in
# ra bị hở ("tớ i", "trự c"). Thấy các font này trong PDF tức là có chữ tiếng Việt bị vá bằng font khác.
BAD_FALLBACK = ("Helvetica", "Times")


def bad_fallback_fonts(pdf: Path) -> list[str]:
    out = subprocess.run(["pdffonts", str(pdf)], check=True, capture_output=True, text=True).stdout
    names = {r.split()[0].split("+")[-1] for r in out.splitlines()[2:] if r.strip()}
    return sorted(n for n in names if n.startswith(BAD_FALLBACK))


def fonts_embedded(pdf: Path) -> bool:
    out = subprocess.run(["pdffonts", str(pdf)], check=True, capture_output=True, text=True).stdout
    rows = out.splitlines()[2:]
    return all(r.split()[-5] == "yes" for r in rows if r.strip())
