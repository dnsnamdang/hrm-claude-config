# Rà Phiếu bảo hành so ERP — @cuong61n

## 10/12/2026
- [x] 10/12 Đối chiếu ERP `WrWarrantysController` + `WrServiceContract::searchByFilter/canView/shouldHidePrice` + `wr_warrantys/form.blade.php` với HRM `wr-warranties`.
- [x] 10/12 Sửa lỗi quyền: người có `sale.hop_dong_an_gia.view` bị chặn (danh sách chỉ ra phiếu của mình, chi tiết 403) → theo ERP thấy toàn bộ, ẩn tiền (danh sách/chi tiết/in/xuất). Chặn lộ giá vốn qua API khi không có quyền giá vốn. Ẩn phiếu "Đang tạo" của người khác; lọc Hàng hoá thêm mã + dòng vật tư.
      File: `WrWarrantyService`, `WrWarrantyPrintService`, `WrWarrantyController`, `WrWarrantyResource`, `WrWarrantyListResource`; FE `wr-warranties/index.vue`, `_id/index.vue` (cột, vị trí Ghi chú, Thiết bị tương đương, khối D, Quay lại ?type=all).
      Test API u826 (role tạm ẩn giá): 0 → 3.640 dòng, tiền null; u1084 đủ tiền; u235 giá vốn null; u105 403. Role tạm đã xoá.
- [ ] Còn: Playwright màn ẩn giá (máy quá tải, dừng tới 13:30); FE middleware chặn link khi chỉ có quyền ẩn giá (file dùng chung); `WrServiceContract::canView()` nên sửa gốc; index `wr_service_contract_product_items.wr_service_contract_id`.
