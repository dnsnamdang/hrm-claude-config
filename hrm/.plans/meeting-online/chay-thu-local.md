# Họp trực tuyến — chạy thử local + việc deploy

> Dựng 03/12/2026 cho GĐ1. Cổng dùng: :8090 API, :3090 Nuxt, LiveKit 7880–7882 (đã có từ đợt gọi 1–1). Tắt theo PID, không kill theo tên.

## Worktree / nhánh
| Repo | Worktree | Nhánh | Gốc |
|---|---|---|---|
| hrm-api | `websites/wt-hop-truc-tuyen/hrm-api` | `gop_db-hop-truc-tuyen` | origin/gop_db 28887393d |
| hrm-client | `websites/wt-hop-truc-tuyen/hrm-client` | `gop_db-hop-truc-tuyen` | origin/gop_db 914fbf4b6 |
- vendor / node_modules: bản sao `cp -Rc` từ checkout chính. `.superpowers` symlink sang `hrm-claude-config/hrm/.superpowers`.
- `.env` gốc sao lưu: `hrm-api/.env.bak_goc`, `hrm-client/.env.bak_goc` (KHÔNG commit).
- DB local `db_gop_6_11`: đã chạy `2026_12_03_000001_create_meeting_online_tables` (batch 509). Các migration khác của gop_db còn pending — không chạy.

## Dựng môi trường
```bash
W=/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-hop-truc-tuyen
# LiveKit 1.13.11: lấy binary từ bottle brew (không cài): brew fetch livekit; tar -xzf "$(brew --cache livekit)" -C <thư mục tạm>/lk
# Config: chép HRM/.plans/agent-chat/chat/goi-thoai-video/livekit-local.yaml, sửa rtc.node_ip = $(ipconfig getifaddr en0)
nohup <lk>/livekit/1.13.11/bin/livekit-server --config <livekit-meeting.yaml> > lk.log 2>&1 &
# .env API thêm khối thử (cuối file):
#   APP_URL=http://127.0.0.1:8090  MEETING_ONLINE_MODE=all  MEETING_ONLINE_JOIN_BASE_URL=http://127.0.0.1:3090
#   LIVEKIT_URL=ws://127.0.0.1:7880  LIVEKIT_API_KEY=devkey  LIVEKIT_API_SECRET=devsecret_devsecret_devsecret_0001
# .env client: DEV_SERVER_PORT=3090, BASE_API_URL / IMAGE_BASE_URL = http://127.0.0.1:8090
(cd $W/hrm-api && nohup php -d error_reporting=0 -S 127.0.0.1:8090 -t public server.php > api.log 2>&1 &)
(cd $W/hrm-client && PATH="$HOME/.nvm/versions/node/v12.22.12/bin:$PATH" NODE_OPTIONS=--max-old-space-size=6000 nohup npx nuxt --port 3090 --hostname 127.0.0.1 > nuxt.log 2>&1 &)
```
- Webhook LiveKit local trỏ `http://127.0.0.1:8090/api/v1/assign/chat/calls/livekit-webhook` (phòng `mtg_*` tự chuyển sang luồng họp).
- Họp không cần queue worker / socket (chat họp đi qua data channel LiveKit).

## Test
- PHPUnit: `cd $W/hrm-api && vendor/bin/phpunit Modules/Assign/Tests/Feature/MeetingOnline` (76 test tại cuối GĐ1).
- E2E (ngoài git, `HRM/e2e/tests/assign/`): `meeting-online-phieu.spec.ts` (11), `meeting-online-room.spec.ts` (14). Chạy Node 20, `BASE_URL=http://127.0.0.1:3090`, JWT qua
  `php -d error_reporting=0 artisan tinker --execute='echo auth("api")->login(App\Models\TpEmployee::find(13));'`. Spec dùng `channel: 'chrome'` (máy chưa cài chromium của Playwright).
- Cuối GĐ3 (04/12, Task 26): PHPUnit `MeetingOnline` + `Feature/MeetingAi` + `Unit/MeetingAi`; e2e 3 spec `meeting-online-{phieu,room,guest}.spec.ts` chạy TỪNG spec một
  (script mẫu ở scratchpad `run.sh`: guest dùng `MO_API=.../api/v1`, 2 spec kia `.../api/v1/assign`; MO_TOKEN_A=NV 13, B=NV 24, OUT=NV 25, VIEWER=NV 34).
- Job nối ghi âm (`FinalizeMeetingRecording`) luôn vào hàng đợi `meeting_ai` (bảng jobs) dù `.env` local là `QUEUE_CONNECTION=sync`; local không có worker.
  Chạy tay: `QUEUE_CONNECTION=database php artisan queue:work meeting_ai --queue=meeting_ai --once` (đặt `QUEUE_CONNECTION=database` thì TranscribeMeetingAudio
  cũng vào hàng đợi; để `sync` thì chuyển chữ chạy ngay và lỗi `nice: …` vì máy không có Whisper ⇒ biên bản FAILED).
- `chat-goi-dien.spec.ts` (gọi 1–1) KHÔNG chạy được trên môi trường này: DB local thiếu migration chat `2026_12_02_000001` (cột `lock_self_leave`), chưa bật CHAT_CALL_MODE, không có socket :8897.

## Ghi âm (GĐ3, dựng 04/12/2026)
- Docker = `colima` (brew; `colima start --cpu 2 --memory 3 --disk 20`, tắt: `colima stop`). Thư mục mount phải nằm trong $HOME (không /private/tmp).
- LiveKit local thêm `redis: {address: 127.0.0.1:6379, db: 5}` (Redis brew của máy, db 5 riêng).
- Egress: `docker run -d --name hrm-egress --cap-add SYS_ADMIN --add-host host.docker.internal:host-gateway -e EGRESS_CONFIG_FILE=/cfg/egress.yaml -v ~/hrm-egress-local:/cfg livekit/egress`
  — `egress.yaml`: api_key/secret dev, `ws_url: ws://host.docker.internal:7880`, redis host.docker.internal:6379 db 5, `cpu_cost` hạ xuống 1 (máy ảo chỉ 2 CPU).
- S3 thử: `docker run -d --name hrm-s3 -p 127.0.0.1:9190:9090 -e COM_ADOBE_TESTING_S3MOCK_STORE_INITIAL_BUCKETS=hrm-rec adobe/s3mock` (ảnh minio/minio không còn
  tải được). PHP gọi `http://127.0.0.1:9190`, Egress gọi `http://host.docker.internal:9190`, path-style. Cổng 9000 đã bị php-fpm chiếm.
- Số đo: RoomComposite `audio_only` bản egress hiện tại chạy nguồn SDK (KHÔNG Chrome) — CPU TB 0.07 lõi / phòng.
- Bẫy: Mac hay đổi IP LAN (DHCP: .2.4 → .120.91 → .120.72 trong 04/12) ⇒ "Mất kết nối phòng họp" (màn chờ khách vẫn vào được vì chưa dùng LiveKit). Sửa: `node_ip` = `ipconfig getifaddr en0` rồi khởi động lại LiveKit theo PID cổng 7880.
- Bẫy đã gặp: webhook participant_joined của HRM mời người lạ ra ⇒ đá luôn máy ghi (identity `EG_…`, kind EGRESS) ⇒ ghi chết sau 2s.

## App TPE (GĐ4, 05/12/2026)
- Worktree `wt-hop-truc-tuyen/tpe-app` (nhánh `feature/hop-truc-tuyen`), chạy trong `app/`. Worktree mới: `pod install` (~10 phút). `make gen` trên develop đang hỏng ở `chat_room_page.dart` ⇒ route mới đã chèn tay vào `app_router.gr.dart`.
- iOS máy ảo: `fvm flutter run --debug -t lib/main.dart --flavor tpeLocal --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://127.0.0.1:8090/api/ -d <udid>`; app = `com.tanphat.app` (`com.tanphat.erp.hrm.app` là app KHÁC).
- Android máy ảo (AVD Pixel_API_35): `fvm flutter build apk --debug --flavor tpeLocal -t lib/main.dart --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://10.0.2.2:8090/api/` (~15 phút, cần ≥ 10 GB trống) ⇒ `adb install -r build/app/outputs/flutter-apk/app-tpelocal-debug.apk`.
  adb ở `~/Library/Android/sdk/platform-tools/` (không trong PATH). BẮT BUỘC `adb reverse tcp:7880 tcp:7880` (LIVEKIT_URL=ws://127.0.0.1:7880) — hay mất khi adb khởi động lại ⇒ "Không vào được phòng họp".
- Cấu hình LiveKit lưu bền: `livekit-local.yaml` (thư mục này).

## Tắt
`lsof -nP -iTCP:<cổng> -sTCP:LISTEN -t` ⇒ `kill <PID>` cho 8090, 3090, 7880; `docker rm -f hrm-egress hrm-s3`; trả `.env` từ `.env.bak_goc`.

## Việc deploy (khi xong GĐ1–GĐ4 và user yêu cầu merge — chưa làm)
- Migration: `Modules/Assign/Database/Migrations/2026_12_03_000001_create_meeting_online_tables.php` (3 bảng mới) — chạy lẻ `--path`, hrm_crm rồi prod TPE.
- `.env` hrm-api: `MEETING_ONLINE_MODE` (prod lần đầu `off`), `MEETING_ONLINE_PILOT_HOST_IDS`, `MEETING_ONLINE_JOIN_BASE_URL` (tên miền cổng client — BẮT BUỘC: rỗng ⇒ tính năng coi như chưa cấu hình, công tắc ẩn, không lấy APP_URL). LiveKit dùng lại `LIVEKIT_*`.
- `route:cache` (thêm route mới), `config:cache` nếu cổng dùng cache.
- Client: build lại (không thêm gói npm mới).
- GĐ3 ghi âm: migration `meeting_online_recordings` (Task 23) chạy lẻ `--path`; `.env` `MEETING_ONLINE_RECORDING=true` + khối `MEETING_ONLINE_REC_S3_*`
  (bucket riêng / prefix `meeting-online-rec/<env>/`, KHÔNG public); máy chủ LiveKit cần Egress (docker livekit/egress dùng chung Redis với LiveKit) + webhook
  nhận `egress_*`; ffmpeg trên VPS HRM (`recording.ffmpeg`); worker `meeting_ai` phải chạy (nối file + chuyển chữ).
- LiveKit: thêm webhook hrm_crm nếu tester dùng chung máy (khởi động lại LiveKit — hỏi giờ).
