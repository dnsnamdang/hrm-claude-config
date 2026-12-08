# -*- coding: utf-8 -*-
"""Dựng file thử Import (hdsd_shots/import_test.xlsx) từ file mẫu tải ở bước `capture.js template`:
giữ 2 dòng tiêu đề + gợi ý, thay dữ liệu bằng dòng đúng lẫn dòng lỗi để ảnh "sau Validate" thấy lý do lỗi.
Chỉ dùng Load lên bảng + Validate (không ghi dữ liệu). Chạy: python make_import_test.py"""
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [  # STT, Mã NCC, Mã ĐKGH, Địa điểm giao hàng, Cảng đi, Trạng thái
    [1, '20TTHPGI-27', 'FOB', 'Kho tài liệu mẫu 01', '', 'Hoạt động'],
    [2, 'NCC_KHONG_CO', 'FOB', 'Kho tài liệu mẫu 02', '', ''],
    [3, '20TTHPGI-27', '', '', '', 'Tạm dừng'],
    [4, '20TTHPGI-27', 'FOB', 'Kho tài liệu mẫu 01', '', 'Hoạt động'],
    [5, '20TTHPGI-27', 'DAP', '', 'Cảng không có', ''],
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
