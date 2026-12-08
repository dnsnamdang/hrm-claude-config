# Plan — KT không lập được PXBHM cho 2 phiếu YC cũ (type=3)

Bug-fixer. Chẩn đoán xong trên gop_db + prod `hrm_erp_gop`. Gốc: `design.md`.

## Chẩn đoán (XONG)
- [x] D1. Lỗi đỏ "Chỉ hỗ trợ lập phiếu xuất bán cho yêu cầu hàng thường" từ `BorrowSellService::store():89` — guard `type != HANG_THUONG(1)`.
- [x] D2. `type` = loại hàng (1 thường / 2 KM), KHÔNG phải loại HĐ. FE cũ gửi nhầm contract_type (HĐ HRM=3) vào type. Fix #12359 (`fillHeader:235`, commit 412a22c1f) ép type=1.
- [x] D3. Guard (commit 99f08bf6cc) + fix #12359 đều có trên origin/gop_db + đã deploy prod (phiếu 5763 type=1).
- [x] D4. Prod: chỉ 2 dòng type=3 (5761, 5762), tạo 08/12 10:07–10:13 trước khi prod nhận fix (5763 lúc 11:45 đã type=1). Cả 2 là HĐ HRM, 0 SP KM → hàng thường thật, dính type sai.

## Kết luận
- KHÔNG phải bug code. Code gop_db đúng + đã deploy. Là dữ liệu cũ (stale) trước deploy.

## Việc cần làm
- [ ] Data fix (USER tự chạy, prod read-only với Claude): `UPDATE borrow_sell_requests SET type=1 WHERE id IN (5761,5762) AND type=3;`
- [ ] Sau đó KT lập phiếu xuất bán 2 phiếu này bình thường.

## STATUS: CHẨN ĐOÁN XONG — không sửa code; chờ user vá dữ liệu 2 dòng.

### Checkpoint — 2026-12-08
Vừa xong: trace guard + fix #12359, xác nhận cả 2 trên gop_db + deployed; prod chỉ 2 phiếu type=3 (hàng thường), do tạo trước khi deploy fix.
Bước tiếp theo: user chạy UPDATE 2 dòng. Không sửa code.
Blocked: không.
