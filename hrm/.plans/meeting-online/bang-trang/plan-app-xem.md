# GĐ5b — App xem bảng trắng: Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Trạng thái:** 08/12/2026 CODE XONG + rà xong + thử thật Android ảo và iPhone 18 Pro ảo. Nhánh `feature/bang-trang-app-xem` (TPE_APP), 8 commit, ĐÃ PUSH + GỘP vào `develop` 08/12/2026 (`83ddc12e`). Chưa build / phát hành app.

**Goal:** Người họp bằng app TPE_APP xem được bảng trắng đang mở, theo trang chủ trì; chủ trì dùng app lật trang cho cả phòng và đóng bảng.

**Architecture:** Model Dart thuần port từ `whiteboardModel.js`; `MeetingWhiteboardController` riêng lo tải / theo trang / gói tin, `MeetingRoomController` chỉ chuyển gói sang. Vẽ bằng `CustomPainter` theo đúng công thức `whiteboardShapes.js`. Màn phòng họp thêm 2 bố cục dọc / ngang cạnh bố cục xem chia sẻ.

**Tech Stack:** Flutter 3.41.7 (FVM), `CustomPainter`, livekit_client có sẵn. Không thêm thư viện.

**Spec:** `design-app-xem.md` + bản vẽ `../hop-truc-tuyen-app.pen` (12a `KwhJx`, 12b `CPIhA`, 12c `i7v9k`, 12d `bE3EG`), ảnh `mockup-app-xem.png`.

**Nguồn port (hrm-client, `70cde32de`):** `utils/meeting/whiteboardModel.js`, `utils/meeting/whiteboardShapes.js`, `utils/meeting/whiteboardExport.js` (nền trang), `components/meeting/online/whiteboardWiring.js`, `components/meeting/online/whiteboard/wbContent.js` (ảnh, con trỏ), `wbSelection.js` `syncMoves`.

## Global Constraints

- Chỉ repo TPE_APP, nhánh mới `feature/bang-trang-app-xem` từ `origin/develop`. Không sửa hrm-api / hrm-client, không migration.
- Chỉ đụng `app/lib/ui/meeting/online/`, `meeting_online_api_service.dart`, `app/test/ui/meeting/online/`. Cần sửa widget dùng chung (`common_view/`, `custom_view/`, `base/`, `utils/`) thì dừng và hỏi.
- Chạy `fvm flutter` / `fvm dart` trong `app/`. `fvm dart analyze` không thêm lỗi (mốc 173 info, 0 warning, 0 error). Chỉ `dart format` file MỚI tạo.
- Không `make gen` (không thêm route / DI / freezed). Agent nền không build, không mở máy ảo.
- Chỉ xem: app không gửi `wb.live`, `wb.move`, `wb.laser`, không gọi API thêm / sửa / xoá hình, không gọi API mở bảng.
- Gói `wb.*` chỉ nhận từ máy chủ (`from == null`), trừ `wb.live`, `wb.live.end`, `wb.move`, `wb.move.end`, `wb.laser` chỉ nhận từ người tham gia khác mình.
- Giao diện giống bản vẽ 100%; nút có chữ phải có icon.
- Commit theo task trên nhánh riêng; không push khi user chưa cho phép.

## Review Focus

1. Mất mạng giữa lúc bảng đổi (lỡ gói) ⇒ nối lại xong phải thấy đúng bảng hiện tại. (Task 2)
2. Trang người dùng tự lật tới bị chủ trì xoá ⇒ về trang chủ trì kèm thông báo, không kẹt trang trống. (Task 2)
3. Hình sai dạng hoặc loại lạ từ bản web mới hơn ⇒ bỏ qua đúng hình đó, các hình khác vẫn vẽ. (Task 3)
4. Trang trống hoặc chỉ có 1 chấm ⇒ thu vừa khung không chia cho 0, không phóng vô cực. (Task 3)
5. Gói nét đang vẽ tới dồn dập ⇒ chỉ lớp nét động vẽ lại, hình đã lưu và cả màn phòng họp không dựng lại theo từng gói. (Task 4)

---

### Task 1: Model + API

**Files:**
- Create: `app/lib/ui/meeting/online/whiteboard/whiteboard_model.dart`
- Modify: `meeting_online_api_service.dart`, `meeting_online_models.dart` (`MeetingOnlineJoin`)
- Test: `app/test/ui/meeting/online/whiteboard_model_test.dart`, `meeting_online_api_service_test.dart`, `meeting_online_models_test.dart`

**Interfaces — Produces:**
- `class WbItem { int id; String clientUid, identity, displayName, kind; Map<String, dynamic> data; int pageId, z, version; }` + `static WbItem? tryParse(dynamic)`
- `class WbPage { int id, position; String? name; String background; }`
- `class WbState { bool open; int? pageId, currentPageId; List<WbPage> pages; List<WbItem> items; Map<int, String> images /* id ⇒ url */; Set<String> banned; }` + `WbState.fromJson`
- `class WbLive { String identity, strokeUid, kind; Map<String, dynamic> data; int at; }` · `class WbMove { String identity; List<WbMoveItem> items; int at; }` · `class WbMoveItem { int id, version; double x, y, scaleX, scaleY, rotation; }` · `class WbLaser { String identity; double x, y; int at; }`
- `class WhiteboardModel { WhiteboardModel({required String self, int Function()? nowMs}); }` với getter `open`, `pageId`, `currentPageId`, `pages`, `items` (đã xếp z rồi id), `images`, `lives`, `moves`, `lasers`, `itemsVersion`, `liveVersion` và method `beginLoad()`, `bool load(WbState)` (true = phải GET lại), `abortLoad()`, `applyServer(Map)`, `applyLive(String from, Map)`, `endLive(String from, String uid)`, `applyMove(String from, Map)`, `endMove(String from)`, `applyLaser(String from, Map)`, `dropPeer(String)`, `addImages(Map<int, String>)`, `bool prune()` (bỏ nét động quá hạn, true = có đổi).
- API: `Future<WbState> whiteboard(int meetingId, {int? pageId})` GET `/online/whiteboard` (query `page_id`) · `Future<void> whiteboardClose(int meetingId)` POST `…/close` · `Future<({List<WbPage> pages, int? currentPageId})> whiteboardCurrentPage(int meetingId, int pageId)` POST `…/pages/{pageId}/current` · `Future<Map<int, String>> whiteboardImageLinks(int meetingId, List<int> ids)` GET `…/images?ids=1,2`
- `MeetingOnlineJoin.whiteboardOpen` đọc `whiteboard_open`, mặc định false.

- [x] **Step 1: Viết test đỏ** (mỗi dòng 1 `test`):
  - `hình xếp theo z rồi id` — thêm id 3 z 1, id 1 z 2, id 2 z 1 ⇒ `[2, 3, 1]`
  - `version thấp hơn không đè` — cập nhật version 2 rồi version 1 ⇒ giữ dữ liệu version 2
  - `gói thêm tới sau gói xoá không dựng lại hình` — `wb.item.removed{id:5}` rồi `wb.item.added` id 5 ⇒ `items` rỗng
  - `bỏ hình của trang khác` — đang xem trang 1, thêm hình `page_id: 2` ⇒ `items` rỗng
  - `gói tới lúc đang tải được áp sau khi tải` — `beginLoad`, `wb.item.added` id 9, `load(state không có 9)` ⇒ có 9, trả false
  - `bảng đóng giữa lúc tải mà state còn mở ⇒ phải tải lại` — `load` trả true
  - `wb.cleared chỉ xoá trang đó`
  - `nét động sai bị bỏ` — màu `red`, width 3, kind `note`, số điểm lẻ, 4002 số ⇒ `lives` rỗng cả 5
  - `nét động mất khi hình thật tới` — cùng identity + client_uid
  - `hình đang kéo hết hạn sau 3000 ms`, `con trỏ hết hạn sau 2000 ms` (qua `nowMs` giả + `prune()`)
  - `người bị cấm vẽ: bỏ live / move / laser`
  - `WbItem.tryParse thiếu id hoặc data không phải Map ⇒ null`; `images rỗng là [] hoặc {} đều đọc được`
  - API: đúng method + đường dẫn 4 hàm; join thiếu `whiteboard_open` ⇒ false
- [x] **Step 2: Chạy, thấy đỏ:** `fvm flutter test test/ui/meeting/online/whiteboard_model_test.dart`
- [x] **Step 3: Viết model + API**, port theo `whiteboardModel.js` (hàng đợi lúc tải, `gone`, điều kiện tải lại).
- [x] **Step 4: Chạy 3 file test ⇒ xanh; analyze file đã sửa.**
- [x] **Step 5: Commit** `feat(bang-trang): app — model và API xem bảng`

### Task 2: Điều khiển bảng + nối vào phòng họp

**Files:**
- Create: `app/lib/ui/meeting/online/whiteboard/meeting_whiteboard_controller.dart`
- Modify: `meeting_room_controller.dart` (`join`, `_onMedia`, `_onData`, `_setActingHost`, `_resetSession`, `_goOut`, `dispose`)
- Test: `app/test/ui/meeting/online/meeting_whiteboard_controller_test.dart`, `meeting_room_controller_test.dart`

**Interfaces:**
- Consumes: `WhiteboardModel`, `WbState`, 4 hàm API của Task 1.
- Produces:
  - `class MeetingWhiteboardController extends ChangeNotifier { MeetingWhiteboardController({required MeetingOnlineApiService api, required int meetingId, required String self, required bool openHint, required bool Function() isHost, required void Function(String) onNotice, int Function()? nowMs}); }`
  - getter `model`, `open`, `loading`, `loadFailed`, `following`, `busy`, `page`, `hostPage` (`WbPage?`), `canPrev`, `canNext`; `final ValueNotifier<int> liveTick`
  - method `Future<void> load({int? pageId})`, `void connected()`, `void resync()`, `bool onData(Map<String, dynamic>, String? from)`, `void peerLeft(String)`, `void hostChanged()`, `Future<MeetingOnlineError?> go(int pageId)`, `void follow()`, `Future<MeetingOnlineError?> close()`, `void askImage(int id)`
  - `MeetingRoomController.whiteboard` → `MeetingWhiteboardController?` (null khi chưa vào phòng)
  - `notifyListeners` chỉ khi mở / đóng, trang, hình đã lưu, trạng thái tải đổi. Nét động, hình đang kéo, con trỏ chỉ tăng `liveTick`.

- [x] **Step 1: Viết test đỏ:**
  - `vào phòng luôn GET bảng 1 lần`, `join báo bảng mở ⇒ open = true trước khi GET xong`
  - `GET lỗi ⇒ giữ open theo join, nối xong tải lại đúng 1 lần`
  - `bảng mở khi pageId còn null ⇒ tải lại`
  - `nối lại mạng ⇒ GET lại bảng` (bắn `MeetingMediaReconnected`, GET lần 2 trả bảng đã thêm hình ⇒ `items` có hình đó)
  - `gói wb.closed do người tham gia gửi bị bỏ`, `wb.live không có người gửi bị bỏ`
  - `theo chủ trì: wb.pages.changed đổi trang ⇒ tự GET trang mới`
  - `tự lật ⇒ following = false, chủ trì lật tiếp thì trang mình đứng yên`, `follow() ⇒ về trang chủ trì`
  - `trang đang tự xem bị xoá ⇒ về trang chủ trì + báo "Trang bạn đang xem đã bị xoá."`
  - `chủ trì go() ⇒ gọi API current 1 lần, không có chế độ tự lật`, `vừa nhận quyền chủ trì ⇒ following = true`
  - `go() lỗi ⇒ trả MeetingOnlineError và tải lại bảng`
  - `lật nhanh 2 lần ⇒ chỉ kết quả lần cuối được áp` (2 `Completer`, trả ngược thứ tự)
  - `20 gói wb.live ⇒ 0 lần notifyListeners, liveTick tăng`
  - `askImage gom id trong 50 ms thành 1 lần gọi; lỗi thì lần sau hỏi lại được`
  - phòng họp: `rời phòng ⇒ whiteboard = null, không còn hẹn giờ`; các ca `chat.message`, `host.changed` cũ vẫn xanh
- [x] **Step 2: Chạy, thấy đỏ.**
- [x] **Step 3: Viết controller** theo `whiteboardWiring.js` (`wbLoad` có số thứ tự và tối đa `WB_LOAD_TRIES` lần, `wbDead`, `wbAfterPages`, `wbLoadError`). Hẹn giờ `prune()` 500 ms chỉ chạy khi đang có nét động.
- [x] **Step 4: Nối vào `MeetingRoomController`:** `_onData` đưa gói cho `whiteboard.onData` TRƯỚC dòng `if (from != null) return;`, nhận rồi thì dừng.
- [x] **Step 5: Chạy cả thư mục test họp ⇒ xanh; analyze.**
- [x] **Step 6: Commit** `feat(bang-trang): app — theo bảng và trang chủ trì`

### Task 3: Vẽ hình

**Files:**
- Create: `app/lib/ui/meeting/online/whiteboard/whiteboard_painter.dart`
- Test: `app/test/ui/meeting/online/whiteboard_painter_test.dart`

**Interfaces:**
- Consumes: `WbItem`, `WbLive`, `WbMoveItem`, `WbLaser`.
- Produces:
  - `Rect? wbItemBox(String kind, Map<String, dynamic> data)` · `Rect? wbPageBox(Iterable<WbItem>)`
  - `Matrix4 wbFit(Rect? box, Size view, {EdgeInsets inset = EdgeInsets.zero})` — lề 40 quanh hình như bản xuất web, phóng tối đa 1.5, `null` ⇒ ma trận đơn vị
  - `bool wbPaintItem(Canvas, String kind, Map<String, dynamic> data, {ui.Image? image, WbMoveItem? move})` — false = bỏ qua vì sai dạng
  - `void wbPaintBackground(Canvas, String background, Rect visible)` · `void wbPaintLaser(Canvas, List<WbLaser>, String name, double scale, int nowMs)`

Giá trị cố định (lấy nguyên từ `whiteboardShapes.js`):

| Thứ | Giá trị |
|---|---|
| Cỡ chữ theo width 2 / 4 / 8 / 14 | 16 / 24 / 36 / 56 |
| Dòng chữ | chân dòng i = trên + fs + i × 1.2 × fs |
| Bút dạ | width × 4, độ đục 0.4 |
| Đầu mũi tên | dài 4 × width, mở 30° mỗi bên |
| Nét `dash` / `dot` | [3w, 2.5w] đầu vuông / [0, 2w] đầu tròn |
| Nền `light` / `solid` | màu, độ đục 15% (`26`) / 100% |
| Sao · bong bóng · chữ nhật bo | trong 0.45 · thân 0.78h · min(24, 0.2 × cạnh ngắn) |
| Lề chữ khung / ô bảng | 10 / 6 |
| Lưới nền | 24; chấm `#cbd5e1` 2×2, kẻ `#e2e8f0` |
| Con trỏ | `#e5484d`, bán kính 6 và quầng 14 (đục 0.25), chia theo tỉ lệ phóng |

- [x] **Step 1: Viết test đỏ** (đọc điểm ảnh qua `PictureRecorder` → `toImage`):
  - `đủ 17 loại hình và hình 1 điểm đều vẽ ra điểm ảnh` — lặp pen, marker, line, arrow, arrow2, polyline, rect, rrect, ellipse, triangle, diamond, star, callout, note, image, table, text và hình 1 điểm
  - `hình sai dạng ⇒ false, không ném` — kind `hologram`, width 3, màu `red`, `points` null, rect 3 số, bảng thiếu `cells`
  - `rect xoay 90°: hộp bao đổi rộng thành cao` — `[0,0,100,20]` width 2 ⇒ rộng 22, cao 102, sai số 0.01
  - `chữ trên nền đặc: nền đậm chữ trắng, nền sáng chữ đen`
  - `chữ dùng lines trong dữ liệu, không tự ngắt lại`
  - `hình đang kéo chỉ áp khi đúng version`
  - `wbFit: trang trống ⇒ đơn vị; 1 chấm ⇒ tỉ lệ 1.5, không NaN; có inset dưới 80 ⇒ mọi góc hộp nằm trên mép 80`
- [x] **Step 2: Chạy, thấy đỏ.**
- [x] **Step 3: Viết hàm vẽ.** Phông: iOS `Arial`; Android không có Arial ⇒ phông mặc định, mỗi dòng rộng hơn khung thì co ngang cho vừa. Ảnh chưa có ⇒ khung `#e2e8f0`.
- [x] **Step 4: Chạy ⇒ xanh; analyze; commit** `feat(bang-trang): app — vẽ các loại hình của bảng`

### Task 4: Khung xem bảng

**Files:**
- Create: `app/lib/ui/meeting/online/whiteboard/meeting_whiteboard_view.dart`
- Test: `app/test/ui/meeting/online/meeting_whiteboard_view_test.dart`

**Interfaces:**
- Consumes: `MeetingWhiteboardController`, hàm vẽ Task 3.
- Produces:
  - `MeetingWhiteboardView({required MeetingWhiteboardController controller, required String Function(String identity) nameOf, EdgeInsets inset, ValueChanged<double>? onScale})`
  - `MeetingWhiteboardPager({required MeetingWhiteboardController controller, required void Function(MeetingOnlineError) onError})`, `MeetingWhiteboardFollowStrip({required MeetingWhiteboardController controller})`
  - Key: `meeting_whiteboard`, `meeting_wb_prev`, `meeting_wb_next`, `meeting_wb_follow`, `meeting_wb_retry`

- [x] **Step 1: Viết test đỏ:**
  - `mở bảng và đổi trang ⇒ thu vừa khung; thêm hình thì giữ nguyên chỗ đang xem`
  - `xoay màn (đổi cỡ khung) ⇒ thu vừa lại`
  - `chạm 2 lần ⇒ vừa khung`, `chụm phóng ⇒ onScale báo tỉ lệ`
  - `20 gói nét động ⇒ lớp hình đã lưu vẽ lại 0 lần` (đếm ở painter)
  - `tự lật ⇒ dải "Chủ trì ở trang 2" + "Về trang chủ trì"; bấm thì mất dải`
  - `trang đầu: nút lùi khoá; trang cuối: nút tới khoá; 1 trang: không có nút lật`
  - `tải lỗi và chưa có hình ⇒ câu lỗi + nút Thử lại gọi load()`
- [x] **Step 2: Chạy, thấy đỏ.**
- [x] **Step 3: Viết widget:** 2 `RepaintBoundary` chồng nhau (hình đã lưu / nét động) dưới chung một `TransformationController`; lớp động nghe `liveTick`. Hình đang bị kéo được vẽ ở lớp động, lớp dưới bỏ qua nó. Ảnh tải bằng `NetworkImage` với địa chỉ ghép từ `BuildConfig.flavor.apiDomain`. Link ký là đường dẫn tương đối của API: kiểm cách ghép bằng 1 link thật trước khi chốt. Link hỏng thì `askImage` 1 lần.
- [x] **Step 4: Chạy ⇒ xanh; analyze; commit** `feat(bang-trang): app — khung xem bảng`

### Task 5: Đưa vào màn phòng họp

**Files:**
- Modify: `ui/meeting_online_room_page.dart` (`_room`, `_showMore`, `_boardPortrait` và `_boardLandscape` mới)
- Test: `app/test/ui/meeting/online/meeting_room_ui_test.dart`

**Interfaces:** Consumes: widget Task 4, `MeetingRoomController.whiteboard`. Key mới: `meeting_board_portrait`, `meeting_board_landscape`, `meeting_more_wb_close`.

- [x] **Step 1: Đọc bản vẽ 12a–12d bằng Pencil MCP**, ghi chữ, màu, cỡ, khoảng cách thật vào đầu task.
- [x] **Step 2: Viết test đỏ:**
  - `bảng mở ⇒ bố cục bảng dọc; đóng ⇒ về lưới`
  - `bảng mở khi có người chia sẻ ⇒ hiện bảng; đóng bảng ⇒ lại thấy chia sẻ`
  - `màn ngang ⇒ bố cục ngang, hình không nằm dưới thanh nút`
  - `bảng mở thì được xoay ngang, đóng thì về dọc`
  - `menu Thêm: chủ trì + bảng mở có "Đóng bảng trắng"; người thường không; bảng đóng không`
  - `đóng bảng lỗi ⇒ hiện câu lỗi, bảng còn nguyên`
  - `rộng 320 / 360 / 393: không tràn`
  - `thu nhỏ và PiP vẫn hiện video khi bảng mở`
- [x] **Step 3: Chạy, thấy đỏ.**
- [x] **Step 4: Viết 2 bố cục** theo khuôn `_sharePortrait` / `_shareLandscape`; điều kiện xoay thành `(sharing || board) && current`.
- [x] **Step 5: Chạy TOÀN BỘ `test/ui/meeting/online/` ⇒ xanh; analyze ≤ 173 info.**
- [x] **Step 6: Commit** `feat(bang-trang): app — bảng trắng trong phòng họp`

### Task 6: Thử thật trên máy ảo (phiên chính làm, không giao agent nền)

Theo skill `app-simulator-test`. Web mở bằng Playwright ở phòng local, app flavor `tpeLocal`. Hỏi user trước nếu phải đổi server đang dùng.

- [x] Vẽ đủ loại hình + ảnh + bảng kẻ trên web, so ảnh app với web từng loại
- [x] Nét đang vẽ, kéo hình, con trỏ hiện trên app; đóng / mở bảng từ web
- [x] Chủ trì web lật trang ⇒ app theo; app tự lật ⇒ dải nhắc; về trang chủ trì
- [x] App làm chủ trì: lật trang ⇒ web theo; Đóng bảng trắng ⇒ web đóng
- [x] Xoay ngang, phóng, kéo, chạm 2 lần; thu nhỏ rồi mở lại; tắt mạng rồi nối lại
- [x] Trang ~500 hình: kéo và phóng có giật không, ghi số đo khung hình
- [x] So ảnh app với 12a–12d; `run.log` không có lỗi Flutter mới
- [x] Máy Android: ghi rõ đã thử hay chưa (phông chữ khác iOS)
- [x] Ghi checkpoint vào file này

## Ngoài phạm vi

Vẽ trên app, mở bảng từ app, khay ảnh nhỏ các trang, ảnh bảng trên phiếu Meeting của app, bảng trong PiP.

### Checkpoint — 08/12/2026 00:00
Vừa hoàn thành: 6 task + lượt rà cuối (sửa 5 điểm). Test họp trực tuyến 275/275; 7 ca chat fail có sẵn ở bản gốc 1991006f.
Thử thật: Android ảo API 35 đủ kịch bản Task 6 (18 hình, nét động, kéo, con trỏ, lật trang 2 chiều, chủ trì đóng bảng, xoay, phóng, chạm 2 lần, thu nhỏ, mất mạng). iPhone 18 Pro ảo iOS 27.2: xem, con trỏ, xoay, kéo, chụm, lật trang, về trang chủ trì. Chạm 2 lần trên iPhone CHƯA thử được: công cụ chạm cách nhau 340 ms, quá ngưỡng 300 ms của Flutter.
Đo khung (debug, Android ảo): kéo trang 4 hình TB 28,6 ms; trang 501 hình TB 22,3 ms.
Để lại: M4 lật trang đúng lúc nối lại bị bỏ; M5 bấm Đóng bảng lúc đang lật trang không phản hồi; M6 câu báo tải lỗi đè lên hình cũ; M7 nhận gói của người chưa có trong danh sách như của máy chủ (có từ trước); M8, M9 phòng thủ dữ liệu lạ.
Bước tiếp theo: user bấm thử trên Device Hub ⇒ hỏi push + merge develop. Dọn: phòng thử 38625 (DB db_gop_6_11), dòng meeting_employees 60206, hình + ảnh của phòng.
Blocked:

### Checkpoint — 08/12/2026 00:20
Vừa hoàn thành: sửa nốt lỗi nhỏ M4–M7, M9 (commit 83ddc12e), test họp trực tuyến 283/283, cả app 2135 đạt / 7 fail có sẵn ở chat. M8 (wbItemBox thiếu try/catch) kiểm lại không phải lỗi: mọi trường đã được kiểm trước khi dùng.
M7: app nghe thẳng EngineDataPacketReceivedEvent (phần nội bộ của livekit_client 2.13.2, pubspec khoá đúng bản) ⇒ nâng thư viện thì kiểm lại chỗ này trong livekit_meeting_media.dart. Web còn lỗi tương tự, chưa sửa.
Thử thật iPhone ảo sau khi sửa: đổi trang, chat (gói máy chủ), con trỏ (gói người khác) đúng. Khung "Không tải được" nền trắng mới kiểm bằng test giao diện.
Đã dọn: phòng thử 38625, máy ảo, trình duyệt thử.
Bước tiếp theo: user cho phép ⇒ push nhánh + gộp vào `develop` (develop chưa có commit mới).
Blocked:

### Checkpoint — 08/12/2026 (gộp develop)
Vừa hoàn thành: push nhánh + gộp thẳng (fast-forward) vào `develop` 83ddc12e.
Bước tiếp theo: build + phát hành app khi user yêu cầu; web: sửa gói tin của người vừa vào phòng bị coi là của máy chủ; K3 đo tải; P2b.
Blocked:
