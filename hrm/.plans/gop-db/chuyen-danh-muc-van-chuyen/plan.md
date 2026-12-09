# Chuyển 5 danh mục Vận chuyển – Bốc xếp ERP → HRM — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Người phụ trách:** @junfoke — 2026-12-09

**Goal:** Dựng 5 màn HRM (Điểm đầu, Tuyến đường, Công thức VC, Công thức VC khác, Giá bốc xếp) ghi thẳng các bảng ERP trong DB gộp. ERP giữ nguyên, hai bên chạy song song.

**Architecture:** Mỗi màn là một danh mục trên nền `BaseCatalog*` của `Modules/MasterData` (khuôn 2c Nhiên liệu). Màn được đăng ký vào vòng `$vehicleCatalogs`, nên route, gate và lock/unlock có sẵn. Công thức VC là dạng cha–con: phần lưu ma trận tách thành một service riêng, kiểm bằng test giữ id dòng tuyến. FE là trang `pages/master-data/<slug>/` (index + modal), riêng Công thức VC có trang form và trang xem.

**Tech Stack:** Laravel 8 / PHP 7.4 (hrm-api), Nuxt 2 / Vue 2 + V2Base* (hrm-client), PHPUnit, Playwright MCP.

**Spec:** `docs/superpowers/specs/gop-db/2026-12-09-chuyen-danh-muc-van-chuyen-design.md` (đọc §5 trước mỗi task của màn đó) · Tóm tắt: `design.md`

## Global Constraints

- **Nhánh:** `feat/chuyen-danh-muc-van-chuyen` tách từ `origin/gop_db`, ở **cả hrm-api lẫn hrm-client**, không track nhánh chung. **Không commit/push** cho tới khi user bảo (user chốt 09/12: "làm xong hết, check xong, tôi bảo đẩy mới đẩy"). Bước "Commit" của skill được thay bằng "đánh `[x]` vào plan".
- **Không sửa code ERP** (TanPhatDev). ERP chưa chặn.
- **Không di trú, không migration, không tạo bảng.** Ghi thẳng các bảng ERP, giữ nguyên `id`.
- Công ty đang thao tác lấy từ `\App\Support\CurrentCompany::id()`.
- FormRequest chỉ khai `rules()`. Câu lỗi lấy từ lang file. Chỉ 3 câu nghiệp vụ được viết tay: `Đã có công thức chi phí vận chuyển cho công ty!` · `Phải chọn ít nhất 1 loại tính giá` · `Đã tồn tại` (tên tuyến).
- Quyền: 10 mã `master_data.<feature>.view|.manage`. Khoá `feature`: `danh_muc_diem_dau`, `danh_muc_tuyen_duong`, `cong_thuc_van_chuyen`, `cong_thuc_van_chuyen_khac`, `danh_muc_gia_boc_xep`.
- Xoá theo quy tắc nền: `isCanDelete() = isActive() && !hasChildren()`. Bản ghi khoá thì nền chặn sửa (400 `Dữ liệu đã thay đổi, vui lòng tải lại`).
  - ⚠️ Spec ghi 423, nhưng 2c và mọi danh mục trên nền đều trả 400. **Giữ 400 cho đồng bộ.** Đổi nền là sửa hàm dùng chung, phải hỏi user.
- Bảng không có `status` (`delivery_start_points`, `tanphat_other_deliveries`): model ghi đè `isActive()` trả `true`, `isCanLock()`/`isCanUnlock()` trả `false`. FE không hiện Khoá/Mở khoá, không hiện cột hay ô lọc Trạng thái.
- Danh sách chống N+1 bằng `SelectsChildrenFlag` + `PreloadsChildrenFlag` (EXISTS), giống Fuel.
- Số theo `1,234,567.89`. Ô rỗng để trống. Nút không dùng được thì ẨN. Popup dựng trên `V2BaseModal`, select trong modal dùng `V2BaseSelectInModal`.
- Mã mới chưa ai có. Local tự cấp để kiểm; prod để user cấp ở `/admin/roles` (Task 11 lập danh sách).

## Review Focus

