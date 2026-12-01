# 25/11/2026 — Đồng bộ Excel báo giá với bảng chi tiết HĐ 25.11.26/HĐTKPM
#  - Excel: bỏ mục I (Nâng cấp tổng thể — không có trong HĐ), đánh lại La Mã II..X -> I..IX,
#    VII.3.1.x đánh lại liền 1..4, mục Mua hàng thay 4 dòng bằng danh sách đủ theo menu ERP.
#  - HĐ: mục VIII Mua hàng thay 4 dòng bằng cùng danh sách.
# Chạy: python3 dong_bo_hop_dong_25_11.py <file.xlsx> <file.docx>
import re, sys, copy
from copy import copy as ccopy
from openpyxl import load_workbook
import docx

XLSX, DOCX = sys.argv[1], sys.argv[2]

# Danh sách màn Mua hàng — rà từ menu ERP (resources/views/layouts/topmenubar.blade.php, origin/gop_db)
MUA_HANG = [
 ('Danh mục mua hàng và nhà cung cấp', [
  'Danh mục nhà cung cấp trong nước', 'Danh mục nhà cung cấp nước ngoài', 'Danh mục nhóm nhà cung cấp',
  'Danh mục cảng đến – cảng đi', 'Danh mục điều kiện giao hàng', 'Danh mục địa chỉ lấy hàng',
  'Danh mục loại hình xuất nhập khẩu', 'Danh mục đơn vị thu ngân sách', 'Danh mục thu nộp ngân sách',
  'Danh mục quy cách vận chuyển', 'Danh mục chi phí phải trả', 'Danh mục hợp đồng mua đầu kỳ']),
 ('Tiếp nhận đặt hàng', ['Phiếu yêu cầu đặt hàng']),
 ('Mua hàng nhập khẩu', [
  'Yêu cầu đặt hàng nhập khẩu', 'Luồng mua nhập khẩu, luồng mua nhập khẩu cần tổng hợp', 'Đơn hỏi hàng – PO',
  'PI theo nhà cung cấp', 'Tổng hợp PI', 'Hợp đồng mua hàng', 'Phụ lục bổ sung hợp đồng mua hàng',
  'Phụ lục giảm hợp đồng mua hàng', 'Invoice', 'Tờ khai hải quan', 'Phiếu báo hàng về',
  'Phiếu tổng hợp chi phí nhập khẩu']),
 ('Vận chuyển quốc tế', [
  'Phiếu yêu cầu vận chuyển quốc tế', 'Tổng hợp giá vận chuyển quốc tế', 'Đơn hàng vận chuyển quốc tế']),
 ('Bảo hiểm hàng nhập khẩu', [
  'Hợp đồng nguyên tắc mua bảo hiểm', 'Phiếu yêu cầu bảo hiểm', 'Tổng hợp đơn bảo hiểm',
  'Tổng hợp phiếu báo sau', 'Tổng hợp phụ lục bổ sung', 'Phiếu yêu cầu hạch toán mua bảo hiểm']),
 ('Mua hàng trong nước – hãng', [
  'Yêu cầu đặt hàng trong nước theo hãng', 'Luồng mua trong nước theo hãng', 'Đơn hỏi hàng – PO',
  'Danh sách PI', 'PI theo nhà cung cấp', 'Hợp đồng nguyên tắc', 'Đơn hàng nguyên tắc', 'Hợp đồng mua hàng',
  'Phụ lục bổ sung hợp đồng mua hàng', 'Phiếu báo hàng về']),
 ('Mua hàng trong nước – tự do', [
  'Yêu cầu đặt hàng trong nước tự do', 'Tổng hợp luồng mua trong nước tự do', 'Đơn hỏi hàng – PO',
  'PI theo nhà cung cấp', 'Danh sách PI', 'Hợp đồng mua hàng', 'Phụ lục bổ sung hợp đồng mua hàng',
  'Phiếu báo hàng về']),
 ('Mua ngoài', [
  'Yêu cầu đặt hàng mua ngoài', 'Hợp đồng mua hàng ngoài', 'Phụ lục bổ sung hợp đồng mua hàng ngoài',
  'Phụ lục giảm hợp đồng mua hàng ngoài', 'Phiếu báo hàng về']),
 ('Mua dịch vụ', ['Phiếu yêu cầu mua dịch vụ', 'Hợp đồng mua dịch vụ']),
 ('Hãng bảo hành', [
  'Phiếu yêu cầu hãng bảo hành', 'Thư yêu cầu bảo hành', 'Phiếu xác nhận bảo hành',
  'Tổng hợp tình trạng trả hàng bảo hành']),
 ('Xử lý hàng thiếu nhập kho', ['Phiếu xử lý hàng thiếu nhập kho', 'Tình trạng trả hàng thiếu nhập kho']),
 ('Phân công phụ trách thương hiệu – hãng sản xuất', [
  'Phân công phòng phụ trách thương hiệu – hãng sản xuất', 'Phân công người phụ trách thương hiệu – hãng sản xuất']),
 ('Báo cáo mua hàng', [
  'Báo cáo tổng hợp duyệt giá hàng mua ngoài', 'Báo cáo chi tiết duyệt giá hàng mua ngoài',
  'Báo cáo hàng đã xác nhận bảo hành', 'Cảnh báo hàng cần giao', 'Cảnh báo hợp đồng đến hạn thanh toán',
  'Báo cáo doanh số nhập mua hàng', 'Báo cáo doanh số đặt hàng nhà cung cấp', 'Báo cáo biến động giá nhập mua',
  'Báo cáo chi phí đặt hàng theo hợp đồng', 'Danh sách cần hạch toán chi phí vận chuyển nhanh',
  'Báo cáo danh sách hàng hóa theo hãng sản xuất', 'Báo cáo tiến độ đặt hàng theo nhân viên',
  'Cảnh báo đặt hàng tồn kho', 'Hàng không cảnh báo đặt tồn kho', 'Báo cáo luân chuyển hàng hóa',
  'Báo cáo chi tiết công nợ nhà cung cấp trong nước', 'Báo cáo chi tiết công nợ nhà cung cấp nước ngoài',
  'Bảng đối chiếu công nợ nhà cung cấp trong nước', 'Bảng đối chiếu công nợ nhà cung cấp nước ngoài',
  'Báo cáo phân công phòng phụ trách thương hiệu – hãng sản xuất',
  'Báo cáo thương hiệu – hãng sản xuất theo nhân viên, phòng ban phụ trách']),
]
def mua_hang_rows():
    out = []
    for gi, (g, items) in enumerate(MUA_HANG, 1):
        out.append((str(gi), g, 'group'))
        for ii, it in enumerate(items, 1):
            out.append((f'{gi}.{ii}', it, 'item'))
    return out

