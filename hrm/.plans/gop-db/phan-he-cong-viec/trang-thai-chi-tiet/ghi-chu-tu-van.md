# Trạng thái chi tiết + Mẫu quy trình Nhiệm vụ — ghi chú tư vấn (25–26/11/2026)

Trạng thái: ĐANG TƯ VẤN, chưa thiết kế, chưa code.

## Đã chốt
- Phương án 1: giữ 11 trạng thái gốc (`Task::STATUS`, ~50 file + 126 chỗ lọc status trong Assign phụ thuộc),
  thêm lớp "Trạng thái chi tiết" cấu hình được, mỗi cái thuộc 1 trạng thái gốc, gom thành "Mẫu quy trình"
  (thứ tự bước, bước được chuyển tới, người phụ trách bước, nút chuyển bước, lịch sử theo bước).
- Ghép quy trình dự án phần mềm:
  | Bước | Trạng thái gốc |
  |---|---|
  | Tạo việc | Nháp / Chờ bắt đầu |
  | Chờ duyệt giá (TPE) | Chờ bắt đầu — KHÔNG dùng "Chờ phê duyệt triển khai" (người duyệt là quản lý phòng người làm) |
  | Đang thực hiện → Code xong chờ test → DNS test | Đang thực hiện |
  | TPE test | Hoàn thành - Chờ duyệt (approver_id = người TPE) |
  | Hoàn thành / Từ chối | Hoàn thành / Từ chối kết quả → Làm tiếp về Đang thực hiện |
- Từ chối giá → Huỷ (1a).
- DNS test không đạt → về thẳng Đang thực hiện; số vòng sửa đếm từ lịch sử bước (2a).
- Mẫu quy trình gắn "theo dự án hoặc phòng ban" (3b) — CHƯA rõ gắn vào đâu.

## Còn mở
1. Gắn mẫu vào đâu: (1, khuyến nghị) phòng ban xử lý `handling_department_id` · (2) `project_id` =
   Dự án tiền khả thi (dự án KD, không phải dự án phần mềm) · (3) nhóm làm việc `workspace_id` ·
   (4) phòng ban mặc định + dự án/nhóm đè.
2. Hạn nhiệm vụ có bị tính trong lúc "Chờ duyệt giá" không — chưa kiểm.
3. TPE test nhiều người nhưng `approver_id` chỉ 1 người — chốt ai bấm duyệt.
4. Việc có nhiệm vụ con thì `canEdit()` = false — chuyển bước nên đi qua quyền phụ trách bước, không qua canEdit.

## Việc tiếp theo
Chốt mục 1 → viết design.md + mockup TaskPanel (thanh bước + nút chuyển bước) trong thư mục này.
