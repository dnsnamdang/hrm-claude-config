# Kế hoạch deploy Họp trực tuyến (Meeting online) — cổng TPE

> Cập nhật 07/12/2026. User chốt: **lên thẳng prod, thử luôn trên prod** (bỏ bước dev), chỉ người có quyền **"Dùng meeting online"** mới tạo được phòng.
> Người được mời vào phòng không cần quyền; quyền chủ trì và mọi luật trong phòng giữ nguyên. ĐÃ deploy prod, xem mục 0.

## 0. Trạng thái — ĐÃ DEPLOY PROD TPE 07/12/2026 ~08:00 (api `95ef87d34` · client `a0038ff3c`)
- Xong: push gop_db; `.env` prod (sao lưu `.env.bak_meeting_online_20261207`); 4 migration; quyền "Dùng meeting online" (chưa vai trò nào giữ); worker `tpe-meeting-online` chạy; kho S3 ghi/đọc/xoá được từ máy HRM; site 200; webhook không chữ ký trả 401.
- "sửa 465" khi catalog-sync chỉ là dịch sort_order của 465 quyền đứng sau quyền mới.
- Nginx prod ĐÃ áp 08:10 (sao lưu `/root/hrm.eteksofts.com.bak_20261207_081002`). Gọi 1–1 thử thật đạt (call 870).
- App ĐÃ push `develop` `d8a21a87`, chưa build store.
- CÒN:
  1. Cấp quyền "Dùng meeting online" cho nhóm thử (user), rồi họp thử theo mục 4. Ghi âm là phần chưa kiểm: máy .104 (Egress) đẩy file lên S3 CMC.
  2. etekserver: thêm `proxy_set_header X-Forwarded-For $remote_addr;` vào mọi location proxy sang HRM của hrm.eteksofts.com. Chưa có thì prod vẫn thấy mọi người là 192.168.122.1. Claude không SSH được máy này.
  3. Tối 07/12: đọc vnstat + log LiveKit udp/tcp.
  4. App: thử điện thoại thật, build store, bảng trắng (GĐ5b).
- Ngoài luồng: prod có ~1.302 thư mục con trong `storage/framework/cache/data` do `erp_tpe` tạo, www-data không ghi được; mỗi ngày có 1 lỗi "Unable to create lockable file" từ trước. Chưa xử lý.

## 1. Quyền "Dùng meeting online" (`meeting.meeting_online.use`, phân hệ Meeting › Meeting online)
User chốt lại 07/12: quyền **chỉ chặn việc TẠO phòng**; phòng đã có thì ai được mời đều vào được.
- Có quyền: form Meeting (Online) có công tắc "Phòng họp HRM", lưu phiếu thì có phòng.
- Không quyền: không có công tắc, API cũng không tạo phòng. Phiếu đã có phòng thì vẫn thấy link, vào họp, chủ trì, nghe ghi âm như thường.
- Quyền xét theo công ty đang làm việc. Khách ngoài vào bằng link + chờ duyệt.

## 2. Việc trước khi chạy
| # | Vấn đề | Xử lý |
|---|---|---|
| V1 | Prod thấy mọi người là 1 IP `192.168.122.1` ⇒ giới hạn phòng chờ 20 lượt/phút tính chung | nginx real_ip (bước 5). Chưa kiểm etekserver có gửi X-Forwarded-For. Nhóm thử nhỏ thì chưa chặn |
| V2 | Kho file ghi âm + ảnh bảng trắng: `AWS_*` prod rỗng | dùng lại S3 CMC mà HRM đang lưu file đính kèm (`CmcS3Helper`), khai qua `MEETING_ONLINE_REC_S3_*`, prefix riêng |
| V3 | 3 job ghi âm/bảng trắng chung hàng với Whisper | ĐÃ SỬA: hàng `meeting_online`, cần worker riêng (bước 4) |
| V4 | Mẫu nginx webhook trong plan.md sai (404) | dùng mẫu ở bước 5 |

## 3. Các bước lên prod
1. Merge `origin/gop_db` vào nhánh, chạy lại test; merge nhánh vào `gop_db`, push 2 repo.
2. `.env` prod (sao lưu trước): `MEETING_ONLINE_MODE=all`, `MEETING_ONLINE_JOIN_BASE_URL=https://hrm.eteksofts.com`, `MEETING_ONLINE_RECORDING=true`,
   `MEETING_ONLINE_REC_S3_{KEY,SECRET,REGION,BUCKET,ENDPOINT,PREFIX}`. Mở `all` là an toàn vì chưa ai có quyền.
3. `bash ~/build_tpe.sh`: 4 migration dưới đây + thêm 1 quyền.
   - 2026_12_03_000001_create_meeting_online_tables (3 bảng mới)
   - 2026_12_04_000001_create_meeting_online_recordings_table (1 bảng mới)
   - 2026_12_07_000001_create_meeting_online_whiteboard_tables (3 bảng mới + cột ở bảng phòng họp)
   - 2026_12_07_000002_create_meeting_online_recording_files_table (1 bảng mới + cột ở bảng đoạn ghi)
4. Worker `tpe-meeting-online`: `queue:work meeting_ai --queue=meeting_online --sleep=3 --tries=1 --timeout=1800 --max-time=3600`, www-data, 1 tiến trình.
5. nginx site hrm.eteksofts.com (soạn script, user chạy), SAU bước 3:
   ```nginx
   set_real_ip_from 192.168.122.1;
   real_ip_header X-Forwarded-For;
   location = /api/v1/assign/chat/calls/livekit-webhook {
       include fastcgi_params;
       fastcgi_param SCRIPT_FILENAME $realpath_root/livekit-webhook.php;
       fastcgi_pass unix:/var/run/php/php8.1-fpm.sock;
   }
   ```
6. Cấp quyền cho nhóm thử ở màn Vai trò.

## 4. Thử trên prod
- [x] Gọi 1–1 một cuộc, kết thúc đúng (chung webhook).
- [ ] Tài khoản KHÔNG quyền: form không có công tắc; được mời vào phòng đã có thì vào được.
- [ ] Nhóm thử 3–5 người + 1 khách 4G: vào, duyệt khách, chat, chia sẻ màn hình.
- [ ] Ghi âm ⇒ file trên phiếu ⇒ gửi chuyển chữ (Whisper thật).
- [ ] Bảng trắng: trễ lưu nét, ảnh sau họp.
- [ ] Xem CPU .104 / hrm-app, vnstat, log.

## 5. Rút lui
- Gỡ quyền khỏi vai trò ⇒ không tạo thêm phòng (phòng đã có vẫn chạy); tắt hẳn: `MEETING_ONLINE_MODE=off` (có hiệu lực ngay, prod không dùng config cache — KHÔNG chạy `config:cache`). Dữ liệu giữ nguyên.
- Webhook / IP lỗi: trả nginx sao lưu + reload.

## 6. Sau đợt thử
- App: ĐÃ merge + push `develop` 07/12 (`d8a21a87`, 19 commit); 08/12 gộp thêm GĐ5b xem bảng trắng (`83ddc12e`); CHƯA build store. Mở rộng toàn công ty: chờ CMC trả lời băng thông.
