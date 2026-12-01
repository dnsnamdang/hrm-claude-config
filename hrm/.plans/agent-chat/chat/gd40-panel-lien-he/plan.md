# GĐ40 — Panel liên hệ: ảnh thẻ nhân viên + chức danh xanh ngọc + dòng thoáng — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Danh sách hội thoại chat (web + app) dùng ảnh "thẻ nhân viên" có bóng màu, dòng chức danh xanh ngọc nhỏ hơn tin, các dòng có vạch mờ + đệm rộng; ảnh nhóm hiện số thành viên.

**Architecture:** BE thêm `member_count` vào mọi item do `ConversationService::present()` trả về, đếm bằng 1 query gộp. Web tạo component mới `ChatIdCard.vue`, chỉ dùng ở `ConversationRow` và đầu khung `ChatPane`. Mọi chỗ khác vẫn giữ `ChatAvatar`. App làm widget tương đương `ChatIdCard` (Flutter), thay `ChatAvatar` ở `ConversationRow` và đầu phòng chat.

**Tech Stack:** Laravel 8 / PHPUnit · Nuxt 2 (Vue 2) + Playwright e2e · Flutter (TPE_APP).

**Spec:** `HRM/.plans/agent-chat/chat/gd40-panel-lien-he/design.md` · mockup bản chốt `mockup-v2.html` (cột C).

**Nhánh (chốt khi user cho phép code):** api + client tách `origin/gop_db` → `gop_db-chat-panel-lien-he`. App tách `origin/develop` → `feature/chat-panel-lien-he`. Không migration, không seeder.

## Global Constraints

- Thẻ cá nhân 44×50, bo 10px. Phần ảnh cao 36px. Dải mã phòng cao 14px, nền `#1f2937`, chữ trắng 8.5px đậm, letter-spacing .4px, không có "…" (cắt `clip`). Không có mã phòng thì ảnh phủ kín 50px.
- Bóng kiểu A: `box-shadow: 0 4px 10px -3px <màu đậm>` trên khung thẻ; phần ảnh có `inset 0 1px 0 rgba(255,255,255,.25)`; chữ viết tắt có `text-shadow: 0 1px 1px rgba(0,0,0,.12)`.
- Nền khi không có ảnh: `linear-gradient(135deg, from, to)`, cặp màu chọn theo seed trong 8 cặp: `#34d399/#0d9488 · #60a5fa/#4f46e5 · #c084fc/#7c3aed · #fbbf24/#ea580c · #fb7185/#e11d48 · #38bdf8/#0369a1 · #a3e635/#16a34a · #f472b6/#9333ea`. Màu bóng = `to`.
- Chấm trực tuyến: góc TRÊN phải thẻ (right/top −3px), 12px, `#22c55e`, viền 2px màu nền cột.
- Thẻ nhóm: 2 thẻ nền nghiêng 8° (opacity .45) và 4° (opacity .7). Thẻ trước 40×46 ghi chữ viết tắt tên nhóm (13px đậm) + dòng "`n` người" (8.5px). Không có `member_count` thì chỉ ghi chữ viết tắt.
- Dòng chức danh: 11.5px / line-height 16px, màu `#0e8f7e`, icon `ri-briefcase-4-line` 11px ở đầu dòng. CHỈ in chức danh (`title_name`), không in mã phòng. Một dòng, dài thì "…".
- Dòng hội thoại: `border-bottom: 1px solid #eef1f4` (dòng cuối không có viền), padding `14px 12px`, `min-height: 76px`, bỏ `border-radius` và `margin` giữa các dòng. Dòng đang mở giữ nền `#e6f5f1` và vạch teal.
- Phạm vi: CHỈ `ConversationRow` + đầu khung 1–1 của `ChatPane` (web), `ConversationRow` + đầu phòng chat (app). Không đổi `ChatAvatar` dùng chung.
- Giữ nguyên testid `chat-avatar-online`, `chat-avatar-img`, `chat-conv-sub-{id}`, `chat-head-avatar`, `chat-head-sub`, cùng các class `.cr__title`, `.cr__company`, `.cr__line1`, `.cr__preview` (e2e cũ đang dựa vào).

## Review Focus

1. NV có ảnh nhưng URL lỗi hoặc giá trị rác (`e2e.png`): phải rơi về nền gradient + chữ viết tắt như `ChatAvatar.usable()/markBroken()`, không hiện khung ảnh vỡ. Ca ở Task 3 / Task 6.
2. Mã phòng dài (`CTV_NV`, `TTGPKT`, mã 10 ký tự): dải không tràn khỏi thẻ, không xuống dòng. Ca ở Task 6 (đo `scrollWidth`/rect) và Task 7.
3. NV không có phòng, hoặc đã nghỉ việc: thẻ phủ kín, không có dải trống. Ca ở Task 6 và Task 7.
4. Item nhóm thiếu `member_count` (bản ghi do socket đẩy vào trước khi tải lại): không hiện "undefined người" / "null người". Ca ở Task 3 / Task 7.
5. Cột thu gọn (68px, chỉ hiện ảnh): thẻ 44×50 nằm giữa, chấm đỏ chưa đọc vẫn ở góc, không tràn ngang. Ca ở Task 6.

---

### Task 1: API — `member_count` trong danh sách hội thoại

**Files:**
- Modify: `hrm-api/Modules/Assign/Services/Chat/ConversationService.php` (`present()` dòng ~382–460; `detail()` dòng ~230–231 bỏ query đếm trùng)
- Test: `hrm-api/Modules/Assign/Tests/Feature/Workspace/ChatApiTest.php`

**Interfaces:**
- Produces: mỗi item của `GET /api/v1/assign/chat/conversations` (và detail) có `member_count`: `int` với nhóm (đếm `chat_conversation_members` có `left_at IS NULL`), `null` với 1–1.

- [ ] **Step 1: Viết test đỏ** `test_danh_sach_hoi_thoai_tra_so_thanh_vien`. Dùng `group()` (ME + others[0]), lấy row trong `GET /conversations` ⇒ `assertSame(2, $row['member_count'])`. Thêm others[1] qua API thêm thành viên của workspace (cùng route test `test_nguoi_ngoai_va_nguoi_bi_bot_bi_403` đang dùng) ⇒ tải lại ⇒ 3. Set `left_at = now()` cho others[1] bằng DB ⇒ 2. Hội thoại 1–1 (`/direct/{others[2]}/messages`) ⇒ `assertNull($row['member_count'])`. Detail của nhóm ⇒ cũng 2.
- [ ] **Step 2: Chạy, phải đỏ.** `php artisan test --filter test_danh_sach_hoi_thoai_tra_so_thanh_vien` → FAIL "Undefined index: member_count".
- [ ] **Step 3: Cài `private function memberCounts(array $spaceIds): array`** (map conversation_id ⇒ int). Một câu `ChatConversationMember::query()->whereIn('conversation_id', …)->whereNull('left_at')->groupBy('conversation_id')->selectRaw('conversation_id, COUNT(*) c')`. Gọi 1 lần trong `present()` cạnh `spaceAvatarIds`. Item thêm `'member_count' => $isSpace ? ($memberCounts[$r->id] ?? 0) : null`. Xoá 2 dòng đếm riêng trong `detail()`.
- [ ] **Step 4: Chạy lại test mới + cả `ChatApiTest`, `ChatProfileTest`, `ChatGiaoDienTest`** → PASS.
- [ ] **Step 5: Commit** `feat(chat): danh sách hội thoại trả member_count (GĐ40)`.

### Task 2: Web — màu gradient theo seed

**Files:**
- Modify: `hrm-client/utils/chat/chatFormat.js` (cạnh `avatarColor`, dòng ~72)

**Interfaces:**
- Produces: `export function avatarGradient(seed) → { from: string, to: string }`. Seed băm giống `avatarColor` (số thì dùng số, chuỗi thì cộng mã ký tự), lấy theo 8 cặp ở Global Constraints. Cùng seed thì luôn ra cùng cặp.

- [ ] **Step 1: Cài hàm + hằng `AVATAR_GRADIENTS`.** Client không có unit test, nên hàm được kiểm qua e2e Task 6: cùng `employee_id` thì cùng màu ở danh sách và ở đầu khung.
- [ ] **Step 2: Commit** cùng Task 3.

