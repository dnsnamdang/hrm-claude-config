# Plan — Quản lý thiết bị theo khách hàng (màn thật)

> @khoipv · Bắt đầu 03/12/2026
> Demo: `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html` · Plan demo: [../demo-quan-ly-thiet-bi-theo-khach-hang/plan.md](../demo-quan-ly-thiet-bi-theo-khach-hang/plan.md)
> Spec: [2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md](../../docs/superpowers/specs/2026-12-03-quan-ly-thiet-bi-theo-khach-hang-design.md)

## Yêu cầu (user 03/12/2026)
- Làm màn thật từ demo, chuẩn skill + UI V2, đọc kỹ nghiệp vụ

## Phase 0 — Rà code & chốt câu hỏi
- [x] 1. Rà nguồn dữ liệu: PXK đã duyệt (`warehouse_exports.status=2`: contract_id, customer_id, company_id, export_date) → `warehouse_export_items` → `warehouse_export_lots` → `warehouse_export_serials`; dòng HĐ qua `request_product_ids` → `warehouse_export_request_products.contract_product_id`
- [x] 2. Phát hiện: (a) phía bán KHÔNG có ngày giao hàng / ký nhận (Phiếu giao hàng hiện có là phía mua); (b) NCC giao thẳng KH (`ship_method = ncc_kh`) không qua PXK → không có seri; (c) danh mục hàng đã có `products.warranty_time` + `warranty_time_unit` (chưa có ô nhập FE, DB toàn NULL); HĐ bán chưa có trường BH
- [x] 3a. Chốt 4 câu chính (04/12/2026):
  - Thời hạn BH: nhập ở **màn Hợp đồng** (theo dòng hàng); hàng thuộc **mảng thiết bị** thì **bắt buộc** nhập thời hạn BH
  - Mốc tính hạn BH: **ngày xuất kho** (`warehouse_exports.export_date` của PXK đã duyệt)
  - Phân quyền: **không theo cấp** (có quyền xem là thấy tất cả)
  - Sửa / xóa lần BH (`is_can_delete`): **người tạo + người có quyền quản lý BH**
- [x] 3b. Rà cách nhận biết "hàng mảng thiết bị" + form dòng hàng HĐ bán → mảng hàng hóa `array_products` mã `TB` (id 2 local); `contract_products` đã có `array_product_id` (snapshot), chưa có cột BH; form HĐ là màn cũ (`ProductComponent.vue`, base-select2)
- [x] 3c. Chốt đợt 2 (04/12/2026):
  - Hàng thiết bị = dòng có **mảng hàng hóa Thiết bị** (hàng hóa vốn bắt buộc chọn mảng) → nhận biết theo mã mảng `TB` (đặt trong config, không thêm ô tick)
  - Đơn vị thời hạn BH: **Ngày / Tháng / Năm** (số + đơn vị)
  - HĐ cũ đã duyệt thiếu thời hạn BH: **nút "Cập nhật thời hạn BH" ở HĐ đã duyệt** (popup chỉ sửa cột này); thiết bị chưa có thời hạn → trạng thái "Chưa có hạn BH"
  - Menu: **Kho → Xuất kho** (BE `Modules/Warehouse`)
  - Mặc định (báo user, chưa phản đối): NCC giao thẳng KH chưa đưa vào; NV BH chọn tay, không nối Giao việc; chưa xử lý trả / đổi / thu hồi
- [x] 4. Rà sâu: PXK / seri / ĐNXK, trạng thái HĐ đã duyệt, phụ lục số lượng thêm dòng (không ghi array_product_id), quyền + menu Kho → viết spec + design (04/12/2026)
- [x] 5. User xác nhận G1–G6 trong spec ("ok làm đi" 04/12/2026)

## Phase 1 — BE Hợp đồng (Modules/Category)
- [x] 1.1 Migration `contract_products.warranty_time`, `warranty_time_unit`; `ContractProduct` fillable + hằng `WARRANTY_UNITS`
- [x] 1.2 Config `warehouse.device_array_product_codes`, `device_warranty_near_days`
- [x] 1.3 `StoreContractRequest`: bắt buộc thời hạn cho dòng mảng Thiết bị (trait `Requests/Concerns/ValidatesDeviceWarranty`, tra mảng theo `products.array_product_id`)
- [x] 1.4 `ContractDetailResource` ghi đè thời hạn từ bản hiện tại (không tin v0) + `warranty_time_text`, `is_device`; Excel dòng HĐ thêm cột cuối "Thời hạn bảo hành". **BB thương thảo: bỏ** — DB 0 bản ghi, HĐ không lập từ BB (lập từ gói thầu / dự toán / báo giá) → không thêm luật để khỏi chặn form BB
- [x] 1.5 `Contract::canUpdateWarranty()` + API `PUT category/contracts/{id}/warranty` + log vào `history_approved_contracts` (action "Cập nhật thời hạn bảo hành", note = danh sách thay đổi). Đã chạy migration local bằng `--path`

## Phase 2 — FE Hợp đồng (màn cũ)
- [x] 2.0 BE phụ: `GET category/contracts/warranty-meta` (id mảng Thiết bị + đơn vị — FE không chép cứng mã `TB`), `GET category/contracts/{id}/warranty` (dòng HĐ **hiện tại** gồm dòng phụ lục + `is_device`, `can_update_warranty`) — test OK
- [x] 2.1 `ProductComponent.vue`: cột "Thời hạn bảo hành" (key `warranty_time`, mặc định hiện; người dùng ẩn nhưng HĐ có hàng thiết bị → vẫn ép hiện) — ô số + base-select2 Ngày/Tháng/Năm (nhập số chưa chọn đơn vị → mặc định Tháng), `<Required />` ở tiêu đề khi có hàng thiết bị, placeholder "Bắt buộc" ở dòng thiết bị, lỗi 422 `groups.g.products.p.warranty_time(_unit)`; xem = text; Excel thêm cột cuối. Hàng thiết bị: `is_device` từ BE (HĐ đã lưu) hoặc `array_product_id` ∈ mảng Thiết bị (dòng mới thêm). Validate chặn ở BE (đã có), FE không tự chặn
- [x] 2.2 Chi tiết HĐ `_id/index.vue`: nút "Cập nhật thời hạn BH" (`can_update_warranty`) + `components/UpdateWarrantyModal.vue` (lọc "Chỉ hàng thiết bị" mặc định bật, tìm mã/tên, 422 `products.i.*` → tự bỏ lọc để thấy dòng lỗi, lưu xong tải lại chi tiết)

## Phase 3 — BE Kho (Modules/Warehouse)
- [x] 3.1 Migration `2026_12_04_000002_create_customer_devices_tables` (đã chạy local `--path`) + entity `CustomerDevice`, `DeviceWarranty`
- [x] 3.2 `CustomerDeviceService::syncFromExport()` (upsert theo lô + seri; ĐNXK cũ chưa có `contract_product_id` → tìm dòng HĐ theo HĐ + hàng) + gọi cuối `WarehouseExportService::applyApprove` + lệnh `warehouse:sync-customer-devices` (`app/Console/Commands/SyncCustomerDevices.php`)
- [x] 3.3 Quyền 539/540/541 ở `PermissionsTableSeeder` (local đã insert tay vào `permissions`)
- [x] 3.4 API `warehouse/customer-devices`: `/customers` (Thu gọn), `/` (Chi tiết, phân trang theo KH), `/customers/{id}` (1 KH), `/export?mode=`, `/filter-options`, `/form-options`, `/{id}`. KH lấy bảng `category_customers` (tỉnh = `customer_province_*`)
- [x] 3.5 `POST customer-devices/{id}/warranties`, `PUT/DELETE device-warranties/{id}` + `SaveDeviceWarrantyRequest` + `canEdit`/`canDelete` inline
- [x] 3.6 Test BE script bootstrap rollback (scratchpad `t_devices.php`) — ALL OK: hạn 3 đơn vị, sync PXK 8 (giả hàng 20/2306 là TB), 4 trạng thái, quyền 403, 422 form, CRUD + quyền 541, API thời hạn HĐ + log

