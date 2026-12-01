# Ô soạn tin / bình luận trên web: gõ "1." rồi dấu cách thì mất chữ (HRM issue #82, ISS-202611-0082) — @cuong61n

Báo lỗi (Đào Thị Thúy, 27/11): "Lỗi soạn văn bản trên máy tính — khi gõ 1. rồi gõ dấu cách thì mất ký tự đã gõ luôn".

## Nguyên nhân (đã kiểm 30/11)
- Ô soạn chat + bình luận web = `components/chat/ChatRichEditor.vue` (Quill 2). Quill mặc định có phím tắt `list autofill`: "1." / "-" / "*" + dấu cách ở đầu dòng ⇒ xoá tiền tố, biến dòng thành danh sách.
- Khi thanh định dạng TẮT (mặc định), `stripFormats()` gỡ mọi định dạng ⇒ gỡ luôn danh sách ⇒ chữ "1." mất trắng. Tái hiện Playwright :3002 (nhóm 71): gõ "1." + Space ⇒ `<p><br></p>`.

## Task
- [x] (30/11) Đè binding `'list autofill'` trong `keyBindings()`: thanh tắt ⇒ dấu cách bình thường; thanh bật ⇒ tự thành danh sách (1. ⇒ đánh số, - / * ⇒ gạch đầu dòng) như Word — worktree gop_db-client
- [x] (30/11) Playwright :3002: tắt — "1. Bước một", "- Bước một", "* Bước một" giữ nguyên; bật — "1. " ⇒ `<ol data-list=ordered>`, "- " ⇒ `data-list=bullet`, "Ghi chú 1. xong" (giữa dòng) không đổi. Ô bình luận dùng chung editor ⇒ cùng được sửa.
- App (Flutter) không dùng editor này — không ảnh hưởng.

Trạng thái: code + test xong, chưa commit (gop_db-client).

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) User chốt: gõ "-" / "*" + dấu cách LUÔN giữ nguyên chữ, không tự thành danh sách chấm (kể cả khi bật thanh định dạng); chỉ "1." tự thành danh sách số khi bật thanh. Sửa ChatRichEditor.vue (prefix chỉ còn số). Playwright :3002 — BẬT: "- abc"/"* abc"/"  - lùi" giữ nguyên, "1. abc" ⇒ danh sách số, Cmd+Shift+8 vẫn tạo danh sách chấm; TẮT: giữ nguyên cả 4. Đã push gop_db `78b4ea19e` + build prod 01/12/2026 (prod chạy 78b4ea19e) — @cuong61n
