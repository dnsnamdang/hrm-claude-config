# Kịch bản chia lại tài nguyên etekserver — Phương án A (user duyệt 05/12/2026)

> Chạy trên `etekserver` (`ssh etek_root@124.158.4.24`, sudo NOPASSWD). Chưa chạy gì. Chạy ngoài giờ, từng máy một, máy phụ trước.
> Mỗi máy: sao lưu XML → sửa CẤU HÌNH LƯU (`--config`, không đụng máy đang chạy) → tắt êm → bật → kiểm. Lỗi ⇒ quay lại bằng XML sao lưu.

## Đích
| # | Máy ảo | Hiện (đang chạy / cấu hình lưu) | Đích vCPU / RAM | Rớt dịch vụ |
|---|---|---|---|---|
| 1 | tanphat_erp_db (.101) | 2 / 4 G (max 16) | **TẮT**, tắt tự khởi động, giữ ổ | không (đã bỏ dùng) |
| 2 | zitec_erp (.108) | 4 / 2 G · lưu 2 vCPU | 2 / 2 G | erp.zitecgroup.com, host./web.eteksofts.com ~1' |
| 3 | admin-hrm (.112) | 4 / 4 G | 2 / 2 G | ~1' |
| 4 | VPS_DEV (.113) | 4 / 4 G | 2 / 3 G | ~1' |
| 5 | minh_os (.160) | 2 / 8 G | 2 / 4 G | ai.dnsmedia.vn ~1' |
| 6 | dev_hrm_new (.111) | 8 / 16 G (max 20) | 4 / 8 G | cổng tester hrm_crm ~2' |
| 7 | zitec_hrm (.110) | 4 / 2 G · lưu 2 vCPU | 2 / 3 G | **prod hrm.kasaco.com.vn** ~1' |
| 8 | tanphat_hrm-duclocson (.106) | 6 / 4 G (max 6) · lưu 4 vCPU | 4 / 4 G | **prod hrm.duclocson.vn** ~1' |
| 9 | tanphat_hrm-base (.104) | 4 / 4 G · lưu **2 vCPU** | **8 / 8 G** | **gọi 1–1** call.eteksofts.com ~1' |
Máy chính (hrm-app, hrm_db, erp) KHÔNG đụng. Tổng RAM cấp: 126 → 90 GB.

## Bẫy đã thấy khi đọc (05/12)
- Số vCPU đang chạy ≠ cấu hình lưu ở 5 máy (đã cắm thêm vCPU lúc chạy, chưa lưu): khởi động lại bình thường là **tự tụt** — vd LiveKit .104 đang 4 vCPU nhưng cấu hình lưu chỉ 2. Kịch bản này ghi luôn số đích vào cấu hình lưu.
- `<topology>` phải khớp số vCPU (sockets × cores × threads = vcpu) — đổi vCPU phải sửa cả topology, không chỉ `setvcpus`.
- **zitec_hrm (prod kasaco), zitec_erp, VPS_DEV, minh_os để autostart = disable** ⇒ máy chủ gốc khởi động lại thì kasaco KHÔNG tự lên. Đề xuất bật autostart cho zitec_hrm (hỏi user).
- Bóng nhớ (balloon) đang đặt tay nhiều máy; sau kịch bản currentMemory = memory nên hết bị co ngầm.

## Bước 0 — chuẩn bị (1 lần)
```bash
B=~/vm-xml-bak-20261205; mkdir -p $B
for d in $(sudo virsh list --all --name); do sudo virsh dumpxml --inactive $d > $B/$d.xml; done
ls -la $B; free -g; uptime
```

