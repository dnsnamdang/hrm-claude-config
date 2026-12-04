"""Thử 3 cách in phần thanh toán, mỗi cách 2 mẫu (03/12/2026) — chỉ soạn + xem trước, KHÔNG ghi prod.
  Cách 1 (1 biến THANH_TOAN_CO_DIEU_KIEN): 88 HD-01A, 85 HD-04A  — lấy nguyên bản moi/ (đang trên prod)
  Cách 2 (biến từng đợt, giữ lời văn):     87 HD-02A (đã có so-sanh/87-HD-02A-cach2.html), 89 HD-03A (soạn ở đây)
  Cách 3 (1 biến + BANG_THANH_TOAN):       86 HD-06A, 103 HD-07B (soạn ở đây từ moi/)
Chạy: python3 -I chia-6-mau.py <thư mục mau-in-thanh-toan-20261203>
"""
import sys, re, importlib.util
from html.parser import HTMLParser

D = sys.argv[1]
OUT = f'{D}/so-sanh'
V = '{{THANH_TOAN_CO_DIEU_KIEN}}'
rd = lambda p: open(p, encoding='utf-8').read().rstrip('\n')


def d(n, k):
    return '{{THANH_TOAN_DOT_%d_%s}}' % (n, k)


def blockstart(s, i):
    return max(s.rfind('<p', 0, i), s.rfind('<div', 0, i))


# ---------- Cách 2 — HD-03A (89): 2 đợt, a) b) là 2 <p> riêng sau dòng LƯU Ý
def cach2_hd03(s):
    assert s.count('<br /> {{THANH_TOAN}}') == 1
    s = s.replace('<br /> {{THANH_TOAN}}', '')
    a = blockstart(s, s.find('LƯU &Yacute;'))
    b = blockstart(s, s.find('ĐIỀU', a))
    p = '<p class="MsoBodyTextIndent" style="margin-bottom:8px; margin-top:8px; text-align:justify"><span style="font-size:18px"><span style="font-family:&quot;Times New Roman&quot;,serif">'
    new = (p + f'<strong>a) Thanh toán lần 1:</strong> Bên A {d(1,"LOAI")} cho Bên B {d(1,"PHAN_TRAM")} tổng giá trị hợp đồng, tương đương số tiền là: {d(1,"SO_TIEN")} đồng (Bằng chữ: {d(1,"SO_TIEN_BANG_CHU")}) {d(1,"DIEU_KIEN")} để Bên B chuẩn bị giao hàng cho Bên A. Tiền đặt cọc sẽ được trừ vào giá trị Hợp đồng khi các Bên quyết toán Hợp đồng. Nếu Bên A không thanh toán đúng thời hạn trên thì Bên B sẽ chậm giao hàng tương ứng với số ngày chậm thanh toán của Bên A.</span></span></p> '
           + p + f'<strong>b) Thanh toán lần 2:</strong> Bên A thanh toán nốt cho Bên B {d(2,"PHAN_TRAM")} tổng giá trị hợp đồng, tương đương số tiền là: {d(2,"SO_TIEN")} đồng (Bằng chữ: {d(2,"SO_TIEN_BANG_CHU")}) {d(2,"DIEU_KIEN")}, sau khi Bên B hoàn thành việc bàn giao hướng dẫn sử dụng, chuyển giao công nghệ cho Bên A và được Bên A ký biên bản nghiệm thu.</span></span></p> ')
    return s[:a] + new + s[b:]


