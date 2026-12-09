# YCXH: chọn HĐ HRM để xuất hàng khuyến mại (loại 22) ở màn tạo

## Vấn đề
HĐ HRM có quà KM (vd HĐ 30 production) nhưng màn tạo YCXH không chọn được HĐ để xuất KM: loại 15 chỉ lấy HĐ hãng,
loại 22 "Xuất khuyến mại hợp đồng" trước đây chỉ lập được từ tab Xuất hàng của HĐ.

## Cách làm
- Thêm loại 22 vào ô "Loại yêu cầu" màn tạo.
- Popup chọn HĐ dùng lại `HrmContractSearchModal`, chỉ hiện HĐ: do người đăng nhập lập, đang xuất được
  (Có hiệu lực / Đang thực hiện + có ngày hiệu lực), còn quà chưa xuất hết.
- Chọn HĐ → nạp khách hàng + danh sách quà; kho lấy từ kho khuyến mại của công ty.
- BE lưu qua `createFromContractPromotion` (cùng hàm với popup ở tab Xuất hàng), kiểm người lập + trạng thái HĐ cả khi lưu nháp.
- HĐ bắt buộc cả khi lưu nháp, vì màn Sửa khoá HĐ theo phiếu. Luồng ở tab Xuất hàng giữ nguyên.

## Tồn đọng có sẵn (không sửa trong việc này)
Chốt chặn hàng quá hạn có ngoại lệ "phiếu chỉ xuất chính hàng đang giữ quá hạn", dựa vào `products[].product_id`.
Các loại HĐ (14/15/20/21/22) không gửi `product_id` nên không được hưởng ngoại lệ này.
