# Yêu cầu lắp đặt, bàn giao cho HĐ bán HRM — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Trạng thái:** ĐANG LÀM. User cho phép code 08/12/2026 (2 repo, nhánh riêng, DB local). KHÔNG commit / push / deploy khi chưa báo.

**Goal:** HĐ bán HRM và đơn hàng nguyên tắc đi hết chuỗi YCLĐBG → giao việc → kết quả → biên bản nghiệm thu.

**Architecture:** Một service chỉ đọc (`HrmContractIssuedQtyService`) tính số theo dòng HĐ từ phiếu. YCLĐBG, duyệt kết quả và BBNT thay nguồn số bằng service này; nhánh HĐ hãng giữ nguyên.

**Tech Stack:** Laravel 8 / PHP 7.4 (hrm-api), Nuxt 2 (hrm-client), PHPUnit, Playwright.

**Spec:** `HRM/docs/superpowers/specs/gop-db/2026-12-08-yeu-cau-lap-dat-hop-dong-hrm-design.md`

## Global Constraints

- Nhánh `gop_db-yeu-cau-lap-dat-hd-hrm` từ `origin/gop_db` (cả 2 repo), worktree `websites/wt-yeu-cau-lap-dat-hd-hrm/`. `vendor` chép bằng `cp -Rc`, không symlink.
- KHÔNG commit / push / deploy khi user chưa báo: mỗi task dừng ở "test xanh", để nguyên thay đổi trong worktree.
- Không viết migration, không quyền mới, không sửa ERP, không sửa bước ghi sổ xuất / nhập trả.
- Nhánh `firm` của mọi hàm: kết quả không đổi. Popup Giao việc khác: hành vi không đổi.
- Không đọc `hrm_contract_product_prices.exported_qty / returned_qty` trong các luồng của plan này.
- PHP 7.4: không `match`, không nullsafe, không named argument.
- Test BE chạy trên `hrm_erp_rbac_rehearsal`, `DatabaseTransactions`, lệnh chung (gọi là `TEST`):
  `DB_DATABASE=hrm_erp_rbac_rehearsal DB_DATABASE_SECOND=hrm_erp_rbac_rehearsal DB_DATABASE_TPE=hrm_erp_rbac_rehearsal php vendor/bin/phpunit`
- Đọc trước khi code FE: skill `button-convention`, `form-validate`, `select-and-input-state`, `list-page`. Nút không dùng được thì ẩn; danh sách và chi tiết cùng cờ BE.
- Trình duyệt: tài khoản namdangit; đo số từ DOM; kiểm cả người không phải người lập.

## Review Focus

1. HĐ có 2 dòng cùng mã hàng khác giá: số cộng theo mã, không nhân đôi → Task 1.
2. Đề nghị xuất kho bị từ chối SAU khi đã lập YCLĐBG: số còn lại âm, form không hiện số âm và không cho lập thêm → Task 2.
3. Phiếu xuất bị hủy ở bất kỳ bước nào: không còn tính → Task 1.
4. Mở sửa YCLĐBG cũ của HĐ đã sang trạng thái khác: lưu lại được, không bị chặn vì chính số của phiếu → Task 2.
5. Nháp yêu cầu xuất lưu khi CHƯA chọn HĐ, mở lại rồi chọn HĐ: điền theo HĐ, không kẹt ở "Không" → Task 6.

## File Structure

| Repo | File | Việc |
|---|---|---|
| api | Create `Modules/Assign/Services/HrmContractIssuedQtyService.php` | số A, số B, cờ có phiếu cần lắp |
| api | Create `Modules/Assign/Tests/Concerns/BuildsHrmContractExports.php` | fixture phiếu dùng chung |
| api | Modify `Modules/CustomerCare/Services/{InstallableContractQtyService,AssignOtherContractSourceService,AssemblyRequestStoreService}.php`, `.../Controllers/V1/AssemblyRequestController.php` | YCLĐBG |
| api | Modify `Modules/CustomerCare/Services/{WrApproveResultStoreService,WrImportResultService}.php`, `.../Requests/{WrImportResultRequest,WrApproveResultRequest}.php` | kết quả |
| api | Modify `Modules/CustomerCare/Services/{HandoverContractSourceService,HandoverAcceptanceRecordStoreService}.php` | BBNT |
| api | Modify `ProductExportRequestController.php`, `ProductExportRequestPickerService.php`, `StoreBorrowSellRequestRequest.php`, `BorrowSellRequestService.php` | "Cần lắp đặt" |
| api | Modify `Contract.php`, `ContractResource.php`, `DetailContractResource.php` | cờ nút |
| client | `AssemblyRequestForm.vue`, `ProductExportRequestForm.vue`, `BorrowSellRequestForm.vue`, `contracts/index.vue`, `contracts/_id/index.vue`, `wrAssignTaskLinks.js`, `wr-import-results/` | giao diện |

