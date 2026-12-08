# -*- coding: utf-8 -*-
"""Ảnh phóng to cho PHẦN "ĐỌC BÁO CÁO" (HDSD) — khuôn hieu-qua-gop-xe/make_zoom.py.
 13_read_money.png = cắt từ hdsd_shots/03_report_full.png (chụp cả trang, kỳ Năm nay, 20 lái xe/trang — đủ 14 lái xe): STT, Lái xe, Số chuyến, 5 khoản, Cộng
 13_read_km.png    = cắt từ hdsd_shots/10_print.png (bản in đủ 14 lái xe): STT, Lái xe + 4 cột km"""
import os
from PIL import Image

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hdsd_shots')


def big(im):
    """Phóng lên >= 2000 px để _lib_win._fit_width chèn rộng 6,2"."""
    return im.resize((2100, int(im.height * 2100 / im.width)), Image.LANCZOS) if im.width < 2000 else im


def strip(src, cols, y0, y1, name):
    im = Image.open(os.path.join(S, src)).convert('RGB')
    k = im.width / 2000.0
    parts = [im.crop((int(a * k), int(y0 * k), int(b * k), int(y1 * k))) for a, b in cols]
    out = Image.new('RGB', (sum(p.width for p in parts) + 4 * (len(parts) - 1), parts[0].height), (190, 190, 190))
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width + 4
    big(out).save(os.path.join(S, name))
    print(name, out.size)


strip('03_report_full.png', [(119, 1813)], 563, 1380, '13_read_money.png')
strip('10_print.png', [(110, 645), (1385, 1891)], 487, 1041, '13_read_km.png')
