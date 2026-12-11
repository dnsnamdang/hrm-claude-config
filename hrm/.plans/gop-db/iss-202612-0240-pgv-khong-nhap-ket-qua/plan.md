# PGV TPE.PGV.2026021113 không nhập được kết quả (ISS-202612-0240) — @cuong61n

Người báo: Nguyễn Thị Thu Huyền (11/12). Phiếu: lắp đặt (type 4) Toyota Mỹ Đình, YC lắp đặt TPE.YCLDBG.2026002135, 2 người thực hiện (Phạm Văn Tuấn, Phạm Khang Hội).

## Phase 1 — Điều tra (11/12)
- [x] 11/12 Kiểm điều kiện hiện nút "Nhập kết quả" (`WrAssignTaskService::canImportResult`) trên DB prod: status=1 (Chờ thực hiện), has_assign_business=1 (PCT đã duyệt), có 2 người thực hiện, chưa có phiếu nhập kết quả → chạy `presentRows` bằng tinker (chỉ đọc) cho NV 388, 1125, 867, 364: cả 4 đều `is_can_import_result=true`. Nút hiện đúng.
- [x] 11/12 Chạy `WrImportResultSourceService::sourceData(21113)` trên prod: không lỗi, trả 1 dòng lắp đặt. Màn Tạo mở được.
- [x] 11/12 "Có chấm công": `wr_assign_task_timesheets` của phiếu = 0 dòng, nhưng 15 phiếu mới nhất cũng 0 dòng → không phải nguyên nhân riêng của phiếu này; FormRequest không bắt buộc timesheet.
- [x] 11/12 Log prod 10–11/12: không có lỗi 500 nào của wr-import-results (422 không vào log).
- [ ] Chưa tìm ra nguyên nhân. Nghi vấn: dòng lắp đặt `is_serial=false` (hàng bắt buộc serial) → khi tick hoàn thành, FormRequest bắt `serials` + từng serial (assemblySerialRules); cần thông báo lỗi thật user thấy để xác nhận.

Trạng thái: đang điều tra, chờ thông báo lỗi/ảnh từ người báo. Chưa sửa code.

## Cập nhật 11/12 — giả thuyết "lúc bấm chưa có nút, giờ mới có"
- [x] 11/12 Tra PCT-15452 (status 3 = đã duyệt) gắn phiếu: tạo + duyệt cùng lúc 10/12 07:52:54 → cờ `has_assign_business=1` đã có từ sáng 10/12, trước lúc báo lỗi (11/12) ~1 ngày. Bản ghi liên kết `assign_business_tasks` (id 21274) bị cập nhật lại 10/12 23:48:12 (có 1 lần sửa/đồng bộ PCT; `syncWrAssignTask` đặt cờ về 0 rồi 1 trong cùng request nên khó có khoảng hở).
- [ ] Chưa xác nhận được giả thuyết (DB không lưu lịch sử cờ). Cần hỏi người báo bấm lúc mấy giờ + thấy gì.
