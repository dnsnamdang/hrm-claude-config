"""Bộ v2 — mỗi nhóm mẫu một cách (user chốt 03/12/2026):
  Cách 2 (biến từng đợt, giữ lời văn): 88 HD-01A, 105 HD-01A.2 (1 đợt) · 89 HD-03A, 106 HD-03A.2 (2 đợt) · 87 HD-02A, 107 HD-02A.2 (3 đợt)
  Cách 3 (1 biến + bảng):              86 HD-06A, 103 HD-07B
  Cách 1 (1 biến, giữ như prod):        85 HD-04A, 100 HD-05A
Gốc = goc/ (bản seed ERP), cách 1/3 dựng từ moi/ (đang trên prod). Ra moi-v2/ + xem-truoc-v2.html. KHÔNG ghi prod.
Chạy: python3 -I soan-v2.py <thư mục mau-in-thanh-toan-20261203>
"""
import sys, os, importlib.util

D = sys.argv[1]
OUT = f'{D}/moi-v2'
os.makedirs(OUT, exist_ok=True)
spec = importlib.util.spec_from_file_location('c6', f'{D}/so-sanh/chia-6-mau.py')
c6 = importlib.util.module_from_spec(spec)
sys_argv = sys.argv
spec.loader.exec_module(c6)
rd, d, V = c6.rd, c6.d, c6.V

FONT = '<span style="font-family:Times New Roman,serif">'


def cach2_hd02(s):
    """HD-02A / .2 (3 đợt): bỏ đoạn {{THANH_TOAN}}; LƯU Ý + a) b) c) (cùng <p> với 3.3) -> câu có biến."""
    assert s.count('{{THANH_TOAN}}') == 1
    a = s.find('<span style="color:#e74c3c">', s.find('{{THANH_TOAN}}'))
    b = s.find('<strong>3.3.</strong>', a)
    assert 0 < a < b
    abc = (FONT +
           f'<strong>a) Thanh toán lần 1:</strong> Bên A {d(1,"LOAI")} cho Bên B {d(1,"PHAN_TRAM")} tổng giá trị hợp đồng, tương đương số tiền là: {d(1,"SO_TIEN")} đồng (Bằng chữ: {d(1,"SO_TIEN_BANG_CHU")}) {d(1,"DIEU_KIEN")} để Bên B chuẩn bị giao hàng cho Bên A. Tiền đặt cọc sẽ được trừ vào giá trị Hợp đồng khi các Bên quyết toán Hợp đồng. Nếu Bên A không thanh toán đúng thời hạn trên thì Bên B sẽ chậm giao hàng tương ứng với số ngày chậm thanh toán của Bên A.<br /> '
           f'<strong>b) Thanh toán lần 2:</strong> Bên A thanh toán tiếp cho Bên B {d(2,"PHAN_TRAM")} tổng giá trị hợp đồng, tương đương số tiền là: {d(2,"SO_TIEN")} đồng (Bằng chữ: {d(2,"SO_TIEN_BANG_CHU")}) {d(2,"DIEU_KIEN")}, trước khi tiến hành lắp đặt. Nếu quá 3 ngày so với thời hạn trên mà Bên A chưa thanh toán thì Bên B sẽ tạm thời thu hàng về và Bên A phải chịu chi phí vận chuyển hai chiều từ địa điểm lắp đặt về kho Bên B. Bên B chỉ giao lại hàng và tiến hành lắp đặt, hướng dẫn sử dụng khi Bên A hoàn tất việc thanh toán cho Bên B.<br /> '
           f'<strong>c) Thanh toán lần 3:</strong> Quyết toán Hợp đồng, Bên A thanh toán nốt cho Bên B {d(3,"PHAN_TRAM")} tổng giá trị hợp đồng, tương đương số tiền là: {d(3,"SO_TIEN")} đồng (Bằng chữ: {d(3,"SO_TIEN_BANG_CHU")}) {d(3,"DIEU_KIEN")}, sau khi Bên B hoàn thành việc lắp đặt thiết bị, hướng dẫn sử dụng, chuyển giao công nghệ cho Bên A và được Bên A ký biên bản nghiệm thu.<br /> '
           '</span>' + FONT)
    s = s[:a] + abc + s[b:]
    i = s.find('{{THANH_TOAN}}')
    return s[:s.rfind('<p', 0, i)] + s[s.find('</p>', i) + 4:]


def cach2_hd01(s):
    """HD-01A / .2 (1 đợt): từ bản moi/ (đã sửa số tài khoản ở 3.1) — 3.2 thành câu có biến đợt 1."""
    old = 'Bên A thanh toán cho Bên B như sau:<br />' + V
    assert s.count(old) == 1
    return s.replace(old, f'Bên A thanh toán cho Bên B {d(1,"PHAN_TRAM")} giá trị hợp đồng, tương đương số tiền là: {d(1,"SO_TIEN")} đồng (Bằng chữ: {d(1,"SO_TIEN_BANG_CHU")}) {d(1,"DIEU_KIEN")} để Bên B chuẩn bị giao hàng cho Bên A. ')


