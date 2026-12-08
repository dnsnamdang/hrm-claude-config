# -*- coding: utf-8 -*-
"""Testcase "Bảng cân đối phát sinh công nợ nhân viên" — KHUÔN CHUẨN tab "13. DM quốc gia" (skill testcase-documenter,
tc_chuan.build_chuan, loại bao_cao). Mẫu: cong-no-khach-hang/docs/bang-can-doi/gen_testcase.py (cùng đợt).

Có TC cũ (khuôn cũ, đối chiếu chéo 2 hệ thống): ../testcase/gen_testcase_bang-can-doi-cong-no-nv.py, bản chép ở
gen_testcase_v1.py (KHÔNG chạy, KHÔNG sửa). Bản này giữ các case nghiệp vụ, bỏ phần đối chiếu hệ thống cũ, sửa theo code
develop 08/12/2026:
  - quyền: 1 quyền "Xem bảng cân đối phát sinh công nợ nhân viên" có 2 mức (Tổng công ty / Công ty), không còn 2 tên quyền;
  - thứ tự dòng: theo bút toán sớm nhất của dòng (#12069), KHÔNG theo mã nhân viên;
  - bản in: dòng "Thời gian : Từ … đến …" (1 dòng), có "Mẫu";
  - các case "Xem chi tiết (bấm mã nhân viên)" xếp vào nhóm Ràng buộc với chức năng khác (khuôn 7 nhóm).
Đếm giữ / sửa / thêm / bỏ: biến NGUON ở cuối mỗi case ('giu' / 'sua' / 'them'); case bỏ liệt kê ở BO.
Số liệu "môi trường thử" đọc trên dev-hrm 08/12/2026 (capture.js).
Chạy: python gen_testcase.py  rồi  python <skill>/assets/check_tc.py "<file>" bao_cao  (phải 0 lỗi)
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(GOPDB, '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402
from _tc_bc_chung import C as C0, sections, dem  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'Bảng cân đối phát sinh công nợ nhân viên'
MODULE = 'Bảng cân đối phát sinh công nợ NV'
OUT = os.path.join(HERE, 'testcase - %s.xlsx' % TEN)
DEM = {'giu': 0, 'sua': 0, 'them': 0}


def L_(*lines):
    return '\n'.join(lines)


def C(func, prio, pre, steps, data, exp, nguon):
    """1 case; bước tự đánh số; nguon = 'giu' / 'sua' (lấy từ TC cũ) / 'them' (mới)."""
    DEM[nguon] += 1
    steps = [steps] if isinstance(steps, str) else steps
    return C0(func, prio, pre, ['%d. %s' % (i, s) for i, s in enumerate(steps, 1)], data, exp)


# ------------------------------------------------------------------ đường bấm, tên quyền, câu chữ trên màn
MENU = 'phân hệ Tài chính > Kế toán công nợ > nhóm "Nhân viên" > "Bảng cân đối phát sinh công nợ nhân viên"'
SCT = 'phân hệ Tài chính > Kế toán công nợ > nhóm "Nhân viên" > "Sổ chi tiết công nợ nhân viên"'
PKT = 'phân hệ Tài chính > Sổ tổng hợp > "Phiếu kế toán"'
QN = 'Xem bảng cân đối phát sinh công nợ nhân viên'
QS = 'Xem sổ chi tiết công nợ nhân viên'
TK = '141 - Tạm ứng'
KY = '01/10/2026 – 31/10/2026'
EMPTY = 'Không có dữ liệu phù hợp bộ lọc.'
NHAC = 'Chọn tài khoản và thời gian để xem bảng cân đối.'
MSG = 'Vui lòng chọn tài khoản và thời gian'
KHONG_QUYEN = 'Bạn không có quyền thực hiện thao tác này'
LOC = 'Tài khoản = ' + TK + ', Thời gian = ' + KY
DUYET = 'bấm "Lưu và duyệt" > "Duyệt" (ghi sổ)'
TIEU_DE_VND = ('STT, Mã nhân viên, Tên nhân viên, Loại tiền, rồi nhóm "VNĐ" gồm Dư đầu kỳ (Nợ, Có), Phát sinh (Nợ, Có), '
               'Dư cuối kỳ (Nợ, Có)')
# Dữ liệu thật môi trường thử (dev-hrm 08/12/2026)
BL = 'TK-ALL; Tài khoản 3348 - Phải trả người lao động khác, Thời gian 01/01/2026 – 31/10/2026, Mẫu VNĐ (môi trường thử: 225 dòng).'

DU_LIEU = L_(
    'Dữ liệu mẫu dùng xuyên suốt (môi trường khác thì ghi mã thật vào cột Ghi chú):',
    '- TK-ALL: quyền "' + QN + '" mức Tổng công ty + quyền "' + QS + '" mức Tổng công ty.',
    '- TK-CTY: thuộc công ty TPE, quyền "' + QN + '" mức Công ty + quyền "' + QS + '" mức Công ty.',
    '- TK-BC: chỉ có quyền "' + QN + '" mức Tổng công ty (không có quyền Sổ chi tiết). TK-Z: không có quyền nào của 2 màn. TK-KT: lập và duyệt được Phiếu kế toán.',
    '- Phòng PB-TEST (công ty TPE) chỉ có 2 nhân viên NV-A, NV-E, chưa có bút toán nào trên tài khoản 141 và các tài khoản con.',
    '- NV-B (công ty TPE) chưa có bút toán 141. NV-C thuộc công ty B (khác TPE).',
    '- Số liệu lập bằng Phiếu kế toán (' + PKT + '): mỗi phiếu 2 dòng định khoản, dòng 1411 chọn đối tượng Nhân viên; Lưu và duyệt = ghi sổ.',
)

DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng', L_(
        'Kế toán xem SỐ DƯ CÔNG NỢ của từng nhân viên theo từng loại tiền trên một tài khoản theo dõi công nợ (141 Tạm ứng, '
        '1388, 334, 3348…): dư đầu kỳ, phát sinh trong kỳ, dư cuối kỳ (Nợ / Có), kèm dòng Tổng mỗi loại tiền; bấm mã nhân viên mở '
        'Sổ chi tiết công nợ nhân viên cùng bộ lọc. Màn CHỈ XEM.',
        'Đường vào: ' + MENU + '.',
        'Chức năng: Tìm nhanh, Tìm kiếm nâng cao (bộ lọc), Làm mới, Cài đặt bộ lọc, phân trang, In, Xuất Excel, bấm mã nhân viên sang Sổ chi tiết.',
        DU_LIEU,
    )),
    ('2. Đối tượng được tính / hiển thị', L_(
        'Mọi bút toán trên sổ CÓ GẮN NHÂN VIÊN, thuộc tài khoản đang chọn hoặc tài khoản CON TRỰC TIẾP của nó, có ngày hạch toán '
        'tới hết "Đến ngày" (kể cả trước "Từ ngày").',
        'Chứng từ sinh bút toán công nợ nhân viên: Phiếu chi (chi tạm ứng, chi thu nhập nhân viên), Phiếu ủy nhiệm chi, Phiếu thu '
        '(thu hoàn ứng), Phiếu kế toán (dòng định khoản chọn đối tượng Nhân viên), hạch toán chuyến xe (tạm ứng vận chuyển 1411)…',
        'Chỉ bút toán ĐÃ GHI SỔ mới lên bảng.',
        '1 dòng = 1 nhân viên x 1 loại tiền. Ô Loại tiền trống = mọi loại tiền; ô Mẫu chỉ đổi cột, không lọc.',
        'Phạm vi xem theo mức quyền "' + QN + '":',
        '- Mức Tổng công ty: mọi công ty; khu vực lọc có ô Công ty.',
        '- Mức Công ty: bút toán của nhân viên thuộc công ty đang làm việc của người xem (theo công ty ghi trên bút toán), CỘNG '
        'bút toán công nợ của chính người xem; không có ô Công ty.',
    )),
    ('3. Đối tượng bị ẩn / không tính', L_(
        '- Bút toán KHÔNG gắn nhân viên.',
        '- Bút toán của tài khoản CHÁU trở xuống (vd chọn 334 thì lấy 334, 3341, 3348 nhưng KHÔNG lấy 33481).',
        '- Bút toán có ngày hạch toán SAU "Đến ngày".',
        '- Chứng từ chưa ghi sổ: Phiếu kế toán Lưu nháp, phiếu chi / phiếu thu chờ duyệt hoặc đã Hủy phiếu.',
        '- Bút toán ngoài phạm vi quyền; không có quyền thì không xem được gì.',
        '- Nhân viên có số dư bằng 0 và không phát sinh VẪN hiện (cả dòng để trống).',
    )),
    ('4. Bộ lọc thời gian áp dụng cho', L_(
        'Ô "Thời gian" (Từ - Đến, BẮT BUỘC) xét NGÀY HẠCH TOÁN của bút toán, không xét ngày tạo phiếu:',
        '- Ngày hạch toán TRƯỚC "Từ ngày": cộng vào Dư đầu kỳ.',
        '- Từ "Từ ngày" tới hết "Đến ngày" (tính cả 2 đầu mút): cộng vào Phát sinh Nợ / Có.',
        '- SAU "Đến ngày": không tính.',
        'Đổi kỳ sang tháng sau thì phát sinh tháng trước chuyển thành Dư đầu kỳ.',
    )),
    ('5. Cấu trúc dữ liệu / cây phân cấp', L_(
        'Bảng phẳng, không có cây. Tiêu đề 3 tầng.',
        '- Mẫu VNĐ (mặc định): ' + TIEU_DE_VND + '.',
        '- Mẫu Ngoại tệ: thêm nhóm "Nguyên tệ" (6 cột cùng cấu trúc) TRƯỚC nhóm "VNĐ"; nhóm Nguyên tệ chỉ có số ở dòng khác VNĐ.',
        'Dòng "Tổng": mỗi loại tiền 1 dòng, đặt ĐẦU bảng, chữ "Tổng" căn giữa ô gộp 3 cột đầu, hiện ở mọi trang, tính trên TOÀN BỘ dòng khớp bộ lọc.',
        'Thứ tự cố định: dòng có bút toán SỚM NHẤT (ngày hạch toán, rồi thời điểm ghi sổ) đứng trước, rồi loại tiền — không xếp theo mã nhân viên. Không bấm tiêu đề để sắp xếp.',
    )),
    ('6. Quy tắc cộng dồn / deduplicate', L_(
        '- Cộng TẤT CẢ bút toán của 1 nhân viên x 1 loại tiền trên tài khoản chọn + tài khoản con trực tiếp thành 1 dòng.',
        '- Dư đầu kỳ ròng = tổng Nợ - tổng Có trước "Từ ngày"; dương hiện cột Nợ, âm hiện cột Có (giá trị tuyệt đối).',
        '- Phát sinh Nợ / Có = tổng Nợ / tổng Có trong kỳ, hiện thẳng (không bù trừ).',
        '- Dư cuối kỳ ròng = Dư đầu kỳ ròng + Phát sinh Nợ - Phát sinh Có; tách Nợ / Có theo dấu.',
        '- Tính cho cả số nguyên tệ và số quy đổi VNĐ, MỌI loại tiền.',
        '- Dòng Tổng: dư đầu / dư cuối = cộng số RÒNG các dòng rồi tách theo dấu tổng (nhân viên dư Nợ và nhân viên dư Có bù trừ nhau); phát sinh = cộng thẳng.',
    )),
    ('7. Phân quyền cấp', L_(
        'Quyền "' + QN + '" — mức: Tổng công ty / Công ty.',
        '- Tổng công ty: xem mọi công ty, có ô Công ty.',
        '- Công ty: xem nhân viên công ty đang làm việc + công nợ của chính mình.',
        '- Không có quyền: mục menu VẪN hiện nhưng mở ra báo "' + KHONG_QUYEN + '", không xem / In / Xuất được.',
        '- Bấm mã nhân viên sang Sổ chi tiết cần thêm quyền "' + QS + '"; không có thì mã nhân viên là chữ thường.',
    )),
    ('8. Cách tính các ô thống kê', L_(
        'Ví dụ NV-A, tài khoản 141, kỳ 01/10/2026 – 31/10/2026: trước kỳ tạm ứng 8,000,000 và hoàn ứng 1,500,000; trong kỳ tạm ứng '
        '5,000,000 và thanh toán tạm ứng 2,300,000:',
        '- Dư đầu kỳ Nợ = 8,000,000 - 1,500,000 = 6,500,000.',
        '- Phát sinh Nợ 5,000,000; Phát sinh Có 2,300,000.',
        '- Dư cuối kỳ Nợ = 6,500,000 + 5,000,000 - 2,300,000 = 9,200,000.',
        'Chân bảng "Hiển thị a–b / N dòng": N = số dòng nhân viên x loại tiền khớp bộ lọc (KHÔNG đếm dòng Tổng). Mặc định 10 dòng/trang, chọn 10 / 20 / 50 / 100.',
        'Ô "Chỉ tiêu" + "Số tiền từ / đến": lọc trên số VNĐ ĐÃ CỘNG của dòng; Số tiền từ / đến CÒN lọc từng bút toán theo số VNĐ '
        'trước khi cộng. Số tiền = 0 coi như bỏ trống.',
        'Môi trường thử (TK 3348, 01/01–31/10/2026): dòng Tổng VNĐ Dư đầu kỳ Có 5,148,209,519; Phát sinh 26,685,531,911 / 23,740,816,254; '
        'Dư cuối kỳ Có 2,203,493,862 (= -5,148,209,519 + 26,685,531,911 - 23,740,816,254).',
    )),
    ('9. Ghi chú đọc bảng', L_(
        '- Số chuẩn 1,234,567.89 (tối đa 2 số lẻ), ô bằng 0 để TRỐNG.',
        '- Ô Mẫu chỉ đổi cột hiển thị, không tải lại; In / Xuất Excel / link mã nhân viên phải theo Mẫu đang hiện trên màn (xem nhóm In).',
        '- Ô Số tiền lọc cả từng bút toán: số của dòng chỉ còn tính các bút toán trong khoảng — đúng thiết kế hiện tại.',
        '- Tải lần đầu TK 3348 cả 10 tháng khoảng 10–13 giây (môi trường thử); mỗi lần chuyển trang hệ thống cũng gom lại sổ.',
        '- Ngày lập chứng từ mẫu phải nằm trong kỳ chưa khoá sổ; nếu kỳ 10/2026 đã khoá thì dời toàn bộ ngày sang kỳ mở và giữ nguyên số tiền.',
        'Cột KQ thực tế, DNS check để trống cho tester điền.',
    )),
]

# =============================================================== I. HIỂN THỊ TRANG & TRUY CẬP
G1 = [
    C('Mở màn hình từ menu', 'P0', 'TK-ALL đã đăng nhập.',
      ['Đăng nhập TK-ALL', 'Vào ' + MENU, 'Đọc tiêu đề, các nút, khu vực tìm kiếm và bảng'], '',
      ['Tiêu đề "' + TEN + '", cạnh tiêu đề có biểu tượng chữ i; rê chuột hiện "Số dư công nợ của từng nhân viên theo từng loại tiền trên một tài khoản theo dõi công nợ: dư đầu kỳ, phát sinh trong kỳ, dư cuối kỳ. Bấm mã nhân viên để xem sổ chi tiết. Quyền xem theo tổng công ty hoặc công ty (công ty: nhân viên công ty mình và công nợ của chính mình)."',
       'Có 2 nút In, Xuất Excel; khu vực tìm kiếm có ô tìm nhanh, nút Tìm kiếm, Làm mới, Ẩn tìm kiếm nâng cao, Cài đặt bộ lọc',
       'Các ô: Công ty, Phòng ban, Bộ phận, Nhân viên, Tài khoản *, Thời gian *, Loại tiền, Mẫu (mặc định "VNĐ"), Chỉ tiêu, Số tiền',
       'Bảng chưa tải số liệu, hiện "' + NHAC + '"; không có chân bảng phân trang'], 'giu'),
    C('Tiêu đề bảng mẫu VNĐ', 'P0', 'Đã chọn ' + LOC + ', Mẫu VNĐ.',
      ['Đọc tiêu đề bảng từ trái sang phải, cả 3 tầng'], 'Mẫu: VNĐ',
      ['Đúng thứ tự: ' + TIEU_DE_VND, 'Không có nhóm "Nguyên tệ"', '4 cột đầu gộp dọc 3 tầng'], 'sua'),
    C('Tiêu đề bảng mẫu Ngoại tệ', 'P0', 'Đang xem mẫu VNĐ với ' + LOC + '.',
      ['Ô Mẫu chọn "Ngoại tệ"', 'Đọc tiêu đề bảng và quan sát biểu tượng tải'], 'Mẫu: Ngoại tệ',
      ['Thêm nhóm "Nguyên tệ" 6 cột (Dư đầu kỳ Nợ / Có, Phát sinh Nợ / Có, Dư cuối kỳ Nợ / Có) đứng TRƯỚC nhóm "VNĐ"',
       'Đổi Mẫu chỉ đổi cột hiển thị, KHÔNG tải lại dữ liệu; tổng N dưới bảng giữ nguyên',
       'Dòng VNĐ: 6 ô nhóm Nguyên tệ để trống'], 'giu'),
    C('Dòng dữ liệu khớp chứng từ đã ghi sổ', 'P0',
      'NV-A đã có 4 Phiếu kế toán ghi sổ như mục 8 (8,000,000 ngày 15/09, 1,500,000 ngày 25/09, 5,000,000 ngày 05/10, 2,300,000 ngày 20/10/2026).',
      ['Chọn ' + LOC, 'Gõ mã NV-A vào ô tìm nhanh, nhấn Enter', 'Đọc dòng của NV-A'],
      ['Tài khoản: ' + TK, 'Thời gian: ' + KY],
      ['1 dòng: Mã, Tên của NV-A, Loại tiền "VNĐ"',
       'Dư đầu kỳ Nợ 6,500,000, Dư đầu kỳ Có trống; Phát sinh Nợ 5,000,000, Phát sinh Có 2,300,000; Dư cuối kỳ Nợ 9,200,000, Dư cuối kỳ Có trống'], 'giu'),
    C('Định dạng số và ô bằng 0', 'P1', 'NV-K có phiếu kế toán USD Nợ 1411 20.5 USD tỷ giá 26,000 ngày 09/10/2026; không có số dư đầu kỳ.',
      ['Chọn ' + LOC + ', Mẫu Ngoại tệ', 'Đọc các ô số của NV-K'], '',
      ['Nguyên tệ Phát sinh Nợ "20.5"; VNĐ Phát sinh Nợ "533,000" (dấu phẩy ngăn nghìn, tối đa 2 số lẻ)',
       'Ô bằng 0 để TRỐNG (không in 0, không in "-")'], 'sua'),
    C('Nhân viên có 2 loại tiền hiện 2 dòng riêng', 'P1',
      'NV-B có phiếu kế toán VNĐ Nợ 1411 1,000,000 ngày 08/10/2026 và các phiếu USD ở nhóm III.',
      ['Chọn ' + LOC + ', Mẫu Ngoại tệ', 'Tìm nhanh mã NV-B'], '',
      ['2 dòng cùng mã NV-B: 1 dòng VNĐ, 1 dòng USD; mỗi dòng có STT riêng, số không lẫn sang nhau',
       'Thứ tự 2 dòng theo bút toán sớm nhất của từng dòng (dòng USD có bút toán 20/09 đứng trước dòng VNĐ có bút toán 08/10)'], 'sua'),
    C('Nhân viên số dư 0, không phát sinh vẫn hiện', 'P2',
      'NV-G có tạm ứng 3,000,000 và hoàn ứng đủ 3,000,000 trước 01/10/2026, không có bút toán trong kỳ.',
      ['Chọn ' + LOC, 'Tìm nhanh mã NV-G'], '',
      ['Vẫn có dòng NV-G, cả 6 ô số để trống',
       'Môi trường thử (TK 3348): dòng 12310416 Đặng Đình Sửng có Dư cuối kỳ bằng 0 vẫn hiện, 2 ô Dư cuối kỳ trống'], 'sua'),
    C('Dòng Tổng ở đầu bảng, mỗi loại tiền 1 dòng', 'P0', BL,
      ['Đọc các dòng đầu bảng', 'Sang trang 2, đọc lại'], '',
      ['Trên cùng là 2 dòng "Tổng" (in đậm, nền xám, chữ "Tổng" căn giữa ô gộp 3 cột), cột Loại tiền ghi VNĐ / USD; KHÔNG có STT, không đếm vào N',
       'Môi trường thử: Tổng VNĐ Dư đầu kỳ Có 5,148,209,519; Phát sinh Nợ 26,685,531,911, Có 23,740,816,254; Dư cuối kỳ Có 2,203,493,862. Tổng USD (mẫu VNĐ): Phát sinh Nợ / Có 2,570,540',
       'Sang trang 2 các dòng Tổng vẫn ở đầu, số KHÔNG đổi'], 'sua'),
    C('Chưa chọn đủ ô bắt buộc thì không tải', 'P0', 'Vừa mở màn, chưa chọn gì.',
      ['Chỉ chọn Tài khoản = ' + TK, 'Quan sát bảng', 'Chọn thêm Thời gian = ' + KY], '',
      ['Bước 2: bảng vẫn hiện "' + NHAC + '", không tải, không báo lỗi',
       'Bước 3: bảng tự tải ngay (không cần bấm Tìm kiếm), có chân bảng "Hiển thị 1–10 / N dòng"'], 'giu'),
    C('Không có dữ liệu khớp bộ lọc', 'P1', 'Tài khoản 1388 không có bút toán gắn nhân viên trong phạm vi.',
      ['Chọn Tài khoản 1388, Thời gian ' + KY, 'Quan sát bảng'], 'Tài khoản: 1388',
      ['Bảng hiện "' + EMPTY + '", không có dòng Tổng, không có chân bảng phân trang',
       'Nút In, Xuất Excel vẫn hiện; không báo lỗi'], 'giu'),
    C('Phân trang: mặc định, chuyển trang, STT liên tục', 'P0', BL,
      ['Đọc chân bảng', 'Bấm › rồi ‹', 'Bấm » rồi «', 'Quan sát STT và trạng thái nút'], '',
      ['Mặc định 10 dòng/trang, "Hiển thị 1–10 / 225 dòng" (môi trường thử)',
       '› sang trang 2 "Hiển thị 11–20 / N dòng", STT bắt đầu 11; » tới trang cuối "Hiển thị 221–225 / 225 dòng", STT dòng cuối = N',
       'Ở trang 1 nút « và ‹ mờ; ở trang cuối nút › và » mờ',
       'Dữ liệu các trang không lặp, không thiếu (cộng số dòng mọi trang = N)'], 'giu'),
    C('Đổi số dòng mỗi trang thì về trang 1', 'P1', 'Đang ở trang 3, 10 dòng/trang.',
      ['Ô "Số dòng/trang" chọn 50', 'Đọc chân bảng'], 'Số dòng/trang: 50',
      ['Ô chọn có 10, 20, 50, 100', 'Về trang 1, hiện tối đa 50 dòng, "Hiển thị 1–50 / N dòng"; N không đổi; dòng Tổng không đổi'], 'giu'),
    C('Thứ tự dòng theo bút toán sớm nhất', 'P1', BL,
      ['Đọc cột Mã nhân viên và Tên nhân viên trang 1', 'Bấm mã 2 dòng đầu, xem ngày hạch toán bút toán đầu tiên ở Sổ chi tiết',
       'Bấm tiêu đề cột Mã nhân viên, Tên nhân viên'], '',
      ['Mã nhân viên KHÔNG xếp tăng dần (môi trường thử trang 1: 10710030, 12110292, 12210320, 32010778, …)',
       'Dòng có bút toán sớm nhất đứng trước; cùng ngày thì bút toán ghi sổ trước đứng trước',
       'Bấm tiêu đề không đổi thứ tự (không có sắp xếp theo cột)'], 'sua'),
    C('Tiêu đề bảng dính khi cuộn', 'P2', 'Chọn 100 dòng/trang.',
      ['Cuộn bảng xuống cuối', 'Cuộn ngang sang nhóm VNĐ (mẫu Ngoại tệ)'], '',
      ['Tiêu đề 3 tầng luôn hiện trên cùng khi cuộn dọc', 'Cuộn ngang trong khung bảng, trang không vỡ bố cục'], 'giu'),
    C('Mở lại màn bằng đường dẫn đã lưu', 'P2', 'Đã lưu dấu trang màn này; đường dẫn có thêm tham số lạ do sửa tay.',
      ['Dán đường dẫn đã lưu lên thanh địa chỉ, Enter', 'Dán đường dẫn đã thêm tham số lạ, Enter'], '',
      ['Cả 2 lần mở đúng màn ở trạng thái mặc định (chưa chọn Tài khoản, Thời gian), không lỗi',
       'Tham số lạ bị bỏ qua, không lọc ngầm, không lộ thêm dữ liệu'], 'giu'),
]

# =============================================================== II. TÌM KIẾM & LỌC DANH SÁCH
TKL = [
    C('Tìm nhanh theo mã nhân viên', 'P0', BL,
      ['Gõ "10710030" vào ô tìm nhanh (chưa nhấn gì)', 'Nhấn Enter', 'Gõ một phần mã "107100", bấm Tìm kiếm'], 'Từ khóa: 10710030',
      ['Placeholder "Tìm theo mã hoặc tên nhân viên"', 'Đang gõ bảng chưa đổi; nhấn Enter mới lọc',
       'Môi trường thử: còn 1 dòng 10710030 Lê Đình Hướng; dòng Tổng VNĐ = đúng số dòng đó (Dư đầu kỳ Có 10,259,600; Phát sinh Có 22,815,340; Dư cuối kỳ Có 33,074,940)',
       'Tìm một phần mã ra mọi nhân viên có mã chứa chuỗi'], 'giu'),
    C('Tìm nhanh theo tên, không phân biệt hoa thường', 'P1', 'NV-A tên "Nguyễn Văn An" (ghi tên thật vào Ghi chú).',
      ['Gõ "nguyễn văn" bấm Tìm kiếm', 'Gõ "NGUYỄN VĂN" bấm Tìm kiếm', 'Gõ "   Nguyễn Văn   " bấm Tìm kiếm'],
      ['nguyễn văn', 'NGUYỄN VĂN', '"   Nguyễn Văn   "'],
      ['Cả 3 lần ra CÙNG tập dòng, đều chứa NV-A', 'Khoảng trắng 2 đầu bị bỏ qua'], 'giu'),
    C('Tìm với từ khóa không tồn tại, ký tự đặc biệt, chuỗi dài', 'P2', 'Đã chọn ' + LOC + '.',
      ['Gõ "zzzkhongco999", Enter', 'Gõ "%_\'\\", Enter', 'Dán chuỗi 500 ký tự, Enter'],
      ['zzzkhongco999', '%_\'\\', '"abcde" lặp 100 lần'],
      ['Cả 3 lần: "' + EMPTY + '", không báo lỗi hệ thống, không treo',
       'Ký tự % và _ được tìm đúng nghĩa chữ, không ra toàn bộ danh sách'], 'giu'),
    C('Xóa từ khóa thì danh sách quay lại đầy đủ', 'P1', 'Đang tìm theo mã NV-A; khi chưa tìm có N dòng.',
      ['Xóa hết ô tìm nhanh', 'Nhấn Enter'], '',
      ['Chân bảng quay lại "Hiển thị 1–10 / N dòng", về trang 1, dòng Tổng như trước khi tìm'], 'giu'),
    C('Thiếu Tài khoản hoặc Thời gian khi bấm Tìm kiếm', 'P0', 'Vừa bấm Làm mới; khu vực tìm kiếm nâng cao đang ẩn.',
      ['Bấm Tìm kiếm', 'Chọn Tài khoản = ' + TK, 'Chọn Thời gian = ' + KY], '',
      ['Bước 1: khu vực tìm kiếm nâng cao tự mở; ô Tài khoản viền đỏ, dưới ô báo "Vui lòng chọn tài khoản", dưới ô Thời gian "Vui lòng chọn thời gian"; bảng không tải',
       'Chọn xong ô nào thì chữ đỏ ô đó tự tắt; đủ 2 ô thì bảng tự tải'], 'sua'),
    C('Danh sách Tài khoản chỉ gồm tài khoản theo dõi công nợ', 'P1', 'Đang ở màn hình.',
      ['Mở ô Tài khoản', 'Gõ "141"'], 'Từ khóa: 141',
      ['Mỗi mục dạng "số hiệu - tên" (vd "' + TK + '", "1411 - Tạm ứng ngắn hạn")',
       'Chỉ có tài khoản theo dõi công nợ đang hoạt động; không có tài khoản đã khóa'], 'sua'),
    C('Tài khoản cha lấy cả tài khoản con trực tiếp', 'P0',
      'NV-A có bút toán ghi sổ trên 1411 (tài khoản con của 141); không có bút toán ghi thẳng 141.',
      ['Chọn ' + LOC + ', tìm nhanh NV-A, ghi số', 'Đổi Tài khoản = 1411, ghi số'], ['Tài khoản: 141 rồi 1411'],
      ['Chọn 141 và chọn 1411 ra CÙNG số cho NV-A (bút toán 1411 được tính vào 141)',
       '1 nhân viên vẫn chỉ 1 dòng / loại tiền, không tách theo tài khoản con'], 'sua'),
    C('Không lấy tài khoản cháu', 'P0', 'Có nhân viên có bút toán trên 33481 (cháu của 334, con của 3348).',
      ['Chọn Tài khoản 3348, Thời gian 01/01/2026 – 31/10/2026, ghi N và dòng Tổng', 'Đổi Tài khoản = 334, ghi lại'], ['Tài khoản: 3348 rồi 334'],
      ['Chọn 3348: có bút toán 33481 (con trực tiếp)',
       'Chọn 334: KHÔNG tính bút toán 33481 (cháu) - số khác bước 1, có thể "' + EMPTY + '"'], 'sua'),
    C('Lọc theo Loại tiền', 'P1', 'NV-B có dòng VNĐ và dòng USD trên 141 trong kỳ.',
      ['Chọn ' + LOC, 'Mở ô Loại tiền, chọn USD', 'Xóa Loại tiền'], 'Loại tiền: USD',
      ['Ô Loại tiền liệt kê danh mục tiền tệ đang hoạt động (VNĐ, USD, EURO, JPY…)',
       'Chọn là lọc ngay; chỉ còn dòng USD, chỉ còn dòng "Tổng" USD',
       'Xóa Loại tiền thì về đủ các loại tiền'], 'sua'),
    C('Đổi Mẫu không lọc dữ liệu', 'P1', 'Đã chọn ' + LOC + ', có cả dòng VNĐ và USD.',
      ['Ghi N và số dòng mỗi loại tiền', 'Đổi Mẫu VNĐ sang Ngoại tệ rồi về VNĐ'], 'Mẫu: Ngoại tệ / VNĐ',
      ['N, các dòng và dòng Tổng không đổi; chỉ thêm / bớt nhóm cột Nguyên tệ',
       'Mẫu VNĐ vẫn hiện dòng USD (số quy đổi VNĐ)'], 'giu'),
    C('Lọc theo Công ty / Phòng ban / Bộ phận', 'P0', 'Đăng nhập TK-ALL. Phòng PB-TEST chỉ có NV-A, NV-E.',
      ['Chọn ' + LOC, 'Ô Công ty chọn TPE', 'Ô Phòng ban chọn PB-TEST', 'Đổi Công ty sang công ty B'], '',
      ['Mỗi ô chọn xong là lọc ngay',
       'Phòng ban = PB-TEST: chỉ còn NV-A, NV-E; dòng Tổng chỉ cộng 2 người',
       'Phòng ban, Bộ phận chỉ liệt kê đơn vị thuộc cấp trên đang chọn; đổi Công ty thì Phòng ban, Bộ phận, Nhân viên tự xóa'], 'giu'),
    C('Lọc theo Nhân viên', 'P1', 'Đang lọc ' + LOC + '.',
      ['Ô Nhân viên chọn NV-A', 'Đổi sang NV-B'], 'Nhân viên: NV-A / NV-B',
      ['Chỉ còn dòng của nhân viên chọn (NV-B có 2 dòng VNĐ, USD)', 'Dòng Tổng bằng đúng số của nhân viên đó'], 'giu'),
    C('Lọc phòng ban theo phòng ghi trên bút toán', 'P1',
      'NV-D chuyển từ phòng P1 sang phòng P2 ngày 01/10/2026; tạm ứng 4,000,000 ngày 20/09 (lúc ở P1) và 2,000,000 ngày 10/10 (ở P2).',
      ['Chọn ' + LOC + ', Phòng ban = P1, tìm NV-D', 'Đổi Phòng ban = P2', 'Bỏ Phòng ban'], '',
      ['P1: dòng NV-D chỉ có Dư đầu kỳ Nợ 4,000,000', 'P2: dòng NV-D chỉ có Phát sinh Nợ 2,000,000',
       'Bỏ lọc: 1 dòng NV-D đủ cả 2 bút toán, Dư cuối kỳ Nợ 6,000,000'], 'sua'),
    C('Chỉ tiêu Dư nợ cuối kỳ / Dư có cuối kỳ', 'P0',
      'Đã có số liệu PB-TEST như nhóm III: NV-A Dư cuối kỳ Nợ 9,200,000; NV-E Dư cuối kỳ Có 1,500,000.',
      ['Chọn ' + LOC + ', Phòng ban PB-TEST', 'Chỉ tiêu = "Dư nợ cuối kỳ", Số tiền từ 1,000,000, bấm Tìm kiếm', 'Đổi Chỉ tiêu = "Dư có cuối kỳ"'],
      ['Chỉ tiêu: Dư nợ cuối kỳ / Dư có cuối kỳ', 'Số tiền từ: 1,000,000'],
      ['Danh sách Chỉ tiêu: Dư nợ đầu kỳ, Dư có đầu kỳ, Phát sinh nợ, Phát sinh có, Dư nợ cuối kỳ, Dư có cuối kỳ',
       'Dư nợ cuối kỳ từ 1,000,000: chỉ NV-A', 'Dư có cuối kỳ từ 1,000,000: chỉ NV-E'], 'sua'),
    C('Chỉ tiêu Dư nợ cuối kỳ trên dữ liệu thật', 'P1', BL,
      ['Chọn Chỉ tiêu "Dư nợ cuối kỳ"', 'Nhập Số tiền từ 50,000,000, nhấn Enter'], 'Số tiền từ: 50,000,000',
      ['Môi trường thử: còn 7 dòng, mỗi dòng Dư cuối kỳ Nợ từ 50,000,000 trở lên (vd 12010277: 256,065,565)',
       'Dòng Tổng VNĐ: Dư đầu kỳ Có 115,109,721; Phát sinh 1,378,360,363 / 240,153,067; Dư cuối kỳ Nợ 1,023,097,575',
       'Số của từng dòng chỉ còn tính bút toán từ 50,000,000 trở lên (Số tiền lọc cả từng bút toán)'], 'them'),
    C('Chỉ tiêu Phát sinh nợ / Phát sinh có với khoảng tiền', 'P1', 'Số liệu PB-TEST như trên (NV-A PS Nợ 5,000,000, PS Có 2,300,000; NV-E PS Nợ 2,000,000, PS Có 3,500,000).',
      ['Phòng ban PB-TEST, Chỉ tiêu "Phát sinh nợ", Số tiền từ 3,000,000, Enter', 'Đổi Chỉ tiêu "Phát sinh có", Số tiền đến 3,000,000, xóa Số tiền từ, Enter'],
      ['Số tiền từ: 3,000,000', 'Số tiền đến: 3,000,000'],
      ['Lần 1: chỉ NV-A (NV-E chỉ còn khoản Có 3,500,000 nên Phát sinh nợ = 0)',
       'Lần 2: cả NV-A (Phát sinh Có 2,300,000) và NV-E: khoản Có 3,500,000 của NV-E bị loại ngay từ bút toán vì lớn hơn 3,000,000, nên Phát sinh Có của NV-E = 0, vẫn thỏa "không quá 3,000,000"'], 'sua'),
    C('Số tiền lọc từng bút toán trước khi cộng', 'P0', 'Số liệu NV-A, NV-E như nhóm III. Chưa chọn Chỉ tiêu.',
      ['Phòng ban PB-TEST, ' + LOC, 'Số tiền từ 3,000,000, bấm Tìm kiếm', 'Đọc dòng NV-A, NV-E'], 'Số tiền từ: 3,000,000',
      ['Chỉ bút toán từ 3,000,000 trở lên được cộng:',
       'NV-A: Dư đầu kỳ Nợ 8,000,000 (bỏ khoản hoàn ứng 1,500,000), Phát sinh Nợ 5,000,000, Phát sinh Có trống (bỏ 2,300,000), Dư cuối kỳ Nợ 13,000,000',
       'NV-E: chỉ còn Phát sinh Có 3,500,000, Dư cuối kỳ Có 3,500,000'], 'sua'),
    C('Chọn Chỉ tiêu nhưng bỏ trống số tiền, nhập số tiền bằng 0', 'P2', 'Đang lọc PB-TEST.',
      ['Chọn Chỉ tiêu "Dư nợ cuối kỳ", không nhập số tiền', 'Nhập Số tiền từ 0, Enter'], ['Chỉ tiêu: Dư nợ cuối kỳ', 'Số tiền từ: 0'],
      ['Cả 2 lần không lọc gì: vẫn đủ NV-A, NV-E (Số tiền 0 coi như bỏ trống)'], 'sua'),
    C('Số tiền từ lớn hơn Số tiền đến', 'P2', 'Đang lọc ' + LOC + '.',
      ['Số tiền từ 5,000,000, Số tiền đến 1,000,000, bấm Tìm kiếm'], ['Số tiền từ: 5,000,000', 'Số tiền đến: 1,000,000'],
      ['Bảng "' + EMPTY + '", không báo lỗi hệ thống', 'Ô Số tiền chỉ nhận số, gõ chữ không được'], 'giu'),
    C('Ô gõ chờ Enter, ô chọn lọc ngay', 'P1', 'Đã chọn ' + LOC + '.',
      ['Gõ Số tiền từ 2,000,000 (chưa Enter), quan sát', 'Chọn Loại tiền VNĐ, quan sát', 'Nhấn Enter ở ô Số tiền'], '',
      ['Gõ Số tiền chưa lọc', 'Chọn Loại tiền lọc ngay, lúc này Số tiền gõ dở CŨNG được áp',
       'Lưu ý: chọn lại 1 ô chọn bất kỳ là áp toàn bộ ô đang có trên khung lọc'], 'giu'),
    C('Lọc kết hợp nhiều điều kiện', 'P0', 'TK-ALL; có dữ liệu PB-TEST.',
      ['Chọn ' + LOC + ', Công ty TPE, Phòng ban PB-TEST, Loại tiền VNĐ, Chỉ tiêu "Dư nợ cuối kỳ", Số tiền từ 1,000,000', 'Bấm Tìm kiếm'], '',
      ['Chỉ còn NV-A, mọi dòng thỏa ĐỒNG THỜI các điều kiện; "Hiển thị 1–1 / 1 dòng"', 'Dòng Tổng VNĐ = đúng số của NV-A'], 'sua'),
    C('Đổi bộ lọc khi đang ở trang giữa thì về trang 1', 'P1', 'Đang ở trang 3.',
      ['Chọn Loại tiền VNĐ'], '', ['Bảng về trang 1, N cập nhật theo bộ lọc mới'], 'giu'),
    C('Làm mới', 'P0', 'Đang lọc nhiều ô, Mẫu Ngoại tệ, đang có chữ đỏ ở ô bắt buộc.',
      ['Bấm Làm mới', 'Quan sát các ô, bảng'], '',
      ['Mọi ô lọc và ô tìm nhanh xóa trắng; Mẫu về "VNĐ" (bảng bỏ nhóm Nguyên tệ); chữ đỏ tắt',
       'Bảng về "' + NHAC + '"'], 'sua'),
    C('Ẩn / hiện tìm kiếm nâng cao', 'P2', 'Đang ở màn hình.',
      ['Bấm "Ẩn tìm kiếm nâng cao"', 'Bấm "Tìm kiếm nâng cao"'], '',
      ['Khối ô lọc ẩn đi, nút đổi chữ thành "Tìm kiếm nâng cao"; bấm lại thì hiện, giá trị đã chọn còn nguyên'], 'giu'),
    C('Cài đặt bộ lọc', 'P2', 'Đang ở màn hình.',
      ['Bấm Cài đặt bộ lọc', 'Đọc danh sách ô', 'Bỏ tích "Chỉ tiêu", bấm Đóng (không Lưu)'], '',
      ['Cửa sổ "Cài đặt bộ lọc" liệt kê: Công ty / Phòng ban / Bộ phận / Nhân viên, Tài khoản, Thời gian, Loại tiền, Mẫu, Chỉ tiêu, Số tiền; có nút Lưu, Khôi phục mặc định, Đóng',
       'Bấm Đóng: khung lọc giữ nguyên các ô như trước'], 'them'),
    C('Bộ lọc khi chuyển màn rồi quay lại, khi tải lại trang', 'P1', 'Đang lọc ' + LOC + ', Phòng ban PB-TEST.',
      ['Vào màn khác qua menu rồi quay lại màn này', 'Chọn lại bộ lọc, nhấn F5'], '',
      ['Cả 2 lần màn về trạng thái mặc định (chưa chọn Tài khoản, Thời gian), bảng hiện "' + NHAC + '"',
       'Lưu ý: bấm mã nhân viên mở tab mới nên tab bảng cân đối giữ nguyên bộ lọc'], 'giu'),
    C('Mở màn ở tab mới khi tab cũ đang lọc', 'P2', 'Tab 1 đang lọc ' + LOC + '.',
      ['Trong vòng 10 phút, mở tab trình duyệt mới, vào màn bằng menu', 'Quay lại tab 1'], '',
      ['Tab 2 mở với đúng bộ lọc tab 1 và tự tải số liệu (bộ lọc được nhớ 10 phút trên cùng trình duyệt)',
       'Tab 1 giữ nguyên bộ lọc, trang đang xem', 'Quá 10 phút mới mở tab mới: bộ lọc trống'], 'them'),
    C('Đăng xuất, đăng nhập tài khoản khác trên cùng trình duyệt', 'P1', 'TK-ALL đang lọc ' + LOC + '.',
      ['Đăng xuất', 'Đăng nhập TK-CTY, mở màn'], '',
      ['TK-CTY thấy mọi ô lọc trống, bảng hiện "' + NHAC + '"', 'Bộ lọc và số liệu của TK-ALL KHÔNG hiện sang TK-CTY'], 'them'),
]

# =============================================================== III. SỐ LIỆU BÁO CÁO
SL = [
    C('Ghi số nền trước khi lập chứng từ', 'P0', 'PB-TEST chưa có bút toán 141. TK-ALL.',
      ['Chọn ' + LOC + ', Phòng ban PB-TEST', 'Bỏ lọc Phòng ban, ghi dòng Tổng VNĐ'], '',
      ['Bước 1: "' + EMPTY + '"', 'Ghi lại dòng Tổng VNĐ của toàn tài khoản 141 làm số nền'], 'sua'),
    C('Tạm ứng trước kỳ vào Dư đầu kỳ Nợ', 'P0', 'Có số nền.',
      ['TK-KT vào ' + PKT + ', lập phiếu ngày hạch toán 15/09/2026: Nợ 1411 (đối tượng Nhân viên NV-A) / Có 1111, 8,000,000; ' + DUYET,
       'Mở lại bảng cân đối ' + LOC + ', PB-TEST'],
      ['Ngày hạch toán: 15/09/2026', 'Số tiền: 8,000,000'],
      ['Có dòng NV-A VNĐ: Dư đầu kỳ Nợ 8,000,000; Phát sinh trống; Dư cuối kỳ Nợ 8,000,000',
       'Bút toán trước "Từ ngày" vẫn được tính (vào đầu kỳ)'], 'sua'),
    C('Hoàn ứng trước kỳ làm giảm Dư đầu kỳ', 'P0', 'Đã làm TC trước.',
      ['Lập phiếu kế toán ngày 25/09/2026: Nợ 1111 / Có 1411 (NV-A), 1,500,000; ' + DUYET, 'Mở lại bảng'],
      'Số tiền: 1,500,000',
      ['NV-A: Dư đầu kỳ Nợ 6,500,000 (bằng 8,000,000 trừ 1,500,000), Dư cuối kỳ Nợ 6,500,000'], 'sua'),
    C('Tạm ứng trong kỳ vào Phát sinh Nợ', 'P0', 'Đã làm TC trước.',
      ['Lập phiếu kế toán ngày 05/10/2026: Nợ 1411 (NV-A) / Có 1111, 5,000,000; ' + DUYET, 'Mở lại bảng'],
      'Số tiền: 5,000,000',
      ['NV-A: Dư đầu kỳ Nợ 6,500,000 (không đổi); Phát sinh Nợ 5,000,000; Dư cuối kỳ Nợ 11,500,000',
       'Dòng Tổng VNĐ của tài khoản 141: Phát sinh Nợ tăng đúng 5,000,000 so với số nền'], 'sua'),
    C('Thanh toán tạm ứng trong kỳ vào Phát sinh Có', 'P0', 'Đã làm TC trước.',
      ['Lập phiếu kế toán ngày 20/10/2026: Nợ 6422 / Có 1411 (NV-A), 2,300,000; ' + DUYET, 'Mở lại bảng'],
      'Số tiền: 2,300,000',
      ['NV-A: Phát sinh Có 2,300,000; Dư cuối kỳ Nợ 9,200,000 (= 6,500,000 + 5,000,000 - 2,300,000)',
       'Dư đầu kỳ + Phát sinh Nợ - Phát sinh Có = Dư cuối kỳ'], 'sua'),
    C('Bút toán đúng ngày Từ ngày / Đến ngày', 'P1', 'NV-F chưa có bút toán 141.',
      ['Lập 2 phiếu kế toán Nợ 1411 (NV-F): 1,000,000 ngày 01/10/2026 và 2,000,000 ngày 31/10/2026; ' + DUYET, 'Mở bảng ' + LOC + ', tìm NV-F'],
      ['01/10/2026: 1,000,000', '31/10/2026: 2,000,000'],
      ['Cả 2 vào Phát sinh Nợ = 3,000,000 (tính cả 2 đầu mút, kể cả bút toán cuối ngày 31/10)', 'Dư đầu kỳ trống'], 'giu'),
    C('Chứng từ sau Đến ngày không lên', 'P0', 'NV-A Dư cuối kỳ Nợ 9,200,000 như trên.',
      ['Lập phiếu kế toán ngày 05/11/2026: Nợ 1111 / Có 1411 (NV-A), 3,000,000; ' + DUYET, 'Mở lại bảng kỳ ' + KY],
      'Ngày hạch toán: 05/11/2026',
      ['Dòng NV-A KHÔNG đổi: đầu kỳ 6,500,000, PS Nợ 5,000,000, PS Có 2,300,000, cuối kỳ Nợ 9,200,000'], 'sua'),
    C('Đổi kỳ: phát sinh kỳ trước chuyển vào Dư đầu kỳ', 'P0', 'Đã làm TC trước.',
      ['Đổi Thời gian = 01/11/2026 – 30/11/2026', 'Đọc dòng NV-A'], 'Thời gian: 01/11/2026 – 30/11/2026',
      ['Dư đầu kỳ Nợ 9,200,000 (= cuối kỳ tháng 10)', 'Phát sinh Có 3,000,000; Phát sinh Nợ trống', 'Dư cuối kỳ Nợ 6,200,000'], 'sua'),
    C('Kỳ dài gộp mọi phát sinh', 'P1', 'Đã làm các TC trên.',
      ['Đổi Thời gian = 01/09/2026 – 30/11/2026', 'Đọc dòng NV-A'], 'Thời gian: 01/09/2026 – 30/11/2026',
      ['Dư đầu kỳ trống; Phát sinh Nợ 13,000,000 (8,000,000 + 5,000,000); Phát sinh Có 6,800,000 (1,500,000 + 2,300,000 + 3,000,000)',
       'Dư cuối kỳ Nợ 6,200,000 - bằng cuối kỳ của TC trước'], 'giu'),
    C('Phiếu kế toán Lưu nháp không lên bảng', 'P0', 'NV-A Dư cuối kỳ Nợ 9,200,000 (kỳ ' + KY + ').',
      ['Lập phiếu kế toán ngày 12/10/2026 Nợ 1411 (NV-A) 7,000,000, chỉ bấm "Lưu nháp"', 'Mở lại bảng kỳ ' + KY, 'Xóa phiếu nháp đó'],
      'Số tiền: 7,000,000',
      ['Bước 2: dòng NV-A KHÔNG đổi (chưa ghi sổ)', 'Bước 3: vẫn không đổi'], 'sua'),
    C('Phiếu chi chờ duyệt / đã Hủy phiếu không lên bảng', 'P1', 'Có đề nghị thanh toán tạm ứng cho NV-A 2,000,000.',
      ['Vào phân hệ Tài chính > Quản lý tiền > nhóm "Thanh toán tiền mặt" > "Phiếu chi", lập phiếu chi tạm ứng NV-A 2,000,000 ngày 15/10/2026, để chờ duyệt',
       'Mở bảng cân đối', 'Bấm "Hủy phiếu" phiếu chi đó, mở lại bảng'], 'Số tiền: 2,000,000',
      ['Cả 2 lần dòng NV-A không đổi', 'Chỉ khi phiếu chi được duyệt hạch toán thì Phát sinh Nợ mới tăng 2,000,000 (ghi Ghi chú nếu thử nhánh này)'], 'giu'),
    C('Dư cuối kỳ âm chuyển sang cột Có', 'P0', 'NV-E chưa có bút toán 141.',
      ['Lập phiếu kế toán ngày 01/10/2026 Nợ 1411 (NV-E) 2,000,000; ' + DUYET,
       'Lập phiếu kế toán ngày 15/10/2026 Nợ 1111 / Có 1411 (NV-E) 3,500,000 (nhân viên nộp lại thừa); ' + DUYET, 'Mở bảng ' + LOC],
      ['Nợ 2,000,000', 'Có 3,500,000'],
      ['NV-E: Dư đầu kỳ trống; Phát sinh Nợ 2,000,000, Phát sinh Có 3,500,000',
       'Dư cuối kỳ Có 1,500,000, Dư cuối kỳ Nợ TRỐNG (số âm hiện bằng giá trị tuyệt đối ở cột Có)'], 'sua'),
    C('Dư đầu kỳ âm hiện cột Có', 'P1', 'Đã làm TC trước.',
      ['Đổi Thời gian = 01/11/2026 – 30/11/2026, tìm NV-E'], '',
      ['NV-E: Dư đầu kỳ Có 1,500,000, Dư đầu kỳ Nợ trống; Dư cuối kỳ Có 1,500,000'], 'giu'),
    C('Dòng Tổng bù trừ nhân viên dư Nợ và dư Có', 'P0', 'PB-TEST: NV-A Dư cuối kỳ Nợ 9,200,000, NV-E Dư cuối kỳ Có 1,500,000 (kỳ ' + KY + ').',
      ['Chọn ' + LOC + ', Phòng ban PB-TEST', 'Đọc dòng "Tổng" VNĐ'], '',
      ['Tổng: Dư đầu kỳ Nợ 6,500,000; Phát sinh Nợ 7,000,000; Phát sinh Có 5,800,000',
       'Dư cuối kỳ Nợ 7,700,000 (= 9,200,000 - 1,500,000), Dư cuối kỳ Có TRỐNG - dư được bù trừ, KHÔNG hiện riêng 9,200,000 Nợ và 1,500,000 Có'], 'sua'),
    C('Dòng Tổng khớp công thức trên dữ liệu thật', 'P0', BL,
      ['Đọc dòng Tổng VNĐ', 'Tính Dư đầu kỳ (ròng) + Phát sinh Nợ - Phát sinh Có'], '',
      ['Môi trường thử: -5,148,209,519 + 26,685,531,911 - 23,740,816,254 = -2,203,493,862, đúng Dư cuối kỳ Có 2,203,493,862 trên dòng Tổng',
       'Dòng Tổng chỉ có số ở MỘT trong hai cột Nợ / Có của Dư đầu kỳ và của Dư cuối kỳ'], 'them'),
    C('Dòng Tổng tính trên toàn bộ, không theo trang', 'P1', 'Kết quả hơn 10 dòng, chỉ có VNĐ.',
      ['Chọn 10 dòng/trang, ghi dòng Tổng', 'Chọn 100 dòng/trang, cộng tay cột Phát sinh Nợ mọi dòng'], '',
      ['Dòng Tổng giữ nguyên khi đổi số dòng/trang', 'Phát sinh Nợ của Tổng = cộng tay Phát sinh Nợ mọi dòng'], 'giu'),
    C('Đảo chứng từ bằng bút toán ngược thì số dư trở lại', 'P0',
      'NV-H chưa có bút toán 141; đã lập và duyệt phiếu kế toán ngày 05/10/2026 Nợ 1411 (NV-H) / Có 1111, 5,000,000 (lập nhầm).',
      ['Mở bảng ' + LOC + ', tìm NV-H, ghi số',
       'Lập phiếu kế toán ngày 06/10/2026 đảo khoản trên: Nợ 1111 / Có 1411 (NV-H), 5,000,000; ' + DUYET, 'Mở lại bảng'],
      'Số tiền: 5,000,000',
      ['Bước 1: NV-H Phát sinh Nợ 5,000,000, Dư cuối kỳ Nợ 5,000,000',
       'Bước 3: Phát sinh Nợ VẪN 5,000,000; Phát sinh Có 5,000,000; Dư cuối kỳ Nợ và Có đều TRỐNG (số dư trở về 0, dòng vẫn hiện)',
       'Lưu ý: bút toán đảo làm tăng cả 2 cột phát sinh, chỉ SỐ DƯ trở lại - không phải lỗi'], 'sua'),
    C('Dòng ngoại tệ: số nguyên tệ và VNĐ', 'P0', 'NV-B chưa có bút toán 141 bằng USD.',
      ['Lập phiếu kế toán Loại tiền USD, ngày 20/09/2026, tỷ giá 25,500: Nợ 1411 (NV-B) 100 USD; ' + DUYET,
       'Lập phiếu USD ngày 12/10/2026, tỷ giá 26,000: Nợ 1411 (NV-B) 200 USD; ' + DUYET,
       'Lập phiếu USD ngày 28/10/2026, tỷ giá 26,100: Có 1411 (NV-B) 50 USD; ' + DUYET,
       'Mở bảng ' + LOC + ', Mẫu Ngoại tệ, tìm NV-B'],
      ['100 USD x 25,500 = 2,550,000', '200 USD x 26,000 = 5,200,000', '50 USD x 26,100 = 1,305,000'],
      ['Dòng NV-B Loại tiền USD:',
       'Nguyên tệ: Dư đầu kỳ Nợ 100; Phát sinh Nợ 200, Có 50; Dư cuối kỳ Nợ 250',
       'VNĐ: Dư đầu kỳ Nợ 2,550,000; Phát sinh Nợ 5,200,000, Có 1,305,000; Dư cuối kỳ Nợ 6,445,000',
       'Dư đầu + Phát sinh Nợ - Phát sinh Có = Dư cuối ở cả 2 nhóm (dòng ngoại tệ vẫn có Dư đầu kỳ)'], 'giu'),
    C('Dòng Tổng ngoại tệ', 'P1', 'Trong kỳ chỉ NV-B có bút toán USD trên 141.',
      ['Chọn ' + LOC + ', Mẫu Ngoại tệ, đọc dòng "Tổng" USD', 'Đổi Mẫu VNĐ, đọc lại'], '',
      ['Mẫu Ngoại tệ: Tổng USD có đủ nhóm Nguyên tệ (100 / 200 / 50 / 250) và nhóm VNĐ (2,550,000 / 5,200,000 / 1,305,000 / 6,445,000)',
       'Mẫu VNĐ: Tổng USD chỉ còn nhóm VNĐ, cùng số',
       'Dòng Tổng VNĐ: nhóm Nguyên tệ để trống'], 'giu'),
    C('Bút toán không gắn nhân viên không tính', 'P1', 'Có phiếu kế toán ngày 10/10/2026 ghi Nợ 1411 3,000,000 KHÔNG chọn đối tượng nhân viên.',
      ['Ghi dòng Tổng VNĐ trước khi duyệt phiếu', 'Duyệt phiếu, mở lại bảng ' + LOC], '',
      ['Dòng Tổng và mọi dòng nhân viên KHÔNG đổi'], 'giu'),
    C('Phát sinh từ các loại chứng từ khác cũng lên bảng', 'P1',
      'Tài khoản 33481 có bút toán từ Phiếu chi thu nhập nhân viên và Phiếu ủy nhiệm chi; 1411 có bút toán từ hạch toán chuyến xe.',
      ['Chọn Tài khoản 3348, Thời gian 01/07/2026 – 31/07/2026, đọc 3 nhân viên bất kỳ', 'Chọn Tài khoản 141 cùng kỳ, đọc 3 nhân viên',
       'Bấm mã từng nhân viên, so với Sổ chi tiết'], '',
      ['Mỗi dòng có số dư khớp 3 dòng tổng của Sổ chi tiết cùng bộ lọc (chứng từ nào sinh bút toán cũng được tính)'], 'sua'),
    C('Kỳ dài, tài khoản nhiều bút toán không treo', 'P1', 'Tài khoản 35241 có rất nhiều bút toán gắn nhân viên.',
      ['Chọn Tài khoản 35241, Thời gian 01/01/2025 – 31/10/2026', 'Đo thời gian tới khi bảng hiện', 'Chuyển trang 2, 3'], '',
      ['Bảng hiện số liệu, không báo lỗi máy chủ, không treo trình duyệt (môi trường thử: TK 3348 cả 10 tháng mất khoảng 10–13 giây)',
       'Mỗi lần chuyển trang mất thời gian tương đương lần tải đầu; dòng Tổng không đổi'], 'sua'),
]

# =============================================================== IV. XUẤT DANH SÁCH EXCEL
XL = [
    C('Xuất Excel mẫu VNĐ', 'P0', BL,
      ['Bấm Xuất Excel', 'Mở file tải về'], '',
      ['Cạnh nút hiện tiến độ "Đang chuẩn bị dữ liệu…"; xong báo "Xuất Excel thành công"',
       'File "bang_can_doi_phat_sinh_cong_no_nhan_vien.xlsx", sheet "Bang can doi cong no NV", tiêu đề "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ NHÂN VIÊN (TỪ NGÀY 01/01/2026 ĐẾN NGÀY 31/10/2026)"',
       'Cột: STT, Mã nhân viên, Tên nhân viên, Loại tiền, VNĐ - Dư đầu kỳ Nợ, VNĐ - Dư đầu kỳ Có, VNĐ - Phát sinh Nợ, VNĐ - Phát sinh Có, VNĐ - Dư cuối kỳ Nợ, VNĐ - Dư cuối kỳ Có',
       'Dòng Tổng ở đầu (cột Tên nhân viên ghi "Tổng"), rồi 225 dòng nhân viên; số trùng màn hình; cuối file có dòng ngày tháng và chỗ ký "Người lập"'], 'giu'),
    C('Xuất Excel mẫu Ngoại tệ', 'P1', 'Đang xem ' + LOC + ', Mẫu Ngoại tệ, có dòng USD của NV-B.',
      ['Bấm Xuất Excel', 'Mở file'], '',
      ['Thêm 6 cột "Nguyên tệ - Dư đầu kỳ Nợ" … "Nguyên tệ - Dư cuối kỳ Có" TRƯỚC 6 cột VNĐ',
       'Dòng NV-B USD: nhóm Nguyên tệ 100 / 200 / 50 / 250; dòng VNĐ: nhóm Nguyên tệ trống'], 'giu'),
    C('Excel đúng bộ lọc đang áp, kể cả tìm nhanh', 'P0', 'Đã tìm nhanh mã NV-A và lọc Loại tiền VNĐ.',
      ['Bấm Xuất Excel', 'So file với màn'], '',
      ['File chỉ có dòng Tổng + dòng NV-A, đúng số trên màn', 'Không có nhân viên ngoài bộ lọc / ngoài phạm vi quyền'], 'giu'),
    C('Ô số trong Excel là số, ô 0 để trống', 'P1', 'File vừa xuất.',
      ['Bấm vào ô Dư cuối kỳ Nợ của NV-A', 'Chọn cả cột Phát sinh Nợ, xem tổng ở thanh trạng thái Excel'], '',
      ['Ô là SỐ (9200000), cộng được; không phải chữ', 'Ô bằng 0 để trống', 'Tổng cột (trừ dòng Tổng) bằng ô Phát sinh Nợ của dòng Tổng'], 'giu'),
    C('Xuất khi thiếu Tài khoản / Thời gian', 'P0', 'Vừa bấm Làm mới.',
      ['Bấm Xuất Excel'], '',
      ['Báo "' + MSG + '"; ô bắt buộc báo đỏ, khung lọc mở; không tải file'], 'giu'),
    C('Xuất khi không có dữ liệu', 'P2', 'Đã chọn Tài khoản 1388, Thời gian ' + KY + ' (bảng rỗng).',
      ['Bấm Xuất Excel'], '', ['Báo "Không có dữ liệu để xuất", không tải file rỗng'], 'giu'),
    C('Xuất nhiều dòng, bấm 2 lần liên tiếp', 'P2', 'Tài khoản 33481, Thời gian 01/01/2025 – 31/10/2026 (hơn 150 dòng).',
      ['Bấm Xuất Excel 2 lần thật nhanh'], '',
      ['Chỉ tải 1 file; trong lúc xuất nút mờ, hiện tiến độ "Đã tải x/y dòng…"', 'Số dòng file = N + số dòng Tổng'], 'giu'),
]

# =============================================================== V. IN BÁO CÁO
IN = [
    C('In bảng cân đối mẫu VNĐ', 'P0', 'TK-ALL công ty TPE; đang xem ' + LOC + ', Phòng ban PB-TEST.',
      ['Bấm In', 'Đọc bản xem trước'], '',
      ['Mở cửa sổ "Xem trước bảng cân đối phát sinh công nợ nhân viên", khổ ngang',
       'Đầu trang có tiêu đề in sẵn của công ty người xem; tiêu đề "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ NHÂN VIÊN"',
       'Khối thông tin: Công ty : Tất cả; Phòng ban : PB-TEST; Tài khoản : ' + TK + '; Mẫu : VNĐ; Thời gian : Từ 01/10/2026 đến 31/10/2026',
       'Bảng tiêu đề 2 tầng (nhóm VNĐ: Dư đầu kỳ Nợ … Dư cuối kỳ Có), dòng Tổng in đậm ở đầu, chữ "Tổng" căn giữa ô gộp 3 cột, rồi NV-A, NV-E đúng số màn hình',
       'Cuối trang: "Ngày … tháng … năm …", 2 ô ký Người lập, Kế toán trưởng (Ký, họ tên)'], 'sua'),
    C('In mẫu Ngoại tệ', 'P1', 'Đã chọn Mẫu Ngoại tệ rồi bấm Tìm kiếm; có dòng USD.',
      ['Bấm In'], '',
      ['Dòng thông tin "Mẫu : Ngoại tệ"; bảng có nhóm Nguyên tệ trước VNĐ', 'Dòng USD của NV-B đúng 100 / 200 / 50 / 250 và số VNĐ'], 'giu'),
    C('Đổi Mẫu sau khi tải rồi In / Xuất / bấm mã ngay', 'P1', 'Đã tải bảng mẫu VNĐ (' + LOC + ').',
      ['Đổi Mẫu sang Ngoại tệ (KHÔNG bấm Tìm kiếm)', 'Bấm In', 'Bấm Xuất Excel', 'Bấm mã một nhân viên'], 'Mẫu: Ngoại tệ',
      ['Bản in, file Excel và Sổ chi tiết mở ra theo Mẫu ĐANG HIỆN trên màn (Ngoại tệ, có nhóm Nguyên tệ); bản in ghi "Mẫu : Ngoại tệ"',
       'Lưu ý: nếu bản in / file / Sổ chi tiết vẫn ra mẫu VNĐ thì ghi Failed, kèm ảnh màn và bản in'], 'sua'),
    C('In đúng bộ lọc đang áp, kể cả tìm nhanh', 'P0', 'Đã tìm nhanh mã NV-A.',
      ['Bấm In'], '', ['Bản in chỉ có dòng Tổng và NV-A; số bằng màn hình'], 'giu'),
    C('In khi thiếu Tài khoản / Thời gian', 'P0', 'Vừa bấm Làm mới.',
      ['Bấm In'], '', ['Báo "' + MSG + '"; ô bắt buộc báo đỏ; không mở cửa sổ xem trước'], 'giu'),
    C('In khi không có dữ liệu', 'P2', 'Đã chọn Tài khoản 1388, Thời gian ' + KY + '.',
      ['Bấm In'], '',
      ['Không báo lỗi hệ thống; cửa sổ có tiêu đề và bảng không có dòng nhân viên',
       'Lưu ý: ghi Ghi chú nếu nghiệp vụ muốn báo "Không có dữ liệu để in" thay vì in bảng rỗng'], 'giu'),
    C('Vượt trần 2,000 dòng thì không in', 'P2', 'Môi trường có bộ lọc ra hơn 2,000 dòng nhân viên x loại tiền (khó dựng trên dữ liệu hiện tại - bỏ qua nếu không có).',
      ['Bấm In'], '',
      ['Cửa sổ hiện "Danh sách có … dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc…"; không có nội dung in'], 'giu'),
]

# =============================================================== VI. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
RB = [
    C('Bấm mã nhân viên mở Sổ chi tiết đúng bộ lọc', 'P0', 'TK-ALL; NV-A kỳ ' + KY + ': đầu kỳ Nợ 6,500,000, PS Nợ 5,000,000, PS Có 2,300,000, cuối kỳ Nợ 9,200,000.',
      ['Chọn ' + LOC + ', tìm NV-A', 'Bấm vào mã NV-A'], '',
      ['Mở TAB MỚI màn "Sổ chi tiết công nợ nhân viên", tự tải ngay',
       'Ô lọc đã điền: Tài khoản ' + TK + ', Thời gian ' + KY + ', Nhân viên NV-A, Loại tiền VNĐ, Mẫu VNĐ',
       'Sổ chi tiết: Số dư đầu kỳ Nợ 6,500,000; Tổng phát sinh Nợ 5,000,000, Có 2,300,000; Số dư cuối kỳ Nợ 9,200,000',
       'Có đúng 2 dòng chứng từ (phiếu ngày 05/10 và 20/10/2026)'], 'giu'),
    C('Bấm mã nhân viên trên dữ liệu thật', 'P0', BL,
      ['Bấm mã 10710030 (Lê Đình Hướng) ở dòng 1'], '',
      ['Sổ chi tiết mở ở tab mới, đã điền Tài khoản 3348, Thời gian 01/01/2026 – 31/10/2026, Nhân viên Lê Đình Hướng, Loại tiền VNĐ, Mẫu VNĐ',
       'Môi trường thử: Số dư đầu kỳ 10,259,600; Tổng phát sinh 22,815,340; Số dư cuối kỳ 33,074,940 — bằng dòng trên bảng cân đối',
       'Bảng cân đối ở tab cũ giữ nguyên'], 'them'),
    C('Số dư cuối kỳ khớp Sổ chi tiết với nhân viên dư Có', 'P0', 'NV-E Dư cuối kỳ Có 1,500,000.',
      ['Bấm mã NV-E'], '', ['Sổ chi tiết: Số dư cuối kỳ Có 1,500,000, bằng dòng NV-E trên bảng cân đối'], 'giu'),
    C('Dòng ngoại tệ mở Sổ chi tiết đúng loại tiền', 'P0', 'NV-B có 2 dòng VNĐ và USD.',
      ['Mẫu Ngoại tệ, bấm mã NV-B ở dòng USD', 'Quay lại, bấm mã NV-B ở dòng VNĐ'], '',
      ['Dòng USD: Sổ chi tiết lọc Loại tiền USD, Mẫu Ngoại tệ; Số dư cuối kỳ (VNĐ) 6,445,000 = dòng USD',
       'Dòng VNĐ: Sổ chi tiết lọc Loại tiền VNĐ, cuối kỳ bằng dòng VNĐ'], 'sua'),
    C('Bộ lọc phạm vi và số tiền được mang sang', 'P1', 'TK-ALL.',
      ['Chọn ' + LOC + ', Công ty TPE, Phòng ban PB-TEST, Số tiền từ 3,000,000, bấm Tìm kiếm', 'Bấm mã NV-A'], 'Số tiền từ: 3,000,000',
      ['Sổ chi tiết có Công ty TPE, Phòng ban PB-TEST, Số tiền từ 3,000,000',
       'Số dư cuối kỳ Nợ 13,000,000 - bằng dòng NV-A khi đang lọc số tiền',
       'Ô tìm nhanh và Chỉ tiêu KHÔNG mang sang'], 'giu'),
    C('Ô Số tiền gõ dở chưa áp không lọt sang Sổ chi tiết', 'P1', 'Đã tải bảng ' + LOC + ', không lọc số tiền.',
      ['Gõ Số tiền từ 3,000,000 nhưng KHÔNG nhấn Enter / Tìm kiếm', 'Bấm mã NV-A'], '',
      ['Sổ chi tiết KHÔNG có Số tiền từ; số dư cuối kỳ Nợ 9,200,000, đúng dòng đang hiện trên bảng'], 'giu'),
    C('Không có quyền Sổ chi tiết thì mã nhân viên là chữ thường', 'P0', 'TK-BC chỉ có quyền "' + QN + '".',
      ['Đăng nhập TK-BC, chọn ' + LOC, 'Rê chuột và bấm vào mã nhân viên'], 'Tài khoản TK-BC',
      ['Mã nhân viên là chữ thường, không gạch chân, bấm không mở gì', 'Số liệu bảng cân đối vẫn xem đầy đủ'], 'sua'),
    C('Quyền 2 màn khác mức', 'P2', 'TK-X có quyền "' + QN + '" mức Tổng công ty nhưng quyền "' + QS + '" chỉ mức Công ty (công ty TPE).',
      ['Đăng nhập TK-X, chọn ' + LOC, 'Bấm mã NV-C (công ty B)'], '',
      ['Sổ chi tiết mở nhưng KHÔNG có bút toán của NV-C (ngoài phạm vi Sổ chi tiết) - số không khớp dòng bảng cân đối',
       'Đúng thiết kế (2 quyền riêng); ghi Ghi chú, không ghi lỗi'], 'sua'),
    C('Bấm lại mã nhân viên khi Sổ chi tiết đã lưu bộ lọc khác', 'P2', 'Tab Sổ chi tiết vừa lọc Nhân viên NV-E 5 phút trước.',
      ['Ở bảng cân đối bấm mã NV-A'], '',
      ['Tab mới chỉ dùng bộ lọc mang từ bảng cân đối (NV-A), không dính ô cũ của lần lọc trước'], 'giu'),
    C('Số dư cuối kỳ từng nhân viên bằng Sổ chi tiết cùng kỳ', 'P0', 'TK-ALL; Tài khoản 33481, Thời gian 01/07/2026 – 31/07/2026.',
      ['Chọn 3 nhân viên bất kỳ trên bảng cân đối, ghi Dư cuối kỳ', 'Mở ' + SCT + ' (từ menu), lọc cùng Tài khoản, Thời gian, Nhân viên, Loại tiền VNĐ'], '',
      ['Mỗi nhân viên: Số dư cuối kỳ Sổ chi tiết = Dư cuối kỳ bảng cân đối; Số dư đầu kỳ cũng bằng nhau',
       'Tổng phát sinh Nợ / Có Sổ chi tiết = Phát sinh Nợ / Có của dòng'], 'giu'),
    C('Tổng 3 số của cả tài khoản bằng Sổ chi tiết', 'P0', 'TK-ALL; Tài khoản 141, Thời gian 01/01/2026 – 31/10/2026, chỉ có VNĐ.',
      ['Ghi dòng Tổng VNĐ của bảng cân đối', 'Mở Sổ chi tiết cùng Tài khoản, Thời gian, không lọc nhân viên, đọc 3 dòng tổng'], '',
      ['Số dư đầu kỳ, Tổng phát sinh Nợ / Có, Số dư cuối kỳ của Sổ chi tiết = dòng Tổng bảng cân đối (số ròng)'], 'giu'),
    C('Chứng từ mới lập hiện ngay ở cả 2 màn', 'P0', 'NV-F kỳ ' + KY + ' có Phát sinh Nợ 3,000,000.',
      ['Vào ' + PKT + ', lập phiếu kế toán ngày 18/10/2026 Nợ 1111 / Có 1411 (NV-F) 1,200,000; ' + DUYET, 'Tải lại bảng cân đối', 'Bấm mã NV-F'],
      'Số tiền: 1,200,000',
      ['Bảng cân đối: NV-F Phát sinh Có 1,200,000, Dư cuối kỳ Nợ 1,800,000 (không cần chờ)',
       'Sổ chi tiết có thêm dòng chứng từ 18/10/2026, cuối kỳ 1,800,000'], 'sua'),
    C('Đổi phòng ban nhân viên không đổi số đã ghi sổ', 'P1', 'NV-A đang ở PB-TEST, có số liệu tháng 10.',
      ['Ở màn hồ sơ nhân sự chuyển NV-A sang phòng P2 từ 01/11/2026', 'Mở bảng cân đối kỳ ' + KY + ', Phòng ban PB-TEST'], '',
      ['NV-A vẫn nằm trong PB-TEST với đủ số tháng 10 (lọc theo phòng ghi trên bút toán)', 'Chuyển phòng xong rồi trả lại như cũ sau TC'], 'giu'),
    C('Tài khoản bị khóa', 'P2', 'Có tài khoản theo dõi công nợ đang có bút toán nhân viên, quản trị khóa tài khoản đó trong danh mục.',
      ['Mở lại màn, mở ô Tài khoản'], '',
      ['Tài khoản đã khóa không còn trong danh sách chọn', 'Mở lại tài khoản sau TC'], 'giu'),
    C('Hai người cùng xem khi có người lập chứng từ', 'P2',
      'TK-ALL đang mở bảng ' + LOC + ' (hơn 1 trang); TK-KT duyệt thêm phiếu kế toán Nợ 1411 (NV-F) 1,000,000 ngày 22/10/2026.',
      ['TK-ALL chuyển trang rồi quay lại trang 1', 'TK-ALL bấm Tìm kiếm'], '',
      ['Chuyển trang: dòng Tổng giữ số cũ (chỉ tải lại dòng của trang)',
       'Bấm Tìm kiếm: dòng NV-F Phát sinh Nợ và dòng Tổng VNĐ Phát sinh Nợ cùng tăng 1,000,000'], 'giu'),
    C('Màn chỉ xem, không thay đổi dữ liệu', 'P1', 'Đang ở màn.',
      ['Tìm nút Thêm / Sửa / Xóa trên màn và trên từng dòng'], '',
      ['Không có thao tác thêm / sửa / xóa; In, Xuất, bấm mã nhân viên không làm đổi số liệu nơi khác'], 'giu'),
]

# =============================================================== VII. PHÂN QUYỀN
PQ = [
    C('Không có quyền: menu vẫn hiện nhưng không xem được', 'P0', 'TK-Z không có quyền "' + QN + '".',
      ['Đăng nhập TK-Z, mở phân hệ Tài chính > Kế toán công nợ > nhóm "Nhân viên"', 'Bấm "' + TEN + '"', 'Mở ô Tài khoản; bấm In, Xuất Excel'], 'Tài khoản TK-Z',
      ['Mục menu VẪN hiện',
       'Vào màn: hệ thống báo "' + KHONG_QUYEN + '"; ô Tài khoản không có lựa chọn; bảng "' + NHAC + '"; không xem / In / Xuất được số liệu nào'], 'sua'),
    C('Quyền mức Tổng công ty', 'P0', 'TK-ALL có quyền "' + QN + '" mức Tổng công ty.',
      ['Đăng nhập TK-ALL, vào màn', 'Mở khu vực tìm kiếm nâng cao', 'Chọn Tài khoản 33481, Thời gian 01/01/2026 – 31/10/2026'], 'Tài khoản TK-ALL',
      ['Có ô Công ty, Phòng ban, Bộ phận, Nhân viên', 'Thấy nhân viên của MỌI công ty (có NV-C công ty B)'], 'sua'),
    C('Quyền mức Công ty', 'P0', 'TK-CTY thuộc công ty TPE, quyền "' + QN + '" mức Công ty.',
      ['Đăng nhập TK-CTY, vào màn', 'Mở khu vực tìm kiếm nâng cao', 'Chọn Tài khoản 141, Thời gian 01/01/2026 – 31/10/2026'], 'Tài khoản TK-CTY',
      ['KHÔNG có ô Công ty; có Phòng ban, Bộ phận, Nhân viên (chỉ đơn vị / nhân viên công ty TPE)',
       'Chỉ thấy nhân viên công ty TPE; KHÔNG thấy NV-C (công ty B)'], 'sua'),
    C('Mức Công ty vẫn thấy công nợ của chính mình', 'P0',
      'TK-CTY (đang ở công ty TPE) có bút toán 141 của chính mình được ghi nhận thuộc công ty B (lập khi còn ở công ty B).',
      ['Đăng nhập TK-CTY, chọn Tài khoản 141, Thời gian 01/01/2026 – 31/10/2026', 'Tìm nhanh mã của TK-CTY'], '',
      ['Có dòng của chính TK-CTY với đủ bút toán ghi ở công ty B',
       'Không thấy bút toán công ty B của nhân viên khác'], 'sua'),
    C('Người có 2 vai trò khác mức', 'P1', 'TK-2Q có 1 vai trò mức Công ty và 1 vai trò mức Tổng công ty của quyền "' + QN + '".',
      ['Đăng nhập TK-2Q, vào màn'], '', ['Áp mức lớn hơn: có ô Công ty, thấy mọi công ty (giống TK-ALL)'], 'sua'),
    C('Super Admin', 'P1', 'TK-SA thuộc nhóm Super Admin, không gán quyền lẻ.',
      ['Đăng nhập TK-SA, vào màn, chọn ' + LOC], '', ['Xem đủ mọi công ty, có ô Công ty, In / Xuất được, mã nhân viên bấm được sang Sổ chi tiết'], 'giu'),
    C('Bị bỏ quyền trong lúc đang xem', 'P0', 'TK-CTY đang mở bảng có số liệu.',
      ['Quản trị bỏ quyền "' + QN + '" của TK-CTY', 'TK-CTY bấm Tìm kiếm', 'TK-CTY bấm In, Xuất Excel', 'TK-CTY tải lại trang'], '',
      ['Bấm Tìm kiếm: báo "' + KHONG_QUYEN + '", bảng không còn số liệu',
       'In / Xuất: không ra bản in, không tải file', 'Tải lại trang: như TK-Z (không xem được gì)', 'Gán lại quyền sau TC'], 'sua'),
    C('Được cấp quyền thì xem được ngay', 'P1', 'TK-Z chưa có quyền.',
      ['Quản trị gán quyền "' + QN + '" mức Công ty cho TK-Z ở màn Phân quyền', 'TK-Z đăng nhập lại, vào màn'], '',
      ['Ô Tài khoản có lựa chọn, xem được số liệu công ty của TK-Z', 'Gỡ quyền sau TC'], 'sua'),
    C('Mở đường dẫn màn trực tiếp khi không có quyền', 'P0', 'TK-Z đã sao chép đường dẫn màn từ TK-ALL.',
      ['Đăng nhập TK-Z, dán đường dẫn lên thanh địa chỉ, Enter'], 'Đường dẫn: <địa chỉ hệ thống>/finance/employee-debt-balances',
      ['Giống mở từ menu: báo "' + KHONG_QUYEN + '", không có số liệu'], 'giu'),
    C('Mở đường dẫn Sổ chi tiết lấy từ mã nhân viên khi không có quyền Sổ chi tiết', 'P1',
      'TK-ALL đã sao chép đường dẫn của mã NV-A (mở Sổ chi tiết). TK-BC không có quyền Sổ chi tiết.',
      ['Đăng nhập TK-BC, dán đường dẫn đó lên thanh địa chỉ'], '',
      ['Sổ chi tiết báo không có quyền, không hiện bút toán của NV-A'], 'giu'),
    C('Phạm vi áp cho In và Excel', 'P1', 'TK-CTY quyền mức Công ty.',
      ['Chọn Tài khoản 141, Thời gian 01/01/2026 – 31/10/2026', 'Bấm In, Xuất Excel'], '',
      ['Bản in ghi "Công ty : Tất cả" nhưng chỉ có số trong phạm vi quyền (công ty TPE + của chính mình)',
       'File Excel cùng số dòng và dòng Tổng như màn'], 'them'),
    C('Tên quyền ở màn Phân quyền', 'P2', 'Quản trị mở màn Phân quyền.',
      ['Tìm quyền "' + QN + '"'], '',
      ['Có 1 quyền "' + QN + '" với 2 mức chọn: Tổng công ty, Công ty',
       'Quyền Sổ chi tiết là quyền riêng "' + QS + '"'], 'sua'),
]

# TC cũ bị bỏ (đối chiếu hệ thống cũ, không còn ý nghĩa nghiệm thu màn mới)
BO = [
    'I.002 Mở màn hình ở hệ thống cũ cùng tài khoản',
    'III.018 Dòng ngoại tệ ở hệ thống cũ thiếu số đầu kỳ',
    'III.022 Đối chiếu toàn bảng 2 hệ thống',
    'III.023 Đối chiếu phạm vi công ty 2 hệ thống',
    'V.008 Hệ thống cũ không có Xuất Excel',
    'VI.008 Hệ thống cũ không có In',
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', G1),
    ('TÌM KIẾM & LỌC DANH SÁCH', TKL),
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
              r"[←-⇿☀-➿\U0001F300-\U0001FAFF]", r"[Hh]ệ thống cũ", r"[Hh]ệ thống mới"]
    found = {p: len(re.findall(p, txt)) for p in BANNED if re.findall(p, txt)}
    print('!!! CON THUAT NGU:', found) if found else print('OK - sach')
    print(dem(GROUPS))
    n = sum(len(c) for _, c in GROUPS)
    p0 = sum(1 for _, cs in GROUPS for c in cs if c[1] == 'P0')
    print('P0: %d/%d = %.0f%%' % (p0, n, 100.0 * p0 / n))
    print('So voi TC cu (106): giu %(giu)d, sua %(sua)d, them %(them)d' % DEM, ', bo %d' % len(BO))
    assert DEM['giu'] + DEM['sua'] + len(BO) == 106, DEM
    build_chuan(OUT, 'Trang tính1', TEN, MODULE, DESCRIPTION_BLOCK, SECTIONS, loai='bao_cao')
