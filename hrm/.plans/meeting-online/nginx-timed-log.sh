#!/bin/bash
# 06/12/2026 — Thêm log có thời gian xử lý cho cổng TPE (máy HRM hrm-tpe .102). Chỉ đụng nginx.conf (thêm log_format) +
# site hrm.eteksofts.com (thêm 2 dòng access_log, giữ nguyên access.log cũ). Sao lưu trước, nginx -t lỗi thì tự trả lại.
# Chạy: ssh -p 2225 erp_tpe@124.158.4.24 'bash -s' < nginx-timed-log.sh
set -e
B=/etc/nginx/bak-20261206
SITE=/etc/nginx/sites-enabled/hrm.eteksofts.com
sudo mkdir -p $B
sudo cp -p /etc/nginx/nginx.conf $SITE $B/
if ! grep -q 'log_format timed' /etc/nginx/nginx.conf; then
  sudo sed -i '/^http {/a\	# 06/12/2026: log có thời gian xử lý (đo webhook LiveKit / hiệu năng cổng TPE)\n	log_format timed '"'"'$remote_addr [$time_local] "$request" $status $body_bytes_sent rt=$request_time urt=$upstream_response_time'"'"';' /etc/nginx/nginx.conf
fi
if ! grep -q 'tpe-timed.log' $SITE; then
  sudo sed -i '0,/root \/var\/www\/tpe\/hrm-api\/public;/s##&\n        access_log /var/log/nginx/access.log;\n        access_log /var/log/nginx/tpe-timed.log timed;#' $SITE
fi
echo "--- thay đổi:"; sudo diff $B/nginx.conf /etc/nginx/nginx.conf || true; sudo diff $B/hrm.eteksofts.com $SITE || true
if sudo nginx -t; then
  sudo systemctl reload nginx && echo "RELOAD OK"
  sleep 5; sudo tail -2 /var/log/nginx/tpe-timed.log
else
  echo "nginx -t LỖI — trả lại bản cũ"; sudo cp -p $B/nginx.conf /etc/nginx/nginx.conf; sudo cp -p $B/hrm.eteksofts.com $SITE; sudo nginx -t
fi
