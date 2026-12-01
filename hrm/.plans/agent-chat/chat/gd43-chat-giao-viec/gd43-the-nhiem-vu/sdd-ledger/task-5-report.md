# Task 5 — Web: nút thao tác trên thẻ nhiệm vụ (báo cáo)

Status: DONE_WITH_CONCERNS (các concern là bộ e2e cũ đỏ sẵn và một hành vi của BE, không phải lỗi của task này)

## Commit
- hrm-client `gop_db-chat-the-nhiem-vu`: **14abcc36b** `feat(chat-web): nút thao tác trên thẻ nhiệm vụ`
  - components/chat/TaskCard.vue (sửa), components/chat/TaskCardActionForm.vue (mới), components/chat/ChatMessageItem.vue, components/chat/ChatPane.vue
  - Không commit .env (BASE_API_URL :8085). `utils/chat/chatApi.js` là helper dùng chung nên KHÔNG sửa: ChatPane gọi `$axios` trực tiếp.
- e2e (ngoài git): `HRM/e2e/tests/assign/chat-task-card-actions.spec.ts` (mới, 8 ca)

## Đã làm
- **TaskCard.vue**: nút vẽ theo `card.actions` (BE). Kiểu và icon chọn theo `key`, xếp theo button-convention: chính (teal) → phụ → nguy hiểm (đỏ) → Xem chi tiết (tertiary). Hiện thẳng tối đa 3 nút, phần còn lại vào "⋯" (`V2BaseRowActions`, menu gắn ra body). Cụm nút `mr-2 mb-2`, nút cuối `mb-2`. Mọi thẻ đều có "Xem chi tiết". `actions: []` thì chỉ còn nút đó.
  - `requires: null`: start/resume/approve_start gửi ngay. approve_result và extension_approve hỏi `$confirm` trước (skill 6c: Duyệt phải hỏi; design §4 ghi "đổi ngay / 1 bấm" — với Duyệt tôi theo skill, vì skill thắng spec về trình bày).
  - `requires: panel` (transfer/assign/reassign) thì emit `open` để mở TaskPanel.
  - note / reason / percent / extension mở `TaskCardActionForm` ngay trên thẻ.
  - API gọi (dùng `action.to_status`, FE không map trạng thái):
    - result: PUT tasks/{id} `{is_import_result, status, result_text, progress_percent:100}`
    - reject_result: `{status, is_import_result, reject_reason}`
    - refuse: `{action:'refuse', status_note}`
    - progress: POST daily-report/save, chỉ gửi `progress_pct` (ngày hôm nay theo giờ máy). BE trả 200 nhưng `success:0` thì cũng coi là lỗi.
    - extend: POST tasks/{id}/extension-requests
    - extension_approve / extension_reject: `reject_reason`
  - Lớp tải `$safeLoadingStart/Finish`, khoá nút bằng `interactable`. Lỗi: `notifyError` (403/500 interceptor đã toast thông điệp BE). 422/400 thì hiện lỗi dưới ô; với Báo kết quả còn có nút "Mở đầy đủ". Thành công hay lỗi đều emit `refresh`.
  - `pending_extension` hiện 1 dòng "Đề nghị gia hạn tới dd/mm/yyyy · lý do".
  - Watch `card.actions === null` (gói socket trung lập, thẻ không xám) thì emit `refresh`.
- **TaskCardActionForm.vue**: chỉ dùng V2Base* (Label/Input number/DatePicker/Textarea/Error/Button). Kiểm bắt buộc và 0–100 rồi báo cùng lúc mọi ô. Nút: Gửi/Lưu/[nhãn nút] (đỏ với lý do) · "Mở đầy đủ" (chỉ Báo kết quả) · Hủy.
- **ChatMessageItem.vue**: chuyển tiếp `open-full` thành `open-task-result`, `refresh` thành `refresh-task-card`.
- **ChatPane.vue**:
  - `refreshTaskCardSoon(id)` gom theo task_id 250ms, gọi `refreshTaskCard`: GET `chat/task-cards/{id}` kèm X-Silent-Errors rồi thay card của MỌI tin thẻ cùng task. Khối xám giữ nguyên. 404 thì thành "đã xoá"; 403 thì bỏ hết nút.
  - `onTaskUpdated`: không thay thẻ bằng gói trung lập nữa mà tải lại theo người xem. Riêng chuyển xám ⇄ thường (rời / về lại nhóm, xoá) thì vẫn thay thẳng bằng gói socket như trước; thẻ thường mới có actions null nên tự tải lại nút.
  - `openTaskResult` gọi `taskPanel.open({id})` (tab Kết quả, sẵn form). TaskPanel `@saved` thì tải lại thẻ của việc đang mở.

## TDD
- RED (client chạy code gốc HEAD 5bcb670, 3 file khôi phục tạm, file form xoá tạm): `1 failed, 7 did not run`. C1 `Expected: 1 … chat-taskcard-btn-` (thẻ gốc không có nút).
- GREEN (code mới): **`8 passed (3.4m)`** (lần cuối, có thêm kiểm "Mở đầy đủ" + cờ inDrawer).
- Các ca: C1 người ngoài (thành viên nhóm, không vai) chỉ có "Xem chi tiết" (API actions [] + DOM 1 nút, không "⋯"); bấm thì TaskPanel mở · C2 Bắt đầu thành "Đang thực hiện" · C3 Cập nhật % 70: thanh 70% (tỉ lệ width 0.7), DB progress 70; để trống thì báo bắt buộc · C4 Xin gia hạn (bấm Gửi khi trống thì 2 lỗi cùng lúc) thì người giao thấy "Duyệt gia hạn"; **2 tab người giao**: tab 1 duyệt, hạn đổi; tab 2 (chưa tải lại) bấm thì toast BE "…đề nghị gia hạn đang chờ" và thẻ tự tải lại, hết nút, hạn mới; DB chỉ 1 đề nghị · C5 Báo kết quả: trống thì báo lỗi, "Mở đầy đủ" mở TaskPanel có form, gửi ghi chú thì "Hoàn thành - Chờ duyệt", result_text vào DB; người duyệt có approve_result + reject_result · C6 Duyệt kết quả teal rgb(26,188,156), Trả lại màu khác (đỏ); Trả lại trống thì lỗi; Duyệt (confirm) thì "Hoàn thành", status 8 · C7 đo DOM · C8 daily-report.
- Ca "hai tab cùng bấm" chuyển sang Duyệt gia hạn. Lý do: thử với Duyệt kết quả / Trả lại thì BE **cho phép** DONE → REJECTED (tab chậm bấm Trả lại sau khi tab kia đã Duyệt vẫn thành công, việc thành "Từ chối kết quả"). Bắt đầu 2 lần cũng không lỗi (cùng trạng thái là no-op). Xem concern 2.

## Đo DOM (C2/C7, getBoundingClientRect)
| Nơi | viewport | card L–R | cột hội thoại (.cp__scroll) L–R | nút xa nhất | overflowX | số phần tử | khoảng cách nút |
|---|---|---|---|---|---|---|---|
| Trang nhóm (Chờ bắt đầu) | 1440 | 688–1088 | 378–1120 | 954 | 0 | 4 (3 nút + ⋯) | [12,12] |
| Màn Tin nhắn (Đang thực hiện) | 1440 | 688–1088 | 378–1120 | 1051 | 0 | 4 | [12,12] |
| Ngăn trượt (inDrawer=true) | 1440 | 688–1088 | 378–1120 | 1051 | 0 | 4 | [12,12] |
| Màn Tin nhắn | 1280 | 528–928 | 378–960 | 891 | 0 | 4 | [12,12] |
| Ngăn trượt (inDrawer=true) | 1280 | 528–928 | 378–960 | 891 | 0 | 4 | [12,12] |
Trang không tràn ngang. Menu "⋯" trong ngăn có z-index > 1035 (nằm trên ngăn).

## Màn Báo cáo ngày (nợ Playwright của Task 1) — C8 PASS
Dữ liệu: 2 việc có quy tắc ngày.
- Việc A: hôm qua 80%, hôm nay nhập 50 (thấp hơn).
- Việc B: hôm qua 30%, hôm nay nhập 95 (cộng dồn 125%, luật cũ sẽ báo lỗi).

Kết quả sau "Lưu tất cả":
- Toast "Lưu tiến độ thành công".
- `getByText(/vượt 100%/)` = 0, `.text-danger` trong 2 thẻ = 0, không toast lỗi.
- DB progress_pct = [50, 95].

Việc thật của namdangit đang có quy tắc báo cáo (1 việc) bị tắt `is_active` tạm trong lúc chạy, để "Lưu tất cả" không ghi 0% vào việc đó. afterAll bật lại.

## Bộ e2e liên quan (cùng env, --workers=1 --retries=0)
| Suite | Code mới | Code gốc (HEAD 5bcb670, khôi phục tạm) |
|---|---|---|
| chat-core | 1 failed · 5 did not run · 2 passed (ca "Realtime") | y hệt |
| chat-task-status | 1 failed · 2 passed (T3 Realtime) | y hệt |
| chat-drawer | 1 failed · 8 did not run · 1 passed (N2: `pane.locator('textarea')` không thấy) | y hệt |
| workspace-tasks | 1 failed · 10 did not run · 1 passed (ca 2: `ws-panel-chat` không có) | y hệt |
| task-panel-v2 | **8 passed** | — |

Chạy lại phần "did not run" bằng `--grep-invert` bỏ ca đỏ sẵn:
- chat-core: 1 failed (GĐ2 `#`: `chat-composer-input` "Not an input element") · 1 did not run · 5 passed
- chat-drawer: N3 failed (nút chat-new ẩn, phụ thuộc trạng thái N2) · 7 did not run · 1 passed
- workspace-tasks: ca 5 failed ("Not an input element") · 7 did not run · 3 passed

Cả 3 tập con này chạy trên code gốc cho ra **y hệt** (cùng ca, cùng số).

Nguyên nhân:
- Ca Realtime đỏ vì local không có socket.
- Các ca còn lại đỏ vì spec cũ còn nhắm `textarea` / `toHaveValue` trên ô soạn, trong khi ô soạn nay không còn là thẻ input (GĐ44 soạn có định dạng). Task này không đụng ô soạn.

Hệ quả: các ca đằng sau trong chat-drawer / workspace-tasks vẫn chưa chạy được ở cả 2 phiên bản.

## Tự soát
- Nút chỉ hiện theo actions BE. Không có cờ quyền FE, không disable nút để thay cho ẩn.
- Không N+1 request: nhiều thẻ cùng task hoặc nhiều sự kiện liền nhau chỉ thành 1 GET (gom 250ms).
- Số hiển thị: `toLocaleString('en-US')` giữ nguyên.
- Grep: không có `<input|<textarea|<button` thô trong file mới.

## Concerns
1. **Môi trường**:
   - Client :3085 chết vì hết bộ nhớ (Node 12 heap) lúc biên dịch lần đầu. Tôi đã bật lại: `NODE_OPTIONS=--max-old-space-size=8192 DEV_SERVER_PORT=3085 npm run dev` (pid 18384).
   - API :8085 bật lại với `PHP_CLI_SERVER_WORKERS=4` (pid cũ 13695 đã kill theo PID; theo memory php -S 1 luồng làm e2e fail giả).
   - Log: scratchpad client3085.log / api8085.log.
   - Cả 2 cổng vẫn đang chạy; tắt khi xong GĐ.
2. **BE cho DONE → REJECTED**: người duyệt bấm "Trả lại" ở tab cũ sau khi việc đã Hoàn thành thì BE vẫn nhận, việc thành "Từ chối kết quả". Thẻ mới tải lại không còn nút Trả lại ở trạng thái Hoàn thành, nên chỉ lọt qua tab cũ. Tôi chưa kiểm xong xem đây có phải hành vi cố ý ("hủy duyệt") trong `getAllowedNextStatuses` hay không. Đề nghị controller xem lại.
3. **Lệch design**: Duyệt kết quả, Duyệt triển khai, Duyệt gia hạn có hỏi xác nhận (skill 6c), design §4 ghi "đổi ngay / 1 bấm". Bắt đầu / Làm tiếp đổi ngay không hỏi.
4. **Chưa phủ e2e**: Từ chối nhận (refuse) và nút mở TaskPanel (transfer…) có code nhưng chưa có ca e2e riêng. Người làm ở Chờ bắt đầu thấy "Chuyển người khác" (DOM), bấm thì mở TaskPanel như "Xem chi tiết", chưa kiểm riêng.
5. GET `chat/task-cards` không biết hội thoại. Với thẻ 1–1, sau tải lại, người đã mất vai sẽ thấy dữ liệu theo TaskAccess, không theo luật "direct chỉ cho 3 vai" của T2. Thẻ xám (moved) thì không bị thay.

---

## Fix round 1 — commit **9457f802f** `fix(chat-web): giữ form thẻ khi tin thẻ cập nhật`

### Đã sửa
1. **Socket cập nhật tin thẻ làm đóng ô đang nhập và nút chớp** (Important 1).
   - `ChatPane.replaceMessage`: khi tin mới là thẻ nhiệm vụ có `actions === null` (gói trung lập), không xám, còn tin cũ đang có mảng `actions` (cùng task, không xám), thì giữ `actions` + `pending_extension` cũ rồi gọi `refreshTaskCardSoon(id)`.
   - Điều này áp cho mọi đường `replaceMessage`: message.updated / pinned / unpinned.
   - Ngoài ra, watcher `buttons` của `TaskCard` không đóng form khi `card.actions === null` (đang chờ tải lại).
2. **Dọn e2e không bỏ sót** (Important 2).
   - `restorePausedRules()` là lệnh tinker riêng, chạy ĐẦU `afterAll` trong `try/finally`.
   - Phần dọn việc và phần dọn nhóm tách 2 lệnh. `api.dispose()` nằm trong `finally`.
   - C8 cũng tự bật lại quy tắc trong `finally` ở cuối ca.
3. **Tuỳ chọn, đã làm**:
   - Lỗi 422/400 chỉ hiện dưới ô khi `form.key === action.key`, và khi đó không toast lặp. Nút khác lỗi thì chỉ toast.
   - Thành công ở nút khác không đóng ô đang mở.
   - Lỗi `success:0` của Cập nhật % hiện dưới ô, không toast lặp.

### Ca phủ
- **C3b (mới):**
  - Người làm mở ô Báo kết quả và gõ "Đang gõ dở kết quả".
  - Bơm gói `message.updated` trung lập (tin thẻ lấy từ API, `card.actions = null`) qua `window.$nuxt.$root.$emit('chat-event', …)` — đúng đường `ChatPane.onSocket`.
  - Đo số nút ngay sau `$nextTick`, phải bằng trước đó. Sau 1,5s: ô vẫn mở, giữ nguyên chữ, nút Báo kết quả còn.

### Lệnh / kết quả
- RED (commit 14abcc36b, chỉ chạy C1–C3b bằng `-g "C1\.|C2\.|C3"`): `1 failed, 3 passed`. C3b `Expected: 3, Received: 1` (nút tụt còn "Xem chi tiết").
- GREEN (cả spec): **`9 passed (2.9m)`**. Số đo DOM không đổi so với lần trước (gap 12, overflowX 0, cả ngăn trượt lẫn màn Tin nhắn ở 1280/1440).
- Sau khi chạy, kiểm DB bằng tinker:
  - Quy tắc báo cáo việc thật của NV13: `inactive=0 active=1`.
  - Dữ liệu thử còn sót: `leftover=0`.

Tóm tắt: Fix 1/1 — 2 Important + 1 tuỳ chọn đã xử lý; chat-task-card-actions 9/9 passed.