## Phase 4 — FE Kho (V2)
- [x] 4.0 BE bổ sung cho màn danh sách: `last_export_date`, `product_names`, `department_code` (nhãn NV); cấu hình cột lưu 2 cột mới `column_customizations.warehouse_customer_devices_compact` / `_detail` (migration `2026_12_04_000003` đã chạy `--path` + casts `ColumnCustomization` — entity dùng chung, chỉ thêm khoá)
- [x] 4.1 Menu Kho → Xuất kho → "Thiết bị theo khách hàng" + danh sách `pages/warehouse/customer_devices/index.vue`: Thu gọn (1 dòng / KH, sort mã, tên, số lượng) / Chi tiết (nhóm theo KH, dòng nhóm số La Mã, mở / thu gọn từng nhóm), bộ lọc đủ cột, cấu hình cột riêng từng chế độ, Excel theo chế độ (file Chi tiết luôn kèm Mã / Tên KH). Cột "Chưa có hạn BH" ẩn mặc định (demo đang SHOW_NONE = false), ô lọc vẫn có
- [x] 4.2 Màn 1 KH `_customerId.vue`: thông tin KH (ô V2 disabled), thẻ tổng hợp bấm để lọc trạng thái (thẻ "Chưa có hạn BH" chỉ hiện khi KH có thiết bị chưa có hạn), lọc tại chỗ (tìm Enter, hàng hóa, HĐ, trạng thái), Thu gọn = hàng hóa × HĐ mở ra bảng thiết bị; Chi tiết = từng thiết bị, Nhóm theo Hàng hóa / Hợp đồng / Không nhóm; "Còn n ngày / Đã hết hạn n ngày"; Excel theo chế độ; Quay lại. Lịch sử BH: bấm seri / "n lần" mở popup thiết bị (khác demo — demo mở bảng lịch sử ngay dưới dòng; popup đã có đủ Sửa / Xóa nên không làm lại)
- [x] 4.3 `components/DeviceModal.vue` (thông tin + lịch sử, Sửa / Xóa có xác nhận) + `components/WarrantyFormModal.vue` (Ghi nhận / Sửa) + `constants.js`
- [x] 4.4 Compile: vue-template-compiler 4 file không lỗi; dev server :3001 build chunk `_customerId` OK. Chưa test tay trên trình duyệt (local 0 thiết bị — cần chạy `warehouse:sync-customer-devices` sau khi có PXK đã duyệt hàng mảng TB)
- [x] 4.5 Fix build DeviceModal.vue: `SassError: Incompatible units 'vw' and 'px'` do `max-width: min(1200px, 96vw)` (Sass coi `min()` là hàm Sass) → đổi `width: 96vw; max-width: 1200px !important` — dev server build lại không còn lỗi
- [x] 4.6 Check vì sao local trống (DB `thanhan_stag_07052026`): code đúng — DB chỉ có 1 PXK đã xuất (3 dòng: 2 Roche + 1 Hóa chất, 0 dòng mảng TB) và 0 dòng HĐ có `warranty_time` → không có gì để ghi sổ. Cần tạo dữ liệu thử: HĐ có hàng mảng TB (nhập thời hạn BH) → ĐNXK → PXK → duyệt (tự ghi sổ ở `WarehouseExportService` bước 7)
- [x] 4.7 Bảng hàng hóa HĐ (`pages/contract/contract/components/ProductComponent.vue`): dời cột "Thời hạn bảo hành" ra ngay sau "Tỉ lệ lợi nhuận" — đổi thứ tự `columns` mặc định + cấu hình cột đã lưu chưa có `warranty_time` thì chèn theo thứ tự mặc định (không nối cuối) + nhánh ép hiện khi có hàng TB cũng chèn đúng chỗ. Không sửa `mergeSavedColumns` (hàm dùng chung), không đổi file Excel xuất
- [x] 4.8 Check PXK-2026-0002 đã duyệt mà màn trống: sổ ghi ĐÚNG (`customer_devices` 2 dòng — seri 24041972, 11111978, KH 3216). Nguyên nhân: API trả **403** "Bạn không có quyền xem thiết bị theo khách hàng" — quyền 539/540/541 đã seed nhưng CHƯA gán cho vai trò nào; tài khoản 13 có quyền PXK qua vai trò Admin (id 3). Cách xử lý: tick 3 quyền nhóm "Xuất kho" cho vai trò trên màn Phân quyền (không insert DB tay)
- [ ] 4.9 (đề xuất, chờ user) FE màn danh sách thiết bị: gặp 403 thì báo rõ "không có quyền" thay vì bảng trống
- [x] 4.10 (user 04/12/2026) TẠM bỏ quyền màn thiết bị theo KH — theo mẫu cờ mở quyền của PNK / báo cáo tồn kho: config `warehouse.customer_device_open_permission` (env `WAREHOUSE_CUSTOMER_DEVICE_OPEN_PERMISSION`, mặc định true). Mở cả 3 quyền: Xem (539), Ghi nhận BH (540), Quản lý BH (541 — sửa/xóa lần BH của người khác). Tắt cờ = quay về luật quyền cũ, không xóa quyền trong seeder
- [x] 4.11 (user 04/12/2026) Popup Ghi nhận bảo hành (`WarrantyFormModal.vue`): bỏ dòng gợi ý dưới ô Ngày bảo hành ("Trong hạn bảo hành (hạn đến …)" / "Ngoài hạn…" / "Chưa có thời hạn…") — xóa computed `dateHint` + `.wf-hint`
- [x] 4.12 (user 04/12/2026) Màn chi tiết KH (`_customerId.vue`): bỏ dòng "Hiển thị x dòng hàng hóa · a / b thiết bị" + thêm `V2BasePagination` cho cả 2 chế độ. Phân trang phía FE (API `customers/{id}` đã trả đủ thiết bị — thẻ tổng hợp, ô lọc, Xuất Excel vẫn tính trên toàn bộ): Thu gọn chia theo dòng hàng hóa × HĐ; Chi tiết chia theo thiết bị, dòng nhóm chèn lại đầu mỗi trang (SL nhóm vẫn là tổng cả nhóm). STT đánh liên tục qua các trang. Đổi bộ lọc / chế độ / Nhóm theo → về trang 1; lưu xong lần BH (reload) giữ trang, vượt trang cuối thì kẹp lại
- [x] 4.13 (user 04/12/2026) Viết skill phân trang theo khuôn màn Phiếu xuất kho → `.claude/skills/pagination/SKILL.md` (BE `apiPaginate` + `orderByDesc id` + endpoint export không phân trang; FE `V2BaseDataTable :pagination` + `loadSeq` + `getNumericalOrder` + reset trang 1; bảng form/popup `V2BasePagination`; client-side theo `_customerId.vue`; bảng 10 bẫy + checklist). Thêm khối "lùi về trang cuối khi xóa hết dòng trang cuối" — PXK chưa có, ghi là việc làm khi sửa vào màn
- [x] 4.14 (user 04/12/2026 "có chứ") Thêm dòng skill `pagination` vào bảng "Skill bắt buộc đọc theo ngữ cảnh" của `CLAUDE.md` (sửa ở `hrm-claude-config/thanh_an/CLAUDE.md` — đích của symlink)
- [x] 4.15 (user 04/12/2026 "màn này chưa sửa theo phân trang đó à?") Màn chi tiết KH khớp phân trang PXK: (a) bỏ số dòng/trang tự khai 10/20/50/100 mặc định 20 → dùng mặc định 5/10/20/50/100, mặc định 10; (b) dòng đếm chỉ in số, bỏ "dòng hàng hóa / thiết bị"; (c) user chọn sửa component dùng chung `components/V2BasePagination.vue` cho giống hệt khối phân trang của `V2BaseDataTable` (select thường + b-pagination cỡ thường, `mt-2`, dòng đếm chỉ số; `itemLabel` còn nhận nhưng không in; props/events giữ nguyên). Ảnh hưởng thêm: 3 `GoodsPickerModal` (ĐXCƯ / ĐMH / HĐ mua), báo cáo nhu cầu mua, `StockCardProductPickerModal` — các nơi này chỉ đè `margin` lớp gốc, vẫn ăn. Cập nhật skill `pagination` mục 3–4 theo component mới. Compile OK
- [x] 4.16 (user 04/12/2026 "sửa lại chỗ bộ lọc … chưa sử dụng base … rất xấu") Màn chi tiết KH: thay bộ lọc tự dựng `.cdc-filters` bằng `V2BaseSmartFilterPanel` (floating, tìm nhanh Enter, schema `filterFields`, lọc tại chỗ client-side); giữ KPI bấm lọc trạng thái, reset trang 1, "Nhóm theo" ở chế độ Chi tiết. Làm: panel đặt giữa thẻ tổng hợp và khối Danh sách thiết bị (`table=warehouse_customer_device_detail`); 13 ô lọc đủ cột (Trạng thái BH, Hàng hóa, Hợp đồng, Seri, Số lô, PXK, Ngày xuất kho, Thời hạn BH, Hạn BH, Số lần BH, Đã BH, Ngày BH gần nhất, NV BH gần nhất) — lựa chọn lấy từ chính thiết bị của KH; `filters` (đang nhập) / `applied` (đang áp) + watcher theo `ignoredFields`; thẻ KPI đặt `filters.warranty_status`; "Nhóm theo" chuyển lên tiêu đề khối (chỉ chế độ Chi tiết); bỏ CSS `.cdc-filters`. Không lọc "Số thiết bị" (cột tổng của dòng Thu gọn). Compile OK
- [x] 4.17 (user 04/12/2026 "các link bấm vào hợp đồng hay phiếu… mở sang tab khác") Link Hợp đồng + Phiếu xuất kho ở danh sách (`index.vue`), chi tiết KH (`_customerId.vue`, cả bảng con Thu gọn) và popup Thiết bị (`DeviceModal.vue`) mở tab mới (`target="_blank" rel="noopener"`); popup không tự đóng khi bấm link nữa. Link mã KH (trong cùng phân hệ) giữ nguyên tab. Compile OK (8 link)
- [x] 4.18 (user 04/12/2026 "sao tôi thấy hàng nó rộng thế nhỉ" — Screenshot_29) Danh sách chỉ có 1 dòng thì dòng cao ~100px. Nguyên nhân: `V2BaseDataTable.vue` đặt `.data-table { min-height: 120px }` → bảng ít dòng bị trình duyệt giãn dòng cho đủ 120px (ảnh hưởng 22 màn dùng component). Đã thử sửa cục bộ ở `index.vue` (`::v-deep .data-table { min-height: 0 }`) → user bảo "thôi back lại như cũ" → ĐÃ GỠ, giữ nguyên hành vi component. Không sửa component dùng chung

### Checkpoint — 03/12/2026
Vừa hoàn thành: Rà nguồn dữ liệu (PXK đã duyệt → seri → dòng HĐ), ghi 4 phát hiện ở task 2, tạo khung plan / design / spec
Đang làm dở: Đang hỏi user 4 câu chốt nghiệp vụ (ở trên), chưa có câu trả lời
Bước tiếp theo (cũ): Khi user mở lại → hỏi tiếp 4 câu trên → viết spec → lên plan BE/FE
Blocked: **User tạm dừng 03/12/2026 ("tạm thời dừng việc này lại, không làm nữa")** — chưa viết dòng code nào

### Checkpoint — 04/12/2026
Vừa hoàn thành: Chốt 8 quyết định D1–D9 với user, rà phụ lục / PXK / quyền / menu, viết spec đầy đủ + design tóm tắt + task Phase 1–4
Đang làm dở: Chờ user xác nhận G1–G6 (spec §2)
Bước tiếp theo: User OK → bắt đầu Phase 1 (migration `contract_products`)
Blocked:

### Checkpoint — 04/12/2026 (FE)
Vừa hoàn thành: Phase 3 + Phase 4 — BE Kho, danh sách thiết bị (2 chế độ), màn 1 KH, popup thiết bị / ghi nhận BH, compile OK
Đang làm dở: Không
Bước tiếp theo: User test tay (cần dữ liệu: duyệt PXK có hàng mảng TB hoặc chạy `php artisan warehouse:sync-customer-devices`); deploy chạy seeder quyền 539–541 + migration + lệnh sync
Blocked:
