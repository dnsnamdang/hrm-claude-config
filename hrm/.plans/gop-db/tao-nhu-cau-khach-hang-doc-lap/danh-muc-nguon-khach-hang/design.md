# Danh mục Nguồn khách hàng + trường Nguồn khách hàng trên nhu cầu

Thuộc hồ sơ lớn `tao-nhu-cau-khach-hang-doc-lap/` (nhánh `gop_db-tao-nhu-cau-doc-lap`, worktree
`websites/wt-tao-nhu-cau-doc-lap/`). Trạng thái: **THIẾT KẾ (04/12/2026), chưa code** — code phải xin phép riêng.
Người phụ trách: @dnsnamdang

## Mục đích
Biết khách hàng của mỗi nhu cầu **tới từ kênh nào** (khách giới thiệu, website, facebook, hotline, showroom…),
để kinh doanh / quản lý đánh giá kênh. Hiện HRM và ERP đều CHƯA có khái niệm này (đã grep cả 2 repo 04/12).

## Quyết định user chốt (04/12/2026)
| # | Nội dung |
|---|---|
| N1 | Nguồn khách hàng là **danh mục khai báo** (mới, xây ngay). |
| N2 | Trường **bắt buộc** khi tạo / sửa nhu cầu. |
| N3 | **Chỉ nhu cầu tạo độc lập** (web + app) bắt buộc chọn. Nhu cầu từ meeting để trống, KHÔNG đổi form meeting. |
| N4 | App: ô nằm **cùng hàng, đứng trước ô số ngày** (TPE: Thời hạn theo dõi · Toyota: Thời gian đăng ký chăm sóc). Màn xem: dòng "Nguồn khách hàng"; dòng nguồn tạo cũ đổi nhãn "Tạo từ". (mockup CS-13/14/12 — `../app-cskh-truoc-ban/design.md` A15) |

## Thiết kế (đề xuất của Claude — user duyệt hồ sơ này)

### 1. Danh mục (web hrm-client + hrm-api)
- **Menu:** CSKH trước bán › Danh mục › **Nguồn khách hàng** (cạnh "Nguyên nhân thất bại dự án", `components/subsystem-menu/presale.js`).
- **Nền:** bảng MỚI ⇒ dựng trên `BaseCatalog{Model,Service,Request,Controller}` + `ImportsCatalogRows`
  (Modules/MasterData) — khuôn copy: màn **Nhiên liệu** `pages/master-data/fuels/` (index + `AddFuelModal.vue`) và
  `FuelService`. Không cần hook nới (bảng mới, đúng giả định của nền).
- **Bảng `customer_sources`** (model `extends BaseCatalogModel` → BaseModel): `id`, `code` (tự sinh khuôn
  `PREFIX.xxxx`, vd `NKH.0001`), `name` *, `description`, `status` (1 Hoạt động · 2 Khoá), `company_id`/`department_id`/
  `part_id` nullable, `created_by`, `updated_by`, timestamps. Unique `name` trong bảng.
- **Chức năng:** danh sách (tìm theo mã/tên, lọc trạng thái) · Tạo mới / Sửa (popup V2BaseModal) · Khoá / Mở khoá ·
  Xoá (chỉ khi CHƯA nhu cầu nào dùng — `is_can_delete` theo BE; đang dùng thì chỉ Khoá) · Import Excel (file mẫu
  `buildImportTemplate`) · Xuất Excel · Lịch sử (entity-history).
- **Dùng chung cho cổng TPE và Toyota** — mỗi cổng (DB riêng) tự khai giá trị của mình.
- **Quyền** (Catalog `app/Support/Permissions/Catalog/presale.php`, khuôn "nguyên nhân thất bại dự án"):
  `presale.danh_muc_nguon_khach_hang.view` (Xem) · `presale.danh_muc_nguon_khach_hang.manage` (Quản lý: thêm/sửa/khoá/xoá/import).
  Sync bằng `permission:catalog-sync`; cấp ở `/admin/roles`. Route ghi gắn `checkPermission`.
- **Ô chọn danh mục** (form nhu cầu): chỉ nguồn Hoạt động; nguồn đã khoá mà bản ghi đang dùng vẫn hiện 🔒 (BE trả
  `include_ids` + `is_locked`, quy tắc chung select-and-input-state).

### 2. Trường trên nhu cầu
- Bảng `meeting_investment_demands`: thêm `customer_source_id` (unsignedBigInteger nullable, index) + snapshot
  `customer_source_name` (giữ tên lúc lưu, khuôn các cột snapshot của nhu cầu độc lập).
- **Validate BE:** `customer_source_id` `required` + `exists` (nguồn Hoạt động, hoặc đúng id đang lưu khi sửa) — CHỈ với
  nhu cầu độc lập (`meeting_id` NULL). Nhu cầu meeting: bỏ qua, không nhận giá trị.
- **Web** `CustomerDemandFormModal.vue`: thêm ô "Nguồn khách hàng *" (V2BaseSelectInModal) cho cả biến thể TPE + Toyota,
  đặt cạnh ô Thời hạn theo dõi / Thời gian đăng ký chăm sóc (như app).
- **App:** form + màn xem theo mockup (A15).
- **Ghi lịch sử** khi đổi nguồn (adapter lịch sử nhu cầu có sẵn).
- `form-options` của nhu cầu trả kèm danh sách nguồn (đỡ 1 API khi mở form).

### 3. Đề xuất thêm (Claude — chờ user xác nhận khi duyệt)
- Danh sách nhu cầu web: thêm **cột "Nguồn khách hàng"** (ẩn/hiện theo cấu hình cột) + **trường lọc "Nguồn khách hàng"**
  (chọn nhiều) trong filterFields `assign_customer_demands` ⇒ app có cùng trường lọc qua cấu hình chung.
- Nhu cầu từ meeting hiển thị Nguồn khách hàng = "—" ở danh sách / chi tiết (không tự gán).
- Báo cáo theo kênh: CHƯA làm đợt này.

## Approaches đã cân nhắc
1. **Bảng mới trên nền BaseCatalog** (chọn) — đủ CRUD/khoá/import/lịch sử sẵn, đồng bộ các danh mục mới.
2. Danh sách cố định trong code (enum) — loại: user muốn khai báo được.
3. Dùng lại "Nhóm KH" / "Loại hình tổ chức" của khách hàng — loại: khác nghĩa (phân loại KH, không phải kênh tới).

## Việc / rủi ro khi code
- Bẫy copy màn danh mục (memory copy-man-danh-muc-4-cho-sot-im-lang): `entity-type`, thẻ kebab modal,
  `unique:` sai bảng, comment ExportColumnRegistry.
- Migration mới chạy vào DB local `db_gop_6_11` — hỏi riêng, liệt kê tên file, chạy lẻ `--path`.
- Prod: tính năng nhu cầu độc lập chưa lên prod ⇒ gộp chung đợt deploy.

## Bước tiếp
User duyệt hồ sơ này (kèm mục 3) → viết plan (hrm-api + hrm-client, nhánh gop_db-tao-nhu-cau-doc-lap) → xin phép code.

- 05/12 (T2): **bỏ cột Mã** — danh mục chỉ có Tên * · Mô tả · Trạng thái (thay cho `code` tự sinh `NKH.xxxx` ở mục 1).
- 05/12 (T1c): danh mục **dùng chung mọi công ty** trong cổng, không lọc theo công ty đang chọn.
