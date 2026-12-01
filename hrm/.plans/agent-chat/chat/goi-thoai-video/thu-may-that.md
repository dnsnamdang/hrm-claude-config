# Thử gọi thoại/video trên máy thật (iPhone + Android) — GĐ3 (app đang mở)

> 26/11/2026. Chạy toàn bộ ở mạng LAN văn phòng: máy Mac làm máy chủ (API + socket + LiveKit), 2 điện thoại cùng Wi-Fi với Mac.
> Chưa cần LiveKit trên máy chủ CMC. Khi LiveKit prod xong sẽ thử lại lượt 2 qua 4G (xem cuối file).

## A. Người dùng chuẩn bị (chỉ làm 1 lần)
1. Mac và 2 điện thoại vào **cùng 1 Wi-Fi** (không dùng mạng khách bị cô lập máy).
2. **Android**: Cài đặt → Thông tin điện thoại → bấm 7 lần "Số hiệu bản tạo" ⇒ Tuỳ chọn nhà phát triển → bật **Gỡ lỗi USB**. Cắm cáp vào Mac → bấm "Cho phép" trên máy.
3. **iPhone**: cắm cáp → "Tin cậy máy tính này". Cài đặt → Quyền riêng tư & Bảo mật → **Chế độ nhà phát triển** = Bật (máy khởi động lại).
   Lần đầu cài app: mở `app/ios/Runner.xcworkspace` bằng Xcode → Runner → Signing & Capabilities → chọn Team (tài khoản Apple công ty) cho cấu hình `tpeLocal`. Sau khi cài: Cài đặt → Cài đặt chung → VPN & Quản lý thiết bị → tin cậy nhà phát triển.
4. 2 tài khoản HRM khác nhau để đăng nhập trên 2 máy (vd NV 13 và NV 24 như lúc thử máy ảo) — đã có hội thoại 1–1 với nhau.

## B. Claude dựng (trên Mac)
- LiveKit local: `livekit-local.yaml` đổi `bind_addresses: ["0.0.0.0"]`, `rtc.node_ip` = IP Wi-Fi của Mac (`ipconfig getifaddr en0`).
- API :8090 chạy `php -S 0.0.0.0:8090`, `.env.goi-dien-test` `LIVEKIT_URL=ws://<IP Mac>:7880` (cho điện thoại tới được).
- Socket: app `tpeLocal` tự nối `http://<IP Mac>:8895` — tiến trình socket :8895 đang chạy (*:8895, chung Redis) ⇒ dùng được.
- Cài app lên máy (cắm cáp):
  - Android: `fvm flutter run -d <id android> --release --flavor tpeLocal -t lib/main.dart --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://<IP Mac>:8090/api/`
  - iPhone: cùng lệnh với `-d <id iphone>` (bản `--release` để rút cáp vẫn mở được app).
- Tường lửa macOS (nếu bật) phải cho phép php / node / livekit-server nhận kết nối.

## C. Kịch bản thử (đánh dấu Đạt / Lỗi + ảnh chụp nếu lỗi)
| # | Thao tác | Kết quả mong đợi |
|---|---|---|
| 1 | iPhone gọi **thoại** Android (nút ☎ ở phòng 1–1) | Bấm là hiện "Đang kết nối…", có tút chờ; Android đổ chuông + rung, màn toàn màn hình |
| 2 | Android bấm Nghe | ~1s sau thông tiếng 2 chiều; đồng hồ chạy 2 máy |
| 3 | iPhone áp tai vào máy (loa ngoài TẮT) | **Màn hình tắt**, bỏ tai ra sáng lại (cảm biến áp tai) |
| 4 | Bật Loa ngoài rồi áp tai | Màn **không** tắt; tiếng ra loa ngoài |
| 5 | Thu nhỏ (⌄), sang phân hệ khác, mở lại viên nổi | Vẫn nói được, đồng hồ chạy tiếp |
| 6 | Bấm "Bật video" giữa cuộc | Xin quyền camera lần đầu; bên kia thấy hình; đổi camera trước/sau |
| 7 | Android gọi **video** iPhone, iPhone bấm "Nghe thoại" | Vào cuộc thoại, camera iPhone tắt |
| 8 | Android áp tai khi gọi thoại | Màn tắt; cúp máy lúc còn áp tai ⇒ màn chỉ sáng khi rời tai |
| 9 | Android: nút Back / vuốt Back khi đang toàn màn | Thu nhỏ, **không** thoát cuộc gọi, không treo app |
| 10 | Từ chối / để đổ chuông hết 45s | Bên gọi: "Đã từ chối" / "Không trả lời"; tab Cuộc gọi đúng giờ, tên đỏ khi nhỡ |
| 11 | Tắt Wi-Fi 1 máy 10 giây giữa cuộc rồi bật lại | Chip "Đang kết nối lại…", sau đó tiếp tục; quá 30s thì tự kết thúc |
| 12 | iPhone: gạt nút im lặng lúc có cuộc gọi đến | Ghi nhận chuông có kêu không (để quyết GĐ4) |
| 13 | Đeo tai nghe có dây / Bluetooth giữa cuộc | Tiếng chuyển sang tai nghe |
| 14 | Kéo app xuống nền / khoá máy giữa cuộc | **Dự kiến mất tiếng** (GĐ4 mới làm chạy nền) — chỉ ghi nhận |

## D. Lượt 2 — qua Internet (sau khi LiveKit prod chạy)
Cần bản hrm-api có code gọi điện đang chạy ở nơi điện thoại tới được (chưa deploy prod) ⇒ sẽ lên kế hoạch riêng (deploy dev/tester hoặc pilot prod) khi LiveKit xong. Kiểm thêm: 4G ↔ Wi-Fi, TURN (mạng chặn UDP).

## E. Kết quả lượt 1 (26/11, web NV 24 ↔ iPhone 14 Pro Max NV 13, Wi-Fi nhà, Mac 192.168.2.4)
- Đạt: 1, 2, 3 (áp tai tắt màn), 4 (Loa ngoài ép ra loa khi đeo tai nghe — sau sửa `force: on`), 6 (bật video, đổi camera).
- Chưa được (đúng dự kiến, thuộc GĐ4):
  - App không mở trên màn hình / khoá máy ⇒ không có chuông + màn cuộc gọi đến.
  - Đang gọi mà sang màn hình chính / app khác ⇒ mất tiếng, không có viên nổi để quay lại.
- Đổi mạng ⇒ phải sửa `node_ip` (livekit-local.yaml) + `LIVEKIT_URL` (.env hrm-api) + build lại app với `APP_API_BASE_URL` mới.
- Android: chưa thử lượt này.

## F. GĐ4 trên iPhone (Task 35) — hướng dẫn 26/11
Vai: iPhone 14 Pro Max = NV 13 (app tpeLocal, cắm cáp) · Chrome thật trên Mac = NV 24 (http://127.0.0.1:3090). Mac 192.168.2.4, cùng Wi-Fi.
Claude dựng: API `php -S 0.0.0.0:8090` (đang 127.0.0.1 — phải đổi), socket cổng **8895** (app tpeLocal máy thật nối :8895, socket đang ở 8897), LiveKit 7880 (node_ip 192.168.2.4), worker chat-push, Nuxt :3090.
Cài app: `fvm flutter run -d 00008120-000610C41E63C01E --release --flavor tpeLocal -t lib/main.dart --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://192.168.2.4:8090/api/` (tpeLocal ⇒ apns_env sandbox).
Khoá APNs (cho nhóm B): developer.apple.com → Certificates, IDs & Profiles → Keys → + → bật "Apple Push Notifications service (APNs)" → tải AuthKey_<KEYID>.p8 (chỉ tải được 1 lần) ⇒ đặt `wt-goi-dien/hrm-api/storage/app/apns/AuthKey.p8`, `.env`: APNS_KEY_ID=<KEYID>, APNS_TEAM_ID=54UWG4H5CH, APNS_KEY_PATH=storage/app/apns/AuthKey.p8. KHÔNG commit .p8.
Lưu ý: job đổ chuông còn bắn FCM tới topic `topics_development_<info_id>` của người nhận (chỉ máy cài bản dev của NV đó).

### Nhóm A — app đang mở / chạy nền (không cần khoá APNs)
| # | Thao tác | Mong đợi | KQ |
|---|---|---|---|
| A1 | iPhone mở app, ở màn bất kỳ; web gọi thoại | Băng CallKit trên đầu màn (không phải màn app ②); Nghe ⇒ 2 chiều | |
| A2 | iPhone gọi thoại web | Màn gọi đi; có trong CallKit (Dynamic Island xanh khi vuốt về Home); web nghe ⇒ thông tiếng | |
| A3 | Đang gọi, vuốt về màn chính | Tiếng còn; Dynamic Island / viên xanh; chạm ⇒ quay lại cuộc | |
| A4 | Tắt mic trong app ↔ trên màn CallKit | 2 bên đồng bộ, không nhảy qua lại | |
| A5 | Kết thúc từ Dynamic Island / màn CallKit | Cả 2 bên kết thúc | |
| A6 | Gọi video, iPhone vuốt về Home | Web thấy chip "Camera tạm dừng"; quay lại ⇒ camera tự bật đúng camera cũ, chip mất | |
| A7 | A6 nhưng trước đó tự tắt camera | Quay lại KHÔNG tự bật camera | |
| A8 | Đang gọi, tắt Wi-Fi iPhone ~10s rồi bật ⇒ Vào lại ⇒ Kết thúc từ Dynamic Island | Cúp được (lỗi I2 đã sửa) | |
| A9 | Logo TPE trên màn gọi đi / đang gọi thoại | Có logo, không chồng tên / nút | |

### Nhóm B — app tắt / khoá máy (CẦN khoá APNs)
| # | Thao tác | Mong đợi | KQ |
|---|---|---|---|
| B1 | iPhone khoá màn hình; web gọi thoại | Màn CallKit toàn màn, đổ chuông; vuốt nghe ⇒ 2 chiều | |
| B2 | Vuốt tắt app (kill) rồi web gọi | Vẫn đổ chuông CallKit | |
| B3 | B2, bấm Từ chối | Web báo "đã từ chối" NGAY (không chờ 45s) — lỗi I1 | |
| B4 | B1, web huỷ trước khi iPhone nghe | Màn CallKit tự tắt | |
| B5 | Đổ chuông iPhone, nghe trên web cùng tài khoản NV 13 ở tab khác | iPhone tắt chuông | |
| B6 | Đang gọi từ màn khoá, bấm nút "TPE"/mở app trên CallKit | Mở app vào đúng cuộc | |
| B7 | Gọi video lúc iPhone khoá máy, nghe | Vào cuộc; mở khoá ⇒ bật được camera | |

### F — nhật ký 26–27/11
- LiveKit local trên Mac + iPhone qua Wi-Fi nhà: chập chờn (ICE writable 1↔0, DTLS retransmission, RR_PUBLISHER_FAILED; có cuộc 10s không nhận gói nào từ iPhone). Đã loại: WARP (vốn tắt), AWDL (tắt vẫn lỗi), tường lửa Mac (tắt). 1716/1719 video/1720/1722/1724 vào được.
- 27/11 user chọn 1: hrm-api local `.env` trỏ LiveKit prod `wss://call.eteksofts.com` (khoá đọc từ VM .104 qua etek_root → erp_tpe; bản .env cũ: scratchpad phiên 830a86a4 `env-truoc-lk-prod.bak`). Webhook prod LiveKit gửi về hrm.eteksofts.com ⇒ local không nhận webhook (chốt cuộc chỉ qua API hangup/job).
- AWDL Mac đang TẮT (user chạy sudo) — nhớ `sudo ifconfig awdl0 up`.
- 27/11 00:09–00:11 qua LiveKit prod: user báo mọi cuộc thành công (cả video). DB 1728–1731 (4 cuộc thoại, hangup bình thường, 5–54s). ⇒ chập chờn trước đó là mạng LAN Mac↔iPhone, không phải code. Tiếp: nhóm A2–A9, nhóm B chờ khoá APNs.
- 27/11 nhóm A (A1–A9) qua LiveKit prod: user báo "test đều thành công". Còn nhóm B (cần khoá APNs .p8 + Key ID) + Android (OPPO) + web Ⓦ1–Ⓦ3 trên Chrome thật.
- 27/11 web Chrome thật (NV 24, macOS kiểu thông báo "Ổn định" = Cảnh báo cũ): Ⓦ1 (thông báo có Nghe/Từ chối, huỷ ⇒ tự đóng), Ⓦ2 (tiêu đề tab nhấp nháy), Ⓦ3 (logo cổng) — user báo ĐẠT.

## 27/11 trưa — sửa iOS gọi đến khi app tắt + máy khoá (prod)
- Lỗi 1: CallKit hiện 2–3s rồi tắt / bấm Nghe báo nhỡ. Nhật ký iPhone: UIKit "could not restore state when launched in background while locked … terminating app". Sửa AppDelegate: 3 hàm should…ApplicationState trả false.
- Lỗi 2: bấm Nghe bị ngắt (bên nhận rời phòng ~50ms sau khi nối, không phát mic). Log app: `AudioSessionException -4100`; nhật ký iPhone: CallKit bật phiên bị từ chối "insufficient privileges … Cannot start playing" vì phiên đang soloAmbient. Sửa AppDelegate.onAccept: playAndRecord + voiceChat trước fulfill. Nhiều khả năng cũng là nguyên nhân các cuộc #34/#36/#54/#57 sáng 27/11 — theo dõi sau phát hành.
- Kiểm trên iPhone 14 Pro Max (bản tpeProd ký Development + CALL_APNS_SANDBOX): #98, #99 app tắt hẳn + khoá máy ⇒ đổ chuông, nghe, 2 chiều có tiếng.
- App: develop 522c66a (commit defd79b). Cần build bản phát hành mới (bản store 2.4.0(117) còn lỗi).
- API: log mỗi lần gửi APNs (`APNs VoIP: OK …` / `token hỏng … đã xoá`) — gop_db 5dbd2e14f, ĐÃ DEPLOY PROD TPE 27/11 (không migration).
- 27/11 chiều: iOS bản store build từ 522c66a — user test prod OK. Android nộp CH Play, chờ duyệt ⇒ duyệt xong thử app tắt hẳn + khoá máy trên máy Android thật (OPPO).
- 27/11 tối — tiếng nhỏ (chưa rõ nguyên nhân): #149 Samsung S25U nghe iPhone nhỏ, log server sạch. Thử lần sau: (1) Samsung tăng âm lượng (2) Samsung tắt/bật Loa hoặc áp tai (3) iPhone tắt/bật mic; ghi có tai nghe BT không, hai người có ngồi gần nhau không.

## 27/11 tối — iOS: bấm Nghe bị ngắt / màn gọi kẹt (2 CXProvider)
- Triệu chứng: #142, #143 bấm Nghe ⇒ cuộc bị huỷ (app không gửi accept); #170 bên kia cúp nhưng màn gọi iOS vẫn đếm giờ.
- Nguyên nhân (nhật ký iPhone + log plugin tạm): AppDelegate `EndedCallReporter` tạo CXProvider thứ hai để báo-rồi-kết-thúc push `call.ended`; từ đó mọi action CallKit của app đi vào provider này (Nghe fail, kết thúc bị từ chối) tới khi app bị tắt.
- Sửa: plugin chép vào `app/packages/flutter_callkit_incoming` (README_TPE.md) — `reportEndedIncoming` dùng chung provider; endCall/connectedCall ưu tiên UUID truyền vào. AppDelegate bỏ provider thứ hai.
- Thử máy thật (iPhone 13 bản Development, bên kia 1349): huỷ → gọi lại → Nghe OK; bên kia cúp ⇒ màn gọi đóng; gọi đi/từ chối OK. Bước "13 cúp, 1349 kẹt" fail do máy 1349 còn bản store 118 (có lỗi) — đúng kỳ vọng.
- Commit 85386b8 (feature/chat-goi-dien, chưa merge develop/push). Android: build OK (không đổi code Android), chưa thử chạy.
- 27/11 ~20:45: thử 2 iPhone (iPhone 14 + iPhone 11 iOS 17.1.2) đủ 19 ca kịch bản (huỷ→gọi lại, cúp 2 chiều, nền/tắt app/khoá máy, máy bận, mất wifi, nút đỏ iOS): ĐẠT hết.

## 28/11/2026 — gọi đi tiếng nhỏ, mất tút chờ; phát hành 2.4.0 (120)

- **Gọi đi tiếng nhỏ / mất tiếng / nhảy Bluetooth** (iPhone 14 → iPhone 11, lỗi có trong bản store 118): plugin "trả lời" cả cuộc gọi đi lúc nối máy (connectedCall ⇒ CXAnswerCallAction) ⇒ onAccept đặt lại category giữa cuộc. Sửa `86c6031`: onAccept chỉ cho cuộc ĐẾN và khi phiên WebRTC chưa chạy.
- **Gọi đi không có tút chờ** (chỉ nghe 1 tiếng "tút" đầu rồi im): đo bằng log tạm trên 2 iPhone. audioplayers (AVPlayer) đứng hẳn khi CallKit kích hoạt phiên lúc đang phát (iPhone 14), im hẳn trong phiên CallKit (iPhone 11); iOS không báo ngắt. AVAudioPlayer gốc phát đều. Sửa `0fecd05`: iOS phát tút chờ qua kênh `tpe/call_ringback` (AppDelegate), chờ CallKit kích hoạt phiên rồi mới phát (tối đa 1,5s); kênh lỗi ⇒ quay về audioplayers. Thử đạt 2 iPhone: tút lặp đều, nghe máy tắt tút + có tiếng, cuộc đến đổ chuông.
- **Android tút chờ**: Samsung A70 (Android 9) bản thử `0fecd05` gọi đi 3/3 nghe tút; code Android giống bản 118 ⇒ lần trước không nghe chưa rõ nguyên nhân (đã loại âm lượng: mọi stream không tắt, DTMF 15/15).
- **Phát hành**: dev build 2.4.0 (120) iOS + Android từ `tpe` `ec09f93` (đủ `85386b8`, `86c6031`, `0fecd05`).
- Còn thử: Android NHẬN cuộc trên bản mới (mở app / tắt app + khoá máy), OPPO tắt app, Samsung nghe iPhone nhỏ.