---

### Task 0: Chuẩn bị (cần user cho phép riêng)

- [x] Tạo 2 worktree + nhánh từ `origin/gop_db`.
- [x] Trên DB LOCAL `hrm_erp_rbac_rehearsal` chạy lẻ bằng `--path` đúng 2 migration có sẵn của màn Khởi (xem `--pretend` trước):
  - `2026_11_16_000001_add_hrm_contract_id_to_assembly_requests_table`: thêm cột `hrm_contract_id`, cho `firm_contract_id` nhận NULL.
  - `2026_11_30_000001_make_date_expected_department_reception_nullable_on_assembly_requests_table`: cho ngày dự kiến / phòng tiếp nhận nhận NULL.
- [x] Chụp mốc HĐ hãng vào scratchpad: với 30 `firm_contracts` có YCLĐBG gần nhất, lưu JSON của `installableProducts('firm', id)`, `productsSummary('firm', id)`, `pendingProductIds('firm', id)`. Dùng lại ở Task 9.
- [x] Chạy `ContractAnnexReportsTest`, `ContractExportProgressTest`, `ContractParentAssemblyTest`, `BorrowSellHrmContractTest`; ghi số ca đạt / hỏng làm mốc.

### Task 1: Service số lượng từ phiếu

**Files:** Create service + trait ở trên; Test `Modules/Assign/Tests/Feature/HrmContractIssuedQtyTest.php`

**Interfaces — Produces** (`Modules\Assign\Services\HrmContractIssuedQtyService`):
- `parentLines(array $rootIds): Collection` — dòng `parent_id` null, `erp_product_id` khác null, của HĐ type 1 + PLBS Có hiệu lực, hoặc chính ĐHNT. Mỗi phần tử: `root_id, line_id, product_id, unit_id, effective_qty` (= `qty_needed − decreased_qty`).
- `installableByLine(array $rootIds): array` — `[lineId => float]` số A, không âm.
- `issuedByLine(array $rootIds): array` — `[lineId => ['gross' => float, 'returned' => float]]` số B.
- `installableByProduct(int $rootId): array` — `[productId => float]`.
- `pendingProductIds(array $rootIds): array` — `[rootId => int[]]`, dòng có `effective_qty > gross`.
- `whereHasInstallSlip($query, string $contractAlias): void` — điều kiện EXISTS cho popup (HĐ hoặc PLBS Có hiệu lực của nó).

Quy tắc nguồn (mọi truy vấn `whereIn` + GROUP BY, không lặp theo HĐ):

| Nguồn | Bảng | Điều kiện |
|---|---|---|
| A1 | `warehouse_export_request_details d` ⋈ `warehouse_export_requests q` ⋈ YCXH `r` | `q.status` ∉ {3 Đang tạo, 5 Đã hủy}; `d.need_export = 1`; `r.type = 21`, `r.need_repair = 1`, `r.is_export_direct = 0`, `r` chưa hủy |
| A2 | `product_export_details` ⋈ `product_exports e` ⋈ `r` | `e.status` ∈ {1, 12, 13}; `r.type = 21`, `r.need_repair = 1`, `r.is_export_direct = 1` |
| A3 | `product_import_details` ⋈ `product_imports i` ⋈ PXH con (`i.source_export_id`) ⋈ `r` | `i.type = 20`, `i.status = 1`; `r.need_repair = 1` |
| A4 | `borrow_sell_request_products` ⋈ `borrow_sell_requests` | `BorrowSellRequest::SOLD_STATUSES`, `need_repair = 1`, SL `approved_qty` |
| trừ A | `product_export_request_details.returned_qty`; `borrow_sell_request_products.returned_qty` | đúng các phiếu loại 21 / bán mượn ở trên |
| B gross | `product_export_details` ⋈ `product_exports` {1, 12, 13}, theo dòng cha; + bán mượn đã bán | không xét `need_repair` |
| B trả | như `ProductExportRequestService::returnedQtyByLine`, bản nhiều HĐ | |

Dùng hằng có sẵn (`WarehouseExportRequest::STATUS_*`, `ProductExportRequest::STATUS_DA_HUY_PHIEU`, `ContractExportProgressService::PXH_DONE_STATUSES`, `ContractProductPrice::class`), không ghi số trần.

- [x] **Step 1:** Trait `BuildsHrmContractExports`: chép khuôn `line / cloneRow / request / pxh / assembledImport` từ `ContractExportProgressTest` (không sửa test cũ), thêm `dnxk(int $requestId, int $status, array $lineQty)`, `borrowSell(array $lineQty, int $needRepair, int $status)`, tham số `need_repair`, `is_export_direct` cho `request`, `product_export_request_id` cho `pxh`, `source_export_id` cho `assembledImport`.
- [x] **Step 2:** Viết test hỏng, mỗi ca kiểm đúng số:
  - `test_de_nghi_xuat_kho_da_gui_moi_tinh`: dòng 10, YCXH 21 Có, đề nghị SL 4: status 3 ⇒ 0; 2 ⇒ 4.0; 6 ⇒ 4.0; 5 ⇒ 0; đổi 2 → 3 (từ chối) ⇒ 0.
  - `test_phieu_co_va_khong_cung_ma`: Có 4 + Không 3 ⇒ A = 4.0, B gross = 7.0 khi cả hai đã hạch toán.
  - `test_xuat_thang_khong_cong_hai_lan`: xuất thẳng Có 5, PXH status 3 ⇒ 0; status 1 ⇒ 5.0. Phiếu qua kho có cả đề nghị 4 lẫn PXH 4 ⇒ A = 4.0.
  - `test_hang_cha_lap_tu_con`: PXH con của YCXH 20 Có, nhập cha 3 bộ ⇒ A dòng cha = 3.0; YCXH 20 Không ⇒ 0; dòng con không xuất hiện.
  - `test_ban_muon`: Có, đã bán 2, trả 1 ⇒ A = 1.0; B = gross 2.0, returned 1.0.
  - `test_tra_lai_chi_tru_phieu_can_lap`: Có 4 (trả 1), Không 3 (trả 2) ⇒ A = 3.0.
  - `test_yeu_cau_xuat_da_huy_khong_tinh`: YCXH Đã hủy ⇒ A = 0.
  - `test_hai_dong_cung_ma_cong_mot_lan`: 2 dòng cùng mã, 3 và 2 ⇒ `installableByProduct` = 5.0.
  - `test_gop_plbs_va_dhnt`: dòng PLBS Có hiệu lực tính vào HĐ gốc; ĐHNT (type 6) tự tính; HĐNT (type 4) ⇒ rỗng.
  - `test_pending_theo_sl_sau_giam`: ký 10, PLG giảm 3, gross 6 ⇒ pending có mã; gross 7 ⇒ rỗng.
  - `test_nhieu_hd_khong_n_cong_1`: số câu SQL cho 1 HĐ và 5 HĐ bằng nhau.
- [x] **Step 3:** `TEST Modules/Assign/Tests/Feature/HrmContractIssuedQtyTest.php` ⇒ hỏng vì chưa có class.
- [x] **Step 4:** Viết service.
- [x] **Step 5:** Chạy lại ⇒ đạt hết.

### Task 2: Yêu cầu lắp đặt, bàn giao (BE)

**Files:** Modify 3 service + controller nhóm YCLĐBG; Test `Modules/CustomerCare/Tests/Feature/AssemblyRequestHrmContractTest.php`; sửa giả định cũ trong `ContractAnnexReportsTest::test_install_and_assign_other_roll_plbs` (đang ghi `exported_qty`).

