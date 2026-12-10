# Plan — Phiếu xử lý yêu cầu (chứng từ 2 dây chuyền dịch vụ)

Người phụ trách: @namdangit · Nhánh `gop_db`
Spec đầy đủ: `docs/superpowers/specs/gop-db/2026-08-20-warranty-repair-handle-request-design.md`

## Phase 0 — Khảo sát ERP
- [x] Đọc controller / model / model con / validate / blade / route / mẫu in / quyền
- [x] Đối chiếu 3 bảng trên DB gộp (`warranty_repair_handle_requests` 5.259 dòng)
- [x] Chốt phạm vi với user (full parity · toast cho nút CCTT · DB local tạo thoải mái)
- [x] Viết design.md + spec chi tiết

## Phase 1 — BE nền ✅
- [x] Entity `WarrantyRepairHandleRequest` (6 trạng thái + màu chuẩn + 2 hành động xử lý + 4 tên
      quyền + `canEdit` / `isCanDelete` / `canCreateRepairInformation` / `canReject` / `canView`)
- [x] Entity `WarrantyRepairHandleRequestProduct` + `...ProductManageDeviceError`
- [x] `WarrantyRepairHandleRequestService`: list/filter/scope 3 cấp quyền (nhánh phòng ban CỘNG
      phòng đang công tác), prefill từ phiếu yêu cầu, store/update/syncProducts (nhiều lỗi thiết bị
      + tự khai thiết bị ngoài khi `type = new`), reject, delete (trả phiếu yêu cầu gốc về "Chờ xử
      lý"), exportRows
- [x] `WarrantyRepairHandleRequestNotifier` — prefix `[PXL]`, báo theo QUYỀN "Tạo phiếu cung cấp
      thông tin" + cùng công ty; bổ sung báo người lập khi bị từ chối (ERP không có)
- [x] `WarrantyRepairHandleRequestPrintService` — mẫu in 273 / 276, đủ 16 + 3 biến
- [x] FormRequest: bắt buộc theo `status`, "Tư vấn điện thoại" bắt nhập nội dung, thiết bị nhập tay
      phải chọn hàng hóa tương đương, chặn trùng (thiết bị + serial + loại + giao nhau lỗi)
- [x] Controller + 12 route `/v1/customer-care/warranty-repair-handle-requests`
- [x] 4 quyền id 1511–1514 vào `PermissionsTableSeeder`; đồng thời sửa `type` của 4 quyền chứng từ 1
      (1507–1510) từ 23 Bán hàng → **24 CSKH** cho khớp phân hệ mới
- [x] Đăng ký 14 cột xuất Excel vào `ExportColumnRegistry`

### Kiểm chứng BE (HTTP thật trên :8003, DB gộp)
| Kịch bản | Kết quả |
| --- | --- |
| Danh sách | 200 · **5.255 phiếu** · badge màu chuẩn · 4 cờ `is_can_*` |
| Chi tiết | 200 · dòng thiết bị trả `action_id` + `action_name` + mảng lỗi + tên lỗi |
| Danh mục lỗi thiết bị | 200 · 171 mục khớp từ khoá · có cờ `is_locked` |
| Lấy dữ liệu điền sẵn từ phiếu yêu cầu | 200 · chép đủ người/phòng/ngày nhận + thiết bị |
| Gửi đi thiếu Nguyên nhân + Hành động | 422 đúng 2 ô |
| "Tư vấn điện thoại" thiếu nội dung xử lý | 422 tại đúng dòng |
| Lưu nháp thiếu hết | 201 (đúng chốt, khác ERP) |
| Gửi đi (CCTT làm báo giá) | phiếu **Chờ CCTT** · đóng dấu giờ gửi · phiếu yêu cầu gốc → **Đã xử lý** + người/ngày xử lý |
| Thông báo | **7 người** có quyền "Tạo phiếu cung cấp thông tin" cùng công ty nhận `[PXL] Chờ duyệt: <b>mã</b>. Khách hàng: …` |
| Mọi dòng = "Tư vấn điện thoại" | phiếu tự thành **Đã tư vấn điện thoại**, phiếu yêu cầu gốc cũng vậy |
| Sửa phiếu đã gửi | **423** |
| Xoá phiếu đã gửi | chặn |
| Xoá phiếu nháp | phiếu yêu cầu gốc **trở lại "Chờ xử lý"**, xoá người/ngày xử lý |
| Không duyệt thiếu lý do / có lý do | 422 · về "Đang tạo" + lưu lý do |
| In 1 phiếu / In danh sách | 0,3s · **0 placeholder sót** · có đủ mã phiếu, phiếu yêu cầu, nguyên nhân, hành động |
| Xuất dữ liệu theo trang | 0,3s · 15 cột (kèm STT) |
| Ghi dữ liệu | bảng nối lưu đúng lỗi; `device_error_id` trên bảng dòng = NULL đúng như ERP |

## Phase 2 — FE ✅
- [x] Màn danh sách `pages/customer-care/warranty-repair-handle-requests/index.vue` — 10 cột ERP
      (Số phiếu xử lý · Số phiếu yêu cầu · Khách hàng · Người yêu cầu · Ngày nhận yêu cầu · Người
      xử lý · Ngày xử lý · Trạng thái · Hành động), badge màu do BE trả, bộ lọc bám ERP
      (trạng thái · số phiếu yêu cầu · khách hàng · tên thiết bị · model · khoảng ngày · công ty –
      phòng ban), tìm nhanh 3 trường, phân trang, tùy chỉnh cột, xuất Excel chia trang, in danh sách.
      **KHÔNG có nút "Tạo mới"** — đúng ERP (`create_link` bị comment): phiếu chỉ sinh từ chứng từ 1.
- [x] Form dùng chung `WarrantyRepairHandleRequestForm.vue` (lập / sửa / xem): khối "Thông tin yêu
      cầu" chỉ đọc + bảng thiết bị có cột **Nguyên nhân** (select2 nhiều lỗi, tự gắn 🔒 cho lỗi đã
      khoá) và **Hành động** (2 lựa chọn; "Tư vấn điện thoại" hiện thêm ô Nội dung xử lý bắt buộc)
- [x] `create.vue` (lập từ `?warranty_repair_request_id=`) · `_id/index.vue` (xem) · `_id/edit.vue`
      (sửa, vào bằng URL khi phiếu đã gửi thì đá về màn xem) · `print.vue` + `_id/print.vue`
- [x] `RejectHandleRequestModal.vue` — popup "Không duyệt", bắt buộc lý do
- [x] Menu CSKH → Kiểm tra bảo hành sửa chữa → **Phiếu xử lý yêu cầu** đã gắn link
- [x] Nối nút "Tạo phiếu xử lý yêu cầu" của chứng từ 1 (cả màn danh sách lẫn màn chi tiết) sang
      màn lập phiếu — bỏ toast tạm

### Lỗi tự phát hiện khi test FE
- [x] **Màn chi tiết trắng trơn, không gọi API**: `loadDetail()` gọi `$nuxt.$loading.start()` trong
      khi watcher `id` chạy `immediate: true` — lúc đó Nuxt chưa gắn xong thanh loading nên ném
      `finish is not a function`, nhảy thẳng vào `catch`, request chi tiết KHÔNG BAO GIỜ được gửi và
      **không có lỗi nào hiện trên giao diện**. Bỏ `$loading` khỏi `loadDetail`/`loadPrefill` (chứng
      từ 1 vốn cũng không dùng), ghi chú cảnh báo ngay tại chỗ.
- [x] Màn chỉ đọc mà dòng không có tệp thì hiện `—` thay vì nút "Chọn tệp" xám (nút không dùng được
      thì ẩn hẳn — CLAUDE.md).

### Kiểm chứng FE (trình duyệt :3002)
| Kịch bản | Kết quả |
| --- | --- |
| Danh sách | 5.256 phiếu · 10 cột đúng ERP · badge màu chuẩn |
| `?type=waiting_information` | 24 phiếu Chờ CCTT · mỗi dòng đủ Tạo phiếu CCTT · Không duyệt · In |
| Từ chứng từ 1 bấm "Tạo phiếu xử lý yêu cầu" | mở đúng màn lập kèm `?warranty_repair_request_id=`, chép sẵn 8 ô chỉ đọc + thiết bị |
| Gửi khi thiếu Nguyên nhân/Hành động | lỗi inline tại đúng ô |
| Chọn "Tư vấn điện thoại" | hiện ô Nội dung xử lý; bỏ trống → lỗi inline |
| Lưu và gửi (mọi dòng tư vấn ĐT) | phiếu **Đã tư vấn điện thoại**, phiếu yêu cầu gốc cũng vậy |
| Màn chi tiết | tiêu đề kèm mã · nguyên nhân + hành động + nội dung xử lý hiển thị đúng · link ngược sang phiếu yêu cầu |
| In 1 phiếu | khung giấy 794px · 0 placeholder sót · có nguyên nhân + hành động |

## Phase 3 — Test & tài liệu
- [ ] Test BE qua HTTP thật (:8003) + FE qua trình duyệt (:3002)
- [ ] Đối chiếu từng luồng với ERP
- [ ] testcase.xlsx + mô tả nghiệp vụ (khi user yêu cầu)

## Phase 3 — Rà soát đối chiếu ERP + soát lại theo skill (2026-08-20)

### Lệch ERP tự phát hiện khi rà — đã sửa
- [x] **Danh mục "Nguyên nhân" đang đổ CẢ danh mục lỗi (2.754 bản ghi)**. ERP chỉ cho chọn trong
      những lỗi **đã gắn với chính hàng hóa đó** (`device_error_products`, xem
      `WarrantyRepairHandleRequestProduct::getDeviceErrorsAttribute()`). Sửa: BE trả
      `device_error_options` **theo từng dòng thiết bị**; endpoint `device-errors` nhận thêm
      `product_id`. Đo thật: hàng hóa 33439 → đúng **1 lỗi**; dòng của phiếu 5285 → **21 lỗi**.
- [x] **Mất lỗi đã chọn khi lỗi bị khoá**: ERP `edit()` merge thêm lỗi `STATUS_BLOCK` đang được
      chọn vào danh sách. Sửa: `deviceErrorOptionsForProduct()` gộp sẵn `selectedIds` kể cả đã khoá,
      trả kèm `is_locked` để FE tự gắn 🔒.
- [x] **Thiếu hiển thị "Thiết bị tương đương"**: ERP hiện `product_no_sale_name || product_name`,
      tên hàng hóa trong danh mục thành dòng phụ. Đã bám đúng — kiểm trên phiếu 5275.
- [x] **Thiếu chọn HÀNG HÓA TƯƠNG ĐƯƠNG cho thiết bị `type = new`** (151 dòng thật trong DB): ERP
      có nút bút chì mở popup chọn hàng hóa, và validate bắt buộc trường này. Đã thêm nút dùng lại
      popup `ProductSearchModal` của màn Gói bảo dưỡng; đổi hàng hóa thì nạp lại danh mục nguyên
      nhân của dòng.

### Soát lại theo skill `list-page` — đã sửa (user nhắc 2026-08-20)
- [x] **Bộ cột mặc định sai mục 6**: đang hiện 10 cột. Sửa còn **7 cột** đúng chuẩn
      (STT · Số phiếu xử lý · Khách hàng · Người xử lý · Ngày tạo · Trạng thái · Hành động — Khách
      hàng là ngoại lệ được phép). 7 cột nghiệp vụ còn lại chuyển `isVisible: false`.
- [x] **Sort sai mục "Cột nào được sort"**: đang cho sort cột Khách hàng (chữ) và Trạng thái (badge).
      Bỏ, chỉ còn Số phiếu + các cột ngày. Sửa cả whitelist `SORT_FIELDS` của BE cho khớp.
      **Sửa cùng lỗi này ở chứng từ 1.**
- [x] **Ô tìm nhanh thiếu "Người tạo"** (mặc định của skill là Mã + Tên + Người tạo): bổ sung tìm
      theo người xử lý bằng `EXISTS` (không join, tránh phình câu COUNT), cập nhật placeholder.

### Kiểm chứng lại sau khi sửa
| Kịch bản | Kết quả |
| --- | --- |
| Cột mặc định | đúng 7 cột; chỉ Số phiếu + Ngày tạo có sort |
| Tìm nhanh "DNS Admin" | 2 phiếu, đều đúng người xử lý |
| Lọc trạng thái "Chờ CCTT" | 24 phiếu, cột trạng thái đồng nhất |
| Xuất Excel | tải về `danh_sach_phieu_xu_ly_yeu_cau.xlsx` |
| Không duyệt qua UI | popup đúng chữ ERP; thiếu lý do → lỗi inline; có lý do → phiếu rời khỏi danh sách Chờ CCTT (24 → 23) |
| Nguyên nhân theo dòng | 21 lựa chọn của đúng hàng hóa, giữ nguyên lỗi đã chọn |

### CÒN THIẾU — cần user quyết
- [ ] **Hành động "Lịch sử"** (skill list-page mục 1, chốt 2026-08-15: *mọi màn danh sách BẮT BUỘC
      có*). Hiện **cả 2 chứng từ đều chưa có** — ERP cũng không có. Làm thì cần: bảng log mới +
      ghi log ở Service + popup ở danh sách + khối "Lịch sử" ở màn chi tiết (skill `entity-history`).
- [ ] **Nút "Thêm nhanh" nguyên nhân** ngay trong form (ERP có popup tạo lỗi thiết bị kèm định mức
      công, giá, chi phí, vật tư). HRM đã có màn danh mục "Công việc, lỗi thiết bị" riêng.

## Phase 4 — Lịch sử + Thêm nhanh nguyên nhân (user chốt 2026-08-20)

### A. Lịch sử thay đổi — làm cho CẢ 2 chứng từ
Dùng **bộ dùng chung `catalog_histories`** (skill entity-history §5.1) — không tạo bảng
`<entity>_history` riêng, không viết popup riêng: các trường theo dõi đều là cột phẳng trên bảng
chính nên đúng phạm vi bộ dùng chung, và 2 màn ăn theo đúng UI base của màn Khách hàng.

- [x] Khai 2 bảng + nhãn cột tiếng Việt vào `CatalogHistoryService::TABLES`
- [x] `use LogsCatalogHistory` trong 2 service, khai `catalogTable()` / `catalogColumns()` /
      `catalogDisplay()` — snapshot lưu **giá trị hiển thị** (tên phòng tiếp nhận, tên trạng thái)
- [x] Ghi log ở đủ nhánh: **Tạo mới · Thay đổi thông tin · Từ chối / Không duyệt (kèm LÝ DO) ·
      Chuyển phòng tiếp nhận · Xóa**
- [x] Bổ sung nhãn + màu cho action `rejected` vào `CatalogHistoryService` (thiếu thì timeline in ra
      nguyên chuỗi kỹ thuật `rejected`)
- [x] FE — **đủ 2 nơi**: mục "Lịch sử" trong menu ⋮ của mỗi dòng (popup `CatalogHistoryModal`) +
      khối "Lịch sử" trong THÂN màn chi tiết (`SystemInfoSection`, không phải nút ở footer)

⚠️ **Dòng thiết bị của phiếu KHÔNG track**: mỗi lần lưu là xoá hết ghi lại nên log sẽ nhiễu kiểu
"xoá 3 thêm 3" dù người dùng chỉ sửa 1 ô. Muốn theo dõi thì phải đổi cách lưu bảng con trước
(upsert theo id) — ghi lại đây để lần sau không tưởng là bỏ sót.

**Kiểm chứng thật:** Không duyệt phiếu TPE.PXL.2026004699 → 1 dòng log `rejected`, `changes` chỉ có
"Trạng thái: Chờ CCTT → Đang tạo", `note` = đúng lý do đã nhập; DTO trả đủ `action_group=status`,
`actor_*`, `department_name`, `created_at_raw`; bộ lọc trả **3 nhóm cố định** + **783 người thực
hiện**. Lập phiếu mới → sinh log `create` cho cả chứng từ 1 và 2. Trên trình duyệt: khối Lịch sử ở
màn chi tiết hiện "20/08/2026 14:53 · Từ chối · Người thực hiện: CTV_NV - DNS Admin — PHÒNG CỘNG
TÁC VIÊN_NV · Trạng thái: Chờ CCTT → Đang tạo · <lý do>"; popup ở màn danh sách mở đúng phiếu.

### B. "Thêm nhanh" nguyên nhân (ERP có nút này)
- [x] BE `POST /customer-care/warranty-repair-handle-requests/device-errors` — tạo công việc / lỗi
      thiết bị và **gắn luôn vào hàng hóa của dòng** (`device_error_products`); thiếu bước gắn thì
      lỗi mới KHÔNG xuất hiện trong ô Nguyên nhân của dòng đó. Gắn quyền
      `checkPermission:Quản lý danh mục công việc - lỗi thiết bị`.
- [x] FE `QuickDeviceErrorModal.vue` — port các trường chính của popup ERP (Loại · Tên · Định mức
      công · ĐM đàm phán giá · VAT · Đơn giá bán · Hệ số công nghệ · Ghi chú). 2 bảng con của ERP
      (Thiết bị áp dụng, Dịch vụ sửa chữa) để ở màn danh mục — có ghi chú hướng dẫn ngay trong popup.
- [x] Lưu xong: tự thêm vào danh mục của đúng dòng + tự tích chọn (như ERP).

**Kiểm chứng thật:** tạo lỗi "Loi test them nhanh" → `device_errors` id 2808 (status 1, created_by
13) + `device_error_products` gắn đúng hàng hóa 8739; ô Nguyên nhân của dòng tăng 64 → 65 lựa chọn
và tự tích lỗi mới. Thiếu Loại/Tên → 2 lỗi inline trong popup.

### Lỗi tự phát hiện
- [x] **Popup không đóng sau khi lưu**: gọi `this.$refs.modal.hide()` trong khi `V2BaseModal` chỉ
      expose `close()` — sai tên hàm nên popup đứng im mà **không có lỗi nào báo ra**. Đã sửa + ghi
      chú cảnh báo tại chỗ.

## Phase 5 — Test kỹ toàn màn, đối chiếu ERP (2026-08-20)

Chạy **43 kịch bản** qua HTTP thật trên :8003 + trình duyệt :3002, mỗi con số đều đối chiếu SQL
theo đúng công thức ERP. **Không phát hiện lỗi ứng dụng mới.**

### A. Phạm vi dữ liệu — khớp SQL công thức ERP từng con số
| type | API | SQL theo công thức ERP |
| --- | --- | --- |
| `all` | 5.256 | 5.256 |
| `index` (của tôi) | 3 | 3 |
| `waiting_information` (Chờ CCTT) | 22 | 22 |
| type lạ | 3 (fail-closed về phiếu của mình) | — |

### B. Bộ lọc — 17 kịch bản đều đúng
tìm nhanh (số phiếu xử lý · số phiếu yêu cầu · tên KH · người xử lý) · trạng thái · số phiếu yêu cầu
· khách hàng · tên thiết bị · model · khoảng ngày · công ty · phòng ban · sort cột hợp lệ · sort cột
KHÔNG cho phép (bị bỏ qua, không đổi kết quả — đúng thiết kế whitelist).

### C. Chặn lập phiếu (mirror `create()` của ERP)
thiếu phiếu yêu cầu → 400 · phiếu đã có phiếu xử lý → **403** · phiếu đang "Đang tạo" → **403** ·
phiếu "Chờ xử lý" hợp lệ → 200 kèm dữ liệu chép sẵn.

### D. Validate khi gửi đi — 7 kịch bản, tất cả 422 đúng ô
thiếu Nguyên nhân + Hành động · "Tư vấn điện thoại" thiếu nội dung xử lý · Nguyên nhân rỗng · không
có thiết bị · **trùng (thiết bị + serial + giao nhau nguyên nhân)** · **thiết bị `type = new` chưa
chọn hàng hóa tương đương** · `status` ngoài {1,2}.

### E–I. Luồng ghi
lưu nháp thiếu hết → 201 (khác ERP có chủ đích) · sửa nháp rồi gửi → "Chờ CCTT" + đóng dấu giờ gửi
+ **phiếu yêu cầu gốc → "Đã xử lý" + người/ngày xử lý** · sửa phiếu đã gửi → **423** · xoá phiếu đã
gửi → chặn · Không duyệt: thiếu lý do 422 / có lý do → "Đang tạo" / từ chối lần 2 → chặn ·
**xoá phiếu nháp → phiếu yêu cầu gốc trở lại "Chờ xử lý", xoá người/ngày xử lý, dọn sạch 2 bảng con**.

⚠️ Đối chiếu ERP: **"Không duyệt" KHÔNG trả phiếu yêu cầu gốc về "Chờ xử lý"** (vẫn giữ "Đã xử lý")
— chỉ XOÁ phiếu xử lý mới trả về. Đã kiểm đúng cả 2 nhánh.

### J. Nhánh đặc thù ERP
Bấm **"Lưu nháp"** nhưng mọi dòng đều chọn "Tư vấn điện thoại" → phiếu vẫn thành **"Đã tư vấn điện
thoại"** và phiếu yêu cầu gốc cũng vậy — đúng ERP (`checkActions()`), không phụ thuộc nút bấm.

### K. Phân quyền (test bằng tài khoản THƯỜNG, không phải Super admin)
| Trường hợp | Kết quả |
| --- | --- |
| Không có quyền xem nào | danh sách 0 phiếu · xem phiếu người khác (nháp lẫn đã gửi) → **403** · Không duyệt → 403 · Thêm nhanh → 403 |
| Cấp quyền "xem theo công ty" | danh sách **5.167** = đúng SQL `company_id = 1 AND (status<>1 OR created_by = mình)` · xem phiếu cùng công ty → 200 · **xem phiếu NHÁP của người khác vẫn 403** |
| Super admin | xem được cả phiếu nháp của người khác — **đúng ERP** (`canView()` cho Super Admin đi trước mọi điều kiện), nhưng phiếu nháp người khác vẫn KHÔNG hiện ở danh sách |

### L–M. Thêm nhanh · In · Xuất
thiếu Tên/Loại → 422 · tạo đủ → lỗi mới nằm trong danh mục của **đúng hàng hóa** · in 1 phiếu 0
placeholder sót + có "Tư vấn điện thoại" · in danh sách 0 placeholder sót · xuất 15 cột.

### N–O. Thông báo · Lịch sử
Gửi đi và gửi lại đều bắn `[PXL] Chờ duyệt`, Không duyệt bắn `[PXL] Từ chối` kèm lý do.
Popup Lịch sử ở màn danh sách chạy đúng cho **cả 2 chứng từ**
(`Tạo mới · Người thực hiện: CTV_NV - DNS Admin — PHÒNG CỘNG TÁC VIÊN_NV`).

### 2 điều TƯỞNG lỗi nhưng đúng ERP (ghi lại để lần sau khỏi "sửa nhầm")
1. Super admin xem được phiếu nháp của người khác qua link trực tiếp — ERP `canView()` cũng vậy.
2. Tài khoản có quyền xem theo công ty vẫn KHÔNG xem được phiếu nháp người khác — nhánh quyền của
   ERP chỉ chạy khi `status != Đang tạo`.

### Ghi chú môi trường test
Có cấp tạm quyền "xem theo công ty" cho role `TEST_YCSCBH` để thử phân quyền, **đã gỡ lại ngay sau
khi test** và xoá cache quyền.

## Phase 6 — Chặn xem phiếu NHÁP của người khác (user chốt 2026-08-20)

**Yêu cầu:** HRM không cho ai xem phiếu nháp của người khác, **kể cả Super admin** — khác ERP.

### Vì sao đây là chỗ đáng sửa
ERP tự mâu thuẫn: danh sách ẩn phiếu nháp của người khác, nhưng mở link chi tiết thì đọc được —
`canView()` đặt nhánh `hasRole('Super Admin')` lên trước mọi điều kiện, còn **chứng từ 1 thì ERP
KHÔNG kiểm gì cả** (`show()` render thẳng, ai có link cũng đọc được). HRM chốt theo phía chặt.

- [x] **Chứng từ 2**: đảo thứ tự trong `canView()` — kiểm "phiếu nháp của người khác" TRƯỚC nhánh
      Super admin. Các nhánh quyền còn lại giữ nguyên như ERP.
- [x] **Chứng từ 1**: **viết mới `canView()`** (ERP không có) theo đúng phạm vi `searchByFilter`:
      người tạo · 3 cấp quyền xem · người của phòng tiếp nhận; phiếu nháp người khác chặn trước tiên.
- [x] Gate ở `show()` của cả 2 màn — chốt chặn THẬT ở BE, không dựa vào việc FE ẩn link.
- [x] **Gate luôn đường IN** (`print-data`) của cả 2 màn: không chặn thì người không được xem vẫn
      đọc trọn nội dung phiếu qua bản in.
- [x] FE: gặp 403 thì báo "Bạn không có quyền xem phiếu này" rồi **đưa về màn danh sách** — trước đó
      đứng lại ở màn trống trơn, user không hiểu chuyện gì.

### Kiểm chứng
| Trường hợp | Trước | Sau |
| --- | --- | --- |
| ct1 · phiếu nháp người khác · Super admin | 200 | **403** |
| ct1 · phiếu nháp người khác · tài khoản thường | 200 | **403** |
| ct1 · IN phiếu nháp người khác | 200 | **403** |
| ct2 · phiếu nháp người khác · Super admin | 200 | **403** |
| ct2 · IN phiếu nháp người khác | 200 | **403** |
| phiếu nháp CỦA MÌNH | 200 | 200 |
| phiếu đã gửi, đủ quyền | 200 | 200 |
| Trên trình duyệt | màn trống | báo lỗi + về danh sách |

### Dọn lệch dữ liệu phân quyền (phát hiện khi test)
DB local giữ 4 quyền của chứng từ 1 ở **id 1177–1180** trong khi `PermissionsTableSeeder` khai
**1507–1510** → chạy seeder ở môi trường khác sẽ đẻ ra 4 quyền TRÙNG TÊN, màn phân quyền hiện 2 dòng
giống hệt nhau. Đã đồng bộ DB local về đúng id của seeder (tạo 1507–1510, chuyển toàn bộ liên kết
role/nhân viên, xoá bộ cũ) và đổi `type` 23 → **24 (CSKH)** cho khớp phân hệ mới.

## Phase 7 — Tài liệu bàn giao (2026-08-21)

- [x] **`testcase.xlsx` (HRM)** — **87 test case**, P0 chiếm 61%, 12 nhóm: Phân quyền & truy cập
      (12 TC) + 11 nhóm La Mã, có riêng nhóm **LỊCH SỬ THAY ĐỔI**. Bộ kiểm tra thuật ngữ in "sạch",
      không trùng mã TC, không freeze panes.
- [x] **`testcase.xlsx` (ERP)** — **57 test case** ở `erp/.plans/warranty-repair-handle-request-erp/`,
      bám hành vi thật của cổng ERP: 2 lối vào menu · nút "Lưu" cũng bắt nhập đủ · "Không duyệt"
      chỉ có ở màn xem chi tiết · từ chối KHÔNG gửi thông báo · quản trị đọc được phiếu nháp của
      người khác (ghi nhận hiện trạng để đối chiếu).
- [x] **`Mô tả nghiệp vụ - Phiếu xử lý yêu cầu.docx`** — 11 chương, 9 bảng, 9 trang: dùng để làm gì
      · ai tham gia · 6 trạng thái và ai làm phiếu chuyển trạng thái · luồng 4 bước · **bảng thông
      báo (ai nhận · nội dung · bấm vào đi đâu · sự kiện KHÔNG gửi thông báo)** · phân quyền · quy
      tắc bắt buộc · tra cứu/in/xuất · liên thông ERP kèm **4 điểm cố ý làm khác** · giới hạn hiện tại.

### Sửa tài sản chung khi làm tài liệu
- [x] `tc_engine.py` chỉ khai số La Mã tới **X** → màn có 11 nhóm bị lỗi khi dựng file. Mở rộng
      danh sách tới **XV** kèm ghi chú (thuần thêm, không đổi hành vi màn nào).

### Checkpoint — 2026-08-21 (đổi chữ nút gửi phiếu)
Đổi nút gửi phiếu từ **"Lưu và gửi duyệt"** sang **"Lưu và gửi"** (user chốt 2026-08-21): phiếu
được GỬI sang bước cung cấp thông tin làm báo giá, không có ai duyệt nó. `V2Footer` có sẵn
`send_and_submit_form` kèm đúng câu xác nhận ("Xác nhận lưu và gửi / Bạn đồng ý lưu và gửi?") —
KHÔNG phải sửa component dùng chung.
Đã sinh lại `testcase.xlsx` (87 TC, 12 ô nhắc tên nút) và `Mô tả nghiệp vụ - Phiếu xử lý yêu cầu.docx`
(5 chỗ) theo chữ mới. Bản testcase ERP giữ nguyên vì ERP không đổi.
Đã kiểm trên giao diện: nút và popup ra đúng chữ; bấm Hủy nên không đổi trạng thái phiếu thật.
Blocked:
- [x] Sửa focus ô tìm của select CHỌN NHIỀU (cột Nguyên nhân): trước đây focus rơi vào ô inline trong khung tag thay vì ô tìm trong dropdown — sửa ở `utils/select2-focus-search.js` (ưu tiên ô trong dropdown), quy ước ghi ở skill `select-and-input-state`

## Bản in danh sách: hiện phạm vi phòng ban đang lọc (user chốt 2026-08-25)
Trước: cả 3 bản in danh sách của luồng đều để trống dòng phòng ban (`PHONG_YEU_CAU => ''`, y như ERP)
-> người cầm tờ in không biết đây là danh sách của cả công ty hay của riêng một phòng.
- [x] Cả 3 print service nhận thêm `$departmentId`: không lọc -> **"Tất cả"**, có lọc -> **tên phòng** (đồng nhất cách hiển thị với ô Thời gian đã có sẵn)
- [x] 3 controller truyền `department_id` từ bộ lọc sang
- [x] **Đổi nhãn mẫu in 276** (Danh sách phiếu xử lý): "Phòng yêu cầu" -> **"Phòng xử lý yêu cầu"**. Nhãn cũ sai nghĩa: ô lọc của màn này so với phòng của NGƯỜI LẬP PHIẾU XỬ LÝ, không phải phòng yêu cầu
  - ⚠️ `report_templates` **dùng chung với ERP** (ERP đọc đúng bản ghi 276) -> bản in bên ERP cũng đổi chữ theo; giá trị bên đó vẫn để trống như cũ nên không sai lệch thêm
  - Đã sao lưu bản cũ: `storage/app/backup_report_template_276.html`. Việc sửa nằm ở DỮ LIỆU, không có trong repo -> môi trường khác phải chạy lại tay
- [x] Giữ nhãn "Phòng yêu cầu" ở mẫu 278 (chứng từ 1, lọc theo phòng người lập phiếu yêu cầu) và mẫu 275 (chứng từ 3, lọc theo phòng người yêu cầu) — 2 chỗ này nhãn vốn đã đúng

Ngữ nghĩa ô lọc "Phòng ban" của 3 màn (dễ nhầm, ghi lại để khỏi tra lại):

| Màn | Lọc theo phòng của |
| --- | --- |
| Yêu cầu kiểm tra SC–BH | người lập phiếu yêu cầu |
| Phiếu xử lý yêu cầu | người lập phiếu xử lý |
| Phiếu cung cấp thông tin | **người yêu cầu** (người lập phiếu ở bước 1) |

