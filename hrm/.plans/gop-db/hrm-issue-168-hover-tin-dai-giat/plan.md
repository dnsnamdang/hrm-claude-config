# Chat web: di chuột vào tin nhắn dài thì giật (HRM issue #168, ISS-202612-0066) — @khoipv

Báo lỗi (Đào Thị Thúy, 05/12 11:36, nhóm "DNS - TPE: GIAO VIỆC - FIX LỖI"): "Di chuột vào tin nhắn dài kiểu này giật đung đung, mà chị quay video k ghi được cái đó". Người xử lý trên issue: Nguyễn Mạnh Cường.

## Task
- [x] (07/12) Check: đọc issue + tin nguồn #26163 trên prod, xem ảnh chụp đính kèm. User thử lại bằng 1 đoạn văn dài dạng chữ thường thì không bị.
  - Tin bị lỗi trong ảnh KHÔNG phải tin chữ thường: là tin CÓ ĐỊNH DẠNG (đi qua `richHtml()`): tiêu đề in đậm, danh sách chấm `ul/li`, chữ nghiêng, chữ màu cam/tím có nền, @nhắc tên ở cuối. Người gửi Bùi Huyền Diệu (Quản lý), 05/12 11:30, nằm ở 1 nhóm khác mà tài khoản prod của mình không đọc được ⇒ chưa lấy được HTML gốc.
  - Tin cao hơn khung chat (đầu tin sát mép trên, cuối tin bị khung soạn che) và rộng hết cỡ bong bóng.
  - Đoạn user thử: dán vào ô soạn khi thanh định dạng TẮT (mặc định) ⇒ `stripFormats()` gỡ hết định dạng ⇒ tin chữ thường, đi nhánh `escapeHtml + <br>` ⇒ khác nhánh render với tin lỗi.
  - Code hover: `ChatMessageItem.vue` `onEnter()` → `placeActions()`. Tin rộng ⇒ không đủ chỗ đặt thanh thao tác bên cạnh ⇒ đặt TRÊN bong bóng, hoặc DƯỚI bong bóng nếu đầu tin sát đầu vùng cuộn (`.cp__scroll`). Nghi vòng lặp hiện/ẩn thanh thao tác ở nhánh này — chưa tái hiện, chưa kết luận.
  - Chưa sửa code.
- [x] (07/12) Đưa user tin mẫu có định dạng (file HTML dán khi BẬT thanh định dạng). User gửi ở nhóm 57 (tin #28709, có định dạng thật: `<p><span style=…><ul><li>`, 2980 ký tự) ⇒ không thấy giật. Còn khác tin gốc: không có @nhắc tên, có thể đang xem bằng chính tài khoản người gửi (tin mình thanh thao tác bên trái). Chưa tái hiện được — cần thông tin máy chị Thúy (trình duyệt, độ phân giải, zoom) hoặc bản chia sẻ của tin gốc.
