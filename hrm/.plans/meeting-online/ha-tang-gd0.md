# GĐ0 — Hạ tầng họp trực tuyến: số đo

## 1. Hiện trạng (Task 0.1 — 03/12/2026 ~11:29, chỉ đọc, qua `etek_root@124.158.4.24` → `erp_tpe@192.168.122.104`)

### Máy ảo LiveKit `tanphat_hrm-base` (.104, hostname `hrm-erp-test`)
| Mục | Số đo |
|---|---|
| CPU | 4 vCPU — Intel Xeon Silver 4310 @ 2.10GHz |
| RAM | **3.8 GB** (virsh: Max memory 4 GiB) — tài liệu đợt 1–1 ghi 8 GB là SAI; đang dùng 679 MB, available 2.9 GB |
| Ổ | 146 GB, dùng 22 GB (16%) |
| Tải | load 0.01 (gần như rảnh); livekit-server 84 MB RAM |
| LiveKit | `livekit-server` **1.13.11**, systemd `livekit` (user `livekit`), config `/etc/livekit/livekit.yaml` |
| Dịch vụ khác trên VM | mysql, php7.4-fpm, nginx (80/443/8081), redis (chỉ ::1:6379), supervisor `tpe-worker.conf` — bản thử HRM cũ 2024, giữ nguyên |
| Công cụ | chưa có docker, vnstat/ifstat, `lk` |

`livekit.yaml` (khoá đã ẩn): port 7880 chỉ 127.0.0.1 (nginx proxy wss); rtc tcp 7881 / udp 7882, `node_ip` 124.158.4.23; TURN bật
(`turn.eteksofts.com`, TLS 5349, UDP 3478, relay 50000–60000); webhook **1 địa chỉ** `https://hrm.eteksofts.com/api/v1/assign/chat/calls/livekit-webhook`;
room empty/departure timeout 30s. **Chưa có mục `redis`** ⇒ Egress (ghi âm) cần thêm Redis vào LiveKit + khởi động lại.

### Máy chủ gốc `etekserver` (KVM, chung cho 12 máy ảo)
| Mục | Số đo |
|---|---|
| CPU | 24 luồng; load avg ~11.3 (≈ 40% dùng: 33.6 us + 5.7 sy) |
| RAM | 93 GB vật lý; **12 máy ảo được cấp tổng 142 GB** (cấp vượt ~1,5 lần); free 0.6 GB, **swap 31.8/32 GB đã dùng** |
| vCPU cấp | tổng 72 vCPU / 24 luồng (cấp vượt 3 lần) |
| Card mạng | ens1f0 **1 Gbps**; mẫu 10 giây lúc 11:29: vào ~1.5 Mbps, ra ~5.4 Mbps (1 mẫu, chưa phải giờ cao điểm) |
| Băng thông cam kết CMC | chưa biết |

Phân bổ máy ảo (vCPU / RAM): tanphat_erp 8/16G · tanphat_erp_db 8/16G · tanphat_hrm_db 8/16G · tanphat_hrm-base 4/4G (LiveKit) ·
tanphat_hrm-duclocson 6/6G · zitec_erp 4/4G · zitec_hrm 4/4G · VPS_DEV 4/4G · admin-hrm 4/4G · minh_os 2/8G · dev_hrm_new 8/20G · tanphat_hrm-app 12/24G.

### Nhận xét
- Máy ảo LiveKit rảnh, nhưng **máy chủ gốc đã cấp vượt RAM và gần hết swap** ⇒ nâng .104 lên 8 vCPU / 16 GB trên chính máy này là rủi ro cho
  cả ERP/HRM prod (DB prod `tanphat_hrm_db`, `tanphat_erp_db` cùng máy). Thử tải mạnh (Task 0.2) cũng ăn CPU chung của máy này.
- Đường mạng 1 Gbps đủ về lý thuyết cho ~200 Mbps họp; cần hỏi CMC băng thông cam kết thật.
- Egress cần Redis + docker (hoặc bản cài thẳng) và khởi động lại LiveKit.

