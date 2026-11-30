# -*- coding: utf-8 -*-
"""Section V - VII cho man Yeu cau xuat ban hang muon."""
from tc_data_role import MENU, DATA, OPEN_KD1, OPEN_CREATE, OPEN_CREATE_HDH

READY = OPEN_CREATE_HDH + ", chọn Nhóm 1, bấm \"Thêm phiếu xuất mượn\", chọn YCXM-01"

SEC_V = [
    ("001", "Ô chọn phiếu xuất mượn chỉ có phiếu mình lập đã xuất", "P0",
     DATA + "\nYCXM-03 do KD-1 lập, chưa xuất kho",
     "1. " + OPEN_CREATE_HDH + ", chọn Nhóm 1\n"
     "2. Bấm \"Thêm phiếu xuất mượn\"",
     "—",
     "- Hộp \"Phiếu yêu cầu xuất hàng\" có YCXM-01\n"
     "- Không có YCXM-02 (của KD-2), YCXM-03 (chưa xuất)"),

    ("002", "Thêm phiếu xuất mượn", "P0",
     DATA,
     "1. " + READY,
     "—",
     "- Báo \"Thêm thành công\", ô Phiếu xuất mượn có nhãn YCXM-01 kèm nút hủy\n"
     "- Tab Nhóm 1: dưới H1 có dòng YCXM-01, dưới H2 có dòng YCXM-01, ô Bán nhập được"),

    ("003", "Thêm trùng phiếu xuất mượn", "P0",
     DATA,
     "1. " + READY + "\n"
     "2. Bấm \"Thêm phiếu xuất mượn\", chọn lại YCXM-01",
     "—",
     "- Hiện hộp \"Không thể chọn yêu cầu này!\", \"Nguyên nhân: Yêu cầu đã được chọn.\"\n"
     "- YCXM-01 chỉ có một lần"),

    ("004", "Hủy phiếu xuất mượn đã thêm", "P1",
     DATA,
     "1. " + READY + ", nhập Bán H1 = 2\n"
     "2. Bấm nút hủy trên nhãn YCXM-01",
     "—",
     "- Nhãn YCXM-01 biến mất, dòng chi tiết theo YCXM-01 biến mất\n"
     "- Nút Gửi mờ"),

    ("005", "Nhập SL bán hợp lệ, tính tiền", "P0",
     DATA + "\nĐơn giá bán H1 1.000.000 đ, H2 500.000 đ, VAT 10%",
     "1. " + READY + "\n"
     "2. Nhập Bán H1 = 2, H2 = 1",
     "—",
     "- Cột Bán hàng mượn: H1 2, H2 1\n"
     "- Thành tiền H1 2.000.000, H2 500.000; thành tiền sau VAT H1 2.200.000, H2 550.000\n"
     "- Tổng tiền bán 2.500.000; Tiền VAT 250.000; Tổng tiền sau thuế 2.750.000\n"
     "- Nút Gửi sáng"),

    ("006", "SL bán bằng đúng SL đang mượn", "P0",
     DATA,
     "1. " + READY + "\n"
     "2. Nhập Bán H1 = 6",
     "—",
     "- Không báo lỗi, nút Gửi sáng"),

    ("007", "SL bán vượt SL đang mượn", "P0",
     DATA,
     "1. " + READY + "\n"
     "2. Nhập Bán H1 = 7",
     "—",
     "- Ô Bán báo không hợp lệ (đỏ), tab có dấu cảnh báo\n"
     "- Nút Gửi mờ"),

    ("008", "SL bán vượt SL hợp đồng còn lại", "P0",
     DATA + "\nHDH-01 có thêm H2 đã xuất 4 (còn 1); YCXM-01 mượn H2 2",
     "1. " + READY + "\n"
     "2. Nhập Bán H2 = 2",
     "—",
     "- Nút Gửi mờ (SL hợp đồng trừ đã xuất nhỏ hơn SL bán)"),

    ("009", "SL đang mượn trừ phần đã trả và đang chờ bán", "P0",
     DATA + "\nYCXM-01 đã trả lại kho 1 cái H1; PYC-01 (Chờ duyệt) đang bán 2 cái H1 từ YCXM-01",
     "1. " + READY + "\n"
     "2. Nhập Bán H1 = 4\n"
     "3. Sửa thành Bán H1 = 3",
     "—",
     "- Bước 2: ô Bán báo không hợp lệ (6 - 1 - 2 = 3)\n"
     "- Bước 3: hợp lệ"),

    ("010", "SL bán bằng 0 cho mọi dòng", "P1",
     DATA,
     "1. " + READY + "\n"
     "2. Để Bán = 0 cho mọi dòng",
     "—",
     "- Nút Gửi mờ (không có thay đổi)"),

    ("011", "SL bán số lẻ, số âm, chữ", "P1",
     DATA,
     "1. " + READY + "\n"
     "2. Nhập Bán H1 lần lượt \"1.5\", \"-1\", \"abc\"",
     "—",
     "- \"abc\" được hiểu là 0\n"
     "- \"-1\": khi gửi báo \"Phải lớn hơn 0\"\n"
     "- \"1.5\" với hàng đơn vị cái: mong đợi báo không hợp lệ (ghi nhận kết quả thực tế)"),

    ("012", "Hai phiếu mượn cùng một hàng", "P1",
     DATA + "\nYCXM-04 do KD-1 lập, đã xuất, mượn H1 2",
     "1. " + READY + "\n"
     "2. Thêm YCXM-04, nhập Bán H1: YCXM-01 = 3, YCXM-04 = 2",
     "—",
     "- Dưới H1 có 2 dòng YCXM-01, YCXM-04\n"
     "- Bán hàng mượn H1 = 5"),

    ("013", "Hàng không có trong phiếu mượn", "P2",
     DATA + "\nYCXM-05 chỉ mượn H2",
     "1. " + OPEN_CREATE_HDH + ", chọn Nhóm 1, thêm YCXM-05",
     "—",
     "- Dòng H1 mờ, ghi \"Chưa có phiếu mượn\"; dòng H2 có YCXM-05"),

    ("014", "Hàng có đơn vị quy đổi", "P2",
     "HDH-05 bán H5 theo đơn vị Thùng (1 thùng = 10 cái); YCXM-06 mượn H5 25 cái",
     "1. " + OPEN_CREATE + ", chọn HDH-05, chọn nhóm, thêm YCXM-06\n"
     "2. Nhập Bán H5 = 3",
     "—",
     "- Đơn vị hiện \"Thùng (x10)\"\n"
     "- SL đang mượn tính 2 thùng (làm tròn xuống), Bán 3 báo không hợp lệ"),
]

