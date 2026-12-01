# GĐ37 — App chat: hết giật khi đóng / mở bàn phím, đổi bàn phím ↔ bảng emoji

Repo `TPE_APP` · nhánh `fix/chat-ban-phim-giat` (tách từ develop `1bfd5c1`, 20/11/2026) · **ĐÃ PUSH origin/develop `6f881ea` 21/11**
(đặt lên trên GĐ38 `5418ee5`, 716 test đạt; nhánh fix đã xoá).

## Hiện trạng đo được (20/11/2026)

- Video user so Zalo (59 khung/s): Zalo ô soạn bám mép bàn phím từng khung; app đứng hình ~120ms (7 khung) lúc mở
  rồi nhảy 1 phát 783→539, lúc đóng có khung lặp + bước nhảy 21/50/67pt.
- Widget test giả lập bàn phím iOS 336pt / 16 khung:
  1. mỗi khung bàn phím cả trang + ~30 MessageBubble dựng lại (`MediaQuery.viewInsetsOf` trong BlocBuilder +
     `MediaQuery.removePadding(context: <context trang>)`)
  2. dải ghim bật / tắt 1 phát theo bàn phím
  3. đang gõ → 😊: ô soạn vọt lên 300pt rồi trượt về; 😊 → ⌨: rơi 300pt rồi leo lên
  4. gõ "Tìm emoji": bàn phím mở dưới bảng, khung tin còn 66pt
  5. sheet "Chia sẻ tin": tiêu đề lên y=43 (vùng an toàn từ 59)
- Không đo được bằng profile / Instruments trên iPhone: project không có cấu hình Profile; xctrace không gắn được
  vào app release.

## Task

- [x] Bàn phím đọc ở `didChangeMetrics` → `ValueNotifier` (`_kbInset`, `_kbUp`); bỏ MediaQuery khỏi build trang
- [x] Dải ghim thu / mở có hiệu ứng (`_HideWhileKeyboard`, AnimatedSize 180ms)
- [x] `_EmojiDock`: cao = chiều cao bàn phím chốt lúc đổi − bàn phím đang hiện ⇒ ô soạn đứng yên khi đổi chỗ
- [x] Bấm ⌨ / chạm ô soạn khi đang mở emoji: giữ bảng dưới bàn phím tới khi lên đủ (dự phòng 700ms)
- [x] "Tìm emoji" kiểu Telegram: bảng thu còn 172pt nằm trên bàn phím, bàn phím xuống thì nở lại
- [x] Sheet chọn emoji: đệm viewInsets (bàn phím không che kết quả tìm)
- [x] Sheet "Chia sẻ tin": giới hạn chiều cao để mép trên không vào thanh trạng thái
- [x] Góp ý 21/11: bảng emoji mở khi không có bàn phím ⇒ trượt lên 260ms (không bật 1 phát)
- [x] Góp ý 21/11: chọn emoji xong chạm / vuốt vùng tin ⇒ bảng trượt xuống, tắt
- [x] Test `test/ui/chat/chat_room_keyboard_test.dart` (11 ca) + sửa ca cũ `chat_room_page_actions_test` (chờ hiệu ứng)
- [x] `dart analyze` chat sạch · toàn bộ 707 test app đạt (sau khi đặt lên trên GĐ38: 716)
- [x] User thử trên iPhone thật bản release tpeDev — user cho đưa lên develop 21/11
- [x] Commit + push develop `6f881ea` (21/11)

### Checkpoint — 21/11/2026 (wrap up)
Vừa hoàn thành: commit + push origin/develop `6f881ea` (trên GĐ38 `5418ee5`), 716 test đạt; nhánh fix đã xoá, checkout
chính TPE_APP về develop.
Đang làm dở: —
Bước tiếp theo: gộp develop → tpe + build store 114 khi user báo; có thể quay video so Zalo lần 2 trên bản store.
Blocked: —
