# Tồn — tin nhắn bị đẩy lên giật khi mở ô soạn (app)

> Ghi nhận 27/11/2026 (user báo: "đã fix vài lần nhưng chưa ổn"). Hoãn — ưu tiên xử lý cuộc gọi trước. CHƯA sửa gì.

## Triệu chứng
Vào 1 hội thoại, chạm ô soạn ⇒ bàn phím lên, các tin nhắn bị đẩy lên trên khá giật.

## Các lần sửa trước
- 771d601 — hết giật khi gửi.
- 6f881ea (21/11) — đọc chiều cao bàn phím ở didChangeMetrics → ValueNotifier, không dựng lại cả khung.
- 48090ed GĐ41 Task 15 — `resizeToAvoidBottomInset: false`, ô soạn tự trượt 250ms easeOutCubic tới chiều cao bàn phím
  đã học (`_KbMemory.soft`, lần đầu 336), nắn theo insets thật (iOS 27 báo insets 1 lần ở cuối lượt — khao-sat.md F2).

## Cơ chế hiện tại (chat_room_page.dart)
Column[header, dải ghim (_HideWhileKeyboard), Expanded(CustomScrollView reverse, neo center), _KbFollowPad(_kbFollow)].
Đệm ô soạn đổi mỗi khung ⇒ vùng danh sách co lại mỗi khung ⇒ tin bị đẩy lên theo.

## Giả thuyết (chưa kiểm)
1. Đoán sai chiều cao (thanh gợi ý có/không, đổi bàn phím) ⇒ trượt tới chỗ đoán rồi NẮN thêm 1 lần.
2. Nhịp đường trượt app lệch bàn phím thật ⇒ đi trước / sau.
3. Rớt khung: vùng danh sách layout lại mỗi khung (hội thoại nhiều ảnh / tin dài).
4. Dải ghim ẩn/hiện khi bàn phím lên (_HideWhileKeyboard) làm vùng tin đổi cao thêm 1 lần.

## Bước tiếp khi làm
- Xin user video quay màn hình (chạm / bỏ / chạm lại), hỏi: mỗi lần hay lần đầu, hội thoại nào, Android có bị không.
- Gắn log tạm từng khung (_kbFollow, insets thật, thời gian khung) — cần user "làm"; tái hiện + đo TRƯỚC khi sửa.