### Task 3: Web — component `ChatIdCard.vue`

**Files:**
- Create: `hrm-client/components/chat/ChatIdCard.vue`

**Interfaces:**
- Consumes: `avatarGradient`, `initials` (`utils/chat/chatFormat`).
- Produces: `<ChatIdCard>` với props `name: String`, `seed: [Number,String]`, `image: String|null`, `dept: String|null` (mã phòng), `online: Boolean`, `group: Boolean`, `memberCount: Number|null`. Root class `chat-idc`, thẻ cá nhân có class `chat-idc__card`, dải `chat-idc__dept` (data-testid `chat-idc-dept`), thẻ nhóm `chat-idc__stack`, dòng người `chat-idc__count` (data-testid `chat-idc-count`). Chấm trực tuyến `data-testid="chat-avatar-online"`, ảnh `data-testid="chat-avatar-img"`.

- [ ] **Step 1: Dựng template + style** theo Global Constraints, copy từ cột C trong `mockup-v2.html`. Ảnh dùng `object-fit: cover` phủ phần 36px (hoặc 50px khi không có `dept`). Logic `usable()/markBroken()` chép từ `ChatAvatar.vue`. `memberCount` không phải số > 0 thì không render `chat-idc__count`.
- [ ] **Step 2: Commit** `feat(chat): ChatIdCard — ảnh thẻ nhân viên (GĐ40)` (gồm Task 2).

### Task 4: Web — `ConversationRow` dùng thẻ + dòng mới

**Files:**
- Modify: `hrm-client/components/chat/ConversationRow.vue`

**Interfaces:**
- Consumes: `ChatIdCard` (Task 3); `c.member_count` (Task 1); `c.other.department_code`, `c.other.title_name`.

- [ ] **Step 1: Thay 2 `ChatAvatar`.** Nhóm: `<ChatIdCard group :name="c.title" :seed="c.id" :member-count="c.member_count">`. 1–1: `:dept="c.other && c.other.department_code"`, giữ `seed`/`image`/`online` như cũ. `cr__dot` (chấm đỏ lúc thu gọn) giữ nguyên.
- [ ] **Step 2: Dòng chức danh.** `titleLine` đổi thành chỉ `c.other.title_name` (trim), nhóm thì ''. Dòng `.cr__role` thêm `<i class="ri-briefcase-4-line">`, style theo Global Constraints. Giữ testid `chat-conv-sub-{id}`.
- [ ] **Step 3: Style dòng.** `.cr` bỏ `height: 66px`, `margin`, `border-radius`, thay bằng `min-height: 76px; padding: 14px 12px; border-bottom: 1px solid #eef1f4`, `.cr:last-child { border-bottom: 0 }`. `.cr__line2 { margin-top: 4px }`. `.cr--collapsed` giữ `justify-content: center; padding: 14px 0`.
- [ ] **Step 4: Commit** `feat(chat): dòng hội thoại — thẻ nhân viên, chức danh xanh ngọc, vạch mờ (GĐ40)`.

### Task 5: Web — đầu khung 1–1 `ChatPane`

**Files:**
- Modify: `hrm-client/components/chat/ChatPane.vue` (header dòng ~10–45, `headSub()` dòng ~370)

- [ ] **Step 1: Đổi ảnh đầu khung.** Khi `!isSpace`, thay `ChatAvatar` bằng `ChatIdCard` (`dept = other.department_code`), giữ `data-testid="chat-head-avatar"` và `@click.native.stop="openHeadProfile"`. Nhóm giữ `ChatAvatar` vuông như cũ, vì đầu khung nhóm do màn nhóm dựng.
- [ ] **Step 2: `headSub()`** = `[o.title_name, o.department_code || o.department_name, tên công ty nếu khác công ty đang làm, 'Đã nghỉ việc' nếu nghỉ]` nối bằng ` · `. Phần chức danh bọc span màu `#0e8f7e` (class `cp__head-title-name`). Dòng trạng thái trực tuyến vẫn đứng đầu như cũ.
- [ ] **Step 3: Commit** `feat(chat): đầu hội thoại 1–1 dùng thẻ nhân viên + chức danh (GĐ40)`.

### Task 6: Web — e2e

**Files:**
- Create: `HRM/e2e/tests/assign/chat-panel-lien-he.spec.ts`
- Modify: `HRM/e2e/tests/assign/chat-chuc-danh.spec.ts` (CD1), `HRM/e2e/tests/assign/chat-bo-sung.spec.ts` (đoạn đo chấm trực tuyến, dòng ~134–141)

- [ ] **Step 1: Sửa CD1.** Chữ = `bTitle` (không còn mã phòng). Màu `rgb(14, 143, 126)`, cỡ `11.5px`, có `i.ri-briefcase-4-line`.
- [ ] **Step 2: Sửa chat-bo-sung.** Chấm trực tuyến ở dòng hội thoại đo theo `.chat-idc__card`: `{ dx: -3, dy(top): -3, bg: 'rgb(34, 197, 94)', w: 12 }`, tức góc trên phải. Đo ở đầu khung giữ theo chuẩn mới cùng khuôn.
- [ ] **Step 3: Spec mới, các ca PL1–PL6** (NV 13, đo DOM):
  - PL1: dòng 1–1 có thẻ 44×50, `chat-idc-dept` text = `department_code`, dải nằm trọn trong thẻ (`scrollWidth`/rect).
  - PL2: dòng có `border-bottom` `1px solid rgb(238, 241, 244)`, padding `14px 12px`, cao ≥ 76. Dòng cuối không có viền.
  - PL3: nhóm có `chat-idc-count` = `${member_count} người` (lấy số từ API). Patch store một nhóm bỏ `member_count` ⇒ không còn `chat-idc-count`, không có chữ "undefined"/"null".
  - PL4: ảnh lỗi (chặn route ảnh trả 404) ⇒ không có `chat-avatar-img`, hiện chữ viết tắt. NV không có `department_code` ⇒ không có `chat-idc-dept`.
  - PL5: bấm thu gọn cột ⇒ thẻ nằm giữa cột 68px (lệch tâm ≤ 1px), không tràn ngang.
  - PL6: mở hội thoại 1–1 ⇒ `chat-head-avatar` là thẻ, `chat-head-sub` chứa `title_name` màu `rgb(14, 143, 126)`.
- [x] **Step 4: Chạy spec mới + toàn bộ `tests/assign/chat-*`** (bật socket :8895, Node 20). Đọc dòng tổng kết (chế độ serial: "did not run" ≠ đạt).
- [ ] **Step 5: Commit** spec e2e cùng client (e2e nằm ngoài repo thì ghi lại vào plan).

### Task 7: App TPE_APP — thẻ nhân viên ở danh sách + đầu phòng chat

**Files:**
- Create: `app/lib/ui/chat/widget/chat_id_card.dart`
- Modify: `app/lib/ui/chat/widget/conversation_row.dart` (thay `ChatAvatar(conversation: c)` dòng ~285; dòng chức danh ~232–238; khung dòng `ChatDimens.rowHeight` ~162/269), `app/lib/ui/chat/room/chat_room_page.dart:1767`, `app/lib/ui/chat/chat_theme.dart` (màu `roleText = Color(0xFF0E8F7E)`, kích thước thẻ)
- Test: `app/test/ui/chat/chat_id_card_test.dart` (mới), `app/test/ui/chat/conversation_row_test.dart`

**Interfaces:**
- Consumes: `ChatConversation.memberCount` (đã parse `member_count`), `ChatPerson.titleName`, `ChatPerson.departmentCode`.
- Produces: `ChatIdCard({required ChatConversation conversation, double width = 44, double height = 50})`. Ảnh `CachedNetworkImage`, lỗi thì rơi về gradient + chữ viết tắt (dùng lại `ChatAvatar.initials`).

- [ ] **Step 1: Viết test đỏ** `chat_id_card_test.dart`, 5 ca:
  - 1–1 có `departmentCode` ⇒ thấy text mã phòng.
  - Không có mã phòng ⇒ không có dải.
  - Nhóm `memberCount: 6` ⇒ thấy "6 người".
  - Nhóm `memberCount: null` ⇒ không có chữ "người".
  - Mã phòng 12 ký tự ⇒ không lỗi overflow (`tester.takeException()` null).
