# Ghi âm phòng họp: chỉ lưu, KHÔNG tự chuyển chữ + AI (đổi GĐ3) — chốt 06/12/2026

## Yêu cầu (user)
- Cuộc họp có bật ghi âm ⇒ mặc định **chỉ lưu bản ghi âm**. KHÔNG tự gửi chuyển chữ + biên bản AI.
- Ai cần biên bản thì **tự bấm gửi**.

## Hiện trạng (nhánh gop_db-hop-truc-tuyen, chưa lên prod)
`FinalizeMeetingRecording` (hết phiên) nối các đoạn ⇒ `MeetingRecordingMinuteCreator` tạo bản "AI tạo biên bản" mới (thay bản đang dùng) ⇒ `TranscribeMeetingAudio` ngay; phiếu đang có bản chuyển chữ dở ⇒ job chờ tối đa 24 h. Khối "Ghi âm cuộc họp" ở phiếu chỉ liệt kê đoạn bật–tắt, không nghe/tải.

## Đã chốt (user trả lời 1 – 3 – 1 – 1)
1. **Đơn vị lưu:** mỗi buổi họp (phiên) 1 file — nối mọi đoạn bật–tắt như hiện nay.
2. **Nút "Gửi chuyển chữ + AI":** ở CẢ HAI chỗ — khối "Ghi âm cuộc họp" trên phiếu (mỗi buổi 1 dòng: nghe / tải / gửi) và tab "AI tạo biên bản" (lựa chọn "Lấy từ ghi âm phòng họp" cạnh tải file lên). Cùng 1 API.
3. **Phiếu đã có biên bản AI:** làm như tải file tay — hộp xác nhận "Phiếu đã có biên bản AI. Bản mới sẽ thay làm bản đang dùng, bản cũ vẫn được giữ."; đang có bản chuyển chữ dở (UPLOADED/TRANSCRIBING) ⇒ không cho gửi, báo "Đang chuyển chữ bản khác, thử lại sau".
4. **Quyền:** nghe / tải = ai xem được phiếu (`canView`); gửi chuyển chữ = người sửa được phiếu (đúng quyền nút tải file ở tab AI).

## Cách làm (đề xuất của Claude)
- Bảng mới `meeting_online_recording_files`: meeting_id, room_id, session_started_at, path (đĩa `meeting_ai.disk`), name, size, duration_sec, started_by, meeting_ai_minute_id (null cho tới khi gửi), sent_at, sent_by; unique (room_id, session_started_at) + khoá dòng phòng khi tạo (NULL session).
- Job: nối + lưu file ⇒ tạo dòng file ⇒ xoá đoạn trên S3. Bỏ tạo biên bản, bỏ chờ BUSY. Đoạn ghi trỏ về dòng file (cột mới hoặc giữ `merged_at`).
- API: `GET /meeting/{id}/online/recording-files` (canView, kèm link nghe ký tạm như audio AI), `POST /meeting/{id}/online/recording-files/{fileId}/transcribe` (quyền sửa phiếu; tạo bản AI từ file — tách phần chung với `MeetingAiMinuteController@upload` thành 1 service; thông báo "chuyển chữ xong" gửi người bấm).
- FE: `MeetingOnlineLog.vue` (dòng mỗi buổi: thời gian, thời lượng, người bật ghi, nghe, tải, "Gửi chuyển chữ + AI", trạng thái "Đã gửi – xem biên bản"); `MeetingAiMinutes.vue` (lựa chọn lấy từ ghi âm phòng họp).
- Dữ liệu cũ local đã tự tạo biên bản: giữ nguyên.
