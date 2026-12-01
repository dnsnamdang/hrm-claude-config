# Port "Báo cáo thị trường theo hàng hóa" ERP → HRM — Thiết kế

> Ngày: 01/12/2026 · Người làm: @nguyentrancu97 · Nhánh: `develop` (đã chứa `gop_db`, DB gộp)
> Trạng thái: CHỜ DUYỆT bản thiết kế (§4 đã chốt 01/12/2026; bổ sung "port đủ ERP + quy chuẩn HRM" cùng ngày)

## 1. Mục đích

Chuyển màn ERP **"Báo cáo phát triển thị trường theo hàng hóa"** (`/admin/report/market-commodity`, menu
Kinh doanh › Báo cáo thị trường) sang HRM **theo lộ trình bỏ ERP**. User không phàn nàn gì về bản ERP.

Yêu cầu gốc của user: **sau này tắt ERP thì màn HRM không bị ảnh hưởng.**

### Mục tiêu
- Nghiệp vụ giữ đúng như ERP: cùng nguồn báo giá, cùng điều kiện lọc, cùng phạm vi quyền, cùng 3 chỉ số, cùng 3 kiểu cây,
  2 popup xem chi tiết, In và Xuất Excel.
- Code nằm hẳn trong `hrm-api` / `hrm-client`: không gọi API ERP, không dùng code ERP, mọi link trỏ về màn HRM.
- Nhanh: số query mỗi lần xem không phụ thuộc số dòng của cây.

### Không làm
- Không thêm chỉ số hay chiều báo cáo mới.
- Không chuyển màn lập báo giá hãng sang HRM (xem rủi ro ở §6).
- Không sửa màn ERP.

### Coi là hỏng dù chạy được
- Số liệu HRM lệch ERP trên cùng DB mà không giải thích được.
- Trong màn HRM còn link sang ERP, hoặc phải có ERP thì màn mới chạy.

## 2. Các cách đã cân nhắc

| Cách | Nội dung | Được | Mất |
|------|----------|------|-----|
| A | Chép nguyên 3 service ERP (~3.850 dòng) | Số khớp ERP gần như chắc chắn, làm nhanh | Code lặp 3 lần, mỗi nút cây 1 query (chậm như ERP), khó bảo trì khi không còn ERP để so |
| **B (đã chọn)** | 1 service: phần lọc port nguyên văn vào 1 chỗ dùng chung; mỗi cấp cây 1 query gom nhóm | Khoảng 1/3 lượng code, ~4 query mỗi lần xem, dễ bảo trì | Có rủi ro lệch số → bù bằng bước đối chiếu 18 tổ hợp (§5) |
| C | HRM gọi API ERP | — | Loại ngay: trái mục tiêu bỏ ERP |

User chọn **B** (01/12/2026).

## 3. Nghiệp vụ ERP — điểm chuẩn phải giữ

Nguồn code: `ERP/TanPhatDev/app/Http/Controllers/ReportController.php` (`marketCommodity*` dòng 2370–2440 và
4128–4250, `searchQuotations` 4251) và `app/Services/Reports/MarketCommodity{,Market,Group}ReportService.php`.
View: `resources/views/reports/commodity/`.

### 3.1 Nguồn dữ liệu — 4 loại dòng báo giá
Mỗi dòng gồm: hàng hóa `product_id`, SL, giá trị, phiếu, khách hàng, công ty / phòng / NV lập.

| # | Phiếu | Bảng dòng | Cột SL / giá | Điều kiện phiếu |
|---|-------|-----------|--------------|-----------------|
| 1 | Báo giá hãng `firm_quotations f` | `firm_quotation_tab_products` | `quantity` / `price` | `f.status = 2` (Đã duyệt) |
| 2 | Báo giá dịch vụ `wr_service_quotations wrs` | `wr_service_quotation_product_items` | `quantity` / `price` | `wrs.status = 2` |
| 3 | nt | `wr_service_quotation_extend_product_service_items` | `qty` / `price` | nt |
| 4 | nt | `wr_service_quotation_merchandises` | `qty` / `price` | nt |

