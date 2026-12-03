# Danh sách hàng xuất nhập thẳng (ERP → HRM) — plan

> Phụ trách: @khoipv · Nhánh: `develop` (cả 2 repo, checkout ra từ `gop_db`) — code CHƯA commit

## Chốt với user (2026-11-11)
- Phân quyền theo cấp **y ERP**: dùng lại mã `accounting.bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.view`
  (4 mức), thêm platform `hrm`. Không có quyền → chỉ thấy hàng của chính mình (route KHÔNG gắn checkPermission, y ERP).
- Phân trang **theo phòng ban** (ERP phân trang theo dòng hàng → phòng bị cắt 2 trang, tổng phòng sai) — không sửa ERP.
- Bảng **cây 3 tầng** Phòng ban → Nhân viên → Hàng, có dòng TỔNG CỘNG (khuôn cây `pages/finance/prepick-stocks`).

## Phase 1 — BE (`Modules/Finance`)
- [x] T1. Catalog `accounting.php`: thêm `hrm` vào `platforms` của mã trên
- [x] T2. `Services/ImportDirectStockReportService.php` — phạm vi y ERP, bộ lọc, cây phân trang theo phòng ban, meta, export, print
- [x] T3. `Http/Controllers/V1/ImportDirectStockController.php` (index / meta / export / print)
- [x] T4. Route `/v1/finance/import-direct-stocks` (CHỈ ĐỌC)
- [x] T5. Blade in `prints/import-direct-stock-list.blade.php` (A4 ngang, cây 3 tầng + Tổng cộng)
- [x] T6. Smoke test qua HTTP kernel (tinker) — đối chiếu tổng SL với query ERP

## Phase 2 — FE (`pages/finance/import-direct-stocks`)
- [x] T7. `index.vue` — SmartFilterPanel floating + V2BaseCompanyDepartmentFilter + cây 3 tầng + In / Xuất / Cấu hình cột
- [x] T8. `components/export-excel.js` — file cây như ERP, letterhead + khối ký + dòng Tổng cộng
- [x] T9. Menu: Tài chính › Báo cáo hàng tồn kho "Báo cáo tồn hàng nhập xuất thẳng" + Tra cứu › Thông báo "Hàng xuất nhập thẳng" → link HRM (giữ nhãn)
- [x] T10. Compile FE (vue-template-compiler + babel) + checklist grep skill erp-to-hrm-screen

### Checkpoint — 2026-11-11
Vừa hoàn thành: T1–T10. Smoke test BE (tinker, HTTP kernel + vai trò tạm trong transaction đã rollback):
không quyền → chỉ hàng của mình (NV 215: 416 = SUM DB); Tổng công ty → 542 = toàn bộ; Công ty → 502 = công ty 1,
lọc company_id bị bỏ qua đúng; Phòng ban → 497; tổng từng phòng = tổng dòng con. Compile FE + grep checklist sạch.
Đang làm dở: không
Bước tiếp theo: user mở trình duyệt `/finance/import-direct-stocks` bấm thử (lọc, thu/mở cây, phân trang, In, Xuất Excel);
deploy chạy `permission:catalog-sync` (đã thêm platform hrm — không đổi quyền ai).
Blocked:

## Phase 3 — Test Playwright (user yêu cầu 11/11, dừng giữa chừng theo yêu cầu user)
- [x] T11. Không quyền: bảng "Không có dữ liệu phù hợp", 1 request danh sách + 1 meta, nâng cao chỉ Thương hiệu / Hãng SX — PASS
- [x] T12. Quyền Tổng công ty (vai trò tạm id 100215, ĐÃ XOÁ theo id): 27/27 bước PASS — Tổng cộng 542, 10 phòng, STT 1/1.1/1.1.1,
      tổng phòng = tổng cộng, thu/mở phòng + nhân viên, 5 dòng/trang → trang 2 STT 6..10 (đúng 2 request), tìm nhanh chỉ gọi API khi Enter,
      không khớp → "Không có dữ liệu phù hợp", Làm mới về 542, đủ 6 ô lọc nâng cao, lọc Công ty CN Vinh → 12 (tự lọc, 1 request)
- [ ] T13. Chưa chạy (user dừng): rời màn rồi quay lại giữ bộ lọc, lọc Thương hiệu, Cấu hình cột, In, Xuất Excel
- Ghi chú: Chromium 1228 (Playwright) sập tab khi bấm Back của trình duyệt sau khi rời màn — chưa khoanh xong là do trình duyệt hay do màn
  (bộ nhớ đứng ~130MB). Ngoài phạm vi: màn Danh sách hàng giữ (`prepick-stocks/index.vue`) dùng `visibleExportFields` mà không khai
  `exportFieldsMixin` → [Vue warn] + popup Xuất không tick sẵn cột đang hiện. CHƯA sửa.

## Dữ liệu test (user yêu cầu 11/11)
- [x] T14. Thêm 13 dòng `product_import_direct_details` id **15872–15884** (`objectable_type = 'TEST_PW_IMPORT_DIRECT'`):
      NV 13 (DNS Admin, phòng 111) 5 mã hiện, tổng 15.5 (gồm mã SL lẻ 2.5, mã cộng 2 dòng = 3, 2 mã nhập rồi xuất về 0 / âm → ẩn);
      NV 236 (cùng phòng 111) 3 mã, tổng 9 — chỉ thấy khi có quyền Phòng ban trở lên. Đã gọi API bằng NV 13 → 15.5, đúng 5 mã.
      Dọn: `DELETE FROM product_import_direct_details WHERE id BETWEEN 15872 AND 15884 AND objectable_type='TEST_PW_IMPORT_DIRECT';`
- [x] T15. (user yêu cầu, chỉ dữ liệu local, không sửa code) Vai trò tạm **id 100216 "Quản trị (local)"** công ty 1, cấp
      `admin.phan_quyen.manage` (permission 5439), gán NV 13 → user-profile đã trả mã này, hiện menu Vai trò / Vai trò nhân viên.
      Nguyên nhân mất menu: vai trò Super admin 18 / 100002 / Giám đốc 100010 có `roles.company_id` NULL → PermissionChecker bỏ qua.
      Dọn: `DELETE FROM employee_has_roles WHERE role_id=100216; DELETE FROM role_has_permissions WHERE role_id=100216; DELETE FROM roles WHERE id=100216;`

### Checkpoint — 2026-11-11 (đóng)
Vừa hoàn thành: user tự test trình duyệt xong; commit + push develop (hrm-api `0b472de60`, hrm-client `56d08069e`) — chỉ file của màn này.
Đang làm dở: không
Bước tiếp theo: deploy chạy `permission:catalog-sync`; dọn dữ liệu test local (T14/T15) khi user báo.
Blocked:

## Phase 4 — Redmine #12137 (12/11/2026, @khoipv)
- [x] T16. Dropdown Thương hiệu / Hãng SX đổ CẢ danh mục `status = 1` như ERP (bỏ lọc "chỉ giá trị có hàng tồn") — BE `filterMeta`
- [x] T17. Nút Cấu hình cột theo chuẩn list-page: `V2BaseButton secondary size="sm"` (đang là `V2BaseIconButton size="lg"`)
- [x] T18. Đổi tên màn → "Báo cáo tồn hàng nhập xuất thẳng theo nhân viên" (tiêu đề màn + popup xem trước + tên sheet Excel)
- [x] T19. Ô chọn cấp bung trong tiêu đề cột Tên hàng: Đến phòng ban / Đến nhân viên / Đến hàng hóa (mặc định Đến hàng hóa)
- [x] T20. Thu hẹp cột để vừa màn nhỏ, không cuộn ngang
- [x] T21. Bản in: dòng ngày in nghiêng căn giữa dưới tiêu đề (bỏ bảng "Ngày in"); in đậm Tổng cộng / phòng / nhân viên (`!important` — CSS trang in đè `font-weight`)
- [x] T22. Excel: tên phòng + nhân viên căn trái (ô gộp ExcelJS dùng chung object style → vòng kẻ viền ghi đè căn giữa của cột ĐVT lên ô chủ)

### Checkpoint — 2026-11-12
Vừa hoàn thành: #12137 đủ 7 mục — BE `ImportDirectStockReportService::filterMeta` (danh mục status=1, local 1120 TH / 981 HSX),
bản in `import-direct-stock-list.blade.php` (dòng "Tính đến: …" nghiêng giữa + đậm !important), FE `index.vue` (tên màn, nút cấu hình
cột, ô chọn cấp, cột tổng 940px), `export-excel.js` (bỏ qua ô phụ vùng gộp — đã chạy thử: phòng/NV căn trái, TỔNG CỘNG giữa).
Đang làm dở: không
Bước tiếp theo: user mở trình duyệt kiểm ô chọn cấp + độ rộng cột ở màn 1366; chưa commit.
Blocked:

## Phase 5 — #12137 bổ sung mục 8, 9 (12/11/2026, @khoipv)
- [x] T23. (mục 8) ⓘ "MỤC ĐÍCH BÁO CÁO" ở `#title-suffix` bộ lọc — `ReportInfoTip` (khuôn Thẻ kho)
- [x] T24. (mục 9, chỉ điều tra trên dev) PXH-43223 = xuất thẳng loại 14, người lập phiếu Thu Trang (209, kế toán) nhưng YCXH-44387
      do Trần Văn Thắng (87, NVKD) lập. ERP `ProductExport::updateWarehouse` trừ tồn nhập thẳng của NGƯỜI LẬP YCXH; báo cáo chỉ
      hiện tồn > 0 (ERP `having qty > 0`, HRM giống). Dev: NV 209 và 87 đều 0 dòng, mã XM-XM-DDBUONGDOT 0 dòng → không phải lỗi báo cáo.
- [ ] T25. Lỗ hổng phát hiện thêm (CHƯA sửa, chờ user): HRM `Assign\ProductExportService` tạo PXH xuất thẳng KHÔNG trừ
      `product_import_direct_details` như ERP (:1256-1310) → tồn nhập thẳng trên báo cáo bị thừa sau khi xuất thẳng ở HRM.

## Phase 6 — Redmine #12180 (17/11/2026, @khoipv): đổi sang khuôn báo cáo + thống kê + popup chi tiết
Chốt với user 17/11: khối thống kê chỉ ĐẾM (Phòng ban · Nhân viên đang giữ hàng · Mặt hàng còn tồn + khối "Theo phòng ban":
mỗi phòng = số NV đang giữ hàng) — không cộng SL vì mỗi hàng 1 ĐVT. Bấm SL tồn → popup DS hàng đang giữ (phẳng). Mẫu: màn
`warehouse/stock-location-product` (tester dẫn link).
- [x] T26. BE `ImportDirectStockReportService`: `paginate()` trả thêm `summary` {departments, employees, products, qty, by_department} + `generated_at`; hàm `itemList()` (metric departments | employees | products | items, phạm vi `d_department_id` (0 = chưa gán) / `d_employee_id` / `d_product_id`) + route `GET item-list`
- [x] T27. FE tách component theo khuôn rsum: `ImportDirectSummary.vue` (khối thống kê, số bấm được), `ImportDirectTable.vue` (bảng cây `rsum-tb` Phòng ban ▸ Nhân viên ▸ Hàng, dòng TỔNG, ô chọn cấp, SL tồn ngay sau Tên hàng, SL tồn bấm được), `ImportDirectDrillModal.vue` (`V2BaseReportModal` 4 bộ cột)
- [x] T28. FE `index.vue`: nút In / Xuất Excel / Cấu hình cột lên `#header-actions` bộ lọc, `reset-button-text="Xóa lọc"`, khung `pct-body` mờ khi tải lại, `reportSeq`/`drillSeq`; đổi khoá cấu hình cột (cấu hình cũ giữ thứ tự cột cũ → SL tồn không lên được)
- [x] T29. In + Excel: SL tồn cũng ngay sau Tên hàng cho khớp màn
- [x] T30. Verify: smoke API (summary khớp tree, item-list từng metric khớp số), parse template FE
- Kết quả verify T30 (local, NV 13 Super admin): summary 11 phòng / 17 NV / 84 mặt hàng / SL 566.5; item-list departments 11 dòng,
  employees 17, products 84, items 85 — cả 4 tổng SL 566.5; lọc theo phòng / NV / hàng khớp SL dòng bảng; keyword vẫn áp vào popup.
  Bản in 7 cột mọi dòng, thứ tự STT · Tên hàng · SL tồn · Model · Mã hàng · Thương hiệu · ĐVT. Parse template 4 file FE + babel OK.
  CHƯA mở trình duyệt (user tự kiểm). Popup chỉ có nút Đóng (như popup mẫu Tồn kho theo vị trí) — không In / Excel danh sách popup.
- File: hrm-api `ImportDirectStockReportService.php`, `ImportDirectStockController.php`, `Routes/api.php`,
  `prints/import-direct-stock-list.blade.php`; hrm-client `pages/finance/import-direct-stocks/index.vue`, `components/export-excel.js`,
  MỚI `components/ImportDirectSummary.vue`, `ImportDirectTable.vue`, `ImportDirectDrillModal.vue`.

### Checkpoint — 2026-11-17
Vừa hoàn thành: #12180 (T26–T30)
Đang làm dở: — (CHƯA commit)
Bước tiếp theo: user mở trình duyệt kiểm màn /finance/import-direct-stocks → commit (chỉ các file trên).
Blocked:

## Phase 7 — #12137 phản hồi 26/11 (01/12/2026, @khoipv): "vẫn thiếu tooltip giải thích ý nghĩa màn"
Tester khoanh ô trống NGAY SAU tên màn trên thanh đầu trang — ⓘ của T23 đang nằm ở tiêu đề "Bộ lọc danh sách" nên không thấy.
- [x] T31. FE `index.vue`: thêm computed `pageTitleInfo` (PageTitleMixin → ⓘ cạnh tên màn trên topbar, khuôn `supplier-debt-details`),
      bỏ `ReportInfoTip` ở `#title-suffix` bộ lọc cho khỏi trùng 2 chỗ
