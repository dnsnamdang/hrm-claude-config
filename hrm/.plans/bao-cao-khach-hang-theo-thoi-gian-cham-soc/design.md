# Port màn "Báo cáo khách hàng theo thời gian chăm sóc" ERP → HRM — Design

> Trạng thái: chờ user duyệt · Ngày: 01/12/2026 · Người làm: @nguyentrancu97

## 1. Mục đích

Đưa màn ERP `report/customer-care-interval` (menu CSKH sau bán → Báo cáo → "Báo cáo khách hàng theo thời gian chăm sóc") sang HRM, để người dùng HRM xem được: với mỗi tỉnh/thành, những khách hàng nào được lập **báo giá** (hoặc **hợp đồng**) gần nhất trong khoảng thời gian nào (< 2 tháng, 2–6 tháng, …), và khách nào đã lâu không phát sinh — từ đó biết khách nào đang bị bỏ quên chăm sóc.

Thước đo chính: **số liệu khớp ERP** (cùng bộ lọc → cùng danh sách khách, cùng cột), trừ 3 lỗi ERP mà user chốt sửa luôn (mục 6).

## 2. Phạm vi

**Làm:**
- Màn báo cáo (BE + FE): lọc, bảng cây Tỉnh → Khách hàng, phân trang theo tỉnh, In, Xuất Excel.
- Gắn link vào mục menu đã có sẵn; mở mã quyền ERP cho HRM.

**Không làm (non-goals):**
- Màn cấu hình khoảng thời gian (`company_interval_customer_cares`) — port sau. HRM **chỉ đọc** bảng cấu hình có sẵn.
- Biến thể "theo nhân viên" (`report.customerCareIntervalByEmployee`, ERP routes L3488-3491).
- Gửi Excel qua mail như ERP (> 2.000 dòng) — HRM xuất theo khuôn chia trang (mục 8).

**Anti-goal:** số liệu lệch ERP ở các trường hợp không thuộc 3 lỗi đã chốt sửa.

## 3. Hiện trạng ERP (nguồn port)

- Route: `ERP/TanPhatDev/routes/web.php` L3483-3486 (`index`, `searchData`, `print`, `export`).
- Controller: `ReportController::customerCareInterval*` L12401-12495.
- Service: `app/Services/Reports/CustomerCareIntervalReportService.php` (toàn bộ logic).
- View: `resources/views/reports/customer_care_interval/index.blade.php`.

Logic (`getData` + `processIntervalTime` + `filter`):
1. **Nguồn chứng từ** theo "Chỉ tiêu": Báo giá = `firm_quotations` UNION ALL `wr_service_quotations`; Hợp đồng = `firm_contracts` UNION ALL `wr_service_contracts`. KHÔNG lọc trạng thái chứng từ.
2. Join `customers c` (khách) → `provinces p` (theo `c.province_id`), `employees e` (= `created_by`) → `employee_infos ep` → `departments d`.
3. Group theo (khách, tỉnh, người lập): lấy `MAX(created_at)`; với mỗi mốc tháng N trong cấu hình, cột `customer_id_month_N` = max_created_at nếu nằm trong N tháng gần nhất.
4. Mỗi khách giữ **dòng có max_created_at mới nhất** (→ người lập của chứng từ mới nhất). Khách được xếp vào **khoảng nhỏ nhất** chứa ngày đó. Không rơi khoảng nào ⇒ "chưa phát sinh".
5. Điều kiện lọc KH: Tất cả / Có phát sinh (2) / Không phát sinh (3).
6. Gom theo tỉnh: đếm số khách mỗi khoảng, tổng khách, số khách chưa phát sinh. Khách có phát sinh xếp trước.
7. Phạm vi xem (mã `customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view`) lọc theo **tổ chức của người lập chứng từ** (`ep`): Tổng cty ⇒ không lọc; Công ty ⇒ `ep.company_id` = công ty đang thao tác; Phòng ban ⇒ `ep.department_id` của tôi; Bộ phận ⇒ `ep.part_id` của tôi; không phạm vi ⇒ chứng từ tôi lập.
8. Bộ lọc: công ty/phòng ban/bộ phận (theo `ep`), khu vực (→ các tỉnh của khu vực), tỉnh, khách hàng.
9. Ô hiển thị: dòng tỉnh "`Tên tỉnh` (N khách - M khách chưa phát sinh)", ô khoảng của dòng tỉnh "N khách"; dòng khách "`Mã - Tên KH`", ô khoảng của khách = `dd/mm/yyyy - Mã phòng - Tên người lập`.
10. Cột khoảng sinh từ cấu hình công ty (bảng `company_interval_customer_cares`, cột `month`, sắp tăng dần). Dữ liệu local: cty 1, 8 = 2,6,9,12,24; cty 2,3,4 = 3,6,9,12,24.

Khối lượng (local): firm_quotations 49.374 (9.944 khách), wr_service_quotations 10.149, firm_contracts 23.277, wr_service_contracts 6.676 ⇒ tính toàn bộ trong 1 request ~1–2s, chấp nhận được.

## 4. Các hướng đã cân nhắc (Approaches)

- **A — Port nguyên cách tính ERP vào service HRM (ĐÃ CHỌN, user "ok").** 1 truy vấn gom MAX(created_at) theo khách, xử lý khoảng + gom tỉnh trong PHP, phân trang theo tỉnh. Ưu: dễ đối chiếu từng bước với ERP, khớp số nhất. Nhược: tính lại toàn bộ mỗi lần (chấp nhận ở khối lượng hiện tại; có thể cache ngắn).
- **B — Viết lại bằng SQL thuần** (bucket bằng CASE trong SQL, đếm theo tỉnh bằng GROUP BY, phân trang trong SQL). Ưu: nhanh hơn khi dữ liệu lớn. Nhược: logic "khách giữ dòng người lập mới nhất" + "khoảng nhỏ nhất" viết lại khác hẳn ERP, khó chứng minh khớp số. Loại vì thước đo chính là khớp ERP.
- **C — Gọi sang ERP lấy dữ liệu**: loại, HRM đã dùng chung DB, không có tiền lệ.

## 5. Thiết kế

### 5.1 Quyền
- Dùng lại mã Catalog `customer_care.bao_cao_khach_hang_theo_thoi_gian_cham_soc.view` (`hrm-api/app/Support/Permissions/Catalog/customer_care.php` ~L710, scopes [1,2,3,4]) — thêm `'hrm'` vào `platforms`, chạy `php artisan permission:catalog-sync`.
- Route BE gắn `checkPermission:<mã>`; menu FE gắn `codes: [<mã>]`.
- Phạm vi: `CurrentPermission::scope(<mã>)`, ngữ nghĩa giữ y ERP (mục 3.7), "công ty" = `\App\Support\CurrentCompany::id()`. Builder được chọn dùng `App\Support\Permissions\DataScope::apply(..., mode owner_members, owner = cột created_by của chứng từ)` nếu cho kết quả tương đương, hoặc viết nhánh if theo khuôn `ProspectiveProjectsReportService::applyPermissionFilter` — nhưng lọc **theo `ep` của người lập** như ERP. Không có công ty hiện tại ⇒ `whereRaw('1=0')`.

### 5.2 Bộ lọc (FE)
| Bộ lọc | Kiểu | Mặc định | Ghi chú |
|---|---|---|---|
| Công ty / Phòng ban / Bộ phận | `V2BaseCompanyDepartmentFilter` | công ty hiện tại | Ô Công ty chỉ đổi được khi người xem phạm vi Tổng cty (`can_change_company`); BE chỉ đọc `company_id` từ request ở nhánh Tổng cty |
| Chỉ tiêu | select đơn | Báo giá | Báo giá / Hợp đồng |
| Điều kiện lọc KH | select đơn | Tất cả | Tất cả / Có phát sinh / Không phát sinh |
| Khu vực | select nhiều | trống = tất cả | **Lệch ERP (call của tôi):** ERP bắt buộc; HRM không bắt buộc vì đã phân trang theo tỉnh |
| Tỉnh/TP | select nhiều | trống | Lọc theo khu vực đã chọn |
| Khách hàng | select tìm server (limit) | trống | Dùng select khách hàng có sẵn của HRM |

Theo `report-styles`: `V2BaseSmartFilterPanel floating`, select đổi là tự tìm (`reportAutoSearchMixin`), nút "Xóa lọc", InfoTip, header-actions In + Xuất Excel.

### 5.3 Cấu hình khoảng thời gian
- Đọc `company_interval_customer_cares` của **công ty đang xem** (= công ty lọc nếu Tổng cty chọn công ty khác, ngược lại `CurrentCompany::id()`) — dùng cùng 1 cấu hình cho cả truy vấn lẫn xử lý (sửa lỗi 3).
- Công ty chưa có cấu hình ⇒ BE trả `intervals: []`, FE hiện dòng trống xám "Công ty chưa cấu hình khoảng thời gian chăm sóc" (không lỗi 500). ERP thì disable màn.
- Cấu hình đọc bằng truy vấn trực tiếp/Entity mới extends `BaseModel` chỉ đọc — builder chọn.

