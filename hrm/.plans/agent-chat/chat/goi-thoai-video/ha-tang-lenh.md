# Lệnh dựng LiveKit prod — CHỜ USER DUYỆT (chưa chạy gì)

> 26/11/2026. Máy chủ gốc `etekserver` (124.158.4.24, SSH `etek_root`, host KVM). Máy ảo dùng: `tanphat_hrm-base`
> (192.168.122.104, hostname `hrm-erp-test` — bản thử HRM 06/2024 bỏ không; GIỮ NGUYÊN mọi dịch vụ cũ trên đó).
> IP riêng cho cuộc gọi: **124.158.4.23** (cùng dải /27, đang trống — ping/ARP không ai trả lời).
> Nguyên tắc: không đụng IP .24, nginx máy chủ gốc (40+ site), luật libvirt, netplan. Mọi thứ thêm vào đều gỡ được bằng mục 5.

## Rà rủi ro (26/11, đọc trực tiếp máy chủ — chỉ đọc)
| Hạng mục | Hiện trạng đo được | Ảnh hưởng của thay đổi |
|---|---|---|
| IP .24 + nginx host (40+ site, cổng 80/443/222x) | ens1f0 124.158.4.24/27; nginx host nghe 0.0.0.0:80/443 | KHÔNG đổi. Luật mới chỉ khớp đích `124.158.4.23` (PREROUTING) và nguồn `.104` (POSTROUTING) |
| IP .23 | ping/ARP không ai trả lời (trống); DNS call./turn. → .23 đã có | Gắn làm IP phụ bằng `ip addr add` (không sửa netplan ⇒ không `netplan apply`, không rớt mạng) |
| Luật libvirt (NAT mạng 192.168.122.0/24, FORWARD) | LIBVIRT_FWI chặn mọi kết nối mới vào virbr0 | Chèn chuỗi riêng CALL_* ở vị trí 1, chỉ cho đích .104; KHÔNG sửa/xoá chuỗi LIBVIRT_* |
| 11 VM khác | NAT ra ngoài qua .24 (MASQUERADE) | KHÔNG đổi (SNAT .23 chỉ áp nguồn .104) |
| VM gọi tới call.eteksofts.com (hrm-api .102 → API LiveKit) | BE gọi `https://call.eteksofts.com/twirp/...` (LiveKitToken::roomServiceUrl) | Cần luật hairpin MASQUERADE (đã thêm) — thiếu là DeleteRoom/CheckCallPresence lỗi |
| rp_filter | all=2, ens1f0=2 (loose) | IP phụ cùng card ⇒ không bị lọc |
| br_netfilter | không nạp | Lưu lượng VM↔VM qua bridge không đi iptables ⇒ không ảnh hưởng |
| .104 (hrm-erp-test) | ufw deny incoming, cho 22/80; nginx site `default` nghe 80 (server_name _) + 8081; MySQL/Redis chỉ 127.0.0.1 | Chỉ THÊM luật ufw + 1 site nginx mới (server_name call./turn.); site cũ, MySQL, PHP, worker giữ nguyên |
| Băng thông | dùng chung đường CMC với .24 | Chạy thử vài người: không đáng kể; theo dõi khi mở rộng |
| Khởi động lại host / libvirt | dịch vụ `call-ip23` chạy sau libvirtd | Tự gắn lại; libvirt restart mạng ⇒ `systemctl restart call-ip23` |
| Gỡ bỏ | mục 5 | 1 lệnh trên host + tắt livekit/xoá site trên VM |

Thứ tự chạy an toàn: (1) host: tạo script + service, `start` ⇒ ping .23 từ ngoài (VM trả lời) ⇒ nếu bất thường `stop` ngay. (2) VM: ufw + LiveKit + nginx + certbot. (3) kiểm ngoài.

## 0. Việc của user (trước bước 3)
- DNS loại A: `call.eteksofts.com` → 124.158.4.23 · `turn.eteksofts.com` → 124.158.4.23.

## 1. Máy chủ gốc — gắn IP .23 + chuyển 1:1 vào .104 (1 dịch vụ systemd, không sửa netplan)
Tạo `/usr/local/sbin/call-ip23.sh` (chạy lại nhiều lần không sao):
```bash
#!/bin/bash
# Gắn 124.158.4.23 vào ens1f0 và chuyển toàn bộ lưu lượng IP này vào VM 192.168.122.104 (1:1). Dùng cho LiveKit (gọi thoại/video).
set -e
PUB=124.158.4.23; VM=192.168.122.104; IF=ens1f0
case "$1" in
  start)
    ip addr show dev $IF | grep -q "$PUB/" || ip addr add $PUB/27 dev $IF
    iptables -t nat -N CALL_PRE 2>/dev/null || true;  iptables -t nat -F CALL_PRE
    iptables -t nat -N CALL_POST 2>/dev/null || true; iptables -t nat -F CALL_POST
    iptables -N CALL_FWD 2>/dev/null || true;         iptables -F CALL_FWD
    iptables -t nat -A CALL_PRE  -d $PUB -j DNAT --to-destination $VM
    iptables -t nat -A CALL_POST -s $VM ! -d 192.168.122.0/24 -j SNAT --to-source $PUB
    # hairpin: VM khác (vd hrm-api .102 gọi https://call.eteksofts.com/twirp/...) ⇒ DNAT vào .104 ⇒ đổi nguồn thành host để .104 trả lời qua host
    iptables -t nat -A CALL_POST -s 192.168.122.0/24 -d $VM -m conntrack --ctstate DNAT -j MASQUERADE
    iptables -A CALL_FWD -d $VM -o virbr0 -j ACCEPT
    iptables -t nat -C PREROUTING  -j CALL_PRE  2>/dev/null || iptables -t nat -I PREROUTING 1 -j CALL_PRE
    iptables -t nat -C POSTROUTING -j CALL_POST 2>/dev/null || iptables -t nat -I POSTROUTING 1 -j CALL_POST
    iptables -C FORWARD -j CALL_FWD 2>/dev/null || iptables -I FORWARD 1 -j CALL_FWD
    ;;
  stop)
    iptables -t nat -D PREROUTING -j CALL_PRE 2>/dev/null || true
    iptables -t nat -D POSTROUTING -j CALL_POST 2>/dev/null || true
    iptables -D FORWARD -j CALL_FWD 2>/dev/null || true
    iptables -t nat -F CALL_PRE 2>/dev/null || true; iptables -t nat -X CALL_PRE 2>/dev/null || true
    iptables -t nat -F CALL_POST 2>/dev/null || true; iptables -t nat -X CALL_POST 2>/dev/null || true
    iptables -F CALL_FWD 2>/dev/null || true; iptables -X CALL_FWD 2>/dev/null || true
    ip addr del $PUB/27 dev $IF 2>/dev/null || true
    ;;
esac
```
`/etc/systemd/system/call-ip23.service`:
```ini
[Unit]
Description=IP 124.158.4.23 -> VM LiveKit 192.168.122.104 (1:1)
After=network-online.target libvirtd.service
Wants=network-online.target
[Service]
Type=oneshot
RemainAfterExit=yes
ExecStart=/usr/local/sbin/call-ip23.sh start
ExecStop=/usr/local/sbin/call-ip23.sh stop
[Install]
WantedBy=multi-user.target
```
Chạy: `sudo chmod +x /usr/local/sbin/call-ip23.sh && sudo systemctl daemon-reload && sudo systemctl enable --now call-ip23`.
- Ghi chú: libvirt khởi động lại mạng (`virsh net-destroy/start default`) có thể đẩy chuỗi của nó lên trước — chuỗi CALL_* chèn ở vị trí 1 nên chạy `systemctl restart call-ip23` là về đúng.
- Kiểm: `ip -4 -br addr show ens1f0` có .23; `iptables -t nat -S | grep CALL`; từ ngoài `ping 124.158.4.23` (sau bước 2 VM trả lời).

## 2. Máy ảo .104 — tường lửa + LiveKit (không đụng nginx site cũ, MySQL, PHP, worker)
```bash
# tường lửa ufw đang bật: mở cổng LiveKit + 80/443 (giữ nguyên luật cũ)
sudo ufw allow 80/tcp; sudo ufw allow 443/tcp; sudo ufw allow 7881/tcp; sudo ufw allow 5349/tcp
sudo ufw allow 7882/udp; sudo ufw allow 3478/udp; sudo ufw allow 50000:60000/udp   # dải relay TURN
# LiveKit 1.13.11 (bản đang dùng local), binary chính thức GitHub
cd /tmp && curl -fsSLO https://github.com/livekit/livekit/releases/download/v1.13.11/livekit_1.13.11_linux_amd64.tar.gz
tar -xzf livekit_1.13.11_linux_amd64.tar.gz livekit-server && sudo install -m 755 livekit-server /usr/local/bin/
sudo useradd --system --no-create-home --shell /usr/sbin/nologin livekit
```
`/etc/livekit/livekit.yaml` (khoá API sinh ngẫu nhiên lúc cài: `openssl rand -hex 16` / `openssl rand -hex 32`, chép vào .env hrm-api ở bước 4):
```yaml
port: 7880
bind_addresses: ["127.0.0.1"]
rtc:
  tcp_port: 7881
  udp_port: 7882          # dồn UDP 1 cổng
  node_ip: 124.158.4.23
  use_external_ip: false
turn:
  enabled: true
  domain: turn.eteksofts.com
  tls_port: 5349
  udp_port: 3478
  external_tls: false
  cert_file: /etc/livekit/turn.crt
  key_file: /etc/livekit/turn.key
  relay_range_start: 50000
  relay_range_end: 60000
keys:
  <API_KEY>: <API_SECRET>
webhook:
  api_key: <API_KEY>
  urls: [https://hrm.eteksofts.com/api/v1/assign/chat/calls/livekit-webhook]
room:
  empty_timeout: 30
  departure_timeout: 30
logging:
  level: info
```
`/etc/systemd/system/livekit.service`: `ExecStart=/usr/local/bin/livekit-server --config /etc/livekit/livekit.yaml`, `User=livekit`, `Restart=always`, `LimitNOFILE=65536`.

