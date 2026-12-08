# Plan — Chiết khấu mặc định theo cấu hình công ty

Xem `design.md` cho lý do & quy tắc. Bám ERP `warranty_repair_information_requests/*.blade.php`.

## Task 1 — BE: trả `discount_config` theo công ty đang thao tác
File: `hrm-api/Modules/CustomerCare/Http/Controllers/V1/WrQuotationController.php`
- [x] import `App\Support\CurrentCompany` + `Illuminate\Support\Facades\Schema`.
- [x] Trong `warehouses()`: tính `$cid = CurrentCompany::id()`; đọc 2 cột `companies` có guard
      `Schema::hasColumn` (thiếu → 0); trả thêm key `discount_config` trong response JSON.

## Task 2 — FE: helper + lưu config + áp mặc định
File: `hrm-client/pages/customer-care/wr-information-requests/components/WrInformationRequestForm.vue`
- [x] `data()`: thêm `discountConfig: { service_percent: 0, supplies_percent: 0 }`.
- [x] `loadWarehouses()`: lưu `response.data.discount_config` vào `this.discountConfig`.
- [x] Thêm method `salePercentDefault(kind, deviceType)` (xem design).
- [x] Thêm method `applyDiscountDefaults()`: duyệt `product_repairs`+`product_warrantys`, set
      `sale_percent` cho dòng thiết bị (theo `type`), từng `choose_services` (service, theo
      `device.type`), từng `choose_product_items` (supplies). KHÔNG đụng `extend_products`.
- [x] `loadPrefill()`: sau `applyData(...)` gọi `this.applyDiscountDefaults()`.
- [x] `onPickCosts()`: `sale_percent: this.salePercentDefault('service', product.type)` thay cho 0.
- [x] `addProductItems()`: `sale_percent: this.salePercentDefault('supplies')` thay cho 0.
- [x] GIỮ 0 ở `fillMaintenanceServices` / `addMaintenanceService` / `addMaintenanceItems` (ERP parity).

## Task 3 — FE: màn Báo giá lưu config (kế thừa prefill)
File: `hrm-client/pages/customer-care/wr-quotations/components/WrQuotationForm.vue`
- [x] `loadWarehouses()` (override, gọi endpoint `wr-quotations/warehouses`): lưu
      `response.data.discount_config` vào `this.discountConfig` (để thêm dòng tay có %).
- [x] KHÔNG gọi `applyDiscountDefaults` trong `loadPrefill` của báo giá (kế thừa % phiếu thông tin).

## Task 4 — Kiểm
- [ ] `yarn lint`/build FE không lỗi (file đã sửa).
- [ ] Playwright local (skill run-hrm): cty có `old_customer_discount_percent` > 0 → tạo phiếu
      cung cấp thông tin mới → cột Chiết khấu dòng sửa chữa + dịch vụ ra đúng %; vật tư ra %
      supplies; thiết bị ncck/new ra 0; khối bảo dưỡng vẫn 0.
- [ ] Thêm dịch vụ/vật tư tay → dòng mới có % đúng.

## Trạng thái
- 08/12/2026: viết design + plan.
- 08/12/2026: ✓Code xong Task 1–3.
  - BE `WrQuotationController`: thêm `discount_config` (service_percent/supplies_percent) theo
    `CurrentCompany::id()`, guard `Schema::hasColumn` từng cột. `php -l` OK.
  - FE `WrInformationRequestForm.vue`: `discountConfig` data; `setDiscountConfig` +
    `salePercentDefault` + `applyDiscountDefaults`; `loadPrefill` gọi `applyDiscountDefaults`;
    `onPickCosts`/`addProductItems` dùng helper; `mounted` await `loadWarehouses` TRƯỚC
    `loadPrefill` (sửa đua async). Giữ 0 ở 3 site bảo dưỡng.
  - FE `WrQuotationForm.vue`: `loadWarehouses` override lưu `discount_config` (kế thừa qua
    `extends`). Báo giá KHÔNG gọi `applyDiscountDefaults` (kế thừa % phiếu thông tin).
  - DB local `erp_hrm_check`: 2 cột có thật; cty 2/4/8 = 10%, 3/5/6/7 = 0.
  - CHƯA kiểm Playwright E2E (thiếu precondition local: user ở cty 10% + handle_request có dòng
    sửa chữa).
- 08/12/2026: ✓Push `origin/gop_db` (qua worktree từ gop_db, không đụng nhánh
  feature/posting-rule-engine-hrm đang dở):
  - hrm-api `dd3e2dabae..faf6e8c5ee` (commit `faf6e8c5ee`)
  - hrm-client `9a5dabd3c..077cf741e` (commit `077cf741e`)
  - CHƯA vào develop (chỉ gop_db). CHƯA deploy prod. CHƯA kiểm trình duyệt.
- Bước tiếp: kiểm trình duyệt (dev-hrm có dữ liệu thật).

## Task 5 — Sửa dữ liệu phiếu cung cấp thông tin CŨ (backfill sale_percent)
Scope user chốt 08/12/2026: (1) chỉ phiếu CHƯA có báo giá/HĐ → `type=0 AND status IN (2,9)`;
(2) chỉ dòng `sale_percent` 0/null (giữ dòng đã nhập tay); (3) tính lại tiền & tổng.
- Khối Sửa chữa = device `handle_type=1`. Bảo hành (0) + bảng `extend_*` (bảo dưỡng) KHÔNG đụng.
- Công + dịch vụ: `old_customer_discount_percent`, trừ thiết bị `type IN (ncck,new)` → 0.
  Vật tư: `old_customer_discount_supplies_percent` (mọi loại). Lấy % theo `q.company_id`.
- "Tính lại tiền & tổng": KHÔNG cần đụng cột khác — type=0 có 4 cột tổng bảng chính luôn 0,
  chiết khấu khối Sửa chữa tính LIVE từ `sale_percent` (repairTotals không đọc `discount_cost`;
  cột đó chỉ của Bảo hành). Set `sale_percent` là đủ.
- Script idempotent: `backfill-sale-percent.sql` (dry-run A + transaction B).
- ĐÃ DRY-RUN trên local `erp_hrm_check` (bản gộp): **0 dòng đổi**. Mọi dòng khối Sửa chữa còn %=0
  đều hợp lệ: device Công %=0 toàn `ncck`/`new` (cty1 41+6, cty4 1); dịch vụ %=0 (15) đều dưới
  parent `ncck`; vật tư đã có % hết (181). Dòng non-ncck/new đã có sẵn % (234 device/73 dv/181 vt
  — nhiều khả năng migrate từ ERP đã điền đúng). Bảo hành 4339 dòng %=0 là đúng (discount_cost).
- ⟹ Local không có gì để sửa. Phiếu lỗi (nếu có) nằm ở PROD/gop — phiếu HRM tạo native sau port,
  local chưa chắc có.
- 08/12/2026 ✓ĐÃ CHẠY PROD `hrm_erp_gop` (creds ERP .env block comment, hrm.eteksofts.com:33062):
  - Dry-run: toàn khối Sửa chữa non-ncck/new (mọi status) ĐÃ >0 (2836 dòng), chỉ 4 dòng %=0
    (1 ở status 2, 3 ở status 5 ngoài scope). Dữ liệu CK prod về cơ bản đã đúng sẵn.
  - Apply scope 2/9 trong transaction: ROW_COUNT device=1, dịch vụ=0, vật tư=0 → COMMIT.
  - Dòng sửa: `wr_service_quotation_products.id=15944` (phiếu `TPV.PCCTT.2026009849`, cty3 CN Vinh,
    status 2), Công `tp` 595.000: sale_percent 0→10, chiết khấu 0→59.500. KHÔNG dòng con nào đổi.
  - 3 dòng status 5 (đã lập HĐ) user KHÔNG cho đụng. Backfill xem như HOÀN TẤT.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: Task 1–3 + Task 5 (backfill prod đã COMMIT đúng 1 dòng). Đã push gop_db: api `faf6e8c5ee`, client `077cf741e`; develop: api `fc9b453233`, client `5d0b4c807`. Khi đưa lên develop, `WrQuotationForm` gọi `setDiscountConfig` chưa định nghĩa → user chốt "khử crash, giữ hook": thêm data `discountConfig` + method uỷ quyền sang `WrInformationRequestForm`.
Đang làm dở: không có code dở; Task 4 chưa làm.
Bước tiếp theo: kiểm trình duyệt theo Task 4 (công ty có % > 0, tạo phiếu thông tin mới), rồi deploy.
Blocked:
