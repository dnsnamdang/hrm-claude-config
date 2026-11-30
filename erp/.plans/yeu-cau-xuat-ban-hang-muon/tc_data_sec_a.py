# -*- coding: utf-8 -*-
"""Section I - IV cho man Yeu cau xuat ban hang muon."""
from tc_data_role import MENU, MENU_KT, MENU_CD, DATA, OPEN_KD1, OPEN_CREATE, OPEN_CREATE_HDH

LIST = ("KD-1 đã lập (hợp đồng HDH-01, khách KH-01):\n"
        "- PYC-01: Chờ duyệt, lập 20/11/2026\n"
        "- PYC-03: Đã duyệt, lập 05/11/2026, Người duyệt KT-K, Ngày duyệt 06/11/2026\n"
        "- PYC-06: Chờ TP duyệt, lập 24/11/2026\n"
        "- PYC-07: Không duyệt, lập 10/11/2026, Người duyệt KT-K")

SEC_I = [
    ("001", "Mở danh sách từ menu Khởi tạo", "P0",
     DATA + "\n" + LIST,
     "1. " + OPEN_KD1,
     "—",
     "- Tiêu đề \"Danh sách yêu cầu xuất bán hàng mượn\"\n"
     "- Có nút Tạo mới, Xuất Excel\n"
     "- Cột: STT, Ngày lập, Mã phiếu, Loại, Số hợp đồng, Khách hàng, Trạng thái, Người lập, Người duyệt, Ngày "
     "duyệt, Hành động"),

    ("002", "Mở danh sách từ menu Kế toán", "P1",
     LIST,
     "1. Đăng nhập KD-1, " + MENU_KT,
     "—",
     "- Mở cùng danh sách như menu Khởi tạo, cùng các phiếu PYC-01, PYC-03, PYC-06, PYC-07"),

    ("003", "Thứ tự dòng mới lập lên đầu", "P1",
     LIST,
     "1. " + OPEN_KD1,
     "—",
     "- Thứ tự: PYC-06, PYC-01, PYC-07, PYC-03"),

    ("004", "Nội dung một dòng đã duyệt", "P0",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Xem dòng PYC-03",
     "—",
     "- Ngày lập 05/11/2026; Mã phiếu dạng PYCXBHM-xxxxx, bấm mở chi tiết\n"
     "- Loại \"Hàng bán\"; Số hợp đồng HDH-01 bấm được, mở hợp đồng\n"
     "- Khách hàng \"<mã KH-01> - <tên KH-01>\"\n"
     "- Trạng thái \"Đã duyệt\" màu xanh; Người lập KD-1; Người duyệt KT-K; Ngày duyệt 06/11/2026"),

    ("005", "Màu và tên các trạng thái chờ", "P1",
     LIST,
     "1. " + OPEN_KD1,
     "—",
     "- PYC-01 \"Chờ duyệt\", PYC-06 \"Chờ TP duyệt\", PYC-07 \"Không duyệt\", đều màu đỏ\n"
     "- PYC-01, PYC-06 cột Người duyệt, Ngày duyệt trống"),

    ("006", "Menu Hành động của người lập", "P0",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Mở menu Hành động từng dòng",
     "—",
     "- Mọi dòng chỉ có \"In yêu cầu\"\n"
     "- Không có Sửa, Xóa"),

    ("007", "Menu Hành động của kế toán kho với phiếu Chờ duyệt", "P0",
     LIST,
     "1. Đăng nhập KT-K, " + MENU_CD + "\n"
     "2. Mở menu Hành động của PYC-01",
     "—",
     "- Có \"Tạo phiếu xuất bán hàng mượn\" và \"In yêu cầu\""),

    ("008", "Menu Hành động của Trưởng phòng với phiếu Chờ TP duyệt", "P0",
     LIST + "\nTP-1 có thêm quyền Kế toán kho để thấy menu Chờ duyệt",
     "1. Đăng nhập TP-1, " + MENU_CD + "\n"
     "2. Mở menu Hành động của PYC-06",
     "—",
     "- Có \"TP duyệt\" (mở chi tiết) và \"In yêu cầu\""),

    ("009", "Phân trang và STT", "P2",
     "KD-1 có 25 phiếu",
     "1. " + OPEN_KD1 + "\n"
     "2. Sang trang 2",
     "—",
     "- STT trang 2 nối tiếp trang 1"),

    ("010", "Danh sách trống", "P2",
     "KD-3 chưa lập phiếu nào, không có quyền xem",
     "1. Đăng nhập KD-3, " + MENU,
     "—",
     "- Bảng hiện thông báo không có dữ liệu, không báo lỗi"),

    ("011", "Danh sách có phiếu gắn hợp đồng mua trong nước", "P1",
     "Có 1 phiếu (PYCXBHM cũ) gắn hợp đồng mua trong nước; QL-T có quyền theo tổng công ty",
     "1. Đăng nhập QL-T, " + MENU,
     "—",
     "- Danh sách vẫn hiện bình thường, dòng đó cột Khách hàng trống, không báo lỗi"),
]

SEC_II = [
    ("001", "Danh sách chờ duyệt của kế toán kho", "P0",
     DATA + "\nPYC-01 (TPE, Chờ duyệt), PYC-09 (TPC, Chờ duyệt), PYC-03 (TPE, Đã duyệt), PYC-06 (TPE, Chờ TP "
     "duyệt)",
     "1. Đăng nhập KT-K, " + MENU_CD,
     "—",
     "- Thấy PYC-01\n"
     "- Không thấy PYC-09, PYC-03, PYC-06"),

    ("002", "Danh sách chờ duyệt của Trưởng phòng", "P0",
     "TP-1 (có thêm quyền Kế toán kho), quản lý PKD1; PYC-06 do KD-1 (PKD1) Chờ TP duyệt; PYC-08 do nhân viên "
     "PKD2 Chờ TP duyệt; PYC-01 Chờ duyệt",
     "1. Đăng nhập TP-1, " + MENU_CD,
     "—",
     "- Thấy PYC-06 và PYC-01\n"
     "- Không thấy PYC-08"),

    ("003", "Danh sách chờ duyệt của Ban giám đốc", "P0",
     "BGD-1 (TPE, có thêm quyền Kế toán kho); PYC-10 (TPE, Chờ BGD duyệt); PYC-11 (TPC, Chờ BGD duyệt)",
     "1. Đăng nhập BGD-1, " + MENU_CD,
     "—",
     "- Thấy PYC-10\n"
     "- Mong đợi: không thấy PYC-11 của công ty TPC\n"
     "- Lưu ý: theo code hiện tại thấy cả PYC-11 (Chờ BGD duyệt không lọc theo công ty) - ghi Failed"),

    ("004", "Menu Chờ duyệt chỉ hiện với kế toán kho", "P1",
     "TP-1 chỉ có quyền Trưởng phòng duyệt vượt hạn mức, không có quyền Kế toán kho; PYC-06 Chờ TP duyệt",
     "1. Đăng nhập TP-1, mở menu Chờ duyệt > \"Hàng hóa – dịch vụ – vận chuyển\"",
     "—",
     "- Mong đợi: Trưởng phòng có lối vào danh sách phiếu chờ mình duyệt\n"
     "- Lưu ý: theo code hiện tại không có mục \"Phiếu yêu cầu xuất bán hàng mượn chờ duyệt\" (chỉ hiện với "
     "quyền Kế toán kho), Trưởng phòng chỉ vào được qua thông báo - ghi Failed"),

    ("005", "Nhân viên thường gõ đường dẫn danh sách chờ duyệt", "P2",
     "KD-2 không có quyền nào; PYC-01 (TPE, Chờ duyệt) do KD-1 lập",
     "1. Đăng nhập KD-2, mở đường dẫn danh sách chờ duyệt",
     "—",
     "- Mong đợi: không thấy phiếu của người khác\n"
     "- Lưu ý: theo code hiện tại thấy PYC-01 (mọi phiếu Chờ duyệt của công ty), bấm vào thì ra trang không "
     "tìm thấy - ghi Failed"),
]

SEC_III = [
    ("001", "Lọc theo Mã phiếu", "P0",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Nhập một phần mã của PYC-03 vào ô Mã phiếu",
     "—",
     "- Chỉ còn PYC-03"),

    ("002", "Lọc theo Tên hàng / Mã hàng", "P1",
     LIST + "\nPYC-01 bán H1; PYC-03 bán H2",
     "1. " + OPEN_KD1 + "\n"
     "2. Nhập tên H2 vào ô Tên hàng\n"
     "3. Xóa, nhập mã H1 vào ô Mã hàng",
     "—",
     "- Bước 2: chỉ còn PYC-03\n"
     "- Bước 3: chỉ còn PYC-01"),

    ("003", "Lọc theo Số hợp đồng", "P0",
     LIST + "\nKD-1 có thêm PYC-12 theo HDDV-01",
     "1. " + OPEN_KD1 + "\n"
     "2. Nhập \"HDDV-01\" vào ô Số hợp đồng",
     "—",
     "- Chỉ còn PYC-12"),

    ("004", "Lọc theo Khách hàng", "P1",
     LIST + "\nPYC-12 theo HDDV-01 của khách KH-02",
     "1. " + OPEN_KD1 + "\n"
     "2. Chọn KH-02 ở ô Khách hàng",
     "—",
     "- Chỉ còn PYC-12"),

    ("005", "Lọc theo Trạng thái", "P0",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Chọn \"Không duyệt\" ở ô Trạng thái",
     "—",
     "- Chỉ còn PYC-07"),

    ("006", "Ô Trạng thái có đủ các trạng thái", "P1",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Mở ô Trạng thái",
     "—",
     "- Mong đợi: có Chờ TP duyệt, Chờ BGD duyệt, Đang quyết toán, Đã quyết toán để lọc PYC-06\n"
     "- Lưu ý: theo code hiện tại chỉ có Đã duyệt, Chờ duyệt, Đang tạo, Không duyệt (có Đang tạo nhưng màn "
     "không tạo được phiếu Đang tạo) - ghi Failed"),

    ("007", "Lọc theo Loại", "P2",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Chọn \"Hàng khuyến mãi\" ở ô Loại",
     "—",
     "- Bảng trống (màn chỉ tạo được loại Hàng bán)"),

    ("008", "Lọc theo Người lập / Người duyệt", "P1",
     "QL-C có quyền theo công ty; PYC-01 (KD-1), PYC-02 (KD-2); PYC-03 Người duyệt KT-K",
     "1. Đăng nhập QL-C, " + MENU + "\n"
     "2. Chọn KD-2 ở ô Người lập\n"
     "3. Bỏ chọn, chọn KT-K ở ô Người duyệt",
     "—",
     "- Bước 2: chỉ còn PYC-02\n"
     "- Bước 3: chỉ còn PYC-03, PYC-07"),

    ("009", "Lọc Từ ngày / Đến ngày tính trọn ngày cuối", "P0",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Chọn Từ ngày 05/11/2026, Đến ngày 20/11/2026",
     "—",
     "- Có PYC-03, PYC-07\n"
     "- Mong đợi: có cả PYC-01 lập ngày 20/11/2026\n"
     "- Lưu ý: theo code hiện tại PYC-01 không hiện (Đến ngày chỉ tính đến 0 giờ ngày đó) - ghi Failed"),

    ("010", "Lọc Công ty / Phòng ban theo quyền tổng công ty", "P1",
     "QL-T có quyền theo tổng công ty; PYC-01 (TPE, PKD1), PYC-09 (TPC, PKD9)",
     "1. Đăng nhập QL-T, " + MENU + "\n"
     "2. Chọn Công ty TPC",
     "—",
     "- Chỉ còn PYC-09"),

    ("011", "Kết hợp nhiều điều kiện lọc", "P1",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Chọn Trạng thái \"Chờ duyệt\", nhập \"HDH-01\" vào Số hợp đồng",
     "—",
     "- Chỉ còn PYC-01"),

    ("012", "Bỏ lọc trả lại danh sách đầy đủ", "P2",
     LIST,
     "1. " + OPEN_KD1 + "\n"
     "2. Lọc Trạng thái \"Không duyệt\", sau đó bấm xóa bộ lọc",
     "—",
     "- Hiện lại đủ 4 phiếu"),
]

SEC_IV = [
    ("001", "Mở form tạo mới", "P0",
     DATA,
     "1. " + OPEN_CREATE,
     "—",
     "- Ô Hợp đồng / đơn hàng trống, ghi \"Chưa chọn hợp đồng\"\n"
     "- Loại \"Hàng bán\", không đổi được\n"
     "- Có Cần lắp đặt (Có / Không), Phiếu xuất mượn \"Chưa chọn phiếu xuất mượn\", Ghi chú\n"
     "- Nút \"Gửi\" mờ, có nút \"Hủy\""),

    ("002", "Ô tìm hợp đồng chỉ có hợp đồng mình lập đang được xuất hàng", "P0",
     DATA + "\nHDH-02 do KD-2 lập; HDH-03 do KD-1 lập nhưng chưa được duyệt xuất hàng",
     "1. " + OPEN_CREATE + "\n"
     "2. Bấm nút tìm hợp đồng, tìm \"HDH\"",
     "—",
     "- Có HDH-01\n"
     "- Không có HDH-02, HDH-03"),

    ("003", "Chọn hợp đồng hãng", "P0",
     DATA,
     "1. " + OPEN_CREATE_HDH,
     "—",
     "- Hiện hộp hỏi \"Nếu bạn thay đổi hợp đồng các hàng hóa hiện có sẽ bị thay thế!\"; bấm Xác nhận thì ô "
     "hợp đồng ghi HDH-01\n"
     "- Hiện Mã khách hàng, Khách hàng, CMT/MST, Số điện thoại, Địa chỉ của KH-01\n"
     "- Hiện ô Nhóm VAT và Chọn nhóm hàng hóa; nút \"Thêm phiếu xuất mượn\" hiện ra"),

    ("004", "Hợp đồng chỉ có một mức VAT tự chọn Nhóm VAT", "P1",
     DATA,
     "1. " + OPEN_CREATE_HDH,
     "—",
     "- Nhóm VAT tự chọn 10%\n"
     "- Ô Chọn nhóm hàng hóa chỉ có \"Nhóm 1\""),

    ("005", "Hợp đồng nhiều mức VAT", "P1",
     "HDH-04 do KD-1 lập có Nhóm 1 (VAT 10%) và Nhóm 2 (VAT 8%)",
     "1. " + OPEN_CREATE + ", chọn HDH-04\n"
     "2. Chọn Nhóm VAT 8%",
     "—",
     "- Bước 1: Nhóm VAT trống, phải chọn\n"
     "- Bước 2: Ô Chọn nhóm hàng hóa chỉ còn Nhóm 2; chỉ có một nhóm nên tự chọn, tab \"Nhóm 2\" hiện ra"),

    ("006", "Chọn nhóm hàng hóa hiện tab hàng của nhóm", "P0",
     DATA,
     "1. " + OPEN_CREATE_HDH + "\n"
     "2. Chọn \"Nhóm 1\" ở Chọn nhóm hàng hóa",
     "—",
     "- Có tab \"Hàng hóa\" và tab \"Nhóm 1\"\n"
     "- Tab Nhóm 1: H1 (SL hợp đồng 10, đã xuất kho 0), H2 (SL 5, đã xuất 0), giá niêm yết, đơn giá bán, VAT 10%\n"
     "- Chưa thêm phiếu mượn: các dòng ghi \"Chưa có phiếu mượn\""),

    ("007", "Chọn hợp đồng dịch vụ bảo hành sửa chữa", "P1",
     DATA,
     "1. " + OPEN_CREATE + ", chọn HDDV-01",
     "—",
     "- Không có ô Nhóm VAT, Chọn nhóm hàng hóa\n"
     "- Tab Hàng hóa có H3 (SL hợp đồng 4), có cột Chiết khấu"),

    ("008", "Đổi hợp đồng thay thế hàng và phiếu mượn", "P0",
     DATA,
     "1. " + OPEN_CREATE_HDH + ", chọn Nhóm 1, thêm YCXM-01\n"
     "2. Bấm nút tìm hợp đồng, chọn HDDV-01, bấm \"Xác nhận\"",
     "—",
     "- Bảng hàng thay bằng hàng của HDDV-01\n"
     "- Phiếu xuất mượn về \"Chưa chọn phiếu xuất mượn\"\n"
     "- Khách hàng theo HDDV-01"),

    ("009", "Đổi hợp đồng rồi bấm Hủy ở hộp hỏi", "P2",
     DATA,
     "1. " + OPEN_CREATE_HDH + "\n"
     "2. Bấm nút tìm hợp đồng, chọn HDDV-01, bấm \"Hủy\"",
     "—",
     "- Form giữ nguyên HDH-01 và dữ liệu đã nhập"),

    ("010", "Tạo từ menu Hành động của danh sách hợp đồng hãng", "P0",
     DATA,
     "1. Đăng nhập KD-1, mở danh sách hợp đồng hãng\n"
     "2. Mở menu Hành động của HDH-01, bấm \"Yêu cầu xuất bán hàng mượn\"",
     "—",
     "- Mở tab mới form tạo yêu cầu, hợp đồng HDH-01 đã chọn sẵn"),

    ("011", "Mở form với hợp đồng của người khác qua đường dẫn", "P1",
     "HDH-02 do KD-2 lập",
     "1. Đăng nhập KD-1, mở form tạo mới với hợp đồng HDH-02 trên đường dẫn",
     "—",
     "- Không tải được hàng của HDH-02, form báo lỗi, nút Gửi mờ"),

    ("012", "Bấm Hủy trên form", "P2",
     DATA,
     "1. " + OPEN_CREATE_HDH + "\n"
     "2. Bấm \"Hủy\"",
     "—",
     "- Về danh sách, không tạo phiếu nào"),
]
