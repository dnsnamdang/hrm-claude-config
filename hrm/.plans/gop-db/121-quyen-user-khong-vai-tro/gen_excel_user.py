# -*- coding: utf-8 -*-
"""Bản cho NGƯỜI DÙNG NGHIỆP VỤ: quyen-user-khong-vai-tro.xlsx (#121).

Nguồn: _data/rows.json (menu), _data/result?.json (kết quả kỹ thuật, chỉ dùng để phân loại số liệu),
_data/user?.json (câu chữ cho người dùng). Chạy: python gen_excel_user.py
"""
import glob
import json
import os
from collections import OrderedDict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '_data')
OUT = os.path.join(HERE, 'Nhan-vien-chua-co-vai-tro.xlsx')


def load_map(pattern):
    m = {}
    for f in sorted(glob.glob(os.path.join(DATA, pattern))):
        for r in json.load(open(f, encoding='utf-8')):
            m[r['link']] = r
    return m


rows = json.load(open(os.path.join(DATA, 'rows.json'), encoding='utf-8'))
tech = load_map('result?.json')
text = load_map('user?.json')


def norm(link):
    return (link or '').split('#')[0]


def group_label(r):
    g = r['group']
    if g == '(nút rail)':
        return 'Lối tắt'
    if g == '(Tổng quan)':
        return 'Tổng quan'
    if r['item'] and r['item'] != g:
        return f"{g} › {r['item']}"
    return g


THIN = Side(style='thin', color='BFBFBF')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FILL = PatternFill('solid', fgColor='1F4E79')
HEAD_FONT = Font(bold=True, color='FFFFFF')
SUB_FILL = PatternFill('solid', fgColor='DDEBF7')
TOTAL_FILL = PatternFill('solid', fgColor='FFF3CD')
WRAP = Alignment(wrap_text=True, vertical='top')


def write_table(ws, headers, data, widths, start_row=1):
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=start_row, column=i, value=h)
        c.fill, c.font, c.border = HEAD_FILL, HEAD_FONT, BORDER
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    r = start_row
    for d in data:
        r += 1
        for ci, v in enumerate(d['cells'], 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.border, c.alignment = BORDER, WRAP
            if d.get('fill'):
                c.fill = d['fill']
            if d.get('bold'):
                c.font = Font(bold=True)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    return r


wb = Workbook()
ws_sum = wb.active
ws_sum.title = 'Tóm tắt'
ws_ok = wb.create_sheet('Màn vào được')
ws_no = wb.create_sheet('Màn không vào được')

# ---- Màn vào được (chia khối theo phân hệ) ----
ok_rows, no_rows = [], []
stat = OrderedDict()
cur_sub_ok = cur_sub_no = None
missing = []
for r in rows:
    s = stat.setdefault(r['sub'], OrderedDict([('thay', 0), ('cua_minh', 0), ('chung', 0), ('khac', 0),
                                                ('can_quyen', 0), ('phat_trien', 0)]))
    if not r['link']:
        s['phat_trien'] += 1
        if cur_sub_no != r['sub']:
            cur_sub_no = r['sub']
            no_rows.append({'cells': [r['sub'], '', '', ''], 'fill': SUB_FILL, 'bold': True})
        no_rows.append({'cells': ['', group_label(r), r['name'], 'Đang phát triển, chưa dùng được']})
        continue
    if not r['visible']:
        s['can_quyen'] += 1
        if cur_sub_no != r['sub']:
            cur_sub_no = r['sub']
            no_rows.append({'cells': [r['sub'], '', '', ''], 'fill': SUB_FILL, 'bold': True})
        no_rows.append({'cells': ['', group_label(r), r['name'], 'Không thấy trên menu — cần được cấp quyền']})
        continue
    s['thay'] += 1
    t = tech.get(norm(r['link'])) or {}
    v = t.get('view', '')
    if v == 'Chỉ dữ liệu của mình':
        s['cua_minh'] += 1
    elif v in ('Toàn bộ dữ liệu', 'Theo công ty đang làm (không kiểm quyền)'):
        s['chung'] += 1
    else:
        s['khac'] += 1
    u = text.get(norm(r['link']))
    if not u:
        missing.append(r['link'])
        u = {'xem': '', 'lam': '', 'ghi_chu': ''}
    if cur_sub_ok != r['sub']:
        cur_sub_ok = r['sub']
        ok_rows.append({'cells': [r['sub'], '', '', '', '', ''], 'fill': SUB_FILL, 'bold': True})
    ok_rows.append({'cells': ['', group_label(r), r['name'], u['xem'], u['lam'], u['ghi_chu']]})

write_table(ws_ok, ['Phân hệ', 'Nhóm', 'Màn', 'Vào màn thấy gì', 'Làm được gì', 'Ghi chú'], ok_rows,
            [22, 30, 34, 48, 48, 44])
write_table(ws_no, ['Phân hệ', 'Nhóm', 'Màn', 'Tình trạng'], no_rows, [22, 34, 40, 44])

# ---- Tóm tắt ----
ws_sum['A1'] = 'NHÂN VIÊN CHƯA ĐƯỢC GÁN VAI TRÒ — VÀO ĐƯỢC NHỮNG MÀN NÀO, LÀM ĐƯỢC GÌ'
ws_sum['A1'].font = Font(bold=True, size=14, color='1F4E79')
intro = [
    'Áp dụng cho: nhân viên đã có tài khoản và đăng nhập được, nhưng CHƯA được gán vai trò nào, và không quản lý phòng ban/bộ phận nào.',
    'Cách đọc: sheet "Màn vào được" liệt kê từng màn nhân viên này thấy trên menu, vào màn thấy gì và làm được gì. '
    'Sheet "Màn không vào được" liệt kê các màn bị ẩn (cần được cấp quyền) và các màn đang phát triển.',
    'Nhìn chung: phần lớn các màn vào được chỉ hiện dữ liệu do chính nhân viên đó tạo (đơn từ, phiếu, công việc của mình). '
    'Các bước duyệt và các màn quản lý dữ liệu chung cần được cấp quyền.',
    'Cập nhật theo hệ thống ngày 07/12/2026.',
]
for i, n in enumerate(intro, 3):
    c = ws_sum.cell(row=i, column=1, value=n)
    c.alignment = Alignment(wrap_text=True, vertical='top')
    ws_sum.merge_cells(start_row=i, start_column=1, end_row=i, end_column=7)
    ws_sum.row_dimensions[i].height = 32

hdr = ['Phân hệ', 'Số màn thấy trên menu', 'Trong đó: chỉ thấy dữ liệu của mình',
       'Trong đó: thấy dữ liệu chung', 'Trong đó: màn tổng quan / không có dữ liệu / không mở được',
       'Số màn không thấy (cần cấp quyền)', 'Số màn đang phát triển']
sdata, tot = [], [0] * 6
for name, s in stat.items():
    vals = list(s.values())
    tot = [a + b for a, b in zip(tot, vals)]
    sdata.append({'cells': [name] + vals})
sdata.append({'cells': ['TỔNG CỘNG'] + tot, 'fill': TOTAL_FILL, 'bold': True})
write_table(ws_sum, hdr, sdata, [26, 14, 18, 16, 22, 18, 16], start_row=8)
ws_sum.row_dimensions[8].height = 60
ws_sum.freeze_panes = None

wb.save(OUT)
print('saved', OUT, '| vào được', sum(1 for d in ok_rows if d['cells'][0] == ''),
      '| không vào được', sum(1 for d in no_rows if d['cells'][0] == ''), '| thiếu câu chữ', len(missing))
if missing:
    print('\n'.join(missing[:20]))