### Đo lại 05/12/2026 22:36 (chỉ đọc)
- etekserver: load 8.6 / 24 luồng (CPU ~19% dùng, đêm); RAM 93 GB: dùng 64, available 28; **swap 31.6/32 GB vẫn đầy**; 12 VM chạy (như 03/12); mạng ens1f0 < 1 Mbps (đêm); IP .23 vẫn gắn trên ens1f0.
- VM .104: up 15 ngày, load 0.00, 4 vCPU, RAM 3.9 GB (available 2.9 GB), ổ 22/146 GB; livekit active 1.13.11, RSS 84 MB, chạy liền 9 ngày; chưa docker; livekit.yaml chưa có `redis`; webhook 1 địa chỉ prod hrm.eteksofts.com; 24h qua 81 lượt "participant active" (gọi 1–1), 0 cảnh báo CPU cao.
- Kết luận: như 03/12 — VM rảnh, máy chủ gốc hết swap.
- Trang quản lý máy ảo hiện .104 "Memory 433MB": libvirt/QEMU `balloon actual=433` MiB (currentMemory live 443768 KiB; cấu hình lưu 4 GiB). Trong VM: MemTotal 4 GB, MemAvailable 3 GB, `/proc/vmstat balloon_inflate 0` (không co bộ nhớ lần nào từ lúc boot 20/11), driver virtio_balloon có gắn (virtio3), stats chỉ cập nhật 1 lần lúc boot. ⇒ 433 là số cũ, VM vẫn dùng đủ 4 GB. Nguyên nhân số cũ: chưa kiểm xong.
- 05/12 22:50 (user cho phép): `virsh setmem tanphat_hrm-base 4194304 --live` trên etekserver ⇒ RC 0, đích balloon = 4 GiB (hết rủi ro bị ép xuống 433 MiB); số `actual` vẫn 433 vì guest không báo lại. LiveKit vẫn active. Muốn UI hiện đúng: tắt/bật lại máy ảo (rớt gọi 1–1 ~1 phút) — chưa làm.

## 2. Thử tải (Task 0.2) — ĐÃ ĐO 06/12/2026 00:05–00:15 (user cho phép)
Cách: `livekit/livekit-cli load-test` chạy NGAY TRÊN VM .104 (8 vCPU/8 GB sau nâng), mỗi phòng 5 publisher video+audio + 5 subscriber, 90s/mức; đo riêng CPU tiến trình livekit-server. Script `/tmp/load-test.sh` trên .104.
| Mức | Kết nối | LiveKit CPU | Bộ tạo tải CPU | lo (Mbps) | load VM | RAM VM | Mất gói (phòng 1) |
|---|---|---|---|---|---|---|---|
| 2 phòng | 20 | 0.45 lõi | 0.8 | 44 | 0.9 | 1.1 GB | 0% |
| 4 phòng | 40 | 0.70 lõi | 1.3 | 94 | 3.0 | 1.6 GB | 0.002% |
| 8 phòng | 80 | 1.07 lõi | 2.4 | 266 | 6.4 | 2.4 GB | 0% |
| 15 phòng | 150 | 1.30 lõi | 3.1 | 337 | 10.0 | 4.1 GB | 2.0% (bitrate 14→9 Mbps) |
- Kết luận: SFU rất nhẹ — 15 cuộc × 5 người video chỉ ~1.3 lõi. Mất gói 2% ở mức 15 là do BỘ TẠO TẢI chạy chung VM (load 10 > 8 vCPU), không phải giới hạn LiveKit. 8 vCPU dư cho cao điểm dự kiến; RAM 8 GB đủ (LiveKit thật ≈ dưới 1 GB, phần còn lại là bộ tạo tải).
- Máy chủ gốc: load tối đa 10.6/24; hrm_db không ảnh hưởng.
- **Phát hiện**: mỗi vào/ra/bật track sinh webhook về HRM prod — 1.218 webhook trong ~10' (đều 200), hrm-app vọt **~2 lõi CPU** lúc mức 8–15 phòng. Khi họp trực tuyến chạy thật cần xử lý webhook nhẹ (trả 200 nhanh, đẩy hàng đợi) hoặc LiveKit gửi webhook riêng cho họp — ghi vào việc trước khi bật prod.
- Chưa đo: băng thông thật qua Internet (bộ tạo tải trong VM ⇒ chỉ đi loopback) — cần thử bằng người thật/máy ngoài + hỏi CMC.
## 3. Ghi âm Egress (Task 0.3) — CÀI XONG + THỬ ĐẠT 05–06/12/2026 (user cho phép)
- VM .104: `apt install docker.io` (29.1.3); image `livekit/egress:v1.15.0` (cùng bản local GĐ3).
- `/etc/livekit/livekit.yaml` thêm `redis: {address: 127.0.0.1:6379, db: 5}` (bản cũ `livekit.yaml.bak-20261205`), restart LiveKit 23:57 (rớt ~4s, không ai đang gọi).
- `/etc/livekit/egress.yaml` (root:root 640 — container chạy uid 1001 gid 0): khoá API dùng chung livekit.yaml, ws_url ws://127.0.0.1:7880, redis db 5, health_port 9093, `audio_room_composite_cpu_cost 0.5`, `track_cpu_cost 0.5`. Egress báo "cpu available 8, max cost 4" ⇒ ~8 phòng ghi âm cùng lúc.
- Container: `docker run -d --name livekit-egress --restart unless-stopped --network host --cap-add SYS_ADMIN -e EGRESS_CONFIG_FILE=/cfg/egress.yaml -v /etc/livekit/egress.yaml:/cfg/egress.yaml:ro -v /var/lib/livekit-egress:/out livekit/egress:v1.15.0`.
- Thử: `livekit/livekit-cli` load-test phòng `egress-test-0512`, 3 người giả chỉ âm thanh 120s + RoomComposite audio_only ⇒ file OGG Opus 48 kHz stereo, 2'17", 1.75 MB (~100 kbps ≈ 45 MB/giờ). Egress CPU ~0.2 lõi, RAM ~50 MB; LiveKit ~2% CPU; load VM 0.4. Đã xoá file thử.
- Chưa làm: ghi lên S3 (cần bucket + khoá `MEETING_ONLINE_REC_S3_*` khi deploy), thử với giọng nói thật ⇒ Whisper, webhook egress_* về HRM (prod chưa có code họp trực tuyến).
## 4. Mạng chặn UDP (Task 0.4) — ĐẠT 06/12 (sau 2 bản sửa máy chủ)
- Máy chủ sẵn: TCP 7881 + TURN TLS 5349 + 443 mở từ ngoài; turn.eteksofts.com → .23; chứng chỉ 5349 có SAN call + turn.eteksofts.com, hạn 24/02/2027.
- Thói quen thật 3 ngày qua (log LiveKit): 875 lượt chọn UDP 7882, chỉ 4 lượt TCP ⇒ mạng người dùng hiện tại đa số đi UDP được.
- Lượt A (06/12 05:46, Mac chặn UDP tới 124.158.4.23 bằng pf, gọi video 1–1 prod call_860): Mac (116.104.88.255) nối qua **tcp4 7881** ⇒ ĐẠT. Đầu bên kia là iPhone (113.185.44.100) cũng chọn tcp4 7881 (chưa rõ vì sao).
- Lượt B (06/12 05:49–05:54, chặn thêm TCP 7881): **KHÔNG ĐẠT** — Mac không nối được, điện thoại đổ chuông/nhận nhưng phía gọi tự ngắt sau ~15s.
  - Nguyên nhân (đã xác nhận bằng log): LiveKit KHÔNG báo trình duyệt dùng TURN cổng 5349 mà báo `turns:turn.eteksofts.com:443`. Cổng 443 của máy .104 là nginx (call.eteksofts.com) ⇒ yêu cầu TURN Allocate (gói STUN `\x00\x03…!\x12\xA4B`) vào nginx, bị trả 400 (access.log 05:46, 05:49, 05:54 từ 116.104.88.255). Cổng 5349 đang mở nhưng không ai dùng.
  - Hệ quả: mạng chỉ cho ra TCP 443 (văn phòng chặt, khách sạn, một số wifi công cộng) ⇒ không gọi/họp được. Mạng cho UDP hoặc TCP 7881 thì không ảnh hưởng.
  - 06/12 06:00 ĐÃ SỬA cổng 443 (user chạy `nginx-turn-443.sh`, sao lưu /etc/nginx/bak-20261206-turn/): stream ssl_preread 443 ⇒ turn ⇒ 127.0.0.1:5349, còn lại ⇒ 127.0.0.1:8443. Kiểm ngoài: call 200, turn TLS OK, hrm prod 200. Đổi lại: access log call.eteksofts.com ghi IP 127.0.0.1.
  - Thử lại 06:01 (call_864): Mac ĐÃ lấy được ô relay TURN qua 443 nhưng vẫn không nối: cặp LiveKit 124.158.4.23:7882 ↔ relay 124.158.4.23:57737 gửi 8 lần, 0 trả lời.
  - Nguyên nhân 2 — hairpin NAT ở etekserver (`/usr/local/sbin/call-ip23.sh`): gói .104 ⇒ 124.158.4.23 ⇒ quay lại .104 bị MASQUERADE thành nguồn 192.168.122.1, TURN chỉ cho phép nguồn 124.158.4.23 ⇒ bỏ. Hệ quả: **TURN chưa từng chạy được** (3 ngày log: 0 cặp relay được chọn dù có 28k ứng viên relay) — chỉ chưa ai cần vì UDP/7881 đều thông.
  - 06/12 06:04 ĐÃ SỬA hairpin (user chạy `turn-hairpin-ip23.sh`; bản cũ /root/call-ip23.sh.bak-20261206 hoặc cạnh file).
  - **Lượt B thử lại 06:05 (call_866): ĐẠT** — Mac (chặn UDP + TCP 7881) nối qua **udp relay** (TURN TLS 443 ⇒ relay). Lượt B ⇒ Task 0.4 xong phần web.
  - Lượt C (06/12 06:08, iPhone 4G Viettel, network=cellular): ĐẠT — nối qua TCP 7881 (UDP srflx có nhưng không được chọn).
  - Báo động giả đã gỡ: thấy mọi cuộc sau 05:46 đều TCP, tưởng UDP hỏng sau khi khởi động lại VM (nghi docker0). Kiểm lại: cuộc thật 05/12 23:50 (sau reboot) đi UDP bình thường; gói UDP 7882 vào tới VM. Lý do chọn TCP: LiveKit tự nhớ "người này UDP hỏng" theo từng người (log `setting ICE config` preference ICT_TCP/ICT_TLS) sau các lượt chặn UDP ⇒ cuộc sau của đúng 2 tài khoản thử (13, 1441) ưu tiên TCP. Người khác không bị. Kiểm lại số ca UDP của người dùng thật trong log ngày 07/12.
  - Sửa (script `turn-hairpin-ip23.sh`): thêm luật CALL_POST `-s .104 -d .104 ctstate DNAT ⇒ SNAT 124.158.4.23` trước MASQUERADE + ghi vào call-ip23.sh.
  - Hướng sửa 443 (ban đầu): nginx `stream` + `ssl_preread` trên 443, tách theo tên miền: `turn.eteksofts.com` ⇒ chuyển thẳng (không giải mã) sang LiveKit 127.0.0.1:5349; còn lại ⇒ khối https hiện tại (dời sang cổng nội bộ, vd 127.0.0.1:8443). Chứng chỉ 5349 đã có SAN turn.eteksofts.com nên không cần cấp mới.
- Cách xem: `sudo journalctl -u livekit | grep -o "\[selected:1\]\[trickle\] [a-z0-9]* [a-z]* [0-9.]*:[0-9]*"`.
## 5. Đề xuất hạ tầng (Task 0.5) — ƯỚC TÍNH 05/12 (chưa đo tải, Task 0.2 sẽ kiểm lại)
Giả định cao điểm: 15 cuộc họp × 5 người bật camera (75 người) + 1 cuộc lớn 30 người + 10 cuộc gọi 1–1 video + 5 phòng đang ghi âm; 10–20% người phải đi TURN.
- Băng thông: vào ~130–180 Mbps, ra ~200–300 Mbps ⇒ cần cam kết CMC ≥ 300 Mbps (card 1 Gbps dùng chung 12 VM).
- CPU: SFU ~3–4 vCPU lúc cao điểm + TURN ~0.5–1 + Egress ghi âm ~0.5 (0.07–0.1/phòng) + OS/dịch vụ cũ ⇒ 8 vCPU (dư ~50%).
- RAM: LiveKit ~0.5–1 GB + Egress ~1–1.5 GB (mỗi bản ghi 1 tiến trình ~150–250 MB) + Redis/docker ~0.3 + dịch vụ cũ (mysql/php/nginx) ~0.7 ⇒ 8 GB tối thiểu, khuyên 12–16 GB.
- Mức: thử nghiệm (≤ 5 cuộc cùng lúc) giữ 4 vCPU/4 GB; chạy thật toàn công ty 8 vCPU/16 GB + 300 Mbps.
- Máy chủ gốc etekserver không gánh thêm được (RAM hết swap, vCPU cấp vượt 3 lần) ⇒ nâng tại chỗ phải bớt VM khác; khuyên tách máy riêng.

### Chia lại tài nguyên etekserver — đề xuất 05/12 (chưa làm)
User 05/12: máy chính = tanphat_hrm-app, tanphat_hrm_db, tanphat_erp; tanphat_erp_db KHÔNG còn dùng (ERP đã dùng chung DB HRM); cổng prod ngoài TPE: hrm.kasaco.com.vn → zitec_hrm .110:8086, hrm.duclocson.vn → tanphat_hrm-duclocson .106:8081 (đọc nginx etekserver). ai.dnsmedia.vn → minh_os .160. Whisper biên bản prod chạy trên hrm-app (dev trên dev_hrm_new).
| VM | Hiện (vCPU/RAM max) | Đề xuất A | Đề xuất B |
|---|---|---|---|
| hrm-app / hrm_db | 12/24 · 8/16 | giữ | giữ |
| tanphat_erp | 8/16 (dùng 7.5) | giữ | 8/12 |
| hrm-base (LiveKit) | 4/4 | 8/8 | 8/12 |
| dev_hrm_new | 8/20 | 4/8 | 4/8 |
| minh_os | 2/8 | 2/4 | 2/4 |
| VPS_DEV | 4/4 | 2/3 | 2/3 |
| tanphat_erp_db | 2/16 | TẮT (giữ ổ) | TẮT |
| hrm-duclocson (prod) | 6/6 | 4/4 | 4/4 |
| zitec_hrm (prod kasaco) | 4/4 | 2/3 | 2/3 |
| admin-hrm | 4/4 | 2/2 | 2/2 |
| zitec_erp | 4/4 | 2/2 | 2/2 |
| Tổng RAM | 126 GB | 90 GB | 90 GB |

## 6. Băng thông CMC (user cung cấp 06/12/2026)
| # | IP | Prefix | Khách | Dịch vụ | Mã | Hợp đồng | Vị trí | Băng thông |
|---|---|---|---|---|---|---|---|---|
| 24 | 124.158.4.23 | /27 | Tân Phát | COLO | 106434439 | 001442/2024/MB/ME1 | U8/P4C/SVR1/3F | 200/10/5 Mbps |
| 25 | 124.158.4.24 | /27 | Tân Phát (x) | COLO | 106434442 | 001442/2024/MB/ME2 | U8/P4C/SVR1/3F | 200/10/5 Mbps |
- Cách đọc thường gặp của gói colo VN (CHƯA xác nhận với CMC): 200 Mbps trong nước / 10 Mbps quốc tế / 5 Mbps quốc tế cam kết. .23 = IP riêng LiveKit (call./turn.), .24 = IP chính máy chủ gốc (mọi web prod).
- Chưa rõ: 200 Mbps là riêng từng IP hay chung 1 cổng vật lý (cả 2 IP cùng card ens1f0 1 Gbps).
- 06/12 (user cho phép): cài `vnstat` 2.9 trên etekserver (tự chạy khi khởi động). Theo dõi `ens1f0` (toàn máy, cả .23 và .24), `vnet76` = card VM LiveKit (≈ lưu lượng IP .23; ĐỔI TÊN khi VM khởi động lại — tra `virsh domiflist tanphat_hrm-base`), `vnet67` = hrm-app. Xem: `vnstat -i ens1f0 -h` (theo giờ), `vnstat -i vnet76 -d`, `vnstat -i ens1f0 -l` (trực tiếp).
- Câu hỏi gửi CMC: `hoi-cmc-bang-thong.md`.

### vnstat 06/12 (Chủ nhật, chỉ có số ban đêm)
- ens1f0 (ra Internet toàn máy) 0h–6h: 0.3–0.5 Mbps; vnet67 (hrm-app, gồm cả nội bộ VM) 1.3–2 Mbps; vnet76 (LiveKit) ~0, 5h–6h tăng do gọi thử.
- Ước lượng sơ bộ 1 cuộc gọi video 1–1 ≈ 2–3 Mbps tổng 2 chiều (vài cuộc thử, chưa đủ kết luận).
- **VIỆC HẸN: tối thứ Hai 07/12** đọc `vnstat -i ens1f0 -h`, `vnstat -i vnet76 -h` (giờ 8–17h) + log LiveKit xem cuộc gọi người dùng thật đi udp4 hay tcp4 ⇒ tính lại băng thông còn dư so với 200 Mbps CMC. (Lưu ý: `vnstat -l` chạy mãi, đừng dùng qua ssh không timeout.)