- [x] Verify cả 3 màn × 2 trạng thái (không lọc / lọc phòng 5): nhãn và giá trị đều đúng

### Fix lỗi validate bám sai dòng khi xoá/thêm dòng trong bảng (2026-08-25)
- [x] Thêm `utils/rowFieldErrors.js` (`removeRowErrors` / `dropRowErrorsFrom` / `clearRowErrors`) — dọn khoá lỗi 422 gắn chỉ số dòng (`products.2.serial`) mỗi khi mảng dòng đổi
- [x] Áp vào chỗ xoá / thêm / chuyển dòng của form màn này; đổi khách hàng (xoá cả bảng) thì xoá hết lỗi của bảng

### Bộ tài liệu bàn giao (2026-09-03)
- [x] `testcase.xlsx` — cập nhật lại theo hành vi hiện tại: bản in là CỬA SỔ XEM TRƯỚC, thêm TC cột Người/Ngày cập nhật, TC cột Ngày xử lý (do màn CCTT ghi), TC trần in 2.000 dòng, TC dòng tiến độ xuất Excel, TC danh sách 14 trường xuất. Tổng **92 TC**, P0 59%, bộ kiểm thuật ngữ sạch. Sinh lại bằng `gen_testcase.py`
- [x] `SRS - Phiếu xử lý yêu cầu.docx` — form chuẩn 4 chương, 13 chức năng FR-01…FR-13, 12 quy tắc nghiệp vụ BR-01…BR-12, 25 ảnh. Nêu rõ 3 lối vào và bẫy "mọi thiết bị chọn Tư vấn điện thoại thì Lưu nháp cũng đóng luồng". Sinh bằng `gen_srs.py`
- [x] `HDSD_Phieu xu ly yeu cau.docx` — 12 chương, 8 bảng, 16 ảnh chụp thật; hướng dẫn theo từng quyền, bảng từng trường của form lập phiếu + popup Thêm nhanh nguyên nhân, mục lưu ý "lập nhầm thì xoá để phiếu gốc quay về Chờ xử lý". Sinh bằng `gen_hdsd.py`
- [x] Ảnh chụp thật để ở `wrhr_shots/` (16 ảnh, Playwright 1440×900) — KHÔNG commit
- [ ] ⚠️ Phát hiện khi chụp ảnh: bản IN DANH SÁCH của màn này dùng mẫu ERP số 276, tiêu đề in ra là "DANH SÁCH PHIẾU CUNG CẤP THÔNG TIN LÀM BÁO GIÁ" — SAI tên chứng từ. Cần sửa mẫu in bên ERP hoặc đổi sang mẫu riêng

### Sửa SRS theo phản hồi tester (2026-09-03)
- [x] Sửa theo mẫu `SRS - Danh mục quốc gia.docx` — cùng 5 điểm như màn Yêu cầu kiểm tra sửa chữa - bảo hành (xem plan của màn đó). Sinh lại + đẩy đè lên Drive, giữ nguyên link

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

### Redmine #11644 — sửa bảng thiết bị không ghi lịch sử (2026-10-14)
- [x] Nguyên nhân: `catalogColumns()` chỉ theo dõi cột bảng chính; bảng thiết bị cố ý bỏ qua vì `syncProducts()` xoá sạch rồi ghi lại (sợ log nhiễu "xoá 3 thêm 3") → sửa Serial / Nguyên nhân / Hành động / Nội dung yêu cầu, thêm hay bớt dòng đều KHÔNG vào lịch sử. Đúng lỗi đã xử lý ở Báo giá dịch vụ (#11330)
- [x] BE: trait mới `Modules/CustomerCare/Services/Concerns/LogsHandleRequestChildRows.php` — khoá dạng BẢNG theo skill `entity-history` §3b, khoá ghép cặp là KHOÁ TỰ NHIÊN (hàng hoá + nguồn + thứ tự lặp), không chứa ô có thể sửa; ô "Nguyên nhân" (select nhiều) gộp về MỘT ô bằng TÊN lỗi tra từ danh mục; "Hành động" lưu tên
- [x] BE: `WarrantyRepairHandleRequestService` nối trait — `catalogColumns()` cộng cột ảo, `catalogDisplay()` trả mảng bản ghi, `update()` chụp bảng con trước/sau rồi `attachChildHistoryDiff()`
- [x] BE: khai nhãn `history_products` => 'Danh sách thiết bị' cho bảng `warranty_repair_handle_requests` trong `CatalogHistoryService::TABLES` (file dùng chung — chỉ THÊM nhãn của bảng này, không đụng bảng khác)
- [x] Test thật trên phiếu `TPE.PXL.2026005291` (6 phép thử): lưu không đổi gì → **0 log**; đổi Serial → 1 dòng "sửa" đúng 1 ô; thêm dòng / xoá dòng → đúng, dòng thêm-xoá in kèm Serial để phân biệt 2 dòng cùng hàng hoá; đổi Nguyên nhân (chọn nhiều) + Hành động + Nội dung yêu cầu → liệt kê đủ 3 ô; đổi trạng thái vẫn tách nhóm "Thay đổi trạng thái" riêng. Đã xoá log thử + trả phiếu về nguyên trạng
- [x] FE không phải sửa: `SystemInfoSection` + `CatalogHistoryModal` đã đọc `added_rows` / `removed_rows`
- [ ] User kiểm lại trên dev sau khi deploy (phiếu 6210)
- [x] Data thử trên local: phiếu `TPE.PXL.2026005293` (id 5293, người lập namdangit) — 5 dòng lịch sử: Tạo mới · sửa Serial + Nội dung yêu cầu · thêm dòng thiết bị · đổi Nguyên nhân (3 lỗi) + Hành động · xoá dòng + sửa Ghi chú; mốc thời gian giãn 7 phút cho dễ đọc. Fix đã copy vào worktree `gop_db-api` (chưa commit ở đó) vì local chạy từ worktree, còn bản chính thức nằm ở `hrm-api` nhánh `develop`

### #12631 (10/12/2026) — Form Phiếu xử lý: link phiếu YC, sửa BBBGNT/Nội dung YC, popup Thêm nguyên nhân như ERP, xác nhận xóa dòng, link tên hàng
- [x] Ô Phiếu yêu cầu: màn nhập liệu cũng là link (tab mới, như ERP); màn xem điều hướng trong app
- [x] Cột Số BBBGNT/BBXNCV: có số → chữ + bút chì, bấm bút chì / chưa có số → ô nhập (ERP `can_update`); cột Nội dung yêu cầu → V2BaseTextarea sửa được. BE đã có rule + fillable, không phải sửa
- [x] Popup Thêm nguyên nhân (`components/customer-care/QuickDeviceErrorModal.vue`, dùng chung với CustomerEquipmentPickerModal) dựng lại y hệt ERP `CreateDeviceErrorModal`: đủ 11 ô (Hệ số giá bán DV / Công kỹ thuật / Đơn giá công KT chỉ xem, tự tính Đơn giá bán) + 3 bảng Áp dụng cho thiết bị (điền sẵn hàng của dòng) / Dịch vụ sửa chữa / Vật tư thay thế; lưu qua `POST customer-care/device-errors` (cùng rule + quyền màn danh mục). Lỗi mới vào danh mục mọi dòng cùng hàng hóa như ERP
- [x] Xóa dòng thiết bị → popup xác nhận `$confirm`
- [x] Tên hàng hóa → link `/master-data/products/{id}` (tab mới); thiết bị tự gõ thì link ở dòng "Thiết bị tương đương"
- [x] Compile template + babel 2 file OK. Chưa mở trình duyệt (popup lồng: picker hàng / dịch vụ trên popup xl)
- [x] Chụp ảnh popup trên local (phiếu tạm id 5283 tạo cho DNS Admin, đã xoá theo id); sửa thêm: bảng trong popup dính rule global `.table-responsive { min-height: 50vh }` → cao trống nửa màn, đè min-height 0

### Rà lại toàn màn so ERP từng chi tiết (luồng dịch vụ CSKH, 10/12/2026) — @cuong61n
Nghiệp vụ: user yêu cầu màn PXL giống ERP tới từng ô/nút/điều kiện; tìm chỗ HRM chặt hơn hoặc khoá ô mà ERP cho sửa.
- [x] 10/12 Đối chiếu ERP `WarrantyRepairHandleRequestsController` + `WarrantyRepairHandleStoreRequest` + `form.blade.php` + `formJS.blade.php` + model với BE/FE HRM (danh sách, lập/sửa, chi tiết, Không duyệt, Xoá, In, thông báo, Trung tâm phê duyệt)
- [x] 10/12 Sửa BE `WarrantyRepairHandleRequestRequest`: kiểm trùng lỗi chỉ xét dòng CÓ serial như ERP (`isset($product['serial'])`, ERP request:59) — trước HRM chặn cả 2 dòng cùng hàng không serial; câu lỗi lấy nguyên văn ERP "Hàng hóa giống nhau nhưng đang bị trùng lỗi"; thêm `products.*.product_id nullable|exists` như ERP:39. Test API: 2 dòng không serial trùng lỗi → 200; có serial → 422 đúng câu
- [x] 10/12 Sửa FE form: Số BBBGNT/BBXNCV + Nội dung yêu cầu cho sửa ở màn lập/sửa (ERP form.blade:141,148); Thương hiệu/Model để trống khi dòng có `product_no_sale_name` (ERP :122-123); chọn hàng hoá tương đương ghi đè hàng/thương hiệu/model như ERP `addProduct()` và KHÔNG ghi `product_no_sale_name`
- [x] 10/12 Test API nhiều tài khoản (235 người xử lý phòng 50, 1084/224 xem tổng cty + CCTT, 461 cty khác, 826 role tạm xem cấp công ty, 31 role tạm xem cấp phòng, 65 role tạm chỉ CCTT, 105 không quyền): lập/gửi/không duyệt/sửa/xoá/tư vấn điện thoại — khớp ERP; `approval-inbox:verify` 0 chênh lệch
- [x] 10/12 Playwright màn chi tiết PXL 4152 bằng TK 1084: nút Tạo phiếu CCTT · In · Không duyệt · Quay lại, không lỗi console (form đã nạp bản sửa)
- [ ] Playwright màn LẬP (ô BBBGNT/Nội dung yêu cầu sửa được) — tạm dừng do máy quá tải, chạy lại sau
- [ ] Chờ user quyết các điểm lệch ERP còn lại (báo cáo gửi coordinator)
- [x] 10/12 Dữ liệu test local đã dọn: PXL 5771/5772 + dòng con + lịch sử + thông báo + mục TTPD 120063; trả phiếu YC 5679 về Chờ xử lý (từ mysqldump) + sync lại TTPD; xoá 3 role tạm
