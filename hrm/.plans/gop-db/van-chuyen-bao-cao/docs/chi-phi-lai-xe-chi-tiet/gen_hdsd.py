# -*- coding: utf-8 -*-
"""HDSD_Báo cáo chi tiết chi phí vận chuyển theo lái xe — bản GỌN + PHẦN "ĐỌC BÁO CÁO"
(khuôn chi-phi-lai-xe-tong-hop/gen_hdsd.py ← hieu-qua-gop-xe/gen_hdsd.py). Ảnh + icon: hdsd_shots/ (capture.js, make_zoom.py).
Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _trp_docs as D  # noqa: E402
from _trp_docs import L  # noqa: E402

TEN = 'Báo cáo chi tiết chi phí vận chuyển theo lái xe'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập màn hình %s, chọn kỳ cần xem (xem PHẦN 1).' % TEN

COT = [
    ['Cột', 'Ý nghĩa / lấy số từ đâu'],
    ['TỔNG (dòng đầu bảng)', 'Cộng toàn bộ lái xe theo bộ lọc (mọi trang). Không đổi khi chuyển trang.'],
    ['Lái xe / Phiếu hạch toán', 'Dòng lái xe: họ tên + mã nhân viên, bấm mũi tên để mở / gập các chuyến. Dòng chuyến: mã phiếu hạch toán chuyến xe, bấm để mở phiếu ở tab mới.'],
    ['Số chuyến', 'Số phiếu hạch toán của lái xe có ngày hạch toán trong kỳ. Bấm số để xem danh sách chuyến (PHẦN 3).'],
    ['Thời gian', 'Ngày cập nhật phiếu hạch toán (kỳ vẫn lọc theo ngày hạch toán).'],
    ['Tải trọng tính cước, Dòng xe tính cước, Chuyến xe, Tuyến đường', 'Lấy từ chuyến xe của phiếu. Bấm tên chuyến để mở chuyến xe ở tab mới.'],
    ['Xe chạy thực tế', 'Biển số - tải trọng - dòng xe của xe gắn trên chuyến.'],
    ['Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường', 'Tổng tiền các bút toán của lái xe trên phiếu theo đúng khoản đó. Ô trống là không phát sinh.'],
    ['Cộng', 'Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường. KHÔNG cộng Công tác phí.'],
    ['KM định mức', 'Km của tuyến đường × 2 nếu chuyến 2 chiều; chuyến xe khác không có tuyến lấy km nhập trên chuyến.'],
    ['KM thực chạy', 'Km kết thúc − km bắt đầu nhập trên chuyến xe.'],
    ['Chênh lệch (KM)', 'KM thực chạy − KM định mức.'],
    ['% Chênh lệch', 'Chênh lệch ÷ KM định mức × 100; dòng lái xe / TỔNG tính trên tổng km của dòng (không cộng dồn %).'],
]

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['Chuyến', 'Một phiếu hạch toán chuyến xe chở hàng hoặc chuyến xe khác của một lái xe.'],
        ['Kỳ', 'Khoảng thời gian xem báo cáo, tính theo ngày hạch toán của bút toán.'],
        ['Bút toán', 'Một dòng chi phí trên phiếu hạch toán chuyến xe (khoản chi phí, số tiền, lái xe).'],
        ['Cộng', 'Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường (không gồm Công tác phí).'],
        ['KM định mức', 'Km chuẩn của tuyến đường của chuyến.'],
        ['KM thực chạy', 'Km kết thúc − km bắt đầu nhập trên chuyến.'],
    ],
    'phien_ban': [['1.0', '08/12/2026', 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Mọi người dùng đăng nhập đều mở được màn hình và dùng mọi chức năng: xem, tìm kiếm, xem danh sách chuyến, in, xuất Excel, tùy chỉnh cột.',
        'Số liệu được xem tùy quyền "Xem báo cáo vận chuyển": mức Tổng công ty xem mọi công ty; mức Công ty xem lái xe thuộc công ty mình; không có quyền thì chỉ xem bút toán do mình lập.',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Vận chuyển {icon:menu_phanhe}, tại menu Báo cáo vận chuyển {icon:menu_nhom}, chọn Báo cáo chi tiết chi phí vận chuyển theo lái xe {icon:menu_muc}'),
            ('sub', 'Hoặc tại Báo cáo tổng hợp chi phí vận chuyển theo lái xe, bấm tên một lái xe: báo cáo chi tiết mở ở tab mới, đã lọc sẵn lái xe và kỳ.'),
            ('img', '01_open', 'Màn hình Báo cáo chi tiết chi phí vận chuyển theo lái xe khi mới mở (kỳ Tháng này)'),
            ('step', 'Bước 2: Chọn kỳ ở ô {icon:o_ky}: Tuần này, Tháng này, Tháng trước, Năm nay hoặc Tuỳ chọn. Báo cáo tự tải lại.'),
            ('sub', 'Chọn Tuỳ chọn thì chọn thêm Từ ngày, Đến ngày ở ô {icon:o_thoigian}.'),
            ('step', 'Bước 3: Lọc thêm (tùy chọn):'),
            ('sub', 'Chọn công ty ở ô {icon:o_congty} (chỉ chọn được khi có quyền xem theo tổng công ty).'),
            ('sub', 'Chọn lái xe ở ô {icon:o_nhanvien}.'),
            ('sub', 'Gõ mã phiếu (hoặc một phần mã) ở ô {icon:o_phieuht} rồi bấm Enter.'),
            ('sub', 'Chọn {icon:o_taitrong}, {icon:o_dongxe}, {icon:o_tuyen}, {icon:o_bienso} theo thông tin ghi trên chuyến xe.'),
            ('step', 'Bước 4: Bấm {icon:btn_timkiem} để tải lại báo cáo,'),
            ('sub', 'Hoặc bấm {icon:btn_xoaloc} để đưa mọi ô lọc về mặc định.'),
            ('sub', 'Bấm {icon:btn_timkiemnangcao} để thu gọn khu vực lọc; bấm {icon:btn_caidatboloc} để chọn ô lọc hiển thị.'),
        ]),
        ('ĐỌC BÁO CÁO', [
            ('p', 'Đầu trang là khối tổng hợp của kỳ (Chuyến xe, Chi phí, Quãng đường). Bảng gồm dòng TỔNG, dưới là từng lái xe, dưới mỗi lái xe là từng chuyến (mỗi chuyến 1 phiếu hạch toán). Rê chuột vào biểu tượng ⓘ ở tiêu đề cột để xem cách tính.'),
            ('img', '03_report', 'Báo cáo kỳ Năm nay, lọc Nhân viên Nguyễn Văn Tế'),
            ('p', 'Ô {icon:o_capbung} ở tiêu đề cột chọn mức mở sẵn: "Chỉ lái xe" (mỗi lái xe 1 dòng) hoặc "Đến từng chuyến xe". Bấm mũi tên {icon:btn_caret} để mở / gập riêng một lái xe.'),
            ('img', '03d_level1', 'Cấp "Chỉ lái xe": mỗi lái xe 1 dòng (kỳ Năm nay)'),
            ('table', COT, [1.9, 4.6]),
            ('img', '13_read_tree', 'Phóng to cột tiền và km của dòng TỔNG, dòng lái xe và 3 chuyến đầu (cắt từ bản in cùng kỳ Hình 3; bản in ghi số 0, màn hình để trống)'),
            ('p', '**Ví dụ đọc số từ ảnh phóng to:**'),
            ('sub2', 'Cộng của chuyến TPV_HTCXCH_01512: 391,500 + 610,740 = 1,002,240.'),
            ('sub2', 'Km của chuyến này: 261 − 246 = 15 km; % chênh lệch 15 ÷ 246 × 100 = 6.1%.'),
            ('sub2', 'Chuyến TPV_HTCXCH_01664 chạy ít hơn định mức: 88 − 90 = -2 km, -2 ÷ 90 × 100 = -2.22%.'),
            ('sub2', 'Dòng lái xe Nguyễn Văn Tế = cộng 19 chuyến: Cộng 2,521,509 + 3,954,600 = 6,476,109; % chênh lệch 87 ÷ 1,616 × 100 = 5.38% (tính trên tổng km, không cộng % của các chuyến).'),
        ]),
        ('XEM DANH SÁCH CHUYẾN XE', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm con số gạch chân ở cột Số chuyến, ví dụ {icon:lnk_sochuyen}, hoặc ở khối Chuyến xe (Tất cả chuyến, Chuyến xe chở hàng, Chuyến xe khác).'),
            ('step', 'Bước 3: Hệ thống mở cửa sổ danh sách chuyến của đúng con số đã bấm.'),
            ('img', '05_drill', 'Cửa sổ danh sách chuyến của 1 lái xe'),
            ('sub', 'Gõ vào ô tìm hoặc chọn lái xe, loại chuyến để lọc nhanh, bấm {icon:btn_lammoi} để bỏ lọc; bấm tiêu đề cột để sắp xếp.'),
            ('step', 'Bước 4: Bấm {icon:btn_indanhsach} để in danh sách,'),
            ('sub', 'Hoặc bấm {icon:btn_xuatexceldanhsach} để tải file Excel,'),
            ('sub', 'Hoặc bấm {icon:btn_dong} để quay về báo cáo.'),
            ('p', 'Ở bảng báo cáo, bấm mã phiếu {icon:lnk_phieuht} hoặc tên chuyến {icon:lnk_chuyenxe} để mở phiếu hạch toán / chuyến xe ở tab mới.'),
        ]),
        ('IN BÁO CÁO', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_in}. Hệ thống mở cửa sổ In báo cáo.'),
            ('img', '09_print_opt', 'Cửa sổ In báo cáo'),
            ('step', 'Bước 3: Chọn "In bảng tổng hợp" (bảng lái xe kèm mọi chuyến) hoặc "In danh sách chuyến xe", tích chọn các cột cần in.'),
            ('step', 'Bước 4: Bấm {icon:btn_in_modal}. Hệ thống mở cửa sổ xem trước gồm mọi trang theo bộ lọc.'),
            ('sub', 'Hoặc bấm {icon:btn_huy} để đóng.'),
            ('step', 'Bước 5: Bấm nút In trong cửa sổ xem trước để in ra máy in.'),
            ('sub', 'Báo cáo quá 2.000 dòng thì không in được, hãy thu hẹp bộ lọc hoặc dùng Xuất Excel.'),
        ]),
        ('XUẤT EXCEL', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_xuatexcel}. File Excel được tải về ngay, gồm mọi trang, mọi lái xe và mọi chuyến theo bộ lọc.'),
            ('img', '11_excel', 'File Excel tải về'),
        ]),
        ('TÙY CHỈNH CỘT HIỂN THỊ', [
            ('step', 'Bước 1: Bấm biểu tượng {icon:btn_cauhinhcot}'),
            ('img', '12_colcfg', 'Cửa sổ Tuỳ chỉnh cột'),
            ('step', 'Bước 2: Tích để hiện cột, bỏ tích để ẩn cột; kéo biểu tượng ☰ để đổi thứ tự (cột có biểu tượng khóa luôn hiện).'),
            ('step', 'Bước 3: Bấm {icon:btn_chontatca} để hiện tất cả các cột.'),
            ('sub', 'Hoặc bấm {icon:btn_bochonhet} để ẩn tất cả các cột (trừ các cột khóa).'),
            ('step', 'Bước 4: Bấm {icon:btn_luu} để áp dụng'),
            ('sub', 'Hoặc bấm {icon:btn_dong_cfg} nếu muốn bỏ thay đổi.'),
        ]),
    ],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    L.shorten_field_icons(scr)
    print('docx:', D.build_hdsd_report(scr, H, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        L.check_docx(OUT)
