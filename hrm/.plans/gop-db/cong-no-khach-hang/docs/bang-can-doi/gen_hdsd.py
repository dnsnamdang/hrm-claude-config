# -*- coding: utf-8 -*-
"""HDSD_Bảng cân đối phát sinh công nợ khách hàng — bản GỌN (khuôn HDSD_MAU_GON.docx) + PHẦN "ĐỌC BÁO CÁO"
(khuôn ../so-chi-tiet/gen_hdsd.py đã duyệt; hàm dựng chép sang đây, không sửa lib dùng chung).
Ảnh + icon: hdsd_shots/ (capture.js, dev-hrm 08/12/2026). Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(GOPDB, 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402
from _lib_win import QgWriter, HDSD_ROLES, HDSD_TPL, h1_trang_moi  # noqa: E402

TEN = 'Bảng cân đối phát sinh công nợ khách hàng'
NGAY = '08/12/2026'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập màn hình %s, chọn Tài khoản và Thời gian để bảng có số liệu (xem PHẦN 1).' % TEN

COT = [
    ['Cột / dòng', 'Ý nghĩa / lấy số từ đâu'],
    ['Tổng (dòng đầu bảng)', 'Mỗi loại tiền một dòng. Dư đầu kỳ / Dư cuối kỳ: cột Nợ cộng các khách hàng đang dư Nợ, cột Có cộng các khách hàng đang dư Có (không bù trừ giữa khách hàng). Phát sinh: cộng mọi dòng. Tính trên mọi trang.'],
    ['STT', 'Thứ tự dòng, liên tục qua các trang.'],
    ['Mã KH/NCC', 'Mã khách hàng; bấm để mở Sổ chi tiết công nợ phải thu khách hàng của khách đó ở tab mới (cần quyền xem sổ chi tiết).'],
    ['Tên KH/NCC', 'Tên khách hàng.'],
    ['Loại tiền', 'Loại tiền của các bút toán. Khách có bút toán nhiều loại tiền thì có nhiều dòng.'],
    ['Dư đầu kỳ Nợ / Có', 'Công nợ của khách trước Từ ngày = tổng ghi Nợ − tổng ghi Có. Dương (khách còn nợ) ghi cột Nợ, âm (khách trả thừa) ghi cột Có.'],
    ['Phát sinh Nợ / Có', 'Tổng ghi Nợ (bán hàng, trả lại tiền khách… làm tăng công nợ) và tổng ghi Có (khách thanh toán, trả hàng… làm giảm công nợ) trong kỳ, lấy từ các chứng từ đã hạch toán.'],
    ['Dư cuối kỳ Nợ / Có', 'Dư đầu kỳ + Phát sinh Nợ − Phát sinh Có.'],
    ['Nhóm Nguyên tệ', 'Chỉ có khi Loại tiền = Ngoại tệ: cùng các cột trên nhưng theo số tiền gốc (vd USD); nhóm VNĐ là số đã quy đổi.'],
]

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['Công nợ phải thu', 'Số tiền khách hàng còn phải trả công ty.'],
        ['Bút toán', 'Một dòng ghi Nợ hoặc ghi Có vào sổ công nợ do một chứng từ sinh ra.'],
        ['Kỳ', 'Từ ngày đến hết Đến ngày của ô Thời gian, tính theo ngày hạch toán.'],
        ['Dư đầu kỳ / cuối kỳ', 'Công nợ còn lại trước Từ ngày / đến hết Đến ngày.'],
        ['Dư Nợ / Dư Có', 'Khách còn nợ công ty / khách trả thừa, ứng trước.'],
        ['KH/NCC', 'Khách hàng hoặc nhà cung cấp ghi trên bút toán.'],
        ['Chỉ tiêu', 'Cột số dùng để lọc theo ô Số tiền (vd Dư nợ cuối kỳ).'],
    ],
    'phien_ban': [['1.0', NGAY, 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Cần quyền "Xem bảng cân đối phát sinh công nợ khách hàng". Mức Tổng công ty xem số liệu của mọi công ty; mức Công ty xem số liệu của công ty đang làm việc và các hợp đồng do mình tạo.',
        'Không có quyền thì không thấy mục menu và không xem, in, xuất được báo cáo. Muốn bấm mã khách hàng sang sổ chi tiết thì cần thêm quyền "Xem sổ chi tiết công nợ phải thu khách hàng".',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Tài chính {icon:menu_phanhe}, tại menu Kế toán công nợ {icon:menu_nhom}, chọn nhóm Khách hàng {icon:menu_nhomcon} rồi chọn Bảng cân đối phát sinh công nợ khách hàng {icon:menu_muc}'),
            ('img', '01_empty', 'Màn hình Bảng cân đối phát sinh công nợ khách hàng khi mới mở'),
            ('step', 'Bước 2: Chọn tài khoản ở ô {icon:o_taikhoan} (bắt buộc), ví dụ 131 - Phải thu của khách hàng.'),
            ('step', 'Bước 3: Chọn Từ ngày, Đến ngày ở ô {icon:o_thoigian} (bắt buộc). Đủ 2 ô này bảng tự hiện số liệu.'),
            ('sub', 'Thiếu ô nào mà bấm Tìm kiếm thì dưới ô hiện chữ đỏ "Vui lòng chọn tài khoản" / "Vui lòng chọn thời gian".'),
            ('step', 'Bước 4: Lọc thêm (tùy chọn):'),
            ('sub', 'Chọn {icon:o_loaitien}: VNĐ (mặc định) hoặc Ngoại tệ để xem thêm số nguyên tệ.'),
            ('sub', 'Gõ từ 2 ký tự mã, tên hoặc số điện thoại vào ô {icon:o_khachhang} rồi chọn để xem một khách hàng.'),
            ('sub', 'Nhập mã hoặc tên khách hàng vào ô tìm nhanh {icon:o_timnhanh} rồi bấm {icon:btn_timkiem}.'),
            ('sub', 'Chọn {icon:o_chitieu} (vd Dư nợ cuối kỳ) và nhập khoảng ở ô {icon:o_sotien} rồi nhấn Enter để chỉ xem khách có chỉ tiêu đó trong khoảng.'),
            ('sub', 'Hoặc chọn {icon:o_congty}, {icon:o_phongban}, {icon:o_bophan}, {icon:o_nhanvien} (ô Công ty chỉ hiện với quyền mức Tổng công ty).'),
            ('step', 'Bước 5: Chọn {icon:btn_lammoi} để xóa mọi giá trị đã lọc.'),
        ]),
        ('ĐỌC BÁO CÁO', [
            ('p', 'Dòng Tổng của từng loại tiền nằm trên cùng, sau đó mỗi khách hàng × loại tiền là một dòng, xếp theo mã khách hàng.'),
            ('img', '03_report', 'Bảng cân đối TK 131, kỳ 01/01/2026 – 31/10/2026, VNĐ'),
            ('table', COT, [1.8, 4.7]),
            ('img', '12_read_zoom', 'Lọc từ khóa 14TQUPCA (9 khách hàng): phóng to cột STT, Mã KH/NCC và 6 cột số VNĐ; dòng nền xám đầu bảng là dòng Tổng'),
            ('p', '**Ví dụ đọc số từ ảnh trên:**'),
            ('sub2', 'Dòng 6 (14TQUPCA-2): Dư cuối kỳ Nợ = 167,583,599 (dư đầu kỳ Nợ) + 686,725,656 (phát sinh Nợ) − 632,677,254 (phát sinh Có) = 221,632,001.'),
            ('sub2', 'Dòng 4 (14TQUPCA-181): dư đầu kỳ Có 163,072 nghĩa là khách trả thừa; −163,072 + 160,637,992 − 90,652,136 = 69,822,784 → cuối kỳ khách còn nợ, ghi cột Nợ.'),
            ('sub2', 'Dòng Tổng, Dư đầu kỳ Nợ = 8,657,280 + 2,282,349,589 + 167,583,599 + 5,131,375 + 4,133,916 = 2,467,855,759 (cộng 5 khách đang dư Nợ); Dư đầu kỳ Có = 163,072 + 307,800 = 470,872.'),
            ('p', 'Số của một khách hàng trên bảng này bằng đúng 3 dòng tổng (Số dư đầu kỳ, Tổng phát sinh, Số dư cuối kỳ) của khách đó trên màn Sổ chi tiết công nợ phải thu khách hàng cùng tài khoản và kỳ.'),
            ('p', 'Loại tiền Ngoại tệ: có thêm nhóm cột Nguyên tệ (số theo tiền gốc) trước nhóm VNĐ, dòng Tổng tách theo từng loại tiền.'),
            ('img', '06_foreign', 'Bảng cân đối mẫu Ngoại tệ'),
        ]),
        ('XEM SỔ CHI TIẾT CỦA KHÁCH HÀNG', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm vào mã khách hàng ở cột Mã KH/NCC. Màn Sổ chi tiết công nợ phải thu khách hàng mở ở tab mới, đã điền sẵn bộ lọc và hiện từng bút toán của khách đó.'),
            ('img', '14_drill', 'Sổ chi tiết mở từ mã khách hàng'),
        ]),
        ('IN BÁO CÁO', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_in}. Hệ thống mở cửa sổ "Xem trước bảng cân đối phát sinh công nợ khách hàng" gồm mọi dòng theo bộ lọc.'),
            ('img', '08_print', 'Cửa sổ xem trước bản in'),
            ('step', 'Bước 3: Bấm nút In trong cửa sổ để in ra máy in.'),
            ('sub', 'Quá 2.000 dòng thì không in được, hãy thu hẹp bộ lọc hoặc dùng Xuất Excel.'),
        ]),
        ('XUẤT EXCEL', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_xuatexcel}. Cạnh nút hiện tiến độ; xong hệ thống báo "Xuất Excel thành công" và tải về file bang_can_doi_phat_sinh_cong_no_khach_hang.xlsx gồm dòng Tổng và mọi dòng theo bộ lọc.'),
            ('img', '07_export', 'Xuất Excel thành công'),
        ]),
    ],
}


def build_hdsd_report(scr, H, out):
    w = QgWriter(HDSD_TPL, HDSD_ROLES, body_from=19, cover_replace={'Danh mục khu vực': H['ten']})
    h1_trang_moi(w, 'TỔNG QUAN')
    w.h2('1. Thuật ngữ sử dụng trong tài liệu')
    w.table([['Thuật ngữ', 'Giải thích']] + H['thuat_ngu'], widths=[2.0, 4.5])
    w.h2('2. Cập nhật tài liệu')
    w.table([['Phiên bản', 'Ngày', 'Người cập nhật', 'Nội dung']] + H['phien_ban'], widths=[0.9, 1.1, 1.5, 3.0])
    w.h2('3. Quyền sử dụng')
    for s in H['quyen']:
        w.p(s)
    w.h2('4. Sơ đồ chức năng tổng quan')
    w.image(os.path.join(scr.uml, 'overview.png'), caption='Sơ đồ chức năng tổng quan màn ' + H['ten'])
    L._keep_next(w)
    for i, (title, items) in enumerate(H['phan'], 1):
        h1_trang_moi(w, 'PHẦN %d: %s' % (i, title))
        for it in items:
            kind = it[0]
            if kind == 'img':
                w.image(scr.shot(it[1]), width=L._fit_width(scr.shot(it[1]), 6.0), caption=it[2])
                L._keep_next(w)
            elif kind == 'table':
                w.table(it[1], widths=it[2])
            elif kind == 'p':
                w.p(scr.segs(it[1]))
            else:
                w.raw(kind, scr.segs(it[1]))
    w.rebuild_toc(levels=(1, 2))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    L._table_runs_13(w)
    w.save(out)
    L.force_times_new_roman(out)
    return out


if __name__ == '__main__':
    scr = L.Screen(HERE)
    L.shorten_field_icons(scr)
    print('docx:', build_hdsd_report(scr, H, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        assert L.check_docx(OUT).get('ok'), 'check_docx lỗi (mục lục / font / cỡ chữ bảng)'
