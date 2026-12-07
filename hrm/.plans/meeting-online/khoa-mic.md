# Tắt tạm mic / Khoá mic — thiết kế (07/12/2026)

> User chốt: giữ "tắt rồi tự mở lại được", thêm chế độ khoá; hai thao tác phải ghi rõ tên **Tắt tạm mic** và **Khoá mic**. CHƯA code.

## Luật
| Thao tác (chủ trì) | Kết quả |
|---|---|
| Tắt tạm mic (1 người) / Tắt tạm mic tất cả | như hiện tại: mic tắt ngay, người đó tự bật lại được |
| Khoá mic (1 người) / Khoá mic tất cả | mic tắt ngay, không tự bật lại được tới khi được mở khoá |
| Mở khoá mic (1 người) / Mở khoá mic tất cả | được phép bật; mic KHÔNG tự bật, người đó tự bấm |

- Người đang cầm quyền chủ trì không bao giờ bị khoá. Trao quyền cho người đang bị khoá ⇒ tự mở khoá cho người đó.
  Người thôi cầm quyền khi đang "Khoá tất cả" ⇒ bị khoá như mọi người.
- Đang "Khoá mic tất cả": ai vào sau cũng bị khoá; chủ trì mở khoá riêng từng người để nói.
- Rời rồi vào lại, rớt mạng, mở tab khác: khoá vẫn còn. Khoá chỉ trong buổi họp đó; buổi sau (kể cả cùng phiếu) không còn khoá.
- Chỉ khoá mic; camera, chia sẻ màn hình (kể cả tiếng của màn chia sẻ), chat, bảng trắng không đổi.
- Áp dụng cho cả nhân viên và khách. Không làm "giơ tay xin nói" trong đợt này (xin qua chat).

## Giao diện
- Menu ⋮ từng người: "Tắt tạm mic" (khi mic đang bật) · "Khoá mic" / "Mở khoá mic".
- Chân danh sách người tham gia: "Tắt tạm mic tất cả" · "Khoá mic tất cả" / "Mở khoá mic tất cả".
- Hộp xác nhận: Tắt tạm ⇒ "Mỗi người vẫn tự bật lại được."; Khoá ⇒ "Mọi người không tự bật mic được cho tới khi bạn mở khoá."
- Người bị khoá: nút mic có biểu tượng khoá, bấm ⇒ "Chủ trì đã khoá mic của bạn"; báo 1 lần khi bị khoá / được mở khoá.
- Danh sách người: ai bị khoá có biểu tượng mic khoá.

## Kỹ thuật
- Chặn ở LiveKit, không chỉ ẩn nút: UpdateParticipant đổi `canPublishSources` bỏ microphone; token cấp khi join / khách được duyệt cũng theo trạng thái khoá.
  Việc đầu tiên phải thử trên LiveKit local: thu quyền thì track mic bị gỡ ra sao, nối lại đủ có giữ quyền mới không, mở khoá rồi bật lại mic được không.
- DB: 1 migration `create_meeting_online_mic_locks`: cột `mic_locked_all` ở `meeting_online_rooms`; bảng `meeting_online_mic_locks`
  (room_id, session_started_at, identity, locked, set_by) — dòng locked=0 là ngoại lệ khi đang khoá tất cả.
- API: `POST /{id}/online/mic-lock` {identity, locked} và `POST /{id}/online/mic-lock-all` {locked}; `state`, `join`, API khách trả trạng thái khoá; gói `mic.lock.changed`.
- Bản app cũ chưa có giao diện khoá: LiveKit vẫn chặn, bấm mic sẽ không bật được.

---
## Tiến độ 07/12/2026 (user cho làm khoá mic + khung hình)
Nhánh: hrm-api + hrm-client `gop_db-hop-khoa-mic`, app `feature/hop-khoa-mic`. ĐÃ PUSH 07/12: api gop_db `922859c9b` · client gop_db `40f153dc2` · app develop `2279e86f`; **ĐÃ LÊN PROD TPE 07/12 12:07** (đợt build 12:02 do phiên / người khác chạy, kéo theo api `6381108bd`); migration đã chạy, web có nút mới, site 200. Migration `2026_12_07_000003_create_meeting_online_mic_locks` mới chạy DB local `db_gop_6_11`.

**Khoá mic** — khác thiết kế: trạng thái khoá từng người đọc thẳng từ quyền LiveKit (`canPublishSources` thiếu microphone), chỉ cờ "khoá tất cả" có gói `mic.lock_all.changed`. Lõi: `MeetingMicLockService`.

**Khung hình nhảy khi chia sẻ / mở bảng** — do web + app xếp người đang nói lên đầu dải. Sửa: thứ tự cố định theo lúc vào phòng; viền chỉ 1 người, nói liền 0,5 giây mới hiện, im 2 giây mới tắt (`speakerFocus.js` / `meeting_speaker_focus.dart`, cùng luật); người bị ẩn đang nói ⇒ "+N người khác · An đang nói".
Đo (2 người nói luân phiên 14 giây): 4 cách xếp → 1; viền đổi 27 lần → 1–3 lần.

**Test**: PHPUnit MeetingOnline 401/401 · app (họp + gọi) 404/404 · e2e cả 8 bộ 126/126 trên bản cuối (room 24, mic-lock 8, speaker 5, whiteboard 22, phieu 16, recording-file 16, permission 5, guest 30).
Ca P2b (phòng họp) đỏ vì đọc DB giữa lúc webhook còn dồn (LiveKit gửi lần lượt); đã sửa ca test, code đúng.
