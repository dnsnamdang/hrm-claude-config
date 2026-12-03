# Khảo sát: Danh mục cảng đến - Cảng đi & Danh mục điều kiện giao hàng (ERP → HRM)

Ngày: 02/12/2026 · Không có task Redmine (việc chuyển đổi) · Nhánh `danh-muc-cang-dkgh` tách `origin/develop`
(api `040891e91`, client `037b83a29`), worktree `.worktrees/danh-muc-cang-dkgh` ở cả 2 repo, không track develop.
ERP đối chiếu trên `origin/develop_02` (`66427525b5`).

## 1. Nguồn ERP

| | Cảng đến - Cảng đi | Điều kiện giao hàng |
|---|---|---|
| URL | `/admin/orders/ports` | `/admin/orders/shipping_conditions` |
| Controller | `Order\PortController` | `Order\ShippingConditionController` |
| Model / bảng | `App\Model\Order\Port` / `ports` | `App\Model\Order\ShippingCondition` / `shipping_conditions` |
| Blade | `orders/ports/index.blade.php` (popup Thêm/Sửa) | `orders/shipping_conditions/index.blade.php` (popup) |
| Quyền | `master_data.cang.manage` (gate cả xem) | `master_data.dieu_kien_giao_hang.manage` (gate cả xem) |
| Menu ERP | Danh mục › Mua hàng (1 chỗ duy nhất) | Danh mục › Mua hàng (1 chỗ duy nhất) |

### Bảng dữ liệu (local, giống prod về cấu trúc)
- `ports`: id, **name**, status (1 Hoạt động / 2 Khóa), **is_end_port** (0/1), **group_end_port** (0 / 1 Hà Nội / 2 Hồ Chí Minh /
  3 Nước ngoài), created_by, updated_by, timestamps. 75 dòng, toàn Hoạt động. Phân bố: 60 cảng đi, 14 cảng đến
  (7 HN, 5 HCM, 2 Nước ngoài), **1 dòng rác** `is_end_port=0, group_end_port=1`.
- `shipping_conditions`: id, **code**, **name**, status, created_by, updated_by, timestamps. 11 dòng (Incoterms: DDU, DDP, CIP…).
- Khoá ngoại: `order_shippings.start_port_id / end_port_id → ports`, `order_shippings.condition_id → shipping_conditions`.

### Cột danh sách ERP
- Cảng: STT · Tên · Là cảng đến (checkbox) · Nhóm cảng đến · Trạng thái · Người sửa gần nhất · Ngày sửa gần nhất · Hành động
- ĐKGH: STT · Mã · Tên · Trạng thái · Người sửa gần nhất · Ngày sửa gần nhất · Hành động
- Sắp xếp mặc định `created_at DESC`.

### Lọc ERP
- Cảng: Tên (text) · Trạng thái (select) · Người sửa gần nhất (select-ajax)
- ĐKGH: Mã (text) · Tên (text) · Trạng thái · Người sửa gần nhất

### Form (popup) + validate ERP
- Cảng: **Tên** bắt buộc, ≤255, **unique toàn bảng** (kể cả bản Khóa) · checkbox **Là cảng đến** · **Nhóm cảng đến** chỉ hiện +
  bắt buộc khi tick cảng đến (`required_if:is_end_port,1`), lựa chọn Hà Nội / Hồ Chí Minh / Nước ngoài. Bỏ tick ⇒ lưu `group_end_port = 0`.
- ĐKGH: **Mã** bắt buộc ≤255, unique, **tự viết HOA** (`mb_strtoupper`) · **Tên** bắt buộc ≤255 (không unique).
- Tạo mới luôn `status = 1`.

### Hành động ERP
- Sửa (popup) — hiện cả khi bản ghi đang Khóa.
- **"Xóa" (nút đỏ, chỉ khi Hoạt động): thử XOÁ CỨNG; vướng khoá ngoại (`QueryException`) thì chuyển sang Khóa.** Người dùng
  không biết bản ghi bị xoá hay bị khoá.
- Mở khóa (khi đang Khóa).
- Không có Xuất Excel / In / Import / Lịch sử.

### Lỗi ERP phát hiện
- Cột "Nhóm cảng đến" chỉ đổi chữ cho 1 (Hà Nội) và 2 (Hồ Chí Minh); **3 (Nước ngoài) hiện trống** dù form cho chọn
  ⇒ 2 cảng đang hiển thị sai. HRM hiện đúng "Nước ngoài" (ERP sai rành rành).

### Nơi ERP dùng 2 danh mục (màn tiêu thụ — chưa port sang HRM)
- `delivery_international_general`, `delivery_international_order` (form vận chuyển quốc tế, `order_shippings`):
  `Port::getForSelect()`, `ShippingCondition::getForSelect()` — chỉ lấy Hoạt động; ĐKGH hiển thị `CODE - Tên`.
- `common/pick_up_address` (Địa chỉ lấy hàng): cả 2 danh sách.
- `Port::GROUP_END_PORTS` (hằng số, không phải bảng) dùng ở form Công ty, báo cáo phân công thương hiệu, `WarningProductDeliveryService`
  ⇒ KHÔNG đụng tới, chỉ đọc.

## 2. Hiện trạng HRM
- Chưa có model / API / màn nào cho `ports`, `shipping_conditions`.
- Mã quyền có sẵn trong Catalog `app/Support/Permissions/Catalog/master_data.php` (feature "Danh mục cảng đến - Cảng đi",
  "Danh mục điều kiện giao hàng"; `platforms ['erp']`) ⇒ thêm `hrm`, không tạo mã mới.
- Menu: `components/subsystem-menu/purchase.js` nhóm **Danh mục** (đã có "Danh sách đơn vị thu ngân sách") ⇒ thêm 2 mục.
- **Màn khuôn cùng phân hệ:** Danh sách đơn vị thu ngân sách (khoipv, 02/12/2026) — api `Modules/Purchase/*RevenueCollectionAgency*`
  (Service dùng `LogsCatalogHistory`, middleware `$locked` cho update/delete, Import validate/import, export, print), client
  `pages/purchase/revenue-collection-agencies/` (popup Tạo/Sửa/Xem, khuôn danh mục Nguồn vốn). Quy ước nút ở đó:
  Sửa (chỉ Hoạt động) → Xóa (chỉ khi Hoạt động VÀ chưa dùng, `is_can_delete` BE tính) → Khóa/Mở khóa → Lịch sử.

## 3. Quyết định đã chốt (user, 02/12/2026)
1. **Xóa/Khóa theo khuôn HRM** (như Đơn vị thu ngân sách): **Xóa** chỉ hiện khi bản ghi đang Hoạt động **VÀ chưa có
   `order_shippings` nào dùng** (cảng: `start_port_id` hoặc `end_port_id`; ĐKGH: `condition_id`) — BE tính `is_can_delete`,
   BE chặn lại khi xoá. **Khóa / Mở khóa** là nút riêng, khoá được cả khi đã dùng. Bản ghi Khóa: không Sửa/Xóa (BE 423), chỉ Mở khóa + Lịch sử.
2. **Có In danh sách + Import Excel** ngoài bộ bắt buộc (Xuất Excel, Cấu hình cột, Lịch sử thay đổi).
3. **Phân quyền giữ 1 mã như ERP**: `master_data.cang.manage`, `master_data.dieu_kien_giao_hang.manage` (thêm `hrm` vào platforms),
   gate cả xem lẫn ghi, không phân cấp phạm vi.
4. **Giữ nguyên menu ERP** — 2 bên dùng song song, KHÔNG sửa repo ERP.
5. Tự quyết (theo chuẩn HRM): cột Người tạo / Ngày tạo hiện mặc định, Người/Ngày cập nhật ẩn trong Cấu hình cột; Nhóm cảng đến
   hiện đúng "Nước ngoài" (sửa lỗi ERP); bỏ tick "Là cảng đến" ⇒ lưu `group_end_port = 0` như ERP; Mã ĐKGH tự viết HOA như ERP.
6. Menu HRM: Mua hàng › Danh mục (`components/subsystem-menu/purchase.js`), `codes` theo mã quyền.

## 4. Danh mục địa chỉ lấy hàng (thêm 02/12/2026)

**ERP**: `/admin/pick_up_address` (`Common\PickUpAddressController`, blade `common/pick_up_address/index.blade.php`), quyền
`master_data.dia_chi_lay_hang.update` (gate cả xem), menu Danh mục › Mua hàng. Bảng `pick_up_addresses`: `supplier_id`
(→ `customers`, `is_supplier=1`), `supplier_name`, `condition_id` (ĐKGH), `address`, `start_port_id` (cảng đi). ERP liệt kê MỌI
NCC hoạt động (~10.900), sửa thẳng trên bảng, Lưu theo NCC = **xoá hết địa chỉ cũ rồi ghi lại**. Validate: ĐKGH bắt buộc,
Địa điểm hoặc Cảng đi có ít nhất 1. Local: 499 địa chỉ / 356 NCC. Nơi dùng: `OrderShipping`, `PurchaseInvoiceDelivery`
(`PickUpAddress::getData()` — lọc theo NCC, không lọc trạng thái).

**User chốt**: gom theo NCC dạng popup · có In + Import · "sang HRM thì theo quy tắc HRM" ⇒ có Khóa + người tạo/cập nhật.

**HRM đã làm**: migration thêm `status` (mặc định 1), `created_by`, `updated_by` (ERP không JOIN bảng này ⇒ không lỗi 1052).
Mỗi địa chỉ = 1 bản ghi danh mục (Khóa/Mở khóa/Xóa/Lịch sử riêng). Danh sách cây 2 tầng chỉ NCC đã có địa chỉ, phân trang
theo NCC. Popup Tạo/Sửa theo NCC lưu kiểu SO KHÁC (giữ id ⇒ giữ trạng thái + lịch sử); dòng Khóa chỉ đổi được Trạng thái.
Import mỗi dòng = THÊM 1 địa chỉ (Mã NCC, Mã ĐKGH, Địa điểm, Tên cảng đi, Trạng thái). In/Xuất phẳng 1 dòng = 1 địa chỉ.

**Còn treo (ERP vẫn chạy song song, chưa sửa ERP)**: (1) ERP Lưu NCC = xoá-ghi-lại ⇒ địa chỉ của NCC đó mất trạng thái Khóa,
người tạo, lịch sử HRM; (2) form vận chuyển ERP vẫn gợi ý cả địa chỉ đang Khóa. Hướng: trỏ menu ERP sang màn HRM (như CTKM) +
lọc `status = 1` ở `PickUpAddress::getData()` — chờ user quyết.

## 5. Danh sách loại hình XNK (thêm 03/12/2026)

**ERP**: `/admin/import_export_types` (`Order\ImportExportTypeController`, blade `orders/import_export_types/*`), quyền
`master_data.loai_hinh_xnk.manage` (gate cả xem), menu Danh mục › Mua hàng. Bảng `import_export_types`: `code` (unique toàn
bảng), `type_name`, `combined_declaration` (Khai kết hợp 0/1), `instruct_using` (HTML CKEditor), `note`, `status` (**1/0**),
`company_id` (ERP lọc danh sách theo công ty người đăng nhập, tạo mới gán công ty). Xoá ERP = xoá cứng không kiểm.
Có In + Xuất Excel, không Import. Nơi dùng: tờ khai hải quan `custom_declarations.import_export_type_id` (+ chép code/name).
Local: 2 dòng (A11, H11), công ty 1, cả 2 đã có tờ khai dùng.

**HRM**: khuôn PurchaseCatalogService, bó công ty đang làm (như ERP + màn Đơn vị thu ngân sách), Khóa = 0 (giữ giá trị ERP),
mã unique toàn bảng. Xoá chỉ khi Hoạt động + chưa có tờ khai dùng; Khóa/Mở khóa riêng; Lịch sử; In/Xuất/Import (Import thêm
cho đồng bộ 2 màn cảng/ĐKGH). Hướng dẫn sử dụng: popup CKEditor (giữ HTML), danh sách/Excel/In/lịch sử dùng chữ thường.
Không migration.
