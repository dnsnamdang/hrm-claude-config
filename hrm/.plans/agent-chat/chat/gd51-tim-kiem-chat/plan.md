# GĐ51 Ô tìm kiếm chung Chat — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Popover tìm kiếm ở cột hội thoại (tab Chat: hội thoại + nội dung tin; tab Nhân sự: tìm thông minh + nút nhắn/gọi) thay popup "Tin nhắn mới".

**Architecture:** BE: helper tìm tên dùng chung (`NameSearch`), bảng từ khoá băm `chat_message_terms` ghi tường minh ở mọi đường tạo/sửa/xoá tin, API `GET chat/search/messages`; `chat/directory` + `chat/conversations` dùng `NameSearch`. FE: `ChatSearchPopover` nằm trong `ConversationList`, gọi song song 3 API (debounce 300ms, huỷ request cũ).

**Tech Stack:** Laravel 8 / PHP 7.4 (prod TPE PHP 8.1), MySQL utf8mb4_unicode_ci, Nuxt 2 / Vue 2, PHPUnit, Playwright.

**Spec:** `design.md` cùng thư mục (mục 2 chốt C1–C4, 4 giao diện, 5 tìm nhân sự, 6 tìm tin, 9b/9c/10 quyết định). Bản vẽ: `tim-kiem-chat.pen` (T1–T6b, user duyệt 07/12).

## Global Constraints

- ⚠️ CHƯA ĐƯỢC PHÉP CODE. Trước Task 1 phải hỏi user: repo · nhánh · file · migration (CLAUDE.md gốc). Đề xuất: nhánh `gop_db-chat-tim-kiem` tách từ `origin/gop_db`, worktree riêng cho hrm-api + hrm-client.
- Migration `chat_message_terms` + lệnh `chat:search-index` chạy trên DB nào ⇒ hỏi riêng, chạy lẻ `--path`.
- Đọc code từ `origin/gop_db` (local chậm 263 commit).
- Model mới `extends BaseModel`; không N+1; luôn phân trang.
- FE: `V2Base*` cho mọi element form; `<mark>` render bằng v-for (không `v-html`); placeholder ô tìm "Tìm chat, nhân sự"; tooltip ô tìm "Tìm nhanh: Ctrl K"; kính lúp cột thu tooltip "Tìm kiếm (Ctrl K)".
- Không đổi thứ tự mặc định của `chat/directory` (app mobile đã cài chèn tiêu đề phòng theo dòng liền trước). Xếp theo độ khớp chỉ khi `sort=relevance`.
- Giữ GĐ50: từ khoá có dấu so phân biệt dấu ("yến" không ra "Nguyễn"); chỉ thêm biến thể vị trí dấu oa/oe/uy.
- Bảng từ khoá KHÔNG lưu chữ đọc được (chỉ HMAC).
- Ô "Tìm trong hội thoại" (`MessageService::search`) giữ nguyên.
- **Commit:** CLAUDE.md HRM cấm commit khi chưa có yêu cầu ⇒ các bước "Commit" chỉ làm nếu lúc xin phép code user cho commit theo task; không thì để nguyên thay đổi, không hỏi commit.
- Kiểm FE bằng Playwright, tài khoản namdangit; chạy lại TOÀN BỘ spec chat bị ảnh hưởng, đọc dòng tổng kết (serial ⇒ "did not run").

## Review Focus

1. Gõ 1 ký tự hoặc chỉ dấu câu ("a", "?") ⇒ không gọi tìm tin (không còn từ ≥ 2 ký tự), tab Chat chỉ ra hội thoại — test ở Task 6.
2. Tin rất dài (log dán 5.000 từ) ⇒ bảng phình; trần 300 từ khác nhau/tin, tên tệp luôn được ghi — test ở Task 4.
3. Từ khoá dạng NFD (copy từ Mac/Word) hoặc có emoji ⇒ vẫn khớp như NFC — test ở Task 1 + Task 4.
4. Gõ nhanh, request cũ về sau request mới ⇒ không được ghi đè kết quả mới (bộ đếm `seq` như `DirectoryModal`) — ca e2e Task 9.
5. Sửa tin bỏ mất từ khoá / thu hồi tin ⇒ tìm lại không còn ra — test ở Task 5.

---

## Phase A — BE (hrm-api)

### Task 1: `NameSearch` — tách từ + biến thể vị trí dấu + điều kiện SQL tên

**Files:**
- Create: `Modules/Assign/Services/Chat/NameSearch.php`
- Test: `Modules/Assign/Tests/Unit/Chat/NameSearchTest.php` (thư mục Unit chưa có thì đặt `Tests/Feature/Workspace/ChatNameSearchTest.php` theo khuôn `ChatDirectoryAccentSearchTest`)

**Interfaces — Produces:**
- `NameSearch::tokens(?string $q): string[]` — NFC (`Normalizer::normalize`), tách theo khoảng trắng, bỏ trùng không phân biệt hoa thường, ≤ 6 từ, mỗi từ ≤ 30 ký tự.
- `NameSearch::toneVariants(string $token): string[]` — chính nó + biến thể đổi vị trí dấu ở cặp `oa oe uy` (hai chiều), không trùng.
- `NameSearch::whereToken($w, string $column, string $token): void` — thêm 1 điều kiện `where` (AND) cho cột tên: từ có dấu ⇒ OR các biến thể `LOWER(col) COLLATE utf8mb4_bin LIKE %v%` (giữ GĐ50); không dấu ⇒ `REPLACE(REPLACE(col,'đ','d'),'Đ','d') LIKE %t%` (collation `_ci`, đ→d ở từ khoá).
- `NameSearch::orWhereToken($w, string $column, string $token): void` — như trên nhưng `orWhere` (dùng trong nhóm OR tên/mã/phòng).
- `NameSearch::foldSql(string $column): string`.
- Thay hẳn `DirectoryService::whereName` (xoá, sửa nơi gọi ở Task 2–3).

- [x] (Task 1–11 XONG 07/12 qua SDD, xem ledger) **Step 1: Test thất bại** `test_bien_the_vi_tri_dau`: `toneVariants('thuý')` chứa `'thúy'`; `toneVariants('Hoà')` chứa `'Hòa'`; `toneVariants('khoẻ')` chứa `'khỏe'`; `toneVariants('thuỷ')` chứa `'thủy'` và KHÔNG chứa `'thúy'`; `toneVariants('nam') === ['nam']`. `test_tokens`: `tokens("  Thuý   đào thuý ")` = `['Thuý','đào']`; 7 từ ⇒ 6; chuỗi NFD của "Thuý" ⇒ bằng NFC.
- [ ] **Step 2:** `php artisan test --filter=NameSearchTest` ⇒ FAIL (class chưa có).
- [ ] **Step 3:** Viết class. Bảng nguyên âm có dấu dùng mảng 5 thanh × {a,e,y,o,u}; không thêm thư viện.
- [ ] **Step 4:** Chạy lại ⇒ PASS.
- [ ] **Step 5:** Commit `feat(chat): NameSearch tách từ + biến thể vị trí dấu (GĐ51)`.

### Task 2: `chat/directory` tìm theo từ + `sort=relevance`

