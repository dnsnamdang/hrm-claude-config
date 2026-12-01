# Khoá APNs cho gọi điện (VoIP iOS) — phương án tạo khoá mới

> 27/11/2026. BE cần khoá APNs để gửi push VoIP (iPhone tắt app / khoá máy vẫn đổ chuông). Code BE: `ApnsVoipSender` (xác thực
> bằng khoá .p8 + JWT), cấu hình `APNS_KEY_ID` / `APNS_TEAM_ID=54UWG4H5CH` / `APNS_KEY_PATH`. Không cần build lại app khi có khoá.

## Hiện trạng
- Khoá đang có: `TanPhatEtekPush` · Key ID `D5P4X6YF7F` · Team scoped (All topics) · Sandbox & Production · tạo 29/06/2022.
  Nút Download mờ (đã tải 1 lần năm 2022). File từng đặt ở `TPE_APP/app/ios/fastlane/AuthKey_D5P4X6YF7F.p8` (bị .gitignore `*.p8`)
  ⇒ nằm trên máy người build iOS bằng fastlane. Mac user không có.
- Tạo khoá mới: không thấy tuỳ chọn APNs ⇒ team đã chạm giới hạn số khoá APNs Apple cho phép.
- Khoá APNs thường đang gắn với Firebase (Cloud Messaging) để gửi thông báo iOS hiện nay của các app ⇒ THU HỒI NHẦM = mất thông báo iOS ngay.

## Bước 0 — kiểm kê (làm trước mọi phương án, không đổi gì)
1. developer.apple.com → Keys: ghi mọi khoá có dịch vụ APNs (tên · Key ID · ngày tạo · người tạo).
2. Firebase Console → từng project (TPE + các app/flavor khác dùng chung team Apple) → Project settings → Cloud Messaging →
   Apple app configuration → APNs Authentication Key: ghi Key ID đang dùng (hoặc ghi "dùng chứng chỉ .p12").
3. Hỏi lại người build iOS (fastlane) còn giữ `AuthKey_D5P4X6YF7F.p8` không — có thì DỪNG, dùng luôn (không cần khoá mới).
Kết quả: bảng "Key ID → đang dùng ở đâu".

## Phương án A — thu hồi khoá APNs KHÔNG còn dùng, tạo khoá mới (khuyến nghị nếu có khoá thừa)
Điều kiện: bước 0 thấy có khoá APNs không xuất hiện ở bất kỳ Firebase project / server nào.
1. Revoke khoá thừa đó.
2. Keys → + → tên `TPE-HRM-Call-2026`, tick APNs → Configure: Environment **Sandbox & Production**, Key restriction
   **Team scoped (All topics)** → Register → **Download ngay** `AuthKey_<KEYID>.p8` (chỉ tải được 1 lần).
3. Cất file: kho mật khẩu / Drive bảo mật công ty (≥ 2 nơi) + ghi chú Key ID, ngày tạo, dùng cho gì.
4. Claude: chép lên prod `/var/www/tpe/hrm-api/storage/app/apns/AuthKey.p8` (chủ erp_tpe, quyền 600, không commit) + `.env`
   `APNS_KEY_ID=<KEYID>` · `APNS_TEAM_ID=54UWG4H5CH` · `APNS_KEY_PATH=storage/app/apns/AuthKey.p8` → `queue:restart`.
5. Thử: iPhone tắt app / khoá máy ⇒ đổ chuông (nhóm B thu-may-that.md).
Ảnh hưởng: không gián đoạn gì (khoá thu hồi không dùng). Có thể dùng chính khoá mới cho Firebase sau này.

## Phương án B — chứng chỉ VoIP (.p12) theo bundle, không thu hồi khoá nào
Khi mọi khoá APNs đều đang dùng.
1. developer.apple.com → Certificates → + → **VoIP Services Certificate** → chọn App ID `com.tanphat.app` (lặp cho
   `com.tanphat.erp.hrm.app`, `com.tanphat.soft.app` nếu các bundle TPE đó dùng gọi điện) → tải .cer → xuất .p12 từ Keychain.
2. Sửa BE (cần user cho phép code): `ApnsVoipSender` thêm kiểu xác thực bằng chứng chỉ (HTTP/2 + client cert) theo bundle,
   cấu hình `APNS_VOIP_CERT_<bundle>`; test + deploy.
Ảnh hưởng: không gián đoạn; nhưng chứng chỉ hết hạn mỗi năm (phải gia hạn + thay trên server), mỗi bundle 1 chứng chỉ.

## Phương án C — thay khoá D5P4X6YF7F (đang dùng) bằng khoá mới
Khi không có khoá thừa và không muốn làm B.
1. Chọn giờ vắng (tối). Báo trước: thông báo iOS các app có thể chậm/mất vài phút.
2. Revoke `D5P4X6YF7F` → tạo khoá mới như A.2 → tải .p8.
3. Ngay lập tức: Firebase → từng project dùng D5P4X6YF7F → APNs Authentication Key → Upload khoá mới (Key ID + Team ID).
4. Cập nhật fastlane (`KEY_FILEPATH`) nếu quy trình build còn trỏ file cũ; cất .p8 như A.3; cấu hình server như A.4.
Ảnh hưởng: thông báo iOS của MỌI project dùng khoá cũ ngừng từ lúc revoke tới lúc upload khoá mới lên Firebase (vài phút nếu
làm liền tay); sai sót bước 3 ⇒ mất thông báo iOS kéo dài.

## Thứ tự đề xuất
Bước 0 → (còn file D5P4X6YF7F.p8) dùng luôn → (có khoá thừa) A → (không) B → C chỉ khi bắt buộc.

## Đã làm — 27/11/2026
- User thu hồi 1 khoá APNs của dự án khác, tạo khoá mới `GZX6V5WJ44` (file gốc user giữ: `~/Documents/DNSMEDIA/KEY_APN_APP/AuthKey_GZX6V5WJ44.p8`). `D5P4X6YF7F` giữ nguyên.
- Prod: `/var/www/tpe/hrm-api/storage/app/apns/AuthKey.p8` (erp_tpe 600); `.env` (bản cũ `.env.bak_truoc_apns_20261127`) APNS_KEY_ID=GZX6V5WJ44, APNS_TEAM_ID=54UWG4H5CH, APNS_KEY_PATH= ĐƯỜNG DẪN TUYỆT ĐỐI; queue:restart. Thử ký JWT từ cwd `/` ⇒ OK.
- Local wt-goi-dien/hrm-api: cùng khoá (storage/app/apns, gitignore) + .env tuyệt đối; local trỏ LiveKit prod để thử nhóm B.
- Còn mở (code): `ApnsVoipSender` dùng nguyên APNS_KEY_PATH với is_file() — đường dẫn tương đối phụ thuộc cwd của tiến trình ⇒ nên ghép base_path() khi không tuyệt đối.
