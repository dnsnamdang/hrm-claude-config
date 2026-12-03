# Danh sách hàng hoá công ty — thêm cột Tồn bán được, SL KM có thể xuất, SL có thể lắp ráp, giá bán

Yêu cầu 30/11/2026: bổ sung các cột đã làm ở popup Xây dựng catalog (`.plans/catalog-popup-cot-ton-gia/`) vào bảng danh sách chính
màn `/master-data/products/company`.

## Quyết định
- Chỉ màn **Dữ liệu hàng hoá công ty** (SCREEN_COMPANY); các màn khác (kho dữ liệu, nhập thông tin, đang KD, tạm, khoá) không trả cột.
- Nguồn số dùng lại `ProductCatalogService::extraColumns($ids)` (theo `CurrentCompany`), nạp GỘP cho cả trang.
- Hiện mặc định: Tồn bán được, SL KM có thể xuất, SL có thể lắp ráp, Giá bán lẻ. 5 cột giá còn lại bật qua Cấu hình cột.
- Giá ≤ `NO_PRICE_MAX` / không có ⇒ "Chưa có giá" (xám).
- **File Excel KHÔNG xuất cột giá** — giữ quyết định Q4 đợt 2-E (test `ProductExportApiTest::khong_co_truong_gia_nao_trong_output`).
  Excel chỉ thêm 3 cột số lượng.

## Tasks
- [x] BE: `ProductCatalogService::flatExtraRow()` + `PRICE_TYPE_IDS`; controller `listOf` gắn `extra_columns` cho SCREEN_COMPANY; `ProductListResource` merge
- [x] BE Excel: `ExportColumnRegistry` products_company + `ProductExportService` (3 cột qty, numeric)
- [x] BE test `ProductCompanyListExtraColumnsTest` 3/3 pass
- [x] FE: `utils/product-list-screens.js` (cột + defaultColumns, lọc giá khỏi export), `ProductListPage.vue` slot qty/giá
- [x] Playwright `/master-data/products/company`

### Checkpoint — 2026-11-30 (xong, chưa commit)
- Playwright: header có đủ 4 cột mới sau Catalog kinh doanh; số khớp (CH-251314-2 tồn bán được 5, giá lẻ "Chưa có giá";
  ETGN-EG-PK1740 giá lẻ 2,100,000; LNBA-CUT-60 tồn 5, giá 7,500,000). Console chỉ lỗi socket :8891 + 500 `timesheet/notifications/mute` (không liên quan).
- Lỗi có từ trước (không do thay đổi này): `ProductExportApiTest::khong_co_truong_gia_nao_trong_output` fail vì `price_coefficients_text`.
Bước tiếp theo: chờ user bảo commit / đẩy gop_db.

### Checkpoint — 2026-11-30 (đã push)
- develop: hrm-api `9d3ca7540`, hrm-client `9d5aaf9ef`.
- gop_db (cherry-pick không xung đột): hrm-api `1d5aca251`, hrm-client `ec54b3638`.
Chưa kiểm: bật 5 cột giá ẩn + popup Xuất Excel trên trình duyệt (phiên login hết hạn giữa chừng); chưa chạy test trên nhánh gop_db.

## Đợt 2 — 01/12/2026: mở rộng ra Kho dữ liệu, Nhập thông tin, Đang kinh doanh, Đang khoá
User chốt (ảnh menu Hàng hoá, vật tư): thêm vào cả 4 màn danh sách; **Hàng tạm không thêm**; **Cập nhật nhanh hàng hoá để sau** (màn lưới sửa riêng).
- [x] BE: `ProductCatalogService::STOCK_PRICE_SCREENS` (warehouse/company/entering/trading/locked) — controller `listOf` + `ProductExportService::lookups` dùng chung
- [x] BE Excel: registry `products_warehouse|entering|trading|locked` thêm 3 cột SL sau `min_stock_qty` (giá vẫn không xuất)
- [x] FE: `STOCK_PRICE_COLUMNS` + `STOCK_PRICE_DEFAULT_COLUMNS` (3 SL + Giá bán lẻ) cho 4 màn; cấu hình cột đã lưu tự chèn cột mới (mergedColumns)
- [x] Test `ProductCompanyListExtraColumnsTest` 5/5 (thêm kho dữ liệu, đang KD, hàng tạm không có); `ProductExportApiTest` 8/9 (1 fail có từ trước)
- [x] Playwright 4 màn (01/12): Kho dữ liệu / Đang KD / Đang khoá có 4 cột mặc định, header = body, số khớp màn công ty
  (CH-251314-2 tồn 5 + "Chưa có giá"; ETGN-EG-PK1740 2,100,000; KOWA-KLK-51-106-39 lắp ráp 66). Hàng tạm KHÔNG có cột (đúng).
  Nhập thông tin: API 200 nhưng DB local cty 1 rỗng ⇒ chỉ thấy header, chưa thấy số. Lỗi console chỉ socket + 500 notifications/chat (không liên quan).

### Checkpoint — 2026-12-01
Đã push: develop hrm-api `4fc9b1e78`, hrm-client `b5ca8c809`; gop_db (cherry-pick không xung đột) hrm-api `3bbb29328`, hrm-client `6c1994e84`.
Còn lại: màn Cập nhật nhanh hàng hoá (để sau); chưa chạy test / mở màn trên nhánh gop_db.
(wrap up 01/12 18:00: không thêm việc mới ngoài checkpoint trên — Blocked: không.)

## Đợt 3 — 03/12/2026: số từng công ty + sắp xếp
- [x] Ô Tồn bán được / SL KM hiện số từng công ty; 3 cột SL cho sắp xếp (theo tổng mọi công ty)

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: ✓push develop hrm-api `d66b1c995`, hrm-client `0d883be28`; gop_db hrm-api `f5fec42a2`, hrm-client `9c7ac0f1e`.
Đang làm dở: không.
Bước tiếp theo: sắp xếp theo 3 cột SL chậm ~2,5–2,9s (cân nhắc tối ưu); Excel chưa tách theo công ty; màn Cập nhật nhanh hàng hoá (để sau).
Blocked: không.
