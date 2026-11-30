# Form tạo vấn đề (web) — đưa Người theo dõi / Người phối hợp ra form chính (HRM issue #60, ISS-202611-0060) — @cuong61n

Yêu cầu (Nguyễn Thị Lệ, 25/11): "Trong màn tạo vấn đề, đang thiếu người theo dõi, người phối hợp xử lý".

## Hiện trạng (đã kiểm 30/11)
- Web `components/assign/issue/panel/IssueForm.vue`: 2 ô ĐÃ CÓ từ 17/11 (cdd3e7176) nhưng nằm trong khối "Thiết lập" thu gọn cuối form ⇒ người dùng không thấy (prod cũng vậy). BE `IssueStoreRequest` + `IssueService::saveRelatedData` lưu `watcher_ids` / `supporter_ids` khi tạo.
- App `WorkIssueFormPage`: 2 ô hiện ngay dưới "Người duyệt đóng" ⇒ không cần sửa.

## Task
- [x] (30/11) Đưa 2 ô ra form chính, ngay dưới hàng Đối tượng xử lý / Người duyệt đóng (khuôn ô chọn nhiều TaskForm.vue:341-345), bỏ khỏi Thiết lập; `SETTING_TOTAL` 9 ⇒ 7, `settingCount` bỏ 2 mục — worktree gop_db-client
- [x] (30/11) Playwright :3002: form Tạo vấn đề hiện 2 ô (1 bản duy nhất), Thiết lập "0/7"; chọn Mởn (theo dõi) + Lê Thị Thanh Huyền (phối hợp) ⇒ Gửi ⇒ toast "Đã gửi vấn đề" ⇒ DB issue 3091: issue_watchers 50, issue_supporters 1345. Ảnh `.playwright-mcp/i60-form.png`.

Trạng thái: code + test xong, chưa commit (gop_db-client). Dữ liệu test local: issue 3091 `[TEST-I60]`.

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n
