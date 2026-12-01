# Giải pháp kết nối Zalo cá nhân — NGHIÊN CỨU (21/11/2026)

> Bối cảnh: NVKD trao đổi với khách qua Zalo cá nhân ⇒ lịch sử phân tán (`de-xuat-lich-su-trao-doi-kh.md`).
> Chưa chốt, chưa đụng source.

## 1. Sự thật nền

- Zalo **không có API chính thức cho tài khoản cá nhân**. API chính thức chỉ có cho Zalo OA (nay thuộc Zalo Business Solutions) và Zalo Bot.
- **zBusiness** (tài khoản cá nhân trả phí, gói Pro ~1.990.000đ/năm theo báo chí): nhãn Business, danh bạ lớn hơn, trả lời tự động, gửi hàng loạt, QR — **không thấy có API**.
- Mọi sản phẩm "tích hợp Zalo cá nhân" (MISA SocialConnector, Zenify, OMICall kênh Zalo cá nhân, thư viện zca-js…) đều không nói cơ chế; thư viện mã nguồn mở cùng loại (zca-js) **giả lập Zalo Web** và tự cảnh báo có thể bị khoá tài khoản.
- Điều khoản Zalo (theo báo chí, chưa đọc văn bản gốc): cấm đăng nhập / dùng qua phần mềm bên thứ ba không được Zalo chấp thuận ⇒ có thể bị hạn chế hoặc vô hiệu hoá tài khoản.

## 2. Các phương án

### Nhóm A — chính thống (không vi phạm Zalo)

| # | Phương án | Giải quyết | Không giải quyết |
|---|---|---|---|
| A1 | **Zalo OA công ty + chuyển dần khách sang OA** (QR/link OA trên báo giá, email, chữ ký, NV mời khách quan tâm) | Tin nhắn tự về hồ sơ KH, NV nghỉ không mất | Khách quen nhắn người thật, chuyển chậm |
| A2 | **Tài khoản Zalo thuộc công ty** (SIM công ty cho từng NVKD, có thể nâng zBusiness) — quy định chỉ chăm khách bằng tài khoản này | NV nghỉ ⇒ bàn giao nguyên tài khoản + danh bạ + lịch sử | Lịch sử vẫn nằm trong Zalo, không về HRM |
| A3 | **Ghi nhận từ app TPE**: chia sẻ ảnh chụp / file / đoạn chat đã sao chép vào app ⇒ chọn KH ⇒ AI tóm tắt, tách việc hẹn | Có lịch sử trong HRM, tìm kiếm được | Phụ thuộc NV tự làm |
| A4 | **Chuyển tiếp vào OA nội bộ** (ý tưởng, CHƯA THỬ): NV quan tâm OA công ty, gặp tin/ảnh/file khách quan trọng thì bấm *Chuyển tiếp* tới OA ⇒ webhook OA (API chính thức) nhận ⇒ hệ thống hỏi gắn vào KH nào | Nhanh hơn A3 ngay trong Zalo, dùng API chính thức | Vẫn phụ thuộc NV; phải thử xem tin chuyển tiếp có giữ người gửi gốc / giờ gốc không |

### Nhóm B — không chính thống (đồng bộ tự động toàn bộ chat)

| # | Phương án | Rủi ro |
|---|---|---|
| B1 | Mua qua nhà cung cấp (MISA, Zenify, OMICall…) | Có thể bị Zalo hạn chế/khoá TK ⇒ mất cả danh bạ khách; dữ liệu chat qua bên thứ ba; mỗi TK thường chỉ 1 phiên web (NV mở Zalo Web là đứt) |
| B2 | Tự dựng bằng thư viện giả lập (zca-js) | Như B1 + tự gánh khi Zalo đổi giao thức; KHÔNG khuyên |

Pháp lý chung của nhóm B: hệ thống đọc **toàn bộ** tin nhắn của tài khoản (cả chuyện riêng của NV và tin của khách) ⇒ phải có đồng ý theo Luật BVDLCN 2025. Chỉ cân nhắc trên tài khoản Zalo **thuộc công ty** (A2), không gắn vào tài khoản cá nhân thật của NV.

## 3. Khuyến nghị

1. **A2 ngay** (quy định + SIM công ty) — rẻ, chặn được rủi ro lớn nhất "NV nghỉ mang khách đi".
2. **A1 + A3** làm cùng màn Lịch sử trao đổi (Lớp 1 đã chốt) — dữ liệu về HRM bằng đường chính thống.
3. **A4** thử nhanh khi có OA (không cần code: OA + webhook.site, chuyển tiếp vài tin xem dữ liệu nhận được).
4. **B1** chỉ thử nghiệm nếu kinh doanh bắt buộc đồng bộ tự động: 1–2 tài khoản Zalo công ty, nhà cung cấp có hợp đồng cam kết dữ liệu, chấp nhận rủi ro khoá TK bằng văn bản.

## Câu cần user chốt
- Có đồng ý cấp SIM / tài khoản Zalo công ty cho NVKD không (A2)?
- Công ty đã có Zalo OA chưa (A1/A4)?
- Có chấp nhận thử nghiệm nhóm B trên tài khoản công ty không?

## Nguồn
- zca-js (cảnh báo khoá TK): https://npmjs.com/package/zca-js · OpenClaw Zalo Personal: https://docs.openclaw.ai/vi/channels/zalouser
- Điều khoản / khoá TK (báo chí): https://cafef.vn/thao-tac-co-the-khien-tai-khoan-zalo-cua-ban-bi-khoa-vinh-vien-188260910160926853.chn · https://dienthoaivui.com.vn/zalo-bi-vo-hieu-hoa
- zBusiness: https://didongviet.vn/dchannel/tai-khoan-business-zalo/ · https://fptshop.com.vn/tin-tuc/thu-thuat/cach-dang-ky-dung-thu-zalo-business-mien-phi-160320
- Zalo OA API / ZBS: https://vihatsolutions.com/tin-cong-nghe/zalo-official-api/
- MISA Zalo cá nhân: https://amis.misa.vn/69068/zalo-crm/ · Zenify: https://zenify.vn/platforms/zalo-ca-nhan
