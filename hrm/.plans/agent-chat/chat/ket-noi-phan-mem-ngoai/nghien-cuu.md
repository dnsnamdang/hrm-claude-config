# Chat — kết nối với phần mềm gọi / nhắn tin khác — NGHIÊN CỨU (21/11/2026)

> Trạng thái: NGHIÊN CỨU, chưa chọn hướng, chưa thiết kế, chưa đụng source.
> Liên quan: `../goi-thoai-video/de-xuat.md` (gọi thoại/video TỰ DỰNG — 14/11 lưu làm sau).
> Nguyên tắc nền: 1.000–2.000 người, đa nền tảng (web + app Flutter + desktop) ⇒ mọi kết nối đặt ở BE.

## 0. Hiện trạng code (đã grep hrm-api, hrm-client, ERP — 21/11)

Chưa có tích hợp thật với phần mềm nhắn tin/gọi nào. Chỉ có:
- `Human/Entities/Department.php`: ô `zalo` (link nhóm Zalo của phòng, nhập tay).
- `Training/Entities/Course.php`: hình thức học `zoom` / `zalo` (nhãn, không gọi API).
- ERP `layouts/app.blade.php`: nạp `sp.zalo.me/plugins/sdk.js` (nút chia sẻ Zalo).

## 1. "Kết nối" có thể hiểu theo 5 hướng — khác hẳn nhau về giá trị và chi phí

| # | Hướng | Ví dụ | Đối tượng |
|---|---|---|---|
| A | **Đẩy thông báo ra ngoài** | Có tin/@nhắc/nhiệm vụ mới ⇒ nhắn qua Zalo OA / Telegram / Teams cho NV chưa mở HRM | Nội bộ |
| B | **Kéo tin khách hàng vào HRM** (hộp thư đa kênh) | Khách nhắn Zalo OA / Facebook công ty ⇒ hiện trong Chat HRM, gắn KH CRM, giao NVKD trả lời | Khách hàng |
| C | **Họp/gọi qua phần mềm có sẵn** | Nút "Họp Google Meet / Zoom / Teams" trong nhóm chat hoặc meeting ⇒ tự tạo link, gửi vào nhóm | Nội bộ + khách |
| D | **Gọi điện thoại thật cho khách** (tổng đài) | Bấm SĐT ở hồ sơ KH ⇒ gọi qua tổng đài VoIP, ghi âm + lịch sử vào CRM/chat | NVKD, CSKH |
| E | **Đồng bộ 2 chiều nhóm chat nội bộ ↔ nhóm Zalo cá nhân** | Tin ở nhóm HRM hiện ở nhóm Zalo và ngược lại | Nội bộ |

## 2. Khả năng từng nền tảng (tra 21/11/2026)

| Nền tảng | API chính thức | Chi phí | Ràng buộc chính |
|---|---|---|---|
| **Zalo cá nhân / nhóm Zalo** | **KHÔNG có** | — | Thư viện không chính thức (zca-js…) giả lập Zalo Web; chính README ghi rủi ro **khoá tài khoản**; 1 tài khoản chỉ 1 phiên nghe ⇒ **loại hướng E với Zalo** |
| **Zalo OA** (Official Account) | Có — OpenAPI gửi/nhận tin theo `user_id` + webhook | Gói OA từ 1/6/2026: Cơ bản miễn phí nhưng **thường không có API**; nguồn đại lý ghi cần gói **Tăng trưởng** (~3,5tr/năm) trở lên — **phải đối chiếu zalo.solutions** | Chỉ nhắn người đã **quan tâm OA**; tin Tư vấn **miễn phí trong 48h** từ lần tương tác cuối, ngoài khung ~55đ/tin; nguồn bên thứ ba ghi OpenAPI chỉ gửi được trong **7 ngày** từ tương tác cuối (chưa kiểm tài liệu gốc) |
| **Zalo ZNS** | Có — gửi theo SĐT, mẫu phải được Zalo duyệt | Tính phí từng tin (vài trăm đ — chưa tìm thấy bảng giá chính thức 2026) | Hợp thông báo **khách hàng** (đơn, lịch hẹn), không hợp chat nội bộ |
| **Telegram Bot** | Có, mở hoàn toàn, 2 chiều, vào được nhóm | Miễn phí | Ít người VN dùng trong công việc ⇒ giá trị thấp ở TPE |
| **Microsoft Teams** | Có (Graph / Bot Framework) | Cần công ty có Microsoft 365 | Gửi tin chat qua Graph chỉ quyền **uỷ quyền** (thay mặt người dùng); app tự gửi phải làm **bot**; giới hạn ~1 tin/giây/hội thoại |
| **Google Meet** | Có — `POST /v2/spaces` trả link họp | Cần Google Workspace | Chỉ tạo/quản lý phòng, không nhúng gọi vào HRM |
| **Zoom** | Có — Server-to-Server OAuth tạo meeting (kiến thức sẵn, chưa tra lại 21/11) | Cần tài khoản Zoom trả phí (bản free giới hạn 40 phút) | Như Meet |
| **Stringee / tổng đài VoIP VN** | Có — Voice/Video API, PCC tích hợp CRM | Theo báo giá (phút gọi + đầu số); HubSpot ghi PCC API ~US$5,27/tháng/người (giá 08/2025) | Cần đầu số; ghi âm có lưu trữ tính phí |

## 3. Đánh giá từng hướng

- **A. Đẩy thông báo ra ngoài** — App TPE + FCM đã có push, web có thông báo ⇒ giá trị chỉ là với người **chưa cài app**. Kênh hợp lý duy nhất ở VN là Zalo OA, nhưng mỗi NV phải quan tâm OA + liên kết tài khoản, và vướng khung 48h / 7 ngày ⇒ tin chủ động gửi lâu sau tương tác cuối sẽ tốn phí hoặc không gửi được. **Không khuyên làm**, trừ khi việc đẩy cài app thất bại.
- **B. Hộp thư khách hàng đa kênh** — giá trị kinh doanh cao nhất (gắn với CRM/KH/NVKD đã có), Zalo OA làm đúng việc này (khách nhắn trước ⇒ trong khung 48h trả lời miễn phí). Khối lượng lớn: hộp thư chung, phân công, trạng thái, gắn KH theo SĐT, lịch sử. Có thể thêm Facebook Messenger cùng khuôn. Nên là **phân hệ riêng**, không trộn vào chat nội bộ.
- **C. Tạo link họp Meet/Zoom/Teams** — rẻ, nhanh (1–2 ngày/nền tảng), không vận hành máy chủ media; tận dụng tab Meeting trong nhóm (GĐ9). Là **giải pháp tạm** trước khi tự dựng gọi thoại/video (`goi-thoai-video/de-xuat.md` PA1 LiveKit). Điều kiện: công ty đang dùng Google Workspace / Zoom / M365.
- **D. Tổng đài gọi khách** — hợp nếu TPE có đội CSKH/NVKD gọi nhiều; có chi phí thuê bao + phút gọi; nên hỏi Stringee/OMICall báo giá. Gắn vào hồ sơ KH + lịch sử chăm sóc.
- **E. Đồng bộ nhóm Zalo** — **không làm được chính thống** (Zalo cá nhân không có API). Với Telegram/Teams thì làm được nhưng ít giá trị ở TPE.

## 4. Khung kỹ thuật chung (nếu làm A/B/C/D)

- Module BE riêng (vd `Modules/Integration`), web/app/desktop không gọi thẳng bên ngoài.
- Bảng cấu hình kênh **theo công ty** (token/secret mã hoá, hạn token, người cài) — mỗi công ty có OA/tài khoản riêng.
- Bảng liên kết tài khoản ngoài theo NV/KH: `kenh`, `external_user_id`, `lien_ket_luc` (Zalo OA cần bước liên kết qua link/QR có mã một lần).
- Gửi ra: queue riêng (như `chat-push`), gom lô, giới hạn tốc độ theo kênh, ghi log từng tin (trạng thái, phí), tôn trọng "tắt thông báo".
- Nhận vào: webhook có kiểm chữ ký, chống trùng theo `message_id` ngoài, đẩy vào hội thoại qua socket sẵn có.
- Token OA hết hạn ⇒ job tự làm mới + cảnh báo người cài.

## 5. Câu cần user chốt trước khi thiết kế

1. Mục đích chính là gì: A (thông báo NV) · B (khách hàng nhắn Zalo OA) · C (họp Meet/Zoom) · D (tổng đài) — có thể chọn nhiều, xếp thứ tự.
2. Công ty đang dùng: Zalo OA (đã xác thực? gói nào?) · Google Workspace · Zoom trả phí · Microsoft 365 · tổng đài nào?
3. Nếu chọn C: có còn muốn tự dựng gọi thoại/video (LiveKit) về sau không — quyết định C là giải pháp tạm hay lâu dài.

## Nguồn (tra 21/11/2026)
- Zalo OA chính sách gửi tin: https://oa.zalo.me/home/resources/news/thong-bao-chinh-sach-gui-tin-va-quy-dinh-phi-gui-tin_1433049880779375099
- Tin Tư vấn: https://oa.zalo.me/home/documents/guides/tin-tu-van
- Bảng giá OA (chính thức): https://zalo.solutions/oa/pricing?id=faq_3
- Bảng giá gói 2026 (đại lý, cần đối chiếu): https://vihatsolutions.com/tin-cong-nghe/zalo-oa-bang-gia/ · https://quasa.io/vi/media/chon-goi-zalo-oa-the-nao-khi-api-chi-mo-tu-tang-truong
- zca-js (cảnh báo khoá TK): https://npmjs.com/package/zca-js
- Graph gửi tin Teams: https://learn.microsoft.com/nb-no/graph/api/chat-post-messages?view=graph-rest-1.0
- Google Meet API spaces: https://developers.google.com/workspace/meet/api/guides/meeting-spaces
- Stringee trên HubSpot: https://ecosystem.hubspot.com/marketplace/listing/stringee-phone-222149
