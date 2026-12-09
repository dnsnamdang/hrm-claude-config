# HĐ — In biên bản giao nhận - bàn giao từ màn danh sách (giống ERP)

Ngày: 09/12/2026 · @nguyentrancu97 · nhánh gop_db

## Bối cảnh
Màn `/assign/contracts` có mục menu "In biên bản nghiệm thu" chỉ là nút giữ chỗ (toast "Tính năng chưa phát triển",
chỉ hiện khi HĐ đã có ngày hiệu lực). Bản in biên bản đã có sẵn trong popup "In hợp đồng" (mode `handover`,
`ContractPrintService::handoverVariables`) — đã chạy thử 2 HĐ HRM mới × 8 mẫu trên local: đủ biến, không lỗi.
User báo "In biên bản nghiệm thu chưa được" → muốn làm GIỐNG ERP.

## ERP đang làm (FirmContractDatatable + partial selectEmployeeForPrintAcceptanceReport)
- Mục đầu menu ⚙ "In biên bản giao nhận - bàn giao", hiện MỌI trạng thái, kể cả HĐ ẩn giá.
- Popup riêng "Chọn đại diện bên giao": Mẫu biên bản*, Nhân viên đại diện (không bắt buộc), Đại diện người nhận*,
  Chức vụ*, Số điện thoại*, ô tick "In hãng sản xuất" (#11845). Popup "In hợp đồng" của ERP KHÔNG có biên bản.
- Danh sách nhân viên ERP gọi `warehouseExport.getEmployeesInstallPlan` với **id HĐ** nhưng hàm tìm `WarehouseExport::find(id)`
  ⇒ lấy nhầm phiếu xuất trùng số id (lỗi ERP). Không bê lỗi này sang.

## Quyết định đã chốt (user 09/12)
- HĐ nguyên tắc / PLBS HĐNT / ĐHNT: GIỮ NGUYÊN như HRM (không có biên bản) — ngoài phạm vi.
- Màn chi tiết HĐ: GIỮ NGUYÊN (không thêm nút, popup In của chi tiết không đổi).
- Ngoài ra bám ERP.

## Thiết kế
- Menu dòng HĐ bán/PLBS ở `/assign/contracts`: đổi "In biên bản nghiệm thu" → "In biên bản giao nhận - bàn giao",
  hiện khi dòng có biên bản (không phải PLG, không phải nhóm nguyên tắc), mọi trạng thái, kể cả ẩn giá.
- Bấm → `ContractPrintModal.open(item, { only: 'handover' })`: tiêu đề "In biên bản giao nhận - bàn giao", ẩn ô "Chế độ in",
  ô Người nhận / Chức vụ / Điện thoại bắt buộc (vee-validate + `data-vv-as`), thêm `V2BaseCheckbox` "In hãng sản xuất".
  Nhân viên đại diện: toàn bộ nhân viên như hiện tại (lý do ở trên).
- Nút "In hợp đồng" ở màn danh sách mở `open(item, { exclude: ['handover'] })` (giống ERP: popup In HĐ không có biên bản);
  HĐ ẩn giá ⇒ không còn chế độ nào ⇒ ẩn nút In ở danh sách (ERP cũng ẩn "In hợp đồng & phụ lục").
  Màn chi tiết, Chờ duyệt, Phụ lục gọi `open(item)` như cũ ⇒ không đổi.
- BE `print-data` mode handover nhận `print_manufacture=1` → thêm dòng "Hãng sản xuất: …" dưới tên hàng trong bảng biên bản
  (hãng tra `products.manufacture_id` theo `erp_product_id`, 1 query — copy `HandoverProductRecordPrintService::manufactureNames`).
  Mode khác bỏ qua tham số.

## Approaches đã cân nhắc
1. (Chọn) Dùng lại `ContractPrintModal` với tuỳ chọn `only/exclude` — ít code, phần dựng bản in đã kiểm.
2. Tách component popup biên bản mới — trùng code phần biên bản, không cần.
