# -*- coding: utf-8 -*-
"""Sinh HDSD màn STT 311 "Báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên" — nội dung + hàm dựng ở _chung_ct.py
(khuôn ../cau-hang-ncc/_chung_boc_xep.py đã duyệt). Chạy: python3 gen_hdsd.py [--no-word]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _chung_ct as C  # noqa: E402

if __name__ == '__main__':
    C.run_hdsd(HERE)
