# Chạy thử gọi điện ở local (web e2e) — cách dựng lại môi trường

> Dùng lại khi làm tiếp sau khi clear context. Cổng đã được user cho phép (25/11): :3090 Nuxt, :8090 API, :8897 socket, LiveKit 7880–7882,
> 1 worker queue. Xong việc tắt theo PID (không kill theo tên tiến trình) và trả `.env` API về bản gốc.

## Worktree / nhánh (đều CHƯA commit — web/api đã `git add` để đánh dấu mốc)
| Repo | Worktree | Nhánh | Gốc |
|---|---|---|---|
| hrm-api | `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-api` | `gop_db-chat-goi-dien` | origin/gop_db ce975a34f |
| hrm-client | `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-client` | `gop_db-chat-goi-dien` | origin/gop_db fbeada980 |
| TPE_APP | `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-tpe-app-goi-dien` | `feature/chat-goi-dien` | origin/develop 3b9d77f (thay đổi CHƯA add) |
- hrm-api worktree: `vendor/` là bản sao `cp -c` (không symlink), `server_node/node_modules` chép từ wt-nhom-trao-doi.
- hrm-client worktree: `node_modules` bản sao `cp -c`; `livekit-client@2.23.0` cài bằng npm 6 (Node 12) để giữ package-lock v1.
- `.env` client worktree: DEV_SERVER_PORT=3090, BASE_API_URL/IMAGE_BASE_URL=http://127.0.0.1:8090, SOCKET_URL=http://127.0.0.1:8897.
- `.env` api worktree: đang là bản gốc; bản thử ở `.env.goi-dien-test` (QUEUE_CONNECTION=database, APP_URL :8090, CHAT_CALL_MODE=all,
  LIVEKIT_URL=ws://127.0.0.1:7880, LIVEKIT_API_KEY=devkey, LIVEKIT_API_SECRET=devsecret_devsecret_devsecret_0001). Bản gốc sao lưu
  `.env.bak_truoc_goi_dien`.
- DB local `db_gop_6_11`: đã chạy `2026_11_30_000001_create_chat_call_tables` (+5 migration pending của gop_db user cho chạy 25/11).

## Dựng môi trường
```bash
A=/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-api; C=/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-client
# LiveKit 1.13.11 macOS: lấy binary từ bottle brew (không cài): tar -xzf "$(brew --cache livekit)" -C <thư mục tạm>/lk; chép file livekit-server ra
# LƯU Ý: sửa rtc.node_ip trong livekit-local.yaml = `ipconfig getifaddr en0` trước khi chạy (UDP chỉ nghe IP LAN)
nohup <đường dẫn>/livekit-server --config <HRM>/.plans/agent-chat/chat/goi-thoai-video/livekit-local.yaml > lk.log 2>&1 &
cp $A/.env.goi-dien-test $A/.env
(cd $A && nohup php -d error_reporting=0 -S 127.0.0.1:8090 -t public server.php > api.log 2>&1 &)
(cd $A && SOCKET_PORT=8897 nohup node server_node/server.js > socket.log 2>&1 &)
(cd $A && nohup php -d error_reporting=0 artisan queue:work database --queue=hrm,default,chat-push --sleep=1 --tries=1 > worker.log 2>&1 &)
(cd $C && PATH="$HOME/.nvm/versions/node/v12.22.12/bin:$PATH" NODE_OPTIONS=--max-old-space-size=6000 nohup npx nuxt --port 3090 --hostname 127.0.0.1 > nuxt.log 2>&1 &)
# Nuxt dev biên dịch lần đầu ~5–10 phút: chờ curl http://127.0.0.1:3090/login trả 200
```
- QUEUE phải là `database` + worker: `sync` bỏ qua delay ⇒ cuộc gọi bị chốt missed ngay.

## E2E
```bash
cd /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-api
php -d error_reporting=0 artisan tinker --execute='echo auth("api")->login(App\Models\Employee::find(13));'   # lặp cho 24, 25 (kiểm namespace model nếu lỗi)
cd /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/e2e
PATH="$HOME/.nvm/versions/node/v20.20.1/bin:$PATH" API_BASE=http://127.0.0.1:8090 API_REPO=/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-api BASE_URL=http://127.0.0.1:3090 CHAT_API=http://127.0.0.1:8090/api/v1/assign \
  CHAT_TOKEN_A=<13> CHAT_TOKEN_B=<24> CHAT_B_ID=24 CHAT_TOKEN_C=<25> CHAT_C_ID=25 npx playwright test tests/assign/chat-goi-dien.spec.ts
```
- Kết quả cuối (26/11): `8 passed (6.9m)` G1–G11. Spec tự dọn chat_calls. Headless Chromium trên máy này treo getUserMedia ⇒ spec stub bằng
  canvas + oscillator.

## Tắt
PID theo cổng (`lsof -nP -iTCP:<cổng> -sTCP:LISTEN -t`) rồi `kill <PID>`; worker: `pgrep -f "queue:work database --queue=hrm,default,chat-push"`
rồi kill PID; cuối cùng `cp $A/.env.bak_truoc_goi_dien $A/.env`.

## App (TPE_APP)
- Luôn `fvm flutter …` (3.41.7) trong `app/`. Android: `fvm flutter build apk --flavor tpeDev --debug -t lib/main.dart --dart-define=FLAVOR=tpeDev`.
- iOS máy ảo: `fvm flutter run -d D0C0E274-8590-4D39-9196-CD5D535338DD --debug --flavor tpeDev -t lib/main.dart --dart-define=FLAVOR=tpeDev`
  (`flutter build ios --simulator` lỗi kiến trúc x86_64 của máy, không do code). Máy ảo đang đăng nhập sẵn DNS Admin.
