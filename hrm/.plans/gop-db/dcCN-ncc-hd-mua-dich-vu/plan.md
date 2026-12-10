# Phiếu YC điều chỉnh công nợ NCC — chọn được HĐ mua dịch vụ (ERP + HRM)

## Bối cảnh (10/12/2026)
User báo: phiếu YC ĐCCN loại NCC không chọn được `EG.HDMDV-175-0603/2026/HDKT/KDP-EG..` (BuyServiceContract id 175,
đã duyệt, NCC 232758 KDP). Nguyên nhân: nguồn HĐ mua của màn (ERP `SearchController::collectSupplierBuyContractRows`,
HRM `BillAdjustDeptBuyContractSource` sao y) chỉ có 4 loại: BuyContract2, InlandBuyContract, InlandBuyContractNew,
BuyDebtContractBeginning — thiếu BuyServiceContract. Prod: 161 HĐ mua dịch vụ có bút toán 3311 bị bỏ sót.
HĐ 175 chưa có bút toán 331 → số dư 0.

## Quyết định
- Thêm BuyServiceContract, chỉ status Đã duyệt (3), cùng điều kiện OR bút toán 3311 với NCC như 4 nguồn kia.
- Lưu/hạch toán phiếu không đổi (ghi `contractable_type` theo HĐ đã chọn — vốn chung mọi loại).

## Tasks
- [x] ERP `SearchController::collectSupplierBuyContractRows` thêm khối BuyServiceContract (link `buyServiceContract.show`)
- [x] ERP `getSupplierBuyContractDetail` thêm nhánh BuyServiceContract
- [x] HRM `BillAdjustDeptBuyContractSource` thêm nguồn thứ 5 (popup chọn tay + Chọn nhanh dùng chung); FE đã có link (`utils/contract-link.js`)
- [x] Kiểm local erp_hrm_check NCC 37961: ERP 17 HĐ / HRM 17 HĐ (5 HĐ mua dịch vụ), số dư HDMDV-71 = 98,343,720 hai bên khớp; tìm theo mã ra đúng; detail ERP/HRM trả số dư + người lập
- [x] Push gop_db: ERP `bdb68bcb28`, hrm-api `710d5f25f` (10/12) — CHƯA deploy

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: ERP `bdb68bcb28` + hrm-api `710d5f25f` trên gop_db, đã push. Đã kiểm bằng tinker trên DB local (NCC 37961 ra 17 HĐ, khớp ERP).
Đang làm dở: —
Bước tiếp theo: deploy prod (không có migration) → thử lại với HĐ `EG.HDMDV-175…` (NCC 232758). Chưa port sang develop_02/develop.
Blocked: —
