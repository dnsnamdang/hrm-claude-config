# Xuất bán hàng mượn cho hợp đồng bán và đơn hàng nguyên tắc

- **Thời gian cập nhật:** 08/12/2026 13:50
- **Ai bị ảnh hưởng:** Người lập hợp đồng / đơn hàng nguyên tắc, kế toán kho
- **Phải làm trước khi báo người dùng:** Không

## 1. Có gì mới
- Yêu cầu xuất bán hàng mượn chọn được **Đơn hàng nguyên tắc**, hợp đồng bán và phụ lục bổ sung lập trên HRM.
- Danh sách chọn chỉ hiện hợp đồng do chính mình lập, đã có hiệu lực và còn hàng.
- Đơn giá lấy theo giá sau giảm của hợp đồng (trước đây lấy giá niêm yết).
- Yêu cầu xuất hàng và xuất bán hàng mượn trừ chung một số lượng còn lại. Khách trả hàng, nhập xong thì số lượng được mở lại.
- Hợp đồng có 2 dòng cùng mã hàng hiện thành 2 nhóm riêng.
- Kế toán kho lập được Phiếu xuất bán hàng mượn cho các yêu cầu này, không quá số lượng đã yêu cầu.

## 2. Việc IT cần làm
### Cấp quyền
Không có quyền mới.

### Cấu hình
Không có.

## 3. Kiểm lại trước khi thông báo
- Người lập mở Yêu cầu xuất bán hàng mượn → Tạo mới → chọn hợp đồng: thấy hợp đồng của mình đang có hiệu lực.
- Kế toán kho mở PYCXBHM-05758 hoặc PYCXBHM-05763: lập phiếu không còn báo "Chỉ hỗ trợ lập phiếu xuất bán cho yêu cầu hàng thường". Đây là phiếu thật, chỉ bấm lập khi thật sự xuất bán.

## 4. Nội dung gửi người dùng
Từ hôm nay, hợp đồng bán và đơn hàng nguyên tắc lập trên HRM đã xuất bán được hàng khách đang mượn. Người lập hợp đồng tạo Yêu cầu xuất bán hàng mượn, kế toán kho lập Phiếu xuất bán hàng mượn. Đơn giá tự lấy theo hợp đồng; số lượng được trừ chung với yêu cầu xuất hàng.

## 5. Hỏi đáp thường gặp và lưu ý
- **Không thấy hợp đồng trong danh sách chọn?** Hợp đồng chưa có hiệu lực, đã hết hàng để xuất, hoặc do người khác lập.
- **PYCXBHM-05761, PYCXBHM-05762 chưa lập phiếu được:** hợp đồng của hai yêu cầu này chưa có hiệu lực. Khi có hiệu lực, báo đội phát triển mở.
- Đang mở sẵn màn hình từ trước thì tải lại trang.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- API `88b31d6f4` → `d9c8591e1` · web `f89757c93` → `34a423629`. Không migration.
- Sau deploy: site 200, worker chạy đủ. Chưa bấm thử trên prod.
- Sửa dữ liệu prod sau deploy: `borrow_sell_requests.type` 3 → 1 cho id 5758, 5763 (`updated_at` giữ nguyên). Còn 5761, 5762 giữ `type = 3`.
- Tài liệu: `.plans/gop-db/muon-ban-don-nguyen-tac/`.
