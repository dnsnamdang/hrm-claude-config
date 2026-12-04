# #12428 [ERP => HRM] Đồng bộ cắt bớt khoảng trắng tiêu đề

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12428 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
"Cắt bớt khoảng trắng thừa ở chỗ tiêu đề các bảng danh sách" + "Cắt bớt khoảng trắng dưới phần tìm kiếm".
Ảnh chụp màn Danh sách yêu cầu xuất hàng (`/finance/product-export-requests`), khung đỏ: khe giữa hàng tiêu đề bảng → thanh
cuộn ngang; khe giữa ô tìm nhanh → mép đáy khung Bộ lọc danh sách.

## Nguyên nhân (theme `$spacer: 1.5rem` → `mb-2` = 12px)
1. `V2BaseDataTable` hàng tiêu đề: khối header `mb-2` (12px) + nút trong slot `#actions` mang `mb-2` (12px, ~232 màn tự khai)
   → 24px trên thanh cuộn ngang (+4px margin của thanh cuộn).
2. `V2BaseSmartFilterPanel`: `.quick-search-row` luôn `margin-bottom: 0.5rem` kể cả khi khối Tìm kiếm nâng cao đóng
   → 8px + padding đáy khung 10px = 18px dưới ô tìm nhanh.

## Chốt (user 04/12/2026): sửa thẳng 2 component chung + `.v2-btn-row` ở default.scss

## Tasks
- [x] `assets/scss/default.scss` `.v2-btn-row.v2-btn-row > *`: thêm `margin-bottom: 0 !important` (nút xuống dòng đã có `gap`)
- [x] `V2BaseDataTable`: khối header `mb-2`/`mb-1` (12px/6px) → class riêng `dt-head--merged` 8px / `dt-head` 4px
- [x] `V2BaseSmartFilterPanel`: bỏ `margin-bottom` của `.quick-search-row`, chuyển 8px thành `.quick-search-row + .smart-advanced-filters { padding-top }`
- [x] Verify: vue-template-compiler 2 component 0 lỗi; node-sass style 2 component + default.scss OK. CHƯA mở trình duyệt.

## Kết quả (ước tính theo CSS, màn có slot `#actions` như Yêu cầu xuất hàng)
- Đáy nút tiêu đề → thanh cuộn: 12 + 12 + 4 = 28px → 4 + 4 = **8px**
- Đáy ô tìm nhanh → mép khung bộ lọc (khối nâng cao đóng): 8 + 10 = 18px → **10px** (bằng lề trên khung)
- Mở Tìm kiếm nâng cao: giữ nguyên 8px giữa hàng tìm nhanh và các ô lọc

### Checkpoint — 2026-12-04
Vừa hoàn thành: sửa 3 file chung (default.scss, V2BaseDataTable, V2BaseSmartFilterPanel), compile sạch
Đang làm dở: —
Bước tiếp theo: user mở /finance/product-export-requests (Ctrl+Shift+R) kiểm khoảng trắng; deploy dev để tester xác nhận
Blocked:

- [x] Commit `ab5170d5a` + merge origin/develop + push develop (hrm-client) — 04/12/2026, user yêu cầu
