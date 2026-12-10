# PXK — nút "In dự kiến" ở màn Sửa (10/12/2026)

## Yêu cầu
User báo (ảnh 10.47.50): màn Sửa phiếu xuất kho HRM thiếu action "In dự kiến" như ERP.

## ERP tham chiếu
- Nút: `resources/views/warehouse/warehouse_exports/edit.blade.php` (38-42, JS 150-180) — POST `/{id}/printExpect`, mở cửa sổ "Dự kiến xuất kho".
- BE: `WarehouseExportsController::printExpect` (1358) — canEdit + validate receiver_id/lots/details; `WarehouseExport::printExpectedData` (522) fill mẫu PHIEU_XUAT_KHO bằng dữ liệu ĐANG NHẬP (người nhận, ghi chú, xe, dòng vị trí/lô/SL; bỏ dòng SL 0). Không ghi DB.

## Quyết định
- BE `POST assign/warehouse-exports/{id}/print-expect` → `WarehouseExportController::printExpect`; gate giống route Sửa: người lập (403) + `canEdit` (422). Validate receiver_id required, lots min 1.
- In bằng `WarehouseExportVoucherPrintService::renderExpected($we, $data)` — dùng lại toàn bộ biến mẫu 43 của "In" chi tiết, chỉ thay GHI_CHU, NGUOI_NHAN_HANG, BIEN_SO_XE (theo trips đang chọn), CHI_TIET (dựng từ lots request: mã/tên/PKTC/Model/code đặt hàng, ĐVT xuất, mã vị trí, số lô, SL). Kiện số để trống (chưa lưu).
- FE: nút `secondary` + `ri-printer-line` "In dự kiến" đặt SAU "Gửi xuất kho" (skill button-convention mục 5: Lưu nháp → chính → phụ; ERP đặt trước — skill thắng về trình bày). Bấm → validate như nút Lưu (người nhận + SL dòng) → popup `ReportPrintPreviewModal` (khuôn In của màn chi tiết).
