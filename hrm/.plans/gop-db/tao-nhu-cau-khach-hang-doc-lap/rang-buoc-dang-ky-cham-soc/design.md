# Ràng buộc đăng ký chăm sóc — 1 khách hàng chỉ 1 Kinh doanh chăm sóc trong thời gian đăng ký

Thuộc hồ sơ `tao-nhu-cau-khach-hang-doc-lap/`. Trạng thái: **THIẾT KẾ (05/12/2026), đã chốt đủ R1–R5, chưa code.** Tiếp: vẽ Pen → chờ duyệt → plan.

## Yêu cầu (user 05/12/2026)
Kinh doanh A đã tạo nhu cầu với KH X. Trong **thời gian đăng ký chăm sóc theo cấu hình**, Kinh doanh B tạo mới
nhu cầu với KH X ⇒ bị chặn, báo:

> **KH X đã được Kinh doanh A đăng ký chăm sóc từ ngày … tới ngày …**

## Hiện trạng code (kiểm 05/12 trên nhánh `gop_db-tao-nhu-cau-doc-lap`)
- `CustomerDemandWriteService::create()` chưa có kiểm trùng KH nào; tạo bao nhiêu nhu cầu cho cùng KH cũng được.
- Thời gian đăng ký = `due_days_snapshot` chụp lúc tạo: Toyota lấy `general_regulations.vehicle_demand_due_days`
  (N chung theo công ty, nhãn cấu hình "Thời gian đăng ký chăm sóc (ngày)"); TPE lấy N của Lĩnh vực ("Thời hạn theo dõi").
- Mốc bắt đầu `trackingStartDate()` (nhu cầu độc lập = ngày tạo); hạn = `deadlineDate()` = mốc + N; N = 0 ⇒ không thời hạn.
- Người đang chăm sóc = `currentOwnerId()` (sau Bàn giao là người nhận bàn giao).

## Luật đề xuất
Một nhu cầu cũ **đang giữ** KH X khi đủ cả:
1. cùng `customer_id`, cùng công ty (`companyIdValue()`);
2. trạng thái **Đang theo dõi** (đã Đóng / đã lập dự án TKT ⇒ nhả KH);
3. N > 0 (R2: N = 0 không giữ) và hôm nay nằm trong [mốc bắt đầu, hạn] (hạn tính bằng `deadlineDate()` — cùng ngày hiển thị ở cột hạn màn danh sách);
4. Kinh doanh đang chăm sóc (`currentOwnerId()`) **khác** Kinh doanh chủ trì của nhu cầu sắp tạo.

Có nhu cầu đang giữ ⇒ **chặn lưu (422)** ở ô Khách hàng, câu báo như trên:
- "Kinh doanh A" = họ tên người đang chăm sóc (sau bàn giao là người nhận); "từ ngày" = mốc bắt đầu; "tới ngày" = hạn, dạng dd/mm/yyyy.
- Nhiều nhu cầu cùng giữ (dữ liệu có trước luật) ⇒ báo nhu cầu có hạn xa nhất.
- Kiểm ở BE (`CustomerDemandWriteService::create`, trong transaction, khoá dòng theo KH để 2 người bấm cùng lúc không lọt).
- Áp cho **web (popup Tạo mới) và app (CS-13)** — cùng 1 API nên chung luật.
- Không áp cho Sửa (KH đã khoá khi sửa) và Bàn giao (bàn giao là cố ý chuyển người chăm sóc).
- Gợi ý sớm: chọn KH xong, form gọi kiểm trước và hiện dòng báo ngay dưới ô Khách hàng (không đợi bấm Lưu); BE vẫn chặn khi lưu.

## Tồn — đã chốt 05/12
| # | Câu hỏi | Đề xuất |
|---|---|---|
| R1 | Áp cho cổng nào? | **CHỐT 05/12: cả TPE + Toyota**, chung luật; N theo cấu hình từng cổng (TPE: Lĩnh vực · Toyota: N chung công ty). TPE có thêm luật chặn mới (user đồng ý). |
| R2 | N = 0 (không thời hạn) có chặn không? | **CHỐT 05/12: KHÔNG chặn** — N = 0 coi như không đăng ký giữ khách; nhu cầu có N = 0 không bao giờ giữ KH. |
| R3 | Nhu cầu từ meeting có giữ KH không? | **CHỐT 05/12: CÓ giữ** — nhu cầu từ meeting hay độc lập đều tính đăng ký chăm sóc. Luật chỉ CHẶN ở bước tạo nhu cầu độc lập (web + app); luồng tạo nhu cầu trong meeting giữ nguyên, không chặn. |
| R4 | Phạm vi so trùng? | **CHỐT 05/12: trong cùng công ty** (`companyIdValue()`); công ty con khác vẫn tạo được. |
| R5 | Chính KD A tạo thêm nhu cầu cho KH X? | **CHỐT 05/12: cho tạo bình thường**, không cảnh báo; mỗi nhu cầu hạn riêng. |

## Giao diện (vẽ 05/12, chờ duyệt)
- **App — Pen `meeting-mobile.pen` CS-13c** (TPE `nOkRY` · Toyota `DjymN`, x 41676, cùng hàng CS-13/14): sau khi chọn KH, ô Khách hàng viền đỏ + khung báo đỏ ngay dưới (icon user-lock): dòng chính = câu báo đúng nguyên văn, dòng phụ "Không lưu được nhu cầu. Liên hệ quản lý nếu cần bàn giao khách." Nút Lưu vẫn bấm được (BE trả 422 cùng câu, ô hiển thị như CS-14).
- **Web**: popup Tạo nhu cầu — cùng câu báo dưới ô Khách hàng (lỗi validate đỏ của V2Base), gọi kiểm khi chọn KH + 422 khi Lưu. Chưa vẽ mockup web (dùng khuôn lỗi validate có sẵn).
- API kiểm sớm (đề xuất): `GET customer-demands/care-lock?customer_id=` ⇒ `{locked, owner_name, from, to}`; dùng chung web + app.
- 05/12 user nhấn mạnh: **cảnh báo NGAY khi chọn KH** (không đợi bấm Lưu) — CS-13c đúng thời điểm này; BE 422 khi Lưu chỉ là chốt chặn thứ hai.
