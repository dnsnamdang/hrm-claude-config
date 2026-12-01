# GĐ0 — Kết quả spike (25/11/2026)

> Đồ bỏ, không merge. Làm trong scratchpad: bản sao hrm-client (`cp -c`) + worktree TPE_APP nhánh `spike/goi-dien`.
> Không đụng nhánh thật, không commit, không migration / DB.

## Kết quả
| Hạng mục | Kết quả | Ghi chú |
|---|---|---|
| Web: `livekit-client` trong Nuxt 2 / webpack 4 | **ĐẠT** | Bản **2.23.0** (16/10/2026). `import { Room } from 'livekit-client'` build qua, không cần `build.transpile`. Bản UMD không có cú pháp mới — đường lui nếu sau này vướng. Build bằng node 12 (máy không có node 14; VPS build node 14 — vẫn phải để ý khi deploy). |
| Web: gọi thật 2 trình duyệt qua LiveKit | **ĐẠT** | `livekit-server` 1.13.11 `--dev` local; 2 trình duyệt cùng phòng, mỗi bên nhận hình 320×240 đang phát + tiếng của bên kia. Token **tự ký HS256** đúng cách BE sẽ làm (`scripts/token.js`) ⇒ LiveKit chấp nhận. |
| Web: camera / mic giả trong Playwright headless | **KHÔNG CHẠY TRÊN MÁY NÀY** | `getUserMedia` treo (kể cả trang trống ngoài app, cả headless cũ / mới) dù thấy thiết bị giả ⇒ lỗi môi trường macOS, không phải code. Thay bằng phát canvas + oscillator qua `publishTrack` ⇒ chạy. **Ảnh hưởng GĐ2**: e2e phải phát track tự tạo, hoặc chạy có giao diện. |
| App: phụ thuộc Flutter (FVM 3.41.7) | **ĐẠT, PHẢI NÂNG 3 GÓI** | `livekit_client` mới cần: `device_info_plus` 9.1.2 → **^12.3.0** (1 chỗ dùng: `app_utils.dart`), `connectivity_plus` 6.1.4 → **^7.0.0** (1 chỗ: `connectivity_interceptor.dart`), và `pointycastle` 4 (qua `dart_jsonwebtoken`) xung đột với `encrypted_shared_preferences 2.0.0 → encrypt 5 → pointycastle 3` ⇒ thêm `dependency_overrides: pointycastle: ^4.0.0`. Đã thử: AES của `encrypt 5.0.3` trên pointycastle 3.9.1 và 4.0.0 ra **cùng bản mã**, bản 4 giải mã được bản 3 ⇒ token đăng nhập đang lưu không mất. Không nâng thì chỉ dùng được `livekit_client 2.3.1` (cũ ~2 năm). Kết quả: `livekit_client 2.13.2`, `flutter_webrtc 1.6.3`, `flutter_callkit_incoming 3.1.6`. `dart analyze` 2 file bị ảnh hưởng: sạch. |
| App: build Android debug (tpeDev) | **ĐẠT** | `app-tpedev-debug.apk` build qua (~3,5 phút). |
| App: build iOS + gọi thử trên máy ảo | **ĐẠT (1 chiều)** | Lần 1 `pod install` hết ổ đĩa; user dọn worktree đã merge ⇒ build lại được (iPhone 18 Pro, iOS 27). App nối phòng, **nhận hình + tiếng từ web** (`TrackSubscribed VIDEO/AUDIO from 14`). Chiều app → web chưa thử: kẹt hộp thoại xin quyền mic (`simctl privacy grant` không ăn trên iOS 27, mobile MCP không khởi động WebDriverAgent) ⇒ thử trên iPhone thật ở GĐ3/4. |
| BE: APNs HTTP/2 từ PHP | **ĐẠT** | Local PHP 7.4 / 8.1 curl có HTTP/2. **VPS prod** PHP 8.1.34, curl 7.81 có HTTP/2, `curl --http2 https://api.push.apple.com` ⇒ `HTTP/2 405` (kết nối được) ⇒ BE gửi VoIP push trực tiếp, không cần tiến trình phụ. |

## Phát hiện thêm
- **Chuỗi xin quyền mic của app sai**: `NSMicrophoneUsageDescription` = "Used to capture audio for image picker plugin" (tiếng Anh, sai mục đích). Khi thêm gọi điện phải đổi sang tiếng Việt đúng mục đích (vd "Dùng micrô cho cuộc gọi thoại / video trong Chat") — Apple có thể từ chối bản build nếu mô tả không khớp. Kiểm luôn `NSCameraUsageDescription`.

## Ảnh hưởng tới plan
- GĐ3/GĐ4 app: thêm task **nâng `device_info_plus` / `connectivity_plus` + override `pointycastle`** và thử lại đăng nhập (giữ phiên cũ) trước khi thêm gói gọi. Đụng toàn app ⇒ hỏi riêng.
- GĐ2 web e2e: track tự tạo thay camera giả.
- Pin phiên bản: web `livekit-client 2.23.0`, server `livekit 1.13.11`, app `livekit_client 2.13.2` + `flutter_callkit_incoming 3.1.6`.

## Còn lại của GĐ0
- Hạ tầng prod (Task 0.2) — chờ người phụ trách máy chủ.

## Đã dọn
LiveKit local, server tĩnh :3099, máy ảo đã tắt; xoá worktree + nhánh `spike/goi-dien`, bản sao hrm-client. Lưu lại: `spike-pubspec.diff` (đổi pubspec), `spike-main_spike.dart.txt`, `spike-token.js.txt` (ký token HS256).
