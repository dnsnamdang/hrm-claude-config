# Contract List Actions — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Đưa bộ action đầy đủ theo loại HĐ lên màn Danh sách hợp đồng HRM — HĐ bán (`assign/contracts`) bằng DS HĐ hãng ERP, HĐ dịch vụ WR (`customer-care/wr-service-contracts`) bằng DS SC‑BH ERP — ghép màn có sẵn, báo "chưa phát triển" cho màn chưa có.

**Architecture:** FE‑first. Mở rộng `getRowActions(item)` + `handleRowAction` ở 2 màn list; action sinh chứng từ điều hướng sang màn tạo kèm query param định danh HĐ; màn tạo đọc param để nạp sẵn HĐ (dispatcher prefill theo mẫu `prefillHrmContract`). BE bổ sung cờ `is_can_*` (fail‑closed) ở `ContractResource` / `WrServiceContractListResource`, map từ điều kiện `can*()` của ERP. Action chưa có màn hiện nút + toast "Tính năng chưa phát triển".

**Tech Stack:** hrm-api (Laravel 8, PHP 7.4, phpunit), hrm-client (Nuxt 2/Vue 2, `V2BaseRowActions`, `V2Footer`), Playwright MCP để kiểm FE.

**Spec:** `HRM/.plans/contract-list-actions/design.md`

## Global Constraints

- Cờ quyền **fail‑closed**: mọi `is_can_*` mặc định `false`, chỉ bật từ BE/`$store.state.permissions`. Cấm literal `true`.
- Nút sinh chứng từ chưa có màn → **vẫn hiện**, `handleRowAction` bắn `this.$toasted.global.info({ message: 'Tính năng chưa phát triển' })`. Nút sinh chứng từ có màn → ẩn/hiện theo cờ `is_can_*`, bấm điều hướng kèm param HĐ.
- **Màn chi tiết phải khớp màn DS** (cùng danh sách + điều kiện hiện/ẩn) — CLAUDE.md §7.2. Sửa list thì kiểm luôn footer detail.
- Component chuẩn: `V2BaseRowActions` (list), `V2Footer`/`#custom-actions` (detail). Action object `{ key, title, icon, to?, visible, danger? }`; emit ra **chuỗi** `action.key`.
- Permission theo **mã** trong Catalog + `php artisan permission:catalog-sync`; tái dùng mã ERP có sẵn (thêm `hrm` vào `platforms`), không seeder/migration.
- Số/ngày theo chuẩn quốc tế (không phát sinh số mới ở đây).
- phpunit HRM **không chạy 2 process song song** (DB thật) — chạy tuần tự.

## Review Focus

- **HĐ không đủ điều kiện vẫn hiện nút sinh chứng từ** → cờ `is_can_*` phải phản ánh đúng trạng thái HĐ (chưa duyệt/đã thanh lý/hết hàng), không chỉ quyền. Test ở Task 1 & Task 5.
- **Bấm action sinh chứng từ nhưng màn tạo không nạp HĐ** (param sai tên / nhánh prefill thiếu) → test param↔prefill ở Task 3, 4, 6.
- **Nút "chưa phát triển" hiện ở trạng thái nháp/chờ duyệt** (gây hiểu nhầm) → điều kiện gọn `isActiveContract` ở Task 2 & 7.
- **Màn chi tiết lệch list** sau khi thêm action → bước đối chiếu detail ở Task 2 & 7.
- **WR "Xem HTHT"/"Duyệt"**: Xem HTHT phải là toast "chưa phát triển"; Duyệt giữ confirm tại chỗ (không đổi sang màn HTHT) → Task 7.

---

## PHẦN A — HĐ BÁN (`assign/contracts`)

### Task 1: BE — cờ `is_can_*` mới cho HĐ bán

**Files:**
- Modify: `hrm-api/Modules/Assign/Entities/Contract.php` (thêm accessor điều kiện) — xác định file Entity thực tế qua `grep -rl "class Contract" Modules/Assign/Entities`.
- Modify: `hrm-api/Modules/Assign/Transformers/ContractResource.php` (block `$flags` ~dòng 72–203) — thêm field.
- Test: `hrm-api/Modules/Assign/Tests/Feature/ContractRowActionFlagsTest.php` (tạo mới).

**Interfaces:**
- Produces (field trong `ContractResource` cho mỗi dòng HĐ bán type 1):
  - `is_can_create_prepick_request: bool` — điều kiện ERP `FirmContract::canProductPrepick()` chuyển sang HRM (người lập/được quyền + HĐ đã hiệu lực + còn hàng chưa xuất giữ). Dùng lại nền tảng của `is_can_create_export_request`.
  - `is_can_create_borrow_sell_request: bool` — ERP `canProductExport()` (cùng cổng xuất hàng; borrow-sell BE đã có picker — xem Task 4).
  - `is_can_create_promotion_export: bool` — ERP `canProductExportPromotion()` = HĐ còn quà KM (combo KM remaining > 0).
  - `is_can_close: bool` — ERP `canClose()`; chỉ thêm nếu HRM có endpoint đóng HĐ bán (xác nhận ở Step 3, nếu chưa có → chuyển "Đóng HĐ" sang nhóm "chưa phát triển", bỏ cờ).
  - (Đã có, tái dùng: `is_can_cancel_approve`, `is_can_create_export_request`, `is_can_request_service_accounting/cost/shipping`, `is_can_create_plbs/plg`, `is_can_liquidate`, `is_can_view_support_accounting`, `is_can_approve`.)
- Placeholder "chưa phát triển" (Quản lý HĐ, Quản lý vận chuyển, Quyết toán, Báo cáo lãi/lỗ, In biên bản nghiệm thu) **KHÔNG cần cờ BE mới** — FE gate bằng computed `isActiveContract(item)` (xem Task 2).

- [x] **Step 1: Đọc điều kiện ERP tới gốc.** Đọc `app/Http/Controllers/Sale/Firm/FirmContractController.php` + model FirmContract cho `canProductPrepick()`, `canProductExport()`, `canProductExportPromotion()`, `canClose()`. Ghi lại từng điều kiện (trạng thái + người) vào comment đầu accessor.
- [x] **Step 2: Viết test thất bại** `ContractRowActionFlagsTest`: tạo HĐ bán ở các trạng thái (nháp / đã duyệt hiệu lực / đã thanh lý) + 1 HĐ có dòng KM và 1 không; assert `is_can_create_prepick_request`, `is_can_create_borrow_sell_request`, `is_can_create_promotion_export` đúng bool theo từng trạng thái (bám mẫu `BorrowSellHrmContractTest` cho dữ liệu HĐ + KM remaining). Dùng API list HĐ (`GET assign/contracts?type=1`) đọc field.
- [x] **Step 3: Chạy test, xác nhận FAIL** (field chưa tồn tại). Đồng thời `grep -rn "close\|dong-hop-dong" Modules/Assign/Routes` để xác nhận có/không endpoint đóng HĐ bán → chốt có thêm `is_can_close` hay chuyển "Đóng HĐ" sang placeholder.
- [x] **Step 4: Thêm accessor** `getIsCanCreatePrepickRequestAttribute()`, `getIsCanCreateBorrowSellRequestAttribute()`, `getIsCanCreatePromotionExportAttribute()` (+ `getIsCanCloseAttribute()` nếu Step 3 xác nhận có endpoint) trong `Contract` Entity, điều kiện map từ Step 1, **mặc định false**. Thêm field vào block `$flags` của `ContractResource` (cả nhánh list ~72 và map ~175).
- [x] **Step 5: Chạy test, xác nhận PASS.** Run: `php artisan test Modules/Assign/Tests/Feature/ContractRowActionFlagsTest.php` (tuần tự).
- [x] **Step 6: Commit** (`feat(assign): cờ is_can_* cho action sinh chứng từ HĐ bán`).

### Task 2: FE — bộ action HĐ bán (list + detail)

**Files:**
- Modify: `hrm-client/pages/assign/contracts/index.vue` — nhánh mặc định của `getRowActions(item)` (~1122–1227) + `handleRowAction` (~1393).
- Modify: footer màn chi tiết HĐ bán — `grep -rln "V2Footer\|support-accounting" hrm-client/pages/assign/contracts/_id` để tìm, đối chiếu cùng tập action.
- Verify: Playwright MCP (`http://127.0.0.1:3000`).

**Interfaces:**
- Consumes (từ Task 1): các cờ `is_can_create_prepick_request`, `is_can_create_borrow_sell_request`, `is_can_create_promotion_export`, `is_can_cancel_approve`, (`is_can_close`).
- Produces (helper dùng chung): `isActiveContract(item): bool` — HĐ đã hiệu lực, không ở nháp/chờ duyệt/từ chối; dùng gate các nút placeholder.

- [x] **Step 1: Thêm computed/method `isActiveContract(item)`** trong `index.vue`, đọc từ `item.status` (map trạng thái "đã duyệt/đang thực hiện/…"), mặc định false cho nháp/chờ duyệt/từ chối.
- [x] **Step 2: Thêm action sinh chứng từ** vào mảng nhánh mặc định của `getRowActions`, ngay sau `export_request`:
  - `prepick_request` — title "Yêu cầu xuất giữ", icon `ri-archive-line`, `to: /finance/product-prepick-requests/create?hrm_contract_id=${item.id}`, `visible: !!item.is_can_create_prepick_request`.
  - `borrow_sell_request` — title "Yêu cầu xuất bán hàng mượn", icon `ri-hand-coin-line`, `to: /finance/borrow-sell-requests/create?hrm_contract_id=${item.id}`, `visible: !!item.is_can_create_borrow_sell_request`.
  - `promotion_export` — title "Yêu cầu xuất hàng khuyến mại", icon `ri-gift-line`, `to: /finance/product-export-requests/create?hrm_contract_promotion=${item.id}`, `visible: !!item.is_can_create_promotion_export`.
- [x] **Step 3: Thêm action lifecycle:**
  - `cancel_approve` — title "Hủy duyệt", icon `ri-close-circle-line`, danger, `visible: !!item.is_can_cancel_approve`; `handleRowAction` gọi confirm + API hủy duyệt sẵn có rồi `fetch` lại list.
  - `close` — title "Đóng hợp đồng", icon `ri-inbox-archive-line`, `visible: !!item.is_can_close` **nếu** Task 1 Step 3 có endpoint; nếu không → chuyển sang nhóm placeholder Step 4.
- [x] **Step 4: Thêm nút placeholder "chưa phát triển"** (`visible: isActiveContract(item)`), `handleRowAction` bắn toast `'Tính năng chưa phát triển'`:
  - `manage_payment` "Quản lý hợp đồng" (`ri-settings-3-line`), `manage_transport` "Quản lý vận chuyển" (`ri-truck-line`), `settlement_contract` "Quyết toán hợp đồng" (`ri-calculator-line`), `report_analysis` "Báo cáo phân tích lãi/lỗ" (`ri-line-chart-line`), `print_acceptance_report` "In biên bản nghiệm thu" (`ri-file-text-line`).
- [x] **Step 5: Mở rộng `handleRowAction`** cho `cancel_approve` (confirm+API), `close` (confirm+API nếu có), và nhánh gộp 5 key placeholder → toast "chưa phát triển". Action có `to` thì `V2BaseRowActions` tự điều hướng — không cần nhánh.
- [x] **Step 6: Đồng bộ footer màn chi tiết HĐ bán** — thêm đúng các action trên vào `V2Footer`/`#custom-actions`, cùng điều kiện `visible`. Kiểm: cùng 1 HĐ, số nút list = số nút detail.
- [x] **Step 7: Kiểm Playwright** trên `/assign/contracts`: HĐ đã duyệt hiện đủ nút; bấm "Yêu cầu xuất bán hàng mượn" sang `/finance/borrow-sell-requests/create?hrm_contract_id=` và HĐ được nạp (sau Task 4); bấm "Quản lý vận chuyển" ra toast "Tính năng chưa phát triển". HĐ nháp không hiện nút sinh chứng từ/placeholder.
- [x] **Step 8: Commit** (`feat(assign): bộ action đầy đủ màn DS + chi tiết HĐ bán`).

### Task 3: FE — nhánh prefill màn YCXH (KM type 22 + WR SC‑BH)

**Files:**
- Modify: `hrm-client/pages/finance/product-export-requests/components/ProductExportRequestForm.vue` — dispatcher prefill theo query (~3160–3170) + thêm method `prefillPromotionContract(id)`, `prefillWrServiceContract(id)` (mẫu `prefillHrmContract` ~3759).
- Modify: `hrm-client/pages/finance/product-export-requests/create.vue` — giữ nguyên (dòng 50 chỉ xoá query khi "Lưu và tiếp tục").

**Interfaces:**
- Consumes (query): `?hrm_contract_promotion=<id>` (từ Task 2), `?wr_service_contract_repair=<id>` (từ Task 7).
- Produces: form tự chọn loại + nạp HĐ khi mở màn tạo từ 2 param trên.

- [x] **Step 1:** Trong dispatcher prefill, thêm nhánh: `else if (!isEdit && query.hrm_contract_promotion) → prefillPromotionContract(query.hrm_contract_promotion)`; `else if (!isEdit && query.wr_service_contract_repair) → prefillWrServiceContract(query.wr_service_contract_repair)`.
- [x] **Step 2:** `prefillPromotionContract(id)`: `this.form.type = 22; this.onTypeChange();` rồi gọi picker loại 22 (HĐ còn quà KM) lọc theo id (tái dùng endpoint picker promo sẵn có — xác nhận tên qua phần `isHrmPromoType` của form), set contract + nạp dòng combo KM. Báo lỗi nếu HĐ không đủ điều kiện (toast như `prefillHrmContract`).
- [x] **Step 3:** `prefillWrServiceContract(id)`: set `this.form.type` = loại xuất WR SC‑BH (16/17 — chọn theo loại dịch vụ HĐ; đọc cách form hiện phân biệt 16/17 ở block `wr_service_contracts`, mặc định loại phù hợp), `onTypeChange()`, gọi picker nguồn `wr_service_contracts` lọc theo id, set + nạp dòng hàng.
- [x] **Step 4: Kiểm Playwright:** mở `/finance/product-export-requests/create?hrm_contract_promotion=<idHĐcóKM>` → loại = "Xuất khuyến mại hợp đồng", HĐ + dòng KM nạp sẵn. Mở `?wr_service_contract_repair=<idWR>` → loại WR SC‑BH, HĐ nạp sẵn.
- [x] **Step 5: Commit** (`feat(finance): prefill YCXH từ HĐ bán (KM) và HĐ dịch vụ (SC-BH)`).

### Task 4: FE — nhánh prefill màn xuất bán hàng mượn & xuất giữ

**Files:**
- Modify: `hrm-client/pages/finance/borrow-sell-requests/create.vue` (+ form/components `ExportRequestPickerModal.vue` nếu cần) — đọc `?hrm_contract_id=` / `?wr_service_contract=` nạp sẵn HĐ (BE picker đã sẵn: `BorrowSellHrmContractTest`).
- Modify: `hrm-client/pages/finance/product-prepick-requests/create.vue` (+ `components/ContractSearchModal.vue`) — đọc `?hrm_contract_id=` / `?wr_service_contract=` nạp sẵn HĐ (modal đã map 1/2→contracts, 3→wr_service_contracts).

**Interfaces:**
- Consumes (query): borrow-sell nhận `?hrm_contract_id=` (Task 2) và `?wr_service_contract=` (Task 7); prepick tương tự.
- Produces: 2 màn tạo tự nạp HĐ nguồn khi có query param (mẫu `prefillHrmContract`: gọi picker lọc theo id, set contract, nạp dòng).

- [x] **Step 1:** Đọc `created`/form 2 màn để biết điểm khởi tạo + method chọn HĐ hiện có (qua picker modal). Xác nhận chưa đọc query (recon đã thấy không có `$route.query`).
- [x] **Step 2:** Thêm nhánh prefill-from-query ở mỗi form: nếu `!isEdit` và có `hrm_contract_id`/`wr_service_contract` → gọi đúng API picker lọc theo id + loại nguồn, chọn HĐ như khi chọn tay (giữ nguyên ràng buộc điều kiện của picker), nạp dòng hàng. Không đủ điều kiện → toast báo.
- [x] **Step 3: Kiểm Playwright:** `/finance/borrow-sell-requests/create?hrm_contract_id=<id>` và `/finance/product-prepick-requests/create?hrm_contract_id=<id>` nạp sẵn HĐ + dòng hàng; param WR tương tự (sau Task 7).
- [x] **Step 4: Commit** (`feat(finance): prefill HĐ cho màn xuất bán hàng mượn & xuất giữ`).

---

## PHẦN B — HĐ DỊCH VỤ WR (`customer-care/wr-service-contracts`)

### Task 5: BE — cờ `is_can_*` mới cho HĐ dịch vụ WR

**Files:**
- Modify: `hrm-api/Modules/CustomerCare/Entities/WrServiceContract/WrServiceContract.php` (accessor điều kiện).
- Modify: `hrm-api/Modules/CustomerCare/Transformers/WrServiceContractResource/WrServiceContractListResource.php` (~53–65) + `WrServiceContractResource.php` (detail — đồng bộ).
- Test: `hrm-api/Modules/CustomerCare/Tests/Feature/WrServiceContractRowActionFlagsTest.php` (tạo mới).

**Interfaces:**
- Produces (field mỗi dòng WR):
  - `is_can_create_prepick_request: bool` — ERP `canProductPrepick()`.
  - `is_can_create_export_request: bool` — ERP `canProductExport()` ("bán SC‑BH" = xuất hàng).
  - `is_can_create_borrow_sell_request: bool` — ERP `canProductExport()`.
  - `is_can_accounting_cost: bool` — ERP `canAccountingCost()`.
  - `is_can_assign_task: bool` — ERP `canAssignTask()`.
  - (Đã có: `is_can_edit/delete/approve/reject/un_approve/close/change_reception/reject_reception`, `has_template`.)
- Placeholder (Quản lý HĐ, Quản lý vận chuyển, Quyết toán, Phụ lục bổ sung/giảm, **Xem HTHT**) → FE gate `isActiveContract`, không cần cờ BE.

- [x] **Step 1: Đọc điều kiện ERP tới gốc** trong `Customercare\WarrantyRepairContractsController` + model cho `canProductPrepick/canProductExport/canAccountingCost/canAssignTask`. Ghi vào comment accessor.
- [x] **Step 2: Viết test thất bại** `WrServiceContractRowActionFlagsTest`: HĐ WR ở các trạng thái (nháp / đã duyệt / đang xử lý); assert 5 cờ mới đúng bool qua API list.
- [x] **Step 3: Chạy test, xác nhận FAIL.**
- [x] **Step 4: Thêm accessor + field** vào Entity + 2 Resource (list & detail), mặc định false.
- [x] **Step 5: Chạy test, xác nhận PASS** (tuần tự).
- [x] **Step 6: Commit** (`feat(customercare): cờ is_can_* action sinh chứng từ HĐ dịch vụ WR`).

### Task 6: FE — bộ action HĐ dịch vụ WR (list + detail)

**Files:**
- Modify: `hrm-client/pages/customer-care/wr-service-contracts/index.vue` — `getRowActions` (~606–674) + `handleRowAction` (~678–688).
- Modify: footer chi tiết WR (`pages/customer-care/wr-service-contracts/_id`) — đối chiếu cùng tập action.
- Verify: Playwright MCP.

**Interfaces:**
- Consumes (Task 5): 5 cờ mới + các cờ sẵn có.
- Produces: `isActiveContract(item)` (như Task 2) cho gate placeholder.

- [x] **Step 1:** Thêm action sinh chứng từ vào `getRowActions` (đặt sau nhóm sửa/xóa, trước print):
  - `prepick_request` "Yêu cầu xuất giữ" (`ri-archive-line`) → `/finance/product-prepick-requests/create?wr_service_contract=${item.id}`, `visible: !!item.is_can_create_prepick_request`.
  - `export_request` "Yêu cầu xuất hàng" (`ri-truck-line`) → `/finance/product-export-requests/create?wr_service_contract_repair=${item.id}`, `visible: !!item.is_can_create_export_request`.
  - `borrow_sell_request` "Yêu cầu xuất bán hàng mượn" (`ri-hand-coin-line`) → `/finance/borrow-sell-requests/create?wr_service_contract=${item.id}`, `visible: !!item.is_can_create_borrow_sell_request`.
  - `accounting_cost` "Yêu cầu hạch toán chi phí" (`ri-money-dollar-circle-line`) → `/finance/wr-accounting-service-requests/create?wr_service_contract_id=${item.id}`, `visible: !!item.is_can_accounting_cost`.
  - `assign_task` "Tạo phiếu giao việc" (`ri-task-line`) → `/customer-care/wr-assign-tasks/create?wr_service_contract_id=${item.id}`, `visible: !!item.is_can_assign_task`.
- [x] **Step 2:** Thêm placeholder (`visible: isActiveContract(item)`, toast "chưa phát triển"): `view_support_accounting` "Xem hỗ trợ hạch toán" (`ri-calculator-line`), `manage_payment` "Quản lý hợp đồng", `manage_transport` "Quản lý vận chuyển", `settlement_contract` "Quyết toán hợp đồng", `addition_annex` "Lập phụ lục bổ sung", `decrease_annex` "Lập phụ lục giảm". **Giữ `approve` (Duyệt hiệu lực) confirm tại chỗ như hiện tại — KHÔNG đổi sang màn HTHT.**
- [x] **Step 3:** Mở rộng `handleRowAction`: gộp 6 key placeholder → toast "Tính năng chưa phát triển"; action có `to` tự điều hướng.
- [x] **Step 4: Đồng bộ footer chi tiết WR** — cùng tập action + điều kiện; kiểm số nút list = detail.
- [x] **Step 5: Kiểm Playwright** `/customer-care/wr-service-contracts`: HĐ đã duyệt hiện đủ nút; "Yêu cầu hạch toán chi phí" sang `/finance/wr-accounting-service-requests/create?wr_service_contract_id=` nạp sẵn (form đã đọc param); "Tạo phiếu giao việc" sang `/customer-care/wr-assign-tasks/create?wr_service_contract_id=` nạp sẵn; "Xem hỗ trợ hạch toán" ra toast "chưa phát triển".
- [x] **Step 6: Commit** (`feat(customercare): bộ action đầy đủ màn DS + chi tiết HĐ dịch vụ WR`).

### Task 7: Hoàn tất wiring WR sang các màn tạo chung

Phụ thuộc Task 3 (nhánh `wr_service_contract_repair` cho YCXH) và Task 4 (nhánh `wr_service_contract` cho borrow-sell & prepick). Task này chỉ **kiểm liên thông** sau khi Task 6 đã có nút.

- [x] **Step 1: Kiểm Playwright đầu-cuối** từ DS HĐ dịch vụ WR: lần lượt bấm 5 nút sinh chứng từ, xác nhận sang đúng màn tạo và HĐ WR được nạp sẵn (xuất giữ, xuất hàng SC‑BH, xuất bán hàng mượn, hạch toán chi phí, giao việc).
- [x] **Step 2:** Nếu nhánh prefill nào thiếu/sai param → vá tại form tương ứng (Task 3/4), chạy lại.
- [x] **Step 3: Commit** nếu có sửa (`fix(finance): prefill WR cho các màn tạo chứng từ`).

---

## PHẦN C — QUYỀN & NGHIỆM THU

### Task 8: Mã quyền + catalog-sync + rà Trung tâm phê duyệt

- [x] **Step 1:** Rà mã quyền cho từng action mới — tái dùng mã ERP có sẵn trong Catalog (`grep` trong `app/Support/Permissions/Catalog/`), thêm `hrm` vào `platforms` nếu thiếu; chỉ tạo mã mới khi chưa có. Gắn `checkPermission:<mã>` cho route thao tác mới nếu có (Đóng HĐ/Hủy duyệt).
- [x] **Step 2:** `php artisan permission:catalog-sync` (local). Nếu "Đóng HĐ"/"Hủy duyệt" đụng luồng duyệt → rà `Modules/ApprovalCenter` + `php artisan approval-inbox:verify` (CLAUDE.md).
- [x] **Step 3:** Chạy lại toàn bộ test BE Phần A+B tuần tự; chạy lại Playwright 2 màn list.
- [x] **Step 4: Commit** (`chore: catalog-sync + rà approval-center cho action HĐ`).

---

## Ghi chú thực thi

- **Thứ tự đề xuất:** Task 1 → 2 → 3 → 4 (Phần A chạy được độc lập) → Task 5 → 6 → 7 → 8.
- FE không theo TDD unit; kiểm bằng **Playwright MCP** (`http://127.0.0.1:3000`, cần API `:8000` + client `:3000`). BE theo phpunit feature test, **tuần tự**.
- Điều kiện `can*()` ERP → HRM: đọc tới gốc, đối chiếu dữ liệu (CLAUDE.md "kiểm tới tận gốc"). Chưa lần hết thì ghi "chưa kiểm xong", không phát biểu như sự thật.

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: chạy xong 8 task, review toàn nhánh (sửa Important#2 bằng `hasErpLineLeftToRequest`). ✓Push gop_db: api `497c154b8`, client `e99195b45`. Commit tiếp api `1e33b83aa` sửa 3 test BorrowSell khớp câu báo lỗi thật (33/33 xanh), ✓push gop_db.
Đang làm dở: —
Bước tiếp theo: deploy prod. Nút "Lập YC giữ hàng" của HĐ bán HRM vẫn chỉ báo "Tính năng chưa phát triển" (minor đã hoãn).
Blocked: —
