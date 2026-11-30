# -*- coding: utf-8 -*-
"""Sinh testcase.xlsx cho man ERP "Yeu cau xuat ban hang muon"
(menu Khoi tao > Hang hoa > Muon hang > Phieu Yeu cau xuat ban hang muon;
 menu Ke toan > Hang hoa - Dich vu - Van chuyen > Muon hang > Yeu cau xuat ban hang muon;
 menu Cho duyet > Hang hoa - dich vu - van chuyen > Hang muon > Phieu yeu cau xuat ban hang muon cho duyet).

Form mau: 17 cot, dung engine chung
`hrm/.claude/skills/testcase-documenter/assets/tc_engine.py`.

Tai lieu viet theo LOGIC ERP dang chay (repo D:/laragon/www/erp, nhanh gop_db).

Nguon doi chieu (doc truc tiep tu code):
  routes/web.php :1142-1159 (borrow_sell_requests)
  app/Http/Controllers/Warehouse/BorrowSellRequestsController.php searchData, show, store, deny,
      managerApprove, switchBoardOfManager, print, exportList, checkLimitOverLimitExport, checkDiffPrice
  app/Model/Warehouse/BorrowSellRequest.php searchByFilter, canView, canApprove, canManagerApprove,
      canBoardOfManagerApprove, approve, canReturn, print_data
  app/Model/Warehouse/ProductExportRequestDetail.php getReturningQty
  app/Http/Controllers/Warehouse/BorrowSellsController.php store (Da duyet)
  app/Http/Controllers/HomeController.php :1155-1177 (o cho duyet)
  resources/views/warehouse/borrow_sell_requests/ index, create, form, formJs, show, forAccounting
  resources/views/partials/classes/warehouse/BorrowSellRequest*.blade.php

Chay:  python .plans/yeu-cau-xuat-ban-hang-muon/gen_testcase.py
"""
import os
import sys

try:  # console Windows mac dinh cp1252
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))

# .plans/<feature> -> .plans -> erp -> hrm-claude-config -> hrm/.claude/skills/...
sys.path.insert(0, os.path.join(
    HERE, "..", "..", "..", "..", "hrm", ".claude", "skills", "testcase-documenter", "assets"))
sys.path.insert(0, os.path.join(
    HERE, "..", "..", "..", "hrm", ".claude", "skills", "testcase-documenter", "assets"))
sys.path.insert(0, HERE)

from tc_engine import build                                    # noqa: E402
from tc_data_role import DESCRIPTION_BLOCK, ROLE_TCS            # noqa: E402
from tc_data_sec_a import SEC_I, SEC_II, SEC_III, SEC_IV        # noqa: E402
from tc_data_sec_b import SEC_V, SEC_VI, SEC_VII                # noqa: E402
from tc_data_sec_c import SEC_VIII, SEC_IX, SEC_X, SEC_XI       # noqa: E402

OUT = os.path.join(HERE, "testcase.xlsx")

MODULE = "Yêu cầu xuất bán hàng mượn"

SECTIONS = [
    ("I", "HIỂN THỊ DANH SÁCH & MENU HÀNH ĐỘNG", SEC_I),
    ("II", "DANH SÁCH CHỜ DUYỆT", SEC_II),
    ("III", "BỘ LỌC", SEC_III),
    ("IV", "TẠO YÊU CẦU: HỢP ĐỒNG, NHÓM VAT, NHÓM HÀNG", SEC_IV),
    ("V", "TẠO YÊU CẦU: PHIẾU XUẤT MƯỢN & SỐ LƯỢNG BÁN", SEC_V),
    ("VI", "GỬI, CẦN LẮP ĐẶT, HẠN MỨC CÔNG NỢ, ĐỔI GIÁ", SEC_VI),
    ("VII", "XEM CHI TIẾT", SEC_VII),
    ("VIII", "TRƯỞNG PHÒNG / BAN GIÁM ĐỐC DUYỆT", SEC_VIII),
    ("IX", "KẾ TOÁN KHO: KHÔNG DUYỆT & TẠO PHIẾU XUẤT BÁN HÀNG MƯỢN", SEC_IX),
    ("X", "IN / XUẤT EXCEL / Ô CHỜ DUYỆT TRANG CHỦ", SEC_X),
    ("XI", "AN TOÀN DỮ LIỆU, ĐỒNG THỜI & LUỒNG ĐẦU - CUỐI", SEC_XI),
]

if __name__ == "__main__":
    build(
        output_file=OUT,
        sheet_name="Trang tính1",
        feature_name="Yêu cầu xuất bán hàng mượn (ERP) - Cập nhật ngày 30/11/2026",
        module_name=MODULE,
        description_block=DESCRIPTION_BLOCK,
        role_tcs=ROLE_TCS,
        sections=SECTIONS,
    )
