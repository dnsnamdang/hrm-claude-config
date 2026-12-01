# 25/11/2026 — (1) dòng I.2.x / II.2.x mới: đổi về kiểu dòng con thường (không đậm, không nền);
# (2) IX.10 Vận chuyển – Bốc xếp: thêm 6 danh mục (menu ERP Danh mục › Vận chuyển – Bốc xếp) lên đầu nhóm.
import sys, re
from copy import copy as ccopy
from openpyxl import load_workbook
DM = ['Danh mục điểm đầu', 'Danh mục tuyến đường', 'Danh mục nhiên liệu', 'Công thức vận chuyển',
      'Công thức vận chuyển khác', 'Danh mục giá bốc xếp']
F = sys.argv[1]; wb = load_workbook(F); ws = wb['Chi tiết 2 tháng']; MAXC = ws.max_column
A = lambda r: str(ws.cell(r, 1).value).strip() if ws.cell(r, 1).value is not None else None
rom = {A(r): r for r in range(3, ws.max_row + 1) if A(r) in ('I','II','III','IV','IX')}
# mẫu dòng con thường: IV.1.1
ref = next(r for r in range(rom['IV'], ws.max_row) if A(r) == '1.1')
assert not ws.cell(ref, 2).font.b
def restyle(r, src):
    for c in range(1, MAXC + 1): ws.cell(r, c)._style = ccopy(ws.cell(src, c)._style)
n = 0
for sec, nxt in (('I', 'II'), ('II', 'III')):
    for r in range(rom[sec], rom[nxt]):
        if A(r) and re.fullmatch(r'2\.\d+', A(r)): restyle(r, ref); n += 1
# IX.10
g = next(r for r in range(rom['IX'], ws.max_row + 1) if A(r) == '10')
first = g + 1; assert A(first) == '10.1'
src_style = [ccopy(ws.cell(first, c)._style) for c in range(1, MAXC + 1)]
heights = {r: ws.row_dimensions[r].height for r in range(first, ws.max_row + 1)}
ws.insert_rows(first, len(DM))
for r, h in heights.items(): ws.row_dimensions[r + len(DM)].height = h
for i, t in enumerate(DM):
    r = first + i; ws.row_dimensions[r].height = heights[first]
    for c in range(1, MAXC + 1): ws.cell(r, c)._style = ccopy(src_style[c - 1])
    ws.cell(r, 2).value = t
k = 0; r = first
while r <= ws.max_row and A(r) and (A(r).startswith('10.') or r < first + len(DM)):
    k += 1; ws.cell(r, 1).value = f'10.{k}'; r += 1
wb.save(F); print('restyle', n, 'dòng; IX.10 giờ có', k, 'mục')
