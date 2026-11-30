# Báo đã xử lý vấn đề: dán ảnh (Ctrl+V) vào Tệp chứng cứ (HRM issue #75, ISS-202611-0075) — @cuong61n

Báo lỗi (Đào Thị Thúy, 26/11, kèm ảnh popup "Báo đã xử lý: ISS-202611-0039"): thêm tệp chứng cứ chưa dán ảnh trực tiếp được, bắt buộc tải tệp lên.

## Hiện trạng
- Popup `components/assign/issue/panel/IssueStepModal.vue` (bước cần kết quả xử lý) có khối "Tệp chứng cứ" chỉ nhận chọn tệp. Dự án đã có dán ảnh ở form Vấn đề / Nhiệm vụ / chi tiết Nhiệm vụ (`utils/clipboardFiles.js`, `onPasteFiles`).
- Rà đồng bộ: form "Báo kết quả" của Nhiệm vụ (`TaskResultTab.vue`, Tệp kết quả) cũng chưa dán được.

## Task
- [x] (30/11) `IssueStepModal.vue`: `@paste` thân popup ⇒ `onPasteFiles` (chỉ bước `requires === 'resolution'`, dán chữ thuần để ô gõ xử lý) ⇒ `onPickFiles` (uploadTaskFiles) — khuôn IssueForm.onPasteFiles — worktree gop_db-client
- [x] (30/11) `TaskResultTab.vue`: cùng cách cho form Báo kết quả (mode `report`)
- [x] (30/11) Playwright :3002: vấn đề I29T-01 ⇒ Báo đã xử lý ⇒ dán ảnh PNG vào ô Cách xử lý ⇒ chip "anh-dan-20261130-162539.png", ô không bị chèn chữ ⇒ gửi ⇒ "Đã báo đã xử lý", DB `files` table=issue_resolutions có ảnh. Nhiệm vụ I28T.01 ⇒ Nhập kết quả ⇒ dán ảnh ⇒ chip "anh-dan-…png" (đóng form không lưu, trả trạng thái task về 3).
- [x] (30/11) User: khối tệp hiển thị như "Tệp đính kèm / chứng cứ" của form tạo để dán là thấy ảnh — cả 2 nơi dùng chip của IssueForm.vue: ảnh ra thumbnail `AttachmentImageThumb` (bấm mở trình xem ảnh), pdf/Office có mắt Xem trước (`utils/attachmentOpen`). Playwright :3002: T3011-V1 Báo đã xử lý ⇒ dán ảnh ⇒ chip `tkp-file--img` có thumbnail, bấm ⇒ trình xem ảnh; T3011.N1 Nhập kết quả ⇒ dán ⇒ thumbnail (đóng không lưu).
- App: không áp dụng (dán ảnh từ clipboard là thao tác máy tính).

Trạng thái: code + test xong, chưa commit (gop_db-client). Dữ liệu local: issue 2642 đã chuyển Hoàn thành (test).

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n
