# -*- coding: utf-8 -*-
"""Section VI - X cho man Phieu xuat ban hang muon: hach toan, kho, xem chi tiet, in / excel, an toan du lieu."""
from tc_data_role import MENU, MENU_YC, DATA, OPEN_KTK1, OPEN_CREATE_YC01

AFTER_YC01 = (DATA + "\nKTK-1 đã lập PXBHM-01 từ YC-01: PXM-01 bán 4 (giá xuất 600.000), PXM-02 bán 2 (giá xuất "
              "650.000); tổng tiền bán 6.000.000, VAT 600.000")
AFTER_YC02 = (DATA + "\nKTK-1 đã lập PXBHM-02 từ YC-02: H2 bán 3 từ PXM-03 (giá xuất 1.200.000), giá bán "
              "2.000.000, VAT 10%")
OPEN_HT_01 = "1. Đăng nhập KTK-1, mở chi tiết PXBHM-01, bấm tab \"Hạch toán\""
OPEN_HT_02 = "1. Đăng nhập KTK-1, mở chi tiết PXBHM-02, bấm tab \"Hạch toán\""

SEC_VI = [
    ("001", "Bút toán doanh thu - hợp đồng dịch vụ", "P0",
     AFTER_YC01,
     OPEN_HT_01,
     "—",
     "- Nợ 1311 = 6.600.000, đối tượng KH-01\n"
     "- Có 5111 = 6.000.000, đối tượng nhân viên lập HD-DV01, vụ việc doanh thu hàng hóa\n"
     "- Có 33311 = 600.000"),

    ("002", "Bút toán giá vốn - hợp đồng dịch vụ ghi Có 157", "P0",
     AFTER_YC01 + "\nLúc xuất mượn PXM-01, PXM-02 đã ghi Nợ 157 / Có 1561",
     OPEN_HT_01,
     "—",
     "- Nợ 632 = 3.700.000 (4 x 600.000 + 2 x 650.000)\n"
     "- Mong đợi: Có 157 = 3.700.000, đối tượng hàng H1\n"
     "- Lưu ý: theo code hiện tại ghi Có 1561 (tài khoản kho hàng hóa) thay vì 157, khiến 157 không được tất toán "
     "và 1561 bị giảm hai lần; dữ liệu thật có 70 phiếu hợp đồng dịch vụ ghi kiểu này - ghi Failed"),

    ("003", "Bút toán giá vốn - hợp đồng hãng", "P0",
     AFTER_YC02,
     OPEN_HT_02,
     "—",
     "- Nợ 632 = 3.600.000\n"
     "- Có 157 = 3.600.000, đối tượng hàng H2"),

    ("004", "Bút toán doanh thu - hợp đồng hãng", "P0",
     AFTER_YC02,
     OPEN_HT_02,
     "—",
     "- Nợ 1311 = 6.600.000, đối tượng KH-01\n"
     "- Có 5111 = 6.000.000; Có 33311 = 600.000"),

    ("005", "Giá vốn khi ĐVT quy đổi - hợp đồng dịch vụ", "P0",
     "HD-DV04 (hợp đồng dịch vụ) bán H3 theo Hộp (1 hộp = 10 cái); PXM-07 xuất mượn 20 cái H3 giá xuất 10.000 / "
     "cái; YC-15 bán 2 hộp; KTK-1 duyệt thành PXBHM-15",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-15, tab Hạch toán",
     "—",
     "- Mong đợi: Nợ 632 = 200.000 (20 cái x 10.000)\n"
     "- Lưu ý: theo code hiện tại ra 2.000.000 (giá vốn bị nhân hệ số quy đổi hai lần với hợp đồng dịch vụ; hợp "
     "đồng hãng tính đúng) - ghi Failed"),

    ("006", "Giá vốn khi ĐVT quy đổi - hợp đồng hãng", "P1",
     "Như TC 005 nhưng theo hợp đồng hãng HD-H03 (PXBHM-16)",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-16, tab Hạch toán",
     "—",
     "- Nợ 632 = 200.000, Có 157 = 200.000"),

    ("007", "Bút toán giảm trừ doanh thu khi có giảm giá", "P0",
     "HD-DV05: H1 giá niêm yết 1.000.000, giá sau giảm 900.000, VAT 10%; YC-16 bán 2 H1; KTK-1 duyệt thành "
     "PXBHM-17",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-17, tab Hạch toán",
     "—",
     "- Doanh thu: Có 5111 = 2.000.000\n"
     "- Giảm trừ: Nợ 5213 = 200.000, Nợ 33311 = 20.000, Có 1311 = 220.000\n"
     "- Form tạo đã hiện \"Tổng giảm giá\" = 200.000"),

    ("008", "Bút toán chiết khấu - hợp đồng dịch vụ", "P1",
     "HD-DV02: H1 chiết khấu 50.000 / cái, VAT 10%; YC-08 bán 2; KTK-1 duyệt thành PXBHM-08",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-08, tab Hạch toán",
     "—",
     "- Nợ 5211 = 100.000, Nợ 33311 = 10.000, Có 1311 = 110.000, đối tượng KH-01"),

    ("009", "Bút toán thưởng và hoa hồng theo hạch toán hợp đồng", "P1",
     "HD-DV01 có hạch toán hợp đồng: phòng thực hiện PKD1 (trưởng phòng TP-1), nhân viên KD-1 hưởng 100%; tổng "
     "giá trị trước thuế (không gồm chi phí, vận chuyển) 10.000.000; PXBHM-01 bán 6.000.000",
     OPEN_HT_01,
     "—",
     "- Có các cặp bút toán thưởng thực hiện hợp đồng (Nợ 5211 / Có 35241), thuế TNCN tạm tính (Nợ 35241 / Có "
     "3335), hoa hồng tháng và sau quyết toán (Nợ 6411 / Có 35241), quỹ rủi ro phòng\n"
     "- Số tiền bằng 60% (6.000.000 / 10.000.000) số tương ứng trong hạch toán hợp đồng\n"
     "- Đối tượng đúng KD-1, TP-1, phòng PKD1"),

    ("010", "Hợp đồng dịch vụ chưa có hạch toán hợp đồng", "P0",
     "HD-DV06 (hợp đồng dịch vụ) chưa lập hạch toán hợp đồng; YC-17 bán 1 H1 theo HD-DV06",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-17, bấm Duyệt",
     "—",
     "- Báo \"Không tìm thấy hạch toán của hợp đồng HD-DV06\"\n"
     "- Không sinh phiếu, YC-17 vẫn Chờ duyệt, số đang mượn và số đã xuất không đổi"),

    ("011", "Hợp đồng hãng chưa có hạch toán hợp đồng", "P0",
     "HD-H06 (hợp đồng hãng) chưa lập hạch toán; YC-18 bán 1 H2 theo HD-H06",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-18, bấm Duyệt",
     "—",
     "- Mong đợi: báo rõ \"Không tìm thấy hạch toán của hợp đồng HD-H06\", không sinh phiếu\n"
     "- Lưu ý: theo code hiện tại hợp đồng hãng không kiểm tra trước, báo \"Đã có lỗi xảy ra\" - ghi Failed"),

    ("012", "Phòng trong hạch toán chưa cấu hình trưởng phòng", "P1",
     "HD-DV07 có hạch toán, phòng thực hiện PKD3 chưa có trưởng phòng; YC-19 bán 1 H1 theo HD-DV07",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-19, bấm Duyệt",
     "—",
     "- Báo \"Chưa cấu hình trưởng phòng PKD3!\"\n"
     "- Không sinh phiếu, YC-19 vẫn Chờ duyệt"),

    ("013", "Phụ lục bổ sung hạch toán về hợp đồng gốc", "P1",
     "PL-01 là phụ lục bổ sung của HD-H01; YC-20 bán theo PL-01; KTK-1 duyệt thành PXBHM-20",
     "1. Đăng nhập KTK-1, mở Sổ chi tiết công nợ 1311 của KH-01, lọc theo hợp đồng",
     "—",
     "- Bút toán của PXBHM-20 gắn với hợp đồng gốc HD-H01 (không phải PL-01)"),

    ("014", "Hạch toán lại chuyến xe vận chuyển hàng mượn", "P1",
     "PXM-01 được giao bằng chuyến xe CX-01 đã hạch toán, công ty trả cước 500.000; YC-01 bán từ PXM-01",
     "1. " + OPEN_CREATE_YC01 + ", bấm Duyệt\n"
     "2. Mở chi tiết chuyến xe CX-01, xem hạch toán",
     "—",
     "- Hạch toán CX-01 được ghi lại: Nợ 6427 = 500.000, Có 3351 = 500.000, đối tượng người lập phiếu xuất mượn"),

    ("015", "Hai phiếu mượn đi hai chuyến xe khác nhau", "P1",
     "PXM-01 đi chuyến CX-01 (cước 500.000), PXM-02 đi chuyến CX-02 (cước 300.000), cả hai đã hạch toán, công "
     "ty trả cước; YC-01 bán từ PXM-01 và PXM-02",
     "1. " + OPEN_CREATE_YC01 + ", bấm Duyệt\n"
     "2. Xem hạch toán CX-02",
     "—",
     "- Mong đợi: CX-02 chỉ có Nợ 6427 = 300.000 / Có 3351 = 300.000\n"
     "- Lưu ý: theo code hiện tại danh sách bút toán không được làm mới giữa hai chuyến, CX-02 bị ghi cả phần "
     "500.000 của CX-01 - ghi Failed"),

    ("016", "Số tiền doanh thu do trình duyệt gửi lên bị sửa", "P0",
     DATA,
     "1. Đăng nhập KTK-1\n"
     "2. Dùng công cụ kiểm thử API gửi yêu cầu lập phiếu cho YC-01, SL bán 4 + 2 nhưng tổng tiền bán = 1.000 và "
     "VAT = 0",
     "—",
     "- Mong đợi: hệ thống tự tính lại theo giá hợp đồng, Có 5111 = 6.000.000\n"
     "- Lưu ý: theo code hiện tại bút toán doanh thu lấy nguyên số gửi lên (Có 5111 = 1.000) - ghi Failed"),

    ("017", "Tab Hạch toán hiển thị đủ cột", "P2",
     AFTER_YC01,
     OPEN_HT_01,
     "—",
     "- Cột: Tên tài khoản, Số tài khoản, Nợ, Có, Mã đối tượng, Tên đối tượng, Mã vụ việc, Tên vụ việc\n"
     "- Tổng Nợ bằng tổng Có"),

    ("018", "Bút toán xuất hiện ở sổ chi tiết công nợ khách hàng", "P1",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở Sổ chi tiết công nợ tài khoản 1311, lọc KH-01, ngày hôm nay",
     "—",
     "- Có dòng chứng từ PXBHM-01 phát sinh Nợ 6.600.000, bấm mở chi tiết phiếu"),
]

SEC_VII = [
    ("001", "Lập phiếu không làm thay đổi tồn kho", "P0",
     AFTER_YC01 + "\nTrước khi lập: tồn H1 tại kho K1 = 20",
     "1. Đăng nhập KTK-1, mở báo cáo tồn kho, xem H1 tại K1",
     "—",
     "- Tồn H1 tại K1 vẫn 20 (hàng đã ra khỏi kho từ lúc xuất mượn)"),

    ("002", "Thẻ kho không phát sinh dòng mới", "P0",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở Thẻ kho H1 tại K1, khoảng ngày có ngày lập phiếu",
     "—",
     "- Không có dòng nhập / xuất nào của PXBHM-01\n"
     "- Các dòng xuất mượn PXM-01, PXM-02 giữ nguyên"),

    ("003", "Danh sách hàng mượn sau khi bán", "P0",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở \"Danh sách hàng mượn\", lọc KH-01",
     "—",
     "- H1 theo PXM-01: đã trả / đã bán 4, còn mượn 0\n"
     "- H1 theo PXM-02: đã bán 2, còn mượn 1"),

    ("004", "Sau khi bán, nhập trả hàng mượn chỉ còn phần chưa bán", "P0",
     AFTER_YC01,
     "1. Đăng nhập KD-1, lập phiếu yêu cầu nhập trả hàng mượn từ PXM-02\n"
     "2. Nhập SL trả 2",
     "—",
     "- Số còn mượn của PXM-02 hiện 1\n"
     "- Trả 2 bị chặn, trả 1 được"),

    ("005", "Phiếu mượn đã bán hết không chọn được để bán tiếp", "P1",
     AFTER_YC01,
     "1. Đăng nhập KD-1, lập phiếu yêu cầu xuất bán hàng mượn mới theo HD-DV01, chọn PXM-01",
     "—",
     "- PXM-01 không còn trong danh sách chọn, hoặc Đang mượn = 0 không nhập được"),

    ("006", "Nhập bán mượn trả lại sau khi bán", "P1",
     AFTER_YC02,
     "1. Lập và duyệt phiếu nhập bán mượn trả lại 1 H2 của PXBHM-02\n"
     "2. Xem hạch toán phiếu nhập và số đã xuất của HD-H01",
     "—",
     "- Phiếu nhập ghi Nợ 157 / Có 632 rồi Nợ 1561 / Có 157 theo giá vốn 1.200.000\n"
     "- Đã xuất H2 của HD-H01 giảm 1"),
]

SEC_VIII = [
    ("001", "Xem chi tiết phiếu - tab Thông tin chung", "P0",
     AFTER_YC01,
     "1. " + OPEN_KTK1 + "\n"
     "2. Bấm mã PXBHM-01",
     "—",
     "- Tiêu đề \"Phiếu xuất bán hàng mượn: PXBHM-xxxxx\"\n"
     "- Phiếu yêu cầu YC-01, Hợp đồng / đơn hàng HD-DV01, Người yêu cầu KD-1, Phòng PKD1\n"
     "- Phiếu xuất mượn PXM-01, PXM-02; Ghi chú đúng nội dung đã nhập\n"
     "- Góc phải: KTK-1 - ngày lập"),

    ("002", "Chi tiết hiện số lượng và tiền như lúc lập", "P0",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-01, xem bảng hàng",
     "—",
     "- H1: Hợp đồng 10, Bán hàng mượn 6; PXM-01 Bán 4, PXM-02 Bán 2\n"
     "- Thành tiền 6.000.000, VAT 10%, Thành tiền sau VAT 6.600.000"),

    ("003", "Chi tiết hiện ô KD chịu vận chuyển đã tích lúc lập", "P2",
     "Lúc lập PXBHM-21 đã tích \"KD chịu vận chuyển\"",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-21",
     "—",
     "- Ô \"KD chịu vận chuyển\" đã tích, không sửa được"),

    ("004", "Chi tiết phiếu hợp đồng hãng có tab", "P2",
     "PXBHM-09 lập từ YC-09 (HD-H02 có tab Tầng 1, Tầng 2)",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-09",
     "—",
     "- Có bảng theo từng tab, số Bán từng tab đúng như lúc lập"),

    ("005", "Mở chi tiết phiếu không tồn tại", "P2",
     "—",
     "1. Đăng nhập KTK-1, dán đường dẫn chi tiết với mã phiếu không có",
     "—",
     "- Báo trang không tìm thấy, không lộ thông tin lỗi hệ thống"),

    ("006", "Bấm Quay lại ở chi tiết", "P2",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-01, bấm \"Quay lại\"",
     "—",
     "- Về danh sách Phiếu xuất bán hàng mượn"),
]

SEC_IX = [
    ("001", "In phiếu xuất bán hàng mượn", "P1",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-01 và danh sách, tìm nút In",
     "—",
     "- Mong đợi: có nút In, in ra phiếu xuất bán hàng mượn theo mẫu\n"
     "- Lưu ý: theo code hiện tại không có nút In ở cả danh sách và chi tiết - ghi Failed"),

    ("002", "Mở đường dẫn In trực tiếp", "P1",
     AFTER_YC01,
     "1. Đăng nhập KTK-1, dán đường dẫn In của PXBHM-01",
     "—",
     "- Mong đợi: hiện bản in hoặc báo chưa có mẫu in\n"
     "- Lưu ý: theo code hiện tại báo lỗi hệ thống (mẫu in phiếu xuất bán hàng mượn chưa được khai báo) - ghi "
     "Failed"),

    ("003", "Xuất Excel danh sách", "P0",
     "KTK-1 thấy PXBHM-01, PXBHM-03, PXBHM-04",
     "1. " + OPEN_KTK1 + "\n"
     "2. Bấm \"Xuất excel\"",
     "—",
     "- Tải file danh_sach_phieu_xuat_ban_hang_muon.xlsx, có tiêu đề công ty\n"
     "- Cột: STT, Mã phiếu, Loại, Số hợp đồng, Khách hàng, Phiếu yêu cầu, Người yêu cầu, Người lập, Ngày lập\n"
     "- Mong đợi: đúng 3 dòng như trên màn (xem thêm TC phân quyền 08)"),

    ("004", "Xuất Excel theo bộ lọc", "P1",
     "KTK-1 thấy PXBHM-01, PXBHM-03, PXBHM-04",
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Số hợp đồng \"HD-H0\", bấm \"Xuất excel\"",
     "—",
     "- File chỉ có các phiếu có số hợp đồng chứa \"HD-H0\""),

    ("005", "Xuất Excel có khoảng ngày", "P1",
     "KTK-1 thấy PXBHM-01 (20/11/2026), PXBHM-03 (05/11/2026)",
     "1. " + OPEN_KTK1 + "\n"
     "2. Nhập Từ ngày 01/11/2026, Đến ngày 15/11/2026, bấm \"Xuất excel\"",
     "—",
     "- File có dòng \"Từ ngày 01/11/2026 đến ngày 15/11/2026\"\n"
     "- Chỉ có PXBHM-03"),

    ("006", "Xuất Excel dữ liệu có ký tự &", "P2",
     "Khách hàng của HD-H05 tên \"Công ty A & B\"",
     "1. " + OPEN_KTK1 + ", bấm \"Xuất excel\"",
     "—",
     "- File mở được, cột Khách hàng hiện \"Công ty A & B\""),

    ("007", "Người không có quyền kế toán kho gọi Xuất Excel", "P0",
     "KD-1 không có quyền \"Kế toán kho\"",
     "1. Đăng nhập KD-1, dán đường dẫn Xuất Excel danh sách phiếu xuất bán hàng mượn",
     "—",
     "- Báo không đủ quyền, không tải được file"),
]

SEC_X = [
    ("001", "Luồng đầy đủ: yêu cầu, duyệt bán, kiểm tra hợp đồng và hàng mượn", "P0",
     DATA,
     "1. KD-1 lập YC-30 theo HD-DV01 bán 3 H1 từ PXM-01, \"Lưu & gửi\"\n"
     "2. KTK-1 mở danh sách chờ duyệt, tạo phiếu xuất bán từ YC-30, bấm Duyệt\n"
     "3. Kiểm tra danh sách phiếu, YC-30, HD-DV01, danh sách hàng mượn, tab Hạch toán",
     "—",
     "- Có phiếu PXBHM mới gắn YC-30\n"
     "- YC-30 Đã duyệt, KD-1 nhận thông báo\n"
     "- HD-DV01 đã xuất H1 tăng 3; PXM-01 còn mượn 1\n"
     "- Bút toán doanh thu 3.000.000 + VAT 300.000, giá vốn 1.800.000"),

    ("002", "Lập phiếu cho phiếu yêu cầu khác bằng cách sửa dữ liệu gửi lên", "P0",
     "YC-01 Chờ duyệt bán H1; YC-02 Chờ duyệt bán H2",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-01\n"
     "2. Dùng công cụ kiểm thử API gửi yêu cầu lập phiếu cho YC-01 nhưng dòng hàng là H2 của YC-02",
     "—",
     "- Báo lỗi / không tìm thấy dòng hàng, không sinh phiếu\n"
     "- YC-01 và YC-02 vẫn Chờ duyệt"),

    ("003", "Gửi số Bán vượt đang mượn bằng công cụ kiểm thử", "P0",
     DATA,
     "1. Đăng nhập KTK-1\n"
     "2. Dùng công cụ kiểm thử API gửi lập phiếu cho YC-01 với PXM-01 Bán 10",
     "—",
     "- Báo \"Số lượng không hợp lệ\", không sinh phiếu, không ghi bút toán"),

    ("004", "Gửi phiếu mượn không thuộc phiếu yêu cầu", "P1",
     "YC-01 chỉ gồm PXM-01, PXM-02; PXM-09 là phiếu mượn của khách khác",
     "1. Dùng công cụ kiểm thử API gửi lập phiếu cho YC-01 với dòng chi tiết PXM-09 Bán 1",
     "—",
     "- Báo lỗi / không tìm thấy, không sinh phiếu, số đang mượn của PXM-09 không đổi"),

    ("005", "Lỗi giữa chừng không để lại dữ liệu dở dang", "P0",
     "HD-DV06 chưa có hạch toán; YC-17 bán 1 H1 từ PXM-01 theo HD-DV06",
     "1. KTK-1 bấm Duyệt YC-17 (bị báo không tìm thấy hạch toán)\n"
     "2. Kiểm tra danh sách phiếu, PXM-01, HD-DV06",
     "—",
     "- Không có phiếu PXBHM mới (kể cả phiếu mã tạm)\n"
     "- PXM-01 đang mượn không đổi; HD-DV06 đã xuất không đổi\n"
     "- Bổ sung hạch toán cho HD-DV06 rồi Duyệt lại YC-17 thì thành công"),

    ("006", "Số phiếu liên tục, không trùng", "P1",
     DATA,
     "1. KTK-1 lần lượt lập phiếu từ YC-01 và YC-02",
     "—",
     "- Hai phiếu có mã PXBHM khác nhau, tăng dần theo thứ tự lập"),

    ("007", "Phiếu vẫn hiển thị khi người yêu cầu nghỉ việc", "P2",
     "KD-2 (người yêu cầu PXBHM-03) đã nghỉ việc",
     "1. Đăng nhập KTK-1, " + MENU + "\n"
     "2. Chọn Người yêu cầu KD-2 ở ô lọc",
     "—",
     "- Ô lọc tìm được KD-2 (gồm cả nhân viên đã nghỉ)\n"
     "- Dòng PXBHM-03 hiện đủ tên KD-2"),
]
