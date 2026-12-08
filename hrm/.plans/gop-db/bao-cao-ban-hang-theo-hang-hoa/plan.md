# Plan — Báo cáo bán hàng theo hàng hóa (@khoipv)

> Design: `design.md` · Spec: `docs/superpowers/specs/gop-db/2026-11-23-bao-cao-ban-hang-theo-hang-hoa-design.md`
> Bám khuôn: `sale-by-product-report` (bộ lọc, phạm vi, In/Excel), `SaleSummaryGroupTable.vue` (bảng cây), `self-inventory-report` (popup + ServesDrillListPrint)

## Phase 1 — Port màn (23/11/2026)

### BE (hrm-api)
- [x] Quyền: thêm platform `hrm` cho `sale.bao_cao_ban_hang_theo_hang_hoa.view` (Catalog/sale.php)
- [x] `ProductClassTree` — lọc theo 4 cấp phân loại + option cây có cờ khoá
- [x] `SaleByGoodsReportService` — context/validate, 3 nhánh UNION ALL (+ HĐ HRM), cây nhóm, SL khách, phân trang nhóm cấp 0, filterOptions, itemList
- [x] `SaleByGoodsReportPrintService` + blade in / Excel + `SaleByGoodsReportExport` + drillList
- [x] Controller + route (checkPermission)
- [x] Smoke test HTTP kernel (dữ liệu phân loại tạm trong transaction, ROLLBACK)

### FE (hrm-client)
- [x] `pages/sale/sale-by-goods-report/index.vue` — bộ lọc (bắt buộc + báo đỏ), tải báo cáo, In / Excel, popup
- [x] `components/SbgSummary.vue`, `SbgTable.vue` (cây 2 tầng tiêu đề, ô chọn cấp), `SbgCustomerModal.vue`
- [x] Menu `sale-hub.js` → link + codes
- [x] Kiểm compile template + babel

Ghi chú làm:
- Excel bảng chính + popup dùng chung `DrillListExport` + `finance::exports.drill_list` (không tạo export/blade riêng); bản in dùng `finance::prints._layout`
- `ProductClassTree` mới (4 cấp, có Tính chất). `SaleByProductReportService` vẫn giữ bản 3 cấp riêng — chưa chuyển (sửa file màn khác → hỏi user)
- Kiểm: `php -l` OK; PHPUnit `Modules/Finance/Tests/Feature/SaleByGoodsReportApiTest.php` 7/7 (109 assertion, DatabaseTransactions — dữ liệu phân loại tạm, đã kiểm không sót);
  compile template + babel 4 file FE + `sale-hub.js` OK. CHƯA mở trình duyệt, CHƯA commit
- ⚠️ DB local: mã `sale.bao_cao_ban_hang_theo_hang_hoa.view` có sẵn nhưng `on_hrm = 0` → cần `php artisan permission:catalog-sync` (dry-run thấy local lệch Catalog rất nhiều mã khác → chưa chạy, chờ user). Dev/prod: `~/build_tpe.sh` tự sync. Mã chưa vai trò nào có → admin cấp ở `/admin/roles`
- ⚠️ Local 4 bảng phân loại rỗng, `products.product_type_id` toàn NULL → mở màn thật chỉ ra dữ liệu với "Báo cáo theo = Model"

### Checkpoint — 2026-11-23
Vừa hoàn thành: Phase 1 BE + FE màn Báo cáo bán hàng theo hàng hóa
Đang làm dở: — (CHƯA commit: hrm-api 5 file mới + `Routes/api.php` + `Catalog/sale.php`; hrm-client 4 file mới + `sale-hub.js`)
Bước tiếp theo: user chạy catalog-sync + cấp quyền → mở `/sale/sale-by-goods-report` kiểm trình duyệt → commit
Blocked:

### 2026-11-23 — Test Playwright trình duyệt (user yêu cầu)
- [x] Spec `e2e/tests/sale/sale-by-goods-report.spec.ts` (15 ca, chạy --headed) + fixture `e2e/utils/saleByGoodsFixture.ts` (vai trò tạm có mã, tạm bật on_hrm, nhánh phân loại tạm gắn 3 hàng đã bán; dọn theo id)
- [x] Sửa màn: nút reset panel lọc → "Xóa lọc" (skill report-styles §1, bỏ sót lúc dựng)
- Kết quả: 12/12 ca đã chạy tới đều QUA (01–12: mở màn, báo đỏ tại ô, Loại SP bắt buộc + 🔒, khớp API, ô chọn cấp, lọc dây chuyền,
  popup lọc/sắp/In/Excel, popup từ TỔNG + khối tổng hợp, Chi tiết theo Hãng SX / Thị trường, Model, In + Excel báo cáo chính).
  Ca 13 phần giữ bộ lọc khi rời màn QUA (lượt 7); 13 (Xóa lọc) – 14 (phạm vi công ty) – 15 (không quyền → 404) CHƯA chạy xong: máy hết RAM,
  hệ thống dừng nuxt dev + lượt test 8. Đã dọn tay dữ liệu tạm lượt 8 theo id (natures 33, fg 34, fam 33, types 57/58, role 100276, on_hrm=0)
- Lỗi gặp trong quá trình đều là lỗi test (helper select2 / kỳ vọng), trừ nút "Làm mới" → "Xóa lọc"
- Bẫy test: ô select2 CHỌN NHIỀU của V2BaseSelect không đóng bằng Escape — đóng bằng bấm ra chỗ trống; sắp xếp popup V2BaseReportModal bấm vào CHỮ tiêu đề (span.report-drill-sort)

### Checkpoint — 2026-11-23 (push)
Vừa hoàn thành: commit + push develop — hrm-api `fbc5b047f` (merge `88d6738c7`), hrm-client `91c629d70` (merge `ed1160c79`). Sau khi gộp remote: php -l + PHPUnit 7/7, compile FE OK
Đang làm dở: E2E ca 13 (Xóa lọc) – 14 (phạm vi công ty) – 15 (không quyền → 404) chưa chạy xong
Bước tiếp theo: dev deploy (`~/build_tpe.sh` tự chạy permission:catalog-sync) → admin cấp mã cho vai trò → QA; chạy nốt 3 ca E2E khi máy đủ RAM; merge gop_db khi user yêu cầu
Blocked:

### 2026-11-25 — Check: màn nào phải có quyền mới hiện menu (chỉ điều tra, KHÔNG sửa code)
- [x] Màn này: ẩn menu khi thiếu mã `sale.bao_cao_ban_hang_theo_hang_hoa.view` (hub `isScreenVisible` → `passesCodes`, fail-closed; sidebar dọc giữ `codes` qua `sale.js::toLeaf`); BE route gate cùng mã
- [x] Soát 102 màn có link của phân hệ Bán hàng (`sale-hub.js`): 23 màn gate quyền inline (`codes`/`isShow`), 69 màn hiện cho mọi người (đa số cố ý — quyền chỉ mở rộng phạm vi dữ liệu)
- [x] ⚠️ Phát hiện lệch: 10 màn chỉ khai quyền ở map `SALE_LINK_PERMISSIONS`/`SALE_LINK_CODES` (`sale.js`) → sidebar dọc ẩn đúng, nhưng HUB không đọc map → hiện cho cả người không quyền
  (YC giải pháp chờ duyệt, Báo giá chờ duyệt, Hạng mục/Giai đoạn/Vai trò dự án, Phiếu thu thập thông tin, Lý do thất bại, Loại tài liệu, Loại giảm giá, Cấu hình duyệt giá)
- [ ] Chờ user: có sửa lệch hub (khai inline ở `sale-hub.js` hoặc sửa hàm chung `hub.js`) / soát tiếp phân hệ khác không

### 2026-11-25 — Check: bộ lọc có lệch skill report-styles không (chỉ đọc code, KHÔNG sửa, chưa mở trình duyệt)
- [x] Đối chiếu `pages/sale/sale-by-goods-report/index.vue` với report-styles §1/§3/§5b: khớp floating · "Xóa lọc" · InfoTip · In/Excel `#header-actions` · ô Kỳ + Thời gian · `V2BaseCompanyDepartmentFilter` · `keepLockedOptions` · không tự đặt `col` · đổi ô là tìm
- [x] Điểm khác (không phải luật skill): ô Công ty–Phòng ban đứng CUỐI (màn mặt hàng đặt ngay sau Kỳ); cỡ trang 10 (skill §5b ghi 20, màn mặt hàng cũng 10)
- [ ] Chờ user chỉ chỗ thấy lệch trên trình duyệt

### 2026-11-25 — Check: bộ lọc ra dữ liệu để test local (chỉ đọc DB, KHÔNG sửa)
- [x] Local: 4 bảng phân loại rỗng → chỉ "Báo cáo theo = Model" dùng được; phiếu xuất chỉ tới 07/2026 → Kỳ "Tháng này" trống
- [x] Chạy `SaleByGoodsReportService::report()` (emp 13, scope all) Kỳ = Năm nay + Model: `ATP-35`/Phòng ban → 1 nhóm (SL bán 1.126, trả 10);
  `SJ/MA 20W40`/Hãng SX → 2 nhóm; `ATP`/Thị trường → 6 nhóm (có cả nhập trả lại)