ROMAN = ['I','II','III','IV','V','VI','VII','VIII','IX','X']

# ================= EXCEL =================
wb = load_workbook(XLSX)
ws = wb['Chi tiết 2 tháng']
MAXC = ws.max_column
def snap(r):
    return {'h': ws.row_dimensions[r].height,
            'cells': [(c.value, ccopy(c._style), c.hyperlink.target if c.hyperlink else None) for c in ws[r][:MAXC]]}
old = {r: snap(r) for r in range(3, ws.max_row + 1)}
A = lambda r: old[r]['cells'][0][0]
B = lambda r: old[r]['cells'][1][0]

# tìm mốc
r_I = next(r for r in old if A(r) == 'I')
r_II = next(r for r in old if A(r) == 'II')
r_IX = next(r for r in old if A(r) == 'IX')
r_X = next(r for r in old if A(r) == 'X')
assert 'Mua hàng' in B(r_IX) and 'Nâng cấp tổng thể' in B(r_I)
tpl_group, tpl_item = old[r_X + 1], old[r_X + 2]   # "1 Danh mục kho" / "1.1 Danh mục kho vật lý"

seq = []   # (old_row or None, snapshot)
for r in range(3, ws.max_row + 1):
    if r_I <= r < r_II: continue                      # bỏ mục I
    if r_IX < r < r_X: continue                       # 4 dòng Mua hàng cũ
    seq.append((r, copy.deepcopy(old[r])))
    if r == r_IX:
        for stt, text, kind in mua_hang_rows():
            s = copy.deepcopy(tpl_group if kind == 'group' else tpl_item)
            s['cells'] = [(None, st, None) for (_, st, _) in s['cells']]
            s['cells'][0] = (stt, s['cells'][0][1], None)
            s['cells'][1] = (text, s['cells'][1][1], None)
            seq.append((None, s))

rowmap = {}
for i, (r, _) in enumerate(seq):
    if r: rowmap[r] = 3 + i

def remap(f):
    if not isinstance(f, str) or not f.startswith('='): return f
    def rep(m):
        col, row = m.group(1), int(m.group(2))
        return f'{col}{rowmap[row]}' if row in rowmap else m.group(0)
    return re.sub(r"(?<![A-Za-z'!])([A-Z])(\d+)\b", rep, f)

# renumber La Mã + VII.3.1.x
sub31 = {'3.1.1':'3.1.1','3.1.4':'3.1.2','3.1.5':'3.1.3','3.1.6':'3.1.4'}
in_VIII_old = False
for r, s in seq:
    a = s['cells'][0][0]
    if a in ROMAN:
        in_VIII_old = (a == 'VIII')
        s['cells'][0] = (ROMAN[ROMAN.index(a) - 1], *s['cells'][0][1:])
    elif in_VIII_old and a in sub31:
        s['cells'][0] = (sub31[a], *s['cells'][0][1:])

# tổng cộng: bỏ D3 (mục I) khỏi SUM
for r, s in seq:
    v = s['cells'][3][0]
    if r is not None and isinstance(v, str) and v.startswith('=SUM(D3,'):
        s['cells'][3] = ('=SUM(' + v[len('=SUM(D3,'):], *s['cells'][3][1:])

# ghi lại
last = ws.max_row
for r in range(3, last + len(seq) + 5):
    ws.row_dimensions[r].height = None
    for c in ws[r][:MAXC]:
        c.value = None; c.hyperlink = None; c.style = 'Normal'
for i, (r, s) in enumerate(seq):
    rr = 3 + i
    ws.row_dimensions[rr].height = s['h']
    for ci, (v, st, link) in enumerate(s['cells'], 1):
        c = ws.cell(rr, ci)
        c._style = ccopy(st)
        c.value = remap(v)
        if link: c.hyperlink = link
ws.freeze_panes = 'A3'

# sheet Tổng hợp
ws2 = wb['Tổng hợp']
rows2 = [(ws2.cell(r,1).value, ws2.cell(r,2).value) for r in range(2, ws2.max_row + 1)]
assert rows2[0][0].startswith('I. Nâng cấp')
styles2 = {r: [ccopy(ws2.cell(r,c)._style) for c in (1,2)] for r in range(2, ws2.max_row + 1)}
for r in range(2, ws2.max_row + 1):
    for c in (1,2): ws2.cell(r,c).value = None
new2 = rows2[1:]
for i, (a, b) in enumerate(new2):
    r = 2 + i
    if isinstance(a, str):
        m = re.match(r'^([IVX]+)\. (.*)$', a, re.S)
        if m: a = f'{ROMAN[ROMAN.index(m.group(1)) - 1]}. {m.group(2)}'
    if isinstance(b, str) and b.startswith('='):
        b = re.sub(r"'Chi tiết 2 tháng'!D(\d+)", lambda m: f"'Chi tiết 2 tháng'!D{rowmap[int(m.group(1))]}", b)
        if b.startswith('=SUM(B2:B'): b = '=SUM(B2:B10)'
    ws2.cell(r,1).value, ws2.cell(r,2).value = a, b
    for c, st in zip((1,2), styles2[r + 1]): ws2.cell(r,c)._style = st

# sheet Drive: sửa tham chiếu mục VIII -> VII
ws3 = wb['Drive chưa có trong VIII']
for row in ws3.iter_rows():
    for c in row:
        if isinstance(c.value, str):
            c.value = c.value.replace('VIII.3.2.1', 'VII.3.2.1').replace('VIII.1.3', 'VII.1.3')
ws3.title = 'Drive chưa có trong VII'
wb.save(XLSX)

# ================= DOCX =================
d = docx.Document(DOCX)
t = d.tables[2]
rows = list(t.rows)
txt = lambda r: (r.cells[0].text.strip(), r.cells[1].text.strip())
i_VIII = next(i for i, r in enumerate(rows) if txt(r)[0] == 'VIII')
i_IX = next(i for i, r in enumerate(rows) if txt(r)[0] == 'IX')
assert 'MUA HÀNG' in txt(rows[i_VIII])[1]
tg, ti = rows[i_IX + 1]._tr, rows[i_IX + 2]._tr   # mẫu dòng nhóm / dòng con của mục IX
def set_cell(tc, text):
    ps = tc.findall('.//' + docx.oxml.ns.qn('w:p'))
    for p in ps[1:]: p.getparent().remove(p)
    rs = ps[0].findall(docx.oxml.ns.qn('w:r'))
    for r in rs[1:]: ps[0].remove(r)
    ts = rs[0].findall(docx.oxml.ns.qn('w:t'))
    for x in ts[1:]: rs[0].remove(x)
    ts[0].text = text
for r in rows[i_VIII + 1:i_IX]:
    r._tr.getparent().remove(r._tr)
anchor = rows[i_VIII]._tr
for stt, text, kind in mua_hang_rows():
    tr = copy.deepcopy(tg if kind == 'group' else ti)
    tcs = tr.findall(docx.oxml.ns.qn('w:tc'))
    set_cell(tcs[0], stt); set_cell(tcs[1], text)
    # cột Thành tiền để trống
    for p in tcs[2].findall('.//' + docx.oxml.ns.qn('w:t')): p.text = ''
    anchor.addnext(tr); anchor = tr
d.save(DOCX)
print('OK', len(mua_hang_rows()), 'dòng Mua hàng')
