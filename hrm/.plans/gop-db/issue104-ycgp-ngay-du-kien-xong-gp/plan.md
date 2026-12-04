# YCGP – Tiếp nhận: "Ngày dự kiến xong GP" chọn từ hôm nay, không chặn theo ngày sale gửi (HRM issue #104 · ISS-202612-0002) — @cuong61n

Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=104 (Nguyễn Thị Lệ báo 01/12, hạn 03/12). Nhánh `gop_db` (worktree gop_db-api / gop_db-client).

## Phase 1 — Sửa
- [x] 04/12 Điều tra: popup Tiếp nhận (`components/assign-components/RequestSolutionReceiveModal.vue`, dùng ở màn Chờ duyệt + Chi tiết YCGP) chặn ô "Ngày dự kiến xong GP (v1)" KHÔNG được sau "Ngày KH cần giải pháp" sale nhập (`disableAfterCustomerNeedDate`), lại cho chọn ngày quá khứ. BE `RequestSolutionReceiveRequest` chỉ `required|date`. App TPE_APP không có màn này (grep `close_solution_date` rỗng).
- [x] 04/12 FE: thay bằng `disableBeforeToday` — khoá ngày trước hôm nay, bỏ trần theo ngày KH cần.
- [x] 04/12 BE: rule `close_solution_date` thêm `after_or_equal:today` (message lấy từ lang file). Kiểm bằng validator: 03/12 → "Không hợp lệ", 04/12 và 10/01/2027 → OK; `php -l` sạch.
- [x] 04/12 Test UI local (client gop_db :3002 → API gop_db :8003, DB local_hrm_erp, TK namdangit), phiếu YCGP 1270 (Ngày KH cần GP 21/12):
  - Lịch popup Tiếp nhận: 30/11–03/12 bị khoá, 04/12 (hôm nay) → 10/01/2027 mở, kể cả sau 21/12 — đạt.
  - Chọn 28/12 (trước đây bị chặn) + PM Nguyễn Thị Cần → Xác nhận tiếp nhận: DB status 3, close_solution_date 2026-12-28 — đạt.
  - Gọi API thẳng: ngày 03/12 → 422 "Không hợp lệ"; rỗng → 422 "Bắt buộc phải nhập" — đạt.
  - Console: chỉ cảnh báo Vue có sẵn (RequestSolutionForm thiếu receiveDeptOptions/employees, sửa prop khi đóng modal), không phát sinh từ thay đổi này.
- [x] 04/12 User bảo đẩy prod: commit 2 file, rebase lên origin/gop_db, push `gop_db` (api 60b311e287, client c133318b7), deploy PROD bằng `~/build_tpe.sh` (cùng đợt với #127).