### 2026-11-25 — Check: HRM ra số lớn hơn ERP cùng bộ lọc (Năm nay · Model ATP-35 · Phòng ban) — chỉ điều tra
- [x] Cùng DB `gop_db`. SL khách khớp (57/2/57); SL + giá trị HRM lớn hơn (Bán 1.126 vs 588, Nhập trả 10 vs 5)
- [x] Nguyên nhân: ERP `SaleProductReportService::getDataReport()` ghép 3 nhánh bằng `union()` (khử trùng) → các dòng phiếu giống hệt nhau
  (cùng hàng, SL, giá, công ty/PB/BP, tỉnh, hãng) bị gộp còn 1. Phiếu xuất ATP-35: 270 dòng / 825 cái thật → còn 58 dòng / 402 cái.
  Nhập trả: 6 phiếu thật = 10 cái / 600.000 → ERP 5 / 300.000. HRM dùng UNION ALL = số đúng (đã ghi "khác ERP có chủ đích" trong docblock service, user chốt 23/11)
- [x] Loại 21 (HĐ HRM) không đóng góp gì ở ca này → không phải nguyên nhân
- [x] User đồng ý sửa ERP: `erp/app/Services/Reports/SaleProductReportService.php::getDataReport()` nhánh mặc định `union` → `unionAll` (nhánh gốc gop_db, CHƯA commit).
  Kiểm: `php -l` OK; chạy lại service ERP cùng bộ lọc (2026-01-01 → 25/11, Model ATP-35, Phòng ban) → Bán 1.126 / 54.210.500, Nhập trả 10 / 600.000, Thực bán 1.116 / 53.610.500 = khớp HRM từng phòng ban. Màn / In / Excel ERP đều qua hàm này

### 2026-11-30 — Redmine #12326 (QA 8 mục)
- [x] 1. Ô Hàng hóa → `V2BasePickerInput` + popup chọn hàng dùng chung `V2ProductPickerModal` (scope `all`, chọn 1) như ERP
- [x] 2. Công tắc 🔒 trên nhãn các ô danh mục chọn nhiều (Tính chất, Nhóm CN, Nhóm SP, Loại SP, Thương hiệu, Hãng SX, Tỉnh/TP) —
  hàm chung `V2BaseSmartFilterPanel.hasLockToggle` thêm cờ opt-in `lockToggle` (user đồng ý 30/11, màn khác không đổi)
- [x] 3. Tính chất hàng hóa khác ERP: user chốt 30/11 GIỮ cây phân loại mới `product_natures` (ERP dùng `products.type` cũ) → không sửa, trả lời tester
- [x] 4. Khối tổng hợp: tách 3 khối `.rsum-blk` (Bán / Nhập trả lại / Thực bán) × 3 ô (SL khách · SL · Giá trị hàng) theo khuôn report-styles
- [x] 5. Tooltip đủ 6 cột của cụm Bán + Nhập trả lại (như Thực bán)
- [x] 6. Popup chi tiết: nút × ở ô tìm (khuôn #12187)
- [x] 7. Bản in: thời gian in nghiêng căn giữa ngay dưới tiêu đề, bỏ dòng "Cột" — popup + báo cáo chính (user chọn 30/11).
  Hàm chung: `prints/_layout` + `DrillListPrinter` + `exports/drill_list` thêm khoá TÙY CHỌN `subtitle` (màn khác không khai = không đổi)
- [x] 8. Tùy chỉnh cột (`columnCustomizationMixin`, giữ nhóm cụm) + Xuất Excel chọn cột (`ExportModeModal pick-columns`, BE `/export` đọc `cols`)
- [x] Kiểm: php -l + PHPUnit SaleByGoodsReportApiTest, compile template + babel FE
- Kết quả kiểm: `php -l` 3 file PHP OK; PHPUnit `SaleByGoodsReportApiTest` 7/7 (109 assertion); render thật qua tinker (dữ liệu giả):
  popup in có dòng nghiêng "Từ ngày … đến ngày …" ngay dưới tiêu đề, hết dòng "Thời gian:" / "Cột:"; bản in chính giữ "Báo cáo theo";
  Excel `cols=export_qty,amount,khong_co` → 2 cột số (bỏ khoá lạ), không `cols` → đủ 9; blade Excel không có SUBTITLE (màn khác) vẫn render.
  FE compile template + babel 5 file OK. CHƯA mở trình duyệt, CHƯA commit
- ⚠️ Cần thử trên trình duyệt: ô chọn nhiều có 🔒 — tắt công tắc khi đang chọn 1 mục đã khoá, rồi bỏ tích mục đó (option đổi → select2 dựng lại)

### Checkpoint — 2026-11-30
Vừa hoàn thành: #12326 mục 1, 2, 4–8 (BE 5 file: SaleByGoodsReportPrintService, SaleByGoodsReportController, DrillListPrinter, prints/_layout, exports/drill_list;
FE 5 file: index.vue, SbgTable, SbgSummary, SbgCustomerModal, V2BaseSmartFilterPanel); mục 3 user chốt giữ danh mục mới
Đang làm dở: —
Bước tiếp theo: user mở `/sale/sale-by-goods-report` kiểm trình duyệt → commit → trả lời tester mục 3
Blocked:

### 2026-11-30 — Redmine #12331 "thêm chức năng tùy chỉnh cột"
- [x] Kiểm: trùng mục 8 của #12326 (cùng ngày) — nút "Cấu hình cột hiển thị" (`columnCustomizationMixin`, STT + Nội dung khoá, 9 cột số bật/tắt + kéo thứ tự trong cụm) + Xuất Excel chọn cột đã có trong working tree, CHƯA commit. Không sửa thêm code; compile lại index.vue + SbgTable OK.
- Bước tiếp theo: commit chung với #12326 → chuyển #12331 sang "Code xong chờ test" cùng lúc.
- ⚠️ 08/12: kết luận trên SAI — #12331 là màn Bán hàng theo TỪNG MẶT HÀNG (`/sale/sale-by-product-report`), không phải màn này. Đã làm ở `.plans/gop-db/bao-cao-ban-hang-theo-mat-hang/plan.md` mục 08/12.

### 2026-12-08 — Redmine #12326 phản hồi QA 07/12 (#5, #6)
- [x] #5 "thêm đủ link vào tất cả các số thống kê": `SbgSummary.vue` — cả 9 số (SL khách · SL · Giá trị hàng × Bán / Nhập trả lại / Thực bán) ≠ 0 đều bấm được, mở popup chi tiết theo khách hàng của khối đó; tooltip khối đổi "Bấm vào số bất kỳ…"
- [x] #6 "bộ lọc chưa biết lọc theo mã hay tên KH": ô Khách hàng popup hiện "10939" = **id** (select tự in id khi nhãn rỗng). Nguyên nhân: dòng Nhập trả lại không có `customer_name` → khách không có trong `customers` thì `customer_text` rỗng, dòng rỗng xếp đầu và `customerOptions` lấy nhãn dòng đầu
  - BE `SaleByGoodsReportService::itemList()`: dòng tên trống mượn mã / tên của dòng khác cùng khách
  - FE `SbgCustomerModal.vue`: nhãn option lấy nhãn khác rỗng đầu tiên, không có thì ghi "(Khách hàng chưa có mã / tên — ID x)"; đổi nhãn ô thành "Khách hàng (mã - tên)"
- [x] Kiểm: `php -l` OK; PHPUnit `SaleByGoodsReportApiTest` 7/7; chạy `itemList()` local (Model ATP, 3 metric) 0 dòng tên trống; compile template + babel 2 file FE OK. Local không tái hiện được ca tên trống (khách 10939 local có đủ mã + tên) → CHƯA thấy trên dev, CHƯA mở trình duyệt, CHƯA commit
- [x] Push develop 08/12: hrm-api `5a2cd7c6a`, hrm-client `5429753d4` (pull trước, commit remote mới không đụng màn này)
- [x] User chốt 08/12: bỏ "(mã - tên)" ở nhãn ô; ô Khách hàng lọc theo chuỗi "Mã - Tên", KHÔNG theo id
  - FE `SbgCustomerModal.vue`: value option = `customer_text`, lọc so chuỗi; dòng không mã/tên không vào ô chọn (bỏ nhãn "ID x"); In/Excel gửi `f_customer`
  - BE `SaleByGoodsReportPrintService::drillList()`: `f_customer_id` → `f_customer` (so `customer_text`)
  - Kiểm: php -l OK; PHPUnit 7/7; tinker Model `44700.AM101663/CMUX` → lọc theo "37TNGXDO-21 - TRUNG TÂM…" ra 1 dòng, gửi "10939" ra 0; compile FE OK. CHƯA mở trình duyệt, CHƯA commit