**Files:**
- Modify: `Modules/Assign/Services/Chat/DirectoryService.php` (`search()` + bỏ `whereName`)
- Modify: `Modules/Assign/Http/Controllers/Api/V1/Chat/ChatController.php::directory` (đọc `sort`)
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatDirectoryAccentSearchTest.php` (thêm ca, giữ 2 ca cũ)

**Interfaces:**
- Consumes: `NameSearch::tokens/orWhereToken`.
- Produces: `DirectoryService::search(int $me, ?string $q, ?int $companyId, int $page = 1, int $perPage = 50, bool $defaultCompany = false, bool $forContact = false, string $sort = 'default'): array` — dạng trả về KHÔNG đổi. `GET chat/directory?sort=relevance`.

Luật: mỗi từ phải khớp 1 trong tên (NameSearch) · `employee_infos.code` · `departments.code` (+ email/SĐT khi `contact`). `sort=relevance` và có từ khoá ⇒ `ORDER BY` hạng trước thứ tự cũ: 0 = từ cuối của tên trùng 1 từ gõ (so như whereToken, dùng `SUBSTRING_INDEX(fullname,' ',-1)`), 1 = tên bắt đầu bằng từ đầu, 2 = mã NV trùng 1 từ, 3 = còn lại.

- [ ] **Step 1: Test thất bại** (trong transaction đổi tên 1 NV đang làm việc thành tên duy nhất để không phụ thuộc dữ liệu):
  - `test_dau_kieu_moi_ra_ten_dau_kieu_cu`: đổi NV X thành `"Zqx Đào Thị Thúy"` ⇒ `search(…, 'thuý zqx')` chứa X; `'zqx thúy'` chứa X; `'zqx thủy'` KHÔNG chứa X.
  - `test_khong_dau_d_khop_đ`: `'zqx dao'` chứa X.
  - `test_tach_tu_khong_can_thu_tu`: `'thúy zqx đào'` chứa X; `'zqx nguyễn'` không chứa X.
  - `test_mac_dinh_giu_thu_tu_cu`: kết quả `'thuý'` không `sort` có thứ tự (company_id, department code, fullname) không giảm.
  - `test_relevance_ten_goi_len_dau`: đổi NV X = `"Zqx Thị Thúy"`, NV Y = `"Thúy Zqx Văn"` ⇒ `sort=relevance` q `'zqx thúy'`: X đứng trước Y.
- [ ] **Step 2:** Chạy ⇒ FAIL.
- [ ] **Step 3:** Sửa `search()` + controller.
- [ ] **Step 4:** Chạy file test + `ChatApiTest` ⇒ PASS (2 đỏ có sẵn ở `ChatSelfConversationTest` là cũ — ghi rõ nếu còn).
- [ ] **Step 5:** Commit.

### Task 3: Tìm hội thoại (tên nhóm + người ở 1–1) theo từ

**Files:**
- Modify: `Modules/Assign/Services/Chat/ConversationService.php::listMine` (khối `if ($q …)` ~dòng 178)
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatConversationSearchTest.php` (mới)

**Interfaces:** `listMine(...)` chữ ký không đổi. Mỗi từ phải khớp: tên nhóm (`w.name`, không dấu + đ→d; có dấu thì như `NameSearch::orWhereToken`) HOẶC người kia ở 1–1 (tên qua NameSearch / mã NV) HOẶC (từ khớp "My Documents") hội thoại self.

- [ ] **Step 1: Test thất bại:** tạo nhóm "Zqx Báo giá Sơn La" cho ME ⇒ `listMine(ME,'all','giá zqx')` có nhóm; `'bao gia zqx'` có; `'zqx đào'` không. Hội thoại 1–1 với NV đổi tên `"Zqx Đào Thị Thúy"` ⇒ `'thuý zqx'` có.
- [ ] **Step 2–4:** chạy FAIL → sửa → PASS (+ `ChatApiTest`).
- [ ] **Step 5:** Commit.

### Task 4: Bảng `chat_message_terms` + `MessageSearchIndex`

**Files:**
- Create: `Modules/Assign/Database/Migrations/2026_12_08_000001_create_chat_message_terms_table.php`
- Create: `Modules/Assign/Services/Chat/MessageSearchIndex.php`
- Modify: `config/app.php` thêm `'chat_search_key' => env('CHAT_SEARCH_KEY')`; `.env.example` thêm `CHAT_SEARCH_KEY=`
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatMessageSearchIndexTest.php`

**Bảng:** `term_hash BINARY(12) NOT NULL`, `conversation_id unsignedBigInteger`, `message_id unsignedBigInteger`; PK `(term_hash, conversation_id, message_id)`; index `message_id`. Không timestamps, không model (ghi bằng `DB::table`). Migration có `down()` drop.

**Interfaces — Produces:**
- `MessageSearchIndex::words(string $text): string[]` — NFC → bỏ dấu → đ→d → thường → tách `/[^\p{L}\p{N}]+/u`, bỏ từ < 2 ký tự, bỏ trùng, ≤ 300 từ.
- `MessageSearchIndex::hash(string $word): string` — `substr(hash_hmac('sha256', $word, key, true), 0, 12)`, key = `config('app.chat_search_key') ?: config('app.key')`.
- `MessageSearchIndex::index(ChatMessage $m): void` — xoá cũ theo `message_id`; chỉ `type = text` và `recalled_at` null; nguồn = `COALESCE(body_text, body)` + `files.name` (`table = ChatMessage::FILE_TABLE`); mỗi từ ghi băm của mọi tiền tố dài 2…min(20, len); `insertOrIgnore` theo lô 500.
- `MessageSearchIndex::remove(int $messageId): void`.
- `MessageSearchIndex::queryHashes(string $q): string[]` — từ khoá ⇒ `words()` ⇒ mỗi từ cắt ≤ 20 ⇒ `hash()`; rỗng nếu không còn từ.

- [ ] **Step 1: Test thất bại:** `words('Gửi anh BÁO GIÁ bản 2 nhé!! 😀')` = `['gui','anh','bao','gia','ban','nhe']`; chuỗi NFD cho cùng kết quả; 5.000 từ khác nhau ⇒ 300; `index()` tin "báo giá" ⇒ có dòng băm `'ba'`,`'bao'`,`'gi'`,`'gia'`, KHÔNG có `'ao'`; tin kèm tệp "Bao_gia_v3.pdf" ⇒ có băm `'v3'`, `'pdf'`; `index()` 2 lần không nhân đôi; DB không có cột/chuỗi chữ thường đọc được (`SELECT COUNT(*) … WHERE term_hash = 'bao'` = 0).
- [ ] **Step 2:** FAIL. **Step 3:** viết migration + service; chạy migration CHỈ trên DB test sau khi user cho phép (`--path`). **Step 4:** PASS. **Step 5:** Commit.

### Task 5: Ghi từ khoá ở mọi đường tạo / sửa / xoá tin

**Files:**
- Modify: `Modules/Assign/Services/Chat/MessageService.php` — `send` (sau khi ghi `files`), `forward` (sau khi chép tệp, ~dòng 389), `edit`, `recall`, `purge`
- Rà thêm: `git grep -n "ChatMessage::create\|chat_messages')->insert" origin/gop_db -- Modules app` — mọi đường tạo tin `type=text` khác (Agent, nhắc việc, hệ thống…) gọi `index()` hoặc ghi lý do bỏ qua vào comment.
- Test: `ChatMessageSearchIndexTest` (thêm ca)

- [ ] **Step 1: Test thất bại:** gửi tin "Zqx báo giá" qua `send()` ⇒ có băm `'zqx'`; `edit()` thành "Zqx hợp đồng" ⇒ không còn `'bao'`, có `'hop'`; `recall()` ⇒ 0 dòng của tin; `forward()` sang hội thoại khác ⇒ tin mới có dòng với `conversation_id` mới; `purge()` ⇒ 0 dòng.
- [ ] **Step 2–4.** **Step 5:** Commit.

### Task 6: API `GET chat/search/messages`

**Files:**
- Create: `Modules/Assign/Services/Chat/MessageSearchService.php`
- Modify: `ChatController.php` thêm `searchMessages(Request $request, MessageSearchService $svc)`; `Routes/Chat/api.php` thêm `Route::get('/search/messages', …)` cạnh `/directory`
- Test: `Modules/Assign/Tests/Feature/Workspace/ChatMessageSearchTest.php`

**Interfaces — Produces:** `MessageSearchService::search(int $me, string $q, ?int $beforeId = null, int $limit = 30): array` ⇒ `['data' => [{id, conversation_id, conversation: {id, type, title, avatar…như ConversationService::present}, sender: {employee_id, fullname}, snippet (chữ thuần ≤ 160 ký tự quanh chỗ khớp đầu tiên), files: [name], created_at}], 'next_before_id' => ?int]`. Response `{code:200, message:'success', data, next_before_id}`.

Truy vấn: `queryHashes` rỗng ⇒ trả rỗng. `chat_message_terms t` JOIN `chat_conversation_members cm` (cm.employee_id = me, cm.left_at NULL, t.conversation_id = cm.conversation_id) WHERE `t.term_hash IN (…)` AND `t.message_id > COALESCE(cm.cleared_before_message_id,0)` [AND `t.message_id < before_id`] GROUP BY `t.message_id` HAVING `COUNT(DISTINCT t.term_hash) = n` ORDER BY `t.message_id DESC` LIMIT `limit+1`; rồi nạp tin (bỏ `recalled_at`, bỏ có trong `chat_message_hides` của me) — lọc xong thiếu thì không bù (chấp nhận trang < 30). Quyền đọc dựa trên luật `ConversationAccess::canRead` (đang là thành viên).

- [ ] **Step 1: Test thất bại:** ME có nhóm A (thành viên), B (không), C (đã rời); tin "Zqx báo giá bản 2" ở cả 3 ⇒ `search(ME,'zqx báo')` chỉ ra tin ở A; `'zqx bao gia'` ra; `'zqx áo'` không ra; `'a'` ⇒ rỗng; tin ẩn với ME (`chat_message_hides`) không ra; tin trước `cleared_before_message_id` không ra; 35 tin khớp ⇒ trang 1 = 30 + `next_before_id`, trang 2 = 5; HTTP `GET chat/search/messages?q=zqx` 200 dạng trên.
- [ ] **Step 2–4.** **Step 5:** Commit.

### Task 7: Lệnh nạp tin cũ `chat:search-index`

**Files:**
- Create: `Modules/Assign/Console/ChatSearchIndexCommand.php` (đăng ký trong `AssignServiceProvider` như các command khác của module)
- Test: `ChatMessageSearchIndexTest::test_lenh_nap_tin_cu`

Chữ ký: `chat:search-index {--from-id=0} {--chunk=1000}` — duyệt `chat_messages` `type=text`, `recalled_at` null, `id > from-id` theo `chunkById`, gọi `index()`; in tiến độ mỗi lô + id cuối (để chạy tiếp). Chạy lại không nhân đôi.

- [ ] Steps 1–5 (test: xoá terms của 3 tin, chạy lệnh `--from-id=<id trước 3 tin>` ⇒ có lại; chạy lần 2 số dòng không đổi). Đo thời gian chạy trên DB local (14.7k tin) ghi vào checkpoint.

---

## Phase B — FE (hrm-client)

### Task 8: Khung popover + ô tìm trong `ConversationList`

**Files:**
- Create: `components/chat/ChatSearchPopover.vue`
- Modify: `components/chat/ConversationList.vue` (bỏ `<kbd class="cl__kbd">` + `searchKey`; tooltip ô tìm; placeholder; bỏ truyền `q` vào `chat/conversations` của danh sách; nút kính lúp ở cột thu; mở popover)
- Modify: `components/chat/ChatShell.vue`, `components/chat/ChatDrawer.vue` (`@new-direct` ⇒ `openSearch('people')`, bỏ `DirectoryModal`)
- Delete: `components/chat/DirectoryModal.vue` nếu `git grep DirectoryModal` không còn nơi dùng.

**Interfaces — Produces:**
- `ChatSearchPopover` props `{ query: String, tab: 'chat'|'people' }`, events `update:tab`, `open-conversation(conv, messageId?)`, `open-direct(person)`, `call(person, media)`, `close`; method `onKey(e): boolean` (↑ ↓ Enter Tab).
- `ConversationList` method `openSearch(tab = 'chat')` (gọi qua `$refs` từ Shell/Drawer); cột thu: `tempExpanded = true` khi mở, `false` khi đóng (Q1).

Hành vi: focus / Ctrl K / kính lúp ⇒ mở; Esc / bấm ngoài / chọn kết quả ⇒ đóng + xoá chữ; popover phủ từ dưới `.cl__head` tới đáy cột (U1); chân popover dòng phím (U9).

- [ ] **Step 1:** Ca e2e mới `e2e/tests/assign/chat-tim-kiem.spec.ts` › `mo-dong-popover`: bấm ô tìm ⇒ `[data-testid=chat-search-popover]` hiện, bbox nằm trong `chat-conv-list` (x, width bằng cột ±1px), không chồng lên `chat-pane`; không có `chat-search-kbd`; rê chuột ô tìm ⇒ tooltip "Tìm nhanh: Ctrl K"; Esc ⇒ ẩn; "+ Mới → Tin nhắn mới" ⇒ popover tab Nhân sự đang chọn. Chạy ⇒ FAIL.
- [ ] **Step 2:** Làm. **Step 3:** PASS. **Step 4:** Commit.

### Task 9: Tab Chat

**Files:**
- Create: `components/chat/search/SearchChatTab.vue`
- Modify: `components/chat/ChatSearchPopover.vue`

Gọi: chưa gõ ⇒ "Gần đây" 8 hội thoại (`chat/conversations?limit=8`, không `q`); có từ khoá ⇒ song song `chat/conversations?q=` (5 dòng + "Xem thêm N hội thoại" nở tại chỗ — Q2) và `chat/search/messages?q=` (cuộn chạm đáy ⇒ `before_id`). Số trên tab = số hội thoại khớp (Q3). Dòng tin: hội thoại · giờ (`listTime`), "Người gửi: đoạn trích" tô `highlight()` từ `utils/chat/mentionSearch.js`, tệp "📎 tên". Bấm ⇒ `open-conversation(conv, messageId)` ⇒ Shell/Drawer mở hội thoại với `?message=` (khuôn ChatPane dòng ~511). Debounce 300ms + `seq` bỏ kết quả cũ.

- [ ] Step 1 e2e `tim-tin`: gửi tin "Zqx báo giá e2e" vào 1 nhóm (API) ⇒ gõ "zqx bao" ⇒ khối Tin nhắn có dòng chứa `<mark>` "báo"; bấm ⇒ URL có `message=`, tin được tô; gõ "z" ⇒ không có request `search/messages` (bắt network). FAIL → làm → PASS → commit.
- [ ] Ca Review Focus 4: chặn `search/messages` cho request đầu trả chậm (route delay) rồi gõ tiếp ⇒ kết quả hiển thị thuộc từ khoá sau.

### Task 10: Tab Nhân sự

**Files:**
- Create: `components/chat/search/SearchPeopleTab.vue`

Gọi `chat/directory` (`sort=relevance` khi có từ khoá; `default_company=1` khi chưa chọn công ty — như DirectoryModal cũ), phân trang cuộn. Chưa gõ ⇒ gom theo phòng (dải `.dir__group` chép từ DirectoryModal); có từ khoá ⇒ phẳng. Ô chọn công ty dùng `V2BaseSelect` (popover không phải modal). 3 nút `V2BaseIconButton sm` (ri-chat-3-line · ri-phone-line · ri-vidicon-line, màu `.cp__call`) chỉ hiện khi hover / dòng đang chọn (Q4); title "Nhắn tin" · "Gọi thoại" · "Gọi video". Bấm dòng / Nhắn tin ⇒ `open-direct(person)` (dùng `openDirect` sẵn có của Shell/Drawer); gọi ⇒ `$store.dispatch('call/startCall', { employeeId, media, name })`. Không hiện nút gọi cho chính mình (directory đã loại mình).

- [ ] Step 1 e2e `tim-nhan-su`: gõ "thuý" ⇒ có dòng tên chứa "Thúy" (dữ liệu local id 23 "Đào Thị Thúy"); dòng không hover không có nút gọi (đếm `[data-testid^=chat-search-call]` = 0), hover ⇒ 3 nút; bấm Nhắn tin ⇒ mở hội thoại 1–1; bấm Gọi thoại ⇒ bắt dispatch/request `call` (không gọi thật — chặn route). FAIL → làm → PASS → commit.

### Task 11: Kiểm toàn bộ + cập nhật spec cũ

- [ ] Sửa ca cũ dính `chat-search-kbd` / `chat-directory-*` / lọc tại chỗ trong `chat-drawer.spec.ts`, `chat-giao-dien.spec.ts`, `chat-thong-bao-emoji.spec.ts` theo hành vi mới.
- [ ] Chạy: `cd e2e && PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" npx playwright test tests/assign/chat-*.spec.ts tests/agent/agent-chat*.spec.ts` — đọc dòng tổng kết (passed/failed/did not run).
- [ ] Đo DOM theo bản vẽ (Pen T1–T6b): rộng popover = 320, dòng 48px, nút 28×28, tab, tooltip; so ảnh app ↔ Pen từng khung.
- [ ] PHPUnit: các file test Task 1–7 + `ChatApiTest`, `ChatGiaoDienTest`, `Conversation*`.

---

## Triển khai (hỏi riêng khi tới)

1. Push nhánh, merge `gop_db` khi user báo.
2. Prod TPE: `CHAT_SEARCH_KEY` trong `.env` (đặt trước migrate, không đổi về sau — đổi khoá = phải nạp lại toàn bộ), migrate `2026_12_08_000001_create_chat_message_terms_table`, `php artisan config:cache` (bắt buộc TRƯỚC lệnh nạp: config đã cache thì lệnh không đọc khoá mới trong `.env`), rồi chạy `php artisan chat:search-index` (đo trước trên local).
3. Báo dự án mã hoá chat (`ma-hoa-tin-nhan-va-bat-cap-nhat-app/`) về bảng này.

### Checkpoint — 08/12/2026 (deploy)
ĐÃ DEPLOY PROD TPE 08/12 09:08 (api 9ac995b07 · client 3e706a014): CHAT_SEARCH_KEY đã đặt, migration đã chạy, `chat:search-index` 23.837 tin / 7 phút 37 giây. KHÔNG chạy `config:cache` vì prod không dùng config cache (code còn ~170 chỗ `env()` ngoài config). Dev hrm_crm chưa deploy. Chưa bấm thử trên prod.
Đang làm dở: —
Bước tiếp theo: user bấm thử trên prod, IT gửi thông báo theo `docs/deploy-prod/2026-12-08-tim-kiem-chat.md`; deploy dev hrm_crm khi user bảo; app để đợt riêng.
Blocked: —

### Checkpoint — 08/12/2026
Vừa hoàn thành: commit nốt + gộp origin/gop_db vào nhánh `gop_db-chat-tim-kiem` (api ce12fa75b · client 15a7ca042, không xung đột). Trên bản gộp: PHPUnit 6 file xanh, `chat-tim-kiem.spec.ts` 37 passed.
Đang làm dở: —
ĐÃ PUSH origin/gop_db 08/12 (api ce12fa75b · client 15a7ca042), chưa deploy dev / prod.
Bước tiếp theo: hỏi deploy theo mục Triển khai (CHAT_SEARCH_KEY → migrate → config:cache → chat:search-index). App: đợt riêng (API dùng chung, chưa có giao diện tìm tin toàn cục).
Blocked: —
Ghi chú wrap up: đã tắt server :3000 / :8000. Tồn: Pen T4 chưa sửa theo U11/U13; `chat-roi-nhom.spec.ts` R4 cần đổi từ toast sang `ws-leave-blocked`; ngoài luồng: API `customers/{id}/delivery-places` (commit efa70ad89) chưa kiểm quyền xem KH, cần báo người làm.

### Checkpoint — 07/12/2026 (tối)
Vừa hoàn thành: fix wave I1–I5 + minor đủ, re-review xong; sửa thêm 2 điểm re-review nêu (ngăn trượt giữ màn nhóm đã rời / bị gỡ; thứ tự `config:cache` → `chat:search-index`). PHPUnit 6 file GĐ51 xanh, `chat-tim-kiem.spec.ts` 35 passed.
Trạng thái git: nhánh `gop_db-chat-tim-kiem` đã push bản wip (api 5f52fa8d7 · client 333613505); phần sửa tối nay CHƯA commit (api: .env.example, ChatMessageSearchIndexTest; client: store/chat.js, utils/chat/workspaceLeave.js; e2e: chat-tim-kiem.spec.ts).
User thử và yêu cầu chỉnh (đã làm, chưa commit, SearchPeopleTab.vue): rê chuột tab Nhân sự hết giật; ô công ty chỉ hiện mã. Đã nạp `chat:search-index` vào db_gop_6_11.
Đang làm dở: —
Bước tiếp theo: user thử trên :3000 → user báo commit / merge gop_db → deploy theo mục Triển khai.
Blocked: —
Ghi chú ngoài luồng: `chat-roi-nhom.spec.ts` R4 đỏ do spec chờ toast, app đã đổi sang khối lỗi từ GĐ48; bấm thông báo tin của nhóm ngoài store vẫn mở ChatPane trơn trước (có sẵn từ trước). Bật Nuxt cần `NODE_OPTIONS=--max-old-space-size=8192`, API bật `PHP_CLI_SERVER_WORKERS=6`.

### Checkpoint — 07/12/2026 (chiều, wrap up)
Vừa hoàn thành: Task 1–11 code xong + review từng task (SDD). Worktree `websites/wt-chat-tim-kiem/{hrm-api,hrm-client}`, nhánh `gop_db-chat-tim-kiem` (từ origin/gop_db api 974d8ec49 · client a80a79abc), CHƯA commit. Migration đã chạy db_gop_6_11: 7 bản Chat (user cho phép) + 2026_12_08_000001_create_chat_message_terms_table. Chưa chạy `chat:search-index` thật.
Đang làm dở: FINAL FIX WAVE sau rà toàn nhánh (opus) — subagent bị dừng giữa chừng khi user wrap up. Đã thấy áp vào code: I1 (ghi từ khoá SAU commit + `$fresh` bỏ DELETE — MessageService.php ~180/428/456/467; agent báo đã TÁI HIỆN được deadlock), I2 (`MessageSearchIndex::fold($s, ?bool $useIntl)` có nhánh không intl), I3 (.env.example dòng 130-132); FE đã sửa store/chat.js, ConversationList, ChatSearchPopover, ChatDrawer (I4?), SearchChatTab, SearchPeopleTab — CHƯA rõ đã đủ chưa; I5 (bọc remove ở recall/purge) chưa kiểm.
Bước tiếp theo: (1) đọc `git diff HEAD` 2 worktree đối chiếu danh sách I1–I5 + minor trong ledger (`hrm-api/.superpowers/sdd/plan-gd51-tim-kiem-chat/progress.md`, mục "Final review"); làm nốt phần thiếu; (2) chạy PHPUnit 7 file GĐ51 + ChatApiTest + chat-tim-kiem.spec.ts; (3) 1 lượt re-review fix wave; (4) báo user + hỏi commit/push.
Blocked: —
Ghi chú: máy tải cao (load 15–35), API `artisan serve` 1 luồng ⇒ e2e chậm/timeout giả; tìm tin đo trực tiếp 12–65 ms. Server :8000 + :3000 đang chạy từ worktree GĐ51 (do Claude bật).

### Checkpoint — 07/12/2026
Vừa hoàn thành: design.md + Pen T1–T6b (user duyệt Pen 07/12) + plan.md.
Đang làm dở: —
Bước tiếp theo: user duyệt plan + chọn cách chạy; hỏi phép code (repo · nhánh · file · migration).
Blocked: chưa có phép code.
