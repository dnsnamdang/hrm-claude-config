# -*- coding: utf-8 -*-
"""Ảnh phóng to cho PHẦN ĐỌC BÁO CÁO (HDSD): ghép cột STT + Số chứng từ + nhãn dòng tổng + Phát sinh nợ/có + Tài khoản đối ứng
từ ảnh chụp thật 12_read_zoom_full.png (capture.js bước zoom; mốc cột ghi trong hdsd_shots/_log.txt) — bảng 11 cột chèn 6"
thì chữ số quá nhỏ. Khuôn: cong-no-khach-hang/docs/so-chi-tiet/make_zoom.py."""
import os
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdsd_shots')
im = Image.open(os.path.join(D, '12_read_zoom_full.png')).convert('RGB')
parts = [(0, 112), (612, 914), (1720, 2636)]
gap = 24
W = sum(b - a for a, b in parts) + gap * (len(parts) - 1)
out = Image.new('RGB', (W, im.height), 'white')
d = ImageDraw.Draw(out)
x = 0
for i, (a, b) in enumerate(parts):
    out.paste(im.crop((a, 0, b, im.height)), (x, 0))
    x += b - a
    if i < len(parts) - 1:
        for k in range(0, im.height, 16):
            d.line([(x + gap // 2, k), (x + gap // 2, k + 8)], fill=(150, 150, 150), width=3)
        x += gap
out.save(os.path.join(D, '12_read_zoom.png'))
print(im.size, out.size)
