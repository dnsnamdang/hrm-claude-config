# 25/11/2026 lượt 2 — Excel (user đã sửa) -> đánh lại STT + chính tả; dựng lại bảng chi tiết HĐ từ Excel;
# căn chỉnh HĐ để in (lề, bảng không tràn lề, khối ký không tách trang).
# Chạy: python3 dong_bo_hop_dong_25_11_lan2.py <file.xlsx> <file.docx>
import re, sys, copy
from openpyxl import load_workbook
import docx
from docx.oxml.ns import qn

XLSX, DOCX = sys.argv[1], sys.argv[2]
ROMAN = ['I','II','III','IV','V','VI','VII','VIII','IX','X']
SPELL = [('huỷ','hủy'),('Huỷ','Hủy'),('xoá','xóa'),('Xoá','Xóa'),('khoá','khóa'),('Khoá','Khóa'),
         ('hoá','hóa'),('Hoá','Hóa'),('tuỳ','tùy'),('Tuỳ','Tùy'),('WorkSpace','Workspace'),
         ('hàng thừa thiếu sau','hàng thừa, thiếu sau'),
         ('Danh mục mua hàng và nhà cung cấp','Danh mục mua hàng'), ('Check-in/check-out','Check-in / check-out')]
def fix(s):
    if not isinstance(s, str): return s
    for a, b in SPELL: s = s.replace(a, b)
    return re.sub(r'\s{2,}', ' ', s).strip()

# ---------- EXCEL ----------
wb = load_workbook(XLSX)
ws = wb['Chi tiết 2 tháng']
changes = []
counters = []
for r in range(3, ws.max_row + 1):
    a, b = ws.cell(r, 1).value, ws.cell(r, 2).value
    if a is None: continue
    a = str(a).strip()
    if a in ROMAN:
        counters = []
    else:
        depth = a.count('.')            # 0 => "1", 1 => "1.1", ...
        counters = counters[:depth + 1]
        while len(counters) < depth + 1: counters.append(0)
        counters[depth] += 1
        new = '.'.join(map(str, counters))
        if new != a:
            changes.append(f'STT dòng {r}: {a} -> {new}')
            ws.cell(r, 1).value = new
    nb = fix(b)
    if nb != b:
        changes.append(f'Chữ dòng {r}: {b!r} -> {nb!r}')
        ws.cell(r, 2).value = nb
if changes:
    wb.save(XLSX)   # Excel tự tính lại công thức khi mở

# tự tính cột D (chỉ có =Dn và =SUM(...))
_memo = {}
def val(r):
    if r in _memo: return _memo[r]
    v = ws.cell(r, 4).value
    if isinstance(v, str) and v.startswith('='):
        tot = 0
        for part in re.sub(r'^=(SUM\()?|\)$', '', v).split(','):
            m = re.fullmatch(r'D(\d+)(?::D(\d+))?', part.strip())
            assert m, v
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            tot += sum((val(x) or 0) for x in range(a, b + 1))
        v = tot
    _memo[r] = v
    return v
rows = []
for r in range(3, ws.max_row + 1):
    a = ws.cell(r, 1).value
    if a is None:
        if ws.cell(r, 2).value == 'TỔNG CỘNG': total = val(r)
        continue
    rows.append([str(a).strip(), ws.cell(r, 2).value, val(r)])

# chữ dùng cho HĐ: bỏ ghi chú nội bộ
def hd_text(stt, text):
    t = text
    t = t.replace('(DNS không tính phí)', '(không tính phí)')
    t = t.replace('Đã làm và đưa vào sử dụng các chức năng của quản lý phòng họp lên cổng chính',
                  'Xây dựng và đưa vào sử dụng các chức năng quản lý phòng họp trên cổng chính')
    if stt in ROMAN:
        t = re.sub(r'\s*\((Phần này|DNS cam kết)[^)]*\)', '', t).strip().upper()
    return t

# dòng có con?
def has_child(i):
    s = rows[i][0]
    if i + 1 >= len(rows): return False
    n = rows[i + 1][0]
    if s in ROMAN: return True
    return n not in ROMAN and n.startswith(s + '.')
in_vii3 = False
fmt = lambda v: '' if v is None else f'{int(round(v)):,}'.replace(',', '.')

# ---------- DOCX ----------
d = docx.Document(DOCX)
t = d.tables[2]
trs = [r._tr for r in t.rows]
txt = lambda tr: [''.join(x.text or '' for x in tc.iter(qn('w:t'))).strip() for tc in tr.findall(qn('w:tc'))]
def find(pred):
    for tr in trs:
        if pred(txt(tr)): return tr
    raise SystemExit('không thấy mẫu dòng')
def bold_of(tr):
    tc = tr.findall(qn('w:tc'))[1]; rp = tc.find('.//' + qn('w:rPr'))
    return rp is not None and rp.find(qn('w:b')) is not None, rp is not None and rp.find(qn('w:i')) is not None
T = {}
for tr in trs:
    s, c = txt(tr)[0], txt(tr)[1]
    if s == 'STT' or c == 'TỔNG CỘNG': continue
    depth = 'R' if s in ROMAN else str(min(s.count('.'), 2))
    b, i = bold_of(tr)
    T.setdefault((depth, b), tr)
