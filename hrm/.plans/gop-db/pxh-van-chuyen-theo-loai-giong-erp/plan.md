# PXH HĐ HRM — Khối "Vận chuyển" theo LOẠI phiếu (giống ERP) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Màn Lập/Sửa VÀ Chi tiết PXH hiện khối "Vận chuyển" theo **loại phiếu** (gồm HĐ HRM 20/21/22), đồng bộ 2 màn, như ERP với HĐ bán hàng hãng — thay cho điều kiện cũ `transition_type===2`.

**Architecture:** BE đổi điều kiện `has_delivery` từ `transition_type===2` sang `type ∈ ProductExportRequest::getHasDeliveryTypes()` ở (a) `ProductExportResource` (Chi tiết/List, nội dung đã dựng sẵn) và (b) 3 builder form của `ProductExportController` (bổ sung payload `delivery` vốn chưa trả). FE `create.vue` đổi gate theo loại + dựng nội dung khối copy từ màn Chi tiết `_id/index.vue`.

**Tech Stack:** Laravel 8 (PHP 7.4) `Modules/Assign`; Nuxt 2/Vue 2 (`pages/finance/product-exports`). Nhánh `gop_db`.

**Spec:** `HRM/.plans/gop-db/pxh-van-chuyen-theo-loai-giong-erp/design.md`

## Global Constraints
- Làm trên `gop_db` (checkout nhánh riêng từ `gop_db`, merge trả về). KHÔNG dùng `mysql2`/`DB_CONNECTION_SECOND`. KHÔNG commit/push (user tự quyết).
- Số định dạng chuẩn quốc tế `en-US` (`1,234,567.89`) — dùng helper `formatNum`/`formatMoney` sẵn có, KHÔNG tự format VN.
- Element form màn mới = `V2Base*` + `disabled` cho ô chỉ đọc (KHÔNG `<input>` thô). Bảng chuyến giữ đúng khuôn `table table-bordered table-sm er-table` như `_id/index.vue`.
- `has_delivery` fail-safe: mặc định false, chỉ bật theo loại phiếu + không xuất thẳng.
- Đồng bộ 2 màn: điều kiện hiện + nội dung khối ở `create.vue` phải khớp `_id/index.vue`.
- Hằng loại: `ProductExportRequest::HAS_DELIVERY_TYPE_IDS` = [3,4,6,7,12,14,15,17,18,19,99,20,21,22]; dùng `getHasDeliveryTypes()`.
- KHÔNG đụng khối Bốc xếp (arrange_delivery) — giữ nguyên.
- FE kiểm bằng Playwright MCP tại `http://127.0.0.1:3000` (KHÔNG localhost).
- phpunit HRM chạy DB thật, non-transactional → **chạy test tuần tự, KHÔNG song song**; dọn dữ liệu test tự tạo.

## Review Focus
- **Loại không-giao-hàng (16 Xuất bán bảo hành):** phải KHÔNG hiện khối (test ở Task 1 + Task 2).
- **Xuất thẳng (`is_export_direct=1`) của loại has-delivery:** phải KHÔNG hiện khối (test ở Task 1 + Task 2).
- **Lập từ YCXH chưa có phiếu kho (`$we=null`):** khối vẫn hiện nhưng rỗng/0, bảng chuyến rỗng, không lỗi null (test ở Task 2).
- **payer_* lúc lập:** warehouse_exports không có cột → phải suy từ SUM các chuyến; so khớp số với màn Chi tiết sau khi lưu (test ở Task 2 + kiểm tay Task 3).
- **Loại cũ đang ẩn vì transition_type≠2 nay hiện:** đúng ý "giống ERP" — kiểm hồi quy nhanh 1 loại thường (vd 14 HĐ hãng) vẫn hiện bình thường (kiểm tay Task 3).

---

### Task 1: BE — Gate Chi tiết/List theo loại phiếu (ProductExportResource)

**Files:**
- Modify: `hrm-api/Modules/Assign/Transformers/ProductExportResource.php:267-275`
- Test: `hrm-api/Modules/Assign/Tests/Feature/ProductExportDeliveryGateTest.php`

**Interfaces:**
- Consumes: `ProductExportRequest::getHasDeliveryTypes(): array`.
- Produces: resource key `has_delivery` (bool), `delivery` (array|null) — điều kiện mới cho cả `_id/index.vue` (qua detail dòng 465) và list.

- [x] **Step 1: Viết test fail**

```php
// dùng phiếu product_export sẵn có trên gop_db, hoặc factory tối thiểu
public function test_has_delivery_bat_theo_loai_khong_theo_transition_type(): void
{
    // type=21 (HĐ HRM), transition_type != 2, is_export_direct=0 → has_delivery = true
    // type=16 (xuất bán bảo hành) → false
    // type=21, is_export_direct=1 → false
}
```

- [x] **Step 2: Chạy test → FAIL** (`vendor/bin/phpunit --filter test_has_delivery_bat_theo_loai`), vì gate còn theo transition_type.

- [x] **Step 3: Sửa gate** `ProductExportResource.php:273`:
  `$hasDelivery = !$isExportDirect && in_array((int) $this->type, ProductExportRequest::getHasDeliveryTypes(), true);`
  Xoá biến `$transitionType`/query dòng 270-272 nếu không còn dùng chỗ khác; cập nhật comment 267-269 (mirror van_chuyen ERP theo LOẠI phiếu, không còn điều kiện Công ty vận chuyển). `import ProductExportRequest` nếu chưa có.

- [x] **Step 4: Chạy test → PASS.**

- [ ] **Step 5: Commit** (nếu user cho phép; mặc định dừng ở "code xong").

---

### Task 2: BE — Form Lập/Sửa trả payload `delivery` theo loại (ProductExportController)

**Files:**
- Modify: `hrm-api/Modules/Assign/Http/Controllers/Api/V1/ProductExportController.php` — `enrichWarehouseExportDisplay` (~484), `enrichFromRequestDisplay` (~1345), `displayFillRequester` (~1705); thêm private helper `buildFormDelivery`.
- Test: mở rộng `ProductExportDeliveryGateTest.php`

**Interfaces:**
- Produces: trong `warehouse_export` của form: `has_delivery` (bool) + `delivery` (array cùng shape `ProductExportResource::buildDelivery()`: `total_km_expected,total_km_actual,total_cost_transition,delivery_tax,delivery_cost,payer_employee_amount,payer_company_amount,trips[]`).
- Consumes: `ProductExportRequest::getHasDeliveryTypes()`; bảng `activity_has_delivery_trips`, `delivery_trips`, `contracts`/`firm_contracts`.

- [x] **Step 1: Viết test fail** — form endpoint (route lập từ warehouse_export) của phiếu type=21 trả `warehouse_export.has_delivery === true` và `warehouse_export.delivery.trips` là mảng; `payer_employee_amount` = SUM payer_employee_amount các chuyến theo `warehouse_export_id`. Case `$we=null` (lập từ YCXH) → `has_delivery` theo loại, `delivery.trips === []`, các số = 0, không lỗi.

- [x] **Step 2: Chạy test → FAIL** (chưa có key `delivery`).

- [x] **Step 3: Thêm helper** `private function buildFormDelivery(?WarehouseExport $we, int $type, bool $isDirect, $contractRef): ?array`:
  - `has_delivery = !$isDirect && in_array($type, ProductExportRequest::getHasDeliveryTypes(), true)`. Nếu false → trả `null` (và set `has_delivery=false`).
  - Có `$we`: km/CP/thuế từ `$we`; `payer_employee_amount`/`payer_company_amount` = `activity_has_delivery_trips.where(warehouse_export_id,$we->id)->sum(...)`; `trips[]` lấy như `buildDelivery()`; `delivery_cost` theo HĐ (contracts/firm_contracts) như `buildDelivery()`.
  - `$we=null`: các số 0, `trips=[]`.
  Gọi helper trong 3 builder; set `$we['has_delivery']` + `$we['delivery']`. (Cân nhắc gom logic dùng chung với `ProductExportResource::buildDelivery()` nếu gọn — không bắt buộc.)

- [x] **Step 4: Chạy test → PASS.**

- [ ] **Step 5: Commit** (như Task 1).

---

### Task 3: FE — create.vue gate theo loại + dựng khối Vận chuyển, đồng bộ Chi tiết

**Files:**
- Modify: `hrm-client/pages/finance/product-exports/create.vue` — computed `hasDelivery` (944), thẻ Vận chuyển (251-253), thêm computed `delivery`, hằng `HAS_DELIVERY_TYPE_IDS`.
- (Không sửa `_id/edit.vue` — extends `create.vue`.)
- Kiểm chéo: `_id/index.vue` (Chi tiết) — chỉ VERIFY đồng bộ, không sửa (gate nó đã dùng `detail.has_delivery` từ Task 1).

**Interfaces:**
- Consumes: `this.info.delivery` (Task 2), `this.info.is_export_direct`, `this.exportType`.

- [ ] **Step 1: Thêm hằng** `HAS_DELIVERY_TYPE_IDS = [3,4,6,7,12,14,15,17,18,19,99,20,21,22]` (đầu script hoặc util), và computed `delivery() { return this.info && this.info.delivery }`.

- [ ] **Step 2: Sửa `hasDelivery()`** (944):
  `const isDirect = Number(this.info && this.info.is_export_direct) === 1; return !isDirect && HAS_DELIVERY_TYPE_IDS.includes(this.exportType)`

- [ ] **Step 3: Thay stub** `create.vue:251-253` bằng khối copy từ `_id/index.vue:90-150` (lưới `col-md-4` các ô km/CP/thuế/cước HĐ/NV-Cty chi trả + bảng "Chi tiết chuyến"), đọc từ `delivery`, reuse `formatNum`/`formatMoney`. Giữ `v-if="hasDelivery"` ở thẻ; bên trong nếu `!delivery` hoặc chưa có chuyến thì bảng hiện dòng "Chưa có chuyến giao hàng." (xám `#6b7280`, KHÔNG `.text-muted`). Tên chuyến text, không link.

- [ ] **Step 4: Playwright** (`http://127.0.0.1:3000`, cần API :8000 + client :3000):
  - Mở Lập PXH cho phiếu HĐ HRM (type 21) → khối "Vận chuyển" HIỆN; số/CP/bảng chuyến đúng; nếu có chuyến thì khớp màn Chi tiết của cùng phiếu.
  - Mở Chi tiết cùng phiếu → khối hiện, số khớp màn Lập (đồng bộ).
  - Hồi quy: 1 phiếu loại thường có delivery (vd 14) vẫn hiện; 1 phiếu type 16 / xuất thẳng → KHÔNG hiện.
  - Console/network không lỗi.

- [ ] **Step 5: Tự kiểm V2Base** `grep -rnE '<input |<textarea|<select |<button |<label |class="btn |class="form-control' pages/finance/product-exports/create.vue | grep -v V2Base` — không phát sinh HTML thô mới ở khối vừa thêm (bảng chuyến là `<table>` thuần, giống `_id/index.vue`, được phép).

- [ ] **Step 6: Commit** (như trên).

---

## Self-review
- **Spec coverage:** gate type-based (Task 1 Chi tiết/List, Task 3 Lập); payload delivery cho form (Task 2); dựng khối + đồng bộ (Task 3). ✔
- **Review Focus:** loại 16 (T1/T2), xuất thẳng (T1/T2), `$we=null` (T2), payer_* SUM (T2+T3), hồi quy loại thường (T3). ✔
- **Type consistency:** shape `delivery` ở Task 2 = shape `buildDelivery()` Task 1 dùng; FE `delivery` đọc đúng key. ✔
- **Đồng bộ:** Task 3 copy đúng markup `_id/index.vue`; gate 2 màn cùng công thức loại. ✔

## STATUS: ĐANG CODE (user duyệt plan 08/12 17:00, làm Native) — Task 1–2 (BE) xong, Task 3 (FE) đang làm. Chi tiết: `progress.md`.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: Task 1 (`ProductExportRequest::hasDeliveryFor()`, unit 4/4 + hồi quy 4/4) và Task 2 (`buildDeliveryPayload()`, controller `buildFormDelivery()` đấu vào 3 builder, unit 4/4) trong worktree `hrm-api/.worktrees/hrm-api-pxhvc`, nhánh `pxh-van-chuyen-theo-loai`. CHƯA commit, CHƯA push.
Đang làm dở: Task 3 FE, đang sửa `pages/finance/product-exports/create.vue` trong worktree `hrm-client/.worktrees/hrm-client-pxhvc`. Phiên làm việc còn chạy lúc wrap up; diễn biến mới hơn xem `progress.md`.
Bước tiếp theo: xong Task 3 → Playwright đối chiếu màn Lập và Chi tiết (phần truy vấn DB của Task 2 chưa có test, kiểm ở bước này). Nhánh tách từ gop_db trước các bản merge chiều 08/12 nên cần cập nhật gop_db mới trước khi merge.
Blocked:
