# -*- coding: utf-8 -*-
"""Ảnh phóng to cho PHẦN "ĐỌC BÁO CÁO" (HDSD), cắt từ hdsd_shots/13_read_wide.png (cửa sổ 2900px, kỳ 01/10–31/10/2026,
lọc xe 29D-53315) theo toạ độ cột ghi ở _read_cols.json (capture.js bước read). Khuôn ../hieu-qua-gop-xe/make_zoom.py.
 13_read_money.png = STT + Biển số xe / Phiếu hạch toán + Số chuyến + Cước + Chi phí lái xe + Lãi gộp
 13_read_km.png    = STT + Biển số xe / Phiếu hạch toán + KM định mức + KM thực chạy + Chênh lệch (KM) + % Chênh lệch"""
import json
import os
from PIL import Image

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdsd_shots')
im = Image.open(os.path.join(S, '13_read_wide.png'))
meta = json.load(open(os.path.join(S, '_read_cols.json'), encoding='utf-8'))
k = im.width / meta['box']['width']
x0 = meta['box']['x']
COL = {c: (a, b) for c, a, b in meta['cols']}
Y1 = int(im.height * 0.80)  # bỏ thanh phân trang ở đáy


def big(img):
    return img.resize((2100, int(img.height * 2100 / img.width)), Image.LANCZOS) if img.width < 2000 else img


def cut(a, b):
    return im.crop((int((a - x0) * k), 0, int((b - x0) * k), Y1))


def strip(spans, name):
    parts = [cut(a, b) for a, b in spans]
    out = Image.new('RGB', (sum(p.width for p in parts) + 4 * (len(parts) - 1), parts[0].height), (190, 190, 190))
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width + 4
    big(out).save(os.path.join(S, name))
    print(name, out.size)


NAME = (COL['no'][0] - 18, COL['name'][0] + 260)  # STT + phần đầu cột tên (bỏ ô chọn cấp)
strip([NAME, COL['count'], (COL['revenue'][0], COL['gross'][1])], '13_read_money.png')
strip([NAME, (COL['km_norm'][0], COL['diff_pct'][1])], '13_read_km.png')
