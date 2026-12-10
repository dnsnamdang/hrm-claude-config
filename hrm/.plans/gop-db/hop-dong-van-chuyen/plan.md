# Port "Hợp đồng vận chuyển" (DeliveryContract) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Port màn ERP "Hợp đồng vận chuyển" (model `DeliveryContract`, Module Transport) sang HRM — mắt cuối của chuỗi Báo giá VC → THGVC → BGHLVC → **Hợp đồng vận chuyển** — làm trọn: danh sách của-tôi + tất-cả (lọc theo công ty), tạo HĐ header-only từ BGHLVC, phụ lục có ma trận xe/tải/tuyến + import Excel, gửi duyệt → duyệt sinh bảng giá Final + closeContract + thông báo, cập nhật kho, xuất Excel, in popup, quyền mới 3 mức Xem + dùng lại "Duyệt giá vận chuyển"; chống crash khi HĐ rỗng chi tiết.

**Architecture:** Bám **ERP 1:1 về hành vi**, bám **sibling HRM THGVC (`DeliveryCostSummary`) + convention HRM về hình thức**. Backend: 1 Entity `DeliveryContract` (+5 entity con) extends `BaseModel`, 1 Service CORE `DeliveryContractService`, 1 Controller V1, các FormRequest chỉ `rules()`, 2 Transformer. Frontend: thư mục mới `pages/transport/delivery-contracts/` theo khuôn `delivery-cost-summaries/`. In qua popup (BE trả HTML từ ReportTemplate ERP). Tất cả 6 bảng `delivery_contract*` **đã tồn tại** trong `erp_hrm_check` với `created_by`/`updated_by` → **không có migration**.

**Tech Stack:** hrm-api = Laravel 8 / PHP 7.4 / guard `api` / nwidart modules / spatie permission ^5.4 / JWT (LOCAL, không deploy). hrm-client = Nuxt 2.14 / Vue 2 / Node 14.21.3 / V2Base / Bootstrap-Vue 2.15. DB gộp `erp_hrm_check` (127.0.0.1, root). Nhánh `develop` (gop_db). Verify = `php -l` + smoke runtime (tinker/curl `:8000` JWT) cho BE; grep self-check + Playwright (`127.0.0.1:3000`) cho FE — **KHÔNG phpunit** (THGVC đã chạy đúng khuôn này).

**Spec:**
- Design: `HRM/.plans/gop-db/hop-dong-van-chuyen/design.md` (rulings A–G, mô hình trạng thái, ánh xạ bảng, 11 bẫy).
- Khảo sát ERP: `<scratchpad>/erp-delivery-contract-survey.md` (11 mục — signatures/line refs của ERP nguồn).
- ERP nguồn (READ ONLY, bám hành vi): `ERP/TanPhatDev` — grep `DeliveryContract`, `DeliveryContractController`, `closeContract`, `syncDetails`, `quotationImport`.
- Sibling HRM (bám hình thức + pattern): `hrm-api/Modules/Transport/{Entities,Services,Http,Transformers,Exports}/DeliveryCostSummary*` + `hrm-client/pages/transport/delivery-cost-summaries/`.

## Global Constraints

Mọi task ngầm bao gồm — sao chép nguyên văn từ design + CLAUDE.md:

- Nhánh `develop`/gop_db, DB gộp `erp_hrm_check`, hrm-api **LOCAL**. **KHÔNG commit/push** trừ khi user yêu cầu trực tiếp.
- 6 bảng `delivery_contract*` **đã có** → GHI THẲNG, KHÔNG tạo bảng/cột mới. **KHÔNG thêm** `company_id`/`department_id`/`part_id` vào `delivery_contracts` (xem Ruling R1).
- **Bỏ dùng** cột di sản `delivery_cost_summary_id` / `delivery_cost_summary_quotation_id` (không ghi, không đọc).
- Entity `DeliveryContract` + 5 con **extends `BaseModel`** (tự gán `created_by`/`updated_by` = `auth()->id()` = `employees.id`, KHÔNG `auth()->user()->info->id`).
- Quyền guard `api`, khai qua seeder `$this->perm([...])` (KHÔNG `id`/`guard_name`), `type` = phân hệ **Vận chuyển** (tra `subsystems.js`). **KHÔNG dùng lại quyền ERP web.** **Duyệt = dùng lại quyền có sẵn `"Duyệt giá vận chuyển"`** (hằng `DeliveryCostSummary::PERM_APPROVE`). BE re-check `isCurrentEmployeeHasPermission`. Cờ FE fail-closed (CẤM `=true`).
- FormRequest mới = **chỉ `rules()`**, KHÔNG `messages()`. Rethrow `ValidationException` (KHÔNG catch nuốt). ERP `catch(Exception)` thiếu `\` → HRM dùng `\Exception`/`\Throwable`.
- `supplier_id` trỏ bảng **`customers`** (model `Supplier` = customers + is_supplier) → validate `exists:customers,id`. KHÔNG query bảng `suppliers`.
- File đính kèm qua bảng **`files`** chung (`table='delivery_contracts'` + `table_id`), KHÔNG cột `attachments` chuỗi, KHÔNG unlink local.
- Khóa/sai trạng thái chặn ở **BE** (423/422), FE ẩn nút (v-if). Endpoint FormRequest → guard khóa ở route middleware (khuôn `CheckCustomerNotLocked`).
- FE chỉ **V2Base\*** (grep thô phải RỖNG). Select-in-modal → `V2BaseSelectInModal`. Nút nhóm `mr-2 mb-2` (cuối `mb-2`). Nút không dùng được → ẩn `v-if`. Bảng tràn → `V2BaseTableScroll`. Footer → `V2Footer` + `#custom-actions`. Badge màu+chữ từ BE.
- **Số quốc tế `1,234,567.89`** mọi nơi (bảng/form/in/Excel; CẤM `toLocaleString('vi-VN')` cho SỐ — ngoại lệ duy nhất = luồng ĐỌC file import). Ngày `dd/mm/yyyy`. Ô số Excel = số thô + data-format.
- Sau thao tác → `markFormSaved()` + `$router.push` về danh sách. Tiêu đề chi tiết **`Chi tiết hợp đồng vận chuyển: <mã>`**. Hành động chi tiết **KHỚP** danh sách.
- Thông báo template `[PREFIX] {Nhóm hành động}: {Tên đối tượng}. {Ghi chú}` + deep-link ID (skill `notification-convention`).
- `.text-muted` là ĐỎ → dùng `#6b7280`. Đỏ chỉ cho lỗi validate. KHÔNG tự sửa input user.
- Hiệu năng: eager-load chống N+1, phân trang, ≤5 API/màn, export >2s chia `export-rows`.
- `.plans`/docs LUÔN ở path gốc project `HRM/.plans/...`, KHÔNG trong repo hrm-api/hrm-client, KHÔNG ở workspace root.

## Rulings (chốt trước thi công — adjudicate các xung đột design ↔ sibling)

- **R1 — Scope KHÔNG dùng cột `company_id` trên bản ghi; lọc theo công ty của NGƯỜI TẠO (y THGVC).** Design §4/§8-bẫy-8 nói "thêm `company_id` nếu thiếu + lọc". Nhưng sibling `DeliveryCostSummary` **không có** cột org nào và lọc qua `employeeIdsSubquery('company_id', X)` join `employee_infos` trên `created_by`; Task-8 THGVC đã chốt dứt điểm "chứng từ không có công ty riêng → ngữ cảnh công ty CHÍNH LÀ công ty người tạo → không có rủi ro xem/in chéo công ty". Mirror chính xác pattern đó. **Chi phí nếu sai:** phải thêm migration cột + backfill sau — nhưng rủi ro thấp vì đây là precedent đã QA của THGVC.
- **R2 — Letterhead/logo in = công ty NGƯỜI TẠO** (hệ quả R1; `delivery_contracts` không có `company_id`). Cột snapshot `company_account_*`/`company_bank_*` là số tài khoản ngân hàng trên thân HĐ, KHÔNG phải nguồn letterhead. **Chi phí nếu sai:** một dòng đổi nguồn HEADER.
- **R3 — `checkCloseContract` (logic chết tham chiếu cột di sản) KHÔNG port.** Chỉ port `closeContract` viết lại theo `supplier_id` + trùng kho (Ruling D). **Chi phí nếu sai:** không, logic chết.
- **R4 — Verify = smoke runtime, KHÔNG phpunit.** Repo Laravel legacy, THGVC 16 task đều verify bằng `php -l` + tinker/curl + Playwright. Mỗi bước "test" dưới đây là lệnh runtime với output kỳ vọng cụ thể. **Chi phí nếu sai:** không — khớp cách repo thực chạy.

## Review Focus

Năm lớp input/hành vi spec ngụ ý mà dễ cắn người dùng nhất — mỗi dòng đã gắn test vào task sở hữu code:

1. **HĐ rỗng chi tiết (header-only) đem In/Xuất/đọc `details_table`** → phải trả bảng/mảng rỗng an toàn, KHÔNG 500. (ERP `getDetailsTableAttribute` crash khi không có details.) → **Task 2** (accessor) + **Task 8** (export/print) có bước verify HĐ status=3 chưa phụ lục.
2. **Lọc chéo công ty** → người cty A KHÔNG được thấy/in HĐ cty B ở danh sách "tất cả"; super-admin/quyền tổng cty thấy hết; quyền thiếu → tập rỗng (fail-closed). → **Task 4** (`scoped()`), verify bằng tài khoản thường 2 công ty.
3. **Import Excel lệch khung** → file phụ lục sai thứ tự xe/tải/tuyến hoặc mã không khớp HĐ gốc → ném exception, KHÔNG ghi lệch. → **Task 5** (`importExcel`), verify file hợp lệ + file lệch.
4. **ApproveRequest nuốt id các tầng** → modal Duyệt mang id dòng (payload.id/road.id/road_id/km) mà `validated()` strip mất → 500 "Undefined index: id" (bẫy đã trả giá THGVC Task 14). → **Task 9** (`ApproveRequest` khai đủ id các tầng), verify approve happy-path đọc được id.
5. **closeContract đóng nhầm / sót** → duyệt/đổi kho 1 NCC trùng kho phải đóng (status=4) đúng các HĐ cũ cùng NCC+trùng kho, KHÔNG đụng HĐ khác NCC/khác kho/đã hủy. → **Task 6**+**Task 7**, verify 3 HĐ (trùng / khác NCC / khác kho).

---

### Task 1: Entities + quan hệ + hằng + mã tự sinh + scope helper

**Files:**
- Create: `Modules/Transport/Entities/DeliveryContract/DeliveryContract.php`
- Create: `Modules/Transport/Entities/DeliveryContract/DeliveryContractVehicle.php`
- Create: `Modules/Transport/Entities/DeliveryContract/DeliveryContractVehiclePayload.php`
- Create: `Modules/Transport/Entities/DeliveryContract/DeliveryContractVehiclePayloadRoad.php`
- Create: `Modules/Transport/Entities/DeliveryContract/FinalDeliveryContractVehiclePayloadRoad.php`
- Create: `Modules/Transport/Entities/DeliveryContract/DeliveryContractHasWarehouse.php`
- Reference: `Modules/Transport/Entities/DeliveryCostSummary/DeliveryCostSummary.php` (pattern 1:1) + ERP `app/DeliveryContract.php` (hành vi).

**Interfaces:**
- Produces: `DeliveryContract` extends `BaseModel`, `$table='delivery_contracts'`.
  - Hằng: `const DA_HUY=0; DA_DUYET=1; CHO_DUYET=2; DANG_TAO=3; DONG=4;` và `const HOP_DONG=1; PHU_LUC=2;`.
  - Hằng quyền: `const PERM_APPROVE='Duyệt giá vận chuyển'; PERM_VIEW_ALL='Xem hợp đồng vận chuyển theo tổng công ty'; PERM_VIEW_COMPANY='Xem hợp đồng vận chuyển theo công ty'; PERM_VIEW_DEPARTMENT='Xem hợp đồng vận chuyển theo phòng ban'; PERM_CREATE/PERM_EDIT/PERM_DELETE/PERM_ANNEX/PERM_UPDATE_WAREHOUSE/PERM_PRINT/PERM_EXPORT/PERM_IMPORT` (giá trị khớp seeder Task 3).
  - Quan hệ: `supplier()` (`belongsTo(Supplier::class,'supplier_id')`), `approver()`, `employee_create()`, `warehouses()` (`belongsToMany` qua `delivery_contract_has_warehouses`), `vehicles()` (`hasMany(DeliveryContractVehicle,'parent_id')`), `roads()` (`hasMany(DeliveryContractVehiclePayloadRoad,'delivery_contract_id')`), `payloads()`, `finalRoads()` (`hasMany(FinalDeliveryContractVehiclePayloadRoad,'delivery_contract_id')`), `parent_contract()` (`belongsTo(self,'parent_contract_id')`), `annexes()` (`hasMany(self,'parent_contract_id')`), `files()` = `hasMany(File::class,'table_id','id')->where('table','delivery_contracts')`, `priceListValid()` (`belongsTo(\Modules\Finance\Entities\Delivery\PriceListValidDelivery::class,'price_list_valid_id')`).
  - `getNextCode()`: HĐ (type=1) → `'HĐVC-'.generateCode(5,$this->id)`; phụ lục (type=2) → `'<mã HĐ gốc>:PL-'.generateCode(2, <số thứ tự phụ lục>)`. Port đúng công thức ERP.
  - Accessor `warehouses_name` (ghép tên kho).
  - Scope helper tĩnh (copy từ `DeliveryCostSummary`): `currentUserIsSuperAdmin()` (join `employee_has_roles`+`roles` LOWER(name)='super admin'), `employeeIdsSubquery($column,$value)` (employees join employee_infos where employee_infos.$column=$value).
- 5 entity con extends `Model` (bảng con không `created_by` — nhưng kiểm: nếu có thì dùng BaseModel). `$fillable` theo cột thật (Task survey §DB). `FinalDeliveryContractVehiclePayloadRoad` KHÔNG có `parent_id`.

- [ ] **Step 1: Đọc pattern** `DeliveryCostSummary.php` (toàn bộ) + ERP `app/DeliveryContract.php` (hằng magic-number, quan hệ, `generateCode`) + `scratchpad/erp-delivery-contract-survey.md` §DB (cột mỗi bảng).
- [ ] **Step 2: Viết 6 entity** theo Interfaces. Ánh xạ quan hệ/cột đúng cột thật đã verify trong `erp_hrm_check` (survey §DB). Hằng status/type/quyền khai rõ (ERP dùng magic number — HRM khai hằng).
- [ ] **Step 3: `php -l`** cả 6 file → "No syntax errors".
- [ ] **Step 4: Smoke tinker** — Expected:
  ```
  php artisan tinker --execute="
    \$c = \Modules\Transport\Entities\DeliveryContract\DeliveryContract::with(['supplier','warehouses','vehicles','files','priceListValid'])->first();
    echo \$c ? ('OK id='.\$c->id.' code='.\$c->code.' sup='.optional(\$c->supplier)->id) : 'no rows';
  "
  ```
  Expected: in ra `OK id=...` (quan hệ load không lỗi) HOẶC `no rows` (bảng trống — vẫn PASS vì eager-load không ném). Lỗi quan hệ/cột → FAIL.
- [ ] **Step 5: Verify hằng + mã** — tinker: `DeliveryContract::CHO_DUYET` = 2, `DeliveryContract::PHU_LUC` = 2, `DeliveryContract::PERM_APPROVE` = `'Duyệt giá vận chuyển'`. (Không commit — xem Global Constraints.)

---

### Task 2: `syncDetails` + builder bảng giá Final + accessor `details_table` (chống crash)

**Files:**
- Modify: `Modules/Transport/Entities/DeliveryContract/DeliveryContract.php` (thêm `syncDetails`, `getDetailsTableAttribute`, `buildFinalRows`).
- Reference: ERP `app/DeliveryContract.php` (`syncDetails` ~:124-135, `getDetailsTableAttribute` ~:230-280, Final snapshot ~:347-384).

**Interfaces:**
- Produces:
  - `syncDetails(array $vehicles, array $roads): void` — port y ERP: xóa `vehicles`/`payloads`/`roads` cũ của HĐ → tạo lại 4 tầng (contract→vehicle(vehicle_category_id)→payload(vehicle_payload_id,extra_price)→road(road_id,km,cost)), denormalize vehicle_category_id/vehicle_payload_id xuống road; **roads dùng chung mảng theo index** (bám ERP). Trong transaction.
  - `getDetailsTableAttribute(): array` — dựng ma trận hiển thị; **nếu HĐ không có vehicles/payloads/roads → trả `[]`** (ERP crash ở đây → đây là adaptation chống crash, Review Focus #1).
  - `buildFinalRows(): array` — tạo bản ghi `final_delivery_contract_vehicle_payload_roads` từ roads+payload (road_id, km, cost, vehicle_category_id, vehicle_payload_id, extra_price). Dùng ở Task 6 (approve) + Task 5 (annex ghi đè Final HĐ gốc theo khóa road_id+vehicle_category_id+vehicle_payload_id).

- [ ] **Step 1:** Đọc 3 đoạn ERP nêu trên + survey §(ma trận/Final). Ghi rõ thứ tự tầng + cách roads chia theo index.
- [ ] **Step 2:** Viết `syncDetails` + `buildFinalRows` bám ERP 1:1. Viết `getDetailsTableAttribute` thêm guard rỗng (đầu hàm: `if (!$this->relationLoaded('vehicles')) $this->load('vehicles.payloads.roads'); if ($this->vehicles->isEmpty()) return [];`).
- [ ] **Step 3: `php -l`** → clean.
- [ ] **Step 4: Verify chống crash (Review Focus #1)** — tinker trên 1 HĐ status=3 chưa có phụ lục:
  ```
  \$c = DeliveryContract::where('type',1)->doesntHave('vehicles')->first() ?? DeliveryContract::first();
  echo json_encode(\$c->details_table); // kỳ vọng: [] — KHÔNG ném TypeError/Undefined
  ```
  Expected: `[]`, không exception.
- [ ] **Step 5: Verify syncDetails** — tinker: tạo HĐ nháp tạm, gọi `syncDetails` với 1 xe/1 tải/2 tuyến → đếm `roads()->count()`=2, `payloads()->count()`=1, `vehicles()->count()`=1; rồi `delete()` dọn. Expected khớp số. (Không commit.)

---

### Task 3: Permission seeder — bộ quyền "Hợp đồng vận chuyển" (guard api)

**Files:**
- Modify: `Modules/Timesheet/Database/Seeders/PermissionsTableSeeder.php` (thêm các dòng `$this->perm([...])` nhóm "Hợp đồng vận chuyển", `type` = số phân hệ Vận chuyển — tra đầu seeder / `subsystems.js`, giống 4 quyền THGVC).
- Reference: skill `permission-seeder`; 4 dòng quyền THGVC trong cùng file (nhóm "Tổng hợp giá vận chuyển đề xuất").

**Interfaces:**
- Produces 11 quyền MỚI (guard api), `group='Hợp đồng vận chuyển'`, `type=<Vận chuyển>`:
  - `Xem hợp đồng vận chuyển theo tổng công ty`
  - `Xem hợp đồng vận chuyển theo công ty`
  - `Xem hợp đồng vận chuyển theo phòng ban`
  - `Thêm hợp đồng vận chuyển`
  - `Sửa hợp đồng vận chuyển`
  - `Xóa hợp đồng vận chuyển`
  - `Lập phụ lục hợp đồng vận chuyển`
  - `Cập nhật kho hợp đồng vận chuyển`
  - `In hợp đồng vận chuyển`
  - `Xuất Excel hợp đồng vận chuyển`
  - `Import hợp đồng vận chuyển`
  - **Duyệt: KHÔNG tạo mới** — dùng lại `"Duyệt giá vận chuyển"` (đã có từ THGVC).
- Giá trị tên khớp hằng `PERM_*` ở Task 1.

- [ ] **Step 1:** Mở seeder, tìm block 4 quyền THGVC để lấy đúng số `type` phân hệ Vận chuyển.
- [ ] **Step 2:** Thêm 11 dòng `$this->perm([...])` (KHÔNG `id`/`guard_name`), đặt cạnh block Vận chuyển, đúng thứ tự hiển thị (3 Xem → Thêm/Sửa/Xóa → Phụ lục → Cập nhật kho → In/Xuất/Import).
- [ ] **Step 3: Dry-run** — `php artisan permission:sync --dry-run` → Expected: "thêm 11" quyền mới, KHÔNG lỗi khai báo, KHÔNG đụng `"Duyệt giá vận chuyển"`.
- [ ] **Step 4: Áp** — `php artisan permission:sync` → ghi DB local. Verify: `Permission::where('guard_name','api')->where('name','Thêm hợp đồng vận chuyển')->exists()` = true. (Không commit.)

---

### Task 4: Service — `scoped()` + `createFromPriceList` / `store` / `update` (HĐ header-only)

**Files:**
- Create: `Modules/Transport/Services/DeliveryContract/DeliveryContractService.php`
- Reference: `Modules/Transport/Services/DeliveryCostSummary/DeliveryCostSummaryService.php` (`scoped`/`employeeIdsSubquery` pattern) + ERP `DeliveryContractController@store/@update/@create` + `PriceListValidDelivery` entity (nguồn snapshot).

**Interfaces:**
- Produces (public):
  - `searchByFilter(Request $r)` → paginate, gọi `scoped()`.
  - `scoped(Request $r, string $alias)` — lọc 3 mức quyền + công ty NGƯỜI TẠO (R1): copy khuôn THGVC `whereIn("$alias.created_by", employeeIdsSubquery('company_id'|'department_id', ...))`; `PERM_VIEW_ALL`/super-admin → không bó; thiếu quyền → `whereRaw('1=0')` (fail-closed); ô lọc `company_id` chỉ áp khi xem-mọi-công-ty, trả `meta.is_all_company`. Phiếu đã duyệt/từ chối người xem vẫn thấy (scope theo quyền, không chỉ "của tôi").
  - `getFormOptions()` — dropdown BGHLVC khả dụng (chưa gắn HĐ / theo công ty người tạo), NCC, tài khoản công ty, nơi cấp CMT...
  - `store(array $data)` — tạo HĐ (type=1): validate đã ở FormRequest; set snapshot từ BGHLVC (`price_list_valid_id` bắt buộc) + nhánh cá nhân/tổ chức; **KHÔNG `syncDetails`, KHÔNG gán kho** (header-only, Ruling B1); status = 3 (nháp) hoặc 2 (gửi ngay) theo cờ `is_send`; `created_by`/`updated_by` auto (BaseModel); gọi `getNextCode()` sau khi có id; đồng bộ `files`.
  - `update(int $id, array $data)` — chỉ khi `canEdit` (status=3 + chính chủ); header-only; BGHLVC disable (không đổi nguồn).
- Consumes: Task 1 entity + hằng; Task 2 chưa dùng ở đây (header-only).

- [ ] **Step 1:** Đọc `scoped()` + `employeeIdsSubquery` của THGVC service; đọc ERP store/update/create (nguồn `price_list_valid_id`, cột snapshot cá nhân/tổ chức) + survey §(store/update header-only, cột snapshot chốt cứng).
- [ ] **Step 2:** Viết service: `scoped` (R1), `getFormOptions`, `store`, `update`. `catch(\Throwable)` + rethrow `ValidationException`. Transaction cho store/update+files.
- [ ] **Step 3: `php -l`** → clean.
- [ ] **Step 4: Verify scope (Review Focus #2)** — tinker giả 2 user thường ở 2 công ty (`Auth::guard('api')->setUser(...)`): user cty A gọi `searchByFilter` → chỉ ra HĐ của employee cty A; user không quyền Xem → tập rỗng; super-admin → ra hết. Expected khớp.
- [ ] **Step 5: Verify store header-only** — tinker: gọi `store` với 1 `price_list_valid_id` hợp lệ → HĐ mới `type=1`, `status` đúng, `vehicles()->count()=0`, `warehouses()->count()=0`, snapshot NCC/tài khoản set đủ, `code` dạng `HĐVC-00001`. Dọn bản ghi test. (Không commit.)

---

### Task 5: Service — `annexStore` / `annexUpdate` (ma trận) + `importExcel` (khớp id/mã)

**Files:**
- Modify: `Modules/Transport/Services/DeliveryContract/DeliveryContractService.php`
- Create: `Modules/Transport/Http/Requests/DeliveryContract/ImportRequest.php` (chỉ `rules()`)
- Reference: ERP `DeliveryContractController@annexStore/@annexUpdate/@quotationImport/@checkQuotationImport`; skill `import-excel`; Task 2 `syncDetails`/`buildFinalRows`.

**Interfaces:**
- Produces:
  - `annexStore(array $data)` — tạo phụ lục (type=2, `parent_contract_id`): validate đầy đủ ma trận; copy snapshot từ HĐ gốc; **kho = kho HĐ gốc**; gọi `syncDetails` thật (Task 2); status=3/2; `getNextCode()` → `<mã gốc>:PL-NN`.
  - `annexUpdate(int $id, array $data)` — chỉ `canAnnexEdit` (status=3 + chính chủ); `syncDetails` lại.
  - `importExcel(int $contractId, UploadedFile $file): array` — parse ma trận cho phụ lục; **khớp theo id/mã** loại xe/trọng tải/tuyến (Ruling F) — fallback theo tên như ERP nếu file không có mã; **lệch khung/mã không khớp HĐ gốc → ném `\Exception`/ImportException, KHÔNG ghi** (Review Focus #3); limit 150 tuyến; trả mảng vehicles/roads để FE nạp vào form (KHÔNG tự lưu — lưu khi submit annex). Luồng đọc file = ngoại lệ số vi-VN (được phép đọc số kiểu VN từ Excel).
  - `getDataForAnnex(int $parentId)` — trả khung ma trận + Final hiện có của HĐ gốc để dựng form phụ lục.

- [ ] **Step 1:** Đọc ERP annexStore/annexUpdate/quotationImport (cách khớp tên fuzzy + limit 150 + wipe-recreate) + survey §Import. Ghi rõ khung cột Excel.
- [ ] **Step 2:** Viết 4 method. `importExcel` đổi khớp fuzzy-tên → **khớp id/mã trước, fallback tên**; mọi lệch → ném exception trước khi ghi.
- [ ] **Step 3: `php -l`** cả service + ImportRequest → clean.
- [ ] **Step 4: Verify annex** — tinker: tạo HĐ gốc (Task 4) → `annexStore` với ma trận 1 xe/1 tải/2 tuyến → phụ lục `type=2`, `parent_contract_id` đúng, kho = kho gốc, `roads()->count()=2`. Dọn.
- [ ] **Step 5: Verify import (Review Focus #3)** — tinker/curl: (a) file đúng khung mã khớp HĐ gốc → trả mảng đúng số tuyến; (b) file lệch thứ tự / mã không thuộc HĐ gốc → ném exception, KHÔNG có bản ghi road nào được tạo. Expected cả 2.

---

### Task 6: Service — `send` + `approve` (Final* + closeContract + notify) + từ chối

**Files:**
- Modify: `Modules/Transport/Services/DeliveryContract/DeliveryContractService.php`
- Reference: ERP `DeliveryContractController@send/@approve` + `DeliveryContract::closeContract` (~:405-446) + Final snapshot; skill `notification-convention`; THGVC service `approve`/notify pattern.

**Interfaces:**
- Produces:
  - `send(int $id)` — `canEdit`/chính chủ + status=3 → status=2; notify người có `PERM_APPROVE` theo công ty người tạo (deep-link ID). Template `[PREFIX] Gửi duyệt: <mã HĐ>. ...`.
  - `approve(int $id, array $data)` — **duyệt (action→1):** set `approver_id`/`approved_time`; sinh `final_delivery_contract_vehicle_payload_roads` qua `buildFinalRows` (Task 2); nếu là **phụ lục** → ghi đè/bổ sung Final của HĐ gốc theo khóa (road_id+vehicle_category_id+vehicle_payload_id) + cập nhật `final_min_extra_km` (Ruling E); gọi `closeContract`; status=1; notify người tạo `[PREFIX] Duyệt: <mã>`. **Từ chối (action→3):** bắt buộc `approver_comment` → status=3 + notify `[PREFIX] Từ chối: <mã>. <comment>`.
  - `closeContract(DeliveryContract $c)` — (Ruling D, R3) đóng (status=4) các HĐ khác **cùng `supplier_id`** + **trùng ít nhất 1 kho** (qua `delivery_contract_has_warehouses`), loại trừ chính nó + HĐ đã hủy (status=0). KHÔNG điều kiện loại xe (ERP đã comment). KHÔNG dùng `checkCloseContract` chết.
- Consumes: Task 2 `buildFinalRows`; Task 1 quan hệ warehouses/annexes.

- [ ] **Step 1:** Đọc ERP send/approve + `closeContract` + cơ chế Final (approve status=1 mới snapshot; phụ lục merge Final gốc). Ghi rõ điều kiện closeContract.
- [ ] **Step 2:** Viết `send`/`approve`/`closeContract`. Transaction. Rethrow ValidationException. Notify đúng template + deep-link.
- [ ] **Step 3: `php -l`** → clean.
- [ ] **Step 4: Verify approve + Final** — tinker: 1 phụ lục status=2 → `approve(action=1)` → status=1, `approver_id` set, `final_delivery_contract_vehicle_payload_roads` của HĐ gốc có dòng tương ứng; `approve(action=3)` thiếu comment → ném ValidationException. Expected.
- [ ] **Step 5: Verify closeContract (Review Focus #5)** — tinker: dựng 3 HĐ cùng kho K: HĐ1 cùng NCC (đã duyệt), HĐ2 khác NCC, HĐ3 cùng NCC khác kho. Duyệt 1 HĐ mới cùng NCC+kho K → chỉ HĐ1 → status=4; HĐ2/HĐ3 giữ nguyên. Dọn. Expected.

---

### Task 7: Service — `updateWarehouse` + `destroy` + accessor cờ hành động

**Files:**
- Modify: `Modules/Transport/Services/DeliveryContract/DeliveryContractService.php`
- Modify: `Modules/Transport/Entities/DeliveryContract/DeliveryContract.php` (method cờ `canEdit/canAnnex/canAnnexEdit/canUpdateWarehouse/canDelete/canApprove`).
- Reference: ERP `@updateWarehouse` (`canUpdateWarehouse` = type HOP_DONG + chính chủ + status=1) + `@delete` + các `can*` ERP.

**Interfaces:**
- Produces (entity methods, bám ERP + Global gate):
  - `canEdit()` = chính chủ && type=HOP_DONG && status=DANG_TAO.
  - `canAnnex()` = quyền `PERM_ANNEX` && type=HOP_DONG && status=DA_DUYET (lập phụ lục từ HĐ đã duyệt — xác nhận theo ERP).
  - `canAnnexEdit()` = chính chủ && type=PHU_LUC && status=DANG_TAO.
  - `canUpdateWarehouse()` = quyền `PERM_UPDATE_WAREHOUSE` && type=HOP_DONG && chính chủ && status=DA_DUYET.
  - `canDelete()` = chính chủ && status=DANG_TAO.
  - `canApprove()` = `isCurrentEmployeeHasPermission(PERM_APPROVE)` && status=CHO_DUYET. **KHÔNG check cùng công ty** (bẫy 11 — giữ hành vi ERP).
- Service:
  - `updateWarehouse(int $id, array $warehouseIds)` — `canUpdateWarehouse` → sync `delivery_contract_has_warehouses` → gọi `closeContract` (Task 6). 423/422 nếu sai trạng thái.
  - `destroy(int $id)` — `canDelete` → status=0 (KHÔNG xóa cứng, bám ERP). 423 nếu không đủ điều kiện.

- [ ] **Step 1:** Đọc các `can*` ERP + `updateWarehouse`/`delete`. Đối chiếu điều kiện status chính xác (survey §can*).
- [ ] **Step 2:** Viết cờ trên entity + `updateWarehouse`/`destroy` trên service. Cờ gate bằng `isCurrentEmployeeHasPermission` (fail-closed).
- [ ] **Step 3: `php -l`** → clean.
- [ ] **Step 4: Verify** — tinker: HĐ đã duyệt chính chủ → `canUpdateWarehouse()`=true, `updateWarehouse` đổi kho + closeContract chạy; HĐ status=1 gọi `destroy` → ném/không đổi (chỉ status=3 mới hủy); HĐ status=3 chính chủ `destroy` → status=0. Expected.
- [ ] **Step 5: Verify canApprove không bó công ty** — tinker: user có `PERM_APPROVE` khác công ty người tạo, HĐ status=2 → `canApprove()`=true. Expected (bám ERP). (Không commit.)

---

### Task 8: Service — `exportRows` + `printData` + `printListData` (chống crash rỗng)

**Files:**
- Modify: `Modules/Transport/Services/DeliveryContract/DeliveryContractService.php`
- Create: `Modules/Transport/Exports/DeliveryContract/DeliveryContractExcel.php` + blade `Resources/views/exports/delivery_contract.blade.php`
- Reference: THGVC `DeliveryCostSummaryExcel` + export blade (pattern số thô + data-format); ERP mẫu in `report_templates` `HOP_DONG_VAN_CHUYEN`/`..._TO_CHUC`/`PHU_LUC_...`/`BANG_KE_GIA_CUOC_VAN_CHUYEN`; skill `print-page` §8 (popup) + `export-excel`.

**Interfaces:**
- Produces:
  - `exportRows(Request $r)` — xuất Excel danh sách theo `scoped()`; chia `export-rows` nếu >2s; số thô + data-format; **HĐ rỗng chi tiết → ô chi tiết trống an toàn** (Review Focus #1).
  - `printData(int $id): array` — trả `{ data: { template: '<html>' } }` dựng từ ReportTemplate theo `supplier->type` (cá nhân `HOP_DONG_VAN_CHUYEN` / tổ chức `..._TO_CHUC`; phụ lục `PHU_LUC_...`); letterhead theo công ty NGƯỜI TẠO (R2); **HĐ rỗng chi tiết → bảng giá rỗng, KHÔNG 500**.
  - `printListData(Request $r): array` — bản in bảng kê `BANG_KE_GIA_CUOC_VAN_CHUYEN` theo scope. Số `1,234,567.89`.
- Consumes: Task 2 `details_table` (đã guard rỗng).

- [ ] **Step 1:** Đọc THGVC Excel/blade + ERP mẫu in + survey §(print/export, crash khi rỗng). Xác định cột bảng kê.
- [ ] **Step 2:** Viết `exportRows`+Excel/blade + `printData`/`printListData`. Mọi đường đọc chi tiết dùng accessor đã guard; thêm guard rỗng tại điểm dựng HTML.
- [ ] **Step 3: `php -l`** service + Excel + blade compile → clean.
- [ ] **Step 4: Verify chống crash (Review Focus #1)** — curl `:8000` JWT: `print-data` trên HĐ status=3 header-only → 200, template có header + bảng giá rỗng (KHÔNG 500); `export` danh sách có HĐ rỗng → file tải được, ô chi tiết trống. Expected.
- [ ] **Step 5: Verify số + letterhead** — mở Excel: ô số kiểu `n` fmt `#,##0`/`#,##0.00`; template in letterhead = công ty người tạo. Expected. (Không commit.)

---

### Task 9: Controller + routes + FormRequests + Transformers

**Files:**
- Create: `Modules/Transport/Http/Controllers/V1/DeliveryContract/DeliveryContractController.php`
- Create: `Modules/Transport/Http/Requests/DeliveryContract/{StoreRequest,UpdateRequest,AnnexStoreRequest,AnnexUpdateRequest,ApproveRequest,UpdateWarehouseRequest}.php` (ImportRequest đã ở Task 5)
- Create: `Modules/Transport/Transformers/DeliveryContract/{DeliveryContractListResource,DeliveryContractDetailResource}.php`
- Modify: `Modules/Transport/Routes/api.php` (block `delivery-contracts`, **static trước `{id}`**)
- Reference: THGVC `DeliveryCostSummaryController` + Routes block + Resources (pattern); ERP controller (parity endpoint, bỏ `create2` — Ruling G).

**Interfaces:**
- Produces routes (middleware `checkPermission`, bỏ `create2`): `index` (của tôi) · `all` (tất cả, status!=3) · `show` · `store` · `update` · `annexStore` · `annexUpdate` · `getDataForAnnex` · `send` · `approve` · `destroy` · `updateWarehouse` · `importExcel`/`checkImport` · `exportList` · `printData` · `printListData` · `formOptions`.
  - `all` dùng cùng service, override scope qua cờ ở controller (merge BE), KHÔNG để FE gửi.
  - `approve` dùng `ApproveRequest`; `update`/`annexUpdate`/`updateWarehouse` → guard khóa/trạng thái ở middleware route (423) theo khuôn `CheckCustomerNotLocked`; re-check `isCurrentEmployeeHasPermission` cho endpoint nhạy cảm.
- `ApproveRequest.rules()` — **khai đủ id các tầng** nếu `validated()` tiêu thụ (payload id, road id/km/road_id) để không bị strip (Review Focus #4 — bẫy THGVC Task 14): `approver_comment` nullable (required khi từ chối, check ở service/rule conditional), `action` in [1,3], `details.*.id`, `details.*.roads.*.{id,road_id,km}` v.v. theo cấu trúc modal.
- `DeliveryContractListResource` — STT/mã/NCC/kho/người duyệt/ngày duyệt/người tạo/ngày tạo/`status_text`/`status_color`/dòng "Phụ lục cho HĐ <mã gốc>" + cờ `is_can_{approve,edit,annex,annex_edit,delete,update_warehouse}` (từ entity methods, KHÔNG hard-code). `DeliveryContractDetailResource` — header + ma trận (nếu có) + Final + kho + files + cờ. Eager-load chống N+1.

- [ ] **Step 1:** Đọc THGVC controller/routes/resources + ERP controller parity. Liệt kê endpoint khớp ERP (bỏ create2).
- [ ] **Step 2:** Viết controller + 6 FormRequest (chỉ `rules()`) + 2 Resource + routes (static trước `{id}`). `ApproveRequest` khai đủ id tầng.
- [ ] **Step 3: `php -l`** tất cả → clean.
- [ ] **Step 4: Smoke runtime** — curl `:8000` JWT (emp thường): `index` 200 (data/total/lastPage/currentPage/perPage + status_text/status_color/is_can_*); `show` → gated đúng; `approve` no-perm → 403, no-token → 401; `update` HĐ khóa/sai trạng thái → 423; `all` chỉ status!=3. Expected.
- [ ] **Step 5: Verify ApproveRequest id-carry (Review Focus #4)** — curl `approve` happy-path với payload mang id tầng → service đọc được id (KHÔNG "Undefined index: id"), Final sinh đúng. Expected. (Không commit.)

---

### Task 10: FE — `api.js` + `index.vue` (của tôi) + `all` + bộ lọc

**Files:**
- Create: `hrm-client/pages/transport/delivery-contracts/api.js`
- Create: `hrm-client/pages/transport/delivery-contracts/index.vue` (của tôi)
- Create: `hrm-client/pages/transport/delivery-contracts/all.vue` (hoặc `index.vue` đọc `?type=all`) 
- Reference: `pages/transport/delivery-cost-summaries/{api.js,index.vue}` (khuôn 4 mixin list-page) + skill `list-page`.

**Interfaces:**
- Consumes: Task 9 endpoints (`index`/`all`/`formOptions`) + cờ `is_can_*` + `status_text`/`status_color`.
- 4 mixin: `PageTitleMixin`, `CheckPermission`, `filterStateMixin`, `columnCustomizationMixin`. `localStorageKey`/`columnScreenKey`/`table` DUY NHẤT (`delivery_contracts`, `delivery_contracts_all`).
- Cột: STT, Mã (`<nuxt-link>`; phụ lục hiện "Phụ lục cho HĐ <mã gốc>"), NCC, Kho, Người duyệt, Ngày duyệt, Người tạo, Ngày tạo, Trạng thái (badge BE), Hành động. Sort mặc định ngày tạo giảm dần.
- Lọc (floating): Mã, NCC, Kho, Người tạo, Người duyệt, Trạng thái (**đủ 5 option** kể cả Đóng). Ô Công ty chỉ hiện khi `meta.is_all_company`.
- Hành động dòng (ẩn v-if): Tạo phụ lục (`is_can_annex`), Sửa (`is_can_edit`/`is_can_annex_edit`), Xóa (`is_can_delete`), Cập nhật kho (`is_can_update_warehouse`), In / In bảng kê / Xuất (luôn hiện).

- [ ] **Step 1:** Đọc `delivery-cost-summaries/index.vue`+`api.js` làm khuôn; đọc design §6.
- [ ] **Step 2:** Viết `api.js` + `index.vue` + `all.vue`. `layout: 'default-sidebar'`. Số `1,234,567.89`. Badge từ BE.
- [ ] **Step 3: Grep self-check** — Expected RỖNG:
  ```
  grep -rn '<input \|<textarea\|<select \|<button \|class="btn \|class="form-control' pages/transport/delivery-contracts/ | grep -v V2Base
  grep -rnE "toLocaleString\(\s*'vi-VN'" pages/transport/delivery-contracts/   # cho SỐ
  ```
- [ ] **Step 4: Playwright** (`127.0.0.1:3000`) — vào `/transport/delivery-contracts`: bảng ra đủ cột, badge đúng màu, lọc Trạng thái có 5 option, đổi trang/sort chỉ 1 request (đếm Network), không có mega-menu ERP (vỏ `default-sidebar`). Chụp ảnh đặt cạnh màn THGVC. Expected khớp.

---

### Task 11: FE — `create.vue` + `_id/edit.vue` + `ContractForm.vue` (header-only từ BGHLVC)

**Files:**
- Create: `hrm-client/pages/transport/delivery-contracts/create.vue`, `_id/edit.vue`, `components/ContractForm.vue`
- Reference: `delivery-cost-summaries/create.vue`+form + skill `form-validate`/`select-and-input-state`/`unsaved-changes`.

**Interfaces:**
- Consumes: Task 9 `store`/`update`/`show`/`formOptions`.
- Form header-only: NCC (V2BaseSelect), min_extra_km (V2BaseCurrencyInput/number quốc tế), chọn **BGHLVC** (edit → disable), nhánh **cá nhân** (CMT/ngày/nơi cấp) / **tổ chức** (MST/người đại diện/chức vụ) theo loại NCC, tài khoản công ty, ghi chú, file (`V2BaseFile`/FileAttachmentTable → bảng `files`), mẫu in theo loại NCC. Nút Lưu nháp / Lưu & gửi duyệt (`is_send`). V2Base-only. Sau lưu → `markFormSaved()` + về danh sách.

- [ ] **Step 1:** Đọc khuôn create THGVC + form. Ghi field cá nhân/tổ chức.
- [ ] **Step 2:** Viết `ContractForm.vue` (dùng chung create/edit) + `create.vue` + `_id/edit.vue`. Validate FE nhẹ (BE là nguồn thật). `unsavedChangesMixin`.
- [ ] **Step 3: Grep self-check** (như Task 10) → RỖNG.
- [ ] **Step 4: Playwright** — tạo HĐ: chọn BGHLVC → submit → về danh sách, HĐ mới status Đang tạo; mở Sửa → BGHLVC disabled; đổi nhánh cá nhân/tổ chức hiện đúng field. Expected.

---

### Task 12: FE — Phụ lục (`annex/create` + `_id/edit` + `AnnexForm` + ma trận + `ImportModal`)

**Files:**
- Create: `hrm-client/pages/transport/delivery-contracts/annex/create.vue`, `annex/_id/edit.vue`, `components/AnnexForm.vue`, `components/CostMatrix.vue` (hoặc tái dùng của THGVC), `components/ImportModal.vue`
- Reference: `delivery-cost-summaries/components/{CostMatrix,ImportQuotationModal}.vue` + `utils/matrixFrame.js`; skill `import-excel`/`modal-popup`.

**Interfaces:**
- Consumes: Task 9 `annexStore`/`annexUpdate`/`getDataForAnnex`/`importExcel`/`checkImport`.
- Chọn HĐ gốc qua modal (chỉ HĐ `is_can_annex`). Ma trận xe/tải/tuyến đầy đủ (ô trống đúng vị trí khi NCC thiếu — dùng `matrixFrame`). Import Excel → nạp vào form (chưa lưu); lệch khung → toast lỗi, không nạp. Sửa phụ lục chỉ khi status=3. Số quốc tế (trừ ô đọc file import).

- [ ] **Step 1:** Đọc CostMatrix/ImportQuotationModal + matrixFrame của THGVC.
- [ ] **Step 2:** Viết AnnexForm + ma trận + ImportModal + create/edit phụ lục.
- [ ] **Step 3: Grep self-check** → RỖNG.
- [ ] **Step 4: Playwright** — tạo phụ lục từ HĐ đã duyệt: nhập ma trận 1 xe/1 tải/2 tuyến → lưu → phụ lục Đang tạo; import file đúng khung → ma trận nạp đúng; import file lệch → toast lỗi, không nạp. Expected.

---

### Task 13: FE — `_id/index.vue` chi tiết + `ApproveModal` + `UpdateWarehouseModal`

**Files:**
- Create: `hrm-client/pages/transport/delivery-contracts/_id/index.vue`, `components/ApproveModal.vue`, `components/UpdateWarehouseModal.vue`
- Reference: `delivery-cost-summaries/_id/index.vue` + `components/ApproveModal.vue`; skill `modal-popup`/`button-convention`.

**Interfaces:**
- Consumes: Task 9 `show`/`approve`/`send`/`updateWarehouse`/`destroy` + cờ.
- Tiêu đề `Chi tiết hợp đồng vận chuyển: <mã>`. Header + tab ma trận (nếu có) + Final + kho + files. Footer `V2Footer` + `#custom-actions`: Duyệt (`is_can_approve`), Gửi duyệt, Sửa, Xóa, Lập phụ lục, Cập nhật kho, In, In bảng kê, Xuất Excel — **khớp hành động & điều kiện với danh sách** (Task 10). ApproveModal mang đủ id tầng (Review Focus #4) + ô từ chối bắt buộc comment. Nút cụm `mr-2 mb-2`.

- [ ] **Step 1:** Đọc chi tiết + ApproveModal THGVC.
- [ ] **Step 2:** Viết `_id/index.vue` + 2 modal. Hành động đối chiếu đúng list.
- [ ] **Step 3: Grep self-check** → RỖNG.
- [ ] **Step 4: Playwright** — mở HĐ status Chờ duyệt bằng user có quyền Duyệt: bấm Duyệt → status Đã duyệt, Final hiện; bấm Từ chối không nhập comment → chặn; Cập nhật kho đổi kho → HĐ trùng kho cũ chuyển Đóng. Đối chiếu nút detail = nút list. Expected.

---

### Task 14: FE — In popup (HĐ + bảng kê)

**Files:**
- Create: `hrm-client/pages/transport/delivery-contracts/components/PrintPreviewModal.vue` (hoặc tái dùng bộ popup chung — grep trước)
- Modify: `_id/index.vue` + `index.vue` (đấu nút In → popup)
- Reference: skill `print-page` §8 (popup, BE `print-data`/`print-list-data` đã có ở Task 8).

**Interfaces:**
- Consumes: Task 8 `printData`/`printListData` (trả `{data:{template}}`).
- Nút In (dòng list + detail) → **popup xem trước ngay tại chỗ** (KHÔNG `window.open('/print')`). In HĐ (theo loại NCC) + In bảng kê. Số `1,234,567.89`. Letterhead công ty người tạo (R2).

- [ ] **Step 1:** Grep bộ popup in dùng chung trong repo (skill §8); chọn đúng component có sẵn.
- [ ] **Step 2:** Đấu nút In/In bảng kê → popup, nạp `template` từ BE.
- [ ] **Step 3: Grep self-check** — không `window.open('/…/print')`; số không vi-VN.
- [ ] **Step 4: Playwright** — bấm In ở 1 dòng → popup hiện tờ giấy có letterhead + bảng giá (HĐ có phụ lục) / bảng rỗng an toàn (HĐ header-only); In bảng kê → danh sách. Expected.

---

### Task 15: FE — Menu + đối chiếu parity (list ↔ detail ↔ ERP ↔ màn ngang)

**Files:**
- Modify: `hrm-client/components/subsystem-menu/transport.js` (thêm mục "Hợp đồng vận chuyển")
- Reference: khuôn mục THGVC trong cùng file; skill `erp-to-hrm-screen` Bước 5/5b; skill `new-screens-sweep`.

**Interfaces:**
- Mục menu "Hợp đồng vận chuyển" → `/transport/delivery-contracts`, `isShow` = **mảng 3 quyền Xem** (PERM_VIEW_ALL/COMPANY/DEPARTMENT), KHÔNG `isShow:true`. Giữ tên ngắn. (Đấu nút "Lập HĐ" ở THGVC = bước "nối logic" sau, KHÔNG làm ở đây — design §7.)

- [ ] **Step 1:** Mở `transport.js`, tìm mục THGVC làm khuôn.
- [ ] **Step 2:** Thêm mục HĐ vận chuyển (link + isShow mảng 3 quyền).
- [ ] **Step 3: Đối chiếu Bước 5 + 5b** — cột/lọc/hành động HRM vs ERP đủ & đúng điều kiện; đối chiếu ngang 2–3 màn HRM đã QA (THGVC + 1 màn phiếu duyệt) cho header/file/footer/toast; ghi vào báo cáo "đã bám màn X khối Y".
- [ ] **Step 4: Playwright** — menu hiện đúng với tài khoản có 1 trong 3 quyền Xem; ẩn với tài khoản không có; click vào mục ra danh sách. Expected.

---

## Self-Review

**1. Spec coverage (design §2–§8):**
- A (nguồn BGHLVC) → Task 4 `store` dùng `price_list_valid_id`; Task 11 form chọn BGHLVC. ✅
- B1 (header-only + chống crash) → Task 4 (store không syncDetails) + Task 2 (accessor guard) + Task 8 (print/export guard) + Review Focus #1. ✅
- C (quyền 3 mức + lọc công ty + Duyệt dùng lại) → Task 3 (seeder) + Task 4 (`scoped` R1). ✅ (R1 giải xung đột "thêm cột".)
- D (closeContract) → Task 6. ✅  E (phụ lục ghi đè Final) → Task 2 `buildFinalRows` + Task 6 approve. ✅
- F (import id/mã) → Task 5. ✅  G (bỏ create2/cột di sản/checkCloseContract) → Global Constraints + R3 + Task 9 (bỏ create2). ✅
- 5 trạng thái + 2 type → Task 1 hằng; ô lọc đủ 5 option → Task 10. ✅
- In popup (4 mẫu) → Task 8 (BE) + Task 14 (FE). ✅  Thông báo template → Task 6. ✅  Menu → Task 15. ✅
- 11 bẫy §8: supplier→customers (Global+Task4/5), snapshot chốt cứng (Task4), di sản/checkCloseContract (R3/Global), create2 (Task9), header-only crash (RF#1), import tên→id (Task5/RF#3), `\Exception` (Global), lọc company (RF#2/R1), deleteFile→files (Global), Final no parent_id (Task2/6), canApprove không bó cty (Task7). ✅

**2. Step scan:** Mỗi step quyết định đúng một việc; code body chỉ ở nơi signature+ERP-source không tự quyết (không có — mọi logic chỉ về ERP/sibling + adaptation nêu rõ). Không có "TBD"/"handle edge cases". ✅

**3. Type consistency:** Hằng `PERM_*` (Task 1) = tên quyền seeder (Task 3) = `checkPermission` route + `isShow` menu (Task 9/15). Cờ `is_can_*` (entity Task 7) = Resource (Task 9) = v-if FE (Task 10/13). `buildFinalRows` (Task 2) dùng ở Task 6. `scoped()`/`employeeIdsSubquery` (Task 4) mirror THGVC. ✅

**4. Review Focus:** 5 lớp đã gắn test vào task sở hữu (RF#1→Task2/8; RF#2→Task4; RF#3→Task5; RF#4→Task9; RF#5→Task6/7). ✅

**5. Proportion:** Plan ~ dài hơn design vài lần nhưng phần lớn là bước verify runtime + Interfaces (quyết định không thể suy) — không transcribe code ERP (chỉ trỏ file:line + sibling). 15 task khớp shape THGVC 16 task. ✅

## QA 05/11/2026 — Danh sách HĐ vận chuyển

- [x] (2) Nút "Thêm" → "Tạo mới" (button-convention) — `components/DeliveryContractList.vue`.
- [x] (3) Cùng account ERP thấy 14 bản ghi, HRM rỗng. Nguyên nhân: menu HRM trỏ `/transport/delivery-contracts` (index = "HĐ do tôi lập", BE ép `type=mine`), còn menu ERP trỏ `deliveryContract.all`. Sửa: menu `components/subsystem-menu/transport.js` → `/transport/delivery-contracts/all`; `listUrl`/`urlBack` của ContractForm, AnnexForm, `_id/index.vue` cũng về `/all` (khớp ERP quay về `deliveryContract.all`). Phạm vi xem ở trang all vẫn lọc theo 3 quyền xem (ruling C, giữ nguyên).

### QA 05/11/2026 đợt 2 — Danh sách HĐ vận chuyển
- [x] (4) Bộ lọc trạng thái bỏ "Đã đóng" (như ERP `common/delivery_contracts/all.blade.php`) — `DeliveryContractList.vue` `statusOptions`; badge "Đã đóng" do BE vẫn giữ.
- [x] (5) Sort cột Mã (+ Ngày duyệt / Ngày tạo / Ngày cập nhật): BE `DeliveryContractService::SORTABLE_COLUMNS` + `applySort()` (whitelist, mặc định `created_at desc, id desc`), FE `sort_by`/`sort_dir` trong filters + `handleSort` — copy pattern THGVC `DeliveryCostSummaryService::applySort`.
- [x] (6) Thêm cột Người cập nhật / Ngày cập nhật: Resource trả `updater_name` (`employeeAuditLabel`) + `updated_at`; service eager-load `employee_update.info`.
- [x] (7) Ngày tạo / ngày cập nhật format `d/m/Y H:i`; cột Ngày tạo nới 140px.
- Kiểm Playwright `/transport/delivery-contracts/all`: đủ 12 cột, `HĐVC-00192:PL-03` → `29/10/2026 12:56`, bấm Mã → `sort_by=code&sort_dir=asc` rồi `desc` đúng thứ tự.

### QA 05/11/2026 đợt 3 — Màn Tạo HĐ vận chuyển
- [x] (1) Lưu nháp đang bắt mọi trường bắt buộc → chỉ bắt "Bảng giá hiệu lực" (skill form-validate: nháp chỉ 1 trường đại diện; gửi duyệt bắt đủ như ERP store).
  - Trait mới `Modules/Transport/Http/Requests/DeliveryContract/DeliveryContractHeaderRules.php`: `is_send=1` → required `supplier_id`, `company_account_id` + nhánh theo `customers.customer_type` (1 cá nhân: CMT/ngày cấp/nơi cấp · 2 tổ chức: MST/người đại diện/chức vụ); nháp → nullable. Rule định dạng/exists luôn bật. `StoreRequest` = `price_list_valid_id` required + trait; `UpdateRequest` = trait.
  - Migration `2026_11_05_000001_make_supplier_id_nullable_delivery_contracts_table.php`: `delivery_contracts.supplier_id` → NULL (nháp chưa chọn NCC). **Phải chạy migrate khi deploy.** Bảng chung ERP — list/show ERP đã null-safe.
  - `DeliveryContractService::applyHeaderSnapshots`: tài khoản/NCC rỗng → snapshot null (không ném "Không tồn tại"); đổi/bỏ NCC → xoá cột CMT/MST/đại diện cũ.
  - FE `ContractForm.vue` `fillFromDetail`: `supplier_id` null → không dựng option NCC (tránh crash màn Sửa nháp).
- [x] (2) Cùng account: ERP thấy BGHLVC-00002…00007, HRM chỉ 00007. Nguyên nhân: `getFormOptions` lọc theo công ty + loại BGHLVC đã gắn HĐ. ERP `create` dùng `PriceListValidDelivery::latest()->get()` (không lọc). Sửa: bỏ 2 bộ lọc, `orderByDesc('id')` khớp ERP.
- Kiểm Playwright `/transport/delivery-contracts/create`: dropdown 6 bảng giá 00007→00002; nháp trống → chỉ lỗi `price_list_valid_id`; gửi duyệt trống → lỗi BGHLVC + NCC + tài khoản; NCC tổ chức → thêm lỗi người đại diện/chức vụ; NCC cá nhân → lỗi CMT/ngày cấp/nơi cấp, lỗi hiện dưới từng ô. Nháp chỉ chọn BGHLVC-00005 lưu được (status 3, supplier_id NULL), quay về `/all`. Đã xoá bản ghi test.

### QA 05/11/2026 đợt 4 — Màn Tạo/Sửa HĐ vận chuyển (HĐVC-00088)
- [x] (3) Ô NCC ở form và ở bộ lọc danh sách tìm theo 2 kiểu (danh sách gọi `finance/bill-income-requests/search-suppliers`, bắt gõ ≥ 2 ký tự). Sửa: endpoint dùng chung mới `GET transport/delivery-contracts/search-suppliers?keyword=` (`DeliveryContractService::searchSuppliers`: tìm theo tên/mã, 50 dòng, nhãn `Mã - Tên`); `getFormOptions` cũng dùng hàm này. FE `api.js` `searchSuppliers`; `ContractForm.vue` + `DeliveryContractList.vue` cùng gọi, bộ lọc bỏ `minimum-input-length`.
- [x] (4) CMT/ngày cấp/nơi cấp gửi duyệt trống không báo lỗi → code đợt 3 (trait `DeliveryContractHeaderRules`) đã bắt cho NCC cá nhân (`customer_type=1`), A HẢI (17791) đúng là cá nhân. Môi trường QA chưa có bản đợt 3 → cần deploy + `migrate`. Đã kiểm lại: gửi duyệt trống → 3 lỗi dưới 3 ô.
- [x] (5) Nơi cấp hiện cả tỉnh nước ngoài → lọc `provinces.nation_id = 1` như ERP `Province::getForSelect()`, cộng thêm `include_place_id` (giá trị đang lưu) để màn Sửa HĐ cũ vẫn hiện đúng tên. FE truyền `include_place_id: d.identity_card_place` lúc mở màn Sửa.
- [x] (6) CMT chưa chặn chữ → FE `v-validate="'numeric|max:50'"` (báo đỏ realtime, không tự xoá chữ), BE `regex:/^[0-9]+$/` luôn bật.
- [x] (7) Ghi chú → `V2BaseTextarea` 2 dòng.
- Kiểm Playwright: nơi cấp 34 tỉnh VN; `include_place_id=69` → 35 (có "BENGULURU- RURAL"); NCC trống → 50 dòng ở cả form lẫn bộ lọc, "A HẢI" → `20TTHPGI-27 - A HẢI`; gửi duyệt NCC cá nhân trống CMT → lỗi `identity_card_number/date/place`; CMT `12ab` → FE "Vui lòng nhập số nguyên.", BE 422 "Không hợp lệ". Không tạo bản ghi test. Console chỉ còn lỗi socket :8891 (local không chạy).

## QA 05/11/2026 đợt 5 (ảnh 11.00.28)

- [x] (1) Placeholder lệch cỡ chữ → ô tiền `V2BaseCurrencyInput--sm` 13px, `V2BaseTextarea` 13px `!important` + global `.form-control::placeholder` 0.8rem, trong khi input/select/ngày sm là 12px. Override CỤC BỘ (không sửa component chung) theo khuôn #11968 `OtherDeliveryTripForm.vue:1454`: root thêm class `dc-form`, `::v-deep .v2-currency-input--sm` + `.v2-textarea--sm(::placeholder)` = 12px. Áp ContractForm + AnnexForm.
- [x] (2) File đính kèm → bỏ `FileAttachmentTable`, dùng `V2BaseAttachmentSection` (copy pattern THGVC `delivery-cost-summaries/create.vue:31`, helper `delivery-cost-summaries/utils/attachmentFiles.js` map path ↔ object `files`). Áp ContractForm, AnnexForm và màn chi tiết `_id/index.vue` (readonly). BE không đổi (`TableFileHelper` nhận mảng object có `file_path`).
- Kiểm Playwright: mọi placeholder form tạo HĐ + sửa phụ lục = 12px; upload PDF → lưới STT/File/Dung lượng + xem/tải/thay/xóa giống THGVC; lưu nháp phụ lục 193 → 200, `files` có bản ghi (đã xoá bản ghi test); chi tiết hiện file readonly, không có nút Thêm/Xóa.
- Ghi nhận (chưa sửa, ngoài phạm vi): sau lưu phụ lục FE đẩy về `/transport/delivery-contracts/all` — user test không có quyền "tất cả" nên ra 404.

## QA 05/11/2026 đợt 6 (ảnh 11.11.14 — "HĐVC IN")

- [x] Bấm In / In bảng kê / Xuất Excel khi không có quyền → BE 403 "Bạn không có quyền thực hiện chức năng này" → nay **ẨN nút** khi thiếu quyền (BE vẫn chặn `checkPermission`). Cờ computed `canPrint` = `hasAPermission('In hợp đồng vận chuyển')`, `canExport` = `hasAPermission('Xuất Excel hợp đồng vận chuyển')` (fail-closed, đọc `$store.state.permissions`).
  - `components/DeliveryContractList.vue`: toolbar Xuất Excel `v-if="canExport"`, In bảng kê `v-if="canPrint"`; row action `print` + `print-list` thêm `visible: this.canPrint`; sửa comment cũ "luôn hiện".
  - `_id/index.vue`: thêm mixin `CheckPermission`, 3 nút footer In / In bảng kê (`canPrint`) · Xuất Excel (`canExport`) — khớp danh sách.
- Kiểm Playwright (user 13): không quyền → danh sách mất Xuất Excel + In bảng kê, dòng chỉ còn Sửa · Xóa; chi tiết 193 mất cả 3 nút. Gán tạm 2 quyền vào vai trò 18 (cty 1) ở DB local → hiện đủ toolbar, dòng có In + ⋮ In bảng kê, chi tiết có In / In bảng kê / Xuất Excel, bấm In mở xem trước bình thường. Đã gỡ quyền tạm.
- Lưu ý: FE chỉ nạp quyền qua VAI TRÒ (`role_has_permissions` theo công ty, `AuthNewController`), quyền gán thẳng `employee_has_permissions` không lên FE.

## QA 05/11/2026 đợt 7 (ảnh 11.26.28 — màn chi tiết)

- [x] (1) Khoảng cách nút footer không đều: nút trong slot `#custom-actions` gắn `mr-2 mb-2` cộng thêm vào khoảng V2Footer tự chia → giãn lệch so với Sửa/Xóa/Quay lại. Bỏ `mr-2 mb-2` ở 7 nút slot (copy khuôn THGVC `delivery-cost-summaries/_id/index.vue:65`, comment "QA 05/11 bug 6").
- [x] (2) Badge trạng thái lên tiêu đề topbar: `pageTitle` = `buildStatusTitle(titleText, status_text, status_color)` (`utils/page-title-status.js`, khuôn THGVC); `head()` dùng `titleText` (tab trình duyệt không lẫn HTML). Bỏ ô "Trạng thái" trong khối Thông tin chung + import `V2BaseBadge` thừa.
- Kiểm Playwright chi tiết 193: tiêu đề "Chi tiết hợp đồng vận chuyển: HĐVC-00192:PL-02 [Đang tạo]"; đủ 7 nút (gán tạm quyền In/Xuất Excel vào vai trò 18, đã gỡ) Sửa · Xóa · Gửi duyệt · In · In bảng kê · Xuất Excel · Quay lại cùng hàng, cao 31px, cách đều 5px.

## QA 05/11/2026 đợt 8 (ảnh 11.26.43 — màn chi tiết + popup duyệt)

- [x] (3) Chi tiết thừa trường → chỉ giữ trường có ở form Tạo mới (đối chiếu `ContractForm.vue` / `AnnexForm.vue`):
  - Phụ lục: Mã phụ lục · Hợp đồng gốc · Kho · Số km tính cước vượt trội · Ghi chú.
  - HĐ: Mã HĐ · Bảng giá hiệu lực (`price_list_code` BGHLVC-xxxxx) · Nhà cung cấp · Số km vượt trội · rẽ nhánh theo loại NCC (`supplier_type`): cá nhân = CMT · Ngày cấp · Nơi cấp; tổ chức = MST · Người đại diện · Chức vụ · Tài khoản công ty · Ghi chú · File đính kèm.
  - Bỏ: Loại, Địa chỉ, STK/Ngân hàng NCC, Ngân hàng công ty tách rời, Kho (ở HĐ), km chốt, Người duyệt, Thời gian duyệt.
  - GIỮ ô "Ghi chú từ chối / Ghi chú duyệt" (`approver_comment`, chỉ hiện khi có) để người lập đọc được lý do bị từ chối — không có ở form tạo nhưng là thông tin luồng duyệt.
  - Sửa kèm: "Nơi cấp" hiện id (69) → BE trả `identity_card_place_name` (tên `provinces`, cùng nguồn danh mục của form).
  - BE: `DeliveryContractController::show` load `supplier:id,fullname,code,customer_type`; `DeliveryContractDetailResource` thêm `identity_card_place_name`, `supplier_type`, `price_list_code`.
- [x] (4) Tách nút Duyệt / Từ chối ra footer chi tiết (khuôn popup THGVC): `Duyệt` primary `ri-check-line` · `Từ chối` primary danger `ri-close-circle-line`, cùng `v-if="detail.is_can_approve"`. `ApproveModal.vue` viết lại 2 chế độ `open({ id, code, mode, isAnnex })`: mỗi popup chỉ 1 nút hành động + Hủy; Từ chối bắt buộc ghi chú (dấu *, "Bắt buộc phải nhập" + viền đỏ, BE vẫn chặn); Duyệt ghi chú không bắt buộc. Phụ đề popup "Hợp đồng:" / "Phụ lục:" theo loại.
- Kiểm Playwright: phụ lục 194 hiện đúng 5 trường; Từ chối trống → báo lỗi, nhập lý do → status 3 + approver_comment lưu đúng, về danh sách. Popup Duyệt 193 không dấu *, bấm Duyệt thành công. HĐ 192 (cá nhân): CMT 012345678901 · 15/03/2020 · Nơi cấp tên tỉnh; HĐ 86 (tổ chức): MST 3001373916 · NGUYỄN VĂN KÍNH · Giám đốc.
- Ghi chú: sau thao tác về `/transport/delivery-contracts/all` ra 404 với user test 13 — do vai trò 18 không có quyền "Xem hợp đồng vận chuyển theo …" (`isShow` menu, `middleware/checkPermission.js`), không phải lỗi.
- Dọn DB local: 193/194 về status 3, xoá approver_*; gỡ quyền tạm 101389 khỏi vai trò 18; xoá 2 thông báo test. Lần duyệt thử 193 đã ghi lại 2 dòng Final của HĐ 192 (giá trị trùng ma trận phụ lục) và đặt `final_min_extra_km` 192 = 7 — để nguyên.

## Redmine 06/11/2026

- [x] **#12064 — Link cũ `/transport/delivery-contracts` hiện danh sách "của tôi" khác menu.** Menu chỉ còn `/all`, nhưng trang `index.vue` cũ vẫn dựng danh sách. Đổi `pages/transport/delivery-contracts/index.vue` thành trang chuyển hướng 301 sang `/transport/delivery-contracts/all`, giữ query. Copy pattern từ `pages/finance/warehouse-import-requests/index.vue`. `DeliveryContractList.vue` giữ `ROUTES.mine` cho `pathsToKeep`, cố ý.
  - Kiểm Playwright (giả lập quyền xem trong store, không đổi DB): `/transport/delivery-contracts?x=1` về `/transport/delivery-contracts/all?x=1`, API `all` 200, không lỗi trang.
  - Lưu ý: người KHÔNG có 1 trong 3 quyền "Xem hợp đồng vận chuyển theo tổng công ty/công ty/phòng ban" mở link cũ giờ ra 404 (`middleware/checkPermission.js`) thay vì danh sách của mình. Menu vốn đã ẩn với họ. Local không vai trò nào giữ 3 quyền này (id 101404–101406).
- [x] **#11953 — "Chưa cắt khoảng trắng" danh sách + chi tiết.** KHÔNG sửa code: khung trang là layout dùng chung. Ảnh chụp `/transport/delivery-contracts/all` (đọc từ ảnh, không đo bằng script): khối đầu cách trên ~70, trái ~68, giống số đã đo ở `/transport/valid-delivery-prices`, delivery-quotations, product-export-requests, assign/customers. Theo quyết định "Hướng A — GIỮ NGUYÊN" của user 03/11 (`.plans/delivery-quotation-qa-ui/plan.md` Item 2) và câu trả lời "đã áp mẫu chung rồi thì cứ để vậy".

## Redmine #12660 — 10/12/2026 (@khoipv)

- [x] (1) Ô lọc "Công ty" thêm khoá 🔒 như ô Kho: BE trả `filter_companies` (công ty hoạt động + công ty đã khoá còn HĐ, `is_locked`) qua `LockedCatalogOptions::activeOrUsed` (usage = công ty người tạo HĐ); FE `keepLockedOptions: true`.
- [x] (2) Mã HĐ thiếu mã công ty: user chốt sinh mã MỚI `{mã công ty người tạo}_HĐVC-NNNNN` (khuôn Chuyến xe `TPE_CXCH_…`). HĐ cũ giữ nguyên mã, không sửa dữ liệu. Phụ lục giữ công thức `<mã HĐ gốc>:PL-NN`.
- [x] (3) Chi tiết chưa có lịch sử: `catalog_histories` (GATED_TABLES `delivery_contracts`, đọc qua endpoint riêng có `canSee`), ghi: tạo, sửa đầu phiếu, file, kho, ma trận cước (phụ lục), gửi duyệt / duyệt / từ chối / huỷ. FE: mục Lịch sử ở chi tiết + popup Lịch sử ở danh sách (khuôn Chuyến xe).

## Redmine #12662 — 10/12/2026 (@khoipv)

- [x] (1) Chi tiết HĐ đối chiếu ERP `common/delivery_contracts/show.blade.php`: ô "Bảng giá hiệu lực" thành LINK mở `/transport/valid-delivery-prices/{price_list_valid_id}` tab mới (ERP `<a target=_blank>`); BỎ khối "Chi tiết giá cước" (ERP show không có — cả HĐ lẫn phụ lục dùng chung blade).
- [x] (2) Bấm Sửa ở chi tiết → 404 `/transport/delivery-contracts/all/94/edit`: `goEdit`/`goAnnex` ghép đường dẫn từ `urlBack` (`/all`, đổi từ #12064). Tách hằng `BASE = '/transport/delivery-contracts'` cho Sửa / Sửa phụ lục / Tạo phụ lục.
- Kiểm: compile template + babel parse OK; route `_id/edit.vue`, `annex/_id/edit.vue` tồn tại; BE `DeliveryContractDetailResource` đã trả `price_list_valid_id`. Chưa mở trình duyệt.
- GIỮ MST · Người đại diện · Chức vụ (và CMT/Ngày cấp/Nơi cấp): blade ERP có khối này (`ng-if="form.supplier.type"`) nhưng không hiện vì `getDataForShow` không load `supplier` — lỗi phía ERP; HRM giữ theo quyết định QA 05/11 đợt 8 mục 3. Chờ user/QA chốt nếu muốn bỏ.

- File: BE `DeliveryContract::getNextCode()`, `DeliveryContractService` (filterCompanyOptions + khối LỊCH SỬ + gọi log ở store/update/annexStore/annexUpdate/send/approve/updateWarehouse/destroy/closeContract), `DeliveryContractController` (`histories`, `historyFilterOptions`, list trả `filter_companies`), `Routes/api.php` (2 route `/{id}/histories*`), `CatalogHistoryService::GATED_TABLES['delivery_contracts']`. FE `DeliveryContractList.vue` (ô Công ty `keepLockedOptions`, hành động dòng "Lịch sử" + `CatalogHistoryModal`), `_id/index.vue` (`SystemInfoSection`).
- Kiểm (tinker, transaction rollback): tạo HĐ → mã `TPE_HĐVC-00087`; log Tạo mới / Thay đổi thông tin (km 5→6, ghi chú) / Gửi duyệt; phụ lục tạm sửa ma trận → "Bảng giá cước sửa thông tin" in đúng ô đổi (Giá cước vượt trội 5,000→7,000; tuyến X 100,000→123,456). Danh mục công ty trả `{id,text,is_locked}`. HTTP: `/86/histories` 200 với người lập, 404 với tài khoản không quyền xem (cổng canSee); `/all` có khoá `filter_companies`. FE compile template + babel sạch.
- Chưa kiểm: giao diện trên trình duyệt; duyệt / từ chối / đóng tự động (tài khoản dev thiếu quyền Duyệt giá vận chuyển). HĐ cũ chưa có dòng lịch sử nào (log bắt đầu từ bản này).

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12660 (khoá ô Công ty, mã có tiền tố công ty, lịch sử HĐVC)
Đang làm dở:
Bước tiếp theo: user mở trình duyệt kiểm danh sách /transport/delivery-contracts/all + chi tiết; deploy dev
Blocked:

## Redmine #12664 — 10/12/2026 (@khoipv)

- [x] Danh sách `/all` lệch số bản ghi với ERP (ERP 18, HRM 22): thừa đúng 4 HĐ "Đang tạo" của chính người xem (00087/00090/00093/00094 của DNS Admin). ERP `searchByFilter` tab all: `status != 3` cho MỌI phiếu; HRM `scoped()` có thêm `orWhere created_by = me`. User chốt "giống hệt ERP": bỏ nhánh chính chủ → /all ẩn toàn bộ nháp. Chi tiết vẫn mở được nhờ `canSee()` có nhánh chính chủ riêng.
- File: BE `DeliveryContractService::scoped()` (bỏ `orWhere created_by = me` ở điều kiện nháp) + sửa comment `scoped()` / `Controller::all()`. FE không đổi.
- Kiểm: API dev (DNS Admin) trả 24 dòng = 20 không nháp + 4 nháp của chính mình (87/90/93/94); 20 = 18 của ERP lúc chụp + 2 HĐ mới 96/97. Local (tinker, transaction rollback, giả lập quyền xem tổng công ty qua grants của PermissionChecker): `/all` = 14 = số HĐ không nháp trong DB, nháp tạm gán cho người xem không lọt; `show` nháp của chính mình vẫn trả chi tiết (canSee nhánh chính chủ).
- Hệ quả (user đã chốt): người lập không còn thấy nháp của mình ở danh sách (menu chỉ có `/all`, giống ERP đã comment menu "HĐ đã tạo"); vẫn mở được qua link chi tiết. Chưa kiểm trên trình duyệt.

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12664 (/all ẩn mọi HĐ nháp như ERP)
Đang làm dở:
Bước tiếp theo: deploy dev, QA so lại số bản ghi ERP vs HRM
Blocked:

## Redmine #12666 — 10/12/2026 (@khoipv)

- [x] (1) Danh sách `/all`: số dòng/trang mặc định 20 → 10.
- [x] (2) Popup Duyệt: bỏ ô "Ghi chú duyệt" (duyệt không cần ghi chú); popup Từ chối giữ ô lý do bắt buộc.
- [x] (3) Duyệt HĐVC-00096 báo "Không có quyền!" sai: dev cho thấy HĐ đã được duyệt 14:51 (ghi chú "1213"), 14:52 tester bấm Duyệt lần nữa trên trang cũ còn hiện "Chờ duyệt" → BE chặn vì sai trạng thái nhưng gộp chung câu "Không có quyền!". Tách 2 thông báo ở `DeliveryContractService::approve()`: thiếu quyền / phiếu không còn chờ duyệt.
- File: FE `components/DeliveryContractList.vue` (`pagination.pageSize` 10), `components/ApproveModal.vue` (chế độ duyệt chỉ còn câu xác nhận, gửi `approver_comment: null`; từ chối giữ nguyên). BE `DeliveryContractService::approve()` (2 thông báo: "Bạn không có quyền duyệt hợp đồng vận chuyển" / "Hợp đồng|Phụ lục <mã> đang ở trạng thái "<trạng thái>", không còn chờ duyệt. Vui lòng tải lại trang.").
- Kiểm: compile template + babel 2 file Vue sạch; `php -l` sạch. Tinker (transaction rollback) gọi approve() HĐVC-00066 đã duyệt: không quyền → câu thiếu quyền; giả lập quyền Duyệt giá vận chuyển → câu trạng thái "Đã duyệt". Chưa mở trình duyệt.
- ERP cũng báo "Không có quyền!" chung (DeliveryContractController::approve) — chỉ là câu thông báo, không sai dữ liệu → không sửa ERP.

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12666 (phân trang 10, bỏ ghi chú duyệt, tách thông báo lỗi duyệt)
Đang làm dở:
Bước tiếp theo: user mở trình duyệt kiểm popup Duyệt + danh sách; deploy dev
Blocked:

## Redmine #12669 — 10/12/2026 (@khoipv)

- [x] (1) Chi tiết HĐ bấm "Tạo phụ lục" → 404: cùng gốc với #12662 mục 2 (`goAnnex` ghép từ `urlBack` `/all`) — đã sửa ở #12662 (`PAGE_BASE`), dev chưa deploy. Kiểm lại hành động dòng ở danh sách.
- [x] (2) Xuất Excel (BE `DeliveryContractExcel`) chậm + cột hẹp: đo local lưu file mất ~13s vì `registerEvents` đặt font cho `A1:M9999` (~130 nghìn ô) + AutoSize ra cột 3-4 ký tự. Sửa: font/viền chỉ trên vùng thật (`getHighestRow`), bề rộng cố định `WithColumnWidths`, wrap text, logo rộng bằng bảng (`tableWidthPx`).
- [x] (3) Form phụ lục: vào từ `?parent_id` vẫn cho đổi HĐ gốc như ERP (chỉ khoá khi Sửa); ô chọn = `V2BasePickerInput`; popup theo khuôn chung (V2BaseDataTable + V2BasePickerFilter, cột STT/Số HĐ/Người tạo/Ngày tạo, lọc Số HĐ/NCC/Kho/Người tạo/Người duyệt, phân trang BE thay vì lọc 50 dòng ở FE).
- [x] (4) Form phụ lục thiếu so với ERP `annex_form.blade.php`: ô Nhà cung cấp (khoá, theo HĐ gốc), Kho xuất phát (khoá), khối "Chi tiết" có tab "Chi tiết" (ma trận) + "Mẫu in (*)".
- File BE: `DeliveryContractExcel` (WithColumnWidths 13 cột, logo rộng = `tableWidthPx()`, font/viền/wrap chỉ vùng `A1:M<getHighestRow>`, bỏ BeforeSheet + AutoSize); `DeliveryContractService` (`getDataForAnnex` trả `parent.supplier_name` + `template`; hàm mới `annexDefaultTemplate()` = mẫu bản in dùng khi phụ lục chưa có mẫu riêng, `supplierLabel()`); `AnnexStoreRequest`/`AnnexUpdateRequest` `template` required (ERP required); `DeliveryContractDetailResource` thêm `default_template` (phụ lục chưa lưu mẫu).
- File FE: `ParentPickerModal.vue` viết lại khuôn popup chọn (V2BasePickerFilter + V2BaseDataTable, cột ERP STT/Số hợp đồng/Người tạo/Ngày tạo, lọc Số HĐ/NCC (V2BaseSelectRemote)/Kho/Người tạo/Người duyệt, phân trang + sort BE, nguồn `/all` contract_type=1 status=1); `AnnexForm.vue` (ô `V2BasePickerInput` "Chọn hợp đồng" + × dọn HĐ/km/ma trận, Nhà cung cấp + Kho xuất phát khoá, khối "Chi tiết" 2 tab Chi tiết / Mẫu in (*) bằng `PrintTemplateEditor`, 422 tự chuyển tab có lỗi, lượt chuẩn hoá HTML đầu của CKEditor không tính là "chưa lưu").
- Mẫu in: mẫu ERP `PHU_LUC_HOP_DONG_VAN_CHUYEN` chỉ là chuỗi giữ chỗ 68 ký tự ("LOGO CONG_TY ... CHI_TIET", không có {{...}}) — nạp nguyên vào tab thì bản in phụ lục ra đúng chuỗi đó → tab nạp mẫu mà bản in HRM đang dùng (Bảng kê, 2969 ký tự có {{...}}).
- Kiểm: compile template + babel 4 file Vue sạch; `php -l` sạch. Excel (tinker, giả lập quyền xem): 1 dòng lưu 13,2s → 0,35s, 14 dòng 0,28s; bề rộng A=6 B=26 … M=17, font Times New Roman, wrap, ô Km vượt trội kiểu số `#,##0`, có 1 drawing logo. `getDataForAnnex(HĐVC-00066)` trả NCC "29TPHPTH-12 - CÔNG TY ..." + mẫu 2969 ký tự; thiếu template → "Bắt buộc phải nhập"; truy vấn popup ra 14 HĐ đã duyệt, sort theo mã OK.
- Chưa kiểm: giao diện trình duyệt (popup, tab Mẫu in/CKEditor, cảnh báo chưa lưu). ERP còn cho thêm loại xe / trọng tải / tuyến đường ngay trên ma trận — HRM chỉ có khung theo HĐ gốc + Import Excel (chờ user chốt có làm không).

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12669 (Tạo phụ lục 404 [đã sửa ở #12662], Excel nhanh + cột rộng, popup chọn HĐ gốc, form phụ lục có NCC / Kho xuất phát / tab Mẫu in)
Đang làm dở:
Bước tiếp theo: user mở trình duyệt kiểm form phụ lục + popup; chốt có thêm nút Thêm loại xe / trọng tải / tuyến như ERP không; deploy dev
Blocked:

## Redmine #12671 — 10/12/2026 (@khoipv)

- [x] (1) Form phụ lục: khối Chi tiết như ERP `annex_form.blade.php` — thêm / xoá loại xe, trọng tải, tuyến đường ngay trên ma trận (ô chọn loại xe lọc loại đã dùng ở xe khác, trọng tải lọc trong cùng xe; chọn tuyến tự điền km theo danh mục). Lookup danh mục đặt trong nhóm route delivery-contracts (lookup của Báo giá VC bị gắn quyền mẫu báo giá).
- [x] (2) Lưu nháp chỉ bắt buộc "Chọn hợp đồng" (skill form-validate): FormRequest rẽ theo `is_send`, `assertMatrix` bỏ phần bắt buộc khi nháp (định dạng + tồn tại danh mục vẫn chặn); nháp bỏ dòng/cột chưa chọn danh mục, ô số trống ghi 0 (cột NOT NULL, ERP cũng gửi 0).
- File BE: `AnnexStoreRequest` / `AnnexUpdateRequest` (rules rẽ theo `input('is_send')`: nháp `nullable`, gửi `required`; định dạng numeric/min giữ ở cả 2); `DeliveryContractService::assertMatrix($data, $sending)` (nháp bỏ lỗi bắt buộc, vẫn chặn định dạng / số ô giá = số tuyến / danh mục không tồn tại) + hàm mới `draftMatrix()` (bỏ xe / trọng tải / tuyến chưa chọn, ô số trống -> 0, min_extra_km trống -> 0), gọi ở `annexStore` + `annexUpdate`; `Routes/api.php` thêm 3 route `delivery-contracts/lookups/{vehicle-categories,vehicle-payloads,roads/search}` -> `DeliveryQuotationLookupController` (không gắn quyền như các route đọc khác của nhóm).
- File FE: `CostMatrix.vue` viết lại thành ma trận sửa được (ô chọn loại xe / trọng tải lọc trùng như ERP available_*, nút Thêm trọng tải / Xoá, ô tuyến `V2BasePickerInput` + popup, nút Thêm tuyến đường, lỗi 422 theo chỉ số); `RoadPickerModal.vue` mới (chép khuôn của Báo giá VC, gọi lookup HĐVC); `AnnexForm.vue` đổi mô hình sang `vehicles[].payloads[].costs[]` + `roads[]` theo index, nút "Thêm loại xe" cạnh Import Excel (Import đổi `status="warning"` theo button-convention), chọn tuyến tự điền km + chặn trùng tuyến, `ensureOptions()` tải danh mục kèm include_ids; `api.js` thêm 3 hàm lookup.
- Kiểm: compile template + babel 3 file Vue + api.js sạch; `php -l` sạch. Tinker (transaction rollback, HĐ gốc HĐVC-00086): nháp chỉ có HĐ gốc -> lưu được (status 3, ma trận rỗng); nháp thiếu HĐ gốc -> 422 `parent_contract_id`; nháp sai định dạng -> 422 đúng 4 ô; nháp ma trận dở (tuyến/trọng tải/xe chưa chọn, ô trống) -> lưu được, chỉ giữ 1 dòng đủ danh mục, ô trống = 0; gửi duyệt rỗng -> 422 min km / mẫu in / vehicles / roads; gửi đủ -> status 2. Route lookup khớp đúng controller, trả dữ liệu.
- Chưa kiểm: giao diện trên trình duyệt (thêm / xoá cột-dòng, popup tuyến, select trong bảng cuộn).
- Khác ERP (có chủ đích): chặn chọn trùng tuyến (ERP cho trùng — trùng thì Final ghi đè theo khoá tuyến); HĐ gốc vẫn nạp sẵn khung + giá Final như trước (ERP để ma trận trống khi chọn HĐ).

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12671 (ma trận phụ lục thêm/xoá loại xe - trọng tải - tuyến như ERP; Lưu nháp chỉ bắt buộc HĐ gốc)
Đang làm dở:
Bước tiếp theo: user mở trình duyệt kiểm form /transport/delivery-contracts/annex/create?parent_id=...; deploy dev
Blocked:

## Redmine #12672 — 10/12/2026 (@khoipv)

- [x] (1) Danh sách thiếu hành động so với ERP (`searchData` addColumn action): ERP mọi trạng thái đều có In / In bảng kê / **Xuất bảng kê** (+ Tạo phụ lục / Sửa / Sửa phụ lục / Xóa theo can*). HRM thiếu "Xuất bảng kê" (Excel ma trận giá cước 1 HĐ — ERP `exportList` + `DeliveryContractDetailExcel`). Thêm BE `GET /{id}/export-detail` + hành động dòng + nút màn chi tiết.
- [x] (2) Chi tiết HĐ: cột "Dung lượng" file đính kèm trống — `V2BaseAttachmentSection` chỉ có dung lượng file đã lưu khi truyền `sizes-url`. Thêm BE `GET /{id}/attachment-sizes` (khuôn HandoverRecord, `BillPaymentAttachmentService::sizes`) + truyền `sizes-url` ở chi tiết / form sửa / form phụ lục.
- File BE: `Exports/DeliveryContract/DeliveryContractDetailExcel.php` mới (FromView + letterhead WithDrawings, cột động theo ma trận, km/giá là số + data-format từng ô, viền đến `getHighestDataRow`) + blade `exports/delivery_contract_detail.blade.php`; `DeliveryContractService::exportDetail()` (letterhead như In bảng kê = công ty người tạo, tên file `Bang ke gia cuoc <mã ascii>.xlsx`) + `attachmentUrls()`; Controller `exportDetail` / `attachmentSizes` (canSee -> 404); route `GET /{id}/export-detail` (checkPermission export) + `GET /{id}/attachment-sizes`.
- File FE: `api.js` (`exportDetailExcel`, `attachmentSizesUrl`); `DeliveryContractList.vue` hành động dòng "Xuất bảng kê" (quyền Xuất Excel, mọi trạng thái); `_id/index.vue` nút "Xuất Excel" (trước xuất 1 dòng danh sách) -> "Xuất bảng kê" + `sizes-url`; `ContractForm.vue` / `AnnexForm.vue` truyền `sizes-url` khi sửa.
- Kiểm: `php -l` + compile 4 file Vue/api.js sạch; route khớp đúng controller + middleware. Tinker (transaction rollback, HĐVC-00065 gắn tạm 2 loại xe / 3 trọng tải / 2 tuyến + 1 file): Excel ra tiêu đề 2 tầng gộp đúng (C5:D5), dòng "Giá cước vượt trội", ô số kiểu n `#,##0` / `#,##0.##`, cột A=40 B=10 còn lại 16, có 1 drawing logo, viền dừng ở dòng cuối dữ liệu; `attachment-sizes` trả `{url: 12526}`. Local không có HĐ nào có ma trận / file thật.
- Chưa kiểm: trình duyệt (menu hành động dòng, cột Dung lượng hiện số, tải file).

### Checkpoint — 10/12/2026
Vừa hoàn thành: #12672 (Xuất bảng kê ở danh sách + chi tiết như ERP; cột Dung lượng file đính kèm)
Đang làm dở:
Bước tiếp theo: user mở trình duyệt kiểm /transport/delivery-contracts/all (menu dòng) + chi tiết 97 (Dung lượng); deploy dev
Blocked:
