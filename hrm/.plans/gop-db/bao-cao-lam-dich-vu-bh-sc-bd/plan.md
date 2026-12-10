# Plan — Báo cáo làm dịch vụ BH - SC - BD

## Phase 1 — BE (hrm-api, Modules/Sale)
- [x] Service `WarrantyRepairServiceReportService` (phạm vi 2 mã, lượt BH/SC/BD, cây nhóm ▸ hàng, summary, item-list, filter-options)
- [x] Print service (bản in bảng cây + Excel + drill list) dùng `finance::prints._layout` / `DrillListExport`; Excel `WarrantyRepairServiceReportExport` ghi STT / Mã hàng kiểu chữ
- [x] Controller + route `v1/sale/reports/warranty-repair-service` + `checkPermission` 2 mã
- [x] Catalog `sale.php`: thêm `hrm` vào `platforms` 2 mã
- [x] Smoke: service 6 kiểu Báo cáo theo khớp SQL độc lập (01/01/2025–31/12/2026: BH 3,598 / 2,527,332,593 · SC 1,866 / 6,035,975,587.5 · BD 990 / 1,589,802,300); Nhóm KH tổng không cộng trùng; popup = số của nút; 4 mức phạm vi; 422 thiếu Báo cáo theo; controller index / filter / item / print / export / item export / item print = 200; route 403 khi không quyền

## Phase 2 — FE (hrm-client)
- [x] `pages/sale/warranty-repair-service-report/index.vue` + `WrsSummary` + `WrsTable` + `WrsDocModal` (khuôn `sale-by-goods-report`)
- [x] Menu `sale-hub.js` → link + codes
- [x] Verify compile (vue-template-compiler + babel parse) — CHƯA mở trình duyệt

## Phase 3 — ERP (D:\laragon\www\erp, nhánh gop_db, không commit)
- [x] `WarrantyRepairService::getData()`: tách vật tư / dịch vụ, bảo dưỡng cộng mọi dịch vụ, bỏ JOIN nhóm KH (lọc / gom nhóm KH trong PHP), UNION ALL, SELECT part_id, sửa lệch thứ tự cột 2 vế UNION
- [x] `render()`: cộng SL (không ghi đè), so `tp`/`tpc`, dòng TỔNG cộng trên tập dòng chưa nhân nhóm
- [x] Đối chiếu ERP = HRM tháng 05/2026 (kỳ 2 năm ERP chạy quá lâu — vòng gom nhóm O(n²) có sẵn của ERP): Hãng SX 70 nhóm, Nhóm KH 110 nhóm,
  TỔNG BH 205 / 135,623,500 · SC 224 / 622,501,643.4 · BD 106 / 141,173,350 — 2 bên trùng khớp, cả dòng TỔNG Nhóm KH (không cộng trùng)

### Checkpoint — 2026-11-25
Vừa hoàn thành: BE + FE + sửa ERP, số liệu ERP = HRM = SQL độc lập.
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm `/sale/warranty-repair-service-report` (cần tài khoản có 1 trong 2 mã — local chưa catalog-sync); commit khi user bảo.
Blocked:

## Phase 4 — E2E Playwright (user yêu cầu 25/11, chạy có mở trình duyệt)
- [x] Fixture `e2e/utils/warrantyRepairServiceFixture.ts` (vai trò tạm + cây Loại SP tạm, dọn theo id) + spec `e2e/tests/sale/warranty-repair-service-report.spec.ts` (17 kịch bản)
- [x] Đạt 01–07: mở màn / kỳ 05/2026 khớp API / phân trang 1 request / bung cấp + th dính / popup chứng từ (link, tìm, lọc KH, sắp) / In + Excel popup / popup từ TỔNG + khối tổng hợp
- [x] Lỗi gặp đều là lỗi TEST (không phải màn): đo nhầm lớp select2 con, icon ⓘ nhãn nổi đè điểm bấm, đo nhầm option ẩn trong tiêu đề, cuộn nhầm vỏ bảng, hasText "Khách hàng" khớp "Nhóm khách hàng"
- [x] 25/11 lượt 2 (chạy lại cả 17): user bảo DỪNG giữa chừng, không test tiếp — dọn tay role 100293, product_types 93/94, family 51, group 52, nature 51, 3 mặt hàng về NULL
- [ ] 08–17 chưa chạy xong (user dừng, không cần test nữa): lượt cuối bị hệ thống dừng vì máy hết RAM (dừng cả API :8000). Đã dọn tay dữ liệu tạm sót (role 100292, product_types 91/92, family 50, group 51, nature 50, 3 mặt hàng về NULL) — 2 dòng quyền 6112/6113 là dòng thật, giữ nguyên

## Còn lại
- [ ] User mở trình duyệt kiểm (local chưa `permission:catalog-sync` 2 mã → tài khoản thường bị 403; DB local còn lệch nhiều mã khác nên chưa chạy sync thật)
- [ ] Deploy: `php artisan permission:catalog-sync`; admin cấp 2 mã cho vai trò