**Interfaces**
- Consumes: Task 1.
- Produces: `AssignOtherContractSourceService::contracts(..., $options)` nhận `hrm_install` (bool) thay `hrm_need_install`; `contractRow(string $source, int $contractId, array $hrmTypes = [Contract::TYPE_CONTRACT])` trả thêm `type` (HĐ HRM). Mỗi dòng popup và `contract-data` thêm `hrm_contract_type` (int|null). Hằng `AssemblyRequest::HRM_TYPES = [1, 6]`, `HRM_STATUSES = [6, 19, 20]`.

- [x] **Step 1:** Test hỏng:
  - `test_hd_dang_thuc_hien_ghi_khong_lap_dat_van_lap_duoc`: HĐ status 19, `need_install = 0`, phiếu Có 4 ⇒ có trong popup; `contract-data` trả 1 hàng `qty = 4`.
  - `test_popup`: thấy status 6, 19, 20 và ĐHNT (nhãn `Đơn hàng nguyên tắc`); không thấy status 10, HĐNT, PLBS, HĐ người khác lập, HĐ chỉ có phiếu Không.
  - `test_popup_giao_viec_khac_khong_doi`: không truyền option ⇒ chỉ type 1, status 6.
  - `test_luu_vuot_so`: còn 4, yêu cầu 5 ⇒ 422 ở `details.0.qty`; phiếu thứ nhất 3 rồi phiếu thứ hai 2 ⇒ 422.
  - `test_ket_qua_chua_dat_tra_lai_so`: yêu cầu 4, kết quả 4 trong đó đạt 3 ⇒ còn 1.
  - `test_sua_phieu_khong_tu_chan`: phiếu đang giữ 4/4, sửa và lưu lại 4 ⇒ 200, kể cả khi HĐ đã sang status 10.
  - `test_de_nghi_bi_tu_choi_sau_khi_lap`: yêu cầu 4 rồi đề nghị về status 3 ⇒ `installableProducts` rỗng, không có số âm; lập phiếu mới ⇒ 422.
  - `test_sai_nguoi_lap_hoac_loai`: HĐ người khác ⇒ 422 `contract_id` "Hợp đồng không thuộc danh sách được lập yêu cầu lắp đặt"; HĐNT ⇒ 422 "Hợp đồng không tồn tại".
- [x] **Step 2:** Chạy ⇒ hỏng.
- [x] **Step 3:** `InstallableContractQtyService`, nhánh `hrm`: `exportedQty` và SL trong `productRows` lấy từ `installableByProduct`; thông tin hàng lấy từ dòng cha; xóa `hrmNeedInstall` và mọi nơi gọi. Sửa khối chú thích đầu class cho đúng.
- [x] **Step 4:** `contractOf()` kiểm người lập, loại, trạng thái cho HĐ HRM; khi SỬA mà HĐ không đổi thì bỏ qua kiểm trạng thái. Trong transaction gọi `ProductExportRequestService::lockContract($contractId)` trước `buildDetails` (chỉ HRM). `contract-data` kiểm cùng điều kiện, trừ khi `record_id` là phiếu của chính HĐ đó.
- [x] **Step 5:** Chạy test mới + `ContractAnnexReportsTest` ⇒ đạt.

### Task 3: Nhập và duyệt kết quả (BE)

**Files:** Modify `WrApproveResultStoreService.php:168-222`, `WrImportResultRequest.php:184-302`, `WrApproveResultRequest.php:325-332`, `WrImportResultService.php:284-288, 386-420`; Test `Modules/CustomerCare/Tests/Feature/WrResultHrmContractTest.php`

**Interfaces**
- Consumes: `installableByProduct` (Task 1).
- Produces: dòng danh sách / chi tiết PNKQ và form duyệt thêm `hrm_contract_id`, `hrm_contract_type` (lấy qua phiếu giao việc → `assembly_requests`, vì `wr_import_results` không có cột này).

- [x] **Step 1:** Test hỏng:
  - `test_duyet_vuot_so_bi_chan`: số A 4, kết quả khác đã bàn giao 3, duyệt 2 ⇒ `[false, [...]]`, câu `Số lượng sản phẩm '<b>MÃ</b>' không đủ số lượng để bàn giao`; duyệt 1 ⇒ `[true, []]`.
  - `test_seri_da_hoan_thanh_o_phieu_khac`: seri 100% ở giao việc khác cùng HĐ HRM ⇒ lỗi "Seri đã hoàn thành nhập kết quả, không được nhập tiếp!" ở bước nhập; bước duyệt báo `MSG_SERIAL_DONE`.
  - `test_seri_hd_khac_nguon_trung_id`: HĐ hãng trùng id HĐ HRM ⇒ bước nhập không báo nhầm.
  - `test_cot_so_hop_dong`: PNKQ của HĐ HRM trả `wr_contract_code` = mã HĐ; sắp xếp theo cột không lỗi.
- [x] **Step 2:** Chạy ⇒ hỏng.
- [x] **Step 3:** Nguồn HĐ lấy ở máy chủ từ phiếu giao việc, không tin client. `hasProductExport` nhận `contract_type` ∈ {firm, hrm}: HRM so theo mã hàng với `installableByProduct`, khoá HĐ khi duyệt. `assemblySerialProgress` nhận `(string $contractType, int $contractId)` thay `$firmContractId`.
- [x] **Step 4:** Chạy ⇒ đạt.

### Task 4: Biên bản bàn giao nghiệm thu (BE)

**Files:** Modify `HandoverContractSourceService.php`, `HandoverAcceptanceRecordStoreService.php:162`; Test `Modules/CustomerCare/Tests/Feature/HandoverHrmContractTest.php`; sửa giả định `exported_qty` trong `ContractAnnexReportsTest::test_handover_acceptance_rolls_plbs_and_decreased_qty`.

**Interfaces — Consumes:** `parentLines`, `issuedByLine`, `pendingProductIds` (Task 1).

- [x] **Step 1:** Test hỏng:
  - `test_chua_xuat_het`: ký 10, PXH 6 ⇒ không trong popup; `pendingProductIds` có mã.
  - `test_xuat_het_dang_thuc_hien`: PXH 10, status 19 ⇒ trong popup; `productsSummary` quantity 10, exported 10, returned 0.
  - `test_khach_tra`: ký 10, xuất 6, trả 6, xuất lại 4 ⇒ trong popup; exported 4, returned 6.
  - `test_hang_cha_lap_tu_con`: chỉ xuất con, PXH cha tự động đủ ⇒ trong popup; `productsSummary` không có dòng con.
  - `test_dhnt_duoc_hdnt_khong`: ĐHNT xuất hết ⇒ trong popup, `contractExists` true; HĐNT ⇒ ngược lại.
  - `test_bo_hang_thieu_khoi_bien_ban_van_chan`: 2 mã, 1 mã chưa xuất, biên bản chỉ gửi mã kia ⇒ 422 "Hợp đồng chưa xuất hết hàng"; cùng tình huống HĐ hãng ⇒ vẫn qua.
- [x] **Step 2:** Chạy ⇒ hỏng.
- [x] **Step 3:** `HRM_STATUSES = [6, 19, 20, 10]`, loại `[1, 6]` ở `contracts()` và `contractExists()`. `hrmSummary` dùng `issuedByLine` (exported = gross − returned), chỉ dòng cha. Popup: lấy trước id HĐ HRM hợp công ty / mã / trạng thái / chưa có biên bản, lọc bằng `pendingProductIds($ids)`, rồi `whereIn('c.id', …)`. Xóa `hrmPending`, `hrmEffectiveQty` nếu không còn nơi gọi. Dòng trả thêm `hrm_contract_type`.
- [x] **Step 4:** Đo `contracts()` trên rehearsal với công ty nhiều HĐ HRM nhất: dưới 500 ms. Chạy test ⇒ đạt.

### Task 5: "Cần lắp đặt" bắt buộc (BE)

**Files:** Modify `ProductExportRequestController.php:1906`, `ProductExportRequestPickerService::hrmContracts`, `StoreBorrowSellRequestRequest.php:44`, dữ liệu HĐ của `BorrowSellRequestService::searchContracts`; Test `Modules/Assign/Tests/Feature/ExportRequestNeedRepairTest.php`

**Interfaces — Produces:** mỗi HĐ HRM trong 2 popup có `need_install` (0 | 1 | null).

