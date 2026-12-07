# Viết lại kết quả rà quyền cho NGƯỜI DÙNG NGHIỆP VỤ đọc (không phải dev)

Người đọc: chị phụ trách quản trị/nghiệp vụ, KHÔNG biết code. Câu hỏi của chị: "user mới tạo tài khoản, chưa được gán vai trò nào thì vào được những màn nào, làm được chức năng gì?"

Đầu vào: file kết quả kỹ thuật (mảng object: link, view, create, update, delete, approve, other, risk, risk_note, note, evidence) + file lô cùng số (batchN.json: link → tên màn trên menu).

## Viết cho MỖI link 1 object:
{"link": <giữ nguyên>, "xem": "...", "lam": "...", "ghi_chu": "..."}
- `xem`: 1 câu ngắn — vào màn thấy gì. Ví dụ: "Chỉ thấy đơn do mình tạo", "Thấy toàn bộ danh sách khách hàng của công ty", "Màn trống, không có dữ liệu", "Không mở được (báo không có quyền)", "Trang tổng quan, chỉ có các lối tắt sang màn khác".
- `lam`: 1 câu ngắn — làm được gì TRÊN MÀN HÌNH. Ví dụ: "Tạo đơn mới, sửa/xoá đơn của mình khi chưa duyệt", "Chỉ xem, không thêm/sửa/xoá", "Xem và xuất Excel". Không có thao tác nào thì "Chỉ xem".
- `ghi_chu`: 0-1 câu bổ sung hữu ích cho nghiệp vụ (vd "Muốn duyệt đơn cần được cấp quyền duyệt", "Danh mục dùng chung, mọi nhân viên đều xem được"). Để "" nếu không cần.

## Quy tắc
- Mô tả TRẢI NGHIỆM TRÊN MÀN HÌNH. Nếu ghi chú kỹ thuật nói nút bị ẩn trên giao diện (FE ẩn nút) thì coi như KHÔNG làm được trên màn hình. Lỗ hổng kiểu "gọi thẳng API / biết số phiếu / đổi mã trên đường dẫn / tham số" thì KHÔNG nhắc tới (tài liệu này không bàn lỗ hổng kỹ thuật).
- Nếu trên màn hình user THẤY được dữ liệu của người khác / cả công ty / mọi công ty, hoặc thực sự bấm được nút thêm/sửa/duyệt dữ liệu chung → ghi đúng sự thật bằng lời thường (vd "Thấy toàn bộ phiếu của mọi công ty", "Sửa được cấu hình này").
- CẤM các từ: API, BE, FE, máy chủ, server, route, middleware, endpoint, id, token, query, scope, tham số, code, database, 403, 404, null, JSON, controller, service, permission, created_by. Dùng: "quyền", "được cấp quyền", "phiếu của mình", "dữ liệu của công ty đang làm việc".
- "Chỉ dữ liệu của mình" với user mới tinh thì nghĩa là ban đầu trống cho tới khi họ tự tạo — có thể nói "Chỉ thấy phiếu do mình tạo (ban đầu trống)" khi hợp lý.
- Tiếng Việt có dấu, câu ngắn, không viết hoa thừa, không emoji.

## Đầu ra
Ghi 1 file JSON mảng (UTF-8) đúng thứ tự link, đủ mọi link, bằng tool Write vào đường dẫn được giao. Kiểm parse được bằng python. Không sửa repo, không git. Trả lời cuối: số link đã viết.
