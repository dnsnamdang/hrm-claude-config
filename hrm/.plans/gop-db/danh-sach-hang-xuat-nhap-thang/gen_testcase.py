# -*- coding: utf-8 -*-
"""Testcase màn "Báo cáo tồn hàng nhập xuất thẳng theo nhân viên" (/finance/import-direct-stocks; menu Thông báo gọi là "Hàng xuất
nhập thẳng") — skill testcase-documenter, KHUÔN CHUẨN (tc_chuan.build_chuan, loai='bao_cao').

Chạy: python gen_testcase.py -> testcase.xlsx (sau đó chạy check_tc ... bao_cao, phải 0 lỗi).
Nhóm: I Hiển thị · II Tìm kiếm & lọc (gồm "Cài đặt bộ lọc:") · III Số liệu báo cáo (đối soát) · IV Xem chi tiết (popup 4 loại) ·
V Tùy chỉnh cột · VI Xuất danh sách Excel · VII In báo cáo · VIII Ràng buộc · IX Phân quyền.
Mỗi case ghi stt checklist nó phủ (tham số ck) — gen_checklist.py đọc CK.
Khuôn: ../tong-hop-xuat-nhap-ton/gen_testcase.py (09/11).
Số liệu mẫu dev-hrm 03/12/2026 (DNS Admin — mức Tổng công ty, _capture/doisoat.js, chỉ đọc): xem docstring gen_srs.py.
"""
import os
import sys
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402

OUT = os.path.join(HERE, 'testcase.xlsx')
TEN = 'Báo cáo tồn hàng nhập xuất thẳng theo nhân viên'
MENU = ('Vào phân hệ Tài chính > nhóm "Hàng hoá - Dịch vụ - Vận chuyển" > menu "Báo cáo hàng tồn kho" > bấm "Báo cáo tồn hàng nhập '
        'xuất thẳng".')
MENU2 = 'Vào phân hệ Thông báo > menu "Thông báo" > bấm "Hàng xuất nhập thẳng".'
PERM = 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên'
EMPTY = 'Không có dữ liệu phù hợp'
EMPTY_POP = 'Không có dòng nào khớp bộ lọc.'
FILE = 'bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.xlsx'
FILE2 = 'chi_tiet_hang_nhap_xuat_thang.xlsx'
PRE = ('Tài khoản DNS Admin có quyền "%s" mức Tổng công ty; hôm nay 03/12/2026.\n'
       'Dữ liệu: 11 phòng ban có tồn, 16 nhân viên đang giữ hàng, 48 mặt hàng còn tồn, tổng SL tồn 1,013.' % PERM)
PRE_P = PRE + ('\nPHÒNG THIẾT BỊ Ô TÔ 1 có 3 nhân viên: Nguyễn Thành Tuấn giữ 2 Cái "Đồng hồ hiển thị thời gian thực 6 số" (CH-DHDL), '
               'Phạm Minh Hiếu giữ 1 Cái (CH-3005A:05), Đặng Đình Sứng giữ 2 Bộ (ETGN-EG-EQ3204:02).')
ACC_C = 'Tài khoản C: có quyền "%s" mức Công ty, đang làm việc ở công ty TPE.' % PERM
ACC_PB = 'Tài khoản P: có quyền "%s" mức Phòng ban, thuộc PHÒNG DỰ ÁN TRỌNG ĐIỂM (không quản lý phòng khác).' % PERM
ACC_BP = 'Tài khoản B: có quyền "%s" mức Bộ phận.' % PERM
ACC_N = 'Tài khoản Hồ Thị Hà Nhi (Bộ phận mua hàng ngoài_SG): không có quyền "%s", đang giữ 2 mặt hàng nhập thẳng, SL 41.' % PERM
OPEN = [MENU]

CK = defaultdict(list)


def T(no, func, prio, pre, steps, td, exp):
    if isinstance(pre, (list, tuple)):
        pre = '\n'.join(pre)
    if isinstance(td, (list, tuple)):
        td = '\n'.join(td)
    st = '\n'.join('%d. %s' % (i + 1, s) for i, s in enumerate(steps))
    ex = '\n'.join(x if x.startswith('- ') else '- ' + x for x in exp)
    return ('%03d' % no, func, prio, pre, st, td, ex)


class Sec(list):
    def __init__(self, idx):
        super().__init__()
        self.idx = idx

    def add(self, func, prio, pre, steps, td, exp, ck=()):
        self.append(T(len(self) + 1, func, prio, pre, steps, td, exp))
        tid = 'TC_%02d.%s' % (self.idx, self[-1][0])
        for s in (ck if isinstance(ck, (list, tuple)) else [ck]):
            CK[s].append(tid)


DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng',
     'Xem hàng NHẬP THẲNG (hàng về thẳng tay nhân viên, không qua kho) mà từng nhân viên còn đang giữ tại thời điểm xem, gom theo Phòng ban '
     '> Nhân viên > Hàng. Màn chỉ đọc: không thêm / sửa / xóa; có khối thống kê, popup danh sách chi tiết, Tùy chỉnh cột, In, Xuất Excel. '
     'Mở được từ 2 menu: Tài chính và Thông báo.'),
    ('2. Đối tượng được tính / hiển thị',
     '- Dòng tồn hàng nhập thẳng (hàng × nhân viên × công ty × bộ phận) còn số lượng > 0.\n'
     '- Tăng do phiếu nhập hàng nhập thẳng, phiếu chuyển hàng nhập thẳng (bên nhận); giảm do phiếu chuyển (bên chuyển) và phiếu xuất '
     'hàng xuất thẳng (trừ người lập Yêu cầu xuất hàng).'),
    ('3. Đối tượng bị ẩn / không tính',
     '- Dòng đã hết tồn (= 0) hoặc âm.\n- Hàng nằm trong kho (không phải nhập thẳng).\n- Hàng ngoài phạm vi quyền của người xem.'),
    ('4. Bộ lọc thời gian áp dụng cho',
     'Không có bộ lọc thời gian: số liệu là tồn HIỆN TẠI tại giờ "Tồn hàng nhập thẳng tính đến …".'),
    ('5. Cấu trúc dữ liệu / cây phân cấp',
     'Dòng TỔNG CỘNG > Phòng ban (I, II…) > Nhân viên (1, 2…) > Hàng (1.1, 1.2…). Cột: STT, Phòng ban / Nhân viên / Tên hàng, SL tồn, '
     'Model, Mã hàng, Thương hiệu, ĐVT. Phân trang theo PHÒNG BAN (mặc định 20). Ô chọn cấp bung: Chỉ phòng ban / Đến nhân viên / Đến '
     'hàng hóa.'),
    ('6. Quy tắc cộng dồn / deduplicate',
     '- SL tồn dòng nhân viên / phòng ban / TỔNG = cộng thẳng SL các dòng hàng bên dưới (kể cả khác ĐVT).\n'
     '- Khối thống kê đếm phòng ban, nhân viên KHÁC NHAU, mặt hàng KHÁC NHAU.\n'
     '- Phòng ban = phòng ban hiện tại của nhân viên; chưa gán phòng → nhóm "Chưa gán phòng ban" (cuối).'),
    ('7. Phân quyền cấp',
     '- Mức Tổng công ty: mọi hàng, có ô Công ty.\n- Mức Công ty: hàng của công ty đang làm việc.\n'
     '- Mức Phòng ban: nhân viên thuộc phòng mình / phòng mình quản lý.\n- Mức Bộ phận: hàng của bộ phận mình.\n'
     '- Mọi mức thấy thêm hàng của chính mình; không có quyền: chỉ hàng của mình (vẫn vào được màn).'),
    ('8. Cách tính các ô thống kê',
     '- Phòng ban có tồn = số phòng (= "N phòng ban" ở dòng TỔNG = số dòng popup).\n- Nhân viên đang giữ hàng = số nhân viên khác nhau.\n'
     '- Mặt hàng còn tồn = số mặt hàng khác nhau.\n- Theo phòng ban: số nhân viên giữ hàng của từng phòng.\n'
     '- Đối soát dev 03/12/2026: 11 / 16 / 48, SL 1,013 = tổng các phòng = tổng các nhân viên.'),
    ('9. Ghi chú đọc bảng',
     '- Số > 0 gạch chân, bấm mở popup; số 0 mờ, không bấm được.\n- ⓘ cạnh tên màn, dòng "tính đến", khối thống kê, dòng TỔNG, cột SL '
     'tồn giải thích cách tính.\n- Bộ lọc ghi tạm 10 phút trên trình duyệt.'),
]

