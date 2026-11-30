# -*- coding: utf-8 -*-
"""Khoi 9 muc mo ta + nhom TC phan quyen cho man ERP 'Yeu cau xuat ban hang muon'."""

MENU = "Mở menu Khởi tạo > mục \"Hàng hóa\" > nhóm \"Mượn hàng\" > bấm \"Phiếu Yêu cầu xuất bán hàng mượn\""
MENU_KT = "Mở menu Kế toán > mục \"Hàng hoá – Dịch vụ – Vận chuyển\" > nhóm \"Mượn hàng\" > bấm \"Yêu cầu xuất bán hàng mượn\""
MENU_CD = ("Mở menu Chờ duyệt > mục \"Hàng hóa – dịch vụ – vận chuyển\" > nhóm \"Hàng mượn\" > bấm "
           "\"Phiếu yêu cầu xuất bán hàng mượn chờ duyệt\"")

# Du lieu mau dung chung
DATA = ("Công ty TPE có phòng PKD1, PKD2; công ty TPC có phòng PKD9.\n"
        "Tài khoản:\n"
        "- KD-1, KD-2: nhân viên PKD1 (TPE), không có quyền \"Xem phiếu yêu cầu xuất bán hàng mượn\"\n"
        "- KT-K: kế toán kho TPE (quyền \"Kế toán kho\"); KT-C: kế toán kho TPC\n"
        "- TP-1: quyền \"Trưởng phòng duyệt xuất hàng vượt hạn mức công nợ\", quản lý PKD1\n"
        "- BGD-1: quyền \"Ban giám đốc duyệt xuất hàng vượt hạn mức công nợ\" (TPE)\n"
        "Hợp đồng hãng HDH-01 do KD-1 lập, khách KH-01, đã được xuất hàng, có hỗ trợ hạch toán; nhóm hàng "
        "\"Nhóm 1\" VAT 10%: H1 SL hợp đồng 10 (đã xuất 0), H2 SL hợp đồng 5 (đã xuất 0).\n"
        "Hợp đồng dịch vụ bảo hành sửa chữa HDDV-01 do KD-1 lập: H3 SL 4.\n"
        "Phiếu yêu cầu xuất hàng mượn YCXM-01 do KD-1 lập, đã xuất kho: mượn H1 6 cái, H2 2 cái.\n"
        "Phiếu yêu cầu xuất hàng mượn YCXM-02 do KD-2 lập, đã xuất kho: mượn H1 3 cái.\n"
        "KH-01 khai báo hạn mức công nợ xuất hàng tại TPE 100.000.000 đ, công nợ hiện tại của KD-1 với KH-01 "
        "là 20.000.000 đ")

OPEN_KD1 = "Đăng nhập KD-1, " + MENU
OPEN_CREATE = "Đăng nhập KD-1, " + MENU + ", bấm \"Tạo mới\""
OPEN_CREATE_HDH = ("Đăng nhập KD-1, " + MENU + ", bấm \"Tạo mới\", bấm nút tìm hợp đồng, chọn HDH-01, "
                   "bấm \"Xác nhận\"")

DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     "Phiếu yêu cầu xuất bán hàng mượn: nhân viên kinh doanh đã mượn hàng ra khỏi kho (phiếu yêu cầu xuất hàng "
     "mượn đã xuất) và nay muốn bán chính số hàng đó cho khách theo một hợp đồng hãng hoặc hợp đồng dịch vụ "
     "bảo hành sửa chữa.\n"
     "Người dùng làm được:\n"
     "- Tạo yêu cầu: chọn hợp đồng, Nhóm VAT, nhóm hàng (hợp đồng hãng), chọn Cần lắp đặt, thêm các phiếu xuất "
     "mượn, nhập số lượng bán theo từng phiếu mượn, bấm \"Gửi\".\n"
     "- Vượt hạn mức công nợ: xác nhận để gửi Trưởng phòng duyệt, Trưởng phòng duyệt hoặc chuyển Ban giám đốc.\n"
     "- Kế toán kho: \"Không duyệt\" hoặc \"Tạo phiếu xuất bán hàng mượn\" (phiếu yêu cầu sang Đã duyệt).\n"
     "- In yêu cầu, Xuất Excel danh sách."),

    ("2. Đối tượng được tính / hiển thị",
     "- Danh sách (menu Khởi tạo / Kế toán): phiếu trong phạm vi quyền \"Xem phiếu yêu cầu xuất bán hàng mượn\", "
     "mới lập lên đầu. Không có quyền xem: chỉ phiếu mình lập.\n"
     "- Danh sách chờ duyệt: Chờ duyệt của công ty mình; thêm Chờ TP duyệt của phòng mình quản lý (Trưởng "
     "phòng) và Chờ BGD duyệt (Ban giám đốc).\n"
     "- Số phiếu: PYCXBHM-<5 chữ số>, ví dụ PYCXBHM-04387.\n"
     "- Ô chọn phiếu xuất mượn: chỉ phiếu yêu cầu xuất hàng mượn do mình lập, đã xuất hàng."),

    ("3. Đối tượng bị ẩn / không tính",
     "- Phiếu ngoài phạm vi quyền xem.\n"
     "- Ô chọn hợp đồng: chỉ hợp đồng mình lập và đang được xuất hàng.\n"
     "- Phiếu xuất mượn của người khác, phiếu chưa xuất hàng.\n"
     "- Hàng hợp đồng không có phiếu mượn nào: dòng mờ, ghi \"Chưa có phiếu mượn\".\n"
     "- Bản in chỉ in hàng có số lượng bán lớn hơn 0."),

    ("4. Bộ lọc thời gian áp dụng cho",
     "Ô Từ ngày / Đến ngày lọc theo Ngày lập phiếu. Mong đợi tính trọn ngày Đến ngày (xem mục 9)."),

    ("5. Cấu trúc dữ liệu / cây phân cấp",
     "Bộ lọc: Mã phiếu, Tên hàng, Mã hàng, Loại, Số hợp đồng, Khách hàng, Trạng thái, Người duyệt, Người lập, "
     "Từ ngày / Đến ngày, Công ty / Phòng ban (theo quyền xem).\n"
     "Bảng: STT, Ngày lập, Mã phiếu, Loại, Số hợp đồng, Khách hàng, Trạng thái, Người lập, Người duyệt, Ngày "
     "duyệt, Hành động.\n"
     "Form: Hợp đồng / đơn hàng, Loại (cố định Hàng bán), Cần lắp đặt, Nhóm VAT, Chọn nhóm hàng hóa, Phiếu xuất "
     "mượn, Ghi chú, thông tin khách; bảng hàng: SL Hợp đồng, Đã xuất kho, Bán hàng mượn, Được duyệt, chi tiết "
     "theo Phiếu mượn / Bán / Được duyệt, giá, VAT, thành tiền; khung Thông tin thanh toán hợp đồng.\n"
     "Trạng thái: Chờ duyệt, Chờ TP duyệt, Chờ BGD duyệt, Đã duyệt, Không duyệt, Đang quyết toán, Đã quyết "
     "toán (hai trạng thái cuối do quyết toán hợp đồng gán)."),

    ("6. Quy tắc cộng dồn / deduplicate",
     "- Một phiếu xuất mượn chỉ thêm một lần.\n"
     "- SL bán theo phiếu mượn không vượt SL còn đang mượn (đã xuất trừ đã trả, đang trả, đang chờ bán).\n"
     "- Tổng SL bán một hàng không vượt SL hợp đồng trừ đã xuất và đang chờ xuất.\n"
     "- Đổi hợp đồng: bảng hàng và phiếu mượn bị thay thế.\n"
     "- Tạo phiếu xuất bán hàng mượn: phiếu yêu cầu sang Đã duyệt, ghi Người duyệt, Ngày duyệt."),

    ("7. Phân quyền cấp",
     "- Mở danh sách, tạo phiếu: mọi tài khoản đăng nhập (hợp đồng và phiếu mượn phải do mình lập).\n"
     "- \"Xem phiếu yêu cầu xuất bán hàng mượn - theo tổng công ty / công ty / phòng ban\": mở rộng danh sách.\n"
     "- \"Kế toán kho\": thấy phiếu (trừ Đang tạo), Không duyệt và Tạo phiếu xuất bán hàng mượn khi Chờ duyệt.\n"
     "- Trưởng phòng duyệt vượt hạn mức: TP duyệt / Chuyển BGD / Không duyệt phiếu Chờ TP duyệt của phòng mình "
     "quản lý.\n"
     "- Ban giám đốc duyệt vượt hạn mức: BGD duyệt / Không duyệt phiếu Chờ BGD duyệt.\n"
     "- Không có chức năng sửa, xóa phiếu.\n"
     "Các TC gọi thẳng chức năng bằng công cụ kiểm thử API dành cho tester kỹ thuật."),

    ("8. Cách tính các ô thống kê",
     "- Ô \"Yêu cầu xuất bán hàng mượn chờ duyệt\" trên trang chủ (chỉ người có quyền Kế toán kho): Chờ duyệt "
     "của công ty mình, cộng Chờ TP duyệt của phòng mình quản lý (nếu có quyền Trưởng phòng), cộng Chờ BGD "
     "duyệt (nếu có quyền Ban giám đốc).\n"
     "- Tổng tiền bán, Tổng tiền trước thuế, Tiền VAT, Tổng tiền sau thuế cộng theo SL bán từng hàng."),

    ("9. Ghi chú đọc bảng",
     "Các bẫy dễ sai nhất (theo code hiện tại, ghi Failed nếu nghiệp vụ yêu cầu khác):\n"
     "- TP duyệt / BGD duyệt / Chuyển BGD không kiểm tra quyền và trạng thái: ai đăng nhập gọi thẳng đường dẫn "
     "cũng đổi được trạng thái phiếu bất kỳ (kể cả Đã duyệt, Không duyệt).\n"
     "- Trạng thái lúc Gửi do trình duyệt gửi lên: gọi thẳng chức năng tạo được phiếu Đã duyệt ngay, hoặc bỏ "
     "qua kiểm tra hạn mức công nợ.\n"
     "- Phiếu Chờ TP duyệt / Chờ BGD duyệt không giữ số lượng phiếu mượn: lập phiếu thứ hai bán trùng số hàng "
     "mượn vẫn được.\n"
     "- Quyền xem theo phòng ban mở được chi tiết phiếu của mọi phòng, mọi công ty.\n"
     "- Lọc Đến ngày bỏ sót phiếu lập trong chính ngày đó.\n"
     "- Ô lọc Trạng thái thiếu Chờ TP duyệt, Chờ BGD duyệt, Đang quyết toán, Đã quyết toán.\n"
     "- Cần lắp đặt bắt buộc nhưng không chọn vẫn gửi được (lưu là Không)."),
]


