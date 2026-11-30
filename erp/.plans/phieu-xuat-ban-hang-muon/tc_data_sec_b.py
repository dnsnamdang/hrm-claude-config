# -*- coding: utf-8 -*-
"""Section III - V cho man Phieu xuat ban hang muon: mo form tao, so luong, duyet & trang thai."""
from tc_data_role import MENU, MENU_YC, DATA, OPEN_KTK1, OPEN_CREATE_YC01

SEC_III = [
    ("001", "Mở form tạo từ danh sách Yêu cầu xuất bán hàng mượn", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01,
     "—",
     "- Mở trang \"Tạo phiếu xuất bán hàng mượn\"\n"
     "- Ô Phiếu yêu cầu hiện YC-01 (bấm mở phiếu yêu cầu), Hợp đồng HD-DV01\n"
     "- Người yêu cầu KD-1, Phòng yêu cầu PKD1\n"
     "- Ô Phiếu xuất mượn hiện PXM-01, PXM-02\n"
     "- Góc phải: KTK-1 - ngày hôm nay\n"
     "- Nút \"Duyệt\" và \"Hủy\""),

    ("002", "Mở form tạo từ chi tiết phiếu yêu cầu", "P0",
     DATA,
     "1. Đăng nhập KTK-1, " + MENU_YC + "\n"
     "2. Bấm mã YC-01, ở cuối trang bấm \"Tạo phiếu xuất bán hàng mượn\"",
     "—",
     "- Mở form tạo đã điền sẵn YC-01 như TC 001\n"
     "- Trang chi tiết YC-01 có thêm nút \"Không duyệt\""),

    ("003", "Phiếu yêu cầu không Chờ duyệt không có nút tạo phiếu", "P0",
     "YC-05 Đã duyệt; YC-06 Không duyệt; YC-07 Đang tạo (KTK-1 không thấy)",
     "1. Đăng nhập KTK-1, " + MENU_YC + "\n"
     "2. Mở Hành động ở dòng YC-05, YC-06; mở chi tiết YC-05",
     "—",
     "- Không có mục \"Tạo phiếu xuất bán hàng mượn\" ở YC-05, YC-06\n"
     "- Chi tiết YC-05 không có nút tạo phiếu và nút Không duyệt"),

    ("004", "Dán đường dẫn tạo phiếu với phiếu yêu cầu đã duyệt", "P1",
     "YC-05 Đã duyệt",
     "1. Đăng nhập KTK-1, dán đường dẫn tạo phiếu xuất bán hàng mượn kèm mã YC-05",
     "—",
     "- Mong đợi: báo \"Không thể chọn phiếu này\"\n"
     "- Lưu ý: theo code hiện tại form trống, không có câu báo nào - ghi Failed nếu nghiệp vụ cần câu báo"),

    ("005", "Thông tin khách hàng và tài khoản trên form", "P1",
     DATA,
     "1. " + OPEN_CREATE_YC01,
     "—",
     "- Dòng tài khoản: nợ 1311, doanh thu 5111, kho 157, giá vốn 632, chiết khấu 5211, thuế 33311\n"
     "- Khách hàng: <mã KH-01> - <tên KH-01>; Địa chỉ giao hàng của hợp đồng (trống thì hiện \"_____\")\n"
     "- Ô \"KD chịu vận chuyển\" chưa tích"),

    ("006", "Bảng hàng hiện số lượng hợp đồng và số đang mượn", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Xem dòng H1",
     "—",
     "- Hợp đồng 10, Đã xuất kho 0\n"
     "- Dưới H1 có 2 dòng: PXM-01 Đang mượn 4, PXM-02 Đang mượn 3\n"
     "- Ô Bán điền sẵn theo yêu cầu: PXM-01 là 4, PXM-02 là 2\n"
     "- Bán hàng mượn = 6"),

    ("007", "Tính tiền trên form", "P0",
     DATA + "\nHD-DV01: H1 giá niêm yết 1.000.000, không giảm giá, VAT 10%",
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Giữ SL bán 4 + 2",
     "—",
     "- Đơn giá bán 1.000.000, Thành tiền 6.000.000\n"
     "- Tổng tiền bán 6.000.000, Tổng tiền trước thuế 6.000.000\n"
     "- Tiền VAT 600.000, Tổng tiền sau thuế 6.600.000"),

    ("008", "Đổi số Bán thì tiền tính lại ngay", "P1",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Sửa ô Bán của PXM-02 từ 2 thành 1",
     "—",
     "- Bán hàng mượn của H1 = 5\n"
     "- Thành tiền 5.000.000, Tiền VAT 500.000, Tổng tiền sau thuế 5.500.000"),

    ("009", "Hợp đồng dịch vụ có chiết khấu hiện cột Chiết khấu", "P1",
     "HD-DV02 (hợp đồng dịch vụ) có H1 chiết khấu 50.000 / cái; YC-08 bán 2 H1 theo HD-DV02",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-08",
     "—",
     "- Bảng có cột Chiết khấu = 50.000\n"
     "- Dòng tổng có \"Chiết khấu\" = 100.000\n"
     "- Không hiện khung \"Thông tin thanh toán hợp đồng\""),

    ("010", "Hợp đồng hãng hiện khung Thông tin thanh toán hợp đồng", "P2",
     DATA,
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-02",
     "—",
     "- Có khung \"Thông tin thanh toán hợp đồng (HD-H01)\", bấm mũi tên thu gọn / mở được"),

    ("011", "Hợp đồng hãng chia tab: số Bán lấy theo tab", "P1",
     "HD-H02 (hợp đồng hãng) chia 2 tab Tầng 1, Tầng 2; YC-09 bán H2: Tầng 1 SL 1, Tầng 2 SL 2, đều từ PXM-03",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-09\n"
     "2. Xem tab Hàng hóa, tab Tầng 1, tab Tầng 2",
     "—",
     "- Tab Hàng hóa: ô Bán của PXM-03 = 3, bị khóa không sửa được\n"
     "- Tab Tầng 1: Bán 1; tab Tầng 2: Bán 2\n"
     "- Sửa Bán ở tab Tầng 2 thành 1 thì tab Hàng hóa còn 2"),

    ("012", "Mở form tạo trực tiếp không kèm phiếu yêu cầu rồi chọn bằng ô tìm", "P2",
     DATA,
     "1. Đăng nhập KTK-1, dán đường dẫn trang tạo phiếu xuất bán hàng mượn (không kèm phiếu yêu cầu)\n"
     "2. Bấm nút kính lúp ở ô Phiếu yêu cầu, chọn YC-01",
     "—",
     "- Ô tìm chỉ liệt kê phiếu yêu cầu Chờ duyệt\n"
     "- Mong đợi: sau khi chọn, bảng hàng của YC-01 hiện ra và lập được phiếu\n"
     "- Lưu ý: theo code hiện tại bảng vẫn báo \"Chưa chọn phiếu yêu cầu\", bấm Duyệt báo \"Bắt buộc phải chọn\" - "
     "ghi Failed"),

    ("013", "Bấm Hủy trên form", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Bấm \"Hủy\"",
     "—",
     "- Quay về danh sách Phiếu xuất bán hàng mượn\n"
     "- YC-01 vẫn Chờ duyệt, không sinh phiếu"),
]

