#!/bin/bash
# 06/12/2026 — Cho TURN TLS đi qua cổng 443 trên máy LiveKit (.104, IP ngoài 124.158.4.23).
# Lý do: LiveKit báo trình duyệt dùng turns:turn.eteksofts.com:443 nhưng 443 đang là nginx (call.eteksofts.com)
#        ⇒ mạng chỉ mở 443 không gọi/họp được (Task 0.4 lượt B, xem ha-tang-gd0.md mục 4).
# Cách: nginx stream nghe 443, đọc tên miền (SNI) KHÔNG giải mã:
#        turn.eteksofts.com ⇒ 127.0.0.1:5349 (TURN TLS của LiveKit) ; còn lại ⇒ 127.0.0.1:8443 (khối https call.eteksofts.com cũ).
# Đụng: nginx.conf (thêm khối stream) + sites-available/call.eteksofts.com (443 ⇒ 127.0.0.1:8443). Sao lưu trước.
# Lỗi ở bất kỳ bước kiểm nào ⇒ tự trả lại bản cũ + restart nginx.
# Phải RESTART nginx (cổng 443 chuyển từ http sang stream, reload dễ báo "address in use") ⇒ cuộc gọi đang diễn ra
# mất kết nối tín hiệu ~1–2 giây rồi app/web tự nối lại.
# Chạy: ssh etek_root@124.158.4.24 "ssh erp_tpe@192.168.122.104 'bash -s'" < nginx-turn-443.sh
set -u
B=/etc/nginx/bak-20261206-turn
SITE=/etc/nginx/sites-available/call.eteksofts.com
CONF=/etc/nginx/nginx.conf

rollback() {
  echo "!!! $1 — TRẢ LẠI BẢN CŨ"
  sudo cp -p $B/nginx.conf $CONF
  sudo cp -p $B/call.eteksofts.com $SITE
  sudo nginx -t && sudo systemctl restart nginx
  sudo ss -lntp | grep -E ':443 ' | head -2
  exit 1
}

sudo mkdir -p $B
[ -f $B/nginx.conf ] || sudo cp -p $CONF $B/
[ -f $B/call.eteksofts.com ] || sudo cp -p $SITE $B/
echo "--- sao lưu: $(ls $B)"

if sudo ss -lnt | grep -q '127.0.0.1:8443 '; then echo "Cổng 8443 đã có người dùng — dừng"; exit 1; fi

# 1) Khối stream (ngoài http) — thêm 1 lần
if ! sudo grep -q 'tpe_443_backend' $CONF; then
  sudo tee -a $CONF >/dev/null <<'EOF'

# 06/12/2026: 443 tách theo tên miền (không giải mã) — turn.eteksofts.com ⇒ TURN TLS LiveKit; còn lại ⇒ https call.eteksofts.com (127.0.0.1:8443)
stream {
	map $ssl_preread_server_name $tpe_443_backend {
		turn.eteksofts.com 127.0.0.1:5349;
		default            127.0.0.1:8443;
	}
	server {
		listen 443;
		listen [::]:443;
		ssl_preread on;
		proxy_pass $tpe_443_backend;
		proxy_connect_timeout 5s;
		proxy_timeout 1h;
	}
}
EOF
fi

# 2) Khối https call.eteksofts.com chuyển vào 127.0.0.1:8443 (bỏ dòng [::]:443 — stream đã nghe)
sudo sed -i -E 's#^(\s*)listen 443 ssl http2;#\1listen 127.0.0.1:8443 ssl http2;#; /^\s*listen \[::\]:443 ssl http2;/d' $SITE

echo "--- thay đổi:"; sudo diff $B/nginx.conf $CONF; sudo diff $B/call.eteksofts.com $SITE

sudo nginx -t || rollback "nginx -t lỗi"
sudo systemctl restart nginx || rollback "restart nginx lỗi"
sleep 2

# 3) Kiểm từ chính máy: call.eteksofts.com phải trả LiveKit "OK"; turn phải bắt tay TLS được
CODE=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 --resolve call.eteksofts.com:443:127.0.0.1 https://call.eteksofts.com/)
echo "call.eteksofts.com qua 443 ⇒ HTTP $CODE"
[ "$CODE" = "200" ] || rollback "call.eteksofts.com không trả 200"
if echo | timeout 5 openssl s_client -connect 127.0.0.1:443 -servername turn.eteksofts.com 2>/dev/null | grep -q 'BEGIN CERTIFICATE'; then
  echo "turn.eteksofts.com qua 443 ⇒ bắt tay TLS OK"
else
  rollback "turn.eteksofts.com không bắt tay TLS qua 443"
fi
sudo ss -lntp | grep -E ':443 |:8443 '
echo "XONG OK"
