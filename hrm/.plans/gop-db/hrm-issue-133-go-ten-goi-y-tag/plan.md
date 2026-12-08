# Chat nhóm: gõ TÊN là hiện gợi ý tag, không cần bấm @ (HRM issue #133, ISS-202612-0031) — @cuong61n

Yêu cầu (Đào Thị Thúy, 03/12, từ tin nhắn nhóm trao đổi): "Gõ tên có thể hiển thị gợi ý để tag tên, thay vì phải nhấn @ thì mới hiện" — kèm ảnh Zalo PC: gõ "Xuân" ⇒ hiện danh sách người có chữ Xuân trong tên, dòng nhắc "Press ↑ ← → to select and Enter to use".

Nhánh: web `gop_db` (worktree `worktrees/gop_db-client`), app `develop` (worktree `worktrees/issue133-app`). Không đổi BE.

## Cách chạy đã chốt (bám Zalo)
- Chỉ ở chat NHÓM (nơi đang có gợi ý @). Gõ `@` vẫn chạy y như cũ.
- Gõ 1 từ TRÙNG NGUYÊN 1 từ trong họ tên thành viên (≥ 2 ký tự) ⇒ hiện gợi ý; gõ tiếp 2–3 từ thì thu hẹp dần ("Xuân Kh" ⇒ Cao Xuân Khang). Người khớp TÊN GỌI (từ cuối) xếp trước; tối đa 20 dòng; không có dòng @all.
- Gõ có dấu ⇒ so đúng dấu ("có" không ra "Cơ"); gõ không dấu ⇒ so bỏ dấu ("xuan" ra "Xuân"). Luật chặt để không bật gợi ý ở mọi chữ.
- Web: gợi ý THỤ ĐỘNG — chưa chọn sẵn dòng nào, Enter vẫn là gửi tin; ↑ ↓ để chọn rồi Enter / Tab (hoặc bấm chuột) mới chèn `@Họ tên`; Esc đóng và không bật lại cho đúng cụm đó; chờ ngừng gõ 200ms mới bật (đỡ nhấp nháy). Có dòng nhắc "Bấm ↑ ↓ để chọn, Enter để nhắc tên".
- App: bảng "NHẮC TÊN" hiện trên ô soạn (thấp hơn bảng @: 200 thay vì 300), chạm 1 dòng để chèn.
- Chọn xong: cụm tên đã gõ được thay bằng `@Họ tên ` và người đó vào danh sách được nhắc (thông báo như tag bằng @).
- Thêm: gõ tiếp họ tên nhiều chữ sau @ ("@Đào Th") vẫn giữ gợi ý, chọn thì thay cả cụm từ @ (không sinh 2 dấu @).

## Task
- [x] (07/12) Web: `utils/chat/mentionByName.js` (hàm thuần `detectNameMention`) + nối vào `components/chat/ChatComposer.vue` (state `mention.passive / items`, `nameSkip`, `nameTimer`; phím ↑↓/Enter/Tab/Esc; dòng nhắc `.cc__mention-hint`).
- [x] (07/12) Web: unit test `tests/unit/chat/mentionByName.test.mjs` — Node 20, 5/5 pass.
- [x] (07/12) App: `chatNameTriggerAt` trong `lib/ui/chat/room/widget/mention_suggest.dart` (cùng luật web) + `_nameMention` ở `chat_room_page.dart` (`_detectTriggers`, `_pickMention`, bảng gợi ý).
- [x] (07/12) App: test `test/ui/chat/message_actions_test.dart` thêm ca `chatNameTriggerAt` — cả file 33 test pass; `flutter analyze` 3 file sạch.
- [x] (07/12) App: bấm thử trên simulator iPhone 15 (bản develop chạy từ `worktrees/issue133-app`, flavor tpeLocal, API :8020, TK Trần Ngọc Duy, nhóm 437 thành viên — conversation 4811), mỗi bước step.sh, 0 lỗi Flutter, API toàn 2xx:
  - gõ "chào Xuân" ⇒ bảng NHẮC TÊN: Hồ Thị Xuân, Vũ Thị Xuân (tên gọi trước) rồi Cao Xuân Khang…; gõ thêm " Kh" ⇒ còn Cao Xuân Khang, Nguyễn Xuân Khang;
  - chạm Cao Xuân Khang ⇒ ô soạn "chào @Cao Xuân Khang ", gõ "có việc" không bật gợi ý; gửi ⇒ tin 25080 có `chat_message_mentions` = 235 (đúng người), bong bóng hiện tag xanh;
  - gõ "@Cao Xu" ⇒ ra Cao Xuân Khang, chọn ⇒ chỉ 1 dấu @; gõ tiếp "nhờ anh" ⇒ bật gợi ý các bạn tên Anh, KHÔNG chọn mà bấm gửi ⇒ tin 25081 chỉ nhắc 235.
- [x] (07/12) Web: Playwright :3002 (API :8003, TK DNS Admin, cùng nhóm): "chào " không bật; "Xuân" ⇒ 16 dòng, có dòng nhắc, chưa chọn dòng nào; " Kh" ⇒ 2 người; ↓ + Enter ⇒ "chào @Cao Xuân Khang "; Esc đóng, gõ cụm mới bật lại; Enter khi chưa chọn ⇒ gửi tin (25082, nhắc đúng 235); gõ "@" vẫn như cũ (@all đầu, chọn sẵn dòng 1, không có dòng nhắc); "@cao xu" + Enter ⇒ "@Cao Xuân Khang ".
- Chưa thử: chat 1–1 trên app (code chặn bằng `isSpace` như gợi ý @), Android, gõ Telex thật trên bàn phím điện thoại, ô bình luận nhiệm vụ / vấn đề (ngoài phạm vi issue — chỉ sửa khung chat).
- Lưu ý: worktree gop_db-client đang báo lỗi biên dịch có sẵn "Can't resolve 'konva'" ở `components/meeting/online/RoomWhiteboard.vue` (thiếu gói trong node_modules, không thuộc việc này).
- [x] (07/12) User báo màn :3002 hiện lớp lỗi đỏ "Can't resolve 'konva'": gói `konva 9.3.22` đã khai trong package.json + yarn.lock của gop_db nhưng `node_modules` của worktree gop_db-client chưa cài. Chép đúng bản 9.3.22 từ `worktrees/cham-trua-client/node_modules/konva` (không đổi package.json / yarn.lock), nuxt biên dịch lại; Playwright mở lại nhóm chat ⇒ hết lớp lỗi, console 0 lỗi.
- [x] (07/12) User thử, phản hồi: "search tên chưa thông minh, phải search từ họ mới được, search tên chưa thấy ra". Nguyên nhân: luật cũ bắt 1 từ phải TRÙNG NGUYÊN từ (gõ dở "Kha" không ra, chỉ gõ 2 từ từ họ "Cao X" mới ra); sau @ nhiều chữ chỉ khớp từ đầu họ tên. Sửa cả web (`mentionByName.js`: `nameScore` + `rankMembers`) và app (`_nameScore` + `_rankMembers`):
  - 1 từ (≥ 2 ký tự): khớp PHẦN ĐẦU của tên gọi ("Kha" ⇒ Khang, Khánh, Khải; "thuy" ⇒ Thủy, Thùy, Thúy); họ / đệm vẫn phải gõ đủ từ ("ngu" không ra cả họ Nguyễn, chỉ ra tên Nguyên / Nguyệt);
  - sau @ nhiều chữ: gõ từ đệm / tên cũng ra ("@Xuân Kh" ⇒ Cao Xuân Khang, Nguyễn Xuân Khang), chọn thì thay cả cụm từ @;
  - xếp hạng: trùng tên gọi → phần đầu tên gọi → trùng họ / đệm.
  - Kiểm: unit test web 5/5, test app 33/33 + analyze sạch; simulator (hot reload) gõ "nhờ Kha" ⇒ Cao Xuân Khang, Nguyễn Hữu Khánh, Nguyễn Xuân Khang; Playwright :3002 5 ca ("nhờ Kha", "gửi thuy", "ngu", "@Xuân Kh", "Xuân") đúng như trên.
- [x] (07/12) User bảo đẩy: web `hrm-client` nhánh `gop_db` commit `67125d9d5`, app `TPE_APP` nhánh `develop` commit `836d191` — đã push.
- [ ] (07/12) Build prod TPE bằng `~/build_tpe.sh` trên hrm-prod (log `~/build_tpe_20261207_issue133.log`) — đang chạy.

Trạng thái: đã push web gop_db `67125d9d5` + app develop `836d191`; đang build prod.