- [x] **Step 1:** Test hỏng (kiểm qua API): YCXH 20 / 21 có HĐ, thiếu `need_repair` ⇒ 422 "Bắt buộc phải nhập" (câu sẵn ở lang file, không khai `messages()`) cho cả nháp và gửi duyệt; nháp không HĐ ⇒ không lỗi trường này; bán mượn HĐ HRM thiếu ⇒ 422; bán mượn HĐ hãng thiếu ⇒ như cũ; loại 22 ⇒ lưu `need_repair` = 0; 2 popup trả `need_install`.
- [x] **Step 2:** Chạy ⇒ hỏng.
- [x] **Step 3:** 20 / 21: có `emplement_contract_id` thì `required|in:0,1`, không thì `nullable|in:0,1`; bán mượn: `required_if:contractable_type,<CONTRACT_HRM>`. Rà các nơi tạo YCXH 20 / 21 không qua form này (`createFromHrmContract`) để không bị chặn nhầm.
- [x] **Step 4:** Chạy kèm `BorrowSellHrmContractTest`, `PrincipleOrderExportTest` ⇒ đạt.

### Task 6: "Cần lắp đặt" trên 2 form (FE)

**Files:** Modify `ProductExportRequestForm.vue` (ô ở 52 và 185; `need_repair` ở 2379, 3386, 3952, 4665), `BorrowSellRequestForm.vue` (57–66, 389, 891, 948, 1031, 1115)

**Interfaces — Consumes:** `need_install` (Task 5).

- [x] Loại 20 / 21 và bán mượn HĐ HRM: mặc định `null`; chọn HĐ ⇒ bằng `need_install` của HĐ; đổi HĐ ⇒ điền lại; bỏ HĐ ⇒ `null`. Loại khác giữ mặc định 0.
- [x] Payload gửi `null` khi chưa chọn (không ép về 0). Mở phiếu đã lưu: có HĐ ⇒ giá trị đã lưu; nháp chưa có HĐ ⇒ `null`.
- [x] Lỗi "Bắt buộc phải nhập" (câu sẵn ở lang file, không khai `messages()`) hiện dưới ô, cùng lúc các lỗi khác, cho cả Lưu nháp khi đã có HĐ.
- [x] HĐ ghi Có mà chọn Không: ghi chú xám dưới ô, đúng câu: `Hợp đồng có lắp đặt. Chọn Không thì hàng của phiếu này không lập được yêu cầu lắp đặt, bàn giao.`
- [x] Playwright: HĐ Có ⇒ radio Có; đổi Không ⇒ có ghi chú; HĐ `need_install` null ⇒ không radio nào chọn và Lưu nháp báo lỗi; nháp không HĐ → mở lại → chọn HĐ Có ⇒ radio Có; loại 14 vẫn mặc định Không.

### Task 7: Nút trên màn hợp đồng + điền sẵn form

**Files:** Modify api `Contract.php`, `ContractResource.php` (`actionFlags`), `DetailContractResource.php:214`; client `contracts/index.vue` (~1178, ~1304), `contracts/_id/index.vue` (985, 1793, 2275), `assembly-requests/components/AssemblyRequestForm.vue`; Test thêm vào `AssemblyRequestHrmContractTest`

**Interfaces — Produces:** `InstallableContractQtyService::rootIdsWithAvailable(array $rootIds): int[]`; cờ `is_can_create_assembly_request` ở danh sách và chi tiết.

- [ ] **Step 1:** Test hỏng `test_co_nut`: người lập + status 19 + còn hàng ⇒ true; hết hàng / người khác / HĐNT / PLBS / status 10 ⇒ false. Danh sách 1 HĐ và 10 HĐ: số câu SQL thêm cho cờ bằng nhau (tính một lượt cho cả trang, giữ bằng `RequestCache`).
- [ ] **Step 2:** Viết cờ ⇒ test đạt.
- [ ] **Step 3:** Nút "Yêu cầu lắp đặt", icon `ri-tools-line`, ngay sau "Yêu cầu xuất hàng" ở chân chi tiết và ở cả 2 nhánh menu danh sách (HĐ bán, ĐHNT). Mở `/customer-care/assembly-requests/create?hrm_contract_id={id}`.
- [ ] **Step 4:** Form Tạo có `hrm_contract_id`: gọi `contract-data?source=hrm`, điền khách hàng từ `customer_id`, chạy `loadCustomerInfo`, rồi dùng lại `onContractChosen`. Lỗi ⇒ toast câu BE, form trống. "Lưu và tiếp tục" không điền lại HĐ cũ. Form vừa điền sẵn chưa tính là "chưa lưu".
- [ ] **Step 5:** Playwright: nút có / không theo cờ (2 tài khoản), bấm ra form đủ khách hàng, mã HĐ, số dòng hàng và SL; URL với HĐ người khác ⇒ báo lỗi, form trống.

### Task 8: Mã và link HĐ ở các màn sau

**Files:** Modify api `WrAssignTaskService.php:396, 502, 659`, `WrAssignTaskSourceService.php:621-642`, service danh sách / chi tiết YCLĐBG và BBNT (thêm `hrm_contract_type`); client `wrAssignTaskLinks.js:45`, `WaitingAssignTaskList.vue:468`, `wr-import-results/{index.vue:558, components/WrImportResultForm.vue:743, components/wrImportResultBuild.js, components/wrApproveResultBuild.js}`, `assembly-requests/{index.vue:503, components/AssemblyRequestForm.vue:615}`, popup và danh sách BBNT

- [ ] `assemblyContractLink(source)` truyền `source.hrm_contract_type` làm tham số thứ ba của `contractLink`; mọi nơi ở trên dùng hàm này hoặc truyền loại.
- [ ] Không sửa `utils/contract-link.js` và `customerDebtContractLink.js` (nhánh thu/chi đang sửa dở).
- [ ] Playwright: HĐ bán ⇒ `/assign/contracts/{id}`, ĐHNT ⇒ `/assign/principle-orders/{id}`, HĐ hãng ⇒ link ERP như cũ, tại: danh sách YCLĐBG, phiếu chờ giao việc, phiếu giao việc, phiếu nhập kết quả, BBNT.

### Task 9: Kiểm toàn chuỗi và bàn giao

- [ ] Chạy lại bản chụp HĐ hãng ở Task 0, so JSON ⇒ trùng hoàn toàn.
- [ ] Chạy mọi test mới + các bộ ở Task 0 ⇒ không hỏng thêm so với mốc. Đọc dòng tổng kết, không tính "did not run" là đạt.
- [ ] Viết ca e2e `yeu-cau-lap-dat-hd-hrm` theo khuôn sẵn có trong `HRM/e2e` (Node 20): nút HĐ → YCLĐBG → TP duyệt → giao việc → nhập kết quả → duyệt → BBNT; chạy cho HĐ bán và ĐHNT. Chặn push / thông báo thật.
- [ ] Rà Trung tâm phê duyệt theo skill `approval-center-register`: tìm Definition của YCLĐBG và duyệt kết quả, xác nhận đi qua cùng các hàm kiểm đã sửa; chạy `approval-inbox:verify`.
- [ ] Review toàn nhánh bằng agent mới; tự kiểm lại từng phát hiện trong code.
- [ ] Trước khi deploy (chỉ đọc, hỏi user): trên prod kiểm 2 migration của màn Khởi đã chạy; đếm đề nghị xuất kho loại 20 / 21 có `hrm_contract_product_id` NULL (các phiếu đó không vào số A) và báo user con số; quyền xem / TP duyệt YCLĐBG đã cấp.
- [ ] Soạn phiếu cập nhật ở `HRM/docs/deploy-prod` khi deploy; cập nhật checkpoint dưới đây.

## Checkpoint

### Checkpoint — 08/12/2026
Vừa hoàn thành: Task 0–6, mỗi task qua kiểm độc lập. Đã ghép `origin/gop_db` (api 70124189f, client 16b0ca2d4). Chưa commit.
Đang làm dở: Task 7 (nút "Yêu cầu lắp đặt" + form điền sẵn). Sổ theo dõi chi tiết: worktree `hrm-api/.superpowers/sdd/plan/progress.md`.
Bước tiếp theo: Task 8 (mã, link HĐ), Task 9 (e2e trọn chuỗi, soát cả nhánh).
DB local `hrm_erp_rbac_rehearsal`: đã chạy 2 migration màn Khởi + `2026_10_27_000000_add_need_site_survey_to_assembly_requests` (file của ERP).
Ngoài đợt: quyền "Kế toán kho" đã tách thành nhiều mã, trước deploy phải kiểm người đang có quyền cũ; ô "Loại hợp đồng" ở form phiếu xuất bán hàng mượn hiện "Hàng bán" (do cbaec0b25).
Blocked:
