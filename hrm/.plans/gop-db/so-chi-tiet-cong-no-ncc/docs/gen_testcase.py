# -*- coding: utf-8 -*-
"""Testcase "Sổ chi tiết công nợ phải trả nhà cung cấp" — KHUÔN CHUẨN tab "13. DM quốc gia" (skill testcase-documenter,
tc_chuan.build_chuan, loại bao_cao). Mẫu khuôn: cong-no-khach-hang/docs/so-chi-tiet/gen_testcase.py.
Case chung (phân trang, lưu bộ lọc) lấy từ _tc_bc_chung.py (bản sao trong thư mục này).
Có TC cũ (khuôn cũ, 111 case, 06/11/2026): bản chép ở gen_testcase_v1.py (không chạy). Bản này giữ case nghiệp vụ
của bộ dữ liệu mẫu NCC-T01, bỏ phần đối chiếu hệ thống cũ, rà lại theo code worktree develop (08/12/2026),
thêm case chung + case số liệu môi trường thử (capture.js). Mỗi case gắn nhãn G (giữ) / S (sửa) / T (thêm).
Chạy: python3 gen_testcase.py  (rồi chạy check_tc.py — phải 0 lỗi)
"""
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOPDB, '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402
from _tc_bc_chung import C, sections, dem, pt_chung, luu_chung  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'Sổ chi tiết công nợ phải trả nhà cung cấp'
MODULE = 'Sổ chi tiết công nợ phải trả NCC'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)

NHAN = Counter()


def K(tag, case):
    """Gắn nhãn so với TC cũ: G giữ, S sửa, T thêm."""
    assert tag in ('G', 'S', 'T')
    NHAN[tag] += 1
    return case


def L_(*lines):
    return '\n'.join(lines)


MENU = 'Vào phân hệ Tài chính > menu Kế toán công nợ > nhóm Nhà cung cấp > bấm "Sổ chi tiết công nợ phải trả nhà cung cấp"'
LN = 'Chọn tài khoản, nhà cung cấp và thời gian để xem sổ chi tiết.'
QN = 'Xem sổ chi tiết công nợ phải trả nhà cung cấp'
MSG = 'Vui lòng chọn tài khoản, nhà cung cấp và thời gian'
KND = 'Không có dữ liệu phù hợp bộ lọc.'
KQ = 'Bạn không có quyền thực hiện thao tác này'
URL = '<địa chỉ hệ thống>/finance/supplier-debt-details'
MENU_PC = 'Tài chính > Quản lý tiền > Thanh toán tiền mặt > Phiếu chi'
MENU_UNC = 'Tài chính > Quản lý tiền > Thanh toán tiền mặt > Phiếu ủy nhiệm chi'
MENU_PKT = 'Tài chính > Sổ tổng hợp > Phiếu kế toán'
MENU_NH = 'Tài chính > Hàng hoá - Dịch vụ - Vận chuyển > Nhập hàng > Phiếu nhập hàng'
MENU_DV = 'Tài chính > Hàng hoá - Dịch vụ - Vận chuyển > Mua dịch vụ > Hạch toán mua dịch vụ'
MENU_KB = 'Tài chính > Khai báo đầu kỳ > Khai báo đầu kỳ công nợ nhà cung cấp'

# ---- bộ mẫu (dựng trên môi trường test)
F0 = 'Tài khoản 331, Nhà cung cấp NCC-T01, Thời gian 01/11/2026 - 30/11/2026, Loại tiền VNĐ'
LOC = 'Chọn ' + F0
KQ_KT = ['Số dư đầu kỳ: cột Phát sinh có 38,000,000; cột Phát sinh nợ trống',
         'Tổng phát sinh: Phát sinh nợ 41,500,000; Phát sinh có 30,800,000',
         'Số dư cuối kỳ: cột Phát sinh có 27,300,000; cột Phát sinh nợ trống']
NEN = 'TK-KT, bộ lọc F0; đã ghi số nền (số bút toán và 3 dòng tổng) ở case "Ghi số nền trước khi lập chứng từ".'

# ---- số liệu môi trường thử (dev, đọc 08/12/2026)
DV = 'Chọn Tài khoản 331, Nhà cung cấp 15TPHPDO-149, Thời gian 01/01/2026 - 30/11/2026'
BL = ('TK-TCT; đã chọn Tài khoản 331, Nhà cung cấp 15TPHPDO-149 - CÔNG TY TNHH VẬN TẢI DUYÊN HẢI, Thời gian từ 01/01/2026 '
      'đến 30/11/2026, Loại tiền VNĐ (môi trường thử: 31 bút toán, 4 trang).')
FX = 'TK-TCT; nhà cung cấp GYSCN - GYS TRADING SHANGHAI CO., LTD có bút toán USD trên Tài khoản 331 năm 2026.'

M = {
    'dv': 'bút toán',
    'loc': DV,
    'nhieu_trang': BL,
    'doi_loc': 'Gõ "THCPNK" vào ô tìm nhanh, nhấn Enter',
    'loi_nhac': LN,
    'man_khac': MENU_PC,
}
PT = pt_chung(M)
LUU = luu_chung(M)