SEC_VI = [
    ("001", "Gửi yêu cầu chọn Cần lắp đặt Có", "P0",
     DATA,
     "1. " + READY + ", chọn Cần lắp đặt \"Có\", nhập Bán H1 = 2, Ghi chú \"Bán cho KH-01\"\n"
     "2. Bấm \"Gửi\"\n"
     "3. Bấm \"Đồng ý\"",
     "—",
     "- Bước 2: hộp xác nhận \"Tất cả hàng hóa trên yêu cầu xuất bán hàng mượn có tích lắp đặt đều cần phải tạo "
     "yêu cầu lắp đặt bàn giao để có thể quyết toán hợp đồng\"\n"
     "- Bước 3: báo \"Yêu cầu của bạn đã được gửi\", về danh sách\n"
     "- Phiếu mới mã PYCXBHM-xxxxx, Chờ duyệt, Người lập KD-1"),

    ("002", "Gửi yêu cầu chọn Cần lắp đặt Không", "P1",
     DATA,
     "1. " + READY + ", chọn Cần lắp đặt \"Không\", nhập Bán H1 = 1\n"
     "2. Bấm \"Gửi\"",
     "—",
     "- Hộp xác nhận \"Tất cả hàng hóa trên yêu cầu xuất bán hàng mượn không tích lắp đặt đều không được tạo "
     "yêu cầu lắp đặt bàn giao\"\n"
     "- Bấm Đồng ý: tạo phiếu Chờ duyệt, chi tiết ghi Cần lắp đặt Không"),

    ("003", "Bấm Không ở hộp xác nhận lắp đặt", "P2",
     DATA,
     "1. " + READY + ", chọn Cần lắp đặt \"Có\", nhập Bán H1 = 1\n"
     "2. Bấm \"Gửi\", bấm \"Không\"",
     "—",
     "- Không tạo phiếu, ở lại form"),

    ("004", "Không chọn Cần lắp đặt", "P1",
     DATA,
     "1. " + READY + ", không chọn Cần lắp đặt, nhập Bán H1 = 1\n"
     "2. Bấm \"Gửi\"",
     "—",
     "- Mong đợi: báo bắt buộc chọn Cần lắp đặt (ô có dấu *)\n"
     "- Lưu ý: theo code hiện tại gửi được ngay, không hỏi xác nhận, phiếu lưu Cần lắp đặt Không - ghi Failed"),

    ("005", "Kế toán kho nhận thông báo khi gửi", "P0",
     DATA,
     "1. KD-1 gửi yêu cầu như TC VI.001\n"
     "2. Đăng nhập KT-K, mở chuông thông báo",
     "—",
     "- Có thông báo \"KD-1 vừa tạo yêu cầu xuất bán hàng mượn: <mã phiếu>\", bấm mở chi tiết phiếu"),

    ("006", "Vượt hạn mức công nợ xuất hàng của khách", "P0",
     DATA + "\nTổng sau thuế của yêu cầu 85.000.000 đ (20.000.000 + 85.000.000 vượt 100.000.000)",
     "1. " + READY + ", chọn Cần lắp đặt, nhập SL để tổng sau thuế 85.000.000\n"
     "2. Bấm \"Gửi\", bấm \"Đồng ý\"",
     "—",
     "- Báo \"Yêu cầu vượt hạn mức công nợ xuất hàng cho khách hàng (100,000,000 VNĐ), cần gửi trưởng phòng phê "
     "duyệt!\"\n"
     "- Hiện hộp \"Xác nhận!\" cùng nội dung, chưa tạo phiếu"),

    ("007", "Xác nhận gửi Trưởng phòng khi vượt hạn mức", "P0",
     "Tiếp TC VI.006",
     "1. Ở hộp \"Xác nhận!\" bấm \"Xác nhận\", bấm \"Đồng ý\" ở hộp lắp đặt",
     "—",
     "- Báo \"Yêu cầu của bạn đã được gửi\"\n"
     "- Phiếu mới Chờ TP duyệt\n"
     "- TP-1 nhận thông báo \"Bạn có một yêu cầu xuất bán hàng cần duyệt từ KD-1\"\n"
     "- KT-K không nhận thông báo"),

    ("008", "Hủy ở hộp vượt hạn mức", "P1",
     "Tiếp TC VI.006",
     "1. Ở hộp \"Xác nhận!\" bấm \"Hủy\"",
     "—",
     "- Không tạo phiếu, ở lại form"),

    ("009", "Đúng bằng hạn mức không bị chặn", "P1",
     DATA + "\nTổng sau thuế 80.000.000 đ (20.000.000 + 80.000.000 = 100.000.000)",
     "1. " + READY + ", nhập SL để tổng sau thuế 80.000.000, bấm \"Gửi\", \"Đồng ý\"",
     "—",
     "- Tạo phiếu Chờ duyệt ngay, không hỏi vượt hạn mức"),

    ("010", "Khách chưa khai báo hạn mức", "P1",
     "KH-03 không có hạn mức công nợ xuất hàng; HDH-06 của KH-03",
     "1. Tạo yêu cầu theo HDH-06 tổng 500.000.000 đ, bấm \"Gửi\"",
     "—",
     "- Tạo phiếu Chờ duyệt, không hỏi vượt hạn mức"),

    ("011", "Đơn hàng nguyên tắc có hàng đổi giá", "P0",
     "HDH-07 là đơn hàng nguyên tắc do KD-1 lập, giá H1 trên đơn 1.000.000; bảng giá hiện tại H1 1.100.000",
     "1. Tạo yêu cầu theo HDH-07, bán H1 = 1, bấm \"Gửi\", \"Đồng ý\"",
     "—",
     "- Báo \"Sản phẩm có sự thay đổi về giá. Không thể xuất!\"\n"
     "- Dòng H1 được đánh dấu đổi giá, không tạo phiếu"),

    ("012", "Hợp đồng không có hỗ trợ hạch toán", "P1",
     "HDH-08 do KD-1 lập, được xuất hàng, chưa có hỗ trợ hạch toán",
     "1. Tạo yêu cầu theo HDH-08, bán 1 hàng, bấm \"Gửi\", \"Đồng ý\"",
     "—",
     "- Báo \"Hợp đồng không có hỗ trợ hạch toán\", không tạo phiếu"),

    ("013", "Hợp đồng bị khóa xuất hàng sau khi mở form", "P1",
     DATA,
     "1. " + READY + ", nhập Bán H1 = 1\n"
     "2. Ở tab khác, HDH-01 bị chuyển sang trạng thái không được xuất hàng\n"
     "3. Quay lại bấm \"Gửi\", \"Đồng ý\"",
     "—",
     "- Báo \"Không thể chọn hợp đồng này!\", không tạo phiếu"),

    ("014", "Ghi chú quá 255 ký tự", "P2",
     DATA,
     "1. " + READY + ", nhập Bán H1 = 1, Ghi chú 256 ký tự, bấm \"Gửi\", \"Đồng ý\"",
     "—",
     "- Báo \"Tạo yêu cầu thất bại!\", dưới Ghi chú \"Không được vượt quá 255 ký tự\""),

    ("015", "Bấm Gửi hai lần liên tiếp", "P1",
     DATA,
     "1. " + READY + ", nhập Bán H1 = 1\n"
     "2. Bấm \"Gửi\", \"Đồng ý\", bấm Gửi lần nữa ngay khi đang xử lý",
     "—",
     "- Nút Gửi mờ, quay vòng khi đang xử lý\n"
     "- Chỉ tạo 1 phiếu"),
]

SEC_VII = [
    ("001", "Xem chi tiết phiếu hợp đồng hãng", "P0",
     DATA + "\nPYC-01 do KD-1 lập 20/11/2026: HDH-01, YCXM-01, Bán H1 2, Cần lắp đặt Có, Ghi chú \"Bán cho KH-01\"",
     "1. " + OPEN_KD1 + ", bấm PYC-01",
     "—",
     "- Tiêu đề \"Phiếu yêu cầu xuất bán hàng mượn: <mã PYC-01>\"\n"
     "- Góc phải \"KD-1 - 20/11/2026\"\n"
     "- Hợp đồng HDH-01, Loại Hàng bán, Cần lắp đặt Có, Phiếu xuất mượn YCXM-01 (bấm mở phiếu), Ghi chú, Phòng "
     "ban yêu cầu PKD1\n"
     "- Thông tin khách KH-01; mọi ô đều chỉ xem"),

    ("002", "Bảng hàng trên chi tiết", "P0",
     "Tiếp TC VII.001",
     "1. Xem tab Hàng hóa và tab Nhóm 1",
     "—",
     "- H1: Hợp đồng 10, Đã xuất kho 0, Bán hàng mượn 2, Được duyệt 0\n"
     "- Chi tiết: YCXM-01, Bán 2, Được duyệt 0\n"
     "- Tổng tiền bán, Tổng tiền trước thuế, Tiền VAT, Tổng tiền sau thuế khớp lúc gửi"),

    ("003", "Chi tiết sau khi kế toán kho tạo phiếu xuất bán", "P0",
     "PYC-03 Đã duyệt; phiếu xuất bán hàng mượn của PYC-03 xuất H1 2",
     "1. " + OPEN_KD1 + ", bấm PYC-03",
     "—",
     "- H1 Được duyệt 2; chi tiết YCXM-01 Được duyệt 2\n"
     "- Không có nút duyệt nào"),

    ("004", "Khung Ghi chú duyệt khi bị Không duyệt", "P0",
     "PYC-07 Không duyệt với ghi chú \"Sai giá\"",
     "1. " + OPEN_KD1 + ", bấm PYC-07",
     "—",
     "- Có khung \"Ghi chú duyệt\" hiện \"Sai giá\", chỉ xem\n"
     "- Không có nút Sửa, Gửi lại"),

    ("005", "Khung Thông tin thanh toán hợp đồng", "P1",
     "PYC-01 theo HDH-01 (hợp đồng thường, không có chiết khấu)",
     "1. Mở chi tiết PYC-01",
     "—",
     "- Có khung \"Thông tin thanh toán hợp đồng (HDH-01)\", thu gọn / mở được"),

    ("006", "Nút Quay lại", "P2",
     "PYC-01",
     "1. Mở chi tiết PYC-01, bấm \"Quay lại\"",
     "—",
     "- Về danh sách yêu cầu xuất bán hàng mượn"),

    ("007", "Chi tiết phiếu hợp đồng dịch vụ", "P1",
     "PYC-12 theo HDDV-01, bán H3 1",
     "1. Mở chi tiết PYC-12",
     "—",
     "- Chỉ có tab Hàng hóa, H3 Hợp đồng 4, Bán hàng mượn 1"),

    ("008", "Không có chức năng sửa / xóa", "P1",
     "PYC-01 Chờ duyệt; PYC-07 Không duyệt (cả hai do KD-1 lập)",
     "1. " + OPEN_KD1 + ", mở chi tiết và menu Hành động của PYC-01, PYC-07",
     "—",
     "- Không có Sửa, Xóa, Gửi lại ở đâu\n"
     "- Phiếu Không duyệt phải lập phiếu mới (cần nghiệp vụ xác nhận)"),
]
