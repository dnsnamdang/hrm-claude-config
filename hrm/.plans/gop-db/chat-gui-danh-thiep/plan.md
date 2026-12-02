# Chat — Gửi danh thiếp (Issue #110 · ISS-202612-0008) — @cuong61n

Nguồn: Issue 110 trên prod (/assign/issues?open_issue=110), tạo từ tin nhắn của Đào Thị Thúy 15:25 01/12 — "Chat chưa có gửi danh thiếp". Loại: Yêu cầu thay đổi, ưu tiên Trung bình, hạn 01/12 17:00.

## Phase 0 — Thiết kế (tham khảo Zalo)
- [x] 01/12 Đọc issue 110 + tin gốc trên prod (chỉ đọc qua tinker): không có mô tả thêm, không tệp kèm
- [x] 01/12 Rà code chat: đã có kiểu tin `type=card` (attachable task / issue) → danh thiếp dùng lại, thêm `attachable_type=employee`
- [x] 01/12 Vẽ design pen `~/Downloads/meeting-mobile_v2.pen`, board "CHAT · Gửi danh thiếp (ISS-202612-0008)": A1 bảng Gửi kèm có ô Danh thiếp · A2 màn chọn nhiều nhân viên (có Danh thiếp của tôi, Gần đây) · A3 tin thẻ danh thiếp (Nhắn tin / Gọi điện) · W1 web icon trên thanh soạn tin + thẻ · W2 popup V2BaseModal chọn nhiều · ghi chú đối chiếu Zalo
- [ ] Chờ user chốt: hiện SĐT trên thẻ? cho gửi danh thiếp khách hàng/liên hệ CRM? thêm lối Chia sẻ danh thiếp từ hồ sơ NV?

- [x] 01/12 User chốt: tin CHỈ gồm 1 SĐT hoặc 1 mã NV → gửi tự thành danh thiếp
- [x] 01/12 Kiểm dữ liệu prod (chỉ đọc): SĐT ở `employee_infos.telephone` / `personal_telephone`; 16 số dùng chung giữa NV đang làm (số tổng đài 02433916161 có 49 NV); 0 mã NV dạng giống SĐT → SĐT và mã NV không lẫn nhau
- [x] 01/12 Vẽ thêm mục 2 trên board pen: B1 gõ SĐT → gợi ý trên ô soạn (có ✕ gửi dạng chữ) · B2 gõ mã NV · B3 gửi xong thành thẻ · B4 số trùng nhiều NV → chọn người + khung quy tắc (chuẩn hoá +84/khoảng trắng, chỉ NV đang làm, không khớp → gửi chữ + SĐT thành link, BE kiểm lại lúc nhận tin)
- [x] 01/12 User chốt thêm: dòng gợi ý chỉ ghi "Gửi danh thiếp" (+ tên người ở dòng phụ); thẻ có thêm Email; tin chỉ gồm 1 email cũng thành danh thiếp
- [x] 01/12 Kiểm prod (chỉ đọc): email ở `employee_infos.email` (+ `personal_email`), 1.031 NV đang làm, 0 email trùng
- [x] 01/12 Sửa pen: thêm dòng Email vào mọi thẻ (A3, W1, B3); đổi chữ gợi ý B1/B2/B4 thành "Gửi danh thiếp"; thêm màn B5 gõ email; cập nhật khung quy tắc + ghi chú
- [x] 01/12 User chốt: GIỮ nút ✕ trên dòng "Gửi danh thiếp"; email = email công ty dùng để đăng nhập (`employees.email`, login ở `AuthNewController::login`), không dùng `personal_email`
- [x] 01/12 Kiểm prod (chỉ đọc): `employees.email` 2.034 dòng, 0 trùng; NV đang làm 100% khớp `employee_infos.email`. Đã cập nhật khung quy tắc + ghi chú trên pen
- [x] 01/12 User chốt "ok, làm đi": SĐT chỉ tra `employee_infos.telephone` (số công việc)

## Phase 1 — BE / Web / App (đang làm 01/12)
Code BE + web: lúc đầu làm ở worktree riêng, user hỏi sao không làm thẳng `gop_db` đang chạy :3002 ⇒ đã chuyển toàn bộ sang `HRM/worktrees/gop_db-api` + `gop_db-client` (nhánh `gop_db`, CHƯA commit), xoá worktree tạm. Chạy thử: client :3002 / API :8003 (và :8000).

### BE
- [x] 01/12 `ChatMessage::ATTACH_EMPLOYEE = 'employee'` — tin thẻ danh thiếp dùng lại `type=card`
- [x] 01/12 `ContactCardService` mới: `detect()` nhận dạng SĐT (0 / +84 / 84, bỏ khoảng trắng . - ( )) / email / mã NV; `lookup()` chỉ NV đang làm (SĐT = `telephone`, email = `employees.email` đăng nhập, mã = `employee_infos.code`); `cards()` dựng thẻ 2 query/lô, NV nghỉ ẩn SĐT/email
- [x] 01/12 `MessageService`: `resolveCard` nhận `employee` ở mọi loại hội thoại (người nghỉ/không tồn tại ⇒ 422 `card`); `sendContactCards()` mỗi người 1 tin; thu hồi được thẻ danh thiếp của mình (24h)
- [x] 01/12 `ChatPresenter`: thẻ danh thiếp trong tin (`card.type=employee`), `can_recall` cho thẻ danh thiếp, dòng xem trước/push `[Danh thiếp] Tên`
- [x] 01/12 Route `GET chat/contact-lookup`, `POST chat/conversations/{id}/contact-cards`, `POST chat/direct/{employeeId}/contact-cards` + `SendContactCardsRequest` (≤ 50 người); `directory?contact=1` tìm thêm SĐT/email và có cả chính mình
- [x] 01/12 Kiểm bằng tinker trên DB local (transaction rollback): detect 10 chuỗi đúng; lookup SĐT/mã/email (hoa thường) ra đúng 1 người, số tổng đài 02433916161 ra 43 người; gửi 2 thẻ OK + preview "[Danh thiếp] Bùi Ngọc Ánh"; thu hồi OK; id không tồn tại / người nghỉ ⇒ 422

### Web (hrm-client)
- [x] 01/12 `ContactCard.vue` (thẻ trong tin: ảnh, tên, chức danh · mã phòng, Mã NV, SĐT, email; nút Nhắn tin / Sao chép SĐT; bấm đầu thẻ ⇒ popup hồ sơ chat)
- [x] 01/12 `ContactCardModal.vue` (V2BaseModal "Gửi danh thiếp": tìm, tick nhiều, ghim "Danh thiếp của tôi", chế độ chỉ liệt kê người cùng 1 số)
- [x] 01/12 `ChatComposer`: nút "Gửi danh thiếp" trên thanh công cụ; dòng gợi ý "Gửi danh thiếp" + ✕ khi cả ô là 1 SĐT/mã NV/email (`utils/chat/contactCard.js`), Enter gửi thẻ; nhiều người ⇒ khung vàng bấm để chọn
- [x] 01/12 `ChatPane`: mở popup, gọi API gửi nhiều thẻ (cả 1–1 chưa có hội thoại); `ChatMessageItem` hiện thẻ; `chatFormat.previewText` "[Danh thiếp] Tên"
- [x] 01/12 Sửa lỗi treo trang ở popup: ô tick `b-form-checkbox` tự bắn `input` khi giá trị đổi từ ngoài ⇒ lật vô hạn; nay ô tick chỉ hiển thị, bấm cả dòng mới đổi
- [x] 01/12 Test Playwright trên :3002 (TK namdangit, nhóm [TEST-ISSUECHAT] id 74): popup tìm "nguyễn" tick 2 người ⇒ Gửi ra 2 thẻ (đủ Mã NV/SĐT/email), dòng hội thoại "Bạn: [Danh thiếp] …"; gõ `0969 633 163` ⇒ gợi ý đúng 1 người, Enter ra thẻ + ô soạn trống; gõ mã `10410007` / email viết HOA ⇒ gợi ý đúng; ✕ ⇒ gửi chữ (không ra thẻ); "ok", "gọi 0969633163 nhé", "500000" ⇒ không gợi ý; `024 3391 6161` ⇒ khung vàng 43 người, bấm ⇒ popup 43 dòng, chọn 1 gửi ra thẻ; bấm đầu thẻ ⇒ popup hồ sơ; "Nhắn tin" ⇒ `/assign/messages?to=<id>`; không lỗi JS

