# -*- coding: utf-8 -*-
"""Testcase "Danh sách đăng ký khách hàng toàn công ty" — KHUÔN CHUẨN (tc_chuan.build_chuan, loại phieu).

Bản 07/12/2026: phủ cả Giai đoạn 1 (danh sách chỉ đọc, 18/11) + Giai đoạn 2 (30/11 — đăng ký từ báo giá / dự án TKT,
phiếu yêu cầu đổi thời hạn / gia hạn duyệt Trưởng phòng rồi Ban giám đốc, tab Phiếu yêu cầu, In, Lịch sử, nhắc hết hạn,
phạm vi xem mới) + #12349 (ô tìm nhanh bỏ số báo giá, ô Khách hàng gõ 2 ký tự) + #12091 (cột / lọc Tỉnh/TP, Khu vực KD).
Nguồn: code nhánh develop (hrm-client pages/assign/report/customer-registers, components/assign/customer-register/*;
hrm-api Modules/Assign/Services/CustomerRegister/*, Report/CustomerRegisterService) + spec
docs/superpowers/specs/gop-db/2026-11-26-dang-ky-khach-hang-bo-sung-design.md. Bản 18/11 còn trong lịch sử git.
Chạy: python gen_testcase.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

NGAY = '07/12/2026'
TEN = 'Danh sách đăng ký khách hàng toàn công ty'
MODULE = 'DS đăng ký KH toàn công ty'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)

Q_ALL = 'Xem danh sách khách hàng đã đăng ký'
Q_SCOPE = 'Xem danh sách đăng ký khách hàng'
Q_TP = 'Trưởng phòng duyệt đăng ký / gia hạn đăng ký khách hàng'
Q_BGD = 'Ban giám đốc duyệt đăng ký / gia hạn đăng ký khách hàng'

ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV']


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


MENU = 'Vào phân hệ CSKH trước bán > Báo cáo > nhóm Báo cáo thị trường > bấm "Danh sách đăng ký khách hàng toàn công ty"'
MENU_BG = 'Vào phân hệ CSKH trước bán > Báo giá > danh sách báo giá'
MENU_TKT = 'Vào phân hệ CSKH trước bán > Dự án TKT > danh sách dự án tiền khả thi'
TAB_PYC = 'Bấm tab "Phiếu yêu cầu"'
ADV = 'Bấm "Tìm kiếm nâng cao"'
TIM = 'Tìm theo khách hàng, người liên hệ, người đăng ký'
EMPTY = '"Không có dữ liệu phù hợp bộ lọc."'
LOCK = '"Đã có người đăng ký nên bạn không được phép chọn"'

DATA = L_(
    'Dữ liệu mẫu dùng chung:',
    '-  TK-Q: quyền "%s" (xem tất cả). TK-PB: quyền "%s" mức Phòng ban. TK-Z: không có quyền xem nào.' % (Q_ALL, Q_SCOPE),
    '-  NV-A (phòng KD1) và NV-B (phòng KD2): nhân viên kinh doanh, không có quyền xem. TP-1: trưởng phòng KD1, quyền "%s". '
    'BGĐ-1: quyền "%s", cùng công ty.' % (Q_TP, Q_BGD),
    '-  Cấu hình (Khai quy chế - Cấu hình, tab Báo giá - Hợp đồng): "Thời gian đăng ký khách hàng" = 30 ngày, '
    '"Thông báo hết hạn đăng ký khách hàng" = 3 ngày.',
    '-  KH-CN: khách cá nhân. KH-DN: khách doanh nghiệp có người liên hệ LH1, LH2.',
    '-  BG-01: báo giá của NV-A cho KH-DN, trạng thái Đã duyệt. TKT-01: dự án TKT của NV-A cho KH-CN, chưa đóng.',
)

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Quản lý việc nhân viên kinh doanh ĐĂNG KÝ giữ khách hàng / người liên hệ: xem danh sách đăng ký, đăng ký từ báo giá hoặc dự án '
        'tiền khả thi, xin thời hạn khác mặc định, gia hạn, duyệt Trưởng phòng rồi Ban giám đốc, xem lịch sử, In, Xuất Excel.',
        'Đường vào: ' + MENU + '. Nút "Đăng ký khách hàng" nằm ở danh sách và chi tiết Báo giá, danh sách và chi tiết Dự án TKT.',
    )),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Tab "Đăng ký khách hàng": mỗi lượt đăng ký 1 dòng, gồm Còn hạn và Hết hạn, sinh từ báo giá / dự án TKT trên HRM hoặc từ hệ thống bán hàng cũ.',
        'Tab "Phiếu yêu cầu": phiếu loại Đăng ký (thời hạn khác mặc định) và Gia hạn, trạng thái Chờ TP duyệt / Chờ BGĐ duyệt / Đã duyệt / Từ chối.',
        'Đăng ký chỉ có hiệu lực (hiện ở tab Đăng ký, giữ khách) khi đăng ký thời hạn mặc định hoặc khi Ban giám đốc đã duyệt phiếu.',
    )),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Phiếu Đăng ký đang chờ duyệt / bị từ chối: KHÔNG sinh dòng đăng ký, không giữ khách.',
        '-  Đăng ký bị hủy ở hệ thống cũ: bị xóa hẳn khỏi danh sách.',
        '-  Không có Thêm / Sửa / Xóa / Hủy đăng ký trên màn này.',
        '-  Người không có quyền xem: chỉ thấy đăng ký và phiếu của chính mình (cộng phiếu chờ mình duyệt / mình đã xử lý).',
    )),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Không có ô khoảng ngày. Ô "Thời hạn đăng ký" (Còn hạn / Hết hạn) so Thời hạn đăng ký với NGÀY hôm nay: hết hạn đúng hôm nay vẫn Còn hạn.',
    )),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Tab Đăng ký: STT | Khách hàng đăng ký (dòng dưới: người liên hệ) | Tỉnh/TP | Khu vực kinh doanh | Ngày đăng ký | Thời hạn đăng ký | '
        'Người đăng ký | Nguồn (số báo giá / mã dự án TKT, liên kết) | Ghi chú | Trạng thái | Hành động.',
        'Tab Phiếu yêu cầu: STT | Mã phiếu | Loại yêu cầu | Khách hàng | Nguồn | Số ngày | Hạn hiện tại / Hạn mới | Ghi chú / Lý do | Người tạo | '
        'Ngày tạo | Trạng thái | Hành động.',
        'Luồng phiếu: Chờ TP duyệt, rồi Chờ BGĐ duyệt, rồi Đã duyệt; Từ chối ở bước nào cũng kết thúc phiếu.',
    )),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Cùng lúc chỉ 1 người giữ đăng ký còn hạn cho cùng khách cá nhân / cùng người liên hệ của khách tổ chức.',
        '-  Người khác đang giữ: "Không có quyền đăng ký khách hàng này!". Chính mình đang giữ: "Bạn đã đăng ký khách hàng này rồi!". '
        'Đang có phiếu Đăng ký chờ duyệt cho cùng khách: "Khách hàng đang có yêu cầu đăng ký chờ duyệt".',
        '-  Mỗi đăng ký chỉ 1 phiếu Gia hạn đang chờ ("Đăng ký đang có yêu cầu gia hạn chờ duyệt").',
        '-  Thời hạn khi duyệt Đăng ký = ngày BGĐ duyệt + số ngày xin. Hạn mới khi duyệt Gia hạn = (hạn hiện tại hoặc hôm nay, ngày nào muộn hơn) + số ngày xin.',
    )),
    ('7. Phân quyền cấp', L_(
        '-  "%s": xem TẤT CẢ đăng ký (không chia mức).' % Q_ALL,
        '-  "%s": xem theo mức Phòng ban / Công ty / Tổng công ty, tính theo NGƯỜI ĐĂNG KÝ.' % Q_SCOPE,
        '-  Không có 2 quyền trên: vẫn thấy menu, vào được, chỉ thấy đăng ký / phiếu của mình; ô lọc Người đăng ký bị ẩn.',
        '-  "%s": duyệt / từ chối phiếu Chờ TP duyệt của phòng mình quản lý.' % Q_TP,
        '-  "%s": duyệt / từ chối phiếu Chờ BGĐ duyệt cùng công ty.' % Q_BGD,
        '-  Đăng ký: chỉ người tạo báo giá (Đã duyệt / Trúng thầu) hoặc người tạo dự án TKT (chưa đóng / kết thúc). Gia hạn: chỉ người đăng ký, đăng ký còn hạn.',
    )),
    ('8. Cách tính các ô thống kê', L_(
        'Không có ô thống kê. Chân bảng "Hiển thị a–b / N": N là tổng số dòng khớp bộ lọc.',
        'Ngày đăng ký dạng dd/mm/yyyy HH:mm; Thời hạn đăng ký dạng dd/mm/yyyy. Người đăng ký theo hồ sơ hiện tại "Mã phòng - Họ tên".',
        'Ô "Hạn mới dự kiến" của popup Gia hạn = (hạn hiện tại hoặc hôm nay, ngày muộn hơn) + số ngày gia hạn.',
    )),
    ('9. Ghi chú đọc bảng', L_(
        '-  Lưu ý: popup Đăng ký với thời hạn ĐÚNG mặc định thì nút là "Đăng ký" (có hiệu lực ngay); đổi số ngày thì nút thành "Gửi duyệt" và chỉ tạo phiếu.',
        '-  Lưu ý: phiếu chờ duyệt KHÔNG giữ hạn — đăng ký vẫn hết hạn đúng ngày nếu BGĐ chưa duyệt gia hạn.',
        '-  Lưu ý: ô tìm nhanh tab Đăng ký KHÔNG còn tìm theo số báo giá (dùng ô lọc Số báo giá); ô Khách hàng đăng ký phải gõ tối thiểu 2 ký tự.',
        '-  Lưu ý: tiêu đề cột "Hạn hiện tại / Hạn mới" trên màn có mũi tên giữa 2 chữ; testcase viết bằng dấu /.',
        '-  Lưu ý: thông báo dùng tiền tố [DKKHG]; nhắc sắp hết hạn chạy 1 lần mỗi ngày, gửi cho người đăng ký trước 3 ngày.',
        '-  ' + DATA.replace('\n', '\n   '),
    )),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn từ menu, mặc định tab Đăng ký khách hàng', 'P0', 'Tài khoản TK-Q.', ['1. Đăng nhập TK-Q', '2. ' + MENU], '',
      ['Có 2 tab "Đăng ký khách hàng" (đang chọn) và "Phiếu yêu cầu"', 'Bảng tiêu đề "Danh sách đăng ký khách hàng toàn công ty", tự tải dữ liệu']),
    C('Nút chức năng tab Đăng ký', 'P1', 'TK-Q đang mở tab Đăng ký.', ['1. Quan sát khung bộ lọc và hàng nút trên bảng'], '',
      ['Ô tìm nhanh chữ gợi ý "' + TIM + '"', 'Trên bảng có "In danh sách", "Xuất Excel", nút Cấu hình cột hiển thị',
       'KHÔNG có nút Thêm mới / Sửa / Xóa']),
    C('Các cột tab Đăng ký', 'P0', 'TK-Q chưa lưu cấu hình cột.', ['1. Đọc tiêu đề cột từ trái sang phải'], '',
      ['STT | Khách hàng đăng ký | Tỉnh/TP | Khu vực kinh doanh | Ngày đăng ký | Thời hạn đăng ký | Người đăng ký | Nguồn | Ghi chú | Trạng thái | Hành động']),
    C('Dữ liệu 1 dòng đăng ký từ báo giá', 'P0', 'NV-A đã đăng ký LH1 của KH-DN từ BG-01, ghi chú "Khách đã chốt phương án".',
      ['1. ' + ADV + ', nhập Số báo giá "BG-01", nhấn Enter', '2. Đọc dòng'], 'Số báo giá: BG-01',
      ['Khách hàng: dòng trên KH-DN, dòng dưới LH1 chữ nhỏ', 'Ngày đăng ký dd/mm/yyyy HH:mm, Thời hạn đăng ký = ngày đăng ký + 30 ngày',
       'Người đăng ký "KD1 - <Họ tên NV-A>"', 'Nguồn "BG-01" là liên kết', 'Trạng thái "Còn hạn" (huy hiệu màu)']),
    C('Cột Nguồn của đăng ký từ dự án TKT', 'P1', 'NV-A đã đăng ký KH-CN từ TKT-01.', ['1. Tìm dòng đó', '2. Bấm Nguồn'], '',
      ['Nguồn hiện mã TKT-01', 'Bấm mở chi tiết dự án TKT-01 ở tab mới']),
    C('Đăng ký có phiếu gia hạn đang chờ', 'P1', 'Đăng ký của NV-A đang có phiếu Gia hạn chờ duyệt.', ['1. Tìm dòng đó, xem cột Trạng thái và Hành động'], '',
      ['Dưới huy hiệu "Còn hạn" có dòng "Đang chờ duyệt gia hạn"', 'Hành động không còn "Gia hạn", chỉ còn "Lịch sử"']),
    C('Danh sách không có dữ liệu', 'P1', 'Lọc ra 0 dòng.', ['1. Gõ "zzzkhongtontai999" vào ô tìm nhanh, nhấn Enter'], '',
      ['Giữa bảng hiện ' + EMPTY]),
    C('Các cột tab Phiếu yêu cầu', 'P0', 'TK-Q.', ['1. ' + TAB_PYC, '2. Đọc tiêu đề cột'], '',
      ['Bảng tiêu đề "Phiếu yêu cầu đăng ký khách hàng"',
       'STT | Mã phiếu | Loại yêu cầu | Khách hàng | Nguồn | Số ngày | Hạn hiện tại / Hạn mới | Ghi chú / Lý do | Người tạo | Ngày tạo | Trạng thái | Hành động']),
    C('Chuyển tab giữ trên đường dẫn', 'P2', 'TK-Q đang ở tab Phiếu yêu cầu.', ['1. Nhấn F5'], '',
      ['Vẫn mở tab Phiếu yêu cầu sau khi tải lại']),
    C('Phân trang tab Đăng ký', 'P0', 'Có hơn 30 đăng ký.', ['1. Đọc "Số dòng/trang:"', '2. Bấm ›', '3. Đổi sang 20 dòng'], '',
      ['Mặc định 10, chọn 5 / 10 / 20 / 50 / 100', 'Trang 2 STT bắt đầu 11, chân bảng "Hiển thị 11–20 / N"', 'Đổi số dòng về trang 1, N không đổi']),
    C('Mặc định mới đăng ký lên đầu', 'P0', 'TK-Q.', ['1. Không bấm sắp xếp, đọc cột Ngày đăng ký'], '',
      ['Ngày đăng ký giảm dần']),
    C('Sắp xếp theo Thời hạn đăng ký', 'P0', 'TK-Q.', ['1. Bấm tiêu đề "Thời hạn đăng ký"', '2. Bấm lần nữa'], '',
      ['Bước 1 tăng dần, bước 2 giảm dần, về trang 1']),
    C('Sắp xếp theo Khách hàng đăng ký và Nguồn', 'P1', 'TK-Q.', ['1. Bấm tiêu đề "Khách hàng đăng ký"', '2. Bấm tiêu đề "Nguồn"'], '',
      ['Mỗi cột sắp được theo chữ cái, có mũi tên chiều sắp']),
    C('Cột không sắp xếp được', 'P2', 'TK-Q.', ['1. Bấm tiêu đề Tỉnh/TP, Người đăng ký, Ghi chú, Trạng thái'], '',
      ['Không có mũi tên, thứ tự dòng không đổi']),
    C('Mở từ thông báo nhắc hết hạn', 'P1', 'NV-A nhận thông báo [DKKHG] nhắc đăng ký KH-DN / LH1 sắp hết hạn.',
      ['1. Đăng nhập NV-A', '2. Bấm thông báo'], '',
      ['Mở màn, bảng chỉ còn đúng đăng ký đó', 'Tự mở popup "Gia hạn đăng ký khách hàng" (nếu còn được gia hạn)']),
]

# ================================================================== II. TÌM KIẾM & LỌC DANH SÁCH
G2 = [
    C('Tìm nhanh theo tên khách hàng / người liên hệ / người đăng ký', 'P0', 'TK-Q.',
      ['1. Gõ lần lượt tên KH-DN, tên LH1, họ tên NV-A; mỗi lần nhấn Enter'], '',
      ['Mỗi lần chỉ còn dòng có trường tương ứng chứa từ khóa', 'Không phân biệt hoa thường, có dấu / không dấu ra cùng kết quả']),
    C('Tìm nhanh KHÔNG tìm theo số báo giá', 'P0', 'TK-Q; BG-01 có đăng ký.', ['1. Gõ "BG-01" vào ô tìm nhanh, nhấn Enter'], 'Từ khóa: BG-01',
      ['Không ra dòng đăng ký của BG-01 (trừ khi tên khách / người chứa chuỗi đó)', 'Muốn tìm theo số báo giá dùng ô lọc "Số báo giá"']),
    C('Gõ chưa Enter thì chưa lọc', 'P1', 'TK-Q.', ['1. Gõ từ khóa, không nhấn Enter', '2. Nhấn Enter'], '',
      ['Bước 1 bảng chưa đổi', 'Bước 2 lọc và về trang 1']),
    C('Ô Khách hàng đăng ký cần gõ tối thiểu 2 ký tự', 'P0', 'TK-Q.', ['1. ' + ADV, '2. Bấm ô Khách hàng đăng ký, gõ 1 ký tự', '3. Gõ thêm ký tự thứ 2, chọn KH-DN'], '',
      ['Bước 2 chưa ra gợi ý, chữ gợi ý "Gõ tối thiểu 2 ký tự"', 'Bước 3 ra danh sách khách, chọn xong bảng lọc ngay chỉ còn đăng ký của KH-DN']),
    C('Lọc Thời hạn đăng ký Còn hạn / Hết hạn', 'P0', 'Có đăng ký thời hạn hôm nay và đăng ký thời hạn hôm qua.',
      ['1. Chọn Thời hạn đăng ký = Còn hạn', '2. Chọn Hết hạn'], '',
      ['Lọc ngay khi chọn', 'Đăng ký thời hạn hôm nay thuộc Còn hạn; thời hạn hôm qua thuộc Hết hạn', 'Còn hạn + Hết hạn = tổng khi không lọc']),
    C('Lọc Người đăng ký', 'P0', 'TK-Q; NV-A có 5 đăng ký.', ['1. Chọn Người đăng ký = NV-A'], '',
      ['Chỉ còn 5 đăng ký của NV-A']),
    C('Ô Người đăng ký ẩn với người chỉ xem của mình', 'P0', 'TK-Z không có quyền xem.', ['1. Đăng nhập TK-Z, mở màn', '2. ' + ADV], '',
      ['Không có ô "Người đăng ký"', 'Có ô Khách hàng đăng ký, Thời hạn đăng ký, Số báo giá, Tỉnh/TP, Khu vực kinh doanh']),
    C('Lọc Số báo giá một phần', 'P1', 'TK-Q.', ['1. Nhập "KD1_26" vào ô Số báo giá, nhấn Enter'], 'Số báo giá: KD1_26',
      ['Chỉ còn đăng ký có số báo giá chứa "KD1_26"']),
    C('Lọc Tỉnh/TP và Khu vực kinh doanh', 'P1', 'Có đăng ký của khách ở Hà Nội thuộc khu vực KV-HN1 và khách Hà Nội chưa thuộc khu vực nào.',
      ['1. Chọn Tỉnh/TP = Hà Nội', '2. Mở ô Khu vực kinh doanh', '3. Chọn "Chưa xác định khu vực"'], '',
      ['Bước 2: ô chỉ liệt kê khu vực của Hà Nội + mục "Chưa xác định khu vực"', 'Bước 3: chỉ còn đăng ký của khách Hà Nội chưa thuộc khu vực nào']),
    C('Lọc kết hợp nhiều ô', 'P1', 'TK-Q.', ['1. Chọn Hết hạn + Người đăng ký NV-A, gõ tên KH-DN ở ô tìm nhanh, Enter'], '',
      ['Kết quả thỏa đồng thời cả 3 điều kiện']),
    C('Làm mới xoá mọi điều kiện', 'P0', 'Đang lọc nhiều ô, đã sắp xếp, ở trang 2.', ['1. Bấm "Làm mới"'], '',
      ['Mọi ô lọc về trống, bỏ sắp xếp, về trang 1']),
    C('Tab Phiếu: tìm nhanh theo mã phiếu, khách hàng, nguồn, ghi chú', 'P1', 'TK-Q; có phiếu mã PYC-0001.', ['1. ' + TAB_PYC, '2. Gõ "PYC-0001", Enter'], '',
      ['Chữ gợi ý ô "Tìm theo mã phiếu, khách hàng, nguồn, ghi chú"', 'Chỉ còn phiếu PYC-0001']),
    C('Tab Phiếu: lọc Chờ tôi duyệt', 'P0', 'TP-1; có 2 phiếu Chờ TP duyệt của phòng KD1 và 1 phiếu của KD2.', ['1. Đăng nhập TP-1, ' + TAB_PYC, '2. Ô "Chờ tôi duyệt" chọn "Chỉ phiếu chờ tôi duyệt"'], '',
      ['Chỉ còn 2 phiếu của KD1 đang chờ TP-1 duyệt']),
    C('Tab Phiếu: lọc Trạng thái, Loại yêu cầu, Người tạo', 'P1', 'TK-Q.', ['1. Lọc Trạng thái = Từ chối', '2. Lọc Loại yêu cầu = Gia hạn', '3. Lọc Người tạo = NV-A'], '',
      ['Trạng thái có: Chờ TP duyệt, Chờ BGĐ duyệt, Đã duyệt, Từ chối', 'Loại có: Đăng ký, Gia hạn', 'Mỗi lần lọc ra đúng phiếu thỏa điều kiện']),
]

# ================================================================== III. THÊM MỚI (ĐĂNG KÝ KHÁCH HÀNG)
REG_BG = ['1. Đăng nhập NV-A', '2. ' + MENU_BG, '3. Ở dòng BG-01 bấm nút hành động, chọn "Đăng ký khách hàng"']
G3 = [
    C('Nút Đăng ký ở báo giá Đã duyệt của chính mình', 'P0', DATA, REG_BG[:2] + ['3. Mở nút hành động ở BG-01'], '',
      ['Có mục "Đăng ký khách hàng"', 'Mở chi tiết BG-01: footer cũng có nút "Đăng ký khách hàng"']),
    C('Không có nút với báo giá chưa duyệt / của người khác', 'P0', 'BG-02 của NV-A đang Chờ duyệt; BG-03 của NV-B Đã duyệt.',
      ['1. Đăng nhập NV-A', '2. Mở nút hành động BG-02 và BG-03'], '',
      ['Cả 2 dòng KHÔNG có mục "Đăng ký khách hàng"']),
    C('Báo giá Trúng thầu vẫn đăng ký được', 'P1', 'BG-04 của NV-A trạng thái Trúng thầu, khách chưa ai đăng ký.', ['1. Mở nút hành động BG-04'], '',
      ['Có mục "Đăng ký khách hàng"']),
    C('Popup đăng ký: thông tin điền sẵn', 'P0', DATA, REG_BG, '',
      ['Popup "Đăng ký khách hàng", dòng phụ "Báo giá: BG-01"', 'Thời hạn đăng ký (ngày) điền sẵn 30',
       'Dưới ô có chú thích: khác 30 ngày phải qua Trưởng phòng rồi Ban giám đốc duyệt', 'Khách tổ chức KH-DN: có ô "Người liên hệ" bắt buộc']),
    C('Khách cá nhân không có ô Người liên hệ', 'P1', 'BG-05 của NV-A Đã duyệt cho KH-CN.', REG_BG[:2] + ['3. Đăng ký khách hàng ở BG-05'], '',
      ['Popup không có ô Người liên hệ']),
    C('Đăng ký thời hạn mặc định có hiệu lực ngay', 'P0', DATA, REG_BG + ['4. Chọn Người liên hệ LH1, giữ 30 ngày, nhập Ghi chú', '5. Bấm "Đăng ký"'],
      ['Người liên hệ: LH1', 'Ghi chú: Khách đã chốt phương án'],
      ['Toast "Đăng ký khách hàng thành công"', 'Tab Đăng ký có dòng mới KH-DN / LH1, Thời hạn = hôm nay + 30, Nguồn BG-01, Còn hạn',
       'Tab Phiếu yêu cầu KHÔNG có phiếu mới', 'Người có quyền xem danh sách đăng ký nhận thông báo [DKKHG]']),
    C('Đổi thời hạn thì nút thành Gửi duyệt và tạo phiếu', 'P0', DATA, REG_BG + ['4. Chọn LH1, đổi thời hạn 60, nhập Ghi chú', '5. Bấm "Gửi duyệt"'], 'Thời hạn: 60',
      ['Khi đổi 60, nút đổi chữ thành "Gửi duyệt"', 'Toast "Đã gửi yêu cầu duyệt thời hạn đăng ký"',
       'Tab Phiếu yêu cầu có phiếu loại Đăng ký, Số ngày 60, trạng thái "Chờ TP duyệt"', 'Tab Đăng ký CHƯA có dòng mới', 'TP-1 nhận thông báo [DKKHG]']),
    C('Bỏ trống ô bắt buộc', 'P0', DATA, REG_BG + ['4. Không chọn người liên hệ, xoá thời hạn, để trống ghi chú', '5. Bấm "Đăng ký"'], '',
      ['Không gửi, báo đỏ dưới từng ô: "Vui lòng chọn người liên hệ", "Vui lòng nhập thời hạn đăng ký", "Vui lòng nhập ghi chú"']),
    C('Thời hạn không hợp lệ', 'P1', DATA, REG_BG + ['4. Nhập lần lượt 0, 1.5, 3651'], ['0', '1.5', '3651'],
      ['0 và 1.5: "Thời hạn phải là số nguyên lớn hơn 0"', '3651: "Thời hạn tối đa 3650 ngày"', 'Giữ nguyên số đã gõ, không tự sửa']),
    C('Người khác đang giữ khách thì không đăng ký được', 'P0', 'NV-B đang có đăng ký CÒN HẠN cho LH1 của KH-DN.', ['1. Đăng nhập NV-A', '2. Mở nút hành động BG-01'], '',
      ['Không có mục "Đăng ký khách hàng" (đăng ký không hợp lệ thì ẩn nút)',
       'Nếu đang mở sẵn popup khi NV-B vừa đăng ký: bấm Đăng ký báo "Không có quyền đăng ký khách hàng này!"']),
    C('Chọn người liên hệ khác thì đăng ký được', 'P1', 'NV-B đang giữ LH1 của KH-DN; LH2 chưa ai giữ.', REG_BG + ['4. Chọn LH2, nhập ghi chú, bấm Đăng ký'], '',
      ['Đăng ký thành công cho KH-DN / LH2']),
    C('Chính mình đã đăng ký còn hạn', 'P1', 'NV-A đang có đăng ký còn hạn LH1 của KH-DN; mở popup từ BG-04 cùng khách.', ['1. Chọn LH1, nhập ghi chú, bấm Đăng ký'], '',
      ['Báo "Bạn đã đăng ký khách hàng này rồi!", không tạo dòng mới']),
    C('Khách đang có phiếu Đăng ký chờ duyệt', 'P1', 'NV-B có phiếu Đăng ký (60 ngày) chờ duyệt cho LH2 của KH-DN.', REG_BG + ['4. Chọn LH2, bấm Đăng ký'], '',
      ['Báo "Khách hàng đang có yêu cầu đăng ký chờ duyệt"']),
    C('Đăng ký từ dự án TKT', 'P0', DATA, ['1. Đăng nhập NV-A', '2. ' + MENU_TKT, '3. Ở TKT-01 chọn "Đăng ký khách hàng"', '4. Giữ 30 ngày, nhập ghi chú, bấm Đăng ký'], '',
      ['Popup dòng phụ "Dự án TKT: TKT-01", khách / người liên hệ lấy theo dự án, không đổi được',
       'Đăng ký thành công, tab Đăng ký có dòng Nguồn = TKT-01']),
    C('Dự án TKT đã đóng / của người khác không có nút', 'P1', 'TKT-02 của NV-A đã "Đóng dự án"; TKT-03 của NV-B.', ['1. Đăng nhập NV-A, mở nút hành động TKT-02 và TKT-03'], '',
      ['Không có mục "Đăng ký khách hàng"']),
    C('Bấm Đăng ký liên tục 2 lần', 'P2', DATA, REG_BG + ['4. Nhập đủ, bấm "Đăng ký" 2 lần thật nhanh'], '',
      ['Chỉ tạo 1 dòng đăng ký; lúc đang gửi nút hiện "Đang gửi..."']),
]

# ================================================================== IV. GỬI DUYỆT (GIA HẠN)
EXT = ['1. Đăng nhập NV-A', '2. ' + MENU, '3. Ở dòng đăng ký KH-DN / LH1 (còn hạn, của NV-A) bấm "Gia hạn"']
G4 = [
    C('Nút Gia hạn chỉ ở đăng ký còn hạn của mình', 'P0', 'NV-A có 1 đăng ký còn hạn, 1 đăng ký hết hạn; NV-B có 1 đăng ký còn hạn.',
      ['1. Đăng nhập NV-A, xem cột Hành động 3 dòng (đăng nhập TK-Q để thấy dòng NV-B)'], '',
      ['Chỉ dòng còn hạn của NV-A có "Gia hạn"', 'Dòng hết hạn và dòng của NV-B chỉ có "Lịch sử"']),
    C('Popup Gia hạn và hạn mới dự kiến', 'P0', 'Đăng ký KH-DN / LH1 của NV-A hết hạn sau 5 ngày.', EXT + ['4. Nhập Số ngày gia hạn 30'], 'Số ngày gia hạn: 30',
      ['Popup "Gia hạn đăng ký khách hàng", dòng phụ "Khách hàng: KH-DN"', 'Hạn mới dự kiến = hạn hiện tại + 30',
       'Chú thích "Hạn chỉ đổi sau khi Ban giám đốc duyệt — yêu cầu đang chờ duyệt không giữ hạn."']),
    C('Gửi yêu cầu gia hạn', 'P0', 'Như trên.', EXT + ['4. Nhập 30 ngày, Lý do gia hạn "Khách cần thêm thời gian", bấm "Gửi duyệt"'], '',
      ['Toast "Đã gửi yêu cầu gia hạn đăng ký khách hàng"', 'Thời hạn đăng ký CHƯA đổi', 'Dòng có thêm "Đang chờ duyệt gia hạn", mất nút Gia hạn',
       'Tab Phiếu yêu cầu: phiếu Gia hạn, Số ngày 30, Hạn hiện tại / Hạn mới, "Chờ TP duyệt"']),
    C('Bỏ trống / nhập sai ô gia hạn', 'P1', 'Như trên.', EXT + ['4. Để trống cả 2 ô, bấm Gửi duyệt', '5. Nhập số ngày 0, rồi 3651'], '',
      ['"Vui lòng nhập số ngày gia hạn", "Vui lòng nhập lý do gia hạn"', '0: "Số ngày gia hạn phải là số nguyên lớn hơn 0"; 3651: "Số ngày gia hạn tối đa 3650 ngày"']),
    C('Gia hạn đăng ký sinh từ hệ thống cũ', 'P1', 'NV-A có đăng ký còn hạn tạo từ hệ thống bán hàng cũ (không có lịch sử HRM).', EXT + ['4. Gửi yêu cầu 15 ngày'], '',
      ['Gửi được như đăng ký tạo trên HRM']),
    C('Đăng ký đã hết hạn thì không gia hạn được', 'P2', 'Popup Gia hạn đang mở; đăng ký vừa qua ngày hết hạn.', ['1. Bấm Gửi duyệt'], '',
      ['Báo "Đăng ký đã hết hạn, không gia hạn được"']),
]

# ================================================================== V. DUYỆT PHIẾU
APPR = lambda who: ['1. Đăng nhập ' + who, '2. ' + MENU + ', ' + TAB_PYC, '3. Ở phiếu cần duyệt bấm "Duyệt", xác nhận']
G5 = [
    C('Trưởng phòng duyệt chuyển sang Chờ BGĐ', 'P0', 'Phiếu Đăng ký 60 ngày của NV-A (phòng KD1) đang Chờ TP duyệt.', APPR('TP-1'), '',
      ['Hộp "Xác nhận duyệt" nêu mã phiếu, loại, số ngày, khách hàng', 'Toast "Duyệt thành công"', 'Phiếu chuyển "Chờ BGĐ duyệt"', 'BGĐ-1 nhận thông báo [DKKHG]',
       'Tab Đăng ký vẫn CHƯA có dòng mới']),
    C('BGĐ duyệt phiếu Đăng ký thì tạo đăng ký', 'P0', 'Phiếu trên đang Chờ BGĐ duyệt; BGĐ-1 duyệt hôm nay.', APPR('BGĐ-1'), '',
      ['Phiếu "Đã duyệt", cột Hạn mới = hôm nay + 60', 'Tab Đăng ký có dòng mới KH-DN, Thời hạn = hôm nay + 60', 'NV-A nhận thông báo đã duyệt']),
    C('BGĐ duyệt phiếu Gia hạn', 'P0', 'Đăng ký của NV-A còn hạn tới 20/12/2026; phiếu Gia hạn 30 ngày Chờ BGĐ duyệt; duyệt ngày 10/12/2026.', APPR('BGĐ-1'), '',
      ['Thời hạn đăng ký thành 19/01/2027 (20/12/2026 + 30)', 'Dòng không còn "Đang chờ duyệt gia hạn", hiện lại nút Gia hạn']),
    C('Gia hạn duyệt sau khi đăng ký đã hết hạn', 'P1', 'Đăng ký hết hạn 05/12/2026 (phiếu gửi trước đó); BGĐ duyệt Gia hạn 10 ngày vào 08/12/2026, chưa ai đăng ký khách này.', APPR('BGĐ-1'), '',
      ['Thời hạn mới = 18/12/2026 (hôm nay + 10), đăng ký thành Còn hạn']),
    C('Trưởng phòng không quản lý phòng của phiếu', 'P0', 'TP-2 trưởng phòng KD2 có quyền TP duyệt; phiếu của NV-A (KD1) Chờ TP duyệt.', ['1. Đăng nhập TP-2, ' + TAB_PYC, '2. Xem nút hành động phiếu đó'], '',
      ['Không có nút Duyệt / Từ chối']),
    C('Chờ BGĐ thì Trưởng phòng không duyệt được nữa', 'P1', 'Phiếu đã Chờ BGĐ duyệt.', ['1. Đăng nhập TP-1, xem nút hành động phiếu'], '',
      ['Không có Duyệt / Từ chối']),
    C('2 người duyệt cùng lúc', 'P2', 'Phiếu Chờ BGĐ duyệt; BGĐ-1 và BGĐ-2 cùng mở.', ['1. BGĐ-1 duyệt', '2. BGĐ-2 bấm Duyệt (chưa tải lại)'], '',
      ['BGĐ-2 nhận báo lỗi (phiếu đã được xử lý / không ở trạng thái chờ), không tạo đăng ký thứ 2']),
    C('BGĐ duyệt Đăng ký khi người khác đã đăng ký trước', 'P1', 'Phiếu Đăng ký của NV-A cho KH-CN Chờ BGĐ; trong lúc chờ NV-B đăng ký KH-CN ở hệ thống cũ (còn hạn).', APPR('BGĐ-1'), '',
      ['Báo "Không có quyền đăng ký khách hàng này!"', 'Phiếu giữ "Chờ BGĐ duyệt" để Từ chối']),
    C('BGĐ duyệt Gia hạn khi đăng ký đã bị hủy', 'P2', 'Phiếu Gia hạn Chờ BGĐ; đăng ký gốc vừa bị hủy ở hệ thống cũ.', APPR('BGĐ-1'), '',
      ['Báo "Đăng ký đã bị hủy, vui lòng từ chối yêu cầu"', 'Phiếu giữ nguyên trạng thái chờ']),
]

# ================================================================== VI. KHÔNG DUYỆT PHIẾU (TỪ CHỐI)
G6 = [
    C('Trưởng phòng từ chối', 'P0', 'Phiếu Gia hạn của NV-A Chờ TP duyệt.', ['1. Đăng nhập TP-1, ' + TAB_PYC, '2. Bấm "Từ chối", nhập lý do, bấm xác nhận'], 'Lý do: Chưa đủ căn cứ',
      ['Popup "Từ chối phiếu yêu cầu", dòng phụ là mã phiếu', 'Toast "Từ chối thành công"', 'Phiếu "Từ chối", NV-A nhận thông báo',
       'Đăng ký giữ nguyên hạn cũ, hiện lại nút Gia hạn']),
    C('Từ chối bắt buộc lý do', 'P0', 'Đang mở popup Từ chối.', ['1. Để trống lý do, bấm xác nhận'], '',
      ['Báo đỏ "Vui lòng nhập lý do từ chối", không gửi']),
    C('BGĐ từ chối phiếu Đăng ký', 'P1', 'Phiếu Đăng ký Chờ BGĐ duyệt.', ['1. Đăng nhập BGĐ-1, Từ chối có lý do'], '',
      ['Phiếu "Từ chối", không sinh dòng đăng ký', 'NV-A gửi lại được phiếu / đăng ký mới cho khách đó']),
]

# ================================================================== VII. LỊCH SỬ THAY ĐỔI
G7 = [
    C('Lịch sử đăng ký đủ các bước', 'P0', 'Đăng ký KH-DN của NV-A: đăng ký mặc định, sau đó gia hạn 30 ngày được TP-1, BGĐ-1 duyệt.',
      ['1. Ở tab Đăng ký bấm "Lịch sử" dòng đó'], '',
      ['Popup "Lịch sử đăng ký khách hàng"', 'Có: Đăng ký (ai, lúc nào, nguồn, thời hạn), gửi yêu cầu gia hạn, TP duyệt, BGĐ duyệt, thay đổi hạn (cũ sang mới)']),
    C('Lịch sử đăng ký từ hệ thống cũ', 'P1', 'Đăng ký tạo ở hệ thống bán hàng cũ, chưa thao tác gì trên HRM.', ['1. Bấm "Lịch sử" dòng đó'], '',
      ['Hiện 1 dòng ghi đăng ký tạo từ hệ thống bán hàng cũ, theo ngày đăng ký và người đăng ký']),
    C('Lịch sử phiếu yêu cầu', 'P1', 'Phiếu bị BGĐ từ chối.', ['1. Ở tab Phiếu yêu cầu bấm "Lịch sử"'], '',
      ['Popup "Lịch sử phiếu yêu cầu": tạo phiếu, TP duyệt, BGĐ từ chối kèm lý do']),
]

# ================================================================== VIII. XEM CHI TIẾT PHIẾU YÊU CẦU
G8 = [
    C('Xem chi tiết phiếu', 'P0', 'Phiếu Gia hạn Chờ TP duyệt.', ['1. ' + TAB_PYC + ', bấm "Xem"'], '',
      ['Popup "Phiếu yêu cầu <mã>": Loại yêu cầu, Khách hàng (mã và tên), Người liên hệ, số ngày, hạn, ghi chú, người tạo, trạng thái']),
    C('Nút trong popup theo quyền', 'P1', 'Như trên.', ['1. TP-1 mở Xem', '2. NV-A mở Xem'], '',
      ['TP-1: có Duyệt, Lịch sử, Từ chối, Đóng', 'NV-A: chỉ Lịch sử, Đóng']),
]

# ================================================================== IX. IN PHIẾU
G9 = [
    C('In danh sách tab Đăng ký theo bộ lọc', 'P1', 'TK-Q đang lọc Còn hạn.', ['1. Bấm "In danh sách"'], '',
      ['Mở xem trước "Danh sách đăng ký khách hàng", đúng các dòng đang lọc, đúng các cột đang hiện']),
    C('In danh sách tab Phiếu yêu cầu', 'P2', 'TK-Q đang lọc Chờ BGĐ duyệt.', ['1. ' + TAB_PYC + ', bấm "In danh sách"'], '',
      ['Bản xem trước "Danh sách phiếu yêu cầu đăng ký khách hàng", đúng phiếu đang lọc']),
]

# ================================================================== X. TÙY CHỈNH CỘT
G10 = [
    C('Ẩn cột rồi lưu, giữ sau F5', 'P0', 'TK-Q đang ở tab Đăng ký.', ['1. Bấm Cấu hình cột, bỏ tích Ghi chú, Khu vực kinh doanh, Lưu', '2. Nhấn F5'], '',
      ['Bảng không còn 2 cột đó, F5 vẫn giữ', 'STT, Khách hàng đăng ký, Hành động là cột khóa, không bỏ tích được']),
    C('Kéo thả đổi thứ tự cột', 'P1', 'Đang mở Cấu hình cột.', ['1. Kéo Nguồn lên sau Khách hàng đăng ký, Lưu'], '',
      ['Cột Nguồn đứng ngay sau Khách hàng đăng ký']),
    C('Cấu hình riêng mỗi tab', 'P2', 'Đã ẩn Ghi chú ở tab Đăng ký.', ['1. ' + TAB_PYC + ', mở Cấu hình cột'], '',
      ['Tab Phiếu yêu cầu có danh sách cột riêng, cột "Ghi chú / Lý do" vẫn tích']),
]

# ================================================================== XI. XUẤT DANH SÁCH EXCEL
G11 = [
    C('Xuất Excel tab Đăng ký theo bộ lọc', 'P0', 'TK-Q lọc Còn hạn.', ['1. Bấm Xuất Excel, chọn trường, Xuất file', '2. Mở file'], '',
      ['File chỉ gồm dòng Còn hạn, đủ mọi trang', 'Các trường mới (Tỉnh/TP, Khu vực kinh doanh, Nguồn, Trạng thái) chọn được và ra đúng giá trị']),
    C('Xuất Excel tab Phiếu yêu cầu', 'P1', 'TK-Q.', ['1. ' + TAB_PYC + ', Xuất Excel, chọn đủ trường'], '',
      ['Toast "Xuất Excel thành công"', 'File có: Mã phiếu, Loại yêu cầu, Khách hàng, Người liên hệ, Nguồn, Số ngày, Hạn hiện tại, Hạn mới, Ghi chú / Lý do, '
       'Trạng thái, Lý do từ chối, Người tạo, Ngày tạo']),
    C('Người chỉ xem của mình xuất ra đúng phạm vi', 'P1', 'TK-Z có 3 đăng ký.', ['1. Đăng nhập TK-Z, Xuất Excel'], '',
      ['File đúng 3 dòng của TK-Z']),
]

# ================================================================== XII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
G12 = [
    C('Đăng ký còn hạn chặn người khác chọn khách', 'P0', 'NV-B đang giữ đăng ký còn hạn KH-CN.', ['1. Đăng nhập NV-A, tạo Meeting / Dự án TKT với KH-CN, Lưu'], '',
      ['Báo ' + LOCK + ', không lưu được']),
    C('Phiếu Đăng ký chờ duyệt KHÔNG giữ khách', 'P0', 'NV-A có phiếu Đăng ký KH-CN Chờ TP duyệt, chưa có dòng đăng ký.', ['1. Đăng nhập NV-B, tạo Meeting với KH-CN, Lưu'], '',
      ['Lưu được (khách chỉ bị giữ khi đăng ký có hiệu lực)']),
    C('Nhắc sắp hết hạn trước 3 ngày', 'P1', 'Đăng ký của NV-A hết hạn sau đúng 3 ngày; tác vụ nhắc hằng ngày đã chạy.', ['1. Đăng nhập NV-A, xem chuông thông báo'], '',
      ['Có thông báo [DKKHG] nhắc đăng ký sắp hết hạn, mỗi mốc hạn chỉ báo 1 lần', 'Bấm mở đúng đăng ký, có popup Gia hạn']),
    C('Cấu hình thời hạn và số ngày nhắc', 'P1', 'Tài khoản có quyền cấu hình.', ['1. Vào Khai quy chế - Cấu hình, tab Báo giá - Hợp đồng', '2. Đổi "Thời gian đăng ký khách hàng" = 45, lưu', '3. Mở popup Đăng ký ở BG-01'], '',
      ['Có ô "Thông báo hết hạn đăng ký khách hàng" (ngày), mặc định 3', 'Popup điền sẵn 45; chú thích ghi "Khác 45 ngày..."',
       'Đăng ký cũ giữ nguyên thời hạn đã có']),
]

# ================================================================== XIII. PHÂN QUYỀN
G13 = [
    C('Không có quyền xem: vẫn vào được, chỉ thấy của mình', 'P0', 'TK-Z không có quyền xem, có 3 đăng ký và 1 phiếu.', ['1. Đăng nhập TK-Z', '2. ' + MENU, '3. Xem 2 tab'], '',
      ['Mục menu hiện, mở được màn', 'Tab Đăng ký: đúng 3 dòng của TK-Z', 'Tab Phiếu: chỉ phiếu của TK-Z']),
    C('Quyền xem tất cả', 'P0', 'TK-Q quyền "%s".' % Q_ALL, ['1. Đăng nhập TK-Q, mở màn'], '',
      ['Thấy đăng ký của mọi phòng, mọi công ty; có ô lọc Người đăng ký']),
    C('Quyền xem mức Phòng ban', 'P0', 'TK-PB quyền "%s" mức Phòng ban, quản lý phòng KD1.' % Q_SCOPE, ['1. Đăng nhập TK-PB, mở màn'], '',
      ['Chỉ thấy đăng ký có người đăng ký thuộc KD1 (và của chính mình), không thấy KD2']),
    C('Quyền xem mức Công ty / Tổng công ty', 'P1', 'TK-CT quyền "%s" mức Công ty; TK-TCT mức Tổng công ty.' % Q_SCOPE, ['1. Lần lượt đăng nhập 2 tài khoản, mở màn'], '',
      ['Mức Công ty: đăng ký của người đăng ký cùng công ty đang làm việc', 'Mức Tổng công ty: mọi công ty']),
    C('Không có quyền duyệt thì không có nút Duyệt', 'P0', 'NV-B không có quyền TP / BGĐ duyệt; có phiếu Chờ TP duyệt của mình.', ['1. Đăng nhập NV-B, ' + TAB_PYC], '',
      ['Phiếu chỉ có Xem, Lịch sử']),
    C('BGĐ khác công ty không duyệt được', 'P1', 'BGĐ-2 có quyền BGĐ duyệt nhưng đang làm việc ở công ty khác phiếu.', ['1. Đăng nhập BGĐ-2, ' + TAB_PYC], '',
      ['Không thấy nút Duyệt / Từ chối ở phiếu đó']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', G2),
    ('THÊM MỚI (ĐĂNG KÝ KHÁCH HÀNG)', G3),
    ('GỬI DUYỆT (GIA HẠN)', G4),
    ('DUYỆT PHIẾU', G5),
    ('KHÔNG DUYỆT PHIẾU (TỪ CHỐI)', G6),
    ('LỊCH SỬ THAY ĐỔI', G7),
    ('XEM CHI TIẾT PHIẾU YÊU CẦU', G8),
    ('IN PHIẾU', G9),
    ('TÙY CHỈNH CỘT', G10),
    ('XUẤT DANH SÁCH EXCEL', G11),
    ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', G12),
    ('PHÂN QUYỀN', G13),
]

if __name__ == '__main__':
    build_chuan(OUT, 'Trang tính1', TEN + ' - Cập nhật ngày ' + NGAY, MODULE, DESCRIPTION_BLOCK, sections(GROUPS), loai='phieu')
    print(' · '.join('%s %d' % (t, len(c)) for t, c in GROUPS), '· tổng', sum(len(c) for _, c in GROUPS))
