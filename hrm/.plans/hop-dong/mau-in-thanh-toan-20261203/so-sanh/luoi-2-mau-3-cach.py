"""Lưới so sánh: 2 mẫu (HD-02A 3 đợt, HD-03A 2 đợt) × 3 cách — cùng HĐ minh hoạ trên mỗi hàng. Chỉ xem trước, KHÔNG ghi prod.
Dùng lại hàm của chia-6-mau.py (nạp module — module đó tự dựng lại chia-6-mau.html, vô hại).
Chạy: python3 -I luoi-2-mau-3-cach.py <thư mục mau-in-thanh-toan-20261203>
"""
import sys, os, importlib.util

D = sys.argv[1]
OUT = f'{D}/so-sanh'
spec = importlib.util.spec_from_file_location('c6', os.path.join(OUT, 'chia-6-mau.py'))
c6 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c6)

rd = c6.rd
ROWS = [
    (87, 'HD-02A', 'HĐ thiết bị có lắp đặt, thanh toán từng đợt', {
        1: rd(f'{D}/moi/87-HD-02A.html'),
        2: rd(f'{OUT}/87-HD-02A-cach2.html'),
        3: c6.cach3(rd(f'{D}/moi/87-HD-02A.html')),
    }),
    (89, 'HD-03A', 'HĐ vật tư – mẫu thông thường', {
        1: rd(f'{D}/moi/89-HD-03A.html'),
        2: c6.cach2_hd03(rd(f'{D}/goc/89.html')),
        3: c6.cach3(rd(f'{D}/moi/89-HD-03A.html')),
    }),
]
for tid, code, _, m in ROWS:
    for c, html in m.items():
        assert c6.bal(html) == 0, (tid, c)
        if c != 1:
            open(f'{OUT}/{tid}-{code}-cach{c}.html', 'w', encoding='utf-8').write(html)

HEAD = {1: 'Cách 1 — 1 biến', 2: 'Cách 2 — biến từng đợt (lời văn a) b) c))', 3: 'Cách 3 — 1 biến + bảng'}
body = '<div class="hdr"><div></div>' + ''.join(f'<div class="ch">{HEAD[c]}</div>' for c in (1, 2, 3)) + '</div>'
for tid, code, name, m in ROWS:
    n = len(c6.DATA[tid])
    body += f'<h2>#{tid} · {code} — {name} <span class="n">(HĐ minh hoạ {n} đợt, 904,322,880 đ)</span></h2><div class="g">'
    for c in (1, 2, 3):
        body += f'<div><div class="ch2">{HEAD[c]}</div><div class="doc">{c6.fill(c6.sec(m[c]), c6.values(c6.DATA[tid]))}</div></div>'
    body += '</div>'
css = ('body{font-family:system-ui,sans-serif;margin:16px;color:#222}h1{font-size:19px}'
       'h2{font-size:15px;margin:26px 0 8px;border-top:2px solid #cbd5e1;padding-top:12px}.n{font-weight:400;color:#6b7280;font-size:13px}'
       '.g{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;align-items:start}.hdr{display:none}'
       '.ch2{font-size:13px;font-weight:600;color:#1e3a8a;background:#eef2ff;padding:5px 10px;border-radius:5px 5px 0 0}'
       '.doc{font-family:"Times New Roman",serif;border:1px solid #ccc;border-top:0;padding:10px 12px;background:#fff;overflow:hidden}'
       '.doc span{font-size:14px!important}.doc table{font-size:12px}.v{background:#fff3c4}'
       '.note{background:#f5f7fa;padding:8px 12px;border-radius:6px;font-size:13.5px}')
page = ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>So sánh 3 cách — HD-02A, HD-03A</title><style>' + css
        + '</style></head><body><h1>Phần thanh toán HĐ bán — 2 mẫu × 3 cách</h1>'
        '<div class="note">Mỗi hàng là 1 mẫu, 3 cột là 3 cách in với CÙNG dữ liệu HĐ. Nền vàng = phần mềm tự điền. '
        'Dữ liệu giả lập theo cách ghép chữ của code, chưa in từ HĐ thật. Chỉ hiện Điều 3.</div>' + body + '</body></html>')
open(f'{OUT}/luoi-2-mau-3-cach.html', 'w', encoding='utf-8').write(page)
for part in page.split('<div class="ch2">')[1:]:
    print(part[:12], 'vang', part.split('</div></div>')[0].count('class="v"'), 'bang', 'Tổng cộng' in part.split('<div class="ch2">')[0])