CODES = {88: 'HD-01A', 105: 'HD-01A.2', 89: 'HD-03A', 106: 'HD-03A.2', 87: 'HD-02A', 107: 'HD-02A.2',
         86: 'HD-06A', 103: 'HD-07B', 85: 'HD-04A', 100: 'HD-05A'}
moi = lambda t: rd(f'{D}/moi/{t}-{CODES[t]}.html')
goc = lambda t: rd(f'{D}/goc/{t}.html')
BUILD = {
    88: (2, cach2_hd01(moi(88))), 105: (2, cach2_hd01(moi(105))),
    89: (2, c6.cach2_hd03(goc(89))), 106: (2, c6.cach2_hd03(goc(106))),
    87: (2, cach2_hd02(goc(87))), 107: (2, cach2_hd02(goc(107))),
    86: (3, c6.cach3(moi(86))), 103: (3, c6.cach3(moi(103))),
    85: (1, moi(85)), 100: (1, moi(100)),
}
NEED = {1: [V], 2: [d(1, 'SO_TIEN')], 3: [V, '{{BANG_THANH_TOAN}}']}
for t, (c, html) in BUILD.items():
    assert c6.bal(html) == 0, t
    assert '{{THANH_TOAN}}' not in html and 'LƯU &Yacute;' not in html, t
    for n in NEED[c]:
        assert n in html, (t, n)
    if c == 2:
        assert V not in html, t
    g = goc(t)  # phần từ Điều 4 trở đi giữ nguyên
    if 'ĐIỀU 4' in g:
        assert g[g.find('ĐIỀU 4'):] == html[html.find('ĐIỀU 4'):], t
    open(f'{OUT}/{t}-{CODES[t]}.html', 'w', encoding='utf-8').write(html)

# ---------- xem trước: dữ liệu minh hoạ theo số đợt của mẫu
R = c6.r
KY = c6.KY
DATA = dict(c6.DATA)
DATA[105] = DATA[88]
DATA[106] = DATA[89]
DATA[107] = DATA[87]
DATA[100] = [R('thanh toán', '100%', '904,322,880', KY, '06/12/2026')]


def sec(s):
    anchor = min(i for i in (s.find(V), s.find('THANH_TOAN_DOT_1')) if i >= 0)
    a = c6.blockstart(s, s.rfind('3.1', 0, anchor)) if s.rfind('3.1', 0, anchor) >= 0 else c6.blockstart(s, s.rfind('Phương thức', 0, anchor))
    e = s.find('ĐIỀU 4', anchor)
    b = c6.blockstart(s, e) if e >= 0 else s.find('<table', anchor)
    assert 0 < a < b, (a, b)
    return s[a:b]


LABEL = {1: 'Cách 1 — 1 biến', 2: 'Cách 2 — biến từng đợt', 3: 'Cách 3 — 1 biến + bảng'}
body = ''
for c in (2, 3, 1):
    body += f'<h2>{LABEL[c]}</h2><div class="g">'
    for t, (cc, html) in BUILD.items():
        if cc == c:
            body += (f'<div><h3>#{t} · {CODES[t]} <span class="n">(HĐ minh hoạ {len(DATA[t])} đợt)</span></h3>'
                     f'<div class="doc">{c6.fill(sec(html), c6.values(DATA[t]))}</div></div>')
    body += '</div>'
css = ('body{font-family:system-ui,sans-serif;margin:16px;color:#222}h1{font-size:19px}h2{font-size:16px;margin:26px 0 8px;border-top:2px solid #cbd5e1;padding-top:12px}'
       '.g{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start}h3{font-size:13.5px;margin:0 0 6px}.n{font-weight:400;color:#6b7280}'
       '.doc{font-family:"Times New Roman",serif;border:1px solid #ccc;padding:10px 12px;background:#fff;overflow:hidden}.doc span{font-size:14px!important}'
       '.doc table{font-size:12.5px}.v{background:#fff3c4}.note{background:#f5f7fa;padding:8px 12px;border-radius:6px;font-size:13.5px}')
page = ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Bộ v2 — 10 mẫu HĐ bán, phần thanh toán</title><style>' + css
        + '</style></head><body><h1>Bộ v2 — 10 mẫu HĐ bán, mỗi nhóm một cách in phần thanh toán</h1>'
        '<div class="note">Nền vàng = phần mềm tự điền (dữ liệu giả lập, HĐ 904,322,880 đ). Chỉ hiện Điều 3; phần còn lại của mẫu giữ nguyên.</div>'
        + body + '</body></html>')
open(f'{D}/xem-truoc-v2.html', 'w', encoding='utf-8').write(page)
for part in page.split('<h3>')[1:]:
    print(part[:20].split('<')[0], 'vang', part.count('class="v"'), 'bang', 'Tổng cộng' in part)
