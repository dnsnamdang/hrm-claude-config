# Lịch sử trao đổi khách hàng tập trung — ĐỀ XUẤT (21/11/2026)

> Bài toán user nêu 21/11: NVKD liên hệ khách bằng **Zalo cá nhân + gọi điện cá nhân** ⇒ dữ liệu phân tán, NV nghỉ là mất.
> Muốn quản lý lịch sử trao đổi khách hàng ngay trong phần mềm.
> Nghiên cứu nền: `nghien-cuu.md` (cùng folder). Trạng thái: ĐỀ XUẤT, chưa chốt, chưa đụng source.

## 1. Hiện trạng (đọc origin/gop_db 3de9d5ada, 21/11)

- Hồ sơ KH `/assign/customers` có lịch sử **sửa hồ sơ** (`CustomerHistoryService`), KHÔNG phải lịch sử liên hệ.
- Meeting có gắn khách hàng (meeting KH, dự án TKT, hợp đồng) ⇒ là 1 nguồn "đã trao đổi" có sẵn.
- **Chưa thấy** bảng nhật ký cuộc gọi / tin nhắn / lần liên hệ khách (grep migration + Entities theo care/contact/call/activity). Chưa rà hết module CRM cũ (`Modules/CRM`) ⇒ "chưa kiểm xong" phần đó.

## 2. Ràng buộc thực tế

| Kênh | Tự động thu về được không | Lý do |
|---|---|---|
| Zalo **cá nhân** | **Không** (chính thống) | Zalo không có API cho tài khoản cá nhân. Công cụ "tích hợp Zalo cá nhân" trên thị trường dùng cách không chính thức (giả lập Zalo Web) ⇒ rủi ro khoá tài khoản, mất kết nối khi NV mở Zalo Web |
| Gọi bằng **SIM cá nhân** | **Không** | iOS không cho app đọc nhật ký cuộc gọi; Android: Google Play chỉ cho app là trình gọi mặc định xin quyền `READ_CALL_LOG` |
| Gọi qua **tổng đài VoIP** (OMICall, Stringee, CareSoft…) | **Có** | App gọi trên điện thoại + đầu số công ty, webhook đẩy cuộc gọi + file ghi âm về hệ thống |
| **Zalo OA** công ty | **Có** | OpenAPI + webhook; khách nhắn trước ⇒ trả lời miễn phí trong 48h |
| Meeting KH | Có sẵn | Đã gắn KH |

Pháp lý: Luật Bảo vệ DLCN 91/2025/QH15 (hiệu lực 01/01/2026) cấm ghi âm cuộc gọi khi chưa có đồng ý ⇒ tổng đài phải có lời thông báo ghi âm đầu cuộc gọi.

## 3. Đề xuất — 3 lớp, làm dần

### Lớp 1 — "Nhật ký liên hệ" trên hồ sơ KH + ghi nhận nhanh (không phụ thuộc bên ngoài) — KHUYÊN LÀM TRƯỚC
- Tab **Lịch sử trao đổi** trên hồ sơ KH: dòng thời gian gộp mọi nguồn (ghi nhận tay, meeting KH, sau này cuộc gọi tổng đài + Zalo OA), lọc theo kênh / NV / khoảng ngày.
- App TPE: ở hồ sơ KH / người liên hệ bấm **Gọi** hoặc **Zalo** ⇒ app mở trình gọi / `zalo.me/<SĐT>` và ghi nhận "đã liên hệ lúc…"; quay lại app hiện sheet ghi nhanh: kết quả, nội dung, hẹn lần sau (tạo nhắc việc).
- **Chia sẻ vào app**: chụp đoạn chat Zalo / file khách gửi ⇒ Chia sẻ ⇒ TPE ⇒ chọn KH ⇒ lưu vào lịch sử. Agent AI đọc ảnh, tóm tắt nội dung để tìm kiếm được (tuỳ chọn).
- Quản lý: báo cáo **KH lâu không ai liên hệ**, số lần liên hệ theo NVKD; Agent trả lời "lần cuối trao đổi với KH X là gì".
- Hạn chế: phụ thuộc NV tự ghi; không có bằng chứng tự động.

### Lớp 2 — Tổng đài VoIP thay gọi SIM cá nhân
- Mỗi NVKD 1 máy lẻ, gọi bằng app tổng đài trên điện thoại (4G/wifi), khách thấy **số công ty**; NV nghỉ thì số + lịch sử ở lại.
- Webhook ⇒ hệ thống tự ghi cuộc gọi (chiều, thời lượng, nhỡ, ghi âm) vào lịch sử KH theo SĐT; số lạ ⇒ gợi ý tạo KH tiềm năng. Gọi từ web/app bằng 1 chạm.
- Chi phí: thuê bao/máy lẻ + phút gọi + lưu ghi âm ⇒ phải xin báo giá 2–3 nhà (OMICall, Stringee, CareSoft).

### Lớp 3 — Zalo OA công ty làm kênh chat chính thức
- Khách nhắn OA ⇒ hiện trong hệ thống, giao NVKD phụ trách KH trả lời, lưu tự động.
- Thực tế khách VN thích nhắn với người thật ⇒ OA chạy song song, không thay hẳn Zalo cá nhân. Với Zalo cá nhân: quy định dùng **tài khoản Zalo gắn SIM công ty** (bàn giao khi nghỉ) + ghi nhận theo Lớp 1.
- Chi phí: gói OA có API (đối chiếu zalo.solutions), phí tin ngoài khung 48h.

### KHÔNG khuyên
- Công cụ đồng bộ Zalo cá nhân không chính thức (rủi ro khoá tài khoản, dữ liệu KH đi qua bên thứ ba).
- App Android đọc nhật ký cuộc gọi máy NV (Google Play chặn, iOS không làm được).

## 4. Khung kỹ thuật (tóm tắt, chi tiết khi thiết kế)
- 1 bảng nhật ký chung (vd `customer_interactions`): `customer_id`, `contact_id`, `employee_id`, `kenh` (call_out/call_in/zalo_ca_nhan/zalo_oa/meeting/email/khac), `huong`, `thoi_diem`, `thoi_luong`, `noi_dung`, `ket_qua`, `nguon` (tay/tong_dai/oa), `external_id` (chống trùng webhook), file qua bảng `files`. Index `(customer_id, thoi_diem)`.
- Meeting KH không chép sang — gộp lúc đọc.
- Quyền xem theo phạm vi KH đang có (NVKD phụ trách / phòng / công ty) — hỏi khi thiết kế.
- Làm ở HRM (web `/assign/customers` + app TPE) — ERP cũ có hiển thị không thì hỏi.

## 5. Câu cần user chốt
1. ~~Lộ trình~~ — **CHỐT 21/11: làm Lớp 1 + Lớp 2 cùng lúc** (nhật ký liên hệ + ghi nhanh app, và tổng đài VoIP). Zalo OA để sau.
2. ~~Tổng đài~~ — **CHỐT 21/11: chưa có tổng đài ⇒ chọn nhà mới**, bảng so sánh + câu hỏi báo giá ở `so-sanh-tong-dai.md`. Còn thiếu: số NVKD.
3. ~~Nơi làm~~ — **CHỐT 21/11: chỉ HRM (web `/assign/customers` + app TPE)**, ERP cũ không làm.
4. ~~Quyền xem~~ — **CHỐT 21/11: quyền riêng "Xem lịch sử trao đổi khách hàng" có phạm vi Của mình / Phòng ban / Công ty / Tập đoàn**; NV luôn thấy bản ghi chính mình; ghi âm đi cùng quyền này (không tách quyền nghe). Hiện trạng: "Xem khách hàng" KHÔNG phạm vi.
5. NV mới nhận KH có thấy lịch sử của người trước không — ĐANG HỎI. Hiện trạng: chưa thấy trường "NV phụ trách" chung trên KH; `customers.employee_agent_id` đi cùng `level_agent` ⇒ có vẻ là NV phụ trách ĐẠI LÝ (chưa kiểm xong).

## Nguồn
- Google Play — quyền nhật ký cuộc gọi: https://support.google.com/googleplay/android-developer/answer/10208820
- OMICall webhook: https://api.omicall.com/webhooks/overview · app: https://apps.apple.com/us/app/-/id1588489273
- Luật BVDLCN 2025: https://thuvienphapluat.vn/documents/law.aspx?id=Q%3DpJMU5qSTTm · NĐ 356/2025: https://luatvietnam.vn/dan-su/nghi-dinh-356-2025-nd-cp-quy-dinh-chi-tiet-luat-bao-ve-du-lieu-ca-nhan-422896-d1.html
- Quản lý Zalo nhân viên (MISA): https://amis.misa.vn/294627/quan-ly-zalo-nhan-vien/
