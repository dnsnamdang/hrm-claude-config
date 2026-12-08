# -*- coding: utf-8 -*-
"""Dựng ảnh xem nhanh nội dung file Excel thật đã tải về (capture.js bước exportx) -> hdsd_shots/14_export_file.png.
Xuất Excel tải thẳng file, màn hình không có thông báo -> HDSD/SRS cần ảnh nội dung file. Chỉ vẽ lại đúng ô trong file."""
import os
import openpyxl
from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdsd_shots')
SRC = os.path.join(D, 'bao-cao-phan-cong-phong-phu-trach-thuong-hieu-hang-san-xuat.xlsx')
ws = openpyxl.load_workbook(SRC).active
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 22)
COLW = [90, 520, 350, 420, 350, 420]
RH = 40
HEAD_W = 60
rows = list(ws.iter_rows(min_row=1, max_row=ws.max_row, values_only=True))
W = HEAD_W + sum(COLW) + 2
H = RH * (len(rows) + 1) + 2
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)
grid = (200, 200, 200)
# hàng tên cột A..F
d.rectangle([0, 0, W, RH], fill=(240, 240, 240))
x = HEAD_W
for i, w in enumerate(COLW):
    d.rectangle([x, 0, x + w, RH], outline=grid)
    d.text((x + w / 2 - 6, 8), 'ABCDEF'[i], font=F, fill=(90, 90, 90))
    x += w
merged = {(m.min_row, m.min_col): m.max_col for m in ws.merged_cells.ranges}
for r, vals in enumerate(rows, start=1):
    y = RH * r
    d.rectangle([0, y, HEAD_W, y + RH], fill=(240, 240, 240), outline=grid)
    d.text((14, y + 8), str(r), font=F, fill=(90, 90, 90))
    x = HEAD_W
    c = 1
    while c <= len(COLW):
        last = merged.get((r, c), c)
        w = sum(COLW[c - 1:last])
        d.rectangle([x, y, x + w, y + RH], outline=grid)
        v = vals[c - 1]
        if v is not None:
            cell = ws.cell(r, c)
            font = FB if cell.font and cell.font.b else F
            s = str(v)
            tw = d.textlength(s, font=font)
            center = r <= 3 or c == 1
            tx = x + (w - tw) / 2 if center else x + 8
            d.text((tx, y + 8), s, font=font, fill=(0, 0, 0))
        x += w
        c = last + 1
img.save(os.path.join(D, '14_export_file.png'))
print(img.size)