SEC_IV = [
    ("001", "Bán đúng số đang mượn", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 4, PXM-02 = 3, bấm \"Duyệt\"",
     "—",
     "- Báo \"Thao tác thành công\", quay về danh sách\n"
     "- Có phiếu mới PXBHM-xxxxx, Loại Hàng bán, Phiếu yêu cầu YC-01"),

    ("002", "Bán vượt số đang mượn của một phiếu mượn", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 5 (đang mượn 4)",
     "—",
     "- Dòng PXM-01 và dòng H1 tô đỏ\n"
     "- Bấm Duyệt báo \"Số lượng không hợp lệ\", không sinh phiếu, YC-01 vẫn Chờ duyệt"),

    ("003", "Tổng bán vượt số còn lại của hợp đồng", "P0",
     "HD-DV03 có H1 SL 5, đã xuất kho 3 (còn 2); PXM-05 đang mượn H1 SL 4; YC-10 bán 3 H1 từ PXM-05",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-10\n"
     "2. Giữ Bán 3, bấm Duyệt",
     "—",
     "- Dòng H1 tô đỏ\n"
     "- Báo \"Số lượng không hợp lệ\", không sinh phiếu"),

    ("004", "Bán bằng số còn lại của hợp đồng", "P1",
     "Như TC 003, sửa Bán = 2",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-10\n"
     "2. Nhập Bán 2, bấm Duyệt",
     "—",
     "- Thao tác thành công\n"
     "- Đã xuất kho của H1 trên HD-DV03 thành 5"),

    ("005", "Tất cả số Bán bằng 0", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 0, PXM-02 = 0, bấm Duyệt",
     "—",
     "- Báo \"Không có thay đổi\", không sinh phiếu, YC-01 vẫn Chờ duyệt"),

    ("006", "Một phiếu mượn bán 0, phiếu kia có số", "P1",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 0, PXM-02 = 2, bấm Duyệt",
     "—",
     "- Thao tác thành công\n"
     "- Chi tiết phiếu: PXM-01 Bán 0, PXM-02 Bán 2; số đang mượn của PXM-01 không đổi"),

    ("007", "Số Bán âm", "P1",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = -1, PXM-02 = 2, bấm Duyệt",
     "—",
     "- Ô PXM-01 báo \"Phải lớn hơn 0\", không sinh phiếu"),

    ("008", "Số Bán là chữ", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = \"abc\", bấm Duyệt",
     "—",
     "- Ô nhận như 0; nếu PXM-02 còn số thì vẫn lập phiếu với PXM-01 = 0\n"
     "- Không báo lỗi hệ thống"),

    ("009", "Số Bán lớn hơn 6 chữ số", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 1000000, bấm Duyệt",
     "—",
     "- Báo \"Không được vượt quá 6 chữ số\" hoặc \"Số lượng không hợp lệ\", không sinh phiếu"),

    ("010", "Số Bán lẻ thập phân với ĐVT cơ bản", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Bán PXM-01 = 1.5, PXM-02 = 0, bấm Duyệt",
     "—",
     "- Ghi nhận: hệ thống nhận SL 1,5 cái (không chặn số lẻ); cần nghiệp vụ xác nhận hàng đếm theo cái có được "
     "bán lẻ không"),

    ("011", "ĐVT quy đổi: số đang mượn làm tròn xuống", "P0",
     "HD-H03 bán H3 theo ĐVT Hộp (1 hộp = 10 cái); PXM-06 đang mượn 25 cái H3; YC-11 bán 2 hộp từ PXM-06",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-11\n"
     "2. Xem Đang mượn, nhập Bán 3, bấm Duyệt",
     "—",
     "- ĐVT hiện \"Hộp (x10)\", Đang mượn 2\n"
     "- Bán 3: dòng tô đỏ, báo \"Số lượng không hợp lệ\""),

    ("012", "ĐVT quy đổi: bán đúng 2 hộp", "P1",
     "Như TC 011",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-11, Bán 2, bấm Duyệt",
     "—",
     "- Thao tác thành công\n"
     "- PXM-06 còn đang mượn 5 cái H3 (25 trừ 20)"),

    ("013", "Số đang mượn trừ phần nằm trên yêu cầu nhập trả còn dở", "P0",
     "PXM-01 đang mượn H1 SL 4; có phiếu yêu cầu nhập trả hàng mượn PYCN-01 trả 2 H1 của PXM-01, chưa hoàn "
     "thành; YC-01 yêu cầu bán 4 từ PXM-01",
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Xem Đang mượn của PXM-01, giữ Bán 4, bấm Duyệt",
     "—",
     "- Đang mượn PXM-01 = 2\n"
     "- Dòng tô đỏ, báo \"Số lượng không hợp lệ\""),

    ("014", "Số đang mượn trừ phần nằm trên yêu cầu bán khác đang chờ duyệt", "P0",
     "PXM-01 đang mượn 4; YC-01 (Chờ duyệt) bán 4 từ PXM-01; YC-12 (Chờ duyệt) bán 1 từ PXM-01",
     "1. " + OPEN_CREATE_YC01,
     "—",
     "- Đang mượn của PXM-01 = 3 (đã trừ 1 của YC-12, không trừ chính YC-01)\n"
     "- Bán 4 bị tô đỏ, bấm Duyệt báo \"Số lượng không hợp lệ\""),

    ("015", "Phiếu yêu cầu có hàng chưa có phiếu mượn", "P2",
     "YC-13 có H1 (lấy từ PXM-01) và H4 chưa gắn phiếu mượn nào",
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-13",
     "—",
     "- Dòng H4 hiện \"Chưa có phiếu mượn\", không có ô Bán\n"
     "- Lập phiếu chỉ với H1 được"),

    ("016", "Ghi chú quá 255 ký tự", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Ghi chú 256 ký tự, bấm Duyệt",
     "—",
     "- Ô Ghi chú báo \"Không được vượt quá 255 ký tự\", không sinh phiếu"),

    ("017", "Ghi chú đúng 255 ký tự và có ký tự đặc biệt", "P2",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Nhập Ghi chú 255 ký tự gồm <b>&\"', bấm Duyệt",
     "—",
     "- Thao tác thành công\n"
     "- Chi tiết phiếu hiện đúng nguyên văn Ghi chú, không bị in đậm"),
]

SEC_V = [
    ("001", "Sau Duyệt: phiếu ở trạng thái Đã duyệt", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Giữ Bán 4 + 2, bấm Duyệt\n"
     "3. Mở chi tiết phiếu mới",
     "—",
     "- Mã PXBHM-xxxxx, người lập KTK-1, ngày lập hôm nay\n"
     "- Phiếu yêu cầu YC-01, hợp đồng HD-DV01, người yêu cầu KD-1, phòng PKD1\n"
     "- Bảng hàng: H1, PXM-01 Bán 4, PXM-02 Bán 2"),

    ("002", "Sau Duyệt: phiếu yêu cầu chuyển Đã duyệt", "P0",
     "Đã lập phiếu từ YC-01 ở TC 001",
     "1. Đăng nhập KTK-1, " + MENU_YC + "\n"
     "2. Xem dòng YC-01, mở chi tiết",
     "—",
     "- YC-01 trạng thái Đã duyệt, người duyệt KTK-1, thời gian duyệt lúc bấm\n"
     "- Không còn nút \"Tạo phiếu xuất bán hàng mượn\" và \"Không duyệt\"\n"
     "- Số đã duyệt của H1 = 6"),

    ("003", "Người yêu cầu nhận thông báo đã duyệt", "P0",
     "Đã lập phiếu từ YC-01",
     "1. Đăng nhập KD-1, mở chuông thông báo",
     "—",
     "- Có thông báo \"<KTK-1> vừa duyệt yêu cầu xuất bán hàng mượn: YC-01\"\n"
     "- Bấm vào mở chi tiết YC-01"),

    ("004", "YC-01 rời khỏi danh sách chờ duyệt", "P1",
     "Đã lập phiếu từ YC-01",
     "1. Đăng nhập KTK-1, mở menu \"Phiếu yêu cầu xuất bán hàng mượn chờ duyệt\"",
     "—",
     "- Không còn YC-01"),

    ("005", "Số đã xuất kho của hợp đồng tăng", "P0",
     "Đã lập phiếu từ YC-01 (bán 6 H1)",
     "1. Đăng nhập KD-1, mở chi tiết hợp đồng HD-DV01, xem hàng H1",
     "—",
     "- Đã xuất của H1 = 6, còn lại 4\n"
     "- Lập yêu cầu bán / xuất kho tiếp cho H1 chỉ được tối đa 4"),

    ("006", "Số đang mượn của phiếu xuất mượn giảm", "P0",
     "Đã lập phiếu từ YC-01 (PXM-01 bán 4, PXM-02 bán 2)",
     "1. Đăng nhập KTK-1, mở menu Kế toán > \"Danh sách hàng mượn\"\n"
     "2. Tìm PXM-01, PXM-02",
     "—",
     "- PXM-01: đang mượn 0, trạng thái mượn \"Đã trả\"\n"
     "- PXM-02: đang mượn 1, vẫn đang mượn"),

    ("007", "Phiếu mượn bán hết thì chuyển Đã trả, còn lại thì chưa", "P1",
     "Tiếp TC 006; lập YC-14 bán nốt 1 H1 của PXM-02, kế toán kho duyệt",
     "1. Đăng nhập KTK-1, xem PXM-02 ở \"Danh sách hàng mượn\"",
     "—",
     "- PXM-02 đang mượn 0, trạng thái mượn \"Đã trả\""),

    ("008", "Bấm Duyệt lần hai trên cùng form", "P0",
     DATA,
     "1. " + OPEN_CREATE_YC01 + "\n"
     "2. Bấm Duyệt hai lần thật nhanh",
     "—",
     "- Nút Duyệt bị khóa trong lúc xử lý\n"
     "- Chỉ sinh 1 phiếu xuất bán hàng mượn cho YC-01"),

    ("009", "Hai tab cùng Duyệt một phiếu yêu cầu", "P0",
     DATA,
     "1. Đăng nhập KTK-1, mở form tạo phiếu từ YC-01 ở tab A và tab B\n"
     "2. Bấm Duyệt ở tab A, sau đó bấm Duyệt ở tab B",
     "—",
     "- Tab A: thành công\n"
     "- Tab B: báo \"Không thể duyệt yêu cầu này!\", không sinh phiếu thứ hai, không ghi bút toán lần hai"),

    ("010", "Hai kế toán kho bấm Duyệt cùng lúc", "P1",
     DATA,
     "1. KTK-1 và KTK-C cùng mở form tạo phiếu từ YC-01\n"
     "2. Hai người bấm Duyệt cùng một lúc",
     "—",
     "- Mong đợi: chỉ một người thành công, YC-01 có đúng 1 phiếu xuất bán\n"
     "- Lưu ý: theo code hiện tại không khóa phiếu yêu cầu khi duyệt, có thể sinh 2 phiếu, số đã xuất hợp đồng "
     "và số đã trả của phiếu mượn bị cộng hai lần - ghi Failed nếu xảy ra"),

    ("011", "Phiếu yêu cầu bị Không duyệt trong lúc đang mở form", "P0",
     DATA,
     "1. KTK-1 mở form tạo phiếu từ YC-01\n"
     "2. KTK-C mở chi tiết YC-01, bấm Không duyệt, ghi chú \"Sai giá\"\n"
     "3. KTK-1 bấm Duyệt",
     "—",
     "- KTK-1 nhận \"Không thể duyệt yêu cầu này!\", không sinh phiếu\n"
     "- YC-01 giữ trạng thái Không duyệt"),

    ("012", "Không duyệt phiếu yêu cầu", "P1",
     DATA,
     "1. Đăng nhập KTK-1, mở chi tiết YC-02, bấm \"Không duyệt\"\n"
     "2. Bỏ trống ý kiến bấm xác nhận, sau đó nhập \"Thiếu chứng từ\" và xác nhận",
     "—",
     "- Bỏ trống: báo \"Bắt buộc phải nhập\"\n"
     "- Có ý kiến: YC-02 sang Không duyệt, không sinh phiếu xuất bán, số đang mượn PXM-03 không đổi"),

    ("013", "Trạng thái phiếu sau quyết toán hợp đồng", "P2",
     "PXBHM-03 thuộc HD-H01; HD-H01 được lập quyết toán và quyết toán xong",
     "1. Đăng nhập KTK-1, " + MENU + ", xem dòng PXBHM-03 và chi tiết",
     "—",
     "- Ghi nhận: phiếu thuộc hợp đồng đã quyết toán là Đã quyết toán (đang quyết toán là Đang quyết toán)\n"
     "- Danh sách hiện không có cột Trạng thái nên chỉ đối chiếu được trong chi tiết / báo cáo quyết toán"),

    ("014", "Phiếu không sửa, không xóa được", "P1",
     "PXBHM-01 Đã duyệt",
     "1. Đăng nhập KTK-1, mở chi tiết PXBHM-01",
     "—",
     "- Chỉ có nút \"Quay lại\", không có nút Sửa / Xóa / Hủy duyệt\n"
     "- Ghi nhận: lập sai thì phải làm phiếu nhập bán mượn trả lại, cần nghiệp vụ xác nhận"),
]
