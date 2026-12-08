# -*- coding: utf-8 -*-
"""Dựng file thử Import (hdsd_shots/import_test.xlsx) từ file mẫu tải ở bước `capture.js template`:
giữ 2 dòng tiêu đề + gợi ý, thay dữ liệu bằng dòng đúng lẫn dòng lỗi để ảnh "sau Validate" thấy lý do lỗi.
Chỉ dùng Load lên bảng + Validate (không ghi dữ liệu). Chạy: python make_import_test.py"""
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [  # STT, Tên cảng, Là cảng đến, Nhóm cảng đến, Trạng thái
    [1, 'Cảng tài liệu mẫu 01', 'Có', 'Hồ Chí Minh', 'Hoạt động'],
    [2, 'Cảng tài liệu mẫu 02', 'Không', '', ''],
    [3, 'Cảng Hải Phòng', 'Không', '', 'Hoạt động'],
    [4, '', 'Có', '', 'Tạm dừng'],
    [5, 'Cảng tài liệu mẫu 01', 'Có', 'Đà Nẵng', 'Hoạt động'],
]
wb = openpyxl.load_workbook(os.path.join(HERE, 'hdsd_shots', 'template.xlsx'))
ws = wb.active
for r in range(3, ws.max_row + 1):
    for c in range(1, ws.max_column + 1):
        ws.cell(r, c).value = None
for i, row in enumerate(ROWS):
    for j, v in enumerate(row):
        ws.cell(3 + i, 1 + j).value = v
wb.save(os.path.join(HERE, 'hdsd_shots', 'import_test.xlsx'))
print('OK import_test.xlsx', len(ROWS), 'dòng')