- Verify T31: PageTitleMixin có watcher `pageTitleInfo` → commit store, topbar `SidebarMenu.vue` vẽ ⓘ + b-popover; parse template + babel OK.
  CHƯA mở trình duyệt (user tự kiểm). File: hrm-client `pages/finance/import-direct-stocks/index.vue` (CHƯA commit).

- [x] Commit + push develop 01/12/2026: #12137 T31 hrm-client e934543a4

## Tài liệu SRS / HDSD / Testcase (03/12/2026) @khoipv
Bộ tài liệu theo brief BRIEF_HXNT (khuôn tong-hop-xuat-nhap-ton + bao-cao-nhu-cau-dich-vu). Tên màn thật trên thanh đầu trang:
"Báo cáo tồn hàng nhập xuất thẳng theo nhân viên" (menu Thông báo gọi "Hàng xuất nhập thẳng") — feature_name testcase dùng tên thật.
- [x] D1. Đọc code FE/BE + quyền Catalog `accounting.bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.view` (4 mức, không đặc cách Super admin, không quyền = hàng của mình)
- [x] D2. Chụp ảnh dev-hrm (DNS Admin, mức Tổng công ty) — `hxnt_shots/_capture/capture.js`, chặn mọi yêu cầu ghi: 0 bị chặn / 0 lọt; không bấm Lưu ở đâu; đã xoá `.dev_state.json`, trình duyệt đã đóng. 31 ảnh + 44 icon (6 icon ô lọc cắt từ 02_filter.png), trim_icon --dry 0/44
- [x] D3. Đối soát số dev 03/12/2026 (chỉ GET): 11 phòng ban · 16 nhân viên · 48 mặt hàng · SL 1,013 = Σ 11 phòng = Σ 16 NV = Σ 48 dòng hàng; popup Phòng ban 11 / Nhân viên 16 / Mặt hàng 48 / Hàng đang giữ 48 dòng, mỗi popup Tổng SL 1,013; PHÒNG THIẾT BỊ Ô TÔ 1 = 5 (3 NV) = popup 3 dòng SL 5; ENEO-800 → 1 phòng SL 800; Phòng DỰ ÁN TRỌNG ĐIỂM → 3 NV SL 117
- [x] D4. `gen_srs.py` → `SRS - Hàng xuất nhập thẳng.docx` (75 trang, 8 chức năng, selfcheck khớp bản mẫu; mỗi chức năng ui ≥ 12, ev ≥ 4, evch ≥ 947, intro ≥ 1334)
- [x] D5. `gen_hdsd.py` → `HDSD_Hang xuat nhap thang.docx` (15 trang, 8 phần)
- [x] D6. `gen_testcase.py` → `testcase.xlsx` (139 TC, 9 nhóm, P0 58 = 41.7%, check_tc bao_cao 0 lỗi)
- [x] D7. `gen_checklist.py` → `Đối chiếu checklist.xlsx` (Testcase 117 có TC / 207 N/A; SRS 87 có mục / 76 N/A)
- Nghi lỗi code (KHÔNG sửa): (1) sắp tên nhân viên / hàng so theo mã ký tự → tên bắt đầu bằng Đ/chữ có dấu xuống cuối (vd "Đặng Đình Sứng" sau "Phạm Minh Hiếu");
  (2) "N mặt hàng" ở dòng NV đếm số dòng, 1 hàng ghi cho 2 công ty / bộ phận hiện 2 dòng, popup từ dòng hàng (lọc theo mã hàng + NV) có thể nhiều hơn dòng bấm;
  (3) Xuất Excel danh sách popup không gửi cột đang hiện → file có cả cột đã ẩn trong popup (In danh sách thì đúng cột);
  (4) In danh sách chính không có bước chọn cột (in đủ 7 cột, không theo Tùy chỉnh cột); (5) letterhead: bản in theo công ty đang lọc / đang làm việc, Excel theo công ty người đăng nhập;
  (6) placeholder ô tìm popup "Hàng đang giữ" không nhắc model / thương hiệu dù có tìm theo 2 trường này.
- Lệch design so với code: design.md/plan Phase 6 ghi popup chỉ có nút Đóng — code hiện có In danh sách / Xuất Excel danh sách (#12172);
  ⓘ đã chuyển lên thanh đầu trang (T31); T25 còn [ ] nhưng code hiện đã có `WarehouseExportAccountingService::deductImportDirect` trừ tồn khi xuất thẳng — cần user xác nhận đóng T25.

### Checkpoint — 2026-12-03
Vừa hoàn thành: D1–D7 bộ tài liệu SRS + HDSD + Testcase + Đối chiếu checklist màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên
Đang làm dở: không
Bước tiếp theo: user mở 4 file kiểm tra; quyết định 6 nghi lỗi code + đóng T25; chưa đẩy Drive, chưa commit
Blocked:
