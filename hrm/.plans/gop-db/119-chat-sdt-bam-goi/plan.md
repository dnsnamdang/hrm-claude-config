# Chat — Số điện thoại trong tin bấm được để gọi / nhắn (Issue #119 · ISS-202612-0017) — @cuong61n

Nguồn: Issue 119 trên prod (/assign/issues?open_issue=119), tạo từ tin nhắn của Đào Thị Thúy 15:39 02/12 trong nhóm "DNS - TPE: GIAO VIỆC - FIX LỖI" — "Bổ sung tính năng gọi điện, nhắn tin được khi gửi số điện thoại" + ảnh mẫu thẻ Zalo (Gọi Điện / Nhắn Tin). Loại: Yêu cầu thay đổi, ưu tiên Trung bình, hạn 04/12 17:30 (đang quá hạn), trạng thái `assigned`. Liên quan #110 (`.plans/gop-db/chat-gui-danh-thiep/`).

## Phase 0 — Điều tra
- [x] 11/12 Đọc issue 119 trên DB PROD (tinker, chỉ đọc): nội dung, người giao, ảnh đính kèm tin gốc (files id 21615)
- [x] 11/12 Đối chiếu code hiện có: số trùng nhân viên ⇒ đã có gợi ý "Gửi danh thiếp" (#110) ở web `ChatComposer.vue` + app `contact_suggest.dart`; thẻ có Nhắn tin (chat 1–1) + Gọi điện (gọi trong app, dự phòng tel:). Số KHÔNG trùng ai gửi dạng chữ ⇒ chưa bấm được: web `ChatMessageItem.vue:895` và app `message_bubble.dart:195` chỉ link `http(s)://`
- [x] 11/12 User báo app "không thấy Nhắn tin / Gọi trên thẻ": kiểm PROD — 3 thẻ user gửi sáng 11/12 (tin 40360, 40361, 40367) đều là thẻ CỦA CHÍNH MÌNH (attachable_id 1349 = người gửi) ⇒ ẩn 2 nút đúng như quyết định #110 ngày 02/12 ("thẻ của chính mình không có 2 nút"), web cũng vậy. Người nhận vẫn thấy nút. Chưa kiểm trên máy người nhận
- [x] 11/12 User báo "gõ SĐT gửi luôn chưa kịp hiện gợi ý thì không ra danh thiếp": xác nhận bằng dữ liệu PROD — tin 40358 (09:47:12) và 40368 (09:50:29) `0365956283` đi dạng chữ. Nguyên nhân: gợi ý tra sau 350ms gõ xong + chờ API `chat/contact-lookup`; bấm Gửi trước đó thì gửi chữ. Dính cả web (`ChatComposer.vue:531`) lẫn app (`chat_room_page.dart:1955`)
- [x] 11/12 User chốt ("oke làm đi" theo đề xuất): bấm SĐT ⇒ menu Gọi / Nhắn SMS / Sao chép; bấm Gửi khi chưa tra xong ⇒ tra ngay rồi gửi (đúng 1 người ⇒ thẻ, còn lại ⇒ chữ); thẻ của chính mình giữ không nút

## Phase 1 — Web (hrm-client, nhánh gop_db — CHƯA commit)
- [x] 11/12 `utils/chat/phoneLink.js` nhận SĐT VN (0… 10–11 số / +84, cho dấu cách/chấm/gạch; bỏ qua mã phiếu, số tiền, số trong link) + unit test `tests/unit/chat/phoneLink.test.mjs` 4/4 qua
- [x] 11/12 `ChatMessageItem.vue`: tin chữ thường + tin có định dạng ⇒ SĐT thành chữ xanh gạch chân bấm được; `ChatPhoneMenu.vue` (khuôn menu "Thêm" của tin): Gọi (`tel:`), Nhắn SMS (`sms:`), Sao chép số; Esc / bấm ngoài ⇒ đóng, cuộn ⇒ đi theo số
- [x] 11/12 `ChatComposer.submit()`: bấm Gửi khi chưa tra xong danh thiếp ⇒ tra ngay (tối đa 5 giây, nút Gửi xoay), đúng 1 người ⇒ thẻ; đã bấm ✕ ⇒ vẫn gửi chữ
- [x] 11/12 Sửa menu: bắt sự kiện cuộn của MỌI khung làm menu tự đóng ⇒ chỉ theo dõi khung chứa SĐT và cho menu đi theo số khi cuộn
- [x] 11/12 User yêu cầu test trên cổng gop_db 3002 ⇒ chép 5 file sang `worktrees/gop_db-client` (không đụng `ChatSidePanel.vue` đang sửa dở của phiên khác). E2E `e2e/tests/chat/phone-119.spec.ts` trên **3002 + API 8003: QUA trọn** (2 SĐT trong 1 tin bấm được đúng số; mã PXK / số tiền / số trong link không bọc; menu Gọi `tel:` / Nhắn SMS `sms:` / Sao chép đúng số + toast; Esc và bấm ngoài đóng; gửi nhanh SĐT nhân viên (tra chậm thêm 0,6s) ⇒ thẻ; gửi nhanh số không ai ⇒ chữ có link; ✕ rồi gửi ⇒ chữ; chờ gợi ý ⇒ thẻ; không lỗi JS). Trước đó trên :3000 có lần trượt do API local `php -S` quá chậm (mở trang > 90s)

## Phase 2 — App (TPE_APP, worktree `HRM/worktrees/app-119` nhánh `feature/chat-sdt-bam-goi` từ origin/develop — CHƯA commit)
- [x] 11/12 `ui/chat/model/chat_phone.dart` (cùng luật với web) + test `test/ui/chat/chat_phone_test.dart` 2/2 qua
- [x] 11/12 `message_bubble.dart`: SĐT trong tin chữ / tin định dạng bấm được ⇒ `chat_room_page._openPhone` bảng Gọi / Nhắn SMS / Sao chép số (showActionMenuSheet)
- [x] 11/12 `chat_room_page._send`: gửi khi chưa tra xong ⇒ `_sendAfterLookup` tra ngay (tối đa 5 giây) rồi gửi thẻ / chữ; nhớ chuỗi đã bấm ✕ (`_contactPrevDismissed`) để vẫn gửi chữ
- [x] 11/12 `flutter analyze lib/ui/chat` không lỗi mới; `flutter test test/ui/chat`: 1151 qua, 7 trượt (chat_list_tabs ×1 có sẵn từ #110; work_status_test ×6 dải nhắc nghỉ phép — không đụng tới, chưa kiểm trên develop gốc)
- [x] 11/12 Test iOS simulator iPhone 15 (tpeLocal, API :8000, TK đang đăng nhập Trần Ngọc Duy, hội thoại My Documents), 22 bước `step.sh` không lỗi Flutter: tin "0919 014 188 / +84 912 345 678 / PXK-0919014188" ⇒ 2 số xanh gạch chân, mã PXK chữ thường; chạm số ⇒ bảng Hành động (số + Gọi / Nhắn SMS / Sao chép số); Sao chép ⇒ clipboard 0919014188 + toast; Gọi trên simulator ⇒ toast "Không mở được ứng dụng gọi điện" (simulator không có app gọi — cần máy thật); Nhắn SMS ⇒ mở Messages, người nhận điền sẵn; gửi nhanh 0983320990 ⇒ thẻ Nguyễn Thị Cần có Nhắn tin / Gọi điện (log 2 lần contact-lookup = đi nhánh tra lúc gửi); gửi nhanh 0909999123 ⇒ tin chữ có link; chờ gợi ý + ✕ ⇒ tin chữ; chờ gợi ý + gửi ⇒ thẻ
- [ ] Chưa thử: Android (user chốt chỉ iOS), máy thật (Gọi thật), tin có định dạng (rich text) chứa SĐT, mất mạng lúc tra

## Phase 3 — Nút trên thẻ danh thiếp có 2 cách (user yêu cầu 11/12)
- [x] 11/12 User: "trên thiệp bấm nhắn tin / gọi điện cũng có 2 lựa chọn là nhắn / gọi điện ngoài hay trong ứng dụng"
- [x] 11/12 Web `ContactCard.vue`: Nhắn tin = Nhắn tin trong ứng dụng (chat 1–1) + Nhắn SMS <số>; Gọi điện = Gọi trong ứng dụng (khi máy chủ bật gọi) + Gọi số <số> (`tel:`); đủ 2 cách ⇒ menu chọn (dùng chung `ChatPhoneMenu`, thêm prop `title` / `items`), 1 cách ⇒ làm luôn; thẻ của chính mình / người nghỉ vẫn không nút. Chép sang `worktrees/gop_db-client`
- [x] 11/12 E2E trên 3002 thêm bước 8 — QUA: menu Nhắn tin có 2 dòng (`sms:0983320990`), chọn trong ứng dụng ⇒ mở chat 1–1. Local tắt gọi trong app (`calls/config enabled=false`) ⇒ Gọi điện chỉ còn gọi số, chưa thấy menu Gọi trên web
- [x] 11/12 App `chat_room_page`: `_contactMessage` / `_contactCall` (bảng showActionMenuSheet cùng 2 lựa chọn như web), gom `_launchPhone` dùng chung với bảng SĐT; `flutter analyze` sạch, hot reload OK
- [x] 11/12 Bấm thật trên simulator (nhóm [TEST-ISSUECHAT]): thẻ Nguyễn Thị Cần → Nhắn tin ⇒ bảng "Hành động · Nhắn tin · Nguyễn Thị Cần" 2 dòng (Nhắn tin trong ứng dụng / Nhắn SMS 0983320990) → trong ứng dụng ⇒ `GET chat/direct/25`, mở chat 1–1 · bấm số 0909999123 trong tin ⇒ bảng Gọi / Nhắn SMS / Sao chép số. User chốt KHÔNG test phần gọi điện
- [ ] Sao chép số: chưa đối chiếu được clipboard (simulator đồng bộ clipboard với Mac) — code `Clipboard.setData` + toast "Đã sao chép"
