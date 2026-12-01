# So sánh nhà cung cấp tổng đài — để xin báo giá (21/11/2026)

> User chốt 21/11: công ty CHƯA có tổng đài ⇒ chọn nhà cung cấp mới. Làm Lớp 1 + Lớp 2 cùng lúc (`de-xuat-lich-su-trao-doi-kh.md`).
> Thông tin tra web 21/11, CHƯA hỏi trực tiếp nhà cung cấp — giá phải lấy theo báo giá chính thức.

## 1. Bảng so sánh

| Tiêu chí | OMICall (ViHAT) | Stringee | CareSoft |
|---|---|---|---|
| Giá công khai | Có: Contact Center **200.000đ/người/tháng**, Omni Channel 220.000đ; tối thiểu 5 người, trả theo kỳ 6 tháng; phí thiết lập 800.000đ (≤5 người) — trang chính thức, hiệu lực 12/01/2026 | **Không** công khai, báo giá riêng (1 báo giá tham khảo của DN khác: ~13,9tr/6 tháng, chưa VAT) | **Không** tìm thấy |
| Cước gọi ra di động | Chưa có số — phải hỏi | Phải hỏi | Phải hỏi |
| App gọi trên điện thoại cho NV | Có (OMICall Contact Center, iOS/Android: gọi 4G/wifi, ghi chú cuộc gọi, giám sát NV) | Có app StringeeX (chưa kiểm chi tiết) | Chưa xác nhận; tài liệu đối tác ghi chỉ đăng nhập **1 thiết bị** (web hoặc app) |
| Ghi âm | Có | Có (bật qua answer_url `record=true`) | Có |
| Webhook đẩy cuộc gọi về hệ thống mình | Có (https, cấu hình trong trang quản trị) | Có (PCC event — chưa đọc chi tiết) | Có: sự kiện cuộc gọi vào realtime + kết thúc cuộc gọi |
| SDK Flutter (nhúng gọi vào app TPE) | Có `omicall_flutter_plugin` (cần tài khoản Maven do OMI cấp) | Có `stringee_plugin` | Không thấy |
| Gọi từ web (click-to-call) | Có (tiện ích Chrome, SDK web) | Có (WebRTC SDK) | Có (Voice API WebRTC) |
| Ghi chú khác | Có thêm kênh Zalo cá nhân trong app — **cách kết nối chưa rõ, phải hỏi** (nghi không chính thức) | Thiên về API cho dev tự dựng | API khách hàng V1 ngừng sau 02/09/2026, dùng V2 |

## 2. Hai cách kết nối vào hệ thống

1. **NV dùng app của nhà cung cấp, hệ thống nhận webhook** (KHUYÊN làm trước) — ít code: chỉ API nhận webhook ⇒ khớp SĐT với KH ⇒ ghi lịch sử + link ghi âm; nút "Gọi" trên web/app mở app tổng đài. NV dùng 2 app (TPE + tổng đài).
2. **Nhúng gọi vào app TPE bằng SDK Flutter** — 1 app duy nhất, nhưng phải tự làm đổ chuông khi tắt app (iOS CallKit + VoIP push) — phần khó nhất như đã nêu ở `../goi-thoai-video/de-xuat.md` GĐ2. Để giai đoạn sau, chỉ khi cách 1 chạy ổn.

## 3. Câu hỏi gửi nhà cung cấp khi xin báo giá

1. Giá/người/tháng, số người tối thiểu, kỳ thanh toán, phí thiết lập, VAT.
2. Đầu số: loại (di động ảo / cố định / 1800-1900), phí đầu số, có cho mỗi NV 1 số riêng không.
3. Cước gọi ra di động / cố định theo phút, block tính cước; gọi nội bộ có miễn phí không.
4. App điện thoại: iOS + Android, đổ chuông khi tắt app, đăng nhập đồng thời web + app được không.
5. Ghi âm: mặc định bật, thời gian lưu miễn phí, phí lưu thêm, tải file qua API được không, có lời thông báo ghi âm đầu cuộc gọi (Luật BVDLCN 2025).
6. Webhook: những sự kiện nào (bắt đầu, kết thúc, nhỡ, ghi âm sẵn sàng), dữ liệu gửi kèm (SĐT, máy lẻ, thời lượng, link ghi âm), có ký xác thực không, có gửi lại khi lỗi không.
7. API tra lịch sử cuộc gọi (để đồng bộ bù khi webhook rớt).
8. Kênh Zalo cá nhân (nếu có): kết nối bằng cách nào, Zalo có cho phép chính thức không.
9. Dữ liệu lưu ở đâu (trong nước?), hợp đồng xử lý dữ liệu cá nhân.
10. Dùng thử miễn phí bao lâu.

## Nguồn
- OMICall bảng giá: https://omicall.com/en/bang-gia/ · https://omicall.com/bang-gia-dich-vu-omicall/ · webhook https://api.omicall.com/webhooks/overview · app https://apps.apple.com/us/app/-/id1588489273 · Flutter https://pub.dev/packages/omicall_flutter_plugin
- Stringee: https://software-listing.com/tools/stringee · PCC https://developer.stringee.com/docs/getting-started-programmable-call-center-api · Flutter https://pub.dev/documentation/stringee_plugin/latest/ · báo giá tham khảo https://www.scribd.com/document/980866329/Stringee-Orgalife-Bao-Gia-Ph%E1%BA%A7n-M%E1%BB%81m-T%E1%BB%95ng-%C4%90ai-TT-6-Thang
- CareSoft: webhook https://docs.caresoft.vn/danh-muc/webhook · Voice API https://docs.caresoft.vn/danh-muc/tich-hop-thoai/tich-hop-kenh-thoai-tren-ung-dung-web-voice-api · 1 thiết bị https://novaon-tech.gitbook.io/oncustomer/iii.-ket-noi-da-kenh/13.-tong-dai-caresoft

## 4. Đơn vị có API để TEST (tra 21/11 — user: "chưa đi sâu thiết kế, tìm đơn vị có api test")

| | Stringee | OMICall | CareSoft |
|---|---|---|---|
| Tự đăng ký online | **Có** — developer.stringee.com/account/register, nút "Start 30-Day Free Trial" | **Có** — sso.omicrm.io/register ("Start free trial") hoặc form tư vấn | Không thấy — tài khoản admin do CareSoft cấp ⇒ qua sales |
| Dùng thử | **30 ngày miễn phí**; gói Free 1.500 phút thoại; không thấy yêu cầu thẻ | Có nút dùng thử, **không ghi thời hạn**; đầu số dùng thử hết hạn thì tự ngừng (tài liệu đối tác PushSale) | — |
| Test không cần mua số | Gọi app ↔ app | Chưa rõ | — |
| Gọi ra số di động thật | Phải mua số tại developer.stringee.com/number (giá chưa thấy) | Đầu số OMI cấp | — |
| Webhook | Event URL: created/started/ringing/answered/ended (+duration, endCallCause); ghi âm: POST `recording_url` (tải kèm header `X-STRINGEE-AUTH`), lưu 30 ngày, mp3/wav | Webhook kết thúc cuộc gọi: `transaction_id`, `phone_number`, `direction`, `duration`, `answer_sec` (=0 ⇒ nhỡ), `recording_file_url`, `sip_user`/extension; + sự kiện realtime create/ringing/answered/hangup; có `send_num_retry`; **không thấy chữ ký xác thực** | Có (sự kiện cuộc gọi vào + kết thúc) |
| API lịch sử cuộc gọi (đồng bộ bù) | Chưa đọc | **Có** `POST /api/v3/call-transaction/search` (header `x-api-key`, lọc theo SĐT, máy lẻ, ngày) | Có REST lịch sử tương tác |
| Click-to-call từ hệ thống | Tự dựng bằng SDK + answer_url | **Có** `POST /api/click2call` (extension + hotline + SĐT khách; gọi máy NV trước rồi nối khách) | Voice API |
| Giá công bố | Standard $660/năm (11.111 phút), vượt $0,0066/phút, **chưa gồm phí nhà mạng**; ghi âm thoại miễn phí | 200.000đ/người/tháng (≥5 người, kỳ 6 tháng) | — |
| Lưu ý | Thiên về API cho dev tự dựng tổng đài; ít "sẵn" cho NVKD | Sát mô hình "tổng đài cho NVKD" (app NV + click2call + lịch sử); tài liệu API ví dụ host staging, ghi "Last Updated 25/04/2021" ⇒ hỏi host production khi đăng ký | Không tự test được |

**Khuyên test song song Stringee + OMICall** (đều tự đăng ký được). Cách test không cần viết code: trỏ webhook vào một URL hứng thử (vd webhook.site) ⇒ gọi thử vài cuộc ⇒ xem đúng dữ liệu gửi về (SĐT, thời lượng, ghi âm, cuộc nhỡ). Sau đó mới viết API nhận webhook (hỏi riêng trước khi đụng source; URL nhận phải https công khai — local cần tunnel).

Nguồn thêm: https://stringee.com/en/pricing-call · https://developer.stringee.com/docs/server/call-events · https://developer.stringee.com/docs/server/event-url-and-answer-url · https://developer.stringee.com/docs/record-call · https://api.omicall.com/webhooks/call-hooks · https://api.omicall.com/omicall-api/call-transaction/v2 · https://api.omicall.com/omicall-api/click-to-call.md · https://api.omicall.com/omicall-api/overview

## 5. Zenify (zenify.vn) — tra 21/11 theo yêu cầu user

- **Là gì**: nền tảng CXM trọn gói (hộp thư đa kênh + CRM + tổng đài + AI), KHÔNG phải nhà cung cấp API cho dev tự dựng. Pháp nhân theo ITviec: Công ty Cổ phần Giải pháp Công nghệ Zenify (MST chưa tìm thấy; chân trang ghi "Zenify Holdings"); VP Hà Nội 4 Phạm Tuấn Tài (Cầu Giấy), TP.HCM Bcons Tower II. Khách tự nêu: Pico, MediaMart, Vianco Group… (số liệu "500+" vs "200+" doanh nghiệp mâu thuẫn giữa 2 trang).
- **Kênh**: Zalo OA, **Zalo cá nhân** (trang riêng, không nói cách kết nối chính thức hay không, không cảnh báo rủi ro khoá TK), Facebook, Instagram, TikTok, WhatsApp, Shopee, livechat, email.
- **Tổng đài**: đầu số Voice Brandname, 1800/1900; nghe gọi trên trình duyệt, SIP/IP Phone; ghi âm mọi cuộc; click-to-call từ hồ sơ KH; popup cuộc gọi đến; giám sát nghe lén. Không nói hạ tầng của ai; app di động cho NV chưa rõ (có module "Mobile App" trong mọi gói, chưa đọc chi tiết).
- **Tích hợp**: chỉ ghi chung "API mở đồng bộ ERP/BI", "Webhook cho workflow" — **không có tài liệu API công khai**, không có cổng developer.
- **Dùng thử**: KHÔNG tự đăng ký; đặt demo 20–30 phút qua sales; quảng cáo khởi động kênh đầu trong 48h.
- **Giá**: không công bố; báo giá theo số agent, sản lượng chat/gọi, ZNS/SMS, add-on AI; thoại tính theo phút/nhà mạng/đầu số.
- **Bảo mật**: chỉ nêu phân quyền, audit log, mã hoá; không nêu nơi đặt dữ liệu, quyền sở hữu dữ liệu, tuân thủ Luật BVDLCN.
- **Đánh giá cho bài toán TPE**: Zenify thay thế cả màn lịch sử trao đổi bằng phần mềm của họ ⇒ dữ liệu KH nằm ở Zenify, phải kéo về HRM qua API chưa có tài liệu. Hợp nếu muốn mua sẵn; không hợp nếu muốn lịch sử nằm trong HRM. Không test API tự do được.
- **Hỏi sales nếu đặt demo**: (1) Zalo cá nhân kết nối bằng cơ chế gì, Zalo có cho phép không, rủi ro khoá TK; (2) tài liệu API + webhook: lấy/đẩy lịch sử cuộc gọi + chat theo KH, xác thực, giới hạn; (3) tổng đài hạ tầng của ai, app NV trên điện thoại, lưu ghi âm bao lâu/ở đâu; (4) có tài khoản dùng thử không; (5) giá theo agent + phút + ZNS; (6) cam kết dữ liệu bằng văn bản (nơi lưu, sở hữu, xuất toàn bộ khi ngừng dùng).

Nguồn: https://zenify.vn/ · https://zenify.vn/pricing · https://zenify.vn/products/helpdesk · https://zenify.vn/platforms/zalo-ca-nhan · https://zenify.vn/solutions/cloud-contact-center · https://zenify.vn/security-integrations · https://zenify.vn/contact · https://zenify.vn/about · https://itviec.com/companies/cong-ty-co-phan-giai-phap-cong-nghe-zenify

## 6. MISA AMIS CRM — tra 21/11 theo yêu cầu user

- **Là gì**: phần mềm CRM + DMS (phân phối, đi tuyến) hoàn chỉnh của MISA — một hệ quản lý KH THỨ HAI song song với KH trong HRM.
- **Giá (trang bảng giá, không ghi ngày)**: Starter 425.000đ/tháng (5 người) · Standard 850.000đ (10 người) · **Professional 1.050.000đ (10 người)** · Enterprise 1.200.000đ (10 người) ≈ 85–120k/người/tháng; theo tóm tắt trả tối thiểu 12 tháng, thêm người theo gói 3. Trang app mobile lại ghi 80/100/120k/người ⇒ phải hỏi lại. **Zalo OA, Voice IP, API chỉ có từ gói Professional.**
- **Zalo**: Zalo OA tối đa 20 tài khoản, tin lưu về hồ sơ KH, phân công hội thoại. **Zalo cá nhân**: có tính năng (qua "SocialConnector", tối đa 20 tài khoản, tìm KH theo SĐT, kết bạn) — KHÔNG nói cơ chế, KHÔNG nói Zalo có cho phép không, chưa xác nhận lịch sử chat cá nhân có về hồ sơ KH.
- **Tổng đài**: không có tổng đài riêng, kết nối tổng đài đối tác: **Stringee, CMC, OMICall, VOIP24h, FPT OnCall** (danh sách của tính năng AI tóm tắt cuộc gọi MISA AVA — có thể chưa đủ). Tự ghi nhật ký cuộc gọi vào KH.
- **Lịch sử tương tác**: "lưu toàn bộ lịch sử tương tác: gọi điện, nhắn tin, phản hồi, giao dịch"; app mobile: quét danh thiếp, check-in vị trí, báo giá/đơn hàng; không thấy gọi trực tiếp từ app.
- **API**: chỉ ghi "hỗ trợ kết nối qua API" (gói Professional). **Không có tài liệu API công khai** (developer.misa.vn chỉ có tiêu đề, không nội dung); không thấy webhook.
- **Dùng thử**: **tự đăng ký** (amis.misa.vn/ld/dung-thu-misa-amis-crm), ~15 ngày (trang CRM), không cần thẻ; có demo 1-1.
- **Bảo mật**: ISO 27001:2022, ISO 27017, CSA STAR (theo tóm tắt trang giá); không nêu nơi đặt máy chủ.
- **Đánh giá cho TPE**: mạnh và rẻ, nhưng là CRM riêng ⇒ KH, dự án TKT, giải pháp, meeting, báo giá đang nằm ở HRM/ERP sẽ tách làm 2 nơi — **ngược mục tiêu "gom dữ liệu về 1 chỗ"**, trừ khi đồng bộ 2 chiều qua API (chưa có tài liệu). Điều hữu ích: MISA chọn Stringee + OMICall làm đối tác tổng đài ⇒ khẳng định 2 nhà này là hướng phổ biến, khớp hướng test ở mục 4.
- **Hỏi MISA nếu cân nhắc**: (1) giá gói hay giá/người; (2) tài liệu API: đọc/ghi KH, hoạt động, cuộc gọi, có webhook không; (3) Zalo cá nhân kết nối bằng gì, lịch sử chat có về hồ sơ KH không, Zalo có cho phép không; (4) nơi lưu dữ liệu, xuất toàn bộ khi ngừng dùng.

Nguồn: https://amis.misa.vn/bang-gia-phan-mem-misa-amis-crm/ · https://amis.misa.vn/phan-mem-crm-amis · https://amis.misa.vn/quan-ly-data/ · https://amis.misa.vn/69068/zalo-crm/ · https://amis.misa.vn/294627/quan-ly-zalo-nhan-vien/ · https://amis.misa.vn/crm-mobile-app/ · https://amis.misa.vn/ld/dung-thu-misa-amis-crm · https://amis.misa.vn/?p=162747 · https://developer.misa.vn/

### 6a. Tính năng MISA AMIS CRM theo gói (trang bảng giá; dấu ✓ là ảnh ⇒ phân gói là SUY LUẬN theo thứ tự ô)

S = Starter · St = Standard · P = Professional · E = Enterprise

| Nhóm | Tính năng | Gói |
|---|---|---|
| KH – Bán hàng | Quản lý dữ liệu KH · nhận KH từ webform · **lưu lịch sử chăm sóc** · cơ hội bán hàng · báo giá, đơn hàng, đề nghị xuất HĐ · tra tồn kho, công nợ · chính sách giá · quản lý sales + giao/giám sát KPI · báo cáo bán hàng · app mobile | S trở lên |
| | Quản lý chào bán hàng | Mâu thuẫn (S có/không) |
| Kênh phân phối | Sell-in/sell-out, NPP · **sales đi tuyến** (check-in vị trí, bản đồ) · khuyến mại + đánh giá hiệu quả | St trở lên |
| Tự động hoá | Tự động phê duyệt, quy trình, ghi nhận doanh số · chấm điểm + phân bổ KH tiềm năng | P trở lên |
| Đa kênh | Đồng bộ KH/đơn từ PM bán hàng đa kênh · **Zalo OA, mạng xã hội** · email marketing, SMS Brandname, Zalo ZNS · **Voice IP (tổng đài)** · **API** | P trở lên |
| Chăm sóc tự động | Kịch bản chăm sóc qua email/ZNS/SMS · tự tạo nhiệm vụ | P trở lên |
| TMĐT – vận chuyển | Cổng đặt hàng cho NPP · đồng bộ đơn sàn TMĐT · trạng thái giao hàng | P trở lên |
| Hậu mãi | Theo dõi bảo hành/bảo trì · thẻ chăm sóc chủ động · báo cáo tự thiết lập | E |
| | Ticket hỗ trợ sau bán | Mâu thuẫn (mọi gói hay chỉ E) |
| AI (MISA AVA) | Phân tích kinh doanh, phân tích KH tiềm năng, **tóm tắt cuộc gọi** (Stringee/CMC/OMICall/VOIP24h/FPT OnCall), báo cáo nhanh, email chào hàng, quét biển hiệu | Không có trong bảng gói ⇒ hỏi MISA |

Nguồn: https://amis.misa.vn/bang-gia-phan-mem-misa-amis-crm/ · https://amis.misa.vn/phan-mem-crm-amis · https://amis.misa.vn/quan-ly-data/ · https://amis.misa.vn/crm-mobile-app/ · https://amis.misa.vn/crm-ai-agent/
