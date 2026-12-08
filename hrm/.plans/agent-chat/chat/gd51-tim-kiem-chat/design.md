# GĐ51 — Ô tìm kiếm chung của Chat (popover Chat / Nhân sự) + tìm nhân sự thông minh

> Mở 07/12/2026 · Trạng thái: **ĐÃ DEPLOY PROD TPE 08/12/2026** (api 9ac995b07 · client 3e706a014); dev hrm_crm chưa; app chưa làm — xem plan.md checkpoint.
> Phạm vi: web hrm-client (ChatShell + ChatDrawer) + hrm-api. App mobile: chưa làm giao diện (API dùng chung được).

## 1. Vì sao làm

- Tìm nhân sự ở "Tin nhắn mới" kém: gõ **"Thuý"** không ra **"Đào Thị Thúy"**.
  Nguyên nhân (đã kiểm DB local `db_gop_6_11` 07/12): GĐ50 (#117) cho từ khoá CÓ dấu so `LOWER(fullname) COLLATE utf8mb4_bin`
  ⇒ phân biệt từng byte; DB lưu "Thúy" (dấu trên **u**, kiểu cũ), user gõ "Thuý" (dấu trên **y**, kiểu mới) ⇒ 0 kết quả
  (cùng từ so `_ci` ra 18 người). Ngoài ra: nhiều từ phải liền + đúng thứ tự; gõ "dao" không ra "Đào" (`_ci` coi đ ≠ d);
  kết quả xếp theo công ty/phòng chứ không theo độ khớp.
- User muốn đổi luôn cách tạo tin nhắn mới (07/12): **bấm ô tìm ở cột trái ⇒ popover như Telegram, có tab**, tìm theo tab;
  tab Nhân sự có sẵn nút **Chat / Gọi thoại / Gọi video** trên từng người.

## 2. Đã chốt với user (07/12/2026)

| # | Chốt |
|---|------|
| C1 | Popover có 2 tab **Chat** · **Nhân sự**. Tab **Tài nguyên** bỏ — làm sau, có thể tìm ở panel phải. |
| C2 | Tab Chat tìm **cả nội dung tin** + tên nhóm / tên người hội thoại 1–1. |
| C3 | Tìm nội dung tin theo **cách 2: bảng từ khoá riêng có index** (không `LIKE` trên bảng tin; không giải mã quét). Lý do: nhanh ở quy mô 1–2 nghìn người và vẫn chạy khi bật mã hoá chat (`ma-hoa-tin-nhan-va-bat-cap-nhat-app`). Đổi lại: chỉ khớp **từ trọn hoặc phần đầu từ** ("báo" ra "báo giá", "áo" không ra). |
| C4 | Tab Nhân sự dùng tìm thông minh (mục 5) + 3 nút Chat / Gọi thoại / Gọi video trên mỗi dòng. |

## 3. Mục tiêu · không làm · cấm

**Mục tiêu**
- Một chỗ tìm duy nhất cho chat web: hội thoại, tin nhắn, nhân sự.
- Gõ tên kiểu nào cũng ra người: dấu cũ/mới, không dấu, đ/d, đảo thứ tự từ, một phần tên.
- Từ danh sách nhân sự bắt đầu chat hoặc gọi ngay, không qua popup trung gian.

**Không làm đợt này**
- Tab Tài nguyên (tệp/ảnh/link toàn cục). Giao diện app mobile.
- Tìm trong bình chọn, thẻ nhiệm vụ/vấn đề, tin hệ thống, ghi chú, nhắc việc, vị trí.
- Khớp chuỗi giữa từ ("áo" trong "báo"), tìm gần đúng / sai chính tả.

**Cấm (làm được vẫn là hỏng)**
- Lộ tin của hội thoại mình không được xem (đã rời, đã xoá lịch sử phía mình, tin đã ẩn với mình, tin đã thu hồi).
- Làm chậm gửi tin thấy được.
- Bảng từ khoá lưu chữ đọc được — sẽ vô hiệu hoá dự án mã hoá (mục 6.1).
- Phá hành vi GĐ50: gõ "yến" lại ra "Nguyễn"/"Uyên".

## 4. Giao diện (web)

Bản vẽ: **`tim-kiem-chat.pen`** cùng thư mục (6 khung T1–T6). `mockup.html` là bản HTML vẽ dở — chỉ dùng phần
bảng TOKEN đo từ SCSS ở comment đầu file; `gd51-helpers.js` là script vẽ Pen.

- **Mở:** focus / bấm ô "Tìm" ở đầu cột hội thoại (`ConversationList.vue`), hoặc Ctrl K. Popover phủ **vùng danh sách của
  cột trái** (rộng bằng cột, cao tới đáy cột) — như Telegram; cột chat giữa không bị che. Áp cả ChatShell (trang
  `/assign/messages`) và ChatDrawer. ⚠️ Sửa 07/12: ngăn trượt KHÔNG còn 360px — từ 14/11 phủ từ mép phải tới sát
  sidebar; ngăn < 980px thì cột hội thoại thu 68px (không có ô tìm) ⇒ xem Q1.
- **Đóng:** Esc, bấm ra ngoài popover, hoặc chọn một kết quả. Đóng thì ô tìm giữ chữ? ⇒ **xoá chữ** (đề xuất: mở lại
  là trắng, giống Telegram). Danh sách hội thoại phía sau **không còn lọc tại chỗ** theo ô tìm như hiện nay.
- **Tab:** Chat (mặc định) · Nhân sự; mỗi tab hiện số kết quả khi có từ khoá. Mục "+ Mới → Tin nhắn mới" mở popover ở
  tab **Nhân sự** (thay popup `DirectoryModal`). "+ Mới → Tạo nhóm trao đổi" giữ nguyên.
- **Tab Chat — chưa gõ:** "Gần đây" = các hội thoại mới hoạt động nhất (tối đa 8).
- **Tab Chat — có từ khoá:** khối **Hội thoại** (khớp tên nhóm / tên hoặc mã NV người kia ở 1–1, 5 dòng + "Xem thêm")
  rồi khối **Tin nhắn** (mới nhất trước, cuộn tải thêm). Dòng tin: avatar + tên hội thoại · giờ gửi; dòng dưới
  "Người gửi: đoạn trích…" có tô phần khớp. Bấm dòng tin ⇒ mở hội thoại và nhảy tới tin (`?message=` đã có, ChatPane).
- **Tab Nhân sự:** chọn công ty (giữ như DirectoryModal; mặc định công ty theo hồ sơ của mình) + danh sách.
  Dòng: avatar + tên (tô phần khớp) · dòng dưới chức danh · mã phòng · mã công ty; bên phải 3 nút icon
  **Chat · Gọi thoại · Gọi video** — chỉ hiện khi rê chuột / dòng đang chọn (Q4). Bấm dòng = Chat.
  Chat ⇒ mở hội thoại 1–1 đã có (`conversation_id` trong kết quả) hoặc tạo mới như DirectoryModal đang làm.
  Gọi ⇒ `store.dispatch('call/startCall', { employeeId, media, name })` ngay, không mở hội thoại trước.
- **Phím:** ↑ ↓ chọn dòng, Enter = bấm dòng, Tab / Ctrl+→← đổi tab (đề xuất), Esc đóng.
- **Tô phần khớp:** dùng lại `utils/chat/mentionSearch.js` (`fold`, `tokensOf`, `highlight`) — render `<mark>`, không `v-html`.

## 5. Tìm nhân sự thông minh (BE — `chat/directory` + ô tìm hội thoại)

Áp cho mọi nơi gọi `GET chat/directory` (popover Nhân sự, Gửi danh thiếp, gợi ý @ bình luận, chọn người nhận báo lỗi,
**app mobile**) và phần tên người ở tìm hội thoại (`ConversationService`, đang gọi `DirectoryService::whereName`).

1. **Tách từ, AND:** mỗi từ phải khớp 1 trong: tên · mã NV · mã phòng (+ email / SĐT khi `contact=1` như hiện có).
   Không cần liền, không cần đúng thứ tự. Tối đa 6 từ.
2. **Dấu kiểu cũ ≡ kiểu mới:** từ khoá có dấu ⇒ sinh thêm biến thể đổi vị trí dấu ở các cặp `oa oe uy`
   (Thuý ↔ Thúy, Hoà ↔ Hòa, Khoẻ ↔ Khỏe, Thuỷ ↔ Thủy…) rồi so phân biệt dấu (giữ GĐ50) với OR các biến thể.
   Chuẩn hoá NFC từ khoá trước khi so (Normalizer). Dữ liệu tên lưu NFD (nếu có) — builder kiểm DB và quyết.
3. **Không dấu:** như cũ (`_ci`) + đ/Đ → d ở cả cột lẫn từ (cùng cách `WorkspaceMentionSuggestService::fold`).
4. **Xếp hạng khi có từ khoá — CHỈ khi client xin (`sort=relevance`)**: tên gọi (từ cuối của tên) trùng một từ gõ >
   tên bắt đầu bằng từ đầu > mã NV trùng > còn lại; cùng hạng giữ thứ tự cũ (công ty, mã phòng, tên). Không có từ khoá
   ⇒ thứ tự cũ. Mặc định (không gửi `sort`) giữ thứ tự cũ vì **app mobile đã cài chèn tiêu đề phòng ban theo dòng liền
   trước** (`TPE_APP directory_page.dart::_items()`, đã kiểm `origin/develop` 07/12) — đổi thứ tự cho mọi nơi sẽ làm
   một phòng hiện thành nhiều khúc. Popover mới gửi `sort=relevance`; các chỗ khác (danh thiếp, @ bình luận, báo lỗi) giữ nguyên.
   Điểm 1–3 (tách từ, dấu cũ/mới, đ/d) áp cho mọi nơi — không đổi thứ tự hiển thị.
5. **Tên nhóm** ở tìm hội thoại cũng tách từ AND + đ→d (hiện `w.name LIKE '%cả cụm%'` ⇒ "giá báo" không ra nhóm "Báo giá").

## 6. Tìm nội dung tin (BE)

### 6.1 Bảng từ khoá `chat_message_terms` (tên đề xuất)
- Mỗi tin `type = text` (kể cả tin kèm tệp) ⇒ tách **chữ thuần** (`COALESCE(body_text, body)`) + **tên các tệp đính kèm**
  thành từ: NFC → bỏ dấu → đ→d → chữ thường → tách theo ký tự không phải chữ/số; bỏ từ trùng.
- Lưu **băm có khoá** (HMAC-SHA256 với khoá riêng trong `.env`, cắt 8–16 byte) của **mỗi tiền tố dài 2…20 ký tự** của mỗi từ
  ⇒ tìm "báo" = tìm đúng băm của "bao". Không lưu chữ đọc được ⇒ bật mã hoá không phải làm lại.
  Từ khoá 1 ký tự không tìm (đủ cho thực tế; tránh bảng phình).
- Cột tối thiểu: `term_hash` (binary), `conversation_id`, `message_id`. Index chính `(term_hash, conversation_id, message_id)`;
  index `(message_id)` để xoá/sửa.
- Ghi: ngay sau khi tạo tin / sửa nội dung (xoá cũ ghi lại) / thu hồi (xoá) — cùng chỗ `MessageService` phát sự kiện.
  Chi phí ~vài chục dòng insert/tin; nếu đo thấy chậm ⇒ đẩy job queue (builder đo rồi chọn).
- Tin cũ: lệnh artisan `chat:search-index` chạy một lần, chia lô theo `id`, chạy lại được (idempotent), có `--from-id`.

### 6.2 Tìm
- Từ khoá ⇒ tách từ như trên ⇒ mỗi từ 1 băm (từ ≥ 21 ký tự cắt còn 20). Bỏ từ < 2 ký tự; không còn từ nào ⇒ không tìm tin.
- Lấy `message_id` có **đủ mọi băm** (GROUP BY message_id HAVING COUNT(DISTINCT term_hash) = số từ), giới hạn trong các
  hội thoại mình được xem; mới nhất trước; phân trang con trỏ theo `message_id` (30/lượt).
- Quyền xem (bám đúng luật đang có, builder đọc `ConversationAccess` + `MessageService::search` + danh sách tin):
  thành viên hội thoại; `message_id > cleared_before_message_id`; không có trong `chat_message_hides` của mình;
  `recalled_at IS NULL`; đã rời nhóm ⇒ theo luật hiện hành của việc xem lại nhóm đã rời (chỉ tin trước lúc rời, nếu luật đó là vậy).
- Trả: hội thoại (tên, avatar), người gửi, giờ, đoạn trích (đọc chữ thuần của đúng các tin trả ra — sau này là giải mã đúng các tin đó).

### 6.3 API (đề xuất)
- `GET chat/search/messages?q=&before_id=` ⇒ `{data: [...], next_before_id}`.
- Khối Hội thoại: dùng lại `GET chat/conversations?q=` (đã có) sau khi áp mục 5 cho phần tên người.
- Tab Nhân sự: `GET chat/directory` (đã có, mục 5).
- FE gọi song song khi gõ (debounce 300ms, huỷ request cũ — khuôn `MentionSuggest.vue`), số trên tab: Chat = số hội thoại khớp (Q3),
  Nhân sự = `meta.total` của directory.

## 7. Cách đã cân nhắc

| Cách | Được | Mất | Chọn? |
|------|------|-----|-------|
| 1. `LIKE '%…%'` trên `chat_messages` | Nhanh làm, khớp cả giữa từ | Hỏng khi bật mã hoá, chậm dần (không dùng index) | Không |
| **2. Bảng từ khoá băm tiền tố** | Nhanh, chạy được sau mã hoá | Chỉ khớp đầu từ, tốn chỗ, phải nạp tin cũ | **Có (user 07/12)** |
| 3. Giải mã quét tin gần đây mọi hội thoại | Khớp thiết kế mã hoá | Chậm, tin > 30 ngày không ra | Không |

Popover: phủ vùng danh sách cột trái (Telegram) vs. popover nổi rộng hơn cột đè lên khung chat — chọn phủ cột vì
ChatDrawer chỉ rộng 360px và không che hội thoại đang mở.

## 8. Ràng buộc

- Code tách nhánh mới từ `origin/gop_db`, worktree riêng ([[feature-moi-nhanh-rieng-merge-khi-user-bao]]).
  Có **migration mới** (bảng từ khoá) + **lệnh nạp tin cũ chạy trên prod** ⇒ hỏi riêng khi tới bước đó.
- Deploy trước ở cổng TPE (PHP 8.1).
- App mobile cũ vẫn gọi `chat/directory` ⇒ đổi cách tìm ở mục 5 phải giữ nguyên dạng dữ liệu trả về.
- Dự án mã hoá chat (chưa code) cần biết bảng này: ghi chú sang `ma-hoa-tin-nhan-va-bat-cap-nhat-app/`.

## 9. Để builder tự quyết (ghi lại khi quyết)

- Đồng bộ hay queue khi ghi từ khoá (đo trước).
- Độ dài băm, tên bảng/cột, kích thước lô backfill.
- Cách gom kết quả khi 1 từ khớp rất nhiều tin (giới hạn quét / thứ tự join).
- Component FE: tách `ChatSearchPopover.vue` + 2 khối con; `DirectoryModal` bỏ hay giữ cho chỗ khác.

## 9b. Quyết định UI tự chốt trên bản vẽ (07/12)

- U1. Popover nằm TRONG cột hội thoại, từ dưới hàng ô tìm tới đáy cột, rộng 320; che chip lọc + danh sách; ô tìm + "+ Mới" vẫn hiện.
- U2. Tab dùng khuôn `V2BaseTabNavigation` (Chat · Nhân sự), số kết quả ở viên số, chỉ hiện khi có từ khoá.
- U3. Tiêu đề khối ("GẦN ĐÂY", "HỘI THOẠI", "TIN NHẮN") theo `.cl__block-title` của cột.
- U4. Dòng kết quả cỡ Danh bạ cũ (avatar 34, padding 7×8) — không dùng dòng hội thoại 76px ⇒ thấy được nhiều dòng hơn.
- U5. Dòng đang chọn (phím ↑↓ hoặc rê chuột) nền #e6f5ef, chỉ 1 dòng sáng.
- U6. Tab Nhân sự: chưa gõ ⇒ gom theo phòng (dải phòng như Danh bạ cũ); có từ khoá ⇒ danh sách phẳng theo độ khớp.
- U7. Dòng tin: tên hội thoại · giờ; dưới "Người gửi: đoạn trích" tô phần khớp nền #fef3c7. Tệp hiện "📎 tên tệp".
- U8. BỎ nhãn "Ctrl K" trong ô tìm (user 07/12: làm ô quá hẹp) — rê chuột vào ô mới hiện tooltip "Tìm nhanh: Ctrl K". Có chữ ⇒ nút × xoá chữ. Placeholder "Tìm chat, nhân sự".
- U9. Chân popover 1 dòng gợi ý phím: "↑↓ chọn · Enter mở · Tab đổi tab · Esc đóng".
- U10. Tab đang xem rỗng mà tab kia có ⇒ nút "Xem N kết quả ở tab …".
- U11. Dòng phụ nhân sự "Chức danh (Mã phòng) · Mã cty" 1 dòng, cắt "…" + title khi dài; dòng đang hiện 3 nút CŨNG 1 dòng (07/12 user báo rê chuột bị giật vì dòng cao lên 48 → 62,7px; khác bản vẽ T4).
- U13 (07/12, user yêu cầu). Ô chọn công ty ở tab Nhân sự chỉ hiện MÃ công ty (ô đang chọn + danh sách thả xuống); rê chuột hiện tên đầy đủ; gõ tìm khớp cả mã lẫn tên. Khác bản vẽ T4 ("Tân Phát (TPE)").

## 9c. Đã chốt trên bản vẽ (user 07/12)

- Q1 = **(b)** Ngăn trượt hẹp (cột thu 68px): thêm **nút kính lúp** ở đầu cột thu (dưới nút mở rộng, tooltip "Tìm kiếm (Ctrl K)");
  bấm kính lúp / Ctrl K ⇒ TẠM mở cột 320 rồi mở popover; đóng popover ⇒ cột thu lại (khung T6a, T6b).
- Q2 = **5 dòng** ở khối Hội thoại rồi "Xem thêm N hội thoại".
- Q3 = Số trên tab Chat **chỉ đếm hội thoại** khớp; khối Tin nhắn không hiện tổng (không cần truy vấn COUNT tin).
- Q4 = 3 nút Nhắn tin · Gọi thoại · Gọi video **chỉ hiện khi rê chuột / dòng đang chọn bằng phím**; dòng khác không có nút
  ⇒ dòng phụ nhân sự đủ chỗ 1 dòng. (Đổi so với C4 "luôn hiện".)

## 10. Quyết định sau bước rà (07/12 — tự chốt, user xem lại)

- R1. Xếp hạng nhân sự chỉ bật bằng `sort=relevance` (mục 5.4) — lý do app cũ, đã kiểm code app.
- R2. Tên nhóm cũng tìm theo từ + đ→d (mục 5.5).
- R3. Ô **"Tìm trong hội thoại"** (ChatPane → `MessageService::search`, `LIKE` khớp cả giữa từ) **giữ nguyên** đợt này;
  dự án mã hoá đã có cách riêng cho ô này (giải mã + lọc PHP ≤ 5.000 tin). Hệ quả: cùng từ khoá, ô trong hội thoại có thể
  ra nhiều hơn ô chung (khớp giữa từ). Muốn đồng nhất thì làm đợt sau.
- R4. Đã kiểm code (builder): đã rời nhóm ⇒ `ConversationAccess::canRead` chặn (`left_at` rỗng mới đọc) ⇒ không tìm ra tin
  của nhóm đã rời. Nhiều chỗ tạo/sửa tin ngoài `send()` (forward, edit, recall, purge) ⇒ ghi từ khoá nên gom 1 chỗ (observer model).
- Bố cục tab Nhân sự (phẳng theo độ khớp hay gom phòng), chỗ đặt chọn công ty ở ngăn 360px, chip lọc có bị che không ⇒
  chốt trong `mockup.html`.