# ---------- Cách 3 — chèn bảng ngay sau biến: đóng các thẻ đang mở trong khối, chèn <div>, mở lại
class Stack(HTMLParser):
    VOID = {'br', 'img', 'hr', 'meta', 'input', 'col', 'wbr', 'link'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st = []

    def handle_starttag(self, t, a):
        if t not in self.VOID:
            self.st.append((t, self.get_starttag_text()))

    def handle_endtag(self, t):
        for i in range(len(self.st) - 1, -1, -1):
            if self.st[i][0] == t:
                del self.st[i:]
                break


def cach3(s):
    i = s.find(V) + len(V)
    a = blockstart(s, i - len(V))
    st = Stack()
    st.feed(s[a:i])
    close = ''.join(f'</{t}>' for t, _ in reversed(st.st))
    reopen = ''.join(raw for _, raw in st.st)
    return s[:i] + close + ' <div>{{BANG_THANH_TOAN}}</div> ' + reopen + s[i:]


def bal(s):
    class B(HTMLParser):
        VOID = Stack.VOID

        def __init__(self):
            super().__init__()
            self.st, self.e = [], 0

        def handle_starttag(self, t, a):
            if t not in self.VOID:
                self.st.append(t)

        def handle_endtag(self, t):
            if t in self.VOID:
                return
            if t in self.st:
                while self.st[-1] != t:
                    self.st.pop(); self.e += 1
                self.st.pop()
            else:
                self.e += 1
    b = B(); b.feed(s)
    return b.e + len(b.st)


T = {
    88: ('HD-01A', 1, rd(f'{D}/moi/88-HD-01A.html')),
    85: ('HD-04A', 1, rd(f'{D}/moi/85-HD-04A.html')),
    87: ('HD-02A', 2, rd(f'{OUT}/87-HD-02A-cach2.html')),
    89: ('HD-03A', 2, cach2_hd03(rd(f'{D}/goc/89.html'))),
    86: ('HD-06A', 3, cach3(rd(f'{D}/moi/86-HD-06A.html'))),
    103: ('HD-07B', 3, cach3(rd(f'{D}/moi/103-HD-07B.html'))),
}
for tid, (code, c, html) in T.items():
    assert bal(html) == 0, (tid, bal(html))
    if c != 1:
        open(f'{OUT}/{tid}-{code}-cach{c}.html', 'w', encoding='utf-8').write(html)

# ---------- dữ liệu minh hoạ: HĐ 904,322,880 đ
W = {'904,322,880': 'Chín trăm linh bốn triệu ba trăm hai mươi hai nghìn tám trăm tám mươi đồng',
     '452,161,440': 'Bốn trăm năm mươi hai triệu một trăm sáu mươi mốt nghìn bốn trăm bốn mươi đồng',
     '271,296,864': 'Hai trăm bảy mươi mốt triệu hai trăm chín mươi sáu nghìn tám trăm sáu mươi tư đồng',
     '180,864,576': 'Một trăm tám mươi triệu tám trăm sáu mươi tư nghìn năm trăm bảy mươi sáu đồng',
     '361,729,152': 'Ba trăm sáu mươi mốt triệu bảy trăm hai mươi chín nghìn một trăm năm mươi hai đồng'}


def r(loai, pt, tien, dk, han=''):
    return dict(loai=loai, pt=pt, tien=tien, chu=W[tien], dk=dk, han=han)


KY = 'trong vòng 3 ngày kể từ ngày ký hợp đồng'
DATA = {
    88: [r('thanh toán', '100%', '904,322,880', KY, '06/12/2026')],
    85: [r('đặt cọc', '50%', '452,161,440', KY, '06/12/2026'), r('thanh toán', '50%', '452,161,440', 'ngay khi giao hàng đợt 1')],
    87: [r('đặt cọc', '30%', '271,296,864', KY, '06/12/2026'), r('thanh toán', '50%', '452,161,440', 'ngay khi giao hàng đợt 1'),
         r('thanh toán', '20%', '180,864,576', 'trong vòng 5 ngày kể từ ngày nghiệm thu')],
    89: [r('đặt cọc', '50%', '452,161,440', 'trong vòng 2 ngày kể từ ngày ký hợp đồng', '05/12/2026'),
         r('thanh toán', '50%', '452,161,440', 'trong vòng 2 ngày kể từ ngày nghiệm thu')],
    86: [r('đặt cọc', '40%', '361,729,152', KY, '06/12/2026'), r('thanh toán', '40%', '361,729,152', 'ngay khi giao hàng đợt 1'),
         r('thanh toán', '20%', '180,864,576', 'trong vòng 15 ngày kể từ ngày nghiệm thu')],
    103: [r('thanh toán', '30%', '271,296,864', 'trong vòng 7 ngày kể từ ngày ký hợp đồng', '10/12/2026'),
          r('thanh toán', '50%', '452,161,440', 'trong vòng 3 ngày kể từ ngày giao hàng đợt 1'),
          r('thanh toán', '20%', '180,864,576', 'trong vòng 10 ngày kể từ ngày nghiệm thu')],
}


def values(rows):
    v, txt = {}, ''
    for k, x in enumerate(rows, 1):
        t = f'- Thanh toán lần {k}' if len(rows) > 1 else '- Thanh toán'
        txt += (f'<b>{t}:</b> Bên mua {x["loai"]} cho Bên bán {x["pt"]} tổng giá trị hợp đồng, tương đương số tiền là: '
                f'{x["tien"]} đồng (Bằng chữ: {x["chu"]}), {x["dk"]}. <br>')
    v[V[2:-2]] = txt
    for n in range(1, 6):
        x = rows[n - 1] if n <= len(rows) else None
        for k, f in (('LOAI', 'loai'), ('PHAN_TRAM', 'pt'), ('SO_TIEN', 'tien'), ('SO_TIEN_BANG_CHU', 'chu'),
                     ('DIEU_KIEN', 'dk'), ('HAN', 'han'), ('GHI_CHU', None)):
            v[f'THANH_TOAN_DOT_{n}_{k}'] = x[f] if x and f else ''
    td = 'style="border: 1px solid #000; padding: 4px; vertical-align: middle'
    h = ('<table style="width: 100%; border-collapse: collapse;"><thead><tr>'
         + ''.join(f'<th {td}; text-align: center">{c}</th>' for c in
                   ['Đợt', 'Loại', 'Tỷ lệ', 'Số tiền (đồng)', 'Điều kiện thanh toán', 'Hạn', 'Ghi chú']) + '</tr></thead><tbody>')
    for k, x in enumerate(rows, 1):
        h += (f'<tr><td {td}; text-align: center">{k}</td><td {td}">{x["loai"].capitalize()}</td>'
              f'<td {td}; text-align: center">{x["pt"]}</td><td {td}; text-align: right">{x["tien"]}</td>'
              f'<td {td}">{x["dk"]}</td><td {td}; text-align: center">{x["han"]}</td><td {td}"></td></tr>')
    h += (f'<tr><td {td}; text-align: right" colspan="3"><b>Tổng cộng</b></td><td {td}; text-align: right">'
          f'<b>904,322,880</b></td><td {td}" colspan="3"></td></tr></tbody></table>')
    v['BANG_THANH_TOAN'] = h
    return v


def fill(s, v):
    return re.sub(r'\{\{([A-Z0-9_]+)\}\}',
                  lambda m: '<span class="v">' + v[m.group(1)] + '</span>' if m.group(1) in v else m.group(0), s)


def sec(s):
    anchor = min(i for i in (s.find(V), s.find('THANH_TOAN_DOT_1')) if i >= 0)
    a = blockstart(s, s.rfind('3.1', 0, anchor))
    b = blockstart(s, s.find('ĐIỀU 4', anchor))
    assert 0 < a < b, (a, b)
    return s[a:b]


CACH = {1: ('Cách 1 — 1 biến {{THANH_TOAN_CO_DIEU_KIEN}} (đang trên prod)',
            'Số đợt linh hoạt, lời văn đợt chung, xưng "Bên mua / Bên bán".'),
        2: ('Cách 2 — biến từng đợt, giữ lời văn a) b) c) của mẫu',
            'Đọc như HĐ soạn tay, xưng Bên A / Bên B; mẫu cố định số đợt — HĐ nhập ít đợt hơn thì câu thừa in rỗng.'),
        3: ('Cách 3 — 1 biến + bảng {{BANG_THANH_TOAN}}',
            'Câu như cách 1, thêm bảng Đợt · Loại · Tỷ lệ · Số tiền · Điều kiện · Hạn · Ghi chú + Tổng.')}
NAMES = {88: 'HĐ thiết bị – mẫu đơn giản', 85: 'HĐ mua bán vật tư (Phòng Dầu)', 87: 'HĐ thiết bị có lắp đặt, thanh toán từng đợt',
         89: 'HĐ vật tư – mẫu thông thường', 86: 'HĐ dự án', 103: 'HĐ mua bán 3 bên'}
body = ''
for c in (1, 2, 3):
    body += f'<h2>{CACH[c][0]}</h2><p class="sub">{CACH[c][1]}</p><div class="g">'
    for tid, (code, cc, html) in T.items():
        if cc == c:
            n = len(DATA[tid])
            body += (f'<div><h3>#{tid} · {code} — {NAMES[tid]} <span class="n">(HĐ minh hoạ {n} đợt)</span></h3>'
                     f'<div class="doc">{fill(sec(html), values(DATA[tid]))}</div></div>')
    body += '</div>'
css = ('body{font-family:system-ui,sans-serif;margin:20px;color:#222}h1{font-size:19px}h2{font-size:16px;margin:28px 0 2px;border-top:2px solid #cbd5e1;padding-top:14px}'
       '.g{display:grid;grid-template-columns:1fr 1fr;gap:14px}h3{font-size:13.5px;margin:0 0 6px}.n{font-weight:400;color:#6b7280}'
       '.sub{font-size:13px;color:#555;margin:0 0 10px}.doc{font-family:"Times New Roman",serif;border:1px solid #ccc;padding:10px 14px;background:#fff;overflow:hidden}'
       '.doc span{font-size:14.5px!important}.doc table{font-size:13px}.v{background:#fff3c4}.note{background:#f5f7fa;padding:8px 12px;border-radius:6px;font-size:13.5px}')
page = ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>3 cách in phần thanh toán — mỗi cách 2 mẫu</title><style>'
        + css + '</style></head><body><h1>Phần thanh toán HĐ bán — mỗi cách thử trên 2 mẫu</h1>'
        '<div class="note">HĐ minh hoạ 904,322,880 đ. Nền vàng = phần mềm tự điền. Dữ liệu giả lập theo cách ghép chữ của code, chưa in từ HĐ thật. Chỉ Điều 3 hiển thị.</div>'
        + body + '</body></html>')
open(f'{OUT}/chia-6-mau.html', 'w', encoding='utf-8').write(page)
print('o_dien', page.count('class="v"'), 'bien_tt_con', sorted(set(re.findall(r'\{\{THANH_TOAN[A-Z0-9_]*\}\}|\{\{BANG[A-Z_]*\}\}', page))))
