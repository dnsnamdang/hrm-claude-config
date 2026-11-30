# Prod: dự án TKT 637 — màn Tạo giải pháp không hiện yêu cầu làm GP đã tiếp nhận — @cuong61n

Không có số Redmine (hỗ trợ qua chat, chị Nguyễn Thị Lệ báo 30/11/2026 15:22).

## Ngày 30/11/2026 (@cuong61n)
- [x] 30/11/2026 — Điều tra: dự án `/assign/prospective-projects/637` có yêu cầu làm GP **id 35 – TPE.YCP.TC.26.0027 "Lên GP nâng câp xưởng GA lên 60JPH"**, trạng thái 3 Đã tiếp nhận. Lịch sử (`request_solution_history`): Nguyễn Văn Thưởng (260) tạo 15:14:59; **Bùi Thị Phương (211) bấm Tiếp nhận 15:17:31** → `receive_id = 211`, PM = Nguyễn Văn Thưởng.
  - Màn Tạo giải pháp (`SolutionForm.vue::loadRequestSolutionOptions`) chỉ liệt kê yêu cầu `status = 3` **và `receive_id` = người đang đăng nhập**; nút "Làm giải pháp" ở danh sách/chi tiết yêu cầu cùng điều kiện. `RequestSolutionService::receive()` gán `receive_id = auth()->id()` (người bấm Tiếp nhận).
  - ⇒ Chỉ chị Phương thấy yêu cầu này; người đang thử (anh Khang — nhiều khả năng Nguyễn Xuân Khang 343, cùng phòng 95 với phòng nhận) và cả PM Thưởng đều không thấy. Không phải lỗi code, đúng thiết kế "người tiếp nhận làm GP". Hệ thống chưa có chức năng chuyển người tiếp nhận.
  - Kiểm bằng: đọc code FE/BE + query DB prod `hrm_erp_gop` (chỉ đọc). Không sửa code / dữ liệu. Chờ phản hồi: để chị Phương tự tạo GP, hay đổi người tiếp nhận sang người làm (sửa dữ liệu prod — phải hỏi trước), hay mở rộng cho PM cũng được tạo (đổi nghiệp vụ).
- [x] 30/11/2026 — Theo user chốt hướng 2: sửa dữ liệu prod (`hrm_erp_gop`) — yêu cầu id 35 đổi người tiếp nhận từ Bùi Thị Phương (211) sang **Nguyễn Xuân Khang (343, 10510018, phòng HN-DATD = phòng nhận yêu cầu; loại Cao Xuân Khang vì ở HN_CSKH)**. Chạy trong transaction, UPDATE có điều kiện `receive_id=211 AND status=3` (1 dòng), thêm 1 dòng `request_solution_history` (Người tiếp nhận cũ → mới, ghi chú hỗ trợ vận hành, `changed_by` NULL). Kiểm lại sau commit: `receive_id = 343`, trạng thái vẫn Đã tiếp nhận, chưa có giải pháp nào gắn yêu cầu. Chờ anh Khang F5 màn Tạo giải pháp xác nhận.
