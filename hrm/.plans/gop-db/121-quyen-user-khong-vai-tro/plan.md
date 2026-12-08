# Plan — #121 User không vai trò được thao tác những màn nào (@khoipv)

## Phase 1 — Điều tra
- [x] Đọc task #121 trên prod (API `/api/v1/assign/issues/121`)
- [x] Lớp 1 (menu FE): chạy logic lọc menu với bộ quyền rỗng → 589 màn HRM có link, 235 ẩn, 354 hiện (+ ~160 mục xám ERP)
- [x] Lớp 2 (BE): rà route + controller từng màn còn hiện (chia subagent theo phân hệ)
- [x] Xuất Excel `quyen-user-khong-vai-tro.xlsx` (Tóm tắt / Chi tiết từng màn / Dùng được — đã bỏ sheet "Cần chú ý (lỗ hổng)" theo user 07/12)
- [ ] Gửi user duyệt nội dung bình luận + file trước khi đăng lên task #121 (ghi prod → hỏi trước)

### Checkpoint — 2026-12-07
Vừa hoàn thành: rà 2 lớp + xuất `quyen-user-khong-vai-tro.xlsx` (803 mục menu: 395 hiện / 244 ẩn / 164 xám; 345 link rà BE; 124 màn cần chú ý). Tự kiểm lại 2 lỗ nặng: Thông báo nội bộ toggle-approve không quyền (Human/Routes/api.php:367), EmployeeInfoController::store không kiểm quyền.
Đang làm dở: —
Bước tiếp theo: user duyệt file + nội dung bình luận → đăng lên task #121 trên prod; hỏi user có mở task sửa các lỗ hổng không.
Blocked:
Dữ liệu dựng lại: `_data/` (rows.json lớp menu, result1-8.json lớp BE, full.mjs + loader.mjs chạy bằng Node 24) → `python gen_excel_user.py` (bản cho người dùng; câu chữ ở _data/user?.json).
Lưu ý: kết luận lớp BE do subagent đọc code, chưa gọi thử API; vài mục subagent tự ghi "chưa kiểm sâu".
- [x] Bỏ sheet "Cần chú ý (lỗ hổng)" (user 07/12)
- [x] Viết lại file cho người dùng nghiệp vụ đọc (user 07/12): bỏ đường dẫn/code/thuật ngữ, không nhắc lỗ hổng kỹ thuật; 3 sheet Tóm tắt / Màn vào được / Màn không vào được — `gen_excel_user.py`

### Checkpoint — 2026-12-07 (bản người dùng)
Vừa hoàn thành: `Nhan-vien-chua-co-vai-tro.xlsx` (3 sheet, 395 màn vào được / 408 không vào được, 0 từ kỹ thuật). File cũ `quyen-user-khong-vai-tro.xlsx` (bản kỹ thuật) đang bị Excel khoá — xoá khi user đóng.
Bước tiếp theo: user duyệt → đăng bình luận + đính kèm lên task #121 (prod, hỏi trước).
Blocked:
