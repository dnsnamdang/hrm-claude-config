# GĐ41 — Tối ưu app CHAT (TPE_APP) — khảo sát 24/11/2026

Phạm vi user chọn: **1 Hiệu năng + 2 Trải nghiệm**. Mới khảo sát, CHƯA sửa code.
**24/11 user chốt: CHƯA code** — gom thêm việc (đổi giao diện kiểu Telegram: tab đáy, tìm kiếm + tạo mới) rồi code 1 lượt.
Code đọc: `wt-tpe-app-panel-lien-he` = origin/develop `04c028b`. App chạy máy ảo iPhone 18 Pro, tpeLocal → API :8040 (wt-panel-lien-he), NV 13.

## A. Đo trên máy ảo (bản debug — chỉ tin số đếm request / dung lượng, không tin số ms khung hình)

| Thao tác | Request | Ghi chú |
|---|---|---|
| Mở phòng | 6: conversation, messages, pins, members, workspaces/{id}, read | mở lại cùng phòng: gọi lại đủ 6, spinner lại từ đầu (không cache) |
| ‹ về danh sách | 1: unread-count | danh sách không tải lại — tốt |
| Mở ⓘ thông tin nhóm | 2: workspaces/{id}, members | trùng với 2 request lúc mở phòng |
| Danh sách hội thoại | 51 dòng = 49 KB | ~0,3 s local |
| Ảnh đại diện | 418 KB 630×945; logo 216 KB 2227×768 | vẽ ở ô 32–48pt ⇒ giải mã full-size |

Chưa đo được: phòng nhiều tin (DB local phòng lớn nhất 33 tin; tạo 300 tin `[TEST-perf]` qua API bị chặn — cần user cho phép),
khung hình thật (profile mode không chạy trên máy ảo iOS ⇒ cần iPhone thật).

## B. Điểm nghẽn trong code (đã tự kiểm lại #1 #2 #4 #5 #6 trong code)

| # | Chỗ | Vấn đề | Mức |
|---|---|---|---|
| 1 | `widget/message_bubble.dart:202`, `room/chat_room_page.dart:1926` | List đảo ngược, key nằm ở `Padding` BÊN TRONG MessageBubble (MessageBubble không key) ⇒ mỗi tin mới làm lệch index, mọi bong bóng đang dựng (+2000px dự trữ) bị gỡ & dựng lại từ đầu, kể cả ảnh | Cao |
| 2 | `room/chat_room_page.dart:1651` | 1 `BlocBuilder` không `buildWhen` bọc cả Scaffold; `ChatRoomState` không có `==` ⇒ mọi emit (đang soạn, online, đã xem, ghim, thành viên…) dựng lại cả danh sách tin | Cao |
| 3 | `room/chat_room_page.dart` nhiều `setState` | cuộn qua ngưỡng, mở/đóng emoji, trả lời/sửa, tô sáng ⇒ dựng lại cả trang | TB–Cao |
| 4 | `message_bubble.dart:571`, `conversation_row.dart:198`, `chat_id_card.dart:189`, `chat_sticker.dart:85` | `CachedNetworkImage` không `memCacheWidth` ⇒ ảnh 1920px / avatar 630×945 giải mã full cho ô nhỏ (resources_page đã làm đúng) | Cao khi có ảnh |
| 5 | `list/chat_list_page.dart:447` | Danh sách hội thoại `ListView(children:)` ⇒ dựng mọi dòng đã tải, mỗi emit dựng lại hết | TB–Cao |
| 6 | `list/chat_list_page.dart:61` | Mỗi lần mở danh sách tạo bloc mới ⇒ spinner, không cache | TB |
| 7 | `room/chat_room_bloc.dart:653–704` | Mở phòng spinner tới khi xong 2 request + emit lần 2 sau pins/members/workspace | TB |
| 8 | `chat_room_page.dart:1930` | `cacheExtent: 2000` nhân chi phí #1 #2 #3 | TB |
| 9–15 | `_rows` tính lại mỗi build, ~15 closure mới/bong bóng; regex @mention mỗi build; `_merge` O(n²); markRead + unread-count gọi dư; Presence emit khi không đổi; shadow blur | Thấp |

