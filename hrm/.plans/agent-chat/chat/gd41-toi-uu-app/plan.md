# GĐ41 — App CHAT: thanh tab đáy kiểu Telegram + tối ưu hiệu năng — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
>
> ⚠️ **CHƯA ĐƯỢC CODE.** User gom thêm việc rồi code 1 lượt. Trước khi bắt tay phải hỏi riêng phạm vi (repo · nhánh · file) và nhận câu "làm". Việc gom thêm sẽ được bổ sung thành Phase mới cuối file.

**Goal:** App chat có thanh tab đáy nổi kiểu Telegram (Chat · Cuộc gọi · Cá nhân · Cài đặt), nút Tạo mới vòng tròn kính, và chạy mượt hơn (mở phòng, cuộn tin, danh sách, ảnh).

**Architecture:** Thanh tab + icon động + màn "Đang phát triển" là widget riêng trong `ui/chat/shell/`, gắn vào `ChatListPage` (giữ nguyên route `ChatListRoute` nên mọi lối vào — nút 💬, push, banner — không đổi). Tối ưu hiệu năng sửa tại chỗ trong `chat_room_page/bloc`, `message_bubble`, `chat_list_page`, `ChatHub`.

**Tech Stack:** Flutter 3.41.7 qua FVM, flutter_bloc 8.0.1, cached_network_image 3.4.1, auto_route. Không thêm thư viện.

**Spec:** `design.md` (cùng thư mục) · số đo + điểm nghẽn: `khao-sat.md` · mockup chốt: `mockup-tab-day-v4.html` (mở trên trình duyệt để lấy số đo/hiệu ứng).

## Global Constraints

- Repo `TPE_APP`, nhánh mới tách từ `origin/develop` (đã kiểm 04c028b ngày 24/11); lệnh flutter chạy từ `app/`, luôn `fvm`.
- Chỉ sửa trong `app/lib/ui/chat/` + `app/test/ui/chat/`. KHÔNG sửa `custom_view/`, `common_view/`, `base/`, `utils/` (muốn thì hỏi user).
- KHÔNG `dart format` file đang sửa dở (chỉ format file mới tạo). KHÔNG commit / push khi user chưa bảo.
- Subagent chạy nền: chỉ code + `fvm flutter test` + `fvm dart analyze`; KHÔNG `make gen`, build, simulator (phiên chính làm).
- Không thêm route mới ⇒ không cần `make gen`. Nếu buộc phải thêm route, dừng và báo phiên chính.
- `fvm dart analyze lib/ui/chat` không thêm lỗi/cảnh báo so với trước khi sửa (ghi số trước ở Task 1).
- Mọi nút có icon kèm chữ (TPE_APP/CLAUDE.md); bảng Tạo mới theo khuôn sheet của app (`ui/my_todo/create_menu_sheet.dart`).
- Thông số giao diện lấy ĐÚNG `design.md` mục 3: thanh cao **56**, bo **28**, cách mép **12**, padding **4**; icon **25**, chữ **10**; màu chưa chọn `#7B8494`, chọn `#225AA6`; gradient icon `#5B9BF2 → #2F6BC4 → #1B478F`, lớp phụ `#CFE1FB → #9DBFF0`; bóng đổ ánh `#225AA6` ~10% (không đen); nút Tạo mới vòng tròn **40**, nền trắng 16%, viền trắng 28%, nét bút **1.5**.
- Chữ: "Chat", "Cuộc gọi", "Cá nhân", "Cài đặt", "Đang phát triển", "Tính năng sẽ có trong bản cập nhật tới.", "Tạo mới", "Tin nhắn mới", "Tạo nhóm mới", "Đóng".

## Review Focus

1. **Chuyển tab nhanh liên tục** (chạm 4 tab trong < 1 giây): viên nền phải dừng đúng ô cuối, icon cũ về dạng nét, không kẹt 2 ô cùng đặc. → test ở Task 2.
2. **Quay lại tab Chat sau khi sang tab khác**: danh sách giữ vị trí cuộn, ô tìm giữ chữ đang gõ, bộ lọc giữ nguyên (IndexedStack). → test ở Task 4.
3. **Dòng cuối danh sách hội thoại không bị thanh tab che** (kể cả khi đang tải thêm trang và khi danh sách rỗng). → test ở Task 4.
4. **Tin mới đến khi đang cuộn giữa phòng chat**: không nhảy vị trí, ảnh không nháy, bong bóng đang thấy không dựng lại. → test ở Task 6.
5. **Mở lại phòng vừa mở / danh sách vừa xem khi mất mạng**: hiện ngay bản đã lưu, không kẹt vòng quay. → test ở Task 10.

---

## Phase A — Thanh tab đáy + nút Tạo mới

### Task 1: Nút Tạo mới vòng tròn kính + bảng Tạo mới

**Files:**
- Create: `app/lib/ui/chat/widget/chat_new_button.dart`
- Create: `app/lib/ui/chat/widget/chat_create_sheet.dart`
- Modify: `app/lib/ui/chat/list/chat_list_page.dart` (khối `Semantics(label: 'Tin nhắn mới')` trong `_header()`, ~dòng 283–310; hàm `_compose` dòng 118)
- Test: `app/test/ui/chat/chat_new_button_test.dart`

**Interfaces:**
- Produces: `class ChatNewButton extends StatefulWidget { const ChatNewButton({super.key, required VoidCallback onTap}); }` — key gốc `ValueKey('chat_list_compose')` (giữ key cũ cho test cũ).
- Produces: `Future<void> showChatCreateSheet(BuildContext context, {required VoidCallback onNewMessage, required VoidCallback onCreateGroup})`.

- [ ] **Step 0:** Ghi số đếm `cd app && fvm dart analyze lib/ui/chat | tail -1` vào ledger (mốc so sánh cho mọi task).
- [ ] **Step 1: Viết test hỏng** — `chat_new_button_test.dart`:
  - `'vòng tròn 40, có Semantics Tạo mới'`: pump `ChatNewButton`, `tester.getSize(find.byKey(ValueKey('chat_list_compose')))` == `Size(40, 40)`; `find.bySemanticsLabel('Tạo mới')` findsOneWidget.
  - `'chạm mở bảng có 2 mục + Đóng'`: gọi `showChatCreateSheet` từ nút, `pumpAndSettle`; thấy `'Tin nhắn mới'`, `'Tạo nhóm mới'`, `'Đóng'`; chạm `'Tạo nhóm mới'` ⇒ callback `onCreateGroup` được gọi 1 lần, sheet đóng.
- [ ] **Step 2:** `cd app && fvm flutter test test/ui/chat/chat_new_button_test.dart` → FAIL (chưa có file).
- [ ] **Step 3:** Dựng `ChatNewButton`: `Container` tròn 40, nền `Colors.white.withValues(alpha: .16)`, viền `alpha: .28` 1px; icon vẽ bằng `CustomPainter` (path bút-trên-khung từ mockup v4 `ICON.pen`, nét 1.5, trắng, cỡ 20); chạm: `AnimatedScale` 0.86 → 1 (curve `Curves.easeOutBack`, 250ms). Dựng `showChatCreateSheet` theo khuôn `showCongViecCreateMenu` (`ui/my_todo/create_menu_sheet.dart`): mỗi dòng ô icon 42 bo 12 + tên + 1 dòng mô tả ("Chọn người trong danh bạ để nhắn 1–1" / "Nhóm trao đổi công việc, gắn dự án KH"), nút Đóng có icon ×.
- [ ] **Step 4:** Trong `chat_list_page.dart` thay khối nút cũ bằng `ChatNewButton(onTap: () => showChatCreateSheet(context, onNewMessage: _newMessage, onCreateGroup: _createGroup))`.
- [ ] **Step 5:** Chạy test mới + `test/ui/chat/` toàn bộ → PASS; analyze không tăng. Để nguyên, không commit.

### Task 2: Thanh tab nổi kiểu kính + viên trượt

**Files:**
- Create: `app/lib/ui/chat/shell/chat_tab_bar.dart`
- Test: `app/test/ui/chat/chat_tab_bar_test.dart`

**Interfaces:**
- Consumes: `ChatTabIcon` (Task 3) — tạm dùng `Icon` thường nếu Task 3 chưa xong, Task 3 thay vào.
- Produces: `enum ChatTab { chat, calls, profile, settings }` (label tiếng Việt qua getter `String get label`).
- Produces: `class ChatTabBar extends StatelessWidget { const ChatTabBar({super.key, required ChatTab current, required ValueChanged<ChatTab> onTap, required ValueListenable<int> chatUnread}); static const double height = 56; static const double bottomGap = 26; }` — key mỗi ô `ValueKey('chat_tab_${tab.name}')`, viên chọn `ValueKey('chat_tab_pill')`.

- [ ] **Step 1: Test hỏng:**
  - `'cao 56, cách mép 12'`: pump trong `MediaQuery` rộng 393 ⇒ `getRect(find.byType(ChatTabBar))` height 56, left 12, right 381.
  - `'viên trượt tới ô được chọn'`: current = profile ⇒ sau `pumpAndSettle`, `getCenter(pill).dx` ≈ `getCenter(ô profile).dx` (±1).
  - `'chạm nhanh 4 ô liên tiếp → viên dừng ô cuối'` (Review Focus 1): rebuild current theo onTap, chạm calls→profile→settings→chat cách nhau 50ms rồi `pumpAndSettle` ⇒ pill ở ô chat, chỉ ô chat có chữ màu `Color(0xFF225AA6)`.
  - `'badge Chat theo chatUnread'`: `ValueNotifier(3)` ⇒ thấy `'3'`; đổi 0 ⇒ không còn badge.
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Dựng: `Positioned(left:12,right:12,bottom: 26 + viewPadding.bottom phần dư)` → `ClipRRect(28)` → `BackdropFilter(ImageFilter.blur(sigmaX:20,sigmaY:20))` → nền trắng 62% + `BoxShadow` ánh `Color(0x1A225AA6)` (blur 24, dy 8) + viền sáng = `CustomPainter` vẽ `RRect` stroke 1.2 bằng `LinearGradient` (160°: trắng 100% → 55% → 8% → 5% → 75%) + vệt phản chiếu nửa trên (gradient trắng 55% → 0). Viên: `AnimatedPositioned` 450ms `Cubic(.34,1.45,.5,1)`, bo 24, nền gradient `#4A8BEA` 16% → `#225AA6` 10%, viền sáng như thanh; khi đổi ô chạy vệt sáng lướt (`AnimationController` 600ms, `ShaderMask`). Ô: icon 25 + chữ 10, khoảng 2.
- [ ] **Step 4:** Test PASS; analyze không tăng.

### Task 3: Bộ icon 2 lớp + hiệu ứng khi chọn

**Files:**
- Create: `app/lib/ui/chat/shell/chat_tab_icons.dart`
- Modify: `app/lib/ui/chat/shell/chat_tab_bar.dart` (thay icon tạm)
- Test: `app/test/ui/chat/chat_tab_icons_test.dart`

**Interfaces:**
- Produces: `class ChatTabIcon extends StatefulWidget { const ChatTabIcon({super.key, required ChatTab tab, required bool selected, double size = 25}); }` — tự chạy hiệu ứng 1 lần khi `selected` false→true, và khi nhận `playToken` mới.
- Produces: tham số thêm `int playToken = 0` để thanh tab yêu cầu chạy lại (chạm lại Chat).

- [ ] **Step 1: Test hỏng:**
  - `'chưa chọn: chỉ vẽ lớp nét'` / `'chọn: lớp đặc hiện, lớp nét ẩn'`: tìm theo key `ValueKey('ico_line')`, `ValueKey('ico_fill')`, đọc `Opacity`/`FadeTransition` value sau `pumpAndSettle` (line 0 / fill 1 khi chọn).
  - `'hiệu ứng chỉ chạy 1 lần'`: chọn chat ⇒ `tester.hasRunningAnimations` true; `pump(Duration(seconds: 2))` ⇒ false; rebuild cùng selected ⇒ vẫn false.
  - `'đổi playToken chạy lại'`: tăng token ⇒ hasRunningAnimations true.
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Mỗi icon = `CustomPainter` vẽ path lấy NGUYÊN từ mockup v4 (`<g class="ln">` / `<g class="fl">`, viewBox 24; bánh răng sinh bằng hàm `gearPath(cx,cy,R,r,n,hole)` port từ JS mockup: ln `(12,12,10.4,7.4,8,0)`, fl `(12,12,11.2,7.8,8,3.4)`, hệ số bo 0.32). Icon Chat lật ngang (`Transform.flip(flipX:true)`). Lớp nét: stroke 1.6 bo tròn; lớp đặc: `Shader` gradient chính / phụ, chấm trắng. Chuyển nét → đặc: nét mờ + phóng 1.25, đặc `scale .4→1` curve `Cubic(.3,1.6,.5,1)` 500ms. Hiệu ứng riêng (1 `AnimationController` mỗi icon, thời lượng theo design mục 3): Chat 600ms (bóng sau trượt `(-4,4)→0` + bóp–giãn `1.14/.86 → .95/1.06 → 1`, 3 chấm nhấp `-2.4` lệch 120ms); Cuộc gọi 800ms (xoay `-20,16,-12,8,-4,0` độ + 2 sóng mờ–hiện 2 nhịp); Cá nhân 650ms (nền `.6→1.08→1`, đầu rơi từ `-6`, vai từ `+5`); Cài đặt 850ms (bánh răng `-60°→120°`, lõi `90°→-90°`).
- [ ] **Step 4:** Gắn vào `ChatTabBar`; test Task 2 + 3 PASS.