- [x] 02/12 User góp ý thẻ web: chân thẻ 2 nút dính nhau ⇒ làm theo design: 2 nửa phẳng, chữ xanh, vạch dọc ngăn giữa; bỏ nhãn "Danh thiếp" trên đầu thẻ; tên / chức danh / email bị cắt ⇒ rê chuột hiện đủ (title); bỏ nền bong bóng quanh thẻ (thẻ đứng riêng như design)
- [x] 02/12 User chốt: nút thứ 2 là **Gọi điện = gọi thoại trong app** (như nút gọi của chat), bỏ "Sao chép SĐT"; máy chủ chưa bật gọi trong app (local `calls/config enabled=false`) ⇒ dự phòng `tel:` SĐT công việc. Thẻ của chính mình / người nghỉ: không có 2 nút. Đã sửa ghi chú trên pen
- [x] 02/12 E2E web Playwright (script `web_e2e.py`, 47 ca, 2 TK namdangit + manhnv.kd1): **47/47 PASS** — popup (ghim Danh thiếp của tôi, tìm theo SĐT / email / không ra, tick bỏ tick, Hủy, mở lại sạch, bấm Gửi 2 lần chỉ +2 thẻ), thẻ (đủ trường, không nhãn, tooltip, không nền bong bóng, chân thẻ chia đôi, thẻ mình không nút, Gọi điện ⇒ tel: khi tắt gọi trong app), gợi ý (SĐT có khoảng trắng / +84 / mã NV / email HOA ⇒ có; "ok", câu có số, "500000", số không ai dùng, email lạ, 2 mã ⇒ không; Enter gửi thẻ + xoá ô; ✕ gửi chữ; gõ lại hiện lại; Enter 2 lần chỉ +1; số tổng đài 43 người ⇒ khung vàng, Enter gửi chữ, bấm ⇒ popup 43 dòng, gửi 2), thu hồi thẻ của mình, My Documents, chat 1–1 chưa có hội thoại (tạo hội thoại), TK nhận xem thẻ + Nhắn tin + mở hồ sơ, người trên thẻ nghỉ việc (ẩn SĐT/email/nút, gõ mã không gợi ý), không lỗi JS
- [x] 02/12 Commit + push `gop_db`: hrm-api `3e76fcccf`, hrm-client `2739c10e6` (rebase lên origin/gop_db, không conflict)
- [x] 02/12 Deploy PROD `~/build_tpe.sh`: hrm-api `3e76fcccf` + hrm-client `2739c10e6`, route:cache OK (3 route contact-lookup / contact-cards có trong route:list), API trả 401 khi chưa đăng nhập (route tồn tại), trang login 200, laravel.log không lỗi liên quan

### App (TPE_APP)
- [x] 01/12 Code xong ở worktree `HRM/worktrees/chat-danh-thiep-app` nhánh `feature/chat-danh-thiep` (từ origin/develop, CHƯA commit): ô Danh thiếp trong bảng Gửi kèm (`attach_sheet.dart`), màn chọn nhiều `contact_picker_page.dart` (khuôn màn chọn chung, ghim Danh thiếp của tôi, tối đa 50), thẻ `contact_card.dart` (Nhắn tin / Gọi điện tel:, Đã nghỉ việc, deleted), dòng gợi ý `contact_suggest.dart`, bỏ Chia sẻ/Sửa/Tạo nhiệm vụ trên tin danh thiếp, xem trước "[Danh thiếp] Tên" (ghim, trích dẫn)
- [x] 01/12 `dart analyze lib/ui/chat` không lỗi mới; 3 file test mới 22/22 qua; `test/ui/chat` 1103 qua, 4 trượt có sẵn trên develop (workspace_info_test ×3, chat_list_tabs_test ×1)
- [x] 02/12 Gọi điện trên thẻ = gọi thoại trong app (`_startCall`), tính năng gọi tắt ⇒ `_callPhone` (tel:) như nút header; thẻ mình / người nghỉ không nút Gọi; sửa test ⇒ 22/22 qua, analyze sạch
- [x] 02/12 Commit + push `develop` `7881d0b` (code đã chuyển từ worktree tạm sang checkout TPE_APP develop để build được)
- [ ] Test tay: iOS simulator đang bị user dùng (đang bấm thử Gửi danh thiếp) ⇒ dừng thao tác iOS; Android emulator đang build — chưa xong
- [ ] User chốt: màu đầu thẻ app đang theo màu chat app `#225AA6` (design/web dùng teal `#0E8FA8`); màn chọn app không có avatar, bỏ nhóm "Gần đây" (không có API)
