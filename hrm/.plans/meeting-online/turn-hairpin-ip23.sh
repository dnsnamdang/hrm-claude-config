#!/bin/bash
# 06/12/2026 — Sửa "vòng ngược" (hairpin) cho TURN của LiveKit trên máy chủ gốc etekserver.
# Lỗi: LiveKit (VM .104) gửi kiểm tra kết nối tới ô relay TURN của CHÍNH nó qua IP ngoài 124.158.4.23:5xxxx.
#      Gói đi ra etekserver rồi quay lại .104 nhưng bị MASQUERADE thành nguồn 192.168.122.1 ⇒ TURN chỉ cho phép
#      nguồn 124.158.4.23 (địa chỉ LiveKit báo cho trình duyệt) ⇒ bỏ gói ⇒ người phải đi TURN không bao giờ nối được.
#      (log 06/12 06:01: cặp 124.158.4.23:7882 ↔ relay 124.158.4.23:57737 gửi 8 lần, 0 trả lời.)
# Sửa: gói .104 ⇒ .104 (qua DNAT) đổi nguồn thành 124.158.4.23 (giữ cổng) thay vì 192.168.122.1.
#      Các VM khác gọi vào .104 vẫn MASQUERADE như cũ.
# Đụng: /usr/local/sbin/call-ip23.sh (thêm 1 dòng, để khởi động lại máy vẫn còn) + chèn luật đang chạy. Sao lưu trước.
# Chạy: ssh etek_root@124.158.4.24 'bash -s' < turn-hairpin-ip23.sh
set -eu
S=/usr/local/sbin/call-ip23.sh
sudo cp -p $S /root/call-ip23.sh.bak-20261206 2>/dev/null || sudo cp -p $S $S.bak-20261206
LINE='    iptables -t nat -A CALL_POST -s $VM -d $VM -m conntrack --ctstate DNAT -j SNAT --to-source $PUB'
if ! sudo grep -q -- '-s $VM -d $VM' $S; then
  # chèn TRƯỚC dòng MASQUERADE
  sudo sed -i "/CALL_POST -s 192.168.122.0\/24 -d \$VM -m conntrack --ctstate DNAT -j MASQUERADE/i\\$LINE" $S
fi
echo "--- script sau sửa:"; sudo grep -n 'CALL_POST' $S
sudo bash -n $S
# Luật đang chạy: chèn vào vị trí 2 (sau SNAT ra ngoài, trước MASQUERADE)
if ! sudo iptables -t nat -C CALL_POST -s 192.168.122.104 -d 192.168.122.104 -m conntrack --ctstate DNAT -j SNAT --to-source 124.158.4.23 2>/dev/null; then
  sudo iptables -t nat -I CALL_POST 2 -s 192.168.122.104 -d 192.168.122.104 -m conntrack --ctstate DNAT -j SNAT --to-source 124.158.4.23
fi
# Xoá kết nối UDP cũ .104⇒.104 đã lỡ ghi theo MASQUERADE (để luật mới áp ngay)
sudo conntrack -D -p udp -s 192.168.122.104 -d 124.158.4.23 2>/dev/null || true
echo "--- luật đang chạy:"; sudo iptables -t nat -S CALL_POST
echo "XONG OK"
