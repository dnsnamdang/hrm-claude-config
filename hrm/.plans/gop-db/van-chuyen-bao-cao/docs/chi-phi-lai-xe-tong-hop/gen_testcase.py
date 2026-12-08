# -*- coding: utf-8 -*-
"""Testcase "Báo cáo tổng hợp chi phí vận chuyển theo lái xe" — KHUÔN CHUẨN skill testcase-documenter
(tc_chuan.build_chuan, loai='bao_cao'). Khuôn: van-chuyen-bao-cao/docs/hieu-qua-gop-xe/gen_testcase.py (đợt 4 đã duyệt).
Case chung (phân trang, kỳ, popup, cột, quyền) ở _tc_trp.py (bản chép, sửa theo khung DriverCostReportPage).
Không có TC cũ cho màn này. Số liệu mẫu: dev-hrm 08/12/2026 (capture.js).
Chạy: python gen_testcase.py ; rồi check_tc.py <file> bao_cao (phải 0 lỗi)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _tc_trp import _sach, C, sections, dem, build_chuan, pt_chung, ky_chung, popup_chung, cot_chung, pq_chung  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

NGAY = '08/12/2026'
TEN = 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe'
MODULE = 'BC tổng hợp chi phí vận chuyển theo lái xe'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)
MENU = 'Vào phân hệ Vận chuyển > Báo cáo vận chuyển > bấm "Báo cáo tổng hợp chi phí vận chuyển theo lái xe"'
LOC = 'Chọn Kỳ = Năm nay (năm 2026)'
TY = 'Tài khoản TK-SA (quyền Xem báo cáo vận chuyển mức Tổng công ty); năm 2026 trên môi trường thử có 1.802 chuyến, 14 lái xe.'
Q = '"Xem báo cáo vận chuyển"'
TE = 'Nguyễn Văn Tế'


def L_(*lines):
    return '\n'.join(lines)


M = {
    'ten': TEN, 'menu': MENU, 'url': '/transport/driver-cost-reports/summary', 'loc': LOC,
    'dv': 'lái xe', 'loc_nhieu': 'Chọn Kỳ = Năm nay, ô Số dòng/trang = 10',
    'nhieu_trang': 'Tài khoản TK-SA; kỳ Năm nay có 14 lái xe (2 trang khi 10 dòng/trang).',
    'doi_loc': 'Chọn 1 công ty ở ô Công ty',
    'thu_tu': 'lái xe theo họ tên A → Z',
    'tong_ghi_chu': 'N chỉ đếm số lái xe có chuyến theo bộ lọc',
    'stt_con': 'Bảng chỉ có 1 cấp (không có dòng con)',
    'co_capbung': False,
    'theo': 'theo ngày hạch toán', 'ngay_loc': 'ngày hạch toán',
    'bien_ngay': 'Có phiếu hạch toán TPV_HTCXCH_01512 (lái xe Nguyễn Văn Tế) có ngày hạch toán xác định (đọc ở báo cáo chi tiết).',
    'loc_nhieu_o': 'Kỳ Năm nay, Công ty, Nhân viên',
    'man_khac': 'Vận chuyển > Báo cáo vận chuyển > Báo cáo chi tiết chuyến xe',
    'popup_mo': LOC + ', bấm số 19 ở cột Số chuyến dòng ' + TE, 'popup_dv': 'chuyến',
    'pre_popup': TY, 'pre_0': 'Kỳ Tháng này trên môi trường thử chỉ có 1 chuyến xe khác (ô Chuyến xe chở hàng bằng 0).',
    'popup_kw': 'vinh', 'popup_fields': 'tên / mã lái xe, phiếu hạch toán, chuyến xe, tuyến đường, xe chạy thực tế',
    'popup_empty': 'Không có chuyến xe nào khớp bộ lọc.', 'popup_filter': 'Loại chuyến', 'popup_sort': 'Cộng',
    'list_title': 'DANH SÁCH CHUYẾN XE THEO LÁI XE', 'list_file': 'danh_sach_chuyen_xe_theo_lai_xe_yyyymmdd.xlsx',
    'popup_xl_noi_dung': 'File tải ngay (không qua cửa sổ chọn cột), gồm đúng các dòng của ô số (+ ô tìm, ô lọc của popup), đủ 19 cột chi tiết (Lái xe, Thời gian, Phiếu hạch toán, Loại chuyến, …, 5 khoản chi phí, Cộng, 4 cột km), có dòng "N chuyến · Cộng: X VND · KM định mức: … · KM thực chạy: …"',
    'cot_ds': 'STT, Lái xe, Số chuyến, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
    'cot_n': '13', 'cot_khoa': 'Lái xe', 'cot_an': 'Công tác phí', 'cot_keo': 'Cộng',
    'quyen_ten': 'quyền ' + Q, 'quyen_cao': 'quyền ' + Q + ' mức Tổng công ty',
    'pre_url_cty': 'Tài khoản TK-CT (mức Công ty, công ty A); biết mã công ty B.',
}

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: tổng hợp chi phí vận chuyển (Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường) và quãng đường của từng lái xe trong kỳ.',
        'Chức năng: Xem báo cáo (bấm tên lái xe mở báo cáo chi tiết), Tìm kiếm / lọc, Xem danh sách chuyến xe (popup), Tùy chỉnh cột, Xuất Excel, In.',
        'Đường vào: ' + MENU + '.')),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Bút toán của phiếu hạch toán chuyến xe chở hàng / chuyến xe khác có GẮN NHÂN VIÊN (lái xe), thuộc 1 trong 5 khoản Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, ngày hạch toán trong kỳ.',
        '1 "chuyến" = 1 phiếu hạch toán của 1 lái xe (phiếu có 2 lái xe tính 2 chuyến).',
        'Bảng 1 cấp: dòng TỔNG -> mỗi lái xe 1 dòng (STT 1, 2, 3…).',
        '13 cột: STT | Lái xe | Số chuyến | Công lái xe | Xăng xe | Chi phí khác | Công tác phí | Vé cầu đường | Cộng | KM định mức | KM thực chạy | Chênh lệch (KM) | % Chênh lệch.',
        'Khối tổng hợp: Chuyến xe (Tất cả chuyến, Chuyến xe chở hàng, Chuyến xe khác), Chi phí (từng khoản), Quãng đường.')),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Bút toán không gắn nhân viên (lái xe).',
        '-  Bút toán thuộc khoản khác ngoài 5 khoản trên.',
        '-  Bút toán có ngày hạch toán ngoài kỳ.',
        '-  Bút toán ngoài phạm vi quyền của người xem.',
        '-  Công tác phí vẫn hiện ở cột riêng nhưng KHÔNG cộng vào cột Cộng.')),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô Kỳ lọc theo NGÀY HẠCH TOÁN của bút toán: Tuần này / Tháng này (mặc định) / Tháng trước / Năm nay / Tuỳ chọn (Từ ngày → Đến ngày, tính cả 2 đầu).',
        'Cột "Thời gian" trong popup là ngày cập nhật phiếu hạch toán — có thể khác ngày dùng để lọc kỳ.')),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Cấp 0: dòng TỔNG. Cấp 1: lái xe (phân trang theo lái xe, mặc định 10, họ tên A → Z). Không có dòng con, không có ô chọn cấp bung.',
        'Bấm tên lái xe mở Báo cáo chi tiết chi phí vận chuyển theo lái xe ở tab mới (giữ Kỳ, Công ty). Bảng chính không sắp xếp theo cột.')),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Dòng lái xe = cộng các bút toán của lái xe; dòng TỔNG = cộng mọi lái xe (mọi trang).',
        '-  Phiếu có 2 lái xe: km của chuyến tính cho cả 2 lái xe (dòng TỔNG cộng km 2 lần).',
        '-  % Chênh lệch dòng lái xe / TỔNG tính lại trên tổng km, KHÔNG cộng dồn %.')),
    ('7. Phân quyền cấp', L_(
        'Màn không chặn quyền vào; mọi người đăng nhập đều mở được và dùng mọi nút. Quyền "Xem báo cáo vận chuyển" — mức: Công ty / Tổng công ty — chỉ mở rộng phạm vi:',
        '-  Mức Tổng công ty: mọi công ty; ô Công ty mở.',
        '-  Mức Công ty: bút toán có lái xe thuộc công ty của người xem; ô Công ty khoá.',
        '-  Không quyền: bút toán do chính người xem lập; ô Công ty khoá.')),
    ('8. Cách tính các ô thống kê', L_(
        'Mỗi khoản = tổng tiền bút toán đúng khoản. Cộng = Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường (không gồm Công tác phí).',
        'KM định mức = km tuyến × 2 nếu 2 chiều (chuyến xe khác không tuyến: km nhập trên chuyến). KM thực chạy = km kết thúc − km bắt đầu. Chênh lệch = thực chạy − định mức. % = Chênh lệch ÷ KM định mức × 100.',
        'Ô "Chuyến xe chở hàng" / "Chuyến xe khác" = số chuyến theo loại phiếu + tiền Cộng của nhóm. Chân bảng "Hiển thị a–b / N lái xe".')),
    ('9. Ghi chú đọc bảng', L_(
        '-  Số dạng 1,234,567 (tối đa 2 số lẻ); dòng TỔNG số 0 in "0" chữ nhạt; dòng lái xe tiền bằng 0 để trống; popup Cộng bằng 0 để trống.',
        '-  Bản in / Excel đánh STT lái xe I, II, III… và in "0" ở ô bằng 0 (khác màn hình).',
        '-  KM thực chạy có thể rất lớn / âm do km trên chuyến nhập sai — không phải lỗi báo cáo.',
        'Dữ liệu mẫu (môi trường thử 08/12/2026): năm 2026 = 1.802 chuyến (1.710 chuyến xe chở hàng, 92 chuyến xe khác), 14 lái xe, Cộng 559,786,986; ' + TE + ' 19 chuyến, Cộng 6,476,109.',
        'TK-SA (mức Tổng công ty), TK-CT (mức Công ty, công ty A), NV-A (không quyền, lập bút toán của 1 số chuyến).')),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn hình từ menu', 'P0', 'Tài khoản bất kỳ đã đăng nhập.', ['1. Đăng nhập', '2. ' + MENU], '',
      ['Tiêu đề trang "Báo cáo tổng hợp chi phí vận chuyển theo lái xe" có icon (i); rê chuột hiện mục đích báo cáo',
       'Nhóm Báo cáo vận chuyển có đủ 6 mục, mục đầu là "Báo cáo tổng hợp chi phí vận chuyển theo lái xe"',
       'Báo cáo tự tải theo Kỳ "Tháng này"']),
    C('Bố cục khu vực lọc và các nút', 'P1', 'Đang mở màn.', ['1. Quan sát khu vực lọc'], '',
      ['Tiêu đề "Bộ lọc báo cáo tổng hợp chi phí vận chuyển theo lái xe" + icon (i)', 'Ô Kỳ, Công ty, Nhân viên; nút Tìm kiếm, Xóa lọc',
       'Cụm nút góc phải theo thứ tự: Cấu hình cột hiển thị (biểu tượng cột), In báo cáo, Xuất Excel', 'Màn không có nút Thêm / Sửa / Xóa']),
    C('Khối tổng hợp đầu trang', 'P0', TY, ['1. ' + LOC, '2. Quan sát khối tổng hợp'], '',
      ['Dòng "Kỳ năm 2026 (theo ngày hạch toán) · 1,802 chuyến · 14 lái xe · Cộng 559,786,986"',
       'Khối CHUYẾN XE: góc phải "Cộng 559,786,986"; Tất cả chuyến 1,802; Chuyến xe chở hàng 1,710 (520,192,220); Chuyến xe khác 92 (39,594,766)',
       'Khối CHI PHÍ "5 khoản": Công lái xe 182,340,700; Xăng xe 308,682,168; Chi phí khác 9,534,600; Công tác phí 25,641,000; Vé cầu đường 59,229,518',
       'Khối QUÃNG ĐƯỜNG: KM định mức 114,218 km, KM thực chạy -6,331,182 km, Chênh lệch -6,445,400 km, % Chênh lệch -5,643.07%']),
    C('Ô trong khối tổng hợp bằng 0 thì ẩn', 'P2', 'Kỳ Tháng trước trên môi trường thử chỉ có 1 chuyến xe chở hàng, không có Công tác phí, Vé cầu đường, km chênh lệch 0.',
      ['1. Chọn Kỳ = Tháng trước'], '',
      ['Không hiện ô Chuyến xe khác', 'Khối Chi phí ghi "3 khoản", không có ô Công tác phí, Vé cầu đường',
       'Khối Quãng đường chỉ có KM định mức, KM thực chạy (ẩn Chênh lệch, % Chênh lệch)']),
    C('Thu gọn / mở rộng khối tổng hợp', 'P2', 'Đang xem báo cáo.', ['1. Bấm "Thu gọn"', '2. Bấm "Mở rộng"'], '',
      ['Bước 1: chỉ còn dòng kỳ, các khối số ẩn', 'Bước 2: hiện lại đủ khối']),
    C('Kiểm tra đủ các cột của bảng', 'P0', 'Đang mở màn.', ['1. Đọc tiêu đề bảng từ trái sang phải'], '',
      ['STT | Lái xe | Số chuyến | Công lái xe | Xăng xe | Chi phí khác | Công tác phí | Vé cầu đường | Cộng | KM định mức | KM thực chạy | Chênh lệch (KM) | % Chênh lệch',
       'Cột Cộng và 4 cột km có icon (i); tiêu đề cột số canh phải', 'Bảng rộng hơn màn hình thì có thanh cuộn ngang']),
    C('Nội dung icon (i) của tiêu đề cột', 'P2', 'Đang mở màn.', ['1. Rê chuột vào icon (i) của cột Cộng, % Chênh lệch'], '',
      ['Cộng: "CỘNG • Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường • KHÔNG gồm Công tác phí …"',
       '% Chênh lệch: "Chênh lệch ÷ KM định mức × 100 • Dòng lái xe / TỔNG tính trên tổng km, không cộng dồn %"']),
    C('Bảng có số liệu: dòng TỔNG và dòng lái xe', 'P0', TY, ['1. ' + LOC], '',
      ['Dòng đầu: STT "TỔNG", nền cam, cột tên ghi "LÁI XE" có icon (i); Số chuyến 1,802 gạch chân',
       'Dòng lái xe STT 1, 2, 3…; tên lái xe dạng liên kết kèm mã nhân viên; Số chuyến dạng "19 chuyến"',
       'Không có ô chọn cấp bung, không có mũi tên thu / bung']),
    C('Bấm tên lái xe mở báo cáo chi tiết', 'P0', TY, ['1. ' + LOC, '2. Bấm tên ' + TE], '',
      ['Mở tab mới "Báo cáo chi tiết chi phí vận chuyển theo lái xe", Kỳ Năm nay, ô Nhân viên = "41410781 - Nguyễn Văn Tế"',
       'Báo cáo chi tiết có "19 chuyến · 1 lái xe · Cộng 6,476,109" = dòng ' + TE + ' trên báo cáo này', 'Tab báo cáo gốc giữ nguyên']),
    C('Mở báo cáo chi tiết giữ khoảng ngày Tuỳ chọn và công ty', 'P1', 'Tài khoản TK-SA.',
      ['1. Chọn Kỳ Tuỳ chọn 01/03/2026 - 31/05/2026, chọn 1 công ty', '2. Bấm tên 1 lái xe'], '',
      ['Tab mới có Kỳ Tuỳ chọn đúng 01/03/2026 - 31/05/2026, đúng công ty, đúng lái xe', 'Số liệu bằng dòng lái xe đó ở báo cáo tổng hợp']),
    C('Không có dữ liệu', 'P1', 'Kỳ Tuỳ chọn không có chuyến nào (vd 01/01/2020 - 02/01/2020).', ['1. Chọn Kỳ Tuỳ chọn với khoảng ngày trên'], '',
      ['Bảng hiện "Không có chuyến xe nào khớp bộ lọc."', 'Dòng TỔNG và khối tổng hợp hiện 0, khối Chi phí ẩn', 'Số 0 không bấm được']),
    C('Lái xe không tìm được tên', 'P2', 'Có bút toán gắn nhân viên đã bị xoá hồ sơ.', ['1. Chọn kỳ có bút toán đó'], '',
      ['Dòng lái xe ghi "Nhân viên #<số>"', 'Số liệu vẫn được cộng vào dòng TỔNG']),
    C('Thời gian tải báo cáo', 'P1', TY, ['1. Chọn Kỳ = Năm nay', '2. Bấm giờ đến khi bảng hiện số'], '',
      ['Báo cáo hiện dưới 3 giây (môi trường thử dưới 1 giây)', 'Trong lúc tải bảng mờ đi, không trắng màn']),
    C('Lỗi tải báo cáo giữ số liệu cũ', 'P2', 'Đang xem báo cáo có số; mạng chập chờn.', ['1. Ngắt mạng', '2. Đổi Kỳ'], '',
      ['Báo lỗi (vd "Không tải được báo cáo. Vui lòng thử lại.")', 'Bảng giữ số liệu cũ, không trắng màn; có mạng lại bấm Tìm kiếm thì tải bình thường']),
] + pt_chung(dict(M, loc=LOC))

# ================================================================== II. TÌM KIẾM & LỌC
G2 = ky_chung(M) + [
    C('Lọc theo Công ty', 'P0', TY, ['1. ' + LOC, '2. Chọn Công ty "CN HẢI PHÒNG - CÔNG TY CP CÔNG NGHỆ THIẾT BỊ TÂN PHÁT"'], '',
      ['Báo cáo tự tải lại, chỉ còn 2 lái xe Đồng Xuân Thạch (32010778, 32210779)', 'Dòng kỳ: "235 chuyến · 2 lái xe · Cộng 52,336,480"',
       'Danh sách ô Công ty gồm các công ty đang hoạt động']),
    C('Đổi Công ty thì ô Nhân viên bị xoá và nạp lại', 'P1', TY, ['1. ' + LOC + ', chọn Nhân viên ' + TE, '2. Chọn 1 công ty', '3. Mở ô Nhân viên'], '',
      ['Bước 2: ô Nhân viên về trống, báo cáo tải theo công ty mới', 'Bước 3: danh sách chỉ còn nhân viên của công ty đã chọn, dạng "Mã - Họ tên"']),
    C('Lọc theo Nhân viên', 'P0', TY, ['1. ' + LOC, '2. Chọn Nhân viên "41410781 - Nguyễn Văn Tế"'], '',
      ['Chỉ còn 1 dòng ' + TE, 'Dòng kỳ: "19 chuyến · 1 lái xe · Cộng 6,476,109"', 'Ô Nhân viên gõ được để tìm, có nút × xoá']),
    C('Lọc Nhân viên không phải lái xe', 'P2', TY, ['1. ' + LOC, '2. Chọn 1 nhân viên văn phòng không có chuyến'], '',
      ['"Không có chuyến xe nào khớp bộ lọc."', 'Khối tổng hợp toàn 0']),
    C('Lọc kết hợp Kỳ + Công ty + Nhân viên', 'P0', 'Tài khoản TK-SA.', ['1. Kỳ Năm nay', '2. Chọn công ty CN Hải Phòng', '3. Chọn Nhân viên Đồng Xuân Thạch 32010778'], '',
      ['Chỉ còn 1 dòng, 185 chuyến, Cộng 42,481,571', 'Bỏ ô Nhân viên (×) thì hiện lại 2 lái xe của công ty']),
    C('Bấm Tìm kiếm tải lại theo bộ lọc hiện tại', 'P2', 'Đang xem báo cáo.', ['1. Ở trang 2, bấm Tìm kiếm'], '',
      ['Báo cáo tải lại từ trang 1, cùng bộ lọc; số liệu mới nhất (nếu vừa có phiếu được hạch toán thêm)']),
]

# ================================================================== III. SỐ LIỆU BÁO CÁO
PRE_HT = 'Phiếu hạch toán mẫu HT-1 (chuyến xe chở hàng, ngày hạch toán 15/10/2026, 1 lái xe LX-1): tuyến 30 km 2 chiều, km bắt đầu 1,000, km kết thúc 1,064; bút toán gắn LX-1: Công lái xe 50,000, Xăng xe 27,278, Chi phí khác 5,000, Công tác phí 20,000, Vé cầu đường 10,000.'
G3 = [
    C('Cột Số chuyến đếm phiếu hạch toán của lái xe', 'P0', TY, ['1. ' + LOC, '2. Bấm số chuyến của ' + TE + ', đếm dòng popup'], '',
      [TE + ': 19 chuyến = 19 dòng popup, mỗi dòng 1 phiếu hạch toán khác nhau']),
    C('Các cột khoản chi phí lấy đúng khoản của bút toán', 'P0', PRE_HT, ['1. Lọc kỳ chứa HT-1, Nhân viên LX-1', '2. Đọc dòng LX-1'], '',
      ['Công lái xe 50,000; Xăng xe 27,278; Chi phí khác 5,000; Công tác phí 20,000; Vé cầu đường 10,000 (chỉ tính HT-1 nếu LX-1 không có phiếu khác trong kỳ)']),
    C('Cộng không gồm Công tác phí', 'P0', TY, ['1. ' + LOC, '2. Đọc dòng Hoàng Văn Hà'], '',
      ['Cộng = 14,683,500 + 26,070,135 + 1,957,800 + 12,984,339 = 55,695,774', 'Công tác phí 4,660,000 KHÔNG cộng vào']),
    C('KM định mức tính theo tuyến × 2 chiều', 'P0', PRE_HT, ['1. Lọc kỳ chứa HT-1, Nhân viên LX-1', '2. Bấm số chuyến, đọc dòng HT-1'], '',
      ['KM định mức của HT-1 = 30 × 2 = 60', 'Chuyến 1 chiều thì KM định mức = km tuyến']),
    C('KM định mức chuyến xe khác không có tuyến', 'P1', 'Chuyến xe khác HT-2 không chọn tuyến, km nhập trên chuyến 45, 1 chiều, đã hạch toán có bút toán gắn lái xe.', ['1. Lọc kỳ chứa HT-2, mở popup'], '',
      ['KM định mức của HT-2 = 45', 'Cột Tuyến đường ghi "<điểm đi> - <điểm đến>"']),
    C('KM thực chạy và Chênh lệch', 'P0', PRE_HT, ['1. Mở popup có HT-1'], '',
      ['KM thực chạy = 1,064 - 1,000 = 64', 'Chênh lệch (KM) của HT-1 = 64 - 60 = 4; % Chênh lệch = 6.67%']),
    C('% Chênh lệch tính trên tổng km, không cộng dồn', 'P0', TY, ['1. ' + LOC, '2. Đọc dòng Lê Văn Trình và dòng TỔNG'], '',
      ['Lê Văn Trình: 543 ÷ 9,536 × 100 = 5.69%', 'Dòng TỔNG: -6,445,400 ÷ 114,218 × 100 = -5,643.07% (KHÔNG phải tổng % các lái xe)']),
    C('% Chênh lệch để trống khi KM định mức bằng 0', 'P2', 'Có lái xe trong kỳ có tổng KM định mức = 0.', ['1. Chọn kỳ có lái xe đó'], '',
      ['Ô % Chênh lệch của lái xe để trống (không in 0%, không báo lỗi chia 0)']),
    C('Phiếu có 2 lái xe ra 2 chuyến', 'P1', 'Phiếu HT-3 có bút toán gắn lái xe LX-1 (Công lái xe 100,000) và LX-2 (Công lái xe 80,000); tuyến 50 km 1 chiều.', ['1. Chọn kỳ chứa HT-3'], '',
      ['LX-1 và LX-2 mỗi người +1 chuyến; Công lái xe lần lượt 100,000 và 80,000', 'KM định mức 50 tính cho CẢ 2 lái xe (dòng TỔNG cộng 100)', 'Ô Tất cả chuyến tăng 2']),
    C('Bút toán không gắn lái xe không lên báo cáo', 'P1', 'Phiếu HT-4 trong kỳ có bút toán Xăng xe 40,000 KHÔNG gắn nhân viên.', ['1. Chọn kỳ chứa HT-4, đọc khối Chi phí'], '',
      ['Khoản 40,000 không được cộng vào Xăng xe', 'Nếu HT-4 không có bút toán nào gắn lái xe thì không có trong popup Tất cả chuyến']),
    C('Dòng TỔNG bằng tổng các lái xe, không theo trang', 'P0', TY, ['1. ' + LOC + ', Số dòng/trang 10', '2. Cộng Số chuyến các lái xe ở cả 2 trang', '3. Sang trang 2'], '',
      ['Tổng = 1,802 = Số chuyến dòng TỔNG', 'Chuyển trang không làm đổi dòng TỔNG và khối tổng hợp']),
    C('Khối tổng hợp khớp dòng TỔNG', 'P0', TY, ['1. ' + LOC, '2. So khối tổng hợp với dòng TỔNG'], '',
      ['Tất cả chuyến = Số chuyến dòng TỔNG = Chuyến xe chở hàng + Chuyến xe khác (1,802 = 1,710 + 92)',
       'Cộng ở khối Chuyến xe = 520,192,220 + 39,594,766 = 559,786,986 = cột Cộng dòng TỔNG', 'Từng khoản ở khối Chi phí = cột tương ứng dòng TỔNG']),
    C('Kỳ theo ngày hạch toán, không theo ngày tạo / ngày cập nhật', 'P1', 'Phiếu HT-5: tạo 30/09/2026, ngày hạch toán 02/10/2026.', ['1. Kỳ Tuỳ chọn 01/09/2026 - 30/09/2026', '2. Kỳ Tuỳ chọn 01/10/2026 - 31/10/2026'], '',
      ['HT-5 KHÔNG có ở kỳ tháng 9, CÓ ở kỳ tháng 10', 'Cột Thời gian trong popup là ngày cập nhật phiếu, có thể khác ngày hạch toán']),
    C('Thứ tự lái xe', 'P2', TY, ['1. ' + LOC], '',
      ['Lái xe xếp theo họ tên A → Z (Đồng Xuân Thạch, Hoàng Văn Hà, Lê Văn Trình, Nguyễn Cảnh Lính…)', 'Trùng họ tên (2 dòng Đồng Xuân Thạch) phân biệt bằng mã nhân viên']),
    C('Định dạng số trên bảng', 'P1', TY, ['1. ' + LOC], '',
      ['Số có dấu phẩy ngăn hàng nghìn (559,786,986), tối đa 2 số lẻ (-5,643.07%)', 'Dòng TỔNG: số 0 in "0" chữ nhạt; dòng lái xe: tiền bằng 0 để trống', 'Số âm có dấu "-" phía trước']),
    C('KM nhập sai làm KM thực chạy âm / rất lớn', 'P2', TY, ['1. ' + LOC, '2. Đọc dòng Nguyễn Văn Vững'], '',
      ['KM thực chạy -5,674,610, % Chênh lệch -34,504.09% — hiển thị đúng như dữ liệu km trên chuyến, không báo lỗi', 'Ghi chú cho QA: do km bắt đầu / kết thúc nhập sai, không phải lỗi báo cáo']),
]

# ================================================================== IV. XEM CHI TIẾT DANH SÁCH CHUYẾN XE
G4 = [
    C('Mở popup từ dòng lái xe', 'P0', TY, ['1. ' + LOC, '2. Bấm số 19 ở dòng ' + TE], '',
      ['Popup "Nguyễn Văn Tế - 41410781", dòng phụ "19 chuyến · Cộng: 6,476,109 · Kỳ năm 2026"',
       'Cột: STT, Lái xe, Thời gian, Phiếu hạch toán, Chuyến xe, Tuyến đường, Xe chạy thực tế, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
       'Có ô tìm "Lái xe / phiếu / chuyến / tuyến / xe", ô Loại chuyến, nút Tìm kiếm, Làm mới, bộ đếm "19 / 19 chuyến"; ẩn ô Lái xe',
       'Nút In danh sách, Xuất Excel danh sách, Đóng']),
    C('Mở popup từ dòng TỔNG', 'P0', TY, ['1. ' + LOC, '2. Bấm số 1,802 ở dòng TỔNG'], '',
      ['Tiêu đề "Tất cả chuyến xe", 1,802 dòng (tải đủ mọi trang)', 'Hiện cả ô Lái xe và ô Loại chuyến']),
    C('Mở popup từ ô loại chuyến của khối tổng hợp', 'P0', TY, ['1. ' + LOC, '2. Bấm số 92 ở ô Chuyến xe khác'], '',
      ['Tiêu đề "Chuyến xe khác", dòng phụ "92 chuyến · Cộng: 39,594,766 · Kỳ năm 2026"', 'Ẩn ô Loại chuyến; ô Lái xe liệt kê các lái xe có chuyến xe khác']),
    C('Bấm phiếu hạch toán / chuyến xe trong popup', 'P1', TY, ['1. Mở popup của ' + TE, '2. Bấm mã phiếu TPV_HTCXCH_01512', '3. Bấm tên chuyến xe'], '',
      ['Mỗi lần mở chi tiết phiếu hạch toán / chuyến xe tương ứng ở tab mới', 'Popup giữ nguyên']),
    C('Cột Xe chạy thực tế và Tuyến đường', 'P2', TY, ['1. Mở popup của ' + TE, '2. Đọc dòng 1'], '',
      ['Xe chạy thực tế dạng "29C-52084 - 3.25 tấn - Xe tải thùng kín"', 'Tuyến đường ghi tên tuyến; chuyến xe khác không có tuyến ghi "<điểm đi> - <điểm đến>"']),
] + popup_chung(M)

# ================================================================== V. TÙY CHỈNH CỘT
G5 = cot_chung(M)

# ================================================================== VI. XUẤT DANH SÁCH EXCEL
G6 = [
    C('Xuất Excel tải file ngay', 'P0', TY, ['1. ' + LOC, '2. Bấm Xuất Excel'], '',
      ['Không mở cửa sổ chọn; trình duyệt tải ngay file "bao_cao_tong_hop_chi_phi_van_chuyen_theo_lai_xe.xlsx"', 'Mở được bằng Excel']),
    C('Nội dung file Excel bảng tổng hợp', 'P0', TY, ['1. Xuất Excel', '2. Mở file'], '',
      ['Logo + tiêu đề công ty, "BÁO CÁO TỔNG HỢP CHI PHÍ VẬN CHUYỂN THEO LÁI XE", dòng "Kỳ năm 2026 (theo ngày hạch toán)"',
       'Cột STT, Lái xe ("Họ tên - Mã") và 11 cột số; dòng TỔNG rồi 14 lái xe STT I…XIV; số liệu khớp màn hình', 'Cuối file "Ngày … Tháng … Năm …", "Người lập"']),
    C('Xuất lấy mọi trang, đúng bộ lọc đang hiển thị', 'P0', 'Kỳ Năm nay, Số dòng/trang 10, đang ở trang 1.', ['1. Xuất Excel', '2. Đếm dòng lái xe'], '',
      ['File có đủ 14 lái xe (không chỉ trang đang xem)', 'Đổi ô lọc nhưng báo cáo chưa tải xong thì file theo bộ lọc của báo cáo ĐANG hiển thị']),
    C('Xuất khi lọc Công ty / Nhân viên', 'P1', 'Lọc công ty CN Hải Phòng, Nhân viên Đồng Xuân Thạch 32010778.', ['1. Xuất Excel'], '',
      ['File chỉ có 1 lái xe; dòng điều kiện ghi "Công ty: …" và "Nhân viên: Đồng Xuân Thạch"']),
    C('Xuất khi không có dữ liệu', 'P2', 'Bảng "Không có chuyến xe nào khớp bộ lọc."', ['1. Xuất Excel', '2. Mở file'], '', ['Vẫn tải file, có tiêu đề + dòng TỔNG = 0, không lỗi']),
    C('Định dạng số và tiếng Việt trong file', 'P1', TY, ['1. Xuất Excel', '2. Bấm 1 ô số, cộng cột bằng thanh trạng thái'], '',
      ['Ô số là kiểu SỐ, cộng được; số âm có dấu "-"', 'Tên lái xe tiếng Việt có dấu hiển thị đúng', 'Tiêu đề cột đúng nhãn trên màn']),
    C('Excel không theo cấu hình cột của bảng', 'P2', 'Đã ẩn cột Công tác phí bằng Tuỳ chỉnh cột.', ['1. Xuất Excel'], '', ['File vẫn có đủ 11 cột số, kể cả Công tác phí']),
    C('Báo cáo chưa tải xong mà bấm Xuất Excel', 'P2', 'Mạng chậm, vừa mở màn.', ['1. Bấm Xuất Excel trước khi báo cáo hiện số'], '',
      ['Báo "Báo cáo chưa tải xong, vui lòng thử lại."', 'Không tải file']),
]

# ================================================================== VII. IN BÁO CÁO
G7 = [
    C('Mở cửa sổ In báo cáo', 'P0', TY, ['1. ' + LOC, '2. Bấm In báo cáo'], '',
      ['Cửa sổ "In báo cáo": "In bảng tổng hợp" (mặc định, "Đúng bảng đang xem, đủ mọi trang, kèm dòng TỔNG.") / "In danh sách chuyến xe" ("Mỗi dòng 1 chuyến của 1 lái xe, đúng bộ lọc báo cáo hiện tại.")',
       '"Chọn cột in" tích sẵn 11 cột: Số chuyến, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch; icon (i) "Cột STT và Lái xe luôn được in."', 'Nút In, Hủy']),
    C('In bảng tổng hợp', 'P0', TY, ['1. In báo cáo > In bảng tổng hợp > In'], '',
      ['Cửa sổ "Xem trước báo cáo tổng hợp chi phí vận chuyển theo lái xe", tiêu đề công ty của người in',
       'Tên "BÁO CÁO TỔNG HỢP CHI PHÍ VẬN CHUYỂN THEO LÁI XE", dòng "Kỳ năm 2026 (theo ngày hạch toán)"',
       'Dòng TỔNG rồi 14 lái xe STT I…XIV; số khớp màn hình; cuối có "Ngày dd Tháng mm Năm yyyy", "Người lập (Ký, họ tên)"']),
    C('In một số cột', 'P1', TY, ['1. Bỏ tích Công tác phí, % Chênh lệch', '2. Bấm In'], '', ['Bản in không có 2 cột đã bỏ; STT và Lái xe luôn có']),
    C('In không chọn cột nào', 'P1', 'Đang mở cửa sổ In báo cáo.', ['1. Bỏ "Chọn tất cả"', '2. Bấm In'], '', ['Báo "Vui lòng chọn ít nhất 1 cột để in"', 'Không mở xem trước']),
    C('In danh sách chuyến xe', 'P0', 'Lọc Nhân viên ' + TE + ', Kỳ Năm nay.', ['1. In báo cáo > chọn "In danh sách chuyến xe", giữ đủ cột, bấm In'], '',
      ['Danh sách cột đổi thành 19 cột: Lái xe, Thời gian, Phiếu hạch toán, Loại chuyến, Chuyến xe, Tuyến đường, Xe chạy thực tế, Tải trọng tính cước, Dòng xe tính cước, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
       'Xem trước "DANH SÁCH CHUYẾN XE THEO LÁI XE", 19 dòng, dòng "19 chuyến · Cộng: 6,476,109 VND · KM định mức: 1,616 · KM thực chạy: 1,703"']),
    C('In lấy mọi trang theo bộ lọc', 'P0', 'Kỳ Năm nay, 10 dòng/trang, đang ở trang 1.', ['1. In bảng tổng hợp'], '', ['Bản in có đủ 14 lái xe, dòng TỔNG khớp màn hình']),
    C('In vượt 2.000 dòng', 'P2', 'Bản danh sách chuyến xe kỳ có hơn 2.000 chuyến.', ['1. Chọn In danh sách chuyến xe, bấm In'], '',
      ['Cửa sổ xem trước chỉ báo số dòng vượt mức in tối đa 2,000 dòng, gợi ý thu hẹp bộ lọc hoặc dùng Xuất Excel', 'Không có nút In']),
    C('In ra máy in và đóng xem trước', 'P2', 'Đang ở cửa sổ xem trước.', ['1. Bấm In', '2. Bấm ×'], '', ['Bước 1: mở hộp thoại in của trình duyệt', 'Bước 2: đóng cửa sổ, báo cáo giữ nguyên']),
    C('Báo cáo chưa tải xong mà bấm In', 'P2', 'Mạng chậm, vừa mở màn.', ['1. Bấm In báo cáo trước khi báo cáo hiện số'], '',
      ['Báo "Báo cáo chưa tải xong, vui lòng thử lại."', 'Không mở cửa sổ chọn']),
]

# ================================================================== VIII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
G8 = [
    C('Hạch toán chuyến xe chở hàng mới thì báo cáo tăng', 'P0', 'Ghi số nền dòng lái xe LX-1 kỳ Tháng này. Chuyến xe chở hàng của LX-1 đã kết thúc, chờ hạch toán.',
      ['1. Vận chuyển > Chuyến xe > Chuyến xe chở hàng chờ hạch toán, hạch toán chuyến với Công lái xe 60,000, Xăng xe 40,000, Công tác phí 15,000 (gắn LX-1)', '2. Mở lại báo cáo, Kỳ Tháng này'], '',
      ['Dòng LX-1: Số chuyến +1, Công lái xe +60,000, Xăng xe +40,000, Công tác phí +15,000, Cộng +100,000', 'Ô Chuyến xe chở hàng +1; khối tổng hợp và dòng TỔNG tăng tương ứng']),
    C('Hạch toán chuyến xe khác thì vào nhóm Chuyến xe khác', 'P1', 'Chuyến xe khác đã duyệt, kết thúc, chờ hạch toán.',
      ['1. Vận chuyển > Chuyến xe > Chuyến xe khác chờ hạch toán, hạch toán chuyến (gắn lái xe)', '2. Mở lại báo cáo'], '',
      ['Ô Chuyến xe khác +1, tiền Cộng của nhóm tăng đúng bằng Cộng của chuyến mới']),
    C('Phiếu hạch toán bị huỷ / bỏ hạch toán thì báo cáo giảm', 'P1', 'Phiếu HT-1 đang có trên báo cáo.', ['1. Huỷ / bỏ hạch toán HT-1 ở màn phiếu hạch toán', '2. Mở lại báo cáo'], '',
      ['HT-1 không còn trên báo cáo; dòng LX-1 và dòng TỔNG giảm đúng số của HT-1']),
    C('Sửa km trên chuyến xe thì km đổi theo', 'P2', 'Chuyến của HT-1 có km bắt đầu 1,000, kết thúc 1,064.', ['1. Sửa km kết thúc thành 1,070 (khi chuyến còn cho sửa)', '2. Mở lại báo cáo'], '',
      ['KM thực chạy của HT-1 = 70; Chênh lệch, % Chênh lệch tính lại']),
    C('Khớp với Báo cáo chi tiết chi phí vận chuyển theo lái xe', 'P0', 'Tài khoản TK-SA, Kỳ Năm nay.',
      ['1. Ghi dòng TỔNG báo cáo này', '2. Mở Báo cáo chi tiết chi phí vận chuyển theo lái xe cùng Kỳ'], '',
      ['Số chuyến, 5 khoản, Cộng, các cột km ở dòng TỔNG 2 báo cáo bằng nhau', 'Từng lái xe khớp dòng lái xe của báo cáo chi tiết']),
    C('Đối chiếu Báo cáo hiệu quả gộp xe vận tải', 'P2', 'Tài khoản TK-SA, cùng kỳ.',
      ['1. Ghi Cộng dòng TỔNG báo cáo này', '2. Mở Báo cáo hiệu quả gộp xe vận tải cùng kỳ, đọc Chi phí lái xe dòng TỔNG'], '',
      ['Chi phí lái xe của báo cáo hiệu quả gộp ≥ Cộng của báo cáo này (báo cáo hiệu quả gộp cộng thêm bút toán không gắn lái xe)', 'Ghi phần chênh vào Ghi chú để đối chiếu']),
    C('Nhân viên nghỉ việc vẫn giữ trên báo cáo cũ', 'P2', 'Lái xe có chuyến năm 2026, sau đó nghỉ việc.', ['1. Mở báo cáo kỳ có chuyến của lái xe đó'], '',
      ['Dòng lái xe vẫn hiện đúng số liệu']),
]

# ================================================================== IX. PHÂN QUYỀN
G9 = [
    C('Mức Tổng công ty xem mọi công ty', 'P0', 'Tài khoản TK-SA có quyền ' + Q + ' mức Tổng công ty.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Thấy mọi lái xe (14 lái xe, 1,802 chuyến)', 'Ô Công ty mở, chọn được mọi công ty đang hoạt động, để trống = tất cả']),
    C('Mức Công ty chỉ thấy lái xe công ty mình', 'P0', 'Tài khoản TK-CT có quyền ' + Q + ' mức Công ty, thuộc công ty CN Hải Phòng.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Chỉ còn bút toán có lái xe thuộc CN Hải Phòng (2 lái xe Đồng Xuân Thạch, 235 chuyến)', 'Ô Công ty bị khoá ở CN Hải Phòng, không xoá được',
       'Ô Nhân viên chỉ liệt kê nhân viên CN Hải Phòng', 'Popup, In, Excel cũng chỉ trong phạm vi đó']),
    C('Không quyền chỉ thấy bút toán mình lập', 'P0', 'Tài khoản NV-A không có quyền; NV-A lập bút toán hạch toán của 2 chuyến trong năm 2026.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Chỉ thấy đúng 2 chuyến đó', 'Ô Công ty khoá ở công ty của NV-A']),
    C('Có 2 vai trò khác mức thì áp mức cao hơn', 'P1', 'Tài khoản Z có vai trò cấp mức Công ty và vai trò khác cấp mức Tổng công ty.', ['1. Mở báo cáo'], '',
      ['Z thấy mọi công ty, ô Công ty mở (theo mức Tổng công ty)']),
    C('Báo cáo chi tiết mở từ tên lái xe giữ phạm vi', 'P1', 'Tài khoản TK-CT (mức Công ty).', ['1. Bấm tên 1 lái xe'], '',
      ['Báo cáo chi tiết chỉ hiện số liệu trong phạm vi của TK-CT, khớp dòng lái xe']),
] + pq_chung(M)

DESCRIPTION_BLOCK = [(a, _sach(b)) for a, b in DESCRIPTION_BLOCK]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', G2),
    ('SỐ LIỆU BÁO CÁO', G3),
    ('XEM CHI TIẾT DANH SÁCH CHUYẾN XE', G4),
    ('TÙY CHỈNH CỘT', G5),
    ('XUẤT DANH SÁCH EXCEL', G6),
    ('IN BÁO CÁO', G7),
    ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', G8),
    ('PHÂN QUYỀN', G9),
]

if __name__ == '__main__':
    print(dem(GROUPS))
    build_chuan(OUT, 'Trang tính1', '%s - Cập nhật ngày %s' % (TEN, NGAY), MODULE, DESCRIPTION_BLOCK, sections(GROUPS), loai='bao_cao')