# ============================================================== I. HIỂN THỊ TRANG & TRUY CẬP
S1 = Sec(1)
S1.add('Mở màn từ menu Tài chính', 'P0', PRE, OPEN, '—',
       ['Mở màn, tiêu đề thanh trên cùng "%s".' % TEN, 'Hiện dòng "Tồn hàng nhập thẳng tính đến 03/12/2026 hh:mm", khối thống kê và bảng.'],
       [1, 2])
S1.add('Mở màn từ menu Thông báo', 'P0', PRE, [MENU2], '—',
       ['Mở đúng cùng màn, cùng tiêu đề, cùng số liệu như mở từ menu Tài chính (11 phòng ban · 16 nhân viên · 1,013).'], 1)
S1.add('Các nút chức năng', 'P1', PRE, OPEN, '—',
       ['Đầu khối lọc có: Cấu hình cột hiển thị, In danh sách, Xuất Excel, Cài đặt bộ lọc, Tìm kiếm nâng cao; ô tìm nhanh, Tìm kiếm, Xóa lọc.',
        'Không có nút Thêm mới, Sửa, Xóa, Import.'], 3)
S1.add('Các cột mặc định', 'P0', PRE, OPEN, '—',
       ['Bảng có 7 cột theo thứ tự: STT, Phòng ban / Nhân viên / Tên hàng, SL tồn, Model, Mã hàng, Thương hiệu, ĐVT.',
        'Không có cột ẩn sẵn.'], [4, 5])
S1.add('Khối thống kê', 'P0', PRE, OPEN, '—',
       ['Khối TỒN HÀNG NHẬP THẲNG: Phòng ban có tồn 11 phòng ban, Nhân viên đang giữ hàng 16 nhân viên, Mặt hàng còn tồn 48 mặt hàng.',
        'Khối THEO PHÒNG BAN có 11 ô, vd PHÒNG THIẾT BỊ Ô TÔ 1 "3 nhân viên".'], 6)
S1.add('Dòng TỔNG CỘNG', 'P0', PRE, OPEN, '—',
       ['Dòng nền cam ngay dưới tiêu đề: STT "TỔNG", "TỔNG CỘNG · 11 phòng ban · 16 nhân viên", SL tồn 1,013.'], 6)
S1.add('Cây Phòng ban > Nhân viên > Hàng', 'P0', PRE_P, OPEN, '—',
       ['Dòng I PHÒNG THIẾT BỊ Ô TÔ 1 "3 nhân viên" SL 5.', 'Dòng 1 Nguyễn Thành Tuấn "1 mặt hàng" SL 2; dòng 1.1 "Đồng hồ hiển thị thời gian '
        'thực 6 số" SL 2, Model DHDL, Mã CH-DHDL, Thương hiệu KOURITSU, ĐVT Cái.', 'Mặc định bung tới cấp Hàng hóa.'], [6, 7])
S1.add('Icon ⓘ cạnh tên màn', 'P1', PRE, OPEN + ['Rê chuột vào ⓘ cạnh tên màn trên thanh trên cùng.'], '—',
       ['Hiện giải thích: hàng nhập thẳng nhân viên còn đang giữ, gom Phòng ban → Nhân viên → Hàng, phiếu xuất thẳng trừ tồn của người lập '
        'Phiếu yêu cầu xuất hàng, chỉ hiện hàng còn tồn > 0.'], 2)
S1.add('Icon ⓘ khối thống kê, dòng TỔNG, cột SL tồn', 'P2', PRE, OPEN + ['Rê chuột lần lượt vào ⓘ ở dòng "tính đến", khối TỒN HÀNG NHẬP '
                                                                          'THẲNG, THEO PHÒNG BAN, dòng TỔNG CỘNG, tiêu đề SL tồn.'], '—',
       ['Mỗi ⓘ hiện đúng nội dung giải thích như tài liệu SRS mục 2.1.5.'], 6)
S1.add('Không có dữ liệu', 'P1', ACC_N.replace('đang giữ 2 mặt hàng nhập thẳng, SL 41', 'không giữ hàng nhập thẳng nào'),
       ['Đăng nhập tài khoản trên.', MENU], '—',
       ['Khối thống kê 0 phòng ban / 0 nhân viên / 0 mặt hàng.', 'Dòng TỔNG "0 phòng ban · 0 nhân viên" SL 0; bảng "%s".' % EMPTY], 8)
S1.add('Không có dữ liệu phù hợp bộ lọc', 'P1', PRE, OPEN + ['Gõ "khong-co-ma-nay-xyz" vào ô tìm nhanh, nhấn Enter.'], 'khong-co-ma-nay-xyz',
       ['Khối thống kê 0; dòng TỔNG SL 0; bảng "%s"; ẩn khối Theo phòng ban.' % EMPTY], [9, 40])
S1.add('Số dòng mặc định / trang', 'P1', PRE, OPEN, '—',
       ['Ô Số dòng/trang = 20; dòng "Hiển thị 1–11 / 11 phòng ban"; 1 trang.'], [10, 16])
S1.add('Đổi số dòng / trang', 'P0', PRE, OPEN + ['Chọn Số dòng/trang = 10.'], '10',
       ['Trang 1 có 10 phòng ban (I–X), dòng "Hiển thị 1–10 / 11 phòng ban"; có trang 2.', 'Về trang 1.'], [11, 18])
S1.add('Sang trang 2', 'P0', PRE, OPEN + ['Chọn Số dòng/trang = 10.', 'Bấm trang 2.'], '—',
       ['Trang 2 có 1 phòng ban XI Bộ phận mua hàng ngoài_SG (STT tiếp tục là XI) SL 41, đủ nhân viên và hàng của phòng.',
        'Dòng TỔNG và khối thống kê giữ nguyên 1,013.'], [12, 15])