### Task 4: Gắn thanh tab vào màn Chat + màn "Đang phát triển"

**Files:**
- Create: `app/lib/ui/chat/shell/chat_wip_page.dart`
- Modify: `app/lib/ui/chat/list/chat_list_page.dart` (`build` dòng 216–236, `_body()` padding cuối danh sách)
- Test: `app/test/ui/chat/chat_list_tabs_test.dart`

**Interfaces:**
- Consumes: `ChatTabBar`, `ChatTab` (Task 2), `ChatHub.unread` (`ValueListenable<int>`, `hub/chat_hub.dart:148`; hub null ⇒ `ValueNotifier(0)`).
- Produces: `class ChatWipPage extends StatelessWidget { const ChatWipPage({super.key, required ChatTab tab}); }`.
- Produces: trong `_ChatListPageState`: `ChatTab _tab = ChatTab.chat;`, `int _chatReplay = 0;`.

- [ ] **Step 1: Test hỏng** (pump `ChatListPage` với API giả như các test chat sẵn có):
  - `'chạm Cá nhân → màn Đang phát triển, header còn ‹ + "Cá nhân"'`: thấy `'Đang phát triển'`, `'Tính năng sẽ có trong bản cập nhật tới.'`, không thấy ô tìm.
  - `'quay lại Chat giữ chữ tìm + vị trí cuộn'` (Review Focus 2): gõ "Tuấn", cuộn 300, sang Cài đặt, về Chat ⇒ ô tìm còn "Tuấn", `scrollController.offset` == 300.
  - `'chạm lại Chat khi đang ở Chat → cuộn lên đầu'`: offset 300 → chạm ô Chat → `pumpAndSettle` → 0.
  - `'dòng cuối không bị thanh che'` (Review Focus 3): cuộn tới cuối ⇒ `getRect(dòng cuối).bottom <= getRect(ChatTabBar).top`; danh sách rỗng ⇒ 2 nút của `_EmptyState` cũng nằm trên thanh.
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** `build`: `Scaffold(extendBody: true, body: Stack([IndexedStack(index: _tab.index, children: [nội dung Chat hiện có, ChatWipPage(calls), ChatWipPage(profile), ChatWipPage(settings)]), ChatTabBar(...)]))`; header khi `_tab != chat`: ‹ + tiêu đề `_tab.label` (giữa). Danh sách + `_EmptyState` thêm đệm đáy `ChatTabBar.height + ChatTabBar.bottomGap + MediaQuery.paddingOf(context).bottom + 12`. `ChatWipPage`: vòng 84 nền `ChatColors.tint`, icon nét của tab (dùng `ChatTabIcon(selected:false, size:38)`), bật ra `scale .6→1` 500ms.
- [ ] **Step 4:** Test mới + toàn bộ `test/ui/chat/` PASS (test cũ về header/compose phải sửa theo hành vi mới — ghi rõ ca nào sửa trong ledger).

### Task 5 (phiên chính): Kiểm trên simulator phần giao diện

- [ ] Theo skill `app-simulator-test`, từng bước + `step.sh`: mở Chat từ nút 💬 / push / banner → đúng tab Chat; bấm lần lượt 4 tab; chạm nhanh liên tục; chạm lại Chat; mở/đóng bảng Tạo mới, đi hết 2 mục; gõ tìm khi bàn phím ảo bật (thanh không đè bàn phím); cuộn tới cuối; danh sách rỗng (lọc Chưa đọc ra 0).
- [ ] Đo DOM-tương-đương bằng `mobile_list_elements_on_screen`: thanh cao 56, cách mép 12; chụp so với mockup v4.
- [ ] Đo cuộn với BackdropFilter: bật `debugProfileBuildsEnabled`/Performance overlay trên máy thật (profile mode) — raster > 16ms thì giảm sigma 20 → 12 và báo user.

## Phase B — Tối ưu hiệu năng đợt 1 (`khao-sat.md` mục B #1 #2 #4 #5 #13)

### Task 6: Bong bóng đi theo tin, không theo vị trí

**Files:**
- Modify: `app/lib/ui/chat/room/chat_room_page.dart:1924-1945` (ListView), `_rowWidget` (~2147)
- Modify: `app/lib/ui/chat/widget/message_bubble.dart:202` (bỏ key ở `Padding` gốc)
- Test: `app/test/ui/chat/chat_room_list_identity_test.dart`

- [ ] **Step 1: Test hỏng** (Review Focus 4): pump phòng 40 tin có 1 tin ảnh (provider ảnh giả đếm số lần `resolve`), ghi `State` của `MessageBubble` tin #20 (`tester.state`), thêm 1 tin mới ở đáy ⇒ cùng tin #20 vẫn là **cùng State object** (`identical`), số lần resolve ảnh không tăng; offset cuộn khi đang ở giữa không đổi.
- [ ] **Step 2:** Chạy → FAIL (State bị tạo lại).
- [ ] **Step 3:** Đổi sang `ListView.custom(reverse: true, childrenDelegate: SliverChildBuilderDelegate(builder, childCount:, findChildIndexCallback: (key) => chỉ số theo id))`; `_rowWidget` bọc `KeyedSubtree(key: ValueKey('chat_row_${row.id}'))` (id = id tin, hoặc `day_<yyyymmdd>` cho vạch ngày, `unread_marker`); bỏ `key` ở `Padding` trong `MessageBubble` (giữ `ValueKey('chat_msg_${m.id}')` ở `KeyedSubtree` để test cũ tìm được — đổi tên key dòng thành `chat_msg_${id}` cho tin).
- [ ] **Step 4:** PASS + test cũ `chat_room_*` PASS.

### Task 7: Tách phần dựng lại của phòng chat

**Files:**
- Modify: `app/lib/ui/chat/room/chat_room_page.dart:1651` (BlocBuilder gốc)
- Modify: `app/lib/ui/chat/room/chat_room_bloc.dart:1362-1366` (Presence)
- Test: `app/test/ui/chat/chat_room_rebuild_test.dart`

**Interfaces:**
- Produces: 3 vùng lắng nghe riêng: header `buildWhen` = `conversation, directPerson, workspace, typing, otherOnline, otherLastSeen, members.length`; danh sách `buildWhen` = `messages, failedIds, otherLastReadId, unreadMarkerId, unreadFading, loadingOlder, hasMoreBefore, newerWaiting, highlightId, members`; ô soạn `buildWhen` = `conversation?.canSend, directCanSend, status`.

- [ ] **Step 1: Test hỏng:** đếm số lần build `MessageBubble` (wrapper đếm trong test qua `debugOnBuild` hook hoặc đếm `find.byType` sau `pump` với `RebuildCounter`) — phát sự kiện typing của người khác ⇒ số lần build bong bóng = 0; Presence cùng giá trị 2 lần ⇒ bloc không emit lần 2 (`expectLater(bloc.stream, emitsDone)` trong 100ms).
- [ ] **Step 2:** Chạy → FAIL.
- [ ] **Step 3:** Tách `BlocBuilder` gốc thành 3 `BlocBuilder` có `buildWhen` như Interfaces (so bằng `identical` cho list, `==` cho giá trị); Scaffold không còn nằm trong builder. Presence: `if (online == state.otherOnline && lastSeen == state.otherLastSeen) return;`.
- [ ] **Step 4:** PASS + toàn bộ `test/ui/chat/` PASS.

### Task 8: Giải mã ảnh đúng cỡ hiển thị

**Files:**
- Modify: `app/lib/ui/chat/widget/message_bubble.dart:571`, `widget/conversation_row.dart:198`, `widget/chat_id_card.dart:189`, `widget/chat_sticker.dart:85`, `room/pins_page.dart:438`
- Test: `app/test/ui/chat/chat_image_cache_size_test.dart`

- [ ] **Step 1: Test hỏng:** pump từng widget với `devicePixelRatio: 3`, tìm `CachedNetworkImage` ⇒ `memCacheWidth == (w * 3).round()` (bong bóng ảnh w theo layout hiện có; avatar `size*3`; sticker theo cỡ sticker).
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** Thêm `memCacheWidth: (w * MediaQuery.devicePixelRatioOf(context)).round()` ở 5 chỗ (khuôn `resources_page.dart:426`); `ChatIdCard` không có width cố định ⇒ truyền `size` vào hàm dựng ảnh.
- [ ] **Step 4:** PASS.

### Task 9: Danh sách hội thoại dựng lười

**Files:**
- Modify: `app/lib/ui/chat/list/chat_list_page.dart:447-452` (+ chỗ dựng mảng `children`)
- Test: `app/test/ui/chat/chat_list_lazy_test.dart`

- [ ] **Step 1: Test hỏng:** 200 hội thoại giả ⇒ số `ConversationRow` trong cây sau `pump` ≤ 30; giữ nhóm "ĐÃ GHIM · n" / "GẦN ĐÂY", dòng Agent, phân trang khi cuộn cuối (gọi API trang 2 đúng 1 lần, không lặp dòng).
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** `CustomScrollView` + `SliverList(SliverChildBuilderDelegate(..., findChildIndexCallback))` trên danh sách phẳng `[_Header|_Agent|conv...]`, key dòng `ValueKey('conv_${c.id}')`; giữ `RefreshIndicator`, `controller: _listCtrl`, đệm đáy Task 4.
- [ ] **Step 4:** PASS + test Task 4 vẫn PASS.

## Phase C — Hiện ngay không vòng quay (đợt 2)

### Task 10: Lưu tạm danh sách + 30 tin cuối mỗi phòng trong ChatHub

**Files:**
- Modify: `app/lib/ui/chat/hub/chat_hub.dart`, `list/chat_list_bloc.dart` (ChatListLoad), `room/chat_room_bloc.dart:653-704` (mở phòng)
- Test: `app/test/ui/chat/chat_hub_cache_test.dart`

**Interfaces:**
- Produces trên `ChatHub`: `ChatListSnapshot? lastList(String filter)`, `void saveList(String filter, ChatListSnapshot s)`, `List<ChatMessage>? lastMessages(int conversationId)`, `void saveMessages(int conversationId, List<ChatMessage> tail)` (giữ tối đa 30 tin, tối đa 50 phòng, LRU); xoá hết khi `ChatHub` đổi người đăng nhập.
- Produces: `ChatListBloc` / `ChatRoomBloc` nhận thêm tham số `ChatHub? cache` (null = như cũ).

- [ ] **Step 1: Test hỏng** (Review Focus 5): mở danh sách lần 2 ⇒ state đầu tiên emit có `loading == false` và dữ liệu cũ, sau đó gọi API tải lại êm; API lỗi mạng ⇒ vẫn hiện dữ liệu cũ + `notice` lỗi, không kẹt loading. Phòng: lần mở 2 hiện 30 tin cũ ngay (`status == ready`), tin mới từ API trộn vào không trùng id.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** Cài như Interfaces; ghi cache sau mỗi lần tải thành công và khi nhận tin socket của phòng đang có trong cache.
- [ ] **Step 4:** PASS + `chat_hub_test.dart` cũ PASS.

### Task 11: Màn thông tin nhóm dùng lại dữ liệu phòng

**Files:**
- Modify: `app/lib/ui/chat/info/workspace_info_page.dart` (constructor dòng 37, `_load` dòng 106), nơi push trang này trong `chat_room_page.dart`
- Test: `app/test/ui/chat/workspace_info_prefill_test.dart`

- [ ] **Step 1: Test hỏng:** truyền `initialWorkspace` + `initialMembers` ⇒ dựng ngay không vòng quay, API members/workspace chỉ gọi khi kéo tải lại hoặc khi danh sách thành viên > trang đầu.
- [ ] **Step 2–4:** thêm 2 tham số tuỳ chọn `ChatWorkspace? initialWorkspace`, `List<ChatMember>? initialMembers`; phòng chat truyền từ state; PASS.

## Phase D — Dọn nhỏ (đợt 3)

### Task 12: Cờ UI phòng chat sang ValueNotifier + gọn request

**Files:** `room/chat_room_page.dart` (`setState` dòng 431, 452, 497, 501, 883, 930, 1059, 1065; `cacheExtent: 2000` dòng 1930; `_rows` ~2083), `widget/message_bubble.dart:494-525`, `hub/chat_hub.dart:420-423`, `room/chat_room_bloc.dart:1141-1160, 1639`
- Test: `app/test/ui/chat/chat_room_minor_perf_test.dart`

