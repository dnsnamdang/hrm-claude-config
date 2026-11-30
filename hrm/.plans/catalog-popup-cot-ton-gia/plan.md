# Popup "Xây dựng catalog kinh doanh" — thêm cột Tồn bán được, SL KM có thể xuất, SL có thể lắp ráp, giá bán

Yêu cầu 30/11/2026 (ảnh chụp màn Dữ liệu hàng hoá công ty → popup Xây dựng catalog kinh doanh, bảng "Hàng trong tiểu mục").

## Quyết định đã chốt (user 30/11)
- Chỉ thêm vào bảng trong popup catalog (cả 2 tab Hàng trong tiểu mục / Thêm hàng vào tiểu mục), KHÔNG đụng danh sách chính.
- Giá: mỗi bảng giá 1 cột (6 loại, thứ tự `utils/productPriceModel.js` PRICE_TYPES). Cột Giá bán lẻ hiện mặc định,
  5 cột còn lại ẩn — bật qua "Cấu hình cột" (thêm `columnCustomizationMixin` vào popup, screen key `product_catalog_builder`).
- Tồn bán được + SL KM có thể xuất tính theo CÔNG TY ĐANG THAO TÁC (1 số).

## Nguồn số (dùng lại, không viết công thức mới)
- Tồn bán được: `SellableStockReader::forProducts($ids, $companyId)` — cùng số với cột "Tồn bán được" popup chọn hàng/form bán hàng (port ERP `stockCompanies`, giữ số âm).
- SL KM có thể xuất: `SellableStockReader::promoByCompanyForProducts($ids, $companyId)` lấy phần của công ty đang thao tác.
- SL có thể lắp ráp: `ProductStockExtraReader::joinQty($ids)` (như cột "Có thể LR" popup báo giá).
- Giá: thêm `ProductPriceReader::basePricesByType($ids, $companyId)` — giá ĐVT cơ bản mọi loại giá của công ty, 1 query.
  Giá ≤ `OwnerPriceFloor::NO_PRICE_MAX` / không có dòng ⇒ "Chưa có giá" (như picker).
- Quyền: route popup đã gate "Xây dựng catalog kinh doanh"; giá bán không có mã quyền riêng (picker cũng không gate giá bán,
  chỉ gate giá vốn) ⇒ không thêm gate. KHÔNG trả giá vốn.

## Tasks
- [x] BE: `ProductPriceReader::basePricesByType()` + `ProductCatalogService::extraColumns($ids)` + controller gắn `sellable_qty`, `promo_qty`, `join_qty`, `prices{type_id: price|null}`
- [x] BE test: thêm case vào `ProductCatalogPopupFiltersTest` (giá theo loại + công ty, tồn bán được/KM theo công ty đang thao tác)
- [x] FE: popup render cột theo cấu hình (`columnCustomizationMixin`), nút Cấu hình cột, 3 cột SL + 6 cột giá
- [x] Kiểm Playwright `/master-data/products/company` → popup catalog

### Checkpoint — 2026-11-30 (xong, chưa commit)
Vừa hoàn thành:
- BE: `ProductPriceReader::basePricesByType` (hàm mới) + `ProductCatalogService::extraColumns` + controller gắn cột. Test `ProductCatalogPopupFiltersTest` 4/4 pass (33 assertions).
- FE `components/product/catalog/ProductCatalogBuilderModal.vue`: bảng render theo `tableColumns` (columnCustomizationMixin, key `product_catalog_builder`),
  nút Cấu hình cột cạnh "Làm mới" (cách 12px), 3 cột SL + 6 cột giá (chỉ Giá bán lẻ hiện mặc định); check/STT/Mã/Tên `locked`.
- Playwright (tiểu mục tạm ZZTEST trên DB local, đã xoá): đủ cột; bật 3 cột giá ⇒ header 20 = body 20; số khớp DB
  (CH-251314-2 giá 1 ⇒ "Chưa có giá", tồn bán được 5; LNBA-CUT-60 giá TMĐT 0 ⇒ "Chưa có giá"); bấm ô Mã vẫn tick dòng; không lỗi Vue.
Đang làm dở: —
Bước tiếp theo: chờ user bảo commit
Blocked:

### Checkpoint — 2026-11-30 (wrap up cuối ngày)
Vừa hoàn thành: commit + push develop — hrm-api `ed7d8dfa3` (4 file gồm test), hrm-client `67602b4cc`. User bảo đưa lên gop_db (16:40) → cherry-pick không xung đột: hrm-api gop_db `e8d059f81`, hrm-client gop_db `07f99002a` (đã push; kiểm class/hàm/file FE có sẵn trên gop_db + `php -l`).
Đang làm dở: —
Bước tiếp theo: chưa chạy test / mở màn trên nhánh gop_db; chưa thử kéo đổi thứ tự cột.
Blocked:
