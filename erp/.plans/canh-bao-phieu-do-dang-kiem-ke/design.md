# Cảnh báo phiếu xuất nhập dở dang khi lập phiếu kiểm kê (07/12/2026) — ĐÃ CHỐT 07/12 (xem cuối file)

Yêu cầu: khi tạo phiếu kiểm kê vị trí / hàng hóa → cảnh báo phiếu nhập kho, xuất kho, nhập hàng, xuất hàng, điều chuyển vị trí, điều chuyển kho còn dở dang. Bảng (có xuất Excel), lọc người tạo / loại phiếu / trạng thái. Cột: STT, Số phiếu (link + check quyền xem), Loại phiếu, Người tạo (quy tắc chung), Trạng thái.

## Hiện trạng (code mới nhất 07/12)
- ERP `SelfInventory::checkPending` (phiếu kiểm kê) trả bool, controller `list()` → KHÔNG BAO GIỜ chặn.
- ERP `SelfInventoryRequest::checkPending` (kế hoạch) có chặn khi status Đang kiểm, nhưng chỉ xét hàng CUỐI, trả chuỗi.
- ERP `PositionInventory::checkPending` có hàm nhưng không ai gọi.
- Cả 3 chỉ xét PNK/PXK (+ PNH/PXH kèm); không xét điều chuyển vị trí / điều chuyển kho; điều kiện `status NOT IN (1,6)` coi cả phiếu Đã hủy / Đã xuất lại là dở dang.
- HRM develop: kế hoạch có `pendingVouchers` (chỉ mã phiếu); phiếu kiểm kê cố ý không kiểm (chốt 20/10).

## Đề xuất ban đầu (trạng thái dở dang chính thức: bảng trong plan.md)
- Điều kiện vướng: phiếu có hàng thuộc phiếu kiểm kê, tại kho được kiểm, đang ở trạng thái dở dang (bảng dưới). Xét MỌI hàng.
- Trạng thái dở dang:
  | Loại | Bảng | Dở dang |
  |---|---|---|
  | Phiếu nhập kho | warehouse_imports | 2 Chờ duyệt, 3 Đang tạo, 4 Không duyệt (chưa xuất lại), 7 Đang hạch toán |
  | Phiếu xuất kho | warehouse_exports | chưa hoàn thành / chưa hủy (chốt theo hằng số khi làm) |
  | Nhập hàng (PNH) | product_imports | 3 Đang tạo |
  | Xuất hàng (PXH) | product_exports | chưa hoàn thành |
  | Điều chuyển vị trí | position_transfers | 3 Đang tạo |
  | Điều chuyển kho | warehouse_transfers | 2 Chờ duyệt, 3 Đang tạo |
- Thời điểm: nút "Kiểm tra phiếu dở dang" trên form + tự kiểm khi bấm lưu sang Đang kiểm. Lưu nháp không kiểm.
- Chặn hay cảnh báo: đề xuất CHẶN chuyển Đang kiểm khi còn phiếu dở dang (popup bảng), lưu nháp vẫn cho.
- Bảng: STT · Số phiếu (link nếu có quyền xem, không quyền → chữ thường) · Loại phiếu · Hàng hóa vướng (thêm) · Người tạo `Tên - Mã phòng - Mã NV` · Trạng thái. Lọc 3 ô trong popup (lọc trên kết quả), nút Xuất Excel.
- Kỹ thuật: 1 service dùng chung `PendingWarehouseDocumentService` + 1 endpoint + 1 partial popup dùng cho 3 màn; thay 3 bản `checkPending` (hàm dùng chung → cần user đồng ý).

## Quyết định đã chốt (07/12/2026)
- CHẶN chuyển sang Đang kiểm khi còn phiếu dở dang (popup bảng); lưu nháp không kiểm.
- Làm cả ERP và HRM.
- Được thay 3 hàm `checkPending` dùng chung bằng service mới.
