# -*- coding: utf-8 -*-
"""Sinh testcase.xlsx cho man ERP "Phieu xuat ban hang muon"
(menu Ke toan > Hang hoa - Dich vu - Van chuyen > Muon hang > Phieu xuat ban hang muon).

Form mau: 17 cot, dung engine chung
`hrm/.claude/skills/testcase-documenter/assets/tc_engine.py`.

Tai lieu viet theo LOGIC ERP dang chay (repo D:/laragon/www/erp, nhanh gop_db).

Nguon doi chieu:
  routes/web.php :1161-1171 (borrow_sells, checkPermission accounting.ke_toan_kho.manage)
  app/Http/Controllers/Warehouse/BorrowSellsController.php searchData, store, print, exportList
  app/Model/Warehouse/BorrowSell.php searchByFilter, canView, updateWarehouse, accountingDeliveryTrip,
      getDataCreateDept
  app/Services/Sale/Firm/Contract/FirmContractBorrowSellService.php getDataBorrowSellAccounting
  app/Model/Warehouse/BorrowSellRequest.php canApprove, approve
  app/Http/Controllers/Warehouse/BorrowSellRequestsController.php getDataForBorrowSell, deny
  app/Model/Warehouse/ProductExportRequestDetail.php getReturningQty
  resources/views/warehouse/borrow_sells/ index, create, form, formJs, show
  resources/views/partials/classes/warehouse/BorrowSell*.blade.php

Chay:  python .plans/phieu-xuat-ban-hang-muon/gen_testcase.py
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, os.path.join(
    HERE, "..", "..", "..", "hrm", ".claude", "skills", "testcase-documenter", "assets"))
sys.path.insert(0, HERE)

from tc_engine import build                                    # noqa: E402
from tc_data_role import DESCRIPTION_BLOCK, ROLE_TCS            # noqa: E402
from tc_data_sec_a import SEC_I, SEC_II                         # noqa: E402
from tc_data_sec_b import SEC_III, SEC_IV, SEC_V                # noqa: E402
from tc_data_sec_c import SEC_VI, SEC_VII, SEC_VIII, SEC_IX, SEC_X  # noqa: E402

OUT = os.path.join(HERE, "testcase.xlsx")

MODULE = "Phiếu xuất bán hàng mượn"

SECTIONS = [
    ("I", "HIỂN THỊ DANH SÁCH", SEC_I),
    ("II", "BỘ LỌC", SEC_II),
    ("III", "MỞ FORM TẠO TỪ PHIẾU YÊU CẦU", SEC_III),
    ("IV", "SỐ LƯỢNG BÁN & RÀNG BUỘC", SEC_IV),
    ("V", "DUYỆT & TRẠNG THÁI PHIẾU YÊU CẦU / HỢP ĐỒNG / PHIẾU MƯỢN", SEC_V),
    ("VI", "BÚT TOÁN HẠCH TOÁN", SEC_VI),
    ("VII", "TỒN KHO, THẺ KHO & HÀNG MƯỢN", SEC_VII),
    ("VIII", "XEM CHI TIẾT", SEC_VIII),
    ("IX", "IN / XUẤT EXCEL", SEC_IX),
    ("X", "AN TOÀN DỮ LIỆU & LUỒNG ĐẦU - CUỐI", SEC_X),
]

if __name__ == "__main__":
    build(
        output_file=OUT,
        sheet_name="Trang tính1",
        feature_name="Phiếu xuất bán hàng mượn (ERP) - Cập nhật ngày 30/11/2026",
        module_name=MODULE,
        description_block=DESCRIPTION_BLOCK,
        role_tcs=ROLE_TCS,
        sections=SECTIONS,
    )