- [ ] **Step 2: Chạy, phải đỏ.** `flutter test test/ui/chat/chat_id_card_test.dart`.
- [ ] **Step 3: Cài widget** theo Global Constraints (`BoxShadow(color: to, blurRadius: 10, spreadRadius: -3, offset: Offset(0,4))`).
- [ ] **Step 4: Sửa `ConversationRow`.** Dùng `ChatIdCard`. Dòng chức danh chỉ in `titleName`, màu `roleText`, cỡ nhỏ hơn dòng xem trước (12 so với 14) và có icon `Icons.work_outline` 12. Thêm vạch mờ `Color(0xFFEEF1F4)` giữa các dòng, đệm dọc rộng hơn. Bỏ chiều cao cố định nếu cần. Sửa `conversation_row_test.dart` cho khớp.
- [ ] **Step 5: Đầu phòng chat 1–1** (`chat_room_page.dart:1767`) dùng `ChatIdCard` cỡ thu nhỏ theo chiều cao app bar. Nhóm giữ như cũ.
- [ ] **Step 6: `flutter analyze` + `flutter test`** toàn bộ → PASS.
- [ ] **Step 7: Phiên chính thử trên máy ảo** (flavor tpeLocal, API LAN). Chụp danh sách + đầu phòng. Đo: thẻ không bị cắt, chức danh không chồng tên. Chốt cỡ chữ app tại đây (design để mở).
- [ ] **Step 8: Commit** `feat(chat): thẻ nhân viên + chức danh xanh ngọc ở danh sách hội thoại (GĐ40)`.

## Ngoài luồng

(ghi khi gặp)

### Checkpoint — 23/11/2026
Vừa hoàn thành: design chốt (kiểu C + bóng A, chức danh #0e8f7e, phạm vi danh sách + đầu khung, member_count ở API, app làm cùng) + plan.
Đang làm dở: —
Bước tiếp theo: hỏi user cho phép code (repo · nhánh · file) rồi chạy Task 1.
Blocked: chờ user cho phép code.

### Checkpoint — 23/11/2026 (tối, phiên tiếp)
Vừa hoàn thành (theo git): Task 1 api `bea1d62fb` · Task 2–5 client `7391e7331`, `326dc65d2`, `5d0d3dbc1` (worktree `wt-panel-lien-he`, nhánh `gop_db-chat-panel-lien-he`) · Task 6 spec `e2e/tests/assign/chat-panel-lien-he.spec.ts` + sửa CD1, chat-bo-sung · Task 7 app `6080c63` (worktree `wt-tpe-app-panel-lien-he`, nhánh `feature/chat-panel-lien-he`).
Đang làm dở: lượt chạy toàn bộ `chat-*` lúc 17:06 có 12 ca fail, gồm PL5 (thu gọn cột, timeout 30s) và nhiều ca timeout ở spec cũ (bo-sung B3, drawer N2, gd2-polish F1a, giao-dien G1, members-paging P1, panel-phai P1…). Chưa phân loại do GĐ40 hay do môi trường chậm. Ảnh lỗi PL5 cho thấy danh sách đã render đúng thẻ + chức danh xanh ngọc.
Bước tiếp theo: bật lại API + client từ worktree, chạy lại riêng spec mới rồi từng spec fail, so với gop_db gốc. Task 7 Step 7 (thử máy ảo) chưa rõ đã làm.
Blocked: máy đã khởi động lại, không còn server :8000/:3000/socket :8895.

### Checkpoint — 23/11/2026 (tối) — kiểm e2e xong
Vừa hoàn thành: bật lại server worktree (API :8040 php -S, client :3040, socket :8895). Spec mới `chat-panel-lien-he` 6/6. Chạy cả bộ 14 spec liền một mạch 17 phút thì nghẽn (php -S xử lý tuần tự) ⇒ ~11 ca quá 30s. Chạy riêng từng spec: chuc-danh 5 · core 8 · gd2-polish 7 · giao-dien 6 · members-paging 3 · panel-lien-he 6 · panel-phai 6 · roi-nhom 4 · thong-bao-emoji 10 · thong-bao-taskbar 18 · toolbar-zalo 9 · bo-sung 6 + task-status 3 (với `--timeout=120000`). PHPUnit ChatApiTest 15/15.
Còn đỏ: chat-drawer N7 (BE unread 0, mong 1). Đây là lỗi chập chờn CÓ SẴN, đã ghi ở GĐ30/31/33/39, không liên quan GĐ40.
Token e2e: A=13, B=24, C=25, OUT=27. NV 26 trả 401, không dùng được làm người ngoài nhóm.
Ngoài luồng (nit, chưa sửa): `ConversationService.php` docblock mới của `memberCounts()` chèn giữa docblock cũ "4 thành viên đầu…" và `spaceAvatarIds()` ⇒ comment cũ nằm lạc trên hàm mới.
Bước tiếp theo: Task 7 Step 7 (thử app trên máy ảo, chốt cỡ chữ app). Sau đó user báo merge.
Blocked: —

### Checkpoint — 23/11/2026 (tối) — thử app máy ảo
Vừa hoàn thành: Task 7 Step 7 lượt 1. iPhone 18 Pro, tpeLocal, `APP_API_BASE_URL=http://127.0.0.1:8040/api/`, socket :8895. Danh sách: thẻ 44×50 có dải mã phòng (HN_KD1, KV2) không bị cắt, chức danh xanh ngọc + icon cặp nằm dưới tên và không đè, nhóm có "2 người"/"33 người", có vạch mờ giữa các dòng, dòng 1–1 cao ~75pt. Đầu phòng chat 1–1: thẻ thu nhỏ có ảnh + HN_KD1.
Lệch design: đầu phòng chat app chỉ có "Truy cập n giờ trước", THIẾU chức danh xanh ngọc (design: "đầu màn hội thoại theo cùng khuôn… chức danh #0e8f7e"; web có "Chức danh · Mã phòng"). Plan Task 7 Step 5 chỉ ghi đổi ảnh nên sót.
Ngoài luồng (có từ app Chat 242dfcd, không do GĐ40): chữ tắt app = chữ đầu từ ĐẦU + từ CUỐI, web = 2 từ CUỐI ⇒ cùng nhóm "[e2e] Nhóm chat 864454" app ra "[8", web ra "C8"; người "Nguyễn Đức Tuân" app "NT", web "ĐT".
Bước tiếp theo: hỏi user có thêm chức danh vào dòng phụ đầu phòng chat app không (sửa source TPE_APP, cần cho phép).

### Checkpoint — 23/11/2026 (khuya) — thiết kế lại ảnh thẻ, CHƯA code
Vừa hoàn thành: user bỏ dải nền đen (mã phòng / "n người"); cá nhân về "Chức danh (Mã phòng)"; nhóm chốt PA3 bản 4 → mockup `mockup-v5-anh-nhom.html` (thẻ trước chữ tắt nhóm, 2 thẻ sau ảnh thành viên, chấm số, web rê chuột xoè + xoay; app đứng yên + nhấn giữ xoè/xoay). Ghi ở design.md mục "Điều chỉnh sau khi thử".
Đang làm dở: —
Bước tiếp theo: khi user cho phép, sửa web (ChatIdCard.vue, ConversationRow.vue, ChatPane.vue) + app (chat_id_card.dart, conversation_row.dart, chat_room_page.dart + test) + e2e (chat-panel-lien-he, CD1, chat-bo-sung). Không API, không migration. Còn treo: thêm chức danh vào đầu phòng chat app?
Blocked: user chọn "Chưa làm" khi hỏi cho phép code (23/11).

## Đợt 2 — bản 5 + sửa cắt ảnh (user cho phép 23/11/2026, không commit)

- [x] Web `ChatIdCard.vue`: bỏ dải mã phòng; ảnh phủ 50px `object-position: 50% 15%`; nhóm = thẻ trước chữ tắt tên nhóm (prop `groupImage` để dành cho ảnh nhóm sau này) + ≤ 2 thẻ sau ảnh thành viên (`members` = `c.avatars`) + chấm số (`99+`); rê chuột xoè + xoay vòng (≤ 4, 900ms), nhóm ≤ 2 ảnh chỉ xoè.
- [x] Web `ConversationRow.vue`: truyền `members`; dòng chức danh "Chức danh (Mã phòng)" (mã phòng chỉ khi có).
- [x] Web `ChatPane.vue`: thẻ đầu khung bỏ `dept`.
- [x] E2E: sửa PL1/PL3/PL4/PL5 + thêm ca rê chuột xoay; CD1 (chữ có mã phòng); chat-bo-sung đo chấm trực tuyến. Chạy riêng từng spec chat-*.
- [x] App `chat_id_card.dart` (cùng khuôn, nhấn giữ xoè/xoay, `Alignment(0,-0.7)`), `conversation_row.dart` (chức danh + mã phòng), `chat_room_page.dart` (thẻ đầu không dải) + test; analyze + test; thử máy ảo.

### Checkpoint — 23/11/2026 (23h) — đợt 2 xong, CHƯA commit
Vừa hoàn thành: bản 5 + sửa cắt ảnh ở web (ChatIdCard.vue viết lại, ConversationRow.vue, ChatPane.vue, chatFormat.js thêm lại personTitleLine) và app (chat_id_card.dart viết lại thành StatefulWidget, conversation_row.dart dùng titleLine, chat_room_page.dart boxWidth 44) + test.
Kiểm: đo DOM trên :3040 (khung 54×50 mọi dòng, tên thẳng x=142, object-position 50% 15%, rê chuột xoay near/far/wait/gone rồi về như cũ, 0 lỗi JS). E2E chạy riêng từng spec (--timeout=120000): panel-lien-he 7/7 (PL7 mới: rê chuột xoè/xoay) · chuc-danh 5 · bo-sung 6 · core 8 (2 lượt đầu mỗi lượt đỏ 1 ca khác nhau, không thuộc phần GĐ40 sửa; lượt 3 đạt 8/8) · gd2-polish 7 · giao-dien 6 · members-paging 3 · panel-phai 6 · roi-nhom 4 · task-status 3 · thong-bao-emoji 10 · thong-bao-taskbar 18 · toolbar-zalo 9 · drawer 6 đạt + N7 đỏ (có sẵn). App: analyze lib/ui/chat sạch; chat_id_card_test 10/10, chat_title_suffix_test đạt; cả bộ 701 đạt, 2 file test lỗi biên dịch CÓ SẴN (member_actions_test, work_issue_resolution_test — không thuộc GĐ40). Máy ảo: ảnh Nguyễn Thị Cần thấy trọn đầu; nhấn giữ nhóm Vjkakjk xoè + xoay, thả tay về; log Flutter không lỗi.
Ngoài luồng (chưa sửa): app chữ tắt nhóm "[8" (lấy chữ đầu từ đầu + từ cuối, web "C8"); 2 file test app lỗi biên dịch ở develop; docblock lạc trong ConversationService.php; nhấn giữ ảnh nhóm trên app không còn mở menu dòng (menu vẫn ở nút ⋮).
Bước tiếp theo: user xem thử web :3040 + máy ảo; user báo commit.
Blocked: —

### Checkpoint — 24/11/2026 — chữ tắt app giống web (user cho phép), CHƯA commit
Vừa hoàn thành: `ChatAvatar.initials` (app, conversation_row.dart) đổi sang chữ đầu 2 từ CUỐI như web ("[e2e] Nhóm chat 864454" → "C8", "Trần Văn Minh" → "VM"). Sửa test conversation_row_test (TM→VM), chat_id_card_test (NP→TP) + ca mới so với web. Chỉ phân hệ Chat (Meeting/Công việc/Lịch lãnh đạo có hàm riêng).
Kiểm: flutter test test/ui/chat 399 đạt, 1 lỗi biên dịch có sẵn (member_actions_test); hot reload máy ảo: nhóm hiện "C8", "C5", "V".
Bước tiếp theo: user xem thử; user báo commit.

### Checkpoint — 24/11/2026 — ảnh cá nhân tròn (user cho phép), CHƯA commit
Vừa hoàn thành: web ChatIdCard.vue (thẻ người → tròn 48, chấm xanh góc dưới phải); app chat_id_card.dart (ClipOval 48, chấm dưới phải, khung hẹp thành vuông) + chat_room_page.dart (viền trắng tròn, boxWidth 48); e2e PL1/PL4 + chat-bo-sung (chấm xanh dx 0 dy 0 góc dưới phải); test app chat_id_card_test.
Kiểm: e2e panel-lien-he 7/7 · bo-sung 6/6 · chuc-danh 5/5; đo đầu khung web 48×48 radius 50% trong .cp__head, 0 lỗi JS; app analyze sạch, test chat 399 đạt (+ member_actions_test lỗi biên dịch có sẵn); máy ảo: danh sách + đầu phòng chat Nguyễn Đức Tuân ảnh tròn viền trắng.
Bước tiếp theo: user xem thử; user báo commit.

### Checkpoint — 24/11/2026 — ĐÃ COMMIT + PUSH nhánh tính năng (user yêu cầu), chưa merge
- hrm-api `gop_db-chat-panel-lien-he` @ bea1d62fb (1 commit: member_count)
- hrm-client `gop_db-chat-panel-lien-he` @ 55773f684 (4 commit; bản 5 = 55773f684)
- TPE_APP `feature/chat-panel-lien-he` @ 054136c (2 commit; bản 5 = 054136c)
Push lên nhánh cùng tên (upstream worktree trỏ origin/gop_db / origin/develop ⇒ KHÔNG dùng `git push` trơn). Đã kiểm: chưa vào gop_db / develop.
E2E (HRM/e2e, ngoài git): chat-panel-lien-he.spec.ts, chat-chuc-danh.spec.ts, chat-bo-sung.spec.ts đã sửa.
Bước tiếp theo: user báo merge gop_db / develop + deploy TPE (app cần build store mới).

### Checkpoint — 24/11/2026 — ĐÃ MERGE + ĐÃ DEPLOY TPE
- Merge: hrm-api gop_db @ 2e63c899e · hrm-client gop_db @ fcec73e8e (merge commit từ worktree tách origin/gop_db; trước đó gộp origin/gop_db vào nhánh tính năng, cây code trùng, e2e panel-lien-he 7 · chuc-danh 5 · bo-sung 6 · core 8 đạt trên bản gộp). TPE_APP develop @ f993c92 (gộp develop vào nhánh tính năng rồi đẩy lên develop; test chat 435 đạt + member_actions_test lỗi có sẵn; máy ảo OK).
- Deploy TPE (build_tpe.sh, EXIT 0): api 2e63c899e · client fcec73e8e · "Nothing to migrate" · không còn migration chờ · https://hrm.eteksofts.com 200 · bundle prod có `chat-idc__m--`, không còn `chat-idc__dept`.
- App: develop có GĐ40, CHƯA vào tpe / CHƯA build store.
Bước tiếp theo: build store app khi user báo; ngoài luồng còn: docblock lạc ConversationService.php, 2 file test app lỗi biên dịch (member_actions_test, work_issue_resolution_test).

### Checkpoint — 24/11/2026 — dọn 2 việc ngoài luồng (user cho phép commit + push thẳng)
- hrm-api gop_db @ 9faa8b289: dời docblock "4 thành viên đầu…" về đúng `spaceAvatarIds()` (chỉ comment, php -l sạch). Không cần deploy.
- TPE_APP develop @ 04c028b: member_actions_test (`workspaceMembers` thêm `{bool assignable}`), work_issue_resolution_test (truyền `requiresOf` / `loadAssignable`). `flutter test` toàn bộ 763 đạt, analyze 0 error.
Còn lại: build store app khi user báo.

### Checkpoint — 24/11/2026 (wrap up)
Vừa hoàn thành: GĐ40 trọn gói — web + app + API ĐÃ DEPLOY TPE (api 2e63c899e, comment 9faa8b289 · client fcec73e8e); app develop 04c028b (gồm sửa 2 test lỗi biên dịch, 763 test đạt). Design chốt cuối: design.md mục "Điều chỉnh sau khi thử" (bỏ dải đen, ảnh cá nhân tròn, ảnh nhóm bản 5).
Đang làm dở: —
Bước tiếp theo: build store app (gộp develop → tpe, skill app-build-release) khi user báo; tắt server local :8040/:3040/:8895 + app máy ảo khi xong.
Blocked: —
