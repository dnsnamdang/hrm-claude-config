# -*- coding: utf-8 -*-
"""Section I - III cho man Phieu xuat ban hang muon: danh sach, bo loc."""
from tc_data_role import MENU, DATA, OPEN_KTK1

LIST = ("KTK-1 đã lập:\n"
        "- PXBHM-01: từ YC-01, HD-DV01, KH-01, người yêu cầu KD-1 (PKD1), lập 20/11/2026 10:15\n"
        "- PXBHM-03: từ YC-03, HD-H01, KH-01, người yêu cầu KD-2 (PKD2), lập 05/11/2026 08:00\n"
        "- PXBHM-04: từ YC-04, HD-H05 của khách KH-05, người yêu cầu KD-1, lập 25/11/2026 16:40, có hàng H5")

SEC_I = [
    ("001", "Mở danh sách từ menu", "P0",
     DATA + "\n" + LIST,
     "1. " + OPEN_KTK1,
     "—",
     "- Tiêu đề trang \"Danh sách phiếu xuất bán hàng mượn\"\n"
     "- Có nút \"Xuất excel\", không có nút Tạo mới\n"
     "- Cột: STT, Mã phiếu, Loại, Số hợp đồng, Khách hàng, Phiếu yêu cầu, Người yêu cầu, Người lập, Ngày lập, "
     "Hành động"),

    ("002", "Thứ tự mới lập lên đầu", "P1",
     LIST,
     "1. " + OPEN_KTK1,
     "—",
     "- Thứ tự: PXBHM-04, PXBHM-01, PXBHM-03"),

    ("003", "Nội dung một dòng", "P0",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Xem dòng PXBHM-01",
     "—",
     "- Mã phiếu dạng PXBHM-xxxxx, bấm mở chi tiết phiếu\n"
     "- Loại \"Hàng bán\"\n"
     "- Số hợp đồng HD-DV01 (bấm được), Khách hàng \"<mã KH-01> - <tên KH-01>\"\n"
     "- Phiếu yêu cầu là mã YC-01, bấm mở chi tiết phiếu yêu cầu\n"
     "- Người yêu cầu KD-1, Người lập KTK-1, Ngày lập 20/11/2026"),

    ("004", "Menu Hành động của dòng", "P2",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Bấm nút Hành động ở dòng PXBHM-01",
     "—",
     "- Mong đợi: có ít nhất thao tác In phiếu\n"
     "- Lưu ý: theo code hiện tại menu Hành động mở ra trống (thao tác In đã bị tắt) - ghi Failed"),

    ("005", "Danh sách không có phiếu", "P2",
     "KTK-N là kế toán kho mới, chưa lập phiếu nào, không có quyền xem theo phạm vi",
     "1. Đăng nhập KTK-N, " + MENU,
     "—",
     "- Bảng báo không có dữ liệu, nút Xuất excel vẫn hiện"),

    ("006", "Phân trang", "P2",
     "KTK-C thấy 30 phiếu",
     "1. Đăng nhập KTK-C, " + MENU + "\n"
     "2. Chuyển sang trang 2",
     "—",
     "- Trang 1 có số dòng theo cỡ trang mặc định, trang 2 có số dòng còn lại\n"
     "- STT ở trang 2 nối tiếp trang 1"),

    ("007", "Bấm mã phiếu yêu cầu trên dòng", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Bấm YC-01 ở cột Phiếu yêu cầu",
     "—",
     "- Mở trang chi tiết phiếu yêu cầu YC-01, trạng thái Đã duyệt"),
]

SEC_II = [
    ("001", "Lọc theo Mã phiếu", "P0",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập \"00001\" (phần số của PXBHM-01) vào ô Mã phiếu",
     "Mã phiếu: phần số của PXBHM-01",
     "- Chỉ còn PXBHM-01 (và các phiếu khác có mã chứa chuỗi này)"),

    ("002", "Lọc theo Loại Hàng khuyến mãi", "P1",
     LIST + "\nCả 3 phiếu đều là Hàng bán",
     "1. " + OPEN_KTK1 + "\n"
     "2. Chọn Loại \"Hàng khuyến mãi\"",
     "—",
     "- Mong đợi: bảng không còn dòng nào\n"
     "- Lưu ý: theo code hiện tại vẫn hiện đủ 3 phiếu (ô Loại không được áp dụng khi lọc) - ghi Failed"),

    ("003", "Lọc theo Số hợp đồng", "P0",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập \"HD-H0\" vào ô Số hợp đồng",
     "—",
     "- Còn PXBHM-03 và PXBHM-04, không còn PXBHM-01"),

    ("004", "Lọc theo Khách hàng", "P0",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Chọn Khách hàng KH-01",
     "—",
     "- Mong đợi: còn PXBHM-01 và PXBHM-03\n"
     "- Lưu ý: theo code hiện tại bảng không còn dòng nào (lọc khách hàng chỉ dò trên các loại hợp đồng cũ, "
     "không gồm hợp đồng hãng và hợp đồng dịch vụ) - ghi Failed"),

    ("005", "Lọc theo Phiếu yêu cầu", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập mã YC-03 vào ô Phiếu yêu cầu",
     "—",
     "- Chỉ còn PXBHM-03"),

    ("006", "Lọc theo Tên, mã hàng hóa", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập mã hàng H5 vào ô \"Tên, mã hàng hóa\"",
     "—",
     "- Chỉ còn PXBHM-04"),

    ("007", "Lọc theo Người yêu cầu", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Chọn Người yêu cầu KD-2",
     "—",
     "- Chỉ còn PXBHM-03"),

    ("008", "Lọc theo Người lập", "P1",
     "KTK-C thấy PXBHM-01 (KTK-1 lập) và PXBHM-02 (KTK-C lập)",
     "1. Đăng nhập KTK-C, " + MENU + "\n"
     "2. Chọn Người lập KTK-C",
     "—",
     "- Chỉ còn PXBHM-02"),

    ("009", "Lọc Từ ngày - Đến ngày gồm phiếu lập trong ngày cuối", "P0",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Từ ngày 20/11/2026, Đến ngày 25/11/2026",
     "—",
     "- Mong đợi: còn PXBHM-01 (lập 20/11) và PXBHM-04 (lập 25/11 16:40)\n"
     "- Lưu ý: theo code hiện tại không có PXBHM-04 (Đến ngày chỉ tính tới 0 giờ của ngày đó) - ghi Failed"),

    ("010", "Lọc Từ ngày = Đến ngày", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Từ ngày 20/11/2026, Đến ngày 20/11/2026",
     "—",
     "- Mong đợi: còn PXBHM-01\n"
     "- Lưu ý: theo code hiện tại bảng trống (đã thử trên dữ liệu thật với phiếu PXBHM-04312) - ghi Failed"),

    ("011", "Lọc chỉ Từ ngày", "P2",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Từ ngày 21/11/2026",
     "—",
     "- Chỉ còn PXBHM-04"),

    ("012", "Lọc Phòng ban theo phòng của người yêu cầu", "P1",
     "KTK-C (quyền theo công ty) thấy PXBHM-01 (người yêu cầu KD-1 thuộc PKD1) và PXBHM-03 (người yêu cầu KD-2 "
     "thuộc PKD2); cả hai do KTK-1 (phòng Kế toán) lập",
     "1. Đăng nhập KTK-C, " + MENU + "\n"
     "2. Chọn Phòng ban PKD1",
     "—",
     "- Chỉ còn PXBHM-01 (ô Phòng ban lọc theo phòng của người yêu cầu, không theo người lập)"),

    ("013", "Lọc Công ty với quyền tổng công ty", "P1",
     "PXBHM-01 (TPE), PXBHM-09 (TPC)",
     "1. Đăng nhập KTK-T, " + MENU + "\n"
     "2. Chọn Công ty TPC",
     "—",
     "- Chỉ còn PXBHM-09"),

    ("014", "Lọc Bộ phận với quyền theo phòng ban", "P2",
     "KTK-P (quyền theo phòng ban) thấy PXBHM-01 do người bộ phận BP-1 lập và PXBHM-05 do người bộ phận BP-2 "
     "lập",
     "1. Đăng nhập KTK-P, " + MENU + "\n"
     "2. Chọn Bộ phận BP-1",
     "—",
     "- Mong đợi: chỉ còn PXBHM-01\n"
     "- Lưu ý: theo code hiện tại vẫn hiện cả hai (ô Bộ phận không được áp dụng khi lọc) - ghi Failed"),

    ("015", "Kết hợp nhiều điều kiện lọc", "P1",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Số hợp đồng \"HD-H0\", chọn Người yêu cầu KD-1",
     "—",
     "- Chỉ còn PXBHM-04"),

    ("016", "Xóa điều kiện lọc", "P2",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Lọc Số hợp đồng \"HD-H0\", sau đó xóa trắng ô này",
     "—",
     "- Bảng hiện lại đủ 3 phiếu"),

    ("017", "Ký tự đặc biệt trong ô Mã phiếu", "P2",
     LIST,
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập \"%' or 1=1 --\" vào ô Mã phiếu",
     "—",
     "- Bảng không có dòng nào, không báo lỗi"),
]
