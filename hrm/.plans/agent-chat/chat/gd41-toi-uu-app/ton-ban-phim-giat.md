# Tồn — tin nhắn bị đẩy lên giật khi mở ô soạn (app)

> Ghi nhận 27/11/2026 (user báo: "đã fix vài lần nhưng chưa ổn"). Đã sửa 07/12/2026 (chưa commit, chưa thử trên iPhone) — xem mục cuối.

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

## Điều tra 07/12/2026 (origin/develop 1991006f — CHƯA sửa source)
**Video iPhone thật của user (30/11, build 120, đã có Task 15 + Quill), tách từng khung:**
- Bàn phím trượt đủ 60 khung/giây, nhưng app chỉ vẽ ~3 khung mỗi lượt: mở = khung đầu trễ ~250ms, sau đó cách 100–117ms; đóng = cách 117 / 150 / 283ms.
- Bảng emoji (cùng co giãn danh sách tin, KHÔNG đổi insets): đủ 60 khung/giây ⇒ không phải do layout danh sách / đường trượt.
- CHƯA biết cái gì chiếm 100–280ms mỗi khung. Cần đo trên iPhone thật. Flutter 3.41.7 đã gộp luồng UI + platform, không tắt được (FLTEnableMergedPlatformUIThread=false bị từ chối).

**Máy ảo Android (bản profile, ChatRoomPage thật + API giả):** insets về theo từng khung; ô soạn tự trượt theo đoán ⇒ lên TRƯỚC bàn phím tới 255dp (lộ mảng trắng).

**Trang nằm dưới dựng lại theo khung bàn phím:** `Dimen.of` (BasePageState.build) dùng `MediaQuery.of` ⇒ mọi trang trong chồng; ChatListPage đọc `viewInsetsOf`. Chồng 2 trang giả lập: build trung vị 0,54 → 1,82ms/khung (Android). Có thật nhưng chưa đủ giải thích 100–280ms.

**Bàn phím tự bật lại (flutter_quill 11.5.0):**
- `_didChangeTextEditingValue`: bàn phím đang ẩn mà controller đổi (Gửi ⇒ clear, chèn emoji) ⇒ `requestKeyboard` giành lại focus. Máy ảo iOS + test bị thư viện bỏ qua nhánh này nên không thấy. Thử: bọc `ignoreFocusOnTextChange` trong ChatRichController ⇒ hết (bản sao tạm).
- `_handleFocusChanged`: mất focus lúc editor `dirty` ⇒ cũng giành lại focus. Chưa thử cách sửa.
- Hội thoại trống: kéo không đóng được bàn phím (chạm thì được, nhờ lớp chạm ở my_app.dart).

## Kết quả + bản sửa 07/12/2026 (tối)
**Nguyên nhân chính trên iPhone (Time Profiler máy thật, bản store 124; tra tên hàm bằng bản dựng lại từ origin/tpe, 950/951 địa chỉ rơi đúng đầu hàm):**
76,9% thời gian luồng chính lúc bận là `AppPreferences.currentUser` (giải mã JSON cả hồ sơ) gọi từ `ChatListPage._rowItem`. Trang danh sách
nằm khuất dưới khung chat đọc `viewInsetsOf` ⇒ dựng lại mọi dòng ở từng khung bàn phím. Các lần sửa trước chỉ sửa / test riêng khung chat.

**Code:** worktree `websites/wt-tpe-app-ban-phim`, nhánh `fix/chat-ban-phim` từ origin/develop 1991006f, CHƯA commit.
- chat_list_page: đọc hồ sơ 1 lần; bàn phím qua ValueNotifier đóng ↔ mở.
- dimens.dart (dùng chung): `sizeOf` / `devicePixelRatioOf` thay `MediaQuery.of`.
- chat_room_page: đọc hồ sơ 1 lần; Android bám insets thật, không đoán; hội thoại trống kéo đóng được; `_focusInput` hiện lại bàn phím sau Back (chưa thử trên máy).
- chat_rich_controller / chat_rich_field: `skipRequestKeyboard` chặn 2 chỗ Quill giành focus (không cần vá gói flutter_quill).
- Không sửa `AppPreferences`: ~60 chỗ khác vẫn giải mã mỗi lần gọi, đừng gọi trong build.

**Kiểm:** `chat_keyboard_jank_test.dart` 6 ca: code cũ hỏng cả 6 (162 lượt đọc hồ sơ / lần mở), code mới đạt cả 6. Toàn bộ test app: 2015 đạt, 7 hỏng
(đúng 7 ca hỏng sẵn ở origin/develop: work_status 6, chat_list_tabs 1). `chat_room_keyboard_follow_test` chuyển sang chỉ chạy iOS.
Máy ảo Android bản profile: lệch ô soạn – bàn phím 0dp ở 41/42 mẫu, 1 mẫu 79dp lúc rớt khung (trước tới 255dp).

**Còn:** thử trên iPhone thật (Mac này không có chứng chỉ ký) và ghi lại Time Profiler để so trước / sau.


**08/12/2026:** user báo "chấp nhận được", chuyển việc khác. Code vẫn chưa commit; bản sửa chưa được cài lên iPhone của user qua Mac này.

**08/12/2026 (2):** ĐÃ PUSH develop TPE_APP dfc6ba09 (commit f551d97d), user tự phát hành. Bản sửa bàn phím chưa được cài lên iPhone của user qua Mac này.

### Checkpoint — 08/12/2026 (wrap up)
Vừa hoàn thành: push develop TPE_APP dfc6ba09. User báo "test đã đỡ giật" rồi "chấp nhận được", nhưng không xác định được user thử trên bản nào (Mac này chưa cài bản sửa lên iPhone).
Đang làm dở: —
Bước tiếp theo: thử lại trên TestFlight khi có bản mới (mở bàn phím, gửi tin, ẩn bàn phím); còn giật thì ghi Time Profiler so trước / sau.
Blocked: —
