# Plan — Phiếu xác nhận bảo hành

STATUS: ✓ code + test local + ✓push gop_db 10/12/2026 (api 3ab831112, client 9e5ce8377) — CHƯA deploy/catalog-sync prod.

- [x] BE: entities, service đọc/ghi, request, resource, controller, 12 route `/finance/firm-warranty-confirms`
- [x] Catalog `purchase.php` platforms erp,hrm + `permission:catalog-sync` local
- [x] NotificationMeta prefix PXNBH; thông báo Cần duyệt
- [x] ApprovalCenter `FirmWarrantyConfirmDefinition` + test `tests/Feature/ApprovalCenter/Finance/FirmWarrantyConfirmDefinitionTest.php` (4 test OK) + `approval-inbox:verify` 0 lệch
- [x] FE `pages/finance/firm-warranty-confirms/` (list, create, edit, detail, popup thao tác, picker thư)
- [x] Thư yêu cầu: nút "Lập xác nhận bảo hành" mở màn HRM (bỏ openErp)
- [x] Menu sale-hub dưới "Thư yêu cầu hãng bảo hành"
- [x] Playwright: tạo từ thư 56 → Lưu (422 đơn giá inline) → chi tiết → Sửa → Lưu & Gửi → Duyệt; dọn data về baseline
- [ ] Deploy: chạy `permission:catalog-sync` prod (build_tpe.sh)

## Trạng thái 10/12/2026
- [x] Kiểm Playwright local: Lưu & Gửi (validate đơn giá) → Không duyệt (lý do, phiếu về Đang tạo, thư giữ nguyên như ERP) → gửi lại → Duyệt → Từ chối bảo hành (phiếu → Đã xử lý 6); Lưu nháp → Xóa ở danh sách (thư về Đã gửi NCC). Đã dọn data test.
- [x] Push gop_db: hrm-api c3ee79128 (BC cảnh báo công nợ) + 3ab831112 (PXNBH), hrm-client 9e5ce8377.
- [ ] Deploy prod: chạy `permission:catalog-sync` (mã purchase.phieu_xac_nhan_bao_hanh.* thêm platform hrm).

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: port màn PXNBH (mã TPE.PXNBH, theo quy chuẩn HRM): api `3ab831112`, client `9e5ce8377`, đã push gop_db. Cùng lượt đó push BC cảnh báo công nợ đến hạn, Tổng giá trị = HĐ gốc + PLBS − PLG (api `c3ee79128`, 16 test pass; chi tiết ở `../../redmine-1012/plan.md`).
Đang làm dở: —
Bước tiếp theo: deploy + chạy `permission:catalog-sync` trên prod. Chưa sửa: `CustomerDebtOverdueReportService`, cột Tổng giá trị có thể cũng chỉ lấy giá trị HĐ gốc.
Blocked: —
