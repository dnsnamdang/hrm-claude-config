# Hiện mã khách hàng ở luồng xuất hàng + xuất bán hàng mượn (2026-12-09, @nguyentrancu97)

**Yêu cầu:** các màn YCXH, ĐNXK, PXK, PXH, YCXBHM, PXBHM còn chỉ hiện tên khách → hiện "Mã - Tên" (như ERP).

**Nguyên nhân:** phiếu chỉ lưu `customer_id` + tên snapshot; mã nằm ở `customers.code`. API không trả mã hoặc FE chỉ in tên.

**Cách làm**
- BE: helper mới `App\Support\CustomerCode` (tra gom mã theo trang, nhớ trong `RequestCache`, ghép nhãn). Giữ nguyên `customer_name` (bản in, form, sort đang dùng), chỉ THÊM `customer_code` / `customer_label`.
- Danh sách + Excel dùng `customer_label`; form / chi tiết / popup ghép từ `customer_code` + `customer_name`.
- Phiếu không có `customer_id` (nội bộ, dữ liệu cũ) → vẫn chỉ hiện tên.

**Ngoài phạm vi:** bản in giữ theo mẫu hiện tại.
