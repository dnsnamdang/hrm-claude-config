"""Dựng trang so sánh 3 cách in phần thanh toán của HD-02A (dữ liệu minh hoạ, mô phỏng ContractPrintService).
Chạy: python3 -I dung-trang.py <thư mục mau-in-thanh-toan-20261203>
"""
import sys, re

D = sys.argv[1]
c1 = open(f'{D}/moi/87-HD-02A.html', encoding='utf-8').read()
c2 = open(f'{D}/so-sanh/87-HD-02A-cach2.html', encoding='utf-8').read()
c3 = open(f'{D}/so-sanh/87-HD-02A-cach3.html', encoding='utf-8').read()

R3 = [dict(loai='đặt cọc', pt='30%', tien='271,296,864', chu='Hai trăm bảy mươi mốt triệu hai trăm chín mươi sáu nghìn tám trăm sáu mươi tư đồng', dk='trong vòng 3 ngày kể từ ngày ký hợp đồng', han='06/12/2026'),
      dict(loai='thanh toán', pt='50%', tien='452,161,440', chu='Bốn trăm năm mươi hai triệu một trăm sáu mươi mốt nghìn bốn trăm bốn mươi đồng', dk='ngay khi giao hàng đợt 1', han=''),
      dict(loai='thanh toán', pt='20%', tien='180,864,576', chu='Một trăm tám mươi triệu tám trăm sáu mươi tư nghìn năm trăm bảy mươi sáu đồng', dk='trong vòng 5 ngày kể từ ngày nghiệm thu', han='')]
R2 = [dict(R3[0], pt='50%', tien='452,161,440', chu=R3[1]['chu']),
      dict(R3[1], dk='trong vòng 5 ngày kể từ ngày nghiệm thu')]


def values(rows):
    v, txt = {}, ''
    for k, r in enumerate(rows, 1):
        t = f'- Thanh toán lần {k}' if len(rows) > 1 else '- Thanh toán'
        txt += (f'<b>{t}:</b> Bên mua {r["loai"]} cho Bên bán {r["pt"]} tổng giá trị hợp đồng, tương đương số tiền là: '
                f'{r["tien"]} đồng (Bằng chữ: {r["chu"]}), {r["dk"]}. <br>')
    v['THANH_TOAN_CO_DIEU_KIEN'] = txt
    for n in range(1, 6):
        r = rows[n - 1] if n <= len(rows) else None
        for k, f in (('LOAI', 'loai'), ('PHAN_TRAM', 'pt'), ('SO_TIEN', 'tien'), ('SO_TIEN_BANG_CHU', 'chu'),
                     ('DIEU_KIEN', 'dk'), ('HAN', 'han'), ('GHI_CHU', None)):
            v[f'THANH_TOAN_DOT_{n}_{k}'] = r[f] if r and f else ''
    td = 'style="border: 1px solid #000; padding: 4px; vertical-align: middle'
    h = ('<table style="width: 100%; border-collapse: collapse;"><thead><tr>'
         + ''.join(f'<th {td}; text-align: center">{x}</th>' for x in
                   ['Đợt', 'Loại', 'Tỷ lệ', 'Số tiền (đồng)', 'Điều kiện thanh toán', 'Hạn', 'Ghi chú'])
         + '</tr></thead><tbody>')
    for k, r in enumerate(rows, 1):
        h += (f'<tr><td {td}; text-align: center">{k}</td><td {td}">{r["loai"].capitalize()}</td>'
              f'<td {td}; text-align: center">{r["pt"]}</td><td {td}; text-align: right">{r["tien"]}</td>'
              f'<td {td}">{r["dk"]}</td><td {td}; text-align: center">{r["han"]}</td><td {td}"></td></tr>')
    h += (f'<tr><td {td}; text-align: right" colspan="3"><b>Tổng cộng</b></td><td {td}; text-align: right">'
          f'<b>904,322,880</b></td><td {td}" colspan="3"></td></tr></tbody></table>')
    v['BANG_THANH_TOAN'] = h
    return v


def fill(s, v):
    return re.sub(r'\{\{([A-Z0-9_]+)\}\}',
                  lambda m: '<span class="v">' + v[m.group(1)] + '</span>' if m.group(1) in v else m.group(0), s)


def blockstart(s, i):
    return max(s.rfind('<p', 0, i), s.rfind('<div', 0, i))


def sec(s):
    a = blockstart(s, s.rfind('3.1', 0, s.find('{{TK_CONG_TY}}')))
    b = blockstart(s, s.find('ĐIỀU 4', a))
    assert 0 < a < b, (a, b)
    return s[a:b]


cols = [('Cách 1 — 1 biến (đang trên prod)', 'Số đợt linh hoạt; lời văn đợt chung chung, xưng "Bên mua/Bên bán".', fill(sec(c1), values(R3))),
        ('Cách 2 — biến từng đợt, giữ lời văn a) b) c)', 'Lời văn riêng từng lần, xưng Bên A/Bên B; cố định 3 đợt.', fill(sec(c2), values(R3))),
        ('Cách 3 — cách 1 + bảng tổng hợp', 'Câu như cách 1, thêm bảng Đợt · Loại · Tỷ lệ · Số tiền · Điều kiện · Hạn.', fill(sec(c3), values(R3)))]
extra = fill(sec(c2), values(R2))
css = ('body{font-family:system-ui,sans-serif;margin:20px;color:#222}h1{font-size:19px}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}'
       'h2{font-size:15px;margin:0 0 4px}.sub{font-size:12.5px;color:#555;margin:0 0 8px;min-height:32px}'
       '.doc{font-family:"Times New Roman",serif;border:1px solid #ccc;padding:10px 14px;background:#fff;overflow:hidden}.doc span{font-size:14.5px!important}'
       '.doc table{font-size:13px}.v{background:#fff3c4}.warn{margin-top:28px;max-width:640px}.note{background:#f5f7fa;padding:8px 12px;border-radius:6px;font-size:13.5px;margin-bottom:14px}')
page = ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>So sánh 3 cách in phần thanh toán — HD-02A</title><style>' + css + '</style></head><body>'
        '<h1>HD-02A — Điều 3 in theo 3 cách (HĐ minh hoạ 904,322,880 đ, 3 đợt)</h1>'
        '<div class="note">Nền vàng = giá trị phần mềm tự điền. Dữ liệu minh hoạ, chưa in từ HĐ thật.</div><div class="g">'
        + ''.join(f'<div><h2>{t}</h2><p class="sub">{s}</p><div class="doc">{h}</div></div>' for t, s, h in cols)
        + '</div><div class="warn"><h2>Cách 2 khi HĐ chỉ nhập 2 đợt (50% + 50%)</h2><p class="sub">Câu c) vẫn in nhưng các chỗ biến rỗng — kinh doanh phải xoá tay trên HĐ.</p><div class="doc">'
        + extra + '</div></div></body></html>')
open(f'{D}/so-sanh/so-sanh-3-cach.html', 'w', encoding='utf-8').write(page)
left = re.findall(r'\{\{[A-Z0-9_ ]+\}\}', page)
print('o_dien', page.count('class="v"'), 'bien_con_lai', sorted(set(left)))
