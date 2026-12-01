# Báo giá lưu tự chứa — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mọi báo giá (kể cả lập từ BOM, kể cả 11 báo giá BOM đã có) lưu hàng hoá tự chứa trên `quotation_product_prices` + `quotation_groups`; mọi chỗ đọc chỉ còn 1 đường.

**Architecture:** Đợt 1 (BE) thêm service chép dữ liệu BOM → báo giá, gọi ở mọi đường tạo báo giá từ BOM, kèm 2 lệnh artisan (chuyển dữ liệu cũ, đối chiếu 2 cách đọc). Đường đọc chưa đổi ⇒ vô hại. Đợt 2 (BE + FE) gỡ nhánh đọc qua BOM theo 5 nhóm, mỗi nhóm khoá bằng bộ "ảnh chụp chuẩn" chụp trước khi gỡ; nghĩa "khoá danh sách hàng" chuyển sang `Quotation::isFromBom()`.

**Tech Stack:** PHP 7.4 / Laravel 8 (nwidart modules), PHPUnit feature test (DatabaseTransactions trên DB thật), Nuxt 2 / Vue 2, Playwright e2e.

**Spec:** `docs/superpowers/specs/gop-db/2026-11-22-bao-gia-luu-tu-chua-design.md` (đọc kèm). Tóm tắt: `.plans/gop-db/bao-gia-luu-tu-chua/design.md`.

## Global Constraints

- Không đổi nghiệp vụ: báo giá từ BOM vẫn **chỉ sửa giá**; mọi nút/ô/cột/chữ người dùng thấy giữ nguyên (spec quyết định 4).
- Giữ `quotations.type`, `quotations.bom_list_id`, `quotation_product_prices.bom_list_product_id`. Không xoá dữ liệu. Không migration cấu trúc.
- Không sửa `QuotationService::materializeBomRowsAsDirect()` (luồng sao chép đổi dự án).
- Nguồn giá trị khi chép (spec 5.2a): từ **blp** → `code, name, note, product_attributes, qty_needed, product_type, parent_id(remap), erp_product_id` + nhóm; giữ **qpp** → `show_children, galleries, internal_note`, mọi cột giá, `unit_id`. Dòng có `qpp.unit_id ≠ blp.unit_id` hoặc `qpp.erp_product_id ≠ blp.erp_product_id` (cả 2 khác null) ⇒ KHÔNG sửa dòng, đưa vào danh sách `skipped_drift`.
- Code ở nhánh `gop_db-bao-gia-luu-tu-chua` tách từ `origin/gop_db`, worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-bao-gia-luu-tu-chua` (hrm-api + hrm-client). Không merge `gop_db`. Cần tester kiểm ⇒ merge vào `gop_db-xuat-hang-cha-con` (hỏi user).
- Chạy PHPUnit/tinker trong worktree: `.env` worktree có thể trỏ DB prod-copy ⇒ đầu mỗi lần chạy `export DB_DATABASE=hrm_erp_rbac_rehearsal` (và `DB_DATABASE_SECOND`, `DB_DATABASE_TPE` theo `.env`) rồi in `DB::connection()->getDatabaseName()`; test dùng `DatabaseTransactions`.
- Chạy lệnh sửa dữ liệu vào DB tester / prod: mỗi lần hỏi user riêng, nêu lệnh + DB đích; luôn `--dry-run` trước.
- Câu chữ in ra từ lệnh artisan: tiếng Việt. Số theo chuẩn `1,234.56`.
- Mỗi task kết thúc bằng commit (KHÔNG push). Message theo dạng `feat(bao-gia-luu-tu-chua): …`.

## Review Focus

1. **Hàng con công thức ghép bộ** (`isRecipeChild` ở FE edit.vue): SL con trên qpp sau chép phải bằng SL đang hiển thị (không nhân 2 lần theo SL cha) — test ở Task 1.
2. **Dòng qpp mồ côi** (blp đã bị xoá): lệnh không lỗi, không sửa dòng, báo trong `orphans` — test ở Task 1.
3. **Báo giá BOM đã chép rồi được Lưu lại từ màn Sửa** (`upsertBomProducts`): không làm mất `qty_needed/parent_id/quotation_group_id` đã chép — test ở Task 2.
4. **Hàng cha ẩn con** (`show_children = 0`): giữ giá trị qpp; Excel/in vẫn ẩn con như cũ — test ở Task 8.
5. **Không quyền "Xem giá vốn hàng hoá"**: sau Đợt 2 vẫn che `estimated_price` y như trước (kể cả hàng tạm theo `canSeeTempPrice`) — test ở Task 10.

---

## ĐỢT 1 — ghi tự chứa + chuyển dữ liệu cũ (BE)

### Task 1: Service chép BOM → báo giá

**Files:**
- Create: `hrm-api/Modules/Assign/Services/QuotationBomMaterializer.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/QuotationBomMaterializerTest.php`
- Test helper: `hrm-api/Modules/Assign/Tests/Feature/Concerns/BuildsBomQuotation.php` (trait dựng fixture, dùng lại ở Task 2–4, 6)

**Interfaces:**
- Produces: `QuotationBomMaterializer::materialize(Quotation $quotation, bool $dryRun = false): array` trả `['rows_updated' => int, 'groups_created' => int, 'skipped_drift' => int[] /* qpp id */, 'orphans' => int[] /* qpp id */, 'already' => bool]`.
- Produces (trait): `buildBomQuotation(array $opts = []): array` → `['quotation' => Quotation, 'blp' => [key => id], 'qpp' => [key => id], 'groups' => [key => id]]`. Fixture mặc định: BOM tổng hợp Đã duyệt; nhóm `G1` > con `G1.1`; dòng `P1` (cha, ERP, SL 2, nhóm G1.1) có 2 con `C1` (SL 3), `C2` (SL 1); dòng `P2` (không nhóm, SL 5, `show_children` qpp = 0); qpp tạo như `copyBomIntoQuotation` (SL 0, parent null, group null) + giá `quoted_price` khác 0.

- [x] **Step 1: Viết test thất bại** — `QuotationBomMaterializerTest`:
  - `chep_dung_sl_cha_con_nhom`: sau `materialize()` — qpp `P1.qty_needed == 2`, `C1.parent_id == qpp[P1]`, `C1.qty_needed == 3`; `quotation_groups` có 2 nhóm, nhóm "G1.1" có `parent_id` = nhóm "G1"; `qpp[P1].quotation_group_id` = nhóm "G1.1"; `qpp[P2].quotation_group_id` null; `qpp[*].bom_list_product_id` giữ nguyên; `quoted_price` không đổi; `qpp[P2].show_children == 0`.
  - `chay_lan_2_khong_doi_gi`: gọi 2 lần ⇒ lần 2 `rows_updated == 0`, `groups_created == 0`, `already == true`, số dòng `quotation_groups` không tăng.
  - `dong_lech_dvt_khong_sua`: đổi `qpp[P1].unit_id` khác blp ⇒ `skipped_drift == [qpp[P1]]`, `qpp[P1].qty_needed` vẫn 0.
  - `dong_mo_coi`: xoá blp của `P2` ⇒ `orphans == [qpp[P2]]`, không ném lỗi.
  - `dry_run_khong_ghi`: `materialize($q, true)` trả số đếm như chạy thật nhưng DB không đổi.
  - `bao_gia_tu_xay_dung_bo_qua`: báo giá `bom_list_id = null` ⇒ trả `rows_updated 0`, không đụng gì.
  - `hang_con_ghep_bo`: fixture có con công thức (xác định cờ ghép bộ trên blp khi đọc `edit.vue` `isRecipeChild`) ⇒ `qty_needed` con = giá trị blp, không nhân SL cha.
- [x] **Step 2: Chạy, xác nhận FAIL** — `php vendor/bin/phpunit Modules/Assign/Tests/Feature/QuotationBomMaterializerTest.php` → class not found.
- [x] **Step 3: Cài đặt** `materialize()`: 1 transaction; nạp blp theo `bom_list_product_id`; chép nhóm `bom_list_groups` của `quotation->bom_list_id` → `quotation_groups` (remap `parent_id`, giữ `name/sort_order`) **chỉ khi** báo giá chưa có dòng `quotation_groups` nào (đánh dấu idempotent); map nhóm theo bộ `(bom_list_group_id → quotation_group_id)` dựng lại từ tên + cây khi đã chép; ghi cột theo Global Constraints; `sort_order` theo đúng thứ tự nhánh BOM của `DetailQuotationResource` đang trả (đọc code trước, ghi 1 dòng comment nguồn). `already = true` khi không có dòng nào cần ghi và nhóm đã có.
- [x] **Step 4: Chạy test → PASS.**
- [x] **Step 5: Commit** `feat(bao-gia-luu-tu-chua): service chép hàng BOM sang báo giá (tự chứa)`.

### Task 2: Gọi chép ở mọi đường tạo báo giá từ BOM

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/QuotationService.php` — cuối `copyBomIntoQuotation()` (≈ dòng 2254; được gọi từ `create()` ≈181, `createFromRequest()` 1529, `createFromBom()` 1643).
- Test: `hrm-api/Modules/Assign/Tests/Feature/QuotationCreateFromBomSelfContainedTest.php`

**Interfaces:** Consumes `QuotationBomMaterializer::materialize()` (Task 1), trait `BuildsBomQuotation`.

- [x] **Step 1: Test thất bại**:
  - `tao_tu_bom_ra_tu_chua`: dựng BOM tổng hợp Đã duyệt (trait, không tạo qpp) → `QuotationService::createFromBom($bom)` ⇒ qpp có `qty_needed`, cha–con, nhóm như blp.
  - `tao_tu_ycbg_ra_tu_chua`: tương tự qua `createFromRequest($pricingRequest)` (PricingRequest trạng thái `STATUS_CHO_XD_GIA`).
  - `luu_lai_tu_man_sua_khong_mat`: sau tạo, gọi API cập nhật báo giá (PUT như FE nhánh BOM gửi, chỉ đổi `quoted_price` 1 dòng) ⇒ `qty_needed/parent_id/quotation_group_id` không đổi, giá đổi. (Review Focus 3)
  - `sao_chep_bao_gia_bom_nhu_cu`: `copy($q)` vẫn ra báo giá tự lập như hiện nay (không regression).
- [x] **Step 2: FAIL.**
- [x] **Step 3:** cuối `copyBomIntoQuotation()` gọi `app(QuotationBomMaterializer::class)->materialize($quotation)`. Nếu test `luu_lai_tu_man_sua_khong_mat` vẫn đỏ: sửa `upsertBomProducts()` để không ghi đè 3 cột đó (chỉ ghi cột giá/VAT/GG/`show_children`/`unit_id` như hiện tại).
- [x] **Step 4: PASS** + chạy lại toàn bộ test báo giá: `php vendor/bin/phpunit --filter Quotation Modules/Assign/Tests` — mọi ca cũ vẫn xanh.
- [x] **Step 5: Commit** `feat(bao-gia-luu-tu-chua): tạo báo giá từ BOM chép tự chứa`.

### Task 3: Bộ đối chiếu 2 cách đọc + lệnh `quotation:verify-materialized`

**Files:**
- Create: `hrm-api/Modules/Assign/Services/QuotationBomConsistencyChecker.php`
- Create: `hrm-api/app/Console/Commands/VerifyMaterializedQuotations.php` (Kernel đã `load(__DIR__.'/Commands')`)
- Test: `hrm-api/Modules/Assign/Tests/Feature/QuotationBomConsistencyCheckerTest.php`

**Interfaces:**
- Produces: `QuotationBomConsistencyChecker::compare(Quotation $q): array` — danh sách lệch `[['qpp_id' => int|null, 'field' => string, 'bom' => mixed, 'self' => mixed]]`; rỗng = khớp. Cách "bom": dựng đúng như nhánh BOM của `DetailQuotationResource::toArray` (blp + `bom_list_groups`, thứ tự, `is_parent_with_children`) + `computeTotals` nhánh BOM; cách "self": như nhánh direct (qpp + `quotation_groups`) + `computeTotals` nhánh direct. So: số dòng, `qty_needed`, cây cha–con (theo `bom_list_product_id` ↔ id qpp), nhóm (tên + nhóm cha), thứ tự, `product_type`, `erp_product_id`, `unit_id`/tên ĐVT, `code`, `name`, `note`, `product_attributes`, `total_sale`, `total_vat`, `total_after_vat`, tổng giảm giá.
- Produces: lệnh `quotation:verify-materialized {--id=*}` in bảng `Báo giá | Số lệch | Trường lệch`, exit 1 nếu có lệch.

- [x] **Step 1: Test thất bại**: `khop_sau_khi_chep` (fixture + materialize ⇒ `compare() === []`); `bat_lech_sl` (sửa tay `qpp[C1].qty_needed` ⇒ có 1 lệch field `qty_needed`); `bat_lech_nhom`; `bat_lech_tong_tien` (đổi `qty_needed` cha ⇒ thấy cả `total_sale`); `lenh_exit_1_khi_lech` (`$this->artisan('quotation:verify-materialized', ['--id' => [$id]])->assertExitCode(1)`).
- [x] **Step 2: FAIL.**
- [x] **Step 3: Cài đặt.** Để gọi được 2 nhánh `computeTotals`/resource mà không sửa logic cũ: thêm vào `QuotationService` 1 hàm public `computeTotalsVia(Quotation $q, bool $asDirect): array` gọi lại đúng code của 2 nhánh hiện có (tách thân `resolveProductsAndPrices` theo tham số, không đổi hành vi mặc định).
- [x] **Step 4: PASS** + test báo giá cũ xanh.
- [x] **Step 5: Commit** `feat(bao-gia-luu-tu-chua): đối chiếu cách đọc BOM vs tự chứa + lệnh verify`.

### Task 4: Lệnh `quotation:materialize-bom`

**Files:**
- Create: `hrm-api/app/Console/Commands/MaterializeBomQuotations.php`
- Test: `hrm-api/Modules/Assign/Tests/Feature/MaterializeBomQuotationsCommandTest.php`

**Interfaces:** Consumes Task 1 + Task 3. Produces lệnh `quotation:materialize-bom {--dry-run} {--id=*}`.

- [x] **Step 1: Test thất bại**: `dry_run_khong_ghi_va_khong_sao_luu` (DB không đổi, không có file backup); `chay_that_ghi_va_sao_luu` (file `storage/app/backups/quotation-materialize-<YmdHis>.json` chứa toàn bộ qpp + `quotation_groups` của các báo giá được chọn **trước khi** ghi; sau chạy `compare()` rỗng); `chay_lai_khong_doi` (lần 2 in "đã chép" cho mọi báo giá, `rows_updated` tổng 0); `in_dong_lech_va_mo_coi` (output có mục "Không sửa (lệch ĐVT/mã ERP)" và "Dòng mồ côi" kèm id).
- [x] **Step 2: FAIL.**
- [x] **Step 3: Cài đặt.** Chọn báo giá `bom_list_id IS NOT NULL` (lọc `--id` nếu có); chạy thật: ghi backup 1 file JSON trước, rồi `materialize()` từng báo giá, sau mỗi báo giá gọi `compare()` và in kết quả; cuối in tổng (số báo giá, dòng ghi, nhóm tạo, lệch, mồ côi, báo giá còn lệch sau chép). Exit 1 nếu còn báo giá lệch sau chép.
- [x] **Step 4: PASS.**
- [x] **Step 5: Commit** `feat(bao-gia-luu-tu-chua): lệnh chuyển báo giá BOM cũ sang tự chứa (dry-run + sao lưu)`.

### Task 5: Soát chỗ đang đọc cột qpp của báo giá BOM (không code)

**Files:** ghi kết quả vào mục "Kết quả soát Task 5" cuối file plan này.

- [x] **Step 1:** grep toàn `hrm-api` + `TanPhatDev` (nhánh gop_db) các chỗ đọc `quotation_product_prices` / `productPrices` / `QuotationProductPrice` lấy `qty_needed`, `parent_id`, `quotation_group_id` **không** đi qua `isDirectQuotation()` (vd `ContractService::createFromQuotation`, `QuotationPromotionService::lineQtyBase`, báo cáo, xuất hàng).
- [x] **Step 2:** với mỗi chỗ: ghi file:dòng + hành vi đổi thế nào với báo giá BOM sau Đợt 1 (thường là từ sai → đúng).
- [x] **Step 3:** báo user danh sách trước khi deploy Đợt 1.

### Mốc Đợt 1 (cần user cho phép từng việc)
- [ ] Merge nhánh vào `gop_db-xuat-hang-cha-con`, deploy tester; `quotation:materialize-bom --dry-run` → chạy thật → `quotation:verify-materialized` = 0 lệch (11 báo giá).
- [ ] Prod TPE: như trên, sau khi user chốt lịch.

---

## ĐỢT 2 — gỡ nhánh đọc qua BOM (BE + FE)

Quy tắc phân loại mỗi chỗ dùng (spec 5.1): bỏ nhánh BOM mà người dùng báo giá BOM thấy thêm/bớt nút, ô, cột, chữ ⇒ **nghĩa nghiệp vụ** → `isFromBom()`; chỉ đổi nơi lấy dữ liệu ⇒ **cách đọc** → bỏ nhánh BOM, dùng nhánh direct.

### Task 6: Ảnh chụp chuẩn (golden) trước khi gỡ

**Files:**
- Create: `hrm-api/Modules/Assign/Tests/Feature/BomQuotationGoldenTest.php`
- Create: `hrm-api/Modules/Assign/Tests/Fixtures/bom_quotation_golden.json` (sinh 1 lần bằng biến môi trường `GOLDEN_WRITE=1`)

**Interfaces:** Produces `assertMatchesBomGolden(string $section, $actual)` (trait `BuildsBomQuotation`) — so với file golden, bỏ qua id/timestamp (thay bằng khoá fixture).

- [ ] **Step 1:** test chụp 5 phần cho fixture (đã materialize) **trên code hiện tại**: `detail_api` (JSON `GET /api/v1/assign/quotations/{id}` phần `products`, `groups`, tổng), `detail_api_no_cost` (user không quyền giá vốn), `excel_cells` (giá trị ô file export), `erp_payload` (`QuotationErpSyncService::buildPayload`), `history_groups` (`QuotationHistoryService::groupRecords` sau 1 lần sửa giá).
- [ ] **Step 2:** `GOLDEN_WRITE=1 php vendor/bin/phpunit …BomQuotationGoldenTest.php` sinh file; chạy lại không biến ⇒ PASS.
- [ ] **Step 3: Commit** `test(bao-gia-luu-tu-chua): ảnh chụp chuẩn báo giá BOM trước khi gỡ nhánh`.

### Task 7: `Quotation::isFromBom()` + `is_from_bom`

**Files:** Modify `hrm-api/Modules/Assign/Entities/Quotation.php` (cạnh `isDirectQuotation()` dòng 333), `Modules/Assign/Transformers/DetailQuotationResource.php` (cạnh `is_direct_quotation` dòng 368), `QuotationResource.php`. Test: thêm vào `BomQuotationGoldenTest`.

**Interfaces:** Produces `Quotation::isFromBom(): bool` (= `!empty($this->bom_list_id)`); API detail/list có `is_from_bom: bool`.

- [ ] **Step 1:** test `is_from_bom` true cho fixture BOM, false cho báo giá tự xây dựng. **Step 2:** FAIL. **Step 3:** cài. **Step 4:** PASS + golden xanh (golden bỏ qua khoá mới). **Step 5:** commit.

### Task 8: Nhóm G-a + G-b BE — đồng bộ ERP, khuyến mại, lịch sử, xuất Excel

**Files:** `QuotationErpSyncService::buildPayload`, `QuotationPromotionService::lineQtyBase/validateAndCalculate`, `QuotationHistoryService::groupRecords`, `Modules/Assign/Export/QuotationExcelExport` (`collectBomItems` → dùng `collectDirectItems`), `QuotationController::exportExcel/erpContractData`.

- [ ] **Step 1:** thêm ca golden `excel_show_children_0` (P2 `show_children=0` ⇒ không có dòng con của P2 trong Excel) (Review Focus 4). **Step 2:** chạy golden ⇒ PASS trên code cũ (mốc). **Step 3:** gỡ nhánh BOM ở các file trên theo quy tắc phân loại. **Step 4:** golden `excel_cells`, `erp_payload`, `history_groups`, `excel_show_children_0` PASS + test báo giá cũ xanh. **Step 5:** commit `refactor(bao-gia-luu-tu-chua): ERP/KM/lịch sử/Excel đọc 1 đường`.

### Task 9: Nhóm G-c — tính tiền, kiểm tra, import

**Files:** `QuotationService`: `resolveProductsAndPrices`, `computeTotals`, `allocateDiscount`, `recomputeUnitPriceAfterDiscount`, `ensureAllPricesPositive`, `applyBulkVat`, `assertParentSalePriceFloor`, `validateParentChildRules`, `upsertBomProducts`, `update`, `products`, `collectProjectTempGoodCodes`, `calculateValidityDate`, `resolveServiceVat`, `enforceErpInternalNote`, `projectHasAggregateBom`; `QuotationImportService` (`validateBomRows`, `resolveProjectGoodsByCode`); xoá `computeTotalsVia` nhánh BOM của Task 3 **sau cùng** (giữ checker chạy được tới hết task này).

- [ ] **Step 1:** golden tổng tiền + thêm ca import báo giá BOM (file mẫu import chỉ giá) — mốc trên code cũ. **Step 2:** PASS mốc. **Step 3:** gỡ; `upsertBomProducts` vẫn chỉ cho sửa cột giá khi `isFromBom()` (nghiệp vụ). **Step 4:** golden + toàn bộ test `--filter Quotation` xanh; `quotation:verify-materialized` trên DB rehearsal 0 lệch. **Step 5:** commit.

### Task 10: Nhóm G-d BE — Resource

**Files:** `DetailQuotationResource::toArray` (bỏ nhánh `else` dòng 105–163; nhánh direct phục vụ cả báo giá BOM), `QuotationResource`.

**Interfaces:** API detail báo giá BOM đổi shape sang shape direct (`parent_id` = id qpp, `quotation_group_id` có giá trị, `groups` từ `quotation_groups`) — **phải deploy cùng Task 11**.

- [ ] **Step 1:** cập nhật golden `detail_api` sang shape direct bằng cách **dịch** golden cũ (map `bom_list_product_id`→id qpp, `bom_list_group_id`→nhóm qpp) — viết hàm dịch trong test, không sinh lại golden. Giữ `detail_api_no_cost` (Review Focus 5). **Step 2:** FAIL. **Step 3:** gỡ nhánh. **Step 4:** PASS. **Step 5:** commit.

### Task 11: Nhóm G-d FE — màn báo giá

**Files:** `hrm-client/pages/assign/quotations/_id/edit.vue` (93 chỗ), `_id/index.vue` (11), `pages/assign/quotations/components/QuotationImportModal.vue` (3), `components/assign/quotation/QuotationPrintPreview.vue` (5), `pages/assign/summary-quotations/_id/index.vue` (1). E2E: `e2e/tests/bao-gia-bom-tu-chua.spec.ts` (mới).

**Interfaces:** Consumes `is_from_bom` (Task 7), shape direct (Task 10). Produces computed `isFromBom` trên `edit.vue`/`index.vue`.

- [ ] **Step 1: e2e chụp mốc trên code cũ** (fixture báo giá BOM có cha–con + nhóm 2 cấp, đăng nhập namdangit): đo DOM — số dòng hàng, thứ tự mã, STT, tên nhóm + cấp, ô nào là `input` (chỉ cột giá), có/không nút Thêm hàng/Thêm nhóm/Mẫu dữ liệu, tiêu đề "Chi tiết sản phẩm — sửa giá", cột YCBG, tổng cuối bảng; màn xem `index.vue` + bản in. Lưu số đo vào `e2e/fixtures/bao-gia-bom-moc.json`.
- [ ] **Step 2:** thay mọi `isDirectQuotation && canEdit` / `!isDirectQuotation` mang nghĩa nghiệp vụ → `!isFromBom && canEdit` / `isFromBom`; bỏ nhánh dữ liệu BOM (`bom_list_product_id` làm khoá cây, `children` theo `p.bom_list_product_id`) — dùng nhánh direct. Tự kiểm: `grep -n "bom_list_product_id\|isDirectQuotation" pages/assign/quotations components/assign/quotation` chỉ còn chỗ gửi lại `bom_list_product_id` trong payload lưu (nếu BE cần).
- [ ] **Step 3:** e2e chạy lại ⇒ số đo khớp mốc 100%; thêm ca báo giá tự xây dựng (không regression: vẫn thêm/xoá hàng được). Chạy **toàn bộ** bộ e2e báo giá, đọc dòng tổng kết (serial ⇒ "did not run" ≠ passed).
- [ ] **Step 4:** commit `refactor(bao-gia-luu-tu-chua): màn báo giá đọc 1 đường, khoá danh sách theo isFromBom`.

### Task 12: Nhóm G-e — Hàng hoá dự án, hàng tạm

**Files:** `ProductProjectController` (`reuseChildren`, `buildQuery`, `hydrateAndTransform`, `ychgFilterOptions`, `quotationKeyQuery`), `TempProductService::linkSourceLines/assertCanEdit/buildTempChildren`, `BomListService::preloadTempProductProjectsByCode/collectSameProjectTempCodes`.

- [ ] **Step 1:** test mốc trên code cũ: (a) màn Hàng hoá dự án của dự án fixture — số dòng + nguồn (không đếm trùng BOM + báo giá BOM); (b) tạo mã ERP cho 1 hàng tạm trên BOM ⇒ dòng qpp cùng nguồn nhận `erp_product_id`. **Step 2:** PASS mốc. **Step 3:** chỉ gỡ chỗ đọc hàng báo giá qua BOM; giữ lọc theo `type`/`bom_list_id` (nguồn gốc) và link `bom_list_product_id`. **Step 4:** PASS. **Step 5:** commit.

### Task 13: Chốt — không còn nhánh đọc BOM + A1 (HĐ)

**Files:** Test `hrm-api/Modules/Assign/Tests/Feature/ContractFromBomQuotationTest.php`; cập nhật `.plans/hop-dong/ra-soat-dong-nhat-bao-gia-hd.md` (A1 → xong).

- [ ] **Step 1:** test `lap_hd_tu_bao_gia_bom_dung_sl_cha_con_nhom`: fixture báo giá BOM Trúng thầu → `ContractService::createFromQuotation` ⇒ dòng HĐ `P1` SL 2, `C1` cha = dòng HĐ `P1`, nhóm HĐ "G1.1" con của "G1".
- [ ] **Step 2:** PASS (đã đúng nhờ Đợt 1).
- [ ] **Step 3:** grep `bomListProduct|bom_list_products|bom_list_groups|isDirectQuotation` trong các file báo giá (BE+FE) ⇒ chỉ còn: luồng BOM tự đọc BOM, link hàng tạm, `materializeBomRowsAsDirect`/materializer, checker (đã gỡ nhánh BOM ở Task 9 ⇒ checker chỉ còn dùng trong lệnh lịch sử — **xoá lệnh verify + checker** nếu không còn cần, ghi lý do). Ghi danh sách còn lại vào plan.
- [ ] **Step 4:** chạy toàn bộ `php vendor/bin/phpunit Modules/Assign/Tests` + bộ e2e báo giá + golden. **Step 5:** commit.

**Kết quả Task 13 (23/11):** test `ContractFromBomQuotationTest` PASS (HĐ P1 SL 2, C1/C2 cha = P1, nhóm G1.1 con G1, tổng SL khớp). Soát grep `bomListProduct|bom_list_products|bom_list_groups|isDirectQuotation|bom_list_product_id|bom_list_group_id` (BE Modules/Assign + FE quotations): **0 chỗ đọc dòng báo giá qua BOM**. Còn lại:
- (i) BOM đọc BOM của nó: `BomListService`, `BomListHistoryService`, `BomListController`, `DetailBomListResource`, `BomListProduct/Group` entity.
- (ii) link hàng tạm / dấu vết: `QuotationProductPrice::bomListProduct`, `QuotationService` copyBomIntoQuotation (:1588, :1722, :2253), `QuotationImportService` (price_id + bom_list_product_id), `QuotationUpdateRequest`, FE `edit.vue` :4835–4839 (gửi khoá dấu vết).
- (iii) materializer / checker / lệnh: `QuotationBomMaterializer`, `QuotationBomConsistencyChecker`, `QuotationService::materializeBomRowsAsDirect` (:2169–2283, không sửa). **Giữ có chủ đích** (lệnh `quotation:verify-materialized`, checker, `materialize-bom`, `restore-materialized`): verify là cổng prod của Đợt 1, materializer còn dùng lúc tạo báo giá từ BOM; checker sạch tầm thường trên code Đợt 2.
- (iv) lọc nguồn: `ProductProjectController` (Hàng hoá dự án đọc BOM + báo giá làm 2 nguồn), `QuotationService` :2694 / `QuotationImportService` :2116 (mã hàng tạm đã dùng trong BOM duyệt).
- (v) nghĩa nghiệp vụ: `Quotation::isDirectQuotation/isFromBom` (BG BOM chỉ sửa giá: `upsertPrices`, `validateParentChildRules`, `ensureAllPricesPositive`, import), `DetailQuotationResource` `is_direct_quotation` (FE còn đọc), `SummaryQuotationService` (bom_list_id = null cho BG tổng), `QuotationController:1544` (đối tượng ảo tên `bom_list_group_id` gán từ `quotation_group_id` — chỉ tên trường, nguồn là qpp), `QuotationService:1100/4712/4767` (sao chép/phân bổ mang theo khoá dấu vết), FE `edit.vue` :5981–5985 (tạo báo giá từ danh sách BOM chưa lưu).


---

## Kết quả soát Task 5
(22/11 — chi tiết: `hrm-api/.superpowers/sdd/plan-bao-gia-luu-tu-chua/task-5-report.md` trong worktree; controller đã tự đọc lại 3 chỗ "cần hỏi")

Sau Đợt 1, các chỗ đọc thẳng `quotation_product_prices` (không phân nhánh BOM) sẽ thấy SL / cha–con / nhóm thật của báo giá BOM:
- **Sai → đúng (5):** `ContractService::createFromQuotation` + `recomputeTotals` (HĐ HRM từ báo giá BOM hết SL 0 — A1), `SummaryQuotationService` xem trước + chép dòng (:175, :450) hết SL 0, …
- **Đổi hành vi (3) — USER CHẤP NHẬN CẢ 3 (22/11), đã kiểm code:**
  1. `QuotationController::erpEligibleQuery` (:1247–1275): luật hiện có "loại báo giá có hàng cha–con khỏi danh sách lập HĐ ERP (ERP chỉ nhận báo giá phẳng)". Hôm nay báo giá BOM có hàng con **lọt** luật này (qpp không có `parent_id`) và sang ERP thành bảng phẳng; sau Đợt 1 sẽ **bị loại** như báo giá tự xây dựng có cha–con.
  2. `SummaryQuotationService::assertConsistentProducts` (:269): báo giá tổng kiểm "cấu trúc cha/con" giữa các nguồn — nguồn là báo giá BOM nay mới có cấu trúc thật ⇒ có thể chặn gộp mà trước không chặn.
  3. `QuotationAnchorService::indexRows` (:224): so với báo giá Mỏ neo theo cấu trúc parent/child/single — tương tự (2).
- **Không ảnh hưởng (~13)** + 4 chỗ đã lọc bỏ báo giá BOM sẵn.
- Dữ liệu: local/tester/prod đều 11 báo giá BOM, 0 Trúng thầu, 0 HĐ ⇒ hiện chưa có bản ghi nào rơi vào 3 chỗ trên.

### Checkpoint — 2026-11-22
Vừa hoàn thành: spec duyệt; plan 13 task (Đợt 1: T1–T5, Đợt 2: T6–T13).
Đang làm dở: —
Bước tiếp theo: user duyệt plan + chọn cách thực thi; hỏi riêng lệnh code (repo hrm-api + hrm-client, nhánh mới `gop_db-bao-gia-luu-tu-chua` từ origin/gop_db, worktree mới, không chạy lệnh dữ liệu vào DB nào).
Blocked:

### Checkpoint — 2026-11-22 (tối)
Vừa hoàn thành: Đợt 1 Task 1–5 (subagent, review từng task + review toàn nhánh). hrm-api nhánh `gop_db-bao-gia-luu-tu-chua` (worktree `websites/wt-bao-gia-luu-tu-chua`), 9 commit 2954f249a..03cbe711f, CHƯA push. Ngoài plan thêm (review toàn nhánh yêu cầu): lệnh `quotation:restore-materialized {file} {--dry-run}` + dry-run của `quotation:materialize-bom` báo trước khớp/lệch. Thăm dò trên 11 báo giá BOM thật (rehearsal, rollback): 11/11 khớp, chạy lại không đổi.
Đang làm dở: —
Cập nhật 22/11: (1) ĐÃ SỬA — lệnh khôi phục từ chối khi DB trong file sao lưu khác/thiếu, trừ khi `--force` (commit e698bc8ad, test Đợt 1 42/42 trên rehearsal) ⇒ nhánh 10 commit 2954f249a..e698bc8ad, chưa push; (2) ĐÃ CHỐT — user chấp nhận cả 3 thay đổi hành vi.

Merge 22/11: đã merge vào `gop_db-xuat-hang-cha-con` (hrm-api dd671bde2) + push; test Đợt 1 42/42 trên code đã merge.

Deploy tester 22/11: hrm_crm api dd671bde2 · client 0a9da156c; chạy 35 migration (đợt merge gop_db: Agent/Chat/Vấn đề v2/nhắc việc…) lẻ bằng --path, còn 0 chờ; catalog-sync, route:cache, queue:restart, restart pm2 erp_tpe `hrm-crm-socket-8890`; site 200. Chạy materialize tester 22/11 20:32: dry-run khớp → chạy thật 11 BG · 100 dòng · 8 nhóm · lệch/mồ côi/lỗi 0; sao lưu `/var/www/hrm_crm/hrm-api/storage/app/backups/quotation-materialize-20261122203259.json`, log `storage/logs/quotation-materialize-20261122203259.log`; verify 11/11 khớp (exit 0); dry-run lại: đã chép sẵn 11, 0 dòng sẽ ghi.

Kiểm A1 22/11 (tinker trên rehearsal, mọi thứ trong transaction + rollback — DB không đổi): BG-2026-00057 (#57) đặt tạm Trúng thầu, lập HĐ bằng `ContractService::createFromQuotation` dưới tên người lập. Cách lưu cũ ⇒ HĐ 7 dòng SL 0, không cha–con (đúng lỗi A1). Sau chuyển ⇒ HĐ 7 dòng tổng SL 7, 6 dòng con đúng cha COGI-EXACTLINEARPLUS:07. Ghi chú: cả 11 BG BOM đều bị guard DSTC chặn lập HĐ (hàng chưa gắn tính chất / hàng tạm) — vấn đề dữ liệu hàng, không thuộc Đợt 1; lượt thử phải tạm gắn loại hàng cho EPSO-EPSONL1210 (product_type_id NULL) trong transaction. Script: scratchpad hd_from_bom_probe57.php. Không kiểm được qua giao diện tester (chỉ người lập BG mới lập HĐ; in token bị auto mode chặn).

Bước tiếp theo: (3) merge vào `gop_db-xuat-hang-cha-con` + deploy tester + chạy dry-run → chạy thật → verify (mỗi bước hỏi user); (4) Đợt 2 (Task 6–13) chờ lệnh riêng.
Blocked: chờ user.
Ghi nhận lỗi có sẵn (ngoài luồng): báo giá BOM chưa bao giờ hiện tỷ suất hàng tạm — `DetailQuotationResource.php:124` tra theo id dòng BOM, `calculateTempProductMargins` trả theo id dòng báo giá. Tự hết ở Đợt 2 (Task 10).

---

## Checklist deploy BẮT BUỘC (review toàn nhánh Đợt 2, 23/11)

Nhánh chứa cả Đợt 1 + Đợt 2. Code Đợt 2 chạy trên báo giá BOM CHƯA chép ⇒ SL 0 / mất nhóm / ERP nhận SL 0 / tổng 0. `verify-materialized` chỉ có ý nghĩa trên code Đợt 1 (trên code Đợt 2 luôn sạch).

1. Deploy code **Đợt 1** (commit e698bc8ad hoặc merge tương đương) — KHÔNG merge cả nhánh một lượt.
2. Đếm trước (chỉ đọc):
   - (a) dòng BOM của báo giá BOM không có qpp: `SELECT COUNT(*) FROM bom_list_products b JOIN quotations q ON q.bom_list_id=b.bom_list_id LEFT JOIN quotation_product_prices p ON p.quotation_id=q.id AND p.bom_list_product_id=b.id WHERE p.id IS NULL;` — phải 0.
   - (b) qpp.unit_id NULL nhưng blp.unit_id có: `SELECT COUNT(*) FROM quotation_product_prices p JOIN quotations q ON q.id=p.quotation_id AND q.bom_list_id IS NOT NULL JOIN bom_list_products b ON b.id=p.bom_list_product_id WHERE p.unit_id IS NULL AND b.unit_id IS NOT NULL;` (sau fix wave materializer tự điền — vẫn đếm để biết).
3. `quotation:materialize-bom --dry-run` → chạy thật (tee log, giữ file sao lưu) → `quotation:verify-materialized` exit 0.
4. Deploy **Đợt 2** (api + client CÙNG LÚC, giờ vắng; báo người dùng F5 các tab Sửa báo giá đang mở — fix I1 đã chặn lưu mất giá, sẽ báo "tải lại trang").
5. Ngay sau deploy Đợt 2: `quotation:materialize-bom --dry-run` phải ra **"Dòng sẽ ghi: 0"** và exit 0.
6. Tester: chạy `quotation:materialize-bom` đã làm trên code Đợt 1 (22/11) ⇒ tester chỉ cần bước 2, 4, 5.
