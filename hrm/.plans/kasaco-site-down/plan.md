# Sự cố hrm.kasaco.com.vn không vào được (không có số Redmine) — @cuong61n

## Phase 1 — Điều tra & khôi phục (04/12)

- [x] 04/12 Điều tra: trang hrm.kasaco.com.vn treo, không trả về gì. Đường đi: nginx máy chủ chính 124.158.4.24 → `proxy_pass 192.168.122.110:8086` (VM `zitechrm`). Kiểm bằng curl ngoài/từ máy chủ chính, `ufw status`, nginx error log, `pm2 ls`. Kết quả: VM reboot lúc 20/11 07:39 (request cuối tới trang 20/11 07:26) → (1) UFW bật lại, chỉ mở 22/80/8072, chặn cổng nội bộ 8081–8093 mà máy chủ chính proxy vào; (2) pm2 của root không có startup nên Nuxt client kasaco + ori không chạy lại.
- [x] 04/12 Sửa UFW: `ufw allow from 192.168.122.1 to any port 8081:8093 proto tcp` (chỉ mở cho máy chủ chính, không mở ra ngoài).
- [x] 04/12 Khởi động lại client: `sudo pm2 resurrect` (hrm-client-kasaco ×2, hrm-client-ori ×2). Socket do root tạo quyền 755 → nginx www-data bị Permission denied (502) → `chmod 666 /var/run/hrm-client-*.sock`.
- [x] 04/12 Chống tái diễn khi reboot: `pm2 startup systemd` + `pm2 save` (unit `pm2-root` enabled) + drop-in `/etc/systemd/system/pm2-root.service.d/socket-perm.conf` tự chmod 666 socket sau khi khởi động.
- [x] 04/12 Kiểm lại: https://hrm.kasaco.com.vn/ trả 200 (0,09s), `/api` qua PHP bình thường, supervisor `kasaco-worker` RUNNING. Trạng thái: đã khôi phục trên server, không đụng code.
- [ ] Còn tồn (không thuộc VM này, chưa xử lý): `hrm.zitecgroup.com` không phân giải DNS; `wit.eteksofts.com` / `ori.eteksofts.com` lỗi chứng chỉ SSL ở nginx máy chủ chính (chứng chỉ không khớp tên miền). Chưa rõ ai bật UFW (file luật sửa 27/11 06:19, không có trong auth.log).
