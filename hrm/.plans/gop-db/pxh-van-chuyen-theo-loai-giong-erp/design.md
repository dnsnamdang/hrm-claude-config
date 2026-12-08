# Design — PXH HRM: hiện khối "Vận chuyển" theo LOẠI phiếu (giống ERP)

## Ý định & lý do (why)
User báo: phiếu xuất hàng (PXH) bên HRM khi xuất cho **HĐ mới (HĐ HRM)** không có mục **Vận chuyển**. Yêu cầu: làm **giống ERP với loại HĐ bán hàng hãng** — nơi mục Vận chuyển vẫn hiện bình thường. (Anh đã chốt hướng: **hiện theo LOẠI phiếu đúng như ERP**, 08/12.)

## Quyết định đã chốt (08/12)
- **Sửa CẢ HAI màn, phải ĐỒNG BỘ**: màn Lập/Sửa (`create.vue`) hiện khối Vận chuyển thì màn Chi tiết (`_id/index.vue`) cũng hiện, cùng điều kiện + cùng nội dung. (Anh: "lập chứ, xem chi tiết có nếu lập có, phải đồng bộ".)
- Gate **theo LOẠI phiếu** như ERP (bỏ `transition_type===2`).
- Nội dung khối = **bám đúng khối đã dựng ở màn Chi tiết** `_id/index.vue:90-150` (tên chuyến hiển thị text, KHÔNG link — đồng bộ với chi tiết).
- Làm trên `gop_db`.

## Hiện trạng (đã trace tới gốc — ĐÃ ĐÍNH CHÍNH)

PXH có **2 màn riêng**:

| Màn | File | Khối Vận chuyển | Gate | Nguồn data |
|---|---|---|---|---|
| Chi tiết (Xem) | `_id/index.vue` | **ĐÃ dựng đủ** (dòng 90–150): km dự kiến/thực tế, tổng CP, thuế, cước HĐ, NV/Cty chi trả, bảng chuyến (`delivery.trips`) | `v-if="detail.has_delivery && delivery"` | `ProductExportResource` (detail dòng 465) → `buildDelivery()` |
| Lập / Sửa | `create.vue` (+ `_id/edit.vue` extends) | **STUB** "Không có dữ liệu vận chuyển" (dòng 251-253) | `hasDelivery` computed (dòng 944) | `ProductExportController::enrich*()` — **KHÔNG trả `delivery`** |

Cả 2 gate hiện đều quy về `transition_type===2` (BE `ProductExportResource:273` + `enrich*` trả `transition_type`). HĐ HRM không set được `transition_type=2` → cả 2 màn đều mất khối.

**Schema (gop_db local, đã kiểm):**
- `product_exports` có đủ: `total_km_expected/actual`, `total_cost_transition`, `delivery_tax`, `payer_employee_amount`, `payer_company_amount`, `transition_type`, `type`, `is_export_direct`, `warehouse_export_id`.
- `warehouse_exports` chỉ có: `total_km_expected/actual`, `total_cost_transition`, `delivery_tax`, `transition_type`, `type` — **KHÔNG có `payer_*`, `is_export_direct`**.
- `activity_has_delivery_trips` (theo `warehouse_export_id`) có `payer_employee_amount`, `payer_company_amount`, `total_cost_transition`, `delivery_tax` từng chuyến.
- ⇒ Lúc **lập** (chưa có `product_exports`): km/CP/thuế lấy từ `warehouse_exports`; `payer_*` **suy từ tổng các chuyến** `activity_has_delivery_trips`; trips lấy nguyên.

**Màn cũ (tham chiếu):** `create.vue` đã có sẵn helper `formatNum` / `formatMoney`.

**ERP (tham chiếu):** `resources/views/warehouse/product_exports/form.blade.php`
- Tab **Vận chuyển** (`#van_chuyen`, dòng 422-495): **CHỈ ĐỌC** — Số Km dự kiến/chốt, Chi phí vận chuyển thực tế, Thuế, Chi phí vận chuyển trên HĐ, NV/Cty chịu phí, + danh sách **chuyến xe** (link sang `delivery_trips/{id}/show`, kèm NV/Cty chịu phí mỗi chuyến).
- Tab Bốc xếp (`#boc_xep`, dòng 496+): phần nhập (arrange_delivery).
- Điều kiện hiện: `form.has_delivery` = **theo LOẠI phiếu** `in_array(type, ExportModel::getHasDeliveryTypes())`. Loại 14 (HĐ bán hàng hãng) có trong list → luôn hiện.

**HRM — 2 điểm lệch:**
1. **Gate sai trục:** khối Vận chuyển hiện khi `transition_type === 2` (Công ty vận chuyển), KHÔNG theo loại phiếu.
   - FE `create.vue:944`: `hasDelivery() { return Number(this.info?.transition_type) === 2 }`
   - BE `ProductExportResource.php:273-275`: `$hasDelivery = !$isExportDirect && $transitionType === 2;` → `$data['delivery'] = $hasDelivery ? buildDelivery() : null;`
   - Hệ quả: phiếu bán HĐ HRM (type 21) không bao giờ set được `transition_type=2` (modal tạo YC `ContractExportRequestModal.vue` không có ô "hình thức vận chuyển") → `hasDelivery=false` → mất khối.
2. **Khối Vận chuyển FE là STUB:** `create.vue:251-253` chỉ render placeholder "Không có dữ liệu vận chuyển.", **chưa dựng nội dung thật** (dù BE `buildDelivery()` đã trả đủ data).

**BE đã sẵn data** — `ProductExportResource::buildDelivery()` (dòng 312+) trả: `total_km_expected`, `total_km_actual`, `total_cost_transition`, `delivery_tax`, `delivery_cost`, `payer_employee_amount`, `payer_company_amount`, `trips[]` (`trip_id`, `trip_name`, `total_cost_transition`, `delivery_tax`, `payer_employee_amount`, `payer_company_amount`). Khớp đúng các ô tab `#van_chuyen` ERP. Chỉ bị chặn sau cờ `$hasDelivery`.

**HRM đã có sẵn để tái dùng:** `const ProductExportRequest::HAS_DELIVERY_TYPE_IDS` (`Modules/Assign/Entities/Warehouse/ProductExportRequest.php:311`) — port của ERP `getHasDeliveryTypes()`, ĐÃ gồm `3,4,6,7,12,14,15,17,18,19,99, 20(XUAT_SAN_XUAT_HOP_DONG), 21(XUAT_BAN_HOP_DONG), 22(XUAT_KM_HOP_DONG)`. TRỪ 16 (xuất bán bảo hành — ERP cũng không có delivery).

## Goals
- Khối **Vận chuyển** trên PXH hiện theo **loại phiếu** (type ∈ `HAS_DELIVERY_TYPE_IDS` và không xuất thẳng), bất kể `transition_type` — khớp ERP. Áp cho mọi loại trong list, gồm HĐ HRM 20/21.
- Dựng nội dung khối Vận chuyển (chỉ đọc) đúng các ô ERP tab `#van_chuyen`, từ `info.delivery` (BE đã trả): Km dự kiến/chốt, chi phí vận chuyển thực tế, thuế, chi phí trên HĐ, NV/Cty chịu phí, bảng chuyến xe.
- Kiểm bằng Playwright trên PXH HĐ HRM (type 21) 127.0.0.1:3000.

## Non-goals / Anti-goals
- **KHÔNG** thêm ô "hình thức vận chuyển" vào modal tạo YC (đó là Hướng A đã loại) — vì gate giờ theo loại phiếu, không cần transition_type để hiện khối.
- **KHÔNG** đụng khối **Bốc xếp** (hiện vẫn luôn hiển thị) — ngoài phạm vi; giữ nguyên hành vi hiện tại.
- **KHÔNG** biến khối Vận chuyển thành nhập liệu — ERP tab này chỉ đọc; HRM cũng chỉ hiển thị.
- **KHÔNG** sửa luồng tạo/gắn chuyến xe (Transport). Phiếu chưa có chuyến thì bảng chuyến xe rỗng, các số = 0 (giống ERP khi chưa phát sinh).

## Ràng buộc
- Màn mới/sửa: element dùng `V2Base*`; số theo chuẩn quốc tế `toLocaleString('en-US')`; `.text-muted` cấm (dùng xám `#6b7280`); link chuyến xe mở tab mới.
- `hasDelivery` + `$hasDelivery` là **điểm dùng chung** cho mọi loại phiếu PXH → đổi trục gate ảnh hưởng toàn bộ loại phiếu (đã được anh đồng ý đổi theo ERP). Rủi ro: loại nào trước đây ẩn Vận chuyển vì `transition_type≠2` nay sẽ hiện (đúng ý "giống ERP"). QA cần nghiệm thu các loại phiếu khác.
- Chuẩn hiển thị bảng/khối theo nhóm kho dùng `V2BaseFormCard` (đang dùng sẵn ở màn này).

## Approaches (đã cân nhắc)
- **(A) Thêm ô "Hình thức vận chuyển" vào modal YC xuất bán, giữ gate `transition_type=2`.** Nhỏ, không đụng hàm chung, nhất quán modal KM. **Loại** vì: không đúng "giống ERP" (ERP hiện theo loại, không bắt chọn công ty vận chuyển); và vẫn phải dựng nội dung khối.
- **(B) Gate theo LOẠI phiếu như ERP + dựng nội dung khối. ✅ CHỌN (anh chốt 08/12).** Đúng nguyên văn "giống ERP". Tái dùng `HAS_DELIVERY_TYPE_IDS` đã có. Blast radius rộng hơn (đổi gate dùng chung) nhưng đúng mong muốn.

## Cái "how" đã chốt
1. **BE — Chi tiết/List** `ProductExportResource.php:273`: đổi gate
   `$hasDelivery = !$isExportDirect && $transitionType === 2;`
   → `$hasDelivery = !$isExportDirect && in_array((int)$this->type, ProductExportRequest::getHasDeliveryTypes(), true);`
   `buildDelivery()` giữ nguyên (đọc từ `product_exports`). Cập nhật comment dòng 267-269.
2. **BE — form Lập/Sửa** `ProductExportController`: 3 builder `enrichWarehouseExportDisplay` (484), `enrichFromRequestDisplay` (~1345), `displayFillRequester` (~1705) bổ sung `has_delivery` + `delivery`. Thêm helper chung (vd `buildFormDelivery(?WarehouseExport $we): ?array`) trả **cùng shape** `buildDelivery()`:
   - `has_delivery = !is_export_direct && type ∈ getHasDeliveryTypes()`.
   - km/CP/thuế lấy từ `$we` (warehouse_exports); `payer_employee_amount`/`payer_company_amount` = **SUM** của `activity_has_delivery_trips` theo `warehouse_export_id`; `trips[]` như `buildDelivery()`; `delivery_cost` theo HĐ (contracts/firm_contracts) như `buildDelivery()`.
   - Không có `$we` (lập từ YCXH chưa có phiếu kho) → `delivery` = object rỗng/0, `trips=[]` (khối vẫn hiện, rỗng — giống ERP chưa phát sinh chuyến).
3. **FE — Lập/Sửa** `create.vue:944`: `hasDelivery()` → `!isDirect && HAS_DELIVERY_TYPE_IDS.includes(this.exportType)` (dùng `this.exportType` = `Number(form.type)`, `isDirect` từ `info.is_export_direct`). Khai hằng `HAS_DELIVERY_TYPE_IDS` ở FE khớp BE.
4. **FE — Lập/Sửa** `create.vue:251-253`: thay stub bằng **đúng khối** copy từ `_id/index.vue:90-150` (lưới `col-md-4` + `V2BaseLabel`/`V2BaseInput disabled` + bảng chuyến), đọc từ computed `delivery = this.info.delivery`. Reuse `formatNum`/`formatMoney` sẵn có. Tên chuyến text, KHÔNG link.
5. Số format `en-US` (helper sẵn có đã đúng).

## Để builder quyết (minor)
- Vị trí hằng `HAS_DELIVERY_TYPE_IDS` ở FE (local trong create.vue vs util dùng chung).
- Có tách markup khối Vận chuyển thành component dùng chung cho cả `create.vue` + `_id/index.vue` hay copy — ưu tiên tách nếu gọn, nhưng không bắt buộc (2 chỗ).

## Nhánh code
Làm **trên `gop_db`** (anh chốt 08/12). Nhánh hiện đứng `feature/posting-rule-engine-hrm` — sẽ checkout nhánh riêng từ `gop_db` (hoặc worktree), merge trả về `gop_db`. KHÔNG dùng `mysql2`/`DB_CONNECTION_SECOND`.

## STATUS: DESIGN DUYỆT 08/12 (đã đính chính 2 màn) · PLAN XONG → chờ chọn cách thực thi, chưa code.
