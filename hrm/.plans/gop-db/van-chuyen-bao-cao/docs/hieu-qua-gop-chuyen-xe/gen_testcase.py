# -*- coding: utf-8 -*-
"""Testcase "Báo cáo chi tiết hiệu quả gộp theo chuyến xe" — KHUÔN CHUẨN skill testcase-documenter (tc_chuan.build_chuan, loai='bao_cao').
Khuôn script: ../hieu-qua-gop-xe/gen_testcase.py (màn khác, đã duyệt). Case chung (phân trang, kỳ, popup, cột, quyền) ở _tc_trp.py.
TC cũ (khuôn tc_engine 29/10/2026, 111 case): gen_testcase_v1.py — chỉ để tra ngược. Mỗi case mới gắn nhãn với case cũ:
  g:<id> giữ nghiệp vụ (đổi khuôn / câu chữ), s:<id> sửa theo màn hiện tại, t thêm mới; case cũ không được nhắc tới = bỏ.
Chạy: python gen_testcase.py  (in thống kê giữ / sửa / thêm / bỏ)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _tc_trp import _sach, C, sections, dem, build_chuan, pt_chung, ky_chung, popup_chung, cot_chung, pq_chung  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

NGAY = '08/12/2026'
TEN = 'Báo cáo chi tiết hiệu quả gộp theo chuyến xe'
MODULE = 'BC chi tiết hiệu quả gộp theo chuyến xe'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)
MENU = 'Vào phân hệ Vận chuyển > Báo cáo vận chuyển > bấm "Báo cáo chi tiết hiệu quả gộp theo chuyến xe"'
MENU_XE = 'Vận chuyển > Báo cáo vận chuyển > Báo cáo hiệu quả gộp xe vận tải'
LOC = 'Chọn Kỳ = Tuỳ chọn, Thời gian 01/10/2026 - 31/10/2026'
T10 = 'Tài khoản TK-SA (quyền Xem báo cáo vận chuyển mức Tổng công ty); kỳ tháng 10/2026 trên môi trường thử có 40 chuyến, 6 xe.'
KY_D = 'Kỳ Tuỳ chọn, Thời gian từ ngày D đến ngày D (D = ngày lập dữ liệu mẫu)'
MAU = 'Đã lập bộ dữ liệu mẫu ở mục 9 của khối mô tả (HT-TEST01..04, xe 29C-TEST1/2/3).'
CH_HT = 'Vận chuyển > Chuyến xe > Chuyến xe chở hàng chờ hạch toán'
Q = '"Xem báo cáo vận chuyển"'
TAG = []


def L_(*lines):
    return '\n'.join(lines)


def K(tag, case):
    TAG.append(tag)
    return case


def KS(tags, cases):
    assert len(tags) == len(cases), (len(tags), len(cases))
    TAG.extend(tags)
    return cases


def thay(cases, pairs):
    out = []
    for c in cases:
        c = list(c)
        for a, b in pairs:
            c = [x.replace(a, b) for x in c]
        out.append(tuple(c))
    return out


M = {
    'ten': TEN, 'menu': MENU, 'url': '/transport/trip-gross-reports/detail', 'loc': LOC,
    'dv': 'xe', 'loc_nhieu': 'Chọn Kỳ = Năm nay, ô Số dòng/trang = 10',
    'nhieu_trang': 'Tài khoản TK-SA; kỳ Năm nay có 13 xe có chuyến (2 trang khi 10 xe/trang). Kỳ có trên 20 xe mới kiểm được hết các bước (môi trường thử chỉ có 13 xe: ghi lại vào cột Ghi chú).',
    'doi_loc': 'Chọn 1 biển số ở ô Biển số xe',
    'thu_tu': 'xe theo biển số Z -> A, chuyến trong xe theo ngày hạch toán mới -> cũ',
    'tong_ghi_chu': 'N chỉ đếm số xe có chuyến theo bộ lọc',
    'theo': 'theo ngày hạch toán', 'ngay_loc': 'ngày hạch toán',
    'bien_ngay': 'Có chuyến TPE_HTCXCH_03215 (xe 29D-53315) hạch toán trong ngày 30/10/2026.',
    'loc_nhieu_o': 'Kỳ Năm nay, Lái xe, Biển số xe 29D-53315',
    'xoaloc_them': ' (ô Công ty giữ công ty bị khoá nếu không có quyền mức Tổng công ty)',
    'man_khac': MENU_XE,
    'popup_mo': LOC + ', bấm số 40 ở cột Số chuyến dòng TỔNG', 'popup_dv': 'chuyến',
    'pre_popup': T10, 'pre_0': 'Kỳ có ô loại chuyến bằng 0 (vd Kỳ Tháng này chỉ có 1 chuyến xe chở hàng).',
    'popup_kw': 'Thắng', 'popup_fields': 'biển số, phiếu hạch toán, chuyến xe, tuyến đường, xe chạy thực tế, lái xe',
    'popup_empty': 'Không có chuyến xe nào khớp bộ lọc.', 'popup_filter': 'Biển số xe', 'popup_sort': 'Lãi gộp',
    'list_title': 'DANH SÁCH CHUYẾN XE — HIỆU QUẢ GỘP', 'list_file': 'danh_sach_chuyen_xe_hieu_qua_gop_yyyymmdd.xlsx',
    'popup_xl_buoc': ', tích các cột, bấm Xuất Excel',
    'popup_xl_noi_dung': 'File gồm đúng các dòng của ô số (+ từ khoá), đúng các cột đã chọn, có dòng "N chuyến · Cước · Chi phí lái xe · Lãi gộp … VND"',
    'cot_ds': 'STT, Biển số xe / Phiếu hạch toán, Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Lái xe, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch, Cước, Chi phí lái xe, Lãi gộp',
    'cot_n': '17', 'cot_khoa': 'Biển số xe / Phiếu hạch toán', 'cot_an': 'Xe chạy thực tế', 'cot_keo': 'Lãi gộp',
    'quyen_ten': 'quyền ' + Q, 'quyen_cao': 'quyền ' + Q + ' mức Tổng công ty',
    'pre_url_cty': 'Tài khoản TK-CT-A (mức Công ty, Công ty A); biết mã của Công ty B.',
}

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: từng chuyến xe trong kỳ, nhóm theo xe — km định mức / thực chạy / chênh lệch, Cước, Chi phí lái xe (công lái xe, xăng xe, chi phí khác, vé cầu đường) và Lãi gộp.',
        'Chức năng: Xem báo cáo, Tìm kiếm / lọc, Xem danh sách chuyến xe (popup), Tùy chỉnh cột, Xuất Excel, In.',
        'Đường vào: ' + MENU + '; hoặc bấm biển số ở ' + MENU_XE + ' (mở sẵn kỳ + biển số).')),
    ('2. Đối tượng được tính / hiển thị', L_(
        '1 "chuyến" = 1 phiếu hạch toán chuyến xe chở hàng hoặc chuyến xe khác ở trạng thái Đã hạch toán, có ít nhất 1 bút toán Công lái xe / Xăng xe / Chi phí khác / Vé cầu đường GẮN LÁI XE, ngày hạch toán trong kỳ.',
        'Bảng: dòng TỔNG -> dòng xe (1, 2…; biển số xe chạy thực tế) -> dòng chuyến (1.1, 1.2…; mã phiếu hạch toán).',
        '17 cột: STT | Biển số xe / Phiếu hạch toán | Số chuyến | Thời gian | Tải trọng tính cước | Dòng xe tính cước | Xe chạy thực tế | Chuyến xe | Tuyến đường | Lái xe | KM định mức | KM thực chạy | Chênh lệch (KM) | % Chênh lệch | Cước | Chi phí lái xe | Lãi gộp.',
        'Khối tổng hợp: Chuyến xe (Tất cả chuyến, Chuyến xe chở hàng, Chuyến xe khác, Chuyến lỗ), Hiệu quả gộp (Cước, Chi phí lái xe, Lãi gộp), Quãng đường.')),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Phiếu hạch toán chưa hạch toán (đang tạo / chờ duyệt / đã huỷ).',
        '-  Phiếu chỉ có bút toán không gắn lái xe.',
        '-  Bút toán Công tác phí (không cộng vào Chi phí lái xe).',
        '-  Bút toán có ngày hạch toán ngoài kỳ.',
        '-  Chuyến ngoài phạm vi quyền của người xem.')),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô Kỳ lọc theo NGÀY HẠCH TOÁN của bút toán chi phí lái xe: Tuần này / Tháng này (mặc định) / Tháng trước / Năm nay / Tuỳ chọn (Từ ngày -> Đến ngày, tính cả 2 đầu).',
        'Cột "Thời gian" là ngày cập nhật phiếu hạch toán — có thể khác ngày dùng để lọc kỳ.',
        'Ô lọc khác: Công ty, Lái xe, Phiếu hạch toán (gõ, nhấn Enter), Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe.')),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Cấp 0: dòng TỔNG. Cấp 1: xe (biển số Z -> A, phân trang theo xe, mặc định 10). Cấp 2: chuyến (ngày hạch toán mới -> cũ, cùng ngày mã phiếu lớn trước).',
        'Ô chọn cấp bung: "Chỉ xe" / "Đến từng chuyến xe" (mặc định). Bảng chính không sắp xếp theo cột.')),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  1 phiếu hạch toán = 1 dòng chuyến dù có nhiều bút toán / nhiều lái xe; dòng xe = cộng các chuyến của xe.',
        '-  1 xe 1 dòng, gộp cả chuyến xe chở hàng và chuyến xe khác.',
        '-  Chi phí lái xe của chuyến cộng MỌI bút toán chi phí lái xe của phiếu, kể cả bút toán không gắn lái xe và của lái xe khác (khi lọc Lái xe).',
        '-  % Chênh lệch dòng xe / TỔNG tính lại trên tổng km, KHÔNG cộng dồn %.')),
    ('7. Phân quyền cấp', L_(
        'Màn không chặn quyền vào; mọi người đăng nhập đều mở được và dùng mọi nút. Quyền "Xem báo cáo vận chuyển" — mức: Công ty / Tổng công ty — chỉ mở rộng phạm vi:',
        '-  Mức Tổng công ty: mọi công ty; ô Công ty mở.',
        '-  Mức Công ty: chuyến có bút toán lái xe thuộc công ty của người xem; ô Công ty khoá.',
        '-  Không quyền: chuyến có bút toán lái xe do chính người xem lập; ô Công ty khoá.')),
    ('8. Cách tính các ô thống kê', L_(
        'Cước = cước cần phân bổ của chuyến xe. Chi phí lái xe = tổng bút toán Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường của phiếu. Lãi gộp = Cước - Chi phí lái xe.',
        'KM định mức = km tuyến x 2 nếu 2 chiều (chuyến xe khác không tuyến: km nhập trên chuyến). KM thực chạy = km kết thúc - km bắt đầu. Chênh lệch = thực chạy - định mức. % = Chênh lệch / KM định mức x 100.',
        'Chuyến lỗ = số chuyến có lãi gộp < 0. Chân bảng "Hiển thị a–b / N xe".')),
    ('9. Ghi chú đọc bảng', L_(
        '-  Số dạng 1,234,567 (tối đa 2 số lẻ); dòng TỔNG / dòng xe số 0 in "0" chữ nhạt; dòng chuyến và popup số 0 để trống.',
        '-  KM thực chạy có thể rất lớn / âm do km trên chuyến nhập sai — không phải lỗi báo cáo.',
        'Dữ liệu thật (môi trường thử 08/12/2026): tháng 10/2026 = 40 chuyến, 6 xe, Cước 24,720,667, Chi phí lái xe 18,129,331, Lãi gộp 6,591,336, 14 chuyến lỗ; xe 29D-53315 = 2 chuyến (TPE_HTCXCH_03215, 03214), Lãi gộp 402,722; năm 2026 = 1.802 chuyến, 13 xe.',
        'Dữ liệu mẫu tự lập (ngày D, lập trên các màn Chuyến xe của phân hệ Vận chuyển):',
        '-  Công ty A, Công ty B; LX-A lái xe Công ty A, LX-B lái xe Công ty B. Tuyến TD-TEST 100 km.',
        '-  HT-TEST01: chuyến xe chở hàng CX-TEST01, xe 29C-TEST1, LX-A, tuyến TD-TEST 2 chiều, km 10,000 -> 10,230, Cước 5,000,000; bút toán Công lái xe 800,000, Xăng xe 1,200,000, Chi phí khác 150,000, Vé cầu đường 100,000, Công tác phí 300,000.',
        '-  HT-TEST02: chuyến xe khác CXK-TEST02, xe 29C-TEST1, LX-A, tuyến không có sẵn (Kho TEST - Công trình TEST) 50 km 1 chiều, km 20,000 -> 20,060, Cước 900,000; bút toán 200,000 + 300,000 + 37,500 + 450,000.',
        '-  HT-TEST03: chuyến xe chở hàng CX-TEST03, xe 29C-TEST2, LX-B, tuyến TD-TEST 1 chiều, km 5,000 -> 5,090, Cước 3,000,000; bút toán 360,000 + 540,000 + 67,500 + 50,000.',
        '-  HT-TEST04: xe 29C-TEST3, LX-A, Cước 2,000,000; phiếu chỉ Lưu (Đang tạo, CHƯA hạch toán).',
        'Kết quả mong đợi (kỳ chỉ có dữ liệu mẫu): HT-TEST01 200 / 230 / 30 / 15%, 5,000,000 / 2,250,000 / 2,750,000; HT-TEST02 50 / 60 / 10 / 20%, 900,000 / 987,500 / -87,500; HT-TEST03 100 / 90 / -10 / -10%, 3,000,000 / 1,017,500 / 1,982,500; 29C-TEST1 2 chuyến 250 / 290 / 40 / 16%, Lãi gộp 2,662,500; TỔNG 3 chuyến, 2 xe, 350 / 380 / 30 / 8.57%, 8,900,000 / 4,255,000 / 4,645,000.',
        'Tài khoản: TK-SA (mức Tổng công ty), TK-TCT (mức Tổng công ty, không phải quản trị), TK-CT-A (mức Công ty, Công ty A), TK-KT-A / TK-KT-B (không quyền, lập HT-TEST01-02 / HT-TEST03), TK-Z (không quyền, chưa lập phiếu).')),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    K('s:R00,S1-001', C('Mở màn hình từ menu', 'P0', 'Tài khoản bất kỳ đã đăng nhập (kể cả TK-Z không có quyền nào).', ['1. Đăng nhập', '2. ' + MENU], '',
      ['Tiêu đề trang "Báo cáo chi tiết hiệu quả gộp theo chuyến xe" có icon (i); rê chuột hiện mục đích báo cáo',
       'Mục menu hiện với mọi tài khoản, mở được màn, không báo thiếu quyền', 'Báo cáo tự tải theo Kỳ "Tháng này"'])),
    K('t', C('Bố cục khu vực lọc và các nút', 'P1', 'Đang mở màn.', ['1. Quan sát khu vực lọc'], '',
      ['Tiêu đề "Bộ lọc báo cáo chi tiết hiệu quả gộp theo chuyến xe" + icon (i)',
       'Ô Kỳ, Công ty, Lái xe, Phiếu hạch toán, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe; nút Tìm kiếm, Xóa lọc',
       'Cụm nút góc phải theo thứ tự: Cấu hình cột hiển thị (biểu tượng cột), In báo cáo, Xuất Excel', 'Màn không có nút Thêm / Sửa / Xóa'])),
    K('s:S1-002', C('Khối tổng hợp đầu trang', 'P0', T10, ['1. ' + LOC, '2. Quan sát khối tổng hợp'], '',
      ['Dòng "Kỳ từ 01/10/2026 đến 31/10/2026 (theo ngày hạch toán) · 40 chuyến · 6 xe · Lãi gộp 6,591,336"',
       'Khối CHUYẾN XE: Tất cả chuyến 40, Chuyến xe chở hàng 37 (Lãi gộp 4,195,131), Chuyến xe khác 3 (Lãi gộp 2,396,205), Chuyến lỗ 14 (Lãi gộp -2,564,542, nền cam)',
       'Khối HIỆU QUẢ GỘP: Cước 24,720,667, Chi phí lái xe 18,129,331, Lãi gộp 6,591,336',
       'Khối QUÃNG ĐƯỜNG: KM định mức 2,769 km, KM thực chạy 358,225 km, Chênh lệch 355,456 km, % Chênh lệch 12,836.98%'])),
    K('s:S4-014', C('Ô trong khối tổng hợp bằng 0 thì ẩn', 'P2', 'Kỳ chỉ có chuyến xe chở hàng lãi gộp dương, km thực chạy bằng định mức.',
      ['1. Chọn kỳ đó'], '',
      ['Không hiện ô Chuyến xe khác, Chuyến lỗ', 'Khối Quãng đường chỉ có KM định mức, KM thực chạy (ẩn Chênh lệch, % Chênh lệch)'])),
    K('g:S1-003', C('Thu gọn / mở rộng khối tổng hợp', 'P2', 'Đang xem báo cáo.', ['1. Bấm "Thu gọn"', '2. Bấm "Mở rộng"'], '',
      ['Bước 1: chỉ còn dòng kỳ, các khối số ẩn', 'Bước 2: hiện lại đủ khối'])),
    K('t', C('Kiểm tra đủ các cột của bảng', 'P0', 'Đang mở màn.', ['1. Đọc tiêu đề bảng từ trái sang phải'], '',
      [M['cot_ds'].replace('Biển số xe / Phiếu hạch toán', 'Biển số xe / Phiếu hạch toán (kèm ô chọn cấp bung)').replace(', ', ' | '),
       'Các cột Thời gian, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch, Cước, Chi phí lái xe, Lãi gộp có icon (i); tiêu đề cột số canh phải'])),
    K('s:S1-004', C('Nội dung icon (i) của tiêu đề cột', 'P2', 'Đang mở màn.', ['1. Rê chuột vào icon (i) của cột Chi phí lái xe, % Chênh lệch, Thời gian'], '',
      ['Chi phí lái xe: "CHI PHÍ LÁI XE • Tổng bút toán Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường của phiếu hạch toán • Gồm cả bút toán không gắn lái xe; không gồm Công tác phí"',
       '% Chênh lệch: "% CHÊNH LỆCH • Chênh lệch ÷ KM định mức × 100 • Dòng xe / TỔNG tính trên tổng km, không cộng dồn %"',
       'Thời gian: nói rõ là ngày cập nhật phiếu, kỳ lọc theo NGÀY HẠCH TOÁN; nội dung không nhắc tới hệ thống cũ'])),
    K('s:S3-001', C('Bảng có số liệu: 3 loại dòng, cây mở sẵn đến từng chuyến', 'P0', T10, ['1. ' + LOC], '',
      ['Dòng đầu "TỔNG" nền cam, cột tên ghi "BIỂN SỐ XE / PHIẾU HẠCH TOÁN" có icon (i)',
       'Dòng xe STT 1, 2… nền xanh, biển số in đậm, có mũi tên thu / bung', 'Dưới mỗi xe sẵn các dòng chuyến STT 1.1, 1.2…, cột tên là mã phiếu hạch toán dạng liên kết'])),
    K('s:S3-002', C('Ô chọn cấp bung Chỉ xe / Đến từng chuyến xe', 'P0', T10, ['1. ' + LOC, '2. Chọn "Chỉ xe"', '3. Chọn "Đến từng chuyến xe"'], '',
      ['Bước 2: chỉ còn dòng TỔNG và 6 dòng xe', 'Bước 3: mọi xe bung đủ dòng chuyến', 'Không tải lại dữ liệu, số liệu không đổi'])),
    K('g:S3-003', C('Mũi tên bung / thu từng xe', 'P1', T10, ['1. ' + LOC, '2. Bấm mũi tên ở dòng xe 29D-53315', '3. Bấm lại'], '',
      ['Bước 2: ẩn 2 dòng chuyến của xe 29D-53315 (rê chuột: "Ẩn các chuyến xe"), các xe khác giữ nguyên', 'Bước 3: hiện lại 2 dòng chuyến ("Hiện các chuyến xe")'])),
    K('g:S3-004', C('Đổi trang / đổi lọc giữ cấp bung đang chọn', 'P2', 'Tài khoản TK-SA, Kỳ Năm nay (13 xe).', ['1. Chọn "Chỉ xe"', '2. Sang trang 2', '3. Đổi Kỳ sang Tuỳ chọn tháng 10/2026'], '',
      ['Trang 2 và kết quả lọc mới vẫn ở cấp "Chỉ xe"'])),
    K('s:S3-005', C('Nội dung một dòng chuyến', 'P0', T10, ['1. ' + LOC, '2. Lọc Biển số xe 29D-53315', '3. Đọc dòng 1.1'], '',
      ['1.1 | TPE_HTCXCH_03215 | Thời gian 30/10/2026 | 1 tấn | Xe bán tải | 29D-53315 - 1 tấn - Xe bán tải | TP - 1 tấn - 29D-53315 - 19/10/2026-18:08 | Phan Trọng Tuệ, Hà Nội - KCN Thạch Thất, Thạch Thất, Hà Nội | Nguyễn Hồng Thắng - 12210320',
       'KM định mức 50, KM thực chạy 56, Chênh lệch 6, % 12%, Cước 400,000, Chi phí lái xe 46,367, Lãi gộp 353,633', 'Cột Số chuyến của dòng chuyến để trống'])),
    K('g:S3-006', C('Dòng chuyến xe khác không có tuyến', 'P1', MAU, ['1. Mở báo cáo ' + KY_D, '2. Đọc dòng HT-TEST02'], '',
      ['Tuyến đường: "Kho TEST - Công trình TEST" (điểm đầu - điểm cuối)', 'KM định mức 50 (km nhập trên chuyến, 1 chiều)', 'Chuyến xe: liên kết mở chuyến xe khác'])),
    K('s:S3-011', C('Bấm mã phiếu / tên chuyến mở màn tương ứng ở tab mới', 'P0', T10, ['1. ' + LOC, '2. Bấm mã TPE_HTCXCH_03215', '3. Bấm tên chuyến xe của dòng đó', '4. Làm lại với 1 dòng chuyến xe khác của xe 29D-54533'], '',
      ['Rê chuột vào mã: "Mở TPE_HTCXCH_03215 ở tab mới"', 'Bước 2: mở chi tiết phiếu hạch toán chuyến xe chở hàng ở tab mới; bước 3: chi tiết chuyến xe chở hàng',
       'Bước 4: mở đúng màn phiếu hạch toán / chuyến xe KHÁC', 'Tab báo cáo giữ nguyên'])),
    K('s:S1-005', C('Mở từ Báo cáo hiệu quả gộp xe vận tải', 'P0', 'Tài khoản TK-SA.', ['1. Vào ' + MENU_XE + ', Kỳ Năm nay', '2. Bấm biển số 29H-01788'], '',
      ['Mở tab mới Báo cáo chi tiết hiệu quả gộp theo chuyến xe, Kỳ Năm nay, ô Biển số xe = 29H-01788',
       'Có 12 chuyến; dòng xe: 656 / 700 / 44 / 6.71%, Cước 5,054,000, Chi phí lái xe 1,638,700, Lãi gộp 3,415,300 — bằng dòng xe 29H-01788 ở báo cáo xe vận tải', 'Tab báo cáo gốc giữ nguyên'])),
    K('g:S1-006', C('Mở từ BC xe vận tải với kỳ Tuỳ chọn và có chọn công ty', 'P1', 'Tài khoản TK-SA.', ['1. Ở báo cáo xe vận tải chọn Kỳ Tuỳ chọn 01/10/2026 - 31/10/2026, chọn 1 công ty', '2. Bấm 1 biển số'], '',
      ['Báo cáo chi tiết mở với Kỳ Tuỳ chọn đúng 01/10/2026 - 31/10/2026, đúng Công ty, đúng Biển số', 'Số liệu khớp dòng xe đã bấm'])),
    K('g:S1-007', C('Mở từ BC xe vận tải có công ty khi không có quyền tổng công ty', 'P1', 'Tài khoản TK-CT-A (mức Công ty).', ['1. Mở đường dẫn báo cáo chi tiết kèm công ty khác (vd sao chép từ tài khoản TK-SA)'], '',
      ['Ô Công ty vẫn khoá ở Công ty A; không hiện số liệu công ty khác'])),
    K('g:S1-008', C('Giá trị lạ trên thanh địa chỉ', 'P2', 'Tài khoản bất kỳ.', ['1. Mở đường dẫn màn kèm tham số kỳ / ngày / biển số không hợp lệ'],
      ['?period=abc', '?period=custom&from=2026-13-45', '?license_plate_id=xyz'],
      ['Màn mở bình thường, giá trị không hợp lệ bị bỏ qua (Kỳ về "Tháng này" / ô trống)', 'Không lỗi, không trắng màn'])),
    K('g:S1-009', C('Chuyến không xác định được biển số', 'P2', 'Có chuyến không gắn xe chạy thực tế và không ghi biển số.', ['1. Chọn kỳ có chuyến đó'], '',
      ['Chuyến vào nhóm "Chưa có biển số"', 'Không mất chuyến khỏi dòng TỔNG'])),
    K('g:S1-010', C('Không có dữ liệu', 'P1', 'Kỳ Tuỳ chọn không có chuyến nào (vd 01/01/2020 - 02/01/2020).', ['1. Chọn Kỳ Tuỳ chọn với khoảng ngày trên'], '',
      ['Bảng hiện "Không có chuyến xe nào khớp bộ lọc."', 'Dòng TỔNG và khối tổng hợp hiện 0', 'Số 0 không bấm được'])),
    K('t', C('Thời gian tải báo cáo', 'P1', 'Tài khoản TK-SA; năm 2026 có 1.802 chuyến, 13 xe.', ['1. Chọn Kỳ = Năm nay', '2. Bấm giờ đến khi bảng hiện số'], '',
      ['Báo cáo hiện dưới 5 giây (môi trường thử 08/12/2026: kỳ tháng 10 khoảng 3–4 giây kể cả lúc mở trang)', 'Trong lúc tải bảng mờ đi, giữ số cũ, không trắng màn'])),
    K('t', C('Lỗi tải báo cáo giữ số liệu cũ', 'P2', 'Đang xem báo cáo có số.', ['1. Ngắt mạng', '2. Đổi Kỳ'], '',
      ['Báo lỗi (vd "Không tải được báo cáo. Vui lòng thử lại.")', 'Bảng giữ số liệu cũ; có mạng lại bấm Tìm kiếm thì tải bình thường'])),
    K('g:S3-014', C('Tiêu đề bảng dính khi cuộn, cuộn ngang', 'P2', 'Tài khoản TK-SA, Kỳ Năm nay, 50 xe/trang.', ['1. Cuộn dọc xuống cuối bảng', '2. Kéo thanh cuộn ngang trên / dưới bảng'], '',
      ['Tiêu đề cột luôn dính trên cùng khi cuộn', 'Bảng rộng có thanh cuộn ngang ở trên và dưới, kéo cái nào bảng cũng cuộn theo'])),
]
_pt = pt_chung(dict(M, loc=LOC))
_pt[4] = C('STT dòng xe liên tục giữa các trang', 'P1', M['nhieu_trang'],
           ['1. Kỳ Năm nay, 10 xe/trang', '2. Ghi STT dòng xe cuối trang 1', '3. Sang trang 2, đọc STT dòng xe đầu tiên và dòng chuyến của nó'], '',
           ['Trang 1 kết thúc ở 10, trang 2 bắt đầu ở 11', 'Dòng chuyến của xe 11 đánh 11.1, 11.2…'])
_pt = thay(_pt, [('bấm sang trang 3', 'bấm sang trang 2')])
G1 += KS(['s:S3-009', 't', 't', 't', 's:S3-008', 't', 't', 't'], _pt)

# ================================================================== II. TÌM KIẾM & LỌC
_ky = thay(ky_chung(M), [('Số liệu bằng đúng kỳ Tháng trước khi tháng trước là tháng 10/2026', 'Số liệu: 40 chuyến, 6 xe, Lãi gộp 6,591,336')])
G2 = KS(['t', 's:S2-001', 't', 's:S2-002', 's:S2-003', 't', 'g:S2-004', 's:S2-014', 't', 's:S2-016', 't', 't', 'g:S2-017'], _ky) + [
    K('s:S2-005', C('Lọc theo Công ty, đổi công ty xoá ô Lái xe', 'P0', 'Tài khoản TK-TCT; ' + MAU, ['1. Mở báo cáo ' + KY_D, '2. Chọn Lái xe LX-A', '3. Đổi Công ty sang Công ty B'], '',
      ['Bước 3: ô Lái xe bị xoá giá trị, danh sách Lái xe chỉ còn nhân viên Công ty B', 'Chỉ còn HT-TEST03 (lái xe LX-B thuộc Công ty B)',
       'Lọc theo công ty của LÁI XE trên bút toán, không theo công ty người lập phiếu'])),
    K('s:S2-006', C('Lọc theo Lái xe', 'P0', T10, ['1. ' + LOC, '2. Ô Lái xe gõ "12210320", chọn Nguyễn Hồng Thắng'], '',
      ['Danh sách ô Lái xe dạng "Mã - Họ tên", gõ mã hoặc tên đều tìm được', 'Mọi dòng chuyến còn lại có "Nguyễn Hồng Thắng - 12210320" ở cột Lái xe; có 2 chuyến của xe 29D-53315',
       'Báo cáo tự tải lại, về trang 1'])),
    K('g:S2-007', C('Lọc Lái xe trên phiếu có nhiều lái xe — chi phí tính cả phiếu', 'P1', 'Phiếu HT-X có bút toán Công lái xe 300,000 của LX-A và 200,000 của LX-B.', ['1. Chọn kỳ chứa HT-X, lọc Lái xe LX-A'], '',
      ['HT-X vẫn hiện, cột Lái xe ghi cả 2 lái xe', 'Chi phí lái xe = đủ 500,000 (không chỉ phần của LX-A)'])),
    K('s:S2-008', C('Lọc Phiếu hạch toán bằng một phần mã, chờ Enter', 'P0', T10, ['1. ' + LOC, '2. Gõ "03199" vào ô Phiếu hạch toán, chưa nhấn Enter', '3. Nhấn Enter', '4. Gõ "  03199  " (có khoảng trắng), bấm Tìm kiếm'], '',
      ['Bước 2: báo cáo chưa lọc (vẫn 40 chuyến)', 'Bước 3: còn 1 chuyến TPV_HTCXCH_03199, Lãi gộp 809,393', 'Bước 4: kết quả như bước 3; tìm không phân biệt hoa thường'])),
    K('g:S2-009', C('Ô Phiếu hạch toán có ký tự đặc biệt', 'P2', T10, ['1. ' + LOC, '2. Gõ từng chuỗi ở Test data, nhấn Enter'], ['%', '_', "' OR 1=1 --", '<b>x</b>'],
      ['Không lỗi; "%", "_" chỉ khớp mã có đúng ký tự đó (không hiểu là ký tự đại diện)', 'Không có kết quả thì "Không có chuyến xe nào khớp bộ lọc."'])),
    K('g:S2-010', C('Lọc Tải trọng xe và Dòng xe', 'P1', T10, ['1. ' + LOC, '2. Chọn Tải trọng xe "1 tấn"', '3. Chọn thêm Dòng xe "Xe bán tải"'], '',
      ['Mọi dòng chuyến còn lại có Tải trọng tính cước "1 tấn" (bước 3: và Dòng xe tính cước "Xe bán tải")', 'Danh sách 2 ô là danh mục đang hoạt động, xếp theo tên'])),
    K('g:S2-011', C('Lọc Tuyến đường', 'P1', T10, ['1. ' + LOC, '2. Chọn Tuyến đường "Phan Trọng Tuệ, Hà Nội - KCN Thạch Thất, Thạch Thất, Hà Nội"'], '',
      ['Chỉ còn chuyến chọn đúng tuyến đó (có TPE_HTCXCH_03215)', 'Chuyến xe khác không chọn tuyến không xuất hiện'])),
    K('s:S2-012', C('Lọc theo Biển số xe', 'P0', T10, ['1. ' + LOC, '2. Chọn Biển số xe 29D-53315'], '',
      ['Chỉ còn 1 xe 29D-53315 với 2 chuyến TPE_HTCXCH_03215, TPE_HTCXCH_03214', 'Dòng kỳ: "2 chuyến · 1 xe · Lãi gộp 402,722"', 'Ô Biển số xe gõ được để tìm, có nút × xoá'])),
    K('g:S2-013', C('Kết hợp nhiều ô lọc', 'P1', T10, ['1. ' + LOC, '2. Chọn Lái xe Nguyễn Hồng Thắng, Biển số 29D-53315, gõ "03215" ở ô Phiếu hạch toán, nhấn Enter'], '',
      ['Chỉ còn 1 chuyến TPE_HTCXCH_03215 (các ô là điều kiện VÀ)', 'Bỏ ô Phiếu hạch toán, nhấn Enter: còn 2 chuyến'])),
    K('t', C('Lọc không có kết quả', 'P1', T10, ['1. ' + LOC, '2. Chọn 1 biển số không chạy chuyến nào trong tháng 10/2026'], '',
      ['"Không có chuyến xe nào khớp bộ lọc."', 'Khối tổng hợp toàn 0'])),
    K('g:S2-015', C('Cài đặt bộ lọc: ẩn ô đang có giá trị', 'P2', 'Màn hẹp, có nút "Cài đặt bộ lọc"; đang lọc Biển số xe 29D-53315.', ['1. Bấm Cài đặt bộ lọc, bỏ hiển thị ô Biển số xe, lưu'], '',
      ['Ô Biển số xe ẩn, giá trị lọc của ô đó bị bỏ, báo cáo tải lại đủ xe', 'Cấu hình ô hiển thị được ghi nhớ theo người dùng'])),
]

# ================================================================== III. SỐ LIỆU BÁO CÁO
G3 = [
    K('s:S4-001,S4-002', C('Ghi số nền và lập dữ liệu mẫu', 'P0', 'Tài khoản TK-KT-A; các danh mục ở mục 9 đã có.',
      ['1. Mở báo cáo ' + KY_D + ', ghi lại dòng TỔNG (số nền)', '2. Vận chuyển > Chuyến xe > Chuyến xe chở hàng: lập CX-TEST01, xuất phát km 10,000, kết thúc km 10,230', '3. ' + CH_HT + ': lập HT-TEST01 cho CX-TEST01 với các bút toán ở mục 9, hạch toán'], '',
      ['Phiếu HT-TEST01 ở trạng thái Đã hạch toán', 'Ghi mã thật của phiếu vào cột Ghi chú nếu hệ thống sinh mã khác'])),
    K('s:S4-003', C('HT-TEST01 lên báo cáo đúng từng cột', 'P0', MAU, ['1. Mở báo cáo ' + KY_D + ', lọc Biển số 29C-TEST1', '2. Đọc dòng HT-TEST01'], '',
      ['KM định mức 200 (100 x 2 chiều), KM thực chạy 230, Chênh lệch 30, % 15%', 'Cước 5,000,000, Chi phí lái xe 2,250,000, Lãi gộp 2,750,000', 'Lái xe: LX-A (Họ tên - Mã)'])),
    K('g:S4-004', C('Công tác phí KHÔNG tính vào Chi phí lái xe', 'P0', MAU, ['1. Đọc Chi phí lái xe của HT-TEST01'], '',
      ['Chi phí lái xe = 800,000 + 1,200,000 + 150,000 + 100,000 = 2,250,000', 'KHÔNG cộng Công tác phí 300,000'])),
    K('g:S4-005', C('Phiếu hạch toán Đang tạo không lên báo cáo', 'P0', MAU, ['1. Mở báo cáo ' + KY_D + ', lọc Biển số 29C-TEST3'], '',
      ['"Không có chuyến xe nào khớp bộ lọc." (HT-TEST04 chưa hạch toán)'])),
    K('g:S4-006', C('Chuyến xe khác lỗ hiện ở ô Chuyến lỗ', 'P0', MAU, ['1. Mở báo cáo ' + KY_D, '2. Đọc dòng HT-TEST02 và khối Chuyến xe'], '',
      ['HT-TEST02: Cước 900,000, Chi phí lái xe 987,500, Lãi gộp -87,500', 'Ô Chuyến xe khác 1 (Lãi gộp -87,500); ô Chuyến lỗ 1 (Lãi gộp -87,500)'])),
    K('g:S4-007', C('Dòng xe cộng 2 loại chuyến, % tính trên tổng km', 'P0', MAU, ['1. Mở báo cáo ' + KY_D + ', đọc dòng xe 29C-TEST1'], '',
      ['2 chuyến (HT-TEST01 chở hàng + HT-TEST02 chuyến xe khác) trong 1 dòng xe', 'KM 250 / 290 / 40; % = 40 / 250 x 100 = 16% (KHÔNG phải 15% + 20%)', 'Cước 5,900,000, Chi phí 3,237,500, Lãi gộp 2,662,500'])),
    K('g:S4-008', C('Chuyến của xe khác, lái xe công ty khác', 'P0', MAU, ['1. Tài khoản TK-TCT mở báo cáo ' + KY_D], '',
      ['Xe 29C-TEST2 có HT-TEST03: 100 / 90 / -10 / -10%, Cước 3,000,000, Chi phí 1,017,500, Lãi gộp 1,982,500', 'Chênh lệch âm có dấu "-"'])),
    K('g:S4-009', C('Dòng TỔNG và khối tổng hợp với đủ 3 chuyến mẫu', 'P0', MAU + ' Kỳ D chỉ có dữ liệu mẫu (nếu có dữ liệu khác thì cộng thêm số nền).', ['1. TK-TCT mở báo cáo ' + KY_D], '',
      ['TỔNG: 3 chuyến, 2 xe, 350 / 380 / 30 / 8.57%, Cước 8,900,000, Chi phí 4,255,000, Lãi gộp 4,645,000',
       'Khối Chuyến xe: Tất cả 3; Chuyến xe chở hàng 2 (Lãi gộp 4,732,500); Chuyến xe khác 1 (-87,500); Chuyến lỗ 1 (-87,500)'])),
    K('g:S4-010', C('Bút toán không gắn lái xe vẫn cộng vào chi phí', 'P0', 'Phiếu HT-Y có Công lái xe 100,000 (gắn LX-A) và Xăng xe 50,000 (KHÔNG gắn lái xe).', ['1. Chọn kỳ chứa HT-Y'], '',
      ['HT-Y lên báo cáo, Chi phí lái xe = 150,000', 'Cột Lái xe chỉ ghi LX-A'])),
    K('g:S4-011', C('Phiếu chỉ có bút toán không gắn lái xe không lên', 'P1', 'Phiếu HT-Z đã hạch toán trong kỳ, mọi bút toán chi phí KHÔNG gắn lái xe.', ['1. Chọn kỳ chứa HT-Z, gõ mã HT-Z ở ô Phiếu hạch toán, nhấn Enter'], '',
      ['"Không có chuyến xe nào khớp bộ lọc."'])),
    K('g:S4-012', C('Phiếu ngoài kỳ không lên', 'P0', MAU, ['1. Chọn Kỳ Tuỳ chọn từ D+1 đến D+1'], '', ['Không có HT-TEST01..03'])),
    K('g:S4-013', C('Kỳ theo ngày hạch toán chứ không theo ngày cập nhật', 'P2', 'Phiếu HT-5 hạch toán ngày 30/09/2026, cập nhật (sửa ghi chú) ngày 02/10/2026.', ['1. Kỳ Tuỳ chọn 01/09/2026 - 30/09/2026', '2. Kỳ Tuỳ chọn 01/10/2026 - 31/10/2026'], '',
      ['HT-5 CÓ ở kỳ tháng 9, KHÔNG có ở kỳ tháng 10', 'Cột Thời gian của HT-5 hiện 02/10/2026 (ngày cập nhật)'])),
    K('g:S4-015', C('Hạch toán lại sau khi sửa số trên phiếu', 'P1', MAU, ['1. Bỏ hạch toán HT-TEST01, sửa Xăng xe thành 1,000,000, hạch toán lại', '2. Mở lại báo cáo'], '',
      ['HT-TEST01: Chi phí lái xe 2,050,000, Lãi gộp 2,950,000; dòng xe và TỔNG tính lại'])),
    K('t', C('Dòng xe bằng tổng các dòng chuyến (dữ liệu thật)', 'P0', T10, ['1. ' + LOC + ', lọc Biển số 29D-53315', '2. Cộng 2 dòng chuyến'], '',
      ['Cước 400,000 + 80,000 = 480,000; Chi phí lái xe 46,367 + 30,911 = 77,278', 'Lãi gộp dòng xe 480,000 - 77,278 = 402,722 (= 353,633 + 49,089)',
       '% Chênh lệch dòng xe = 6 / 58 x 100 = 10.34% (không phải 12% + 0%)'])),
    K('t', C('Khối tổng hợp khớp dòng TỔNG', 'P0', T10, ['1. ' + LOC, '2. So khối tổng hợp với dòng TỔNG'], '',
      ['Tất cả chuyến = Số chuyến dòng TỔNG = Chuyến xe chở hàng + Chuyến xe khác (40 = 37 + 3)', 'Cước / Chi phí lái xe / Lãi gộp / km ở khối = dòng TỔNG'])),
    K('g:S3-010', C('Dòng TỔNG không theo trang', 'P0', 'Tài khoản TK-SA; Kỳ Năm nay; 10 xe/trang.', ['1. Ghi dòng TỔNG', '2. Cộng các dòng xe ở cả 2 trang', '3. Sang trang 2'], '',
      ['Dòng TỔNG = tổng mọi xe ở mọi trang', 'Chuyển trang không làm đổi dòng TỔNG và khối tổng hợp'])),
    K('s:S3-007', C('Thứ tự xe và thứ tự chuyến', 'P1', T10, ['1. ' + LOC], '',
      ['Xe theo biển số Z -> A: 37C-31738, 37C-28351, 29D-54533, 29D-53315, 29D-52336, 15D-00500',
       'Trong xe 29D-53315: TPE_HTCXCH_03215 (30/10) trước TPE_HTCXCH_03214 (29/10) — ngày hạch toán mới trước; cùng ngày thì mã phiếu lớn trước'])),
    K('g:S3-012', C('Ô số 0 và ô thiếu số liệu', 'P1', T10, ['1. ' + LOC + ', lọc Biển số 29D-53315', '2. Đọc dòng 1.2 TPE_HTCXCH_03214'], '',
      ['Dòng chuyến chạy đúng định mức (8 / 8): Chênh lệch và % để trống', 'Dòng xe / TỔNG số 0 in "0" chữ nhạt', 'KM định mức = 0 thì % để trống, không báo lỗi chia 0'])),
    K('g:S3-013', C('Định dạng số trên bảng', 'P1', T10, ['1. ' + LOC], '',
      ['Số có dấu phẩy ngăn hàng nghìn (24,720,667), tối đa 2 số lẻ (12,836.98%)', 'Số âm có dấu "-" phía trước (xe 15D-00500 Lãi gộp -1,216,041)'])),
    K('t', C('Gom nhóm theo xe chạy thực tế', 'P1', 'Chuyến CX-W ghi biển số 29C-TEST1 nhưng xe chạy thực tế là 29C-TEST2; đã hạch toán.', ['1. Chọn kỳ chứa chuyến', '2. Lọc Biển số xe 29C-TEST2, rồi 29C-TEST1'], '',
      ['Chuyến nằm dưới dòng xe 29C-TEST2 (biển số xe chạy thực tế); cột Xe chạy thực tế ghi 29C-TEST2',
       'Ô Biển số xe lọc theo biển số GHI TRÊN CHUYẾN: lọc 29C-TEST1 mới ra chuyến này (ghi kết quả thực tế vào Ghi chú)'])),
    K('t', C('KM nhập sai làm KM thực chạy rất lớn', 'P2', T10, ['1. ' + LOC + ', đọc khối Quãng đường'], '',
      ['KM thực chạy 358,225, % Chênh lệch 12,836.98% — hiển thị đúng như dữ liệu km trên chuyến, không báo lỗi', 'Ghi chú cho QA: do km bắt đầu / kết thúc nhập sai, không phải lỗi báo cáo'])),
]

# ================================================================== IV. XEM CHI TIẾT DANH SÁCH CHUYẾN XE
_pop = popup_chung(M)
_pop = thay(_pop, [('4. Bấm biểu tượng Xoá lọc', '4. Bấm nút Làm mới'),
                   ('Biểu tượng Xoá lọc chỉ hiện khi có ô lọc đang chọn', 'Ô lọc có nhãn "Biển số / phiếu / chuyến / tuyến / lái xe", "Biển số xe", "Loại chuyến"; nút Tìm kiếm, Làm mới'),
                   ('Ô lọc trong popup và nút Xoá lọc', 'Ô lọc trong popup và nút Làm mới')])
G4 = [
    K('s:S5-001', C('Mở popup từ ô Tất cả chuyến', 'P0', T10, ['1. ' + LOC, '2. Bấm số 40 ở ô Tất cả chuyến'], '',
      ['Popup "Tất cả chuyến xe", dòng phụ "40 chuyến · Cước: 24,720,667 · Lãi gộp: 6,591,336 · Kỳ từ 01/10/2026 đến 31/10/2026"',
       'Cột: STT, Biển số xe, Thời gian, Phiếu hạch toán, Chuyến xe, Tuyến đường, Lái xe, KM định mức, KM thực chạy, Cước, Chi phí lái xe, Lãi gộp',
       'Có ô tìm, ô Biển số xe, ô Loại chuyến, bộ đếm "40 / 40 chuyến"; nút In danh sách, Xuất Excel danh sách, Đóng'])),
    K('g:S5-002', C('Mở popup từ ô Chuyến xe chở hàng / Chuyến xe khác', 'P1', T10, ['1. ' + LOC, '2. Bấm số 3 ở ô Chuyến xe khác', '3. Đóng, bấm số 37 ở ô Chuyến xe chở hàng'], '',
      ['Bước 2: tiêu đề "Chuyến xe khác", 3 dòng (TPHP_HTCXK_00409, 00410, 00411 của xe 29D-54533), ẩn ô Loại chuyến', 'Bước 3: tiêu đề "Chuyến xe chở hàng", 37 dòng'])),
    K('s:S5-003', C('Mở popup từ ô Chuyến lỗ', 'P0', T10, ['1. ' + LOC, '2. Bấm số 14 ở ô Chuyến lỗ'], '',
      ['Popup "Chuyến lỗ (lãi gộp âm)" có 14 dòng, mọi dòng Lãi gộp < 0', 'Dòng phụ: Cước 5,739,400, Lãi gộp -2,564,542'])),
    K('s:S5-004', C('Mở popup từ số chuyến của dòng xe và dòng TỔNG', 'P0', T10, ['1. ' + LOC, '2. Bấm số 2 ở dòng xe 29D-53315', '3. Đóng, bấm số 40 ở dòng TỔNG'], '',
      ['Bước 2: tiêu đề "29D-53315", 2 dòng, ẩn ô Biển số xe; rê chuột vào số: "Xem danh sách: 29D-53315"', 'Bước 3: tiêu đề "Tất cả chuyến xe", 40 dòng; rê chuột: "Xem danh sách: toàn bộ báo cáo"'])),
    K('g:S5-005', C('Popup giữ đúng bộ lọc màn chính', 'P0', T10, ['1. ' + LOC + ', lọc Lái xe Nguyễn Hồng Thắng', '2. Bấm số chuyến dòng TỔNG'], '',
      ['Popup chỉ gồm chuyến của bộ lọc đang hiển thị (có lái xe Nguyễn Hồng Thắng)', 'Số dòng = số chuyến dòng TỔNG'])),
    K('s:S5-010', C('Bấm phiếu hạch toán / chuyến xe trong popup', 'P1', T10, ['1. Mở popup', '2. Bấm mã phiếu hạch toán TPE_HTCXCH_03215', '3. Bấm tên chuyến xe'], '',
      ['Mỗi lần mở chi tiết phiếu hạch toán / chuyến xe tương ứng ở tab mới', 'Popup giữ nguyên'])),
] + KS(['s:S5-011', 't', 's:S5-006', 't', 't', 's:S5-007', 'g:S5-008', 's:S5-009', 't', 's:S5-009', 's:S6-008', 's:S6-008'], _pop)

# ================================================================== V. TÙY CHỈNH CỘT
G5 = KS(['t'] * 8, cot_chung(M))

# ================================================================== VI. XUẤT DANH SÁCH EXCEL
G6 = [
    K('t', C('Mở cửa sổ Xuất Excel', 'P0', T10, ['1. ' + LOC, '2. Bấm Xuất Excel'], '',
      ['Cửa sổ "Xuất Excel" có 2 lựa chọn: "Xuất bảng tổng hợp" (mặc định) và "Danh sách chuyến xe"',
       '"Chọn cột xuất" tích sẵn 15 cột: Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Lái xe, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch, Cước, Chi phí lái xe, Lãi gộp',
       'Icon (i) "Cột STT luôn được xuất."; nút Xuất Excel, Hủy'])),
    K('s:S6-001', C('Xuất bảng tổng hợp đúng bộ lọc, đủ mọi trang và mọi chuyến', 'P0', 'Tài khoản TK-SA, Kỳ Năm nay (13 xe), 10 xe/trang, đang ở trang 1.', ['1. Xuất Excel > Xuất bảng tổng hợp > Xuất Excel', '2. Mở file'], '',
      ['Tải file "bao_cao_chi_tiet_hieu_qua_gop_theo_chuyen_xe.xlsx", mở được bằng Excel',
       'Có logo + tiêu đề công ty, "BÁO CÁO CHI TIẾT HIỆU QUẢ GỘP THEO CHUYẾN XE", dòng điều kiện lọc có kỳ',
       'Dòng TỔNG, đủ 13 xe (cả trang 2) và mọi dòng chuyến; số liệu khớp màn hình'])),
    K('s:S6-002', C('Xuất với dữ liệu mẫu và nhiều ô lọc', 'P0', MAU, ['1. Mở báo cáo ' + KY_D + ', lọc Lái xe LX-A, Biển số 29C-TEST1', '2. Xuất bảng tổng hợp'], '',
      ['File có 1 xe 29C-TEST1, 2 chuyến HT-TEST01, HT-TEST02, số như mục 9', 'Dòng điều kiện ghi đủ Kỳ, Lái xe, Biển số xe'])),
    K('t', C('Xuất một số cột', 'P0', T10, ['1. Bỏ tích Xe chạy thực tế, Tuyến đường', '2. Xuất Excel, mở file'], '', ['File chỉ có STT, Biển số xe / Phiếu hạch toán và 13 cột còn lại, đúng thứ tự'])),
    K('t', C('Không chọn cột nào', 'P1', 'Đang mở cửa sổ Xuất Excel.', ['1. Bỏ tích "Chọn tất cả"', '2. Bấm Xuất Excel'], '',
      ['Báo "Vui lòng chọn ít nhất 1 cột để xuất"', 'Không tải file'])),
    K('t', C('Xuất danh sách chuyến xe', 'P0', T10, ['1. ' + LOC, '2. Xuất Excel > chọn "Danh sách chuyến xe"', '3. Bấm Xuất Excel'], '',
      ['Danh sách cột đổi thành 17 cột: Biển số xe, Thời gian, Phiếu hạch toán, Loại chuyến, Chuyến xe, Tuyến đường, Lái xe, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch, Cước, Chi phí lái xe, Lãi gộp',
       'File "danh_sach_chuyen_xe_hieu_qua_gop_yyyymmdd.xlsx" có đủ 40 dòng (1 dòng / chuyến)'])),
    K('g:S6-003', C('Xuất dùng bộ lọc đang hiển thị', 'P1', T10, ['1. ' + LOC, '2. Đổi ô Biển số xe rồi bấm Xuất Excel ngay khi báo cáo chưa tải xong lần lọc mới'], '',
      ['File theo bộ lọc của báo cáo ĐANG hiển thị (lần tải thành công gần nhất)', 'Không trộn bộ lọc cũ / mới'])),
    K('g:S6-004', C('Xuất theo phạm vi quyền', 'P0', MAU, ['1. TK-CT-A mở báo cáo ' + KY_D, '2. Xuất bảng tổng hợp và danh sách chuyến xe'], '',
      ['Cả 2 file chỉ có HT-TEST01, HT-TEST02 (lái xe Công ty A)', 'Không có HT-TEST03'])),
    K('t', C('Bản tổng hợp bung đủ chuyến dù màn ở cấp Chỉ xe', 'P1', T10, ['1. ' + LOC + ', chọn cấp "Chỉ xe"', '2. Xuất bảng tổng hợp'], '', ['File vẫn có mọi dòng chuyến dưới từng xe'])),
    K('t', C('Định dạng số và tiếng Việt trong file', 'P1', T10, ['1. Xuất bảng tổng hợp', '2. Bấm 1 ô số, cộng cột bằng thanh trạng thái'], '',
      ['Ô số là kiểu SỐ, hiển thị 1,234,567; số âm có dấu "-"', 'Tên tuyến, lái xe tiếng Việt có dấu hiển thị đúng', 'Tiêu đề cột đúng nhãn trên màn'])),
    K('t', C('Bấm Hủy thì không xuất', 'P2', 'Đang mở cửa sổ Xuất Excel.', ['1. Bấm Hủy (hoặc ×)'], '', ['Cửa sổ đóng, không tải file, báo cáo giữ nguyên'])),
]

# ================================================================== VII. IN BÁO CÁO
G7 = [
    K('t', C('Mở cửa sổ In báo cáo', 'P0', T10, ['1. ' + LOC, '2. Bấm In báo cáo'], '',
      ['Cửa sổ "In báo cáo": "In bảng tổng hợp" (mặc định) / "Danh sách chuyến xe", "Chọn cột in" tích sẵn 15 cột, icon (i) "Cột STT và Biển số xe / Phiếu hạch toán luôn được in."', 'Nút In, Hủy'])),
    K('s:S6-005', C('In bảng tổng hợp có chọn cột', 'P0', T10, ['1. In báo cáo > In bảng tổng hợp', '2. Bỏ tích Xe chạy thực tế, Tuyến đường', '3. Bấm In'], '',
      ['Cửa sổ "Xem trước báo cáo chi tiết hiệu quả gộp theo chuyến xe", khổ ngang, tiêu đề công ty của người in',
       'Tên "BÁO CÁO CHI TIẾT HIỆU QUẢ GỘP THEO CHUYẾN XE", dòng kỳ + điều kiện lọc',
       'Bảng TỔNG -> xe -> chuyến, không có 2 cột đã bỏ; STT và Biển số xe / Phiếu hạch toán luôn có; số khớp màn hình', 'Cuối có "Ngày dd Tháng mm Năm yyyy", "Người lập (Ký, họ tên)"'])),
    K('t', C('STT trên bản in', 'P2', T10, ['1. In bảng tổng hợp', '2. So STT bản in với màn hình'], '',
      ['Bản in đánh dòng xe I, II… và dòng chuyến 1, 2… (màn hình đánh 1 và 1.1) — ghi nhận khác biệt vào Ghi chú nếu cần thống nhất'])),
    K('g:S6-006', C('Bỏ hết cột rồi bấm In', 'P1', 'Đang mở cửa sổ In báo cáo.', ['1. Bỏ "Chọn tất cả"', '2. Bấm In'], '', ['Báo "Vui lòng chọn ít nhất 1 cột để in"', 'Không mở xem trước'])),
    K('g:S6-007', C('In danh sách chuyến xe', 'P1', T10, ['1. Chọn "Danh sách chuyến xe", giữ đủ cột, bấm In'], '',
      ['Xem trước "DANH SÁCH CHUYẾN XE — HIỆU QUẢ GỘP", 40 dòng, có dòng "40 chuyến · Cước: 24,720,667 · Chi phí lái xe: 18,129,331 · Lãi gộp: 6,591,336 VND"'])),
    K('t', C('In lấy mọi trang theo bộ lọc', 'P0', 'Kỳ Năm nay, đang ở trang 1.', ['1. In bảng tổng hợp'], '', ['Bản in có đủ 13 xe và mọi chuyến, dòng TỔNG khớp màn hình (hoặc báo vượt mức in 2,000 dòng)'])),
    K('g:S6-009', C('In / Xuất Excel danh sách từ popup khi gõ không dấu', 'P1', T10, ['1. Mở popup Tất cả chuyến', '2. Gõ "thang" (không dấu) vào ô tìm', '3. Bấm In danh sách > In', '4. Bấm Xuất Excel danh sách > Xuất Excel'], '',
      ['Bước 2: popup lọc ra các chuyến của lái xe Nguyễn Hồng Thắng', 'Bước 3, 4: bản in / file có ĐÚNG các dòng đang hiện ở popup (không ra 0 dòng)'])),
    K('g:S6-010', C('In vượt 2,000 dòng', 'P2', 'Bộ lọc cho ra hơn 2,000 dòng in (vd nhiều năm dữ liệu).', ['1. Chọn Danh sách chuyến xe, bấm In'], '',
      ['Cửa sổ xem trước chỉ báo số dòng vượt mức in tối đa 2,000 dòng, gợi ý thu hẹp bộ lọc hoặc dùng Xuất Excel', 'Không có nút In'])),
    K('t', C('In ra máy in và đóng xem trước', 'P2', 'Đang ở cửa sổ xem trước.', ['1. Bấm In', '2. Bấm ×'], '', ['Bước 1: mở hộp thoại in của trình duyệt', 'Bước 2: đóng cửa sổ, báo cáo giữ nguyên'])),
    K('g:S6-011', C('Báo cáo chưa tải xong mà bấm In / Xuất Excel', 'P2', 'Mạng chậm, vừa mở màn.', ['1. Bấm In báo cáo trước khi báo cáo hiện số'], '',
      ['Báo "Báo cáo chưa tải xong, vui lòng thử lại."', 'Không mở cửa sổ chọn'])),
]

# ================================================================== VIII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
G8 = [
    K('s:S8-001', C('TỔNG khớp Báo cáo hiệu quả gộp xe vận tải', 'P0', T10, ['1. ' + LOC + ', ghi dòng TỔNG', '2. Mở ' + MENU_XE + ' cùng kỳ'], '',
      ['Số chuyến 40, Cước 24,720,667, Chi phí lái xe 18,129,331, Lãi gộp 6,591,336 và các cột km ở dòng TỔNG 2 báo cáo bằng nhau'])),
    K('g:S8-002', C('Từng xe khớp với báo cáo xe vận tải', 'P0', T10, ['1. Cùng kỳ tháng 10/2026, so từng dòng xe 2 báo cáo'], '',
      ['Xe 37C-31738: 8 chuyến, 416 / 416 / 0 / 0%, Cước 3,548,699, Chi phí 1,582,080, Lãi gộp 1,966,619 ở cả 2 báo cáo',
       'Báo cáo xe vận tải tách 1 xe theo công ty lái xe: cộng các dòng của cùng biển số rồi so'])),
    K('s:S8-003', C('Bấm biển số ở báo cáo xe vận tải — số khớp dòng xe', 'P1', 'Tài khoản TK-SA, ' + MENU_XE + ' Kỳ Năm nay.', ['1. Bấm biển số 29H-01788', '2. So dòng xe ở tab mới'], '',
      ['12 chuyến, Lãi gộp 3,415,300 ở cả 2 báo cáo'])),
    K('g:S8-004', C('Đối chiếu với Báo cáo chi tiết chi phí vận chuyển theo lái xe', 'P1', MAU, ['1. Mở Vận chuyển > Báo cáo vận chuyển > Báo cáo chi tiết chi phí vận chuyển theo lái xe ' + KY_D], '',
      ['Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường của HT-TEST01..03 bằng Chi phí lái xe trên báo cáo này'])),
    K('g:S8-005', C('Tổng chi phí 2 báo cáo lệch đúng bằng bút toán không gắn lái xe', 'P1', 'Kỳ có phiếu HT-Y (bút toán Xăng xe 50,000 không gắn lái xe).', ['1. So Chi phí lái xe dòng TỔNG với tổng 4 khoản ở báo cáo chi phí theo lái xe cùng kỳ'], '',
      ['Báo cáo này lớn hơn đúng 50,000 (phần không gắn lái xe)'])),
    K('g:S9-002', C('Dữ liệu đổi trong lúc đang mở báo cáo', 'P1', 'Đang mở báo cáo kỳ D.', ['1. Ở tab khác hạch toán thêm 1 phiếu trong kỳ D', '2. Quay lại, bấm Tìm kiếm'], '',
      ['Trước khi bấm: số cũ giữ nguyên', 'Sau khi bấm: có thêm phiếu mới, TỔNG tăng đúng'])),
    K('g:S9-001', C('2 tab với bộ lọc khác nhau', 'P2', 'Tài khoản TK-SA.', ['1. Tab 1 Kỳ tháng 10/2026', '2. Tab 2 Kỳ Năm nay', '3. Quay lại tab 1, In'], '',
      ['Mỗi tab giữ bộ lọc / số riêng; bản in tab 1 theo kỳ tháng 10/2026'])),
    K('g:S9-003', C('Đóng popup trong lúc đang tải', 'P2', 'Kỳ Năm nay (1,802 chuyến).', ['1. Bấm số chuyến ở dòng TỔNG', '2. Bấm Đóng ngay khi dòng phụ còn "Đang tải…"', '3. Mở popup 1 xe khác'], '',
      ['Không lỗi; popup mới chỉ hiện đúng dữ liệu của xe vừa bấm'])),
    K('s:S10-001', C('Luồng đầy đủ: lập chuyến đến đối chiếu 2 báo cáo', 'P0', 'Các danh mục ở mục 9; tài khoản TK-KT-A, TK-TCT.',
      ['1. Lập dữ liệu mẫu HT-TEST01..03 (mục 9)', '2. Mở báo cáo ' + KY_D + ', kiểm 3 dòng chuyến, 2 dòng xe, dòng TỔNG, khối tổng hợp',
       '3. Mở báo cáo xe vận tải cùng kỳ, bấm 29C-TEST1', '4. Xuất Excel, In bảng tổng hợp'], '',
      ['Mọi số khớp kết quả mong đợi ở mục 9', 'File Excel / bản in cùng số'])),
    K('g:S10-002', C('Vòng đời phiếu: Đang tạo -> Đã hạch toán -> bỏ hạch toán', 'P1', MAU,
      ['1. HT-TEST04 đang tạo: mở báo cáo', '2. Hạch toán HT-TEST04: mở lại', '3. Bỏ hạch toán / huỷ HT-TEST04: mở lại'], '',
      ['Bước 1: không có 29C-TEST3', 'Bước 2: có 29C-TEST3, Cước 2,000,000', 'Bước 3: 29C-TEST3 biến mất, TỔNG về như bước 1'])),
]

# ================================================================== IX. PHÂN QUYỀN
G9 = [
    K('s:R01,R05', C('Mức Tổng công ty xem mọi công ty', 'P0', MAU + ' TK-TCT có quyền ' + Q + ' mức Tổng công ty; TK-SA là quản trị.', ['1. Đăng nhập TK-TCT', '2. ' + MENU, '3. Chọn ' + KY_D, '4. Làm lại với TK-SA'], '',
      ['Thấy cả 29C-TEST1 (HT-TEST01, 02) và 29C-TEST2 (HT-TEST03)', 'Ô Công ty mở, chọn được mọi công ty đang hoạt động, để trống = tất cả', 'TK-SA thấy giống TK-TCT'])),
    K('g:R02', C('Mức Tổng công ty chọn Công ty B', 'P0', 'Như case trên.', ['1. TK-TCT mở báo cáo ' + KY_D, '2. Ô Công ty chọn Công ty B'], '',
      ['Chỉ còn 29C-TEST2 / HT-TEST03', 'Ô Lái xe xoá giá trị cũ, danh sách chỉ còn nhân viên Công ty B'])),
    K('g:R03', C('Mức Công ty chỉ thấy lái xe công ty mình', 'P0', MAU + ' TK-CT-A thuộc Công ty A, quyền ' + Q + ' mức Công ty.', ['1. Đăng nhập TK-CT-A', '2. Mở báo cáo ' + KY_D], '',
      ['Thấy HT-TEST01, HT-TEST02; KHÔNG thấy HT-TEST03', 'Ô Công ty hiện Công ty A, bị khoá, không có nút xoá', 'TỔNG: 2 chuyến, 1 xe, Cước 5,900,000, Lãi gộp 2,662,500'])),
    K('g:R04', C('Không quyền chỉ thấy bút toán mình lập', 'P0', MAU + ' TK-KT-A không có quyền, đã lập HT-TEST01, 02.', ['1. Đăng nhập TK-KT-A, mở báo cáo ' + KY_D, '2. Đăng nhập TK-KT-B, làm lại'], '',
      ['TK-KT-A: thấy HT-TEST01, HT-TEST02, không thấy HT-TEST03; ô Công ty khoá', 'TK-KT-B: chỉ thấy HT-TEST03'])),
    K('t', C('Có 2 vai trò khác mức thì áp mức cao hơn', 'P1', 'Tài khoản có vai trò mức Công ty và vai trò khác mức Tổng công ty.', ['1. Mở báo cáo'], '',
      ['Thấy mọi công ty, ô Công ty mở (theo mức Tổng công ty)'])),
] + KS(['t', 't', 's:R06', 's:S9-004', 't', 's:R07'], pq_chung(M))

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

SEC = {'TC-ROLE': 'R', 'I.': 'S1', 'II.': 'S2', 'III.': 'S3', 'IV.': 'S4', 'V.': 'S5', 'VI.': 'S6',
       'VII.': 'S7', 'VIII.': 'S8', 'IX.': 'S9', 'X.': 'S10'}


def thong_ke():
    """Đếm giữ / sửa / thêm (theo case mới) và bỏ (case cũ không được case mới nào nhắc tới)."""
    src = open(os.path.join(HERE, 'gen_testcase_v1.py'), encoding='utf-8').read()
    cu, sec = [], None
    for mm in re.finditer(r'^(# =+ (\S+)|\s*([TR])\(\s*"([^"]*)",\s*"[^"]+",\s*"P\d")', src, re.M):
        if mm.group(2):
            sec = SEC.get(mm.group(2))
        else:
            cu.append('R' + mm.group(4) if sec == 'R' else '%s-%s' % (sec, mm.group(4)))
    dung = set()
    for t in TAG:
        if ':' in t:
            dung.update(t.split(':', 1)[1].split(','))
    sai = dung - set(cu)
    assert not sai, sai
    n = {k: sum(1 for t in TAG if t.startswith(k)) for k in ('g', 's', 't')}
    bo = [c for c in cu if c not in dung]
    return 'TC cũ %d · mới %d: giữ %d, sửa %d, thêm %d; bỏ %d case cũ: %s' % (len(cu), len(TAG), n['g'], n['s'], n['t'], len(bo), ', '.join(bo))


if __name__ == '__main__':
    assert len(TAG) == sum(len(c) for _, c in GROUPS), (len(TAG), sum(len(c) for _, c in GROUPS))
    print(dem(GROUPS))
    print(thong_ke())
    build_chuan(OUT, 'Trang tính1', '%s - Cập nhật ngày %s' % (TEN, NGAY), MODULE, DESCRIPTION_BLOCK, sections(GROUPS), loai='bao_cao')
