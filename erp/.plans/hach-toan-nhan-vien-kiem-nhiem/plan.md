# Plan — Hạch toán NV kiêm nhiệm khác công ty

**STATUS: PENDING (07/12/2026)** — chờ anh Cường xong HRM issue #166 (thêm công ty cho phòng ban/chức vụ kiêm nhiệm). User chốt tạm dừng.

- [x] Khảo sát hiện trạng (design.md)
- [ ] Khi #166 merge: xem schema mới (cột company ở bảng kiêm nhiệm?), rồi hỏi user 4 điểm:
  1. Phạm vi phiếu (thu/chi/UNC/đề nghị/điều chỉnh CN/PKT bổ sung/quyết toán…; ERP hay HRM Finance)
  2. Nhiều phòng kiêm nhiệm cùng cty → cho chọn hay lấy phòng đầu
  3. NV không có phòng ở cty hạch toán → giữ phòng gốc hay chặn
  4. Chứng từ cũ → chỉ áp phiếu mới hay sửa dữ liệu
- [ ] Hướng đề xuất: hàm dùng chung "phòng ban NV tại cty X" + sửa `AccountDetail::boot()` (hàm dùng chung — phải hỏi trước) + hiện ô Phòng ban trên form phiếu

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: khảo sát hiện trạng (design.md), chưa code.
Đang làm dở: không.
Bước tiếp theo: khi issue #166 merge, xem schema mới rồi hỏi user 4 điểm ở trên.
Blocked: chờ HRM issue #166 (anh Cường).