hdr = trs[0]; tong = find(lambda x: x[1] == 'TỔNG CỘNG')
def tpl(stt, parent):
    if stt in ROMAN: return T[('R', True)]
    dp = str(min(stt.count('.'), 2))
    for key in [(dp, parent), (dp, not parent), ('2', False)]:
        if key in T: return T[key]
def set_cell(tc, text):
    ps = tc.findall(qn('w:p'))
    for p in ps[1:]: tc.remove(p)
    rs = ps[0].findall(qn('w:r'))
    if not rs:
        return
    for r in rs[1:]: ps[0].remove(r)
    ts = rs[0].findall(qn('w:t'))
    for x in ts[1:]: rs[0].remove(x)
    if not ts:
        ts = [rs[0].makeelement(qn('w:t'), {})]; rs[0].append(ts[0])
    ts[0].text = text
    ts[0].set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
def mkrow(base, cells):
    tr = copy.deepcopy(base)
    tcs = tr.findall(qn('w:tc'))
    for tc, v in zip(tcs, cells):
        if tc.find('.//' + qn('w:r')) is None:     # ô trống trong mẫu: mượn run của ô bên cạnh
            src = tcs[1].find('.//' + qn('w:r'))
            tc.find(qn('w:p')).append(copy.deepcopy(src))
        set_cell(tc, v)
    return tr

new = [copy.deepcopy(hdr), mkrow(tong, ['', 'TỔNG CỘNG', fmt(total)])]
cur_roman = None
for i, (stt, text, val) in enumerate(rows):
    if stt in ROMAN: cur_roman = stt
    parent = has_child(i)
    v = val
    if cur_roman == 'VII' and stt.startswith('3.') and v is None: v = 0
    new.append(mkrow(tpl(stt, parent), [stt, hd_text(stt, text), fmt(v) if v is not None else '']))
tbl = t._tbl
for tr in trs: tbl.remove(tr)
for tr in new: tbl.append(tr)

# ---------- căn chỉnh để in ----------
TW = lambda cm: int(round(cm * 567))
sect = d.sections[0]
pg = sect._sectPr.find(qn('w:pgMar'))
pg.set(qn('w:top'), str(TW(2))); pg.set(qn('w:bottom'), str(TW(2)))
pg.set(qn('w:left'), str(TW(2.5))); pg.set(qn('w:right'), str(TW(1.5)))
pg.set(qn('w:header'), str(TW(1))); pg.set(qn('w:footer'), str(TW(1)))
pgw = int(sect._sectPr.find(qn('w:pgSz')).get(qn('w:w')))
text_w = pgw - TW(2.5) - TW(1.5)

def fit_table(tb, widths=None):
    tblPr = tb.tblPr
    grid = tb.find(qn('w:tblGrid')).findall(qn('w:gridCol'))
    old = [int(g.get(qn('w:w'))) for g in grid]
    if widths is None:
        k = text_w / sum(old)
        if k >= 1: return
        widths = [int(w * k) for w in old]; widths[-1] += text_w - sum(widths)
    for g, w in zip(grid, widths): g.set(qn('w:w'), str(w))
    tw = tblPr.find(qn('w:tblW')); tw.set(qn('w:w'), str(sum(widths))); tw.set(qn('w:type'), 'dxa')
    ind = tblPr.find(qn('w:tblInd'))
    if ind is not None: ind.set(qn('w:w'), '0'); ind.set(qn('w:type'), 'dxa')
    for tr in tb.findall(qn('w:tr')):
        ci = 0
        for tc in tr.findall(qn('w:tc')):
            pr = tc.find(qn('w:tcPr')); span = 1
            if pr is not None and pr.find(qn('w:gridSpan')) is not None:
                span = int(pr.find(qn('w:gridSpan')).get(qn('w:val')))
            w = sum(widths[ci:ci + span]); ci += span
            if pr is not None and pr.find(qn('w:tcW')) is not None:
                pr.find(qn('w:tcW')).set(qn('w:w'), str(w)); pr.find(qn('w:tcW')).set(qn('w:type'), 'dxa')
for i, tb in enumerate(d.tables):
    if i == 2: fit_table(tb._tbl, [900, text_w - 900 - 1600, 1600])
    else: fit_table(tb._tbl)

# khối chữ ký không tách trang, dính với đoạn 15.7
sig = d.tables[3]._tbl
for tr in sig.findall(qn('w:tr')):
    trPr = tr.find(qn('w:trPr'))
    if trPr is None: trPr = tr.makeelement(qn('w:trPr'), {}); tr.insert(0, trPr)
    if trPr.find(qn('w:cantSplit')) is None: trPr.append(trPr.makeelement(qn('w:cantSplit'), {}))
prev = sig.getprevious()
while prev is not None and prev.tag == qn('w:p'):
    pPr = prev.find(qn('w:pPr'))
    if pPr is None: pPr = prev.makeelement(qn('w:pPr'), {}); prev.insert(0, pPr)
    if pPr.find(qn('w:keepNext')) is None: pPr.insert(0, pPr.makeelement(qn('w:keepNext'), {}))
    if ''.join(x.text or '' for x in prev.iter(qn('w:t'))).strip(): break
    prev = prev.getprevious()
d.save(DOCX)
print('\n'.join(changes)); print('HĐ:', len(rows), 'dòng; tổng', fmt(total), '; khổ chữ', text_w)
