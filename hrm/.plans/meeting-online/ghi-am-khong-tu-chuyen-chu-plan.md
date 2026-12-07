# Ghi âm phòng họp chỉ lưu, gửi chuyển chữ tay — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps use checkbox (`- [ ]`).

**Goal:** Hết buổi họp có ghi âm ⇒ chỉ lưu 1 file ghi âm cho buổi đó; người sửa được phiếu tự bấm "Gửi chuyển chữ + AI" (trên phiếu hoặc ở tab AI tạo biên bản).

**Architecture:** Job `FinalizeMeetingRecording` nối đoạn ⇒ lưu file lên `meeting_ai.disk` ⇒ tạo dòng `meeting_online_recording_files` (không tạo biên bản). API mới liệt kê file + link nghe ký tạm + gửi chuyển chữ; phần tạo bản AI (bản cũ is_current=false, tạo UPLOADED, gửi TranscribeMeetingAudio) tách thành 1 service dùng chung với `MeetingAiMinuteController@upload`.

**Tech Stack:** Laravel 8 (PHP 7.4 local / 8.1 prod), Nuxt 2 / Vue 2, PHPUnit, Playwright `HRM/e2e`.

**Spec:** `HRM/.plans/meeting-online/ghi-am-khong-tu-chuyen-chu.md` (chốt 06/12/2026).

**Nơi làm:** worktree `websites/wt-hop-truc-tuyen/{hrm-api,hrm-client}`, nhánh `gop_db-hop-truc-tuyen`. User cho phép code 06/12 (phạm vi trong spec). Migration chỉ chạy DB local `db_gop_6_11` sau khi user xem `--pretend`.

## Global Constraints

- Mỗi buổi họp (phòng + `session_started_at`) đúng 1 file; NULL session phải chống trùng bằng khoá dòng phòng + kiểm trước khi ghi.
- Nghe / tải = `Meeting::canView()`; gửi chuyển chữ = `Meeting::canEdit()` (đúng quyền tab AI tạo biên bản).
- Đang có bản UPLOADED / TRANSCRIBING ⇒ gửi trả 409 "Bản ghi âm trước đang được xử lý, vui lòng chờ xong rồi gửi bản mới." (cùng câu với upload).
- Máy chưa cài Whisper ⇒ 503 như upload.
- Bản mới thành bản đang dùng (is_current), bản cũ giữ (is_current=false). Thông báo "chuyển chữ xong" gửi người bấm (`created_by` = người bấm).
- Một file đã gửi rồi vẫn gửi lại được (tạo bản mới), có hỏi xác nhận như lần đầu khi phiếu có biên bản.
- Chuỗi giao diện: "Gửi chuyển chữ + AI", "Lấy từ ghi âm phòng họp", "Phiếu đã có biên bản AI. Bản mới sẽ thay làm bản đang dùng, bản cũ vẫn được giữ.", "Đang chuyển chữ bản khác, thử lại sau".
- Không đổi luồng tải file lên tay đang chạy prod (chỉ tách code dùng chung, hành vi giữ nguyên — test cũ của MeetingAi phải xanh).
- FE kiểm bằng Playwright đo DOM; test quyền đủ: người sửa phiếu, người chỉ xem phiếu, người không xem được.

## Review Focus

1. Job chạy 2 lần cùng phiên (NULL session) ⇒ đúng 1 file — test ở Task 2.
2. Người chỉ xem phiếu gọi thẳng API gửi ⇒ 403 — test ở Task 3.
3. Gửi khi đang có bản chuyển chữ dở ⇒ 409, không tạo bản — test ở Task 3.
4. Upload tay sau khi tách service vẫn y như cũ — chạy lại test MeetingAi ở Task 3.
5. Link nghe hết hạn ⇒ FE xin lại — Task 4.

---

### Task 1: Bảng + model file ghi âm

**Files:** Create `hrm-api/Modules/Assign/Database/Migrations/2026_12_07_000002_create_meeting_online_recording_files_table.php`, `Modules/Assign/Entities/Meeting/Online/MeetingOnlineRecordingFile.php`; Modify `MeetingOnlineRecording.php` (cột `recording_file_id`); Test `Modules/Assign/Tests/Feature/MeetingOnline/MeetingOnlineRecordingFileSchemaTest.php`.

**Interfaces — Produces:**
- `meeting_online_recording_files`: id, meeting_id (index), room_id, session_started_at datetime null, path string, name string(255), size bigint, duration_ms int null, started_by int null, last_minute_id int null (bản AI tạo gần nhất từ file), sent_at null, sent_by null, timestamps; unique (room_id, session_started_at).
- `meeting_online_recordings.recording_file_id` int null (index).
- Model `MeetingOnlineRecordingFile` (casts datetime cho session_started_at/sent_at).

- [ ] Test hasTable/hasColumns ⇒ RED; viết migration (guard hasTable/hasColumn, `down` đối xứng) + model; KHÔNG chạy migrate — controller trình `--pretend` cho user; sau khi chạy ⇒ GREEN. Commit `feat(hop-truc-tuyen): bảng file ghi âm buổi họp`.

### Task 2: Job chỉ lưu file, không tạo biên bản

**Files:** Modify `hrm-api/Modules/Assign/Jobs/FinalizeMeetingRecording.php`; Test `MeetingOnlineRecordingFinalizeTest.php` (sửa các ca đang kỳ vọng tạo biên bản / chờ BUSY).

**Interfaces — Produces:** sau khi nối + `put` lên `meeting_ai.disk`: trong transaction khoá dòng phòng, kiểm file của (room, session) đã có ⇒ dừng (xoá file vừa ghi); chưa có ⇒ tạo `MeetingOnlineRecordingFile` (name `Ghi âm phòng họp d/m/Y H:i.ogg`, duration_ms = tổng đoạn, started_by = người bật ghi đầu tiên) + gán `recording_file_id`, `merged_at` cho các đoạn ⇒ xoá đoạn trên S3. Bỏ `MeetingRecordingMinuteCreator` khỏi job và bỏ nhánh BUSY / WAIT_BUSY (giữ retryUntil đủ dài cho chờ đoạn). Không gửi TranscribeMeetingAudio.

- [ ] Sửa test (RED) ⇒ sửa job ⇒ GREEN cả thư mục MeetingOnline. Ca: 1 file đúng tên/size/duration; không có MeetingAiMinute nào; chạy 2 lần (kể cả session NULL) ⇒ 1 file; đang có bản AI TRANSCRIBING ⇒ vẫn lưu file ngay. Commit `feat(hop-truc-tuyen): ghi âm phòng họp chỉ lưu file, không tự chuyển chữ`.

### Task 3: Service tạo bản AI dùng chung + API file ghi âm

**Files:** Create `hrm-api/Modules/Assign/Services/Meeting/MeetingAiMinuteStarter.php`; Modify `MeetingAiMinuteController@upload` (gọi service, hành vi giữ nguyên), `MeetingOnlineController` hoặc controller mới `MeetingRecordingFileController`, `Routes/Meeting/api.php`, `MeetingOnlineService::log()` (thêm `recording_files`); có thể xoá `MeetingRecordingMinuteCreator` nếu không còn ai dùng. Test `MeetingOnlineRecordingFileApiTest.php`.

**Interfaces — Produces:**
- `MeetingAiMinuteStarter::start(Meeting $m, string $path, string $name, int $size, ?int $numSpeakers, ?int $createdBy): MeetingAiMinute|string` — trả `'busy'` nếu đang UPLOADED/TRANSCRIBING (kiểm dưới khoá); bản cũ is_current=false; tạo UPLOADED; afterCommit `TranscribeMeetingAudio::send`.
- `GET /v1/assign/meeting/{id}/online/recording-files` (canView) ⇒ `[{id, name, started_at, duration_ms, size, started_by{...profile}, sent_at, last_minute_id, minute_status}]`.
- `GET /v1/assign/meeting/{id}/online/recording-files/{fileId}/url` (canView) ⇒ link ký tạm (TTL như audio AI) ⇒ route ký `meeting.online.recfile.stream` phát audio (`audio/ogg`, hỗ trợ Range nếu audioStream có sẵn thì dùng chung cách).
- `POST /v1/assign/meeting/{id}/online/recording-files/{fileId}/transcribe` body `{num_speakers?}` (canEdit) ⇒ 503 không có Whisper, 409 busy, 200 `MeetingAiMinuteResource`; cập nhật last_minute_id/sent_at/sent_by. File phải thuộc phiếu (else 404).
- `log()['recording_files']` cùng shape list.

- [ ] Test RED: list/url/transcribe theo 3 vai (sửa / chỉ xem / không xem) + 404 file phiếu khác + 409 busy + 503 + bản cũ is_current=false + upload tay qua service cho kết quả như cũ. GREEN + chạy `Modules/Assign/Tests/Feature/MeetingOnline`, `Modules/Assign/Tests/Feature/MeetingAi`, `tests/Unit/MeetingAi`. Commit `feat(hop-truc-tuyen): API file ghi âm buổi họp + gửi chuyển chữ tay`.

### Task 4: Phiếu — khối "Ghi âm cuộc họp" theo buổi

**Files:** Modify `hrm-client/pages/assign/meeting/components/MeetingOnlineLog.vue`, `utils/meeting/meetingOnlineApi.js`; e2e `HRM/e2e/tests/assign/meeting-online-recording-file.spec.ts` (ngoài git).

- Mỗi buổi 1 dòng: tên, bắt đầu, thời lượng, người bật ghi, nút nghe (thẻ `<audio>` với link ký, xin lại khi lỗi), tải, "Gửi chuyển chữ + AI" (chỉ khi canEdit; phiếu có biên bản ⇒ hộp xác nhận; 409 ⇒ "Đang chuyển chữ bản khác, thử lại sau"), trạng thái ("Đã gửi – Xem biên bản" mở tab AI). Bảng đoạn bật–tắt cũ: giữ hoặc gộp vào dòng buổi (tự chọn theo khuôn, ghi lý do).
- [ ] e2e đo DOM: người sửa thấy nút gửi + gửi ⇒ có bản AI mới; người chỉ xem không có nút, gọi API 403; xác nhận hiện khi đã có biên bản; 409 toast. Commit `feat(hop-truc-tuyen): phiếu — nghe/tải/gửi chuyển chữ file ghi âm buổi họp`.

### Task 5: Tab "AI tạo biên bản" — "Lấy từ ghi âm phòng họp"

**Files:** Modify `hrm-client/pages/assign/meeting/components/MeetingAiMinutes.vue` (+ component chọn nhỏ nếu cần).

- Cạnh tải file lên: nút "Lấy từ ghi âm phòng họp" (chỉ khi phiếu có file ghi âm) ⇒ popup danh sách buổi ⇒ chọn + số người nói (như upload) ⇒ gọi API transcribe ⇒ tab cập nhật như sau khi tải file. Không đổi luồng tải file tay.
- [ ] e2e trong cùng spec + chạy lại e2e biên bản AI có sẵn (nếu có) và `meeting-online-phieu.spec.ts`. Commit `feat(hop-truc-tuyen): tab AI — lấy file ghi âm phòng họp để chuyển chữ`.
