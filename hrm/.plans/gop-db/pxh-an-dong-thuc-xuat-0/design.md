# PXH: ẩn dòng có SL thực xuất = 0

Phụ trách: @nguyentrancu97 · Nhánh `gop_db` · 08/12/2026

- **Yêu cầu:** dòng có SL thực xuất trên phiếu xuất kho (PXK) = 0 thì không hiển thị ở phiếu xuất hàng (PXH).
- **Nguyên nhân:** `ProductExportController::warehouseExportFormData` trả mọi dòng `warehouse_export_lots`, kể cả `qty = 0`.
  Lúc lưu HRM đã bỏ dòng SL 0, nhưng phiếu lập từ ERP có lưu các dòng này.
- **Cách làm (chỉ BE, `ProductExportController`):** lọc `qty > 0` ở form lập, form sửa, chi tiết và bản in; áp cho cả bảng hàng lẫn tab nhóm.

## Quyết định đã chốt
- Tab nhóm chỉ lọc khi hiển thị; `syncTabs` vẫn chép đủ dòng như ERP. Nhóm không còn dòng nào vẫn giữ tab ("Không có hàng").
- Không đổi luồng xuất thẳng (không qua PXK), không sửa dữ liệu cũ.