## Hàm dùng chung (dán 1 lần vào phiên ssh)
```bash
# doi_cau_hinh <vm> <vcpu> <ram_GiB>  — chỉ sửa cấu hình LƯU
doi_cau_hinh() { d=$1; c=$2; m=$(( $3 * 1048576 ));
  sudo virsh dumpxml --inactive $d > /tmp/$d.new.xml
  sed -i -E "s#<vcpu([^>]*)>[0-9]+</vcpu>#<vcpu\1>$c</vcpu>#; s#<topology [^/]*/>#<topology sockets='$c' dies='1' cores='1' threads='1'/>#; s#<memory unit='KiB'>[0-9]+</memory>#<memory unit='KiB'>$m</memory>#; s#<currentMemory unit='KiB'>[0-9]+</currentMemory>#<currentMemory unit='KiB'>$m</currentMemory>#" /tmp/$d.new.xml
  diff <(sudo virsh dumpxml --inactive $d) /tmp/$d.new.xml; sudo virsh define /tmp/$d.new.xml; }
# tat_bat <vm>  — tắt êm (chờ tối đa 180s) rồi bật
tat_bat() { d=$1; sudo virsh shutdown $d; for i in $(seq 1 36); do sleep 5; [ "$(sudo virsh domstate $d)" = "shut off" ] && break; done
  [ "$(sudo virsh domstate $d)" = "shut off" ] || { echo "CHUA TAT DUOC $d — DUNG, hoi user (destroy?)"; return 1; }
  sudo virsh start $d && sleep 40 && sudo virsh dominfo $d | grep -E 'State|CPU\(s\)|Max memory|Used memory'; }
# quay_lai <vm>
quay_lai() { sudo virsh define ~/vm-xml-bak-20261205/$1.xml && tat_bat $1; }
```
(Máy không có topology — minh_os — lệnh sed bỏ qua phần topology, đúng ý.)

## Bước 1 — tanphat_erp_db (tắt)
```bash
# kiểm không còn ai nối MySQL vào .101 (đếm gói vào trong 60s; ssh vào được thì xem thêm `ss -tn sport = :3306`)
sudo virsh domifstat tanphat_erp_db vnet$(...)  # lấy tên card: sudo virsh domiflist tanphat_erp_db
sudo conntrack -L -d 192.168.122.101 2>/dev/null | grep -c 3306   # nếu có conntrack
sudo virsh shutdown tanphat_erp_db && sudo virsh autostart --disable tanphat_erp_db
```
Còn kết nối 3306 từ máy khác ⇒ DỪNG, báo user.

## Bước 2–9 — lần lượt
```bash
doi_cau_hinh zitec_erp 2 2      && tat_bat zitec_erp      && curl -sk -o /dev/null -w '%{http_code}\n' https://erp.zitecgroup.com
doi_cau_hinh admin-hrm 2 2      && tat_bat admin-hrm
doi_cau_hinh VPS_DEV 2 3        && tat_bat VPS_DEV
doi_cau_hinh minh_os 2 4        && tat_bat minh_os        && curl -sk -o /dev/null -w '%{http_code}\n' https://ai.dnsmedia.vn
doi_cau_hinh dev_hrm_new 4 8    && tat_bat dev_hrm_new    && curl -sk -o /dev/null -w '%{http_code}\n' https://dev-hrm.eteksofts.com
doi_cau_hinh zitec_hrm 2 3      && tat_bat zitec_hrm      && curl -sk -o /dev/null -w '%{http_code}\n' https://hrm.kasaco.com.vn
doi_cau_hinh tanphat_hrm-duclocson 4 4 && tat_bat tanphat_hrm-duclocson && curl -sk -o /dev/null -w '%{http_code}\n' https://hrm.duclocson.vn
doi_cau_hinh tanphat_hrm-base 8 8 && tat_bat tanphat_hrm-base
```
Sau mỗi máy: `diff` in ra đúng 3–4 dòng đổi (vcpu, topology, memory, currentMemory) — khác thì DỪNG. Web trả mã ≠ 200/302 ⇒ `quay_lai <vm>` rồi báo user.

## Bước 10 — kiểm LiveKit sau khi .104 lên
```bash
ssh erp_tpe@192.168.122.104 'nproc; free -m | sed -n 2p; systemctl is-active livekit nginx; ip -br a | grep -v lo'
curl -s -o /dev/null -w '%{http_code}\n' https://call.eteksofts.com      # LiveKit trả 200 ở /
sudo systemctl status call-ip23 --no-pager | head -3                     # IP .23 + luật NAT vẫn sống
```
Rồi gọi thử 1–1 trên app/web (2 tài khoản). Ghi kết quả vào `ha-tang-gd0.md`.

## Sau cùng
`free -g` + `swapon --show` trên etekserver (mong đợi swap giảm dần), `sudo virsh list` đủ 11 máy chạy. Ghi số mới vào `ha-tang-gd0.md`.

## ĐÃ CHẠY 05/12/2026 23:15–23:48 (user cho phép) — KẾT QUẢ
- Chờ backup DB 23:00 trên hrm_db chạy xong (23:17, 5 file 1.5 GB lên cloud; **thiếu hrm_etek** — log `dump_err_crm_etek.log`, lỗi có sẵn).
- Sao lưu XML 12 VM: `etek_root@etekserver:~/vm-xml-bak-20261205/`; script `~/vm-resize.sh`.
- erp_db TẮT (user xác nhận EtekPower/EtekGreen/NewErp không dùng; lúc tắt còn queue worker EtekPower trên .100 và uat trên .113 nối vào — sẽ báo lỗi kết nối DB trong log, nên dừng worker đó).
- Đổi xong 8 VM đúng đích (bảng trên). Máy chủ gốc: RAM used 58/93 G, **swap 31.6 → 15.7 G**.
- Sự cố khi khởi động lại (đã xử lý):
  - **duclocson (prod)**: apache2 chiếm cổng 80 ⇒ nginx chết; + UFW chặn etekserver → 8081 (luật mở tay trước đó không lưu) ⇒ **gián đoạn ~6' (23:41–23:47)**. Sửa: stop + disable apache2, start nginx, `ufw allow proto tcp from 192.168.122.1 to any port 8081`.
  - **LiveKit .104**: apache2 chiếm 80 ⇒ nginx chết ⇒ call.eteksofts.com rớt ~1.5' thêm. Sửa: stop + disable apache2, start nginx. LiveKit + TURN 200.
  - dev_hrm_new: 7 client Nuxt fail lúc boot ⇒ `/etc/init.d/hrm-client-<x> restart` (crm tpe uat demo nhatlinh thanhan thanhan2). Bài học user: **app Nuxt sau reboot phải restart client trong init.d**.
  - kasaco: restart client kasaco + ori qua init.d; bật autostart zitec_hrm.
- Lỗi CÓ TỪ TRƯỚC (không do đợt này, chưa sửa): admin.eteksofts.com (UFW .112 chặn 8086, lần cuối 200 ngày 19/11); web.eteksofts.com, uat-erp/erp-dev/quanly (VPS_DEV), ai.dnsmedia.vn đều 502 từ trước; erp.zitecgroup.com không có DNS.
- Ghi chú: zitec_erp, VPS_DEV, minh_os autostart = disable (giữ nguyên). Tôi lỡ sinh daemon pm2 rỗng (user erp_tpe + root) trên admin-hrm khi chạy `pm2 ls`.

## 05/12 ~23:55 — dừng worker/cron trỏ DB cũ .101 (user cho phép) + sự cố
- User xác nhận gọi 1–1 sau reboot LiveKit OK; không cần backup hrm_etek (đã gộp về TPE).
- ERP VM .100: etek_power, etek_green, tanphat_qtt_new ⇒ STOPPED, autostart/autorestart=false (bản cũ `/root/bak-20261205/`). crontab `erp_tpe`: 2 dòng schedule:run EtekGreen/EtekPower đổi thành chú thích (bản cũ `~/crontab.bak-20261205`, 25 dòng khác giữ nguyên).
- VPS_DEV: uat_work STOPPED, autostart=false (bản cũ `/root/bak-20261205/uat_work.conf`); crm_work giữ.
- **SỰ CỐ do tôi**: `supervisorctl update` (không chỉ định nhóm) nạp luôn `tanphat_qtt.conf` đã bị sửa từ 28/09 mà chưa ai reread — thêm `--max-time=3600` Laravel 6 không có ⇒ worker hàng `erp` của ERP Tân Phát prod chết ~3'. Đã bỏ `--max-time` (bản cũ `/root/bak-20261205/tanphat_qtt.conf`), RUNNING lại. Bài học: chỉ `supervisorctl update <nhóm>`.
- Lỡ tạo crontab root RỖNG trên .100 (trước đó root không có crontab) — vô hại.