ROLE_TCS = [
    ("00", "Không có quyền xem chỉ thấy phiếu mình lập", "P0",
     DATA + "\nPYC-01 do KD-1 lập (Chờ duyệt), PYC-02 do KD-2 lập (Chờ duyệt)",
     "1. Đăng nhập KD-1\n"
     "2. " + MENU,
     "Tài khoản: KD-1",
     "- Mở trang \"Danh sách yêu cầu xuất bán hàng mượn\"\n"
     "- Thấy PYC-01, không thấy PYC-02\n"
     "- Không có ô lọc Công ty, Phòng ban"),

    ("01", "Quyền theo phòng ban thấy phiếu phòng mình quản lý", "P0",
     "QL-P có quyền \"Xem phiếu yêu cầu xuất bán hàng mượn - theo phòng ban\", quản lý PKD1; PYC-01 do KD-1 "
     "(PKD1) lập, PYC-05 do nhân viên PKD2 lập",
     "1. Đăng nhập QL-P, " + MENU,
     "—",
     "- Thấy PYC-01, không thấy PYC-05\n"
     "- Có ô lọc Phòng ban"),

    ("02", "Quyền theo công ty thấy phiếu công ty mình", "P0",
     "QL-C có quyền \"Xem ... - theo công ty\" tại TPE; PYC-01 (TPE), PYC-09 (TPC)",
     "1. Đăng nhập QL-C, " + MENU,
     "—",
     "- Thấy PYC-01, không thấy PYC-09"),

    ("03", "Quyền theo tổng công ty thấy mọi công ty", "P0",
     "QL-T có quyền \"Xem ... - theo tổng công ty\"; PYC-01 (TPE), PYC-09 (TPC)",
     "1. Đăng nhập QL-T, " + MENU,
     "—",
     "- Thấy cả PYC-01 và PYC-09\n"
     "- Có ô lọc Công ty và Phòng ban"),

    ("04", "Quyền theo phòng ban mở chi tiết phiếu phòng khác qua đường dẫn", "P0",
     "QL-P có quyền theo phòng ban, quản lý PKD1; PYC-05 do nhân viên PKD2 lập; PYC-09 của TPC",
     "1. Đăng nhập QL-P, dán đường dẫn chi tiết PYC-05\n"
     "2. Dán đường dẫn chi tiết PYC-09",
     "—",
     "- Mong đợi: cả hai ra trang không tìm thấy (ngoài phạm vi phòng ban)\n"
     "- Lưu ý: theo code hiện tại mở được cả hai (quyền theo phòng ban được xem chi tiết mọi phiếu) - ghi "
     "Failed"),

    ("05", "Người không có quyền mở chi tiết phiếu của người khác", "P0",
     "KD-2 không có quyền xem, không phải kế toán kho; PYC-01 do KD-1 lập",
     "1. Đăng nhập KD-2, dán đường dẫn chi tiết PYC-01\n"
     "2. Dán đường dẫn In yêu cầu PYC-01",
     "—",
     "- Cả hai ra trang không tìm thấy"),

    ("06", "Kế toán kho mở được chi tiết phiếu của công ty mình", "P0",
     "KT-K không có quyền xem riêng; PYC-01 (TPE) Chờ duyệt",
     "1. Đăng nhập KT-K, " + MENU_CD + "\n"
     "2. Bấm mã phiếu PYC-01",
     "—",
     "- Mở được chi tiết, có nút \"Không duyệt\" và \"Tạo phiếu xuất bán hàng mượn\""),

    ("07", "Kế toán kho công ty khác mở phiếu qua đường dẫn", "P1",
     "KT-C là kế toán kho TPC; PYC-01 của TPE, Chờ duyệt",
     "1. Đăng nhập KT-C, dán đường dẫn chi tiết PYC-01",
     "—",
     "- Mong đợi: trang không tìm thấy, hoặc không có nút duyệt\n"
     "- Lưu ý: theo code hiện tại mở được và có nút \"Không duyệt\", \"Tạo phiếu xuất bán hàng mượn\" (không "
     "xét công ty) - ghi Failed"),

    ("08", "Người lập không có nút duyệt trên phiếu của mình", "P0",
     "PYC-01 do KD-1 lập, Chờ duyệt",
     "1. " + OPEN_KD1 + ", bấm PYC-01\n"
     "2. Mở menu Hành động của PYC-01",
     "—",
     "- Chi tiết chỉ có nút \"Quay lại\"\n"
     "- Menu Hành động chỉ có \"In yêu cầu\""),

    ("09", "Trưởng phòng không quản lý phòng của người lập", "P0",
     "TP-2 có quyền Trưởng phòng duyệt vượt hạn mức, quản lý PKD2 và có quyền xem theo công ty; PYC-06 do "
     "KD-1 (PKD1) lập, Chờ TP duyệt",
     "1. Đăng nhập TP-2, mở chi tiết PYC-06",
     "—",
     "- Không có nút \"TP duyệt\", \"Chuyển BGD duyệt\", \"Không duyệt\""),

    ("10", "Gọi thẳng chức năng Không duyệt khi không có quyền", "P1",
     "KD-2 không có quyền; PYC-01 Chờ duyệt",
     "1. Dùng công cụ kiểm thử API gọi thẳng chức năng Không duyệt PYC-01 với ghi chú \"test\"",
     "—",
     "- Báo \"Không đủ quyền!\", PYC-01 vẫn Chờ duyệt"),

    ("11", "Gọi thẳng chức năng TP duyệt khi không có quyền", "P0",
     "KD-2 không có quyền duyệt nào; PYC-06 Chờ TP duyệt; PYC-07 Không duyệt",
     "1. Đăng nhập KD-2, dán đường dẫn TP duyệt của PYC-06\n"
     "2. Dán đường dẫn TP duyệt của PYC-07",
     "—",
     "- Mong đợi: báo không đủ quyền, hai phiếu giữ nguyên trạng thái\n"
     "- Lưu ý: theo code hiện tại báo \"Phiếu đã được duyệt thành công\", cả PYC-06 và PYC-07 chuyển Chờ duyệt "
     "(không kiểm tra quyền, không kiểm tra trạng thái) - ghi Failed"),

    ("12", "Gọi thẳng chức năng Chuyển BGD duyệt khi không có quyền", "P0",
     "KD-2 không có quyền; PYC-03 đã Đã duyệt (đã có phiếu xuất bán hàng mượn)",
     "1. Đăng nhập KD-2, dán đường dẫn Chuyển BGD duyệt của PYC-03",
     "—",
     "- Mong đợi: báo không đủ quyền, PYC-03 vẫn Đã duyệt\n"
     "- Lưu ý: theo code hiện tại báo \"Chuyển BGD duyệt thành công!\", PYC-03 về Chờ BGD duyệt, Ban giám đốc "
     "nhận thông báo - ghi Failed"),
]