Đã ổn: gõ phím chỉ setState ô soạn; bàn phím qua ValueNotifier; ảnh gửi đã nén 1920/JPEG82; socket/timer gỡ đủ; tin mới chỉ sửa 1 dòng danh sách; tải tin cũ giữ vị trí.

## C. Trải nghiệm (mới đi thử 1 phòng nhóm — CHƯA rà hết)

- Mở danh sách / mở phòng lần nào cũng spinner (= #6 #7) — cảm giác chậm rõ nhất.
- Sheet "Gửi kèm": ô "Thăm dò ý kiến" có viền đậm như đang được chọn và chữ xuống 2 dòng.
- Dòng hội thoại không có nhãn trợ năng (cây phần tử không thấy dòng nào) — ảnh hưởng VoiceOver + test tự động.
- Chưa thử: phòng 1-1, nhiều ảnh/video, tìm kiếm, ghim, tài nguyên, thăm dò, tab Việc của nhóm, bàn phím ảo, Android.

## D. Đề xuất đợt sửa (chờ user chốt + cho phép code)

- **Đợt 1 — ít rủi ro, lợi nhiều:** #1 key theo tin + `findChildIndexCallback`; #2 tách BlocBuilder (header / danh sách / ô soạn) có `buildWhen`; #4 `memCacheWidth` cho ảnh tin, avatar, sticker; #5 `ListView.builder`; #13 Presence chỉ emit khi đổi.
- **Đợt 2 — hiện ngay không spinner:** cache danh sách hội thoại + ~30 tin cuối mỗi phòng trong `ChatHub` (#6 #7), tải lại êm; ⓘ dùng lại members/workspace đã có.
- **Đợt 3:** #3 cờ UI sang ValueNotifier, hạ cacheExtent, #9–#12.
- Đo trước/sau: phòng 300+ tin có ảnh (cần tạo dữ liệu thử local) + profile mode trên iPhone thật.

## E. Giao diện kiểu Telegram — đã chốt 24/11 (mockup `mockup-tab-day-v3.html`; v1/v2 giữ để so)

- Thanh tab đáy RIÊNG của Chat (không dùng `ModuleShell`): Chat · Cuộc gọi · Cá nhân · Cài đặt.
  Thanh NỔI hình viên thuốc (cách mép 12, cao 64, bo 32), kính mờ, viên nền xanh nhạt trượt sang ô chọn (lò xo ~0,45s), icon nét → đặc.
- Icon ĐỘNG khi chọn (chạy 1 lần): Chat bong bóng bóp–giãn + 3 chấm · Cuộc gọi ống nghe rung + sóng · Cá nhân đầu gật · Cài đặt bánh răng quay 120°.
  App chưa có lottie ⇒ code bằng AnimationController + Transform, không thêm thư viện.
- 3 tab chưa làm → chuyển sang màn "Đang phát triển".
- Header GIỮ như app hiện tại (‹ · ô tìm · Tạo mới); nút Tạo mới = vòng tròn kính 40 + icon bút-trên-khung nét mảnh 1.5; mở bảng Tạo mới (Tin nhắn mới · Tạo nhóm mới).
- Chạm lại tab Chat khi đang ở Chat → cuộn lên đầu.
- 24/11 (v4, `mockup-tab-day-v4.html`): bộ icon 2 lớp — chưa chọn nét 1.6 xám; chọn = gradient xanh #5B9BF2→#1B478F + lớp phụ xanh nhạt + bóng đổ, hình đặc bung ra từ giữa.
  Chat 2 bong bóng (bóng phụ trái-trên, tránh số chưa đọc) · Cuộc gọi ống nghe + 2 sóng · Cá nhân huy hiệu tròn · Cài đặt bánh răng 8 răng, lõi quay ngược. CHỜ user duyệt.
- 24/11: thanh tab thêm viền kính kiểu Telegram (viền sáng mép trên-trái, vệt phản chiếu, viên chọn như thấu kính + vệt sáng lướt khi chuyển tab).
- 24/11: thanh tab hạ cao 64→56 (bo 28, icon 25, chữ 10); bóng đổ đổi sang ánh xanh rất nhẹ thay cho đen.

## F. Ô soạn: xuống dòng + mở bàn phím (user báo 24/11 "chưa mượt")

**F1. Xuống dòng — ĐÃ TÁI HIỆN** (máy ảo, quay `simctl recordVideo`, tách khung; ảnh `xuong-dong-6-khung.png`):
- Khung 53→54 (10ms): Enter ⇒ chữ trong ô **nhảy lên 1 dòng**, dòng đầu bị **cắt mất nửa trên**; khung 55 vẫn cắt; khung 56–58 ô mới giãn ra, chữ trượt về chỗ. Lặp lại ở mỗi lần xuống dòng (khung 67–74).
- Nguyên nhân (đọc code `widget/composer.dart:150–190`): ô nhập bọc `AnimatedSize(120ms)`. TextField đã có thêm dòng nhưng khung bị AnimatedSize giữ chiều cao cũ ⇒ TextField tự cuộn lên cho thấy con trỏ (nhảy 1 dòng) + AnimatedSize cắt phần tràn; khung giãn dần thì độ cuộn trả về 0 ⇒ chữ trượt xuống lại = giật.
- Chưa kiểm: trên iPhone thật bản release (dự kiến giống, vì do bố cục chứ không do tốc độ).

**F2. Mở bàn phím — ĐÃ TÁI HIỆN** (máy ảo iOS 27, bản debug; bật bàn phím ảo bằng `tools/hwkb.m` — xem cuối mục):
- Video (`mo-ban-phim-7-khung.png`): chạm ô nhập ⇒ bàn phím trượt lên ~180ms và **che ô soạn**; ô soạn đứng yên dưới bàn phím
  thêm ~230ms rồi **nhảy 1 phát** lên trên bàn phím (khung 26 → 27). Lặp lại ở lần mở thứ 2.
- Timeline Dart VM (`setVMTimelineFlags` + `getVMTimeline`, không sửa code): UI mỗi khung rất nhẹ (trung vị 0,5ms, raster 0,8ms)
  ⇒ KHÔNG phải app bị treo. Cả lượt mở chỉ có **1 lần dàn trang** (31ms, khung UI 51ms) ⇒ chiều cao bàn phím (`viewInsets`)
  về app **1 lần ở cuối**, không theo từng khung. (`Scaffold` để mặc định đổi cỡ theo bàn phím — nếu insets về dần thì phải
  thấy dàn trang ở mọi khung.)
- Khớp số đo GĐ37 trên iPhone thật trước khi sửa ("đứng ~120ms rồi nhảy 1 phát") ⇒ GĐ37 đã bỏ được dựng lại thừa nhưng
  gốc "insets về 1 lần" vẫn còn. Engine Flutter iOS lẽ ra phải đưa insets theo từng khung (FlutterKeyboardInsetManager) —
  vì sao ở đây không: **CHƯA KIỂM XONG** (iOS 26+/27 đổi bàn phím? cấu hình app?). Cần đo trên iPhone thật bằng log
  `didChangeMetrics` đếm số lần insets đổi trong 1 lượt mở (phải sửa code debug ⇒ làm trong đợt code).
- Hướng sửa (đề xuất): app tự cho ô soạn trượt theo đường cong bàn phím iOS ngay lúc ô nhận focus (đích = chiều cao bàn
  phím lần trước `_kbLast`, lần đầu ~336), khi insets thật về thì nắn lại; `resizeToAvoidBottomInset: false` + đệm đáy
  do mình điều khiển. Nếu đo trên máy thật thấy insets về theo từng khung thì chỉ cần bám insets, không tự đoán.
- Phụ: lúc ô nhập có focus app vẽ 60 khung/giây (con trỏ nhấp nháy kiểu iOS — hành vi chuẩn Flutter); bàn phím đóng + đứng
  yên = 0 khung (không vẽ thừa). Khi app trở lại từ nền / nối lại socket: tải lại cả danh sách + phòng + ghim + workspace
  (4–5 request) — ghi nhận, xem ở đợt hiệu năng.

**Công cụ bật bàn phím ảo trên máy ảo** (`tools/hwkb.m`): `clang -fobjc-arc -framework Foundation hwkb.m -o hwkb` rồi
`./hwkb <UDID> off` (bàn phím ảo hiện) / `on` (trả lại bàn phím Mac). Gọi private API CoreSimulator
`setHardwareKeyboardEnabled:keyboardType:error:` — Xcode mới (DeviceHub) không còn domain `com.apple.iphonesimulator`.
