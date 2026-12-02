# GĐ50 Tìm tên ở Danh bạ / Tin nhắn mới ra người không liên quan (HRM issue #117) — @cuong61n

Issue #117 (02/12/2026, Đào Thị Thúy chuyển từ anh Trần Quang Hưng): popup "Tin nhắn mới" gõ "yến" ra Nguyễn Văn Bình,
Trịnh Nguyễn Hoàng Minh, Đỗ Thị Tố Uyên… ; tìm "anh Quảng" ở toàn TĐ / TPE không thấy.

## Phase 1 — Điều tra (02/12/2026)
- [x] 02/12 Nguồn: web `components/chat/DirectoryModal.vue` + app (danh bạ, thêm thành viên, gửi danh thiếp) cùng gọi `GET chat/directory` → `DirectoryService::search` tìm `fullname LIKE '%q%'`
- [x] 02/12 Nguyên nhân: cột `employee_infos.fullname` collation `utf8mb4_unicode_ci` ⇒ LIKE KHÔNG phân biệt dấu: "yến" khớp "Nguy**ễn**" (nguyen), "Uy**ên**". Đo trên prod (chỉ đọc): "yến" khớp 397 người, chỉ 8 người thật có "yến"; "quảng" khớp 38 người (gồm mọi "Quang") ⇒ 3 người tên Quảng bị chìm giữa các "Quang"
- [ ] Ý "phần phê duyệt vẫn có 1 số cái lẫn sang anh" (anh Hưng) — chưa đủ thông tin, cần hỏi phiếu cụ thể

## Phase 2 — Sửa
- [x] 02/12 BE `DirectoryService::whereName()` (mới, static): từ khoá CÓ dấu ⇒ `LOWER(tên) COLLATE utf8mb4_bin LIKE` (phân biệt dấu, không phân biệt hoa thường); KHÔNG dấu ⇒ như cũ (gõ "yen" vẫn ra Yến). Áp cho `search()` (popup Tin nhắn mới / Danh bạ / Thêm thành viên / Gửi danh thiếp — web + app) và ô tìm danh sách hội thoại (`ConversationService`, tên người ở hội thoại 1-1). Mã NV / mã phòng / tên nhóm không đổi
- [x] 02/12 Test `ChatDirectoryAccentSearchTest` 2/2 (13 assert); ChatApiTest + ChatGiaoDienTest + Conversation*: 47 test, 2 đỏ đều có sẵn từ trước (ChatSelfConversationTest)
- [x] 02/12 Web :3002 popup Tin nhắn mới (TPE): "yến" ⇒ Hoàng Thị Hải Yến, Trương Quang Luyến, Nguyễn Ngọc Yến (trước: 270 người ở local); "Quảng" ⇒ Đỗ Văn Quảng, Ma Đình Quảng
- [x] 02/12 ĐÃ PUSH hrm-api `gop_db` e923475fc · ĐÃ DEPLOY PROD 02/12 (build_tpe.sh)
