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

## 2. Thử tải (Task 0.2) — chưa làm
## 3. Ghi âm Egress (Task 0.3) — chưa làm
## 4. Mạng chặn UDP (Task 0.4) — chưa làm
## 5. Đề xuất hạ tầng (Task 0.5) — chưa làm
