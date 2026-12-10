# Plan — Yêu cầu kiểm tra sửa chữa – bảo hành

## Phase 1 — Backend

### BE
- [x] Entity `WarrantyRepairRequest` (bảng `warranty_repair_requests`) — 9 trạng thái, accessor `canEdit/canHandleRequest/canTransferDepartmentReception/isCanDelete`, `generateCode()`
- [x] Entity `WarrantyRepairRequestProduct` (bảng `warranty_repair_request_products`)
- [x] `WarrantyRepairRequestService` — `list()` 3 tab + bộ lọc, `store/update/delete`, `syncProducts()`, `reject()`, `transferDepartmentReception()`
- [x] `WarrantyRepairRequestRequest` (FormRequest) — required theo `status` (Lưu nháp vs Gửi yêu cầu)
- [x] `WarrantyRepairRequestResource` + `WarrantyRepairRequestListResource`
- [x] `WarrantyRepairRequestController` — index/show/store/update/delete/reject/transfer/options/export/print
- [x] ~~API tra thiết bị của khách hàng~~ — DÙNG LẠI endpoint có sẵn `GET /v1/assign/customers/{id}/equipment` (`CustomerManagerService::equipmentList`, đủ 3 nguồn + serial), không viết mới
- [x] Routes `/v1/customer-care/warranty-repair-requests` + middleware checkPermission
- [x] Thêm 4 quyền vào `PermissionsTableSeeder` (id 1177–1180)
- [x] Thông báo khi chuyển "Chờ xử lý" + khi Từ chối (`WarrantyRepairRequestNotifier`, prefix `[YCSCBH]`)
- [x] Export Excel danh sách (`WarrantyRepairRequestExport`)
- [x] In 1 phiếu + In danh sách bằng mẫu ERP 277/278 (`WarrantyRepairRequestPrintService`)
- [x] Upload file đính kèm của dòng thiết bị lên S3 (`POST /upload-attachment`, thư mục `wr_requests` như ERP)

## Phase 2 — Frontend

### FE
- [x] Màn danh sách `pages/customer-care/warranty-repair-requests/index.vue` — 3 tab + filter + cột + hành động
- [x] Form dùng chung `components/WarrantyRepairRequestForm.vue` (tạo/sửa/chi tiết) + 3 màn mỏng `create.vue` / `_id/edit.vue` / `_id/index.vue`
- [x] Popup chọn khách hàng — DÙNG LẠI `components/modals/ChooseErpCustomerModal.vue` (modal global), không tự dựng
- [x] Bảng "II – Danh mục trang thiết bị hiện có của khách hàng" ngay trong form (như ERP), nguồn `assign/customers/{id}/equipment`
- [x] Người liên hệ: select từ `customer.contacts` (pattern Dự án TKT), không tạo popup riêng
- [x] Popup Chuyển phòng tiếp nhận + popup Từ chối (dựng trên `V2BaseModal`)
- [x] Cột File đính kèm trong bảng thiết bị (upload ngay khi chọn, hiện link + nút bỏ file)
- [x] Màn In phiếu (`_id/print.vue`, mẫu ERP 277) + In danh sách (`print.vue`, mẫu ERP 278, khổ ngang)
- [x] Thêm menu vào `components/subsystem-menu/sale-hub.js`

## Phase 3 — Sửa sau khi test thật (18/08)

### BE
- [x] **Quyền chuyển hẳn sang HRM** (user chốt): tạo 4 quyền guard `api` id 1177–1180, không dùng bản quyền ERP cùng tên
- [x] Sửa lỗi kiểm quyền: `auth()->user()` là `TpEmployee` **không có trait `HasRoles`** → `->can()` luôn false; thay bằng `Support/WarrantyRepairPermission` (nạp qua `Modules\Timesheet\Entities\Employee`)
- [x] `GET /options` trả thêm cờ `can_handle` để FE mở tab "Chờ xử lý"
- [x] Thêm `GET /customer-info/{customerId}` — người liên hệ / nơi giao nhận / loại hình tổ chức, thay cho `assign/customers/{id}` (endpoint đó gate bằng quyền ERP → 403)
- [x] `POST /upload-attachment` (S3, thư mục `wr_requests` như ERP)
- [x] In danh sách: "Thời gian: Tất cả" khi không lọc ngày (ERP in ra dấu `-` trơ)

### FE
- [x] Sửa lỗi **select2 mất liên kết khi options nạp bất đồng bộ** (Người liên hệ / Địa chỉ sửa chữa / Serial) — thêm `:key` để dựng lại component khi options về
- [x] Đổi form sang endpoint `customer-info` của chính màn
- [x] Bổ sung nút "Tạo phiếu xử lý yêu cầu" ở footer màn chi tiết cho khớp màn danh sách
- [x] Cột File đính kèm trong bảng thiết bị

## Phase 4 — Đặt đúng phân hệ (19/08)

User chốt: menu **đã có sẵn** ở CSKH → Kiểm tra bảo hành sửa chữa → Yêu cầu kiểm tra sửa chữa - bảo hành,
không tạo mục mới; code phải nằm đúng module tương ứng.

- [x] Chuyển 11 file BE `Modules/CustomerCare` → **`Modules/Sale`** (đổi namespace)
- [x] Chuyển route sang `Modules/CustomerCare/Routes/api.php`, prefix **`/v1/customer-care/warranty-repair-requests`** (thêm `middleware auth:api` cho group Sale vốn còn trống)
- [x] Chuyển 9 file FE `pages/customer-care/...` → **`pages/customer-care/warranty-repair-requests/`**; đổi hết đường dẫn API/link/`localStorageKey`/`columnScreenKey`
- [x] Gỡ mục menu tự thêm ở `customer-care.js`; nối `link` vào mục CÓ SẴN trong `sale-hub.js`
- [x] Deep-link thông báo đổi sang `/customer-care/warranty-repair-requests/{id}`
- [x] Quyền đổi `type` 24 (CSKH) → **23 (Bán hàng)**, group `Yêu cầu sửa chữa - bảo hành` (sửa cả seeder lẫn 4 bản ghi trên DB)
- [x] Test lại sau khi chuyển: 6 endpoint `/v1/sale/...` = 200 · route cũ `/v1/customer-care/...` = 404 · FE 3 tab + chi tiết chạy, 0 lỗi console · bấm từ menu Bán dịch vụ điều hướng đúng

## Phase 5 — Chuẩn hoá V2Base (19/08)

Rà lại theo câu hỏi của user: màn có dùng đủ component `V2Base*` chưa. Kết quả: **CHƯA** — còn
14 chỗ HTML thô. Đã thay hết:

### FE
- [x] `<input class="form-control">` (Khách hàng, Người liên hệ, SĐT, Địa chỉ, Loại hình tổ chức) → `V2BaseInput` + `disabled`
- [x] `<label class="v2-label">…<span class="text-danger">*</span>` (7 chỗ) → `V2BaseLabel required` (tự render `*` + icon ⓘ tooltip từ từ điển)
- [x] `<button class="btn btn-outline-secondary">` (kính lúp chọn KH) → `V2BaseIconButton`
- [x] `<button class="btn btn-link">` (Nhập serial tạm) → `V2BaseButton quaternary size="xs"`
- [x] `<input type="file">` + `<label class="btn">` tự dựng → `V2BaseFile` (không bật `autoUpload` vì phải vào đúng thư mục `wr_requests` như ERP)
- [x] **Lỗi thật**: upload trả **401** — `$axios` không tự gắn `Authorization`; đã tự đính token

### Tài sản chung
- [x] Bổ sung mục **1b** vào `.claude/skills/form-validate/SKILL.md`: bảng tra HTML thô → `V2Base*`, lý do (mixin `v2ValidateMixin`, kiểu ô khoá dùng chung, `V2BaseLabel` tự gắn tooltip), cảnh báo `$axios` 401, và lệnh grep tự kiểm
- [x] Bổ sung gạch đầu dòng tương ứng vào `CLAUDE.md`

Kiểm chứng: grep element thô → **0 kết quả**; 9 file `.vue` compile sạch; test trình duyệt: ô khoá
ra đúng `#f1f5f9`/`#475569`/opacity 1/`not-allowed`, 5 nhãn có dấu `*`, upload file lên đúng
`wr_requests/` và gỡ file chạy đúng.

## Phase 6 — Bỏ tab ở màn danh sách (19/08)

User hỏi "sao phải tách thành các tab, ERP có làm vậy đâu". Kiểm tra lại ERP: **đúng, ERP không có
tab** — 1 màn danh sách duy nhất, menu trỏ `?type=all`; `waiting_handle` không có mục menu (chỉ là
link Quay lại từ form); `all.blade.php` là code chết. Tôi đã tự suy 3 tab từ tham số `type`.

- [x] FE: gỡ `V2BaseTabNavigation` + `presetTabs` + `handlePresetChange`; `filters.type` cố định `'all'`
- [x] BE: đổi mặc định `type` từ `index` → **`all`** (đúng thứ menu ERP trỏ tới); đổi tên hằng `TAB_*` → `SCOPE_*` kèm ghi chú "KHÔNG phải 3 tab"
- [x] Gỡ `canHandle()` + cờ `can_handle` ở `/options` (chỉ phục vụ tab, giờ thành code chết)
- [x] Kiểm chứng: không gửi `type` và `type=all` đều ra 5.365 phiếu; lọc *Người yêu cầu = tôi* ra đúng con số của tab "Phiếu của tôi" cũ; màn hết thanh tab, 0 lỗi console

## Phase 7 — Đối chiếu 1:1 với ERP + nhận `?type=` (19/08)

User hỏi "làm như hiện tại đã đạt như ERP chưa, truyền thêm param như ERP được không". Đối chiếu
`index.blade.php` của ERP → phát hiện **thiếu 2 ô lọc** và **FE bỏ qua query `?type=`**.

### BE
- [x] `/options` trả thêm `provinces` (45 tỉnh — ERP dùng `Province::getForSelect()`) và `scope` (`is_all_company`/`is_company`/`is_department` — ERP truyền `is_big_boss`/`is_boss`/`is_manager`)
- [x] `scopeFlags()` ở service, đọc chung `can()` với `applyScope`

### FE
- [x] Thêm ô lọc **Tỉnh/TP** (BE đã hỗ trợ `province_id` từ đầu, FE chưa khai)
- [x] Thêm khối **Công ty – Phòng ban** (`V2BaseCompanyDepartmentFilter`), chỉ hiện theo phạm vi quyền BE trả về — đúng `search_by_info` của ERP
- [x] **Nhận `?type=` từ URL** (`applyQueryType()`, whitelist `index`/`all`/`waiting_handle`), query THẮNG bộ lọc đã lưu trong localStorage; "Làm mới" giữ nguyên phạm vi đang xem

Kiểm chứng: `?type=waiting_handle` → API gửi đúng `type=waiting_handle`; 3 giá trị `type` +
`province_id` + `company_id` + `department_id` đều lọc ra số liệu đúng; bộ lọc hiện đủ 9 ô khớp ERP.

### Còn khác ERP (có chủ ý, đã ghi ở design.md)
- Ô "Mã phiếu" riêng của ERP → gộp vào **ô tìm nhanh** (BE lọc `code` OR `customer_name`)
- 4 cột ERP hiện sẵn (Địa chỉ sửa chữa, Ngày xử lý, Người xử lý) → **ẩn mặc định**, user tự bật ở Cấu hình cột (skill list-page mục 6)
- Thêm cột "Ngày gửi yêu cầu" và hành động "Từ chối" ngay trên dòng (ERP để nút này trong màn form)

## Phase 8 — Rà toàn bộ skill list-page (19/08)

User chỉ ra 4 chỗ chưa tuân thủ skill. Rà lại `.claude/skills/list-page/SKILL.md` từng mục:

### Đã sửa
- [x] **Mục 6 — bộ cột mặc định sai**: đang hiện 8 cột (có "Tên thiết bị liên quan"). Skill: STT · Mã · Tên · Người tạo · Ngày tạo · Trạng thái · Hành động (+ Khách hàng là ngoại lệ). → còn **7 cột**, cột nghiệp vụ chuyển sang `isVisible: false`
- [x] **Mục 6 — thiếu Người tạo / Ngày tạo**: 2 cột này đang mang nhãn nghiệp vụ "Người yêu cầu"/"Ngày yêu cầu" → đổi về đúng nhãn chuẩn
- [x] **Mục 6 — thiếu hẳn Người cập nhật / Ngày cập nhật**: BE `ListResource` bổ sung `updater_name` + `updated_at` (eager load `updater.info`), FE khai 2 cột (ẩn mặc định)
- [x] **Mục 14b — Xuất file phải hỏi chọn trường**: đang tải thẳng bằng `WarrantyRepairRequestExport` cứng cột → **xoá class đó**, chuyển sang `ExportColumnRegistry` + `DynamicExport` dùng chung + `exportFieldsMixin` + `ExportFieldsModal`. Thêm khối `warranty_repair_requests` (13 cột) vào registry
- [x] **Ô tìm nhanh thiếu**: BE chỉ tìm mã phiếu + tên KH → thêm **tên người tạo** (dùng `EXISTS`, không join, theo cảnh báo của skill); placeholder cập nhật thành "Tìm theo mã phiếu, tên khách hàng, người tạo"
- [x] **Mục 3b — thiếu sắp xếp theo ĐỘ KHỚP**: bổ sung `applyRelevanceOrder()` (khuôn `CustomerService`), chấm điểm Mã phiếu + Tên KH, đủ 4 chốt bắt buộc (bỏ qua khi user bấm sort · chỉ chạy khi từ khoá ≥ 2 ký tự · `id DESC` cuối cùng · không chấm trường ở bảng khác)

Kiểm chứng: cột mặc định ra đúng 7; xuất file mở popup, request gửi `fields=` đúng thứ tự tick,
BE trả file đúng cột đã chọn; tìm "HYUNDAI" → dòng khớp sát lên đầu; bấm sort cột thì tôn trọng
sort; từ khoá 1 ký tự thì về sắp theo ngày tạo. 0 lỗi console.

### ⚠️ Nêu ra, chưa xử lý — xuất TOÀN BỘ chậm
`DynamicExport` dùng `FromView` (dựng HTML rồi convert). Với **5.365 dòng × 13 cột mất ~10,8s**
(chuẩn bị dữ liệu chỉ 1,8s — 9s còn lại là render view). Có lọc thì nhanh: 106 dòng = 0,7s,
61 dòng = 0,37s. Vượt ngưỡng 2s của CLAUDE.md → cần user chốt hướng (giới hạn số dòng / chuyển
`FromCollection` cho màn lớn / chạy queue).

## Phase 9 — Xuất file theo đúng khuôn màn Khách hàng (19/08)

User hỏi "xuất excel đã làm giống ở khách hàng chưa" — **chưa**: tôi để BE dựng file, màn Khách
hàng chia nhỏ API và dựng file ở FE. Đã làm giống + ghi thành nguyên tắc chung.

### BE
- [x] `GET /customer-care/warranty-repair-requests/export-rows` — trả `{ headings, widths, rows, total, page, limit }` theo trang, `rows` là mảng ô ĐÃ MAP SẴN; cột lấy qua `ExportColumnRegistry::resolve()` (dùng chung whitelist với popup chọn trường); trần `limit` 5.000
- [x] `exportRows()` ở service; giữ nguyên endpoint `/export` (BE dựng file) để đối chiếu

### FE
- [x] `utils/export/listExportFile.js` — bản DÙNG CHUNG rút từ `customerExportFile.js` (màn KH có thêm CSV/PDF + letterhead nên giữ riêng): tải tuần tự từng trang, trần vòng lặp, thoát khi trang rỗng, dựng Excel bằng ExcelJS (import động), báo tiến độ 2 giai đoạn
- [x] Màn dùng `exportListFile(...)` thay `downloadExcel`; thêm dòng tiến độ `.export-progress` + khoá nút khi đang xuất

### Tài sản chung
- [x] Thêm **mục 14c** vào `.claude/skills/list-page/SKILL.md`: ngưỡng 2s, bảng số đo thật, hạ tầng dùng, 6 chốt bắt buộc (tuần tự · trần vòng lặp · xoá page/limit · 0 dòng không tạo file · giữ endpoint cũ · dòng tiến độ) và điểm yếu cố hữu
- [x] Thêm gạch đầu dòng tương ứng vào mục Hiệu năng của `CLAUDE.md`

Kiểm chứng trên trình duyệt: 3 lượt gọi `export-rows` (page 1-3 × 2.000 dòng, mỗi lượt ~1,2s) →
**~4s** thay vì 10,8s; file tải về 5.365 dòng × 14 cột, có tiêu đề, header nền xám, đóng băng dòng
tên cột (A3), tự lọc (A2:N2); toast "Xuất Excel thành công".

## Phase 10 — Sửa màn in bị hở đầu trang (19/08)

User báo trang in `/customer-care/warranty-repair-requests/print` hở 1 dải phía trên. Đo trên trình duyệt:

| Nguồn | Cao |
| --- | --- |
| `.navbar-custom` (topbar, chỉ hiện tên user trên nền gradient xanh) | 60px |
| `.content-page { padding-top: 70px }` | 70px |
| `.container.mt-3` | 16px |
| **Tổng** | **~136px** đẩy tờ giấy xuống |

Nguyên nhân: tôi copy khuôn từ `pages/finance/product-import-requests/_id/print.vue` — màn đó khai
`layout: 'default-sidebar'`, tức bọc trang in trong lớp vỏ ứng dụng.

- [x] Thêm `layouts/print.vue` — không topbar/sidebar, nền trắng, vẫn `@import` SCSS chung để `V2Base*` hiển thị đúng
- [x] 2 màn in của feature đổi sang `layout: 'print'`
- [x] Thêm **mục 2b** vào `.claude/skills/print-page/SKILL.md`: bắt buộc `layout: 'print'`, bảng đo chiều cao thừa, cảnh báo đừng bù `margin-top` âm, và 2 lệnh console tự kiểm

Bỏ topbar xong VẪN còn 16px xám ở đầu — nguyên nhân thứ 2: **margin collapsing**. `margin-top`
của `.container.mt-3` tràn ra ngoài, đẩy cả layout xuống và để lộ nền `body` (#f5f6f8).
- [x] `.print-layout { display: flow-root }` — tạo BFC, margin con nằm gọn trong vùng trắng
      (KHÔNG dùng `overflow: auto`: trang in rất dài, sẽ đẻ thanh cuộn lồng nhau)
- [x] `body:has(.print-layout) { background: #fff }` — chặn nền xám lộ khi cuộn quá đáy / trang ngắn

Kiểm chứng: cả 2 màn in (1 phiếu + danh sách) — `.navbar-custom` không còn; `.print-layout` bắt đầu
ở **y = 0**; lấy mẫu `elementFromPoint` tại y = 0/5/10/15 đều ra `.print-layout` nền
`rgb(255,255,255)`; `body` cũng trắng; 0 lỗi console.

⚠️ **Không sửa đại trà**: rà thấy ~24 màn `print.vue` khác trong repo cũng khai `default-sidebar`
hoặc không khai layout (rơi về `default`) → đều hở như vậy. Đã ghi vào skill để team sửa dần khi
đụng vào từng màn, KHÔNG tự sửa hàng loạt màn của người khác.

## Phase 11 — Khối ký tên bị dồn về trái (19/08)

User báo `NGƯỜI YÊU CẦU / TRƯỞNG PHÒNG YÊU CẦU / PHÒNG NHẬN YÊU CẦU / BAN GIÁM ĐỐC` không ngang
hàng. Đo bằng `getBoundingClientRect` (preview) + iframe khổ in (skill print-page mục 7):

| Bảng | Rộng (preview) |
| --- | --- |
| 4 bảng thân phiếu | 1110px |
| **bảng ký** | **827px** — hụt 283px, co về trái |

Nguyên nhân nằm trong MẪU IN của ERP, không phải code màn:
1. `<table class="block no-border" style="width:827px">` — khổ giấy cứng của ERP.
2. Snippet chuẩn chỉ ép `table:not(.no-border) { width:100% }`, mà bảng ký CÓ `.no-border` nên bị loại trừ.
3. 4 ô `width:20%` = 80%, thiếu 20%.

- [x] Ép `#content table.block { width:100%; table-layout:fixed }` + `td { width:auto }` — khai ở CẢ `options.styles` (cửa sổ in) lẫn `<style scoped>` (bản xem trước)
- [x] Áp cho cả 2 màn in cho đồng nhất (mẫu danh sách đang `width:100%` nên chưa lệch, nhưng phòng khi mẫu bị sửa)
- [x] Thêm **mục 3b** + 1 dòng vào bảng "Checklist debug nhanh" của `.claude/skills/print-page/SKILL.md`

⚠️ Bẫy khi sửa: comment CSS đặt trong template literal của `options.styles` **không được chứa dấu
backtick** — đứt chuỗi, cả file không compile.

Kiểm chứng — preview: bảng ký 1110px = thân phiếu, 4 ô chia đều 278px, cùng `top`.
Khổ in (iframe 190mm): bảng ký 683px = khung in = thân phiếu, 4 ô đều 171px, tràn mép phải = 0.

## Phase 12 — Cấp quyền tk namdangit + test toàn diện (19/08)

Cấp đủ 4 quyền cho `namdangit@gmail.com` (employee id 13, role `Super admin` id 18 +
`Quyền giám đốc kinh doanh`) rồi test lại toàn bộ. **Tìm ra 3 lỗi thật:**

### Lỗi 1 — `hasRole('Super Admin')` không bao giờ khớp
DB gộp có 2 role gần giống: id 18 `Super admin` (guard `api`, HRM) và id 100002 `Super Admin`
(guard `web`, ERP). Tôi so theo TÊN chữ hoa → trượt **im lặng**, nhánh bỏ qua điều kiện phòng ban
không bao giờ chạy.
- [x] Đổi sang dò theo **role id 18** (`WarrantyRepairPermission::SUPER_ADMIN_ROLE_ID`), đúng khuôn `Modules/Finance/Entities/ProductTransferRequest`

### Lỗi 2 — `canTransferDepartmentReception()` lệch ERP
Tôi thêm nhánh Super admin vào đây, nhưng ERP **không có** → Super admin chuyển được phiếu của
phòng khác. Test thật đã chuyển nhầm 1 phiếu sang phòng 51.
- [x] Bỏ nhánh Super admin; chỉ `canHandleRequest()` mới có (đúng ERP)

### Lỗi 3 — thiếu validate serial của ERP
ERP: dòng thiết bị KHÔNG chọn `serial_id` thì `serial` **bắt buộc**. FormRequest của tôi để
`nullable` cả 2 → gửi phiếu không serial vẫn lọt.
- [x] Thêm rule theo từng dòng (`productsWithoutSerialId()`), chỉ áp khi GỬI (lưu nháp vẫn để trống được)

### Đã test (tk namdangit, 15 nhóm kịch bản)
BE: 3 phạm vi `type` · options (9 trạng thái / 87 phòng / 45 tỉnh / scope) · 10 bộ lọc · 3 kiểu
sắp xếp · lưu nháp · gửi duyệt thiếu trường (422, 6 lỗi) · gửi duyệt đủ · sửa phiếu đã gửi (423) ·
xoá phiếu đã gửi (chặn) · chuyển phòng trùng (chặn) / phòng khác (OK) / trái phòng (chặn) · từ chối
thiếu lý do (422) / có lý do (về Đang tạo) · in 1 phiếu + in danh sách (hết placeholder) ·
export-rows (0,27s, lọc cột OK) · customer-info · chi tiết · xoá phiếu nháp.

FE: đăng nhập đúng DNS Admin · 7 cột + 9 ô lọc · hành động theo quyền · tạo mới đầy đủ qua giao
diện (popup KH → chọn thiết bị → chọn serial → gửi duyệt) → ra phiếu `Chờ xử lý` · lỗi serial hiện
đúng trong dòng thiết bị.

Dữ liệu test đã dọn sạch: 5.625 phiếu = đúng số gốc, 0 phiếu test còn sót.

## Phase 13 — Số hành động lệch ERP (19/08)

User so cùng 1 bản ghi giữa ERP và HRM thấy số hành động khác nhau. Đối chiếu
`WarrantyRepairRequestsController::searchData` của ERP:

- [x] **Lỗi gate**: ERP gate nút "Chuyển phòng tiếp nhận" bằng `canHandelRequest()` (y hệt nút "Tạo phiếu xử lý" — 2 khối `if` giống nhau), KHÔNG phải `canTransferDepartmentReception()`. Hàm đó trong ERP là **CODE CHẾT: 0 nơi gọi** (đã grep toàn `app/` + `resources/`). Guard endpoint transfer và footer màn form cũng dùng `canHandelRequest()`.
  → `canTransferDepartmentReception()` / `canReject()` của HRM đổi thành **alias** của `canHandleRequest()`; truyền sẵn cờ `has_handle_request` để không phát sinh query.
- [x] **Vị trí nút Từ chối** — ERP đặt ở footer màn form, danh sách chỉ 5 nút; skill HRM đòi 2 màn khớp nhau. **User chốt: giữ ở CẢ 2 nơi** (theo skill). Ghi vào design.md mục "Quyết định đã chốt".

Kiểm chứng — cùng phiếu `TPE.YCSCBH.26.005682` (Chờ xử lý, gửi về phòng của tài khoản):
- API: 3 cờ `is_can_handle_request` / `is_can_transfer_department` / `is_can_reject` giờ **luôn bằng nhau** (kiểm 8 dòng, 0 dòng lệch).
- Danh sách: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động**.
- Chi tiết: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động** (+ Quay lại do V2Footer tự render).

## Phase 14 — Khối nhóm dùng chung component (19/08)

User yêu cầu 3 khối ("Thông tin khách hàng", "I – Danh sách thiết bị…", "II – Danh mục trang thiết
bị…") dùng chung component như mục **"Địa chỉ giao hàng"** của `/assign/customers/{id}`.

Rà ra: khuôn đó **chưa phải component** — markup `card > card-header.section-header > h6` cùng khối
SCSS đang bị **copy-paste ở 35 file**.

- [x] Tạo `components/V2BaseFormSection.vue` — prop `title`, slot `#title` (tiêu đề cần markup riêng), slot `#actions` (nút/ô tìm bên phải), slot mặc định cho nội dung; bê nguyên CSS `.card-header.section-header` kèm ghi chú vì sao
- [x] Áp cho cả 3 khối của màn; khối II giữ nguyên ô tìm + 2 nút qua `#actions`
- [x] Thêm **mục 1c** vào `.claude/skills/form-validate/SKILL.md` + 1 gạch đầu dòng vào `CLAUDE.md`
- [x] KHÔNG sửa 35 màn cũ (quy tắc team) — ghi rõ "sửa dần khi có dịp đụng vào"

- [x] **Bảng trong form thừa khoảng trắng**: `assets/scss/default.scss` ép `.table-responsive { min-height: 50vh }` cho MỌI bảng → phiếu 1 thiết bị bảng chỉ 118px mà khung bị kéo lên 429px, thừa **311px trống có viền**. Ghi đè cục bộ `.v2-form-table-wrap { min-height: 0 }` (KHÔNG sửa rule global). Khối I: **517px → 213px**; khung vẫn nở đúng khi bảng dài (17 dòng → 1183px, không cắt, không cuộn).
- [x] **Padding dọc ô bảng**: Bootstrap để `.table td/th { padding: .75rem }` = 12,8px trên/dưới → dòng cao 81px dù chữ 1-2 dòng. Bóp còn **4px** (giữ ngang 8px). Khối I: 213px → **187px**, dòng **81px → 64px**; chữ không cắt, ô nhập trong bảng không méo (input 32px / textarea 53px giữ nguyên). Đã ghi cái bẫy này vào skill `form-validate` mục 1c.

Kiểm chứng: đo `getComputedStyle` khối của màn tôi vs mục "Địa chỉ giao hàng" màn khách hàng —
**trùng từng thuộc tính**: nền `rgb(255,255,255)` · viền dưới `rgb(229,231,235)` · padding-left
`10px` · h6 `14px` / `rgb(31,41,55)` / `700`. Màn chi tiết 2 khối, màn tạo mới 3 khối, 0 lỗi console.

## Checkpoint

### Phase 3 — Sửa sau khi test thật (18/08)

### BE
- [x] **Quyền chuyển hẳn sang HRM** (user chốt): tạo 4 quyền guard `api` id 1177–1180, không dùng bản quyền ERP cùng tên
- [x] Sửa lỗi kiểm quyền: `auth()->user()` là `TpEmployee` **không có trait `HasRoles`** → `->can()` luôn false; thay bằng `Support/WarrantyRepairPermission` (nạp qua `Modules\Timesheet\Entities\Employee`)
- [x] `GET /options` trả thêm cờ `can_handle` để FE mở tab "Chờ xử lý"
- [x] Thêm `GET /customer-info/{customerId}` — người liên hệ / nơi giao nhận / loại hình tổ chức, thay cho `assign/customers/{id}` (endpoint đó gate bằng quyền ERP → 403)
- [x] `POST /upload-attachment` (S3, thư mục `wr_requests` như ERP)
- [x] In danh sách: "Thời gian: Tất cả" khi không lọc ngày (ERP in ra dấu `-` trơ)

### FE
- [x] Sửa lỗi **select2 mất liên kết khi options nạp bất đồng bộ** (Người liên hệ / Địa chỉ sửa chữa / Serial) — thêm `:key` để dựng lại component khi options về
- [x] Đổi form sang endpoint `customer-info` của chính màn
- [x] Bổ sung nút "Tạo phiếu xử lý yêu cầu" ở footer màn chi tiết cho khớp màn danh sách
- [x] Cột File đính kèm trong bảng thiết bị

## Phase 4 — Đặt đúng phân hệ (19/08)

User chốt: menu **đã có sẵn** ở CSKH → Kiểm tra bảo hành sửa chữa → Yêu cầu kiểm tra sửa chữa - bảo hành,
không tạo mục mới; code phải nằm đúng module tương ứng.

- [x] Chuyển 11 file BE `Modules/CustomerCare` → **`Modules/Sale`** (đổi namespace)
- [x] Chuyển route sang `Modules/CustomerCare/Routes/api.php`, prefix **`/v1/customer-care/warranty-repair-requests`** (thêm `middleware auth:api` cho group Sale vốn còn trống)
- [x] Chuyển 9 file FE `pages/customer-care/...` → **`pages/customer-care/warranty-repair-requests/`**; đổi hết đường dẫn API/link/`localStorageKey`/`columnScreenKey`
- [x] Gỡ mục menu tự thêm ở `customer-care.js`; nối `link` vào mục CÓ SẴN trong `sale-hub.js`
- [x] Deep-link thông báo đổi sang `/customer-care/warranty-repair-requests/{id}`
- [x] Quyền đổi `type` 24 (CSKH) → **23 (Bán hàng)**, group `Yêu cầu sửa chữa - bảo hành` (sửa cả seeder lẫn 4 bản ghi trên DB)
- [x] Test lại sau khi chuyển: 6 endpoint `/v1/sale/...` = 200 · route cũ `/v1/customer-care/...` = 404 · FE 3 tab + chi tiết chạy, 0 lỗi console · bấm từ menu Bán dịch vụ điều hướng đúng

## Phase 5 — Chuẩn hoá V2Base (19/08)

Rà lại theo câu hỏi của user: màn có dùng đủ component `V2Base*` chưa. Kết quả: **CHƯA** — còn
14 chỗ HTML thô. Đã thay hết:

### FE
- [x] `<input class="form-control">` (Khách hàng, Người liên hệ, SĐT, Địa chỉ, Loại hình tổ chức) → `V2BaseInput` + `disabled`
- [x] `<label class="v2-label">…<span class="text-danger">*</span>` (7 chỗ) → `V2BaseLabel required` (tự render `*` + icon ⓘ tooltip từ từ điển)
- [x] `<button class="btn btn-outline-secondary">` (kính lúp chọn KH) → `V2BaseIconButton`
- [x] `<button class="btn btn-link">` (Nhập serial tạm) → `V2BaseButton quaternary size="xs"`
- [x] `<input type="file">` + `<label class="btn">` tự dựng → `V2BaseFile` (không bật `autoUpload` vì phải vào đúng thư mục `wr_requests` như ERP)
- [x] **Lỗi thật**: upload trả **401** — `$axios` không tự gắn `Authorization`; đã tự đính token

### Tài sản chung
- [x] Bổ sung mục **1b** vào `.claude/skills/form-validate/SKILL.md`: bảng tra HTML thô → `V2Base*`, lý do (mixin `v2ValidateMixin`, kiểu ô khoá dùng chung, `V2BaseLabel` tự gắn tooltip), cảnh báo `$axios` 401, và lệnh grep tự kiểm
- [x] Bổ sung gạch đầu dòng tương ứng vào `CLAUDE.md`

Kiểm chứng: grep element thô → **0 kết quả**; 9 file `.vue` compile sạch; test trình duyệt: ô khoá
ra đúng `#f1f5f9`/`#475569`/opacity 1/`not-allowed`, 5 nhãn có dấu `*`, upload file lên đúng
`wr_requests/` và gỡ file chạy đúng.

## Phase 6 — Bỏ tab ở màn danh sách (19/08)

User hỏi "sao phải tách thành các tab, ERP có làm vậy đâu". Kiểm tra lại ERP: **đúng, ERP không có
tab** — 1 màn danh sách duy nhất, menu trỏ `?type=all`; `waiting_handle` không có mục menu (chỉ là
link Quay lại từ form); `all.blade.php` là code chết. Tôi đã tự suy 3 tab từ tham số `type`.

- [x] FE: gỡ `V2BaseTabNavigation` + `presetTabs` + `handlePresetChange`; `filters.type` cố định `'all'`
- [x] BE: đổi mặc định `type` từ `index` → **`all`** (đúng thứ menu ERP trỏ tới); đổi tên hằng `TAB_*` → `SCOPE_*` kèm ghi chú "KHÔNG phải 3 tab"
- [x] Gỡ `canHandle()` + cờ `can_handle` ở `/options` (chỉ phục vụ tab, giờ thành code chết)
- [x] Kiểm chứng: không gửi `type` và `type=all` đều ra 5.365 phiếu; lọc *Người yêu cầu = tôi* ra đúng con số của tab "Phiếu của tôi" cũ; màn hết thanh tab, 0 lỗi console

## Phase 7 — Đối chiếu 1:1 với ERP + nhận `?type=` (19/08)

User hỏi "làm như hiện tại đã đạt như ERP chưa, truyền thêm param như ERP được không". Đối chiếu
`index.blade.php` của ERP → phát hiện **thiếu 2 ô lọc** và **FE bỏ qua query `?type=`**.

### BE
- [x] `/options` trả thêm `provinces` (45 tỉnh — ERP dùng `Province::getForSelect()`) và `scope` (`is_all_company`/`is_company`/`is_department` — ERP truyền `is_big_boss`/`is_boss`/`is_manager`)
- [x] `scopeFlags()` ở service, đọc chung `can()` với `applyScope`

### FE
- [x] Thêm ô lọc **Tỉnh/TP** (BE đã hỗ trợ `province_id` từ đầu, FE chưa khai)
- [x] Thêm khối **Công ty – Phòng ban** (`V2BaseCompanyDepartmentFilter`), chỉ hiện theo phạm vi quyền BE trả về — đúng `search_by_info` của ERP
- [x] **Nhận `?type=` từ URL** (`applyQueryType()`, whitelist `index`/`all`/`waiting_handle`), query THẮNG bộ lọc đã lưu trong localStorage; "Làm mới" giữ nguyên phạm vi đang xem

Kiểm chứng: `?type=waiting_handle` → API gửi đúng `type=waiting_handle`; 3 giá trị `type` +
`province_id` + `company_id` + `department_id` đều lọc ra số liệu đúng; bộ lọc hiện đủ 9 ô khớp ERP.

### Còn khác ERP (có chủ ý, đã ghi ở design.md)
- Ô "Mã phiếu" riêng của ERP → gộp vào **ô tìm nhanh** (BE lọc `code` OR `customer_name`)
- 4 cột ERP hiện sẵn (Địa chỉ sửa chữa, Ngày xử lý, Người xử lý) → **ẩn mặc định**, user tự bật ở Cấu hình cột (skill list-page mục 6)
- Thêm cột "Ngày gửi yêu cầu" và hành động "Từ chối" ngay trên dòng (ERP để nút này trong màn form)

## Phase 8 — Rà toàn bộ skill list-page (19/08)

User chỉ ra 4 chỗ chưa tuân thủ skill. Rà lại `.claude/skills/list-page/SKILL.md` từng mục:

### Đã sửa
- [x] **Mục 6 — bộ cột mặc định sai**: đang hiện 8 cột (có "Tên thiết bị liên quan"). Skill: STT · Mã · Tên · Người tạo · Ngày tạo · Trạng thái · Hành động (+ Khách hàng là ngoại lệ). → còn **7 cột**, cột nghiệp vụ chuyển sang `isVisible: false`
- [x] **Mục 6 — thiếu Người tạo / Ngày tạo**: 2 cột này đang mang nhãn nghiệp vụ "Người yêu cầu"/"Ngày yêu cầu" → đổi về đúng nhãn chuẩn
- [x] **Mục 6 — thiếu hẳn Người cập nhật / Ngày cập nhật**: BE `ListResource` bổ sung `updater_name` + `updated_at` (eager load `updater.info`), FE khai 2 cột (ẩn mặc định)
- [x] **Mục 14b — Xuất file phải hỏi chọn trường**: đang tải thẳng bằng `WarrantyRepairRequestExport` cứng cột → **xoá class đó**, chuyển sang `ExportColumnRegistry` + `DynamicExport` dùng chung + `exportFieldsMixin` + `ExportFieldsModal`. Thêm khối `warranty_repair_requests` (13 cột) vào registry
- [x] **Ô tìm nhanh thiếu**: BE chỉ tìm mã phiếu + tên KH → thêm **tên người tạo** (dùng `EXISTS`, không join, theo cảnh báo của skill); placeholder cập nhật thành "Tìm theo mã phiếu, tên khách hàng, người tạo"
- [x] **Mục 3b — thiếu sắp xếp theo ĐỘ KHỚP**: bổ sung `applyRelevanceOrder()` (khuôn `CustomerService`), chấm điểm Mã phiếu + Tên KH, đủ 4 chốt bắt buộc (bỏ qua khi user bấm sort · chỉ chạy khi từ khoá ≥ 2 ký tự · `id DESC` cuối cùng · không chấm trường ở bảng khác)

Kiểm chứng: cột mặc định ra đúng 7; xuất file mở popup, request gửi `fields=` đúng thứ tự tick,
BE trả file đúng cột đã chọn; tìm "HYUNDAI" → dòng khớp sát lên đầu; bấm sort cột thì tôn trọng
sort; từ khoá 1 ký tự thì về sắp theo ngày tạo. 0 lỗi console.

### ⚠️ Nêu ra, chưa xử lý — xuất TOÀN BỘ chậm
`DynamicExport` dùng `FromView` (dựng HTML rồi convert). Với **5.365 dòng × 13 cột mất ~10,8s**
(chuẩn bị dữ liệu chỉ 1,8s — 9s còn lại là render view). Có lọc thì nhanh: 106 dòng = 0,7s,
61 dòng = 0,37s. Vượt ngưỡng 2s của CLAUDE.md → cần user chốt hướng (giới hạn số dòng / chuyển
`FromCollection` cho màn lớn / chạy queue).

## Phase 9 — Xuất file theo đúng khuôn màn Khách hàng (19/08)

User hỏi "xuất excel đã làm giống ở khách hàng chưa" — **chưa**: tôi để BE dựng file, màn Khách
hàng chia nhỏ API và dựng file ở FE. Đã làm giống + ghi thành nguyên tắc chung.

### BE
- [x] `GET /customer-care/warranty-repair-requests/export-rows` — trả `{ headings, widths, rows, total, page, limit }` theo trang, `rows` là mảng ô ĐÃ MAP SẴN; cột lấy qua `ExportColumnRegistry::resolve()` (dùng chung whitelist với popup chọn trường); trần `limit` 5.000
- [x] `exportRows()` ở service; giữ nguyên endpoint `/export` (BE dựng file) để đối chiếu

### FE
- [x] `utils/export/listExportFile.js` — bản DÙNG CHUNG rút từ `customerExportFile.js` (màn KH có thêm CSV/PDF + letterhead nên giữ riêng): tải tuần tự từng trang, trần vòng lặp, thoát khi trang rỗng, dựng Excel bằng ExcelJS (import động), báo tiến độ 2 giai đoạn
- [x] Màn dùng `exportListFile(...)` thay `downloadExcel`; thêm dòng tiến độ `.export-progress` + khoá nút khi đang xuất

### Tài sản chung
- [x] Thêm **mục 14c** vào `.claude/skills/list-page/SKILL.md`: ngưỡng 2s, bảng số đo thật, hạ tầng dùng, 6 chốt bắt buộc (tuần tự · trần vòng lặp · xoá page/limit · 0 dòng không tạo file · giữ endpoint cũ · dòng tiến độ) và điểm yếu cố hữu
- [x] Thêm gạch đầu dòng tương ứng vào mục Hiệu năng của `CLAUDE.md`

Kiểm chứng trên trình duyệt: 3 lượt gọi `export-rows` (page 1-3 × 2.000 dòng, mỗi lượt ~1,2s) →
**~4s** thay vì 10,8s; file tải về 5.365 dòng × 14 cột, có tiêu đề, header nền xám, đóng băng dòng
tên cột (A3), tự lọc (A2:N2); toast "Xuất Excel thành công".

## Phase 10 — Sửa màn in bị hở đầu trang (19/08)

User báo trang in `/customer-care/warranty-repair-requests/print` hở 1 dải phía trên. Đo trên trình duyệt:

| Nguồn | Cao |
| --- | --- |
| `.navbar-custom` (topbar, chỉ hiện tên user trên nền gradient xanh) | 60px |
| `.content-page { padding-top: 70px }` | 70px |
| `.container.mt-3` | 16px |
| **Tổng** | **~136px** đẩy tờ giấy xuống |

Nguyên nhân: tôi copy khuôn từ `pages/finance/product-import-requests/_id/print.vue` — màn đó khai
`layout: 'default-sidebar'`, tức bọc trang in trong lớp vỏ ứng dụng.

- [x] Thêm `layouts/print.vue` — không topbar/sidebar, nền trắng, vẫn `@import` SCSS chung để `V2Base*` hiển thị đúng
- [x] 2 màn in của feature đổi sang `layout: 'print'`
- [x] Thêm **mục 2b** vào `.claude/skills/print-page/SKILL.md`: bắt buộc `layout: 'print'`, bảng đo chiều cao thừa, cảnh báo đừng bù `margin-top` âm, và 2 lệnh console tự kiểm

Bỏ topbar xong VẪN còn 16px xám ở đầu — nguyên nhân thứ 2: **margin collapsing**. `margin-top`
của `.container.mt-3` tràn ra ngoài, đẩy cả layout xuống và để lộ nền `body` (#f5f6f8).
- [x] `.print-layout { display: flow-root }` — tạo BFC, margin con nằm gọn trong vùng trắng
      (KHÔNG dùng `overflow: auto`: trang in rất dài, sẽ đẻ thanh cuộn lồng nhau)
- [x] `body:has(.print-layout) { background: #fff }` — chặn nền xám lộ khi cuộn quá đáy / trang ngắn

Kiểm chứng: cả 2 màn in (1 phiếu + danh sách) — `.navbar-custom` không còn; `.print-layout` bắt đầu
ở **y = 0**; lấy mẫu `elementFromPoint` tại y = 0/5/10/15 đều ra `.print-layout` nền
`rgb(255,255,255)`; `body` cũng trắng; 0 lỗi console.

⚠️ **Không sửa đại trà**: rà thấy ~24 màn `print.vue` khác trong repo cũng khai `default-sidebar`
hoặc không khai layout (rơi về `default`) → đều hở như vậy. Đã ghi vào skill để team sửa dần khi
đụng vào từng màn, KHÔNG tự sửa hàng loạt màn của người khác.

## Phase 11 — Khối ký tên bị dồn về trái (19/08)

User báo `NGƯỜI YÊU CẦU / TRƯỞNG PHÒNG YÊU CẦU / PHÒNG NHẬN YÊU CẦU / BAN GIÁM ĐỐC` không ngang
hàng. Đo bằng `getBoundingClientRect` (preview) + iframe khổ in (skill print-page mục 7):

| Bảng | Rộng (preview) |
| --- | --- |
| 4 bảng thân phiếu | 1110px |
| **bảng ký** | **827px** — hụt 283px, co về trái |

Nguyên nhân nằm trong MẪU IN của ERP, không phải code màn:
1. `<table class="block no-border" style="width:827px">` — khổ giấy cứng của ERP.
2. Snippet chuẩn chỉ ép `table:not(.no-border) { width:100% }`, mà bảng ký CÓ `.no-border` nên bị loại trừ.
3. 4 ô `width:20%` = 80%, thiếu 20%.

- [x] Ép `#content table.block { width:100%; table-layout:fixed }` + `td { width:auto }` — khai ở CẢ `options.styles` (cửa sổ in) lẫn `<style scoped>` (bản xem trước)
- [x] Áp cho cả 2 màn in cho đồng nhất (mẫu danh sách đang `width:100%` nên chưa lệch, nhưng phòng khi mẫu bị sửa)
- [x] Thêm **mục 3b** + 1 dòng vào bảng "Checklist debug nhanh" của `.claude/skills/print-page/SKILL.md`

⚠️ Bẫy khi sửa: comment CSS đặt trong template literal của `options.styles` **không được chứa dấu
backtick** — đứt chuỗi, cả file không compile.

Kiểm chứng — preview: bảng ký 1110px = thân phiếu, 4 ô chia đều 278px, cùng `top`.
Khổ in (iframe 190mm): bảng ký 683px = khung in = thân phiếu, 4 ô đều 171px, tràn mép phải = 0.

## Phase 12 — Cấp quyền tk namdangit + test toàn diện (19/08)

Cấp đủ 4 quyền cho `namdangit@gmail.com` (employee id 13, role `Super admin` id 18 +
`Quyền giám đốc kinh doanh`) rồi test lại toàn bộ. **Tìm ra 3 lỗi thật:**

### Lỗi 1 — `hasRole('Super Admin')` không bao giờ khớp
DB gộp có 2 role gần giống: id 18 `Super admin` (guard `api`, HRM) và id 100002 `Super Admin`
(guard `web`, ERP). Tôi so theo TÊN chữ hoa → trượt **im lặng**, nhánh bỏ qua điều kiện phòng ban
không bao giờ chạy.
- [x] Đổi sang dò theo **role id 18** (`WarrantyRepairPermission::SUPER_ADMIN_ROLE_ID`), đúng khuôn `Modules/Finance/Entities/ProductTransferRequest`

### Lỗi 2 — `canTransferDepartmentReception()` lệch ERP
Tôi thêm nhánh Super admin vào đây, nhưng ERP **không có** → Super admin chuyển được phiếu của
phòng khác. Test thật đã chuyển nhầm 1 phiếu sang phòng 51.
- [x] Bỏ nhánh Super admin; chỉ `canHandleRequest()` mới có (đúng ERP)

### Lỗi 3 — thiếu validate serial của ERP
ERP: dòng thiết bị KHÔNG chọn `serial_id` thì `serial` **bắt buộc**. FormRequest của tôi để
`nullable` cả 2 → gửi phiếu không serial vẫn lọt.
- [x] Thêm rule theo từng dòng (`productsWithoutSerialId()`), chỉ áp khi GỬI (lưu nháp vẫn để trống được)

### Đã test (tk namdangit, 15 nhóm kịch bản)
BE: 3 phạm vi `type` · options (9 trạng thái / 87 phòng / 45 tỉnh / scope) · 10 bộ lọc · 3 kiểu
sắp xếp · lưu nháp · gửi duyệt thiếu trường (422, 6 lỗi) · gửi duyệt đủ · sửa phiếu đã gửi (423) ·
xoá phiếu đã gửi (chặn) · chuyển phòng trùng (chặn) / phòng khác (OK) / trái phòng (chặn) · từ chối
thiếu lý do (422) / có lý do (về Đang tạo) · in 1 phiếu + in danh sách (hết placeholder) ·
export-rows (0,27s, lọc cột OK) · customer-info · chi tiết · xoá phiếu nháp.

FE: đăng nhập đúng DNS Admin · 7 cột + 9 ô lọc · hành động theo quyền · tạo mới đầy đủ qua giao
diện (popup KH → chọn thiết bị → chọn serial → gửi duyệt) → ra phiếu `Chờ xử lý` · lỗi serial hiện
đúng trong dòng thiết bị.

Dữ liệu test đã dọn sạch: 5.625 phiếu = đúng số gốc, 0 phiếu test còn sót.

## Phase 13 — Số hành động lệch ERP (19/08)

User so cùng 1 bản ghi giữa ERP và HRM thấy số hành động khác nhau. Đối chiếu
`WarrantyRepairRequestsController::searchData` của ERP:

- [x] **Lỗi gate**: ERP gate nút "Chuyển phòng tiếp nhận" bằng `canHandelRequest()` (y hệt nút "Tạo phiếu xử lý" — 2 khối `if` giống nhau), KHÔNG phải `canTransferDepartmentReception()`. Hàm đó trong ERP là **CODE CHẾT: 0 nơi gọi** (đã grep toàn `app/` + `resources/`). Guard endpoint transfer và footer màn form cũng dùng `canHandelRequest()`.
  → `canTransferDepartmentReception()` / `canReject()` của HRM đổi thành **alias** của `canHandleRequest()`; truyền sẵn cờ `has_handle_request` để không phát sinh query.
- [x] **Vị trí nút Từ chối** — ERP đặt ở footer màn form, danh sách chỉ 5 nút; skill HRM đòi 2 màn khớp nhau. **User chốt: giữ ở CẢ 2 nơi** (theo skill). Ghi vào design.md mục "Quyết định đã chốt".

Kiểm chứng — cùng phiếu `TPE.YCSCBH.26.005682` (Chờ xử lý, gửi về phòng của tài khoản):
- API: 3 cờ `is_can_handle_request` / `is_can_transfer_department` / `is_can_reject` giờ **luôn bằng nhau** (kiểm 8 dòng, 0 dòng lệch).
- Danh sách: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động**.
- Chi tiết: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động** (+ Quay lại do V2Footer tự render).

## Phase 14 — Khối nhóm dùng chung component (19/08)

User yêu cầu 3 khối ("Thông tin khách hàng", "I – Danh sách thiết bị…", "II – Danh mục trang thiết
bị…") dùng chung component như mục **"Địa chỉ giao hàng"** của `/assign/customers/{id}`.

Rà ra: khuôn đó **chưa phải component** — markup `card > card-header.section-header > h6` cùng khối
SCSS đang bị **copy-paste ở 35 file**.

- [x] Tạo `components/V2BaseFormSection.vue` — prop `title`, slot `#title` (tiêu đề cần markup riêng), slot `#actions` (nút/ô tìm bên phải), slot mặc định cho nội dung; bê nguyên CSS `.card-header.section-header` kèm ghi chú vì sao
- [x] Áp cho cả 3 khối của màn; khối II giữ nguyên ô tìm + 2 nút qua `#actions`
- [x] Thêm **mục 1c** vào `.claude/skills/form-validate/SKILL.md` + 1 gạch đầu dòng vào `CLAUDE.md`
- [x] KHÔNG sửa 35 màn cũ (quy tắc team) — ghi rõ "sửa dần khi có dịp đụng vào"

- [x] **Bảng trong form thừa khoảng trắng**: `assets/scss/default.scss` ép `.table-responsive { min-height: 50vh }` cho MỌI bảng → phiếu 1 thiết bị bảng chỉ 118px mà khung bị kéo lên 429px, thừa **311px trống có viền**. Ghi đè cục bộ `.v2-form-table-wrap { min-height: 0 }` (KHÔNG sửa rule global). Khối I: **517px → 213px**; khung vẫn nở đúng khi bảng dài (17 dòng → 1183px, không cắt, không cuộn).
- [x] **Padding dọc ô bảng**: Bootstrap để `.table td/th { padding: .75rem }` = 12,8px trên/dưới → dòng cao 81px dù chữ 1-2 dòng. Bóp còn **4px** (giữ ngang 8px). Khối I: 213px → **187px**, dòng **81px → 64px**; chữ không cắt, ô nhập trong bảng không méo (input 32px / textarea 53px giữ nguyên). Đã ghi cái bẫy này vào skill `form-validate` mục 1c.

Kiểm chứng: đo `getComputedStyle` khối của màn tôi vs mục "Địa chỉ giao hàng" màn khách hàng —
**trùng từng thuộc tính**: nền `rgb(255,255,255)` · viền dưới `rgb(229,231,235)` · padding-left
`10px` · h6 `14px` / `rgb(31,41,55)` / `700`. Màn chi tiết 2 khối, màn tạo mới 3 khối, 0 lỗi console.

## Checkpoint — 2026-08-18
Vừa hoàn thành: **XONG CẢ PHASE 1 (BE) VÀ PHASE 2 (FE)**.
- BE smoke-test thật trên DB gộp: `warranty_repair_requests` 5.625 dòng, 3 tab đều chạy,
  Resource trả đúng `status_text` + `status_color` và đủ 5 cờ `is_can_*`; 2 mẫu in ERP
  (277 / 278) fill hết placeholder, không còn `{BIEN}` nào sót.
- FE: 9 file `.vue` đều compile sạch (template + script, Node 14.21.3).
Đang làm dở: không

### Phase 4 — Đặt đúng phân hệ (19/08)

User chốt: menu **đã có sẵn** ở CSKH → Kiểm tra bảo hành sửa chữa → Yêu cầu kiểm tra sửa chữa - bảo hành,
không tạo mục mới; code phải nằm đúng module tương ứng.

- [x] Chuyển 11 file BE `Modules/CustomerCare` → **`Modules/Sale`** (đổi namespace)
- [x] Chuyển route sang `Modules/CustomerCare/Routes/api.php`, prefix **`/v1/customer-care/warranty-repair-requests`** (thêm `middleware auth:api` cho group Sale vốn còn trống)
- [x] Chuyển 9 file FE `pages/customer-care/...` → **`pages/customer-care/warranty-repair-requests/`**; đổi hết đường dẫn API/link/`localStorageKey`/`columnScreenKey`
- [x] Gỡ mục menu tự thêm ở `customer-care.js`; nối `link` vào mục CÓ SẴN trong `sale-hub.js`
- [x] Deep-link thông báo đổi sang `/customer-care/warranty-repair-requests/{id}`
- [x] Quyền đổi `type` 24 (CSKH) → **23 (Bán hàng)**, group `Yêu cầu sửa chữa - bảo hành` (sửa cả seeder lẫn 4 bản ghi trên DB)
- [x] Test lại sau khi chuyển: 6 endpoint `/v1/sale/...` = 200 · route cũ `/v1/customer-care/...` = 404 · FE 3 tab + chi tiết chạy, 0 lỗi console · bấm từ menu Bán dịch vụ điều hướng đúng

## Phase 5 — Chuẩn hoá V2Base (19/08)

Rà lại theo câu hỏi của user: màn có dùng đủ component `V2Base*` chưa. Kết quả: **CHƯA** — còn
14 chỗ HTML thô. Đã thay hết:

### FE
- [x] `<input class="form-control">` (Khách hàng, Người liên hệ, SĐT, Địa chỉ, Loại hình tổ chức) → `V2BaseInput` + `disabled`
- [x] `<label class="v2-label">…<span class="text-danger">*</span>` (7 chỗ) → `V2BaseLabel required` (tự render `*` + icon ⓘ tooltip từ từ điển)
- [x] `<button class="btn btn-outline-secondary">` (kính lúp chọn KH) → `V2BaseIconButton`
- [x] `<button class="btn btn-link">` (Nhập serial tạm) → `V2BaseButton quaternary size="xs"`
- [x] `<input type="file">` + `<label class="btn">` tự dựng → `V2BaseFile` (không bật `autoUpload` vì phải vào đúng thư mục `wr_requests` như ERP)
- [x] **Lỗi thật**: upload trả **401** — `$axios` không tự gắn `Authorization`; đã tự đính token

### Tài sản chung
- [x] Bổ sung mục **1b** vào `.claude/skills/form-validate/SKILL.md`: bảng tra HTML thô → `V2Base*`, lý do (mixin `v2ValidateMixin`, kiểu ô khoá dùng chung, `V2BaseLabel` tự gắn tooltip), cảnh báo `$axios` 401, và lệnh grep tự kiểm
- [x] Bổ sung gạch đầu dòng tương ứng vào `CLAUDE.md`

Kiểm chứng: grep element thô → **0 kết quả**; 9 file `.vue` compile sạch; test trình duyệt: ô khoá
ra đúng `#f1f5f9`/`#475569`/opacity 1/`not-allowed`, 5 nhãn có dấu `*`, upload file lên đúng
`wr_requests/` và gỡ file chạy đúng.

## Phase 6 — Bỏ tab ở màn danh sách (19/08)

User hỏi "sao phải tách thành các tab, ERP có làm vậy đâu". Kiểm tra lại ERP: **đúng, ERP không có
tab** — 1 màn danh sách duy nhất, menu trỏ `?type=all`; `waiting_handle` không có mục menu (chỉ là
link Quay lại từ form); `all.blade.php` là code chết. Tôi đã tự suy 3 tab từ tham số `type`.

- [x] FE: gỡ `V2BaseTabNavigation` + `presetTabs` + `handlePresetChange`; `filters.type` cố định `'all'`
- [x] BE: đổi mặc định `type` từ `index` → **`all`** (đúng thứ menu ERP trỏ tới); đổi tên hằng `TAB_*` → `SCOPE_*` kèm ghi chú "KHÔNG phải 3 tab"
- [x] Gỡ `canHandle()` + cờ `can_handle` ở `/options` (chỉ phục vụ tab, giờ thành code chết)
- [x] Kiểm chứng: không gửi `type` và `type=all` đều ra 5.365 phiếu; lọc *Người yêu cầu = tôi* ra đúng con số của tab "Phiếu của tôi" cũ; màn hết thanh tab, 0 lỗi console

## Phase 7 — Đối chiếu 1:1 với ERP + nhận `?type=` (19/08)

User hỏi "làm như hiện tại đã đạt như ERP chưa, truyền thêm param như ERP được không". Đối chiếu
`index.blade.php` của ERP → phát hiện **thiếu 2 ô lọc** và **FE bỏ qua query `?type=`**.

### BE
- [x] `/options` trả thêm `provinces` (45 tỉnh — ERP dùng `Province::getForSelect()`) và `scope` (`is_all_company`/`is_company`/`is_department` — ERP truyền `is_big_boss`/`is_boss`/`is_manager`)
- [x] `scopeFlags()` ở service, đọc chung `can()` với `applyScope`

### FE
- [x] Thêm ô lọc **Tỉnh/TP** (BE đã hỗ trợ `province_id` từ đầu, FE chưa khai)
- [x] Thêm khối **Công ty – Phòng ban** (`V2BaseCompanyDepartmentFilter`), chỉ hiện theo phạm vi quyền BE trả về — đúng `search_by_info` của ERP
- [x] **Nhận `?type=` từ URL** (`applyQueryType()`, whitelist `index`/`all`/`waiting_handle`), query THẮNG bộ lọc đã lưu trong localStorage; "Làm mới" giữ nguyên phạm vi đang xem

Kiểm chứng: `?type=waiting_handle` → API gửi đúng `type=waiting_handle`; 3 giá trị `type` +
`province_id` + `company_id` + `department_id` đều lọc ra số liệu đúng; bộ lọc hiện đủ 9 ô khớp ERP.

### Còn khác ERP (có chủ ý, đã ghi ở design.md)
- Ô "Mã phiếu" riêng của ERP → gộp vào **ô tìm nhanh** (BE lọc `code` OR `customer_name`)
- 4 cột ERP hiện sẵn (Địa chỉ sửa chữa, Ngày xử lý, Người xử lý) → **ẩn mặc định**, user tự bật ở Cấu hình cột (skill list-page mục 6)
- Thêm cột "Ngày gửi yêu cầu" và hành động "Từ chối" ngay trên dòng (ERP để nút này trong màn form)

## Phase 8 — Rà toàn bộ skill list-page (19/08)

User chỉ ra 4 chỗ chưa tuân thủ skill. Rà lại `.claude/skills/list-page/SKILL.md` từng mục:

### Đã sửa
- [x] **Mục 6 — bộ cột mặc định sai**: đang hiện 8 cột (có "Tên thiết bị liên quan"). Skill: STT · Mã · Tên · Người tạo · Ngày tạo · Trạng thái · Hành động (+ Khách hàng là ngoại lệ). → còn **7 cột**, cột nghiệp vụ chuyển sang `isVisible: false`
- [x] **Mục 6 — thiếu Người tạo / Ngày tạo**: 2 cột này đang mang nhãn nghiệp vụ "Người yêu cầu"/"Ngày yêu cầu" → đổi về đúng nhãn chuẩn
- [x] **Mục 6 — thiếu hẳn Người cập nhật / Ngày cập nhật**: BE `ListResource` bổ sung `updater_name` + `updated_at` (eager load `updater.info`), FE khai 2 cột (ẩn mặc định)
- [x] **Mục 14b — Xuất file phải hỏi chọn trường**: đang tải thẳng bằng `WarrantyRepairRequestExport` cứng cột → **xoá class đó**, chuyển sang `ExportColumnRegistry` + `DynamicExport` dùng chung + `exportFieldsMixin` + `ExportFieldsModal`. Thêm khối `warranty_repair_requests` (13 cột) vào registry
- [x] **Ô tìm nhanh thiếu**: BE chỉ tìm mã phiếu + tên KH → thêm **tên người tạo** (dùng `EXISTS`, không join, theo cảnh báo của skill); placeholder cập nhật thành "Tìm theo mã phiếu, tên khách hàng, người tạo"
- [x] **Mục 3b — thiếu sắp xếp theo ĐỘ KHỚP**: bổ sung `applyRelevanceOrder()` (khuôn `CustomerService`), chấm điểm Mã phiếu + Tên KH, đủ 4 chốt bắt buộc (bỏ qua khi user bấm sort · chỉ chạy khi từ khoá ≥ 2 ký tự · `id DESC` cuối cùng · không chấm trường ở bảng khác)

Kiểm chứng: cột mặc định ra đúng 7; xuất file mở popup, request gửi `fields=` đúng thứ tự tick,
BE trả file đúng cột đã chọn; tìm "HYUNDAI" → dòng khớp sát lên đầu; bấm sort cột thì tôn trọng
sort; từ khoá 1 ký tự thì về sắp theo ngày tạo. 0 lỗi console.

### ⚠️ Nêu ra, chưa xử lý — xuất TOÀN BỘ chậm
`DynamicExport` dùng `FromView` (dựng HTML rồi convert). Với **5.365 dòng × 13 cột mất ~10,8s**
(chuẩn bị dữ liệu chỉ 1,8s — 9s còn lại là render view). Có lọc thì nhanh: 106 dòng = 0,7s,
61 dòng = 0,37s. Vượt ngưỡng 2s của CLAUDE.md → cần user chốt hướng (giới hạn số dòng / chuyển
`FromCollection` cho màn lớn / chạy queue).

## Phase 9 — Xuất file theo đúng khuôn màn Khách hàng (19/08)

User hỏi "xuất excel đã làm giống ở khách hàng chưa" — **chưa**: tôi để BE dựng file, màn Khách
hàng chia nhỏ API và dựng file ở FE. Đã làm giống + ghi thành nguyên tắc chung.

### BE
- [x] `GET /customer-care/warranty-repair-requests/export-rows` — trả `{ headings, widths, rows, total, page, limit }` theo trang, `rows` là mảng ô ĐÃ MAP SẴN; cột lấy qua `ExportColumnRegistry::resolve()` (dùng chung whitelist với popup chọn trường); trần `limit` 5.000
- [x] `exportRows()` ở service; giữ nguyên endpoint `/export` (BE dựng file) để đối chiếu

### FE
- [x] `utils/export/listExportFile.js` — bản DÙNG CHUNG rút từ `customerExportFile.js` (màn KH có thêm CSV/PDF + letterhead nên giữ riêng): tải tuần tự từng trang, trần vòng lặp, thoát khi trang rỗng, dựng Excel bằng ExcelJS (import động), báo tiến độ 2 giai đoạn
- [x] Màn dùng `exportListFile(...)` thay `downloadExcel`; thêm dòng tiến độ `.export-progress` + khoá nút khi đang xuất

### Tài sản chung
- [x] Thêm **mục 14c** vào `.claude/skills/list-page/SKILL.md`: ngưỡng 2s, bảng số đo thật, hạ tầng dùng, 6 chốt bắt buộc (tuần tự · trần vòng lặp · xoá page/limit · 0 dòng không tạo file · giữ endpoint cũ · dòng tiến độ) và điểm yếu cố hữu
- [x] Thêm gạch đầu dòng tương ứng vào mục Hiệu năng của `CLAUDE.md`

Kiểm chứng trên trình duyệt: 3 lượt gọi `export-rows` (page 1-3 × 2.000 dòng, mỗi lượt ~1,2s) →
**~4s** thay vì 10,8s; file tải về 5.365 dòng × 14 cột, có tiêu đề, header nền xám, đóng băng dòng
tên cột (A3), tự lọc (A2:N2); toast "Xuất Excel thành công".

## Phase 10 — Sửa màn in bị hở đầu trang (19/08)

User báo trang in `/customer-care/warranty-repair-requests/print` hở 1 dải phía trên. Đo trên trình duyệt:

| Nguồn | Cao |
| --- | --- |
| `.navbar-custom` (topbar, chỉ hiện tên user trên nền gradient xanh) | 60px |
| `.content-page { padding-top: 70px }` | 70px |
| `.container.mt-3` | 16px |
| **Tổng** | **~136px** đẩy tờ giấy xuống |

Nguyên nhân: tôi copy khuôn từ `pages/finance/product-import-requests/_id/print.vue` — màn đó khai
`layout: 'default-sidebar'`, tức bọc trang in trong lớp vỏ ứng dụng.

- [x] Thêm `layouts/print.vue` — không topbar/sidebar, nền trắng, vẫn `@import` SCSS chung để `V2Base*` hiển thị đúng
- [x] 2 màn in của feature đổi sang `layout: 'print'`
- [x] Thêm **mục 2b** vào `.claude/skills/print-page/SKILL.md`: bắt buộc `layout: 'print'`, bảng đo chiều cao thừa, cảnh báo đừng bù `margin-top` âm, và 2 lệnh console tự kiểm

Bỏ topbar xong VẪN còn 16px xám ở đầu — nguyên nhân thứ 2: **margin collapsing**. `margin-top`
của `.container.mt-3` tràn ra ngoài, đẩy cả layout xuống và để lộ nền `body` (#f5f6f8).
- [x] `.print-layout { display: flow-root }` — tạo BFC, margin con nằm gọn trong vùng trắng
      (KHÔNG dùng `overflow: auto`: trang in rất dài, sẽ đẻ thanh cuộn lồng nhau)
- [x] `body:has(.print-layout) { background: #fff }` — chặn nền xám lộ khi cuộn quá đáy / trang ngắn

Kiểm chứng: cả 2 màn in (1 phiếu + danh sách) — `.navbar-custom` không còn; `.print-layout` bắt đầu
ở **y = 0**; lấy mẫu `elementFromPoint` tại y = 0/5/10/15 đều ra `.print-layout` nền
`rgb(255,255,255)`; `body` cũng trắng; 0 lỗi console.

⚠️ **Không sửa đại trà**: rà thấy ~24 màn `print.vue` khác trong repo cũng khai `default-sidebar`
hoặc không khai layout (rơi về `default`) → đều hở như vậy. Đã ghi vào skill để team sửa dần khi
đụng vào từng màn, KHÔNG tự sửa hàng loạt màn của người khác.

## Phase 11 — Khối ký tên bị dồn về trái (19/08)

User báo `NGƯỜI YÊU CẦU / TRƯỞNG PHÒNG YÊU CẦU / PHÒNG NHẬN YÊU CẦU / BAN GIÁM ĐỐC` không ngang
hàng. Đo bằng `getBoundingClientRect` (preview) + iframe khổ in (skill print-page mục 7):

| Bảng | Rộng (preview) |
| --- | --- |
| 4 bảng thân phiếu | 1110px |
| **bảng ký** | **827px** — hụt 283px, co về trái |

Nguyên nhân nằm trong MẪU IN của ERP, không phải code màn:
1. `<table class="block no-border" style="width:827px">` — khổ giấy cứng của ERP.
2. Snippet chuẩn chỉ ép `table:not(.no-border) { width:100% }`, mà bảng ký CÓ `.no-border` nên bị loại trừ.
3. 4 ô `width:20%` = 80%, thiếu 20%.

- [x] Ép `#content table.block { width:100%; table-layout:fixed }` + `td { width:auto }` — khai ở CẢ `options.styles` (cửa sổ in) lẫn `<style scoped>` (bản xem trước)
- [x] Áp cho cả 2 màn in cho đồng nhất (mẫu danh sách đang `width:100%` nên chưa lệch, nhưng phòng khi mẫu bị sửa)
- [x] Thêm **mục 3b** + 1 dòng vào bảng "Checklist debug nhanh" của `.claude/skills/print-page/SKILL.md`

⚠️ Bẫy khi sửa: comment CSS đặt trong template literal của `options.styles` **không được chứa dấu
backtick** — đứt chuỗi, cả file không compile.

Kiểm chứng — preview: bảng ký 1110px = thân phiếu, 4 ô chia đều 278px, cùng `top`.
Khổ in (iframe 190mm): bảng ký 683px = khung in = thân phiếu, 4 ô đều 171px, tràn mép phải = 0.

## Phase 12 — Cấp quyền tk namdangit + test toàn diện (19/08)

Cấp đủ 4 quyền cho `namdangit@gmail.com` (employee id 13, role `Super admin` id 18 +
`Quyền giám đốc kinh doanh`) rồi test lại toàn bộ. **Tìm ra 3 lỗi thật:**

### Lỗi 1 — `hasRole('Super Admin')` không bao giờ khớp
DB gộp có 2 role gần giống: id 18 `Super admin` (guard `api`, HRM) và id 100002 `Super Admin`
(guard `web`, ERP). Tôi so theo TÊN chữ hoa → trượt **im lặng**, nhánh bỏ qua điều kiện phòng ban
không bao giờ chạy.
- [x] Đổi sang dò theo **role id 18** (`WarrantyRepairPermission::SUPER_ADMIN_ROLE_ID`), đúng khuôn `Modules/Finance/Entities/ProductTransferRequest`

### Lỗi 2 — `canTransferDepartmentReception()` lệch ERP
Tôi thêm nhánh Super admin vào đây, nhưng ERP **không có** → Super admin chuyển được phiếu của
phòng khác. Test thật đã chuyển nhầm 1 phiếu sang phòng 51.
- [x] Bỏ nhánh Super admin; chỉ `canHandleRequest()` mới có (đúng ERP)

### Lỗi 3 — thiếu validate serial của ERP
ERP: dòng thiết bị KHÔNG chọn `serial_id` thì `serial` **bắt buộc**. FormRequest của tôi để
`nullable` cả 2 → gửi phiếu không serial vẫn lọt.
- [x] Thêm rule theo từng dòng (`productsWithoutSerialId()`), chỉ áp khi GỬI (lưu nháp vẫn để trống được)

### Đã test (tk namdangit, 15 nhóm kịch bản)
BE: 3 phạm vi `type` · options (9 trạng thái / 87 phòng / 45 tỉnh / scope) · 10 bộ lọc · 3 kiểu
sắp xếp · lưu nháp · gửi duyệt thiếu trường (422, 6 lỗi) · gửi duyệt đủ · sửa phiếu đã gửi (423) ·
xoá phiếu đã gửi (chặn) · chuyển phòng trùng (chặn) / phòng khác (OK) / trái phòng (chặn) · từ chối
thiếu lý do (422) / có lý do (về Đang tạo) · in 1 phiếu + in danh sách (hết placeholder) ·
export-rows (0,27s, lọc cột OK) · customer-info · chi tiết · xoá phiếu nháp.

FE: đăng nhập đúng DNS Admin · 7 cột + 9 ô lọc · hành động theo quyền · tạo mới đầy đủ qua giao
diện (popup KH → chọn thiết bị → chọn serial → gửi duyệt) → ra phiếu `Chờ xử lý` · lỗi serial hiện
đúng trong dòng thiết bị.

Dữ liệu test đã dọn sạch: 5.625 phiếu = đúng số gốc, 0 phiếu test còn sót.

## Phase 13 — Số hành động lệch ERP (19/08)

User so cùng 1 bản ghi giữa ERP và HRM thấy số hành động khác nhau. Đối chiếu
`WarrantyRepairRequestsController::searchData` của ERP:

- [x] **Lỗi gate**: ERP gate nút "Chuyển phòng tiếp nhận" bằng `canHandelRequest()` (y hệt nút "Tạo phiếu xử lý" — 2 khối `if` giống nhau), KHÔNG phải `canTransferDepartmentReception()`. Hàm đó trong ERP là **CODE CHẾT: 0 nơi gọi** (đã grep toàn `app/` + `resources/`). Guard endpoint transfer và footer màn form cũng dùng `canHandelRequest()`.
  → `canTransferDepartmentReception()` / `canReject()` của HRM đổi thành **alias** của `canHandleRequest()`; truyền sẵn cờ `has_handle_request` để không phát sinh query.
- [x] **Vị trí nút Từ chối** — ERP đặt ở footer màn form, danh sách chỉ 5 nút; skill HRM đòi 2 màn khớp nhau. **User chốt: giữ ở CẢ 2 nơi** (theo skill). Ghi vào design.md mục "Quyết định đã chốt".

Kiểm chứng — cùng phiếu `TPE.YCSCBH.26.005682` (Chờ xử lý, gửi về phòng của tài khoản):
- API: 3 cờ `is_can_handle_request` / `is_can_transfer_department` / `is_can_reject` giờ **luôn bằng nhau** (kiểm 8 dòng, 0 dòng lệch).
- Danh sách: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động**.
- Chi tiết: Tạo phiếu xử lý · Chuyển phòng · Từ chối · In = **4 hành động** (+ Quay lại do V2Footer tự render).

## Phase 14 — Khối nhóm dùng chung component (19/08)

User yêu cầu 3 khối ("Thông tin khách hàng", "I – Danh sách thiết bị…", "II – Danh mục trang thiết
bị…") dùng chung component như mục **"Địa chỉ giao hàng"** của `/assign/customers/{id}`.

Rà ra: khuôn đó **chưa phải component** — markup `card > card-header.section-header > h6` cùng khối
SCSS đang bị **copy-paste ở 35 file**.

- [x] Tạo `components/V2BaseFormSection.vue` — prop `title`, slot `#title` (tiêu đề cần markup riêng), slot `#actions` (nút/ô tìm bên phải), slot mặc định cho nội dung; bê nguyên CSS `.card-header.section-header` kèm ghi chú vì sao
- [x] Áp cho cả 3 khối của màn; khối II giữ nguyên ô tìm + 2 nút qua `#actions`
- [x] Thêm **mục 1c** vào `.claude/skills/form-validate/SKILL.md` + 1 gạch đầu dòng vào `CLAUDE.md`
- [x] KHÔNG sửa 35 màn cũ (quy tắc team) — ghi rõ "sửa dần khi có dịp đụng vào"

- [x] **Bảng trong form thừa khoảng trắng**: `assets/scss/default.scss` ép `.table-responsive { min-height: 50vh }` cho MỌI bảng → phiếu 1 thiết bị bảng chỉ 118px mà khung bị kéo lên 429px, thừa **311px trống có viền**. Ghi đè cục bộ `.v2-form-table-wrap { min-height: 0 }` (KHÔNG sửa rule global). Khối I: **517px → 213px**; khung vẫn nở đúng khi bảng dài (17 dòng → 1183px, không cắt, không cuộn).
- [x] **Padding dọc ô bảng**: Bootstrap để `.table td/th { padding: .75rem }` = 12,8px trên/dưới → dòng cao 81px dù chữ 1-2 dòng. Bóp còn **4px** (giữ ngang 8px). Khối I: 213px → **187px**, dòng **81px → 64px**; chữ không cắt, ô nhập trong bảng không méo (input 32px / textarea 53px giữ nguyên). Đã ghi cái bẫy này vào skill `form-validate` mục 1c.

Kiểm chứng: đo `getComputedStyle` khối của màn tôi vs mục "Địa chỉ giao hàng" màn khách hàng —
**trùng từng thuộc tính**: nền `rgb(255,255,255)` · viền dưới `rgb(229,231,235)` · padding-left
`10px` · h6 `14px` / `rgb(31,41,55)` / `700`. Màn chi tiết 2 khối, màn tạo mới 3 khối, 0 lỗi console.

## Checkpoint — 2026-08-18 (sau khi TEST THẬT trên cổng 3002/8003)
Đã test end-to-end, phát hiện và sửa 4 lỗi thật (xem Phase 3).

**BE — 20 kịch bản qua HTTP thật trên :8003, tất cả đúng:**
3 tab · options · lưu nháp thiếu trường (201) · gửi duyệt thiếu trường (422, 6 lỗi đúng trường) ·
gửi duyệt đủ (200 + sinh mã + đóng dấu giờ gửi) · sửa phiếu đã gửi (423) · xóa phiếu đã gửi (chặn) ·
chuyển phòng trùng (chặn) · chuyển phòng khác (200) · từ chối trái phòng (chặn) · từ chối thiếu lý
do (422) · từ chối đúng (về Đang tạo + lưu lý do) · thông báo bắn đúng template `[YCSCBH]` cho cả
phòng tiếp nhận lẫn người lập · in 1 phiếu + in danh sách (hết placeholder) · xuất Excel (10 cột) ·
upload file lên S3 · xóa phiếu nháp (sạch cả bảng con).

**FE — Playwright trên :3002:** danh sách 3 tab · badge ra ĐÚNG mã màu chuẩn (#64748B / #D97706,
nền 10% viền 20%) · cột Hành động ẩn/hiện đúng theo trạng thái · màn chi tiết (5 nút khớp danh
sách) · form tạo mới (popup chọn KH 11.028 KH, bảng thiết bị KH 17 dòng, chọn thiết bị, validate
inline 422, lưu nháp thành công) · popup Chuyển phòng (86 option, validate) · popup Từ chối (đổi
trạng thái + hiện lý do màu xám đúng chuẩn) · 2 màn in · cảnh báo "chưa lưu" khi rời màn.
Console: 0 lỗi (chỉ còn 1 Vue warn `fields` của `ChooseErpCustomerModal` dùng chung, có sẵn từ trước).

Dữ liệu test đã dọn sạch (3 phiếu + 150 thông báo).

Bước tiếp theo: user nghiệm thu trên trình duyệt; sinh SRS + testcase nếu cần.
Blocked: màn "Phiếu xử lý yêu cầu" chưa port -> nút "Tạo phiếu xử lý yêu cầu" tạm báo toast
hướng dẫn xử lý trên ERP, cần bỏ nhánh này khi màn đó xong.

## Phase 15 — Rà lại UI form theo góp ý (2026-08-19)

- [x] **Cột "Chọn" / "Xóa" của 2 bảng I và II → đổi tên thành "Hành động"** (rộng 90px, canh giữa) cho khớp cột hành động màn danh sách.
- [x] **Icon trong 2 cột đó không hiện**: dùng `<V2BaseIconButton icon="..." />` nhưng component **không có prop `icon`**, chỉ nhận slot → render nút rỗng. Sửa 3 chỗ sang truyền slot (`ri-search-line` chọn KH · `ri-delete-bin-6-line` xóa dòng · `ri-add-line` chọn thiết bị).
- [x] **Nút "Tìm kiếm" ở khối II để `primary`** như nút tìm kiếm màn danh sách.
- [x] **Dòng trống "Chưa chọn thiết bị nào…" đang ĐỎ**: `.text-muted` bị 4 file SCSS toàn cục ép `color: #dc3545 !important`. Thay bằng `.v2-empty-row { color: #6b7280 }` (KHÔNG sửa rule global). Đã ghi bẫy này vào skill `list-page` mục 3b-2 + CLAUDE.md.
- [x] **Ô chọn file theo đúng khuôn màn Meeting** (`/assign/meeting/create` → tab Biên bản → "Import tài liệu kèm biên bản"): nâng cấp `components/V2BaseFile.vue` — nút `⬆ Chọn tệp` → spinner "Đang tải lên…" (prop `uploading`) → dòng file có **icon theo loại** + tên + **Tải xuống / Thay đổi / Xóa**. Form truyền `:uploading="uploadingIndex === index"`.
- [x] **Bẫy vừa dính khi làm việc trên**: `.v2-file__change` thiếu `position: relative; overflow: hidden` → `.v2-file__input` (absolute 100%/100%) thoát ra ngoài, **bấm đâu cũng bật hộp thoại chọn file**. Đã sửa + ghi vào skill.
- [x] **Ghi nguyên tắc vào tài sản chung**: `.claude/skills/form-validate/SKILL.md` **mục 1d** (chỗ nào chọn file cũng dùng `V2BaseFile`, cần bảng tài liệu thì `FileAttachmentTable`, không tự dựng `<input type="file">` + `<label class="btn">`) + bullet tương ứng trong `CLAUDE.md`.

Kiểm chứng trên trình duyệt (:3002, màn tạo mới): tiêu đề 2 cột = "Hành động"; icon ra đúng
(`ri-delete-bin-6-line`, `ri-add-line`); nút Tìm kiếm `primary`; upload PDF thật lên S3 → dòng file
hiện `ri-file-pdf-line text-danger` + tên file + đủ 3 nút Tải xuống/Thay đổi/Xóa; input file nằm
gọn trong nút (133×32 chứa 131×30).
- [x] **Bảng cuộn ngang có thanh cuộn ở CẢ TRÊN VÀ DƯỚI**: tách component dùng chung `components/V2BaseTableScroll.vue` (khuôn gốc lấy từ `V2BaseDataTable` — pattern này đang bị copy-paste ở 4 nơi với 4 tên class khác nhau), áp cho bảng I và II. Đo thật: khung 798px / bảng 1456px → thanh trên hiện, kéo trên chạy dưới (200↔200) và kéo dưới chạy trên (60↔60); bảng vừa khít thì thanh trên tự ẩn. Đã ghi nguyên tắc vào skill `list-page` mục 3b-1 + CLAUDE.md.
- [x] **Ô Khách hàng: bấm thẳng vào ô để mở popup chọn** (bỏ nút icon kính lúp bên cạnh). Copy pattern `.picker-input` đã dùng ở 6 file phân hệ Tài chính (`BillPaymentRequestForm.vue:1370`): `readonly` + `@click.native` + `cursor: pointer`, nền trắng khi sửa / `#f1f5f9` khi chỉ đọc, placeholder "Nhấn vào đây để chọn khách hàng". ⚠️ Phải dùng `readonly` chứ KHÔNG `disabled` — `disabled` thì trình duyệt nuốt luôn sự kiện click.

## Phase 16 — Rà soát & test lại TOÀN BỘ luồng, đối chiếu từng dòng với ERP (2026-08-19)

Đối chiếu code ERP thật (`TanPhatDev`): `WarrantyRepairRequestsController`, `WarrantyRepairStoreRequest`,
`Model/Customers/WarrantyRepairRequest` (`searchByFilter`, `syncProduct`, `canHandelRequest`, `canEdit`),
`SearchController@searchCustomer`, `CustomerManagerController@getListProductOfCustomer`, `form.blade.php`.

**BE — 30 kịch bản qua HTTP thật trên :8003, khớp ERP:**
- Phạm vi dữ liệu: `all` 5.366 = SQL công thức ERP (`company_id IS NOT NULL` + phiếu nháp chỉ chủ phiếu thấy) · `index` 1 · `waiting_handle` 0 (đúng: phòng 111 không có phiếu Chờ xử lý nào).
- Validate gửi xử lý: đúng 6 lỗi ERP (`customer_address`, `customer_contact_name`, `delivery_place`, `note`, `department_reception_id`, `products`); trùng serial cùng `type` → "Bị trùng serial thiết bị" ở CẢ 2 dòng; thiếu `serial` khi không có `serial_id` → chặn; thiếu `request_description` dòng thiết bị → chặn.
- Ghi dữ liệu: sinh mã, đóng dấu `send_request_time`, `customer_type` chép từ KH, `company_id`/`department_id` theo người tạo, `created_by`/`updated_by` = 13; bảng con ghi đúng `type` tp/tpc/ncck, serial lấy lại tên từ danh mục khi chọn `serial_id` (giống `syncProduct`).
- Guard: sửa phiếu đã gửi → **423**; xoá phiếu đã gửi → chặn; chuyển phòng trùng → chặn; phòng không tồn tại → 422; từ chối thiếu lý do → 422; từ chối xong về "Đang tạo" + lưu lý do + `is_can_edit` bật lại.
- Thông báo: 2 người phòng tiếp nhận nhận đúng `[YCSCBH] Chờ duyệt: <b>MÃ</b>. Khách hàng: …`.
- Bộ lọc: keyword (mã/tên KH/người tạo), status, created_by, customer_id, province_id, product_name, start_date/end_date, company_id, department_id — tất cả lọc đúng.
- In: 1 phiếu + danh sách, 0 placeholder sót. Xuất: `export-rows` 14 cột, trần 5.000 dòng/lượt; `export` (BE dựng file) 80KB/0,4s.

**FE — Playwright trên :3002 (luồng end-to-end thật):**
tạo mới → chọn KH qua popup (11k KH) → tự nạp liên hệ/nơi giao nhận/loại hình → chọn thiết bị →
lưu nháp → sửa → gửi duyệt thiếu trường (6 lỗi inline, 5 ô viền đỏ) → điền đủ → gửi duyệt (sang
"Chờ xử lý") → từ chối qua popup (validate lý do → về "Đang tạo") → xoá qua `$confirm` → DB sạch cả
bảng con. Kèm: badge màu chuẩn `#64748B`, hành động theo trạng thái khớp ERP, menu "Hành động khác",
màn chi tiết 4 hành động khớp danh sách, cảnh báo "chưa lưu" khi gõ tay rồi thoát, xuất Excel 5.368
dòng **4,9s**, in danh sách 5.377 dòng, in 1 phiếu (không hở mép, chữ ký ngang hàng), lọc tự chạy
khi chọn, dòng rỗng màu xám.

### Sửa trong đợt rà soát này
- [x] **Upload đính kèm không kiểm loại/kích thước file** — gọi thẳng API đẩy được `.txt` (hay bất kỳ gì) lên S3 vì `accept` chỉ là gợi ý của trình duyệt. Thêm validate BE `file|max:20480|mimes:pdf,png,jpg,jpeg,doc,docx,xls,xlsx` khớp `accept` của `V2BaseFile`. Đã test: `.txt` → 422, `.pdf` → 200.
- [x] **Bảng II thiếu phân trang (ERP có 10 dòng/trang)** — KH lớn nhất có **197 thiết bị**, đổ hết ra làm form dài lê thê. Cắt trang 10 dòng ở FE (dữ liệu đã tải sẵn, không gọi lại API), có dòng "Hiển thị x–y / tổng" + nút Trước/Sau, tự về trang 1 khi tìm lại. Đã test trên KH 56 thiết bị: trang 1 STT 1–10, trang 2 STT 11–20, chọn thiết bị ở trang 2 vẫn vào bảng I đúng.

### Khác biệt CÓ CHỦ ĐÍCH so với ERP (đã cân nhắc, không phải lỗi)
1. **Lưu nháp không bị chặn** — ERP validate required như nhau cho cả 2 nút; HRM cho lưu nháp thiếu trường theo `.claude/skills/form-validate`. (Đã chốt từ đầu feature.)
2. **Lọc `product_name`** — ERP `whereIn('id', <id BẢNG CON>)` là **bug** (so id dòng thiết bị với id phiếu): ERP ra 318 phiếu, đúng phải 344. HRM dùng `EXISTS` cho đúng.
3. **`type` lạ trên URL** — ERP không lọc gì (lộ toàn bộ dữ liệu), HRM fail-closed về phiếu của mình; FE đã whitelist 3 giá trị.
4. **"Từ chối" có mặt ở màn danh sách** — ERP chỉ để ở màn chi tiết, nhưng CLAUDE.md buộc 2 màn phải khớp số hành động.
5. **Ô tìm nhanh rộng hơn ERP** (mã phiếu + tên KH + người tạo, ERP chỉ mã phiếu) — theo skill `list-page`.
6. **Tên tham số lọc công ty/phòng ban** dùng `company_id` / `department_id` (ERP: `company` / `department`) cho khớp `V2BaseCompanyDepartmentFilter` dùng chung.

### Điểm cần user quyết (chưa đụng vào)
- **Popup chọn KH dùng chung `ChooseErpCustomerModal` hiện 17.188 KH, ERP hiện 12.406** — chênh 4.782 là KH cá nhân: ERP tách 2 tab và tab cá nhân bắt buộc nhập SĐT mới ra kết quả. Sửa riêng màn này hay sửa popup dùng chung (ảnh hưởng 8 màn) — chờ user chốt.
- **Chữ popup xác nhận "Bạn đồng ý lưu và duyệt ?"** nằm trong `components/V2Footer.vue` (dùng chung toàn hệ thống), thừa dấu cách trước `?` và không khớp nghiệp vụ "gửi phòng tiếp nhận xử lý". Không tự sửa file dùng chung.
- **In danh sách không lọc trả 6MB HTML / 1,7s** (ERP cũng `->get()` toàn bộ, không giới hạn). Cân nhắc bắt buộc chọn bộ lọc trước khi in.

Dữ liệu test đã dọn sạch: 4 phiếu (5690–5693) + bảng con + 11 thông báo. Tổng phiếu về đúng 5.625.
- [x] **Dấu `?` dính sát chữ trong popup xác nhận** (user chốt 2026-08-19 cho sửa file dùng chung): bỏ khoảng trắng thừa trước `?` ở `components/V2Footer.vue` và `components/Footer.vue` — 4 câu mỗi file (`Bạn xác nhận duyệt phiếu?`, `Bạn đồng ý lưu và gửi?`, `Bạn đồng ý lưu và duyệt?` ×2). Chỉ đổi chính tả, không đổi logic; 2 file là CRLF nên sửa bằng Python `newline=''`, `git diff --stat` đúng 8 dòng/file. Đã xem lại trên trình duyệt: "Bạn đồng ý lưu và duyệt?".
- [x] **Màn xem trước bản in thiếu KHUNG TỜ GIẤY như ERP**: `#content` trải hết bề ngang trình duyệt, không thấy nội dung rơi đâu trên A4. Dựng lại đúng thông số ERP — bản 1 phiếu (`print.blade.php`): rộng **210mm**, padding `15mm 22mm 22mm 20mm` (bằng lề `@page`), nền quanh trắng; bản danh sách (`print_landscape.blade.php`): rộng **297mm**, padding `15mm`, nền quanh **#eee**; cả hai viền `1px #d3d3d3` + bo 5px + bóng nhẹ, căn giữa. Đo lại: giấy dọc **794px** (=210mm), giấy ngang **1123px** (=297mm), viền `rgb(211,211,211)`, hàng nút In thẳng mép trái giấy (401↔401 và 236↔236). Ctrl+P thẳng trên preview thì khung tự bỏ. Đã ghi khuôn + bẫy "flex align-items:center làm trôi nút In" vào skill `print-page` mục 2c.
- [x] **Nút In ở màn xem trước: cỡ `xs` + căn PHẢI** (thẳng mép phải tờ giấy), dòng "Đang tải…"/lỗi đẩy sang trái bằng `mr-auto`. Bẫy vừa dính: đặt `width` cho thanh công cụ qua class `.no-print` thì kéo luôn CHÍNH CÁI NÚT rộng 794px (class đó nằm trên cả nút) → tách class riêng `.print-toolbar`. Đo lại: nút **47×24px**, mép phải nút trùng mép phải giấy ở cả 2 màn. Đã ghi vào skill `print-page` mục 2c + CLAUDE.md.
- [x] **Thống nhất nền 2 màn in + trả nút In về cỡ chuẩn**: ERP để bản dọc nền trắng, bản ngang nền `#eee` → mở cạnh nhau thấy mỗi màn một màu; HRM dùng chung **`#eee`** cho cả 2 (Ctrl+P thì về trắng). Nút In trả lại `V2BaseButton primary size="sm"` + icon 15px như mọi nút chính khác, vẫn căn phải. Đo lại: nền ngoài `rgb(238,238,238)` ở cả 2 màn, giấy trắng, nút **57×32px**, mép phải nút trùng mép phải giấy. Skill `print-page` mục 2c + CLAUDE.md đã cập nhật theo.
- [x] **Nền quanh giấy: TRẮNG cho cả 2 màn in** (user chốt 2026-08-20, thay cho #eee ở bước trước). Tờ giấy vẫn tách khỏi nền nhờ viền `#d3d3d3` + đổ bóng. Đo lại: `.print-preview`, `body` và `#content` đều `rgb(255,255,255)`, viền `rgb(211,211,211)`, giấy 794px (dọc) / 1123px (ngang). Skill `print-page` mục 2c + CLAUDE.md cập nhật theo.

## Phase 17 — Tài liệu bàn giao (2026-08-20)

- [x] **`testcase.xlsx`** — 97 test case, P0 chiếm 52%, sinh bằng `gen_testcase.py` (dùng engine chung `tc_engine.py` của skill `testcase-documenter`). Đủ 4 khối chuẩn: 9 mục mô tả · Test Summary (DNS + TP) · header 17 cột · 11 nhóm testcase (Phân quyền & truy cập 10 TC + 10 nhóm La Mã). Bộ kiểm tra thuật ngữ in "OK - sach" (không còn tên bảng/cột, mã lỗi kỹ thuật, đường dẫn nội bộ). Không trùng mã TC, không dùng freeze panes.
- [x] **`Mô tả nghiệp vụ - Yêu cầu kiểm tra sửa chữa - bảo hành.docx`** — 11 chương, 8 bảng, 8 trang: dùng để làm gì · ai tham gia · 9 trạng thái và ai làm phiếu chuyển trạng thái · luồng 4 bước (lập → gửi → phòng tiếp nhận xử lý theo 3 hướng → đi tiếp) · **bảng thông báo: sự kiện nào, ai nhận, nội dung, bấm vào đi đâu** · phân quyền (4 quyền + bảng điều kiện từng thao tác) · quy tắc bắt buộc (bắt buộc nhập theo nút bấm, serial, khóa sửa, danh mục khóa, số phiếu) · tra cứu/in/xuất · liên thông ERP + 3 điểm cố ý làm khác · giới hạn hiện tại. Sinh bằng `gen_mo_ta_nghiep_vu.py`, đã soát lại bản PDF chuyển từ file Word.

## Phase 18 — Chuyển màn về ĐÚNG phân hệ CSKH (2026-08-20)

Menu ERP xếp màn này ở **CSKH → Kiểm tra bảo hành sửa chữa** (`topmenubar.blade.php:1918`), không
phải Bán hàng — Phase 5 trước đây đặt nhầm sang Bán hàng. Đã chuyển **hẳn** (git mv, không để lại
bản sao ở chỗ cũ):

**BE** — 11 file từ `Modules/Sale` → `Modules/CustomerCare` (Entities · Http/Requests · Http/Controllers/V1 · Services ×3 · Support · Transformers), đổi toàn bộ namespace `Modules\Sale\` → `Modules\CustomerCare\`; khối route chuyển từ `Modules/Sale/Routes/api.php` sang `Modules/CustomerCare/Routes/api.php`, đổi prefix `/v1/sale` → `/v1/customer-care`; `URL_PREFIX` của thông báo đổi sang `/customer-care/warranty-repair-requests/`. Dọn thư mục rỗng còn sót (`Modules/Sale/Support`). Module `Sale` giữ nguyên (đã có sẵn trên nhánh, không phải do màn này tạo), route group để trống kèm ghi chú trỏ sang CSKH.

**FE** — `pages/sale/warranty-repair-requests` → `pages/customer-care/warranty-repair-requests`; đổi mọi đường dẫn nội bộ và URL gọi API; khóa lưu cấu hình cột đổi thành `customer_care_warranty_repair_requests`. Menu: gỡ khỏi `sale-hub.js` (Bán hàng → Bán dịch vụ) và thêm nhóm mới **"Kiểm tra bảo hành sửa chữa"** trong `customer-care.js` gồm 4 mục theo đúng menu ERP (mục đầu có link, 3 mục sau chưa port).

**Kiểm chứng thật:** đường dẫn cũ `/api/v1/sale/warranty-repair-requests` → **404**; đường dẫn mới `/api/v1/customer-care/...` → **200, 5.365 phiếu**. Trên trình duyệt (phải khởi động lại Nuxt vì router không tự nhận thư mục pages mới): danh sách 10 dòng / 5.365, đủ 7 cột; màn chi tiết, sửa và in phiếu đều mở đúng; menu CSKH hiện nhóm "Kiểm tra bảo hành sửa chữa" → "Yêu cầu kiểm tra sửa chữa – bảo hành"; đường dẫn FE cũ `/sale/warranty-repair-requests` trả về trang không tìm thấy.

**Tài liệu** — cập nhật `design.md`, `plan.md`, spec chi tiết và 2 generator; đã sinh lại `testcase.xlsx` (97 TC) và file mô tả nghiệp vụ theo vị trí menu mới.

## Phase 19 — Nền màn in đổi lại thành xám (2026-08-20)

- [x] **Nền quanh giấy: XÁM `#eee` cho cả 2 màn in** (user chốt lại 2026-08-20, thay cho nền trắng ở Phase 16). Lấy đúng màu của ERP `print_landscape.blade.php`. Sửa `.print-preview { background-color }` ở `pages/customer-care/warranty-repair-requests/print.vue` và `_id/print.vue`; tờ giấy `#content` giữ nền trắng + viền `#d3d3d3` + đổ bóng. Lưu ý: đây là **ngoại lệ có chủ đích** so với skill `print-page` mục 2c (mặc định nền trắng cho mọi màn in) — chỉ áp cho 2 màn in của chức năng này, không sửa skill và không sửa màn in khác.
- [x] **Fix dải trắng 16px ở đầu trang** phát hiện khi verify: `margin-top` của `.container.mt-3` bên trong tràn ra ngoài (margin collapsing) đẩy khối xám xuống, hở nền trắng của `.print-layout`. Thêm `display: flow-root` cho `.print-preview` ở cả 2 màn (KHÔNG dùng `overflow: auto` — trang in dài sẽ đẻ thanh cuộn lồng nhau).
- [x] **Verify Playwright** (login token-injection namdangit, FE :3002 / API :8003): cả 2 màn `.print-preview` = `rgb(238,238,238)`, `#content` = `rgb(255,255,255)` viền `rgb(211,211,211)`, giấy 794px (phiếu) / 1123px (danh sách), `.print-preview` top = 0 và element tại `(giữa màn, y=0)` là `print-preview` (hết dải trắng), nút In thẳng mép phải giấy (994px = mép phải `#content`). Ảnh: `wrr-print-phieu.png`, `wrr-print-danhsach.png`.
- [x] **Nâng lên CHUẨN CHUNG cho mọi màn in** (user yêu cầu): chuyển màu nền vào `layouts/print.vue` (`.print-layout` + `body:has(.print-layout)` = `#eee`) để màn in mới KHÔNG phải khai `background` riêng; 4 màn in hiện có (`warranty-repair-requests` + `warranty-repair-handle-requests`, mỗi bên 1 phiếu + 1 danh sách) bỏ `background-color` khỏi `.print-preview`, chỉ giữ `min-height: 100vh` + `display: flow-root`. Cập nhật skill `print-page` mục 2b/2c (mã màu, snippet, cách tự kiểm đổi sang `rgb(238,238,238)`, thêm cảnh báo margin collapsing lặp ở lớp `.print-preview`) và bullet màn IN trong `CLAUDE.md`. Verify Playwright cả 4 màn: `.print-layout` + `body` = `rgb(238,238,238)`, `#content` = `rgb(255,255,255)`, `.print-preview` top = 0, giấy 794px/1123px đúng khổ.

### Checkpoint — 2026-08-21 (đổi chữ nút gửi phiếu)
Đổi nút gửi phiếu từ **"Lưu và gửi duyệt"** sang **"Lưu và gửi"** (user chốt 2026-08-21): phiếu
được GỬI cho phòng tiếp nhận để họ xử lý — phòng đó chỉ Từ chối / Chuyển phòng tiếp nhận / lập
Phiếu xử lý, KHÔNG có thao tác "Duyệt" nào. `V2Footer` có sẵn `send_and_submit_form` kèm đúng câu
xác nhận — KHÔNG phải sửa component dùng chung.
Đã sinh lại `testcase.xlsx` (97 TC, 14 ô nhắc tên nút) và `Mô tả nghiệp vụ - Yêu cầu kiểm tra sửa
chữa - bảo hành.docx` (5 chỗ). Bản testcase ERP giữ nguyên vì ERP không đổi.
Đã kiểm trên giao diện: nút và popup ra đúng chữ; bấm Hủy nên phiếu thật không đổi trạng thái.
Cả 3 chứng từ của luồng dịch vụ nay dùng chung chữ "Lưu và gửi".
Blocked:

## Bổ sung — "Thêm trang thiết bị của khách hàng" bám đúng ERP (2026-08-22)
Phát hiện: ERP đi 2 BƯỚC (popup chọn loại thiết bị → popup nhập), HRM đang mở thẳng 1 popup NCC khác.
- [x] FE: popup `ChooseEquipmentTypeModal` — select Loại thiết bị (Thiết bị Tân Phát CC / Thiết bị mua NCC khác) + nút Chọn (ERP `#addProductCustomer`)
- [x] FE: popup `AddOldEquipmentModal` — Trang thiết bị*, Ngày xuất hàng, Số lượng*, Địa điểm sử dụng* (ERP `#oldEquipment`), tiêu đề đổi theo chế độ Thêm mới / Cập nhật thông tin thiết bị
- [x] FE: nút "Thêm số lượng" hiện cả ở dòng hàng Tân Phát (ERP không ẩn)
- [x] BE: `addQuantity` với dòng Tân Phát chưa có bản ghi thiết bị cũ → trả "Cần cập nhật thông tin thiết bị!" kèm dữ liệu để FE mở popup cập nhật (ERP `updateProductCustomer`)
- [x] BE: route `equipment/old` về quyền "Xem khách hàng" như ERP
- [x] FE+BE: bảng danh mục thiết bị bổ sung cột "Số BBBGNT hoặc BBXNCV" (join biên bản bàn giao nghiệm thu, 2 nhánh phiếu xuất + mượn/bán như ERP)
- [x] FE: hàng "công ty không bán" để TRỐNG Thương hiệu / Model / Số BBBGNT ở cả bảng lẫn popup Thêm số lượng (đúng `product_no_sale_name ? '' : ...` của ERP)
- [x] Chốt: ô "Số lượng cần thêm" giữ chỉ-số-dương, KHÔNG theo ERP (xem design.md)

## Test lại 9 task Redmine (2026-08-22)
- [x] #11162 (9 mục): icon popup xác nhận · placeholder 3 trường · nút Xem trước file · phân trang · Xem thêm tên thiết bị · bỏ Trạng thái ở chi tiết · bỏ "I –"/"II –" · dấu × ô tìm · ẩn Chọn tệp khi phiếu Chờ xử lý
- [x] #11163: sửa bảng I ghi lịch sử ("Thiết bị thêm mới" / "Thiết bị sửa thông tin" cũ→mới)
- [x] #11164: Thêm số lượng + Thêm trang thiết bị (2 bước như ERP)
- [x] #11165: user không quyền — danh sách rỗng, xem phiếu người khác 403, bản in 0 dòng, vẫn tự tạo được (đúng ERP)
- [x] #11166: popup Chuyển phòng hiện "Phòng tiếp nhận hiện tại"
- [x] #11168: "Lưu và gửi" không sinh dòng lịch sử trạng thái tự động
- [x] #11170 (4 mục): Xem thêm/Thu gọn · dấu × ô tìm · logo Tân Phát trong Excel · con trỏ vào ô tìm của dropdown
- [x] #11171: bỏ dấu — ở ô trống, rà 22 màn "Hoàn thành" (143 chỗ) — xem design.md
- [x] #11172: tải tệp ở phiếu xử lý yêu cầu (hiện tên + Xem trước / Tải xuống / Xóa)

Sửa thêm khi test: `V2BaseButton` không có prop `disabled` (phải dùng `interactable`) — 75 chỗ toàn repo còn sai, mới sửa trong màn này.

## Bộ lọc + letterhead Excel (2026-08-22)
- [x] Ô lọc GÕ TAY không tự tìm khi đang gõ — chờ Enter / nút Tìm kiếm; ô CHỌN giữ nếp đổi-là-tìm. Helper dùng chung `utils/filterAutoSearch.js`, áp cho 2 màn YCSCBH + Phiếu xử lý; quy ước ghi ở `list-page` mục 3b-4
- [x] Letterhead file Excel kéo ngang đúng bề rộng bảng (suy từ `widths`), cao theo tỉ lệ ảnh gốc đọc từ PNG; quy ước ghi ở `export-excel` mục 4b
- [x] #11168 (hiểu lại cho đúng): đổi trạng thái khi lưu phải ghi dòng RIÊNG nhóm "Thay đổi trạng thái", không gộp vào "Thay đổi thông tin" — sửa cả 2 service (YCSCBH + Phiếu xử lý), quy ước ghi ở skill `entity-history` mục 3a
- [x] #11165 (sửa lại): BỎ việc ẩn nút Xuất Excel / In danh sách theo quyền xem theo cấp — ai cũng in/xuất được đúng phần dữ liệu mình xem được (áp cho 3 màn: YCSCBH, Phiếu xử lý, Phiếu CCTT); quy ước ghi ở `list-page` mục 3b-5
- [x] Bản in phiếu: viền NGOÀI của bảng (nhất là viền phải) in ra nhạt gần mất — do `border-collapse` để nửa viền ngoài nằm ngoài hộp bảng, bảng `width:100%` nên nửa đó rơi ra ngoài vùng in và bị cắt. Fix ở `utils/print/reportPrintStyle.js`: chừa `padding: 1px` cho gốc bản in (áp cho MỌI mẫu in dùng popup xem trước)

## Phản hồi Redmine đợt 2 (2026-08-24)
- [x] #11162: thêm trạng thái ĐANG TẢI cho màn Xem chi tiết/Sửa (lớp phủ "Đang tải dữ liệu phiếu..." + thanh tiến trình Nuxt + bảng thiết bị không nhấp nháy câu "Chưa chọn thiết bị nào")
- [x] #11162: nút "Thay đổi" của ô đính kèm thiếu KHUNG — `V2BaseFile` nay render nút đó bằng `V2BaseIconButton tag="label"` (dùng chung khung/cỡ/hover, bỏ bộ style riêng). Áp cho mọi màn dùng `V2BaseFile`
- [x] #11163: lịch sử bảng thiết bị TÁCH DÒNG theo từng thiết bị — bỏ 3 "cột ảo" chuỗi gộp, chuyển sang khoá dạng BẢNG (`history_products` = mảng bản ghi) để bộ diff dùng chung tự in thêm/xoá/sửa từng dòng; giữ 3 khoá cũ trong bản đồ nhãn cho log CŨ
- [x] #11163: cột "File đính kèm" trong lịch sử hiện TÊN TỆP thay vì URL S3 (`attachmentFileName()`); FE thêm `white-space: pre-line` để log CŨ nhiều dòng cũng đọc được
- [x] #11164: validate nhảy sang ô "Hàng công ty tương đương" — 2 ô dùng chung khoá lỗi `product_id`; tách khoá riêng `equivalent_product_id`, đổi tick thì xoá `formError`, lỗi 422 map về đúng ô đang hiện
- [x] #11164: popup "Chọn hàng hóa áp dụng" — chip select2 bị cắt ĐẦU chữ (ô search inline làm `__rendered` cuộn ngang) → cho chip xuống dòng
- [x] #11164 (hiểu lại cho đúng): "không có scroll" là **cuộn NGANG + mất phân trang**, không phải cuộn dọc khối lọc. Nguyên nhân: `V2BaseTableScroll` chèn thêm 1 lớp div NGOÀI (`.v2-table-scroll`), CSS flex lại đặt ở lớp TRONG (`.erp-table-wrap` = `.v2-table-scroll__body`) — mà lớp trong nằm trong component con nên rule scoped còn **không hề áp dụng**. Lớp ngoài nở tự do, đẩy đáy bảng + phân trang ra ngoài popup (`overflow: hidden` nuốt mất). Fix: đặt `flex: 1 1 auto; min-height: 0` cho lớp NGOÀI + `::v-deep` cho lớp trong. Đo thật ở 1180×720: phân trang nằm trong popup, bảng 1346px > khung 1128px nên có thanh cuộn ngang ở CẢ trên và dưới. Đã BỎ `max-height: 55vh` của khối lọc (làm bộ lọc bị cắt)
- [x] #11164: thiết bị vừa thêm đẩy LÊN ĐẦU danh sách (2 popup Thêm mới đều emit bản ghi vừa tạo, form `onEquipmentAdded` reorder + về trang 1)
- [x] #11164: bảng I cũng để TRỐNG Thương hiệu/Model với hàng công ty không bán (khớp bảng II + đúng ERP `product_no_sale_name ? '' : ...`)
- [x] #11164: ẨN link "Thêm số lượng" ở dòng hàng Tân Phát đã xuất/giao — số lượng dòng đó suy từ phiếu xuất kho, ERP cộng sang bản ghi "Thiết bị cũ" cùng hàng hoá nên nhìn như cộng nhầm dòng. **Cố ý lệch ERP**, đã nêu trong ghi chú Redmine để bên test xác nhận
- [x] #11164: rút gọn tên thiết bị trên tiêu đề popup "Thêm số lượng" — làm ở `V2BaseModal` (dòng mô tả gói 1 dòng + `text-overflow: ellipsis`, rê chuột hiện `title` đầy đủ) thay vì cắt chuỗi bằng JS ở từng popup; áp cho MỌI popup dùng khuôn chung
- [x] #11164: chốt bề rộng cột "File đính kèm" 230px ở cả 2 màn phiếu — tên tệp dài kéo cột rộng gần hết màn hình
- [x] #11165: 403/404 → chuyển route sang trang 404 dùng chung `/pages/extras/404` (khuôn đang dùng ở phân hệ Đào tạo/Quyết định), dùng `replace` để nút Quay lại không kẹt vòng; bỏ toast + bỏ `router.replace` về danh sách. Áp cho cả 3 màn phiếu
- [x] #11166: Chuyển phòng tiếp nhận ghi log nhóm "Thay đổi thông tin" (`logCatalogUpdate` + snapshot) thay vì `logCatalogStatus`; dòng log bỏ chữ "Trạng thái:" thừa
- [x] #11170: bản in Phiếu YCSCBH mất Ghi chú — mẫu ERP 277 đặt biến `{{DIA_CHI}}` dưới nhãn "Ghi chú:" (mẫu KHÔNG có `GHI_CHU`); điền cả 2 tên biến, không sửa mẫu dùng chung. Mẫu 273 (Phiếu xử lý) không có chỗ cho Ghi chú → đã hỏi lại trong Redmine
- [x] #11170: responsive khối `V2BaseFormSection` dưới 1400px — tiêu đề 1 hàng, cụm nút xuống hàng dưới căn phải (khai cục bộ trong màn, không sửa component dùng chung)
- [x] #11171 (rà lại lần 2 theo yêu cầu): còn sót ở màn CHI TIẾT/tab — `assign-components/customer` (EquipmentTab, DocumentTable, CustomerForm: 23 chỗ), `CompanyAccountListResource` BE trả sẵn "—" cho Loại tiền, `SystemInfoSection` (popup Lịch sử dùng chung: 2 chỗ). Giữ "(trống)" trong lịch sử vì mang nghĩa khác
- [x] #11162 (chỉnh theo góp ý): bỏ lớp phủ chữ "Đang tải dữ liệu phiếu...", chỉ dùng chỉ báo dùng chung. Đổi `$nuxt.$loading` → `$safeLoadingStart/Finish` (`plugins/safe-loading.js`) vì `$nuxt.$loading` chỉ chạy khi CHUYỂN ROUTE, vào thẳng URL chi tiết thì không hiện gì; bổ sung luôn cho 2 màn Phiếu xử lý yêu cầu + Phiếu cung cấp thông tin (2 màn này trước đó không có chỉ báo nào)
- [x] #11164: thanh cuộn ngang PHÍA TRÊN của `V2BaseTableScroll` chỉ cao 3px (thanh dưới 6px) nên khó rê — khối không có nội dung thật nên tự co, lại bị co thêm khi nằm trong cột flex. Chốt `height: 8px` + `flex: 0 0 auto` ở component dùng chung
- [x] #11164: nút × của `V2BaseModal` bị đẩy RA NGOÀI mép popup khi dòng mô tả dài (đo: tràn 26px) — do khối tiêu đề để `w-100`; đổi sang `flex: 1 1 auto; min-width: 0` ở cả 2 cấp + `flex: 0 0 auto` cho nút ×
- [x] #11163 (phản hồi tiếp): các trường trong 1 dòng lịch sử dạng bảng ngăn nhau bằng `;` thay vì ` — ` (giá trị thật hay có sẵn gạch ngang nên không phân biệt được ranh giới) — sửa `CatalogHistoryService::rowText`
- [x] #11163 (phản hồi tiếp): file đính kèm trong lịch sử là LIÊN KẾT bấm được — BE giữ nguyên URL (bỏ `attachmentFileName`), FE thêm `components/assign/SystemInfoValue.vue` quét URL trong chuỗi rồi render `<a>` hiện TÊN TỆP, bấm mở `FilePreviewModal` dùng chung; định dạng không xem trước được thì TẢI VỀ bằng thẻ `<a download>` (không fetch→blob vì S3 chặn CORS). Áp ở `SystemInfoSection` nên MỌI popup lịch sử đều có

## In danh sách lớn — chốt trần 2.000 dòng (2026-08-24)
Triệu chứng user báo: "nhiều máy in không được". Đo thật (Phiếu CCTT, không lọc, tài khoản id 13):
4.980 dòng → HTML **3,84 MB**, BE 0,95s. BE không phải thủ phạm — trình duyệt mới là: chuỗi đó vừa
đổ vào DOM popup xem trước, vừa bị `document.write` chép sang cửa sổ in (nhân đôi), rồi phải dàn
~170 trang A4 ngang.
- [x] BE: trait dùng chung `Modules/CustomerCare/Services/Concerns/LimitsPrintListRows` — `limitedPrintRows()` (đếm tổng trên bản `clone` rồi mới `limit`) + `printListPayload()` trả `total/limit/truncated`. ⚠️ PHP 7.4 KHÔNG cho `const` trong trait → để trần là method `printListMaxRows()`
- [x] BE: áp cho cả 3 endpoint `printListData` (YCSCBH · Phiếu xử lý · Phiếu CCTT) — trước đó cả 3 đều `->get()` không giới hạn
- [x] FE: `reportPrintPreviewMixin` đọc `truncated` → dựng câu nhắc đủ 3 ý (in được bao nhiêu / tổng bao nhiêu / làm gì tiếp); `ReportPrintPreviewModal` thêm prop `notice`, hiện dải vàng nhạt TRÊN bản xem trước (không dùng toast — toast tắt mất, in xong mới biết thiếu dòng), và KHÔNG lọt vào bản in
- [x] Đo lại sau khi chặn: 2.000/4.980 dòng · HTML 3,84 → **1,55 MB** · BE 0,95 → **0,43s** · bộ nhớ 116 → **90 MB**

## Lịch sử: khoá dạng BẢNG hiển thị theo nhóm có nhãn (user chốt 2026-08-25)
Trước: một nhãn cột chung `Danh sách thiết bị:` rồi phân biệt bằng ký hiệu `+ / - / ~`, mỗi dòng in
cả bản ghi (`Thiết bị: X; Serial: Y; Nội dung yêu cầu: Z`) — đọc rất khó.
Sau: **mỗi nhóm một nhãn riêng, dòng chính là TÊN bản ghi**, phần còn lại thành phụ chú xám sau `—`.
- [x] BE `app/Services/CatalogHistoryService.php`: `rowListChange()` trả thêm `added_label` / `removed_label` / `changed_label` + `added_rows` / `removed_rows` (mỗi bản ghi tách `name` + `detail`); thêm `rowParts()` và `rowItemLabel()` (quy nhãn cột số nhiều "Danh sách thiết bị" về tên số ít "Thiết bị")
- [x] FE `components/assign/SystemInfoSection.vue`: render 3 nhóm theo thứ tự **thêm mới → đã xoá → sửa thông tin**; bỏ nhãn cột khi đã có nhãn nhóm; mọi dòng mở đầu bằng `- `; thêm `rowsOf()` + `groupLabel()` có fallback cho log cũ; CSS `.si-group-label` (xám #6b7280) + `.si-row-detail`
- [x] Sửa lỗi **dòng trống thừa**: `.si-change-old/.si-change-new` dùng `white-space: pre-line` nên mọi lần xuống dòng trong mã template thành dòng trống thật → viết nội dung mỗi dòng liền mạch trên một dòng mã
- [x] Cập nhật skill `entity-history` mục 4 + **mục 4b mới** + 1 dòng checklist
- [x] Verify trên dữ liệu thật (tạo log test rồi xoá): khối Lịch sử ở màn chi tiết và popup ở màn danh sách ra **giống hệt nhau**, 0 lỗi console
- [x] Regression màn Khách hàng (dùng `SystemLogService`, log CŨ chỉ có mảng chuỗi): vẫn chạy, nhãn suy từ tên cột — "Nhóm khách hàng đã xóa: - Gara sửa chữa ô tô", "Hãng xe đã xóa: - Toyota". Không phải chạy lại dữ liệu cũ

Kết quả hiển thị:
```
Thiết bị thêm mới:
- Bộ cờ lê 2 đầu 10 chi tiết (8x10 - 30x32 mm) có hộp — Serial: SN-003
Thiết bị đã xóa:
- Bơm dầu cầu, dầu hộp số, Model: OLP-12 — Serial: SN-001; Nội dung yêu cầu: Bơm yếu
Thiết bị sửa thông tin:
- Máy nén khí X: Serial: SN-002 → SN-002-MOI
```

## Ô chọn nhiều nuốt hết chỗ của bảng trong popup (user báo 2026-08-25)
Triệu chứng: popup chọn hàng hoá, chọn nhiều "Tính chất hàng hoá" thì không còn thấy bảng hàng hoá.
Nguyên nhân: quy ước cũ (skill modal-popup bẫy 10) cho chip xuống dòng để chống cắt chữ nhưng KHÔNG
chặn trần chiều cao -> ô nở vô hạn theo số chip.
Đo thật (màn 1200x813, chọn hết 17 tính chất):

| | Trước | Sau |
| --- | --- | --- |
| Cao ô lọc | 536px | 88px (cuộn trong ô) |
| Cao khối lọc | 722px | 274px |
| Khung bảng còn lại | 2px | 277px |
| Số dòng thấy được | **0** | **6** |

- [x] Sửa ở **component dùng chung `components/V2BaseSelect.vue`** (user chốt phạm vi rộng nhất): `max-height: 86px; overflow-y: auto` cho vùng chip — áp cho MỌI select chọn nhiều, popup lẫn bộ lọc màn danh sách. File này dùng **CRLF**, đã giữ nguyên (diff đúng 8 dòng thêm)
- [x] Bỏ rule trùng vừa thêm ở `ProductSearchModal.vue`, để một nguồn duy nhất
- [x] Cập nhật skill `modal-popup` bẫy 10: thêm vế "phải chặn trần" + bảng số đo + cách tự kiểm 1 dòng
- [x] Verify: luật ăn từ component chung (`max-height` tính ra 86px), popup giữ 6 dòng khi có 17 chip, 0 lỗi console

### Sửa lỗi lịch sử — tệp đính kèm ở dòng thêm/xoá (2026-08-25)
- [x] Dòng "Thiết bị thêm mới" / "Thiết bị đã xóa" hiện nguyên URL dài của tệp, trong khi dòng "Thiết bị sửa thông tin" lại ra link gọn. Nguyên nhân: phần CHI TIẾT của dòng (`r.detail`) in bằng `{{ }}` thô, không qua `SiValue` — mà chuỗi chi tiết do máy chủ ghép từ nhiều cột nên URL gần như luôn nằm ở đó
- [x] Cho `r.detail` (cả nhóm thêm và nhóm xoá) và `m.name` của nhóm sửa đi qua `SiValue` → hiện "File đính kèm: <tên tệp>" dạng link mở popup xem trước, giống hệt nhóm sửa
- [x] Cập nhật `.claude/skills/entity-history/ui-base.md`: mục 5 thay bằng markup thật đang chạy, thêm §5a (ba nhóm có nhãn, bỏ dấu `~ - +`), §5b (**6 vị trí** bắt buộc dùng `SiValue`), §5c (bẫy `white-space: pre-line`); mục 8 bỏ dòng dạy sai "dựng Loại hành động từ log"
- [x] Verify: render thật dòng log của phiếu `5705` → ra thẻ liên kết, trên màn chỉ còn tên tệp, không còn URL thô

### Fix lỗi validate bám sai dòng khi xoá/thêm dòng trong bảng (2026-08-25)
- [x] Thêm `utils/rowFieldErrors.js` (`removeRowErrors` / `dropRowErrorsFrom` / `clearRowErrors`) — dọn khoá lỗi 422 gắn chỉ số dòng (`products.2.serial`) mỗi khi mảng dòng đổi
- [x] Áp vào chỗ xoá / thêm / chuyển dòng của form màn này; đổi khách hàng (xoá cả bảng) thì xoá hết lỗi của bảng

### Bộ tài liệu bàn giao (2026-09-03)
- [x] `testcase.xlsx` — cập nhật lại theo hành vi hiện tại: bản in là CỬA SỔ XEM TRƯỚC (không mở tab mới), thêm TC trần in 2.000 dòng, TC in ngay dưới trần, TC dòng tiến độ khi xuất Excel. Tổng **99 TC**, P0 52%, bộ kiểm thuật ngữ sạch. Sinh lại bằng `gen_testcase.py`
- [x] `SRS - Yêu cầu kiểm tra sửa chữa - bảo hành.docx` — form chuẩn 4 chương, 13 chức năng FR-01…FR-13, 12 quy tắc nghiệp vụ BR-01…BR-12, 38 trang, 27 ảnh (sơ đồ use case + ảnh chụp thật). Sinh bằng `gen_srs.py`
- [x] `HDSD_Yeu cau kiem tra sua chua - bao hanh.docx` — 13 chương, 9 bảng, 18 ảnh chụp thật; đủ mục "Vào màn này bằng cách nào" (2 lối vào), hướng dẫn theo từng quyền, bảng từng trường + giá trị điền sẵn cho form lập phiếu. Sinh bằng `gen_hdsd.py`
- [x] Ảnh chụp thật để ở `wrr_shots/` (18 ảnh, Playwright 1440×900) — KHÔNG commit, đã nhúng sẵn trong .docx
- [x] Thêm `.plans/gop-db/_mac_docx.py`: lớp tương thích macOS cho 2 engine tài liệu (font vẽ sơ đồ + cập nhật mục lục bằng Word qua AppleScript thay PowerShell). KHÔNG sửa file skill dùng chung của team

### Sửa SRS theo phản hồi tester (2026-09-03)
- [x] Tester báo SRS chưa đúng mẫu → lấy `SRS - Danh mục quốc gia.docx` trên Drive làm chuẩn, sửa 5 điểm: mỗi mục Giới thiệu mở đầu bằng dòng "Quy tắc chung: Áp dụng SRS Các quy tắc chung SRS_Các quy tắc chung_VN_1.0 - …"; mục Layout ghi đường bấm **Menu** thay cho URL; bảng mô tả giao diện **rút cột theo loại chức năng** (4/5/6/7/8 cột) thay vì cố định; Phần 4 mở đầu bằng dòng "Quy tắc áp dụng…"; bảng quyền bỏ cột Ký hiệu Q1/V1, ma trận dùng tên quyền làm tiêu đề cột
- [x] Script chuyển đổi 1 lần: `.plans/gop-db/_upload/srs_theo_mau.py` (dùng `ast` để đổi lời gọi `ui_table`/`layout`, cắt chuỗi **theo byte** vì `col_offset` của ast tính bằng byte UTF-8 — cắt theo ký tự làm hỏng nguồn)
- [x] Sinh lại + đẩy đè lên Drive (giữ nguyên file ID nên link cũ vẫn đúng)

### Dựng lại SRS lần 2 theo mẫu tester (2026-09-03)
- [x] Tester vẫn báo chưa đúng chuẩn sau lần vá đầu → **viết lại hẳn generator**, bám khung `SRS - Danh mục quốc gia.docx` (bản mẫu tester chỉ định): thứ tự chức năng theo mẫu (Xem danh sách → Tìm kiếm → Thêm/Lập → Chỉnh sửa → Xóa → thao tác trạng thái → Xem chi tiết → Lịch sử → In → Xuất Excel → Tuỳ chỉnh cột), mục Mục đích viết dạng dòng thường (mẫu không dùng gạch đầu dòng), mỗi mục Giới thiệu mở đầu bằng dòng "Quy tắc chung: Áp dụng SRS Các quy tắc chung…", Layout ghi "Đường dẫn màn hình → Menu → đường bấm" và bỏ hẳn URL, bảng giao diện rút cột theo loại chức năng, Phần 4 mở đầu bằng "Quy tắc áp dụng…"
- [x] Đối chiếu bản mới với mẫu: 13 mục Giới thiệu / 14 dòng Quy tắc / 13 dòng Menu / 8 biểu đồ Use Case / 0 chỗ còn URL; khổ giấy, lề, style Heading trùng mẫu
- [x] Đẩy đè lên Drive, giữ nguyên file ID nên link trong sheet theo dõi không phải sửa

### Chốt lại file mẫu SRS (2026-09-03)
- [x] **Phát hiện nguyên nhân tester chê 2 lần**: `SRS_MAU.docx` đóng gói trong skill ĐÃ ĐỔI thành “SRS - Phiếu đề nghị thu tiền” (chứng từ, cùng dạng 2 màn này), trong khi tôi đang bám “SRS - Danh mục quốc gia” lấy trên Drive — file danh mục đó chưa có phân quyền nên bỏ cột Ký hiệu và rút cột bảng giao diện, dẫn tôi đi sai. **Chuẩn là SRS_MAU trong skill.**
- [x] Quay lại bản generator gốc (giữ 2 bảng quyền có cột Ký hiệu Q/V, ma trận dùng Q/V làm tiêu đề cột, bảng giao diện 7 cột cho chức năng chỉ đọc / 8 cột cho chức năng nhập liệu, Mục đích dạng gạch đầu dòng) rồi chỉ bổ sung 3 điểm còn thiếu so với mẫu: dòng “Quy tắc chung: Áp dụng SRS Các quy tắc chung…” ở mỗi mục Giới thiệu; mục Layout ghi “Đường dẫn màn hình → Menu: …” và bỏ URL; Phần 4 mở đầu bằng dòng “Quy tắc áp dụng…”
- [x] **Phần 4 đổi sang BẢNG 5 cột** `STT | Mã quy tắc | Tên quy tắc | Mô tả | Phạm vi áp dụng` đúng như mẫu, thay cho các đoạn BR + gạch đầu dòng
- [x] Đối chiếu số liệu với SRS_MAU: 2 bảng Ký hiệu · ma trận Q/V · bảng giao diện 7/8 cột · 14 dòng Quy tắc chung · 15 dòng Menu · 0 chỗ còn URL · Phần 4 là bảng 12 quy tắc
- [x] Đẩy đè lên Drive, link cũ giữ nguyên

### Dùng đúng API mới của skill (2026-09-03, lần cuối)
- [x] **Nguyên nhân thật của 3 lần lệch**: đầu phiên tôi đọc `srs-documenter/SKILL.md` khi nó còn là bản cũ; skill được cập nhật lúc 11:16 cùng ngày (đổi bản mẫu sang “SRS - Phiếu đề nghị thu tiền”, thêm 4 điểm của form 2026-08-28 và các hàm mới). Skill KHÔNG sai — tôi gọi API cũ
- [x] Chuyển 2 generator sang đúng hàm của lib: `d.rule_ref()` (đoạn Quy tắc chung có **hyperlink thật** sang SRS quy tắc chung, đúng anchor theo nhóm) · `d.layout(menu=…)` · `d.rule_table()` (Phần 4 bảng 5 cột) · **`d.overview_figure2()`** thay cho `overview_figure()` đã bỏ
- [x] Sơ đồ tổng quan vẽ lại theo phân cấp: `mains` = 3 màn thật (danh sách, lập phiếu, chi tiết) nối thẳng tới actor; 10 thao tác còn lại là `subs` nối bằng «extend»/«include» vào đúng màn cha — trước đó vẽ phẳng 12 use case nối thẳng actor, sai nghiệp vụ
- [x] Chạy đúng bộ tự kiểm trong SKILL.md: 15 dòng Menu · 13 đoạn Quy tắc chung · 1 câu dẫn Phần 4 · 14 hyperlink · Phần 4 là bảng 5 cột · không còn “URL đầy đủ” và các mục đã bỏ

### Sửa sơ đồ UML tổng quan (2026-09-05)
- [x] FR-05 Sửa và FR-10 Xóa đang «extend» của **FR-04 Lập phiếu yêu cầu** — sai hoàn toàn
- [x] **Đối chiếu `SRS_MAU.docx` của skill** (Phiếu đề nghị thu tiền — cùng dạng chứng từ) để chốt khuôn, thay vì tự suy: mẫu cho **Sửa phiếu là use case CHÍNH nối thẳng actor** (không phải extend), **Xóa phiếu là «extend» của XEM DANH SÁCH** (không phải của chi tiết), còn In / Lịch sử / các thao tác duyệt–từ chối mới «extend» màn Chi tiết
- [x] Vẽ lại đúng khuôn đó: mains = FR-01 Danh sách · FR-04 Lập phiếu · **FR-05 Sửa phiếu** · FR-06 Chi tiết (4 use case nối thẳng actor); «extend» FR-01 = FR-02 Lọc, FR-03 Cấu hình cột, **FR-10 Xóa**, FR-12 Xuất Excel; «extend» FR-06 = FR-07 Chuyển phòng, FR-08 Từ chối, FR-09 Tạo phiếu xử lý, FR-11 In, FR-13 Lịch sử
- [x] Actor cập nhật theo: Người lập phiếu → [danh sách, lập, sửa, chi tiết]; Phòng tiếp nhận xử lý → [danh sách, chi tiết]
- [x] Giữ lại 2 câu ở mục 1 Mục đích đã được rút gọn trên bản Drive (bản local trước đó còn câu dài) — đưa ngược vào `gen_srs.py` để lần chạy sau không mất
- [x] Chạy lại `gen_srs.py`, đẩy đè lên Drive — file ID `1xdJN54n1dfcWDWYfjS0KWvd1nYT6eGAL` giữ nguyên, link cũ vẫn chạy

### Redmine #11583 — lưu xong quay về danh sách thiếu `?type=all` (2026-10-10)
- [x] Đọc task + 5 phản hồi: phiếu xử lý (chứng từ 2) đã được @Manh Cuong vá ở commit `a30080c64` (07/10) và bản build trên dev-hrm ĐÃ có `?type=all`; phản hồi #4 báo thêm lỗi y hệt ở **Lưu nháp phiếu yêu cầu** — chưa sửa
- [x] `WarrantyRepairRequestForm.vue`: thêm hằng `LIST_URL = '/customer-care/warranty-repair-requests?type=all'` (khuôn giống form phiếu xử lý), dùng cho `url-back` V2Footer, `afterSaveRedirect` sau Lưu nháp / Lưu và gửi, và điều hướng sau Xóa
- [ ] User kiểm lại trên trình duyệt sau khi deploy (cả 2 màn)

### Redmine #11632 — "Lưu và gửi" báo lỗi nhỏ giọt từng trường (2026-10-14)
- [x] Nguyên nhân: `submit()` chỉ chặn `customer_id` rồi `return`, phần `required` còn lại để BE trả 422 → user sửa ô này xong bấm lại mới thấy ô tiếp theo (đúng cái CLAUDE.md đã chốt 06/10 là phải bỏ)
- [x] FE: thêm `collectRequiredErrors(status)` gom lỗi của MỌI ô bắt buộc trong một lượt, map thẳng vào `formError` → tất cả đỏ cùng lúc; tập ô bám đúng `WarrantyRepairRequestRequest::rules()` (Lưu nháp chỉ Khách hàng + Tên thiết bị; Gửi đi thêm Người liên hệ · Địa chỉ sửa chữa · Ghi chú · Phòng tiếp nhận · ≥1 thiết bị · mỗi dòng Nội dung yêu cầu + Serial khi không chọn serial từ danh mục)
- [x] FE: thêm toast "Bạn chưa nhập đầy đủ thông tin." + `scrollToFirstError(this.$el)` (bảng thiết bị dài thì nhảy tới đúng dòng — skill form-validate mục 3d)
- [x] Test Playwright trên :3000 (bản `develop`): form trống bấm Lưu và gửi → **6 ô đỏ cùng lúc** (Khách hàng · Người liên hệ · Địa chỉ sửa chữa · Ghi chú · Phòng tiếp nhận · "Vui lòng chọn ít nhất một thiết bị"), trước fix chỉ 1 ô
- [x] Test theo dòng: 3 dòng thiết bị (dòng 1 thiếu nội dung + serial · dòng 2 đủ · dòng 3 thiếu tên + nội dung, có serial_id nên KHÔNG đòi serial) → ra đúng 8 khoá lỗi, dòng đủ không bị báo oan
- [x] Test Lưu nháp: chỉ Khách hàng + Tên thiết bị bị chặn, các ô khác để trống vẫn lưu được
- [ ] User kiểm lại trên dev sau khi deploy
- 📌 Phát hiện thêm (CHƯA sửa, chờ user chốt vì ngoài phạm vi task): 2 form cùng kiểu chặn sớm — `wr-information-requests/components/WrInformationRequestForm.vue` và `wr-quotations/components/WrQuotationForm.vue`

### Redmine #11632 — làm lại theo hướng user chốt 14/10/2026: FE chỉ lo ĐỊNH DẠNG
- [x] Bản đầu (commit `cd475b611`) tự kiểm `required` ở FE bằng `collectRequiredErrors()` — **đã bỏ**: user chốt FE không nhân đôi tập `required` vì Lưu nháp không có required, BE đã phân biệt sẵn qua `isSending()`
- [x] Nguyên nhân thật của lỗi nhỏ giọt: FE **chặn sớm** rồi `return` (ô Khách hàng) nên request không đi lên; máy chủ vốn trả 422 kèm ĐỦ ô thiếu trong một lần
- [x] `WarrantyRepairRequestForm`: bỏ chặn sớm, giữ `validateAll(null, { vmId: null })` cho rule định dạng, 422 → `formError` + `scrollToFirstError`; bỏ cờ `touched` (không còn chỗ dùng)
- [x] `WrQuotationForm` (Báo giá): **thiếu hẳn** `validateAll` → rule định dạng của `WrDeviceLinesTable` (ô "Thời gian có vật tư") không chặn khi lưu, đúng bẫy skill form-validate 3c. Đã thêm `validateAll(null, { vmId: null })` + `scrollToFirstError` ở cả nhánh định dạng và nhánh 422
- [x] `WrInformationRequestForm` (CCTT): thêm `scrollToFirstError` 2 nhánh, bỏ `touched`
- [x] Sửa lỗi "mất tích": ô chỉ đọc **Người liên hệ** / **Địa chỉ sửa chữa** (và **mẫu điều khoản** ở CCTT) bị BE đòi khi gửi nhưng không có chỗ hiện → người lập chỉ thấy nút Lưu không ăn. Đã thêm dòng lỗi + viền đỏ; địa chỉ gom 2 khoá `customer_address`/`delivery_place` qua computed `diaChiError`
- [x] Test Playwright trên :3000 — Yêu cầu KT SC-BH: form trống bấm Lưu và gửi → **6 ô đỏ cùng lúc** (câu lỗi do BE trả), Lưu nháp → đúng 1 ô Khách hàng
- [x] Báo giá: Lưu và duyệt form trống → **4 ô đỏ cùng lúc** (trước khi thêm chỗ hiện lỗi chỉ 2); Lưu nháp → 1 ô
- [x] CCTT (phiếu `TPE.PCCTT.THU-UI`): bỏ trống 3 ô bắt buộc → **3 ô đỏ cùng lúc** (Người liên hệ · Địa chỉ sửa chữa · Điều khoản); phiếu không bị ghi dữ liệu rỗng (422 chặn, DB giữ nguyên 1.327 ký tự điều khoản)
- [ ] User kiểm lại trên dev sau khi deploy

### Redmine #11632 — rà lại lần 2 sau khi user nhắc "lỗi BE phải hiện dưới ô, không dùng toast" (14/10/2026)
- [x] Grep `if (!this.form.` trong hàm submit cả 3 form: còn sót **1 chỗ chặn sớm** ở CCTT (`warranty_repair_handle_request_id`) trong khi BE đã có `required|exists` + đúng câu lỗi đó → đã gỡ, để 422 hiện dưới ô "Phiếu xử lý yêu cầu" (ô đó vốn đã có `fieldError`)
- [x] Đối chiếu từng khoá `required` của 3 `FormRequest` với chỗ hiện lỗi trên màn — thiếu 2 chỗ, đã vá:
  - `WarrantyRepairRequestForm`: khoá `customer_address` không có ô riêng (payload lấy từ ô "Địa chỉ sửa chữa") → thêm computed `diaChiError` gom `delivery_place` || `customer_address`
  - `WrQuotationForm`: ô "Chọn mẫu điều khoản báo giá" (`quotation_term`) BE đòi khi Lưu và duyệt nhưng không có dòng lỗi → đã thêm + viền đỏ
  - Khoá `customer_name` bỏ qua: hệ quả của `customer_id`, ô gốc đã đỏ
- [x] `WarrantyRepairRequestForm` vẫn còn cờ `touched` ở 15 chỗ (bản trước chỉ gỡ ở 2 form kia) → gỡ hết; lỗi `required` chỉ đến từ 422 nên không cần
- [x] Đo lại trên :3000 — Yêu cầu KT SC-BH: form trống + Lưu và gửi → **6 ô đỏ**, Lưu nháp → **1 ô** (Khách hàng); Báo giá: form trống + Lưu và duyệt → **6 ô đỏ** (trước khi vá `quotation_term` là 5)
- [x] CCTT: gỡ liên kết phiếu gốc rồi gửi → 422 hiện **inline dưới ô "Phiếu xử lý yêu cầu"**, không toast; phiếu 10370 nguyên trạng (status 1, phiếu gốc 5291)
- [x] Sửa docblock `WarrantyRepairRequestRequest` (còn ghi "FE chỉ gắn required cho Khách hàng")
- [x] Skill `form-validate`: nói rõ lỗi BE phải hiện dưới đúng ô — toast chỉ là câu nhắc chung, không truyền nội dung lỗi của một trường; khoá là trường ẩn thì gắn dòng lỗi dưới ô chỉ đọc đang hiện mã phiếu
- [ ] User kiểm lại trên dev sau khi deploy

### Check (29/10/2026) — ô chọn Khách hàng màn Tạo đang dùng component gì (chỉ điều tra, không sửa code)
- [x] Ô hiển thị: `V2BaseInput` `readonly` + class `picker-input`, `@click.native="openCustomerModal"` (`WarrantyRepairRequestForm.vue` dòng 27-38) — không phải select
- [x] Popup chọn: `components/modals/ChooseErpCustomerModal.vue` (id `choose-erp-customer`), gọi `GET assign/customers` (`all_business=1`, `status=1`), emit `event` `{ type: 'choiceCustomer', data }` → `onCustomerSelected()` điền mã/tên/loại KH rồi nạp liên hệ, địa chỉ, thiết bị
### Check (29/10/2026) — ô "Số phiếu đề nghị" màn Phiếu thu có dùng chung ô chọn với ô Khách hàng (Yêu cầu KT SC-BH) không — chỉ điều tra
- [x] Dùng chung KIỂU ô: `V2BaseInput` readonly + class `picker-input`, bấm vào ô mở popup (`BillIncomeForm.vue` dòng 25-35)
- [x] KHÁC popup: Phiếu thu dùng `IncomeRequestSearchModal.vue` riêng (GET `finance/bill-incomes/search-income-requests`, emit `choose`), không dùng `ChooseErpCustomerModal`

### Check (29/10/2026) — kiểm kê toàn hrm-client: ô "bấm vào hiện popup để chọn" đang dùng component gì (chỉ điều tra)
- [x] Quét mọi thẻ `readonly` + `@click` trong `pages/` + `components/` (script tạm, không lưu vào repo)
- [x] `V2BaseInput readonly` + class `picker-input`: 43 ô / 27 file (Tài chính, Kho, Chăm sóc KH, EquipmentTab) — CSS `.picker-input` KHÔNG có ở file chung, mỗi file tự copy (22 file tự khai), chỗ `@click`, chỗ `@click.native`
- [x] Bọc sẵn thành component: chỉ `pages/finance/product-export-requests/components/SourcePicker.vue` (cục bộ)
- [x] `<input class="form-control" :readonly="true" @click>` thường: 2 ô chọn KH (CustomerBlock Dự án TKT, GeneralInfo Cuộc họp) + 25 ô mở Google Map (Giao việc, Chấm công)
- [x] Không có component dùng chung toàn hệ thống cho kiểu ô này
- [x] (bổ sung cùng ngày) Hỏi lại "đã có màn nào dùng V2BasePickerInput chưa": KHÔNG có component tên đó. NHƯNG có sẵn `components/V2BasePickerField.vue` (Redmine #11044) — ô dạng div, bấm mở popup qua `@open`, hỗ trợ chọn đơn/chọn nhiều (chip). 13 chỗ / 9 file: Cuộc họp (MeetingReport) + 8 màn Kho (position-transfers, các báo cáo tồn kho/thẻ kho). → Kết luận "không có component dùng chung" ở mục trên là SAI (script chỉ quét thẻ readonly nên bỏ sót)
- [x] (bổ sung cùng ngày) Ô "Phiếu đề nghị nhập kho" màn `finance/warehouse-imports/create`: KHÔNG dùng `V2BaseInput`/`V2BasePickerField` mà là KIỂU THỨ 3 — `<div class="source-select">` tự dựng (Redmine #11762, khuôn màn Phiếu nhập hàng): bấm cả ô mở popup, có nút x bỏ chọn + icon kính lúp; style ở `wi-shared.scss`. Popup: `RecordPickerModal.vue` (id `wi-source-picker`, GET `finance/warehouse-imports/create-sources`, emit `choose` → `loadSource`). Màn Sửa hiện link sang đề nghị, không cho đổi. Kiểu `.source-select` còn dùng ở các màn nhập/xuất kho khác (Phiếu nhập hàng, ĐN nhập hàng, xuất hàng, tồn đầu kỳ, nhập thừa thiếu, ĐN nhập kho) → bản kiểm kê ở trên sót kiểu này

### Thử nghiệm (29/10/2026) — thêm icon kính lúp vào ô `picker-input` giống ô "Phiếu đề nghị nhập kho" (`.source-select`)
- [x] Làm thử CHỈ trên ô Khách hàng của `WarrantyRepairRequestForm.vue` (không sửa `V2BaseInput` dùng chung): icon `ri-search-line` qua slot `suffix`, đặt nổi trong ô bằng CSS scoped, ẩn ở chế độ xem
  - Template compile 0 lỗi, SCSS biên dịch OK; CHƯA mở trình duyệt kiểm hình
  - [x] User yêu cầu icon nhỏ + mờ như placeholder: 14px #6b7280 → 12px #adb5bd (màu placeholder của V2BaseInput), padding-right 30 → 28px
  - [x] User bảo to thêm 1 xíu: icon 12px → 13px (bằng cỡ chữ ô)
- [ ] User xem rồi quyết định có nhân ra 43 ô `picker-input` không (và có thêm nút x bỏ chọn như `.source-select` không)

### Component dùng chung `V2BasePickerInput` (29/10/2026) — gom ô "bấm vào mở popup để chọn"
User chốt: thay 43 ô `picker-input` + 9 ô `.source-select` + 2 ô `<input readonly>` chọn KH; GIỮ NGUYÊN `V2BasePickerField` (chọn nhiều dạng chip) và 25 ô Google Map; nút × bỏ chọn BẬT CHO MỌI Ô.
- [x] Tạo `components/V2BasePickerInput.vue` (bọc V2BaseInput readonly; icon kính lúp 13px #adb5bd; nút × hover đỏ; `disabled` dùng màu khoá chung; emit `open`/`clear`)
- [x] Nhóm A — CSKH + Kho + màn cũ: WarrantyRepairRequestForm (gỡ bản thử), WrQuotationForm, AddExternalEquipmentModal, AddOldEquipmentModal, EquipmentTab, CustomerBlock, GeneralInfo, position-inventory-results, self-inventories
- [x] Nhóm B — Tài chính thu/điều chỉnh: addition-accounting-requests (Form + DetailTable), bill-adjust-dept-requests/AdjustDetailTable, bill-adjust-depts (AccountingDetailTable + Form), bill-income-reports, bill-income-requests, bill-incomes
- [x] Nhóm C — Tài chính chi/khác: bill-payment-authorizations, bill-payment-requests (Form + DetailTable), bill-payments, borrow-exports, borrow-sell-requests, buy-service-accounting-requests, buy-service-accountings, delivery-requests, product-export-requests/SourcePicker
- [x] Nhóm D — `.source-select`: product-exports/create, product-import-requests, product-imports, warehouse-imports (Form + LotEditor + wi-shared.scss), beginning-stocks, exc-shortage-imports, import-requests
- [x] Mỗi ô: handler `clear` dọn đúng dữ liệu mà handler chọn đã điền (kể cả dòng chi tiết kéo theo, ô phụ thuộc); xoá CSS `.picker-input`/`.source-select` thừa
- [x] Verify: compile template + SCSS từng file; grep còn sót `picker-input` / `source-select`
- [x] Bổ sung skill `select-and-input-state` mục 2d (ô chọn qua popup → V2BasePickerInput), mô tả skill + checklist tự kiểm
- [x] Thêm prop `disabledPlaceholder` (câu giải thích khi ô khoá + trống): dùng ở CustomerBlock (lockPicker), ProductImportRequestForm ("Chọn loại yêu cầu trước"), ô Hợp đồng theo dòng khi chưa chọn đối tượng
- [x] Kết quả: 54 ô / 35 file, template compile 0 lỗi, không còn `picker-input` / `source-select` / `mf-picker`. File cha sửa thêm: CustomerInfoSection, BillAdjustDeptRequestForm, AdditionAccountingRequestForm, BillAdjustDeptForm, BillPaymentRequestForm, ProductExportRequestForm. SourcePicker giữ wrapper (có hỏi xác nhận đổi/bỏ nguồn)
- [ ] User chốt các hành vi × tự quyết: Báo giá bỏ "Số phiếu CCTT" → xoá cả form; Phiếu chi/UNC bỏ phiếu đề nghị → giữ "Loại chi"; BillIncomeReport bỏ KH → mất "Khách không rõ"; bỏ HĐ/đối tượng → reset tick dư nợ đầu kỳ; Đề nghị thanh toán bỏ đối tượng → xoá bảng chi tiết; Đề nghị giao hàng bỏ HĐ → mất YCXH + dòng hàng
- [ ] User kiểm trên trình duyệt: ô hẹp trong bảng (AccountingDetailTable, AdjustDetailTable, LotEditor, BeginningStockForm) chữ có bị icon đè; ô khoá ở Dự án TKT chuyển nền xám

### Checkpoint — 2026-10-29
Vừa hoàn thành: component V2BasePickerInput + đổi 54 ô + skill select-and-input-state mục 2d
Đang làm dở: —
Bước tiếp theo: user kiểm trên trình duyệt + chốt 6 hành vi nút × ở trên
Blocked: 
- [x] User thấy icon vẫn nhỏ: kính lúp + nút × 13/14px → 15px, padding-right 28/46 → 30/50px; sửa số trong skill mục 2d
- [x] User chốt cỡ icon 14px (kính lúp + ×), padding-right 28/48px
- [x] Commit `8910ead19` + push hrm-client nhánh `develop` (40 file) theo yêu cầu user

### #12606 (10/12/2026) — Thêm trạng thái cạnh mã phiếu trên tiêu đề màn chi tiết
- [x] Màn chi tiết `_id/index.vue` dựng tiêu đề bằng helper chung `buildDetailPageTitle` (skill list-page 7.1): mã in đậm + `(Trạng thái)` tô màu `status_color` — BE đã trả `status_text`/`status_color` ở API chi tiết, không sửa BE
- [x] Verify compile template

### Check (10/12/2026) — Đồng nghiệp hỏi luồng + quyền thao tác chuỗi YC KT SC-BH → Phiếu xử lý → Phiếu CCTT → Phiếu bảo hành
- [x] Đối chiếu code hiện tại (mã quyền GĐ3): YC tạo không cần quyền; Tạo phiếu xử lý / Từ chối / Chuyển phòng = `customer_care.yeu_cau_di_kiem_tra_sua_chua_bao_hanh.confirm` ("Xử lý yêu cầu sửa chữa") + đúng phòng tiếp nhận + YC Chờ xử lý; Tạo phiếu CCTT = `customer_care.phieu_cung_cap_thong_tin.create` + phiếu xử lý Chờ CCTT; Phiếu bảo hành tự sinh khi gửi CCTT có khối A (mã `phieu_bao_hanh.create` không nơi nào dùng); Báo giá = người lập YC, không cần quyền. Không sửa code.

### #12611 (10/12/2026) — Màn danh sách: sort Ngày cập nhật, mã phòng người xử lý, ô tìm nhanh, placeholder
- [x] Sort cột "Ngày cập nhật": BE thêm `updated_at` vào `SORT_FIELDS`, FE cột `updated_at` bật `sortable`
- [x] Cột "Người xử lý" ra "Tên NV - Mã phòng" như Người tạo/Người cập nhật: ListResource dùng `employeeAuditLabel`, eager load `approver.info.department` (danh sách + xuất Excel)
- [x] Ô tìm nhanh BỎ tìm theo người tạo (user chốt 10/12: lọc người tạo dùng dropdown "Người yêu cầu" sẵn có = `created_by`) — BE bỏ nhánh EXISTS, FE sửa placeholder "Tìm theo mã phiếu, tên khách hàng"
- [x] Ô lọc "Tên thiết bị" thêm placeholder "Nhập tên thiết bị"
- [x] Verify: php -l, compile template, smoke API sort/keyword

### #12612 (10/12/2026) — Form Tạo/Sửa: thêm nhanh liên hệ/địa chỉ, mã phòng, thêm dòng thiết bị gõ tay, icon ×, căn ô
- [x] Ô Người liên hệ + Địa chỉ sửa chữa: nút `V2BaseQuickAddButton` "Thêm nhanh" (khuôn AssemblyRequestForm) — dùng lại `AssignOtherContactQuickAddModal` + `DeliveryPlaceQuickAddModal`, thêm xong chọn luôn
- [x] Dropdown Phòng tiếp nhận xử lý: BE `optionsData` trả nhãn "Mã - Tên phòng"
- [x] Bảng I: nút "Thêm thiết bị" thêm dòng gõ tay như ERP `addNewProduct` (`type='new'`: ô Tên thiết bị + chọn Thương hiệu + gõ Serial); BE `optionsData` trả `brands` (ERP `Brand::getForSelect`), `syncProducts` bù `brand_name` theo `brand_id`
- [x] Popup/khối Danh mục thiết bị: ô tìm chừa chỗ cho dấu × (chữ không chạy dưới icon)
- [x] Căn thẳng ô Nội dung yêu cầu với ô Chọn tệp: `<label class="v2-file">` dính `margin-bottom:.5rem` của Bootstrap → bỏ margin trong bảng của màn (không sửa V2BaseFile chung)
- [x] Verify: php -l, compile template, smoke optionsData

### #12614 (10/12/2026) — Danh mục thiết bị KH, thêm nhanh KH, ô số lượng
- [x] Điều tra "Etek Green HRM có thiết bị, ERP không": chạy thẳng ERP `CustomerManagerController::getListProductOfCustomer` trên gop_db → ERP CÓ ra (product 33535, PYCXH-21603), chỉ khác TÊN: ERP hiện `products.name` hiện tại, HRM hiện tên chụp trên phiếu xuất. User chốt 10/12: KHÔNG sửa code (hàm chung buildTanPhatRows), trả lời tester
- [x] "Thêm số lượng" giống ERP (user chốt 10/12, đảo quyết định #11164): FE màn này GỘP dòng hàng đã xuất + Thiết bị cũ cùng `product_id` thành 1 dòng (SL cộng dồn, serial gộp) như ERP `getListProductOfCustomer`, link hiện ở mọi dòng; không sửa hàm chung `equipmentList`
- [x] Ô Khách hàng: nút "Thêm nhanh khách hàng" (QuickAddCustomerModal, khuôn Meeting) — gate `assign/customers/my-permissions.create`, fail-closed; tạo xong chọn luôn
- [x] Popup Thêm số lượng: ô chỉ nhận số (`@input.native` + `sanitizeNumberEvent`), tên trường in đậm chữ đen
- [x] Popup Thêm mới trang thiết bị (Thiết bị cũ): ô Số lượng chỉ nhận số (cùng cách)
- [x] Verify compile 3 file

### #12615 (10/12/2026) — Bản in phiếu: tên người yêu cầu, giãn cột Tên thiết bị, cụm chức danh ký 1 dòng
- [x] Mẫu ERP 277 không có chỗ tên dưới chức danh ký → chèn lúc BE render (khuôn #11918, KHÔNG sửa `report_templates` dùng chung ERP): dưới "NGƯỜI YÊU CẦU" thêm `.signature-space` + tên người lập phiếu
- [x] Cụm chức danh ký: 4 cột 20% → 25%, chữ 12px (inline !important thắng ép 13px của reportPrintStyle) + nowrap
- [x] Bảng thiết bị: giãn cột Tên thiết bị (300), thu các cột khác
- [x] Dọn khoá `DIA_CHI` khai trùng 2 lần trong detailVariables
- [x] Verify: php -l + render HTML qua printData

### #12630 (10/12/2026) — ERP: phiếu 7095 "Lưu và gửi" báo lỗi không rõ, HRM lưu được (repo `erp`, nhánh gop_db, chưa commit)
- [x] Điều tra: phiếu 7095 trên dev (đọc qua API dev-hrm) dữ liệu hợp lệ (brand 207, serial_id 26745 "abc", hàng 33535 có 2 serial); dựng lại trên ERP local (getForEdit → validate → update, rollback) lưu được → KHÔNG tái hiện được đúng exception; log ERP dev không đọc được (SSO từ chối token lấy qua API)
- [x] Lỗi chắc chắn: `WarrantyRepairRequestsController::update` trả `responseErrors($e)` (cả đối tượng Exception → `{}`) → màn ERP báo lỗi rỗng. Sửa trả `$e->getMessage()` + `Log::error` (cả store)
- [x] Gia cố `WarrantyRepairRequest::syncProduct` (ERP): có danh sách serial + add_serial=0 mà serial_id rỗng/không còn (serial chọn ở HRM không nằm trong ô chọn ERP → select2 xoá) → `$serial->id` của null nổ ErrorException; nay giữ serial đang gõ. `Brand::find` null → không nổ `->name`. Đã chứng minh code cũ nổ đúng kịch bản này, code mới lưu được
- [ ] Deploy ERP dev rồi nhờ tester thử lại 1 phiếu: nếu vẫn lỗi, màn ERP sẽ hiện câu lỗi thật + có log `[WarrantyRepairRequest] update #id`
