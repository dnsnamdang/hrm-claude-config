# #12423 [ERP => HRM] Đồng bộ khoảng cách nút

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12423 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
"Đồng bộ khoảng cách giữa các button" — ảnh chụp màn CSKH sau bán, gạch đỏ 3 khe: Cài đặt bộ lọc ↔ Tìm kiếm nâng cao,
Tìm kiếm ↔ Làm mới, Xuất Excel ↔ Cấu hình cột.

## Nguyên nhân (đo ảnh issue, màn hình 150%: 18px / 13px / 18px)
3 hàng nút do component dùng chung dựng, mỗi hàng 1 khe:
- `V2BaseSmartFilterPanel` `.header-actions-group` gap **12px** (Cài đặt bộ lọc / Tìm kiếm nâng cao)
- `V2BaseSmartFilterPanel` `.quick-search-row` gap **8px** (Tìm kiếm / Làm mới)
- `V2BaseDataTable` toolbar `actions-bottom` / `left-actions` / `table-toolbar` gap **10px** (Xuất Excel / Cấu hình cột)
- Thêm: một số màn còn tự khai `mr-2 mb-2` trên nút/span trong slot đã có gap → khe 18px + lệch dọc 4px

## Chốt (user 03/12/2026): thống nhất **8px** = khe hàng nút trên bộ lọc
(Lượt 2 có đổi sang 12px vì phát hiện theme đặt `$spacer: 1.5rem` → `mr-2` = **12px**, không phải 8px; user xem ảnh
màn Phiếu thu `/finance/bill-incomes` (Tạo mới ↔ Cấu hình cột rộng hơn bộ lọc) rồi chốt lại: đồng bộ theo khe trên bộ lọc.)

## Tasks
- [x] `V2BaseSmartFilterPanel`: `.header-actions-group` gap 12 → 8px (+ cập nhật comment)
- [x] `V2BaseDataTable`: gap 10 → 8px ở 6 chỗ (header gộp, hàng toolbar, left/right, `.table-toolbar`)
- [x] Bỏ `mr-2`/`ml-2`/`mb-2` trên nút + span `export-progress` trong slot `actions-bottom`/`left-actions`/`header-actions` — 19 file:
  admin/benefit-rates, admin/employee-roles, admin/roles, customer-care/{device-errors, warranty-repair-handle-requests,
  warranty-repair-requests, wr-information-requests, wr-quotations, wr-service-contracts, wr-warranties},
  finance/{declare-limit-debts, delivery-cost-asking-requests, division-market-departments, division-market-employees,
  promotion-programs, report-limit-debt-employees, report-limit-debts}, components/business-target/BusinessTargetList,
  components/finance/declare-debt/DeclareDebtList (bỏ qua assign/issues: `ml-2` ở đó là chip trong nút, không phải khe giữa nút)
- [x] Verify: vue-template-compiler + babel parse 21 file: 0 lỗi. CHƯA mở trình duyệt.

### Lượt 2 — 1 nguồn duy nhất, không dựa vào `mr-2` (03/12/2026)
- [x] `assets/scss/default.scss`: biến `--v2-btn-gap: 8px` + class `.v2-btn-row` (gap = biến, VÔ HIỆU `mr-*`/`ml-*` của con trực tiếp, selector nhân đôi để thắng `!important` của bootstrap)
- [x] Gắn `v2-btn-row` vào: V2BaseDataTable (`#actions` đầu bảng — ~232 màn dùng `mr-2` tự khớp, không sửa từng màn; `left-actions`; `actions-bottom`; `.table-toolbar` dùng biến), V2BaseSmartFilterPanel (hàng đầu, cụm Tìm kiếm/Làm mới bọc div riêng, cụm nút dưới `actionsAtBottom`), V2Footer (5px → biến), V2BaseFormSection (8px → biến)
- [x] V2Footer: bỏ `margin-bottom` con trực tiếp (nút mang `mb-2` lệch lên 6px trong thanh 50px)
- [x] Bỏ `mr-*`/`ml-*` trên nút trong `#custom-actions` (V2Footer) / `#actions` (V2BaseFormSection) — 20 file (thừa nhưng vô hại, cho code sạch)
- [x] Verify: template/script 4 component 0 lỗi; SCSS V2Footer/SmartFilterPanel/default.scss compile OK. CHƯA mở trình duyệt.
- Muốn đổi khe toàn hệ thống: sửa đúng 1 dòng `--v2-btn-gap` trong default.scss.
- Ngoài phạm vi: cụm nút tự dựng bằng `<div class="d-flex">` riêng trong màn (không qua component chung) vẫn theo lề tự khai.

### Ghi chú
- ~~Các màn dùng slot `#actions` đã đúng 8px sẵn~~ — SAI: `mr-2` = 12px (theme `$spacer` 1.5rem). Nay `v2-btn-row` vô hiệu `mr-2` của nút con nên ~232 màn tự về 8px mà không phải sửa từng file.
- Đề xuất bổ sung skill `button-convention`: "khe giữa nút = 8px, nút trong slot có gap không khai mr-2/ml-2/mb-2" (skill là tài sản chung → qua PR).
