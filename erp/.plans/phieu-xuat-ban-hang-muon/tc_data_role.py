# -*- coding: utf-8 -*-
"""Khoi 9 muc mo ta + nhom TC phan quyen cho man ERP 'Phieu xuat ban hang muon'."""

MENU = "mở menu Kế toán > mục \"Hàng hoá – Dịch vụ – Vận chuyển\" > nhóm \"Mượn hàng\" > bấm \"Phiếu xuất bán hàng mượn\""
MENU_YC = "mở menu Kế toán > mục \"Hàng hoá – Dịch vụ – Vận chuyển\" > nhóm \"Mượn hàng\" > bấm \"Yêu cầu xuất bán hàng mượn\""

# Du lieu mau dung chung
DATA = ("Công ty TPE có phòng PKD1, PKD2; công ty TPC có phòng PKD9.\n"
        "Tài khoản:\n"
        "- KTK-1: kế toán kho TPE, có quyền \"Quản lý kế toán kho\", không có quyền xem phiếu xuất bán hàng mượn "
        "theo phạm vi\n"
        "- KTK-C: kế toán kho TPE, có thêm quyền \"Xem phiếu xuất bán hàng mượn - theo công ty\"\n"
        "- KTK-T: kế toán kho, có thêm quyền \"Xem phiếu xuất bán hàng mượn - theo tổng công ty\"\n"
        "- KD-1: nhân viên kinh doanh PKD1, không có quyền \"Quản lý kế toán kho\"\n"
        "Khách hàng KH-01 có:\n"
        "- HD-DV01: hợp đồng dịch vụ (HĐBH) do KD-1 lập, có hàng H1 SL 10 (ĐVT Cái), giá bán 1.000.000, VAT 10%, "
        "đã có hạch toán hợp đồng; chưa xuất kho theo hợp đồng\n"
        "- HD-H01: hợp đồng hãng do KD-1 lập, có hàng H2 SL 5, giá bán 2.000.000, VAT 10%, đã có hạch toán\n"
        "Phiếu xuất mượn đã xuất kho cho KH-01:\n"
        "- PXM-01: H1 SL 4, giá xuất kho 600.000 / cái\n"
        "- PXM-02: H1 SL 3, giá xuất kho 650.000 / cái\n"
        "- PXM-03: H2 SL 5, giá xuất kho 1.200.000 / cái\n"
        "Phiếu yêu cầu xuất bán hàng mượn (do KD-1 lập, Chờ duyệt):\n"
        "- YC-01: HD-DV01, bán H1 lấy từ PXM-01 SL 4 và PXM-02 SL 2\n"
        "- YC-02: HD-H01, bán H2 lấy từ PXM-03 SL 3")

OPEN_KTK1 = "Đăng nhập KTK-1, " + MENU
OPEN_CREATE_YC01 = ("Đăng nhập KTK-1, " + MENU_YC + ", ở dòng YC-01 bấm Hành động > \"Tạo phiếu xuất bán hàng "
                    "mượn\"")

DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     "Phiếu xuất bán hàng mượn: kế toán kho chốt việc bán lại cho khách số hàng khách đang mượn (đã xuất kho "
     "bằng phiếu xuất mượn) theo một hợp đồng.\n"
     "Người dùng làm được:\n"
     "- Xem danh sách phiếu xuất bán hàng mượn, lọc, xuất Excel danh sách.\n"
     "- Tạo phiếu từ một Phiếu yêu cầu xuất bán hàng mượn đang Chờ duyệt: nhập số lượng bán của từng phiếu mượn "
     "rồi bấm \"Duyệt\".\n"
     "- Bấm Duyệt: phiếu được lập ở trạng thái Đã duyệt, phiếu yêu cầu chuyển Đã duyệt, hệ thống ghi bút toán "
     "doanh thu, giảm trừ, giá vốn, thưởng / hoa hồng và cập nhật số đã xuất của hợp đồng, số đã trả của phiếu "
     "xuất mượn.\n"
     "- Xem chi tiết phiếu (tab Thông tin chung, tab Hạch toán).\n"
     "Phiếu không sửa, không xóa được; không có bước Không duyệt trên màn này (Không duyệt nằm ở phiếu yêu cầu)."),

    ("2. Đối tượng được tính / hiển thị",
     "- Danh sách: phiếu trong phạm vi quyền xem, mới lập lên đầu.\n"
     "- Không có quyền xem theo phạm vi: chỉ phiếu mình lập.\n"
     "- Số phiếu: PXBHM-<5 chữ số>, ví dụ PXBHM-00025.\n"
     "- Ô chọn phiếu yêu cầu trên form tạo: chỉ phiếu yêu cầu Chờ duyệt.\n"
     "- Bảng hàng: mỗi hàng của phiếu yêu cầu, dưới mỗi hàng là từng phiếu xuất mượn với số Đang mượn và ô Bán."),

    ("3. Đối tượng bị ẩn / không tính",
     "- Phiếu ngoài phạm vi quyền xem.\n"
     "- Phiếu yêu cầu Đang tạo, Không duyệt, Đã duyệt không chọn được để lập phiếu.\n"
     "- Số Đang mượn đã trừ: số đã trả, số đã bán, số đang nằm trên phiếu yêu cầu nhập trả / yêu cầu bán / yêu "
     "cầu xuất hàng mượn khác còn Chờ duyệt."),

    ("4. Bộ lọc thời gian áp dụng cho",
     "Ô Từ ngày / Đến ngày lọc theo Ngày lập phiếu xuất bán hàng mượn."),

    ("5. Cấu trúc dữ liệu / cây phân cấp",
     "Bộ lọc: Mã phiếu, Loại, Số hợp đồng, Khách hàng, Phiếu yêu cầu, Tên / mã hàng hóa, Người yêu cầu, Người "
     "lập, Từ ngày / Đến ngày, Công ty / Phòng ban / Bộ phận (theo quyền xem).\n"
     "Bảng: STT, Mã phiếu, Loại (Hàng bán / Hàng khuyến mãi), Số hợp đồng, Khách hàng, Phiếu yêu cầu, Người yêu "
     "cầu, Người lập, Ngày lập, Hành động.\n"
     "Form tạo: Phiếu yêu cầu xuất bán hàng mượn, Hợp đồng, Người yêu cầu, Phòng yêu cầu, Phiếu xuất mượn, Ghi "
     "chú, các tài khoản (nợ 1311, doanh thu 5111, kho 157, giá vốn 632, chiết khấu 5211, thuế 33311), Khách hàng, "
     "Địa chỉ giao hàng, \"KD chịu vận chuyển\"; bảng hàng: Số lượng (Hợp đồng, Đã xuất kho, Bán hàng mượn), Chi "
     "tiết (Phiếu mượn, Đang mượn, Bán), giá, thành tiền, VAT; dòng tổng: Tổng tiền bán, Tổng giảm giá, Tổng tiền "
     "trước thuế, Tiền VAT, Tổng tiền sau thuế.\n"
     "Trạng thái phiếu: Đã duyệt (khi lập), Đang quyết toán, Đã quyết toán (do quyết toán hợp đồng)."),

    ("6. Quy tắc cộng dồn / deduplicate",
     "- Số Bán của một phiếu mượn không vượt số Đang mượn (ĐVT quy đổi: làm tròn xuống).\n"
     "- Tổng Bán của một hàng không vượt số còn lại của hợp đồng (SL hợp đồng trừ đã xuất kho).\n"
     "- Bán toàn bộ số đang mượn của một phiếu xuất mượn: phiếu xuất mượn chuyển \"Đã trả\".\n"
     "- Đơn giá vốn của dòng = bình quân giá xuất kho của các phiếu mượn theo số lượng bán.\n"
     "- Hợp đồng hãng có tab: số Bán lấy theo các tab, không nhập trực tiếp ở tab Hàng hóa."),

    ("7. Phân quyền cấp",
     "- Mở danh sách, tạo, xem, xuất Excel: cần quyền \"Quản lý kế toán kho\"; không có quyền này thì mọi đường "
     "dẫn của màn báo không đủ quyền.\n"
     "- \"Xem phiếu xuất bán hàng mượn - theo tổng công ty / công ty / phòng ban / bộ phận\": mở rộng danh sách "
     "theo người lập phiếu.\n"
     "- Duyệt (lập phiếu): kế toán kho, phiếu yêu cầu Chờ duyệt.\n"
     "Các TC gọi thẳng chức năng bằng công cụ kiểm thử API dành cho tester kỹ thuật."),

    ("8. Cách tính các ô thống kê",
     "- Thành tiền = Đơn giá bán x SL bán; Thành tiền sau giảm = Đơn giá sau giảm x SL bán; VAT theo % của dòng.\n"
     "- Bút toán doanh thu: Nợ 1311 = Tổng tiền sau thuế theo giá bán; Có 5111 = Tổng tiền bán; Có 33311 = VAT.\n"
     "- Giảm trừ doanh thu: Nợ 5213 + 33311 / Có 1311 theo phần giảm giá; chiết khấu: Nợ 5211 + 33311 / Có 1311 "
     "(hợp đồng dịch vụ).\n"
     "- Giá vốn: Nợ 632 / Có 157 theo giá xuất kho của phiếu mượn x SL bán.\n"
     "- Thưởng thực hiện hợp đồng, thuế TNCN tạm tính, hoa hồng tháng / sau quyết toán, quỹ rủi ro phòng: theo tỷ "
     "lệ giá trị lần bán trên giá trị hợp đồng."),

    ("9. Ghi chú đọc bảng",
     "Các bẫy dễ sai nhất (theo code hiện tại, ghi Failed nếu nghiệp vụ yêu cầu khác):\n"
     "- Hợp đồng dịch vụ (HĐBH): bút toán giá vốn ghi Có 1561 thay vì Có 157, trong khi phiếu xuất mượn đã chuyển "
     "hàng từ 1561 sang 157.\n"
     "- Hợp đồng dịch vụ, ĐVT quy đổi khác 1: giá vốn bị nhân hệ số quy đổi hai lần.\n"
     "- Hai tab cùng bấm Duyệt một phiếu yêu cầu: sinh 2 phiếu xuất bán, ghi 2 lần bút toán và số đã trả.\n"
     "- Số tiền doanh thu lấy từ tổng do trình duyệt gửi lên, máy chủ không tính lại.\n"
     "- Xuất Excel danh sách bỏ qua phạm vi quyền xem.\n"
     "- Lọc Loại không có tác dụng; lọc Khách hàng báo lỗi; Đến ngày không lấy phiếu lập trong ngày đó.\n"
     "- Không có nút In; đường dẫn In báo lỗi."),
]


ROLE_TCS = [
    ("00", "Không có quyền Quản lý kế toán kho không mở được màn", "P0",
     DATA,
     "1. Đăng nhập KD-1\n"
     "2. Dán đường dẫn danh sách Phiếu xuất bán hàng mượn",
     "Tài khoản: KD-1",
     "- Báo không đủ quyền, không hiện danh sách\n"
     "- Menu Kế toán vẫn có mục \"Phiếu xuất bán hàng mượn\" (menu không ẩn theo quyền) nhưng bấm vào báo không đủ quyền"),

    ("01", "Người lập yêu cầu không có quyền kế toán kho không mở được chi tiết phiếu", "P0",
     "PXBHM-01 lập từ YC-01 (KD-1 là người yêu cầu)",
     "1. Đăng nhập KD-1\n"
     "2. Dán đường dẫn chi tiết PXBHM-01",
     "—",
     "- Báo không đủ quyền\n"
     "- KD-1 vẫn xem được phiếu yêu cầu YC-01 của mình ở màn Yêu cầu xuất bán hàng mượn"),

    ("02", "Kế toán kho không có quyền xem theo phạm vi chỉ thấy phiếu mình lập", "P0",
     DATA + "\nPXBHM-01 do KTK-1 lập; PXBHM-02 do KTK-C lập",
     "1. " + OPEN_KTK1,
     "Tài khoản: KTK-1",
     "- Thấy PXBHM-01, không thấy PXBHM-02\n"
     "- Không có ô lọc Công ty, Phòng ban"),

    ("03", "Quyền theo công ty thấy phiếu do người cùng công ty lập", "P0",
     "PXBHM-01 do KTK-1 (TPE) lập; PXBHM-09 do kế toán kho TPC lập",
     "1. Đăng nhập KTK-C, " + MENU,
     "—",
     "- Thấy PXBHM-01, không thấy PXBHM-09\n"
     "- Có ô lọc Phòng ban, không có ô Công ty"),

    ("04", "Quyền theo tổng công ty thấy mọi công ty", "P0",
     "PXBHM-01 (TPE), PXBHM-09 (TPC)",
     "1. Đăng nhập KTK-T, " + MENU,
     "—",
     "- Thấy cả PXBHM-01 và PXBHM-09\n"
     "- Có ô lọc Công ty và Phòng ban"),

    ("05", "Quyền theo phòng ban thấy phiếu do người thuộc phòng mình phụ trách lập", "P1",
     "KTK-P có quyền \"Xem phiếu xuất bán hàng mượn - theo phòng ban\", phụ trách phòng Kế toán; PXBHM-01 do "
     "KTK-1 (phòng Kế toán) lập; PXBHM-09 do kế toán kho phòng khác lập",
     "1. Đăng nhập KTK-P, " + MENU,
     "—",
     "- Thấy PXBHM-01, không thấy PXBHM-09\n"
     "- Có ô lọc Phòng ban và Bộ phận"),

    ("06", "Kế toán kho mở chi tiết phiếu ngoài phạm vi danh sách qua đường dẫn", "P1",
     "KTK-1 không thấy PXBHM-02 trên danh sách (do KTK-C lập)",
     "1. Đăng nhập KTK-1, dán đường dẫn chi tiết PXBHM-02",
     "—",
     "- Mở được chi tiết PXBHM-02 (mọi kế toán kho được xem chi tiết phiếu)\n"
     "- Ghi nhận: danh sách giới hạn theo phạm vi nhưng chi tiết thì không, cần nghiệp vụ xác nhận"),

    ("07", "Người không có quyền kế toán kho gọi thẳng chức năng lập phiếu", "P0",
     "YC-01 Chờ duyệt",
     "1. Đăng nhập KD-1\n"
     "2. Dùng công cụ kiểm thử API gửi yêu cầu lập phiếu xuất bán hàng mượn cho YC-01, SL bán 1",
     "—",
     "- Bị từ chối, báo không đủ quyền\n"
     "- YC-01 vẫn Chờ duyệt, không sinh phiếu, không sinh bút toán"),

    ("08", "Xuất Excel danh sách chỉ gồm phiếu trong phạm vi", "P0",
     "KTK-1 không có quyền xem theo phạm vi; hệ thống có PXBHM-01 (KTK-1 lập), PXBHM-02 (KTK-C lập), PXBHM-09 "
     "(TPC)",
     "1. " + OPEN_KTK1 + "\n"
     "2. Bấm \"Xuất excel\"",
     "—",
     "- Mong đợi: file chỉ có PXBHM-01, giống danh sách trên màn\n"
     "- Lưu ý: theo code hiện tại file có cả PXBHM-02 và PXBHM-09 (xuất Excel không áp phạm vi quyền xem) - ghi "
     "Failed"),
]
