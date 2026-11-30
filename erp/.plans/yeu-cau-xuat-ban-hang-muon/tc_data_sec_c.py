# -*- coding: utf-8 -*-
"""Section VIII - XI cho man Yeu cau xuat ban hang muon."""
from tc_data_role import MENU, MENU_CD, DATA, OPEN_KD1, OPEN_CREATE_HDH

TPD = ("PYC-06 do KD-1 (PKD1) lập, Chờ TP duyệt, bán H1 2 từ YCXM-01; TP-1 quản lý PKD1, có quyền Trưởng phòng "
       "duyệt vượt hạn mức và quyền xem theo phòng ban")

SEC_VIII = [
    ("001", "Trưởng phòng thấy nút duyệt", "P0",
     DATA + "\n" + TPD,
     "1. Đăng nhập TP-1, bấm thông báo của PYC-06 (hoặc dán đường dẫn chi tiết)",
     "—",
     "- Có nút \"Không duyệt\", \"TP duyệt\", \"Chuyển BGD duyệt\", \"Quay lại\"\n"
     "- Không có \"Tạo phiếu xuất bán hàng mượn\""),

    ("002", "TP duyệt", "P0",
     TPD,
     "1. Đăng nhập TP-1, mở chi tiết PYC-06\n"
     "2. Bấm \"TP duyệt\"",
     "—",
     "- Báo \"Phiếu đã được duyệt thành công\", chuyển sang danh sách chờ duyệt\n"
     "- PYC-06 sang Chờ duyệt, KT-K thấy ở danh sách chờ duyệt\n"
     "- Mong đợi: KT-K nhận thông báo có phiếu cần duyệt\n"
     "- Lưu ý: theo code hiện tại kế toán kho không nhận thông báo nào - ghi Failed"),

    ("003", "Chuyển BGD duyệt", "P0",
     TPD,
     "1. Đăng nhập TP-1, mở chi tiết PYC-06\n"
     "2. Bấm \"Chuyển BGD duyệt\"",
     "—",
     "- Báo \"Chuyển BGD duyệt thành công!\"\n"
     "- PYC-06 sang Chờ BGD duyệt\n"
     "- BGD-1 nhận thông báo \"Bạn có một yêu cầu xuất bán hàng mượn cần duyệt từ KD-1\""),

    ("004", "BGD duyệt", "P0",
     "PYC-06 Chờ BGD duyệt; BGD-1 có quyền Ban giám đốc duyệt vượt hạn mức và quyền xem theo công ty",
     "1. Đăng nhập BGD-1, mở chi tiết PYC-06\n"
     "2. Bấm \"BGD duyệt\"",
     "—",
     "- Báo \"Phiếu đã được duyệt thành công\"\n"
     "- PYC-06 sang Chờ duyệt"),

    ("005", "Trưởng phòng Không duyệt", "P0",
     TPD,
     "1. Đăng nhập TP-1, mở chi tiết PYC-06\n"
     "2. Bấm \"Không duyệt\", nhập \"Vượt công nợ\", bấm \"Xác nhận\"",
     "—",
     "- Báo \"Thao tác thành công!\"\n"
     "- PYC-06 Không duyệt, Người duyệt TP-1, Ngày duyệt hôm nay, Ghi chú duyệt \"Vượt công nợ\"\n"
     "- KD-1 nhận thông báo \"TP-1 vừa từ chối yêu cầu xuất bán hàng mượn: <mã PYC-06>\""),

    ("006", "Ban giám đốc Không duyệt", "P1",
     "PYC-06 Chờ BGD duyệt",
     "1. Đăng nhập BGD-1, mở chi tiết PYC-06, bấm \"Không duyệt\", nhập lý do, \"Xác nhận\"",
     "—",
     "- PYC-06 Không duyệt, Người duyệt BGD-1"),

    ("007", "Trưởng phòng bị chặn do phòng có nhân viên quá hạn", "P1",
     TPD + "\nPKD1 có nhân viên quá hạn theo cấu hình hạn \"Duyệt yêu cầu xuất bán hàng mượn\"",
     "1. Đăng nhập TP-1, mở chi tiết PYC-06, bấm \"TP duyệt\"",
     "—",
     "- Báo nội dung chặn do nhân viên quá hạn, hiện danh sách quá hạn\n"
     "- PYC-06 vẫn Chờ TP duyệt"),

    ("008", "Trưởng phòng chỉ có quyền duyệt, không có quyền xem", "P1",
     "TP-3 có quyền Trưởng phòng duyệt vượt hạn mức, quản lý PKD1, không có quyền xem nào; PYC-06 Chờ TP duyệt",
     "1. Đăng nhập TP-3, bấm thông báo của PYC-06",
     "—",
     "- Mong đợi: mở được chi tiết để duyệt\n"
     "- Lưu ý: theo code hiện tại ra trang không tìm thấy (mở chi tiết chỉ xét quyền xem, kế toán kho, người "
     "lập) - ghi Failed nếu cấu hình quyền thực tế như vậy"),

    ("009", "Sau khi TP duyệt không còn ghi người duyệt cấp TP", "P2",
     "Tiếp TC VIII.002",
     "1. Xem dòng PYC-06 trên danh sách",
     "—",
     "- Cột Người duyệt, Ngày duyệt trống (chỉ ghi khi kế toán kho duyệt / không duyệt)"),

    ("010", "Nhấn TP duyệt hai lần", "P2",
     TPD,
     "1. Mở chi tiết PYC-06 ở 2 tab bằng TP-1\n"
     "2. Tab 1 bấm \"Chuyển BGD duyệt\"; tab 2 bấm \"TP duyệt\"",
     "—",
     "- Mong đợi: tab 2 báo phiếu đã đổi trạng thái\n"
     "- Lưu ý: theo code hiện tại tab 2 vẫn báo duyệt thành công, PYC-06 về Chờ duyệt (bỏ qua bước Ban giám "
     "đốc) - ghi Failed"),
]

SEC_IX = [
    ("001", "Kế toán kho mở phiếu Chờ duyệt", "P0",
     DATA + "\nPYC-01 Chờ duyệt",
     "1. Đăng nhập KT-K, " + MENU_CD + ", bấm PYC-01",
     "—",
     "- Có nút \"Không duyệt\", \"Tạo phiếu xuất bán hàng mượn\", \"Quay lại\"\n"
     "- Không có TP duyệt, Chuyển BGD duyệt"),

    ("002", "Tạo phiếu xuất bán hàng mượn từ chi tiết", "P0",
     "PYC-01 Chờ duyệt, bán H1 2 từ YCXM-01",
     "1. Đăng nhập KT-K, mở chi tiết PYC-01\n"
     "2. Bấm \"Tạo phiếu xuất bán hàng mượn\"\n"
     "3. Kiểm tra số lượng, bấm lưu phiếu xuất",
     "—",
     "- Bước 2: mở form phiếu xuất bán hàng mượn, đã gắn PYC-01, hàng H1 2 từ YCXM-01\n"
     "- Bước 3: tạo phiếu xuất bán hàng mượn\n"
     "- PYC-01 sang Đã duyệt, Người duyệt KT-K, Ngày duyệt hôm nay\n"
     "- KD-1 nhận thông báo \"KT-K vừa duyệt yêu cầu xuất bán hàng mượn: <mã PYC-01>\""),

    ("003", "Tạo phiếu xuất bán từ menu Hành động", "P1",
     "PYC-01 Chờ duyệt",
     "1. Đăng nhập KT-K, " + MENU_CD + "\n"
     "2. Menu Hành động của PYC-01 > \"Tạo phiếu xuất bán hàng mượn\"",
     "—",
     "- Mở form phiếu xuất bán hàng mượn đã gắn PYC-01"),

    ("004", "Số liệu sau khi tạo phiếu xuất bán", "P0",
     "Tiếp TC IX.002",
     "1. Mở chi tiết PYC-01\n"
     "2. Mở chi tiết YCXM-01 và HDH-01",
     "—",
     "- PYC-01: H1 Được duyệt 2\n"
     "- YCXM-01: H1 còn mượn 4\n"
     "- HDH-01: H1 đã xuất 2"),

    ("005", "Tạo phiếu xuất bán lần hai cho phiếu đã duyệt", "P0",
     "PYC-03 Đã duyệt (đã có phiếu xuất bán)",
     "1. Đăng nhập KT-K, mở chi tiết PYC-03\n"
     "2. Dán đường dẫn tạo phiếu xuất bán hàng mượn với PYC-03",
     "—",
     "- Chi tiết không có nút Tạo phiếu xuất bán, Không duyệt\n"
     "- Form báo \"Không thể chọn phiếu này\" / lưu báo \"Không thể duyệt yêu cầu này!\""),

    ("006", "Kế toán kho Không duyệt", "P0",
     "PYC-01 Chờ duyệt",
     "1. Đăng nhập KT-K, mở chi tiết PYC-01\n"
     "2. Bấm \"Không duyệt\", nhập \"Sai giá\", bấm \"Xác nhận\"",
     "—",
     "- Báo \"Thao tác thành công!\", chuyển sang trang yêu cầu xuất bán hàng mượn cho kế toán\n"
     "- PYC-01 Không duyệt, Người duyệt KT-K, Ngày duyệt hôm nay\n"
     "- KD-1 nhận thông báo \"KT-K vừa từ chối yêu cầu xuất bán hàng mượn: <mã PYC-01>\""),

    ("007", "Không duyệt bỏ trống ghi chú", "P0",
     "PYC-01 Chờ duyệt",
     "1. Đăng nhập KT-K, mở chi tiết PYC-01, bấm \"Không duyệt\", để trống, bấm \"Xác nhận\"",
     "—",
     "- Báo \"Thao tác thất bại!\", dưới ô ghi \"Bắt buộc phải nhập\"\n"
     "- PYC-01 vẫn Chờ duyệt"),

    ("008", "Không duyệt ghi chú quá 255 ký tự", "P2",
     "PYC-01 Chờ duyệt",
     "1. Bấm \"Không duyệt\", nhập 256 ký tự, \"Xác nhận\"",
     "—",
     "- Báo \"Không được vượt quá 255 ký tự\""),

    ("009", "Bấm Hủy ở hộp Không duyệt", "P2",
     "PYC-01 Chờ duyệt",
     "1. Bấm \"Không duyệt\", nhập lý do, bấm \"Hủy\"",
     "—",
     "- Đóng hộp, PYC-01 vẫn Chờ duyệt"),

    ("010", "Phiếu Không duyệt trả SL mượn về để lập lại", "P0",
     "PYC-07 Không duyệt, từng bán H1 2 từ YCXM-01 (YCXM-01 mượn H1 6, chưa bán gì khác)",
     "1. " + OPEN_CREATE_HDH + ", chọn Nhóm 1, thêm YCXM-01\n"
     "2. Nhập Bán H1 = 6",
     "—",
     "- Hợp lệ (phiếu Không duyệt không giữ số lượng)"),

    ("011", "Kế toán kho không duyệt được phiếu Chờ TP duyệt", "P1",
     "PYC-06 Chờ TP duyệt",
     "1. Đăng nhập KT-K (không có quyền Trưởng phòng), mở chi tiết PYC-06",
     "—",
     "- Không có nút Không duyệt, Tạo phiếu xuất bán hàng mượn"),

    ("012", "Trang yêu cầu xuất bán hàng mượn cho kế toán", "P2",
     "PYC-01 (TPE, Chờ duyệt), PYC-03 (TPE, Đã duyệt), PYC-09 (TPC)",
     "1. Đăng nhập KT-K, mở trang yêu cầu xuất bán hàng mượn cho kế toán (sau khi Không duyệt)",
     "—",
     "- Thấy PYC-01, PYC-03 của TPE; không thấy PYC-09"),
]

SEC_X = [
    ("001", "In yêu cầu", "P0",
     "PYC-01: HDH-01, YCXM-01, YCXM-04, bán H1 2, H2 0, Ghi chú \"Bán cho KH-01\"",
     "1. " + OPEN_KD1 + "\n"
     "2. Menu Hành động của PYC-01 > \"In yêu cầu\"",
     "—",
     "- Mở bản in mẫu \"Yêu cầu xuất bán hàng mượn\": logo, tên, địa chỉ công ty TPE\n"
     "- Số phiếu, Hợp đồng HDH-01, Loại Hàng bán, Phiếu xuất mượn \"YCXM-01, YCXM-04\"\n"
     "- Mã khách hàng, Khách hàng, CMT/MST, Số điện thoại, Địa chỉ, Người lập KD-1, Ghi chú\n"
     "- Bảng hàng chỉ có H1 (H2 bán 0 không in); có Thông tin thanh toán hợp đồng"),

    ("002", "In phiếu không ghi chú", "P2",
     "PYC-02 không có ghi chú",
     "1. In PYC-02",
     "—",
     "- Ghi chú in \"_____\""),

    ("003", "In phiếu của người khác khi không có quyền", "P0",
     "KD-2 không có quyền; PYC-01 do KD-1 lập",
     "1. Đăng nhập KD-2, dán đường dẫn In yêu cầu PYC-01",
     "—",
     "- Trang không tìm thấy"),

    ("004", "Xuất Excel danh sách theo bộ lọc", "P0",
     "KD-1 có PYC-01, PYC-03, PYC-06, PYC-07",
     "1. " + OPEN_KD1 + "\n"
     "2. Lọc Trạng thái \"Không duyệt\", bấm \"Xuất Excel\"",
     "—",
     "- Tải file danh_sach_yeu_cau_xuat_ban_hang_muon.xlsx\n"
     "- Cột: STT, Ngày lập, Mã phiếu, Loại, Số hợp đồng, Khách hàng, Trạng thái, Người lập, Người duyệt, Ngày "
     "duyệt\n"
     "- Chỉ có PYC-07, Trạng thái \"Không duyệt\""),

    ("005", "Excel ghi khoảng ngày lọc", "P1",
     "Như TC X.004",
     "1. Chọn Từ ngày 01/11/2026, Đến ngày 30/11/2026, bấm \"Xuất Excel\"",
     "—",
     "- Đầu file ghi \"Từ ngày 01/11/2026 đến ngày 30/11/2026\"\n"
     "- Số dòng khớp danh sách trên màn"),

    ("006", "Excel đủ các trạng thái", "P1",
     "KD-1 có PYC-06 Chờ TP duyệt, PYC-10 Chờ BGD duyệt, PYC-13 Đã quyết toán",
     "1. " + OPEN_KD1 + ", bấm \"Xuất Excel\"",
     "—",
     "- Trạng thái ghi đúng: \"Chờ TP duyệt\", \"Chờ BGD duyệt\", \"Đã quyết toán\""),

    ("007", "Excel từ danh sách chờ duyệt", "P1",
     "KT-K; PYC-01 (Chờ duyệt), PYC-03 (Đã duyệt) của TPE",
     "1. Đăng nhập KT-K, " + MENU_CD + ", bấm \"Xuất Excel\"",
     "—",
     "- File chỉ có PYC-01 (cùng phạm vi danh sách chờ duyệt)"),

    ("008", "Excel không vượt phạm vi quyền xem", "P0",
     "KD-1 không có quyền xem; PYC-02 do KD-2 lập",
     "1. " + OPEN_KD1 + ", bấm \"Xuất Excel\"",
     "—",
     "- File không có PYC-02"),

    ("009", "Ô chờ duyệt trên trang chủ của kế toán kho", "P0",
     "KT-K; TPE có PYC-01, PYC-14 Chờ duyệt; TPC có PYC-09 Chờ duyệt; PYC-06 Chờ TP duyệt",
     "1. Đăng nhập KT-K, mở trang chủ",
     "—",
     "- Ô \"Yêu cầu xuất bán hàng mượn chờ duyệt\" = 2\n"
     "- Bấm ô mở danh sách chờ duyệt, có PYC-01, PYC-14"),

    ("010", "Ô chờ duyệt cộng thêm phiếu chờ Trưởng phòng", "P1",
     "TP-1 có quyền Kế toán kho và Trưởng phòng, quản lý PKD1; PYC-01 Chờ duyệt; PYC-06 (PKD1) Chờ TP duyệt; "
     "PYC-08 (PKD2) Chờ TP duyệt",
     "1. Đăng nhập TP-1, mở trang chủ",
     "—",
     "- Ô = 2 (PYC-01, PYC-06)"),

    ("011", "Ô chờ duyệt cập nhật sau khi duyệt", "P1",
     "Tiếp TC X.009",
     "1. KT-K Không duyệt PYC-14, quay lại trang chủ",
     "—",
     "- Ô = 1"),

    ("012", "Trưởng phòng không có quyền kế toán kho không thấy ô", "P2",
     "TP-3 chỉ có quyền Trưởng phòng duyệt vượt hạn mức; PYC-06 Chờ TP duyệt",
     "1. Đăng nhập TP-3, mở trang chủ",
     "—",
     "- Mong đợi: có ô đếm phiếu chờ TP duyệt\n"
     "- Lưu ý: theo code hiện tại không có ô (ô chỉ hiện với quyền Kế toán kho) - ghi Failed"),
]

SEC_XI = [
    ("001", "Gọi thẳng chức năng Gửi với trạng thái Đã duyệt", "P0",
     DATA,
     "1. Đăng nhập KD-1, dùng công cụ kiểm thử API gửi yêu cầu hợp lệ theo HDH-01 nhưng đổi trạng thái thành Đã "
     "duyệt",
     "—",
     "- Mong đợi: phiếu tạo ra ở Chờ duyệt (hoặc bị từ chối)\n"
     "- Lưu ý: theo code hiện tại phiếu tạo ra ở Đã duyệt ngay, không qua kế toán kho, không ai nhận thông "
     "báo - ghi Failed"),

    ("002", "Gọi thẳng chức năng Gửi bỏ kiểm tra hạn mức", "P0",
     DATA + "\nTổng sau thuế 85.000.000 đ (vượt hạn mức)",
     "1. Dùng công cụ kiểm thử API gửi yêu cầu, đặt cờ không kiểm tra hạn mức, trạng thái Chờ duyệt",
     "—",
     "- Mong đợi: hệ thống tự kiểm tra hạn mức, phiếu phải sang Chờ TP duyệt\n"
     "- Lưu ý: theo code hiện tại phiếu tạo ở Chờ duyệt, bỏ qua Trưởng phòng - ghi Failed"),

    ("003", "Hai phiếu Chờ TP duyệt bán trùng hàng mượn", "P0",
     DATA + "\nYCXM-01 mượn H1 6; tổng mỗi yêu cầu vượt hạn mức",
     "1. KD-1 tạo PYC-A bán H1 6 từ YCXM-01, xác nhận gửi Trưởng phòng (Chờ TP duyệt)\n"
     "2. KD-1 tạo tiếp PYC-B bán H1 6 từ YCXM-01",
     "—",
     "- Mong đợi: bước 2 báo SL không hợp lệ (6 cái đã nằm trong PYC-A)\n"
     "- Lưu ý: theo code hiện tại PYC-B tạo được (phiếu Chờ TP duyệt / Chờ BGD duyệt không được trừ khỏi SL "
     "đang mượn); khi tạo phiếu xuất bán lần hai mới bị chặn - ghi Failed"),

    ("004", "Hai tab gửi cùng lúc vượt SL mượn", "P1",
     "YCXM-01 mượn H1 6",
     "1. Mở 2 tab form tạo mới, mỗi tab bán H1 4 từ YCXM-01\n"
     "2. Bấm Gửi gần như đồng thời",
     "—",
     "- Chỉ một phiếu tạo được; phiếu còn lại báo \"Số lượng không hợp lệ\" (ghi nhận kết quả thực tế)"),

    ("005", "Gọi thẳng chức năng Gửi với phiếu mượn của người khác", "P0",
     "YCXM-02 do KD-2 lập",
     "1. Đăng nhập KD-1, dùng công cụ kiểm thử API gửi yêu cầu theo HDH-01 kèm YCXM-02",
     "—",
     "- Báo \"Có yêu cầu xuất mượn không hợp lệ!\", không tạo phiếu"),

    ("006", "Gọi thẳng chức năng Gửi với SL vượt SL mượn", "P0",
     "YCXM-01 mượn H1 6",
     "1. Dùng công cụ kiểm thử API gửi yêu cầu bán H1 9 từ YCXM-01",
     "—",
     "- Báo \"Số lượng không hợp lệ\", không tạo phiếu"),

    ("007", "Gọi thẳng chức năng Gửi với chi tiết không thuộc phiếu mượn đã chọn", "P1",
     "Chọn YCXM-01 nhưng dòng chi tiết ghi YCXM-04",
     "1. Dùng công cụ kiểm thử API gửi yêu cầu như trên",
     "—",
     "- Báo \"Dữ liệu không hợp lệ\", không tạo phiếu"),

    ("008", "Gọi thẳng chức năng Gửi theo hợp đồng của người khác", "P1",
     "HDH-02 do KD-2 lập; YCXM-01 do KD-1 lập",
     "1. Đăng nhập KD-1, dùng công cụ kiểm thử API gửi yêu cầu theo HDH-02 kèm YCXM-01",
     "—",
     "- Mong đợi: báo không thể chọn hợp đồng này\n"
     "- Lưu ý: theo code hiện tại lúc gửi không kiểm tra người lập hợp đồng (chỉ ô chọn trên form lọc) - ghi "
     "Failed nếu tạo được phiếu"),

    ("009", "Gọi thẳng chức năng TP duyệt trên phiếu Đã duyệt", "P0",
     "PYC-03 Đã duyệt, đã có phiếu xuất bán hàng mượn; TP-1 có quyền Trưởng phòng",
     "1. Đăng nhập TP-1, dán đường dẫn TP duyệt của PYC-03",
     "—",
     "- Mong đợi: báo phiếu không ở trạng thái chờ duyệt, PYC-03 vẫn Đã duyệt\n"
     "- Lưu ý: theo code hiện tại PYC-03 về Chờ duyệt, kế toán kho lại thấy nút \"Tạo phiếu xuất bán hàng mượn\" "
     "- ghi Failed"),

    ("010", "Luồng đầu - cuối không vượt hạn mức", "P0",
     DATA,
     "1. KD-1 tạo yêu cầu theo HDH-01, Nhóm 1, YCXM-01, bán H1 3, Cần lắp đặt Có, Gửi\n"
     "2. KT-K mở từ thông báo, bấm \"Tạo phiếu xuất bán hàng mượn\", lưu\n"
     "3. KD-1 xem lại phiếu",
     "—",
     "- Bước 1: Chờ duyệt\n"
     "- Bước 2: có phiếu xuất bán hàng mượn, yêu cầu Đã duyệt\n"
     "- Bước 3: H1 Được duyệt 3, YCXM-01 còn mượn H1 3, HDH-01 đã xuất H1 3"),

    ("011", "Luồng đầu - cuối vượt hạn mức qua Ban giám đốc", "P0",
     DATA + "\nTổng sau thuế vượt hạn mức",
     "1. KD-1 gửi yêu cầu, xác nhận gửi Trưởng phòng\n"
     "2. TP-1 bấm \"Chuyển BGD duyệt\"\n"
     "3. BGD-1 bấm \"BGD duyệt\"\n"
     "4. KT-K tạo phiếu xuất bán hàng mượn",
     "—",
     "- Trạng thái lần lượt: Chờ TP duyệt, Chờ BGD duyệt, Chờ duyệt, Đã duyệt\n"
     "- Người duyệt cuối cùng KT-K"),

    ("012", "Quyết toán hợp đồng đổi trạng thái phiếu", "P1",
     "PYC-03 Đã duyệt theo HDH-01",
     "1. Lập quyết toán HDH-01 có PYC-03, đưa vào quyết toán\n"
     "2. Hoàn tất quyết toán\n"
     "3. Xem PYC-03 ở danh sách sau mỗi bước",
     "—",
     "- Bước 1: PYC-03 \"Đang quyết toán\"\n"
     "- Bước 2: PYC-03 \"Đã quyết toán\" màu xanh"),

    ("013", "Trả hàng bán mượn từ phiếu đã duyệt", "P1",
     "PYC-03 Đã duyệt, bán H1 2; chưa có phiếu trả nào",
     "1. KD-1 mở màn tạo phiếu yêu cầu nhập hàng, chọn trả hàng theo PYC-03",
     "—",
     "- Tải được hàng H1 tối đa 2 của PYC-03\n"
     "- Khi đã có phiếu trả đang chờ: báo \"Không thể trả hàng cho yêu cầu này!\""),
]
