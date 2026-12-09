# Chiết khấu thiết bị cần bảo dưỡng không lấy theo quy chế (HRM issue ISS-202612-0133 / #235) — @cuong61n

Người báo: Nguyễn Thị Thu Huyền (nhóm "Test báo giá - hợp đồng"), 09/12 08:50 · hạn 17:30 09/12.
Phiếu lỗi: báo giá dịch vụ TPE.BGDV.2026014155 — mục II "Danh mục thiết bị cần bảo dưỡng", cột Chiết khấu = 0 hết.

## Phase 1 — Điều tra
- [x] 09/12 Đọc issue + tin nhắn gốc trên PROD (chỉ đọc) — người phụ trách cuối: @cuong61n
- [x] 09/12 Tra PROD: phiếu id 14155, 5 thiết bị bảo dưỡng nguồn `tp` (Tân Phát), mọi gói `sale_percent = 0` lưu sẵn trong DB (không phải lỗi in). Quy chế công ty TPE (id 1): `companies.old_customer_discount_percent = 10`, `old_customer_discount_supplies_percent = 10`
- [x] 09/12 Lần code — NGUYÊN NHÂN: ERP (`warranty_repair_information_requests/ProductInformationNewService.blade.php` + `...NewServiceItem.blade.php`) tự điền CK gói bảo dưỡng = `old_customer_discount_percent` khi thiết bị KHÔNG phải nguồn `ncck`/`new`, CK vật tư của gói = `old_customer_discount_supplies_percent`. HRM port (`WrInformationRequestForm.vue` fillMaintenanceServices/addMaintenanceService…) hard-code `sale_percent: 0`, cả hrm-api/hrm-client không có chỗ nào đọc 2 cột quy chế này
- [x] 09/12 User chốt: "làm như ERP"

## Phase 2 — Sửa (worktree gop_db, theo yêu cầu user "sửa trên gop_db đang chạy port 3002")
- [x] 09/12 Rà lại: `gop_db` ĐÃ có luật CK cho khối Sửa chữa/Bảo hành (`discountConfig`, `salePercentDefault`, BE trả `discount_config` ở API warehouses — commit 5d0b4c807/8b4346cf4) nhưng ghi rõ "Khối bảo dưỡng (extend) giữ 0" ⇒ đúng gốc lỗi. Bỏ bản sửa BE + FE đã làm trên `gop_db-main` (trùng lặp), hoàn lại hrm-api/hrm-client
- [x] 09/12 FE `WrInformationRequestForm.vue` (Báo giá kế thừa): gói bảo dưỡng nạp sẵn/thêm tay lấy `salePercentDefault('service', device.type)` (ncck/new = 0); vật tư thêm vào gói lấy `salePercentDefault('supplies')`; `applyMaintenanceDiscount()` đặt lại % gói mỗi lần mở lập/sửa (ERP ghi đè cả số đã lưu), gọi trong `applyData` + `setDiscountConfig`; màn XEM không đụng
- [x] 09/12 Test e2e `e2e/tests/wr-quotation-235/maintenance-discount.spec.ts` trên client :3002 / API :8003 / DB local_hrm_erp — 7/7 đạt: TC1 tp lưu 0 → Sửa ra 10% (43,750) + DB 10 · TC2 ncck = 0 · TC3 ncck đã lưu 10 → về 0 · TC4 quy chế 15/5 → 15% (65,625) · TC5 màn Xem không đổi, không gọi ghi · TC6 thêm thiết bị Tân Phát qua popup → gói 15%, ncck giữ 0, payload đúng · TC7 vật tư thêm vào gói = 5%, vật tư đã lưu giữ nguyên. Fixture phiếu 10730 + quy chế công ty 1 đã trả nguyên trạng
- [x] 09/12 Commit `55d9ca235` đẩy `origin/gop_db` (hrm-client)
- [x] 09/12 Deploy PROD bằng `~/build_tpe.sh` (chờ build của phiên khác xong rồi chạy lại); last_deployed_client_commit = 55d9ca235, bundle có `applyMaintenanceDiscount`, /login 200
- [x] 09/12 Sửa dữ liệu PROD phiếu TPE.BGDV.2026014155 (user yêu cầu): 10 gói bảo dưỡng `sale_percent` 0 → 10 (đúng như form tự đặt khi Lưu; `discount_cost` gói giữ nguyên vì form không ghi cột này); 3 cột tổng 13,256,700 / 1,060,536 / 14,317,236 → 13,146,700 / 1,051,736 / 14,198,436 (đối chiếu: trước sửa tính lại từ dòng khớp số đang lưu). Chạy trong transaction có chốt kiểm quy chế = 10, mọi thiết bị nguồn `tp`, tổng chưa bị đổi. Backup `~/backup_issue235_bgdv14155_20261209.json` trên hrm-prod. Kiểm bằng `WrServiceQuotationPrintService`: mục bảo dưỡng CK 110,000 → 990,000 → sau VAT 1,069,200. User bảo KHÔNG ghi lịch sử ⇒ đã xoá dòng catalog_histories vừa ghi, trả `updated_by` về 83 (người lập)
