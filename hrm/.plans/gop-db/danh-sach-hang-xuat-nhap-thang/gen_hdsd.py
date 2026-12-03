# -*- coding: utf-8 -*-
"""HDSD bản GỌN — Báo cáo tồn hàng nhập xuất thẳng theo nhân viên (menu Thông báo: "Hàng xuất nhập thẳng"), form chuẩn, 03/12/2026.

Chạy: python gen_hdsd.py  → HDSD_Hang xuat nhap thang.docx (PDF + ảnh soát ghi vào thư mục tạm)
Phần chung: ../phieu-theo-form-quoc-gia/hdsd_phieu_lib.py. Sơ đồ tổng quan dùng lại ảnh gen_srs.py sinh ra (chạy gen_srs.py trước).
Khuôn: ../tong-hop-xuat-nhap-ton/gen_hdsd.py (09/11).
Ảnh + icon: hxnt_shots (dev-hrm 03/12/2026, DNS Admin, _capture/capture.js chặn mọi yêu cầu ghi — 0). 6 icon ô lọc (o_thuonghieu …
o_nhanvien) cắt từ ảnh 02_filter.png.
"""
import os
import sys
import tempfile

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phieu-theo-form-quoc-gia'))
from hdsd_phieu_lib import PhieuHdsd, finalize_word, toc_lines, render_check  # noqa: E402

TEN = 'Báo cáo tồn hàng nhập xuất thẳng theo nhân viên'
SHOTS = os.path.join(HERE, 'hxnt_shots')
OUT = os.path.join(HERE, 'HDSD_Hang xuat nhap thang.docx')
CHECK_DIR = os.path.join(tempfile.gettempdir(), 'hdsd_hxnt')   # PDF + ảnh soát, không để trong repo

THUAT_NGU = [
    ['Hàng nhập thẳng', 'Hàng mua về giao thẳng tay nhân viên, không nhập kho.'],
    ['SL tồn', 'Số lượng nhân viên còn đang giữ, theo đơn vị tính cơ sở; chỉ hiện khi lớn hơn 0.'],
    ['Xuất thẳng', 'Phiếu xuất hàng xuất thẳng trừ tồn của người lập Yêu cầu xuất hàng.'],
    ['Cấp bung', 'Bảng hiện sẵn tới: Chỉ phòng ban / Đến nhân viên / Đến hàng hóa.'],
    ['Popup chi tiết', 'Cửa sổ mở khi bấm 1 con số, liệt kê các dòng đứng sau con số đó.'],
]
PHIEN_BAN = [['1.0', '03/12/2026', 'Tạo mới tài liệu theo form chuẩn']]
QUYEN = [
    ['Mọi chức năng (xem, lọc, cài đặt bộ lọc, cấp bung, popup chi tiết, tùy chỉnh cột, in, xuất Excel)',
     'Mọi người dùng đăng nhập; không có quyền thì chỉ thấy hàng của chính mình.'],
    ['Xem mọi hàng (ô Công ty)', 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên — mức Tổng công ty.'],
    ['Xem hàng của công ty mình', 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên — mức Công ty.'],
    ['Xem hàng của phòng mình / phòng mình quản lý', 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên — mức Phòng ban.'],
    ['Xem hàng của bộ phận mình', 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên — mức Bộ phận.'],
]


def build():
    d = PhieuHdsd(TEN, SHOTS)
    d.tong_quan(THUAT_NGU, PHIEN_BAN, QUYEN, os.path.join(SHOTS, 'uml', 'overview.png'))

    d.phan('TRUY CẬP VÀ XEM BÁO CÁO')
    d.step(['Bước 1: Từ phân hệ Tài chính ', '@menu_phanhe_tc', ', chọn ', '@menu_hub_tc', ', tại menu ', '@menu_nhom_tc',
            ', chọn ', '@menu_muc_tc'])
    d.sub(['Hoặc từ phân hệ Thông báo ', '@menu_phanhe_tb', ', tại menu ', '@menu_nhom_tb', ', chọn ', '@menu_muc_tb',
           ' (cùng một màn)'])
    d.img('01_list', 'Màn hình Báo cáo tồn hàng nhập xuất thẳng theo nhân viên')
    d.step(['Bước 2: Rê chuột vào ', '@ic_info', ' cạnh tên màn để đọc giải thích ý nghĩa báo cáo'])
    d.step(['Bước 3: Xem khối thống kê: số phòng ban có tồn, số nhân viên đang giữ hàng, số mặt hàng còn tồn, số nhân viên của '
            'từng phòng. Bấm ', '@btn_thugon', ' để thu gọn / mở khối'])
    d.step(['Bước 4: Xem bảng: dòng TỔNG CỘNG, rồi từng phòng ban ▸ nhân viên ▸ mặt hàng với cột SL tồn ', '@so_tong'])
    d.step(['Bước 5: Chọn số dòng ở ', '@o_sodong', ' hoặc bấm số trang ở ', '@o_phantrang', ' (mỗi trang tính theo phòng ban)'])

    d.phan('TÌM KIẾM VÀ LỌC')
    d.step('Bước 1: Truy cập vào màn hình Báo cáo tồn hàng nhập xuất thẳng theo nhân viên (PHẦN 1).')
    d.step(['Bước 2: Gõ mã hoặc tên hàng vào ', '@o_timnhanh'])
    d.step(['Bước 3: Nhấn Enter hoặc bấm ', '@btn_timkiem'])
    d.img('02c_search', 'Kết quả tìm “ENEO-800”')
    d.step(['Bước 4: Bấm ', '@btn_timkiemnangcao', ' để mở thêm các ô lọc'])
    d.step(['Bước 5: Chọn giá trị ở ', '@o_thuonghieu', ' để lọc theo Thương hiệu (báo cáo tải lại ngay)'])
    for lb, ic in [('Hãng sản xuất', 'o_hangsx'), ('Công ty', 'o_congty'), ('Phòng ban', 'o_phongban'), ('Bộ phận', 'o_bophan'),
                   ('Nhân viên', 'o_nhanvien')]:
        d.sub(['Hoặc chọn giá trị ở ', '@' + ic, ' để lọc theo %s' % lb])
    d.img('02_filter', 'Khối Bộ lọc danh sách mở đủ các ô lọc')
    d.step('Bước 6: Ô Công ty chỉ hiện với người xem mọi công ty; Phòng ban, Bộ phận, Nhân viên hiện theo mức quyền.')
    d.step(['Bước 7: Bấm ', '@btn_xoaloc', ' để bỏ toàn bộ điều kiện lọc'])

    d.phan('CÀI ĐẶT BỘ LỌC')
    d.step(['Bước 1: Ở khối Bộ lọc danh sách, bấm ', '@btn_caidatboloc'])
    d.img('10_filtercfg', 'Cửa sổ Cài đặt bộ lọc')
    d.step('Bước 2: Tích để hiện, bỏ tích để ẩn ô lọc; kéo để đổi thứ tự.')
    d.step(['Bước 3: Bấm ', '@btn_luu_cfg', ' để áp dụng'])
    d.sub(['Hoặc bấm ', '@btn_khoiphuc', ' để trả về cấu hình ban đầu'])
    d.sub(['Hoặc bấm ', '@btn_dong_filtercfg', ' nếu muốn bỏ thay đổi.'])

    d.phan('CHỌN CẤP BUNG VÀ BUNG / THU GỌN DÒNG')
    d.step('Bước 1: Truy cập vào màn hình Báo cáo tồn hàng nhập xuất thẳng theo nhân viên (PHẦN 1).')
    d.step(['Bước 2: Bấm ', '@o_capbung', ' ở tiêu đề cột, chọn Chỉ phòng ban / Đến nhân viên / Đến hàng hóa'])
    d.img('03b_level1', 'Cấp “Chỉ phòng ban”')
    d.step(['Bước 3: Bấm ', '@btn_caret', ' ở 1 dòng phòng ban / nhân viên để thu hoặc bung riêng dòng đó'])

    d.phan('XEM DANH SÁCH CHI TIẾT')
    d.step('Bước 1: Truy cập vào màn hình Báo cáo tồn hàng nhập xuất thẳng theo nhân viên (PHẦN 1).')
    d.step(['Bước 2: Bấm con số ở khối thống kê ', '@so_khoi', ' hoặc ở cột SL tồn ', '@so_tong'])
    d.img('05d_drill_items', 'Popup Danh sách hàng đang giữ')
    d.step(['Bước 3: Gõ vào ', '@o_tim_drill', ' để tìm trong popup; bấm tiêu đề cột để sắp xếp'])
    d.step(['Bước 4: Bấm ', '@btn_dong_drill', ' để đóng popup'])

    d.phan('TÙY CHỈNH CỘT')
    d.step(['Bước 1: Ở khối Bộ lọc danh sách, bấm ', '@btn_cauhinhcot'])
    d.img('09_colcfg', 'Cửa sổ Tuỳ chỉnh cột')
    d.step('Bước 2: Tích để hiện, bỏ tích để ẩn cột; kéo ☰ để đổi thứ tự (STT và Phòng ban / Nhân viên / Tên hàng luôn hiện).')
    d.step(['Bước 3: Bấm ', '@btn_luu_col', ' để áp dụng'])
    d.sub(['Hoặc bấm ', '@btn_dong_col', ' nếu muốn bỏ thay đổi.'])

    d.phan('IN BÁO CÁO')
    d.step('Bước 1: Lọc báo cáo theo đúng dữ liệu cần in (xem PHẦN 2).')
    d.step(['Bước 2: Bấm ', '@btn_inds', '. Hệ thống mở cửa sổ xem trước bản in.'])
    d.img('07_print_preview', 'Xem trước bản in báo cáo')
    d.step(['Bước 3: Bấm ', '@btn_in_preview', ' để in'])
    d.sub(['Hoặc bấm ', '@btn_dong_preview', ' để đóng bản xem trước'])
    d.step(['Bước 4: Để in danh sách của 1 popup chi tiết, bấm ', '@btn_in_drill', ' ở chân popup'])
    d.img('06a_drill_printopts', 'Cửa sổ Chọn cột in')
    d.step(['Bước 5: Tích các cột cần in, bấm ', '@btn_in_printopts', ' rồi bấm ', '@btn_in_preview', ' ở bản xem trước'])
    d.sub(['Hoặc bấm ', '@btn_huy_printopts', ' để không in'])

    d.phan('XUẤT EXCEL')
    d.step('Bước 1: Lọc báo cáo theo đúng dữ liệu cần lấy (xem PHẦN 2).')
    d.step(['Bước 2: Bấm ', '@btn_xuatexcel', '. Hệ thống mở cửa sổ “Chọn trường xuất Excel”.'])
    d.img('08_export', 'Cửa sổ Chọn trường xuất Excel')
    d.step('Bước 3: Tích các trường cần xuất, kéo để đổi thứ tự cột trong file.')
    d.step(['Bước 4: Bấm ', '@btn_xuat_popup', '. Hệ thống tải file bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.xlsx.'])
    d.sub(['Hoặc bấm ', '@btn_huy_export', ' để không xuất'])
    d.step(['Bước 5: Để xuất danh sách của 1 popup chi tiết, bấm ', '@btn_excel_drill',
            ' ở chân popup. Hệ thống tải file chi_tiet_hang_nhap_xuat_thang.xlsx.'])
    return d.save(OUT)


if __name__ == '__main__':
    out = build()
    os.makedirs(CHECK_DIR, exist_ok=True)
    pdf = os.path.join(CHECK_DIR, 'HDSD.pdf')
    size = finalize_word(out, pdf)
    print('docx', out, size)
    for line in toc_lines(out):
        print('  ', line)
    n, warn, sheets = render_check(pdf, os.path.join(CHECK_DIR, 'render'))
    print('pages', n)
    for w_ in warn:
        print('WARN', w_)
    for s in sheets:
        print(s)
