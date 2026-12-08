# -*- coding: utf-8 -*-
"""Dựng file thử Import (hdsd_shots/import_test.xlsx) từ file mẫu tải ở bước `capture.js template`:
giữ 2 dòng tiêu đề + gợi ý, thay dữ liệu bằng dòng đúng lẫn dòng lỗi để ảnh "sau Validate" thấy lý do lỗi.
Chỉ dùng Load lên bảng + Validate (không ghi dữ liệu). Chạy: python make_import_test.py"""
import os
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [  # STT, Mã loại hình, Tên loại hình, Khai kết hợp, Hướng dẫn sử dụng, Ghi chú, Trạng thái
    [1, 'DOC-LH01', 'Loại hình tài liệu mẫu 01', 'Không', 'Dùng cho hàng nhập kinh doanh', '', 'Hoạt động'],
    [2, 'DOC-LH02', 'Loại hình tài liệu mẫu 02', 'Có', '', 'Ghi chú mẫu', ''],
    [3, 'A11', 'Loại hình tài liệu mẫu 03', '', '', '', ''],
    [4, 'Loại @04', '', 'Chưa rõ', '', '', 'Tạm dừng'],
    [5, 'DOC-LH01', 'Loại hình tài liệu mẫu 05', 'Không', '', '', 'Hoạt động'],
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
