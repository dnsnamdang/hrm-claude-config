# YCXBHM — ô lọc "Mã hợp đồng" không tìm ra phiếu gắn HĐ HRM

Hiện tượng (09/12/2026): /finance/borrow-sell-requests lọc `HĐ_TPV_MT_KD_26_0003_36` → rỗng, dù prod có phiếu
TPV.PYCXBHM.2026005788 (contractable_type = HĐ HRM, id 74).

Gốc: `BorrowSellRequest::searchByFilter` nhánh `contract_code` chỉ tra `firm_contracts` + `wr_service_contracts`,
thiếu `hrm_contracts` (màn PXBHM `BorrowSell` đã có đủ 3 bảng).

- [x] Thêm nhánh `CONTRACT_HRM` → `hrm_contracts.code LIKE` (hrm-api `Modules/Finance/Entities/BorrowSellRequest/BorrowSellRequest.php`)
- [x] Kiểm local bằng tinker: chèn tạm phiếu gắn HĐ 74, lọc mã đầy đủ + mã một phần → FOUND, đã xoá phiếu tạm
- [x] Commit + push gop_db — hrm-api 805d1afa6

### Checkpoint — 09/12/2026
Vừa hoàn thành: sửa BE + kiểm tinker + push gop_db 805d1afa6
Đang làm dở: —
Bước tiếp theo: deploy prod rồi kiểm lại bằng tài khoản có quyền xem TPV
Blocked:
