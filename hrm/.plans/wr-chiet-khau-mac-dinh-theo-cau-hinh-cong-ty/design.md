# Chiết khấu mặc định theo cấu hình công ty — Lập báo giá / phiếu cung cấp thông tin dịch vụ

## Bối cảnh / Bug

Màn `customer-care/wr-quotations/create` ("Lập báo giá dịch vụ") và
`customer-care/wr-information-requests` — cột **Chiết khấu** của khối **Sửa chữa** luôn ra 0.
User báo "không lấy được theo cấu hình".

Nguyên nhân: HRM **chưa port** cơ chế của ERP tự điền `sale_percent` (% chiết khấu của
dòng) từ cấu hình công ty. FE HRM đóng cứng `sale_percent: 0` cho mọi dòng mới; không nơi nào
đọc 2 cột cấu hình công ty. `grep old_customer_discount_percent|old_customer_discount_supplies_percent`
trên cả `hrm-api` + `hrm-client` = RỖNG.

Công thức đã có sẵn, chỉ thiếu nguồn %:
`Chiết khấu = Thành tiền × sale_percent / 100` (`utils/wrServiceQuotationMoney.js` —
`lineTotals()` / `workTotals()`).

## ERP làm gì (nguồn chân lý)

`ERP/TanPhatDev/resources/views/customercare/warranty_repair_information_requests/*.blade.php`,
hook `after()` trên các class AngularJS, chạy khi `mode == create|edit` và `isUndefined(sale_percent)`:

- **Thiết bị (dòng "Công")** — `ProductInformation.blade.php`:
  `if (type != 'ncck' && type != 'new') sale_percent = company.old_customer_discount_percent; else 0`
- **Dịch vụ sửa chữa** — `ProductInformationService.blade.php`: cùng quy tắc, điều kiện theo
  `parent.type` (loại thiết bị cha).
- **Vật tư** — `ProductInformationProduct.blade.php`:
  `sale_percent = company.old_customer_discount_supplies_percent` (KHÔNG xét ncck/new → luôn áp).
- `this.company = @json(auth()->user()->info->company)` (ERP đọc theo session công ty).
- **Khối bảo dưỡng (extend)** — `WRInformationExtendProduct.blade.php`: **KHÔNG** set `sale_percent`
  → giữ 0. Ta cũng giữ 0 (đúng ERP).
- **Khối bảo hành**: chiết khấu hiển thị là `discount_cost` (người lập tự gõ), KHÔNG dùng
  `sale_percent` → không ảnh hưởng.

2 cột cấu hình nằm ở bảng `companies` (ERP migration
`2022_06_13_142114_add_old_customer_discount_percent...` +
`2022_06_29_160300_add_old_customer_discount_supplies_percent...`), khai ở
`common/companies/form.blade.php`.

## Thiết kế port sang HRM

Giữ **một nguồn default ở FE** (giống hook `after()` của ERP). BE chỉ cung cấp 2 con số cấu hình.

### BE — trả cấu hình theo công ty ĐANG THAO TÁC
- Mở rộng `WrQuotationController::warehouses()` (đã được cả 2 màn gọi lúc `mounted`) trả thêm
  `discount_config: { service_percent, supplies_percent }`.
- Lấy theo `App\Support\CurrentCompany::id()` (công ty đang thao tác — đúng quy ước HRM; tương
  đương `session company` của ERP). KHÔNG dùng `auth()->user()->info->company_id`.
- 2 cột chỉ tồn tại trên DB gộp (không có migration riêng của HRM) → **guard
  `Schema::hasColumn('companies', ...)`**, thiếu cột thì trả 0 (không vỡ DB HRM standalone).

### FE — điền `sale_percent` mặc định
File gốc: `pages/customer-care/wr-information-requests/components/WrInformationRequestForm.vue`
(form dùng chung cho wr-information-requests, wr-quotations, wr-service-contracts).

1. `data()`: thêm `discountConfig: { service_percent: 0, supplies_percent: 0 }`.
2. `loadWarehouses()` (cả bản ở WrInformationRequestForm **và** bản override ở WrQuotationForm):
   lưu `discount_config` vào `this.discountConfig`.
3. Helper `salePercentDefault(kind, deviceType)`:
   - `kind === 'supplies'` → `discountConfig.supplies_percent`
   - còn lại (service / Công) → `['ncck','new'].includes(deviceType) ? 0 : discountConfig.service_percent`
4. Áp tại các điểm **thêm dòng tay** (dòng mới luôn fresh → áp cả create & edit, đúng ERP):
   - `onPickCosts()` (choose_services, service, theo `product.type`)
   - `addProductItems()` (choose_product_items, supplies)
5. Áp cho dòng **prefill** chỉ ở màn Phiếu cung cấp thông tin lúc **tạo mới**: `loadPrefill()`
   gọi thêm `applyDiscountDefaults()` sau `applyData()`. Hàm này duyệt
   `product_repairs` + `product_warrantys`: set `sale_percent` cho dòng thiết bị (Công),
   `choose_services`, `choose_product_items` theo helper. KHÔNG đụng `extend_products`.

### Quy tắc thừa kế (bám `isUndefined` của ERP)
- **Phiếu thông tin tạo mới** (từ phiếu xử lý): áp cấu hình. ✓
- **Báo giá tạo từ phiếu thông tin**: **kế thừa** `sale_percent` đã lưu của phiếu thông tin,
  KHÔNG áp lại (quotation `loadPrefill` không gọi `applyDiscountDefaults`). ✓
- **Thêm dòng tay** (mọi màn, mọi mode): áp cấu hình. ✓
- **Màn Sửa** (`loadDetail`, có `id`): giữ nguyên số đã lưu. ✓

Hệ quả cần nói với user: phiếu thông tin **đã lưu trước khi fix** vẫn mang %=0; báo giá lập từ
chúng vẫn 0. Chỉ phiếu thông tin tạo MỚI sau fix mới tự có %. (Đúng ERP.)

## Phạm vi ảnh hưởng
3 màn dùng chung form: wr-information-requests, wr-quotations, wr-service-contracts.
Khối bảo hành & bảo dưỡng không đổi. Không đổi công thức tiền, không đổi payload schema.

## Rủi ro / Kiểm
- DB HRM standalone không có 2 cột → guard Schema trả 0 (an toàn).
- Kiểm Playwright trên local: tạo phiếu thông tin mới cho cty có cấu hình % > 0 → cột Chiết khấu
  dòng sửa chữa ra đúng %.

## Quyết định đã chốt (user 08/12/2026)
- Backfill phiếu cũ: chỉ phiếu thông tin status 2 và 9, chỉ dòng `sale_percent` 0/null; 3 dòng ở status 5 (đã lập HĐ) để nguyên.
- Bản develop: khử crash `setDiscountConfig` ở `WrQuotationForm` nhưng giữ hook.