### 5.4 Nhãn cột khoảng (với mốc m1 < m2 < … < mk)
- Cột 1: `< m1 tháng`; cột i: `Từ m(i-1) đến < mi tháng`; **cột cuối: `Từ m(k-1) đến < mk tháng`** (sửa lỗi 1 — ERP ghi `> mk tháng`).
- Bản in + Excel dùng **cùng bộ nhãn** với màn (ERP bản in ghi "N tháng").
- Khách cũ hơn mk tháng vẫn là "chưa phát sinh" như ERP (không thêm cột mới).

### 5.5 Bảng
Khuôn cây `table.rsum-tb` của `report-styles`:
- Cột: STT · Khách hàng · 1 cột mỗi khoảng.
- Cấp 0 = tỉnh: STT = số thứ tự tỉnh; ô khách "Tên tỉnh (N khách - M khách chưa phát sinh)"; ô khoảng "N khách".
- Cấp 1 = khách: STT `i.j`; "Mã - Tên KH"; ô khoảng của khách có ngày: `dd/mm/yyyy - Mã phòng - Tên người lập` (như ERP).
- Dòng TỔNG cuối: tổng khách mỗi khoảng trên toàn kết quả (không chỉ trang).
- Khối `.rsum` trên bảng: tổng khách · có phát sinh · chưa phát sinh (builder chọn thêm/bớt theo skill).
- Phân trang theo tỉnh (10 tỉnh/trang như ERP), `V2BasePagination`.

### 5.6 API (theo hợp đồng `report-styles`)
Prefix `customer-care/report/customer-care-interval` (module `Modules/CustomerCare`, controller mới cạnh `InstallDeliveryRepairReportController`):
- `GET /` → `{generated_at, intervals:[{month,label}], summary, groups:[{province_id, province_name, total, total_none, counts[], customers:[{customer_id, customer_name, cells[]}]}], meta{total,per_page,current_page}}`.
- `GET /filter-options` → khu vực, tỉnh (kèm `area_id`), `can_change_company`, `is_all_company`, intervals của công ty mặc định.
- `GET /export` → Excel dựng ở BE (khuôn `report-styles` + màn anh em `WarrantyRepairServiceReportController::export`), FE tải bằng link `?token=`, ô số là số thật. Đo thời gian trên dữ liệu thật: > 2s thì chuyển sang `GET /export-rows?page=` + `utils/export/listExportFile.js` (CLAUDE.md mục hiệu năng).
- `GET /print-list-data` → `{template}` qua `CustomerCareIntervalPrintService` (whitelist tham số), mở bằng `V2BaseReportPrintModal` / `reportPrintPreviewMixin.openPrintList` (khuôn `pages/assign/report/customer-market-development`), khổ ngang.
- `GET /item-list` (scope: `province_id?` + `interval?` | `none` | `all`, trần 500/trang) + `/item-list/print-list-data` + `/item-list/export` — popup drill (mục 7).
- Mảng gửi dạng `"7,8"`.

### 5.7 Menu + trang FE
- `hrm-client/components/subsystem-menu/customer-care.js` L159-171: mục có sẵn `{ label: 'Báo cáo khách hàng theo thời gian chăm sóc' }` → thêm `link: '/customer-care/report/customer-care-interval'` + `codes`. **Giữ nguyên label.**
- Trang: `hrm-client/pages/customer-care/report/customer-care-interval/` (index.vue + api.js + components), khuôn template `pages/assign/report/potential-customer-tracking`.

## 6. Lệch ERP có chủ đích (user chốt "sửa luôn" 01/12/2026)

1. **Nhãn cột cuối sai**: ERP ghi `> 24 tháng` nhưng cột đó chứa khách phát sinh trong 12–24 tháng ⇒ HRM ghi `Từ 12 đến < 24 tháng` (tổng quát: mục 5.4).
2. **Mất chứng từ lập hôm nay**: ERP so `MAX(created_at) <= 'Y-m-d'` (chuỗi ngày, không giờ) ⇒ chứng từ lập trong ngày bị loại. HRM bỏ cận trên (hoặc `<= cuối ngày hôm nay`).
3. **Lệch cấu hình**: ERP dựng cột SQL theo cấu hình công ty trong session, còn xử lý theo cấu hình công ty lọc ⇒ người xem Tổng cty chọn công ty có mốc khác thì khoá mảng lệch, số rơi sai cột. HRM dùng 1 cấu hình (mục 5.3). (Đã kiểm tới `EmployeeInfo::getCompanyIdAttribute` — trả công ty session.)

Lệch nhỏ khác (call của tôi): Khu vực không bắt buộc; Excel không gửi mail; công ty chưa cấu hình hiện thông báo thay vì disable màn.

4. **In / Xuất Excel lấy TOÀN BỘ kết quả đã lọc** (call của tôi, theo `report-styles` — `drillBaseParams()` bỏ `page`), không chỉ 10 tỉnh của trang đang xem như ERP. Bản in có 2 chế độ (`printModes`): "Tổng hợp theo tỉnh" (chỉ dòng tỉnh) và "Chi tiết khách hàng" (tỉnh + khách), cùng bộ cột khoảng. Bản in chi tiết áp trần dòng như các báo cáo khác (`LimitsPrintListRows`); vượt trần thì báo người dùng lọc hẹp lại hoặc dùng Xuất Excel. Excel theo mục 5.6.

**Phạm vi Phòng ban/Bộ phận** (call của tôi): giữ y ERP — so `ep.department_id` / `ep.part_id` của người lập với `department_id` / `part_id` trên hồ sơ (`employee_infos`) của người xem; chỉ phạm vi Công ty đi qua `CurrentCompany::id()`. Không dùng `DataScope` nếu nó cho kết quả khác (vd lấy danh sách phòng ban quản lý). Test phải có thêm 1 người dùng phạm vi Phòng ban, không chỉ người dùng Tổng cty.

## 7. Quyết định đã chốt
- Hướng A (user "ok" 01/12/2026).
- Sửa 3 lỗi ERP ở mục 6 (user "sửa luôn").
- Chỉ port màn báo cáo, dùng bảng cấu hình có sẵn, màn cấu hình port sau (user).
- **Quy chuẩn HRM mà ERP không có thì THÊM VÀO** (user chốt 01/12/2026: "nếu hrm quy định gì mà erp ko có thì cứ thêm vào"). Áp cho toàn màn: skill `report-styles`, `erp-to-hrm-screen`, `list-page`, `export-excel`, `print-page`… thắng hành vi ERP về hình thức và tính năng phụ trợ; nghiệp vụ tính số vẫn khớp ERP (trừ mục 6).
- **Có popup drill khi bấm số** (hệ quả của dòng trên — `report-styles` dòng 2/4 + mục 4c): mọi số ĐẾM là `DrillNum` (số 0 không bấm được) — ô khối `.rsum`, ô "N khách" ở dòng tỉnh và dòng TỔNG. Bấm mở popup danh sách khách hàng (`V2BaseReportModal` + `reportDrillListMixin`) đúng tập đã đếm (tỉnh × khoảng / chưa phát sinh / toàn bộ), cột: STT · Khách hàng · Tỉnh/TP · Ngày chứng từ gần nhất · Người lập (Tên - Mã phòng - Mã NV) · Khoảng. Footer đủ 3 nút **In danh sách · Xuất Excel danh sách · Đóng** bằng bộ dùng chung `ServesDrillListPrint` + `DrillListPrinter` + `reportDrillListPrintMixin` (mục 4c), API thêm `GET {API}/item-list` (+ `/item-list/print-list-data`, `/item-list/export`).

## 8. Để builder quyết
- Cache kết quả tính (vd khoá md5 bộ lọc, vài phút như `InstallDeliveryRepairReportService` L247) để `export-rows` nhiều trang không tính lại — nên có.
- Index: kiểm `created_by`, `customer_id`, `created_at` trên 4 bảng chứng từ; thiếu thì đề xuất (không tự thêm migration vào bảng ERP khi chưa hỏi).
- Bố cục khối `.rsum`, chiều rộng cột, cách vẽ ô khoảng trống.
- Test: feature test cho 3 lỗi đã sửa + 1 case đối chiếu số với logic ERP trên dữ liệu mẫu.
- Kiểm bằng Playwright trước khi báo xong; đối chiếu số với ERP local trên cùng bộ lọc (ít nhất 2 tỉnh, cả Báo giá lẫn Hợp đồng).
