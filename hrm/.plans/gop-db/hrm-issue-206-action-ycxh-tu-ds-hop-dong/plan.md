# Đủ action yêu cầu xuất hàng từ danh sách hợp đồng (issue HRM #206 · ISS-202612-0104) — @cuong61n

Nguồn: issue 206 trên hrm.eteksofts.com (`/assign/issues?open_issue=206`), người giao: Nguyễn Thị Thu Huyền (tin nhắn 11:19 08/12), hạn 17:30 08/12, ưu tiên critical.
Yêu cầu: từ màn danh sách HĐ có đủ action lập yêu cầu xuất hàng cho mọi loại HĐ — YCXH loại bán hàng (HĐ bán), bán SC-BH (HĐDV), xuất bán hàng mượn… Hiện chỉ có "Yêu cầu xuất hàng" (bán hàng).

## Phase 1 — Khảo sát (08/12)
- [x] 08/12 Đọc issue trên DB prod `hrm_erp_gop.issues` id 206: trạng thái `assigned`, không comment/đính kèm.
- [x] 08/12 Đối chiếu ERP (`ContractDatatable`, `FirmContractDatatable`, `ServiceContractController`): dòng HĐ có YC xuất hàng · YC xuất bán hàng mượn · YC xuất giữ (+ HĐ hãng có YC xuất hàng KM).
- [x] 08/12 Hiện trạng HRM gop_db: `/assign/contracts` chỉ có "Yêu cầu xuất hàng" (loại 21, cờ `is_can_create_export_request`); màn HĐ SC-BH `/customer-care/wr-service-contracts` KHÔNG có action xuất nào dù YCXH đã hỗ trợ loại 16/17; màn "YC xuất bán hàng mượn" BE đã nhận HĐ HRM (`BorrowSellRequest::CONTRACT_HRM`) nhưng màn Tạo chưa nhận tham số nạp sẵn HĐ; YC xuất giữ (prepick) chưa nhận nguồn HĐ HRM.
- [ ] Chốt phạm vi với người giao (loại nào, màn nào) rồi lên task BE/FE.
- [x] 08/12 Đánh giá "làm đủ như ERP": YC xuất bán hàng mượn + HĐ SC-BH (loại 16/17) làm được trong ngày (BE đã có nguồn, chỉ thiếu lối vào + nạp sẵn HĐ). YC xuất giữ: `ProductPrepickRequest` chỉ khai 4 nguồn HĐ ERP (contracts / wr_service_contracts / project_contracts / firm_contracts), thêm HĐ HRM = loại nguồn mới ở BE (chọn HĐ, nạp dòng hàng, ~18 chỗ dùng CONTRACT_TYPE_*, 7 service prepick) + rủi ro ERP đọc chung bảng gặp `contractable_type` lạ. Tồn giữ (`hold_details`) theo NV + KH nên YCXH loại 21 trừ giữ không phụ thuộc nguồn HĐ. HRM chưa có màn DS HĐ hãng ⇒ không có chỗ gắn action HĐ hãng.