- Mọi nguồn đều `JOIN customers c ON c.id = <phiếu>.customer_id`, nên phiếu mất khách hàng sẽ bị loại.
- **Giá trị** = `SUM(price)`, giữ nguyên như ERP (không nhân với SL).
- **SL hàng** = `SUM(quantity)` (cột "SL" dưới "Báo giá" của ERP). HRM tách riêng khỏi **SL báo giá** = số phiếu báo giá không trùng theo `(source, quotation_id)` (bấm mở popup).
- **SL khách hàng** = số khách KHÔNG TRÙNG trong nút đó.

### 3.2 Bộ lọc
- **Bắt buộc**: Từ ngày, Đến ngày, "Báo cáo theo", "Chi tiết theo".
- "Báo cáo theo" quyết định ô nào bắt buộc thêm:

  | Báo cáo theo | Ô bắt buộc |
  |---|---|
  | 1 Thương hiệu | `brand_ids` |
  | 2 Tính chất | `product_types` |
  | 3 Hãng SX | `manufacture_ids` |
  | 4 Loại | `product_cates` |
  | 5 Nhóm hàng | `group_ids` |
  | 6 Model | `model`, gõ chữ, so `LIKE` |

- Các ô hàng hóa này lọc theo `products p` (`p.brand_id`, `p.product_type`, `p.manufacture_id`, `p.product_cate`, `p.group_id`, `pm.name`).
- **Ô Hàng hóa** chọn 1 sản phẩm, lọc theo `p.id`.
  - ERP chọn qua popup `searchProductQuotation({type: 'include_deleted', price_type: 1})`, nên chọn được **cả hàng đã xóa**.
  - Có nút ✕ để bỏ chọn.
- **Ô Model** gõ chữ, Enter là tìm.
- Ô Tỉnh/TP lọc theo `c.province_id` (tỉnh hiện tại của khách hàng).
- **Khối Công ty / Phòng ban / Bộ phận / Nhân viên** (`partials/common/company-department-filter-singer`). Mỗi ô chọn 1 giá trị, lọc theo phiếu:
  - Công ty → `company_id`
  - Phòng ban → `department_id`
  - Bộ phận → `f.part_id`, chỉ áp cho báo giá hãng. Bảng `wr_service_quotations` không có `part_id`, ERP cũng comment bỏ.
  - Nhân viên → `created_by`
- Ngày so với `created_at` của phiếu.
- Nút Làm mới (`clear()`): xóa lọc về mặc định.

### 3.3 Phạm vi quyền
Mã quyền `sale.bao_cao_thi_truong_theo_hang_hoa.view`, các mức [1,2,3,4]. Luôn **OR phiếu do chính mình lập**:

| Mức quyền | Firm | WRS |
|---|---|---|
| ≥ Tổng công ty | tất cả | tất cả |
| ≥ Công ty | `company_id` = công ty của user | nt |
| ≥ Phòng ban | `department_id` ∈ các phòng user quản lý (`employee_manage_departments`) | nt |
| ≥ Bộ phận | `part_id` = bộ phận của user | **`department_id` = phòng của user** (WRS không có `part_id`) |
| không có | chỉ phiếu mình lập | nt |

**Quyết định của tôi — không dùng `DataScope` chuẩn của HRM.**
- HRM có sẵn `app/Support/Permissions/DataScope.php`, nhưng quy tắc khác ERP ở 3 điểm:
  - Báo cáo tổng hợp với mã không có mức: `DataScope` cho ra rỗng, ERP vẫn cho xem phiếu của chính mình.
  - Mức Công ty: `DataScope` không kèm "OR phiếu mình lập".
  - Mức Bộ phận: `DataScope` xét theo các bộ phận user quản lý, ERP xét bộ phận của chính user.
- Mục tiêu là giữ đúng phạm vi người dùng đang thấy trên ERP, nên **port nguyên văn bảng trên** vào 1 method `applyScope()` của service.
- Lấy công ty / phòng / bộ phận của user theo ngữ cảnh công ty đang chọn trên HRM (cùng cách các báo cáo `Assign/Services/Report` khác đang làm).

### 3.4 Gom cấp 1 ("mục hàng hóa")
Gom theo kiểu "Báo cáo theo":

| Báo cáo theo | Gom theo | Tên hiện ra |
|---|---|---|
| 1 Thương hiệu | `p.brand_id` | tên `brands` |
| 2 Tính chất | `p.product_type` | nhãn từ hằng `PRODUCT_TYPES` |
| 3 Hãng SX | `p.manufacture_id` | tên `manufactures` |
| 4 Loại | `p.product_cate` | nhãn từ hằng `PRODUCT_CATES` |
| 5 Nhóm hàng | `p.group_id` | tên `groups` |
| 6 Model | `p.model_id` | tên `product_models` |

- ⚠️ Các cấp dưới của ERP lọc lại mục cha bằng **TÊN** (`b.name = 'X'`), không bằng id. Nếu 2 thương hiệu trùng tên thì số cấp dưới bị gộp.
- HRM sẽ lọc theo **id**. Đây là chỗ lệch có chủ đích, ghi vào báo cáo đối chiếu.

### 3.5 Ba kiểu cây ("Chi tiết theo")

| Chi tiết theo | Cấp 2 | Cấp 3 | Cấp 4 (chỉ hiện khi tích "Xem chi tiết") |
|---|---|---|---|
| 1 Nhân viên | Công ty (`company_id` của phiếu) | Phòng ban (`department_id`) | Nhân viên lập (`created_by`) |
| 2 Thị trường | Tỉnh (`c.province_id`) | Khách hàng | Nhân viên lập |
| 3 Nhóm khách hàng | Nhóm KH **trên phiếu** (`customer_group_id` / `customer_group_name`) | Khách hàng | Nhân viên lập |

- Mỗi nút có 3 số: SL khách, SL báo giá, Giá trị.
- Dòng **Tổng cộng** = cộng các mục cấp 1. "SL khách" ở dòng tổng là cộng số khách từng mục, tức **có trùng**. Giữ như ERP.
- Phân trang theo **mục cấp 1**, cây con đi kèm trọn vẹn.

### 3.6 Bấm vào số
- **Bấm "SL khách"** → popup danh sách khách hàng của nút: STT, Tên khách, Mã khách, Địa chỉ, Người liên hệ, SĐT, có phân trang. ERP dùng `searchContactCustomer`.
- **Bấm "SL báo giá"** → popup danh sách phiếu của nút (`report.searchQuotations`):
  - Bộ lọc: Số báo giá (LIKE), Khách hàng, Người lập. Ô Người lập ẩn khi bấm từ cấp Nhân viên.
  - Cột: STT, Số báo giá (link), Khách hàng (`mã - tên`), Điện thoại, Tổng sau VAT (sort được), Người lập.
  - Sắp xếp mặc định `created_at desc`.

### 3.7 In / Excel
- In: tiêu đề "Báo cáo phát triển thị trường theo hàng hóa", cùng cây và cùng số với màn hình.
- Excel: ERP có `ExcelExports/MarketCommodityGroupReportExport.php`.

## 4. Điểm lệch / lỗi trong code ERP — ĐÃ CHỐT 01/12/2026

Phát hiện khi đọc code và đếm dữ liệu (DB local `erp_hrm_check`, prod chỉ đọc):

1. **Báo giá dịch vụ lọc trạng thái sai họ hằng số.**
   - Bảng chính lọc `wrs.status = 2` (`STATUS_QUOTATION_APPROVED`). Nhưng cột `status` của `wr_service_quotations` dùng chung cho 2 loại phiếu:
     - `type 0` (phiếu cung cấp thông tin): 2 = "Chờ làm báo giá"
     - `type 1` (báo giá dịch vụ)
   - Hệ quả: báo cáo ERP đang đếm cả **phiếu thông tin chờ làm báo giá**. Local: 69 phiếu type 0 có dòng hàng, so với 75 phiếu báo giá thật.
   - Trong khi đó popup danh sách phiếu lại lọc `status = 4`. Bấm vào số thì danh sách **không khớp** con số.
