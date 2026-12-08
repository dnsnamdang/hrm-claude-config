# -*- coding: utf-8 -*-
"""HDSD_BC phân công phòng phụ trách thương hiệu - hãng SX (STT 154, Đợt 5) — bản GỌN (khuôn HDSD_MAU_GON.docx)
+ PHẦN "ĐỌC BÁO CÁO" (khuôn cong-no-khach-hang/docs/so-chi-tiet/gen_hdsd.py đã duyệt; hàm dựng chép sang đây,
không sửa lib dùng chung). Ảnh + icon: hdsd_shots/ (capture.js, dev-hrm 08/12/2026). Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(GOPDB, 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402
from _lib_win import QgWriter, HDSD_ROLES, HDSD_TPL, h1_trang_moi  # noqa: E402

TEN_FILE = 'BC phân công phòng phụ trách thương hiệu - hãng SX'
TEN = 'Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất'
NGAY = '08/12/2026'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN_FILE)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN_FILE)
VAO = 'Bước 1: Truy cập màn hình %s, lọc báo cáo theo nhu cầu (xem PHẦN 1).' % TEN

COT = [
    ['Cột / khối', 'Ý nghĩa / lấy số từ đâu'],
    ['Dòng "Phân công tại …"', 'Thời điểm hệ thống lấy số liệu; báo cáo luôn là phân công hiện hành lúc mở, không theo kỳ.'],
    ['Khối Phạm vi phân công', 'Số thương hiệu, số hãng sản xuất (không trùng) và số cặp Thương hiệu - Hãng sản xuất đã có phòng phụ trách, theo bộ lọc đang chọn.'],
    ['Khối Chưa có người phụ trách', 'Số cặp mà phòng phụ trách chưa phân công nhân viên: Chưa có đại diện hãng, Chưa có người mua hàng. Ô bằng 0 thì ẩn.'],
    ['Khối Theo phòng phụ trách', 'Mỗi phòng đại diện hãng đang phụ trách bao nhiêu cặp; cặp chưa có phòng tính vào "Chưa có phòng".'],
    ['Dòng TỔNG', 'Số thương hiệu (hoặc số hãng khi Tổng hợp theo Hãng sản xuất) trên mọi trang.'],
    ['Dòng nhóm (nền xanh, in đậm)', 'Một thương hiệu (hoặc một hãng), kèm số cặp trong ngoặc, ví dụ "2UUL (3 hãng)".'],
    ['STT', 'Dòng nhóm 1, 2, 3…; dòng cặp 1.1, 1.2…'],
    ['Thương hiệu / Hãng sản xuất', 'Dòng nhóm: tên thương hiệu; dòng cặp: tên hãng (đảo lại khi Tổng hợp theo Hãng sản xuất).'],
    ['Phòng đại diện hãng / Phòng mua', 'Theo phiếu phân công phòng phụ trách đã duyệt gần nhất của cặp.'],
    ['Đại diện hãng / Người mua hàng', 'Nhân viên được phòng phân công (phiếu phân công nhân viên đã duyệt gần nhất), kèm số điện thoại. Trống: phòng chưa phân công nhân viên.'],
    ['Lịch sử thay đổi', 'Nút xem các lần phân công của cặp (PHẦN 4).'],
]

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['Cặp', 'Một bộ Thương hiệu - Hãng sản xuất được phân công phòng phụ trách.'],
        ['Phòng đại diện hãng / Đại diện hãng', 'Phòng và nhân viên làm việc với hãng cho cặp đó.'],
        ['Phòng mua / Người mua hàng', 'Phòng và nhân viên mua hàng cho cặp đó.'],
        ['Phiếu phân công phòng phụ trách', 'Phiếu giao Phòng đại diện hãng và Phòng mua cho từng cặp; chỉ phiếu đã duyệt được tính.'],
        ['Phiếu phân công nhân viên phụ trách', 'Phiếu phòng giao nhân viên cho các cặp phòng đó phụ trách; chỉ phiếu đã duyệt được tính.'],
    ],
    'phien_ban': [['1.0', NGAY, 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Cần quyền "Xem báo cáo danh sách thương hiệu hãng sản xuất". Mức Tổng công ty chọn được công ty bất kỳ; mức Công ty xem các cặp của công ty đang làm việc; mức Phòng ban xem các cặp mà phòng mình (hoặc phòng mình quản lý) là phòng đại diện hãng hoặc phòng mua.',
        'Không có quyền thì không thấy mục menu và không xem, in, xuất được báo cáo.',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Thông báo {icon:menu_phanhe}, tại menu Thông báo {icon:menu_nhom}, chọn Phân công phòng phụ trách thương hiệu {icon:menu_muc}'),
            ('img', '00_menu', 'Mục Phân công phòng phụ trách thương hiệu trong menu Thông báo'),
            ('sub', 'Báo cáo tự hiện số liệu của công ty đang làm việc.'),
            ('img', '01_report', 'Màn hình Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất'),
            ('step', 'Bước 2: Chọn công ty ở ô {icon:o_congty} (chỉ đổi được với quyền mức Tổng công ty; ô này bắt buộc).'),
            ('sub', 'Bấm biểu tượng ổ khoá cạnh nhãn Công ty để hiện cả công ty đã khoá.'),
            ('sub', 'Xoá trống ô Công ty thì dưới ô hiện chữ đỏ "Bắt buộc chọn" và báo "Chưa chọn đủ điều kiện bắt buộc".'),
            ('step', 'Bước 3: Lọc thêm (tùy chọn) — chọn đến đâu báo cáo tải lại đến đó:'),
            ('sub', 'Chọn {icon:o_phongban} để lấy các cặp mà phòng này là phòng đại diện hãng hoặc phòng mua.'),
            ('sub', 'Chọn một hoặc nhiều {icon:o_thuonghieu}, {icon:o_hangsx}.'),
            ('sub', 'Chọn {icon:o_phongdaidien}, {icon:o_phongmua}; sau đó ô {icon:o_daidien}, {icon:o_nguoimua} chỉ còn nhân viên của phòng đã chọn.'),
            ('sub', 'Chọn {icon:o_tonghop}: Thương hiệu (mặc định) hoặc Hãng sản xuất để đổi cách gom nhóm.'),
            ('img', '06_filter', 'Lọc Phòng đại diện hãng = BAN KIỂM SOÁT'),
            ('step', 'Bước 4: Chọn {icon:btn_timkiem} để tải lại, {icon:btn_xoaloc} để đưa mọi ô về mặc định.'),
            ('sub', 'Chọn {icon:btn_caidatboloc} để chọn ô lọc hiển thị, {icon:btn_timkiemnangcao} để thu gọn khối lọc.'),
            ('sub', 'Màn không ghi nhớ bộ lọc: mở lại màn hoặc tải lại trang thì bộ lọc về mặc định.'),
        ]),
        ('ĐỌC BÁO CÁO', [
            ('p', 'Trên cùng là dòng "Phân công tại …" và 3 khối thống kê; bên dưới là bảng: dòng TỔNG, rồi mỗi thương hiệu một dòng nhóm, dưới là các hãng (mỗi cặp một dòng). Bấm {icon:btn_thugon} để ẩn / hiện các khối thống kê.'),
            ('img', '02_summary', 'Dòng tóm tắt và 3 khối thống kê'),
            ('img', '03_table', 'Bảng báo cáo, Tổng hợp theo Thương hiệu'),
            ('table', COT, [1.9, 4.6]),
            ('img', '15_read_zoom', 'Phóng to dòng TỔNG và 2 thương hiệu đầu (cắt từ ảnh trên)'),
            ('p', '**Ví dụ đọc số:**'),
            ('sub2', 'Ô Cặp thương hiệu - hãng = 12 = tổng số hãng trong ngoặc của 9 dòng nhóm: 3 + 1 + 1 + 1 + 1 + 1 + 1 + 2 + 1.'),
            ('sub2', 'Dòng 2.1 (3B Scientific - 3D BETA S.R.L) có Phòng đại diện hãng HỘI ĐỒNG QUẢN TRỊ nhưng cột Đại diện hãng trống — đây là 1 trong 2 cặp của ô "Chưa có đại diện hãng".'),
            ('step', 'Đổi cách xem bảng:'),
            ('sub', 'Chọn ô cấp {icon:o_capbung} "Đến thương hiệu" để chỉ xem dòng nhóm, "Đến hãng sản xuất" để bung cả dòng cặp; bấm {icon:btn_mui_ten} ở một dòng nhóm để bung / thu riêng nhóm đó.'),
            ('img', '04_level1', 'Chỉ xem dòng nhóm (Đến thương hiệu)'),
            ('sub', 'Chọn Tổng hợp theo Hãng sản xuất: dòng nhóm là hãng, dòng con là thương hiệu.'),
            ('img', '05_bymanu', 'Tổng hợp theo Hãng sản xuất'),
            ('sub', 'Bảng phân trang theo dòng nhóm, mặc định 20 nhóm/trang (chọn 10, 20, 50, 100 ở chân bảng).'),
        ]),
        ('XEM DANH SÁCH TỪ SỐ LIỆU', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm một con số (gạch chân) ở khối thống kê, ví dụ số Cặp thương hiệu - hãng.'),
            ('img', '08_drill_pairs', 'Danh sách cặp thương hiệu - hãng sản xuất'),
            ('sub', 'Số Thương hiệu / Hãng sản xuất: danh sách thương hiệu / hãng kèm số cặp.'),
            ('img', '08b_drill_brands', 'Danh sách thương hiệu'),
            ('sub', 'Số Chưa có đại diện hãng / Chưa có người mua hàng: các cặp đang thiếu người phụ trách.'),
            ('img', '08c_drill_missing', 'Cặp thương hiệu - hãng chưa có đại diện hãng'),
            ('sub', 'Số của một phòng ở khối Theo phòng phụ trách: các cặp phòng đó phụ trách.'),
            ('img', '08d_drill_dept', 'Cặp thương hiệu - hãng do PHÒNG QUẢN TRỊ THÔNG TIN phụ trách'),
            ('step', 'Bước 3: Gõ vào ô tìm rồi bấm Tìm kiếm (Làm mới để xoá); bấm tiêu đề cột để sắp xếp.'),
            ('step', 'Bước 4: Bấm Đóng.'),
        ]),
        ('XEM LỊCH SỬ PHÂN CÔNG', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_lichsu} ở cột Lịch sử thay đổi của dòng cặp cần xem.'),
            ('img', '09_history', 'Lịch sử phân công của cặp 2UUL - 3D BETA S.R.L'),
            ('sub', 'Mỗi lần phân công một mục, mới nhất ở trên: lần đầu ghi "Tạo mới", các lần sau ghi "Thay đổi thông tin" (giá trị cũ → mới), kèm "Thời gian phụ trách".'),
            ('step', 'Bước 3: Bấm Bộ lọc để lọc theo loại hành động, thời gian; bấm Đóng để thoát.'),
        ]),
        ('TÙY CHỈNH CỘT', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_cauhinhcot}.'),
            ('img', '10_colcfg', 'Cửa sổ Tuỳ chỉnh cột'),
            ('step', 'Bước 3: Tích / bỏ tích cột, kéo biểu tượng ≡ để đổi thứ tự (cột STT và Thương hiệu / Hãng sản xuất luôn hiện), bấm Lưu.'),
        ]),
        ('IN BÁO CÁO', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_in}, tích các cột cần in, bấm In.'),
            ('img', '12_print_opt', 'Chọn cột in'),
            ('step', 'Bước 3: Hệ thống mở cửa sổ xem trước gồm mọi thương hiệu, hãng theo bộ lọc; bấm In để in ra máy in.'),
            ('img', '13_print_preview', 'Cửa sổ xem trước bản in'),
            ('sub', 'Báo cáo quá 3.000 dòng thì không in được, hãy lọc hẹp lại hoặc dùng Xuất Excel.'),
        ]),
        ('XUẤT EXCEL', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_xuatexcel}. Trình duyệt tải ngay file bao-cao-phan-cong-phong-phu-trach-thuong-hieu-hang-san-xuat.xlsx gồm mọi thương hiệu, hãng theo bộ lọc (đủ 6 cột).'),
            ('img', '14_export_file', 'Nội dung file Excel tải về'),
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
        L.check_docx(OUT)
