# Meeting — AI tạo biên bản (thử nghiệm) — Kế hoạch triển khai

> **Cho người thực hiện:** dùng superpowers:executing-plans, đánh `[x]` từng bước.
> CHƯA được phép code: mỗi phần đụng source / DB / VPS phải có câu "làm" riêng của user (CLAUDE.md gốc).

**Mục tiêu:** tab "AI tạo biên bản" ở màn chi tiết Meeting: ghi âm/tải file → Whisper (CPU VPS) chuyển chữ
→ Claude sinh Nội dung chi tiết / Tóm tắt / Kết luận / Gợi ý nhiệm vụ → user sửa, chọn, gửi nhiệm vụ.

**Kiến trúc:** Laravel lưu file + bản ghi `meeting_ai_minutes`, xếp job vào queue riêng `meeting_ai`
(1 worker); job gọi script Python faster-whisper. 4 phần sinh bằng job queue `agent` gọi
`Modules\Agent\Claude\ClaudeClient::message()` với `model_cfg` cố định Claude. FE hỏi trạng thái mỗi 15 s.

**Tech:** Laravel 8 / PHP 7.4 (dev) · Nuxt 2 · faster-whisper 1.2.1 + ffmpeg · Claude Sonnet qua REST.

**Spec:** `HRM/.plans/meeting-bien-ban-tu-dong/design.md`

**Nhánh:** `meeting-ai-bien-ban` tách từ `origin/gop_db` ở CẢ `hrm-api` và `hrm-client`, worktree riêng
(`HRM/wt-meeting-ai-api`, `HRM/wt-meeting-ai-client`). Merge khi user báo. Không commit hộ — user tự báo.

## Ràng buộc chung

- Quyền: `Meeting::canEdit()` (người tạo / chủ trì) VÀ **theo Cài đặt phân hệ của Meeting** (user chốt 20/11):
  tab ẩn khi phân hệ `meeting` hoặc mục menu "Tổng hợp meeting" bị tắt — key
  `buildSubsystemKey('meeting')` / `buildMenuKey('meeting', ['Tổng hợp meeting'])`, đọc getter
  `effectiveMenuHiddenKeys` (NV "xem đầy đủ" bỏ qua). Copy khuôn `utils/agentAccess.js` → `utils/meetingAiAccess.js`.
  KHÔNG có cờ .env bật/tắt. BE: rà xem Agent có kiểm menu ẩn ở BE không (middleware menu) — có thì áp y vậy.
  ⚠️ Hệ quả: code lên cổng nào thì tab hiện cho mọi người tạo/chủ trì ở cổng đó ⇒ cổng chưa cài Whisper phải
  báo rõ "Máy chủ chưa cài chuyển giọng nói" (BE kiểm `config('meeting_ai.python')` tồn tại) thay vì lỗi mờ.
- Model mới `extends BaseModel`; FE màn mới chỉ dùng `V2Base*`, popup `V2BaseModal`, xác nhận `$confirm`,
  khối `V2BaseFormSection`, chọn NV theo `employeeOptionText`, không chữ đỏ ngoài lỗi.
- Model AI cố định Claude (`config('meeting_ai.model')`, mặc định `claude-sonnet-5-5`), không qua resolver.
- Queue `meeting_ai`: `retry_after` 14400, job `timeout` 10800, `tries` 1.
- Whisper: large-v3 int8, beam 5, 4 thread, VAD, `nice -n 19`; lọc câu bịa cuối.

## Điểm dễ hỏng (mỗi điểm có test ở task tương ứng)

1. Job dài bị bốc lại chạy lặp ⇒ Task 2 kiểm connection/timeout/tries.
2. Gửi bản mới khi bản cũ đang `transcribing` ⇒ 409, bản cũ giữ nguyên (Task 3).
3. Người không phải tạo/chủ trì gọi API ⇒ 403; cờ tắt ⇒ 404 (Task 3).
4. Script Python lỗi / hết thời gian ⇒ status `failed` + `error`, FE hiện lỗi + cho gửi lại (Task 2, 6).
5. Gợi ý nhiệm vụ: người làm ngoài danh sách nhân viên / hạn trống ⇒ không gửi được dòng đó (Task 4, 7).

---

### Task 1: Hạ tầng — bảng, model, cấu hình, script Python

**Files:**
- Create: `hrm-api/database/migrations/2026_11_20_000001_create_meeting_ai_minutes_table.php`
- Create: `hrm-api/Modules/Assign/Entities/Meeting/MeetingAiMinute.php`
- Create: `hrm-api/config/meeting_ai.php`
- Modify: `hrm-api/config/queue.php` (thêm connection `meeting_ai` cạnh `agent`)
- Create: `hrm-api/scripts/meeting-ai/transcribe.py`, `hrm-api/scripts/meeting-ai/README.md`

**Interfaces – Produces:**
- Bảng `meeting_ai_minutes`: `id, meeting_id (index), is_current tinyint, audio_path, audio_name, audio_size,
  duration_sec, status tinyint (1 uploaded, 2 transcribing, 3 done, 4 failed), error text, transcript_json
  longtext, transcript_text longtext, detail longtext, summary longtext, conclusion longtext,
  task_suggestions_json longtext, parts_status json (`{"detail":"idle|running|done|failed",...}`),
  usage_json json, started_at, finished_at, timestamps, created_by, updated_by`.
- `MeetingAiMinute` const `UPLOADED=1, TRANSCRIBING=2, DONE=3, FAILED=4`; `$casts` cho json; `meeting()`.
- `config('meeting_ai')`: `python, script, model, max_tokens (16000), disk_dir ('meeting-ai'),
  max_upload_mb (200)`.
- CLI: `python transcribe.py IN OUT_JSON --prompt "..." --threads 4 --beam 5` → JSON
  `{"duration": float, "segments": [{"start": float, "end": float, "text": str}]}`; exit≠0 khi lỗi.
  Script tự gọi ffmpeg với bộ lọc của design §5.3, tự bỏ segment khớp regex câu bịa
  (`subscribe|đăng ký kênh|cảm ơn các bạn đã (theo dõi|xem)`) nằm trong 30 s cuối.

- [x] Viết migration + model + config; `php artisan migrate --pretend --path=...` xem SQL.
- [x] Viết script; chạy trên máy dev (VPS) với `~/whisper-test/clip5m.wav` ⇒ JSON có segment, không câu "subscribe".
- [x] (Hỏi riêng) chạy migration vào DB local + DB dev hrm_crm, đúng `--path` file trên.

### Task 2: Job chuyển chữ

**Files:** Create `hrm-api/Modules/Assign/Jobs/TranscribeMeetingAudio.php`,
`hrm-api/Modules/Assign/Services/MeetingAi/WhisperRunner.php`; Test
`hrm-api/Modules/Assign/Tests/Unit/MeetingAi/TranscribeMeetingAudioTest.php`

**Interfaces – Produces:** `WhisperRunner::run(string $absPath, string $prompt): array` (mảng JSON của script,
ném `RuntimeException` khi exit≠0); `TranscribeMeetingAudio::__construct(int $minuteId)`, `$connection='meeting_ai'`,
`$queue='meeting_ai'`, `$timeout=10800`, `$tries=1`. `failed()` ghi status FAILED + error.
Prompt = tên thành phần họp phía công ty + khách + tiêu đề meeting (≤ 800 ký tự).

- [x] Test `test_job_dung_hang_doi_rieng_va_khong_chay_lai`: assert connection `meeting_ai`, tries 1, timeout 10800,
  `config('queue.connections.meeting_ai.retry_after') >= 14400`.
- [x] Test `test_thanh_cong_luu_transcript_va_status_done` (mock WhisperRunner trả 2 segment) ⇒ status DONE,
  `transcript_text` có dạng `[00:00:05] ...`, `duration_sec` đúng, `finished_at` có.
- [x] Test `test_runner_loi_thi_failed_co_error`.
- [x] Viết code cho tới khi xanh: `php artisan test Modules/Assign/Tests/Unit/MeetingAi`.

### Task 3: API tab AI

**Files:** Create `hrm-api/Modules/Assign/Http/Controllers/Api/V1/MeetingAiMinuteController.php`,
`.../Http/Requests/MeetingAi/UploadAudioRequest.php`, `.../Transformers/MeetingAiMinuteResource.php`;
Modify `hrm-api/Modules/Assign/Routes/Meeting/api.php`; Test
`hrm-api/Modules/Assign/Tests/Feature/MeetingAi/MeetingAiMinuteApiTest.php`

**Routes** (trong group `v1/assign/meeting`, prefix `/{meeting}/ai-minutes`):
- `GET /` → lượt `is_current` (hoặc null) + `can_use`.
- `POST /upload` (multipart `audio`, mimes webm,mp3,m4a,wav,ogg,mp4, max `max_upload_mb`) → tạo lượt mới,
  tắt `is_current` lượt cũ, dispatch job. Lượt hiện tại đang TRANSCRIBING ⇒ 409.
- `POST /{minute}/generate/{part}` (`part` ∈ detail|summary|conclusion|tasks) → dispatch Task 4 job, 202.
- `PUT /{minute}/parts` (detail, summary, conclusion, task_suggestions) → lưu bản user sửa.
- `GET /{minute}/transcript` → `transcript_json`.
- `GET /{minute}/audio` → tải file (stream).
Mọi route: `!$meeting->canEdit()` ⇒ 403; phân hệ/menu Meeting bị tắt (nếu BE có cơ chế) ⇒ 403. Upload khi
máy chủ chưa cài Whisper ⇒ 503 + câu báo rõ. Show meeting trả thêm `ai_minutes_can_use` (= canEdit).

- [x] Test 403 với NV không phải tạo/chủ trì; 503 khi `meeting_ai.python` không tồn tại; 409 khi đang transcribing;
  upload thành công ⇒ `Queue::assertPushed(TranscribeMeetingAudio::class)` + lượt cũ `is_current=0`;
  `generate/abc` ⇒ 422.
- [x] Code cho tới khi xanh.

### Task 4: Sinh 4 phần bằng Claude

**Files:** Create `hrm-api/Modules/Assign/Services/MeetingAi/MinutesWriter.php`,
`.../Services/MeetingAi/Prompts.php`, `hrm-api/Modules/Assign/Jobs/GenerateMeetingAiPart.php`;
Test `hrm-api/Modules/Assign/Tests/Unit/MeetingAi/MinutesWriterTest.php`

**Interfaces – Produces:** `MinutesWriter::__construct(ClaudeClient $client)`;
`MinutesWriter::write(MeetingAiMinute $m, string $part): array{text?:string, tasks?:array, usage:array}`.
Job `GenerateMeetingAiPart(int $minuteId, string $part)` — connection `agent`, timeout 170; cập nhật
`parts_status[$part]` running→done/failed, cộng dồn `usage_json`.
- Ngữ cảnh gửi Claude: tiêu đề + ngày meeting, danh sách người dự (tên, chức danh, phía), danh sách NV được
  phép giao (id, tên, mã phòng), bản chữ có mốc giờ. Bản chữ > ~60k ký tự ⇒ chia đoạn, tóm từng đoạn rồi gộp.
- `tasks`: yêu cầu Claude trả JSON `[{content, assignee_employee_ids, due_date, quote, timestamp}]`;
  `MinutesWriter` LỌC `assignee_employee_ids` chỉ giữ id có trong danh sách được phép, `due_date` không
  parse được ⇒ null. Mỗi dòng thêm `id` (uuid), `status:'suggested'`, `task_ids: []`.
- Quy tắc prompt chung: không bịa, chỗ không rõ ghi `[không nghe rõ mm:ss]`, giữ mốc giờ, tiếng Việt,
  gạch đầu dòng xuống dòng.

- [x] Test (ClaudeClient giả): `tasks` lọc bỏ id NV lạ; due_date sai ⇒ null; `detail` trả text;
  transcript dài ⇒ client được gọi > 1 lần.
- [x] Code cho tới khi xanh.

### Task 5: FE — khung tab + ghi âm/tải lên

**Files:** Create `hrm-client/pages/assign/meeting/components/MeetingAiMinutes.vue`,
`hrm-client/utils/audioRecorder.js`; Modify `hrm-client/pages/assign/meeting/components/MeetingForm.vue`
(tabs(): thêm `{key:'ai_minutes', label:'AI tạo biên bản', icon:'ri-sparkling-line'}` khi
`isShow && form.id && form.ai_minutes_can_use && canUseMeetingAi(this.$store)`; thêm panel `v-if` lazy).

- `audioRecorder.js`: `start()`, `stop(): Promise<Blob>`, `elapsed`, MediaRecorder `audio/webm;codecs=opus`.
- Dòng nhắc đồng ý ghi âm (chữ xám). Nút: Ghi âm / Dừng / Nghe lại / Lưu file về máy / Gửi xử lý / Ghi lại /
  Tải file ghi âm lên (`V2BaseFile`). Đang ghi ⇒ `beforeunload` cảnh báo. Gửi lỗi ⇒ toast + giữ Blob.
- Trạng thái: badge theo `status_text`/`status_color` BE trả; đang chuyển chữ ⇒ hỏi `GET` mỗi 15 s (dừng khi
  rời tab/huỷ component). Gửi bản mới khi đã có ⇒ `$confirm`.
- [x] Code; kiểm Playwright (ghi âm giả bằng `--use-fake-device-for-media-stream`): tab chỉ hiện với
  người tạo; upload file `clip5m.wav` ⇒ request 200, trạng thái "Đang chuyển chữ".

### Task 6: FE — 4 phần kết quả

**Files:** Modify `MeetingAiMinutes.vue`; Create
`hrm-client/pages/assign/meeting/components/ai/AiPartViewer.vue`.

- 4 nút chọn phần; chưa có ⇒ bấm là `POST generate`, hiện "Đang tạo…", hỏi lại 5 s tới khi done/failed.
- Có rồi ⇒ hiện nội dung (CKEditor có sẵn của tab Biên bản — rà và tái dùng), nút Lưu / Tạo lại (`$confirm`) / Copy.
- Xem bản chữ: modal `V2BaseModal` danh sách segment + mốc giờ.
- [x] Playwright: bấm Tóm tắt (BE local `AGENT_FAKE` hoặc client giả) ⇒ nội dung hiện, Lưu ⇒ reload còn.

### Task 7: FE — Gợi ý nhiệm vụ → gửi

**Files:** Create `hrm-client/pages/assign/meeting/components/ai/AiTaskSuggestions.vue`.

- Bảng (`V2BaseTableScroll`): chọn · Nội dung (`V2BaseTextarea`) · Người làm (`V2BaseSelect` nhiều, NV) ·
  Hạn (`V2BaseDatePicker`, bắt buộc) · Số giờ (mặc định 1) · Ưu tiên (mặc định Bình thường) · Trích dẫn + mốc giờ.
- **Gửi các nhiệm vụ đã chọn**: validate cùng lúc mọi dòng chọn (hạn, người làm, nội dung); hợp lệ ⇒ gọi
  tuần tự `POST assign/tasks` (đúng payload TaskPanel.vue:509: `meeting_id`, `title`, `assignee_ids`,
  `due_date`, `estimated_hours`, `priority`, `task_type` thường, `status` TODO) — dùng lại API có sẵn để giữ
  nguyên validate + thông báo; xong mỗi dòng ghi `status:'sent', task_ids` rồi `PUT parts` 1 lần.
  Dòng lỗi giữ lại kèm lỗi inline; dòng đã gửi khoá, có link nhiệm vụ.
- [x] Playwright: 2 dòng, 1 dòng thiếu hạn ⇒ cả 2 lỗi hiện cùng lúc, không gọi API; sửa xong ⇒ 2 task tạo,
  tab Nhiệm vụ của meeting hiện 2 dòng; bấm Gửi lại không tạo trùng. Ca không quyền: NV tham gia (không tạo)
  ⇒ không thấy tab.

### Task 8: Đưa lên VPS dev (mỗi mục hỏi riêng)

- [ ] Cài ffmpeg (`apt install ffmpeg`) trên devhrmnew.
- [ ] Chuyển venv + model từ `~/whisper-test` sang `/opt/meeting-ai/` (hoặc trỏ thẳng), chép `transcribe.py`.
- [ ] `.env` hrm_crm: `MEETING_AI_PYTHON`, `MEETING_AI_SCRIPT`.
- [ ] Worker: `php artisan queue:work meeting_ai --queue=meeting_ai --timeout=10800 --tries=1` (pm2, user
  thường) + kiểm worker `agent` đã chạy trên dev.
- [ ] Merge nhánh vào `gop_db-xuat-hang-cha-con` (môi trường tester) + deploy dev theo skill deploy-hrm;
  chạy migration đúng 1 file.
- [ ] Thử thật bằng `~/Desktop/test 4.webm` trên dev-hrm; đo thời gian + độ trễ site.

### Checkpoint — 20/11/2026 14:00
Vừa hoàn thành: Task 1–7 (code local, worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-meeting-ai/{hrm-api,hrm-client}`,
nhánh `meeting-ai-bien-ban` cả 2 repo, CHƯA commit). Migration `2026_11_20_000001_create_meeting_ai_minutes_table` đã chạy
vào DB local `db_gop_6_11`. PHPUnit 16/16 xanh (Unit 9 + Feature 7). User xem giao diện: "Giao diện ổn".
Kiểm Playwright (MCP, :3000/:8000 của worktree): tab hiện với người tạo; NV tham gia không thấy tab + API 403; gửi khi
thiếu người làm/hạn ⇒ 6 dòng đỏ cùng lúc, 0 request; gửi 2 dòng ⇒ 3 task (1 + 2 người), reload còn "Đã giao", nút Gửi về 0.
Lệch so với plan: (1) sinh nội dung chạy connection `meeting_ai` queue RIÊNG `meeting_ai_text` (không phải `agent`) để
không chờ sau 1 lượt chuyển chữ; (2) không sửa MeetingTransformer — đã có sẵn `can_edit`; (3) script đọc WAV bằng numpy,
bỏ PyAV (PyAV mới lỗi `metadata_errors` trên Python 3.14); (4) thêm luật prompt "tên được nhắc ≠ người nói / giao việc".
Lỗi tìm thấy khi kiểm & đã sửa: ô "chọn tất cả" phát lại input khi đổi ⇒ bỏ 1 dòng là bỏ hết; `errors` trùng vee-validate.
Local dùng script giả `scratchpad/fake_transcribe.py` (bản chữ thật test 4) qua `.env` worktree.
Đang làm dở: —
Bước tiếp theo: Task 8.
Blocked: —

### Checkpoint — 20/11/2026 14:25 — ĐÃ DEPLOY dev-hrm.eteksofts.com
User đổi đích: KHÔNG dùng hrm_crm (nhánh tester gop_db-xuat-hang-cha-con thiếu module Agent, cũ từ 11/11) mà dùng
**dev-hrm.eteksofts.com = /var/www/tpe trên VPS dev (-p 2230), nhánh `develop`, DB `hrm_erp_test`**.
- Cherry-pick 2 commit lên `origin/develop`: api `dddca3c45` · client `d8d233fed` (kèm 1 commit #12225 của người khác, không migration).
- Migration: chỉ `2026_11_20_000001_create_meeting_ai_minutes_table` (--path). route:cache.
- Client: build tay ra shared/nuxt-build → tráo .nuxt → `sudo env PM2_HOME=/root/.pm2 pm2 reload hrm-client-tpe`
  (KHÔNG dùng ~/build_tpe.sh vì init.d restart = pm2 kill cả 8 bộ). last_deployed_client_commit đã ghi.
- ffmpeg 4.4.2 (apt), numpy vào venv. Venv + model CHUYỂN từ ~/whisper-test sang **/var/www/tpe/shared/meeting-ai**
  (www-data không vào được /home/erp_tpe 750); ~/whisper-test là symlink.
- .env (bản sao `.env.bak_truoc_meeting_ai_20261120`): ANTHROPIC_API_KEY chép từ prod TPE (user chọn) + MEETING_AI_PYTHON/MODEL_DIR.
- Supervisor `/etc/supervisor/conf.d/tpe-meeting-ai.conf`: tpe-meeting-ai (queue meeting_ai) + tpe-meeting-ai-text
  (queue meeting_ai_text), user www-data, log /var/log/laravel/tpe-meeting-ai*.log.
- Giới hạn tải lên NÂNG 200 MB (user yêu cầu 20/11 14:25): dev-hrm chạy **PHP 8.1** fpm ⇒ sửa
  `/etc/php/8.1/fpm/conf.d/90-hrm-custom.ini` (upload 200M, post 210M; bản sao `/etc/php/8.1/fpm/90-hrm-custom.ini.bak_truoc_200m_20261120`)
  + nginx `sites-enabled/dev-hrm.eteksofts.com` client_max_body_size 50M→210M (bản sao `/etc/nginx/dev-hrm.eteksofts.com.bak_truoc_200m_20261120`).
  Cũng đã sửa `/etc/php/7.4/fpm/php.ini` (upload 200M, post 210M — ảnh hưởng các site 7.4; bản sao `.bak_truoc_200m_20261120`).
  `.env` MEETING_AI_MAX_UPLOAD_MB=200. Kiểm: file 28.6 MB qua được (409 vì đang có lượt chạy).
- Việc nhỏ còn lại: supervisor tpe-meeting-ai* đang gọi /usr/bin/php7.4, web + tpe-worker dùng `php` (8.1) ⇒ đổi sang `php`
  SAU khi lượt chuyển chữ đang chạy xong (đổi giữa chừng = giết lượt).
- Thử thật: meeting 2335 (namdangit), test4 nén opus 32k 7.7 MB, tải lên 14:22:33.

### Checkpoint — 20/11/2026 15:00 — THỬ THẬT TRÊN dev-hrm XONG
- Meeting 2335, test4 (30'30", opus 32k 7.7 MB): Whisper large-v3 int8 beam5 4 thread trên VPS dev chạy 14:22:38 → 14:50:56
  = **28'18" (RTF 0.93)**, 376 đoạn, câu bịa cuối file đã lọc. Độ trễ API meeting trong lúc chạy tb 0.376 s, max 0.806 s
  (lúc nghỉ 0.31–0.37 s); load 4–5.3 / 8 nhân.
- Claude qua worker `meeting_ai_text`: Tóm tắt + Gợi ý nhiệm vụ xong trong 21 s; 6 nhiệm vụ gợi ý đúng nội dung.
- 2 worker đã đổi sang /usr/bin/php8.1 (cùng web) sau khi lượt chạy xong.
Bước tiếp theo: user thử trên giao diện dev (ghi âm web, tải file, gửi nhiệm vụ); sau đó bàn đưa lên prod TPE (cài Whisper prod, gop_db).

### Checkpoint — 20/11/2026 ~15:20 — Giao diện gọn + tách Tên công việc / Mô tả
User góp ý: nội dung các phần đẹp, dễ xem; chỉ bấm Sửa mới hiện văn bản thuần; nút chọn phần đẹp + màu ấn tượng nhưng
NHỎ GỌN (phong cách phần mềm). Mockup `mockup-ket-qua-ai.html` (bản gọn) user duyệt. User hỏi nội dung nhiệm vụ vào
trường nào ⇒ chốt phương án 2: AI tách "title" (≤100, ghi tasks.title varchar 255, bộ đếm /255, vượt báo đỏ, không cắt
ngầm) + "description" (ghi tasks.description, nối câu trích + mốc giờ).
- api `bf9b8f2da` (nhánh) → develop `2dfb533a3`; client `3cd0fc8d1` → develop `0efcd7ade`. Không migration.
- Kiểm local Playwright: pill 30px gap 6px, màu icon đúng; thanh đầu 39px; doc 51 chip/7 tiêu đề/3 nhãn, không lọt ##/**;
  Sửa ⇒ textarea thuần, Huỷ ⇒ về xem; nhiệm vụ: 260 ký tự ⇒ 260/255 đỏ + lỗi, Lưu nháp/Gửi 0 request; gửi thật ⇒
  description đúng + câu trích (task thử đã xoá). PHPUnit 17/17.
- dev-hrm: pull api + route:cache + `php artisan queue:restart` (chạy bằng erp_tpe — www-data lỗi quyền cache);
  build client tay + reload hrm-client-tpe.

### Checkpoint — 20/11/2026 ~18:55 — Gợi ý nhiệm vụ dạng thẻ + bỏ bắt buộc Số giờ
- User: bảng 8 cột "rối" ⇒ mockup `mockup-goi-y-nhiem-vu.html` (thẻ) duyệt, bổ sung: (1) Số giờ được giao KHÔNG bắt
  buộc — áp cho cả module Nhiệm vụ; (2) chọn Ưu tiên giống form tạo task. User chọn "làm 2" = gộp chung nhánh meeting-ai-bien-ban.
- hrm-api `877ec6a44`: TaskStoreRequest/TaskUpdateRequest/TaskFieldUpdateRequest estimated_hours nullable|numeric|min:0
  (+3 ca TaskV2ApiTest, 35/35). Báo cáo/Agent cộng SUM/COALESCE/?? 0 — đã kiểm. Hệ quả nghiệp vụ: tỉ lệ giờ giao/giờ
  thực tế (báo cáo hiệu suất giải pháp) thấp đi với task không nhập giờ.
- hrm-client `8154176a1` (TaskForm bỏ * ; TaskDetailTab sửa nhanh xoá trống được) + `40db442cc` (thẻ: V2BaseInput tên
  — b-form-textarea ép ≥2 dòng; V2BaseSegmented .tkp-prio-seg nạp task-panel.scss như IssuePanel; Mô tả & căn cứ thu gọn).
- Playwright local: 6 thẻ, chip ưu tiên 30px/13px/8px = form tạo task; lỗi 4 thẻ cùng lúc, 0 request; số giờ trống không lỗi;
  nhãn "Số giờ được giao" không còn *.
- develop: api `4b5913836` · client `1f2d4f8d2` (kèm 9/7 commit người khác, không migration/package). dev-hrm deploy.
⚠️ Khi đưa lên prod: thay đổi "Số giờ không bắt buộc" là luật chung module Nhiệm vụ — đang nằm trong nhánh meeting-ai-bien-ban.

### Checkpoint — 20/11/2026 ~20:35 — So sánh file nén vs file gốc trên dev-hrm (meeting 2335)
Vừa hoàn thành: thử lượt 2 bằng FILE GỐC `test 4.webm` 28,6 MB (lượt 1 = bản nén opus 32k 7,7 MB), cùng 30'30".
- Chuyển chữ: lượt 1 28'18" · 376 đoạn / 4.411 từ · **mất 46 s đầu** · 9 khoảng trống ≥20 s (302 s) · lặp "Ừ." ×13, "Cháu bảo anh Nam rồi" ×5.
  Lượt 2 22'38" · 486 đoạn / 4.935 từ (+12%) · bắt từ 00:01 · 7 khoảng trống (185 s) · còn lặp "Ngoại lý ra đây" ×3 cuối file.
  (Lượt 2 nhanh hơn có thể do tải máy dev buổi tối thấp — chưa tách nguyên nhân.)
- Claude: lượt 1 có 3 phần (không có Kết luận) 65.157 in / 7.294 out ≈ 0,20 USD; lượt 2 đủ 4 phần 90.521 / 10.301 ≈ 0,28 USD
  (giá Sonnet 5.5 $2/$10 per MTok; usage_json cộng dồn, có thể gồm cả lần Tạo lại). ≈ 0,4 USD / giờ họp.
- Chất lượng lượt 2 tốt hơn: thêm chủ đề "Kế toán duyệt + Ban Lãnh đạo duyệt YC xuất hàng" (46 s đầu), thêm nhiệm vụ
  "Thêm bước BLĐ duyệt" + "Chuẩn hoá mã phòng"; Tóm tắt không còn ý sai "trừ hạn mức" (từ chữ nghe nhầm "trừng hạn").
- Lỗi phát hiện ở lượt 2: (1) Kết luận TỰ MÂU THUẪN — "Đã thống nhất: người nhận phải tạo nhiệm vụ mới" nhưng "Vấn đề
  còn mở" + Nội dung chi tiết ghi "chưa chốt" (lượt 1 lại ghi "Chốt: được đổi + thông báo") ⇒ cần nghe lại băng 22'–25';
  (2) chữ nghe nhầm lọt vào kết quả ("đèn xe kho" = đề nghị xuất kho, "danh mục phòng 3"); (3) mốc giờ lẫn 00:00:26 / 02:52.
- Nhiệm vụ gợi ý cả 2 lượt: chưa có người nhận / hạn (biên bản không gọi tên).
Đang làm dở: —
Bước tiếp theo: (a) bỏ hoặc nâng mức nén phía trình duyệt (32k làm mất đầu file + lặp câu); (b) prompt: ý đã ở "Vấn đề còn mở"
thì không được vào "Đã thống nhất", thống nhất định dạng mốc giờ; (c) danh sách thuật ngữ nghiệp vụ cho Whisper initial_prompt
+ Claude. Đụng code ⇒ hỏi phạm vi riêng, chờ "làm".
Blocked: —

---

# Phần 2 — Phiên bản nội dung (xem lại · khôi phục · so sánh)

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Checkbox `- [ ]`.

**Goal:** mỗi lần AI soạn / Tạo lại / Sửa tay / Khôi phục một phần ⇒ lưu 1 phiên bản; người dùng xem, so sánh 2 bản, khôi phục.
**Architecture:** bảng mới `meeting_ai_minute_versions`; service `MinuteVersioner` là chỗ DUY NHẤT ghi phiên bản, được gọi
từ job GenerateMeetingAiPart, API saveParts và API restore mới. FE: nút "Lịch sử (n)" trên thanh mỗi phần → modal lịch sử
(V2BaseModal) có Xem / Khôi phục / So sánh; hàm so sánh dòng tự viết ở `utils/meetingAiDiff.js`.
**Tech:** Laravel 8 (PHP 8.1 dev / 7.4-compatible syntax), Nuxt 2 / Vue 2, V2Base*.
**Spec:** `HRM/.plans/meeting-bien-ban-tu-dong/design-phien-ban.md` (user duyệt 20/11/2026).
**Repo/nhánh:** worktree `wt-meeting-ai/{hrm-api,hrm-client}` nhánh `meeting-ai-bien-ban` → cherry-pick `develop` (như đợt trước).

## Ràng buộc chung
- Đụng source / chạy migration phải được user nói "làm" kèm phạm vi (CLAUDE.md). Mockup không cần hỏi.
- Migration: 1 file `2026_11_21_000001_create_meeting_ai_minute_versions_table.php`, chạy lẻ `--path` vào DB local `db_gop_6_11`
  rồi dev `hrm_erp_test` — mỗi DB hỏi riêng.
- Model `extends BaseModel`; quyền = `Meeting::canEdit()` như các API ai-minutes hiện có (403 nếu không).
- Không cài gói npm/composer mới. Số hiển thị `toLocaleString('en-US')`. Chữ đỏ chỉ cho lỗi (diff dùng NỀN đỏ/xanh nhạt).
- Popup dựng trên `components/modal/V2BaseModal.vue`; xác nhận khôi phục bằng `this.$confirm`.

## Điểm dễ hỏng (mỗi điểm có test ở task tương ứng)
1. Bấm Lưu không đổi gì ⇒ không sinh bản trùng (Task 2).
2. Biên bản cũ chưa có lịch sử ⇒ lần đổi đầu ghi baseline v1 rồi mới tới v2 (Task 2).
3. Khôi phục Nhiệm vụ khi có việc đã giao sau thời điểm vN ⇒ việc đã giao giữ nguyên, gợi ý trùng id đã giao bị bỏ (Task 3).
4. Khôi phục lúc AI đang soạn phần đó ⇒ 409, không đổi gì (Task 3).
5. Giao nhiệm vụ (đổi status sent) ⇒ không sinh phiên bản (Task 3 + Task 6).

### Task 1: Bảng + model
**Files:** Create `hrm-api/database/migrations/2026_11_21_000001_create_meeting_ai_minute_versions_table.php`,
`hrm-api/Modules/Assign/Entities/Meeting/MeetingAiMinuteVersion.php`; Modify `MeetingAiMinute.php` (quan hệ `versions()`).
- Cột: `id`, `minute_id` (unsignedBigInteger), `part` (string 20), `version_no` (unsignedInteger), `source` (string 20:
  `baseline|ai|ai_regen|manual|restore`), `restored_from` (unsignedInteger nullable), `content` (longText nullable),
  `tasks_json` (json nullable), `timestamps`, `created_by`, `updated_by`. Unique (`minute_id`,`part`,`version_no`).
- Model: `$casts = ['tasks_json' => 'array']`; `SOURCE_LABELS` = baseline "Bản trước khi có lịch sử", ai "AI soạn",
  ai_regen "AI tạo lại", manual "Sửa tay", restore "Khôi phục từ v{n}".
- [x] `migrate --pretend --path=...` xem SQL; hỏi user chạy local.

### Task 2: MinuteVersioner (TDD)
**Files:** Create `hrm-api/Modules/Assign/Services/MeetingAi/MinuteVersioner.php`; Test `Modules/Assign/Tests/Unit/MeetingAi/MinuteVersionerTest.php`.
**Interfaces (Produces):**
- `record(MeetingAiMinute $m, string $part, string $source, $value, ?int $restoredFrom = null): ?MeetingAiMinuteVersion`
  — `$value` = string (3 phần chữ) | array (danh sách gợi ý). Trả null khi trùng bản mới nhất.
- `ensureBaseline(MeetingAiMinute $m, string $part): void` — chưa có phiên bản nào mà phần đang có nội dung ⇒ ghi `baseline`.
- `fingerprint(string $part, $value): string` — tasks: chỉ so `content, description, assignee_employee_ids, due_date,
  estimated_hours, priority` (bỏ status/task_ids/id); chữ: trim.
- `countsFor(MeetingAiMinute $m): array` — `['detail'=>n,...]` 1 query group by.
- version_no = max+1 trong `DB::transaction` + `lockForUpdate` trên các dòng của (minute, part).
- [x] Test: `test_ghi_phien_ban_tang_so`, `test_trung_noi_dung_khong_ghi`, `test_baseline_khi_da_co_noi_dung`,
  `test_baseline_khong_ghi_khi_rong`, `test_tasks_doi_trang_thai_khong_tinh_la_khac`, `test_counts_for`. Chạy fail → code → pass.

### Task 3: Nối vào luồng ghi + API lịch sử (TDD)
**Files:** Modify `Jobs/GenerateMeetingAiPart.php`, `Http/Controllers/Api/V1/MeetingAiMinuteController.php`,
`Routes/Meeting/api.php`, `Transformers/MeetingResource/MeetingAiMinuteResource.php`; Test `Tests/Feature/MeetingAi/MeetingAiVersionApiTest.php`.
- Job: trước khi ghi đè gọi `ensureBaseline`; ghi xong `record(part, có phiên bản trước ? 'ai_regen' : 'ai', giá trị mới)`
  (tasks: ghi CẢ danh sách sau khi gộp việc đã giao).
- saveParts: thêm tham số `record_version` (boolean, mặc định true). Với mỗi phần có trong payload và `record_version` ⇒
  `ensureBaseline` + `record(..., 'manual', ...)`. FE gửi `false` khi lưu sau lúc Giao nhiệm vụ.
- Routes (cùng group `/{id}/ai-minutes`, `minute`/`version` `[0-9]+`):
  `GET /{minute}/versions?part=` → `[{id, version_no, source, source_text, restored_from, created_by_name, created_at, is_current}]`
  (không kèm nội dung, sắp version_no giảm dần; `is_current` = bản mới nhất);
  `GET /{minute}/versions/{version}` → thêm `content` / `tasks`;
  `POST /{minute}/versions/{version}/restore` → 409 nếu phần đó `running`; chữ: thay cột; tasks: giữ dòng `sent` hiện tại +
  dòng `suggested` của vN có `id` không nằm trong các id đã giao; ghi `record('restore', restored_from = vN)`; trả resource biên bản.
- Resource: thêm `version_counts`.
- [x] Test: `test_tao_lai_sinh_phien_ban_ai_regen`, `test_sua_tay_sinh_manual`, `test_record_version_false_khong_sinh`,
  `test_danh_sach_va_chi_tiet_phien_ban`, `test_khoi_phuc_chu`, `test_khoi_phuc_tasks_giu_viec_da_giao`,
  `test_khoi_phuc_khi_dang_soan_409`, `test_nguoi_khong_phai_tao_chu_tri_403` (cả 3 API), `test_version_khac_minute_404`.
- [x] Chạy cả Feature/MeetingAi + Unit/MeetingAi + TaskV2ApiTest xanh.

### Task 4: Mockup HTML lịch sử + so sánh (không cần hỏi)
**Files:** Create `HRM/.plans/meeting-bien-ban-tu-dong/mockup-lich-su-phien-ban.html` — đo style thật từ app đang chạy
(V2BaseModal, V2BaseButton sm, V2BaseCheckbox), 3 khung: danh sách phiên bản · xem 1 bản · so sánh chữ 2 cột · so sánh Nhiệm vụ.
- [x] User duyệt mockup trước Task 5.

### Task 5: Hàm so sánh (TDD nhẹ)
**Files:** Create `hrm-client/utils/meetingAiDiff.js`.
- `diffLines(a: string, b: string) => Array<{type:'same'|'del'|'add', left?:string, right?:string}>` — LCS theo dòng,
  bỏ dòng trống ở hai đầu; cặp del+add liền nhau xếp cùng hàng.
- `diffTasks(a: Array, b: Array) => Array<{type:'same'|'add'|'del'|'change', left?, right?, fields?: string[]}>` — khớp theo
  `id`, không có thì theo `content` đã trim; `fields` ⊂ content|description|assignee_employee_ids|due_date|estimated_hours|priority.
- [x] Kiểm bằng node script trong scratchpad: 3 ca chữ (thêm giữa, xoá cuối, sửa 1 dòng), 3 ca tasks (thêm, bỏ, đổi hạn).

### Task 6: FE — nút Lịch sử + modal
**Files:** Create `hrm-client/pages/assign/meeting/components/ai/AiVersionHistoryModal.vue`; Modify `ai/AiPartViewer.vue`,
`ai/AiTaskSuggestions.vue`, `MeetingAiMinutes.vue` (truyền `version_counts`, mở modal, nhận `restored` ⇒ cập nhật minute).
- Nút `V2BaseButton tertiary size="sm"` icon `ri-history-line` "Lịch sử (n)" — ẩn khi n = 0; ẩn nút Khôi phục ở bản đang dùng
  và khi phần đang `running` hoặc đang Sửa.
- Xem: chữ ⇒ `meetingAiHtml`; tasks ⇒ danh sách thẻ chỉ đọc (tên, người làm, hạn).
- So sánh: tick đúng 2 bản ⇒ bản cũ trái, mới phải; dùng Task 5.
- AiTaskSuggestions: payload lưu sau khi Giao gửi `record_version: false`.
- [x] Playwright local (meeting có biên bản): Tạo lại 1 phần ⇒ "Lịch sử (2)" (baseline + ai_regen); Sửa → Lưu ⇒ (3);
  Lưu không đổi ⇒ vẫn (3); So sánh v1↔v3 đếm `.diff-del`/`.diff-add` khớp số dòng đổi; Khôi phục v1 ⇒ nội dung = v1,
  (4) "Khôi phục từ v1"; Nhiệm vụ: giao 1 việc rồi khôi phục bản cũ ⇒ việc đã giao còn nguyên. Đo DOM, không chỉ ảnh.

### Task 7: Lên dev (mỗi bước hỏi riêng)
- [x] Commit nhánh → cherry-pick `develop` → push (hỏi) → dev-hrm: pull, migrate `--path` đúng 1 file, `queue:restart`
  (user erp_tpe), build client như đợt trước, kiểm site 200 + thử thật 1 lần Tạo lại.

### Checkpoint — 20/11/2026 ~24:00 — Phiên bản nội dung: code xong local (CHƯA commit)
Vừa hoàn thành: Task 1–6.
- hrm-api: migration `2026_11_21_000001_create_meeting_ai_minute_versions_table` ĐÃ CHẠY local db_gop_6_11 (--path);
  `MeetingAiMinuteVersion`, `Services/MeetingAi/MinuteVersioner`, job GenerateMeetingAiPart (baseline + ai/ai_regen),
  controller saveParts (`record_version`) + versions / versionShow / versionRestore, 3 route, resource `version_counts`.
  Test: Unit/MeetingAi 16/16 (MinuteVersionerTest 6 ca mới) · Feature/MeetingAi 17/17 (MeetingAiVersionApiTest 10 ca mới) · TaskV2ApiTest 35/35.
- hrm-client: `utils/meetingAiDiff.js` (node 6 ca) · `ai/AiVersionHistoryModal.vue` · nút "Lịch sử (n)" ở AiPartViewer + AiTaskSuggestions
  (lưu sau Giao gửi record_version:false) · MeetingAiMinutes mở modal.
- Playwright local meeting 20472 / minute 16: Sửa→Lưu ⇒ (3); Lưu không đổi vẫn (3); thứ tự nút Sửa·Copy·Lịch sử·Tạo lại;
  so sánh v2→v3 = 1 dòng sửa ngang hàng + 1 dòng thêm, pane không tràn ngang, chú thích xám; khôi phục v1 ⇒ (4) "Khôi phục từ v1",
  nội dung = bản gốc; Nhiệm vụ: so sánh Đổi/Thêm/Bỏ tô đúng Hạn + Ưu tiên; Giao (POST chặn giả) ⇒ PUT record_version=false, vẫn (3);
  khôi phục v1 ⇒ việc đã giao giữ, gợi ý chưa giao quay lại. Không lỗi console mới.
- Dữ liệu local minute 16 bị ghi đè khi seed test ⇒ đã khôi phục về bản gốc bằng chính tính năng (summary v4, tasks v4).
Đang làm dở: —
Bước tiếp theo: Task 7 (commit · cherry-pick develop · push · dev-hrm migrate 1 file + build) — hỏi user từng bước.
Blocked: —

### Checkpoint — 21/11/2026 ~06:55 — Phiên bản nội dung ĐÃ DEPLOY dev-hrm
- Nhánh: api `44ec903bc` · client `50d657220` → develop api `32332266d` · client `92a53624f` (đã push).
- dev-hrm (/var/www/tpe, hrm_erp_test): migrate --path đúng `2026_11_21_000001_create_meeting_ai_minute_versions_table`,
  route:cache, queue:restart (2 worker AI chạy lại 06:41); client build tay → tráo .nuxt → pm2 reload hrm-client-tpe; site 200.
- Kiểm API bằng JWT namdangit: versions 4 phần của meeting 2335 (minute 2) trả 200, version_counts đều 0 (dữ liệu cũ chưa có
  lịch sử ⇒ nút "Lịch sử" chỉ hiện sau lần Tạo lại / Sửa đầu tiên: baseline v1 + bản mới).
- Chưa kiểm Playwright trên dev.
- Playwright dev-hrm (namdangit, meeting 2335, phần Kết luận): Sửa → Lưu ⇒ "Lịch sử (2)" (v1 baseline + v2 Sửa tay);
  so sánh v1↔v2 đúng 1 dòng thêm, 0 dòng bỏ, popup 1140px không tràn; Khôi phục v1 (hỏi xác nhận) ⇒ (3) "Khôi phục từ v1",
  nội dung DB = v1 (3,446 ký tự). Console chỉ có lỗi socket.io 404 sẵn có của dev.

---

# Phần 3 — Tối ưu chất lượng đợt 1 (design-toi-uu-chat-luong.md)

### Checkpoint — 30/11/2026 ~21:05 — Code xong local (CHƯA commit)
User: "làm theo đề xuất" (mục 14 → 1, 4, 9, 11 → 8, 10) + chốt 4 câu (từ điển file repo · bản chuẩn Claude nháp user sửa ·
đo trên VPS dev · giữ cả 2 bản chữ ⇒ 1 migration).
- hrm-api (wt-meeting-ai, nhánh meeting-ai-bien-ban): `config/meeting_ai_glossary.php` (mới) · `config/meeting_ai.php`
  (clean_chunk_chars, self_review) · `scripts/meeting-ai/transcribe.py` (--hotwords) · WhisperRunner/TranscribeMeetingAudio
  (truyền hotwords) · TranscriptFormatter (toCleanText, toNumberedLines, prompt có KH, hotwordsFor) · Prompts (mốc hh:mm:ss,
  luật 1 trạng thái, **Còn mở:**, CLEAN, REVIEW) · MinutesWriter (clean/parseCorrections, chuỗi dựa trên Chi tiết, review,
  ngữ cảnh KH + nội dung họp + từ điển) · GenerateMeetingAiPart (ensureClean khoá Cache, tạo Chi tiết trước) ·
  Controller (chiếm luôn Chi tiết; /transcript trả corrections) · Resource (clean.status/count) · model (cột + transcriptForAi).
- Migration `2026_11_30_000001_add_transcript_corrections_to_meeting_ai_minutes` — user cho chạy local db_gop_6_11 cùng
  2026_11_20 + 2026_11_21 (2 bảng AI meeting đã mất khỏi DB local). ĐÃ CHẠY local, --path từng bản.
- hrm-client: audioRecorder bỏ 32 kbps · MeetingAiMinutes popup bản chữ (Bản hiệu đính/Bản gốc, tô dòng sửa/[?], câu báo hiệu đính lỗi/đang chạy).
- PHPUnit 43/43 (thêm MeetingAiQualityTest 9 ca + 1 ca API; sửa 1 ca VersionApi vì hành vi tạo Chi tiết trước).
- Playwright local (namdangit, meeting 3076, minute 121 dữ liệu thử): 40 dòng, 3 sửa (nền #eff6ff, title câu gốc), 1 [?]
  (nền #fffbeb), Bản gốc ⇒ 0 tô; ca chưa hiệu đính/lỗi hiện câu báo; popup 800px không tràn ngang. Lỗi console chỉ có
  cảnh báo hasCustomer sẵn có.
- Bộ đo `bench/` trên dev ~/meeting-ai-bench: cấu hình old xong (A 358s, B 245s, C 212s); new đang chạy.
  ⚠️ lượt new đầu tiên hỏng (chuỗi hotwords dính cảnh báo PHP imagick) — đã dừng đúng PID, chạy lại.
Đang chờ: user nghe & sửa `bench/ref/{A,B,C}.txt` để tính WER.
Chưa: commit · lên dev-hrm (migration hrm_erp_test + pull + queue:restart + build client) — hỏi riêng.

### Checkpoint — 30/11/2026 ~21:50 — Đợt 1 ĐÃ LÊN dev-hrm, thử thật bị chặn vì hết credit
Vừa hoàn thành: commit nhánh (api bf8360340 · client 7b0013bfb) → cherry-pick + push develop (api ee8962d4d · client
954237771) → dev: pull, migrate --path 2026_11_30_000001 (hrm_erp_test), route:cache, queue:restart; client build tay ra
shared/nuxt-build → tráo .nuxt → pm2 reload hrm-client-tpe, site 200, last_deployed_client_commit ghi. Playwright dev
meeting 2335: popup 486 dòng, câu báo "Chưa hiệu đính được" đúng. Bộ đo 4 cấu hình xong (design-toi-uu-chat-luong.md).
Đang làm dở: —
Bước tiếp theo: user nạp credit key Claude (dev key = chép từ prod TPE 20/11 — có thể ảnh hưởng TPE SMART AGENT prod,
CHƯA KIỂM được vì lệnh so key bị chặn) → Tạo lại 4 phần meeting 2335 → chấm theo bench/cham-tom-tat.md.
Chờ user chốt: từ điển tự sinh từ dữ liệu + đợt 2 so mô hình. User sửa bench/ref/{A,B,C}.txt.
Blocked: Claude API "credit balance is too low" (cả key local lẫn dev).

### Checkpoint — 30/11/2026 ~22:05 — Thử thật đợt 1 trên dev (khoá Claude mới)
- User đưa khoá mới (sk-ant-usr-…): đã thay ANTHROPIC_API_KEY ở .env dev (bản sao .env.bak_truoc_doi_key_claude_20261130)
  VÀ prod TPE theo yêu cầu user (VPS HRM -p 2225, cùng tên bản sao), không config cache, queue:restart cả 2; gọi thử từ
  prod = OK. Khoá cũ hết credit ⇒ trước đó Agent prod có thể đã lỗi (chưa kiểm log).
- Meeting 2335 (file gốc test 4): hiệu đính 45 dòng / ~1 phút; 4 phần tạo xong.
  · Kết luận: HẾT mâu thuẫn — "đổi người nhận nhiệm vụ" nằm ở Vấn đề còn mở ở cả Tóm tắt lẫn Kết luận; câu 04:22 không
    nghe rõ thì KHÔNG ghi là chốt; mốc giờ đều hh:mm:ss. Đã thống nhất 2 ý (tab Phê duyệt, Số giờ không bắt buộc).
  · Nhiệm vụ 5 gợi ý, chưa ai được gán (biên bản không gọi tên người nhận).
- Hiệu đính KHÔNG từ điển (chỉ in, không ghi DB): 24 dòng sửa, 5 [?], 10 s, 18.6k in/1.7k out token — tự nhận ra
  Ban Lãnh đạo / mã phòng / đề nghị xuất kho, bỏ sót Zalo / số trung kế. CÓ từ điển (soạn từ chính cuộc họp này): 45
  dòng nhưng 0 [?] và có sửa quá tay ("anh má" ⇒ "anh mã") ⇒ từ điển "nghe nhầm" soạn tay không khái quát được.

### Checkpoint — 01/12/2026 ~06:56 — PhoWhisper + từ điển tự sinh ĐÃ LÊN dev-hrm, chạy trọn test 4
- Nhánh api 86303ab7b · client cf4bb30de → develop api 34103b6a4 · client 86b13923c (user cho push). Không migration.
- dev: model `/var/www/tpe/shared/meeting-ai/models/phowhisper-large-int8` (1.5 GB, có tokenizer.json, chạy offline);
  .env MEETING_AI_MODEL_DIR đổi sang đó (bản sao .env.bak_truoc_phowhisper_20261201; large-v3 vẫn còn để quay lại).
  route:cache, queue:restart; client build tay → tráo .nuxt → pm2 reload, site 200.
- Meeting 2335 lượt 3 (minute 3, file gốc test 4): PhoWhisper 28'51" cho 30'30" (RTF 0.95), 250 đoạn, **6.081 từ**
  (large-v3 lượt 2: 486 đoạn, 4.935 từ). Hiệu đính 20 dòng. 4 phần tạo ~2 phút.
  · Biên bản thêm ý mà lượt large-v3 không có: giao Cường thêm định nghĩa Vấn đề/Nhiệm vụ (00:18:18), KPI tự động,
    chú thích "số giờ"; vẫn không mâu thuẫn chốt/còn mở.
  · Tồn: (1) hiệu đính chỉ thêm dấu câu ở dòng có từ sửa ⇒ ~230 dòng vẫn không dấu (đề xuất 1 lượt "đặt dấu câu" riêng);
    (2) sót "cốt seo tờ" (call center), "quá công đoạn mức" (vượt hạn mức); (3) Cường được nhắc nhưng gợi ý nhiệm vụ
    không gán người (chưa kiểm vì sao — có thể DB dev không có NV tên Cường cùng công ty meeting).
Bước tiếp theo: user xem dev, chọn có làm lượt đặt dấu câu riêng không.

---

# Phần 4 — Người nói + hiệu đính kiểu mới (user "làm" 01/12/2026)
Phạm vi: worktree wt-meeting-ai, nhánh meeting-ai-bien-ban. 1 migration (chạy local trước, dev hỏi riêng).

### Task 1: Tách người nói (BE, Python)
- [x] `scripts/meeting-ai/diarize.py`: sherpa-onnx (pyannote-seg-3.0 ONNX + wespeaker resnet34, ngưỡng 0.5) → lượt lời;
      đánh số người theo thứ tự xuất hiện.
- [x] `transcribe.py`: `--diar-seg/--diar-emb/--diar-threshold`; gán người nói cho TỪNG TỪ theo lượt lời, cắt đoạn khi
      đổi người (cùng luật khoảng lặng/30 từ); đoạn có `speaker` (0..n). Lỗi/thiếu sherpa ⇒ bỏ qua, không hỏng lượt.
- [x] config `meeting_ai.diar_*` + WhisperRunner truyền khi đủ file model.
### Task 2: Gán tên người nói
- [x] Migration `2026_12_01_000001_add_speakers_to_meeting_ai_minutes` (cột `speakers_json` longText null).
- [x] API `PUT ai-minutes/{minute}/speakers` · Resource `speakers` [{key,label,name,employee_id,words,suggested}] + participants.
- [x] Claude gợi ý tên (sau bước hiệu đính, 1 lần gọi nhỏ) → `speakers_json[key].suggested`.
- [x] Bản chữ đưa Claude: "[hh:mm:ss] <tên hoặc Người N>: câu"; Prompts bỏ câu "KHÔNG ghi ai nói".
- [x] FE popup bản chữ: khối "Người nói" (ô tên + chip người dự + Dùng gợi ý) → Lưu; cột tên trong bản chữ.
### Task 3: Hiệu đính kiểu mới
- [x] Prompt CLEAN: viết lại MỌI dòng cần sửa (chính tả, nghe nhầm, vô nghĩa, dấu câu), `kind` fix|guess|unclear.
- [x] parseCorrections giữ kind (uncertain cũ ⇒ unclear); toCleanText: unclear ⇒ "[?]", guess ⇒ "[đoán]".
- [x] FE: tô xanh (sửa chắc, chỉ khi khác chữ), tím (đoán, tooltip câu gốc), vàng (không rõ); đếm từng loại.
### Task 4: Kiểm
- [x] PHPUnit; Python thử gán người nói (local giả lập + dev bench); Playwright popup (gán tên, 3 màu).

### Checkpoint — 01/12/2026 ~09:30 — Phần 4 code xong local (CHƯA commit)
- hrm-api: scripts/meeting-ai/diarize.py (mới) · transcribe.py (--diar-*, tách người nói trên âm thanh CHƯA lọc — lọc
  làm đoạn A từ 2 người thành 1; gán người theo từ + làm mượt cụm < 3 từ) · config diar_* · WhisperRunner ·
  migration 2026_12_01_000001 (speakers_json, ĐÃ CHẠY local db_gop_6_11) · model speakerKeys/speakerNames ·
  TranscriptFormatter (người nói + kind fix/guess/unclear, [đoán]/[?]) · Prompts (COMMON, CLEAN mới, SPEAKERS) ·
  MinutesWriter (parseCorrections theo kind, suggestSpeakers, chunk 8000) · job gợi ý tên sau hiệu đính ·
  API PUT speakers + Resource speakers/participants · test MeetingAiSpeakersTest. PHPUnit 54/54.
- hrm-client: popup bản chữ: khối Người nói (ô tên V2BaseInput, chip người dự, nút Gợi ý, Lưu) + cột tên + 3 màu.
  Playwright local meeting 3076/minute 121: 3 người, gợi ý "Anh Phong", chip/ gõ tay → Lưu ⇒ cột tên + API đúng,
  màu xanh/tím/vàng đúng, dòng chỉ dấu câu không tô, không tràn ngang, chip cách 12px.
- Dev bench (~/meeting-ai-bench/diar, venv riêng có sherpa-onnx + faster-whisper): transcribe.py mới trên đoạn A
  PhoWhisper + tách người nói ⇒ 2 người, 438 s.
Bước tiếp theo: hỏi user lên dev (cài sherpa-onnx vào venv app, 2 file model, .env MEETING_AI_DIAR_*, migration
2026_12_01_000001 vào hrm_erp_test, push develop, build client) rồi chạy lại test 4.

### Checkpoint — 01/12/2026 ~10:20 — Phần 4 ĐÃ LÊN dev-hrm, chạy trọn test 4
- Nhánh api ca4727986 · client 483228374 → develop api 6337e167f · client ed7888cd8 (user cho push).
- dev: sherpa-onnx 2.0.3 vào venv app; model /var/www/tpe/shared/meeting-ai/models/diar/{segmentation-3.0,
  wespeaker-resnet34}.onnx; .env MEETING_AI_DIAR_SEG/EMB (bản sao .env.bak_truoc_diar_20261201); migrate --path
  2026_12_01_000001 (hrm_erp_test); route:cache; queue:restart; client build tay + pm2 reload, site 200.
- Meeting 2335 lượt 4 (minute 4): PhoWhisper + tách người nói 39'52" cho 30'30" (RTF 1.3), 351 đoạn, 5.896 từ,
  **5 người** (1.661 / 2.484 / 658 / 101 / 992 từ). Hiệu đính 252 dòng (116 fix — 31 đổi chữ + 85 chỉ dấu câu,
  91 đoán, 45 không rõ); 4 phần xong ~3 phút; token lượt: 212.5k in / 31.1k out.
- Gợi ý tên: chạy nhưng trả rỗng — đúng, vì không ai tự xưng / được gọi tên trực tiếp ("giới thiệu tôi là Phong"
  là lời hướng dẫn, không phải tự giới thiệu). Họp kiểu này người dùng tự gán.
- Playwright dev: popup 5 người nói + số từ, 3 loại màu, không tràn ngang.
Bước tiếp theo: user gán tên trên dev → Tạo lại các phần → đánh giá biên bản có tên người nói.

## Điều tra PROD 02/12/2026 — "có biên bản rồi mà danh sách vẫn báo Chưa lập biên bản" (chị Thúy báo) — @cuong61n
- [x] 02/12 Lần ra phiếu: dòng 2 = **TPE.MET.NB.26.3991** (id 4083, "Họp phần mềm HRM", người tạo Nguyễn Thị Lệ id 1084, tạo 01/12 13:53; chị Thúy id 34 là người làm biên bản AI + Hoàn thành).
  Nghiệp vụ: chị Thúy chọn "Dùng AI", ghi âm → AI soạn biên bản xong (minute 2: chi tiết/tóm tắt/kết luận + 23 dòng
  ghi nhận gợi ý) nhưng **chưa bấm "Đưa vào biên bản"** (applied_at NULL); sáng 02/12 08:58 nhập tay Kết luận rồi
  chuyển Hoàn thành. Kỹ thuật: cột Biên bản ở danh sách = `has_minutes` = có dòng `meeting_reports` (MeetingResource:90,
  lọc MeetingCriteria:165) → 0 dòng nên ra "Chưa lập biên bản". Không phải lỗi dữ liệu/lỗi code hiển thị.
  Đã kiểm bằng: query hrm_erp_gop (meetings / meeting_reports / meeting_ai_minutes / meeting_history), đọc code prod
  (MeetingAiMinuteController::apply — chặn 423 khi đã Hoàn thành). Toàn prod chỉ 1 phiếu rơi vào trường hợp này.
- [ ] Chờ user chốt hướng: (a) sửa dữ liệu prod — chạy apply minute 2 cho phiếu 4083 (bỏ qua chặn Hoàn thành);
  (b) đổi định nghĩa "đã lập biên bản" tính cả biên bản AI; (c) chặn/cảnh báo khi Hoàn thành mà biên bản AI chưa đưa vào.
- [x] 02/12 Trả lời "sao không có biên bản vẫn Hoàn thành được": từ commit api 91b2cb8db (13/11/2026, Tri Lee) BE bỏ
  chặn Hoàn thành khi bảng "Ghi nhận nội dung meeting" trống (MeetingUpdateApiRequest::withValidator). Khi Hoàn thành
  hiện chỉ kiểm: đã tới giờ bắt đầu, điểm danh đủ, phiếu thu thập dự án TKT, khảo sát (loại giới thiệu SP).
  Không kiểm biên bản AI đã "Đưa vào biên bản" hay chưa. Kiểm bằng: đọc code prod + git log -S trên prod.
