# -*- coding: utf-8 -*-
"""Testcase "Báo cáo chi tiết chi phí vận chuyển theo lái xe" — KHUÔN CHUẨN skill testcase-documenter
(tc_chuan.build_chuan, loai='bao_cao'). Khuôn: chi-phi-lai-xe-tong-hop/gen_testcase.py (← hieu-qua-gop-xe, đợt 4 đã duyệt).
Case chung (phân trang, kỳ, popup, cột, quyền) ở _tc_trp.py (bản chép; thêm khoá 'xoaloc_capbung' vì Xóa lọc KHÔNG đổi cấp bung).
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
TEN = 'Báo cáo chi tiết chi phí vận chuyển theo lái xe'
TEN_TH = 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe'
MODULE = 'BC chi tiết chi phí vận chuyển theo lái xe'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)
MENU = 'Vào phân hệ Vận chuyển > Báo cáo vận chuyển > bấm "Báo cáo chi tiết chi phí vận chuyển theo lái xe"'
LOC = 'Chọn Kỳ = Năm nay (năm 2026)'
TY = 'Tài khoản TK-SA (quyền Xem báo cáo vận chuyển mức Tổng công ty); năm 2026 trên môi trường thử có 1.802 chuyến, 14 lái xe.'
Q = '"Xem báo cáo vận chuyển"'
TE = 'Nguyễn Văn Tế'
LOC_TE = LOC + ', chọn Nhân viên "41410781 - Nguyễn Văn Tế"'
PH = 'TPV_HTCXCH_01512'


def L_(*lines):
    return '\n'.join(lines)


M = {
    'ten': TEN, 'menu': MENU, 'url': '/transport/driver-cost-reports/detail', 'loc': LOC,
    'dv': 'lái xe', 'loc_nhieu': 'Chọn Kỳ = Năm nay, ô Số dòng/trang = 10',
    'nhieu_trang': 'Tài khoản TK-SA; kỳ Năm nay có 14 lái xe (2 trang khi 10 dòng/trang).',
    'doi_loc': 'Chọn Tải trọng xe "1.21 tấn"',
    'thu_tu': 'lái xe theo họ tên A → Z, chuyến trong lái xe theo ngày hạch toán cũ → mới',
    'tong_ghi_chu': 'N chỉ đếm số lái xe có chuyến theo bộ lọc (không đếm chuyến)',
    'stt_con': 'Dòng chuyến đánh <STT lái xe>.1, <STT lái xe>.2 (vd 11.1 ở trang 2)',
    'co_capbung': True,
    'xoaloc_capbung': False,
    'xoaloc_them': ' (kể cả ô Phiếu hạch toán, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe); ô chọn cấp bung giữ nguyên',
    'theo': 'theo ngày hạch toán', 'ngay_loc': 'ngày hạch toán',
    'bien_ngay': 'Có phiếu hạch toán ' + PH + ' (lái xe Nguyễn Văn Tế) có ngày hạch toán xác định (xem ở màn phiếu hạch toán).',
    'loc_nhieu_o': 'Kỳ Năm nay, Nhân viên, Tải trọng xe, Phiếu hạch toán',
    'man_khac': 'Vận chuyển > Báo cáo vận chuyển > Báo cáo chi tiết chuyến xe',
    'popup_mo': LOC + ', bấm số 19 ở cột Số chuyến dòng ' + TE, 'popup_dv': 'chuyến',
    'pre_popup': TY, 'pre_0': 'Kỳ Tháng này trên môi trường thử chỉ có 1 chuyến xe khác (ô Chuyến xe chở hàng bằng 0).',
    'popup_kw': 'vinh', 'popup_fields': 'tên / mã lái xe, phiếu hạch toán, chuyến xe, tuyến đường, xe chạy thực tế',
    'popup_empty': 'Không có chuyến xe nào khớp bộ lọc.', 'popup_filter': 'Loại chuyến', 'popup_sort': 'Cộng',
    'list_title': 'DANH SÁCH CHUYẾN XE THEO LÁI XE', 'list_file': 'danh_sach_chuyen_xe_theo_lai_xe_yyyymmdd.xlsx',
    'popup_xl_noi_dung': 'File tải ngay (không qua cửa sổ chọn cột), gồm đúng các dòng của ô số (+ ô tìm, ô lọc của popup), đủ 19 cột chi tiết (Lái xe, Thời gian, Phiếu hạch toán, Loại chuyến, …, 5 khoản chi phí, Cộng, 4 cột km), có dòng "N chuyến · Cộng: X VND · KM định mức: … · KM thực chạy: …"',
    'cot_ds': 'STT, Lái xe / Phiếu hạch toán, Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
    'cot_n': '19', 'cot_khoa': 'Lái xe / Phiếu hạch toán', 'cot_an': 'Tuyến đường', 'cot_keo': 'Cộng',
    'quyen_ten': 'quyền ' + Q, 'quyen_cao': 'quyền ' + Q + ' mức Tổng công ty',
    'pre_url_cty': 'Tài khoản TK-CT (mức Công ty, công ty A); biết mã công ty B.',
}

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: chi phí vận chuyển (Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường) và quãng đường theo lái xe, chi tiết đến từng chuyến (phiếu hạch toán) trong kỳ.',
        'Chức năng: Xem báo cáo (bảng cây, mở phiếu hạch toán / chuyến xe ở tab mới), Tìm kiếm / lọc (kể cả mở từ ' + TEN_TH + '), Xem danh sách chuyến xe (popup), Tùy chỉnh cột, Xuất Excel, In.',
        'Đường vào: ' + MENU + '; hoặc bấm tên lái xe ở ' + TEN_TH + '.')),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Bút toán của phiếu hạch toán chuyến xe chở hàng / chuyến xe khác có GẮN NHÂN VIÊN (lái xe), thuộc 1 trong 5 khoản Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, ngày hạch toán trong kỳ.',
        '1 "chuyến" = 1 phiếu hạch toán của 1 lái xe (phiếu có 2 lái xe hiện ở cả 2 lái xe).',
        'Bảng cây: dòng TỔNG -> lái xe (STT 1, 2…) -> chuyến (STT 1.1, 1.2…).',
        '19 cột: STT | Lái xe / Phiếu hạch toán | Số chuyến | Thời gian | Tải trọng tính cước | Dòng xe tính cước | Xe chạy thực tế | Chuyến xe | Tuyến đường | Công lái xe | Xăng xe | Chi phí khác | Công tác phí | Vé cầu đường | Cộng | KM định mức | KM thực chạy | Chênh lệch (KM) | % Chênh lệch.',
        'Khối tổng hợp: Chuyến xe (Tất cả chuyến, Chuyến xe chở hàng, Chuyến xe khác), Chi phí (từng khoản), Quãng đường.')),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Bút toán không gắn nhân viên (lái xe).',
        '-  Bút toán thuộc khoản khác ngoài 5 khoản trên.',
        '-  Bút toán có ngày hạch toán ngoài kỳ.',
        '-  Bút toán ngoài phạm vi quyền của người xem.',
        '-  Phiếu / chuyến không khớp ô Phiếu hạch toán, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe.',
        '-  Công tác phí vẫn hiện ở cột riêng nhưng KHÔNG cộng vào cột Cộng.')),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô Kỳ lọc theo NGÀY HẠCH TOÁN của bút toán: Tuần này / Tháng này (mặc định) / Tháng trước / Năm nay / Tuỳ chọn (Từ ngày → Đến ngày, tính cả 2 đầu).',
        'Cột "Thời gian" là ngày cập nhật phiếu hạch toán — có thể khác ngày dùng để lọc kỳ.')),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Cấp 0: dòng TỔNG. Cấp 1: lái xe (phân trang theo lái xe, mặc định 10, họ tên A → Z). Cấp 2: chuyến (ngày hạch toán cũ → mới, rồi mã phiếu).',
        'Ô chọn cấp bung ở tiêu đề cột "Lái xe / Phiếu hạch toán": "Chỉ lái xe" / "Đến từng chuyến xe" (mặc định); mũi tên ở dòng lái xe mở / gập riêng từng lái xe.',
        'Dòng chuyến: mã phiếu và tên chuyến là liên kết mở tab mới. Bảng chính không sắp xếp theo cột.')),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Dòng lái xe = cộng các chuyến của lái xe; dòng TỔNG = cộng mọi lái xe (mọi trang).',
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
        '-  Số dạng 1,234,567 (tối đa 2 số lẻ); dòng TỔNG số 0 in "0" chữ nhạt; dòng lái xe / dòng chuyến tiền bằng 0 để trống, km bằng 0 in "0"; ô Số chuyến của dòng chuyến để trống.',
        '-  Cột chữ (Thời gian … Tuyến đường) chỉ có ở dòng chuyến.',
        '-  Bản in / Excel đánh STT lái xe I, II…, chuyến 1, 2… và in "0" ở ô bằng 0 (khác màn hình).',
        '-  KM thực chạy có thể rất lớn / âm do km trên chuyến nhập sai — không phải lỗi báo cáo.',
        'Dữ liệu mẫu (môi trường thử 08/12/2026): năm 2026 = 1.802 chuyến, 14 lái xe, Cộng 559,786,986; ' + TE + ' 19 chuyến, Cộng 6,476,109; chuyến ' + PH + ' Cộng 1,002,240.',
        'TK-SA (mức Tổng công ty), TK-CT (mức Công ty, công ty A), NV-A (không quyền, lập bút toán của 1 số chuyến).')),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn hình từ menu', 'P0', 'Tài khoản bất kỳ đã đăng nhập.', ['1. Đăng nhập', '2. ' + MENU], '',
      ['Tiêu đề trang "Báo cáo chi tiết chi phí vận chuyển theo lái xe" có icon (i); rê chuột hiện mục đích báo cáo',
       'Nhóm Báo cáo vận chuyển có mục "Báo cáo chi tiết chi phí vận chuyển theo lái xe" (thứ 2)',
       'Báo cáo tự tải theo Kỳ "Tháng này", cấp bung "Đến từng chuyến xe"']),
    C('Bố cục khu vực lọc và các nút', 'P1', 'Đang mở màn.', ['1. Quan sát khu vực lọc'], '',
      ['Tiêu đề "Bộ lọc báo cáo chi tiết chi phí vận chuyển theo lái xe" + icon (i)',
       'Ô Kỳ, Công ty, Nhân viên, Phiếu hạch toán, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe; nút Tìm kiếm, Xóa lọc',
       'Cụm nút góc phải theo thứ tự: Cấu hình cột hiển thị (biểu tượng cột), In báo cáo, Xuất Excel, Cài đặt bộ lọc, Ẩn tìm kiếm nâng cao', 'Màn không có nút Thêm / Sửa / Xóa']),
    C('Khối tổng hợp đầu trang', 'P0', TY, ['1. ' + LOC, '2. Quan sát khối tổng hợp'], '',
      ['Dòng "Kỳ năm 2026 (theo ngày hạch toán) · 1,802 chuyến · 14 lái xe · Cộng 559,786,986"',
       'Khối CHUYẾN XE: Tất cả chuyến 1,802; Chuyến xe chở hàng 1,710 (520,192,220); Chuyến xe khác 92 (39,594,766)',
       'Khối CHI PHÍ "5 khoản": Công lái xe 182,340,700; Xăng xe 308,682,168; Chi phí khác 9,534,600; Công tác phí 25,641,000; Vé cầu đường 59,229,518',
       'Khối QUÃNG ĐƯỜNG: KM định mức 114,218 km, KM thực chạy -6,331,182 km, Chênh lệch -6,445,400 km, % Chênh lệch -5,643.07%']),
    C('Ô trong khối tổng hợp bằng 0 thì ẩn', 'P2', TY, ['1. ' + LOC_TE], '',
      ['Không hiện ô Chuyến xe khác', 'Khối Chi phí ghi "2 khoản" (Công lái xe 2,521,509, Xăng xe 3,954,600), không có các khoản bằng 0']),
    C('Thu gọn / mở rộng khối tổng hợp', 'P2', 'Đang xem báo cáo.', ['1. Bấm "Thu gọn"', '2. Bấm "Mở rộng"'], '',
      ['Bước 1: chỉ còn dòng kỳ, các khối số ẩn', 'Bước 2: hiện lại đủ khối']),
    C('Kiểm tra đủ các cột của bảng', 'P0', 'Đang mở màn.', ['1. Đọc tiêu đề bảng từ trái sang phải'], '',
      ['STT | Lái xe / Phiếu hạch toán (kèm ô chọn cấp bung) | Số chuyến | Thời gian | Tải trọng tính cước | Dòng xe tính cước | Xe chạy thực tế | Chuyến xe | Tuyến đường | Công lái xe | Xăng xe | Chi phí khác | Công tác phí | Vé cầu đường | Cộng | KM định mức | KM thực chạy | Chênh lệch (KM) | % Chênh lệch',
       'Cột Thời gian, Cộng và 4 cột km có icon (i)', 'Bảng rộng hơn màn hình thì có thanh cuộn ngang']),
    C('Nội dung icon (i) của tiêu đề cột', 'P2', 'Đang mở màn.', ['1. Rê chuột vào icon (i) của cột Thời gian, % Chênh lệch'], '',
      ['Thời gian: "THỜI GIAN • Ngày cập nhật phiếu hạch toán chuyến xe … • Kỳ báo cáo lọc theo NGÀY HẠCH TOÁN"',
       '% Chênh lệch: "Chênh lệch ÷ KM định mức × 100 • Dòng lái xe / TỔNG tính trên tổng km, không cộng dồn %"']),
    C('Bảng có số liệu: dòng TỔNG, lái xe, chuyến', 'P0', TY, ['1. ' + LOC_TE], '',
      ['Dòng đầu: STT "TỔNG", nền cam, cột tên "LÁI XE / PHIẾU HẠCH TOÁN" có icon (i); Số chuyến 19 gạch chân; các cột chữ để trống',
       'Dòng 1: mũi tên + "Nguyễn Văn Tế" (chữ đậm, không phải liên kết) + mã 41410781; Số chuyến "19 chuyến"; cột chữ để trống',
       'Dòng 1.1: mã phiếu ' + PH + ' dạng liên kết; Số chuyến trống; Thời gian 09/03/2026; Tải trọng tính cước 3.25 tấn; Dòng xe tính cước Xe tải thùng kín; Xe chạy thực tế "29C-52084 - 3.25 tấn - Xe tải thùng kín"; Chuyến xe "TP - 3.25 tấn - 29C-52084 - 06/03/2026-09:12"']),
    C('Ô chọn cấp bung', 'P0', TY, ['1. ' + LOC, '2. Mở ô chọn cấp ở tiêu đề cột Lái xe / Phiếu hạch toán', '3. Chọn "Chỉ lái xe"', '4. Chọn "Đến từng chuyến xe"'], '',
      ['Bước 2: 2 lựa chọn "Chỉ lái xe", "Đến từng chuyến xe"; mặc định "Đến từng chuyến xe"',
       'Bước 3: mỗi lái xe 1 dòng, mũi tên quay sang phải; số liệu không đổi, không tải lại', 'Bước 4: mọi lái xe mở sẵn các dòng chuyến']),
    C('Mở / gập 1 lái xe bằng mũi tên', 'P1', TY, ['1. ' + LOC + ', cấp "Chỉ lái xe"', '2. Bấm mũi tên ở dòng Đồng Xuân Thạch 32010778', '3. Bấm lại'], '',
      ['Bước 2: chỉ lái xe đó hiện các chuyến (1.1 TPHP_HTCXCH_01169 …), lái xe khác vẫn gập', 'Bước 3: gập lại']),
    C('Đổi bộ lọc / trang giữ cấp bung đang chọn', 'P2', TY, ['1. Chọn cấp "Chỉ lái xe"', '2. Đổi Kỳ hoặc sang trang 2'], '',
      ['Bảng mới vẫn ở cấp "Chỉ lái xe"']),
    C('Bấm mã phiếu hạch toán ở dòng chuyến', 'P0', TY, ['1. ' + LOC_TE, '2. Bấm ' + PH], '',
      ['Mở chi tiết phiếu hạch toán chuyến xe chở hàng ' + PH + ' ở tab mới', 'Chuyến xe khác (mã dạng …_HTCXK_…) mở màn phiếu hạch toán chuyến xe khác', 'Tab báo cáo giữ nguyên']),
    C('Bấm tên chuyến xe ở dòng chuyến', 'P1', TY, ['1. ' + LOC_TE, '2. Bấm "TP - 3.25 tấn - 29C-52084 - 06/03/2026-09:12"'], '',
      ['Mở chi tiết chuyến xe tương ứng ở tab mới']),
    C('Mở từ báo cáo tổng hợp', 'P0', TY, ['1. Mở ' + TEN_TH + ', Kỳ Năm nay', '2. Bấm tên ' + TE], '',
      ['Tab mới mở báo cáo chi tiết: Kỳ Năm nay, Nhân viên "41410781 - Nguyễn Văn Tế"', 'Dòng kỳ "19 chuyến · 1 lái xe · Cộng 6,476,109" = dòng ' + TE + ' của báo cáo tổng hợp']),
    C('Mở từ báo cáo tổng hợp giữ khoảng ngày Tuỳ chọn và công ty', 'P1', 'Tài khoản TK-SA.',
      ['1. Ở báo cáo tổng hợp chọn Kỳ Tuỳ chọn 01/03/2026 - 31/05/2026, chọn 1 công ty', '2. Bấm tên 1 lái xe'], '',
      ['Báo cáo chi tiết có Kỳ Tuỳ chọn đúng 01/03/2026 - 31/05/2026, đúng công ty, đúng nhân viên', 'Các ô lọc riêng (Phiếu hạch toán, Tải trọng xe…) để trống']),
    C('Không có dữ liệu', 'P1', 'Kỳ Tuỳ chọn không có chuyến nào (vd 01/01/2020 - 02/01/2020).', ['1. Chọn Kỳ Tuỳ chọn với khoảng ngày trên'], '',
      ['Bảng hiện "Không có chuyến xe nào khớp bộ lọc."', 'Dòng TỔNG và khối tổng hợp hiện 0, khối Chi phí ẩn', 'Số 0 không bấm được']),
    C('Lái xe không tìm được tên', 'P2', 'Có bút toán gắn nhân viên đã bị xoá hồ sơ.', ['1. Chọn kỳ có bút toán đó'], '',
      ['Dòng lái xe ghi "Nhân viên #<số>"', 'Các chuyến và số liệu vẫn được cộng vào dòng TỔNG']),
    C('Thời gian tải báo cáo', 'P1', TY, ['1. Chọn Kỳ = Năm nay (không lọc Nhân viên)', '2. Bấm giờ đến khi bảng hiện số'], '',
      ['Báo cáo hiện dưới 3 giây (môi trường thử dưới 1 giây)', 'Trong lúc tải bảng mờ đi, không trắng màn']),
    C('Lỗi tải báo cáo giữ số liệu cũ', 'P2', 'Đang xem báo cáo có số; mạng chập chờn.', ['1. Ngắt mạng', '2. Đổi Kỳ'], '',
      ['Báo lỗi (vd "Không tải được báo cáo. Vui lòng thử lại.")', 'Bảng giữ số liệu cũ, không trắng màn; có mạng lại bấm Tìm kiếm thì tải bình thường']),
] + pt_chung(dict(M, loc=LOC))

# ================================================================== II. TÌM KIẾM & LỌC
G2 = ky_chung(M) + [
    C('Lọc theo Công ty', 'P0', TY, ['1. ' + LOC, '2. Chọn Công ty "CN HẢI PHÒNG - CÔNG TY CP CÔNG NGHỆ THIẾT BỊ TÂN PHÁT"'], '',
      ['Báo cáo tự tải lại, chỉ còn 2 lái xe Đồng Xuân Thạch (32010778, 32210779)', 'Dòng kỳ: "235 chuyến · 2 lái xe · Cộng 52,336,480"']),
    C('Đổi Công ty thì ô Nhân viên bị xoá và nạp lại', 'P1', TY, ['1. ' + LOC_TE, '2. Chọn 1 công ty', '3. Mở ô Nhân viên'], '',
      ['Bước 2: ô Nhân viên về trống, báo cáo tải theo công ty mới', 'Bước 3: danh sách chỉ còn nhân viên của công ty đã chọn, dạng "Mã - Họ tên"']),
    C('Lọc theo Nhân viên', 'P0', TY, ['1. ' + LOC_TE], '',
      ['Chỉ còn lái xe ' + TE + ' với 19 dòng chuyến (1.1 … 1.19)', 'Dòng kỳ: "19 chuyến · 1 lái xe · Cộng 6,476,109"', 'Ô Nhân viên gõ được để tìm, có nút × xoá']),
    C('Lọc Phiếu hạch toán chỉ chạy khi bấm Enter / Tìm kiếm', 'P0', TY, ['1. ' + LOC, '2. Gõ "' + PH + '" vào ô Phiếu hạch toán, chưa bấm gì', '3. Bấm Enter'], '',
      ['Bước 2: báo cáo chưa đổi (vẫn 1,802 chuyến)', 'Bước 3: còn 1 lái xe ' + TE + ', 1 chuyến ' + PH + ', dòng kỳ "1 chuyến · 1 lái xe · Cộng 1,002,240"']),
    C('Lọc Phiếu hạch toán theo một phần mã', 'P1', TY, ['1. ' + LOC, '2. Gõ "htcxk" vào ô Phiếu hạch toán, bấm Tìm kiếm'], '',
      ['Chỉ còn các phiếu có mã chứa "HTCXK" (không phân biệt hoa thường) — các phiếu hạch toán chuyến xe khác', 'Ô Chuyến xe chở hàng ẩn (bằng 0)']),
    C('Lọc Tải trọng xe', 'P0', TY, ['1. ' + LOC, '2. Chọn Tải trọng xe "1.21 tấn"'], '',
      ['Báo cáo tự tải lại: "112 chuyến · 6 lái xe · Cộng 25,854,720"', 'Mọi dòng chuyến có cột Tải trọng tính cước = 1.21 tấn',
       'Danh sách ô chỉ gồm tải trọng đang hoạt động']),
    C('Lọc Dòng xe', 'P1', TY, ['1. ' + LOC, '2. Chọn Dòng xe "Xe tải van"'], '',
      ['Mọi dòng chuyến có cột Dòng xe tính cước = Xe tải van', 'Danh sách ô gồm 10 dòng xe đang hoạt động (CPN, Xe 3 gác, Xe bán tải, …)']),
    C('Lọc Tuyến đường', 'P1', TY, ['1. ' + LOC, '2. Gõ "Kỳ Long" vào ô Tuyến đường, chọn "72M, Nghi Phú, TP Vinh, Nghệ An - Kỳ Long, Kỳ Anh, Hà Tĩnh"'], '',
      ['Chỉ còn các chuyến có đúng tuyến đã chọn (có ' + PH + ')', 'Chuyến xe khác không chọn tuyến không xuất hiện']),
    C('Lọc Biển số xe theo biển số ghi trên chuyến', 'P1', 'Chuyến HT-6 ghi biển số 29C-52084 nhưng xe chạy thực tế là xe khác.', ['1. ' + LOC, '2. Chọn Biển số xe "29C-52084"'], '',
      ['Có HT-6 (xét biển số ghi trên chuyến)', 'Chuyến chỉ có XE CHẠY THỰC TẾ là 29C-52084 mà biển số ghi trên chuyến khác thì KHÔNG có']),
    C('Lọc kết hợp nhiều ô', 'P0', 'Tài khoản TK-SA.', ['1. Kỳ Năm nay', '2. Chọn Nhân viên ' + TE, '3. Chọn Tải trọng xe "3.25 tấn"'], '',
      ['Chỉ còn các chuyến của ' + TE + ' có tải trọng tính cước 3.25 tấn (có ' + PH + ', TPV_HTCXCH_01754)', 'Bỏ ô Tải trọng xe (×) thì hiện lại đủ 19 chuyến']),
    C('Ẩn / hiện tìm kiếm nâng cao', 'P2', 'Đang mở màn.', ['1. Bấm "Ẩn tìm kiếm nâng cao"', '2. Bấm "Tìm kiếm nâng cao"'], '',
      ['Bước 1: khu vực ô lọc thu gọn, nút đổi thành "Tìm kiếm nâng cao"; báo cáo giữ nguyên', 'Bước 2: hiện lại đủ ô lọc với giá trị cũ']),
    C('Cài đặt bộ lọc', 'P2', 'Đang mở màn.', ['1. Bấm "Cài đặt bộ lọc"', '2. Bỏ tích Dòng xe, bấm Lưu', '3. Mở lại, bấm "Khôi phục mặc định", Lưu'], '',
      ['Bước 1: cửa sổ "Cài đặt bộ lọc" liệt kê 8 ô: Kỳ, Công ty, Nhân viên, Phiếu hạch toán, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe; nút Lưu, Khôi phục mặc định, Đóng',
       'Bước 2: ô Dòng xe ẩn khỏi khu vực lọc; tải lại trang vẫn ẩn', 'Bước 3: hiện lại đủ 8 ô theo thứ tự mặc định']),
    C('Bấm Tìm kiếm tải lại theo bộ lọc hiện tại', 'P2', 'Đang xem báo cáo.', ['1. Ở trang 2, bấm Tìm kiếm'], '',
      ['Báo cáo tải lại từ trang 1, cùng bộ lọc; số liệu mới nhất (nếu vừa có phiếu được hạch toán thêm)']),
]

# ================================================================== III. SỐ LIỆU BÁO CÁO
PRE_HT = 'Phiếu hạch toán mẫu HT-1 (chuyến xe chở hàng, ngày hạch toán 15/10/2026, 1 lái xe LX-1): tuyến 30 km 2 chiều, km bắt đầu 1,000, km kết thúc 1,064; bút toán gắn LX-1: Công lái xe 50,000, Xăng xe 27,278, Chi phí khác 5,000, Công tác phí 20,000, Vé cầu đường 10,000.'
G3 = [
    C('Số chuyến dòng lái xe = số dòng chuyến', 'P0', TY, ['1. ' + LOC_TE, '2. Đếm dòng chuyến dưới ' + TE], '',
      ['19 dòng (1.1 … 1.19) = Số chuyến "19 chuyến"; mỗi dòng 1 phiếu hạch toán khác nhau']),
    C('Dòng chuyến lấy đúng 5 khoản của bút toán', 'P0', PRE_HT, ['1. Lọc kỳ chứa HT-1, Nhân viên LX-1', '2. Đọc dòng chuyến HT-1'], '',
      ['Công lái xe 50,000; Xăng xe 27,278; Chi phí khác 5,000; Công tác phí 20,000; Vé cầu đường 10,000; Cộng 92,278']),
    C('Cộng của chuyến không gồm Công tác phí', 'P0', TY, ['1. ' + LOC_TE, '2. Đọc dòng ' + PH], '',
      ['Cộng = 391,500 + 610,740 = 1,002,240', 'Ô Chi phí khác, Công tác phí, Vé cầu đường để trống (bằng 0)']),
    C('Dòng lái xe = cộng các chuyến', 'P0', TY, ['1. ' + LOC_TE, '2. Cộng cột Công lái xe, Xăng xe của 19 chuyến'], '',
      ['Công lái xe 2,521,509; Xăng xe 3,954,600; Cộng 6,476,109 = dòng 1 và dòng TỔNG', 'KM định mức 1,616; KM thực chạy 1,703; Chênh lệch 87']),
    C('KM định mức tính theo tuyến × 2 chiều', 'P0', PRE_HT, ['1. Lọc kỳ chứa HT-1, Nhân viên LX-1', '2. Đọc dòng HT-1'], '',
      ['KM định mức của HT-1 = 30 × 2 = 60', 'Chuyến 1 chiều thì KM định mức = km tuyến']),
    C('KM định mức chuyến xe khác không có tuyến', 'P1', 'Chuyến xe khác HT-2 không chọn tuyến, km nhập trên chuyến 45, 1 chiều, đã hạch toán có bút toán gắn lái xe.', ['1. Lọc kỳ chứa HT-2'], '',
      ['KM định mức của HT-2 = 45', 'Cột Tuyến đường ghi "<điểm đi> - <điểm đến>"']),
    C('KM thực chạy, Chênh lệch, % của 1 chuyến', 'P0', TY, ['1. ' + LOC_TE, '2. Đọc dòng ' + PH + ' và TPV_HTCXCH_01664'], '',
      [PH + ': KM định mức 246, KM thực chạy 261, Chênh lệch 15, % = 15 ÷ 246 × 100 = 6.1%', 'TPV_HTCXCH_01664: 90 / 88 / -2 / -2.22%']),
    C('% Chênh lệch dòng lái xe tính trên tổng km', 'P0', TY, ['1. ' + LOC_TE, '2. Đọc dòng 1 và dòng TỔNG'], '',
      ['% = 87 ÷ 1,616 × 100 = 5.38% (KHÔNG phải tổng / trung bình % của 19 chuyến)', 'Kỳ Năm nay không lọc: dòng TỔNG -6,445,400 ÷ 114,218 × 100 = -5,643.07%']),
    C('% Chênh lệch để trống khi KM định mức bằng 0', 'P2', 'Có chuyến trong kỳ có KM định mức = 0.', ['1. Chọn kỳ có chuyến đó'], '',
      ['Ô % Chênh lệch của chuyến để trống (không in 0%, không báo lỗi chia 0)']),
    C('Chuyến không chênh lệch km', 'P2', TY, ['1. ' + LOC + ', cấp "Đến từng chuyến xe"', '2. Đọc dòng 1.1 TPHP_HTCXCH_01169 (Đồng Xuân Thạch)'], '',
      ['KM định mức 60, KM thực chạy 60, Chênh lệch "0", % Chênh lệch "0%"']),
    C('Cột Thời gian là ngày cập nhật phiếu', 'P1', 'Phiếu HT-5: ngày hạch toán 02/10/2026, sửa phiếu lần cuối 05/10/2026.', ['1. Kỳ Tuỳ chọn 01/10/2026 - 31/10/2026', '2. Đọc dòng HT-5'], '',
      ['HT-5 có trong kỳ (theo ngày hạch toán)', 'Cột Thời gian ghi 05/10/2026']),
    C('Tải trọng / dòng xe tính cước khác xe chạy thực tế', 'P2', TY, ['1. ' + LOC + ', mở lái xe Đồng Xuân Thạch 32010778', '2. Đọc dòng TPHP_HTCXCH_01170'], '',
      ['Tải trọng tính cước 500 Kg (ghi trên chuyến), Xe chạy thực tế "29D-54533 - 1 tấn - Xe tải van" (theo xe) — 2 cột lấy từ 2 nguồn khác nhau, đúng như dữ liệu']),
    C('Phiếu có 2 lái xe hiện ở cả 2 lái xe', 'P1', 'Phiếu HT-3 có bút toán gắn lái xe LX-1 (Công lái xe 100,000) và LX-2 (Công lái xe 80,000); tuyến 50 km 1 chiều.', ['1. Chọn kỳ chứa HT-3'], '',
      ['HT-3 có 1 dòng chuyến dưới LX-1 (Công lái xe 100,000) và 1 dòng dưới LX-2 (Công lái xe 80,000)', 'KM định mức 50 ở cả 2 dòng (dòng TỔNG cộng 100)', 'Ô Tất cả chuyến tăng 2']),
    C('Bút toán không gắn lái xe không lên báo cáo', 'P1', 'Phiếu HT-4 trong kỳ có bút toán Xăng xe 40,000 KHÔNG gắn nhân viên.', ['1. Chọn kỳ chứa HT-4, đọc khối Chi phí'], '',
      ['Khoản 40,000 không được cộng vào Xăng xe', 'Nếu HT-4 không có bút toán nào gắn lái xe thì HT-4 không có dòng chuyến']),
    C('Dòng TỔNG bằng tổng các lái xe, không theo trang', 'P0', TY, ['1. ' + LOC + ', Số dòng/trang 10', '2. Cộng Số chuyến các lái xe ở cả 2 trang', '3. Sang trang 2'], '',
      ['Tổng = 1,802 = Số chuyến dòng TỔNG', 'Chuyển trang không làm đổi dòng TỔNG và khối tổng hợp']),
    C('Khối tổng hợp khớp dòng TỔNG', 'P0', TY, ['1. ' + LOC, '2. So khối tổng hợp với dòng TỔNG'], '',
      ['Tất cả chuyến = Số chuyến dòng TỔNG = Chuyến xe chở hàng + Chuyến xe khác (1,802 = 1,710 + 92)',
       'Cộng ở khối Chuyến xe = 520,192,220 + 39,594,766 = 559,786,986 = cột Cộng dòng TỔNG', 'Từng khoản ở khối Chi phí = cột tương ứng dòng TỔNG']),
    C('Kỳ theo ngày hạch toán, không theo ngày tạo', 'P1', 'Phiếu HT-5: tạo 30/09/2026, ngày hạch toán 02/10/2026.', ['1. Kỳ Tuỳ chọn 01/09/2026 - 30/09/2026', '2. Kỳ Tuỳ chọn 01/10/2026 - 31/10/2026'], '',
      ['HT-5 KHÔNG có ở kỳ tháng 9, CÓ ở kỳ tháng 10']),
    C('Thứ tự lái xe và thứ tự chuyến', 'P2', TY, ['1. ' + LOC], '',
      ['Lái xe xếp theo họ tên A → Z (Đồng Xuân Thạch, Đồng Xuân Thạch, Hoàng Văn Hà, Lê Văn Trình…); trùng tên phân biệt bằng mã nhân viên',
       'Trong 1 lái xe, chuyến xếp theo ngày hạch toán cũ → mới, cùng ngày theo mã phiếu']),
    C('Định dạng số trên bảng', 'P1', TY, ['1. ' + LOC], '',
      ['Số có dấu phẩy ngăn hàng nghìn (559,786,986), tối đa 2 số lẻ (-5,643.07%)', 'Dòng TỔNG: số 0 in "0" chữ nhạt; dòng lái xe / chuyến: tiền bằng 0 để trống, km bằng 0 in "0"', 'Số âm có dấu "-" phía trước']),
    C('KM nhập sai làm KM thực chạy âm / rất lớn', 'P2', TY, ['1. ' + LOC + ', chọn Nhân viên Nguyễn Văn Vững'], '',
      ['Dòng lái xe: KM thực chạy -5,674,610, % Chênh lệch -34,504.09% — các dòng chuyến cho thấy chuyến nào có km bắt đầu / kết thúc nhập sai', 'Hiển thị đúng như dữ liệu, không báo lỗi']),
]

# ================================================================== IV. XEM CHI TIẾT DANH SÁCH CHUYẾN XE
G4 = [
    C('Mở popup từ dòng lái xe', 'P0', TY, ['1. ' + LOC, '2. Bấm số 19 ở dòng ' + TE], '',
      ['Popup "Nguyễn Văn Tế - 41410781", dòng phụ "19 chuyến · Cộng: 6,476,109 · Kỳ năm 2026"',
       'Cột: STT, Lái xe, Thời gian, Phiếu hạch toán, Chuyến xe, Tuyến đường, Xe chạy thực tế, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
       'Có ô tìm "Lái xe / phiếu / chuyến / tuyến / xe", ô Loại chuyến, nút Tìm kiếm, Làm mới, bộ đếm "19 / 19 chuyến"; ẩn ô Lái xe',
       'Nút In danh sách, Xuất Excel danh sách, Đóng', '19 dòng popup khớp 19 dòng chuyến của bảng']),
    C('Mở popup từ dòng TỔNG', 'P0', TY, ['1. ' + LOC, '2. Bấm số 1,802 ở dòng TỔNG'], '',
      ['Tiêu đề "Tất cả chuyến xe", 1,802 dòng (tải đủ mọi trang)', 'Hiện cả ô Lái xe và ô Loại chuyến']),
    C('Mở popup từ ô loại chuyến của khối tổng hợp', 'P0', TY, ['1. ' + LOC, '2. Bấm số 92 ở ô Chuyến xe khác'], '',
      ['Tiêu đề "Chuyến xe khác", dòng phụ "92 chuyến · Cộng: 39,594,766 · Kỳ năm 2026"', 'Ẩn ô Loại chuyến; ô Lái xe liệt kê các lái xe có chuyến xe khác']),
    C('Popup theo các ô lọc riêng của báo cáo', 'P1', TY, ['1. ' + LOC + ', chọn Tải trọng xe "1.21 tấn"', '2. Bấm số 112 ở dòng TỔNG'], '',
      ['Popup có đúng 112 chuyến, đều là chuyến tải trọng tính cước 1.21 tấn']),
    C('Bấm phiếu hạch toán / chuyến xe trong popup', 'P1', TY, ['1. Mở popup của ' + TE, '2. Bấm mã phiếu ' + PH, '3. Bấm tên chuyến xe'], '',
      ['Mỗi lần mở chi tiết phiếu hạch toán / chuyến xe tương ứng ở tab mới', 'Popup giữ nguyên']),
] + popup_chung(M)

# ================================================================== V. TÙY CHỈNH CỘT
G5 = cot_chung(M)

# ================================================================== VI. XUẤT DANH SÁCH EXCEL
G6 = [
    C('Xuất Excel tải file ngay', 'P0', TY, ['1. ' + LOC_TE, '2. Bấm Xuất Excel'], '',
      ['Không mở cửa sổ chọn; trình duyệt tải ngay file "bao_cao_chi_tiet_chi_phi_van_chuyen_theo_lai_xe.xlsx"', 'Mở được bằng Excel']),
    C('Nội dung file Excel', 'P0', TY, ['1. ' + LOC_TE + ', Xuất Excel', '2. Mở file'], '',
      ['Logo + tiêu đề công ty, "BÁO CÁO CHI TIẾT CHI PHÍ VẬN CHUYỂN THEO LÁI XE", dòng "Kỳ năm 2026 (theo ngày hạch toán) · Nhân viên: Nguyễn Văn Tế"',
       'Cột STT, Lái xe / Phiếu hạch toán và 17 cột; dòng TỔNG, dòng "I | Nguyễn Văn Tế - 41410781 | 19", rồi 19 chuyến STT 1…19 (mã phiếu, Thời gian, Tải trọng…, 5 khoản, km)',
       'Số liệu khớp màn hình; ô bằng 0 ghi 0', 'Cuối file "Ngày … Tháng … Năm …", "Người lập"']),
    C('Xuất lấy mọi trang, mọi chuyến, đúng bộ lọc đang hiển thị', 'P0', 'Kỳ Năm nay, Số dòng/trang 10, đang ở trang 1, cấp "Chỉ lái xe".', ['1. Xuất Excel', '2. Đếm dòng'], '',
      ['File có đủ 14 lái xe và đủ 1,802 dòng chuyến (không theo trang, không theo cấp bung)', 'Đổi ô lọc nhưng báo cáo chưa tải xong thì file theo bộ lọc của báo cáo ĐANG hiển thị']),
    C('Xuất khi lọc các ô riêng', 'P1', 'Lọc Tải trọng xe "1.21 tấn".', ['1. Xuất Excel'], '',
      ['File có 6 lái xe, 112 chuyến; dòng điều kiện có tải trọng đã lọc']),
    C('Xuất khi không có dữ liệu', 'P2', 'Bảng "Không có chuyến xe nào khớp bộ lọc."', ['1. Xuất Excel', '2. Mở file'], '', ['Vẫn tải file, có tiêu đề + dòng TỔNG = 0, không lỗi']),
    C('Định dạng số và tiếng Việt trong file', 'P1', TY, ['1. Xuất Excel', '2. Bấm 1 ô số, cộng cột bằng thanh trạng thái'], '',
      ['Ô số là kiểu SỐ, cộng được; số âm có dấu "-"', 'Tên lái xe, tuyến đường tiếng Việt có dấu hiển thị đúng', 'Tiêu đề cột đúng nhãn trên màn']),
    C('Excel không theo cấu hình cột của bảng', 'P2', 'Đã ẩn cột Tuyến đường bằng Tuỳ chỉnh cột.', ['1. Xuất Excel'], '', ['File vẫn có đủ 17 cột, kể cả Tuyến đường']),
    C('Báo cáo chưa tải xong mà bấm Xuất Excel', 'P2', 'Mạng chậm, vừa mở màn.', ['1. Bấm Xuất Excel trước khi báo cáo hiện số'], '',
      ['Báo "Báo cáo chưa tải xong, vui lòng thử lại."', 'Không tải file']),
]

# ================================================================== VII. IN BÁO CÁO
G7 = [
    C('Mở cửa sổ In báo cáo', 'P0', TY, ['1. ' + LOC, '2. Bấm In báo cáo'], '',
      ['Cửa sổ "In báo cáo": "In bảng tổng hợp" (mặc định, "Đúng bảng đang xem, đủ mọi trang và mọi chuyến, kèm dòng TỔNG.") / "In danh sách chuyến xe" ("Mỗi dòng 1 chuyến của 1 lái xe, đúng bộ lọc báo cáo hiện tại.")',
       '"Chọn cột in" tích sẵn 17 cột: Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
       'Icon (i) "Cột STT và Lái xe / Phiếu hạch toán luôn được in."', 'Nút In, Hủy']),
    C('In bảng tổng hợp', 'P0', TY, ['1. ' + LOC_TE, '2. In báo cáo > In bảng tổng hợp > In'], '',
      ['Cửa sổ "Xem trước báo cáo chi tiết chi phí vận chuyển theo lái xe", tiêu đề công ty của người in',
       'Tên "BÁO CÁO CHI TIẾT CHI PHÍ VẬN CHUYỂN THEO LÁI XE", dòng "Kỳ năm 2026 (theo ngày hạch toán) · Nhân viên: Nguyễn Văn Tế"',
       'Dòng TỔNG, dòng "I  Nguyễn Văn Tế - 41410781  19", rồi 19 chuyến STT 1…19; ô bằng 0 in "0"; số khớp màn hình',
       'Cuối có "Ngày dd Tháng mm Năm yyyy", "Người lập (Ký, họ tên)"']),
    C('In bảng tổng hợp không theo cấp bung', 'P1', 'Cấp "Chỉ lái xe".', ['1. In bảng tổng hợp'], '', ['Bản in vẫn có đủ dòng chuyến dưới mỗi lái xe']),
    C('In một số cột', 'P1', TY, ['1. Bỏ tích Tuyến đường, Chuyến xe', '2. Bấm In'], '', ['Bản in không có 2 cột đã bỏ; STT và Lái xe / Phiếu hạch toán luôn có']),
    C('In không chọn cột nào', 'P1', 'Đang mở cửa sổ In báo cáo.', ['1. Bỏ "Chọn tất cả"', '2. Bấm In'], '', ['Báo "Vui lòng chọn ít nhất 1 cột để in"', 'Không mở xem trước']),
    C('In danh sách chuyến xe', 'P0', 'Lọc Nhân viên ' + TE + ', Kỳ Năm nay.', ['1. In báo cáo > chọn "In danh sách chuyến xe", giữ đủ cột, bấm In'], '',
      ['Danh sách cột đổi thành 19 cột: Lái xe, Thời gian, Phiếu hạch toán, Loại chuyến, Chuyến xe, Tuyến đường, Xe chạy thực tế, Tải trọng tính cước, Dòng xe tính cước, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch',
       'Xem trước "DANH SÁCH CHUYẾN XE THEO LÁI XE", 19 dòng, dòng "19 chuyến · Cộng: 6,476,109 VND · KM định mức: 1,616 · KM thực chạy: 1,703"']),
    C('In lấy mọi trang theo bộ lọc', 'P0', 'Kỳ Năm nay, Tải trọng xe "1.21 tấn", 10 dòng/trang.', ['1. In bảng tổng hợp'], '', ['Bản in có đủ 6 lái xe, 112 chuyến; dòng TỔNG khớp màn hình']),
    C('In vượt 2.000 dòng', 'P2', 'Kỳ có hơn 2.000 dòng in (lái xe + chuyến).', ['1. Chọn In bảng tổng hợp, bấm In'], '',
      ['Cửa sổ xem trước chỉ báo số dòng vượt mức in tối đa 2,000 dòng, gợi ý thu hẹp bộ lọc hoặc dùng Xuất Excel', 'Không có nút In']),
    C('In ra máy in và đóng xem trước', 'P2', 'Đang ở cửa sổ xem trước.', ['1. Bấm In', '2. Bấm ×'], '', ['Bước 1: mở hộp thoại in của trình duyệt', 'Bước 2: đóng cửa sổ, báo cáo giữ nguyên']),
    C('Báo cáo chưa tải xong mà bấm In', 'P2', 'Mạng chậm, vừa mở màn.', ['1. Bấm In báo cáo trước khi báo cáo hiện số'], '',
      ['Báo "Báo cáo chưa tải xong, vui lòng thử lại."', 'Không mở cửa sổ chọn']),
]

# ================================================================== VIII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
G8 = [
    C('Hạch toán chuyến xe chở hàng mới thì có thêm dòng chuyến', 'P0', 'Ghi số nền dòng lái xe LX-1 kỳ Tháng này. Chuyến xe chở hàng của LX-1 đã kết thúc, chờ hạch toán.',
      ['1. Vận chuyển > Chuyến xe > Chuyến xe chở hàng chờ hạch toán, hạch toán chuyến với Công lái xe 60,000, Xăng xe 40,000, Công tác phí 15,000 (gắn LX-1)', '2. Mở lại báo cáo, Kỳ Tháng này'], '',
      ['Dưới LX-1 có thêm 1 dòng chuyến mã phiếu vừa lập: Công lái xe 60,000, Xăng xe 40,000, Công tác phí 15,000, Cộng 100,000; tải trọng, tuyến, xe đúng như chuyến',
       'Dòng LX-1, dòng TỔNG, ô Chuyến xe chở hàng tăng tương ứng']),
    C('Hạch toán chuyến xe khác thì vào nhóm Chuyến xe khác', 'P1', 'Chuyến xe khác đã duyệt, kết thúc, chờ hạch toán.',
      ['1. Vận chuyển > Chuyến xe > Chuyến xe khác chờ hạch toán, hạch toán chuyến (gắn lái xe)', '2. Mở lại báo cáo'], '',
      ['Có dòng chuyến mới (mã phiếu hạch toán chuyến xe khác); bấm mã mở đúng màn phiếu hạch toán chuyến xe khác', 'Ô Chuyến xe khác +1']),
    C('Phiếu hạch toán bị huỷ / bỏ hạch toán thì báo cáo giảm', 'P1', 'Phiếu HT-1 đang có trên báo cáo.', ['1. Huỷ / bỏ hạch toán HT-1 ở màn phiếu hạch toán', '2. Mở lại báo cáo'], '',
      ['Dòng chuyến HT-1 không còn; dòng LX-1 và dòng TỔNG giảm đúng số của HT-1']),
    C('Sửa thông tin chuyến xe thì cột chuyến đổi theo', 'P2', 'Chuyến của HT-1 có km bắt đầu 1,000, kết thúc 1,064.', ['1. Sửa km kết thúc thành 1,070 (khi chuyến còn cho sửa)', '2. Mở lại báo cáo'], '',
      ['KM thực chạy của HT-1 = 70; Chênh lệch, % Chênh lệch tính lại; dòng lái xe, TỔNG cập nhật']),
    C('Danh mục tải trọng / dòng xe / biển số ngừng hoạt động', 'P2', 'Tải trọng "1.21 tấn" có chuyến trong kỳ.', ['1. Ngừng hoạt động tải trọng 1.21 tấn ở Danh mục dùng chung > Danh mục xe > Tải trọng xe', '2. Mở lại báo cáo, mở ô Tải trọng xe'], '',
      ['Ô Tải trọng xe không còn "1.21 tấn"', 'Các chuyến cũ vẫn hiện "1.21 tấn" ở cột Tải trọng tính cước']),
    C('Khớp với Báo cáo tổng hợp chi phí vận chuyển theo lái xe', 'P0', 'Tài khoản TK-SA, Kỳ Năm nay, không dùng các ô lọc riêng.',
      ['1. Ghi dòng TỔNG và từng lái xe ở báo cáo này', '2. Mở ' + TEN_TH + ' cùng Kỳ'], '',
      ['Số chuyến, 5 khoản, Cộng, các cột km ở dòng TỔNG 2 báo cáo bằng nhau', 'Từng lái xe khớp dòng lái xe tương ứng']),
    C('Nhân viên nghỉ việc vẫn giữ trên báo cáo cũ', 'P2', 'Lái xe có chuyến năm 2026, sau đó nghỉ việc.', ['1. Mở báo cáo kỳ có chuyến của lái xe đó'], '',
      ['Dòng lái xe và các chuyến vẫn hiện đúng số liệu']),
]

# ================================================================== IX. PHÂN QUYỀN
G9 = [
    C('Mức Tổng công ty xem mọi công ty', 'P0', 'Tài khoản TK-SA có quyền ' + Q + ' mức Tổng công ty.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Thấy mọi lái xe (14 lái xe, 1,802 chuyến)', 'Ô Công ty mở, chọn được mọi công ty đang hoạt động, để trống = tất cả']),
    C('Mức Công ty chỉ thấy lái xe công ty mình', 'P0', 'Tài khoản TK-CT có quyền ' + Q + ' mức Công ty, thuộc công ty CN Hải Phòng.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Chỉ còn bút toán có lái xe thuộc CN Hải Phòng (2 lái xe Đồng Xuân Thạch, 235 chuyến)', 'Ô Công ty bị khoá ở CN Hải Phòng, không xoá được',
       'Ô Nhân viên chỉ liệt kê nhân viên CN Hải Phòng', 'Popup, In, Excel cũng chỉ trong phạm vi đó']),
    C('Không quyền chỉ thấy bút toán mình lập', 'P0', 'Tài khoản NV-A không có quyền; NV-A lập bút toán hạch toán của 2 chuyến trong năm 2026.', ['1. ' + MENU, '2. ' + LOC], '',
      ['Chỉ thấy đúng 2 dòng chuyến đó', 'Ô Công ty khoá ở công ty của NV-A']),
    C('Có 2 vai trò khác mức thì áp mức cao hơn', 'P1', 'Tài khoản Z có vai trò cấp mức Công ty và vai trò khác cấp mức Tổng công ty.', ['1. Mở báo cáo'], '',
      ['Z thấy mọi công ty, ô Công ty mở (theo mức Tổng công ty)']),
    C('Mở từ báo cáo tổng hợp không vượt phạm vi', 'P1', 'Tài khoản TK-CT (mức Công ty).', ['1. Ở ' + TEN_TH + ' bấm tên 1 lái xe'], '',
      ['Báo cáo chi tiết chỉ hiện số liệu trong phạm vi của TK-CT, khớp dòng lái xe của báo cáo tổng hợp']),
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