- [ ] **Step 1: Test hỏng:** (a) cuộn qua ngưỡng 80px ⇒ số build bong bóng = 0; (b) 1 tin đến khi phòng mở ⇒ đúng 1 `markRead` + ≤ 1 `unread-count` trong 2 giây (API giả đếm); (c) `_merge` 2.000 tin + 300 tin mới chạy < 20ms.
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** `_atBottom`, `_newBelow`, `_flashId`, `_emojiClosing`… thành `ValueNotifier` + `ValueListenableBuilder` cục bộ; `cacheExtent` 800; `_rows` nhớ theo `identical(messages)`/`unreadMarkerId`/`otherLastReadId`; mention: map `employeeId → fullname` dựng 1 lần theo `members`, `RegExp` cache theo bộ tên; `_merge` + `_appendedAtTail` dùng `Set<int>` id; bỏ `onRead → refreshUnread` (đã có socket `ConversationRead` + debounce).
- [ ] **Step 4:** PASS + toàn bộ `test/ui/chat/` PASS.

### Task 13 (phiên chính): Đo trước/sau + kiểm toàn bộ

- [ ] Xin user cho phép tạo ~300 tin `[TEST-perf]` (có 20 ảnh) vào `[e2e] Nhóm chat 837308` ở DB local; đo TRƯỚC (nhánh develop) và SAU: số request mở phòng / mở lại, thời gian tới khi thấy tin, số frame > 16ms khi cuộn (profile mode, iPhone thật), `imageCache.currentSizeBytes` sau khi cuộn hết phòng.
- [ ] Chạy lại toàn bộ luồng chat theo `app-simulator-test` (gửi/nhận, ảnh, trả lời, ghim, tìm, thông tin nhóm, push mở đúng phòng) — mỗi bước `step.sh` sạch lỗi.
- [ ] Ghi bảng trước/sau + bước FAIL đã sửa vào cuối file này; cập nhật `design.md` nếu có thông số đổi.

## Phase E — Ô soạn: xuống dòng + mở bàn phím (user báo 24/11; số đo `khao-sat.md` mục F)

### Task 14: Xuống dòng không giật

**Files:** Modify `app/lib/ui/chat/widget/composer.dart:150-190` (khối `AnimatedSize` bọc ô nhập) · Test `app/test/ui/chat/chat_composer_newline_test.dart`

- [ ] **Step 1: Test hỏng:** ô 2 dòng → gõ `\n` → sau MỖI `pump(Duration(milliseconds: 16))` trong 200ms: `getTopLeft(find.text('Dong 1'))` (dòng đầu) KHÔNG đổi y so với trước Enter quá 0.5; `EditableText` scroll offset == 0 tới khi đạt 5 dòng; khung ô nhập (`chat_composer_input` cha) cao lên đúng 1 dòng (~20.8) sau khi xong.
- [ ] **Step 2:** FAIL (hiện tại dòng đầu nhảy 1 dòng + bị cắt — khung 53→54 video).
- [ ] **Step 3:** Bỏ `AnimatedSize` quanh TextField: TextField dàn ngay đủ chiều cao; nếu giữ hiệu ứng thì chỉ cho NỀN ô (DecoratedBox) giãn theo `TweenAnimationBuilder` 120ms vẽ phía sau, chữ neo đáy, KHÔNG `ClipRect` cắt chữ.
- [ ] **Step 4:** PASS + `chat_room_keyboard_test.dart` PASS.

### Task 15: Ô soạn trượt theo bàn phím (không đứng dưới rồi nhảy)

**Files:** Modify `app/lib/ui/chat/room/chat_room_page.dart` (`didChangeMetrics` dòng 338, `Scaffold` dòng 1655, `_bottom` ~2230) · Test `app/test/ui/chat/chat_room_keyboard_follow_test.dart`

**Interfaces:**
- Produces: `final _kbFollow = ValueNotifier<double>(0)` — đệm đáy ô soạn do app điều khiển; `Scaffold(resizeToAvoidBottomInset: false)`.

- [ ] **Step 0 (phiên chính, iPhone thật bản release):** thêm log tạm trong `didChangeMetrics` đếm số giá trị inset khác nhau trong 1 lượt mở. ≥ 10 giá trị ⇒ engine đã đưa insets theo khung: Step 3 chỉ cần bám `_kbInset`. 1–2 giá trị ⇒ làm Step 3 bản "tự trượt". Ghi kết quả vào `khao-sat.md` F2, gỡ log.
- [ ] **Step 1: Test hỏng:** giả lập insets về 1 lần (0 → 336 ở khung cuối, như máy ảo): focus ô nhập ⇒ trong 8 khung đầu (`pump(16ms)`) đáy ô soạn đi lên ĐƠN ĐIỆU, không khung nào nhảy > 60pt; khi insets thật = 336 về thì đáy ô soạn = màn − 336 (±1) và không vượt quá rồi tụt lại. Giả lập insets về theo 16 khung ⇒ ô soạn bám đúng từng khung (±1).
- [ ] **Step 2:** FAIL.
- [ ] **Step 3:** Focus ô nhập ⇒ chạy `AnimationController` 250ms `Curves.easeOutCubic` đưa `_kbFollow` tới đích = `_kbLast ?? 336` (lần đầu); `didChangeMetrics` nhận insets thật ⇒ nắn đích (nếu insets đang về theo khung thì bám thẳng, dừng controller). Mất focus ⇒ trượt về 0 cùng đường cong. Khung tin (reverse list) giữ đáy theo `_kbFollow`. Bảng emoji (`_EmojiDock`) đọc `_kbFollow` thay cho `_kbInset` để đổi chỗ vẫn đứng yên (11 ca GĐ37 phải còn PASS).
- [ ] **Step 4:** PASS + `chat_room_keyboard_test.dart` (11 ca GĐ37) PASS.
- [ ] **Step 5 (phiên chính):** quay video máy ảo (bàn phím ảo bật bằng `tools/hwkb`) + iPhone thật, tách khung: ô soạn không bị bàn phím che khung nào, không bước nhảy > 1 khung; so lại `mo-ban-phim-7-khung.png`.

---

### Checkpoint — 24/11/2026 (chốt phạm vi)
Vừa hoàn thành: user CHỐT phạm vi đợt GĐ41 = Phase A–E (15 task). Thiết kế đã duyệt, kế hoạch đủ.
Đang làm dở: —
Bước tiếp theo: hỏi user cho phép code (phạm vi: TPE_APP · nhánh mới `feature/chat-tab-day-toi-uu` từ origin/develop · `app/lib/ui/chat/**` + `app/test/ui/chat/**` · không BE / migration / widget dùng chung) + chọn cách chạy (subagent / tự làm).
Blocked: tạo dữ liệu `[TEST-perf]` local (Task 13) và đo iPhone thật (Task 15 Step 0) cần user.

### Checkpoint — 24/11/2026 (code xong, CHƯA commit)
Vừa hoàn thành: code Phase A–E (Task 1–4, 6–12, 14, 15) bằng subagent + review từng task + review tổng (opus) + 1 đợt sửa cuối. 600 test chat đạt, analyze lib/ui/chat sạch. Worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-tab-day`, nhánh `feature/chat-tab-day-toi-uu` (từ origin/develop 04c028b), thay đổi để ở cây làm việc (37 file, chỉ app/lib/ui/chat + app/test/ui/chat). Sổ theo dõi + quyết định: `wt-tpe-app-tab-day/.superpowers/sdd/plan/progress.md`.
Máy ảo (debug): thanh tab đúng số đo, hiệu ứng chạy, mở lại phòng hiện ngay từ cache, ô soạn lên trước bàn phím. Dữ liệu thử: 300 tin [TEST-perf] trong nhóm 837308 (db_gop_6_11).
Bước tiếp theo: user thử trên iPhone thật bản release (độ mượt bàn phím, xuống dòng, cuộn, kính mờ) + Android 3 nút; user báo commit/push.
Blocked: số đo khung hình trước/sau trên máy ảo debug không so được (JIT/GC) — cần iPhone thật.

### Checkpoint — 24/11/2026 tối (commit + merge local)
Vừa hoàn thành: commit `48090ed` trên `feature/chat-tab-day-toi-uu` + merge origin/develop `855ac01` (thăm dò) ⇒ `b09d8d8`; develop local TPE_APP fast-forward tới `b09d8d8`. 636 test đạt, analyze sạch. Đã thử iPhone thật (release tpeDev) + Android máy ảo (debug, sửa thanh 3 nút).
Bước tiếp theo: user cho phép push origin develop (2 commit); build store khi user báo.
Blocked: —
