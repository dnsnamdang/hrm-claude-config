# -*- coding: utf-8 -*-
"""HDSD_Báo cáo tổng hợp chi phí vận chuyển theo lái xe — bản GỌN + PHẦN "ĐỌC BÁO CÁO"
(khuôn van-chuyen-bao-cao/docs/hieu-qua-gop-xe/gen_hdsd.py). Ảnh + icon: hdsd_shots/ (capture.js, make_zoom.py).
Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _trp_docs as D  # noqa: E402
from _trp_docs import L  # noqa: E402

TEN = 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập màn hình %s, chọn kỳ cần xem (xem PHẦN 1).' % TEN

COT = [
    ['Cột', 'Ý nghĩa / lấy số từ đâu'],
    ['TỔNG (dòng đầu bảng)', 'Cộng toàn bộ lái xe theo bộ lọc (mọi trang). Không đổi khi chuyển trang.'],
    ['Lái xe', 'Nhân viên (lái xe) gắn trên bút toán của phiếu hạch toán chuyến xe, kèm mã nhân viên. Bấm tên để mở báo cáo chi tiết của lái xe đó ở tab mới.'],
    ['Số chuyến', 'Số phiếu hạch toán chuyến xe chở hàng / chuyến xe khác có bút toán của lái xe, ngày hạch toán trong kỳ. Bấm số để xem danh sách chuyến (PHẦN 3).'],
    ['Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường', 'Tổng tiền các bút toán của lái xe theo đúng khoản đó. Ô trống là không phát sinh.'],
    ['Cộng', 'Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường. KHÔNG cộng Công tác phí.'],
    ['KM định mức', 'Km của tuyến đường × 2 nếu chuyến 2 chiều; chuyến xe khác không có tuyến lấy km nhập trên chuyến.'],
    ['KM thực chạy', 'Km kết thúc − km bắt đầu nhập trên chuyến xe.'],
    ['Chênh lệch (KM)', 'KM thực chạy − KM định mức.'],
    ['% Chênh lệch', 'Chênh lệch ÷ KM định mức × 100, tính trên tổng km của dòng (không cộng dồn %).'],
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
            ('step', 'Bước 1: Từ phân hệ Vận chuyển {icon:menu_phanhe}, tại menu Báo cáo vận chuyển {icon:menu_nhom}, chọn Báo cáo tổng hợp chi phí vận chuyển theo lái xe {icon:menu_muc}'),
            ('img', '01_open', 'Màn hình Báo cáo tổng hợp chi phí vận chuyển theo lái xe khi mới mở (kỳ Tháng này)'),
            ('step', 'Bước 2: Chọn kỳ ở ô {icon:o_ky}: Tuần này, Tháng này, Tháng trước, Năm nay hoặc Tuỳ chọn. Báo cáo tự tải lại.'),
            ('sub', 'Chọn Tuỳ chọn thì chọn thêm Từ ngày, Đến ngày ở ô {icon:o_thoigian}.'),
            ('step', 'Bước 3: Lọc thêm (tùy chọn):'),
            ('sub', 'Chọn công ty ở ô {icon:o_congty} (chỉ chọn được khi có quyền xem theo tổng công ty).'),
            ('sub', 'Hoặc chọn lái xe ở ô {icon:o_nhanvien}.'),
            ('step', 'Bước 4: Bấm {icon:btn_timkiem} để tải lại báo cáo,'),
            ('sub', 'Hoặc bấm {icon:btn_xoaloc} để đưa mọi ô lọc về mặc định.'),
        ]),
        ('ĐỌC BÁO CÁO', [
            ('p', 'Đầu trang là khối tổng hợp của kỳ (Chuyến xe, Chi phí, Quãng đường). Bảng gồm dòng TỔNG, dưới là mỗi lái xe một dòng. Rê chuột vào biểu tượng ⓘ ở tiêu đề cột để xem cách tính.'),
            ('img', '03_report', 'Báo cáo kỳ Năm nay (năm 2026), 20 lái xe / trang'),
            ('table', COT, [1.9, 4.6]),
            ('img', '13_read_money', 'Phóng to cột Số chuyến và các khoản chi phí của đủ 14 lái xe (cùng kỳ Hình 3)'),
            ('p', '**Ví dụ đọc số từ ảnh phóng to:**'),
            ('sub2', 'Cộng của Hoàng Văn Hà: 14,683,500 + 26,070,135 + 1,957,800 + 12,984,339 = 55,695,774 (Công tác phí 4,660,000 không cộng).'),
            ('sub2', 'Số chuyến dòng TỔNG 1,802 = cộng số chuyến của 14 lái xe (185 + 50 + 60 + 99 + 1 + 103 + 16 + 577 + 19 + 363 + 150 + 27 + 116 + 36).'),
            ('img', '13_read_km', 'Các cột km của 14 lái xe (cắt từ bản in cùng kỳ)'),
            ('sub2', '% Chênh lệch của Lê Văn Trình: 543 ÷ 9,536 × 100 = 5.69%.'),
            ('sub2', '% Chênh lệch dòng TỔNG: -6,445,400 ÷ 114,218 × 100 = -5,643.07% (tính trên tổng km, không cộng % của các lái xe).'),
            ('p', 'Lưu ý: KM thực chạy âm hoặc rất lớn (như Nguyễn Văn Vững, Nguyễn Hồng Thắng) thường do km bắt đầu / kết thúc trên chuyến xe nhập sai; kiểm lại bằng cách bấm số chuyến của lái xe.'),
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
            ('p', 'Bấm tên lái xe {icon:lnk_laixe} ở bảng để mở Báo cáo chi tiết chi phí vận chuyển theo lái xe của người đó ở tab mới.'),
        ]),
        ('IN BÁO CÁO', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_in}. Hệ thống mở cửa sổ In báo cáo.'),
            ('img', '09_print_opt', 'Cửa sổ In báo cáo'),
            ('step', 'Bước 3: Chọn "In bảng tổng hợp" hoặc "In danh sách chuyến xe", tích chọn các cột cần in.'),
            ('step', 'Bước 4: Bấm {icon:btn_in_modal}. Hệ thống mở cửa sổ xem trước gồm mọi trang theo bộ lọc.'),
            ('sub', 'Hoặc bấm {icon:btn_huy} để đóng.'),
            ('step', 'Bước 5: Bấm nút In trong cửa sổ xem trước để in ra máy in.'),
            ('sub', 'Báo cáo quá 2.000 dòng thì không in được, hãy thu hẹp kỳ hoặc dùng Xuất Excel.'),
        ]),
        ('XUẤT EXCEL', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_xuatexcel}. File Excel bảng tổng hợp được tải về ngay, gồm mọi trang theo bộ lọc.'),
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
