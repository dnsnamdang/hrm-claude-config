# Rà Danh mục ghi chú kiểm tra bảo dưỡng so ERP — @cuong61n

## 10/12/2026
- [x] 10/12 Đối chiếu ERP `Sale\NoteMaintenanceController` + request + blade với HRM `note-maintenances`; xác nhận bản in checklist báo giá dịch vụ in chú giải giống ERP.
- [x] 10/12 Sửa: import cho Mô tả 500 ký tự nhưng cột 255 → MySQL cắt ngầm; hạ về 255 (`NoteMaintenanceService.php:373-375`). Ký hiệu viết hoa bằng `mb_strtoupper` (chữ có dấu). Test API: import 300 ký tự → báo lỗi dòng; `tmpđo2` → `TMPĐO2`. Dữ liệu test + role tạm đã xoá.
- [ ] Chờ user quyết: cột/ô lọc khác ERP, câu lỗi trùng, quyền chặt hơn ERP, chặn xoá khi đang dùng, viết hoa lúc gõ.
