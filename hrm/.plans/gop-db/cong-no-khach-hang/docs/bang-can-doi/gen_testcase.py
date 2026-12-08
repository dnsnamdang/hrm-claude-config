# -*- coding: utf-8 -*-
"""Testcase "Bảng cân đối phát sinh công nợ khách hàng" — KHUÔN CHUẨN tab "13. DM quốc gia" (skill testcase-documenter,
tc_chuan.build_chuan, loại bao_cao). Mẫu: ../so-chi-tiet/gen_testcase.py (đợt 4).
Case chung (phân trang, lưu bộ lọc) lấy từ _tc_bc_chung.py (bản sao trong thư mục này).
Không có TC cũ cho màn này. Số liệu mẫu đọc trên dev-hrm 08/12/2026 (capture.js).
Chạy: python gen_testcase.py  rồi  python <skill>/assets/check_tc.py "<file>" bao_cao  (phải 0 lỗi)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOPDB, '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402
from _tc_bc_chung import C, sections, dem, pt_chung, luu_chung  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'Bảng cân đối phát sinh công nợ khách hàng'
MODULE = 'Bảng cân đối phát sinh công nợ KH'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)


def L_(*lines):
    return '\n'.join(lines)


MENU = 'Vào phân hệ Tài chính > menu Kế toán công nợ > nhóm Khách hàng > bấm "Bảng cân đối phát sinh công nợ khách hàng"'
MENU_SCT = 'Tài chính > Kế toán công nợ > Khách hàng > Sổ chi tiết công nợ phải thu khách hàng'
LOC = 'Chọn Tài khoản 131 - Phải thu của khách hàng, Thời gian 01/01/2026 - 31/10/2026'
LN = 'Chọn tài khoản và thời gian để xem bảng cân đối.'
QN = 'Xem bảng cân đối phát sinh công nợ khách hàng'
QS = 'Xem sổ chi tiết công nợ phải thu khách hàng'
MSG = 'Vui lòng chọn tài khoản và thời gian'
KND = 'Không có dữ liệu phù hợp bộ lọc.'
BL = 'Tài khoản TK-TCT; đã chọn TK 131, kỳ 01/01/2026 - 31/10/2026, Loại tiền VNĐ (môi trường thử: 3,994 dòng).'
BL_KW = 'Tài khoản TK-TCT; TK 131, kỳ 01/01/2026 - 31/10/2026, VNĐ, ô tìm nhanh "14TQUPCA" (môi trường thử: 9 dòng).'
NEN = 'Đã ghi lại dòng của KH-TEST và dòng Tổng trên TK 131, kỳ 01/01/2026 - 31/10/2026 (số nền).'
MENU_PX = 'Tài chính > Hàng hoá - Dịch vụ - Vận chuyển > Xuất hàng > Phiếu xuất hàng'
MENU_PT = 'Tài chính > Quản lý tiền > Thanh toán tiền mặt > Phiếu thu'
MENU_PC = 'Tài chính > Quản lý tiền > Thanh toán tiền mặt > Phiếu chi'
MENU_PKT = 'Tài chính > Sổ tổng hợp > Phiếu kế toán'
MENU_NH = 'Tài chính > Hàng hoá - Dịch vụ - Vận chuyển > Nhập hàng > Phiếu nhập hàng'
CHI_TIEU = 'Dư nợ đầu kỳ, Dư có đầu kỳ, Phát sinh nợ, Phát sinh có, Dư nợ cuối kỳ, Dư có cuối kỳ'

M = {
    'dv': 'dòng',
    'loc': 'Chọn Tài khoản 131, Thời gian 01/01/2026 - 31/10/2026',
    'nhieu_trang': 'Tài khoản TK-TCT; TK 131 kỳ 01/01/2026 - 31/10/2026 có 3,994 dòng (nhiều trang, 10 dòng mỗi trang).',
    'doi_loc': 'Gõ "14TQUPCA" vào ô tìm nhanh, nhấn Enter',
    'loi_nhac': LN,
    'man_khac': MENU_SCT,
    'tong_ghi_chu': ' khách hàng × loại tiền, không tính dòng Tổng',
}
PT = pt_chung(M)
M['loc'] = LOC
LUU = luu_chung(M)

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Báo cáo chỉ đọc: số dư công nợ của từng khách hàng theo từng loại tiền trên 1 tài khoản — Dư đầu kỳ, Phát sinh, Dư cuối kỳ (Nợ / Có), kèm dòng Tổng mỗi loại tiền; xem theo VNĐ hoặc Ngoại tệ.',
        'Chức năng: Xem bảng cân đối, Tìm kiếm / lọc, In, Xuất Excel; bấm mã khách hàng mở Sổ chi tiết công nợ phải thu khách hàng.',
        'Đường vào: ' + MENU + '.',
    )),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Bút toán đã ghi sổ có gắn khách hàng, trên tài khoản đã chọn và các tài khoản con trực tiếp (131 -> 1311, 1312, 1313), ngày hạch toán đến hết Đến ngày.',
        'Gom thành 1 dòng / khách hàng × loại tiền. Loại tiền VNĐ: chỉ bút toán VNĐ. Ngoại tệ: chỉ bút toán khác VNĐ.',
        'Cột mẫu VNĐ: STT | Mã KH/NCC | Tên KH/NCC | Loại tiền | VNĐ: Dư đầu kỳ (Nợ, Có) | Phát sinh (Nợ, Có) | Dư cuối kỳ (Nợ, Có).',
        'Mẫu Ngoại tệ thêm nhóm Nguyên tệ (6 cột cùng cấu trúc) trước nhóm VNĐ.',
    )),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '-  Bút toán không gắn khách hàng; tài khoản khác; tài khoản cháu (cấp sâu hơn con trực tiếp).',
        '-  Bút toán có ngày hạch toán sau Đến ngày; bút toán trước Từ ngày chỉ vào Dư đầu kỳ.',
        '-  Bút toán khác loại tiền đang chọn; chứng từ chưa hạch toán.',
        '-  Dòng có dư đầu kỳ, phát sinh Nợ, phát sinh Có đều bằng 0 (không hiện).',
        '-  Bút toán ngoài phạm vi quyền của người xem.',
    )),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô Thời gian (bắt buộc) lọc theo NGÀY HẠCH TOÁN: trước Từ ngày -> Dư đầu kỳ; từ Từ ngày đến hết Đến ngày -> Phát sinh.',
        'Mặc định trống; F5 / Làm mới / chuyển sang màn khác rồi quay lại đều về trống.',
    )),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Không phân cấp: dòng Tổng (mỗi loại tiền) ở đầu, rồi danh sách khách hàng × loại tiền phẳng.',
        'Xếp theo Mã KH/NCC (dòng không có mã xếp cuối), rồi loại tiền; phân trang 10 / 20 / 50 / 100 dòng.',
        'Không sắp xếp theo cột, không có tùy chỉnh cột, không có popup chi tiết; mã khách hàng là liên kết sang Sổ chi tiết.',
    )),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '-  Dư đầu kỳ = Tổng Nợ - Tổng Có trước Từ ngày; dương ghi cột Nợ, âm ghi cột Có.',
        '-  Phát sinh = Tổng Nợ và Tổng Có trong kỳ (không bù trừ).',
        '-  Dư cuối kỳ = Dư đầu kỳ + Phát sinh Nợ - Phát sinh Có.',
        '-  Dòng Tổng: Dư Nợ = cộng các dòng đang dư Nợ; Dư Có = cộng các dòng đang dư Có (KHÔNG bù trừ giữa khách hàng); Phát sinh cộng mọi dòng.',
        '-  Ô Số tiền lọc TỪNG bút toán trước khi gom; có Chỉ tiêu thì lọc thêm trên số đã gom.',
    )),
    ('7. Phân quyền cấp', L_(
        'Quyền "%s" — mức: Tổng công ty / Công ty.' % QN,
        '-  Tổng công ty: mọi công ty; có ô Công ty.',
        '-  Công ty: bút toán của công ty đang làm việc + bút toán của hợp đồng do mình tạo; không có ô Công ty.',
        '-  Không có quyền: ẩn mục menu; mở bằng đường dẫn thì báo không có quyền, không có số liệu, không In / Xuất Excel được.',
        'Quyền "%s" (màn khác): có thì Mã KH/NCC là liên kết sang Sổ chi tiết, không có thì là chữ thường.' % QS,
    )),
    ('8. Cách tính các ô thống kê', L_(
        'Chân bảng "Hiển thị a–b / N dòng": N = số dòng khách hàng × loại tiền theo bộ lọc.',
        'Ví dụ môi trường thử (14TQUPCA-2, TK 131, 01/01–31/10/2026): 167,583,599 + 686,725,656 - 632,677,254 = 221,632,001 (bằng Số dư cuối kỳ của Sổ chi tiết).',
        'Dòng Tổng khi lọc "14TQUPCA": Dư đầu kỳ Nợ 2,467,855,759 = tổng 5 khách dư Nợ; Dư đầu kỳ Có 470,872 = 163,072 + 307,800.',
    )),
    ('9. Ghi chú đọc bảng', L_(
        '-  Số dạng 1,234,567.89 (tối đa 2 số lẻ); ô bằng 0 để trống.',
        '-  Dòng Tổng không bù trừ: Dư cuối Nợ của dòng Tổng KHÔNG bằng Dư đầu Nợ + Phát sinh Nợ - Phát sinh Có; chỉ số ròng (Nợ - Có) mới khớp công thức.',
        '-  Ô Số tiền lọc cả từng bút toán: chọn Chỉ tiêu "Dư nợ cuối kỳ" từ 1 tỷ thì số của dòng chỉ còn tính các bút toán từ 1 tỷ trở lên — đúng thiết kế hiện tại.',
        '-  Tải lần đầu TK 131 cả kỳ khá chậm (môi trường thử 15–25 giây); mỗi lần chuyển trang cũng gom lại sổ.',
        'Dữ liệu mẫu: KH-TEST = khách hàng có >= 10 bút toán VNĐ trên TK 131 năm 2026; KH-USD = khách hàng có bút toán USD (môi trường thử 29TPHPTH-203).',
        'TK-TCT (quyền mức Tổng công ty, có quyền Sổ chi tiết), TK-CT (mức Công ty, công ty A), NV-A (mức Công ty, người tạo hợp đồng HD-B ở công ty B), TK-KQ (không có quyền).',
    )),
]

# ================================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn hình từ menu', 'P0', 'Tài khoản TK-TCT đã đăng nhập.', ['1. Đăng nhập', '2. ' + MENU], '',
      ['Tiêu đề trang và tiêu đề bảng "%s", cạnh tiêu đề trang có icon (i)' % TEN,
       'Bảng hiện "' + LN + '", không tự tải số liệu',
       'Nhóm Khách hàng có các mục: Sổ chi tiết công nợ phải thu khách hàng, Bảng cân đối phát sinh công nợ khách hàng, Báo cáo hạn mức công nợ khách hàng, Công nợ đầu kỳ theo khách hàng - hợp đồng, Khai báo hạn mức công nợ KH']),
    C('Bố cục khu vực lọc và các nút', 'P1', 'Tài khoản TK-TCT, chưa đổi Cài đặt bộ lọc.', ['1. Mở màn', '2. Quan sát khung "Bộ lọc danh sách" và hàng nút trên bảng'], '',
      ['Ô tìm nhanh gợi ý "Tìm theo mã hoặc tên khách hàng"; nút Tìm kiếm, Làm mới, Cài đặt bộ lọc, Ẩn tìm kiếm nâng cao',
       'Các ô: Công ty, Phòng ban, Bộ phận, Nhân viên, Tài khoản *, Thời gian *, KH/NCC, Loại tiền (mặc định VNĐ), Chỉ tiêu, Số tiền',
       'Trên bảng: nút In, Xuất Excel; không có nút Thêm / Sửa / Xóa']),
    C('Kiểm tra đủ các cột mẫu VNĐ', 'P0', 'Đang mở màn, Loại tiền VNĐ.', ['1. Đọc tiêu đề bảng từ trái sang phải'], '',
      ['STT | Mã KH/NCC | Tên KH/NCC | Loại tiền | nhóm VNĐ: Dư đầu kỳ (Nợ, Có), Phát sinh (Nợ, Có), Dư cuối kỳ (Nợ, Có)',
       'Tiêu đề 3 tầng; 4 cột đầu gộp dọc']),
    C('Kiểm tra cột mẫu Ngoại tệ', 'P0', 'Đang mở màn.', ['1. Chọn Loại tiền: Ngoại tệ', '2. Đọc tiêu đề bảng'], '',
      ['Có thêm nhóm "Nguyên tệ" gồm Dư đầu kỳ, Phát sinh, Dư cuối kỳ (Nợ, Có) đứng trước nhóm "VNĐ"', 'Bảng có 16 cột']),
    C('Nội dung icon (i) cạnh tiêu đề trang', 'P2', 'Đang mở màn.', ['1. Rê chuột vào icon (i) cạnh tiêu đề trang'], '',
      ['Hiện: "Số dư công nợ của từng khách hàng theo từng loại tiền trên một tài khoản theo dõi công nợ: dư đầu kỳ, phát sinh trong kỳ, dư cuối kỳ. Bấm mã khách hàng để xem sổ chi tiết. Quyền xem theo tổng công ty hoặc công ty (công ty: sổ của công ty mình và các hợp đồng do mình tạo)."']),
    C('Bảng có số liệu: dòng Tổng và dòng khách hàng', 'P0', BL, ['1. Quan sát bảng'], '',
      ['Dòng đầu nền xám, chữ đậm: "Tổng" ở ô gộp 3 cột đầu, Loại tiền VNĐ',
       'Môi trường thử: Tổng Dư đầu kỳ 1,298,852,991,632 / 631,337,703,557; Phát sinh 4,514,286,032,871 / 3,173,198,058,006; Dư cuối kỳ 2,057,059,895,423 / 48,456,632,483',
       'Dòng 1: 0SUBKBR-1 | PT VINFAST AUTOMOBILE INDONESIA | VNĐ | 579,519,082,419 | | 301,263,104,585 | 363,533,137,739 | 517,249,049,265 |',
       'Chân bảng "Hiển thị 1–10 / 3,994 dòng"']),
    C('Không có dòng nào khớp bộ lọc', 'P1', BL, ['1. Gõ "zzzkhongtontai999" vào ô tìm nhanh, nhấn Enter'], '',
      ['Bảng hiện "' + KND + '"', 'Không có dòng Tổng, không có chân bảng và thanh phân trang']),
    C('Không hiện dòng toàn số 0', 'P1', 'Khách hàng KH-ZERO có bút toán trên TK 131 nhưng dư đầu kỳ, phát sinh trong kỳ đều bằng 0.', ['1. ' + LOC, '2. Gõ mã KH-ZERO vào ô tìm nhanh, nhấn Enter'], '',
      ['Không có dòng của KH-ZERO; bảng hiện "' + KND + '"']),
    C('Đang tải dữ liệu', 'P2', 'Tài khoản TK-TCT.', ['1. ' + LOC, '2. Quan sát bảng ngay khi chọn xong'], '',
      ['Bảng hiện biểu tượng xoay và "Đang tải dữ liệu..."', 'Tải xong thì thay bằng số liệu']),
    C('Tiêu đề bảng dính khi cuộn', 'P2', BL, ['1. Đổi Số dòng/trang = 100', '2. Cuộn bảng xuống cuối'], '',
      ['Hàng tiêu đề cột luôn hiện ở trên cùng khung bảng khi cuộn']),
    C('Hiệu năng tải số liệu', 'P1', 'Tài khoản TK-TCT.', ['1. Bấm Làm mới', '2. ' + LOC + ', bấm giờ đến khi bảng hiện số liệu', '3. Sang trang 2, bấm giờ'], '',
      ['Môi trường thử: tải lần đầu khoảng 15–25 giây (TK 131 cả kỳ, 3,994 dòng); không treo màn, không báo lỗi', 'Chuyển trang mất thời gian tương đương (hệ thống gom lại sổ); lọc thêm từ khóa / khách hàng thì nhanh hơn']),
] + PT + [
    C('Dòng Tổng giữ nguyên khi chuyển trang', 'P0', BL, ['1. Ghi lại dòng Tổng ở trang 1', '2. Sang trang 2, trang cuối', '3. Đổi Số dòng/trang = 50'], '',
      ['Dòng Tổng luôn hiện ở đầu mọi trang với cùng giá trị', 'STT trang 2 bắt đầu từ 11']),
    C('Thứ tự dòng', 'P1', BL, ['1. Đọc cột Mã KH/NCC trang 1, trang 2', '2. Bấm » về trang cuối'], '',
      ['Mã KH/NCC tăng dần theo thứ tự chữ (vd 0SUBKBR-1, 11TCAPTH-20, 11TCAPTH-24, …)', 'Dòng không có mã (khách hàng không còn trong danh mục) nằm cuối cùng', 'Cùng khách hàng nhiều loại tiền: các dòng đứng liền nhau']),
]

# ================================================================== II. TÌM KIẾM & LỌC
TK = [
    C('Bấm Tìm kiếm khi thiếu ô bắt buộc', 'P0', 'Đang mở màn, chưa chọn gì.', ['1. Bấm Tìm kiếm'], '',
      ['Viền đỏ và chữ đỏ dưới ô: "Vui lòng chọn tài khoản", "Vui lòng chọn thời gian"', 'Ô KH/NCC không báo đỏ (không bắt buộc)', 'Không tải số liệu; bảng giữ lời nhắc']),
    C('Chữ đỏ tự tắt khi chọn xong ô', 'P1', 'Đang hiện chữ đỏ 2 ô bắt buộc.', ['1. Chọn Tài khoản 131', '2. Chọn Thời gian'], '',
      ['Chọn xong ô nào thì chữ đỏ ô đó biến mất ngay', 'Đủ 2 ô thì bảng tự tải số liệu']),
    C('Thiếu ô bắt buộc khi khung lọc đang thu gọn', 'P2', 'Khung lọc đã bấm "Ẩn tìm kiếm nâng cao", chưa chọn Tài khoản.', ['1. Bấm In'], '',
      ['Thông báo "' + MSG + '"', 'Khung lọc tự mở ra, ô thiếu viền đỏ']),
    C('Ô Tài khoản: danh sách và tài khoản con', 'P0', 'Đang mở màn.', ['1. Mở ô Tài khoản', '2. Chọn 131 - Phải thu của khách hàng, Thời gian 01/01–31/10/2026'], '',
      ['Danh sách dạng "Số hiệu - Tên", chỉ gồm tài khoản theo dõi công nợ đang hoạt động (vd 131, 1311, 1312, 1313, 136…)', 'Chọn 131: số liệu gồm bút toán của 131 và các tài khoản con trực tiếp 1311, 1312, 1313']),
    C('Ô Tài khoản: chọn tài khoản con', 'P1', BL, ['1. Ghi lại dòng 14TQUPCA-2', '2. Chọn Tài khoản 1311, giữ kỳ', '3. So dòng 14TQUPCA-2'], '',
      ['Chỉ còn số của bút toán trên 1311', 'Số của khách nhỏ hơn hoặc bằng khi chọn 131; số dòng ở chân bảng nhỏ hơn hoặc bằng']),
    C('Ô Thời gian: chặn Đến ngày trước Từ ngày', 'P0', 'Đang mở màn.', ['1. Chọn Từ ngày 31/10/2026', '2. Mở lịch Đến ngày, thử chọn hoặc gõ 01/01/2026'], '',
      ['Các ngày trước 31/10/2026 bị mờ, không chọn được', 'Gõ tay 01/01/2026 không được nhận']),
    C('Ô Thời gian: chia đầu kỳ và trong kỳ', 'P0', 'KH-TEST có bút toán ngày 31/01/2026 và 01/02/2026.', ['1. Chọn Thời gian 01/02/2026 - 31/10/2026', '2. Đọc dòng KH-TEST', '3. Đổi Thời gian 01/01/2026 - 31/10/2026, đọc lại'], '',
      ['Bước 2: bút toán ngày 31/01/2026 nằm trong Dư đầu kỳ; bút toán ngày 01/02/2026 nằm trong Phát sinh', 'Bước 3: cả hai nằm trong Phát sinh', 'Dư cuối kỳ ở 2 lần bằng nhau']),
    C('Ô KH/NCC: gõ tối thiểu 2 ký tự', 'P0', 'Đang mở màn.', ['1. Bấm ô KH/NCC, gõ 1 ký tự "1"', '2. Gõ tiếp thành "14TQUPCA-2"'], '',
      ['Bước 1: chưa tìm, nhắc gõ thêm ký tự', 'Bước 2: hiện gợi ý "14TQUPCA-2 - CÔNG TY CỔ PHẦN CƠ KHÍ GIAO THÔNG QUẢNG NINH" (tối đa 20 gợi ý)']),
    C('Ô KH/NCC: tìm theo tên, số điện thoại', 'P1', 'Khách hàng 14TQUPCA-2 có số điện thoại đã khai.', ['1. Gõ một phần tên "CƠ KHÍ GIAO THÔNG"', '2. Xóa, gõ số điện thoại của khách'], '',
      ['Cả 2 lần đều tìm thấy khách hàng 14TQUPCA-2']),
    C('Ô KH/NCC: chọn 1 khách hàng', 'P0', BL, ['1. Chọn KH/NCC 14TQUPCA-2'], '',
      ['Bảng tải lại ngay, chỉ còn 1 dòng 14TQUPCA-2 | 167,583,599 | | 686,725,656 | 632,677,254 | 221,632,001 |', 'Dòng Tổng bằng đúng dòng đó', 'Bấm nút x trong ô: bảng về đủ 3,994 dòng']),
    C('Ô tìm nhanh theo mã khách hàng', 'P0', BL, ['1. Gõ "14TQUPCA" vào ô tìm nhanh, nhấn Enter'], 'Từ khóa: 14TQUPCA',
      ['Chỉ còn khách có mã chứa "14TQUPCA"; chân bảng "Hiển thị 1–9 / 9 dòng"', 'Dòng Tổng tính lại: Dư đầu kỳ 2,467,855,759 / 470,872; Phát sinh 2,275,446,678 / 4,439,718,180; Dư cuối kỳ 303,421,185 / 307,800']),
    C('Ô tìm nhanh theo một phần tên', 'P1', BL, ['1. Gõ "TOYOTA QUẢNG NINH" vào ô tìm nhanh, nhấn Enter'], '',
      ['Chỉ còn khách có tên chứa cụm đó (vd 14TQUPCA-4 CÔNG TY TNHH TOYOTA QUẢNG NINH - CẨM PHẢ)', 'Gõ số điện thoại của khách vào ô tìm nhanh: không ra (ô tìm nhanh chỉ theo mã, tên)']),
    C('Tìm nhanh không phân biệt hoa thường, bỏ khoảng trắng', 'P1', BL, ['1. Gõ "14tqupca", nhấn Enter', '2. Gõ "  14TQUPCA  ", nhấn Enter'], '',
      ['Cả 2 lần ra cùng 9 dòng như khi gõ "14TQUPCA"']),
    C('Tìm nhanh với ký tự đặc biệt', 'P2', BL, ['1. Gõ lần lượt từng chuỗi ở Test data, nhấn Enter'], ['%', '_', "' OR 1=1 --", '<b>abc</b>'],
      ['% và _ được hiểu là ký tự thường: hiện "' + KND + '" nếu không có mã / tên chứa đúng ký tự đó', 'Không báo lỗi hệ thống, không hiện chữ in đậm từ chuỗi đã gõ']),
    C('Giới hạn độ dài ô tìm nhanh', 'P2', BL, ['1. Dán chuỗi 500 ký tự vào ô tìm nhanh, nhấn Enter'], 'Chuỗi "abcde" lặp 100 lần',
      ['Ô nhận đủ chuỗi, không báo lỗi', 'Bảng hiện "' + KND + '", màn không treo']),
    C('Gõ chưa nhấn Enter thì chưa lọc', 'P1', BL, ['1. Gõ "14TQUPCA" vào ô tìm nhanh, không nhấn Enter', '2. Bấm sang trang 2', '3. Bấm Xuất Excel'], '',
      ['Bước 1: bảng chưa đổi', 'Bước 2, 3: vẫn theo bộ lọc đã áp trước đó, chưa tính từ khóa đang gõ dở']),
    C('Xóa từ khóa thì về đầy đủ', 'P1', 'Đang lọc ô tìm nhanh "14TQUPCA" (9 dòng).', ['1. Xóa hết ô tìm nhanh', '2. Nhấn Enter'], '',
      ['Chân bảng về "Hiển thị 1–10 / 3,994 dòng"', 'Dòng Tổng về số ban đầu']),
    C('Ô Chỉ tiêu: danh sách lựa chọn', 'P1', 'Đang mở màn.', ['1. Mở ô Chỉ tiêu'], '',
      ['Có 6 lựa chọn: ' + CHI_TIEU, 'Chọn Chỉ tiêu mà không nhập Số tiền: kết quả không đổi']),
    C('Chỉ tiêu Dư nợ cuối kỳ kết hợp Số tiền', 'P0', BL, ['1. Chọn Chỉ tiêu "Dư nợ cuối kỳ"', '2. Nhập Số tiền từ 1,000,000,000, nhấn Enter'], 'Số tiền từ: 1,000,000,000',
      ['Môi trường thử: còn 62 dòng, mọi dòng có Dư cuối kỳ Nợ từ 1,000,000,000 trở lên', 'Lưu ý: Số tiền lọc cả TỪNG bút toán, nên số của dòng chỉ còn tính các bút toán từ 1,000,000,000 trở lên (vd 0SUBKBR-1 Phát sinh Nợ còn 295,730,179,110 thay vì 301,263,104,585) — đúng thiết kế hiện tại']),
    C('Chỉ tiêu Dư có đầu kỳ', 'P1', BL, ['1. Chọn Chỉ tiêu "Dư có đầu kỳ"', '2. Nhập Số tiền từ 1 đến 200,000, nhấn Enter'], '',
      ['Chỉ còn dòng có Dư đầu kỳ ở cột Có từ 1 đến 200,000 (tính trên các bút toán thỏa khoảng số tiền)']),
    C('Ô Số tiền không chọn Chỉ tiêu', 'P0', BL, ['1. Để trống Chỉ tiêu', '2. Nhập Số tiền từ 1,000,000 đến 5,000,000, nhấn Enter'], ['Số tiền từ: 1,000,000', 'Số tiền đến: 5,000,000'],
      ['Mọi số trên bảng chỉ tính bút toán có số tiền (VNĐ) trong khoảng 1,000,000 - 5,000,000 (kể cả bút toán đầu kỳ)', 'Ô tự thêm dấu phẩy ngăn nghìn khi gõ']),
    C('Ô Số tiền nhập 0 thì không lọc', 'P2', BL, ['1. Nhập Số tiền từ 0, nhấn Enter'], '', ['Kết quả như không nhập Số tiền']),
    C('Ô Loại tiền: Ngoại tệ', 'P0', BL, ['1. Chọn Loại tiền: Ngoại tệ'], '',
      ['Bảng tải lại ngay, có thêm nhóm Nguyên tệ', 'Chỉ còn dòng loại tiền khác VNĐ; môi trường thử: 1 dòng 29TPHPTH-203 | KHÁCH KHÔNG RÕ | USD', 'Dòng Tổng ghi USD']),
    C('Ô Loại tiền bấm x xóa', 'P2', BL, ['1. Chọn Ngoại tệ', '2. Bấm nút x ở ô Loại tiền'], '', ['Số liệu và cột như mẫu VNĐ']),
    C('Ô Công ty (quyền Tổng công ty)', 'P1', 'TK-TCT; TK 131 có bút toán ở nhiều công ty.', ['1. ' + LOC, '2. Chọn Công ty: CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT'], '',
      ['Chỉ còn số của bút toán ghi cho công ty đã chọn; dòng Tổng tính lại', 'Icon ổ khóa cạnh nhãn bật / tắt hiện cả công ty đã khóa']),
    C('Ô Phòng ban / Bộ phận', 'P1', BL, ['1. Chọn Phòng ban: PHÒNG THIẾT BỊ Ô TÔ 2', '2. Chọn thêm một Bộ phận của phòng đó'], '',
      ['Chỉ còn số của bút toán ghi cho phòng ban / bộ phận đó', 'Danh sách Bộ phận chỉ gồm bộ phận thuộc phòng đã chọn']),
    C('Ô Nhân viên lọc theo người tạo hợp đồng', 'P1', BL, ['1. Chọn Nhân viên: Cao Xuân Khang'], '',
      ['Chỉ còn số của bút toán thuộc hợp đồng do Cao Xuân Khang tạo', 'Bút toán không gắn hợp đồng không được tính']),
    C('Kết hợp nhiều điều kiện', 'P1', BL, ['1. Gõ "14TQUPCA" ô tìm nhanh, chọn Chỉ tiêu "Dư nợ cuối kỳ", Số tiền từ 10,000,000, nhấn Enter'], '',
      ['Chỉ còn dòng thỏa ĐỒNG THỜI các điều kiện', 'Trở về trang 1, chân bảng và dòng Tổng tính lại']),
    C('Bấm Làm mới', 'P0', 'Đang lọc nhiều ô, Loại tiền Ngoại tệ.', ['1. Bấm Làm mới'], '',
      ['Mọi ô về trống, Loại tiền về VNĐ, chữ đỏ ẩn', 'Bảng về lời nhắc "' + LN + '"']),
    C('Ẩn / mở khu vực lọc', 'P2', 'Đang mở màn.', ['1. Bấm "Ẩn tìm kiếm nâng cao"', '2. Bấm lại nút'], '',
      ['Bước 1: các ô lọc thu gọn, ô tìm nhanh vẫn hiện', 'Bước 2: các ô lọc hiện lại, giữ giá trị']),
    C('Cài đặt bộ lọc: ẩn ô và đóng không lưu', 'P2', 'Đang mở màn.', ['1. Bấm Cài đặt bộ lọc', '2. Bỏ tích "Chỉ tiêu", bấm Đóng', '3. Mở lại, bỏ tích "Chỉ tiêu", bấm Lưu'], '',
      ['Cửa sổ "Cài đặt bộ lọc" liệt kê 7 mục: Công ty / Phòng ban / Bộ phận / Nhân viên, Tài khoản, Thời gian, KH/NCC, Loại tiền, Chỉ tiêu, Số tiền',
       'Bước 2: ô Chỉ tiêu vẫn hiện', 'Bước 3: ô Chỉ tiêu ẩn; giữ sau khi tải lại trang (lưu theo người dùng)']),
] + LUU

# ================================================================== III. SỐ LIỆU BÁO CÁO
SL = [
    C('Dư cuối kỳ của dòng = đầu kỳ + nợ - có', 'P0', BL_KW, ['1. Đọc dòng 14TQUPCA-2'], '',
      ['Dư đầu kỳ Nợ 167,583,599 + Phát sinh Nợ 686,725,656 - Phát sinh Có 632,677,254 = 221,632,001', 'Đúng số ở cột Dư cuối kỳ Nợ']),
    C('Dư đầu kỳ âm ghi cột Có', 'P0', BL_KW, ['1. Đọc dòng 14TQUPCA-181'], '',
      ['Dư đầu kỳ: cột Nợ trống, cột Có 163,072', 'Dư cuối kỳ: -163,072 + 160,637,992 - 90,652,136 = 69,822,784, ghi ở cột Nợ']),
    C('Dư bằng 0 thì để trống', 'P1', BL_KW, ['1. Đọc dòng 14TQUPCA-150 và 14TQUPCA-193'], '',
      ['Phát sinh Nợ = Phát sinh Có nên cả 2 ô Dư cuối kỳ để trống (không in "0")', 'Dư đầu kỳ bằng 0 cũng để trống']),
    C('Dòng Tổng cộng dư Nợ và dư Có riêng', 'P0', BL_KW, ['1. Cộng cột Dư đầu kỳ Nợ của 9 dòng', '2. Cộng cột Dư đầu kỳ Có', '3. So với dòng Tổng'], '',
      ['Dư đầu kỳ Nợ: 8,657,280 + 2,282,349,589 + 167,583,599 + 5,131,375 + 4,133,916 = 2,467,855,759', 'Dư đầu kỳ Có: 163,072 + 307,800 = 470,872', 'Hai số đúng bằng dòng Tổng (không bù trừ giữa khách hàng)']),
    C('Dòng Tổng: số ròng khớp công thức', 'P0', BL, ['1. Đọc dòng Tổng', '2. Tính (Dư đầu Nợ - Dư đầu Có) + Phát sinh Nợ - Phát sinh Có', '3. Tính Dư cuối Nợ - Dư cuối Có'], '',
      ['Môi trường thử: (1,298,852,991,632 - 631,337,703,557) + 4,514,286,032,871 - 3,173,198,058,006 = 2,008,603,262,940', '2,057,059,895,423 - 48,456,632,483 = 2,008,603,262,940 — hai số bằng nhau']),
    C('Phát sinh trên dòng Tổng = cộng mọi trang', 'P0', BL, ['1. Xuất Excel', '2. Cộng cột VNĐ - Phát sinh Nợ, Phát sinh Có của 3,994 dòng'], '',
      ['Tổng cột Nợ = 4,514,286,032,871; tổng cột Có = 3,173,198,058,006 (bằng dòng Tổng)']),
    C('Dư đầu kỳ = Dư cuối kỳ kỳ trước', 'P0', 'Biết Dư cuối kỳ của KH-TEST kỳ 01/01/2026 - 31/01/2026 là X.',
      ['1. Chọn Thời gian 01/02/2026 - 31/10/2026', '2. Đọc Dư đầu kỳ của KH-TEST'], '', ['Dư đầu kỳ = X, đúng cột Nợ / Có']),
    C('Khớp với Sổ chi tiết công nợ phải thu khách hàng', 'P0', 'Cùng TK 131, kỳ 01/01/2026 - 31/10/2026, Loại tiền VNĐ.',
      ['1. Đọc dòng 14TQUPCA-2 trên bảng cân đối', '2. Vào ' + MENU_SCT + ', lọc cùng tài khoản, kỳ, khách hàng 14TQUPCA-2', '3. So 3 dòng tổng'], '',
      ['Số dư đầu kỳ 167,583,599; Tổng phát sinh 686,725,656 / 632,677,254; Số dư cuối kỳ 221,632,001 — trùng với dòng trên bảng cân đối']),
    C('Mẫu Ngoại tệ: số nguyên tệ và quy đổi', 'P0', 'KH-USD (môi trường thử 29TPHPTH-203).', ['1. ' + LOC + ', Loại tiền Ngoại tệ', '2. Đọc dòng KH-USD'], '',
      ['Nguyên tệ: Dư đầu kỳ Có 2,948,733.45; Phát sinh 256,050 / 37,895,482.17; Dư cuối kỳ Có 40,588,165.62 (= 2,948,733.45 + 37,895,482.17 - 256,050)',
       'VNĐ: Dư đầu kỳ Có 76,847,670,420; Phát sinh 6,339,143,250 / 982,720,762,406; Dư cuối kỳ Có 1,053,229,289,576']),
    C('Mẫu Ngoại tệ: dòng Tổng theo từng loại tiền', 'P1', 'Có khách hàng phát sinh 2 loại ngoại tệ (USD, EURO) trên TK 131 trong kỳ.', ['1. Chọn Loại tiền Ngoại tệ', '2. Đọc các dòng Tổng'], '',
      ['Mỗi loại tiền 1 dòng Tổng ở đầu bảng', 'Khách có 2 loại tiền ra 2 dòng liền nhau']),
    C('Định dạng số', 'P1', BL, ['1. Quan sát các cột số'], '',
      ['Dấu phẩy ngăn nghìn, dấu chấm thập phân, tối đa 2 số lẻ (vd 2,948,733.45)', 'Số căn phải; ô bằng 0 để trống']),
    C('Chỉ bút toán có gắn khách hàng', 'P1', 'Phiếu kế toán PKT-TEST ghi TK 131 nhưng không gắn khách hàng.', ['1. ' + LOC, '2. Xuất Excel, cộng cột Phát sinh'], '',
      ['Số của PKT-TEST không có trong bảng cân đối']),
    C('Dòng khách hàng không còn trong danh mục', 'P2', BL, ['1. Bấm » về trang cuối'], '',
      ['Môi trường thử: các dòng 3991–3994 có số nhưng Mã KH/NCC, Tên KH/NCC để trống', 'Số của các dòng này vẫn được cộng vào dòng Tổng']),
    C('Lập phiếu thu thì số giảm đúng', 'P0', NEN + '\nCó quyền lập và hạch toán phiếu thu.',
      ['1. Vào ' + MENU_PT + ', lập phiếu thu cho KH-TEST 5,000,000, ngày 15/10/2026, hạch toán', '2. Quay lại bảng cân đối, lọc như số nền'], 'Số tiền: 5,000,000',
      ['Dòng KH-TEST: Phát sinh Có tăng 5,000,000; Dư cuối kỳ (ròng) giảm 5,000,000; Dư đầu kỳ không đổi', 'Dòng Tổng: Phát sinh Có tăng 5,000,000']),
    C('Lập phiếu xuất hàng thì số tăng đúng', 'P0', NEN + '\nKH-TEST có hợp đồng bán hàng còn hàng chờ xuất.',
      ['1. Vào ' + MENU_PX + ', lập và hạch toán phiếu xuất hàng cho KH-TEST, ngày 16/10/2026', '2. Quay lại bảng cân đối'], '',
      ['Dòng KH-TEST: Phát sinh Nợ tăng đúng giá trị phiếu (gồm thuế); nếu phiếu có giảm giá thì Phát sinh Có tăng phần giảm giá', 'Dư cuối kỳ thay đổi tương ứng']),
    C('Khách hàng mới phát sinh lần đầu', 'P1', 'KH-MOI chưa có bút toán nào trên TK 131.', ['1. Lập và hạch toán phiếu xuất hàng cho KH-MOI, ngày 20/10/2026', '2. Xem bảng cân đối kỳ 01/01/2026 - 31/10/2026'], '',
      ['Có thêm dòng KH-MOI đúng vị trí theo mã; Dư đầu kỳ trống, Phát sinh Nợ = giá trị phiếu, Dư cuối kỳ Nợ = giá trị phiếu', 'Chân bảng tăng 1 dòng']),
    C('Chứng từ có ngày hạch toán sau Đến ngày không được tính', 'P1', NEN, ['1. Lập phiếu thu cho KH-TEST ngày 05/11/2026, hạch toán', '2. Xem bảng cân đối kỳ 01/01/2026 - 31/10/2026', '3. Đổi Đến ngày thành 30/11/2026'], '',
      ['Bước 2: số không đổi', 'Bước 3: Phát sinh Có của KH-TEST có thêm số của phiếu thu']),
    C('Chứng từ chưa hạch toán không được tính', 'P1', NEN, ['1. Lập phiếu thu cho KH-TEST nhưng chưa hạch toán', '2. Xem lại bảng cân đối'], '', ['Số của KH-TEST không đổi']),
]

# ================================================================== IV. XUẤT DANH SÁCH EXCEL
XL = [
    C('Xuất Excel khi thiếu ô bắt buộc', 'P0', 'Đang mở màn, chưa chọn Tài khoản.', ['1. Bấm Xuất Excel'], '',
      ['Thông báo "' + MSG + '"', 'Không tải file; ô thiếu viền đỏ']),
    C('Xuất Excel thành công', 'P0', BL, ['1. Bấm Xuất Excel', '2. Quan sát nút và thông báo'], '',
      ['Không có cửa sổ chọn cột, tải ngay', 'Trong lúc xuất nút bị khóa, cạnh nút hiện tiến độ ("Đang chuẩn bị dữ liệu…", "Đã tải … dòng…", "Đang dựng file … dòng…")',
       'Thông báo "Xuất Excel thành công"; file tên "bang_can_doi_phat_sinh_cong_no_khach_hang.xlsx"']),
    C('Cấu trúc file', 'P1', BL, ['1. Xuất Excel', '2. Mở file'], '',
      ['Sheet "Bang can doi cong no KH"; dòng tiêu đề "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ KHÁCH HÀNG", ngay dưới "Từ ngày 01/01/2026 đến ngày 31/10/2026"',
       'Hàng tên cột: STT, Mã KH/NCC, Tên KH/NCC, Loại tiền, VNĐ - Dư đầu kỳ Nợ, VNĐ - Dư đầu kỳ Có, VNĐ - Phát sinh Nợ, VNĐ - Phát sinh Có, VNĐ - Dư cuối kỳ Nợ, VNĐ - Dư cuối kỳ Có',
       'Dòng Tổng (chữ "Tổng" ở cột Tên KH/NCC) đứng trước các dòng khách hàng; cuối file có "Ngày ..., tháng ..., năm ..." và "Người lập"']),
    C('Xuất lấy mọi trang', 'P0', BL + ' Đang ở trang 1, 10 dòng/trang.', ['1. Xuất Excel', '2. Đếm số dòng khách hàng'], '',
      ['File có đủ 3,994 dòng (STT 1–3,994), không chỉ 10 dòng trang đang xem', 'Dòng Tổng trong file bằng trên màn']),
    C('Xuất theo bộ lọc đã áp', 'P0', BL, ['1. Gõ "14TQUPCA" ô tìm nhanh, nhấn Enter', '2. Xuất Excel'], '',
      ['File chỉ có 9 dòng khớp "14TQUPCA"', 'Dòng Tổng trong file bằng dòng Tổng trên màn sau lọc']),
    C('Xuất mẫu Ngoại tệ', 'P1', 'Đang xem TK 131, Loại tiền Ngoại tệ.', ['1. Xuất Excel', '2. Mở file'], '',
      ['Có thêm 6 cột "Nguyên tệ - Dư đầu kỳ Nợ" … "Nguyên tệ - Dư cuối kỳ Có" trước nhóm VNĐ', 'Số nguyên tệ có tối đa 2 số lẻ (vd 2,948,733.45)']),
    C('Xuất khi không có dòng nào', 'P2', 'Đang lọc ra "' + KND + '"', ['1. Bấm Xuất Excel'], '',
      ['Thông báo "Không có dữ liệu để xuất"', 'Không tải file']),
    C('Định dạng số và tiếng Việt trong file', 'P1', BL, ['1. Mở file', '2. Bấm vào 1 ô số tiền, xem thanh công thức', '3. Chọn cả cột VNĐ - Phát sinh Nợ, xem tổng ở thanh trạng thái'], '',
      ['Ô số tiền là kiểu SỐ, hiển thị 1,234,567, không cảnh báo "số lưu dạng chữ"', 'Tổng cột = 2 lần Phát sinh Nợ của dòng Tổng (vì dòng Tổng cũng nằm trong cột)', 'Tên khách hàng tiếng Việt có dấu hiển thị đúng']),
    C('Bấm Xuất Excel liên tục', 'P2', BL, ['1. Bấm Xuất Excel 3 lần thật nhanh'], '', ['Chỉ tải 1 file (nút khóa trong lúc đang xuất)']),
]

# ================================================================== V. IN BÁO CÁO
IN = [
    C('In khi thiếu ô bắt buộc', 'P0', 'Đang mở màn, chưa chọn Tài khoản.', ['1. Bấm In'], '', ['Thông báo "' + MSG + '"', 'Không mở cửa sổ xem trước']),
    C('Mở cửa sổ xem trước bản in', 'P0', BL_KW, ['1. Bấm In'], '',
      ['Cửa sổ "Xem trước bảng cân đối phát sinh công nợ khách hàng" có nút In, nút x',
       'Bản in khổ ngang: tiêu đề công ty của người in, "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ KHÁCH HÀNG"',
       'Khối thông tin: Công ty : Tất cả; Phòng ban : Tất cả; KH/NCC : Tất cả; Tài khoản : 131 - Phải thu của khách hàng; Loại tiền : VNĐ; Thời gian : Từ 01/01/2026 đến 31/10/2026']),
    C('Nội dung bảng in', 'P0', BL_KW, ['1. Bấm In', '2. Cuộn bản xem trước đến cuối'], '',
      ['Cùng cột với màn hình; dòng Tổng in đậm ở đầu, chữ "Tổng" căn giữa ô gộp 3 cột', 'Có đủ 9 dòng', 'Cuối bản in: "Ngày … tháng … năm …" (ngày in), chỗ ký Người lập, Kế toán trưởng (Ký, họ tên)']),
    C('In theo bộ lọc đã áp', 'P1', BL, ['1. Chọn KH/NCC 14TQUPCA-2', '2. Bấm In'], '', ['Khối thông tin KH/NCC : 14TQUPCA-2 - CÔNG TY CỔ PHẦN CƠ KHÍ GIAO THÔNG QUẢNG NINH', 'Chỉ in 1 dòng như trên màn']),
    C('In mẫu Ngoại tệ', 'P2', 'Đang xem TK 131, Loại tiền Ngoại tệ.', ['1. Bấm In'], '', ['Loại tiền : Ngoại tệ; bảng in có cả nhóm Nguyên tệ và VNĐ như màn hình']),
    C('In quá 2.000 dòng', 'P1', BL, ['1. Bấm In'], '',
      ['Cửa sổ chỉ hiện: "Danh sách có 3,994 dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài."', 'Không in được']),
    C('Bấm In trong cửa sổ và đóng', 'P2', 'Đang mở cửa sổ xem trước.', ['1. Bấm In', '2. Hủy hộp in của trình duyệt', '3. Bấm x'], '',
      ['Bước 1: mở hộp in của trình duyệt với đúng nội dung xem trước', 'Bước 3: cửa sổ đóng, màn giữ nguyên bộ lọc, trang']),
]

# ================================================================== VI. RÀNG BUỘC
RB = [
    C('Bấm mã khách hàng mở Sổ chi tiết', 'P0', BL + ' TK-TCT có quyền "%s".' % QS, ['1. Bấm mã 0SUBKBR-1 ở dòng 1'], '',
      ['Mở tab mới màn "Sổ chi tiết công nợ phải thu khách hàng"', 'Bộ lọc điền sẵn: Tài khoản 131, Khách hàng 0SUBKBR-1, Thời gian 01/01/2026 - 31/10/2026, Loại tiền VNĐ; bảng tự tải',
       'Sổ chi tiết: Số dư đầu kỳ 579,519,082,419; Tổng phát sinh 301,263,104,585 / 363,533,137,739; Số dư cuối kỳ 517,249,049,265 — bằng dòng trên bảng cân đối', 'Bảng cân đối ở tab cũ giữ nguyên']),
    C('Link mã khách hàng mang bộ lọc đã áp', 'P1', BL, ['1. Chọn Phòng ban PHÒNG THIẾT BỊ Ô TÔ 2, nhập Số tiền từ 1,000,000, nhấn Enter', '2. Gõ thêm Số tiền đến 2,000,000 nhưng KHÔNG nhấn Enter', '3. Bấm mã khách hàng ở dòng 1'], '',
      ['Sổ chi tiết mở với Phòng ban PHÒNG THIẾT BỊ Ô TÔ 2, Số tiền từ 1,000,000, không có Số tiền đến (ô gõ dở không truyền sang)', 'Số dư cuối kỳ trên sổ chi tiết bằng dòng trên bảng cân đối']),
    C('Bấm mã khách hàng dòng ngoại tệ', 'P1', 'Đang xem Loại tiền Ngoại tệ, dòng 29TPHPTH-203 USD.', ['1. Bấm mã 29TPHPTH-203'], '',
      ['Sổ chi tiết mở với Loại tiền = Ngoại tệ, hiện bút toán USD của khách']),
    C('Không có quyền Sổ chi tiết thì mã là chữ thường', 'P1', 'TK-X có quyền "%s" nhưng không có quyền "%s".' % (QN, QS), ['1. Đăng nhập TK-X, ' + LOC, '2. Rê chuột / bấm vào mã khách hàng'], '',
      ['Mã KH/NCC hiện chữ thường, không gạch chân, bấm không mở gì']),
    C('Màn dùng chung khung với Bảng cân đối công nợ nhân viên', 'P2', 'Có quyền 2 màn.', ['1. Mở Tài chính > Kế toán công nợ > Nhân viên > Bảng cân đối phát sinh công nợ nhân viên', '2. So bố cục cột Dư đầu kỳ / Phát sinh / Dư cuối kỳ, Chỉ tiêu, In, Xuất Excel'], '',
      ['Cùng cách tính dư đầu kỳ / phát sinh / dư cuối kỳ và cùng khuôn In / Excel']),
    C('Sửa hạch toán chứng từ thì số cập nhật', 'P1', NEN + '\nCó phiếu kế toán bù trừ công nợ của KH-TEST chưa khóa sổ.', ['1. Vào ' + MENU_PKT + ', sửa số tiền phiếu kế toán đó tăng 1,000,000, hạch toán lại', '2. Tải lại bảng cân đối'], '',
      ['Phát sinh và Dư cuối kỳ của KH-TEST thay đổi đúng 1,000,000']),
    C('Phiếu nhập hàng trả lại ghi có công nợ', 'P1', NEN, ['1. Vào ' + MENU_NH + ', lập và hạch toán phiếu nhập hàng khách KH-TEST trả lại', '2. Tải lại bảng cân đối'], '',
      ['Phát sinh Có của KH-TEST tăng đúng giá trị phiếu', 'Dư cuối kỳ giảm tương ứng']),
    C('Phiếu chi trả lại tiền khách ghi nợ', 'P2', NEN, ['1. Vào ' + MENU_PC + ', lập và hạch toán phiếu chi trả lại tiền cho KH-TEST 500,000', '2. Tải lại bảng cân đối'], '',
      ['Phát sinh Nợ của KH-TEST tăng 500,000', 'Dư cuối kỳ (ròng) tăng 500,000']),
]

# ================================================================== VII. PHÂN QUYỀN
PQ = [
    C('Quyền mức Tổng công ty', 'P0', 'TK-TCT có quyền "%s" mức Tổng công ty; TK 131 có bút toán ở công ty A và B.' % QN, ['1. ' + MENU, '2. ' + LOC], '',
      ['Thấy mục menu, mở được màn', 'Có ô Công ty', 'Số liệu gồm bút toán của cả công ty A và B']),
    C('Quyền mức Công ty', 'P0', 'TK-CT có quyền mức Công ty, đang làm việc công ty A; KH-TEST có bút toán ở công ty A và B.', ['1. Đăng nhập TK-CT', '2. ' + MENU, '3. ' + LOC + ', chọn KH/NCC KH-TEST'], '',
      ['Không có ô Công ty', 'Dòng KH-TEST chỉ tính bút toán ghi cho công ty A', 'Dòng Tổng chỉ tính bút toán công ty A']),
    C('Mức Công ty thấy thêm hợp đồng do mình tạo', 'P0', 'NV-A quyền mức Công ty, làm việc công ty A, là người tạo hợp đồng HD-B có bút toán ghi cho công ty B.', ['1. Đăng nhập NV-A', '2. Lọc khách hàng của HD-B'], '',
      ['Số của khách gồm bút toán công ty A và bút toán của HD-B (công ty B)', 'Không tính bút toán công ty B của hợp đồng người khác tạo']),
    C('Không có quyền thì ẩn menu', 'P0', 'TK-KQ không có quyền "%s".' % QN, ['1. Đăng nhập TK-KQ', '2. Mở phân hệ Tài chính > Kế toán công nợ > Khách hàng'], '',
      ['Không có mục "Bảng cân đối phát sinh công nợ khách hàng"']),
    C('Mở đường dẫn trực tiếp khi không có quyền', 'P0', 'TK-KQ biết đường dẫn màn.', ['1. Đăng nhập TK-KQ', '2. Dán đường dẫn màn vào thanh địa chỉ, nhấn Enter', '3. Thử chọn bộ lọc, bấm In, Xuất Excel'], 'Đường dẫn: <địa chỉ hệ thống>/finance/customer-debt-balances',
      ['Hệ thống báo "Bạn không có quyền thực hiện thao tác này"', 'Không có số liệu; In, Xuất Excel không ra kết quả', 'Không hiện ô Công ty']),
    C('Đổi quyền trong lúc đang xem', 'P1', 'TK-TCT đang xem bảng cân đối có bút toán công ty A và B.', ['1. Quản trị đổi quyền TK-TCT sang mức Công ty (công ty A)', '2. Ở màn đang mở, bấm Tìm kiếm', '3. Nhấn F5, lọc lại'], '',
      ['Bước 2: số liệu thu về phạm vi mức Công ty', 'Bước 3: ô Công ty biến mất', 'Không lúc nào hiện số ngoài phạm vi mới']),
    C('Đổi công ty đang làm việc', 'P1', 'TK-CT quyền mức Công ty ở cả công ty A và B.', ['1. Đang làm việc công ty A, xem bảng cân đối', '2. Đổi sang công ty B, xem lại'], '',
      ['Sau khi đổi: chỉ tính bút toán công ty B (và hợp đồng do mình tạo)', 'Không còn số của công ty A']),
    C('Người có 2 vai trò khác mức', 'P2', 'TK-Y có 1 vai trò mức Công ty và 1 vai trò mức Tổng công ty.', ['1. Đăng nhập TK-Y', '2. Mở màn, ' + LOC[0].lower() + LOC[1:]], '',
      ['Áp mức lớn hơn (Tổng công ty): có ô Công ty, thấy mọi công ty']),
    C('Phạm vi áp cho In và Excel', 'P1', 'TK-CT quyền mức Công ty.', ['1. ' + LOC + ', gõ "14TQUPCA" ô tìm nhanh', '2. Bấm In, Xuất Excel'], '',
      ['Bản in ghi Công ty : Tất cả nhưng chỉ có số trong phạm vi quyền', 'File Excel cùng số dòng và dòng Tổng như màn']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', TK),
    ('SỐ LIỆU BÁO CÁO', SL),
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
              r"[←-⇿☀-➿\U0001F300-\U0001FAFF]"]
    found = {p: len(re.findall(p, txt)) for p in BANNED if re.findall(p, txt)}
    print('!!! CON THUAT NGU:', found) if found else print('OK - sach')
    print(dem(GROUPS))
    p0 = sum(1 for _, cs in GROUPS for c in cs if c[1] == 'P0')
    print('P0: %d/%d = %.0f%%' % (p0, sum(len(c) for _, c in GROUPS), 100.0 * p0 / sum(len(c) for _, c in GROUPS)))
    build_chuan(OUT, 'Trang tính1', TEN, MODULE, DESCRIPTION_BLOCK, SECTIONS, loai='bao_cao')