## Fix #12341 — QA 6 mục (2026-11-30, @khoipv)
Redmine http://quanly.dnsmedia.vn/issues/12341
- [x] 3 + 5. Ô lọc danh mục trống / chọn kỳ bấm Tìm không ra, Xóa lọc mới ra — CÙNG 1 lỗi: trên dev `GET filter-options` chạy > 60s → nginx 504 (local 1,45s) → meta rỗng, `dropUnknownOptions` xoá "Báo cáo theo" → Tìm bị chặn thiếu ô; Xóa lọc đặt lại `manufacture` nên ra số. Sửa BE `filterOptions()`: gom id đã dùng bằng câu SQL phẳng rồi `status = 1 OR id IN (mảng)` thay cho subquery lồng UNION trong vế OR (MySQL chạy lại subquery theo từng dòng danh mục). FE: tải danh mục lỗi thì không xoá giá trị "Báo cáo theo"
- [x] 1. Công tắc 🔒 trên nhãn các ô danh mục (cờ `lockToggle` của V2BaseSmartFilterPanel — khuôn #12326)
- [x] 2. Tooltip cách tính các cột bảng
- [x] 4. Tùy chỉnh cột (`columnCustomizationMixin`, khuôn #12326)
- [x] 6. Xuất Excel chọn cột (`ExportModeModal pick-columns`, BE `/export` đọc `cols`)
- [x] Verify: php -l 3 file BE; `filterOptions()` local 1,45s → 0,49s, số mục từng danh mục giữ nguyên (6 / 981 / 1120 / 0 / 45 / 378); `excelData` cols rỗng = 10 cột, 2 cột chọn = 6 cột, khoá lạ = đủ; compile index.vue + WrsTable OK. Dev đo trước sửa: `filter-options` 504 sau 60s, báo cáo chính 200 trong 0,6s. CHƯA đo lại trên dev (cần deploy), CHƯA mở trình duyệt
- ⚠️ Phụ thuộc cờ `lockToggle` của `V2BaseSmartFilterPanel` (sửa ở #12326, chưa commit) → commit chung

### Checkpoint — 2026-11-30
Vừa hoàn thành: #12341 6 mục — BE `WarrantyRepairServiceReportService::filterOptions`, controller `export` + PrintService `excelData($cols)`; FE `index.vue` (lockToggle, cấu hình cột, ExportModeModal, giữ Báo cáo theo khi danh mục lỗi), `WrsTable.vue` (VALUE_COLUMNS export + tooltip + visibleKeys)
Đang làm dở: —
Bước tiếp theo: commit chung với #12326 → deploy dev → gọi lại `filter-options` trên dev xem hết 504 → user kiểm trình duyệt
Blocked:

## Fix #12350 — Popup chi tiết chứng từ (2026-11-30, @khoipv)
Redmine http://quanly.dnsmedia.vn/issues/12350
- [x] 1. Nút × xoá nhanh ở ô tìm khi đã có chữ (khuôn #12326 `SbgCustomerModal` / #12187 `DetailDrillModal`)
- [x] 2. "Kích thước phân trang chưa giống mẫu" — KHÔNG sửa. Popup dùng phân trang mặc định của V2BaseReportModal (#12310, dev khác, 26/11 — đảo quyết định 23/11). User chọn "chụp dev để so": Playwright đo trên dev-hrm 30/11 popup chứng từ màn này vs popup màn mẫu `assign/report/service-demand` → TRÙNG từng thông số (thanh 1350×56, ô Số dòng/trang 84×32 chữ 13px, nút trang 21×23, chữ "Hiển thị" 12px). Ảnh QA chụp 10:09 trông như bản trước khi dev build lại. Trả lời tester kiểm lại
- [x] Verify mục 1: compile WrsDocModal OK; CHƯA mở trình duyệt bấm ×

### Checkpoint — 2026-11-30
Vừa hoàn thành: #12350 (mục 1 sửa `WrsDocModal.vue`; mục 2 đo dev = khớp mẫu, không sửa)
Đang làm dở: —
Bước tiếp theo: commit chung #12341 / #12326 → trả lời tester mục 2
Blocked:

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Fix QA phân quyền: dòng "Xem BC … theo nhân viên" thiếu Tổng công ty / Công ty — do 4 tên quyền cũ (4 mức phạm vi của cùng 1 BC) bị tách nhầm thành 2 mã. Gộp về 1 mã đủ 4 mức (bỏ mã `…_theo_nhan_vien`), cả BC này lẫn BC Số lượt SC-BD cho 1 KH: Catalog `sale.php`, 2 service + route HRM, menu `sale-hub.js`, ERP 8 hàm `ReportController`, migration `2026_12_10_000002_merge_warranty_repair_report_employee_permissions` chuyển lượt gán của vai trò (local 25 lượt), test 5/5. Kiểm màn Phân quyền local (1 dòng, đủ 4 mức) rồi trả DB. Push `gop_db` api `6ef94abeb`, client `b3bbb2461`, ERP `ad31117dfe`. Deploy: `migrate` + `permission:catalog-sync`. Test ERP chưa chạy (thiếu DB `hrm_erp_rbac_test`).
