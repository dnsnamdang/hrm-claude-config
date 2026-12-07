# Bảng trắng đợt 2 — đủ công cụ + phân trang (thiết kế)

> 07/12/2026. User: thêm **đủ** công cụ để khỏi quay lại; bảng phân trang được. Mockup: `mockup-cong-cu-phan-trang.html`. **User DUYỆT 07/12/2026** (cả 3 điểm: ai vẽ được thì sửa hình của mọi người · xoá / đổi thứ tự / nhân bản trang chỉ chủ trì · danh sách công cụ + mockup). CHƯA code — kế hoạch: `plan.md` mục ĐỢT 2.
> Nền: `design.md` (GĐ5a đã lên prod 07/12). Những gì không nhắc ở đây giữ nguyên.

## 1. Công cụ
| Nhóm (nút trên thanh) | Gồm |
|---|---|
| Chọn (V) | bấm / kéo khung để chọn 1 hoặc nhiều hình; di chuyển, đổi cỡ, xoay; đổi màu, độ dày, nền; nhân đôi; đưa lên trên / xuống dưới; khoá hình; xoá (Delete) |
| Bút (P) | bút thường, bút dạ quang (nét to, trong suốt) |
| Đường | đường thẳng, mũi tên 1 đầu, mũi tên 2 đầu, đường gấp khúc |
| Hình | chữ nhật, chữ nhật bo góc, ellipse, tam giác, thoi, sao, hộp thoại. Gõ được chữ bên trong |
| Chữ (T) | 4 cỡ (S/M/L/XL), đậm, nghiêng, căn trái / giữa / phải |
| Ghi chú dán (N) | 6 màu, gõ chữ, tự co chữ cho vừa |
| Ảnh | chọn tệp, kéo thả, dán Ctrl+V; jpg / png / webp ≤ 10 MB |
| Bảng kẻ | chọn số hàng × cột (tối đa 12 × 8), gõ chữ trong ô |
| Con trỏ chỉ (L) | chấm đỏ + vệt, mọi người thấy kèm tên, tự mất sau 2 giây, không lưu |
| Tẩy (E) | xoá cả hình chạm vào (như hiện tại) |
| Tay (phím cách) | kéo bảng (như hiện tại) |
- Kiểu nét: 10 màu + ô chọn màu bất kỳ; 4 độ dày; nét liền / đứt / chấm; nền: không / nhạt / đặc.
- Hoàn tác + **làm lại** (Ctrl+Z / Ctrl+Shift+Z): thao tác của chính mình, gồm thêm, xoá, sửa.
- Nền bảng (theo trang): trắng / ô vuông / chấm / kẻ ngang. Bắt dính lưới bật tắt được.
- Chép / dán hình giữa các trang (Ctrl+C / Ctrl+V). Tải trang hiện tại thành PNG, tải tất cả thành PDF.

**Ai sửa được hình của ai:** ai vẽ được thì sửa / xoá được hình của mọi người (như tẩy hiện tại). Hình **khoá** chỉ người khoá và chủ trì mở. Hai người sửa cùng lúc: người sau thắng, hình đang có người kéo thì viền + tên người đó.

## 2. Phân trang
- Dải dưới giữa bảng: ‹ · "2 / 5" · › · +. Bấm "2 / 5" mở khay ảnh nhỏ: đổi tên, kéo đổi thứ tự, nhân bản, xoá.
- Tối đa 20 trang, 2.000 hình mỗi trang.
- Chủ trì chuyển trang ⇒ mọi người theo. Người khác tự lật thì tách ra, có nút **"Về trang chủ trì"**; bấm nút mới theo lại.
- Ai vẽ được thì thêm trang + đổi tên; đổi thứ tự, nhân bản, xoá trang: chỉ chủ trì (xoá có xác nhận). Không xoá được trang cuối cùng.
- "Xoá cả bảng" đổi thành **"Xoá trang này"** (chủ trì).
- Người vào muộn mở đúng trang chủ trì đang xem. Tải nét theo từng trang (không tải cả 20 trang một lúc).

## 3. Lưu vào phiếu
- Mỗi trang có hình ⇒ 1 ảnh: "Bảng trắng – trang 2: Sơ đồ kho – 10:32 07/12/2026". Thêm nút "Tải tất cả (PDF)".
- Ảnh bảng cũ giữ nguyên (coi là trang 1).
- KHÔNG mở lại bảng cũ để vẽ tiếp ở buổi sau (giữ như đợt 1).

## 4. Không làm đợt này
Công thức toán, video / web nhúng, mẫu sơ đồ dựng sẵn, bình chọn trên bảng, nhận dạng chữ viết tay, đường nối tự bám hình. Vẽ trên app (app vẫn chỉ xem, làm theo cấu trúc mới).

## 5. Dữ liệu + API (phác)
- Bảng mới `meeting_online_whiteboard_pages` (room, session, position, name, background). Cột mới ở `_items`: `page_id`, `z_index`, `version`, `locked_by`, `updated_by`; ở `_snapshots`: `page_position`, `page_name`; ở `_rooms`: `whiteboard_page_id` (trang chủ trì). Nét cũ `page_id` NULL = trang 1.
- `PATCH items` (sửa nhiều hình 1 lần, kèm version), `POST items` theo lô (dán, nhân đôi), API trang, API tải ảnh lên.
- `kind` mới: marker, polyline, rrect, triangle, diamond, star, callout, note, image, table; `data` thêm dash, fill, rotation, font, text.
- Ảnh lưu kho ghi âm (prefix riêng), xem qua link ký tạm, chỉ người trong phòng; kiểm nội dung thật, bỏ svg.
- SVG ở máy chủ phải vẽ được mọi loại mới ⇒ có ca so ảnh web với ảnh lưu.
- Đang kéo / đổi cỡ phát `wb.live` (nhân viên); khách chỉ hiện khi buông tay như hiện tại.

## 6. Chia việc
1. Máy chủ: trang + sửa hình + loại mới + ảnh. 2. Web: chọn / sửa + công cụ. 3. Web: trang. 4. Lưu ảnh nhiều trang + PDF. 5. E2e nhiều người + đo 2.000 hình.

## Ghi chú sau khi code (07/12/2026)
- Loại hình bút dạ quang có tên nội bộ `marker` (không phải `highlighter`): cột `meeting_online_whiteboard_items.kind` là varchar(10), kết nối DB không strict nên tên dài bị cắt im lặng.
- Model web giữ kết quả lưu / sửa của chính mình về trong lúc đang tải bảng (`fresh`), bản tải cũ hơn không được đè.
- Con trỏ chỉ (`wb.laser`) và xem trước khi kéo (`wb.move`) do người tham gia phát, không lưu; khách không phát được nên không có con trỏ chỉ.
- Khách: thêm trang, đổi tên / nền; không đổi thứ tự, nhân bản, xoá.
