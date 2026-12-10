# Tài nguyên hội thoại: bấm vào xem đến tin nhắn gốc (HRM #116 · ISS-202612-0014) — @cuong61n

Nhánh `gop_db` (client `gop_db-main`). Nguồn: Nguyễn Thị Lệ tạo từ tin nhắn chat 15:13 02/12, DNS NamDang phân công 07/12, hạn 04/12 (đã quá hạn).

## Hiện trạng (đọc DB PROD + code, 10/12)
- Panel "Tài nguyên hội thoại" (`hrm-client/components/chat/ChatSidePanel.vue`) đã có nút "Tới tin nhắn" cho **Link** và **Ghi chú / Nhắc hẹn**; **Ảnh** và **Tệp** chưa có.
- BE (`ChatResourceService::sidePanel`) đã trả `message_id` cho cả ảnh lẫn tệp ⇒ chỉ sửa FE. `ChatPane.jumpTo()` đã có, panel chỉ cần emit `jump`.
- TPE_APP (`app/lib/ui/chat/room/resources_page.dart`) ĐÃ CÓ sẵn: Tệp + Link có nút 💬 "Xem tin trong hội thoại", Ảnh có nút "Xem tin" trong khung xem ảnh ⇒ app không phải sửa (lúc đầu báo nhầm "app không có chat" vì tìm sai thư mục `TPE_APP/lib`).

## Task
- [x] 10/12 — Rà task trên PROD (issue 116, tin gốc 20118) + đối chiếu code panel; kết luận thiếu lối nhảy ở Ảnh / Tệp.
- [x] 10/12 — FE `ChatSidePanel.vue`: Tệp thêm nút "Tới tin nhắn" (`ri-chat-1-line`) sau Xem / Tải về, ở cả chế độ gọn lẫn "Xem thêm"; Ảnh bọc thumbnail trong `.csp__thumb-wrap`, nút "Tới tin nhắn" nhỏ ở góc phải trên, hiện khi rê chuột / focus (màn cảm ứng luôn hiện), bấm ảnh vẫn mở xem ảnh như cũ. Copy pattern nút của dòng Link (`ChatSidePanel.vue:92`). Chuyển sửa sang worktree `worktrees/gop_db-client` (nhánh `gop_db`, chạy :3002), trả `hrm-client` về sạch. Chưa commit.
- [x] 10/12 — Kiểm web Playwright :3002 (API :8003, TK namdangit, nhóm [TEST-ISSUECHAT] hội thoại 74): panel gọn 5 ảnh có 5 nút (ẩn, rê chuột hiện opacity 0→1), 2 tệp có 2 nút; bấm nút Tệp → gọi `messages?around=625`, nhảy + tô vàng đúng tin tệp; bấm nút Ảnh → `around=9119` đúng tin ảnh, KHÔNG mở khung xem ảnh; "Xem thêm" ảnh 15/15 có nút, bấm ảnh cuối → nhảy + tô vàng tin "AnhQA"; bấm vào ảnh vẫn mở khung xem ảnh (`vel-modal`). Console 0 lỗi. Ngăn trượt (drawer) không hiện cột Tài nguyên nên không áp dụng.
- [x] 10/12 — Kiểm app simulator iPhone 15 (bản TPE_LOCAL có sẵn, API :8000 bật từ `worktrees/gop_db-api`, TK Trần Ngọc Duy id 35): tạo dữ liệu thử ở hội thoại My Documents 11416 (tin 25088 ảnh, 25089 tệp, 25 tin đệm `[TEST-116]`). Thông tin → Tệp → 💬 ⇒ về chat, viền cam đúng tin tệp; Thông tin → Ảnh → mở ảnh → "Xem tin" ⇒ về chat, viền cam đúng tin ảnh. App đạt sẵn, không sửa. Dữ liệu thử còn để lại cho user tự thử.
- [ ] Commit + đẩy gop_db, deploy PROD, chuyển issue 116 sang Đã xử lý.
