# -*- coding: utf-8 -*-
"""Ảnh cho PHẦN ĐỌC BÁO CÁO (HDSD): từ ảnh thật 10_chitieu.png (capture.js bước chitieu: TK 3348, Chỉ tiêu Dư nợ cuối kỳ, Số tiền từ 50,000,000) ghép cột STT + Mã nhân viên với 6 cột
số VNĐ (bỏ cột Tên, Loại tiền) — bảng đủ cột chèn 6" thì chữ số quá nhỏ. Tọa độ theo khung 2000 px ngang."""
import os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdsd_shots')
im = Image.open(os.path.join(D, '10_chitieu.png')).convert('RGB')
k = im.width / 2000.0
top, bot = int(388 * k), int(748 * k)
parts = [(int(97 * k), int(347 * k)), (int(857 * k), int(1965 * k))]
gap = 24
W = sum(b - a for a, b in parts) + gap * (len(parts) - 1)
out = Image.new('RGB', (W, bot - top), 'white')
d = ImageDraw.Draw(out)
x = 0
for i, (a, b) in enumerate(parts):
    out.paste(im.crop((a, top, b, bot)), (x, 0))
    x += b - a
    if i < len(parts) - 1:
        for y in range(0, bot - top, 16):
            d.line([(x + gap // 2, y), (x + gap // 2, y + 8)], fill=(150, 150, 150), width=3)
        x += gap
out.save(os.path.join(D, '12_read_zoom.png'))
print(out.size)
