# Plan — Đợt Redmine 01/12/2026 (23 vé Mới, dự án fix-bug-dao-tao-danh-gia)

Mô tả vé + ảnh: scratchpad session 43f4415d `rm/new.txt`, `rm/img/`.
Không commit / push cho tới khi user bảo. Không migration nếu chưa hỏi.

| Nhóm | Màn (hrm-client) | Vé |
|---|---|---|
| A | Phiếu xuất hàng — tạo mới `pages/finance/product-exports` | 12377 12376 12375 12374 (lỗi Lưu nháp sau chọn phiếu) |
| B | Yêu cầu xuất hàng `pages/finance/product-export-requests` (DS, chi tiết, sửa, in, popup HĐ) | 12373 12372 12371 12370 12369 12367 12366 12365 |
| C | YC xuất bán hàng mượn + Phiếu xuất bán hàng mượn `pages/finance/borrow-sell-requests`, `borrow-sells` | 12363 12362 12361 12360 12359 (số tiền luôn 0 → không tạo được) |
| D | BC tổng hợp bán hàng `pages/finance/sale-summary-report` | 12358 |
| E | BC doanh số theo NVKD `pages/sale/by-sales-staff-report` | 12355 12354 12353 (chậm) 12352 |
| F | Chuyển phân hệ xuất/nhập | 12351 — đã làm ở `.plans/menu-luong-xuat-nhap` (menu đủ link + phạm vi thủ kho) |

Mỗi nhóm: đọc vé + ảnh → so ERP khi cần → sửa → kiểm Playwright (127.0.0.1:3000) → ghi kết quả từng vé vào bảng dưới.

## Kết quả

Chưa commit. Playwright MCP treo trong lúc 4 agent chạy song song → phần UI CHƯA kiểm trực quan, chỉ kiểm curl/tinker/biên dịch Vue.

**A (12374–12377)** — ✓ code
- 12374 BUG Lưu nháp: YCXH theo HĐ HRM có `firm_contract_id` NULL → `syncTabs()` ghi NULL vào cột NOT NULL. Sửa `ProductExportService.php:2194` NULL→0. Trọn luồng local còn kẹt migration chưa chạy `2026_11_09_000001_add_hrm_contract_product_id_to_export_detail_tables` (môi trường).
- Bỏ tab → 3 khối; Xuất thẳng căn giữa; Người yêu cầu "Tên - Mã phòng" (BE trả `export_request_department_code`); ô KH col-md-3 + tooltip.
- 12377 placeholder, cặp nút ×/+, Người thực hiện theo khuôn `employeeOptionText` (Tên - Mã phòng - Mã NV, theo skill, không theo vé).
- 12375/12376 viết lại 2 popup: lọc Loại (+Người tạo), Tìm kiếm/Làm mới, link mã phiếu, ô trống để trống, màu header MISA, không đè menu; BE trả `type_options` + lọc `type`.

**C (12359–12363)** — ✓ code
- 12359 BUG: FE gửi loại HĐ vào trường `type` (= loại phiếu 1 bán/2 KM) + BE đặt giá 0 cho mọi HĐ không phải hãng/HRM. Sửa store luôn type=1, chỉ bỏ giá khi type=2 (y ERP); `BorrowSellService::computeHeaderSums` bỏ điều kiện HĐ hãng. Test `BorrowSellStoreTest` sửa kỳ vọng, CHƯA chạy.
- 12360 bản in viết lại theo mẫu ERP (banner, Người tạo/Ngày tạo, khối thanh toán HĐ); từ chối: lý do * + lỗi inline; lịch sử → SystemInfoSection cuối trang.
- 12361 link đồng bộ, tổng tiền thành dòng tổng trong bảng. 12362 ô Bán nhỏ lại; "Lưu và tiếp tục" chỉ YCXBHM. 12363 lọc Người duyệt; bỏ trường thừa + khoảng trắng.
- Mở: PXBHM "Lưu và tiếp tục" (ERP không có, cần chốt hành vi); khối thanh toán HĐ in phần lớn = 0 như ERP; dữ liệu cũ type 2 trên dev/prod cần kiểm; `BorrowSellRequestHistoryModal.vue` mồ côi.

**D (12358)** — ✓ code: bỏ tìm KH ở ô search; "Ngày chứng từ"; KH trống trong popup do chỉ lấy `pe.customer_id` → fallback KH của HĐ (cache key v4); giãn cột. Component `sale-by-product-report/*` dùng chung với `/sale/sale-by-product-report` (ảnh hưởng cả màn đó). Chưa xác minh trên dữ liệu dev.

**E (12352–12355)** — ✓ code
- 12352/12355 Chỉ tiêu mặc định `''` (Làm mới xoá hết); số 0 để trống; Phối hợp Có/Không; popup HĐ sort.
- 12353 perf: `firstContractIds()` tính 1 lần + bỏ `whereDate`. index 01/01–30/11: 70,0s → 15,6s; export 31,3s → 12,3s; tổng tiền/số dòng khớp tuyệt đối. Đề xuất (chưa làm) index phủ `account_details(contractable_type, account_id, contractable_id, invoiceable_date_accounting)`.
- 12354 in: banner + Người lập; excel: tên file `bao_cao_doanh_so_theo_nhan_vien_kinh_doanh.xlsx`, banner, chữ đen, 0 để trống.

**B (12365–12373)** — ✓ code 02/12 (kiểm Playwright script + mock API vì DB local thiếu cột `hrm_contracts.type`, `cpp.decreased_qty`… → API loại 20/21 lỗi sẵn; script/ảnh scratchpad `agentB/`)
- 12365 DS: bỏ icon link Số HĐ; "Xuất Excel" màu success; sort Số HĐ (BE COALESCE emplement → HĐ hãng → SC-BD, HĐ trống cuối).
- 12366/12367 chi tiết: bỏ collapsible, lưới col-md-4, Xuất thẳng checkbox, Cần lắp đặt radio, ảnh phóng to, ghim trái STT/Mã/Tên, bỏ ghim TT sau VAT, nút Xuất Excel success.
- 12369 in YC: `ProductExportRequestPrintService::adjustLayout()` header `companies.header` theo cty phiếu (như bill-income-requests), cột 58/42 dịch phải. Cỡ chữ = CSS in dùng chung `utils/print/reportPrintStyle.js` → CHƯA sửa (cần hỏi).
- 12370 in biên bản `HandoverPrintModal.vue`: nút x xoá 3 ô; validate SĐT (bắt đầu 0, 10–12 số, tách `,;/`) báo `Số điện thoại "X" không đúng định dạng` inline + chặn in. Cỡ chữ: CSS dùng chung (cần hỏi).
- 12371 popup HĐ `HrmContractSearchModal.vue`: nhãn "Mã hợp đồng", link tab mới, sort server Mã HĐ/KH (BE whitelist `sort_by` code|customer_name); ô HĐ ngoài chỉ hiện mã. Giờ sau ngày ký/hiệu lực/hạn: cột DATE không có giờ → cần migration (hỏi).
- 12372: "Vượt số lượng còn." FE+BE; ghi chú gốc = cột varchar(255) + FE không hiện lỗi 422 → thêm lỗi inline "Vui lòng nhập tối đa 255 ký tự.", chặn lưu; create/edit toast lấy lỗi đầu thay "The given data was invalid.". Muốn >255 → đổi TEXT (migration, hỏi).
- 12373: unsaved đã gắn đúng skill; không tái hiện trên loại 6/7/21. Vá snapshot thiếu SL dòng HĐ SC-BH loại 16/17 + ĐVT bảng nhập tay. Cần biết phiếu 44468 dev loại gì nếu vẫn lỗi.

**F (12351)** — đã xong ở `.plans/menu-luong-xuat-nhap` (commit hrm-api `aeadd5652`, hrm-client `970e68fbf`).

### Checkpoint — 2026-12-01 18:00 (wrap up)
Vừa hoàn thành: nhóm A, C, D, E đã sửa code (chi tiết bảng trên); F (#12351) xong ở `menu-luong-xuat-nhap`.
Đang làm dở: nhóm B (#12365–#12373, YCXH) — agent còn chạy lúc 16:54, hrm-client đã có sửa ở `product-export-requests` (index, ProductExportRequestForm) nhưng CHƯA ghi kết quả từng vé ở đây. Toàn bộ A–E CHƯA commit (hrm-api + hrm-client working tree develop, thêm file mới `product-exports/components/_source-picker-table.scss`). UI chưa kiểm Playwright (MCP treo). `BorrowSellStoreTest` sửa kỳ vọng nhưng chưa chạy.
Bước tiếp theo: chờ nhóm B xong → ghi kết quả; mở lại Playwright kiểm từng màn; chạy phpunit liên quan (tuần tự); local chạy migration `2026_11_09_000001_add_hrm_contract_product_id_to_export_detail_tables` để kiểm trọn #12374; user cho commit/push.
Blocked: chờ user quyết — PXBHM có nút "Lưu và tiếp tục" không; khối thanh toán HĐ trên bản in YCXBHM lấy số thật hay y ERP; chấp nhận thay đổi component dùng chung `sale-by-product-report/*` (ảnh hưởng `/sale/sale-by-product-report`); kiểm dữ liệu cũ YCXBHM type sai trên dev/prod; có thêm index `account_details` cho #12353 không.

### 02/12 — phpunit liên quan (chạy tuần tự)
- XANH: BorrowSellStoreTest 4/4 (kỳ vọng mới), BorrowSell* (Api/PostingFirm/PostingWrService/DeliveryTrip/Entity/Calculator/StoreRequest), BySalesStaff* 9 file, PxkPhase2/3*, Type6/Type7, Phase4Type14/15. Phase39* skip toàn bộ (sẵn).
- ĐỎ do MÔI TRƯỜNG, không do đợt này: SaleSummaryReportApi/Service + ProductExportOverLimitApi → `Unknown column root_contract_id` (code HEAD đã dùng, local chưa chạy migration `2026_11_28_000001_add_annex_columns_to_hrm_contracts`); OverLimit còn 403/404 ở show/manager-approve — diff controller đợt này chỉ ở nhánh sort index :115, không chạm. `MasterData ProductExportApiTest::khong_co_truong_gia_nao_trong_output` đỏ do field `price_coefficients_text` (commit 5f0496cb1, không thuộc đợt này).

### 02/12 — User chốt (form chọn đáp án) + đã làm
- Cỡ chữ 2 bản in YCXH (#12369/#12370): GIỮ NGUYÊN.
- Giờ popup chọn HĐ (#12371): KHÔNG thêm (cột DATE).
- Ghi chú YCXH (#12372): ĐỔI TEXT → migration `2026_12_02_000001_change_note_to_text_on_product_export_requests` (đã chạy LOCAL erp_hrm_check; dev/prod chạy khi deploy), rule BE `max:2000` (`ProductExportRequestController.php:1850`), FE `NOTE_MAX = 2000`.
- #12373: coi như xong, chờ tester kiểm lại.
- PXBHM "Lưu và tiếp tục" (#12362): THÊM — `borrow-sells/create.vue` + `BorrowSellForm.vue` dùng `saveAndContinueMixin` (lưu xong remount form cùng YCXBHM). Playwright: nút hiện, không lỗi JS.
- Khối thanh toán in YCXBHM: giữ như ERP. Component dùng chung sale-by-product-report: chấp nhận áp cả 2 màn.
- Dữ liệu cũ #12359: prod `hrm_erp_gop` read-only — borrow_sell_requests chỉ có type=1 (98 HĐ DV + 5542 HĐ hãng) → KHÔNG có phiếu sai loại.
- Index account_details (#12353): CHƯA thêm. Xoá `BorrowSellRequestHistoryModal.vue` (mồ côi).
- Kiểm UI A/C/D/E (agent, script Playwright, ảnh scratchpad `uiAE/`): PASS; agent sửa thêm `borrow-sell-requests/_id/print.vue` (cột Tên hàng bị ép ~31px → width %) và `BySalesStaffDetailModal.vue` sortedRows (0 xuống cuối như trống).
- Lỗi CÓ SẴN phát hiện (không thuộc vé, chưa sửa): BC doanh số NVKD kỳ 01/09–30/11 dòng TỔNG cột Doanh số xuất hàng = 2× tổng phòng duy nhất (HEAD cũng vậy) — `totals()`.

### 02/12 — ✓ commit + push develop: hrm-api `4748f2b8d`, hrm-client `1d6794e6b` (rebase lên origin, không xung đột). 23 vé → "Code xong chờ test". Deploy dev/prod nhớ chạy migration `2026_12_02_000001`.

### Dừng 01/12 tối (user bảo mai làm tiếp)
Agent nhóm B đã DỪNG giữa chừng (đang đọc edit.vue cho #12373). Sửa dở chỉ ở 2 file hrm-client: `product-export-requests/index.vue`, `components/ProductExportRequestForm.vue` + `ProductExportRequestController.php` (hrm-api) — chưa rõ vé nào xong, mai `git diff` 3 file này rồi làm tiếp B từ đầu danh sách vé (#12365…#12373).

## 02/12 — Sửa TỔNG gấp đôi BC doanh số NVKD (user chốt sửa hàm dùng chung)

- Gốc: `AccountDetail::saveAccountDetail` (HRM, 13 nơi gọi) KHÔNG điền tổ chức NV như ERP `AccountDetail::boot()` created
  (:148-169) → bút toán 5111/5213 HRM ghi (PXBHM nhánh hãng, PXH qua `SupportAccountingTrait`) thiếu `employee_department_id`
  → BC tách dòng "không phòng" (ẩn khỏi cây) nhưng `search()` vẫn cộng TỔNG.
- Sửa: `fillEmployeeOrg()` — vế có employee_id mà ô trống: phòng = phòng thực hiện HĐ ?? phòng hồ sơ; cty = cty của phòng đó ??
  hồ sơ; bộ phận = part_id HĐ (firm/wr) ?? hồ sơ. Ô truyền sẵn giữ nguyên.
- Test `Modules/Finance/Tests/Feature/AccountDetailEmployeeOrgFillTest.php` RED→GREEN 4/4. Test liên quan chạy lại: không hồi quy
  (Pxk Type19/Type18 Validation đỏ cả khi bỏ thay đổi — fixture kế toán local thiếu quyền "Kế toán kho", lệch dữ liệu).
- Prod: 0 dòng thiếu phòng (dữ liệu ERP ghi) → KHÔNG cần backfill. Local: dòng test 1001672 đã điền phòng 52 → BC TỔNG = bảng (2.780.000, 1 dòng).
- Ghi chú: dòng NV vừa lập HĐ vừa phối hợp 100% = tự lập + phối hợp (cộng dồn, quy tắc đã chốt ở bc-doanh-so-nvkd).

### Checkpoint — 2026-12-02 17:30 (wrap up tự động)
Vừa hoàn thành: nhóm B (#12365–#12373) xong; kiểm UI A/C/D/E đạt; làm theo các lựa chọn của user (migration ghi chú TEXT, PXBHM "Lưu và tiếp tục", xoá `BorrowSellRequestHistoryModal.vue`…). ĐÃ push `develop`: hrm-api `4748f2b8d`, hrm-client `1d6794e6b`; 23 vé → "Code xong chờ test". Sau đó sửa TỔNG gấp đôi BC doanh số NVKD (`AccountDetail::fillEmployeeOrg`) — nằm trong commit đợt 02/12 (hrm-api `5b46a898d`, xem `redmine-0212`).
Đang làm dở: không.
Bước tiếp theo: deploy dev/prod chạy migration `2026_12_02_000001_change_note_to_text_on_product_export_requests`. Local chưa kiểm được #12374 Lưu nháp PXH, #12359 lưu + tổng tiền, #12358 KH dự phòng từ HĐ (DB local thiếu migration).
Blocked: không.
