# Không gian trao đổi: "Tải tất cả" tệp của 1 tin thành .zip (HRM issue #62, ISS-202611-0062) — @cuong61n

Yêu cầu (Nguyễn Thị Lệ, 26/11): bổ sung chức năng tải tất cả file khi user gửi các file cùng 1 lần chọn. User chốt 30/11: tải về 1 file .zip, làm cả web + app.

## Hiện trạng
- Gửi nhiều tệp 1 lần = 1 tin kèm nhiều tệp (bảng `files`, table=chat_messages), tối đa 10 tệp/tin; prod ~260 tin ≥ 2 tệp (29 tin 10 tệp). Chỉ tải được từng tệp.

## Thiết kế (khuôn link ký tạm của xem nhanh tệp GĐ42)
- BE: `GET v1/assign/chat/messages/{id}/files-zip-url` (middleware đọc hội thoại; tin người xem đang thấy + ≥ 2 tệp, không ⇒ 404) trả link ký 10 phút `chat.message.files.zip` + tên + số tệp. Link ký (không cần Bearer, `signed:relative`) tải tệp từ kho (chỉ host cho phép — chặn SSRF) vào thư mục tạm, nén ZipArchive, tên trùng ⇒ " (2)", trả `attachment` rồi xoá. Tên: "Tệp - <người gửi> - <dd-mm-yyyy>.zip".
- Web: nút "Tải tất cả (n tệp)" (V2BaseButton secondary sm, icon zip) hàng riêng cuối khối tệp; bấm ⇒ xin link ⇒ bấm link ẩn (như tải 1 tệp).
- App: nút cùng chữ cuối bong bóng; bấm ⇒ xin link ⇒ tải qua ChatFileOpener (id âm = -messageId làm khoá cache) ⇒ share sheet; đang tải hiện vòng quay.

## Task
- [x] (30/11) BE `ChatMessageZipService` + `ChatController::filesZipUrl` + `ChatFileRawController::zip` + 2 route — worktree gop_db-api
- [x] (30/11) Test `ChatMessageZipTest` 2/2: thành viên tải zip đủ tệp + tên trùng " (2)"; tin 1 tệp 404; link không ký 403; người ngoài nhóm 403
- [x] (30/11) API thật local (tin thử 9104, 4 tệp S3 thật, có 2 tệp trùng tên): zip 4 tệp, "anh-test-xanh (2).png", thư mục tạm dọn sạch
- [x] (30/11) Web `ChatMessageItem.vue` + `ChatPane.vue` + `utils/chat/chatFileDownload.js` — Playwright :3002: nút "Tải tất cả (4 tệp)" hàng riêng dưới lưới ảnh, bấm ⇒ tải "Tệp - DNS Admin - 30-11-2026.zip" đủ 4 tệp
- [x] (30/11) App (TPE_APP develop) `chat_api_service.dart` (messageFilesZip) + `message_bubble.dart` + `chat_room_page.dart` — iPhone 15: nút hiện dưới 4 ảnh, bấm ⇒ share sheet "ZIP · 203 KB", tệp cache đủ 4 tệp; test chat 1061 đạt / 4 lỗi có sẵn
- Dữ liệu test local: tin 9104 `[TEST-I62] 3 tệp` (hội thoại 74) + 4 dòng files trỏ tệp S3 sẵn có

Trạng thái: code + test xong, chưa commit (gop_db-api, gop_db-client, TPE_APP develop). Lên prod cần deploy BE + web + build app; PHP prod (8.1.34) đã có ext zip — kiểm 30/11.

- [x] (30/11/2026) Đã push: BE gop_db `797c7e10f`, web gop_db `c4e2618d5`, app develop `1091f6a1`; build prod bằng ~/build_tpe.sh (migrate + route:cache + build FE) — @cuong61n

- [x] (01/12/2026) Phát hành app HRM TPE 2.4.0 (122): merge develop (bfaa9b6) → tpe, bump build 122 (tpe 173bdb21); TestFlight build 122 APPROVED nhóm external Tân Phát; CH Play versionCode 122 gửi xét duyệt production 100%; gỡ worktree worktrees/tpe_app — @cuong61n
