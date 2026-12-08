# -*- coding: utf-8 -*-
"""Testcase màn STT 311 "Báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên" — KHUÔN CHUẨN skill testcase-documenter
(`assets/tc_chuan.build_chuan`, loai='bao_cao', check_tc phải 0 lỗi). Khuôn câu chữ / nhóm: ../cau-hang-ncc/_tc_boc_xep.py
(2 màn anh em đã duyệt) — bản cây Nhân viên ▸ lượt. Không có TC cũ cho màn này.
Số liệu mẫu đọc trên môi trường thử (dev-hrm) ngày 08/12/2026 (capture.js). Chạy: python3 gen_testcase.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _chung_ct as CH  # noqa: E402
from tc_chuan import build_chuan  # noqa: E402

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


# Case cốt lõi nâng P0 (giữ tỉ lệ P0 >= 40% theo skill)
PROMOTE = {
    'Kỳ không có lượt nào', 'Thứ tự dòng mặc định', 'Mở phiếu từ dòng lượt', 'STT liên tục giữa các trang',
    'Giá trị mặc định của các ô lọc', 'Tính cả 2 đầu mút của kỳ Tuỳ chọn', 'Đổi Công ty xoá ô phụ thuộc',
    'Kết hợp nhiều điều kiện lọc', 'Danh sách ô Nhân viên', 'Ngày hạch toán là ngày hạch toán sớm nhất của phiếu',
    'Khối THEO LOẠI BỐC XẾP khớp bảng', 'Số liệu đúng phạm vi quyền ở mọi con số', 'Lọc Công ty theo công ty của nhân viên',
    'Tính cả lượt công ty tự bốc và thuê ngoài', 'Popup theo đúng bộ lọc báo cáo', 'Mở popup từ ô Lượt nhập hàng / Lượt xuất hàng',
    'Mở popup từ 1 loại bốc xếp', 'Xuất Excel danh sách của popup', 'Định dạng số và tiếng Việt trong file', 'In danh sách lượt bốc xếp',
    'Phiếu hạch toán sang kỳ khác', 'Khớp với báo cáo tổng hợp theo nhân viên cùng kỳ', 'Đổi công ty đang làm việc',
    'Phạm vi áp cho popup, bản In và file Excel',
}
SYM = [('→', '->'), ('≤', 'nhỏ hơn hoặc bằng'), ('☰', 'biểu tượng kéo')]


def _clean(v):
    if isinstance(v, (list, tuple)):
        return [_clean(x) for x in v]
    if isinstance(v, str):
        for a, b in SYM:
            v = v.replace(a, b)
    return v


def C(func, prio, pre, steps, data, exp):
    assert prio in ('P0', 'P1', 'P2'), func
    if func in PROMOTE:
        prio = 'P0'
    pre, steps, data, exp = _clean(pre), _clean(steps), _clean(data), _clean(exp)
    st = _lines(steps)
    st = [s if s[:2].rstrip('.').isdigit() else '%d. %s' % (i + 1, s) for i, s in enumerate(st)]
    return (func, prio, '\n'.join(_lines(pre)), '\n'.join(st), '\n'.join(_lines(data)), _exp(exp))


def sections(groups):
    return [(ROMAN[i], t, [('%03d' % (k + 1),) + c for k, c in enumerate(cs)]) for i, (t, cs) in enumerate(groups)]


TEN, T = CH.TEN, CH.TIEN
COT_CAY, COT_SO = CH.COT_CAY, CH.COT_SO
MENU = CH.MENU_TXT
Q = CH.QUYEN
SA = 'Tài khoản TK-SA có quyền "%s" mức Tổng công ty.' % Q
KY = 'Kỳ Tháng trước (tháng 11/2026), môi trường thử: 1 nhân viên (Nguyễn Đức Tuân - 10610027), 1 lượt PXH-43238, 2 tấn, 170,000.'
NAM = 'Kỳ Năm nay (năm 2026), môi trường thử: 18 nhân viên, 2,325 lượt, 23,580.92 tấn, 185,902,800.'
NHIEU = 'Tài khoản TK-SA; kỳ Năm nay (môi trường thử: 18 nhân viên, 2 trang 10 dòng).'
TRINH = 'Kỳ Năm nay, Lê Văn Trình - 12611013: 76 lượt, 373.5 tấn, 26,097,475.'


def groups():
    # ======================================================================== I. HIỂN THỊ
    G1 = [
        C('Mở màn hình từ menu', 'P0', 'Tài khoản bất kỳ đã đăng nhập.', ['Đăng nhập', MENU], '',
          ['Màn mở, tiêu đề trang "%s", cạnh tiêu đề có icon (i)' % TEN,
           'Nhóm Báo cáo bốc xếp có 3 mục: Báo cáo cẩu hàng bốc xếp theo nhà cung cấp, Báo cáo cẩu hàng bốc xếp theo nhân viên, Báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên',
           'Báo cáo tự tải kỳ Tháng này, không cần bấm Tìm kiếm']),
        C('Tiêu đề trang và nội dung icon (i)', 'P2', 'Đang mở màn.', ['Rê chuột vào icon (i) cạnh tiêu đề khối bộ lọc'], '',
          ['Khối bộ lọc có tiêu đề "Bộ lọc báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên"',
           'Chú thích "MỤC ĐÍCH BÁO CÁO" gồm: ' + '; '.join(CH.MUC_DICH)]),
        C('Các nút chức năng được hiển thị', 'P1', 'Tài khoản TK-SA.', ['Mở màn', 'Quan sát cụm nút góc phải khối bộ lọc và dưới các ô lọc'], '',
          ['Cụm nút theo thứ tự: nút biểu tượng cột (Cấu hình cột hiển thị), "In báo cáo", "Xuất Excel" (nền xanh lá), "Cài đặt bộ lọc", "Ẩn tìm kiếm nâng cao"',
           '6 ô lọc nằm 1 hàng: Kỳ, Công ty, Nhân viên, Loại bốc xếp, Phiếu nhập/xuất kho, Phiếu hạch toán; nút "Tìm kiếm", "Xóa lọc" ở hàng dưới',
           'Không có nút Thêm / Sửa / Xóa']),
        C('Các cột mặc định hiển thị', 'P0', 'Đang mở màn, kỳ có dữ liệu.', ['Đọc tiêu đề bảng từ trái sang phải'], '',
          ['STT | %s | %s' % (COT_CAY, ' | '.join(COT_SO)),
           'Cột Ngày hạch toán, Ngày bốc xếp, Số tiền có icon (i)',
           'Không có cột nào bị ẩn mặc định (Tuỳ chỉnh cột đang chọn đủ %d/%d cột)' % (len(COT_SO) + 2, len(COT_SO) + 2)]),
        C('Khối tổng hợp đầu báo cáo', 'P0', NAM, ['Mở màn, chọn Kỳ = Năm nay', 'Đọc khối tổng hợp'], '',
          ['Dòng đầu "Kỳ năm 2026 (theo ngày hạch toán) · 2,325 lượt · 18 nhân viên · Khối lượng 23,580.92 tấn"',
           'Khối LƯỢT BỐC XẾP: "Số tiền 185,902,800"; Lượt bốc xếp 2,325, Lượt nhập hàng 743, Lượt xuất hàng 1,582',
           'Khối THEO LOẠI BỐC XẾP: "10 loại", loại có số tiền lớn nhất đứng đầu (Người bốc xếp thiết bị (Nhập >=24 tấn) 720 lượt, 98,256,000)']),
        C('Thu gọn và mở rộng khối tổng hợp', 'P2', 'Đang xem báo cáo có dữ liệu.', ['Bấm "Thu gọn" ở góc phải khối tổng hợp', 'Bấm "Mở rộng"'], '',
          ['Bước 1: 2 khối số liệu ẩn, còn dòng kỳ; nút đổi chữ "Mở rộng"', 'Bước 2: 2 khối hiện lại, bảng không tải lại']),
        C('Dữ liệu trên bảng đúng với phiếu đã lập', 'P0', KY,
          ['Mở màn, chọn Kỳ = Tháng trước', 'Bấm PXH-43238 ở dòng lượt 1.1, mở tab Bốc xếp của phiếu', 'So người bốc xếp, khối lượng, tiền công với dòng lượt'], '',
          ['Phiếu xuất hàng PXH-43238: người bốc xếp Nguyễn Đức Tuân, loại "Xe cẩu (Bao gồm xăng xe, Xuất >=8 tấn)", khối lượng 2, tiền công 170,000',
           'Báo cáo: Ngày hạch toán 07/11/2026 09:42, Ngày bốc xếp 07/11/2026 09:42, Phiếu nhập/xuất kho PXK-38147, Nhập/Xuất "Xuất", Số tiền 170,000']),
        C('Kỳ không có lượt nào', 'P1', 'Tài khoản TK-SA; môi trường thử kỳ Tháng này (12/2026) chưa có lượt.', ['Mở màn (Kỳ = Tháng này)'], '',
          ['Khối tổng hợp "· 0 lượt · 0 nhân viên · Khối lượng 0 tấn", khối LƯỢT BỐC XẾP "Số tiền 0", chỉ còn ô Lượt bốc xếp 0 (không bấm được), khối THEO LOẠI BỐC XẾP ẩn',
           'Dòng TỔNG hiện 0 ở Số lượt, Khối lượng, Số tiền', 'Dòng "Không có lượt bốc xếp nào khớp bộ lọc."',
           'Chân bảng không có số trang']),
        C('Thứ tự dòng mặc định', 'P1', NAM, ['Chọn Kỳ = Năm nay', 'Đọc thứ tự các dòng nhân viên', 'Đọc thứ tự các dòng lượt của Lê Văn Trình'], '',
          ['Nhân viên xếp theo Số tiền GIẢM DẦN; bằng nhau thì theo tên',
           'Môi trường thử: 1 Lê Văn Trình 26,097,475 (76 lượt) trước 2 Lê Đình Hướng 22,815,340 (495 lượt), 3 Lê Văn Chiến 22,294,300 — xếp theo tiền, không theo số lượt',
           'Dòng lượt trong 1 nhân viên xếp theo Ngày hạch toán tăng dần (Lê Văn Trình: 1.1 PXH-27919 22/05/2026 15:50, 1.2 PXH-28112 25/05/2026 09:33…)']),
        C('Số thứ tự nhân viên và số dòng lượt', 'P1', KY, ['Chọn Kỳ = Tháng trước', 'Đọc cột STT'], '',
          ['Dòng TỔNG ghi "TỔNG"', 'Dòng nhân viên đánh 1, 2, 3…, chữ đậm', 'Dòng lượt đánh 1.1, 1.2… lại từ .1 trong từng nhân viên']),
        C('Ô chọn cấp mặc định và đổi cấp', 'P1', NAM, ['Chọn Kỳ = Năm nay, quan sát ô chọn cấp ở tiêu đề cột Nhân viên / Phiếu hạch toán', 'Chọn "Chỉ nhân viên"', 'Chọn lại "Đến từng lượt bốc xếp"'], '',
          ['Bước 1: ô chọn cấp mặc định "Đến từng lượt bốc xếp", mọi nhân viên đã bung sẵn dòng lượt',
           'Bước 2: chỉ còn dòng TỔNG và dòng nhân viên; mũi tên mọi dòng ở trạng thái thu', 'Bước 3: bung lại hết; số liệu không đổi, không tải lại']),
        C('Bung / thu riêng 1 nhân viên', 'P2', TRINH, ['Bấm mũi tên trước tên Lê Văn Trình', 'Bấm lại'], '',
          ['Bước 1: chỉ dòng lượt của Lê Văn Trình ẩn, nhân viên khác giữ nguyên', 'Rê chuột vào mũi tên hiện "Hiện các lượt bốc xếp" / "Ẩn các lượt bốc xếp"']),
        C('Mở phiếu từ dòng lượt', 'P1', KY, ['Bấm PXH-43238 ở dòng 1.1', 'Quay lại tab báo cáo, bấm PXK-38147', 'Ở kỳ Năm nay, bấm 1 Phiếu nhập hàng (PNH-…) và Phiếu nhập kho (PNK-…) đi kèm'], '',
          ['Mỗi số phiếu mở đúng màn chi tiết Phiếu xuất hàng / Phiếu xuất kho / Phiếu nhập hàng / Phiếu nhập kho ở TAB MỚI',
           'Tab báo cáo giữ nguyên bộ lọc, trang']),
        C('Tên và mã nhân viên ở dòng nhóm', 'P2', TRINH, ['Rê chuột vào tên ở dòng nhân viên'], '',
          ['Dòng nhóm: tên "Lê Văn Trình", mã "12611013" chữ nhỏ màu xám bên cạnh', 'Rê chuột hiện đủ "Lê Văn Trình - 12611013"']),
        C('Số dòng mặc định mỗi trang và đổi số dòng', 'P0', NHIEU, ['Đọc ô "Số dòng/trang" và đếm số nhân viên trang 1', 'Đổi Số dòng/trang = 20'], '',
          ['Bước 1: mặc định 10, lựa chọn 10 / 20 / 50 / 100; trang 1 có đúng 10 nhân viên (kèm các dòng lượt của họ)',
           'Bước 2: về trang 1, hiện đủ 18 nhân viên; chân bảng "Hiển thị 1–18 / 18 nhân viên"']),
        C('Sang trang sau và về trang trước', 'P0', NHIEU, ['Bấm nút › (trang kế tiếp)', 'Bấm nút ‹'], '',
          ['Bước 1: sang trang 2, chân bảng "Hiển thị 11–18 / 18 nhân viên"', 'Bước 2: về trang 1', 'Dòng TỔNG và khối tổng hợp KHÔNG đổi khi chuyển trang',
           'Không nhân viên nào lặp / thiếu giữa 2 trang; cấp đang chọn (bung / thu) giữ nguyên']),
        C('Về trang đầu, trang cuối và trạng thái nút', 'P1', NHIEU, ['Ở trang 1 quan sát nút « và ‹', 'Bấm »', 'Quan sát nút › và »', 'Bấm «'], '',
          ['Trang 1: « và ‹ mờ, bấm không tác dụng', 'Bước 2: tới trang cuối (trang 2); › và » mờ', 'Bước 4: về trang 1']),
        C('STT liên tục giữa các trang', 'P1', NHIEU, ['Ghi STT dòng nhân viên cuối trang 1', 'Sang trang 2, đọc STT dòng đầu'], '',
          ['Trang 1 kết thúc ở 10 thì trang 2 bắt đầu 11, dòng lượt của nó 11.1, 11.2…', 'Các lượt của 1 nhân viên không bị cắt sang trang khác']),
        C('Tổng số nhân viên ở chân bảng', 'P0', NHIEU, ['Đọc chân bảng', 'So với số "N nhân viên" ở dòng đầu khối tổng hợp'], '',
          ['Chân bảng "Hiển thị 1–10 / 18 nhân viên"; 18 bằng số nhân viên ở khối tổng hợp', 'N từ 1,000 trở lên có dấu phẩy ngăn nghìn']),
        C('Đổi bộ lọc khi đang ở trang giữa thì về trang 1', 'P1', NHIEU, ['Sang trang 2', 'Đổi Kỳ sang Tháng trước'], '', ['Bảng về trang 1 theo kết quả mới']),
        C('Đổi số dòng khi đang ở trang 2 thì về trang 1', 'P2', NHIEU, ['Sang trang 2', 'Đổi Số dòng/trang = 50'], '', ['Bảng về trang 1, hiện tối đa 50 nhân viên']),
        C('Các cột của bảng không cho sắp xếp', 'P2', 'Đang xem báo cáo có dữ liệu.', ['Bấm lần lượt vào tiêu đề từng cột'], '',
          ['Tiêu đề cột không có mũi tên sắp xếp, bấm không đổi thứ tự (thứ tự cố định: nhân viên theo Số tiền giảm dần, lượt theo ngày hạch toán)']),
        C('Thời gian mở màn', 'P1', 'Tài khoản TK-SA, mạng nội bộ.', [MENU + ', đo thời gian tới khi bảng có số liệu', 'Chọn Kỳ = Năm nay, đo thời gian tải'], '',
          ['Bước 1 dưới 15 giây (môi trường thử 08/12/2026 khoảng 10–14 giây, tính cả tải trang)', 'Bước 2 dưới 10 giây, màn không treo; đang tải thì số liệu cũ mờ đi, không xoá trắng']),
        C('Đổi bộ lọc liên tục chỉ hiện kết quả lần cuối', 'P2', 'Đang xem báo cáo.', ['Đổi Kỳ thật nhanh: Năm nay -> Tháng trước -> Tháng này'], '',
          ['Kết quả cuối là kỳ Tháng này; khối tổng hợp, dòng TỔNG, bảng cùng 1 kỳ, không lẫn số của kỳ trước']),
    ]

    # ======================================================================== II. TÌM KIẾM & LỌC
    G2 = [
        C('Giá trị mặc định của các ô lọc', 'P1', SA, ['Mở màn', 'Quan sát các ô lọc'], '',
          ['Kỳ = "Tháng này" (không có nút xoá), Công ty trống (có icon (i): "%s")' % CH.CONG_TY_HINT,
           'Nhân viên, Loại bốc xếp, Phiếu nhập/xuất kho, Phiếu hạch toán trống', 'Không có ô Thời gian']),
        C('Lọc theo Kỳ Tuần này / Tháng trước / Năm nay', 'P0', SA, ['Lần lượt chọn Kỳ = Tuần này, Tháng trước, Năm nay'], 'Ngày hiện tại 08/12/2026',
          ['Báo cáo tải lại NGAY khi chọn (không cần Tìm kiếm), về trang 1',
           'Dòng kỳ lần lượt: "Kỳ tuần này", "Kỳ tháng 11/2026", "Kỳ năm 2026" (theo ngày hạch toán)',
           'Chỉ lượt có ngày hạch toán của phiếu trong khoảng đó',
           'Môi trường thử: Tháng trước 1 lượt / 1 nhân viên / 170,000; Năm nay 2,325 lượt / 18 nhân viên / 185,902,800']),
        C('Chọn Kỳ Tuỳ chọn hiện ô Thời gian', 'P1', 'Đang mở màn.', ['Chọn Kỳ = Tuỳ chọn'], '',
          ['Xuất hiện ô "Thời gian" (ngày bắt đầu -> ngày kết thúc) ngay sau ô Kỳ; ô Phiếu nhập/xuất kho, Phiếu hạch toán xuống hàng 2', 'Báo cáo CHƯA tải lại, vẫn giữ số kỳ cũ']),
        C('Bấm Tìm kiếm khi Tuỳ chọn chưa đủ 2 ngày', 'P0', 'Kỳ = Tuỳ chọn, ô Thời gian trống hoặc mới chọn ngày bắt đầu.', ['Bấm Tìm kiếm'], '',
          ['Báo lỗi "Chọn đủ ngày bắt đầu và ngày kết thúc của kỳ Tuỳ chọn."', 'Báo cáo không tải lại']),
        C('Kỳ Tuỳ chọn đủ 2 ngày thì tải ngay', 'P0', 'Kỳ = Tuỳ chọn.', ['Chọn ngày bắt đầu 01/11/2026, ngày kết thúc 30/11/2026'], 'Thời gian: 01/11/2026 - 30/11/2026',
          ['Báo cáo tải lại ngay, dòng kỳ "Kỳ từ 01/11/2026 đến 30/11/2026 (theo ngày hạch toán)"', 'Số liệu bằng kỳ Tháng trước (1 lượt, 170,000)']),
        C('Tính cả 2 đầu mút của kỳ Tuỳ chọn', 'P1', 'Lượt PXH-43238 hạch toán 07/11/2026 09:42 (Nguyễn Đức Tuân).',
          ['Lọc 07/11/2026 - 07/11/2026', 'Lọc 08/11/2026 - 30/11/2026', 'Lọc 01/11/2026 - 06/11/2026'], '',
          ['Bước 1: có lượt PXH-43238 (tính từ 00:00 đến hết 23:59 ngày cuối)', 'Bước 2, 3: không có lượt PXH-43238']),
        C('Ngày kết thúc trước ngày bắt đầu', 'P1', 'Kỳ = Tuỳ chọn.', ['Thử chọn ngày bắt đầu 30/11/2026, ngày kết thúc 01/11/2026'], 'Thời gian: 30/11/2026 - 01/11/2026',
          ['Lịch không cho chọn ngày kết thúc trước ngày bắt đầu; nếu vẫn gửi được thì báo "Ngày kết thúc phải sau hoặc bằng ngày bắt đầu", báo cáo giữ số cũ',
           'Ghi lại hành vi thực tế vào cột Ghi chú']),
        C('Đổi Kỳ khác Tuỳ chọn thì ô Thời gian bị xoá', 'P2', 'Kỳ = Tuỳ chọn, Thời gian 01/10/2026 - 31/10/2026.', ['Chọn Kỳ = Năm nay', 'Chọn lại Kỳ = Tuỳ chọn'], '',
          ['Bước 1: ô Thời gian biến mất, báo cáo theo năm 2026 (không lọc ngầm theo khoảng ngày cũ)', 'Bước 2: ô Thời gian trống']),
        C('Lọc theo Công ty', 'P0', SA + ' Kỳ Năm nay.', ['Chọn Công ty = CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT', 'Xoá trống ô Công ty'], '',
          ['Bước 1: tải lại ngay; chỉ lượt của nhân viên đang làm việc ở công ty đó', 'Bước 2: trống = mọi công ty, số liệu về 2,325 lượt']),
        C('Đổi Công ty xoá ô phụ thuộc', 'P1', SA + ' Đã chọn 1 Nhân viên và 1 Loại bốc xếp.', ['Đổi ô Công ty sang công ty khác'], '',
          ['Ô Nhân viên và ô Loại bốc xếp bị xoá trống', 'Danh sách 2 ô này tải lại theo công ty mới']),
        C('Danh sách ô Nhân viên', 'P1', SA, ['Bấm ô Nhân viên, đọc danh sách', 'Gõ "Chiến" vào ô tìm của danh sách'], '',
          ['Hiển thị "Mã NV - Tên" (vd "12110292 - Lê Văn Chiến"), xếp theo mã',
           'Chỉ gồm nhân viên CÓ lượt bốc xếp trong phạm vi quyền (mọi kỳ — môi trường thử 22 người, nhiều hơn 18 người của năm 2026)',
           'Bước 2: lọc còn người tên có "Chiến"']),
        C('Lọc theo Nhân viên', 'P0', 'Kỳ Năm nay.', ['Chọn Nhân viên = 12611013 - Lê Văn Trình', 'Xoá ô Nhân viên'], '',
          ['Bước 1: tải lại ngay; chỉ 1 nhóm Lê Văn Trình 76 lượt, 373.5 tấn, 26,097,475 cùng 76 dòng lượt; khối tổng hợp "76 lượt · 1 nhân viên"',
           'Bước 2: về 18 nhân viên']),
        C('Chọn nhân viên không có lượt trong kỳ', 'P1', 'Kỳ Tháng trước; chọn người chỉ có lượt ở tháng khác (vd Lê Văn Trình).', ['Chọn Nhân viên = Lê Văn Trình'], '',
          ['"Không có lượt bốc xếp nào khớp bộ lọc.", TỔNG 0']),
        C('Lọc theo Loại bốc xếp', 'P0', 'Kỳ Năm nay.', ['Mở ô Loại bốc xếp, đọc danh sách', 'Chọn "Bốc xếp hàng"', 'Chọn thêm "Bốc xếp dầu xô, can"'], '',
          ['Danh sách chỉ gồm loại có lượt trong phạm vi (không theo kỳ)', 'Bước 2: chỉ lượt loại Bốc xếp hàng (2 lượt, 360,000); khối THEO LOẠI BỐC XẾP còn 1 loại',
           'Bước 3: lượt của cả 2 loại (4 lượt, 585,000)']),
        C('Tìm Phiếu hạch toán đúng số phiếu', 'P0', 'Kỳ Tháng trước.', ['Nhập "PXH-43238" vào ô Phiếu hạch toán, nhấn Enter'], 'Phiếu hạch toán: PXH-43238',
          ['Chỉ còn Nguyễn Đức Tuân với lượt PXH-43238', 'TỔNG 1 lượt, 170,000']),
        C('Tìm Phiếu hạch toán một phần và không phân biệt hoa thường', 'P1', 'Kỳ Năm nay.', ['Nhập "pxh-279", nhấn Enter', 'Nhập "PNH", nhấn Enter'], '',
          ['Bước 1: còn các lượt có số phiếu chứa "PXH-279" (vd PXH-27919), không phân biệt hoa thường', 'Bước 2: chỉ còn các lượt của Phiếu nhập hàng']),
        C('Tìm Phiếu hạch toán không tồn tại', 'P1', 'Kỳ Năm nay.', ['Nhập "ZZZ999", nhấn Enter'], 'Phiếu hạch toán: ZZZ999',
          ['"Không có lượt bốc xếp nào khớp bộ lọc.", TỔNG 0, không báo lỗi']),
        C('Tìm Phiếu nhập/xuất kho', 'P0', 'Kỳ Tháng trước.', ['Nhập "pxk-38147" vào ô Phiếu nhập/xuất kho, nhấn Enter', 'Nhập "PNK", nhấn Enter'], 'Phiếu nhập/xuất kho: pxk-38147',
          ['Bước 1: còn lượt PXH-43238 (Phiếu xuất kho PXK-38147), không phân biệt hoa thường', 'Bước 2: kỳ Tháng trước không có lượt nhập: "Không có lượt bốc xếp nào khớp bộ lọc."']),
        C('Tìm với ký tự đặc biệt', 'P2', 'Kỳ Năm nay.', ['Lần lượt nhập từng chuỗi ở Test data vào ô Phiếu hạch toán, rồi ô Phiếu nhập/xuất kho, nhấn Enter'], ['%', '_', "' OR 1=1 --", '<b>abc</b>'],
          ['Không báo lỗi hệ thống, màn không treo', 'Chuỗi lạ không làm lộ thêm dữ liệu ngoài phạm vi; ghi lại số kết quả của % và _ vào Ghi chú']),
        C('Khoảng trắng đầu / cuối ô tìm phiếu', 'P2', 'Kỳ Tháng trước.', ['Nhập "  PXH-43238  " vào ô Phiếu hạch toán, nhấn Enter'], '', ['Kết quả giống khi nhập "PXH-43238" (khoảng trắng bị bỏ)']),
        C('Giới hạn độ dài ô tìm phiếu', 'P2', 'Đang mở màn.', ['Dán chuỗi 500 ký tự vào ô Phiếu hạch toán, nhấn Enter'], 'Chuỗi "abcde" lặp 100 lần',
          ['Ô nhận chuỗi, không báo lỗi hệ thống', 'Bảng "Không có lượt bốc xếp nào khớp bộ lọc."']),
        C('Gõ ô tìm phiếu chưa Enter thì chưa lọc', 'P1', 'Kỳ Năm nay.', ['Gõ "PXH-27919" vào ô Phiếu hạch toán, không nhấn Enter', 'Nhấn Enter', 'Gõ "PXK-23303" vào ô Phiếu nhập/xuất kho, bấm nút Tìm kiếm'], '',
          ['Bước 1: bảng chưa đổi', 'Bước 2: lọc theo phiếu, về trang 1', 'Bước 3: nút Tìm kiếm cho kết quả giống Enter, thoả cả 2 ô']),
        C('Xoá nội dung ô tìm phiếu', 'P1', 'Đang lọc Phiếu hạch toán PXH-27919, kỳ Năm nay.', ['Xoá hết nội dung ô', 'Nhấn Enter'], '',
          ['Bước 1: bảng chưa đổi', 'Bước 2: về đủ 18 nhân viên của kỳ']),
        C('Kết hợp nhiều điều kiện lọc', 'P1', SA + ' Kỳ Năm nay.', ['Chọn Công ty', 'Chọn Nhân viên thuộc công ty đó', 'Chọn Loại bốc xếp', 'Nhập Phiếu hạch toán, nhấn Enter'], '',
          ['Kết quả thoả ĐỒNG THỜI mọi điều kiện', 'Khối tổng hợp, TỔNG, chân bảng tính lại theo kết quả; bảng về trang 1']),
        C('Ẩn / hiện các ô lọc', 'P2', 'Đang mở màn.', ['Bấm "Ẩn tìm kiếm nâng cao"', 'Bấm "Tìm kiếm nâng cao"'], '',
          ['Bước 1: các ô lọc thu gọn; nút đổi chữ "Tìm kiếm nâng cao"', 'Bước 2: các ô hiện lại, giá trị đã chọn giữ nguyên']),
        C('Cài đặt bộ lọc', 'P2', 'Đang mở màn.', ['Bấm "Cài đặt bộ lọc"', 'Bỏ tích "Loại bốc xếp", bấm Lưu', 'Mở lại, bấm "Khôi phục mặc định", Lưu'], '',
          ['Cửa sổ "Cài đặt bộ lọc": "Tích chọn trường lọc muốn hiển thị; kéo biểu tượng kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình."; danh sách Kỳ, Công ty, Nhân viên, Loại bốc xếp, Phiếu nhập/xuất kho, Phiếu hạch toán; nút Lưu, Khôi phục mặc định, Đóng',
           'Bước 2: ô Loại bốc xếp ẩn khỏi bộ lọc', 'Bước 3: các ô về như ban đầu']),
        C('Tổng số và phân trang sau khi lọc', 'P1', NHIEU, ['Ghi N = 18 ở chân bảng', 'Lọc thêm 1 Loại bốc xếp', 'Đọc chân bảng, chuyển trang'], '',
          ['Chân bảng "Hiển thị 1–… / M nhân viên" với M ≤ 18, bằng số nhân viên còn lại; số trang tính theo M']),
        C('Nút Xóa lọc đưa mọi ô về mặc định', 'P0', 'Đã đổi Kỳ, Công ty, Nhân viên, Loại bốc xếp, Phiếu nhập/xuất kho, Phiếu hạch toán.', ['Bấm "Xóa lọc"'], '',
          ['Kỳ về Tháng này, các ô khác trống, ô Thời gian biến mất', 'Báo cáo tải lại kỳ Tháng này từ trang 1']),
        C('Xóa lọc khi không có quyền tổng công ty', 'P1', 'Tài khoản TK-CT có mức Công ty; ô Công ty khoá ở công ty A.', ['Đổi Kỳ', 'Bấm Xóa lọc'], '',
          ['Kỳ về Tháng này; ô Công ty VẪN khoá ở công ty A']),
        C('Chuyển màn khác rồi quay lại', 'P1', 'Đang xem kỳ Năm nay có lọc thêm.', ['Vào màn khác trên menu', 'Quay lại báo cáo bằng menu'], '',
          ['Bộ lọc về mặc định (Kỳ = Tháng này), báo cáo tải kỳ Tháng này (màn không ghi nhớ bộ lọc)']),
        C('Tải lại trang (F5)', 'P1', 'Đang xem kỳ Năm nay có lọc thêm.', ['Nhấn F5'], '', ['Bộ lọc về mặc định, báo cáo tải kỳ Tháng này']),
        C('Mở màn ở tab mới', 'P2', 'Tab 1 đang lọc kỳ Năm nay.', ['Mở tab mới, vào báo cáo bằng menu', 'Quay lại tab 1'], '',
          ['Tab 2: bộ lọc mặc định (Tháng này)', 'Tab 1: giữ nguyên bộ lọc và kết quả đang xem']),
        C('Tài khoản khác trên cùng trình duyệt', 'P2', 'Có 2 tài khoản A, B.', ['A mở báo cáo, lọc kỳ Năm nay', 'Đăng xuất, đăng nhập B, mở báo cáo'], '',
          ['B thấy bộ lọc mặc định và số liệu theo phạm vi của B, không thấy bộ lọc / số liệu của A']),
    ]

    # ======================================================================== III. SỐ LIỆU
    G3 = [
        C('Dòng TỔNG bằng tổng các dòng nhân viên mọi trang', 'P0', NAM, ['Chọn "Chỉ nhân viên", Số dòng/trang 20', 'Cộng Số lượt, Khối lượng, Số tiền 18 dòng nhân viên'], '',
          ['Số lượt 76 + 495 + 497 + … + 1 = 2,325; Khối lượng = 23,580.92; Số tiền = 185,902,800 = dòng TỔNG', 'Dòng TỔNG không đổi khi sang trang 2 (10 dòng/trang)']),
        C('Dòng nhân viên bằng tổng các dòng lượt', 'P0', 'Kỳ Tháng trước: Nguyễn Đức Tuân 1 lượt; kỳ Năm nay: Trần Thị Liễu 3 lượt, 37 tấn, 925,800.',
          ['Bung Trần Thị Liễu (kỳ Năm nay), cộng Khối lượng và Số tiền các dòng lượt', 'Đếm số dòng lượt'], '',
          ['Tổng các dòng lượt = Khối lượng 37, Số tiền 925,800 của dòng nhân viên', 'Số dòng lượt = 3 = Số lượt của dòng nhân viên']),
        C('Số tiền là tiền công của nhân viên trên lượt', 'P0', 'Lượt PXH-43238 có Nguyễn Đức Tuân bốc xếp, tiền công 170,000.', ['Mở PXH-43238 tab Bốc xếp, đọc tiền công Nguyễn Đức Tuân', 'So với dòng 1.1 trên báo cáo kỳ Tháng trước'], '',
          ['Số tiền 170,000 bằng tiền công ghi trên phiếu (không cộng VAT)']),
        C('Lượt nhiều người bốc xếp', 'P0', 'Kỳ Năm nay: có lượt cùng 1 Phiếu nhập hàng mà nhiều nhân viên cùng bốc (vd nhóm Đỗ Lâm Tùng, Nguyễn Thế Hiến, Nguyễn Mạnh Tuấn. cùng ~3,000 tấn).',
          ['Lọc Phiếu hạch toán = số phiếu của 1 lượt nhiều người, nhấn Enter', 'Đọc các nhóm nhân viên'], '',
          ['Lượt đó hiện dưới TỪNG nhân viên tham gia, mỗi người được tính đủ khối lượng lượt', 'Số tiền mỗi người là tiền công riêng ghi trên phiếu',
           'Lưu ý: dòng TỔNG cộng lặp khối lượng / số lượt của lượt nhiều người — đúng thiết kế, không ghi Failed']),
        C('Tính cả lượt công ty tự bốc và thuê ngoài', 'P1', 'Kỳ có lượt loại thuê "Công ty" và lượt "Thuê ngoài" có người bốc xếp.', ['Tìm Phiếu hạch toán của 2 lượt đó'], '',
          ['Cả 2 lượt có trên báo cáo theo nhân viên (khác báo cáo theo nhà cung cấp chỉ tính thuê ngoài)']),
        C('Ngày hạch toán là ngày hạch toán sớm nhất của phiếu', 'P1', 'Có phiếu có nhiều bút toán hạch toán khác ngày, hoặc phiếu lập trước rồi hạch toán sau.',
          ['Đọc cột Ngày hạch toán và Ngày bốc xếp của dòng lượt', 'Mở phiếu, so ngày hạch toán và ngày lập'], '',
          ['Ngày hạch toán = ngày hạch toán SỚM NHẤT của phiếu (có giờ)', 'Ngày bốc xếp = ngày giờ lập phiếu (vd PXH-43238 cùng 07/11/2026 09:42)']),
        C('Cột Nhập/Xuất và Phiếu nhập/xuất kho', 'P1', TRINH, ['Mở popup / bung Lê Văn Trình, đọc dòng PXH-27919 và PNH-10940'], '',
          ['PXH-27919: "Xuất", PXK-23303', 'PNH-10940: "Nhập", PNK-07766']),
        C('Khối LƯỢT BỐC XẾP khớp bảng', 'P0', NAM, ['Đọc khối LƯỢT BỐC XẾP', 'So với dòng TỔNG'], '',
          ['Lượt bốc xếp 2,325 = Lượt nhập hàng 743 + Lượt xuất hàng 1,582 = Số lượt dòng TỔNG', '"Số tiền 185,902,800" = Số tiền dòng TỔNG']),
        C('Khối THEO LOẠI BỐC XẾP khớp bảng', 'P1', NAM, ['Cộng số lượt và số tiền 10 ô loại'], '',
          ['Tổng số lượt = 2,325; tổng số tiền = 185,902,800', 'Ô xếp theo số tiền giảm dần; "10 loại" = số ô']),
        C('Lọc Công ty theo công ty của nhân viên', 'P1', SA + ' Nhân viên A thuộc công ty X bốc xếp cho phiếu của công ty Y.', ['Chọn Công ty = X', 'Chọn Công ty = Y'], '',
          ['Bước 1: có nhóm nhân viên A', 'Bước 2: không có A (lọc theo công ty của nhân viên, không theo công ty của phiếu)']),
        C('Phiếu chưa hạch toán không lên báo cáo', 'P0', 'Có Phiếu nhập hàng có lượt bốc xếp, người bốc xếp nhưng chưa hạch toán.', ['Lọc kỳ chứa ngày lập phiếu', 'Tìm phiếu đó'], '',
          ['Lượt của phiếu chưa hạch toán KHÔNG có trên báo cáo', 'Sau khi phiếu được hạch toán: lượt xuất hiện ở kỳ chứa ngày hạch toán']),
        C('Định dạng số', 'P1', NAM, ['Đọc các cột số'], '',
          ['Số có dấu phẩy ngăn nghìn (vd 185,902,800); khối lượng lẻ hiện tối đa 2 chữ số sau dấu chấm (vd 23,580.92, 916.22)',
           'Dòng nhóm / TỔNG bằng 0 hiện "0"; ô khối tổng hợp bằng 0 thì ẩn (trừ ô Lượt bốc xếp)']),
        C('Định dạng ngày giờ', 'P2', 'Báo cáo có lượt.', ['Đọc cột Ngày hạch toán, Ngày bốc xếp ở dòng lượt và trong popup'], '',
          ['Dạng dd/mm/yyyy HH:mm (vd "07/11/2026 09:42")']),
        C('Số liệu đúng phạm vi quyền ở mọi con số', 'P1', 'Tài khoản không có quyền.', ['Mở báo cáo', 'So khối tổng hợp, TỔNG, popup'], '',
          ['Mọi con số chỉ gồm ' + CH.PV_MINH]),
    ]

    # ======================================================================== IV. XEM CHI TIẾT
    G4 = [
        C('Mở popup từ số lượt dòng TỔNG', 'P0', NAM, ['Bấm số lượt 2,325 ở dòng TỔNG'], '',
          ['Popup tiêu đề "Tất cả lượt bốc xếp", dòng phụ "2,325 lượt · Số tiền: 185,902,800 · Kỳ năm 2026"',
           'Có đủ ô lọc: Phiếu hạch toán / phiếu nhập xuất kho, Nhân viên, Nhập / xuất, Loại bốc xếp; nút Tìm kiếm, Làm mới; dòng đếm "2325 / 2325 lượt"']),
        C('Mở popup từ dòng nhân viên', 'P0', TRINH, ['Bấm số lượt 76 ở dòng Lê Văn Trình'], '',
          ['Tiêu đề "Lê Văn Trình - 12611013", dòng phụ "76 lượt · Số tiền: 26,097,475 · Kỳ năm 2026"',
           'Chỉ lượt của Lê Văn Trình; ô "Nhân viên" bị ẩn', 'Số dòng = 76, dòng đếm "76 / 76 lượt"']),
        C('Mở popup từ ô Lượt nhập hàng / Lượt xuất hàng', 'P1', NAM, ['Bấm số 743 ở ô Lượt nhập hàng của khối tổng hợp'], '',
          ['Tiêu đề "Lượt nhập hàng"; 743 lượt, chỉ lượt của Phiếu nhập hàng; ô "Nhập / xuất" bị ẩn']),
        C('Mở popup từ 1 loại bốc xếp', 'P1', NAM, ['Bấm số lượt 2 của loại "Bốc xếp hàng"'], '',
          ['Tiêu đề "Loại bốc xếp: Bốc xếp hàng"; chỉ 2 lượt loại đó; ô "Loại bốc xếp" bị ẩn']),
        C('Số 0 không bấm được', 'P2', 'Kỳ Tháng này (không có lượt).', ['Bấm số 0 ở dòng TỔNG / ô Lượt bốc xếp'], '', ['Số 0 là chữ thường, không gạch chân, bấm không mở popup']),
        C('Các cột của popup', 'P1', TRINH, ['Mở popup Lê Văn Trình, đọc tiêu đề cột'], '',
          ['STT | Nhân viên | Ngày hạch toán | Phiếu hạch toán | Ngày bốc xếp | Phiếu nhập/xuất kho | Nhập/Xuất | Loại bốc xếp | Khối lượng (tấn) | Số tiền',
           'Cột Nhân viên ghi tên, mã chữ nhỏ dòng dưới', 'Mặc định 20 dòng/trang (lựa chọn 20 / 50 / 100), chân "Hiển thị 1–20 / 76 lượt"']),
        C('Tìm trong popup theo số phiếu', 'P0', TRINH, ['Gõ "pxh-279" vào ô "Phiếu hạch toán / phiếu nhập xuất kho"', 'Gõ "pnk-077"', 'Xoá hết chữ trong ô'], '',
          ['Lọc ngay tại chỗ khi gõ, không phân biệt hoa thường, theo cả số phiếu hạch toán và số phiếu nhập / xuất kho', 'Bước 1: còn PXH-27919; bước 2: còn PNH-10940 (PNK-07766); dòng đếm "a / 76 lượt" giảm theo',
           'Bước 3: về đủ 76 dòng']),
        C('Lọc trong popup bằng các ô chọn', 'P1', 'Popup "Tất cả lượt bốc xếp" kỳ Năm nay.', ['Chọn "Xuất" ở ô Nhập / xuất', 'Chọn 1 loại ở ô Loại bốc xếp', 'Chọn 1 người ở ô Nhân viên', 'Bấm "Làm mới"'], '',
          ['Bước 1–3: dòng đếm giảm theo, về trang 1', 'Bước 4: bỏ hết lọc, về đủ 2,325 dòng']),
        C('Không có dòng khớp lọc trong popup', 'P2', 'Đang mở popup.', ['Gõ "zzz999" vào ô tìm'], '', ['Bảng "Không có lượt bốc xếp nào khớp bộ lọc.", dòng đếm "0 / N lượt"']),
        C('Sắp xếp trong popup', 'P1', TRINH, ['Bấm tiêu đề cột Số tiền', 'Bấm lần nữa', 'Bấm tiêu đề Ngày hạch toán'], '',
          ['Bước 1, 2: tăng / giảm theo số tiền', 'Bước 3: theo ngày giờ đúng thứ tự thời gian (không theo chữ)', 'Sắp xếp trên tập đang lọc, giữ khi chuyển trang trong popup']),
        C('Phân trang trong popup', 'P2', TRINH, ['Sang trang 2', 'Đổi Số dòng/trang = 50'], '', ['Trang 2: STT liên tục 21, 22…; chân "Hiển thị 21–40 / 76 lượt"', 'Đổi số dòng về trang 1']),
        C('Mở phiếu từ popup', 'P1', 'Đang mở popup.', ['Bấm số Phiếu hạch toán', 'Bấm số Phiếu nhập/xuất kho'], '', ['Mở đúng phiếu ở tab mới; popup vẫn mở ở tab cũ']),
        C('In danh sách của popup', 'P1', 'Đang mở popup Lê Văn Trình.', ['Bấm "In danh sách"', 'Bỏ tích vài cột, bấm In'], '',
          ['Cửa sổ "In danh sách", "Chọn cột in" liệt kê đúng các cột của popup (Nhân viên, Ngày hạch toán, Phiếu hạch toán, Ngày bốc xếp, Phiếu nhập/xuất kho, Nhập/Xuất, Loại bốc xếp, Khối lượng (tấn), Số tiền), tích sẵn hết, nút In / Hủy',
           'Bản xem trước "%s", có dòng "Lê Văn Trình - 12611013", chỉ các cột đã chọn, đúng các dòng đang lọc trong popup' % CH.TIEU_DE_DS]),
        C('Xuất Excel danh sách của popup', 'P1', 'Đang mở popup Lê Văn Trình kỳ Năm nay.', ['Bấm "Xuất Excel danh sách"', 'Bấm "Xuất Excel"', 'Mở file'], '',
          ['Cửa sổ chọn cột "Chọn cột xuất"', 'Tải file "danh_sach_luot_boc_xep_<yyyymmdd>.xlsx"',
           'File: tiêu đề "%s", dòng "Lê Văn Trình - 12611013", dòng "Kỳ năm 2026 (theo ngày hạch toán)", dòng "76 lượt · Khối lượng: 373.5 tấn · Số tiền: 26,097,475 VND", 76 dòng lượt, dòng TỔNG 373.5 / 26,097,475' % CH.TIEU_DE_DS]),
        C('Đóng popup và mở lại', 'P1', 'Đang mở popup đã lọc / sắp xếp / sang trang 2.', ['Bấm "Đóng"', 'Mở lại popup cùng con số'], '',
          ['Bước 1: về báo cáo, giữ bộ lọc và trang', 'Bước 2: popup ở trạng thái sạch (không lọc, không sắp xếp, trang 1)', 'Nút × góc phải đóng giống nút Đóng']),
        C('Popup theo đúng bộ lọc báo cáo', 'P1', 'Báo cáo đang lọc Loại bốc xếp = Bốc xếp hàng, kỳ Năm nay.', ['Bấm số lượt dòng TỔNG'], '',
          ['Popup chỉ gồm lượt thoả bộ lọc báo cáo (2 lượt Bốc xếp hàng); số dòng = số lượt dòng TỔNG']),
    ]

    # ======================================================================== V. TÙY CHỈNH CỘT
    nC = len(COT_SO) + 2
    G5 = [
        C('Mở cửa sổ Tuỳ chỉnh cột', 'P1', 'Đang mở màn.', ['Bấm nút biểu tượng cột (Cấu hình cột hiển thị)'], '',
          ['Cửa sổ "Tuỳ chỉnh cột", dòng "Tích chọn cột cần hiển thị, kéo biểu tượng kéo để đổi thứ tự cột trên bảng."',
           'Danh sách: STT, %s, %s; nút Chọn tất cả, Bỏ chọn hết, Lưu, Đóng; dòng "Đang chọn %d/%d cột"' % (COT_CAY, ', '.join(COT_SO), nC, nC)]),
        C('Cột bắt buộc không ẩn được', 'P1', 'Đang mở cửa sổ Tuỳ chỉnh cột.', ['Thử bỏ tích / kéo cột STT và %s' % COT_CAY, 'Bấm "Bỏ chọn hết"'], '',
          ['2 cột này luôn tích, không kéo được, luôn đứng đầu', 'Bỏ chọn hết chỉ bỏ các cột số liệu']),
        C('Ẩn cột rồi lưu', 'P0', 'Đang mở cửa sổ Tuỳ chỉnh cột.', ['Bỏ tích "Ngày bốc xếp"', 'Bấm Lưu'], '',
          ['Cửa sổ đóng, bảng không còn cột Ngày bốc xếp (cả dòng TỔNG, dòng lượt)', 'Số liệu các cột khác không đổi, bộ lọc giữ nguyên']),
        C('Hiện lại cột đã ẩn', 'P1', 'Cột Ngày bốc xếp đang ẩn.', ['Mở Tuỳ chỉnh cột, tích lại Ngày bốc xếp, Lưu'], '', ['Cột hiện lại đúng vị trí đã lưu']),
        C('Kéo đổi thứ tự cột', 'P1', 'Đang mở cửa sổ Tuỳ chỉnh cột.', ['Kéo biểu tượng kéo của "Số tiền" lên ngay sau %s' % COT_CAY, 'Bấm Lưu'], '',
          ['Bảng hiện cột Số tiền ngay sau cột %s, dòng TỔNG, dòng nhân viên, dòng lượt đổi theo' % COT_CAY]),
        C('Đóng không lưu', 'P2', 'Đang mở cửa sổ Tuỳ chỉnh cột.', ['Bỏ tích vài cột', 'Bấm Đóng'], '', ['Bảng giữ cấu hình cũ']),
        C('Giữ cấu hình sau F5 và theo tài khoản', 'P1', 'Tài khoản A đã ẩn 1 cột.', ['Nhấn F5', 'Đăng nhập tài khoản B, mở báo cáo'], '',
          ['A: sau F5 vẫn ẩn cột đó', 'B: thấy đủ cột (cấu hình lưu riêng từng tài khoản và từng màn, không ảnh hưởng báo cáo tổng hợp theo nhân viên)']),
        C('Tuỳ chỉnh cột không ảnh hưởng In / Xuất Excel', 'P2', 'Đã ẩn cột Ngày bốc xếp.', ['Bấm In báo cáo, xem danh sách "Chọn cột in"', 'Bấm Xuất Excel, xem "Chọn cột xuất"'], '',
          ['Cả 2 cửa sổ vẫn liệt kê và tích sẵn cột Ngày bốc xếp (In / Excel chọn cột riêng)']),
    ]

    # ======================================================================== VI. XUẤT EXCEL
    G6 = [
        C('Mở cửa sổ Xuất Excel', 'P1', 'Báo cáo đã tải.', ['Bấm "Xuất Excel"'], '',
          ['Cửa sổ "Xuất Excel" có 2 lựa chọn: "Xuất bảng tổng hợp" (chọn sẵn, "Đúng bảng đang xem, đủ mọi trang và mọi lượt, kèm dòng TỔNG.") và "Xuất danh sách lượt bốc xếp" ("Mỗi dòng 1 lượt bốc xếp, đúng bộ lọc báo cáo hiện tại.")',
           'Khối "Chọn cột xuất": %s, tích sẵn hết, ô "Chọn tất cả"; icon (i) ghi cột luôn được xuất' % ', '.join(COT_SO), 'Nút "Xuất Excel" (xanh lá), "Hủy"']),
        C('Xuất bảng tổng hợp đủ cột', 'P0', KY, ['Chọn Kỳ = Tháng trước', 'Bấm Xuất Excel > "Xuất Excel"', 'Mở file'], '',
          ['Tải file "%s"' % CH.FILE, 'Dòng 1 logo công ty; dòng 2 "%s"; dòng 3 "Kỳ tháng 11/2026 (theo ngày hạch toán)"' % CH.TIEU_DE_IN,
           'Hàng tiêu đề: STT, %s, %s' % (COT_CAY, ', '.join(COT_SO)),
           'Dòng TỔNG 1 / 2 / 170,000; dòng "I" Nguyễn Đức Tuân - 10610027; dòng "1" PXH-43238, 07/11/2026 09:42, PXK-38147, Xuất, 2, 170,000', 'Cuối file "Ngày dd Tháng mm Năm yyyy", "Người lập"']),
        C('Xuất một số cột', 'P1', 'Đang mở cửa sổ Xuất Excel.', ['Bỏ tích "Khối lượng (tấn)"', 'Bấm Xuất Excel'], '', ['File không có cột Khối lượng (tấn), các cột khác giữ đúng thứ tự']),
        C('Không chọn cột nào', 'P1', 'Đang mở cửa sổ Xuất Excel.', ['Bỏ tích "Chọn tất cả"', 'Bấm Xuất Excel'], '',
          ['Chữ đỏ "Vui lòng chọn ít nhất 1 cột để xuất", cửa sổ không đóng, không tải file']),
        C('Xuất danh sách lượt bốc xếp', 'P0', KY, ['Chọn "Xuất danh sách lượt bốc xếp", bấm Xuất Excel', 'Mở file'], '',
          ['Tải "danh_sach_luot_boc_xep_<yyyymmdd>.xlsx"; tiêu đề "%s"' % CH.TIEU_DE_DS,
           'Dòng "1 lượt · Khối lượng: 2 tấn · Số tiền: 170,000 VND"',
           'Mỗi lượt 1 dòng với các cột Nhân viên, Ngày hạch toán, Phiếu hạch toán, Ngày bốc xếp, Phiếu nhập/xuất kho, Nhập/Xuất, Loại bốc xếp, Khối lượng (tấn), Số tiền; dòng TỔNG cuối']),
        C('Xuất lấy mọi trang theo bộ lọc', 'P0', NHIEU, ['Đứng ở trang 1 (10 nhân viên)', 'Xuất bảng tổng hợp'], '',
          ['File có đủ 18 nhân viên và mọi dòng lượt (2,325), không chỉ trang đang xem; dòng TỔNG = màn hình']),
        C('Xuất khi không có dữ liệu', 'P2', 'Kỳ Tháng này (không có lượt).', ['Bấm Xuất Excel > Xuất Excel'], '',
          ['Không báo lỗi, vẫn tải file; file có tiêu đề, dòng kỳ, hàng tên cột, dòng TỔNG bằng 0']),
        C('Định dạng số và tiếng Việt trong file', 'P1', 'File vừa xuất có số liệu.', ['Bấm 1 ô Số tiền, xem thanh công thức', 'Chọn cả cột Số tiền, xem tổng ở thanh trạng thái', 'Đọc cột tên'], '',
          ['Ô số là kiểu SỐ (cộng được, không cảnh báo số lưu dạng chữ), hiển thị 1,234,567; khối lượng lẻ giữ chữ số thập phân', 'Ngày dạng dd/mm/yyyy HH:mm',
           'Tiếng Việt có dấu, ký tự (&, /, -, ngoặc, >=, =>) hiển thị đúng']),
        C('Hủy cửa sổ Xuất Excel', 'P2', 'Đang mở cửa sổ Xuất Excel.', ['Bấm Hủy (hoặc ×)'], '', ['Đóng cửa sổ, không tải file; mở lại về mặc định (bảng tổng hợp, chọn hết cột)']),
    ]

    # ======================================================================== VII. IN
    G7 = [
        C('Mở cửa sổ In báo cáo', 'P1', 'Báo cáo đã tải.', ['Bấm "In báo cáo"'], '',
          ['Cửa sổ "In báo cáo": "In bảng tổng hợp" (chọn sẵn), "In danh sách lượt bốc xếp"; khối "Chọn cột in" tích sẵn hết; nút In, Hủy']),
        C('In bảng tổng hợp', 'P0', KY, ['Chọn Kỳ = Tháng trước', 'Bấm In báo cáo > In'], '',
          ['Cửa sổ "%s" với nút In và ×' % CH.XEM_TRUOC,
           'Bản in: tiêu đề công ty, "%s", dòng "Kỳ tháng 11/2026 (theo ngày hạch toán)", bảng gồm dòng TỔNG, dòng nhân viên in đậm (STT I), dòng lượt (STT 1)' % CH.TIEU_DE_IN,
           'Cuối bản in "Ngày dd Tháng mm Năm yyyy", "Người lập (Ký, họ tên)"']),
        C('In danh sách lượt bốc xếp', 'P1', KY, ['Chọn "In danh sách lượt bốc xếp", bấm In'], '',
          ['Cửa sổ "Xem trước danh sách lượt bốc xếp"; bản in "%s", mỗi lượt 1 dòng, đủ mọi trang theo bộ lọc' % CH.TIEU_DE_DS]),
        C('In theo cột đã chọn', 'P1', 'Đang mở cửa sổ In báo cáo.', ['Bỏ tích 2 cột, bấm In'], '', ['Bản in không có 2 cột đã bỏ; cột STT và %s luôn có' % COT_CAY]),
        C('Không chọn cột nào khi in', 'P1', 'Đang mở cửa sổ In báo cáo.', ['Bỏ tích "Chọn tất cả"', 'Bấm In'], '', ['Chữ đỏ "Vui lòng chọn ít nhất 1 cột để in", cửa sổ không đóng']),
        C('In vượt 2.000 dòng', 'P2', NAM + ' Bản danh sách 2,325 dòng; bản tổng hợp 18 + 2,325 dòng.', ['Chọn In danh sách lượt bốc xếp > In', 'Chọn In bảng tổng hợp > In'], '',
          ['Bản xem trước chỉ hiện "Danh sách có 2,325 dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài."',
           'Bước 2: tương tự với N = 2,343']),
        C('In ra máy in và đóng xem trước', 'P2', 'Đang ở cửa sổ xem trước.', ['Bấm In', 'Bấm ×'], '', ['Bước 1: hộp thoại in của trình duyệt mở, không mở tab mới', 'Bước 2: đóng xem trước, về báo cáo giữ nguyên']),
    ]

    # ======================================================================== VIII. RÀNG BUỘC
    G8 = [
        C('Lập phiếu có bốc xếp mới thì báo cáo tăng', 'P0', 'Ghi lại số nền dòng TỔNG và dòng nhân viên Z kỳ Tháng này.',
          ['Lập Phiếu xuất hàng có lượt bốc xếp, người bốc xếp Z, tiền công 50,000, khối lượng 2', 'Hạch toán phiếu', 'Mở lại báo cáo'], 'Tiền công Z: 50,000; Khối lượng: 2',
          ['Trước khi hạch toán: báo cáo chưa đổi', 'Sau hạch toán: Số lượt TỔNG và dòng Z tăng 1; Số tiền tăng 50,000; Khối lượng tăng 2; Lượt xuất hàng tăng 1; dưới Z có thêm dòng lượt của phiếu mới']),
        C('Sửa tiền công trên phiếu thì báo cáo đổi theo', 'P1', 'Lượt của Z đang có trên báo cáo; phiếu còn sửa được.', ['Sửa tiền công của Z trên lượt từ 50,000 thành 80,000, lưu', 'Mở lại báo cáo'], '',
          ['Dòng lượt của Z ghi 80,000; dòng Z và TỔNG tăng 30,000']),
        C('Phiếu hạch toán sang kỳ khác', 'P1', 'Phiếu lập tháng 12 nhưng hạch toán ngày thuộc tháng 11.', ['Xem kỳ Tháng này và Tháng trước'], '',
          ['Lượt nằm ở kỳ Tháng trước (theo ngày hạch toán), không ở Tháng này']),
        C('Khớp với báo cáo tổng hợp theo nhân viên cùng kỳ', 'P1', 'Cùng tài khoản, kỳ Năm nay.',
          ['Ghi số lượt / khối lượng / số tiền của Lê Văn Trình ở báo cáo này', 'Mở Báo cáo cẩu hàng bốc xếp theo nhân viên cùng kỳ, cùng công ty'], '',
          ['Dòng Lê Văn Trình ở báo cáo tổng hợp có cùng 76 lượt, 373.5 tấn, 26,097,475', 'Dòng TỔNG 2 báo cáo bằng nhau (2,325 lượt, 185,902,800)']),
    ]

    # ======================================================================== IX. PHÂN QUYỀN
    G9 = [
        C('Không có quyền vẫn mở được màn', 'P0', 'Tài khoản TK-NV không có quyền "%s".' % Q, ['Đăng nhập TK-NV', MENU], '',
          ['Mục menu hiện, màn mở bình thường, không báo thiếu quyền', 'Ô Công ty khoá ở công ty của TK-NV',
           'Chỉ thấy ' + CH.PV_MINH + ' (tối đa 1 nhóm nhân viên là chính mình)', 'Nút In báo cáo, Xuất Excel, Cấu hình cột vẫn hiện và dùng được (màn không có nút cần quyền riêng)']),
        C('Quyền mức Công ty', 'P0', 'TK-CT có Vai trò cấp "%s" mức Công ty, đang làm việc ở công ty A.' % Q, ['Đăng nhập TK-CT', 'Mở báo cáo kỳ Năm nay'], '',
          ['Ô Công ty khoá ở công ty A', 'Chỉ thấy ' + CH.PV_CTY + ' (A)', 'Không thấy nhân viên của công ty khác; TỔNG nhỏ hơn hoặc bằng số của TK-SA']),
        C('Quyền mức Tổng công ty', 'P0', SA, ['Đăng nhập TK-SA', 'Mở báo cáo kỳ Năm nay', 'Chọn / bỏ ô Công ty'], '',
          ['Ô Công ty mở, liệt kê các công ty đang hoạt động; trống = mọi công ty', 'Thấy lượt của mọi nhân viên, mọi công ty (môi trường thử 18 nhân viên)']),
        C('Có 2 Vai trò khác mức thì lấy mức lớn hơn', 'P1', 'Tài khoản có Vai trò mức Công ty và Vai trò mức Tổng công ty.', ['Đăng nhập', 'Mở báo cáo'], '',
          ['Ô Công ty mở, số liệu như TK-SA']),
        C('Đổi công ty đang làm việc', 'P1', 'TK-CT có mức Công ty ở công ty A và B.', ['Đang làm việc công ty A, mở báo cáo', 'Chuyển công ty làm việc sang B, mở lại báo cáo'], '',
          ['Bước 1: số liệu nhân viên công ty A', 'Bước 2: ô Công ty khoá ở B, số liệu chỉ của nhân viên B, không còn của A']),
        C('Mở màn bằng đường dẫn trực tiếp khi không có quyền', 'P1', 'TK-NV không có quyền; biết đường dẫn màn.', ['Dán đường dẫn màn vào thanh địa chỉ, nhấn Enter'], '',
          ['Màn mở như vào từ menu, chỉ thấy ' + CH.PV_MINH]),
        C('Đổi quyền giữa lúc đang xem', 'P1', 'TK-CT đang mở báo cáo.', ['Quản trị gỡ Vai trò mức Công ty của TK-CT', 'Ở màn đang mở, bấm Tìm kiếm', 'Nhấn F5'], '',
          ['Bước 2: số liệu thu hẹp ngay về ' + CH.PV_MINH, 'Không lúc nào hiện số ngoài phạm vi mới']),
        C('Phạm vi áp cho popup, bản In và file Excel', 'P1', 'TK-NV không có quyền, có lượt trong kỳ.', ['Mở popup "Tất cả lượt bốc xếp"', 'In báo cáo', 'Xuất Excel'], '',
          ['Popup, bản in, file đều chỉ có ' + CH.PV_MINH + '; TỔNG khớp màn hình']),
        C('Người dùng không có quyền đổi ô Công ty', 'P2', 'TK-CT mức Công ty.', ['Thử bấm ô Công ty', 'Bấm Xóa lọc'], '', ['Ô Công ty mờ, không mở được danh sách; Xóa lọc vẫn giữ công ty của mình']),
    ]
    return [
        ('HIỂN THỊ TRANG & TRUY CẬP', G1),
        ('TÌM KIẾM & LỌC DANH SÁCH', G2),
        ('SỐ LIỆU BÁO CÁO', G3),
        ('XEM CHI TIẾT DANH SÁCH LƯỢT BỐC XẾP', G4),
        ('TÙY CHỈNH CỘT', G5),
        ('XUẤT DANH SÁCH EXCEL', G6),
        ('IN BÁO CÁO', G7),
        ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', G8),
        ('PHÂN QUYỀN', G9),
    ]


def description():
    j = '\n'.join
    return [
        ('1. Mục đích tính năng', j(['Báo cáo chỉ đọc: chi tiết từng lượt bốc xếp và tiền công của mỗi nhân viên trong kỳ.',
                                     'Chức năng: Xem báo cáo, Tìm kiếm / lọc, Xem danh sách lượt bốc xếp (popup), Tùy chỉnh cột, In, Xuất Excel.',
                                     'Đường vào: ' + MENU + '.'])),
        ('2. Đối tượng được tính / hiển thị', j([
            'Người bốc xếp trên lượt bốc xếp của Phiếu nhập hàng / Phiếu xuất hàng (mọi loại thuê: công ty tự bốc và thuê ngoài), phiếu đã hạch toán; 1 lượt nhiều người thì mỗi người 1 dòng lượt.',
            'Bảng: dòng TỔNG -> dòng nhân viên (1, 2…) -> dòng lượt (1.1, 1.2…).',
            'Cột: STT | %s | %s.' % (COT_CAY, ' | '.join(COT_SO))])),
        ('3. Đối tượng bị ẩn / không tính', j([
            '-  Phiếu chưa hạch toán; ngày hạch toán ngoài kỳ.',
            '-  Lượt không có người bốc xếp.',
            '-  Lượt ngoài phạm vi quyền của người xem.'])),
        ('4. Bộ lọc thời gian áp dụng cho', j(['Ô Kỳ lọc theo NGÀY HẠCH TOÁN (sớm nhất) của Phiếu nhập hàng / Phiếu xuất hàng chứa lượt.',
                                                'Tuần này / Tháng này (mặc định) / Tháng trước / Năm nay / Tuỳ chọn (ô Thời gian, tính cả 2 đầu mút).'])),
        ('5. Cấu trúc dữ liệu / cây phân cấp', j(['Cây 2 cấp: Nhân viên -> lượt bốc xếp; ô chọn cấp "Chỉ nhân viên" / "Đến từng lượt bốc xếp" (mặc định).',
                                                  'Phân trang theo nhân viên, mặc định 10; nhân viên xếp theo Số tiền giảm dần, lượt theo ngày hạch toán tăng dần.'])),
        ('6. Quy tắc cộng dồn / deduplicate', j(['-  Lượt nhiều người: Số lượt và Khối lượng được tính cho TỪNG người, dòng TỔNG cộng lặp — đúng thiết kế.',
                                                  '-  Số tiền = tiền công của nhân viên (không cộng VAT).',
                                                  '-  Dòng TỔNG và khối tổng hợp tính trên toàn bộ dữ liệu đã lọc, không theo trang.'])),
        ('7. Phân quyền cấp', j(['Màn không chặn quyền vào; mọi người dùng mở được, không có nút cần quyền riêng.',
                                 '-  "%s" — mức: Tổng công ty / Công ty.' % Q,
                                 '-  Tổng công ty: mọi công ty, ô Công ty mở.',
                                 '-  Công ty: ' + CH.PV_CTY + '; ô Công ty khoá.',
                                 '-  Không quyền: ' + CH.PV_MINH + '.'])),
        ('8. Cách tính các ô thống kê', j(['Khối LƯỢT BỐC XẾP: Lượt bốc xếp = Lượt nhập hàng + Lượt xuất hàng; Số tiền = tổng Số tiền.',
                                           'Khối THEO LOẠI BỐC XẾP: số lượt + số tiền từng loại, xếp theo số tiền giảm dần.',
                                           "Ô 'Hiển thị a–b / N nhân viên' = a là nhân viên đầu trang, N là tổng số nhân viên có lượt khớp bộ lọc."])),
        ('9. Ghi chú đọc bảng', j(['-  Số dạng 1,234,567; khối lượng tối đa 2 chữ số lẻ; ngày dd/mm/yyyy HH:mm.',
                                   '-  STT màn hình 1 / 1.1; bản in và file Excel bảng tổng hợp ghi I / 1 (khác màn hình) — không ghi Failed vì lý do này.',
                                   '-  Màn KHÔNG ghi nhớ bộ lọc: F5 / quay lại đều về Tháng này.',
                                   '-  Ô Nhân viên, Loại bốc xếp liệt kê mục có lượt ở mọi kỳ, không riêng kỳ đang xem.',
                                   '-  Ô Phiếu nhập/xuất kho, Phiếu hạch toán chỉ áp khi Enter / Tìm kiếm.',
                                   'Dữ liệu mẫu: môi trường thử 08/12/2026. TK-SA (mức Tổng công ty), TK-CT (mức Công ty, công ty A), TK-NV (không quyền).'])),
    ]


def run(here):
    G = groups()
    out = os.path.join(here, 'testcase - %s.xlsx' % TEN)
    build_chuan(out, 'Trang tính1', TEN + ' - Cập nhật ngày ' + CH.NGAY, 'BC chi tiết bốc xếp theo NV', description(), sections(G), loai='bao_cao')
    allc = [c for _, cs in G for c in cs]
    p0 = sum(1 for c in allc if c[1] == 'P0')
    print(' · '.join('%s %d' % (t, len(c)) for t, c in G), '· tổng', len(allc), '· P0 %d (%.0f%%)' % (p0, 100.0 * p0 / len(allc)))


if __name__ == '__main__':
    run(HERE)