Nginx (thêm 1 file, site cũ giữ nguyên) `/etc/nginx/sites-available/call.eteksofts.com` → symlink sites-enabled:
- `server { listen 80; server_name call.eteksofts.com turn.eteksofts.com; location /.well-known/acme-challenge/ { root /var/www/letsencrypt; } location / { return 301 https://$host$request_uri; } }`
- `server { listen 443 ssl http2; server_name call.eteksofts.com; ssl_certificate …; location / { proxy_pass http://127.0.0.1:7880; proxy_http_version 1.1; proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade"; proxy_set_header Host $host; proxy_read_timeout 86400; } }`
Chứng chỉ: `sudo apt-get install -y certbot` → `sudo certbot certonly --webroot -w /var/www/letsencrypt -d call.eteksofts.com -d turn.eteksofts.com` (cần DNS bước 0) → chép cert sang `/etc/livekit/turn.{crt,key}` (chủ sở hữu livekit) + deploy-hook gia hạn tự chép lại và `systemctl restart livekit`.
`sudo nginx -t && sudo systemctl reload nginx && sudo systemctl enable --now livekit`.

## 3. Kiểm từ ngoài (máy Mac, mạng ngoài CMC)
- `curl -sI https://call.eteksofts.com` (LiveKit trả 200/404 JSON); `nc -vz 124.158.4.23 7881`; `nc -vz 124.158.4.23 5349`.
- UDP 7882/3478: thử bằng trang kiểm kết nối LiveKit (`https://livekit.io/connection-test` với token sinh bằng key mới) từ Wi-Fi văn phòng và 4G.
- CMC chặn UDP ⇒ báo user nhờ CMC mở 7882/3478/50000-60000 UDP cho .23.

## 4. hrm-api prod (làm lúc deploy GĐ3 — hỏi riêng)
`.env`: `LIVEKIT_URL=wss://call.eteksofts.com`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, `CHAT_CALL_MODE=pilot`, `CHAT_CALL_PILOT_IDS=…`.

## 5. Gỡ bỏ (nếu cần)
- Máy chủ gốc: `sudo systemctl disable --now call-ip23 && sudo rm /etc/systemd/system/call-ip23.service /usr/local/sbin/call-ip23.sh`.
- VM: `sudo systemctl disable --now livekit`, xoá site nginx `call.eteksofts.com` + reload, `sudo ufw delete allow …` các cổng đã mở.

## 6. ĐÃ CHẠY — 26/11/2026 ~19:24–19:35 (user: "triển khai luôn cài trên vps")
- Host: sao lưu luật `~/iptables-truoc-call-ip23-20261126-192358.rules`; dịch vụ `call-ip23` active (enable). Site hrm/help/data/dev-hrm/ai trước = sau (admin.eteksofts.com vốn 000 từ trước).
- VM .104: **đóng SSH công khai** — ufw 22 chỉ cho 192.168.122.0/24 (mở 1:1 làm lộ 22 ra .23; sshd chỉ khoá, không mật khẩu). Cổng 80 chỉ trả trang mặc định Ubuntu; 8081 (HRM thử cũ) bị chặn từ ngoài.
- ufw thêm (comment livekit): 443/tcp, 7881/tcp, 5349/tcp, 7882/udp, 3478/udp, 50000:60000/udp.
- LiveKit 1.13.11 `/usr/local/bin`, user `livekit`, `/etc/livekit/livekit.yaml` (khoá API sinh ngẫu nhiên, chỉ trên VM — đọc bằng sudo), dịch vụ `livekit` active. Nghe: tcp 127.0.0.1:7880, *:7881, *:5349, udp .104:7882, *:3478.
- Chứng chỉ Let's Encrypt `call.eteksofts.com` + `turn.eteksofts.com` (certbot webroot, không email); hook gia hạn `/etc/letsencrypt/renewal-hooks/deploy/livekit-turn.sh`.
- nginx: thêm `/etc/nginx/sites-available/call.eteksofts.com` (80 ⇒ 301, 443 ⇒ 127.0.0.1:7880); site cũ giữ nguyên.
- Kiểm ngoài: https://call.eteksofts.com 200 "OK"; TCP 7881/5349/443 thông; TLS turn hợp lệ; hairpin từ VM 192.168.122.100 ⇒ 200. UDP: thử bằng cuộc gọi thật (local hrm-api `.env` trỏ wss://call.eteksofts.com — bản cũ ở scratchpad env-truoc-lk-prod.bak).
- Webhook: trỏ https://hrm.eteksofts.com/... — prod hrm-api chưa có route (chưa deploy) ⇒ 404 vô hại tới khi deploy.
- 26/11 ~19:45 user gọi web↔iPhone qua wss://call.eteksofts.com: thoại + video OK; log LiveKit: 2 cuộc (call_1617, call_1618), cả 2 participant connectionType udp. HẠ TẦNG XONG (chưa thử 4G/mạng chặn UDP).
