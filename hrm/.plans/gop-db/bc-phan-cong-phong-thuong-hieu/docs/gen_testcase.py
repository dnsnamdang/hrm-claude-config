# -*- coding: utf-8 -*-
"""Testcase "BC phân công phòng phụ trách thương hiệu - hãng SX" (STT 154, Đợt 5) — KHUÔN CHUẨN tab "13. DM quốc gia"
(skill testcase-documenter, tc_chuan.build_chuan, loại bao_cao). Mẫu: cong-no-khach-hang/docs/so-chi-tiet/gen_testcase.py.
C / sections chép từ _tc_bc_chung.py (case chung phân trang / lưu bộ lọc của file đó giả định 10 dòng/trang + có lưu bộ lọc,
KHÔNG khớp màn này nên tự viết). Không có TC cũ cho màn này. Số liệu mẫu đọc trên dev-hrm 08/12/2026 (capture.js).
Chạy: python gen_testcase.py  (tự gọi check_tc — phải 0 lỗi)
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSETS = os.path.abspath(os.path.join(GOPDB, '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
sys.path.insert(0, ASSETS)
from tc_chuan import build_chuan  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'BC phân công phòng phụ trách thương hiệu - hãng SX'
TEN_MAN = 'Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất'
MODULE = 'BC phân công phòng phụ trách TH - hãng SX'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def _lines(x):
    if x is None:
        return []
    return [x] if isinstance(x, str) else list(x)


def _exp(x):
    out = []
    for s in _lines(x):
        s = s.strip()
        if s.startswith('- '):
            s = s[2:].strip()
        out.append('-  ' + s)
    return '\n'.join(out)


def C(func, prio, pre, steps, data, exp):
    assert prio in ('P0', 'P1', 'P2'), func
    return (func, prio, '\n'.join(_lines(pre)), '\n'.join(_lines(steps)), '\n'.join(_lines(data)), _exp(exp))


def sections(groups):
    return [(ROMAN[i], t, [('%03d' % (k + 1),) + c for k, c in enumerate(cs)]) for i, (t, cs) in enumerate(groups)]


def L_(*lines):
    return '\n'.join(lines)


QN = 'Xem báo cáo danh sách thương hiệu hãng sản xuất'
MENU = 'Vào phân hệ Thông báo > menu Thông báo > bấm "Phân công phòng phụ trách thương hiệu"'
CTY = 'CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT'
BL = ('Tài khoản TK-TCT (quyền mức Tổng công ty, đang làm việc công ty %s); công ty này có 12 cặp đã phân công '
      '(9 thương hiệu, 9 hãng; 2 cặp chưa có đại diện hãng, 1 cặp chưa có người mua hàng) — số liệu môi trường thử 08/12/2026.' % CTY)
MO = '1. ' + MENU
MSG_BB = 'Chưa chọn đủ điều kiện bắt buộc'
KND = 'Không có dữ liệu phù hợp'
NHIEU = 'Tài khoản TK-TCT; công ty CTY-N có từ 45 thương hiệu đã phân công trở lên (3 trang 20 nhóm).'
MENU_YCHG = 'Bán hàng > Yêu cầu > Hàng hóa > YC hỏi giá'
MENU_PBHV = 'Thông báo > Thông báo > Phiếu báo hàng về'
MENU_DUYET = 'Trung tâm phê duyệt > Phiếu chờ duyệt'
MENU_BH = 'Bán hàng > Yêu cầu > Hàng hóa > YC hãng bảo hành'
MENU_TH = 'Danh mục dùng chung > Nguồn gốc, đặc tính > Thương hiệu'

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: mỗi cặp Thương hiệu - Hãng sản xuất đang do Phòng đại diện hãng, Phòng mua nào và người nào (Đại diện hãng, Người mua hàng) phụ trách.',
        'Chức năng: Xem báo cáo, Tìm kiếm / lọc, Xem danh sách từ số liệu thống kê, Xem lịch sử phân công, Tùy chỉnh cột, In, Xuất Excel.',
        'Đường vào duy nhất: ' + MENU + ' (đường dẫn có kèm "type=all" — tham số này không làm đổi báo cáo).',
    )),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Mỗi cặp lấy dòng phân công MỚI NHẤT trong các phiếu phân công phòng phụ trách ĐÃ DUYỆT, trong phạm vi quyền và bộ lọc.',
        'Đại diện hãng / Người mua hàng: dòng mới nhất trong các phiếu phân công nhân viên ĐÃ DUYỆT của cặp, đúng phòng phụ trách (Phòng đại diện hãng / Phòng mua), kèm số điện thoại.',
        'Cột: STT | Thương hiệu / Hãng sản xuất | Phòng đại diện hãng | Đại diện hãng | Phòng mua | Người mua hàng | Lịch sử thay đổi.',
    )),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Phiếu phân công (phòng hoặc nhân viên) nháp, chờ duyệt, không duyệt.',
        '-  Dòng phân công cũ hơn của cùng cặp (chỉ lấy dòng mới nhất).',
        '-  Cặp của phiếu thuộc công ty khác công ty đang chọn / đang làm việc.',
        '-  Cặp ngoài phạm vi quyền (mức Phòng ban: Phòng đại diện hãng và Phòng mua đều không thuộc phòng mình / phòng mình quản lý).',
    )),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Không có bộ lọc thời gian: báo cáo luôn là phân công hiện hành tại lúc mở ("Phân công tại dd/mm/yyyy hh:mm").',
        'Màn không ghi nhớ bộ lọc: F5 / chuyển màn rồi quay lại / tab mới đều về mặc định.',
    )),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Dòng TỔNG -> dòng nhóm (Thương hiệu, hoặc Hãng sản xuất khi Tổng hợp theo Hãng sản xuất) -> dòng cặp.',
        'Nhóm và cặp xếp theo tên A->Z; phân trang theo NHÓM (mặc định 20, chọn 10 / 20 / 50 / 100); nhóm không bị cắt giữa 2 trang.',
        'Ô chọn cấp: Đến thương hiệu / Đến hãng sản xuất (mặc định bung đến cặp). Tiêu đề cột không sắp xếp được.',
    )),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Ô Thương hiệu / Hãng sản xuất: đếm KHÔNG TRÙNG trong các cặp sau lọc.',
        '-  Ô Cặp thương hiệu - hãng = tổng "(n hãng)" của mọi dòng nhóm = tổng các ô khối Theo phòng phụ trách.',
        '-  Dòng TỔNG = số nhóm trên mọi trang = ô Thương hiệu (hoặc ô Hãng sản xuất khi tổng hợp theo hãng).',
        '-  Khối thống kê tính trên toàn bộ cặp sau lọc, không theo trang, không đổi khi đổi Tổng hợp theo.',
    )),
    ('7. Phân quyền cấp', L_(
        'Quyền "%s" — mức: Tổng công ty / Công ty / Phòng ban.' % QN,
        '-  Tổng công ty: ô Công ty đổi được và BẮT BUỘC; thấy cặp của công ty đã chọn; có ô Phòng ban.',
        '-  Công ty: ô Công ty khoá ở công ty đang làm việc; có ô Phòng ban.',
        '-  Phòng ban: ô Công ty khoá; không có ô Phòng ban; thấy cặp có Phòng đại diện hãng HOẶC Phòng mua thuộc phòng mình / phòng mình quản lý.',
        '-  Không có quyền: ẩn mục menu; mở bằng đường dẫn thì báo không có quyền, không có số liệu.',
    )),
    ('8. Cách tính các ô thống kê', L_(
        'Chưa có đại diện hãng / Chưa có người mua hàng: số cặp không tìm được nhân viên tương ứng (ô bằng 0 thì ẩn; cả 2 bằng 0 thì ẩn khối).',
        'Theo phòng phụ trách: số cặp mỗi Phòng đại diện hãng; cặp không có phòng gom vào "Chưa có phòng" (không bấm được).',
        'Ví dụ môi trường thử (%s): Thương hiệu 9, Hãng sản xuất 9, Cặp 12 = 3+1+1+1+1+1+1+2+1; PHÒNG QUẢN TRỊ THÔNG TIN 10 + BAN KIỂM SOÁT 1 + HỘI ĐỒNG QUẢN TRỊ 1 = 12.' % CTY,
    )),
    ('9. Ghi chú đọc bảng', L_(
        '-  Số dạng 1,234,567; người hiện "Tên" + số điện thoại chữ nhỏ (bản in / Excel: "Tên - SĐT").',
        '-  Tên phòng trên bảng là tên ghi trên phiếu phân công; ô lọc và lịch sử dùng tên phòng hiện tại — có thể khác nhau.',
        '-  Bấm số khác 0 ở khối thống kê mở popup danh sách; nút đồng hồ mở lịch sử phân công của cặp.',
        'Dữ liệu mẫu: TK-TCT (mức Tổng công ty), TK-CT (mức Công ty, công ty A), TK-PB (mức Phòng ban, thuộc phòng PB-X, quản lý phòng PB-Y), TK-KQ (không có quyền).',
        'Cặp mẫu: CAP-1 (thương hiệu TH-1 - hãng HSX-1) đã có phiếu phân công phòng đã duyệt (Phòng đại diện hãng PB-X, Phòng mua PB-Z) và phiếu phân công nhân viên đã duyệt.',
    )),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn hình từ menu', 'P0', 'Tài khoản TK-TCT đã đăng nhập.', ['1. Đăng nhập', '2. ' + MENU], '',
      ['Mở màn "%s"' % TEN_MAN, 'Báo cáo tự tải theo công ty đang làm việc, không cần bấm Tìm kiếm',
       'Nhóm Thông báo có mục "Phân công phòng phụ trách thương hiệu"']),
    C('Đường dẫn có và không có "type=all" cho cùng báo cáo', 'P1', BL,
      ['1. ' + MENU + ', ghi lại khối thống kê, nút trên header', '2. Xoá phần "?type=all" trên thanh địa chỉ, nhấn Enter', '3. So sánh với bước 1'],
      'Đường dẫn: <địa chỉ hệ thống>/purchase/reports/assign-department-brands?type=all',
      ['Hai lần mở giống hệt: cùng nút In báo cáo, Xuất Excel, cùng cột Lịch sử thay đổi, cùng số liệu']),
    C('Mục cùng tên ở phân hệ Mua hàng chưa mở', 'P2', 'Tài khoản có quyền vào phân hệ Mua hàng.', ['1. Mở phân hệ Mua hàng > nhóm Báo cáo', '2. Bấm mục "Phân công phòng phụ trách thương hiệu - hãng sản xuất"'], '',
      ['Mục hiện chữ xám, bấm không mở màn nào']),
    C('Tiêu đề và icon (i) mục đích báo cáo', 'P1', BL, [MO, '2. Rê chuột vào icon (i) cạnh tiêu đề trang', '3. Rê chuột vào icon (i) cạnh "Bộ lọc báo cáo"'], '',
      ['Tiêu đề trang "%s"' % TEN_MAN,
       'Cả 2 icon hiện: "MỤC ĐÍCH BÁO CÁO • Xem mỗi cặp Thương hiệu - Hãng sản xuất đang do phòng nào, người nào phụ trách • Phòng: theo phiếu phân công phòng phụ trách đã duyệt gần nhất • Người: theo phiếu phân công nhân viên phụ trách đã duyệt gần nhất • Số liệu tại thời điểm mở báo cáo, theo phạm vi quyền của bạn"']),
    C('Bố cục khu vực lọc và các nút', 'P0', BL, [MO, '2. Quan sát khối "Bộ lọc báo cáo" và hàng nút trên cùng'], '',
      ['Các ô: Công ty *, Phòng ban, Thương hiệu, Hãng sản xuất, Phòng đại diện hãng, Phòng mua, Đại diện hãng, Người mua hàng, Tổng hợp theo',
       'Nút: Tìm kiếm, Xóa lọc, Cài đặt bộ lọc, Ẩn tìm kiếm nâng cao; không có ô tìm nhanh',
       'Header: nút Cấu hình cột hiển thị, In báo cáo, Xuất Excel; không có nút Thêm / Sửa / Xóa']),
    C('Giá trị mặc định khi mở', 'P0', BL, [MO, '2. Đọc các ô lọc, ô chọn cấp, ô Số dòng/trang'], '',
      ['Công ty = ' + CTY + ' (công ty đang làm việc); các ô khác trống; Tổng hợp theo = Thương hiệu',
       'Ô chọn cấp = Đến hãng sản xuất (mọi nhóm đã bung)', 'Số dòng/trang = 20']),
    C('Kiểm tra đủ các cột của bảng', 'P0', BL, [MO, '2. Đọc tiêu đề bảng từ trái sang phải'], '',
      ['STT | Thương hiệu / Hãng sản xuất (kèm ô chọn cấp) | Phòng đại diện hãng (i) | Đại diện hãng (i) | Phòng mua (i) | Người mua hàng (i) | Lịch sử thay đổi',
       'Không có cột nào ẩn mặc định']),
    C('Dữ liệu đúng với phân công đã duyệt', 'P0', BL + '\nCặp 2UUL - 3D BETA S.R.L có phiếu phân công phòng và nhân viên đã duyệt.', [MO, '2. Tìm dòng nhóm 2UUL, đọc dòng 3D BETA S.R.L'], '',
      ['Dòng nhóm "2UUL (3 hãng)"; dòng 1.1 "3D BETA S.R.L"',
       'Phòng đại diện hãng PHÒNG QUẢN TRỊ THÔNG TIN; Đại diện hãng Nguyễn Thị Thu Huyền 0783735602; Phòng mua PHÒNG QUẢN TRỊ THÔNG TIN; Người mua hàng Nguyễn Thị Thu Huyền 0783735602',
       'Khớp phiếu phân công đã duyệt gần nhất của cặp']),
    C('Công ty chưa có phân công', 'P1', 'Tài khoản TK-TCT; công ty CTY-0 chưa có phiếu phân công phòng đã duyệt nào.', [MO, '2. Chọn Công ty CTY-0'], '',
      ['Khối Phạm vi phân công hiện Thương hiệu 0, Hãng sản xuất 0, Cặp 0; các số 0 không bấm được',
       'Khối Chưa có người phụ trách và Theo phòng phụ trách ẩn',
       'Bảng hiện dòng TỔNG "0 thương hiệu" và "' + KND + '"; không có chân bảng']),
    C('Số nhóm mặc định mỗi trang và đổi số dòng', 'P0', NHIEU, [MO, '2. Chọn Công ty CTY-N', '3. Đếm dòng nhóm trang 1', '4. Đổi Số dòng/trang sang 10'], '',
      ['Bước 3: đúng 20 dòng nhóm, mỗi nhóm kèm đủ dòng cặp; ô Số dòng/trang có 10 / 20 / 50 / 100',
       'Bước 4: về trang 1, còn 10 nhóm, chân bảng "Hiển thị 1–10 / N thương hiệu"', 'N không đổi khi đổi số dòng']),
    C('Chuyển trang trước / sau / đầu / cuối', 'P1', NHIEU, [MO, '2. Chọn Công ty CTY-N', '3. Bấm ›, rồi ‹', '4. Bấm », rồi «'], '',
      ['Bước 3: sang trang 2 "Hiển thị 21–40 / N thương hiệu" rồi về trang 1',
       'Bước 4: về trang cuối rồi trang đầu', 'Ở trang 1 nút « và ‹ mờ; ở trang cuối nút › và » mờ',
       'Khối thống kê và dòng TỔNG không đổi khi chuyển trang']),
    C('STT nhóm liên tục giữa các trang', 'P1', NHIEU, [MO, '2. Chọn Công ty CTY-N', '3. Sang trang 2'], '',
      ['Dòng nhóm đầu trang 2 có STT 21; dòng cặp của nó 21.1, 21.2…']),
    C('Nhóm không bị cắt giữa 2 trang', 'P1', NHIEU + '\nThương hiệu thứ 20 có từ 3 hãng trở lên.', [MO, '2. Chọn Công ty CTY-N', '3. Xem nhóm cuối trang 1 và nhóm đầu trang 2'], '',
      ['Nhóm thứ 20 hiện đủ mọi dòng cặp ở trang 1', 'Trang 2 bắt đầu bằng dòng nhóm thứ 21, không có dòng cặp lẻ của nhóm 20']),
    C('Tổng số nhóm ở chân bảng', 'P0', BL, [MO, '2. Đọc chân bảng và dòng TỔNG'], '',
      ['Chân bảng "Hiển thị 1–9 / 9 thương hiệu" — đếm dòng NHÓM, không đếm dòng cặp', 'Dòng TỔNG "9 thương hiệu"']),
    C('Đổi bộ lọc khi đang ở trang giữa thì về trang 1', 'P0', NHIEU, [MO, '2. Chọn Công ty CTY-N, sang trang 3', '3. Chọn Phòng mua bất kỳ'], '',
      ['Bảng về trang 1 theo kết quả lọc mới', 'Chân bảng và dòng TỔNG tính lại']),
    C('Thứ tự dòng mặc định', 'P1', BL, [MO, '2. Đọc tên các dòng nhóm và dòng cặp của nhóm 2UUL'], '',
      ['Nhóm xếp theo tên A->Z không phân biệt hoa thường: 2UUL, 3B Scientific, 3M, BESITA, BETA 3D, CORGHI (Italy), ENEOS, ETEK POWER, Thương hiệu khác',
       'Cặp trong nhóm 2UUL xếp theo tên hãng: 3D BETA S.R.L, 3M, 4 Active Systems GmbH']),
    C('Các cột không cho sắp xếp', 'P2', BL, [MO, '2. Bấm lần lượt tiêu đề các cột'], '', ['Thứ tự dòng không đổi; tiêu đề không có biểu tượng sắp xếp']),
    C('Ô chọn cấp bung', 'P0', BL, [MO, '2. Chọn ô cấp "Đến thương hiệu"', '3. Chọn lại "Đến hãng sản xuất"'], '',
      ['Bước 2: chỉ còn dòng TỔNG và 9 dòng nhóm, không tải lại số liệu', 'Bước 3: mọi nhóm bung lại đủ dòng cặp']),
    C('Bung / thu từng nhóm', 'P1', BL, [MO, '2. Bấm mũi tên ở dòng nhóm 2UUL', '3. Bấm lại'], '',
      ['Bước 2: ẩn 3 dòng cặp của 2UUL, các nhóm khác giữ nguyên; rê chuột mũi tên hiện "Hiện hãng"', 'Bước 3: hiện lại 3 dòng cặp']),
    C('Thu gọn / Mở rộng khối thống kê', 'P2', BL, [MO, '2. Bấm Thu gọn', '3. Bấm Mở rộng'], '',
      ['Bước 2: ẩn 3 khối thống kê, dòng "Phân công tại … · 9 thương hiệu · 9 hãng sản xuất · 12 cặp" vẫn hiện', 'Bước 3: hiện lại']),
    C('Tiêu đề bảng dính khi cuộn', 'P2', NHIEU, [MO, '2. Chọn Công ty CTY-N, Số dòng/trang 100', '3. Cuộn xuống cuối bảng'], '', ['Hàng tiêu đề cột luôn hiện trên cùng khi cuộn']),
    C('Lỗi mạng khi tải lại giữ báo cáo cũ', 'P2', BL, [MO, '2. Ngắt mạng', '3. Đổi ô Tổng hợp theo'], '',
      ['Hiện thông báo lỗi tải báo cáo', 'Báo cáo đang hiện được giữ nguyên, không trắng màn']),
    C('Thời gian mở màn', 'P2', BL, [MO, '2. Đo thời gian từ lúc bấm menu tới khi bảng có số liệu'], '', ['Không quá 6 giây trên môi trường thử']),
]

# ================================================================== II. TÌM KIẾM & LỌC
TK = [
    C('Công ty bắt buộc với quyền mức Tổng công ty', 'P0', BL, [MO, '2. Bấm × xoá trống ô Công ty'], '',
      ['Viền đỏ và chữ "Bắt buộc chọn" dưới ô Công ty', 'Thông báo "' + MSG_BB + '"', 'Báo cáo không tải lại']),
    C('Chọn lại công ty sau khi xoá trống', 'P1', BL, [MO, '2. Xoá trống ô Công ty', '3. Chọn lại ' + CTY], '',
      ['Chữ đỏ biến mất, báo cáo tải lại đúng 12 cặp']),
    C('Đổi công ty xoá các ô phòng / người', 'P0', BL, [MO, '2. Chọn Phòng đại diện hãng PHÒNG QUẢN TRỊ THÔNG TIN, Người mua hàng Nguyễn Thị Thu Huyền', '3. Đổi Công ty sang CTY-B'], '',
      ['Ô Phòng ban, Phòng đại diện hãng, Phòng mua, Đại diện hãng, Người mua hàng về trống', 'Danh sách các ô phòng chỉ còn phòng của CTY-B', 'Báo cáo tải theo CTY-B']),
    C('Danh sách phòng đúng công ty ngay khi mở màn', 'P1', BL, [MO, '2. Không đổi Công ty, mở ô Phòng đại diện hãng, Phòng mua, Phòng ban'], '',
      ['Chỉ liệt kê phòng thuộc ' + CTY + ' đang phụ trách thương hiệu - hãng', 'Không có phòng của công ty khác (vd phòng chi nhánh SG của công ty khác)']),
    C('Hiện công ty đã khoá', 'P2', BL + '\nCó công ty đã khoá CTY-K.', [MO, '2. Bấm ổ khoá cạnh nhãn Công ty', '3. Mở ô Công ty'], '',
      ['Rê chuột ổ khoá: "Hiện cả công ty đã khoá"; sau khi bấm: "Đang hiện cả công ty đã khoá — bấm để ẩn đi"', 'Danh sách có thêm CTY-K']),
    C('Lọc theo Phòng ban lấy cả phòng đại diện hãng và phòng mua', 'P0', 'Tài khoản TK-TCT; phòng PB-X là Phòng đại diện hãng của cặp CAP-1 và là Phòng mua của cặp CAP-2 (Phòng đại diện hãng khác).',
      [MO, '2. Rê chuột icon (i) ô Phòng ban', '3. Chọn Phòng ban PB-X'], '',
      ['Icon hiện "Lấy các cặp mà phòng này là phòng đại diện hãng HOẶC phòng mua."', 'Kết quả có cả CAP-1 và CAP-2']),
    C('Lọc nhiều thương hiệu', 'P0', BL, [MO, '2. Chọn Thương hiệu 2UUL và ETEK POWER'], '',
      ['Còn 2 dòng nhóm: 2UUL (3 hãng), ETEK POWER (2 hãng)', 'Khối Phạm vi phân công: Thương hiệu 2, Cặp 5']),
    C('Lọc nhiều hãng sản xuất', 'P0', BL, [MO, '2. Chọn Hãng sản xuất 3D BETA S.R.L'], '',
      ['Còn các cặp có hãng 3D BETA S.R.L: 2UUL, 3B Scientific, BETA 3D, ETEK POWER', 'Ô Hãng sản xuất 1, Cặp 4']),
    C('Lọc theo Phòng đại diện hãng', 'P0', BL, [MO, '2. Chọn Phòng đại diện hãng BAN KIỂM SOÁT'], '',
      ['Còn 1 cặp: ETEK POWER - 3D BETA S.R.L, Phòng đại diện hãng BAN KIỂM SOÁT', 'Khối Theo phòng phụ trách chỉ còn BAN KIỂM SOÁT 1']),
    C('Lọc theo Phòng mua', 'P1', BL, [MO, '2. Chọn Phòng mua PHÒNG QUẢN TRỊ THÔNG TIN'], '',
      ['Chỉ còn cặp có cột Phòng mua = PHÒNG QUẢN TRỊ THÔNG TIN']),
    C('Ô Đại diện hãng theo phòng đã chọn', 'P1', BL, [MO, '2. Chọn Phòng đại diện hãng BAN KIỂM SOÁT', '3. Mở ô Đại diện hãng'], '',
      ['Chỉ liệt kê nhân viên của BAN KIỂM SOÁT đang là đại diện hãng; không có ai thì hiện "Không có dữ liệu"', 'Dòng chọn dạng "Tên - Mã phòng - Mã NV"']),
    C('Đổi phòng xoá người không thuộc phòng', 'P1', BL, [MO, '2. Chọn Người mua hàng Nguyễn Thị Thu Huyền', '3. Chọn Phòng mua khác phòng của người này'], '',
      ['Ô Người mua hàng tự xoá trống', 'Báo cáo tải theo Phòng mua mới']),
    C('Lọc theo người phụ trách', 'P1', BL, [MO, '2. Chọn Đại diện hãng Nguyễn Xuân Hòa'], '',
      ['Còn 1 cặp: thương hiệu ETEK POWER, hãng Hãng khác', 'Đại diện hãng Nguyễn Xuân Hòa 0983330658']),
    C('Lọc kết hợp nhiều tiêu chí', 'P0', BL, [MO, '2. Chọn Thương hiệu ETEK POWER', '3. Chọn thêm Phòng đại diện hãng PHÒNG QUẢN TRỊ THÔNG TIN'], '',
      ['Bước 2: 2 cặp', 'Bước 3: còn 1 cặp ETEK POWER - Hãng khác (điều kiện VÀ)', 'Khối thống kê, dòng TỔNG, chân bảng tính lại theo 1 cặp']),
    C('Không có kết quả phù hợp', 'P0', BL, [MO, '2. Chọn Thương hiệu ABB (chưa có phân công)'], '',
      ['Khối Phạm vi phân công: 0 / 0 / 0', 'Bảng: dòng TỔNG "0 thương hiệu" và "' + KND + '"', 'Không có chân bảng và phân trang']),
    C('Tổng hợp theo Hãng sản xuất', 'P0', BL, [MO, '2. Chọn Tổng hợp theo: Hãng sản xuất'], '',
      ['Tiêu đề cột đổi thành "Hãng sản xuất / Thương hiệu"; dòng nhóm là hãng, kèm "(n thương hiệu)"',
       'Dòng nhóm 3D BETA S.R.L (4 thương hiệu): 2UUL, 3B Scientific, BETA 3D, ETEK POWER',
       'Dòng TỔNG và chân bảng đếm hãng: "9 hãng sản xuất"', 'Ô chọn cấp: "Đến hãng sản xuất" / "Đến thương hiệu"']),
    C('Xoá ô Tổng hợp theo', 'P2', BL, [MO, '2. Chọn Tổng hợp theo Hãng sản xuất', '3. Bấm × ở ô Tổng hợp theo'], '', ['Ô về Thương hiệu, bảng gom lại theo thương hiệu']),
    C('Xóa lọc về mặc định', 'P0', BL, [MO, '2. Chọn Thương hiệu 2UUL, Phòng mua bất kỳ, Tổng hợp theo Hãng sản xuất', '3. Bấm Xóa lọc'], '',
      ['Mọi ô về mặc định: Công ty = ' + CTY + ', các ô khác trống, Tổng hợp theo Thương hiệu', 'Báo cáo tải lại 12 cặp']),
    C('Nút Tìm kiếm tải lại số liệu', 'P2', BL, [MO, '2. Bấm Tìm kiếm'], '', ['Báo cáo tải lại từ trang 1, dòng "Phân công tại" cập nhật thời điểm mới']),
    C('Không ghi nhớ bộ lọc', 'P1', BL, [MO, '2. Chọn Thương hiệu 2UUL', '3. Nhấn F5', '4. Chọn lại 2UUL, chuyển sang màn khác rồi quay lại', '5. Chọn lại 2UUL, mở màn ở tab mới'], '',
      ['Bước 3, 4, 5: bộ lọc đều về mặc định, báo cáo đủ 12 cặp']),
    C('Cài đặt bộ lọc', 'P2', BL, [MO, '2. Bấm Cài đặt bộ lọc, bỏ tích ô Hãng sản xuất, bấm Lưu', '3. Nhấn F5'], '',
      ['Ô Hãng sản xuất ẩn và vẫn ẩn sau F5', 'Khôi phục mặc định thì hiện lại']),
    C('Ẩn tìm kiếm nâng cao', 'P2', BL, [MO, '2. Bấm Ẩn tìm kiếm nâng cao', '3. Bấm lại'], '', ['Khối ô lọc thu gọn rồi mở lại, giá trị đã chọn giữ nguyên']),
    C('Đổi lọc liên tục', 'P2', BL, [MO, '2. Chọn nhanh liên tiếp Thương hiệu 2UUL rồi thêm ETEK POWER trong 1 giây'], '',
      ['Bảng cuối cùng hiện đúng kết quả của 2UUL + ETEK POWER (5 cặp), không bị kết quả lần trước đè']),
]

# ================================================================== III. SỐ LIỆU BÁO CÁO
SL = [
    C('Chỉ lấy phiếu phân công phòng đã duyệt', 'P0', 'Tài khoản TK-TCT; CAP-1 có phiếu đã duyệt (Phòng đại diện hãng PB-X); lập phiếu mới cho CAP-1 với Phòng đại diện hãng PB-W, CHƯA duyệt.',
      [MO, '2. Tìm dòng CAP-1'], '', ['Phòng đại diện hãng vẫn là PB-X', 'Phiếu chưa duyệt không tính']),
    C('Lấy phiếu phân công phòng đã duyệt gần nhất', 'P0', 'Như case trên; duyệt phiếu mới (PB-W).', [MO, '2. Tìm dòng CAP-1'], '',
      ['Phòng đại diện hãng đổi thành PB-W', 'Khối Theo phòng phụ trách: PB-W tăng 1, PB-X giảm 1']),
    C('Người phụ trách theo phiếu phân công nhân viên đã duyệt', 'P0', 'CAP-1 có phiếu phân công nhân viên đã duyệt của PB-X giao NV-1 làm đại diện hãng; phiếu mới giao NV-2 chưa duyệt.',
      [MO, '2. Tìm dòng CAP-1', '3. Duyệt phiếu giao NV-2, tải lại'], '',
      ['Bước 2: Đại diện hãng NV-1 kèm số điện thoại', 'Bước 3: Đại diện hãng NV-2']),
    C('Phòng chưa phân công nhân viên', 'P0', BL + '\nCặp 3B Scientific - 3D BETA S.R.L có Phòng đại diện hãng HỘI ĐỒNG QUẢN TRỊ, phòng này chưa có phiếu phân công nhân viên đã duyệt.',
      [MO, '2. Đọc dòng 2.1 và khối Chưa có người phụ trách'], '',
      ['Dòng 2.1: cột Đại diện hãng trống, Phòng mua / Người mua hàng vẫn có', 'Ô "Chưa có đại diện hãng" = 2 (dòng 2.1 và 8.1); ô "Chưa có người mua hàng" = 1 (dòng 8.1)']),
    C('Ô Thương hiệu và Hãng sản xuất đếm không trùng', 'P0', BL, [MO, '2. Đọc khối Phạm vi phân công', '3. Đếm tên thương hiệu, tên hãng khác nhau trên bảng'], '',
      ['Thương hiệu 9, Hãng sản xuất 9 (hãng 3D BETA S.R.L có ở 4 thương hiệu chỉ tính 1)', 'Khớp số đếm ở bước 3']),
    C('Ô Cặp bằng tổng số cặp các nhóm', 'P0', BL, [MO, '2. Cộng số trong ngoặc "(n hãng)" của mọi dòng nhóm'], '',
      ['Tổng 3+1+1+1+1+1+1+2+1 = 12 = ô Cặp thương hiệu - hãng', 'Bằng số cặp ở dòng "Phân công tại … · 12 cặp"']),
    C('Khối Theo phòng phụ trách', 'P0', BL, [MO, '2. Đọc khối Theo phòng phụ trách'], '',
      ['PHÒNG QUẢN TRỊ THÔNG TIN 10, BAN KIỂM SOÁT 1, HỘI ĐỒNG QUẢN TRỊ 1 — xếp số lớn trước, bằng nhau theo tên',
       'Tổng các ô = 12 = ô Cặp thương hiệu - hãng']),
    C('Cặp chưa có phòng đại diện hãng', 'P2', 'Cặp CAP-3 có phiếu phân công phòng đã duyệt nhưng để trống Phòng đại diện hãng.', [MO, '2. Đọc khối Theo phòng phụ trách', '3. Bấm số ở ô "Chưa có phòng"'], '',
      ['Có ô "Chưa có phòng" đếm CAP-3', 'Số này không bấm được']),
    C('Ẩn ô và khối khi bằng 0', 'P1', 'Lọc ra tập cặp đều đã có đủ người (vd Thương hiệu 2UUL).', [MO, '2. Chọn Thương hiệu 2UUL'], '',
      ['Khối Chưa có người phụ trách ẩn hoàn toàn', 'Lọc Thương hiệu 3B Scientific: chỉ hiện ô Chưa có đại diện hãng 1, ẩn ô Chưa có người mua hàng']),
    C('Dòng TỔNG khớp khối thống kê', 'P0', BL, [MO, '2. Đọc dòng TỔNG', '3. Chọn Tổng hợp theo Hãng sản xuất, đọc lại'], '',
      ['Bước 2: "9 thương hiệu" = ô Thương hiệu', 'Bước 3: "9 hãng sản xuất" = ô Hãng sản xuất']),
    C('Đổi Tổng hợp theo không đổi khối thống kê', 'P1', BL, [MO, '2. Ghi lại khối thống kê', '3. Chọn Tổng hợp theo Hãng sản xuất'], '', ['Mọi ô thống kê giữ nguyên số']),
    C('Khối thống kê tính trên mọi trang', 'P1', NHIEU, [MO, '2. Chọn Công ty CTY-N', '3. Sang trang 2'], '',
      ['Ô Thương hiệu = N ở chân bảng (lớn hơn 20)', 'Khối thống kê không đổi khi sang trang 2']),
    C('Số điện thoại cạnh tên người', 'P1', BL, [MO, '2. Đọc cột Đại diện hãng dòng ETEK POWER - Hãng khác'], '',
      ['"Nguyễn Xuân Hòa" kèm "0983330658" chữ nhỏ màu xám', 'Nhân viên chưa có số điện thoại thì chỉ hiện tên']),
    C('Tên phòng đổi sau khi lập phiếu', 'P2', 'Phòng PB-X đã đổi tên thành PB-X2 sau khi duyệt phiếu phân công của CAP-1.', [MO, '2. Đọc dòng CAP-1', '3. Mở ô Phòng đại diện hãng'], '',
      ['Bảng hiện tên ghi trên phiếu (PB-X)', 'Ô lọc hiện tên hiện tại (PB-X2); chọn PB-X2 vẫn ra CAP-1']),
    C('Dòng "Phân công tại"', 'P2', BL, [MO, '2. Đọc dòng tóm tắt', '3. Chờ 1 phút, bấm Tìm kiếm'], '',
      ['Dạng "Phân công tại dd/mm/yyyy hh:mm · 9 thương hiệu · 9 hãng sản xuất · 12 cặp"', 'Bước 3: thời điểm cập nhật mới']),
    C('Định dạng số có phân cách nghìn', 'P2', 'Công ty có từ 1,000 cặp trở lên.', [MO, '2. Chọn công ty đó, đọc ô Cặp'], '', ['Số hiện dạng 1,234']),
    C('Nội dung icon (i) các cột', 'P2', BL, [MO, '2. Rê chuột vào icon (i) ở 4 cột Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng'], '',
      ['Phòng đại diện hãng: "PHÒNG ĐẠI DIỆN HÃNG • Theo phiếu phân công phòng phụ trách đã duyệt gần nhất của cặp"',
       'Đại diện hãng: "ĐẠI DIỆN HÃNG • Nhân viên phòng đại diện hãng được phân công, kèm số điện thoại • Trống: phòng chưa phân công nhân viên"',
       'Phòng mua: "PHÒNG MUA • Theo phiếu phân công phòng phụ trách đã duyệt gần nhất của cặp"',
       'Người mua hàng: "NGƯỜI MUA HÀNG • Nhân viên phòng mua được phân công, kèm số điện thoại • Trống: phòng chưa phân công nhân viên"']),
    C('Nội dung icon (i) các khối thống kê', 'P2', BL, [MO, '2. Rê chuột icon (i) của 3 khối'], '',
      ['"PHẠM VI PHÂN CÔNG • Các cặp Thương hiệu - Hãng sản xuất đã có phòng phụ trách, theo bộ lọc đang chọn"',
       '"CHƯA CÓ NGƯỜI PHỤ TRÁCH • Cặp đã có phòng phụ trách nhưng phòng đó chưa phân công nhân viên (phiếu phân công nhân viên đã duyệt)"',
       '"THEO PHÒNG PHỤ TRÁCH • Số cặp Thương hiệu - Hãng sản xuất mỗi phòng đang phụ trách (Phòng đại diện hãng), theo bộ lọc đang chọn"']),
]

# ================================================================== IV. XEM CHI TIẾT (popup số liệu + lịch sử)
CT = [
    C('Popup danh sách cặp', 'P0', BL, [MO, '2. Bấm số 12 ở ô Cặp thương hiệu - hãng'], '',
      ['Popup "Bạn đang xem: Danh sách cặp thương hiệu - hãng sản xuất", dòng phụ "12 cặp · Phân công tại …"',
       'Cột: STT, Thương hiệu, Hãng sản xuất, Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng',
       'Đúng 12 dòng, chân "Hiển thị 1–12 / 12 cặp"; dữ liệu khớp bảng báo cáo']),
    C('Popup danh sách thương hiệu', 'P0', BL, [MO, '2. Bấm số 9 ở ô Thương hiệu'], '',
      ['Popup "Danh sách thương hiệu": 9 dòng, cột Thương hiệu, Số cặp', '2UUL có Số cặp 3, ETEK POWER 2; tổng cột Số cặp = 12']),
    C('Popup danh sách hãng sản xuất', 'P1', BL, [MO, '2. Bấm số 9 ở ô Hãng sản xuất'], '',
      ['Popup "Danh sách hãng sản xuất": 9 dòng, 3D BETA S.R.L có Số cặp 4']),
    C('Popup cặp chưa có đại diện hãng', 'P0', BL, [MO, '2. Bấm số 2 ở ô Chưa có đại diện hãng'], '',
      ['Popup "Cặp thương hiệu - hãng chưa có đại diện hãng": 2 dòng 3B Scientific - 3D BETA S.R.L và ETEK POWER - 3D BETA S.R.L', 'Cột Đại diện hãng trống ở cả 2 dòng']),
    C('Popup cặp chưa có người mua hàng', 'P1', BL, [MO, '2. Bấm số 1 ở ô Chưa có người mua hàng'], '',
      ['Popup "Cặp thương hiệu - hãng chưa có người mua hàng"', 'Có 1 dòng: thương hiệu ETEK POWER, hãng 3D BETA S.R.L']),
    C('Popup cặp theo phòng phụ trách', 'P0', BL, [MO, '2. Bấm số 10 ở ô PHÒNG QUẢN TRỊ THÔNG TIN'], '',
      ['Popup "Cặp thương hiệu - hãng do PHÒNG QUẢN TRỊ THÔNG TIN phụ trách"', 'Có 10 dòng, mọi dòng có Phòng đại diện hãng = PHÒNG QUẢN TRỊ THÔNG TIN']),
    C('Popup theo bộ lọc đang hiển thị', 'P0', BL, [MO, '2. Chọn Thương hiệu 2UUL và ETEK POWER', '3. Bấm số ở ô Cặp'], '',
      ['Popup có đúng 5 dòng = số đã bấm', 'Không có cặp của thương hiệu khác']),
    C('Tìm trong popup không phân biệt dấu, hoa thường', 'P1', BL, [MO, '2. Bấm số 12 ở ô Cặp', '3. Gõ "huyen" vào ô tìm'], '',
      ['Nhãn ô tìm "Thương hiệu / hãng / phòng / người phụ trách"', 'Lọc ra các dòng có Nguyễn Thị Thu Huyền; bộ đếm "x / 12 dòng"', 'Bấm Làm mới: về 12 dòng']),
    C('Tìm không khớp', 'P1', BL, [MO, '2. Bấm số 9 ở ô Thương hiệu', '3. Gõ "zzz"'], '', ['Bảng hiện "Không có dòng nào khớp ô tìm."', 'Bộ đếm "0 / 9 dòng"']),
    C('Sắp xếp cột trong popup', 'P1', BL, [MO, '2. Bấm số 9 ở ô Thương hiệu', '3. Bấm tiêu đề cột Số cặp 2 lần'], '',
      ['Lần 1: Số cặp tăng dần; lần 2: giảm dần (2UUL 3 lên đầu)', 'Popup cặp: ô trống luôn xuống cuối khi sắp theo Đại diện hãng']),
    C('Phân trang trong popup', 'P2', NHIEU, [MO, '2. Chọn Công ty CTY-N, bấm số ở ô Cặp'], '',
      ['Mặc định 20 dòng/trang, chọn được 20 / 50 / 100', 'Chân "Hiển thị 1–20 / N cặp"']),
    C('Mở lại popup là trạng thái mới', 'P2', BL, [MO, '2. Bấm số ở ô Cặp, gõ tìm, sắp xếp, bấm Đóng', '3. Bấm lại số đó'], '',
      ['Ô tìm trống, thứ tự mặc định, trang 1', 'Báo cáo phía sau giữ nguyên bộ lọc, trang, cấp']),
    C('Số 0 không bấm được', 'P2', 'Lọc Thương hiệu ABB (0 cặp).', [MO, '2. Bấm các số 0 ở khối Phạm vi phân công'], '', ['Không mở popup']),
    C('Mở lịch sử phân công của cặp', 'P0', BL, [MO, '2. Bấm nút đồng hồ ở dòng 1.1 (2UUL - 3D BETA S.R.L)'], '',
      ['Rê chuột nút: "Xem lịch sử phân công"', 'Popup "Lịch sử phân công: 2UUL - 3D BETA S.R.L"',
       'Mục "Tạo mới" 02/11/2026 13:57 với Phòng đại diện hãng, Người đại diện hãng, Phòng mua, Người mua hàng', 'Ghi chú "Thời gian phụ trách: 02/11/2026 - nay"']),
    C('Lịch sử ghi lần phân công lại', 'P0', 'CAP-1 đã có lần Tạo mới; sau đó duyệt phiếu đổi Người mua hàng từ NV-3 sang NV-4.', [MO, '2. Bấm nút đồng hồ ở dòng CAP-1'], '',
      ['Mục mới nhất ở trên: "Thay đổi thông tin" chỉ có dòng Người mua hàng NV-3 -> NV-4', 'Mục "Tạo mới" ở dưới cùng',
       'Mục cũ ghi "Thời gian phụ trách: <ngày bắt đầu> - <ngày kết thúc>", mục mới "- nay"']),
    C('Lọc trong popup lịch sử', 'P1', 'CAP-1 có nhiều lần phân công.', [MO, '2. Mở lịch sử CAP-1', '3. Bấm Bộ lọc, chọn Loại hành động "Thay đổi thông tin"'], '',
      ['Chỉ còn các mục Thay đổi thông tin', 'Người thực hiện luôn ghi "Hệ thống"']),
    C('Không có nút lịch sử ở dòng nhóm và dòng TỔNG', 'P2', BL, [MO, '2. Xem cột Lịch sử thay đổi'], '', ['Chỉ dòng cặp có nút đồng hồ']),
]

# ================================================================== V. TÙY CHỈNH CỘT
TC = [
    C('Mở cửa sổ Tuỳ chỉnh cột', 'P1', BL, [MO, '2. Bấm nút Cấu hình cột hiển thị'], '',
      ['Cửa sổ "Tuỳ chỉnh cột", dòng "Tích chọn cột cần hiển thị, kéo biểu tượng ba gạch để đổi thứ tự cột trên bảng."',
       '7 cột, STT và Thương hiệu / Hãng sản xuất có ổ khoá', 'Bộ đếm "Đang chọn 7/7 cột"; nút Chọn tất cả, Bỏ chọn hết, Lưu, Đóng']),
    C('Ẩn cột và lưu', 'P0', BL, [MO, '2. Mở Tuỳ chỉnh cột, bỏ tích Phòng mua và Người mua hàng, bấm Lưu', '3. Nhấn F5'], '',
      ['Bảng không còn 2 cột đó; "Đang chọn 5/7 cột"', 'Sau F5 vẫn ẩn']),
    C('Đổi thứ tự cột', 'P1', BL, [MO, '2. Kéo Người mua hàng lên trước Phòng đại diện hãng, bấm Lưu'], '', ['Bảng hiện cột Người mua hàng ngay sau cột Thương hiệu / Hãng sản xuất']),
    C('Cột khoá không bỏ được', 'P1', BL, [MO, '2. Mở Tuỳ chỉnh cột, bấm Bỏ chọn hết'], '', ['STT và Thương hiệu / Hãng sản xuất vẫn tích, không kéo được']),
    C('Đóng không lưu', 'P2', BL, [MO, '2. Bỏ tích Phòng mua, bấm Đóng'], '', ['Bảng giữ nguyên cột Phòng mua']),
    C('Cấu hình cột theo từng người dùng', 'P2', 'Hai tài khoản TK-TCT và TK-CT.', ['1. TK-TCT ẩn cột Phòng mua, Lưu', '2. Đăng nhập TK-CT, mở màn'], '', ['TK-CT vẫn thấy cột Phòng mua']),
]

# ================================================================== VI. XUẤT EXCEL
XL = [
    C('Xuất Excel tải file', 'P0', BL, [MO, '2. Bấm Xuất Excel'], '',
      ['Trình duyệt tải ngay file bao-cao-phan-cong-phong-phu-trach-thuong-hieu-hang-san-xuat.xlsx']),
    C('Cấu trúc file Excel', 'P0', BL, [MO, '2. Bấm Xuất Excel, mở file'], '',
      ['Dòng 1 "BÁO CÁO PHÂN CÔNG PHÒNG PHỤ TRÁCH THƯƠNG HIỆU - HÃNG SẢN XUẤT", dòng 2 "Thời điểm xuất: dd/mm/yyyy hh:mm"',
       'Hàng tên cột: STT | Thương hiệu / Hãng sản xuất | Phòng đại diện hãng | Đại diện hãng | Phòng mua | Người mua hàng',
       'Dòng nhóm in đậm "2UUL (3 hãng)"; dòng cặp STT 1.1…; người dạng "Nguyễn Thị Thu Huyền - 0783735602"',
       'Có 9 dòng nhóm + 12 dòng cặp, không có khối thống kê, dòng TỔNG']),
    C('File theo bộ lọc, mọi trang', 'P0', NHIEU, [MO, '2. Chọn Công ty CTY-N, Phòng mua PB-Z', '3. Bấm Xuất Excel'], '',
      ['File có mọi nhóm của mọi trang theo bộ lọc', 'Không có cặp ngoài Phòng mua PB-Z']),
    C('Xuất khi tổng hợp theo hãng', 'P1', BL, [MO, '2. Chọn Tổng hợp theo Hãng sản xuất', '3. Bấm Xuất Excel'], '',
      ['Cột 2 tên "Hãng sản xuất / Thương hiệu"; dòng nhóm là hãng "(n thương hiệu)"']),
    C('Excel luôn đủ 6 cột', 'P1', BL, [MO, '2. Ẩn cột Phòng mua bằng Tuỳ chỉnh cột', '3. Bấm Xuất Excel'], '', ['File vẫn có đủ 6 cột, gồm Phòng mua']),
    C('STT dòng cặp giữ dạng chữ', 'P2', 'Có thương hiệu từ 10 hãng trở lên.', [MO, '2. Xuất Excel, mở file, xem dòng cặp thứ 10'], '', ['STT hiện "1.10", không thành 1.1']),
    C('Xuất khi không có dữ liệu', 'P2', BL, [MO, '2. Chọn Thương hiệu ABB', '3. Bấm Xuất Excel'], '', ['File có tiêu đề, hàng tên cột và dòng "Không có dữ liệu phù hợp"']),
    C('Xuất khi chưa chọn công ty', 'P1', BL, [MO, '2. Xoá trống ô Công ty', '3. Bấm Xuất Excel'], '', ['Thông báo "' + MSG_BB + '", không tải file']),
]

# ================================================================== VII. IN BÁO CÁO
IN = [
    C('Mở cửa sổ chọn cột in', 'P0', BL, [MO, '2. Bấm In báo cáo'], '',
      ['Cửa sổ "In báo cáo", mục "Chọn cột in" có icon (i): "Cột STT và Thương hiệu / Hãng sản xuất luôn được in."',
       '4 cột tích sẵn: Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng; ô Chọn tất cả; nút In, Hủy']),
    C('Xem trước bản in', 'P0', BL, [MO, '2. Bấm In báo cáo, bấm In'], '',
      ['Cửa sổ "Xem trước báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất"',
       'Có tiêu đề công ty, tên "BÁO CÁO PHÂN CÔNG PHÒNG PHỤ TRÁCH THƯƠNG HIỆU - HÃNG SẢN XUẤT", "Thời điểm in: …"',
       'Bảng 9 dòng nhóm in đậm + 12 dòng cặp; người dạng "Tên - SĐT"', 'Bấm In trong cửa sổ mở hộp thoại in của trình duyệt']),
    C('In theo cột đã chọn', 'P1', BL, [MO, '2. Bấm In báo cáo, bỏ tích Phòng mua và Người mua hàng, bấm In'], '',
      ['Bản in chỉ có STT, Thương hiệu / Hãng sản xuất, Phòng đại diện hãng, Đại diện hãng']),
    C('Bỏ tích hết cột in', 'P2', BL, [MO, '2. Bấm In báo cáo, bỏ ô Chọn tất cả, bấm In'], '', ['Báo phải chọn ít nhất 1 cột, cửa sổ không đóng']),
    C('Bản in theo bộ lọc, mọi trang', 'P0', NHIEU, [MO, '2. Chọn Công ty CTY-N, Thương hiệu 3 cái', '3. Bấm In báo cáo, In'], '',
      ['Bản in đủ 3 nhóm và các cặp theo bộ lọc, không phụ thuộc trang đang xem']),
    C('Hủy in', 'P2', BL, [MO, '2. Bấm In báo cáo', '3. Bấm Hủy'], '', ['Đóng cửa sổ, không mở xem trước']),
    C('Vượt giới hạn in', 'P2', 'Công ty có trên 3,000 dòng (nhóm + cặp).', [MO, '2. Chọn công ty đó, bấm In báo cáo, In'], '', ['Báo vượt mức in tối đa 3,000 dòng, không có nội dung in']),
    C('In khi chưa chọn công ty', 'P1', BL, [MO, '2. Xoá trống ô Công ty', '3. Bấm In báo cáo'], '', ['Thông báo "' + MSG_BB + '", không mở cửa sổ']),
]

# ================================================================== VIII. RÀNG BUỘC
RB = [
    C('Duyệt phiếu phân công phòng cho cặp mới', 'P0', BL + '\nThương hiệu TH-9 - hãng HSX-9 chưa có phân công.', ['1. Lập và duyệt phiếu phân công phòng phụ trách cho TH-9 - HSX-9 (công ty ' + CTY + ')', '2. ' + MENU], '',
      ['Có thêm nhóm TH-9 với cặp HSX-9', 'Ô Cặp 13, ô Thương hiệu 10', 'Đại diện hãng / Người mua hàng trống cho đến khi có phiếu phân công nhân viên đã duyệt']),
    C('Phiếu phân công chờ duyệt không ảnh hưởng', 'P0', BL, ['1. Lập phiếu phân công nhân viên giao người mới cho 3B Scientific - 3D BETA S.R.L, gửi duyệt nhưng chưa duyệt', '2. Mở báo cáo'], '',
      ['Dòng 2.1 vẫn trống Đại diện hãng', 'Ô Chưa có đại diện hãng vẫn 2']),
    C('Duyệt phiếu phân công nhân viên bổ sung người', 'P0', 'Như case trên.', ['1. Duyệt phiếu phân công nhân viên đó', '2. Tải lại báo cáo'], '',
      ['Dòng 2.1 có Đại diện hãng mới', 'Ô Chưa có đại diện hãng giảm còn 1']),
    C('Người duyệt YC hỏi giá theo người mua hàng', 'P1', 'Cặp 2UUL - 3M có Người mua hàng Nguyễn Thị Thu Huyền.', ['1. Vào ' + MENU_YCHG + ', lập yêu cầu có hàng thương hiệu 2UUL hãng 3M, gửi', '2. Huyền vào ' + MENU_DUYET], '',
      ['Hộp chờ duyệt của Huyền có nhóm thương hiệu 2UUL, hãng 3M', 'Nhóm đó ở bước chờ XNK duyệt']),
    C('Phiếu báo hàng về thấy theo người mua hàng', 'P2', 'NV-4 là Người mua hàng của CAP-1, quyền Phiếu báo hàng về chỉ xem của mình.', ['1. Đăng nhập NV-4', '2. Vào ' + MENU_PBHV], '',
      ['Thấy phiếu báo hàng về của cặp CAP-1']),
    C('YC hãng bảo hành hiện người mua hàng phụ trách', 'P2', 'CAP-1 có Người mua hàng NV-4.', ['1. Vào ' + MENU_BH + ', lập yêu cầu cho hàng thuộc CAP-1'], '',
      ['Người phụ trách mua hàng hiện NV-4, khớp báo cáo']),
    C('Thương hiệu mới thêm vào danh mục có trong ô lọc', 'P2', 'Quyền danh mục Thương hiệu.', ['1. Vào ' + MENU_TH + ', thêm thương hiệu TH-MOI', '2. Mở báo cáo, tìm TH-MOI trong ô Thương hiệu', '3. Chọn TH-MOI'], '',
      ['Có TH-MOI trong ô lọc', 'Chọn thì báo cáo trống (chưa có phân công)']),
    C('Đổi số điện thoại nhân viên', 'P2', 'NV-1 là Đại diện hãng của CAP-1.', ['1. Sửa số điện thoại NV-1 trong hồ sơ nhân sự', '2. Tải lại báo cáo'], '', ['Dòng CAP-1 hiện số điện thoại mới']),
]

# ================================================================== IX. PHÂN QUYỀN
PQ = [
    C('Quyền mức Tổng công ty', 'P0', 'TK-TCT có quyền "%s" mức Tổng công ty.' % QN, [MO, '2. Đổi Công ty sang CTY-B'], '',
      ['Ô Công ty có dấu *, đổi được; có ô Phòng ban', 'Báo cáo hiện cặp của phiếu thuộc CTY-B']),
    C('Quyền mức Công ty', 'P0', 'TK-CT quyền mức Công ty, đang làm việc công ty A; công ty B cũng có phân công.', ['1. Đăng nhập TK-CT', '2. ' + MENU], '',
      ['Ô Công ty khoá ở công ty A, không đổi được; có ô Phòng ban', 'Chỉ có cặp của phiếu thuộc công ty A']),
    C('Quyền mức Phòng ban', 'P0', 'TK-PB quyền mức Phòng ban, thuộc PB-X, quản lý PB-Y; CAP-1 (Phòng đại diện hãng PB-X), CAP-2 (Phòng mua PB-Y), CAP-4 (2 phòng khác).',
      ['1. Đăng nhập TK-PB', '2. ' + MENU], '',
      ['Ô Công ty khoá; không có ô Phòng ban', 'Thấy CAP-1 và CAP-2, không thấy CAP-4', 'Khối thống kê chỉ đếm cặp trong phạm vi']),
    C('Không có quyền thì ẩn menu', 'P0', 'TK-KQ không có quyền "%s".' % QN, ['1. Đăng nhập TK-KQ', '2. Mở phân hệ Thông báo > menu Thông báo'], '',
      ['Không có mục "Phân công phòng phụ trách thương hiệu"']),
    C('Mở đường dẫn trực tiếp khi không có quyền', 'P0', 'TK-KQ biết đường dẫn màn.', ['1. Đăng nhập TK-KQ', '2. Dán đường dẫn màn vào thanh địa chỉ, nhấn Enter', '3. Thử bấm In báo cáo, Xuất Excel'], 'Đường dẫn: <địa chỉ hệ thống>/purchase/reports/assign-department-brands?type=all',
      ['Hệ thống báo không có quyền, không có số liệu', 'In, Xuất Excel không ra kết quả']),
    C('Lịch sử cặp ngoài phạm vi', 'P1', 'TK-PB như case mức Phòng ban.', ['1. Đăng nhập TK-PB', '2. Mở lịch sử CAP-1', '3. Thử mở lịch sử CAP-4 bằng cách khác (đường dẫn chia sẻ)'], '',
      ['Bước 2: xem được', 'Bước 3: bị từ chối, không có dữ liệu']),
    C('Phạm vi áp cho popup, In và Excel', 'P1', 'TK-PB như case mức Phòng ban.', ['1. Bấm số ở ô Cặp', '2. Bấm In báo cáo, In', '3. Bấm Xuất Excel'], '',
      ['Popup, bản in, file Excel chỉ có cặp trong phạm vi (CAP-1, CAP-2)']),
    C('Đổi công ty đang làm việc', 'P1', 'TK-CT quyền mức Công ty ở cả công ty A và B.', ['1. Đang làm việc công ty A, mở báo cáo', '2. Đổi sang công ty B, mở lại'], '',
      ['Ô Công ty khoá ở công ty B, chỉ có cặp công ty B']),
    C('Người có 2 vai trò khác mức', 'P2', 'TK-Y có 1 vai trò mức Phòng ban và 1 vai trò mức Tổng công ty.', ['1. Đăng nhập TK-Y', '2. Mở màn'], '',
      ['Áp mức lớn hơn (Tổng công ty): ô Công ty đổi được, có ô Phòng ban']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', TK),
    ('SỐ LIỆU BÁO CÁO', SL),
    ('XEM CHI TIẾT SỐ LIỆU VÀ LỊCH SỬ PHÂN CÔNG', CT),
    ('TÙY CHỈNH CỘT', TC),
    ('XUẤT DANH SÁCH EXCEL', XL),
    ('IN BÁO CÁO', IN),
    ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', RB),
    ('PHÂN QUYỀN', PQ),
]
SECTIONS = sections(GROUPS)

if __name__ == '__main__':
    txt = '\n'.join(str(x) for s in SECTIONS for c in s[2] for x in c) + '\n'.join(v for _, v in DESCRIPTION_BLOCK)
    BANNED = [r"`[a-z_]{3,}`", r"\bBE\b", r"\bFE\b", r"\bHTTP\b", r"\b(400|403|404|422)\b", r"localStorage", r"\bAPI\b", r"\bERP\b",
              r"TC-ROLE", r"\bE2E\b", r"Postman", r"gọi thẳng", r"[\U0001F300-\U0001FAFF☀-➿]"]
    found = {p: len(re.findall(p, txt)) for p in BANNED if re.findall(p, txt)}
    assert not found, found
    tong = sum(len(c) for _, c in GROUPS)
    p0 = sum(1 for _, cs in GROUPS for c in cs if c[1] == 'P0')
    print(' · '.join('%s %d' % (t, len(c)) for t, c in GROUPS), '· tổng', tong)
    print('P0: %d/%d = %.0f%%' % (p0, tong, 100.0 * p0 / tong))
    assert p0 * 100 >= 40 * tong
    build_chuan(OUT, 'Trang tính1', TEN, MODULE, DESCRIPTION_BLOCK, SECTIONS, loai='bao_cao')
    r = subprocess.run([sys.executable, os.path.join(ASSETS, 'check_tc.py'), OUT, 'bao_cao'], capture_output=True, text=True,
                       encoding='utf-8', errors='replace')
    print(r.stdout[-1500:], r.stderr[-800:])