2. **Đến ngày mất trọn ngày cuối.** Ngày gửi lên dạng `YYYY-MM-DD` và so `created_at <= 'YYYY-MM-DD'`, nên phiếu lập trong ngày cuối (sau 00:00) bị loại.
3. **Ô Tỉnh/TP chọn nhiều nhưng BE dùng `where =`.** Chọn nhiều tỉnh thì kết quả sai, không lọc được đúng các tỉnh đã chọn.
4. **Popup "SL khách" ở cấp Nhóm KH dùng danh sách khách của mục cấp 1**, không phải của nhóm (`openCustomerDetail(data.customer_id)` thay cho `c.customer_id`).
5. Cấp dưới lọc mục cha theo TÊN chứ không theo id (§3.4).
6. **"Báo cáo theo = Loại hàng hóa" hỏng.**
   - `products.product_cate` là **mảng JSON**, ví dụ `["hang_bao_hanh"]`. Local: 43.647 SP có 1 loại, 270 SP có 2 loại.
   - ERP lại coi cột này là 1 giá trị:
     - `whereIn` so chuỗi thô nên lọc không ra gì;
     - `groupBy` theo chuỗi JSON;
     - tra nhãn bằng `PRODUCT_CATES[chuỗi JSON]` sẽ lỗi.
   - **Quyết định của tôi:**
     - Lọc bằng `JSON_OVERLAPS` với các loại đã chọn.
     - Cấp 1 tách theo từng loại bằng `JSON_TABLE` (MySQL 8.0.42). SP có 2 loại được tính vào cả 2 mục, nên dòng Tổng cộng của kiểu này có thể cộng trùng phần SP đó.
     - 3 tổ hợp "Loại × …" không có số ERP để đối chiếu, chỉ kiểm bằng tay.
7. **Ô Nhân viên không có tác dụng.** BE kiểm `if ($request->created_by)` nhưng FE gửi `employee_id`, nên điều kiện không bao giờ chạy.
   - HRM lọc đúng `created_by = employee_id`. Đây là quyết định của tôi, cùng hướng "sửa hết" mà user đã chốt.

**Trạng thái phiếu được tính (gắn với điểm 1) — ĐÃ CHỐT:**
- ERP chỉ tính phiếu **đang ở** trạng thái Đã duyệt. Phiếu đã lên hợp đồng thì bị loại khỏi báo cáo.
  - Báo giá hãng: prod local có 17.293 phiếu "Đã lập HĐ", so với 2.137 phiếu "Đã duyệt".
  - Báo giá dịch vụ (type 1): giá trị 1 = Đang tạo, 2 = Đã duyệt, 3 = Đã lập HĐ, 4 = Hết hiệu lực.
- **User chốt:** tính **Đã duyệt + Đã lập HĐ** cho cả 2 loại phiếu:
  - báo giá hãng `f.status IN (2,3)`;
  - báo giá dịch vụ `wrs.type = 1 AND wrs.status IN (2,3)`.
  Cây và popup dùng **cùng** điều kiện này. Thay luôn điều kiện ở §3.1.

**User chốt: HRM sửa hết các điểm trên** (điểm 7 thêm sau, cùng hướng), coi đây là hành vi đúng:
- Đến ngày lấy hết ngày (`created_at <= 'YYYY-MM-DD 23:59:59'`).
- Tỉnh/TP dùng `whereIn`.
- Popup "SL khách" lấy đúng nút được bấm.
- Cấp dưới lọc theo id.

Bước đối chiếu (§5.4) báo riêng phần chênh do các điểm này, để phân biệt với lỗi port. Để đối chiếu, chạy HRM thêm 1 lượt
với cờ nội bộ `erp_parity=1`: tạm dùng lại điều kiện trạng thái và ngày của ERP, rồi phần còn lại phải khớp số ERP.
Cờ này chỉ dùng trong script đối chiếu, không lộ ra FE (quyết định của tôi).

## 5. Thiết kế HRM

### 5.1 Quyền & menu
- **Catalog** `hrm-api/app/Support/Permissions/Catalog/sale.php` (mã ở khoảng dòng 1186): thêm `'hrm'` vào `platforms` của
  `sale.bao_cao_thi_truong_theo_hang_hoa.view`. Không đổi tên mã, không đổi các mức. Deploy thì chạy `permission:catalog-sync`.
- **Menu** `hrm-client/components/subsystem-menu/presale.js`, nhóm "Báo cáo thị trường", đặt ngay dưới "Báo cáo phân chia thị trường":
  - label "Báo cáo thị trường theo hàng hóa"
  - link `/assign/report/market-commodity`
  - `isShow: ['Xem báo cáo thị trường theo hàng hóa']`
  - `codes: ['sale.bao_cao_thi_truong_theo_hang_hoa.view']`
- **Route API** gắn `checkPermission:sale.bao_cao_thi_truong_theo_hang_hoa.view`.

### 5.2 BE (`hrm-api/Modules/Assign`) — khuôn theo `DivisionMarketReport`

Route group `/assign/report/market-commodity`, chỉ đọc:

| Method | Path | Việc |
|---|---|---|
| GET | `/filter-options` | danh mục cho ô lọc theo quyền + `can_change_company`: thương hiệu, hãng SX, nhóm hàng, tính chất, loại, tỉnh, kiểu báo cáo, kiểu chi tiết, công ty / phòng / bộ phận / NV |
| GET | `/` | `{ generated_at, summary, groups (mục cấp 1 của trang), meta }` |
| GET | `/item-list` | popup bấm số, `metric=customers` hoặc `quotations`, cùng khóa nút + bộ lọc chính. Lọc, sắp xếp, phân trang ở BE |
| GET | `/item-list/print-list-data` · `/item-list/export` | In / Xuất Excel danh sách popup, theo cột đang hiện. Khuôn `sale-by-product-report` |
| GET | `/print-list-data` | dữ liệu bản in; tên là contract của `reportPrintPreviewMixin`. Nhận `mode` + `cols` |
| GET | `/export` | Excel |

- Hợp đồng API theo `report-styles` §4: mảng gửi dạng chuỗi `"7,8"`; Excel tải bằng link `?token=`.
- Bản in / Excel nhận `cols` qua whitelist chung.

`Services/Report/MarketCommodityReportService.php`, một class duy nhất:

- **`baseLines(filters)`**: subquery `UNION ALL` của 4 nguồn §3.1, chuẩn hóa về các cột
  `source ('firm'|'wrs'), quotation_id, product_id, quantity, price, customer_id, customer_group_id, customer_group_name, province_id, company_id, department_id, created_by`.
  - Đã áp sẵn: trạng thái phiếu, ngày, tỉnh, công ty / phòng / bộ phận (chỉ báo giá hãng) / NV, phạm vi quyền (§3.3).
  - Đã join `products p` / `product_models pm` với các điều kiện lọc hàng hóa của §3.2.
  - Có thêm cột `item_key` / `item_name` của cấp 1 theo "Báo cáo theo".
  - Phần lọc **port nguyên văn** từ `getFirmQuotations` / `getWrServiceQuotations` / `filterSearchCommon`, chỉ sửa các điểm user chốt ở §4.
- **Cấp 1**: `GROUP BY item_key`, tính `SUM(quantity)`, `SUM(price)`, `COUNT(DISTINCT customer_id)`.
  - Sắp xếp theo `item_name`.
  - Phân trang ở đây bằng SQL (`LIMIT/OFFSET`), không phân trang trong bộ nhớ như ERP.
  - Tổng cộng = 1 query trên toàn bộ mục (cộng các mục, giữ "SL khách" cộng có trùng như ERP).
- **Cấp 2 / 3 / 4**: mỗi cấp **1 query** gom theo `(item_key, khóa cấp…)`, chỉ cho các `item_key` của trang hiện tại.
  Sau đó ghép cây bằng PHP trong bộ nhớ.
  - Tổng cộng 4–5 query mỗi lần xem.
  - "SL khách" mỗi cấp do chính cấp đó `COUNT(DISTINCT)`, không cộng từ cấp con.
  - Cấp 4 vẫn trả về luôn. Ô "Xem chi tiết" chỉ ẩn/hiện ở FE, không gọi lại API.
- **Tên hiển thị** join trong query: công ty, phòng ban, NV (`employee_infos.fullname`), tỉnh, khách hàng (`mã - tên`).
  Nhãn tính chất / loại lấy từ hằng số tương ứng bên HRM (builder tìm hằng `PRODUCT_TYPES` / `PRODUCT_CATES` đã port).
- **Popup** nhận **khóa nút** (`item_key` + khóa từng cấp, ví dụ `company_id`, `department_id`, `created_by`, `province_id`, `customer_group_id`, `customer_id`) cùng bộ lọc chính.
  Popup chạy lại `baseLines` với các khóa đó: `DISTINCT customer_id` để ra danh sách khách, `DISTINCT (source, quotation_id)` để ra danh sách phiếu.
  - Đây là **quyết định của tôi**: ERP gửi mảng id phiếu/khách xuống FE rồi gửi ngược lại. HRM tính lại ở server cùng một bộ lọc, nên danh sách popup luôn khớp con số và payload nhỏ.
  - Popup phiếu có thêm các lọc riêng ở §3.6, có sort Tổng sau VAT, phân trang SQL.
- **Link mã phiếu trong popup** trỏ màn HRM:
  - báo giá dịch vụ → `/customer-care/wr-quotations/{id}`
  - báo giá hãng: HRM **chưa có màn chi tiết** `firm_quotations` (xem §6) → hiện **mã dạng chữ, không link**. Builder kiểm lại lúc làm; nếu đã có màn thì gắn link.

### 5.3 FE `hrm-client/pages/assign/report/market-commodity/index.vue`
Khuôn theo `pages/assign/report/division-market/index.vue` và skill `report-styles` / `erp-to-hrm-screen`.

**Nguyên tắc (user chốt 01/12/2026): port ĐỦ mọi thứ ERP có, cộng thêm mọi quy chuẩn HRM.** ERP không có mà HRM quy định thì vẫn thêm.
Khuôn chính là `report-styles` (khuôn rsum), mẫu `template/` của skill.

**Bộ lọc** `V2BaseSmartFilterPanel floating`:
- `reset-button-text="Xóa lọc"`, thay nút Làm mới của ERP.
- `#title-suffix` = `InfoTip` "MỤC ĐÍCH BÁO CÁO".
- Các ô:
  - Từ ngày – Đến ngày, mặc định đầu tháng → hôm nay (quyết định của tôi; ERP để trống).
  - Báo cáo theo, Chi tiết theo.
  - 5 ô chọn nhiều: thương hiệu, hãng SX, nhóm, tính chất, loại.
  - Ô Model (gõ tay, Enter).
  - Ô Hàng hóa: `V2BaseSelectRemote` tìm cả hàng đã xóa như ERP, có nút xóa chọn.
  - Tỉnh/TP chọn nhiều.
  - Khối Công ty / Phòng ban / Bộ phận / Nhân viên: `V2BaseCompanyDepartmentFilter`, có công tắc 🔒 theo `can_change_company`.
- Ô bắt buộc đổi theo "Báo cáo theo" (dấu * + viền đỏ khi thiếu, không gọi API).
- #11736 (danh mục khóa vẫn hiện ở bản ghi đang dùng) KHÔNG áp cho bộ lọc báo cáo: ô lọc chỉ liệt kê mục `status=1` (ERP `getForSelect` cũng `status=1`). `keepSelectedOptions()` chỉ giữ mục đang chọn khi nạp lại danh mục.
- **Lọc luôn khi đổi ô chọn**, ô gõ tay chờ Enter (`reportAutoSearchMixin`, #12313). ERP bắt bấm Tìm kiếm.

**`#header-actions`**: **In báo cáo** (`secondary`) + **Xuất Excel** (`secondary status="success"`), `size="sm" class="btn-compact"`.

**Khối tổng hợp `.rsum`**: 3 số trên toàn tập đã lọc (SL khách không trùng, SL báo giá, Giá trị), số đếm là `DrillNum`. HRM thêm, ERP không có.

**Bảng cây `table.rsum-tb`**:
- Cột: STT, Nội dung (cột cây), SL khách hàng, SL báo giá, SL hàng, Giá trị.
- STT: cấp 1 La Mã là quy chuẩn HRM (màn hình lẫn bản in; ERP web dùng số), rồi `1.1`, `1.1.1`.
- In toàn tập có trần dòng (`LimitsPrintListRows`, 2000 dòng): vượt trần thì BE trả `truncated=true`, FE vỏ in báo user dùng Xuất Excel.
- Dòng TỔNG ở đầu. Tiêu đề dính; cuộn trong `V2BaseTableScroll`.
- Ô chọn "cấp muốn bung" ở tiêu đề cột Nội dung, kèm mũi tên bung từng dòng.
- Giữ ô tích **"Xem chi tiết"** của ERP: bỏ tích thì không có cấp Nhân viên.
- Số đếm (SL khách, SL báo giá) là `DrillNum` mở popup, số 0 không bấm được. Giá trị là số tổng, không bấm.
- Phân trang `V2BasePagination` theo mục cấp 1.
- `reportSeq` / `drillSeq` chặn response trễ. Đang tải thì làm mờ; lỗi thì giữ báo cáo cũ.

**2 popup** `V2BaseReportModal`:
- Đủ cột và lọc như ERP §3.6.
- Footer bắt buộc 3 nút: In danh sách · Xuất Excel danh sách · Đóng (`report-styles` §4c).
- Mã báo giá dịch vụ mở màn chi tiết HRM.

**In**: `V2BaseReportPrintModal` dùng chung, `modes` có "Chọn cột in", qua `reportPrintPreviewMixin`. Bố cục và tiêu đề như ERP.

**Excel**: BE xuất (skill `export-excel`), có logo, số dạng number, phân cách nghìn.

### 5.4 Kiểm tra trước khi bàn giao
1. **Đối chiếu số ERP ↔ HRM trên cùng DB** (local `erp_hrm_check`) cho **18 tổ hợp** (6 "Báo cáo theo" × 3 "Chi tiết theo").
   - Kỳ 1 tháng có nhiều dữ liệu, user có quyền tổng công ty, thêm 1–2 lượt ở mức phòng ban.
   - Script gọi service ERP (tinker) và API HRM, so từng nút.
   - Mọi chênh lệch phải quy về 1 trong các điểm §4. Chênh không quy được = lỗi port, phải sửa.
   - Kết quả ghi `.plans/bao-cao-thi-truong-theo-hang-hoa/doi-chieu.md`.
2. Test feature BE: quyền 5 mức, ô bắt buộc, popup khớp con số, phân trang.
3. Playwright, đo DOM theo `report-styles` §6:
   - Lọc từng ô: ô chọn → 1 request, ô gõ → 0 request tới khi Enter.
   - Mở cây, ô chọn cấp bung, "Xem chi tiết".
   - 2 popup với đủ 3 nút.
   - In có chọn cột, Excel, bấm link phiếu.
4. Bảng đối chiếu từng ô lọc / nút / cột ERP → HRM (checklist port đủ), ghi trong `doi-chieu.md`.
4. Đếm số query một lần xem (≤ 6).

## 6. Rủi ro / phụ thuộc ngoài màn này

- **Báo giá hãng vẫn đang lập ở ERP**: prod khoảng 4.000 phiếu `firm_quotations`/tháng, `hrm_quotation_id` đều rỗng.
  - Bảng `quotations` của HRM (báo giá dự án TKT) là loại khác, chỉ vài chục phiếu/tháng, đẩy sang ERP qua API (`QuotationErpSyncService`).
  - ERP không tính bảng `quotations` vào báo cáo này, nên HRM cũng không tính.
  - **Hệ quả**: màn HRM đọc thẳng bảng `firm_quotations` nên vẫn chạy khi tắt ERP. Nhưng nếu tắt ERP trước khi màn lập báo giá hãng chuyển sang HRM, thì báo cáo **không còn số báo giá hãng mới**.
  - Đây là việc của dự án chuyển màn báo giá hãng, không thuộc màn này. Ghi lại để theo dõi.
- **Báo giá dịch vụ** (`wr_service_quotations`) HRM đã lập trực tiếp (`Modules/CustomerCare`), không phụ thuộc ERP.

## 7. Để lại cho người làm
- Tên class / file cụ thể, cách chia method trong service, cấu trúc JSON trả về (miễn đủ cho cây và popup).
- Kiểu `UNION ALL` hay 2 nhánh query rồi gộp, nếu `EXPLAIN` cho thấy nhánh nào chậm.
- Style bảng theo `report-styles`.