S1.add('Nút trang đầu / cuối', 'P2', PRE, OPEN + ['Chọn Số dòng/trang = 10.', 'Bấm », rồi bấm «.'], '—',
       ['» về trang 2, « về trang 1; ở trang 1 nút « ‹ mờ, ở trang cuối › » mờ.'], [13, 14])
S1.add('Không cắt phòng ban sang 2 trang', 'P0', PRE, OPEN + ['Chọn Số dòng/trang = 10.', 'Xem phòng X ở cuối trang 1.'], '—',
       ['Phòng ban cuối trang 1 hiện đủ mọi nhân viên và hàng; trang 2 bắt đầu bằng phòng ban mới.'], 15)
S1.add('Đổi bộ lọc về trang 1', 'P1', PRE, OPEN + ['Chọn Số dòng/trang = 10, sang trang 2.', 'Chọn Thương hiệu = KOURITSU.'], '—',
       ['Báo cáo về trang 1 theo bộ lọc mới.'], 17)
S1.add('Thứ tự mặc định', 'P1', PRE, OPEN, '—',
       ['Phòng ban theo thứ tự tạo phòng (PHÒNG THIẾT BỊ Ô TÔ 1, PHÒNG THIẾT BỊ Ô TÔ 3, PHÒNG XUẤT NHẬP KHẨU…); nhân viên, hàng theo tên.'],
       19)
S1.add('Sắp xếp bảng chính', 'P2', PRE, OPEN + ['Bấm vào tiêu đề các cột của bảng chính.'], '—',
       ['Bảng chính không sắp xếp theo cột (sắp xếp có ở popup chi tiết — nhóm IV).'], [20, 21, 22, 23, 24])
S1.add('Thu gọn khối thống kê', 'P2', PRE, OPEN + ['Bấm Thu gọn.', 'Bấm Mở rộng.'], '—',
       ['Thu gọn: ẩn các ô thống kê, còn dòng "tính đến"; Mở rộng: hiện lại; số liệu không đổi.'], 3)
S1.add('Lưu trạng thái khi chuyển màn rồi quay lại', 'P1', PRE, OPEN + ['Chọn Thương hiệu = KOURITSU.', 'Sang màn khác, trong 10 phút quay '
                                                                         'lại màn này.'], '—',
       ['Ô Thương hiệu vẫn KOURITSU, báo cáo theo bộ lọc đó.'], 45)
S1.add('Lưu trạng thái khi F5 / tab mới', 'P1', PRE, OPEN + ['Gõ ENEO-800, Enter.', 'Nhấn F5; mở thêm 1 tab mới cùng màn.'], '—',
       ['Cả 2 trường hợp vẫn giữ ô tìm ENEO-800 và kết quả 1 phòng ban SL 800 (trong 10 phút).'], [46, 47])
S1.add('Tài khoản khác cùng trình duyệt', 'P2', PRE, OPEN + ['Lọc ENEO-800, đăng xuất.', 'Đăng nhập tài khoản khác trong 10 phút, mở màn.'],
       '—', ['Bộ lọc ghi tạm theo trình duyệt nên có thể còn ENEO-800; số liệu vẫn theo phạm vi quyền của tài khoản mới.'], 48)

# ============================================================== II. TÌM KIẾM & LỌC DANH SÁCH
S2 = Sec(2)
S2.add('Tìm theo mã hàng chính xác', 'P0', PRE, OPEN + ['Gõ "ENEO-800-V5024:01", nhấn Enter.'], 'ENEO-800-V5024:01',
       ['TỔNG "1 phòng ban · 1 nhân viên" SL 800; PHÒNG KD VẬT TƯ THIẾT BỊ BÔI TRƠN > Trần Thị Thu Hương > "Dầu thủy lực Eneos Super '
        'Hyrando 68 (200L)" 800 Lít.'], 26)
S2.add('Tìm một phần mã', 'P0', PRE, OPEN + ['Gõ "ENEO-800", bấm Tìm kiếm.'], 'ENEO-800', ['Ra đúng 1 dòng hàng như case trên.'], [27, 35])
S2.add('Tìm theo tên hàng', 'P0', PRE, OPEN + ['Gõ "Dầu thủy lực", Enter.'], 'Dầu thủy lực',
       ['Ra dòng "Dầu thủy lực Eneos Super Hyrando 68 (200L)".'], 27)
S2.add('Không phân biệt hoa thường', 'P1', PRE, OPEN + ['Gõ "eneo-800", Enter.'], 'eneo-800', ['Kết quả như tìm ENEO-800.'], 28)
S2.add('Gõ không dấu', 'P1', PRE, OPEN + ['Gõ "dau thuy", Enter.'], 'dau thuy', ['Ra "Dầu thủy lực Eneos…" SL 800 (không phân biệt dấu).'], 29)
S2.add('Từ khóa không tồn tại', 'P1', PRE, OPEN + ['Gõ "khong-co-ma-nay-xyz", Enter.'], 'khong-co-ma-nay-xyz',
       ['Khối thống kê 0, bảng "%s".' % EMPTY], 30)
S2.add('Ký tự đặc biệt', 'P2', PRE, OPEN + ['Gõ "%", Enter; gõ "_", Enter; gõ "<b>", Enter.'], '% · _ · <b>',
       ['Không lỗi màn; "%" và "_" khớp như ký tự đại diện (ra mọi hàng); "<b>" không ra dòng nào, không làm vỡ giao diện.'], 31)
S2.add('Khoảng trắng đầu cuối', 'P2', PRE, OPEN + ['Gõ "  ENEO-800  ", Enter.'], '"  ENEO-800  "', ['Bỏ khoảng trắng 2 đầu, kết quả như ENEO-800.'],
       32)
S2.add('Chuỗi dài', 'P2', PRE, OPEN + ['Gõ chuỗi 255 ký tự, Enter.'], '255 ký tự "a"', ['Không lỗi; bảng "%s".' % EMPTY], 33)
S2.add('Xóa từ khóa', 'P1', PRE, OPEN + ['Gõ ENEO-800, Enter.', 'Bấm × trong ô tìm, nhấn Enter.'], '—',
       ['Về đủ 11 phòng ban, SL 1,013.'], 34)
S2.add('Gõ chưa Enter thì chưa lọc', 'P1', PRE, OPEN + ['Gõ "dau thuy", không nhấn Enter.'], 'dau thuy',
       ['Báo cáo chưa đổi (vẫn 11 phòng ban); chỉ đổi khi nhấn Enter hoặc bấm Tìm kiếm.'], 35)
S2.add('Mở khối lọc nâng cao', 'P1', PRE, OPEN + ['Bấm Tìm kiếm nâng cao.'], '—',
       ['Hiện 6 ô: Thương hiệu, Hãng sản xuất, Công ty, Phòng ban, Bộ phận, Nhân viên (đều trống); nút đổi thành "Ẩn tìm kiếm nâng cao".'],
       [36, 44])
S2.add('Lọc Thương hiệu', 'P0', PRE, OPEN + ['Mở khối lọc, chọn Thương hiệu = ENEOS.'], 'ENEOS',
       ['Báo cáo tải lại ngay, chỉ còn hàng thương hiệu ENEOS (1 dòng SL 800).'], 37)
S2.add('Lọc Hãng sản xuất', 'P1', PRE, OPEN + ['Chọn 1 Hãng sản xuất có hàng trong báo cáo.'], '—',
       ['Chỉ còn hàng của hãng đó; tổng SL = cộng các dòng còn lại.'], 37)
S2.add('Lọc Phòng ban', 'P0', PRE, OPEN + ['Chọn Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM.'], 'PHÒNG DỰ ÁN TRỌNG ĐIỂM',
       ['TỔNG "1 phòng ban · 3 nhân viên" SL 117: Nguyễn Thị Thanh Nhàn 16, Đinh Hà Duyên 100, Đinh Phương Nga 1.'], [37, 41])
S2.add('Lọc Nhân viên', 'P0', PRE, OPEN + ['Chọn Nhân viên = Hồ Thị Hà Nhi.'], 'Hồ Thị Hà Nhi',
       ['Chỉ còn Bộ phận mua hàng ngoài_SG > Hồ Thị Hà Nhi "2 mặt hàng" SL 41 (36 Sợi Dây cáp vải + 5 Ma ní).'], 37)
S2.add('Lọc Công ty', 'P1', PRE, OPEN + ['Chọn Công ty = CN HẢI PHÒNG - CÔNG TY CP CÔNG NGHỆ THIẾT BỊ TÂN PHÁT.'], '—',
       ['Chỉ còn hàng ghi nhận cho công ty đó; ô Phòng ban, Bộ phận, Nhân viên chỉ còn mục của công ty đó.'], 37)
S2.add('Lọc Bộ phận', 'P2', PRE, OPEN + ['Chọn 1 Bộ phận có hàng trong báo cáo.'], '—', ['Chỉ còn hàng ghi nhận cho bộ phận đó.'], 37)
S2.add('Lọc kết hợp nhiều ô', 'P0', PRE, OPEN + ['Chọn Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM.', 'Chọn Nhân viên = Đinh Hà Duyên.'], '—',
       ['Chỉ còn Đinh Hà Duyên SL 100 (TPE-JIGBAOVE Jig bảo vệ trục láp).'], 38)
S2.add('Lọc kết hợp tìm kiếm', 'P1', PRE, OPEN + ['Chọn Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM.', 'Gõ "Jig", Enter.'], 'Jig',
       ['Chỉ còn dòng Jig bảo vệ trục láp của Đinh Hà Duyên.'], 39)
S2.add('Đổi Công ty xóa ô con', 'P1', PRE, OPEN + ['Chọn Phòng ban, Nhân viên.', 'Đổi Công ty.'], '—',
       ['Ô Phòng ban, Bộ phận, Nhân viên bị xóa; báo cáo nạp lại theo công ty mới.'], 38)
S2.add('Phân trang sau lọc', 'P2', PRE, OPEN + ['Chọn Số dòng/trang = 10.', 'Chọn Thương hiệu = KOURITSU.'], '—',
       ['Dòng "Hiển thị a–b / N phòng ban" theo kết quả lọc; về trang 1.'], [41, 42])
S2.add('Mục đã khóa trong ô lọc', 'P2', PRE, OPEN + ['Mở ô Thương hiệu, bật công tắc 🔒 trên nhãn ô.'], '—',
       ['Danh sách hiện thêm thương hiệu đã khóa (có 🔒); tắt thì ẩn lại.'], 36)
S2.add('Xóa lọc', 'P0', PRE, OPEN + ['Gõ ENEO-800, chọn Phòng ban.', 'Bấm Xóa lọc.'], '—',
       ['Mọi ô trống, về 11 phòng ban SL 1,013; bộ lọc ghi tạm bị xóa.'], 44)
S2.add('Bỏ chọn 1 ô', 'P2', PRE, OPEN + ['Chọn Thương hiệu = ENEOS.', 'Bấm × trên ô.'], '—', ['Về đủ dữ liệu.'], 44)
S2.add('Cài đặt bộ lọc: mở cửa sổ', 'P1', PRE, OPEN + ['Bấm Cài đặt bộ lọc.'], '—',
       ['Cửa sổ "Cài đặt bộ lọc" có 3 mục: Thương hiệu, Hãng sản xuất, Công ty – Phòng ban; nút Lưu, Khôi phục mặc định, Đóng.'], 36)
S2.add('Cài đặt bộ lọc: ẩn ô và lưu', 'P1', PRE, OPEN + ['Bấm Cài đặt bộ lọc, bỏ tích Hãng sản xuất, bấm Lưu.'], '—',
       ['Báo "Cập nhật thành công"; khối lọc không còn ô Hãng sản xuất; F5 vẫn ẩn.'], 36)
S2.add('Cài đặt bộ lọc: đổi thứ tự', 'P2', PRE, OPEN + ['Kéo Công ty – Phòng ban lên đầu, bấm Lưu.'], '—',
       ['Cụm ô Công ty / Phòng ban / Bộ phận / Nhân viên lên đầu khối lọc.'], 36)
S2.add('Cài đặt bộ lọc: khôi phục mặc định', 'P2', PRE, OPEN + ['Bấm Khôi phục mặc định, bấm Lưu.'], '—',
       ['Đủ 3 mục theo thứ tự gốc.'], 36)
S2.add('Cài đặt bộ lọc: đóng không lưu', 'P2', PRE, OPEN + ['Bỏ tích Thương hiệu, bấm Đóng.'], '—', ['Khối lọc giữ nguyên.'], 36)

# ============================================================== III. SỐ LIỆU BÁO CÁO
S3 = Sec(3)
S3.add('TỔNG = tổng các phòng ban', 'P0', PRE, OPEN + ['Chọn cấp "Chỉ phòng ban", cộng SL tồn 11 dòng phòng ban.'], '—',
       ['5 + 2 + 5 + 800 + 1 + 28 + 117 + 8 + 2 + 4 + 41 = 1,013 = SL dòng TỔNG.'], [6, 283])
S3.add('Phòng ban = tổng nhân viên', 'P0', PRE_P, OPEN, '—',
       ['PHÒNG THIẾT BỊ Ô TÔ 1 = 2 + 1 + 2 = 5.', 'PHÒNG DỰ ÁN TRỌNG ĐIỂM = 16 + 100 + 1 = 117.'], 283)
S3.add('Nhân viên = tổng dòng hàng', 'P0', PRE, OPEN, '—',
       ['Hồ Thị Hà Nhi = 36 + 5 = 41; Nguyễn Thị Thanh Nhàn = 16 dòng × 1 = 16.'], 283)
S3.add('Ô Phòng ban có tồn', 'P0', PRE, OPEN, '—', ['Ô = 11 = "11 phòng ban" ở dòng TỔNG = "Hiển thị 1–11 / 11 phòng ban".'], 6)
S3.add('Ô Nhân viên đang giữ hàng', 'P0', PRE, OPEN, '—', ['Ô = 16 = "16 nhân viên" ở dòng TỔNG = tổng số nhân viên trong 11 ô Theo phòng ban.'], 6)
S3.add('Ô Mặt hàng còn tồn', 'P0', PRE, OPEN, '—', ['Ô = 48 mặt hàng khác nhau.'], 6)
S3.add('Ô Theo phòng ban', 'P0', PRE, OPEN, '—',
       ['Mỗi ô = "N nhân viên" ở dòng phòng ban tương ứng (PHÒNG DỰ ÁN TRỌNG ĐIỂM 3, Phòng KD Khu vực 1 2, còn lại 1).'], 6)
S3.add('Chỉ hiện hàng còn tồn', 'P0', PRE + '\nNhân viên X đã xuất thẳng hết 1 mặt hàng (tồn = 0).', OPEN + ['Lọc Nhân viên = X.'], '—',
       ['Mặt hàng đã hết không hiện; nhân viên không còn hàng nào thì không hiện trong báo cáo.'], 285)
S3.add('Cộng thẳng khác ĐVT', 'P1', PRE, OPEN, '—',
       ['Dòng Vũ Thị Phương Linh 5 Tấm, Trần Thị Thu Hương 800 Lít… đều cộng thẳng vào dòng TỔNG 1,013 (không quy đổi).'], 283)
S3.add('Phòng ban theo phòng hiện tại', 'P1', PRE + '\nNhân viên Y đang giữ hàng, được chuyển sang phòng khác ở hồ sơ nhân sự.',
       OPEN, '—', ['Hàng của Y hiện dưới phòng ban MỚI.'], 281)
S3.add('Nhóm Chưa gán phòng ban', 'P1', PRE + '\nNhân viên Z giữ hàng nhập thẳng nhưng hồ sơ chưa có phòng ban.', OPEN, '—',
       ['Có dòng phòng ban "Chưa gán phòng ban" ở cuối; ô Phòng ban có tồn tính cả nhóm này; vẫn cộng vào TỔNG.'], [6, 285])
S3.add('Đơn vị tính', 'P2', PRE, OPEN, '—', ['Cột ĐVT là đơn vị cơ sở của hàng (Cái, Bộ, Lít, Tấm, Sợi…); SL theo đơn vị đó.'], 7)
S3.add('Giờ tính số liệu', 'P2', PRE, OPEN, '—', ['Dòng "Tồn hàng nhập thẳng tính đến" = giờ mở báo cáo; tải lại thì cập nhật giờ mới.'], 6)
S3.add('Không trùng dòng', 'P1', PRE, OPEN, '—',
       ['Tổng số dòng hàng ở cấp Hàng hóa = 48 = số dòng popup "Danh sách hàng đang giữ"; không có dòng hàng nào lặp trong cùng nhân viên.'],
       286)

# ============================================================== IV. XEM CHI TIẾT DANH SÁCH (POPUP)
S4 = Sec(4)
S4.add('Popup Phòng ban có tồn', 'P0', PRE, OPEN + ['Bấm số 11 ở ô Phòng ban có tồn.'], '—',
       ['Mở popup "Bạn đang xem: Danh sách phòng ban có tồn", "11 dòng · Tổng SL 1,013 · Số liệu tính tại …".',
        'Cột STT, Phòng ban, Số nhân viên, Số mặt hàng, SL tồn; dòng PHÒNG DỰ ÁN TRỌNG ĐIỂM 3 / 18 / 117.'], [186, 187, 188, 190])
S4.add('Popup Nhân viên đang giữ hàng', 'P0', PRE, OPEN + ['Bấm số 16.'], '—',
       ['"Danh sách nhân viên đang giữ hàng" 16 dòng, Tổng SL 1,013; cột Phòng ban, Nhân viên, Số mặt hàng, SL tồn.'], [186, 190])
S4.add('Popup Mặt hàng còn tồn', 'P0', PRE, OPEN + ['Bấm số 48.'], '—',
       ['"Danh sách mặt hàng còn tồn" 48 dòng, Tổng SL 1,013; cột Mã hàng, Tên hàng, Model, Thương hiệu, ĐVT, Số nhân viên, SL tồn.'],
       [186, 190])
S4.add('Popup từ SL dòng TỔNG', 'P0', PRE, OPEN + ['Bấm 1,013 ở dòng TỔNG CỘNG.'], '—',
       ['"Danh sách hàng đang giữ" 48 dòng, Tổng SL 1,013; cột Phòng ban, Nhân viên, Mã hàng, Tên hàng, Model, Thương hiệu, ĐVT, SL tồn.'],
       [186, 189, 190])
S4.add('Popup từ ô Theo phòng ban', 'P0', PRE_P, OPEN + ['Bấm "3" ở ô PHÒNG THIẾT BỊ Ô TÔ 1 (khối Theo phòng ban).'], '—',
       ['"Danh sách nhân viên PHÒNG THIẾT BỊ Ô TÔ 1 đang giữ hàng" 3 dòng · Tổng SL 5; ẩn cột Phòng ban.'], [186, 187, 190])
S4.add('Popup từ SL dòng phòng ban', 'P0', PRE_P, OPEN + ['Bấm 5 ở dòng PHÒNG THIẾT BỊ Ô TÔ 1.'], '—',
       ['"Hàng PHÒNG THIẾT BỊ Ô TÔ 1 đang giữ" 3 dòng · Tổng SL 5; ẩn cột Phòng ban.'], [186, 190])
S4.add('Popup từ SL dòng nhân viên', 'P0', PRE_P, OPEN + ['Bấm 2 ở dòng Nguyễn Thành Tuấn.'], '—',
       ['"Hàng Nguyễn Thành Tuấn đang giữ" 1 dòng · Tổng SL 2; cột Mã hàng, Tên hàng, Model, Thương hiệu, ĐVT, SL tồn.'], [186, 190])
S4.add('Popup từ SL dòng hàng', 'P0', PRE_P, OPEN + ['Bấm 2 ở dòng hàng 1.1 của Nguyễn Thành Tuấn.'], '—',
       ['"CH-DHDL — Nguyễn Thành Tuấn đang giữ" 1 dòng; chỉ còn cột Model, Thương hiệu, ĐVT, SL tồn.'], [186, 190])
S4.add('Popup theo bộ lọc báo cáo', 'P1', PRE, OPEN + ['Lọc Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM.', 'Bấm số ở ô Nhân viên đang giữ hàng.'], '—',
       ['Popup 3 dòng, Tổng SL 117 (đúng bộ lọc đang áp).'], 190)
S4.add('Số 0 không bấm được', 'P2', PRE, OPEN + ['Tìm mã không tồn tại.', 'Bấm vào số 0 ở khối thống kê.'], '—', ['Không mở popup.'], 186)
S4.add('Tìm trong popup', 'P0', PRE, OPEN + ['Mở popup từ dòng TỔNG.', 'Gõ "KOURITSU" vào ô tìm.'], 'KOURITSU',
       ['Lọc ngay, dòng đếm "20 / 48 dòng"; hiện nút Xoá lọc.'], 190)
S4.add('Tìm không có kết quả trong popup', 'P1', PRE, OPEN + ['Mở popup từ dòng TỔNG.', 'Gõ "xyz-khong-co".'], 'xyz-khong-co',
       ['Bảng "%s", dòng đếm "0 / 48 dòng".' % EMPTY_POP], 190)
S4.add('Xoá lọc trong popup', 'P2', PRE, OPEN + ['Tìm "KOURITSU" trong popup.', 'Bấm nút Xoá lọc.'], '—', ['Về 48 / 48 dòng.'], 190)
S4.add('Sắp xếp trong popup', 'P1', PRE, OPEN + ['Mở popup từ dòng TỔNG.', 'Bấm tiêu đề SL tồn 2 lần.'], '—',
       ['Lần 1 tăng dần, lần 2 giảm dần (dòng đầu Dây cáp vải 36 sau khi đã lọc KOURITSU); ô trống luôn cuối.'], [20, 21, 25, 43])
S4.add('Phân trang popup', 'P2', PRE, OPEN + ['Mở popup từ dòng TỔNG.', 'Bấm trang 2.'], '—',
       ['Mặc định 20 dòng / trang (20 / 50 / 100); trang 2 STT 21–40; dòng "Hiển thị 21–40 / 48 dòng".'], 24)
S4.add('Popup chỉ đọc', 'P1', PRE, OPEN + ['Mở popup bất kỳ.'], '—',
       ['Không có ô nhập dữ liệu, không có nút Lưu; chỉ In danh sách, Xuất Excel danh sách, Đóng.'], [191, 192, 193])
S4.add('Đóng popup giữ báo cáo', 'P0', PRE, OPEN + ['Chọn Số dòng/trang 10, sang trang 2, chọn cấp "Đến nhân viên".', 'Mở popup rồi bấm Đóng.'],
       '—', ['Popup đóng; báo cáo vẫn ở trang 2, cấp Đến nhân viên, bộ lọc giữ nguyên.'], [196, 197])
S4.add('Mở lại popup là trạng thái sạch', 'P2', PRE, OPEN + ['Mở popup, tìm KOURITSU, sắp SL tồn, đóng.', 'Mở lại popup.'], '—',
       ['Ô tìm trống, không sắp xếp, trang 1.'], 196)
S4.add('Chọn cấp bung', 'P1', PRE, OPEN + ['Chọn cấp "Chỉ phòng ban".', 'Chọn "Đến nhân viên".', 'Chọn "Đến hàng hóa".'], '—',
       ['Lần lượt chỉ còn 11 dòng phòng ban; thêm dòng nhân viên; thêm dòng hàng. Số liệu, dòng TỔNG không đổi.'], 188)
S4.add('Bung / thu từng dòng', 'P2', PRE_P, OPEN + ['Bấm ▾ ở dòng PHÒNG THIẾT BỊ Ô TÔ 1.', 'Bấm lại.'], '—',
       ['Thu: ẩn 3 nhân viên và hàng của phòng; bấm lại: hiện lại. Các phòng khác giữ nguyên.'], 188)

# ============================================================== V. TÙY CHỈNH CỘT
S5 = Sec(5)
S5.add('Mở cửa sổ Tuỳ chỉnh cột', 'P1', PRE, OPEN + ['Bấm nút Cấu hình cột hiển thị.'], '—',
       ['Cửa sổ "Tuỳ chỉnh cột" liệt kê 7 cột, "Đang chọn 7/7 cột"; STT và Phòng ban / Nhân viên / Tên hàng có 🔒.'], [198, 199, 200])
S5.add('Ẩn cột', 'P0', PRE, OPEN + ['Bỏ tích Model, bấm Lưu.'], '—', ['Bảng không còn cột Model; số liệu không đổi.'], [202, 206, 210])
S5.add('Hiện lại cột', 'P1', PRE + '\nĐã ẩn cột Model.', OPEN + ['Tích Model, bấm Lưu.'], '—', ['Cột Model hiện lại.'], 201)
S5.add('Cột khóa không bỏ được', 'P0', PRE, OPEN + ['Bấm Bỏ chọn hết.'], '—',
       ['STT và Phòng ban / Nhân viên / Tên hàng vẫn tích; "Đang chọn 2/7 cột".'], [203, 205])
S5.add('Đổi thứ tự cột', 'P1', PRE, OPEN + ['Kéo ĐVT lên ngay sau SL tồn, bấm Lưu.'], '—', ['Bảng hiện ĐVT ngay sau SL tồn.'], 204)
S5.add('Đóng không lưu', 'P2', PRE, OPEN + ['Bỏ tích Mã hàng, bấm Đóng.'], '—', ['Bảng giữ nguyên cột Mã hàng.'], 207)
S5.add('Ghi nhớ sau F5', 'P1', PRE + '\nĐã ẩn cột Model và lưu.', OPEN + ['Nhấn F5.'], '—', ['Cột Model vẫn ẩn.'], 208)
S5.add('Cấu hình theo tài khoản', 'P2', PRE + '\nDNS Admin đã ẩn cột Model.', ['Đăng nhập tài khoản khác.', MENU], '—',
       ['Tài khoản khác vẫn thấy đủ 7 cột.'], 209)
S5.add('Không ảnh hưởng bộ lọc', 'P2', PRE, OPEN + ['Lọc ENEO-800.', 'Ẩn cột Thương hiệu, Lưu.'], '—', ['Bộ lọc và kết quả giữ nguyên.'], 211)

# ============================================================== VI. XUẤT DANH SÁCH EXCEL
S6 = Sec(6)
S6.add('Mở cửa sổ chọn trường', 'P1', PRE, OPEN + ['Bấm Xuất Excel.'], '—',
       ['Cửa sổ "Chọn trường xuất Excel": Tên hàng, SL tồn, Model, Mã hàng, Thương hiệu, ĐVT đều tích; "Đang chọn 6/6 trường"; nút Chọn '
        'tất cả, Bỏ chọn hết, Xuất file, Đóng.'], [212, 213, 214])
S6.add('Xuất mặc định', 'P0', PRE, OPEN + ['Bấm Xuất Excel, bấm Xuất file.'], '—',
       ['Tải %s, báo "Xuất Excel thành công."; sheet "Tồn hàng nhập xuất thẳng", letterhead, tiêu đề "BÁO CÁO TỒN HÀNG NHẬP XUẤT THẲNG '
        'THEO NHÂN VIÊN".' % FILE, 'Cột STT + 6 trường; dòng TỔNG CỘNG 1,013, 11 phòng ban (1…11), nhân viên (1.1…), hàng (1.1.1…); cuối file '
        '"Người lập".'], [215, 216, 223, 224, 225, 227])
S6.add('Chọn một số trường', 'P0', PRE, OPEN + ['Bấm Xuất Excel, Bỏ chọn hết, tích Tên hàng và SL tồn, Xuất file.'], '—',
       ['File chỉ có STT, Tên hàng, SL tồn.'], 217)
S6.add('Thứ tự trường', 'P0', PRE, OPEN + ['Kéo Mã hàng lên đầu, Xuất file.'], '—', ['Cột trong file theo đúng thứ tự đã kéo.'], 226)
S6.add('Không chọn trường nào', 'P2', PRE, OPEN + ['Bỏ chọn hết, Xuất file.'], '—', ['File xuất đủ các trường (không chọn = tất cả).'], 218)
S6.add('Xuất theo tìm kiếm', 'P0', PRE, OPEN + ['Tìm ENEO-800.', 'Xuất Excel mặc định.'], '—', ['File chỉ 1 phòng ban, 1 nhân viên, 1 hàng SL 800.'], 219)
S6.add('Xuất theo bộ lọc', 'P1', PRE, OPEN + ['Lọc Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM.', 'Xuất Excel.'], '—', ['File 1 phòng, 3 nhân viên, SL 117.'], 220)
S6.add('Xuất mọi trang', 'P1', PRE, OPEN + ['Số dòng/trang 10, đang ở trang 1.', 'Xuất Excel.'], '—', ['File đủ 11 phòng ban (không chỉ trang đang xem).'], 221)
S6.add('Xuất khi rỗng', 'P2', PRE, OPEN + ['Tìm mã không tồn tại.', 'Xuất Excel.'], '—', ['File có tiêu đề, dòng tiêu đề cột, TỔNG CỘNG 0.'], 222)
S6.add('Dữ liệu trong file khớp màn', 'P0', PRE, OPEN + ['Xuất Excel, so với màn.'], '—',
       ['Tên, SL, Model, Mã, Thương hiệu, ĐVT khớp từng dòng; SL dạng số có dấu phân cách hàng nghìn; tiếng Việt hiển thị đúng.'],
       [228, 229, 230])
S6.add('Xuất Excel danh sách popup', 'P0', PRE, OPEN + ['Mở popup từ dòng TỔNG, tìm "KOURITSU".', 'Bấm Xuất Excel danh sách.'], '—',
       ['Tải %s gồm 20 dòng khớp ô tìm.' % FILE2], [219, 223, 227])
S6.add('Đóng cửa sổ không xuất', 'P2', PRE, OPEN + ['Bấm Xuất Excel, bấm Đóng.'], '—', ['Không tải file.'], 212)

# ============================================================== VII. IN BÁO CÁO
S7 = Sec(7)
S7.add('In báo cáo', 'P0', PRE, OPEN + ['Bấm In danh sách.'], '—',
       ['Mở "Xem trước báo cáo tồn hàng nhập xuất thẳng theo nhân viên": letterhead công ty, tiêu đề, "Tính đến: …", 7 cột STT, Tên hàng, SL '
        'tồn, Model, Mã hàng, Thương hiệu, ĐVT; TỔNG CỘNG 1,013; phòng 1, nhân viên 1.1, hàng 1.1.1.'], [3, 6])
S7.add('In theo bộ lọc, đủ trang', 'P0', PRE, OPEN + ['Số dòng/trang 10; lọc Thương hiệu = KOURITSU.', 'Bấm In danh sách.'], '—',
       ['Bản in đủ mọi phòng ban có hàng KOURITSU (không chỉ trang 1).'], 220)
S7.add('Bấm In ở xem trước', 'P1', PRE, OPEN + ['Bấm In danh sách, bấm In.'], '—', ['Mở hộp thoại in của trình duyệt.'], 3)
S7.add('In khi rỗng', 'P2', PRE, OPEN + ['Tìm mã không tồn tại, bấm In danh sách.'], '—', ['Bản in ghi "Không có dữ liệu" hoặc báo "Không có dữ liệu để in".'],
       222)
S7.add('In danh sách popup', 'P0', PRE, OPEN + ['Mở popup từ dòng TỔNG.', 'Bấm In danh sách, giữ đủ cột, bấm In.'], '—',
       ['Cửa sổ "In danh sách / Chọn cột in" có 8 cột tích sẵn; xem trước "DANH SÁCH HÀNG ĐANG GIỮ", "Tính đến: …", 48 dòng.'], [6, 188])
S7.add('In popup bỏ hết cột', 'P1', PRE, OPEN + ['Mở popup, bấm In danh sách, bỏ Chọn tất cả, bấm In.'], '—',
       ['Báo "Vui lòng chọn ít nhất 1 cột để in", không in.'], 218)
S7.add('In popup theo ô tìm và sắp xếp', 'P1', PRE, OPEN + ['Mở popup, tìm KOURITSU, sắp SL tồn giảm dần.', 'In danh sách.'], '—',
       ['Bản in 20 dòng, đúng thứ tự đang xem (dòng đầu Dây cáp vải 36).'], 219)
S7.add('Hủy in', 'P2', PRE, OPEN + ['Mở popup, bấm In danh sách, bấm Hủy.'], '—', ['Đóng cửa sổ, không in.'], 196)

# ============================================================== VIII. RÀNG BUỘC
S8 = Sec(8)
S8.add('Nhập hàng nhập thẳng làm tăng tồn', 'P0', PRE + '\nLập và hoàn tất phiếu nhập hàng nhập thẳng 3 Cái hàng H giao cho nhân viên NV.',
       OPEN + ['Lọc Nhân viên = NV.'], '—', ['NV có thêm dòng hàng H SL 3 (hoặc tăng 3); TỔNG tăng 3.'], [274, 281])
S8.add('Chuyển hàng nhập thẳng', 'P0', PRE + '\nPhiếu chuyển hàng nhập thẳng 2 Cái hàng H từ NV sang NV2 được duyệt.', OPEN, '—',
       ['NV giảm 2, NV2 tăng 2; TỔNG không đổi.'], [274, 281])
S8.add('Xuất thẳng trừ người lập yêu cầu', 'P0',
       PRE + '\nNV lập Yêu cầu xuất hàng xuất thẳng hàng H; kế toán KT lập và hoàn tất phiếu xuất hàng từ yêu cầu đó.', OPEN, '—',
       ['Tồn hàng H của NV (người lập yêu cầu) giảm; tồn của KT không đổi.'], [274, 281])
S8.add('Xuất hết thì mất dòng', 'P1', PRE + '\nNV xuất thẳng hết hàng H.', OPEN, '—', ['Dòng hàng H của NV biến mất; ô Mặt hàng còn tồn giảm nếu không ai còn giữ H.'],
       [280, 281])
S8.add('Đổi tên hàng / thương hiệu', 'P1', PRE + '\nĐổi tên hàng CH-DHDL ở danh mục hàng hóa.', OPEN, '—', ['Báo cáo hiện tên mới.'], [278, 279])
S8.add('Thương hiệu bị khóa', 'P2', PRE + '\nKhóa thương hiệu KOURITSU ở danh mục.', OPEN + ['Mở ô Thương hiệu.'], '—',
       ['Mặc định không thấy KOURITSU; bật công tắc 🔒 thì thấy (có 🔒) và lọc được; cột Thương hiệu vẫn ghi KOURITSU.'], [276, 282, 284])
S8.add('Không làm thay đổi dữ liệu', 'P0', PRE, OPEN + ['Mở popup, in, xuất Excel nhiều lần.'], '—',
       ['Số liệu báo cáo không đổi; màn không tạo / sửa phiếu nào.'], [270, 272, 285])
S8.add('Tồn hàng nhập thẳng ở Yêu cầu xuất hàng', 'P1', PRE_P, ['Đăng nhập Nguyễn Thành Tuấn, lập Yêu cầu xuất hàng xuất thẳng CH-DHDL.'], '—',
       ['Số hàng nhập thẳng có thể xuất của Nguyễn Thành Tuấn = 2 (khớp báo cáo).'], 274)
S8.add('Đổi phòng ban nhân viên', 'P1', PRE + '\nChuyển Hồ Thị Hà Nhi sang phòng ban khác ở hồ sơ nhân sự.', OPEN, '—',
       ['Hàng của Hồ Thị Hà Nhi hiện dưới phòng mới; khối Theo phòng ban cập nhật.'], [278, 283])
S8.add('Nhân viên nghỉ việc còn giữ hàng', 'P2', PRE + '\nNhân viên còn giữ hàng chuyển trạng thái nghỉ việc.', OPEN, '—',
       ['Hàng vẫn hiện dưới nhân viên đó cho tới khi được chuyển / xuất.'], 284)

# ============================================================== IX. PHÂN QUYỀN
S9 = Sec(9)
S9.add('Mức Tổng công ty', 'P0', PRE, OPEN + ['Mở Tìm kiếm nâng cao.'], '—',
       ['Thấy mọi hàng (11 phòng ban · 1,013); có đủ ô Công ty, Phòng ban, Bộ phận, Nhân viên.'], [287, 299])
S9.add('Mức Công ty', 'P0', ACC_C, ['Đăng nhập C.', MENU, 'Mở Tìm kiếm nâng cao.'], '—',
       ['Chỉ hàng ghi nhận cho công ty TPE + hàng của chính C; không có ô Công ty; có Phòng ban, Bộ phận, Nhân viên.'], [287, 299])
S9.add('Mức Phòng ban', 'P0', ACC_PB, ['Đăng nhập P.', MENU], '—',
       ['Chỉ nhân viên thuộc PHÒNG DỰ ÁN TRỌNG ĐIỂM (3 nhân viên, SL 117) + hàng của chính P; có ô Phòng ban, Bộ phận, Nhân viên.'],
       [287, 299])
S9.add('Mức Bộ phận', 'P0', ACC_BP, ['Đăng nhập B.', MENU], '—',
       ['Chỉ hàng ghi nhận cho bộ phận của B + hàng của chính B; chỉ có ô Bộ phận, Nhân viên.'], [287, 299])
S9.add('Không có quyền', 'P0', ACC_N, ['Đăng nhập Hồ Thị Hà Nhi.', MENU], '—',
       ['Vào được màn, không báo lỗi quyền.', 'Chỉ thấy hàng của chính mình: 1 phòng ban · 1 nhân viên · 2 mặt hàng · SL 41.',
        'Khối lọc chỉ có ô tìm nhanh, Thương hiệu, Hãng sản xuất.'], [287, 295, 299])
S9.add('Không có quyền mở từ menu Thông báo', 'P1', ACC_N, ['Đăng nhập Hồ Thị Hà Nhi.', MENU2], '—', ['Như case trên.'], 287)
S9.add('Mở thẳng đường dẫn', 'P0', ACC_N, ['Đăng nhập Hồ Thị Hà Nhi.', 'Dán đường dẫn màn vào thanh địa chỉ.'], '—',
       ['Chỉ thấy hàng của mình, không lộ hàng người khác.'], 296)
S9.add('Gửi điều kiện ngoài phạm vi', 'P0', ACC_C, ['Đăng nhập C.', 'Sửa bộ lọc ghi tạm của trình duyệt cho Công ty = công ty khác, F5.'],
       '—', ['Điều kiện Công ty bị bỏ qua; vẫn chỉ hàng công ty TPE.'], [297, 299])
S9.add('Popup, In, Excel theo phạm vi', 'P0', ACC_N, ['Đăng nhập Hồ Thị Hà Nhi.', MENU, 'Mở popup từ dòng TỔNG, In, Xuất Excel.'], '—',
       ['Popup 2 dòng SL 41; bản in và file chỉ có hàng của Hồ Thị Hà Nhi.'], [288, 293])
S9.add('Không có thao tác ghi', 'P1', PRE, OPEN, '—', ['Không có nút Thêm mới, Sửa, Xóa, Khóa, Import, Lịch sử ở mọi mức quyền.'],
       [289, 290, 291, 292, 294])
S9.add('Đổi quyền giữa thao tác', 'P1', [ACC_C, 'Quản trị đổi C sang mức Tổng công ty khi C đang mở màn.'], ['C bấm Tìm kiếm.'], '—',
       ['Lần tải kế tiếp theo mức mới (thấy mọi hàng); ô Công ty hiện sau khi tải lại màn.'], 298)
S9.add('Nhiều mức lấy mức cao nhất', 'P1', 'Tài khoản M có cả mức Bộ phận và mức Công ty.', ['Đăng nhập M.', MENU], '—',
       ['Phạm vi theo mức Công ty.'], 299)
S9.add('Super admin không đặc cách', 'P2', 'Tài khoản Super admin không được gán quyền "%s".' % PERM, ['Đăng nhập.', MENU], '—',
       ['Chỉ thấy hàng của chính mình như người không có quyền.'], 299)

SECTIONS = [
    ('I', 'HIỂN THỊ TRANG & TRUY CẬP', S1),
    ('II', 'TÌM KIẾM & LỌC DANH SÁCH', S2),
    ('III', 'SỐ LIỆU BÁO CÁO', S3),
    ('IV', 'XEM CHI TIẾT DANH SÁCH HÀNG ĐANG GIỮ', S4),
    ('V', 'TÙY CHỈNH CỘT', S5),
    ('VI', 'XUẤT DANH SÁCH EXCEL', S6),
    ('VII', 'IN BÁO CÁO', S7),
    ('VIII', 'RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', S8),
    ('IX', 'PHÂN QUYỀN', S9),
]
for i, (_, _, s) in enumerate(SECTIONS):
    assert s.idx == i + 1, 'Lệch chỉ số section %d' % s.idx
_ids = ['TC_%02d.%s' % (s.idx, tc[0]) for _, _, s in SECTIONS for tc in s]
assert len(_ids) == len(set(_ids)), 'Trùng TC ID'

if __name__ == '__main__':
    build_chuan(output_file=OUT, sheet_name='Trang tính1',
                feature_name='%s - Cập nhật ngày 03/12/2026' % TEN,
                module_name='Hàng xuất nhập thẳng', description_block=DESCRIPTION_BLOCK, sections=SECTIONS, loai='bao_cao')
    tcs = [tc for _, _, s in SECTIONS for tc in s]
    p0 = sum(1 for tc in tcs if tc[2] == 'P0')
    print('TC: %d, P0: %d (%.1f%%)' % (len(tcs), p0, 100.0 * p0 / len(tcs)))
    for r, t, s in SECTIONS:
        print('  %s. %s: %d' % (r, t, len(s)))
