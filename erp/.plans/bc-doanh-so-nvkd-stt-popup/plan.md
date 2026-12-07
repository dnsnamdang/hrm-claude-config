# BC doanh số theo NVKD — popup chi tiết STT sai (07/12/2026)

Phản hồi: popup "DSTC HĐ Quyết Toán" của Nguyễn Hồng Hiệp (từ 01/01/2026) hiện STT tới 485, xuất Excel chỉ 165 dòng.

## Điều tra
- [x] Dữ liệu ĐÚNG = 165: popup và Excel dùng chung `BySalesStaffService::getSettlementContract`; prod (SELECT) đếm HĐ hãng 165 phiếu QT, HĐ DV 0.
- [x] Gốc: STT trong popup hard-code `(page-1) * 30` trong khi `$scope.per_page = 10` → trang 17 hiện 481–485 thay vì 161–165. Popup thực chỉ có 17 trang × 10 = 165 dòng.

## Sửa
- [x] STT dùng `per_page` ở 4 popup: `modal_total_{product_before_vat,commission_sale,commission_sale_settlement,actual_revenue}.blade.php`.
- [x] Xuất Excel/In chi tiết: đổi `{...params,...objects}` → `{...objects,...params}` (`by_sales_staff.blade.php`) để ngày yyyy-mm-dd thắng, giống popup.
- [x] 07/12 push: develop_02 `2f0cc513fd`, gop_db `16fe8a1dbc` (cherry-pick không conflict). Chỉ Blade/JS, không migrate.
- [ ] Kiểm lại popup + Excel NV Nguyễn Hồng Hiệp sau deploy.

## Ghi nhận (ĐÃ SỬA ở trên)
- Nút Xuất Excel/In chi tiết gộp `{...params, ...$scope.contract}` → `date_from/date_to` dạng dd/mm/yyyy ghi đè; nhánh HĐ DV (WR) trong `getSettlementContract` không đổi định dạng ngày → nếu NV có QT HĐ DV thì Excel sẽ thiếu dòng HĐ DV so với popup.

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: sửa STT 4 popup + định dạng ngày khi Xuất Excel/In; ✓push develop_02 `2f0cc513fd`, gop_db `16fe8a1dbc`.
Đang làm dở: không. Chưa mở màn thử.
Bước tiếp theo: sau deploy kiểm NV Nguyễn Hồng Hiệp: STT cuối = 165, khớp Excel.
Blocked:
