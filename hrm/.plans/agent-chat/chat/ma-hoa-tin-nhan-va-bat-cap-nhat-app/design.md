# Mã hoá dữ liệu chat + Bắt buộc cập nhật app — Tóm tắt

> 02/12/2026 · thiết kế đã chốt + rà code xong · CHƯA viết plan task · CHƯA đụng source.
> **Spec đầy đủ** (DB, BE, app, web, bảng chỗ phải sửa, rủi ro): `docs/superpowers/specs/agent-chat/2026-12-02-ma-hoa-chat-bat-cap-nhat-app-design.md`
> Ghi chép trao đổi: `00-trao-doi-dang-do.md` (cùng thư mục).

## Mục tiêu
Lộ DB, backup hay link tệp thì người ngoài không đọc được nội dung chat. Người dùng có quyền vẫn dùng chat như cũ. Kèm theo: buộc app mobile cập nhật lên bản mới, vì app cũ không đọc được tệp riêng tư.

## Phạm vi
- Repo: hrm-api, hrm-client (nhánh từ `origin/gop_db`), TPE_APP (`develop`).
- Cổng: TPE trước, cổng khác bật riêng sau.

## Quyết định đã chốt (02/12/2026)
1. Server tự mã hoá, server giữ khoá + hạ tầng HTTPS/WSS, mã hoá ổ đĩa và backup. Không làm E2EE.
2. Mã hoá `chat_messages.body`, `body_text`, `chat_message_links.url`. **Không** mã hoá `meta` (SQL đọc `meta.kind`), `host` của link, tên nhóm, bình chọn.
3. Khoá riêng `CHAT_ENCRYPTION_KEY` (không dùng `APP_KEY`). Bản mã có tiền tố `cv1:` nên đọc được cả tin cũ chưa mã hoá. Backup khoá cất riêng.
4. Tìm kiếm: giải mã rồi lọc trong PHP, tối đa 5.000 tin gần nhất, đủ 30 kết quả thì dừng.
5. Tệp: API upload riêng cho chat, thư mục `tanphat_hrm/chat-files/`, ACL private. Thêm tham số ACL vào `CmcS3Helper` (mặc định `public-read`).
6. API trả link ký (hạn làm tròn theo ngày). `chat.file.raw` chuyển hướng 302 sang link ký S3 hạn 10 phút; SVG/text vẫn phát qua PHP.
7. App dưới bản tối thiểu bị chặn **toàn bộ API** bằng HTTP 426 (không dùng 500/401). Bật/tắt chỉ bằng lệnh artisan.
8. Tin/link mới được mã hoá ngay từ đợt deploy server đầu tiên.
9. Push FCM/APNs giữ nguyên nội dung.

## Thứ tự triển khai
1. Server đợt 1: bảng + middleware bản tối thiểu (đang tắt), API upload chat, link ký + 302, mã hoá tin mới.
2. Phát hành app bản N (màn chặn, upload mới, đọc `file_name`/`mime`). Chờ lên cả 2 store.
3. Ngày chuyển (trưa/cuối tuần): bật bản tối thiểu → mã hoá tin cũ → `chat:privatize-files --dry-run` rồi chạy thật.

## Kết quả rà code (02/12, `hrm-api origin/gop_db f25a1125d`)
- 4 chỗ phải sửa: tab Link đọc `r.url` bằng query builder; ghi link bằng `insert()` hàng loạt bỏ qua cast; tìm kiếm `LIKE`; lệnh `ChatBackfillLinksCommand`.
- Tệp: không có luồng nào chép tệp chat sang phân hệ khác. DB local có 0 đường dẫn trùng. Ảnh Báo lỗi phải chuyển sang API upload chat.
- Socket: payload dựng từ model nên đã là chữ giải mã, không phải sửa. App cũ vẫn nhận tin realtime.