1. **Lưu Công thức VC mà không đổi gì** → `tan_phat_delivery_vehicle_payload_roads` khớp 100% cả `id`, và **2.632 dòng mồ côi không bị đụng**. Kiểm ở Task 6: `luu_khong_doi_giu_nguyen_id_dong_tuyen`, `khong_dung_dong_mo_coi`.
2. **Tuyến bị dùng ở 1 trong 19 bảng nhưng hiện nút Xoá** (đếm thiếu bảng). Kiểm ở Task 3: `xoa_bi_chan_khi_bang_tham_chieu_bat_ky_tro_toi`, chạy qua cả 19 bảng.
3. **Gọi thẳng API ghép xã của tỉnh khác** → 422. Kiểm ở Task 3: `xa_khong_thuoc_tinh_bi_422`.
4. **Sửa Giá bốc xếp của công ty khác qua id** → 404, dòng không đổi `company_id`. Kiểm ở Task 9: `khong_sua_duoc_dong_cong_ty_khac`.
5. **Gọi lock/unlock trên bảng không có `status`** → 400 sạch, không SQL 500. Kiểm ở Task 2 (`khoa_tra_400_khong_500`) và Task 7.

---

## Đợt 0 — Chuẩn bị

### Task 1: Nhánh + 10 mã quyền

**Files:**
- Modify: `hrm-api/app/Support/Permissions/Catalog/master_data.php`: 10 mục **ở cuối khối danh mục xe**, sau `master_data.danh_muc_nhien_lieu.manage` (~dòng 867), bám đúng khối Nhiên liệu: `subsystem_group 'Quản trị'`, `subsystem 'Danh mục dùng chung'`, `scopes []`, `platforms ['hrm']`, `legacy [['api', <name>, null]]`.
- Test: `hrm-api/Modules/MasterData/Tests/Feature/TransportCatalogPermissionTest.php`

**Bảng mã:**

| feature | name Xem / Quản lý | `feature` hiển thị |
| --- | --- | --- |
| `danh_muc_diem_dau` | Xem / Quản lý danh mục điểm đầu | Điểm đầu |
| `danh_muc_tuyen_duong` | Xem / Quản lý danh mục tuyến đường | Tuyến đường |
| `cong_thuc_van_chuyen` | Xem / Quản lý công thức vận chuyển | Công thức vận chuyển |
| `cong_thuc_van_chuyen_khac` | Xem / Quản lý công thức vận chuyển khác | Công thức vận chuyển khác |
| `danh_muc_gia_boc_xep` | Xem / Quản lý danh mục giá bốc xếp | Giá bốc xếp |

- [ ] **Bước 1:** Ở cả 2 repo:
  - `git fetch origin && git switch -c feat/chuyen-danh-muc-van-chuyen origin/gop_db --no-track`
  - `git merge-base --is-ancestor gop_db HEAD && echo GOPDB` phải in `GOPDB`.
  - Đo lại số dòng 8 bảng ở spec §3 trên DB local, ghi vào checkpoint làm mốc.
- [ ] **Bước 2:** Viết test `TransportCatalogPermissionTest::ma_quyen_khai_trong_catalog`: đọc mảng Catalog và assert đủ 10 mã, `platforms === ['hrm']`.
- [ ] **Bước 3:** Chạy `php artisan test --filter=TransportCatalogPermissionTest` → FAIL.
- [ ] **Bước 4:** Thêm 10 mục, chạy `php artisan permission:catalog-sync`.
- [ ] **Bước 5:** Chạy lại test → PASS. Bảng `permissions` có đủ 10 mã mới.

---

## Đợt 1 — Điểm đầu + Tuyến đường

### Task 2: BE Điểm đầu (`delivery_start_points`)

**Files** (dưới `hrm-api/Modules/MasterData/`):
- Create:
  - `Entities/Vehicle/DeliveryStartPoint.php`
  - `Services/Vehicle/DeliveryStartPointService.php`
  - `Http/Controllers/V1/Vehicle/DeliveryStartPointController.php`
  - `Http/Requests/Vehicle/DeliveryStartPointRequest.php`
  - `Transformers/Vehicle/DeliveryStartPointResource.php`
- Modify:
  - `Routes/api.php` `$vehicleCatalogs`: `'delivery-start-points' => ['DeliveryStartPointController', 'danh_muc_diem_dau']`
  - `app/Services/CatalogHistoryService.php` `TABLES`: `'delivery_start_points' => ['label' => 'điểm đầu', 'columns' => ['name' => 'Tên điểm đầu']]`
  - `app/ExcelExport/ExportColumnRegistry.php`: `'delivery_start_points'` gồm name, creator_name, created_at, updater_name, updated_at
- Test: `Tests/Feature/DeliveryStartPointCatalogTest.php` (dùng `DatabaseTransactions` + `Concerns\ActsAsProductUser`, cấp quyền theo `name` như `VehicleCatalog2cTest`)

**Interfaces:**
- Produces: `DeliveryStartPoint extends BaseCatalogModel` (use `PreloadsChildrenFlag`):
  - `childrenCount(): int` = số `roads.start_point_id` + số `companies.delivery_start_point_id`
  - `isActive(): bool` → `true`
  - `isCanLock()`, `isCanUnlock()` → `false`
- Produces: `GET /api/v1/master-data/delivery-start-points/getAll` → `[{id, name}]`. Task 3 dùng làm ô chọn.

- [ ] **Bước 1: Viết test:**
  - `crud_va_ten_khong_trung_toan_bang`: tạo → 200; tạo trùng tên → 422 `errors.name`; tên 256 ký tự → 422; sửa → 200.
  - `xoa_bi_chan_khi_co_tuyen_hoac_cong_ty_tro_toi`: điểm đầu có tuyến trỏ tới → `DELETE` 400 và danh sách trả `is_can_delete=false`; có công ty trỏ tới cũng vậy; không ai trỏ tới → 200, dòng biến mất.
  - `khoa_tra_400_khong_500`: `GET /{id}/lock` → 400.
  - `quyen_2_chieu`: không quyền thì `GET` 403; chỉ có `.view` thì `GET` 200 và `POST` 403; có `.manage` thì `POST` 200.
  - `loc_ten_nguoi_tao_nguoi_sua`: `name`, `created_by` và `updated_by` lọc đúng. Lọc `updated_by` viết ở `applyOwnFilters`, vì nền chưa có.
- [ ] **Bước 2:** Chạy `php artisan test --filter=DeliveryStartPointCatalogTest` → FAIL.
- [ ] **Bước 3:** Viết 5 file và 3 chỗ đăng ký.
  - Service: `hasCodeField false`, `hasDescriptionField false`, `fillableFrom → ['name' => trim(name)]`, `childrenExistsSql` = `existsIn('roads','start_point_id') or existsIn('companies','delivery_start_point_id')`.
  - Request: `name` `required|string|max:255|unique:delivery_start_points,name,{id}`.
- [ ] **Bước 4:** Chạy lại → PASS. Chạy thêm `VehicleCatalog2cTest` để chắc chắn không vỡ.

### Task 3: BE Tuyến đường (`roads`)

**Files:**
- Create: `Entities/Vehicle/Road.php`, `Services/Vehicle/RoadService.php`, `Http/Controllers/V1/Vehicle/RoadController.php`, `Http/Requests/Vehicle/RoadRequest.php`, `Transformers/Vehicle/RoadResource.php`.
  - ⚠️ `Modules/Assign` đã có RoadController và model road. Đặt namespace `Vehicle`, **không dùng lại hay sửa** class bên Assign.
- Modify:
  - `$vehicleCatalogs`: `'roads' => ['RoadController', 'danh_muc_tuyen_duong']`
  - `CatalogHistoryService::TABLES['roads']`: name, start_point_id, province_id, ward_id, km, note, is_urban, status
  - `ExportColumnRegistry['roads']`
- Test: `Tests/Feature/RoadCatalogTest.php`

**Interfaces:**
- Consumes: bảng `delivery_start_points` (Task 2).
- Produces:
  - `Road::BANG_THAM_CHIEU`: mảng 19 cặp `'bảng.cột'`. Đo lại bằng `information_schema` lúc code; danh sách gốc ở spec §3.
  - `Road::childrenCount(): int`: đếm qua cả 19 cặp.
  - `RoadService::composeName(int $startPointId, ?string $note, int $wardId, int $provinceId): string` → `"<điểm đầu> - <ghi chú>, <xã>, <tỉnh>"`. Ghi chú trống thì bỏ cả `"<ghi chú>, "`.
  - Nguồn ô chọn cho form: `GET roads/options/provinces`; `GET roads/options/wards?province_id=` chỉ lấy `wards.status = 1`. Hai route này đặt trong nhánh `if ($slug === 'roads')` **trước** `/{catalog}`, giống khối `options` của `vehicles`.

- [ ] **Bước 1: Viết test:**
  - `ten_tu_ghep_bo_ghi_chu_khi_trong`: có ghi chú thì ra `A - B, X, T`; không ghi chú thì ra `A, X, T`.
    - ⚠️ Đọc chuỗi phân cách thật ở ERP `RoadController@store` trước khi chốt assert.
  - `ten_trung_ke_ca_tuyen_khoa_bi_422`: đã có tuyến khoá trùng tên ghép → 422 `errors.name` với câu `Đã tồn tại`.
  - `xa_khong_thuoc_tinh_bi_422` (Review Focus 3).
  - `km_ngoai_khoang_bi_422`: km 0 và km 1.000.000.000 → 422.
  - `is_urban_chuoi_true_false_ep_ve_bool`.
  - `khoa_thi_sua_bi_chan_mo_khoa_thi_sua_duoc`.
  - `xoa_bi_chan_khi_bang_tham_chieu_bat_ky_tro_toi` (Review Focus 2): data provider chạy qua cả 19 cặp. Mỗi cặp làm cho 1 dòng trỏ tới tuyến mới tạo (bảng có NOT NULL thì `update` một dòng sẵn có về id tuyến; transaction rollback lo phần dọn) → `DELETE` 400. Tuyến không ai trỏ tới → 200.
  - `loc_ten_tach_tu_and`: lọc `"Hà Nội Liên"` ra tuyến chứa cả hai từ.
  - `quyen_2_chieu`.
- [ ] **Bước 2:** Chạy `--filter=RoadCatalogTest` → FAIL.
- [ ] **Bước 3:** Viết code.
  - Request:
    - `start_point_id required|exists`
    - `province_id required|exists`
    - `ward_id required|exists`, kèm closure "xã thuộc tỉnh"
    - `km required|numeric|min:1|max:999999999`
    - `note nullable|string|max:255`
    - `is_urban boolean`
    - `prepareForValidation` ép `is_urban` và gắn `name = composeName(...)`, để rule unique chạy trên tên ghép.
  - Service: ghi đè `index` cho lọc tên tách từ; lọc so bằng cho điểm đầu, tỉnh, xã, trạng thái, người tạo, người sửa; `childrenExistsSql` ghép 19 `existsIn`.
- [ ] **Bước 4:** Chạy lại → PASS.

### Task 4: FE Điểm đầu + Tuyến đường + menu

**Files:**
- Create:
  - `hrm-client/pages/master-data/delivery-start-points/index.vue`, `AddDeliveryStartPointModal.vue`
  - `hrm-client/pages/master-data/roads/index.vue`, `AddRoadModal.vue`
- Modify: `hrm-client/components/subsystem-menu/master-data.js`: thêm 5 mục vào `subItems` của "Danh mục xe", **sau "Nhiên liệu"** (dòng ~381). Mỗi mục có `label`, `link`, `isShow: [<name Quản lý>, <name Xem>]`, `codes: [<.manage>, <.view>]`.
  - Khai đủ 5 mục ngay task này để khỏi sửa file nhiều lần. 3 mục còn lại trỏ tới trang chưa có cho tới Task 8/10.

**Khuôn:** copy `pages/master-data/fuels/index.vue` + `AddFuelModal.vue`. Đổi cột, bộ lọc và `entity-type` theo spec §5.1 / §5.2.
- Điểm đầu: không có cột/lọc Trạng thái, không có Khoá/Mở khoá. Placeholder gợi ý `VD: "Liên Ninh, Hà Nội"`.
- Tuyến:
  - Cột Điểm đầu, Tỉnh, Xã, Nội thành ẩn mặc định trong Cấu hình cột.
  - Modal có ô Tên là `V2BaseInput disabled` hiện bản xem trước, ghép lại theo đúng `composeName` mỗi khi đổi ô.
  - Đổi tỉnh thì xoá xã và nạp lại xã theo tỉnh.
  - Không có ô Trạng thái trong form.
  - Km dùng ô số cho 2 chữ số lẻ.

- [ ] **Bước 1:** Dựng 2 màn và menu.
- [ ] **Bước 2:** Tự kiểm form: lệnh `grep -rn '<input \|<textarea\|<select \|<button \|<label ' pages/master-data/{delivery-start-points,roads}/ | grep -v V2Base` phải RỖNG.
- [ ] **Bước 3:** Kiểm bằng Playwright MCP ở `http://127.0.0.1:3000`, tự cấp quyền local, **xem ảnh chụp**:
  - menu hiện đúng thứ tự;
  - đủ cột;
  - ô lọc gửi đúng tham số (chờ ≥3s);
  - thêm, sửa, xoá, khoá, mở khoá chạy thật;
  - tên xem trước ghép đúng;
  - tuyến đã dùng không có nút Xoá;
  - các nút trong cụm cách nhau 12px;
  - lịch sử thay đổi có dòng.

  Sửa thử 1 bản ghi, kiểm cột Người cập nhật ra tên. Đóng browser.

---

## Đợt 2 — Công thức VC + Công thức VC khác

### Task 5: BE Công thức VC — danh sách, xem, khoá, xoá

**Files:**
- Create:
  - `Entities/Vehicle/DeliveryFormula.php` (bảng `tan_phat_deliveries`)
  - `DeliveryFormulaVehicle.php` (`tan_phat_delivery_vehicles`)
  - `DeliveryFormulaPayload.php` (`tan_phat_delivery_vehicle_payloads`)
  - `DeliveryFormulaPayloadRoad.php` (`tan_phat_delivery_vehicle_payload_roads`)
  - Ba model con chỉ có `$table`, `$fillable` và quan hệ.
  - `Services/Vehicle/DeliveryFormulaService.php`, `Http/Controllers/V1/Vehicle/DeliveryFormulaController.php`, `Transformers/Vehicle/DeliveryFormulaResource.php`
- Modify:
  - `$vehicleCatalogs`: `'delivery-formulas' => ['DeliveryFormulaController', 'cong_thuc_van_chuyen']`
  - `CatalogHistoryService::TABLES['tan_phat_deliveries']` (code, note, status)
- Test: `Tests/Feature/DeliveryFormulaCatalogTest.php`

**Interfaces:**
- Produces:
  - `DeliveryFormula::childrenCount()` = số dòng `tan_phat_delivery_vehicles` của công thức.
  - `DeliveryFormula::existsForCompany(int $companyId): bool`, không xét `status`.
  - `GET delivery-formulas/{id}` trả:
    - `vehicles[] {id, vehicle_category_id, vehicle_category_name, payloads[] {id, vehicle_payload_id, vehicle_payload_name, driver_salary, fuel, depreciation, bribery_cost}}`
    - `road_costs[] {road_name, km, costs: {<payload_row_id>: road_cost}}`, chỉ lấy dòng tuyến có tải trọng cha còn tồn tại.
  - `GET delivery-formulas/can-create` → `{can_create: bool}` cho công ty đang thao tác. Đặt trước `/{catalog}`.

- [ ] **Bước 1: Viết test:**
  - `danh_sach_chi_cong_ty_dang_thao_tac`.
  - `show_tra_ma_tran_va_bang_tuyen_bo_dong_mo_coi`.
  - `can_create_false_khi_cong_ty_da_co_cong_thuc_ke_ca_khoa`.
  - `xoa_chi_khi_cong_thuc_rong_khong_xoa_day_chuyen`: công thức có dòng xe → 400; công thức rỗng → 200, số dòng `_payload_roads` không đổi.
  - `khoa_mo_khoa_va_khoa_thi_sua_bi_chan`.
  - `quyen_2_chieu`.
- [ ] **Bước 2:** Chạy test → FAIL. Viết code. Chạy lại → PASS.
- [ ] **Bước 3:** Grep các nơi đọc công thức ở spec §5.3 "Ai đang đọc" (ERP + `Modules/Assign/Entities/TpTanPhatDelivery*`), ghi vào checkpoint nơi nào lọc `status`. **Không sửa** các nơi đọc.

### Task 6: BE Công thức VC — lưu ma trận giữ dòng tuyến

**Files:**
- Create: `Services/Vehicle/DeliveryFormulaDetailSync.php`, `Http/Requests/Vehicle/DeliveryFormulaRequest.php`.
- Modify: `DeliveryFormulaService`:
  - `store`/`update` gọi Sync trong 1 transaction;
  - `store` gán `company_id = CurrentCompany::id()`, sau insert sinh `code = 'TPVC-' . str_pad(id, 5, '0', STR_PAD_LEFT)`.
- Test: `Tests/Feature/DeliveryFormulaDetailSyncTest.php`

**Interfaces:**
- Produces: `DeliveryFormulaDetailSync::sync(DeliveryFormula $formula, array $vehicles): void`.
  - `$vehicles` = `[{vehicle_category_id, payloads: [{vehicle_payload_id, driver_salary, fuel, depreciation, bribery_cost}]}]`.
- Payload request: `note`, `vehicles` như trên.

**Thuật toán** (spec §5.3; đây là chỗ duy nhất plan chốt thân hàm):

```
khoá cặp = (vehicle_category_id, vehicle_payload_id)
cũ  = các payload row hiện có của công thức (join vehicles), map theo khoá cặp
mới = các cặp trong request
chuẩn = tập (road_id, km) của payload đầu tiên của dòng xe đầu tiên (theo id tăng) TRƯỚC khi sửa; rỗng nếu chưa có
mỗi dòng xe trong request: tái dùng vehicle row cùng vehicle_category_id nếu có, không thì tạo
cặp ∈ cũ ∩ mới: UPDATE 4 định mức trên payload row cũ (giữ id; KHÔNG đụng dòng tuyến)
cặp ∈ cũ \ mới: DELETE dòng tuyến WHERE tan_phat_delivery_vehicle_payload_id = row.id, rồi DELETE payload row
cặp ∈ mới \ cũ: INSERT payload row; INSERT dòng tuyến từ `chuẩn`, road_cost = 0, vehicle_category_id/vehicle_payload_id khớp
xoá vehicle row không còn payload nào
KHÔNG BAO GIỜ đụng dòng tuyến có payload cha không tồn tại; KHÔNG đụng tan_phat_delivery_has_warehouses
```

- [ ] **Bước 1: Viết test**, chạy trên dữ liệu dựng trong transaction và trên công thức thật id 1:
  - `luu_khong_doi_giu_nguyen_id_dong_tuyen` (Review Focus 1): chụp `(id, road_id, km, road_cost, vehicle_category_id, vehicle_payload_id)` của mọi dòng tuyến, lưu lại đúng ma trận đang có, so lại thì khớp 100%. Id payload row cũng giữ nguyên.
  - `khong_dung_dong_mo_coi`: đếm dòng tuyến có payload cha không tồn tại trước và sau một lần lưu có thêm/bỏ/đổi → bằng nhau.
  - `them_tai_trong_sinh_bo_tuyen_chuan_cost_0`.
  - `bo_tai_trong_xoa_dong_tuyen_cua_no`.
  - `doi_dong_xe_la_bo_cap_cu_them_cap_moi`.
  - `validate`:
    - 0 dòng xe → 422;
    - dòng xe không có tải trọng → 422;
    - trùng dòng xe → 422;
    - trùng tải trọng trong một dòng xe → 422;
    - `driver_salary=0` → 422;
    - `depreciation=0` → 200;
    - `fuel=0.12` được lưu đúng.
  - `cong_ty_da_co_cong_thuc_tao_moi_bi_422`: lỗi có câu `Đã có công thức chi phí vận chuyển cho công ty!`.
  - `ma_sinh_TPVC_khong_doi_khi_sua`.
- [ ] **Bước 2:** Chạy test → FAIL. Viết code. Chạy lại → PASS. Chạy lại `DeliveryFormulaCatalogTest`.

### Task 7: BE Công thức VC khác (`tanphat_other_deliveries`)

**Files:**
- Create: `Entities/Vehicle/OtherDeliveryFormula.php`, `Services/Vehicle/OtherDeliveryFormulaService.php`, `Http/Controllers/V1/Vehicle/OtherDeliveryFormulaController.php`, `Http/Requests/Vehicle/OtherDeliveryFormulaRequest.php`, `Transformers/Vehicle/OtherDeliveryFormulaResource.php`.
- Modify:
  - `$vehicleCatalogs`: `'other-delivery-formulas' => ['OtherDeliveryFormulaController', 'cong_thuc_van_chuyen_khac']`
  - `CatalogHistoryService::TABLES`
  - `ExportColumnRegistry`
- Test: `Tests/Feature/OtherDeliveryFormulaCatalogTest.php`

**Interfaces:**
- Model không có `status`, giống Task 2: `isActive` → true, không khoá; `childrenCount()` → 0.
- Danh sách lấy **mọi công ty**.
- Ô chọn công ty dùng API công ty sẵn có; builder grep một màn đang dùng.

- [ ] **Bước 1: Viết test:**
  - `moi_cong_ty_mot_dong`: trùng `company_id` → 422.
  - `cho_phep_0_va_xang_giu_2_so_le`: `fuel=12.5` thì DB là `12.50`.
  - `xoa_cung`.
  - `khoa_tra_400_khong_500`.
  - `quyen_2_chieu`.
  - `loc_cong_ty_nguoi_sua`.
- [ ] **Bước 2:** Chạy test → FAIL. Viết code. Chạy lại → PASS.

### Task 8: FE Công thức VC + Công thức VC khác

**Files:**
- Create:
  - `pages/master-data/delivery-formulas/index.vue`, `create.vue`, `_id/edit.vue`, `_id/index.vue` (xem)
  - `pages/master-data/delivery-formulas/components/FormulaMatrix.vue`: ma trận dùng chung cho form và trang xem, prop `readonly`
  - `pages/master-data/other-delivery-formulas/index.vue`, `AddOtherDeliveryFormulaModal.vue`

**Quyết định UI** (spec §5.3, §5.4):
- Danh sách công thức: nút Thêm mới chỉ hiện khi `can_create`.
- Form là trang riêng, có `unsavedChangesMixin`, các nút nằm trong `V2Footer`. Lưu xong quay về danh sách.
- Ma trận:
  - cột = tải trọng, nhóm theo dòng xe;
  - "+ Thêm dòng xe", "+ Thêm tải trọng", nút ✕ trên từng cột;
  - ô chọn đã dùng thì không hiện lại;
  - ô xăng cho 2 chữ số lẻ;
  - lỗi hiện **dưới đúng ô** (vee-validate);
  - ma trận tràn ngang thì bọc `V2BaseTableScroll`.
- Trang xem:
  - ma trận `readonly` và bảng chi phí theo tuyến chỉ đọc;
  - tiêu đề `Chi tiết công thức vận chuyển: TPVC-xxxxx`;
  - nút ở footer khớp với danh sách.

- [ ] **Bước 1:** Dựng 2 màn. Chạy lệnh grep tự kiểm `V2Base` như Task 4, kết quả phải RỖNG.
- [ ] **Bước 2:** Kiểm bằng Playwright MCP, **xem ảnh**:
  - sửa công thức của công ty đang thao tác: thêm, bỏ, đổi dòng xe/tải trọng, lưu;
  - so DB khớp đúng kết quả test Task 6;
  - để trống ô bắt buộc thì mọi ô đỏ cùng lúc;
  - Công thức VC khác: thêm, sửa, xoá.

  Đóng browser.

---

## Đợt 3 — Giá bốc xếp

### Task 9: BE Giá bốc xếp (`arrange_goods`)

**Files:**
- Create: `Entities/Vehicle/ArrangeGood.php`, `Services/Vehicle/ArrangeGoodService.php`, `Http/Controllers/V1/Vehicle/ArrangeGoodController.php`, `Http/Requests/Vehicle/ArrangeGoodRequest.php`, `Transformers/Vehicle/ArrangeGoodResource.php`.
- Modify:
  - `$vehicleCatalogs`: `'arrange-goods' => ['ArrangeGoodController', 'danh_muc_gia_boc_xep']`
  - `CatalogHistoryService::TABLES`
  - `ExportColumnRegistry`
- Test: `Tests/Feature/ArrangeGoodCatalogTest.php`

**Interfaces:**
- `ArrangeGood::childrenCount()` đếm `warehouse_import_export_arrange_deliveries.arrange_type` và `product_import_export_arrange_deliveries.arrange_type`.
- Service:
  - `applyOwnFilters` ép `company_id = CurrentCompany::id()`;
  - **route model binding cũng lọc công ty**: ghi đè `resolveRouteBinding` trong model, trả 404 khi khác công ty.
- Request:
  - Tên trường lấy theo `ArrangeDeliveryRequest` của ERP; builder đọc lại tên cột thật.
  - `name` unique trong `company_id`, kể cả dòng khoá.
  - 2 cờ tick.
  - Giá tấn `gt:0` khi tick tấn; giá giờ `min:0` khi tick giờ.
  - Không tick cả hai → câu `Phải chọn ít nhất 1 loại tính giá`.
- Khi lưu:
  - bỏ tick loại nào thì giá loại đó = 0;
  - `weight = 1`;
  - `company_id = CurrentCompany::id()`;
  - sửa không đổi `status`.

- [ ] **Bước 1: Viết test:**
  - `danh_sach_chi_cong_ty_dang_thao_tac`.
  - `khong_sua_duoc_dong_cong_ty_khac` (Review Focus 4).
  - `trung_ten_trong_cong_ty_ke_ca_khoa_bi_422_khac_cong_ty_thi_duoc`.
  - `bo_tick_thi_gia_ve_0`.
  - `khong_tick_ca_hai_bi_422_cau_nghiep_vu`.
  - `sua_khong_tu_mo_khoa`: dòng khoá thì `PUT` bị chặn, status vẫn 0.
  - `da_phat_sinh_o_phieu_thi_khong_xoa_duoc`.
  - `loc_nguoi_sua_dung_cot_updated_by`.
  - `quyen_2_chieu`.
- [ ] **Bước 2:** Chạy test → FAIL. Viết code. Chạy lại → PASS.

### Task 10: FE Giá bốc xếp

**Files:** Create `pages/master-data/arrange-goods/index.vue`, `AddArrangeGoodModal.vue`.

- Popup tiêu đề "Thêm mới / Chỉnh sửa giá bốc xếp hàng hóa".
- 2 ô tick mặc định đều bật. Ô giá hiện/ẩn theo tick.
- Cột đơn giá ghép dạng `1,200,000 / 150,000`.
- Có cột và ô lọc Trạng thái. Có Khoá / Mở khoá. Dòng đã phát sinh thì ẩn Xoá.

- [ ] **Bước 1:** Dựng màn. Chạy lệnh grep tự kiểm `V2Base`.
- [ ] **Bước 2:** Kiểm bằng Playwright MCP, **xem ảnh**, đủ các thao tác như Task 4. Đóng browser.

---

## Đợt 4 — Kiểm chứng tổng, dừng chờ user

### Task 11: Kiểm chứng + danh sách vai trò cần cấp quyền

- [ ] **Bước 1:** Chạy toàn bộ test mới và `VehicleCatalog2cTest` → PASS hết.
  - `php artisan test --filter='TransportCatalogPermissionTest|DeliveryStartPointCatalogTest|RoadCatalogTest|DeliveryFormula|OtherDeliveryFormulaCatalogTest|ArrangeGoodCatalogTest|VehicleCatalog2cTest'`
- [ ] **Bước 2:** Đo lại số dòng 8 bảng (spec §3), so với mốc của Task 1. Chênh lệch nào cũng phải giải thích được bằng thao tác kiểm thử, không có bản ghi rác.
- [ ] **Bước 3:** Mở lại các màn **đọc** ở spec §10 mục 5, cả HRM lẫn ERP, dữ liệu phải như cũ. Ở ERP thêm/sửa thử 1 tuyến và 1 giá bốc xếp, rồi thấy chúng ở màn HRM. Tạo nhanh tuyến ở Mẫu báo giá VC vẫn chạy.
- [ ] **Bước 4:** Lập SQL liệt kê vai trò đang giữ 3 mã ERP (`warehouse.tuyen_duong.manage`, `warehouse.chi_phi_van_chuyen.manage`, `warehouse.boc_xep.manage`) theo `role_has_permissions` + `company_id`, kèm đề xuất mã HRM tương ứng. **Dán SQL trong chat** cho user chạy prod.
- [ ] **Bước 5:** Chạy hai lệnh tự kiểm định dạng số trong CLAUDE.md, kết quả phải RỖNG với các file mới.
- [ ] **Bước 6:** Gọi `superpowers:requesting-code-review` cho cả nhánh, sửa những lỗi có thật.
- [ ] **Bước 7:** Cập nhật checkpoint và STATUS, rồi **báo user và DỪNG**. Không commit/push cho tới khi user bảo đẩy.

---

### Checkpoint — 2026-12-09
Vừa hoàn thành: Task 1–11 xong hết (subagent, review từng task + review toàn nhánh + 1 đợt sửa). 83 test mới PASS; số dòng 8 bảng local khớp mốc; form Tạo mới Công thức VC đã kiểm ở cty 9 (quyền tạm đã gỡ). Code trong worktree `hrm-api/.worktrees/van-chuyen` + `hrm-client/.worktrees/van-chuyen`, nhánh `feat/chuyen-danh-muc-van-chuyen`, CHƯA commit.
Đang làm dở: —
Bổ sung sau bàn giao (09/12): bỏ gọi API trùng ở popup Tuyến đường + Công thức VC khác; migration `2026_12_09_000001_add_road_id_index_to_road_reference_tables` (index `road_id` cho 2 bảng lớn, user chốt; KHÔNG làm import Tuyến đường).
Bước tiếp theo: user xem lại → bảo đẩy thì commit/push; lên prod chạy `php artisan migrate`; lên prod chạy `permission:catalog-sync` + cấp 10 mã mới cho vai trò đang giữ 3 mã ERP (SQL đã gửi trong chat).
Blocked:
