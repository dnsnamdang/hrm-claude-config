# Check: Import hàng hóa — 1 dòng lỗi thì cả file dừng, không import dòng nào? — @khoipv

Màn: Danh mục → Hàng hóa (`pages/category/product/index.vue`) → nút Import Excel
FE: `components/modal/import-excel-modal-product.vue` · BE: `OtherIncomeController::importExcel` (type `product`) → `Modules/Payroll/ExcelImports/ProductImport.php` (`ProductImportV2` không được gọi)

## Task
- [x] Đọc luồng BE `ProductImport::collection()` → `validateAllSheets()` → `importProductData()`
- [x] Đọc luồng FE preview → import thật
- [x] Kết luận

## Kết luận (08/12/2026)
**Đúng — có 1 dòng lỗi là cả file không import dòng nào.**
- `collection()`: `validateAllSheets()` kiểm tra hết các dòng, chỉ cần 1 dòng lỗi → `$allValid = false` → không gọi `importProductData()`.
- Kiểm tra "hàng đã tồn tại" nằm trong `importProductData()` → file có lỗi thì cũng không hiện popup xác nhận cập nhật hàng đã có.
- Luồng thực tế khi có lỗi: preview trả `new = 0, existing = 0` → controller báo `can_import` ("Tất cả 0 hàng hóa đều là mới") → FE tự gọi import thật → lại không import gì → toast **"Import thành công!"**, khung kết quả: Đã import 0, Hàng hóa mới 0, Đã bỏ qua = số dòng lỗi + bảng lỗi.
- Thông báo gây hiểu lầm:
  - Toast "Import thành công!" dù 0 dòng được lưu.
  - Lỗi trùng trong file ghi "Dòng này sẽ bị bỏ qua." — thực ra chặn cả file.
  - Tiêu đề bảng lỗi ở khung preview "sẽ không được import" (khung này chỉ hiện khi có hàng tồn tại, mà có lỗi thì không tới được).

## Quyết định (08/12/2026)
User gửi ảnh file "Nhập_Dụng cụ nhiều lần RUMEX - 08.12.2026.xlsx": 7 dòng lỗi "Mã hàng hóa đã tồn tại với cùng hãng, nước sản xuất và cùng loại hàng" (trùng mã + hãng/nước SX + loại hàng nhưng khác tên → không khớp "hàng đã tồn tại") → cả file 0 bản ghi.
Chốt: **dòng lỗi bỏ qua, dòng đúng vẫn import**; file có lỗi hoặc có hàng đã tồn tại → luôn hiện popup xem trước (số mới / đã tồn tại / lỗi + bảng) với nút [Import hàng mới + cập nhật hàng đã có] (chỉ khi có hàng đã tồn tại), [Chỉ import hàng mới], [Hủy]. File sạch toàn hàng mới → import luôn như cũ.

## Task — Phase 2: Bỏ qua dòng lỗi + chọn "Chỉ import hàng mới"
### BE
- [x] `ProductImport::collection()` — không chặn cả file: ghi lại các dòng lỗi, `importProductData()` chỉ chạy dòng hợp lệ (cả preview lẫn import thật)
- [x] `ProductImport` — lỗi trùng mã ghi kèm tên / mã nội bộ của hàng đang có để user đối chiếu
- [x] `ProductImport::importProductData()` — reset `$internal_code` mỗi dòng (đang dùng lại mã nội bộ của dòng trước khi dòng sau không sinh được mã)
- [x] `OtherIncomeController::importExcel` (type `product`) — preview: có hàng tồn tại HOẶC có dòng lỗi → `require_confirmation`; thông báo nêu đủ số mới / tồn tại / lỗi; import thật: thông báo theo số dòng đã lưu
### FE `components/modal/import-excel-modal-product.vue`
- [x] Popup xem trước: nút "Import hàng mới + cập nhật hàng đã có" chỉ hiện khi có hàng tồn tại; "Chỉ import hàng mới" khoá khi 0 hàng mới; không có dòng hợp lệ → báo, không cho import
- [x] Kết quả: 0 bản ghi → toast cảnh báo thay vì "Import thành công!"
### Kiểm tra
- [x] Bổ sung: `$checkedProductCodes` lưu kết quả theo mã (trước chỉ đánh dấu "đã kiểm" → dòng thứ 2 cùng mã lọt qua khi dòng lỗi không còn chặn cả file); 2 dòng HÀNG MỚI cùng mã + hãng/nước SX + loại hàng trong file → dòng sau báo "Mã hàng hóa trùng với dòng X trong file"
- [x] `php -l` + chạy thử import (preview / chỉ hàng mới / cập nhật) bằng file có dòng lỗi trên local, rollback

Kết quả test local (script scratchpad `test_product_import.php`, file 7 dòng, rollback, không sót dữ liệu):
- preview: new 2, existing 1, 4 dòng lỗi (2 dòng trùng mã DB, 1 thiếu Tên thương mại, 1 trùng mã trong file)
- chỉ hàng mới: lưu 2 hàng mới, bỏ qua 5 (4 lỗi + 1 đã tồn tại)
- mới + cập nhật: lưu 3 (2 mới + cập nhật 1), bỏ qua 4 dòng lỗi
- FE: compile template + parse script OK

## Task — Phase 3: Test trình duyệt (user yêu cầu 08/12/2026)
- [x] `e2e/scripts/product-import-fixture.php` (make: tạo 2 file xlsx thử · clean: xoá hẳn hàng hóa test ZZE2E…)
- [x] `e2e/tests/category/import-hang-hoa.spec.js` — 2 kịch bản, chạy `--headed` SLOW_MO 400: **đạt 2/2**
  - File lẫn lỗi: popup 2 mới / 1 tồn tại / 4 lỗi, có cả 2 nút → "Chỉ import hàng mới (2)" → lưu 2, bỏ qua 5, toast "Import thành công 2 hàng hóa!"
  - File toàn lỗi: "Không có hàng hóa hợp lệ để import", nút "Chỉ import hàng mới (0)" khoá, không có nút cập nhật
  - Dọn xong: 0 hàng ZZE2E còn lại, hàng thật #1 không bị sửa. Ảnh: `e2e/screenshots/import-hang-hoa/`

### Checkpoint — 08/12/2026
Vừa hoàn thành: Phase 2 — dòng lỗi bỏ qua, dòng hợp lệ vẫn import; popup xem trước có [Import hàng mới + cập nhật hàng đã có] / [Chỉ import hàng mới (n)] / [Hủy]; toast theo số bản ghi đã lưu
Đang làm dở:
Bước tiếp theo: (E2E local đạt) user thử thêm với file "Nhập_Dụng cụ nhiều lần RUMEX - 08.12.2026.xlsx" → user tự commit (API: `ProductImport.php`, `OtherIncomeController.php`; Client: `components/modal/import-excel-modal-product.vue`), deploy API + client cùng lúc (không migration)
Blocked:

- [x] Push `master` (user yêu cầu 08/12/2026): API `97d2868b`, Client `cac16e63`. Còn: deploy API + client cùng lúc (không migration), thử file RUMEX thật.