DU_LIEU = L_(
    'Dữ liệu mẫu (lập trên môi trường test; hệ thống tự sinh mã chứng từ thì ghi mã thật vào cột Ghi chú của case đầu tiên dùng nó):',
    '-  Công ty A (phòng Mua hàng, phòng Xuất nhập khẩu), Công ty B. Ngày tính công nợ đầu kỳ trong cấu hình là một ngày TRƯỚC 01/11/2026.',
    '-  Nhà cung cấp: NCC-T01 Công ty TNHH Thiết bị Minh An; NCC-T02 Công ty CP Vật tư Hoàng Long; NCC-T03 Global Parts Co., Ltd.',
    '-  Hợp đồng: NV-MH1 (Công ty A, Mua hàng) lập HDM-T01, HDV-T01 (mua dịch vụ); NV-MH2 (Công ty A, Xuất nhập khẩu) lập HDM-T02, HDM-NK1; NV-B1 (Công ty B) lập HDM-B1; HDM-B2 của Công ty B do TK-CT lập.',
    '-  Tài khoản 331 có tài khoản con trực tiếp 3311. USD tỷ giá 25,350; EURO tỷ giá 27,850.',
    '-  Tài khoản đăng nhập (quyền "' + QN + '"): TK-TCT mức Tổng công ty (Công ty A); TK-KT mức Công ty (Công ty A, không lập hợp đồng nào); TK-CT mức Công ty (Công ty A, người lập HDM-B2); TK-CTB mức Công ty (Công ty B); TK-2Q có 2 vai trò mức Công ty và Tổng công ty; TK-Z không có quyền.',
    '-  Trước kỳ (NCC-T01, TK 331, VNĐ): KB1 khai báo đầu kỳ HDM-T01 Dư có 50,000,000; PKT-T0 phiếu kế toán 20/10/2026 Nợ 331 / Có 1121 12,000,000 (HDM-T01); PKT-B0 phiếu kế toán Công ty B 25/10/2026 Nợ 331 3,000,000 (HDM-B1).',
    '-  Trong kỳ 01/11 - 30/11/2026: D1 phiếu nhập hàng PNH-T02 (HDM-T02) 03/11 Có 3311 22,000,000 đối ứng 1541, 1331, ghi chú "Nhập hàng đợt 1"; D2 hạch toán mua dịch vụ HTDV-T01 (HDV-T01) 05/11 Có 331 8,800,000; D3 phiếu chi PC-T01 (HDM-T01) duyệt chi 10/11 Nợ 15,000,000 đối ứng 1111; D4 ủy nhiệm chi UNC-T01 (HDM-T02) 12/11 Nợ 25,000,000 đối ứng 1121, ghi chú "Thanh toán đợt 1 HDM-T02"; B1 phiếu chi PC-B1 Công ty B (HDM-B1) 14/11 Nợ 6,000,000; B2 phiếu kế toán PKT-B2 Công ty B (HDM-B2) 16/11 Nợ 4,000,000; D5 phiếu kế toán PKT-T1 (HDM-T02) 30/11 Nợ 331 / Có 711 1,500,000; F0 phiếu kế toán PKT-F0 07/11 Có 331 1,000 USD (25,350,000).',
    '-  Không lên sổ: N1 PKT-N1 Đang tạo Nợ 3,000,000 (15/11); N2 PC-N2 7,000,000 chờ thủ quỹ duyệt; N3 PKT-N3 01/12/2026 Nợ 2,000,000; N5 PC-N5 9,000,000 của NCC-T02 (11/11).',
    '-  Ngoại tệ NCC-T03: KB2 khai báo đầu kỳ HDM-NK1 Dư có 10,000 USD (253,500,000); PKT-F1 06/11 Có 2,000 USD (50,700,000); PKT-F2 09/11 Có 1,000 EURO (27,850,000); UNC-F1 13/11 Nợ 5,000 USD tỷ giá 25,450 (127,250,000).',
    '-  Kết quả bộ lọc F0 = ' + F0 + ': TK-KT 5 bút toán, đầu kỳ Có 38,000,000, phát sinh Nợ 41,500,000 / Có 30,800,000, cuối kỳ Có 27,300,000; TK-CT 6 bút toán, cuối kỳ Có 23,300,000; TK-TCT 7 bút toán, đầu kỳ Có 35,000,000, Nợ 51,500,000, cuối kỳ Có 14,300,000; TK-CTB 2 bút toán, đầu kỳ Nợ 3,000,000, cuối kỳ Nợ 13,000,000.',
    '-  Số liệu môi trường thử (dev, 08/12/2026): 15TPHPDO-149, TK 331, 01/01 - 30/11/2026, VNĐ: 31 bút toán; đầu kỳ Có 4,496,040; phát sinh Nợ 37,988,028 / Có 37,988,028; cuối kỳ Có 4,496,040. GYSCN Ngoại tệ: 15 bút toán USD.',
)

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: từng bút toán công nợ của MỘT nhà cung cấp trên một tài khoản theo dõi công nợ (331…) trong kỳ, kèm Số dư đầu kỳ, Tổng phát sinh, Số dư cuối kỳ; xem theo VNĐ hoặc Ngoại tệ.',
        'Chức năng: Xem sổ, Tìm kiếm / lọc, In, Xuất Excel. Đường vào duy nhất: ' + MENU + '.',
        DU_LIEU,
    )),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Bút toán LÊN sổ khi đủ điều kiện:',
        '-  Đã ghi sổ: phiếu chi / ủy nhiệm chi đã duyệt chi; phiếu kế toán đã duyệt; phiếu nhập hàng, hạch toán mua dịch vụ đã hạch toán; khai báo đầu kỳ ghi sổ khi Lưu.',
        '-  Thuộc tài khoản đã chọn hoặc tài khoản con TRỰC TIẾP (chọn 331 có cả 3311).',
        '-  Đối tượng là nhà cung cấp đã chọn (ở vế nhà cung cấp hoặc vế khách hàng của bút toán).',
        '-  Ngày hạch toán trong khoảng Thời gian; bút toán trước Từ ngày dồn vào Số dư đầu kỳ.',
        '-  Loại tiền VNĐ: chỉ bút toán VNĐ; Ngoại tệ: mọi bút toán khác VNĐ.',
        'Cột mẫu VNĐ (11): STT | Đơn hàng/Hợp đồng | Ngày hạch toán | Số chứng từ | Nhân viên | Phòng ban | Ghi chú | Phát sinh nợ | Phát sinh có | Tài khoản đối ứng (Tài khoản, Tên tài khoản).',
        'Mẫu Ngoại tệ (15): thay 2 cột phát sinh bằng Loại tiền | Số phát sinh ngoại tệ (Nợ, Có) | Tỷ giá | Số phát sinh VNĐ (Nợ, Có).',
    )),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Chứng từ chưa ghi sổ (phiếu kế toán Đang tạo, phiếu chi chưa duyệt chi).',
        '-  Ngày hạch toán sau Đến ngày: không lên, không vào đầu kỳ.',
        '-  Nhà cung cấp khác, tài khoản khác, tài khoản cấp cháu, khác loại tiền đang chọn.',
        '-  Ngoài phạm vi quyền (áp cả Số dư đầu kỳ).',
        '-  Thiếu 1 trong 3 ô bắt buộc (Tài khoản, Nhà cung cấp, Thời gian): không tải gì.',
    )),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô Thời gian (1 ô chọn khoảng ngày, bắt buộc) lọc theo NGÀY HẠCH TOÁN ghi trên sổ, tính trọn 2 đầu mút.',
        'Phiếu chi / ủy nhiệm chi: ngày hạch toán = ngày duyệt chi. Khai báo đầu kỳ: ngày tính công nợ đầu kỳ trong cấu hình.',
        'Mặc định trống; F5 / Làm mới / chuyển sang màn khác đều về trống.',
    )),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Không phân cấp: 3 dòng tổng ở ĐẦU bảng (nền xám, chữ đậm) rồi danh sách bút toán phẳng; 1 chứng từ có thể ra nhiều dòng.',
        'Xếp theo ngày hạch toán tăng dần, cùng ngày thì bút toán ghi trước đứng trước; phân trang 10 / 20 / 50 / 100.',
        'Không sắp xếp theo cột, không có cấu hình cột, không có nút Thêm / Sửa / Xóa.',
    )),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Số dư đầu kỳ = Tổng Nợ - Tổng Có (VNĐ) trước Từ ngày, cùng MỌI ô lọc khác (kể cả ô tìm nhanh).',
        '-  Tổng phát sinh = Tổng Nợ và Tổng Có trong kỳ (không bù trừ), tính trên mọi trang.',
        '-  Số dư cuối kỳ = Số dư đầu kỳ + Tổng phát sinh nợ - Tổng phát sinh có.',
        '-  Mẫu Ngoại tệ: 3 dòng tổng cho TỪNG loại tiền, có cả nguyên tệ và VNĐ quy đổi.',
        '-  Tài khoản đối ứng nhiều tài khoản thì liệt kê cách nhau dấu phẩy, không lặp.',
    )),
    ('7. Phân quyền cấp', L_(
        'Quyền "' + QN + '" — mức: Tổng công ty / Công ty.',
        '-  Tổng công ty: mọi công ty; có ô Công ty.',
        '-  Công ty: bút toán của công ty đang làm việc + bút toán thuộc hợp đồng do mình tạo; không có ô Công ty.',
        '-  Nhiều vai trò khác mức: lấy mức rộng hơn.',
        '-  Không có quyền: ẩn mục menu; mở bằng đường dẫn thì báo "' + KQ + '", không có số liệu, không In / Xuất Excel được.',
    )),
    ('8. Cách tính các ô thống kê', L_(
        'Phát sinh nợ / có của dòng = số VNĐ của bút toán theo chiều ghi sổ; mẫu Ngoại tệ có thêm số nguyên tệ và tỷ giá.',
        'Số dư dương ghi cột nợ, âm ghi giá trị tuyệt đối ở cột có, bằng 0 để trống.',
        'Chân bảng "Hiển thị a–b / N bút toán": N = số bút toán trong kỳ theo bộ lọc.',
        'Ví dụ TK-KT, F0: đầu kỳ 12,000,000 - 50,000,000 = Có 38,000,000; Nợ 15,000,000 + 25,000,000 + 1,500,000 = 41,500,000; Có 22,000,000 + 8,800,000 = 30,800,000; cuối kỳ Có 27,300,000.',
    )),
    ('9. Ghi chú đọc bảng', L_(
        '-  Số dạng 1,234,567.89 (tối đa 2 số lẻ); ô rỗng để trống.',
        '-  Đủ 3 ô bắt buộc thì đổi ô chọn nào cũng tự tải lại; ô gõ tay (tìm nhanh, Đơn hàng/Hợp đồng, Số chứng từ, Số tiền từ / đến) phải nhấn Enter hoặc bấm Tìm kiếm.',
        '-  Đơn hàng/Hợp đồng khớp CHÍNH XÁC cả mã; Số chứng từ và ô tìm nhanh khớp một phần.',
        '-  Số tiền từ / đến so với số VNĐ của TỪNG bút toán; để trống hoặc 0 là không lọc.',
        '-  Nhân viên = người lập hợp đồng của bút toán; Phòng ban = phòng ban người đó. Ghi chú chỉ có ở phiếu nhập hàng, phiếu xuất hàng, phiếu thu, ủy nhiệm chi, phiếu báo có.',
        '-  Chạy các case lập chứng từ theo đúng thứ tự trong nhóm; mã chứng từ mới ghi vào Ghi chú để trừ lại ở case sau.',
    )),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    K('S', C('Mở màn từ menu: bố cục màn', 'P0', 'Tài khoản TK-KT (quyền mức Công ty) đã đăng nhập.', ['1. ' + MENU, '2. Quan sát khung lọc và hàng nút trên bảng'], '',
             ['Nhóm Nhà cung cấp có 2 mục: "Sổ chi tiết công nợ phải trả nhà cung cấp", "Bảng cân đối phát sinh công nợ nhà cung cấp"',
              'Tiêu đề trang và tiêu đề bảng "%s", cạnh tiêu đề trang có icon (i)' % TEN,
              'Ô tìm nhanh gợi ý "Tìm theo số chứng từ hoặc số hợp đồng"; nút Tìm kiếm, Làm mới, Cài đặt bộ lọc, Ẩn tìm kiếm nâng cao',
              'Các ô: Tài khoản *, Nhà cung cấp *, Thời gian *, Tài khoản đối ứng, Đơn hàng/Hợp đồng, Số chứng từ, Nhân viên, Loại tiền (mặc định VNĐ), Số tiền từ, Số tiền đến; KHÔNG có ô Công ty',
              'Trên bảng: nút In, Xuất Excel; không có nút Thêm / Sửa / Xóa'])),
    K('G', C('Màn chưa tải dữ liệu khi chưa đủ ô bắt buộc', 'P0', 'TK-KT, bộ lọc trống.', ['1. ' + MENU, '2. Quan sát bảng, chưa bấm gì'], '',
             ['Bảng hiện "' + LN + '"', 'Không có dòng tổng, không có thanh phân trang', 'Chưa có chữ đỏ dưới ô nào'])),
    K('S', C('Kiểm tra đủ các cột mẫu VNĐ', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + MENU, '2. ' + LOC, '3. Đọc 2 tầng tiêu đề bảng'], F0,
             ['STT | Đơn hàng/Hợp đồng | Ngày hạch toán | Số chứng từ | Nhân viên | Phòng ban | Ghi chú | Phát sinh nợ | Phát sinh có | Tài khoản đối ứng (Tài khoản, Tên tài khoản)',
              'Tiêu đề "Tài khoản đối ứng" gộp 2 cột con; các cột khác gộp dọc 2 tầng'])),
    K('S', C('Kiểm tra cột mẫu Ngoại tệ', 'P0', 'TK-TCT; NCC-T03 có bút toán USD, EURO.', ['1. ' + MENU, '2. Chọn Tài khoản 331, Nhà cung cấp NCC-T03, Thời gian 01/11/2026 - 30/11/2026, Loại tiền Ngoại tệ', '3. Đổi lại Loại tiền VNĐ'], 'Loại tiền: Ngoại tệ',
             ['7 cột đầu như mẫu VNĐ, sau đó: Loại tiền | Số phát sinh ngoại tệ (Nợ, Có) | Tỷ giá | Số phát sinh VNĐ (Nợ, Có) | Tài khoản đối ứng (Tài khoản, Tên tài khoản)',
              'Bước 3: bảng tự trở về 11 cột mẫu VNĐ'])),
    K('S', C('Đọc sổ sau khi chọn đủ bộ lọc', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + MENU, '2. ' + LOC], F0,
             ['3 dòng tổng ở đầu bảng, nền xám, chữ đậm, nhãn căn phải: "Số dư đầu kỳ", "Tổng phát sinh", "Số dư cuối kỳ"'] + KQ_KT +
             ['Dưới dòng tổng: 5 bút toán D1 (03/11), D2 (05/11), D3 (10/11), D4 (12/11), D5 (30/11)', 'Chân bảng "Hiển thị 1–5 / 5 bút toán"'])),
    K('S', C('Dòng bút toán: đọc đúng từng cột', 'P0', 'TK-KT, bộ lọc F0.', ['1. ' + LOC, '2. Đọc dòng D4 (ủy nhiệm chi UNC-T01) và dòng D3 (phiếu chi PC-T01)'], F0,
             ['D4: HDM-T02 | 12/11/2026 | mã UNC-T01 | NV-MH2 | Xuất nhập khẩu | "Thanh toán đợt 1 HDM-T02" | Phát sinh nợ 25,000,000 | Phát sinh có trống | 1121 kèm tên tài khoản',
              'D3: HDM-T01 | 10/11/2026 | mã PC-T01 | NV-MH1 | Mua hàng | Ghi chú trống | Nợ 15,000,000 | 1111',
              'Ngày dạng dd/mm/yyyy, số căn phải'])),
    K('T', C('Bảng có số liệu trên môi trường thử', 'P0', BL, ['1. Quan sát 3 dòng tổng và dòng 1'], '',
             ['Số dư đầu kỳ: cột có 4,496,040; Tổng phát sinh: 37,988,028 / 37,988,028; Số dư cuối kỳ: cột có 4,496,040',
              'Dòng 1: DHC 1225 HP | 14/01/2026 | THCPNK-00328 | Vũ Thị Nhài | PHÒNG XUẤT NHẬP KHẨU | | | 736,560 | 1541, 1331 | Chi phí sản xuất, kinh doanh dở dang ngắn hạn, Thuế GTGT được khấu trừ của hàng hóa, dịch vụ',
              'Chân bảng "Hiển thị 1–10 / 31 bút toán"'])),
    K('S', C('Ô trống để trống, không in dấu gạch', 'P1', 'TK-KT, bộ lọc F0.', ['1. ' + LOC, '2. Quan sát ô Phát sinh có của D3, ô Phát sinh nợ của dòng Số dư đầu kỳ, ô Ghi chú của D3'], F0,
             ['Các ô đó TRỐNG, không in "-" hay "0"'])),
    K('G', C('Định dạng số theo chuẩn quốc tế', 'P1', 'TK-TCT; NCC-T03 có UNC-F1 5,000 USD tỷ giá 25,450.', ['1. Lọc NCC-T03, Tài khoản 331, Thời gian 01/11/2026 - 30/11/2026, Loại tiền Ngoại tệ', '2. Đọc dòng UNC-F1'], 'Loại tiền: Ngoại tệ',
             ['Số phát sinh ngoại tệ Nợ "5,000"; Tỷ giá "25,450"; Số phát sinh VNĐ Nợ "127,250,000"', 'Phẩy ngăn nghìn, chấm thập phân, không có ".00" thừa'])),
    K('S', C('Bộ lọc không khớp bút toán nào', 'P1', 'TK-KT; NCC-T02 chỉ có PC-N5 ngày 11/11/2026.', ['1. Chọn Tài khoản 331, Nhà cung cấp NCC-T02, Thời gian 01/10/2026 - 31/10/2026'], 'Thời gian: 01/10/2026 - 31/10/2026',
             ['3 dòng tổng vẫn hiện, các ô số đều trống', 'Dưới dòng tổng: "' + KND + '"', 'Không có chân bảng và thanh phân trang'])),
    K('T', C('Kỳ không có phát sinh nhưng có số dư', 'P1', 'TK-TCT; 15TPHPDO-149 không có bút toán trong tháng 11/2026.', ['1. Chọn Tài khoản 331, Nhà cung cấp 15TPHPDO-149, Thời gian 01/11/2026 - 30/11/2026'], '',
             ['Số dư đầu kỳ = Số dư cuối kỳ = cột có 4,496,040', 'Tổng phát sinh để trống', 'Dưới dòng tổng hiện "' + KND + '"'])),
] + PT + [
    K('S', C('Chuyển trang: STT liên tục, dòng tổng giữ nguyên', 'P0', BL, ['1. Ghi 3 dòng tổng ở trang 1', '2. Bấm trang 2', '3. Bấm về trang cuối'], '',
             ['Trang 2: STT 11–20, chân bảng "Hiển thị 11–20 / 31 bút toán"', 'Trang cuối: 1 bút toán STT 31 (JONNESWAY 0726 HP | 08/10/2026 | TPE.PC1026.00021 | Phát sinh nợ 1,766,556)',
              '3 dòng tổng ở mọi trang giống hệt trang 1'])),
    K('S', C('Thứ tự bút toán cùng ngày', 'P1', 'TK-KT; lập thêm 2 phiếu kế toán Nợ 331 NCC-T01 ngày 12/11/2026: PKT-S1 500,000 lập trước, PKT-S2 700,000 lập sau (Lưu và duyệt); ghi mã vào Ghi chú.', ['1. ' + LOC, '2. Quan sát các dòng ngày 12/11/2026'], F0,
             ['Ngày 12/11 có D4 rồi PKT-S1 rồi PKT-S2 (bút toán ghi sổ trước đứng trước)', 'Các dòng của cùng một chứng từ đứng liền nhau (vd TPE.PKT0926.00067 ra 2 dòng trên môi trường thử)'])),
    K('G', C('Nội dung icon (i) cạnh tiêu đề trang', 'P2', 'Đang mở màn.', ['1. Rê chuột vào icon (i) cạnh tiêu đề trang'], '',
             ['Hiện: "Sổ chi tiết từng bút toán công nợ của một nhà cung cấp trên một tài khoản theo dõi công nợ: số dư đầu kỳ, phát sinh Nợ / Có trong kỳ, số dư cuối kỳ. Quyền xem theo tổng công ty hoặc công ty (công ty: sổ của công ty mình và các hợp đồng do mình tạo)."'])),
    K('G', C('Bảng rộng cuộn ngang, tiêu đề dính khi cuộn dọc', 'P2', FX, ['1. Lọc GYSCN, Tài khoản 331, Thời gian 01/01/2026 - 30/11/2026, Loại tiền Ngoại tệ, Số dòng/trang 50', '2. Cuộn bảng xuống cuối', '3. Cuộn ngang sang cột Tài khoản đối ứng'], '',
             ['Tiêu đề 2 tầng luôn hiện trên cùng khung bảng khi cuộn dọc', 'Cuộn ngang trong khung bảng, trang không vỡ bố cục; cột Ghi chú, Tên tài khoản tự xuống dòng'])),
    K('T', C('Đang tải dữ liệu', 'P2', 'Nhà cung cấp nhiều bút toán.', ['1. Chọn đủ 3 ô bắt buộc', '2. Quan sát bảng ngay khi chọn xong'], '',
             ['Bảng hiện biểu tượng xoay và "Đang tải dữ liệu..."', 'Tải xong thì thay bằng số liệu'])),
    K('T', C('Hiệu năng tải số liệu', 'P1', BL, ['1. Bấm Làm mới', '2. Chọn lại đủ 3 ô bắt buộc, bấm giờ đến khi bảng hiện số liệu'], '',
             ['Môi trường thử: khoảng 1.6 giây; không quá 3 giây', 'Chuyển trang nhanh hơn lần đầu (không tính lại 3 dòng tổng)'])),
]

# ================================================================== II. TÌM KIẾM & LỌC
TK = [
    K('S', C('Bấm Tìm kiếm khi chưa chọn ô bắt buộc nào', 'P0', 'TK-KT, bộ lọc trống.', ['1. ' + MENU, '2. Bấm Tìm kiếm'], '',
             ['Chữ đỏ dưới 3 ô: "Vui lòng chọn tài khoản", "Vui lòng chọn nhà cung cấp", "Vui lòng chọn thời gian"', 'Bảng vẫn "' + LN + '"'])),
    K('G', C('Thiếu riêng Nhà cung cấp', 'P0', 'TK-KT.', ['1. Chọn Tài khoản 331, Thời gian 01/11/2026 - 30/11/2026, để trống Nhà cung cấp', '2. Bấm Tìm kiếm'], 'Nhà cung cấp: (trống)',
             ['Chỉ ô Nhà cung cấp báo đỏ "Vui lòng chọn nhà cung cấp"', 'Không tải dữ liệu; Tài khoản và Thời gian giữ giá trị đã chọn'])),
    K('G', C('Thiếu riêng Tài khoản', 'P1', 'TK-KT.', ['1. Chọn Nhà cung cấp NCC-T01, Thời gian 01/11/2026 - 30/11/2026', '2. Bấm Tìm kiếm'], 'Tài khoản: (trống)',
             ['Ô Tài khoản báo đỏ "Vui lòng chọn tài khoản"; không tải dữ liệu'])),
    K('G', C('Thiếu riêng Thời gian', 'P1', 'TK-KT.', ['1. Chọn Tài khoản 331, Nhà cung cấp NCC-T01', '2. Bấm Tìm kiếm'], 'Thời gian: (trống)',
             ['Ô Thời gian báo đỏ "Vui lòng chọn thời gian"; không tải dữ liệu'])),
    K('G', C('Chữ đỏ tự tắt khi chọn đủ', 'P1', 'Đang hiện chữ đỏ ở 3 ô bắt buộc.', ['1. Chọn lần lượt Tài khoản 331, Nhà cung cấp NCC-T01, Thời gian 01/11/2026 - 30/11/2026'], F0,
             ['Chọn xong ô nào thì chữ đỏ ô đó tắt ngay', 'Đủ 3 ô thì bảng tự tải sổ, không cần bấm Tìm kiếm; số liệu như case "Đọc sổ sau khi chọn đủ bộ lọc"'])),
    K('T', C('Thiếu ô bắt buộc khi khung lọc đang thu gọn', 'P2', 'Khung lọc đã bấm "Ẩn tìm kiếm nâng cao", chưa chọn Tài khoản.', ['1. Bấm In'], '',
             ['Thông báo "' + MSG + '"', 'Khung lọc tự mở ra, ô thiếu có viền đỏ và chữ đỏ'])),
    K('S', C('Ô Tài khoản chỉ liệt kê tài khoản theo dõi công nợ', 'P1', 'TK-KT.', ['1. Mở ô Tài khoản', '2. Gõ "331"', '3. Gõ "1111"'], 'Tài khoản: 331, 1111',
             ['Danh sách dạng "Số tài khoản - Tên tài khoản", chỉ tài khoản theo dõi công nợ (môi trường thử: 123 tài khoản)', 'Có 331 và 3311; KHÔNG có 1111, 1121'])),
    K('S', C('Chọn tài khoản cha lấy cả tài khoản con trực tiếp', 'P0', 'TK-KT; D1 ghi vào 3311, các bút toán khác vào 331.', ['1. ' + LOC, '2. Đổi Tài khoản sang 3311'], 'Tài khoản: 331, sau đó 3311',
             ['Bước 1 (331): có D1 (3311) cùng 4 bút toán 331, tổng như case "Đọc sổ sau khi chọn đủ bộ lọc"',
              'Bước 2 (3311): chỉ D1; đầu kỳ trống; Tổng phát sinh có 22,000,000; Số dư cuối kỳ cột có 22,000,000'])),
    K('S', C('Ô Nhà cung cấp tìm theo mã / tên', 'P1', 'TK-KT.', ['1. Bấm vào ô Nhà cung cấp, chưa gõ gì', '2. Gõ "Minh An"', '3. Gõ "ncc-t0"', '4. Gõ "khongcoNCCnay"'], 'Từ khóa: Minh An; ncc-t0; khongcoNCCnay',
             ['Bước 1: nhắc "Vui lòng nhập thêm 1 ký tự"', 'Bước 2: hiện "NCC-T01 - Công ty TNHH Thiết bị Minh An"',
              'Bước 3: không phân biệt hoa thường, hiện NCC-T01, NCC-T02, NCC-T03 (tối đa 20 kết quả)', 'Bước 4: không có kết quả; không hiện khách hàng không phải nhà cung cấp'])),
    K('G', C('Chọn Nhà cung cấp khác thì sổ tự tải lại', 'P0', 'TK-KT đang xem sổ NCC-T01 theo F0.', ['1. Đổi Nhà cung cấp sang NCC-T02'], 'Nhà cung cấp: NCC-T02',
             ['Bảng tự tải lại, không cần bấm Tìm kiếm', 'Chỉ còn PC-N5 (11/11/2026, Phát sinh nợ 9,000,000); không còn bút toán của NCC-T01',
              'Đầu kỳ trống; Tổng phát sinh nợ 9,000,000; Số dư cuối kỳ cột nợ 9,000,000'])),
    K('G', C('Xoá giá trị ô Nhà cung cấp', 'P1', 'TK-KT đang xem sổ NCC-T01.', ['1. Bấm nút x trong ô Nhà cung cấp'], '',
             ['Ô Nhà cung cấp trống', 'Bảng trở về "' + LN + '", mất dòng tổng và phân trang'])),
    K('S', C('Đổi kỳ: bút toán trước kỳ chuyển vào Số dư đầu kỳ', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + LOC, '2. Đổi Thời gian sang 11/11/2026 - 30/11/2026'], 'Thời gian: 11/11/2026 - 30/11/2026',
             ['Còn 2 bút toán D4, D5', 'Số dư đầu kỳ cột có 53,800,000 (= 38,000,000 + 22,000,000 + 8,800,000 - 15,000,000)',
              'Tổng phát sinh nợ 26,500,000; phát sinh có trống', 'Số dư cuối kỳ cột có 27,300,000 (không đổi so với kỳ 01/11 - 30/11)'])),
    K('S', C('Ô Thời gian tính cả 2 đầu mút', 'P0', 'TK-KT; D5 có ngày hạch toán 30/11/2026.', ['1. Lọc Thời gian 30/11/2026 - 30/11/2026', '2. Lọc Thời gian 01/11/2026 - 29/11/2026'], ['Lần 1: 30/11/2026 - 30/11/2026', 'Lần 2: 01/11/2026 - 29/11/2026'],
             ['Lần 1: chỉ D5 (Phát sinh nợ 1,500,000); Số dư đầu kỳ cột có 28,800,000; Số dư cuối kỳ cột có 27,300,000', 'Lần 2: không có D5; Số dư cuối kỳ cột có 28,800,000'])),
    K('T', C('Ô Thời gian: chặn Đến ngày trước Từ ngày', 'P0', 'Đang mở màn.', ['1. Chọn Từ ngày 30/11/2026', '2. Mở lịch Đến ngày, thử chọn hoặc gõ 01/11/2026'], '',
             ['Các ngày trước 30/11/2026 bị mờ, không chọn được', 'Gõ tay 01/11/2026 không được nhận, ô Đến ngày để trống', 'Bảng không tải số liệu khi chưa đủ khoảng ngày'])),
    K('G', C('Bút toán sau Đến ngày không lên và không vào đầu kỳ', 'P0', 'TK-KT; N3 phiếu kế toán PKT-N3 ngày 01/12/2026 Nợ 331 NCC-T01 2,000,000 đã duyệt.', ['1. ' + LOC, '2. Đổi Thời gian sang 01/12/2026 - 31/12/2026'], 'Thời gian: 01/12/2026 - 31/12/2026',
             ['Bước 1: không có PKT-N3, tổng như case "Đọc sổ sau khi chọn đủ bộ lọc"', 'Bước 2: có PKT-N3 (Nợ 2,000,000); Số dư đầu kỳ cột có 27,300,000; Số dư cuối kỳ cột có 25,300,000'])),
    K('S', C('Lọc Tài khoản đối ứng', 'P0', 'TK-KT; PKT-T0 (trước kỳ) và D4 có đối ứng 1121.', ['1. ' + LOC, '2. Mở ô Tài khoản đối ứng, gõ "1121", chọn'], 'Tài khoản đối ứng: 1121',
             ['Ô Tài khoản đối ứng liệt kê mọi tài khoản đang hoạt động (có 1111, 1121)', 'Bảng tự tải lại, chỉ còn D4',
              'Số dư đầu kỳ cột nợ 12,000,000 (chỉ PKT-T0); Tổng phát sinh nợ 25,000,000; Số dư cuối kỳ cột nợ 37,000,000'])),
    K('S', C('Lọc Đơn hàng/Hợp đồng khớp chính xác', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + LOC, '2. Gõ "HDM-T02" vào ô Đơn hàng/Hợp đồng, nhấn Enter', '3. Sửa thành "HDM-T0", nhấn Enter'], 'Đơn hàng/Hợp đồng: HDM-T02; HDM-T0',
             ['Lần 1: D1, D4, D5; đầu kỳ trống; Tổng phát sinh nợ 26,500,000, có 22,000,000; Số dư cuối kỳ cột nợ 4,500,000',
              'Lần 2: "' + KND + '", 3 dòng tổng trống (khớp chính xác cả mã, không tìm một phần)', 'Gõ xong chưa nhấn Enter / Tìm kiếm thì bảng chưa đổi'])),
    K('T', C('Lọc Đơn hàng/Hợp đồng trên môi trường thử', 'P1', BL, ['1. Gõ "BESITA 0626 HP" vào ô Đơn hàng/Hợp đồng, nhấn Enter', '2. Sửa thành "BESITA", nhấn Enter'], 'Đơn hàng/Hợp đồng: BESITA 0626 HP; BESITA',
             ['Lần 1: 2 bút toán THCPNK-00638 (có 6,371,568) và TPE.UNC0826.00027 (nợ 6,371,568, đối ứng 1121); Số dư đầu kỳ, cuối kỳ trống',
              'Lần 2: "' + KND + '", các dòng tổng trống'])),
    K('G', C('Lọc Số chứng từ theo một phần mã', 'P1', 'TK-KT; mã UNC-T01 đã ghi ở case "Dòng bút toán: đọc đúng từng cột".', ['1. ' + LOC, '2. Gõ 6 ký tự cuối mã UNC-T01 vào ô Số chứng từ, nhấn Enter'], 'Số chứng từ: 6 ký tự cuối mã UNC-T01',
             ['Chỉ còn D4; đầu kỳ trống; Tổng phát sinh nợ 25,000,000; Số dư cuối kỳ cột nợ 25,000,000'])),
    K('S', C('Lọc Nhân viên = người lập hợp đồng', 'P0', 'TK-KT; HDM-T01, HDV-T01 do NV-MH1 lập; HDM-T02 do NV-MH2 lập.', ['1. ' + LOC, '2. Chọn Nhân viên NV-MH1', '3. Đổi sang NV-MH2'], 'Nhân viên: NV-MH1; NV-MH2',
             ['NV-MH1: D2, D3; đầu kỳ cột có 38,000,000; Tổng phát sinh nợ 15,000,000, có 8,800,000; cuối kỳ cột có 31,800,000',
              'NV-MH2: D1, D4, D5; đầu kỳ trống; nợ 26,500,000, có 22,000,000; cuối kỳ cột nợ 4,500,000',
              'Lọc theo người LẬP HỢP ĐỒNG, không phải người lập chứng từ'])),
    K('S', C('Lọc Loại tiền Ngoại tệ', 'P0', 'TK-KT; F0 phiếu kế toán USD của NCC-T01 ngày 07/11/2026.', ['1. ' + LOC, '2. Đổi Loại tiền sang Ngoại tệ'], 'Loại tiền: Ngoại tệ',
             ['Bảng tự tải lại theo mẫu 15 cột', 'Chỉ 1 bút toán PKT-F0: USD, Số phát sinh ngoại tệ Có 1,000, Tỷ giá 25,350, Số phát sinh VNĐ Có 25,350,000',
              'Dòng tổng USD: đầu kỳ trống; Tổng phát sinh Có 1,000 / 25,350,000; cuối kỳ Có 1,000 / 25,350,000', 'Mẫu VNĐ (bước 1) không có PKT-F0'])),
    K('S', C('Lọc Số tiền từ / đến theo từng bút toán', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + LOC, '2. Nhập Số tiền từ 10,000,000, Số tiền đến 25,000,000, nhấn Enter'], ['Số tiền từ: 10,000,000', 'Số tiền đến: 25,000,000'],
             ['Còn D1 (22,000,000), D3 (15,000,000), D4 (25,000,000, lấy cả mốc bằng)', 'Số dư đầu kỳ cột nợ 12,000,000 (chỉ PKT-T0; KB1 50,000,000 bị loại)',
              'Tổng phát sinh nợ 40,000,000, có 22,000,000; Số dư cuối kỳ cột nợ 30,000,000', 'Ô tự thêm dấu phẩy ngăn nghìn khi gõ'])),
    K('T', C('Số tiền từ trên môi trường thử', 'P1', BL, ['1. Nhập Số tiền từ 5,000,000, nhấn Enter'], 'Số tiền từ: 5,000,000',
             ['Còn 4 bút toán; Tổng phát sinh 14,946,768 / 14,946,768; Số dư đầu kỳ, cuối kỳ trống'])),
    K('G', C('Số tiền để trống hoặc bằng 0 thì không lọc', 'P2', 'TK-KT.', ['1. ' + LOC, '2. Nhập Số tiền từ 0, nhấn Enter'], 'Số tiền từ: 0',
             ['Kết quả như case "Đọc sổ sau khi chọn đủ bộ lọc" (0 coi như không lọc)'])),
    K('G', C('Số tiền từ lớn hơn Số tiền đến', 'P2', 'TK-KT.', ['1. ' + LOC, '2. Nhập Số tiền từ 30,000,000, Số tiền đến 10,000,000, nhấn Enter'], ['Số tiền từ: 30,000,000', 'Số tiền đến: 10,000,000'],
             ['Không lỗi trang; bảng hiện "' + KND + '"; dòng tổng trống'])),
    K('S', C('Ô tìm nhanh theo số chứng từ hoặc số hợp đồng', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + LOC, '2. Gõ "HDM-T0" vào ô tìm nhanh, nhấn Enter', '3. Gõ "HDM-T01", nhấn Enter'], 'Tìm nhanh: HDM-T0; HDM-T01',
             ['Bước 2: đủ 5 bút toán (tìm một phần mã hợp đồng)', 'Bước 3: chỉ D3; Số dư đầu kỳ cột có 38,000,000 (KB1, PKT-T0 cùng hợp đồng); Số dư cuối kỳ cột có 23,000,000'])),
    K('T', C('Ô tìm nhanh làm đổi cả Số dư đầu kỳ', 'P0', BL, ['1. Ghi lại Số dư đầu kỳ (có 4,496,040)', '2. Gõ "THCPNK" vào ô tìm nhanh, nhấn Enter', '3. Đọc 3 dòng tổng'], 'Từ khóa: THCPNK',
             ['Còn 14 bút toán; Số dư đầu kỳ có 10,152,000; Tổng phát sinh có 37,145,628; Số dư cuối kỳ có 47,297,628',
              'Số dư đầu kỳ chỉ tính bút toán đầu kỳ có số chứng từ / số hợp đồng chứa từ khóa (lọc áp cả đầu kỳ)'])),
    K('T', C('Tìm nhanh không phân biệt hoa thường, bỏ khoảng trắng', 'P1', BL, ['1. Gõ "thcpnk", nhấn Enter', '2. Gõ "  THCPNK  ", nhấn Enter'], '',
             ['Cả 2 lần ra cùng 14 bút toán như khi gõ "THCPNK"'])),
    K('T', C('Tìm nhanh từ khóa không tồn tại', 'P1', BL, ['1. Gõ "zzzkhongtontai999", nhấn Enter'], '',
             ['3 dòng tổng vẫn hiện nhưng để trống số', 'Dưới hiện "' + KND + '"', 'Không có chân bảng'])),
    K('T', C('Tìm nhanh với ký tự đặc biệt', 'P2', BL, ['1. Gõ lần lượt từng chuỗi ở Test data, nhấn Enter'], ['%', '_', "' OR 1=1 --", '<b>abc</b>'],
             ['% và _ được hiểu là ký tự thường: hiện "' + KND + '"', 'Không báo lỗi hệ thống, không hiện chữ in đậm từ chuỗi đã gõ'])),
    K('T', C('Giới hạn độ dài ô tìm nhanh', 'P2', BL, ['1. Dán chuỗi 500 ký tự vào ô tìm nhanh, nhấn Enter'], 'Chuỗi "abcde" lặp 100 lần',
             ['Ô nhận đủ chuỗi, không báo lỗi', 'Bảng hiện "' + KND + '", màn không treo'])),
    K('S', C('Gõ dở chưa nhấn Enter thì chuyển trang không dùng giá trị gõ dở', 'P1', BL + ' Đang ở trang 1.', ['1. Gõ "ZZZ" vào ô Số chứng từ, KHÔNG nhấn Enter', '2. Bấm trang 2'], 'Số chứng từ: ZZZ (chưa áp)',
             ['Bước 1: bảng chưa đổi', 'Bước 2: trang 2 vẫn theo bộ lọc cũ: STT 11–20, tổng 31 bút toán, dòng tổng không đổi'])),
    K('T', C('Xóa từ khóa thì về đầy đủ', 'P1', 'Đang lọc ô tìm nhanh "THCPNK" (14 bút toán).', ['1. Xóa hết ô tìm nhanh', '2. Nhấn Enter'], '',
             ['Chân bảng về "Hiển thị 1–10 / 31 bút toán"', '3 dòng tổng về số ban đầu'])),
    K('G', C('Kết hợp nhiều ô lọc', 'P1', 'TK-KT.', ['1. ' + LOC, '2. Chọn Nhân viên NV-MH2, Tài khoản đối ứng 1121'], ['Nhân viên: NV-MH2', 'Tài khoản đối ứng: 1121'],
             ['Chỉ D4; đầu kỳ trống; Tổng phát sinh nợ 25,000,000; Số dư cuối kỳ cột nợ 25,000,000', 'Bảng về trang 1, chân bảng và 3 dòng tổng tính lại'])),
    K('S', C('Ô Công ty chỉ có ở mức Tổng công ty', 'P0', 'TK-TCT; Công ty B có PKT-B0, B1, B2.', ['1. Đăng nhập TK-TCT, ' + MENU + ', ' + LOC[0].lower() + LOC[1:], '2. Chọn Công ty B', '3. Chọn Công ty A'], 'Công ty: Công ty B; Công ty A',
             ['Bước 1: 7 bút toán, đầu kỳ có 35,000,000, cuối kỳ có 14,300,000',
              'Công ty B: B1, B2; đầu kỳ cột nợ 3,000,000; Tổng phát sinh nợ 10,000,000; cuối kỳ cột nợ 13,000,000',
              'Công ty A: 5 bút toán, cuối kỳ có 27,300,000'])),
    K('S', C('Làm mới về mặc định, Loại tiền về VNĐ', 'P0', 'TK-KT đang lọc F0 + Loại tiền Ngoại tệ + Nhân viên NV-MH1 + tìm nhanh "HDM".', ['1. Bấm Làm mới'], '',
             ['Mọi ô về trống, Loại tiền về "VNĐ"; không hiện chữ đỏ', 'Bảng hiện "' + LN + '"'])),
    K('T', C('Ẩn / mở khu vực lọc', 'P2', 'Đang mở màn.', ['1. Bấm "Ẩn tìm kiếm nâng cao"', '2. Bấm lại nút'], '',
             ['Bước 1: các ô lọc thu gọn, ô tìm nhanh vẫn hiện', 'Bước 2: các ô lọc hiện lại, giữ giá trị'])),
    K('T', C('Cài đặt bộ lọc: ẩn ô và đóng không lưu', 'P2', 'Đang mở màn.', ['1. Bấm Cài đặt bộ lọc', '2. Bỏ tích "Nhân viên", bấm Đóng', '3. Mở lại, bỏ tích "Nhân viên", bấm Lưu', '4. Mở lại, bấm Khôi phục mặc định'], '',
             ['Cửa sổ "Cài đặt bộ lọc" liệt kê 11 ô: Công ty (mức Tổng công ty), Tài khoản, Nhà cung cấp, Thời gian, Tài khoản đối ứng, Đơn hàng/Hợp đồng, Số chứng từ, Nhân viên, Loại tiền, Số tiền từ, Số tiền đến',
              'Bước 2: ô Nhân viên vẫn hiện', 'Bước 3: ô Nhân viên ẩn; giữ sau khi tải lại trang', 'Bước 4: ô Nhân viên hiện lại'])),
] + LUU

# ================================================================== III. SỐ LIỆU BÁO CÁO
SL = [
    K('S', C('Công thức đầu kỳ + phát sinh = cuối kỳ', 'P0', BL, ['1. Tính: đầu kỳ (nợ dương, có âm) + Tổng phát sinh nợ - Tổng phát sinh có', '2. Thêm lần lượt ô tìm nhanh "THCPNK", Số tiền từ 5,000,000, tính lại', '3. Lọc kỳ 01/09/2026 - 30/09/2026'], '',
             ['Mọi lần lọc: kết quả tính bằng Số dư cuối kỳ hiển thị (chênh tối đa 0.01 do làm tròn)',
              'Bước 3: 8 bút toán; đầu kỳ có 16,324,416; Nợ 12,670,776 / Có 8,314,650; cuối kỳ có 11,968,290 (= -16,324,416 + 12,670,776 - 8,314,650)',
              'Số dư cuối kỳ của kỳ này = Số dư đầu kỳ khi lọc kỳ kế tiếp'])),
    K('T', C('Tổng phát sinh = cộng mọi trang', 'P0', BL, ['1. Xuất Excel', '2. Cộng cột Phát sinh nợ, Phát sinh có của 31 bút toán'], '',
             ['Tổng cột nợ = 37,988,028; tổng cột có = 37,988,028 (bằng dòng Tổng phát sinh)'])),
    K('S', C('Ngày hạch toán lấy theo ngày ghi sổ', 'P1', 'TK-KT; D3 phiếu chi PC-T01 lập ngày 08/11/2026, thủ quỹ duyệt chi ngày 10/11/2026.', ['1. ' + LOC, '2. Đọc Ngày hạch toán D3'], F0,
             ['Ngày hạch toán 10/11/2026 (ngày ghi sổ, không phải ngày lập phiếu); luôn nằm trong khoảng lọc'])),
    K('S', C('Cột Ghi chú hiện ghi chú chứng từ', 'P1', 'TK-KT; PNH-T02 ghi chú "Nhập hàng đợt 1", UNC-T01 ghi chú "Thanh toán đợt 1 HDM-T02".', ['1. ' + LOC, '2. Đọc cột Ghi chú các dòng'], F0,
             ['D1 "Nhập hàng đợt 1"; D4 "Thanh toán đợt 1 HDM-T02"', 'D2 (hạch toán mua dịch vụ), D3 (phiếu chi), D5 (phiếu kế toán) để trống'])),
    K('S', C('Số dư tách cột theo dấu', 'P0', 'TK-KT.', ['1. Lọc F0 (dư có)', '2. Lọc thêm Nhân viên NV-MH2 (dư nợ)'], F0,
             ['Lần 1: Số dư đầu kỳ / cuối kỳ ở cột Phát sinh có, số dương không có dấu trừ, cột Phát sinh nợ trống',
              'Lần 2: Số dư cuối kỳ 4,500,000 ở cột Phát sinh nợ, cột có trống; Số dư đầu kỳ bằng 0 nên cả 2 ô trống'])),
    K('G', C('Phạm vi mức Công ty: đầu kỳ cũng theo phạm vi', 'P0', 'TK-KT (Công ty A, mức Công ty, không lập hợp đồng nào); PKT-B0, B1, B2 thuộc Công ty B.', ['1. Đăng nhập TK-KT, ' + MENU + ', ' + LOC[0].lower() + LOC[1:]], F0,
             ['5 bút toán, không có B1, B2', 'Số dư đầu kỳ có 38,000,000 (không trừ PKT-B0 3,000,000 của Công ty B)', 'Cuối kỳ có 27,300,000'])),
    K('S', C('Phạm vi mức Công ty: thấy hợp đồng mình lập ở công ty khác', 'P0', 'TK-CT (Công ty A, mức Công ty) là người lập HDM-B2 (Công ty B).', ['1. Đăng nhập TK-CT, ' + MENU + ', ' + LOC[0].lower() + LOC[1:]], F0,
             ['6 bút toán (5 của Công ty A + B2); không có B1', 'Đầu kỳ có 38,000,000; Tổng phát sinh nợ 45,500,000, có 30,800,000; cuối kỳ có 23,300,000'])),
    K('S', C('Phạm vi mức Tổng công ty', 'P0', 'TK-TCT.', ['1. Đăng nhập TK-TCT, lọc F0'], F0,
             ['7 bút toán theo thứ tự D1, D2, D3, D4, B1, B2, D5', 'Đầu kỳ có 35,000,000; Tổng phát sinh nợ 51,500,000, có 30,800,000; cuối kỳ có 14,300,000'])),
    K('G', C('Mẫu Ngoại tệ: tổng theo từng loại tiền', 'P0', 'TK-TCT; NCC-T03: KB2, PKT-F1, PKT-F2, UNC-F1 như mục 1.', ['1. Lọc Tài khoản 331, NCC-T03, Thời gian 01/11/2026 - 30/11/2026, Loại tiền Ngoại tệ', '2. Đọc dòng tổng'], 'Loại tiền: Ngoại tệ',
             ['6 dòng tổng: 3 dòng USD rồi 3 dòng EURO (cột Loại tiền ghi rõ)',
              'USD: đầu kỳ Có 10,000 / 253,500,000; Tổng phát sinh Nợ 5,000 / 127,250,000 và Có 2,000 / 50,700,000; cuối kỳ Có 7,000 / 176,950,000',
              'EURO: đầu kỳ trống; Tổng phát sinh Có 1,000 / 27,850,000; cuối kỳ Có 1,000 / 27,850,000',
              'Không có dòng gộp các loại tiền; bút toán PKT-F1 (06/11, USD), PKT-F2 (09/11, EURO), UNC-F1 (13/11, USD)'])),
    K('T', C('Mẫu Ngoại tệ trên môi trường thử', 'P0', FX, ['1. Lọc Tài khoản 331, GYSCN, Thời gian 01/01/2026 - 30/11/2026, Loại tiền Ngoại tệ', '2. Đọc dòng tổng và dòng 1'], 'Loại tiền: Ngoại tệ',
             ['15 bút toán USD', 'Đầu kỳ Nợ 4,434.48 USD / 123,538,577; Tổng phát sinh Nợ 130,430.9 / 3,432,799,471 và Có 132,602.42 / 3,452,481,461; cuối kỳ Nợ 2,262.96 / 103,856,587',
              'Dòng 1: THCPNK-00353, Loại tiền USD, Số phát sinh ngoại tệ Có 22,172.4, Tỷ giá 26,091, Số phát sinh VNĐ Có 578,500,088'])),
    K('S', C('Đầu kỳ dùng cùng bộ lọc hợp đồng', 'P1', 'TK-KT; lập thêm khai báo đầu kỳ KB4 cho NCC-T01, hợp đồng HDM-T01-PL1, TK 331, Dư có 6,000,000.', ['1. ' + LOC + ', gõ "HDM-T01" vào ô Đơn hàng/Hợp đồng, nhấn Enter', '2. Xóa KB4 ở ' + MENU_KB], 'Đơn hàng/Hợp đồng: HDM-T01',
             ['Bước 1: chỉ D3; Số dư đầu kỳ có 38,000,000 (KB1 + PKT-T0, KHÔNG có KB4 vì khác mã hợp đồng); cuối kỳ có 23,000,000', 'Bước 2: sổ trở lại như cũ'])),
    K('S', C('Tài khoản đối ứng nhiều tài khoản', 'P1', 'TK-KT; D1 đối ứng 1541, 1331; D2 đối ứng tài khoản chi phí và 1331.', ['1. ' + LOC, '2. Đọc cột Tài khoản / Tên tài khoản của D1, D2'], F0,
             ['D1: Tài khoản "1541, 1331" (cách nhau dấu phẩy, không lặp); Tên tài khoản cùng thứ tự', 'D2: tài khoản chi phí trên phiếu và 1331',
              'Môi trường thử: TPE.PC1026.00021 ra 3 dòng, mỗi dòng đúng tài khoản đối ứng của dòng đó'])),
    K('G', C('Ghi số nền trước khi lập chứng từ', 'P0', 'TK-KT, bộ mẫu ở mục 1.', ['1. ' + LOC, '2. Ghi 3 dòng tổng và số bút toán vào Ghi chú'], F0,
             ['Số nền: 5 bút toán; đầu kỳ có 38,000,000; nợ 41,500,000; có 30,800,000; cuối kỳ có 27,300,000', 'Các case lập chứng từ tiếp theo đều so với số nền MỚI NHẤT'])),
    K('S', C('Phiếu chi đã duyệt chi làm tăng Phát sinh nợ', 'P0', NEN + '\nN2 phiếu chi PC-N2 7,000,000 trả NCC-T01 theo HDM-T01 đang chờ thủ quỹ duyệt.', ['1. Lọc lại sổ khi PC-N2 còn chờ duyệt', '2. Vào ' + MENU_PC + ', thủ quỹ duyệt chi PC-N2 (trong kỳ)', '3. Lọc lại sổ'], 'Số tiền: 7,000,000',
             ['Bước 1: không có PC-N2, số không đổi', 'Bước 3: thêm dòng PC-N2, Ngày hạch toán = ngày duyệt chi, Phát sinh nợ 7,000,000, Tài khoản đối ứng 1111',
              'Tổng phát sinh nợ 48,500,000; Số dư cuối kỳ có 20,300,000; đầu kỳ không đổi'])),
    K('G', C('Phiếu ủy nhiệm chi làm tăng Phát sinh nợ', 'P0', NEN, ['1. Vào ' + MENU_UNC + ', lập ủy nhiệm chi trả NCC-T01 theo HDM-T02, 3,500,000, ghi chú "Thanh toán đợt 2", duyệt đến khi ghi sổ', '2. Lọc lại sổ'], 'Số tiền: 3,500,000',
             ['Thêm 1 dòng: Phát sinh nợ 3,500,000; Ghi chú "Thanh toán đợt 2"; Nhân viên NV-MH2', 'Tổng phát sinh nợ tăng 3,500,000; Số dư cuối kỳ có giảm 3,500,000'])),
    K('G', C('Phiếu nhập hàng mua trong nước làm tăng Phát sinh có', 'P0', NEN, ['1. Vào ' + MENU_NH + ', lập phiếu nhập hàng mua trong nước của NCC-T01 theo HDM-T02, hàng 10,000,000, thuế 10%, hoàn thành và hạch toán trong kỳ', '2. Lọc lại sổ (Tài khoản 331)', '3. Lọc Tài khoản 3311'], 'Giá trị: 10,000,000 + thuế 1,000,000',
             ['Thêm 1 dòng Phát sinh có 11,000,000, Tài khoản đối ứng 1541, 1331', 'Tổng phát sinh có tăng 11,000,000; Số dư cuối kỳ có tăng 11,000,000', 'Bước 3: dòng mới cũng hiện khi chọn 3311'])),
    K('G', C('Hạch toán mua dịch vụ làm tăng Phát sinh có', 'P1', NEN + '\nCó hợp đồng mua dịch vụ HDV-T01 của NCC-T01.', ['1. Vào ' + MENU_DV + ', lập hạch toán mua dịch vụ cho NCC-T01, 5,000,000, thuế 10%, Lưu và duyệt trong kỳ', '2. Lọc lại sổ'], 'Số tiền: 5,000,000 + thuế 500,000',
             ['Thêm 1 dòng Phát sinh có 5,500,000 (số sau thuế), đối ứng tài khoản chi phí và 1331', 'Cuối kỳ có tăng 5,500,000'])),
    K('G', C('Phiếu kế toán: Đang tạo không lên, Lưu và duyệt mới lên', 'P0', NEN + '\nN1 PKT-N1 Đang tạo Nợ 331 NCC-T01 3,000,000 ngày 15/11/2026.', ['1. Lọc lại sổ', '2. Vào ' + MENU_PKT + ', mở PKT-N1, bấm Lưu và duyệt', '3. Lọc lại sổ'], 'Số tiền: 3,000,000',
             ['Bước 1: không có PKT-N1', 'Bước 3: thêm dòng 15/11/2026 Phát sinh nợ 3,000,000; Ghi chú trống; cuối kỳ có giảm 3,000,000'])),
    K('S', C('Khai báo đầu kỳ công nợ NCC làm đổi Số dư đầu kỳ', 'P0', NEN + '\nHợp đồng mua HDM-T05 của NCC-T01 chưa khai báo đầu kỳ.', ['1. Vào ' + MENU_KB + ', thêm khai báo cho NCC-T01, hợp đồng HDM-T05, Tài khoản 331, Loại dư Dư có, Công nợ 6,000,000, Lưu', '2. Lọc lại sổ (kỳ 01/11 - 30/11/2026)', '3. Lọc kỳ chứa ngày tính công nợ đầu kỳ'], ['Công nợ: 6,000,000', 'Loại dư: Dư có'],
             ['Bước 2: không thêm dòng; Số dư đầu kỳ có tăng 6,000,000; cuối kỳ có tăng 6,000,000', 'Bước 3: dòng khai báo hiện với Số chứng từ = mã khai báo, Phát sinh có 6,000,000'])),
    K('G', C('Sửa khai báo đầu kỳ thì sổ cập nhật', 'P1', 'Khai báo HDM-T05 ở case trên chưa có chứng từ công nợ nào.', ['1. Sửa khai báo HDM-T05: Công nợ 6,000,000 thành 6,500,000, Lưu', '2. Lọc lại sổ'], 'Công nợ: 6,500,000',
             ['Số dư đầu kỳ có tăng thêm 500,000; không sinh dòng trùng'])),
    K('S', C('Xoá khai báo đầu kỳ thì trả lại số', 'P0', 'Như case trên.', ['1. Xóa khai báo HDM-T05', '2. Lọc lại sổ'], '',
             ['Số dư đầu kỳ và cuối kỳ trở về đúng như trước khi thêm khai báo HDM-T05'])),
    K('G', C('Chứng từ ngày ngoài kỳ không lên, đổi kỳ thì vào đầu kỳ', 'P0', NEN, ['1. Vào ' + MENU_PKT + ', lập phiếu kế toán Nợ 331 NCC-T01 2,500,000, ngày hạch toán 15/10/2026, Lưu và duyệt', '2. Lọc lại sổ kỳ 01/11 - 30/11/2026', '3. Lọc kỳ 01/10/2026 - 31/10/2026'], ['Ngày hạch toán: 15/10/2026', 'Số tiền: 2,500,000'],
             ['Bước 2: không thêm dòng; Số dư đầu kỳ có GIẢM 2,500,000; cuối kỳ có giảm 2,500,000', 'Bước 3: phiếu hiện là dòng ngày 15/10/2026, Phát sinh nợ 2,500,000'])),
    K('G', C('Bút toán ngoại tệ không lẫn vào mẫu VNĐ', 'P1', 'Số nền mới mẫu VNĐ và mẫu Ngoại tệ của NCC-T01.', ['1. Vào ' + MENU_PKT + ', lập phiếu kế toán Có 331 NCC-T01 500 USD, tỷ giá 25,350, trong kỳ, Lưu và duyệt', '2. Lọc mẫu VNĐ', '3. Lọc mẫu Ngoại tệ'], 'Số tiền: 500 USD (12,675,000)',
             ['Mẫu VNĐ: không đổi', 'Mẫu Ngoại tệ: thêm dòng USD Có 500 / 12,675,000; dòng tổng USD phát sinh có 1,500 / 38,025,000; cuối kỳ Có 1,500 / 38,025,000'])),
    K('T', C('Bút toán chỉ của nhà cung cấp đã chọn', 'P0', 'Phiếu kế toán PKT-BT bù trừ công nợ giữa NCC-T01 và NCC-T02.', ['1. ' + LOC, '2. Gõ mã PKT-BT vào ô Số chứng từ, nhấn Enter'], '',
             ['Chỉ hiện các dòng của phiếu ghi cho NCC-T01, không hiện dòng ghi cho NCC-T02'])),
]

# ================================================================== IV. XEM CHI TIẾT CHỨNG TỪ LIÊN KẾT
LK = [
    K('S', C('Bấm Số chứng từ phiếu chi mở phiếu chi', 'P0', 'TK-KT có quyền xem Phiếu chi; bộ lọc F0.', ['1. ' + LOC, '2. Bấm mã PC-T01 ở dòng D3'], '',
             ['Mở tab mới màn chi tiết phiếu chi PC-T01, đúng mã, đúng số tiền 15,000,000', 'Tab sổ giữ nguyên bộ lọc và trang đang xem'])),
    K('G', C('Liên kết ủy nhiệm chi, phiếu kế toán, phiếu nhập hàng', 'P1', 'TK-KT có quyền xem các màn tương ứng.', ['1. Bấm Số chứng từ D4 (ủy nhiệm chi)', '2. Bấm D5 (phiếu kế toán)', '3. Bấm D1 (phiếu nhập hàng)'], '',
             ['Mỗi liên kết mở tab mới đúng màn chi tiết chứng từ, đúng mã'])),
    K('G', C('Liên kết khai báo đầu kỳ công nợ NCC', 'P2', 'TK-KT, lọc kỳ chứa ngày tính công nợ đầu kỳ để thấy dòng KB1.', ['1. Bấm Số chứng từ của KB1'], '',
             ['Mở tab mới màn chi tiết khai báo đầu kỳ công nợ nhà cung cấp, đúng hợp đồng HDM-T01, Dư có 50,000,000'])),
    K('S', C('Liên kết chứng từ hạch toán mua dịch vụ', 'P1', 'TK-KT; D2 hạch toán mua dịch vụ HTDV-T01.', ['1. Bấm Số chứng từ D2'], '',
             ['Mở tab mới màn chi tiết hạch toán mua dịch vụ HTDV-T01 (hệ thống đã có màn này)', 'Nếu mã hiện dạng chữ thường không bấm được thì ghi Failed'])),
    K('S', C('Bấm Đơn hàng/Hợp đồng mở hợp đồng mua', 'P1', 'TK-KT; D3 thuộc HDM-T01 (hợp đồng mua).', ['1. Bấm HDM-T01 ở dòng D3'], '',
             ['Mở tab mới trang xem hợp đồng mua HDM-T01', 'Tab sổ giữ nguyên'])),
    K('S', C('Dòng không có hợp đồng / loại chứng từ chưa có màn', 'P2', BL, ['1. Tìm dòng không gắn hợp đồng', '2. Tìm dòng chứng từ THCPNK (hạch toán chi phí nhập khẩu)'], '',
             ['Ô Đơn hàng/Hợp đồng để trống', 'Chứng từ loại chưa có màn xem: hiện mã dạng chữ thường, không bấm được, không lỗi trang'])),
    K('G', C('Mở liên kết khi thiếu quyền màn chứng từ', 'P2', 'TK-KT không có quyền xem Phiếu kế toán.', ['1. Bấm Số chứng từ D5'], '',
             ['Tab mới bị chặn theo quyền của màn Phiếu kế toán (báo không có quyền); tab sổ không bị ảnh hưởng'])),
]

# ================================================================== V. XUẤT DANH SÁCH EXCEL
XL = [
    K('S', C('Xuất Excel mẫu VNĐ: tên file, tiêu đề, cột', 'P0', 'TK-KT, bộ lọc F0.', ['1. ' + LOC, '2. Bấm Xuất Excel', '3. Mở file'], F0,
             ['Không có cửa sổ chọn cột, tải ngay; thông báo "Xuất Excel thành công"; file tên "so_chi_tiet_cong_no_ncc.xlsx"',
              'Sheet "So chi tiet cong no NCC"; dòng tiêu đề "SỔ CHI TIẾT CÔNG NỢ PHẢI TRẢ NHÀ CUNG CẤP (TỪ NGÀY 01/11/2026 ĐẾN NGÀY 30/11/2026)"',
              'Tiêu đề cột 1 tầng: STT, Đơn hàng/Hợp đồng, Ngày hạch toán, Số chứng từ, Nhân viên, Phòng ban, Ghi chú, Phát sinh nợ, Phát sinh có, Tài khoản đối ứng, Tên tài khoản đối ứng',
              'Cuối file: "Ngày ..., tháng ..., năm ...", "Người lập", "(Ký, họ tên)"'])),
    K('G', C('Excel: dòng tổng ở đầu, số khớp màn', 'P0', 'File xuất ở case trên.', ['1. Đọc 3 dòng ngay dưới tiêu đề cột', '2. Đọc các dòng bút toán'], '',
             ['3 dòng đầu: nhãn "Số dư đầu kỳ", "Tổng phát sinh", "Số dư cuối kỳ" ở cột Ghi chú; đầu kỳ cột có 38,000,000; tổng nợ 41,500,000, có 30,800,000; cuối kỳ cột có 27,300,000',
              'Tiếp theo 5 dòng D1..D5, STT 1..5, đủ cột như màn (cả Ghi chú)'])),
    K('S', C('Excel đúng bộ lọc đã áp', 'P0', 'TK-KT.', ['1. ' + LOC + ', chọn Nhân viên NV-MH2', '2. Gõ "ZZZ" vào Số chứng từ nhưng KHÔNG nhấn Enter', '3. Bấm Xuất Excel'], 'Nhân viên: NV-MH2',
             ['File có D1, D4, D5 và dòng tổng như màn (cuối kỳ cột nợ 4,500,000)', 'Giá trị "ZZZ" gõ dở không áp vào file'])),
    K('S', C('Excel xuất đủ mọi trang', 'P0', BL + ' Đang ở trang 2.', ['1. Bấm Xuất Excel', '2. Đếm số dòng bút toán trong file'], '',
             ['Trong lúc xuất nút Xuất Excel mờ, cạnh nút hiện tiến độ ("Đang chuẩn bị dữ liệu…", "Đã tải a/b dòng…", "Đang dựng file N dòng…")',
              'File có đủ 31 bút toán (STT 1–31), không chỉ trang đang xem; 3 dòng tổng bằng trên màn'])),
    K('S', C('Excel mẫu Ngoại tệ', 'P0', 'TK-TCT; NCC-T03, Loại tiền Ngoại tệ (như case "Mẫu Ngoại tệ: tổng theo từng loại tiền").', ['1. Bấm Xuất Excel', '2. Mở file'], 'Loại tiền: Ngoại tệ',
             ['Cột: 7 cột đầu, Loại tiền, "Số phát sinh ngoại tệ - Nợ", "Số phát sinh ngoại tệ - Có", Tỷ giá, "Số phát sinh VNĐ - Nợ", "Số phát sinh VNĐ - Có", Tài khoản đối ứng, Tên tài khoản đối ứng',
              '6 dòng tổng (USD 3 dòng, EURO 3 dòng) đúng số trên màn, rồi 3 bút toán', 'Số nguyên tệ có tối đa 2 số lẻ'])),
    K('S', C('Excel khi thiếu ô bắt buộc', 'P1', 'TK-KT, chưa chọn Nhà cung cấp.', ['1. Bấm Xuất Excel'], '',
             ['Thông báo "' + MSG + '"; chữ đỏ dưới ô thiếu; không tải file'])),
    K('S', C('Excel khi bộ lọc không có bút toán', 'P2', 'TK-KT, lọc như case "Bộ lọc không khớp bút toán nào".', ['1. Bấm Xuất Excel', '2. Đổi Loại tiền Ngoại tệ, bấm Xuất Excel'], '',
             ['Mẫu VNĐ: vẫn tải file, có tiêu đề, hàng tên cột, 3 dòng tổng trống, không có dòng bút toán',
              'Mẫu Ngoại tệ không có loại tiền nào: thông báo "Không có dữ liệu để xuất", không tải file'])),
    K('S', C('Excel áp phạm vi cho cả Số dư đầu kỳ', 'P0', 'TK-KT (mức Công ty); PKT-B0 Công ty B trước kỳ 3,000,000.', ['1. Lọc F0, bấm Xuất Excel', '2. Đọc dòng Số dư đầu kỳ'], F0,
             ['Số dư đầu kỳ cột có 38,000,000, đúng như màn (không trừ PKT-B0 ngoài phạm vi)', 'Không có B1, B2 trong file'])),
    K('T', C('Định dạng số và tiếng Việt trong file', 'P1', BL, ['1. Xuất Excel, mở file', '2. Bấm vào 1 ô số tiền, xem thanh công thức', '3. Chọn cột Phát sinh nợ của các dòng bút toán, xem tổng ở thanh trạng thái'], '',
             ['Ô số tiền là kiểu SỐ, hiển thị 1,234,567, không cảnh báo "số lưu dạng chữ"', 'Tổng các dòng bút toán cột nợ = 37,988,028',
              'Ngày dạng dd/mm/yyyy không kèm giờ; tiếng Việt có dấu hiển thị đúng'])),
    K('T', C('Bấm Xuất Excel liên tục', 'P2', BL, ['1. Bấm Xuất Excel 3 lần thật nhanh'], '', ['Chỉ tải 1 file (nút khóa trong lúc đang xuất)'])),
]

# ================================================================== VI. IN BÁO CÁO
IN = [
    K('S', C('In: mở bản xem trước', 'P0', 'TK-KT, bộ lọc F0.', ['1. ' + LOC, '2. Bấm In'], F0,
             ['Mở cửa sổ "Xem trước sổ chi tiết công nợ phải trả nhà cung cấp", khổ ngang, có nút In, nút x',
              'Đầu trang: tiêu đề công ty của người in, tiêu đề "SỔ CHI TIẾT CÔNG NỢ PHẢI TRẢ NHÀ CUNG CẤP"',
              'Khối thông tin: Công ty: Tất cả; Nhà cung cấp: NCC-T01 - Công ty TNHH Thiết bị Minh An; Tài khoản: 331 - <tên tài khoản>; Loại tiền: VNĐ; Thời gian: Từ 01/11/2026 đến 30/11/2026'])),
    K('G', C('In: bảng và dòng tổng khớp màn', 'P0', 'Bản xem trước ở case trên.', ['1. Đọc bảng trên bản in'], '',
             ['Tiêu đề 2 tầng như màn; 3 dòng tổng ở đầu bảng in đậm, số như trên màn', '5 bút toán đủ cột, STT 1..5, số chuẩn quốc tế, ô 0 để trống',
              'Cuối: "Ngày … tháng … năm …" (ngày in), "Người lập", "Kế toán trưởng" kèm "(Ký, họ tên)"'])),
    K('S', C('In đủ mọi trang, đúng bộ lọc đã áp', 'P1', BL + ' Đang ở trang 2, ô Số chứng từ gõ dở "ZZZ".', ['1. Bấm In'], '',
             ['Bản in có đủ 31 bút toán (không chỉ trang đang xem), bỏ qua "ZZZ" chưa áp'])),
    K('G', C('In mẫu Ngoại tệ', 'P1', 'TK-TCT, NCC-T03, Loại tiền Ngoại tệ.', ['1. Bấm In'], 'Loại tiền: Ngoại tệ',
             ['Khối thông tin Loại tiền: Ngoại tệ; bảng 15 cột; 6 dòng tổng theo USD / EURO như trên màn'])),
    K('S', C('In: thông tin Công ty theo bộ lọc', 'P2', 'TK-TCT chọn ô Công ty = Công ty B.', ['1. Bấm In', '2. Đăng nhập TK-KT (mức Công ty), lọc F0, bấm In'], 'Công ty: Công ty B',
             ['Bước 1: dòng "Công ty: Công ty B"; chỉ bút toán Công ty B', 'Bước 2: dòng Công ty ghi "Tất cả" nhưng chỉ có bút toán trong phạm vi quyền'])),
    K('G', C('In khi thiếu ô bắt buộc', 'P1', 'TK-KT, chưa chọn Thời gian.', ['1. Bấm In'], '',
             ['Thông báo "' + MSG + '"; chữ đỏ dưới ô Thời gian; không mở bản xem trước'])),
    K('G', C('In vượt 2,000 bút toán', 'P2', 'TK-TCT; Tài khoản 331, nhà cung cấp có hơn 2,000 bút toán trong kỳ dài.', ['1. Bấm In'], '',
             ['Cửa sổ chỉ hiện: "Danh sách có N dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài."', 'Không in được'])),
    K('T', C('Bấm In trong cửa sổ và đóng', 'P2', 'Đang mở cửa sổ xem trước.', ['1. Bấm In', '2. Hủy hộp in của trình duyệt', '3. Bấm x'], '',
             ['Bước 1: mở hộp in của trình duyệt với đúng nội dung xem trước', 'Bước 3: cửa sổ đóng, màn giữ nguyên bộ lọc, trang'])),
]

# ================================================================== VII. RÀNG BUỘC
RB = [
    K('G', C('Khớp số với Khai báo đầu kỳ công nợ nhà cung cấp', 'P1', 'TK-KT; KB1 HDM-T01 Dư có 50,000,000.', ['1. Vào ' + MENU_KB + ', tìm khai báo của NCC-T01', '2. Trên sổ lọc kỳ chứa ngày tính công nợ đầu kỳ, Đơn hàng/Hợp đồng HDM-T01'], '',
             ['Dòng KB1 trên sổ: Phát sinh có 50,000,000 bằng Công nợ trên màn khai báo, cùng mã khai báo, cùng tài khoản 331'])),
    K('G', C('Khớp số với phiếu chi / ủy nhiệm chi', 'P1', 'TK-KT.', ['1. Mở chi tiết PC-T01 và UNC-T01', '2. So với dòng D3, D4 trên sổ'], '',
             ['Số tiền trả NCC-T01, ngày duyệt chi, hợp đồng trên phiếu bằng Phát sinh nợ, Ngày hạch toán, Đơn hàng/Hợp đồng trên sổ'])),
    K('G', C('Số dư cuối kỳ khớp số còn phải trả theo hợp đồng', 'P2', 'TK-KT.', ['1. Lọc F0 + Đơn hàng/Hợp đồng HDM-T02', '2. Đối chiếu với giá trị nhập hàng và số đã trả trên hồ sơ HDM-T02'], 'Đơn hàng/Hợp đồng: HDM-T02',
             ['Cuối kỳ dư nợ 4,500,000 = đã trả (25,000,000 + chiết khấu 1,500,000) vượt giá trị nhập (22,000,000); kế toán xác nhận đúng nghiệp vụ'])),
    K('G', C('Chứng từ đổi ngày hạch toán thì rời kỳ', 'P2', 'Phiếu kế toán PKT-T1 (D5) ngày 30/11/2026 còn sửa được theo quy định.', ['1. Nếu nghiệp vụ cho phép sửa ngày hạch toán phiếu đã duyệt, đổi sang 01/12/2026', '2. Lọc lại sổ kỳ tháng 11'], '',
             ['D5 rời kỳ tháng 11, cuối kỳ có tăng 1,500,000; không cho sửa thì ghi "không áp dụng"'])),
    K('G', C('Dọn dữ liệu đã lập trong lúc test', 'P2', 'Đã chạy xong nhóm Số liệu báo cáo.', ['1. Liệt kê mã chứng từ đã lập (cột Ghi chú)', '2. Xóa / hủy theo đúng quy trình từng màn nếu được phép'], '',
             ['Chứng từ xóa được thì sổ trả lại đúng số; chứng từ không xóa được thì ghi lại số chênh để vòng test sau tính số nền mới'])),
    K('G', C('Hai người xem cùng lúc khi có chứng từ mới', 'P2', 'TK-KT và TK-TCT cùng mở sổ NCC-T01.', ['1. TK-TCT lập và duyệt phiếu kế toán mới cho NCC-T01 (Công ty A)', '2. TK-KT bấm Tìm kiếm lại'], '',
             ['TK-KT thấy ngay bút toán mới, số tổng cập nhật; không cần đăng nhập lại'])),
]

# ================================================================== VIII. PHÂN QUYỀN
PQ = [
    K('S', C('Quyền mức Tổng công ty', 'P0', 'TK-TCT có quyền "%s" mức Tổng công ty.' % QN, ['1. Đăng nhập TK-TCT', '2. ' + MENU, '3. Lọc F0'], F0,
             ['Thấy mục menu; có ô Công ty liệt kê mọi công ty', '7 bút toán, cuối kỳ có 14,300,000; In / Xuất Excel dùng được'])),
    K('S', C('Quyền mức Công ty', 'P0', 'TK-KT có quyền "%s" mức Công ty.' % QN, ['1. Đăng nhập TK-KT', '2. ' + MENU, '3. Lọc F0'], F0,
             ['Thấy mục menu; KHÔNG có ô Công ty', '5 bút toán của Công ty A, cuối kỳ có 27,300,000'])),
    K('S', C('Quyền mức Công ty ở công ty khác', 'P0', 'TK-CTB (Công ty B, mức Công ty).', ['1. Đăng nhập TK-CTB, ' + MENU + ', lọc F0'], F0,
             ['Chỉ B1, B2; đầu kỳ cột nợ 3,000,000; tổng nợ 10,000,000; cuối kỳ cột nợ 13,000,000', 'Không thấy bút toán Công ty A'])),
    K('S', C('Hai vai trò khác mức thì lấy mức rộng hơn', 'P1', 'TK-2Q có 1 vai trò mức Công ty và 1 vai trò mức Tổng công ty.', ['1. Đăng nhập TK-2Q, ' + MENU + ', lọc F0'], F0,
             ['Có ô Công ty; 7 bút toán như TK-TCT'])),
    K('S', C('Không có quyền: ẩn menu', 'P0', 'TK-Z không có quyền "%s".' % QN, ['1. Đăng nhập TK-Z', '2. Mở phân hệ Tài chính > Kế toán công nợ > Nhà cung cấp'], '',
             ['Không có mục "' + TEN + '" trong nhóm Nhà cung cấp'])),
    K('S', C('Không quyền mở bằng đường dẫn', 'P0', 'TK-Z; biết đường dẫn màn.', ['1. Đăng nhập TK-Z', '2. Dán đường dẫn màn vào thanh địa chỉ, nhấn Enter', '3. Mở ô Nhà cung cấp gõ "NCC"', '4. Bấm In, bấm Xuất Excel'], 'Đường dẫn: ' + URL,
             ['Hệ thống báo "' + KQ + '"; ô Tài khoản không có lựa chọn nào; bảng "' + LN + '"', 'Ô Nhà cung cấp không ra kết quả',
              'In / Xuất Excel không ra dữ liệu (báo thiếu ô bắt buộc hoặc không có quyền)', 'Không lộ bất kỳ số liệu công nợ nào'])),
    K('S', C('Bị gỡ quyền khi đang mở màn', 'P0', 'TK-KT đang xem sổ F0.', ['1. Quản trị gỡ quyền "%s" của TK-KT' % QN, '2. TK-KT bấm Tìm kiếm / chuyển trang / Xuất Excel', '3. Đăng nhập lại'], '',
             ['Bước 2: báo "' + KQ + '", không tải thêm số liệu, không tải file', 'Bước 3: không còn mục menu'])),
    K('S', C('Đổi mức Công ty sang Tổng công ty', 'P1', 'TK-KT đang có quyền mức Công ty.', ['1. Quản trị đổi quyền vai trò của TK-KT sang mức Tổng công ty', '2. TK-KT nhấn F5, lọc F0'], F0,
             ['Có ô Công ty; 7 bút toán như TK-TCT', 'Trả quyền về mức cũ sau case'])),
    K('T', C('Đổi công ty đang làm việc', 'P1', 'TK-CT2 mức Công ty ở cả Công ty A và Công ty B, không lập hợp đồng nào.', ['1. Đang làm việc Công ty A, lọc F0', '2. Đổi sang Công ty B, lọc lại'], F0,
             ['Bước 1: 5 bút toán Công ty A', 'Bước 2: chỉ B1, B2 của Công ty B; không còn bút toán Công ty A'])),
    K('G', C('Quyền mức Công ty nhưng chưa gắn công ty', 'P2', 'TK-NC có quyền mức Công ty, hồ sơ chưa gắn công ty, là người lập HDM-B2.', ['1. Đăng nhập TK-NC, ' + MENU + ', lọc F0'], F0,
             ['Chỉ thấy B2 (hợp đồng mình lập); không lỗi trang; không lộ bút toán của công ty khác'])),
    K('G', C('Super Admin', 'P1', 'TK-SA thuộc nhóm Super Admin.', ['1. Đăng nhập TK-SA, ' + MENU + ', lọc F0'], F0,
             ['Có ô Công ty, 7 bút toán như TK-TCT, In / Xuất Excel dùng được'])),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', TK),
    ('SỐ LIỆU BÁO CÁO', SL),
    ('XEM CHI TIẾT CHỨNG TỪ LIÊN KẾT', LK),
    ('XUẤT DANH SÁCH EXCEL', XL),
    ('IN BÁO CÁO', IN),
    ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', RB),
    ('PHÂN QUYỀN', PQ),
]
SECTIONS = sections(GROUPS)

if __name__ == '__main__':
    ids = [(s[0], c[0]) for s in SECTIONS for c in s[2]]
    assert len(ids) == len(set(ids))
    txt = '\n'.join(str(x) for s in SECTIONS for c in s[2] for x in c) + '\n'.join(v for _, v in DESCRIPTION_BLOCK)
    BANNED = [r"`[a-z_]{3,}`", r"\bBE\b", r"\bFE\b", r"\bHTTP\b", r"\b(400|403|404|422)\b", r"localStorage", r"\bAPI\b", r"\bERP\b",
              r"hệ thống cũ", r"[←-⇿☀-➿\U0001F300-\U0001FAFF]"]
    found = {p: len(re.findall(p, txt)) for p in BANNED if re.findall(p, txt)}
    print('!!! CON THUAT NGU:', found) if found else print('OK - sach')
    print(dem(GROUPS))
    tong = sum(len(c) for _, c in GROUPS)
    p0 = sum(1 for _, cs in GROUPS for c in cs if c[1] == 'P0')
    print('P0: %d/%d = %.0f%%' % (p0, tong, 100.0 * p0 / tong))
    print('Nhan so voi TC cu: giu %d, sua %d, them %d (chua tinh %d case chung pt/luu = them)' % (NHAN['G'], NHAN['S'], NHAN['T'], len(PT) + len(LUU)))
    build_chuan(OUT, 'Trang tính1', TEN, MODULE, DESCRIPTION_BLOCK, SECTIONS, loai='bao_cao')
