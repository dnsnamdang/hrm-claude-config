# -*- coding: utf-8 -*-
"""Đối chiếu tài liệu màn "Phiếu nhập kết quả" với checklist của tester (04/12/2026).

Chạy: python gen_checklist.py -> "Đối chiếu checklist.xlsx" (chạy sau gen_testcase.py và gen_srs.py).
Khuôn chép: ../phieu-giao-viec/gen_checklist.py (hàm ghi dùng chung checklist_doi_chieu.write()).
SRS màn này có 14 chức năng: 2.1 Xem DS · 2.2 Tìm kiếm · 2.3 Cài đặt bộ lọc · 2.4 Tùy chỉnh cột · 2.5 Tạo (UC) · 2.6 Chỉnh sửa (UC) ·
2.7 Lưu và gửi duyệt (UC) · 2.8 Xem chi tiết · 2.9 Xóa (UC) · 2.10 Lịch sử · 2.11 Duyệt kết quả (UC) · 2.12 Không duyệt (UC) ·
2.13 In danh sách (UC) · 2.14 Xuất Excel (UC).
Mục có UC: .1 Biểu đồ · .2 Giới thiệu · .3 Layout · .4 Giao diện · .5 Event; không UC: .1 Giới thiệu · .2 Layout · .3 Giao diện · .4 Event.
Màn CÓ Lưu nháp (nút Lưu), Lưu và gửi duyệt, Chỉnh sửa, Duyệt, Không duyệt; KHÔNG có Lưu và tiếp tục, Khóa / Mở khóa, Import.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'phieu-theo-form-quoc-gia'))
from checklist_doi_chieu import write  # noqa: E402
from gen_testcase import CK, OUT as TC_FILE  # noqa: E402

SRS_FILE = os.path.join(HERE, 'SRS - Phiếu nhập kết quả.docx')

NA_LOCK = 'N/A: màn không có chức năng Khóa / Mở khóa'
NA_IMPORT = 'N/A: màn không có chức năng Import Excel'
NA_CONT = 'N/A: màn Tạo không có "Lưu và tiếp tục" (lập từ 1 phiếu giao việc)'

NOTE = {
    5: 'màn không có cột ẩn mặc định',
    29: 'số phiếu không có chữ có dấu',
    31: 'lệch: ký tự % và _ là ký tự đại diện — đúng theo code',
    33: 'lệch: ô tìm nhanh không giới hạn ký tự — đúng theo code',
    45: 'lệch: chỉ giữ bộ lọc khi mở chi tiết rồi quay lại (10 phút) — đúng theo code',
    46: 'lệch: F5 không giữ bộ lọc nếu chưa mở chi tiết — đúng theo code',
    48: 'lệch: bộ lọc nhớ theo trình duyệt, không theo tài khoản — đúng theo code',
    49: 'màn Tạo là trang, mở từ nút Nhập kết quả của phiếu giao việc; danh sách không có nút Tạo mới',
    54: 'màn Tạo là trang: nút Lưu / Lưu và Gửi duyệt / Quay lại; không có Lưu và tiếp tục',
    64: 'ô chữ không có độ dài tối thiểu',
    67: 'trùng = phiếu giao việc đã có phiếu nhập kết quả; serial trùng',
    79: 'nút tương ứng: Lưu (lưu nháp, trạng thái Đang tạo)', 80: 'nút tương ứng: Lưu', 81: 'nút tương ứng: Lưu', 82: 'nút tương ứng: Lưu',
    86: 'nút tương ứng: Lưu và Gửi duyệt', 87: 'nút tương ứng: Lưu và Gửi duyệt', 88: 'nút tương ứng: Lưu và Gửi duyệt',
    89: 'nút tương ứng: Lưu và Gửi duyệt',
    95: 'màn Tạo là trang, không có nút X — rời màn bằng Quay lại / menu',
    100: 'không có hết hạn phiên riêng của form; kiểm dữ liệu nguồn đổi trong lúc mở lâu',
    103: 'màn Sửa là trang, không phải popup',
    126: 'không có Khóa: kiểm phiếu đã gửi duyệt / đã duyệt không sửa được',
    135: 'phiếu đã gửi duyệt / đã duyệt coi như đang được sử dụng',
    137: 'không có Khóa: kiểm phiếu đã gửi duyệt / đã duyệt không xóa được',
    186: 'chi tiết là trang, không phải popup',
    193: 'trạng thái của phiếu thay cho Hoạt động / Khóa',
    196: 'chi tiết là trang: "đóng" là nút Quay lại',
    222: 'lệch: xuất rỗng không ra file, báo "Không có dữ liệu để xuất" — đúng theo code',
    268: 'tương ứng: điều kiện hiện Nhập kết quả ở phiếu giao việc',
    269: 'tương ứng: phiếu nhập kết quả mới hiện ở phiếu giao việc và báo cáo theo dõi',
    272: 'mã phiếu tự sinh, không đổi; liên kết phiếu giao việc giữ nguyên',
    278: 'phiếu không có trường Tên — kiểm thông tin chép từ phiếu giao việc giữ nguyên',
    279: 'mã phiếu tự sinh, không sửa được',
    297: 'skill chốt 03/11 không viết case gọi thẳng hệ thống — kiểm bị gỡ quyền giữa lúc thao tác',
}

TC_MAP = {}
for _stt, _ids in CK.items():
    _ref = ', '.join(dict.fromkeys(_ids))
    TC_MAP[_stt] = _ref + (' (%s)' % NOTE[_stt] if _stt in NOTE else '')
for _stt in range(72, 79):
    TC_MAP.setdefault(_stt, NA_CONT)
TC_MAP.setdefault(83, 'TC_03.009 (màn là trang: sau Lưu chuyển về danh sách, không còn form mở)')
TC_MAP.setdefault(84, 'TC_03.009 (màn là trang: không làm mới form, về danh sách)')
TC_MAP.setdefault(85, 'TC_03.009 (màn là trang: sau Lưu về danh sách)')
TC_MAP[90] = 'TC_06.002 (màn là trang: sau gửi duyệt chuyển về danh sách); TC_06.007 (Hủy thì form còn nguyên)'
TC_MAP[91] = 'TC_06.002 (màn là trang: không làm mới form, về danh sách)'
for _stt in list(range(142, 162)) + [179, 180, 194, 271, 273, 276, 277, 292]:
    TC_MAP[_stt] = NA_LOCK
for _stt in [181, 275] + list(range(231, 268)):
    TC_MAP.setdefault(_stt, NA_IMPORT)

INTRO = '2.1.1; 2.2.1; 2.3.1; 2.4.1; 2.5.2; 2.6.2; 2.7.2; 2.8.1; 2.9.2; 2.10.1; 2.11.2; 2.12.2; 2.13.2; 2.14.2'
UI = '2.1.3; 2.2.3; 2.3.3; 2.4.3; 2.5.4; 2.6.4; 2.7.4; 2.8.3; 2.9.4; 2.10.3; 2.11.4; 2.12.4; 2.13.4; 2.14.4'
EV = '2.1.4; 2.2.4; 2.3.4; 2.4.4; 2.5.5; 2.6.5; 2.7.5; 2.8.4; 2.9.5; 2.10.4; 2.11.5; 2.12.5; 2.13.5; 2.14.5'
SRS_MAP = {
    1: 'Phần 1', 2: 'Phần 1', 3: 'Phần 1', 4: 'Phần 1', 5: 'Phần 1', 6: 'Phần 1', 7: 'Phần 1', 8: 'Phần 1',
    9: 'Phần 2', 10: 'Phần 2', 11: 'Phần 2', 12: 'Phần 2',
    13: 'Phần 2 (màn không có Khóa — ghi dòng cuối ma trận)', 14: 'Phần 2 (không có Import)', 15: 'Phần 2', 16: 'Phần 2',
    17: 'Phần 3 sơ đồ tổng quan; 2.5.1; 2.6.1; 2.7.1; 2.9.1; 2.11.1; 2.12.1; 2.13.1; 2.14.1',
    18: INTRO, 19: INTRO, 20: INTRO, 21: INTRO, 22: INTRO, 23: INTRO + ' (đoạn "Quy tắc chung" có liên kết)',
    24: '2.1.2 (lối vào chính + 2 lối vào phụ); 2.5.3 (lối vào màn Tạo từ phiếu giao việc); 2.8.2',
    25: '2.1.2 (trạng thái rỗng); 2.5.3 (lỗi kiểm tra, hộp chưa lưu); 2.7.3; 2.9.3; 2.12.3',
    26: UI, 27: UI, 28: UI, 29: EV, 30: EV,
    31: '2.1.1; 2.1.2', 32: '2.1.3', 33: '2.1.1 (Yêu cầu đặc biệt); 2.1.3; 2.4.3', 34: '2.1.3', 35: '2.1.1; 2.1.3; 2.1.4',
    36: '2.1.3', 37: '2.1.3', 38: '2.1.1; 2.1.3', 39: '2.1.1', 40: '2.1.4',
    41: '2.2.1; 2.2.3', 42: '2.2.1 (Yêu cầu đặc biệt)', 43: '2.2.1; 2.2.3 (không giới hạn số ký tự — đúng theo code)', 44: '2.2.3',
    45: '2.2.3', 46: '2.2.1', 47: '2.2.1; 2.2.4', 48: '2.2.3; 2.2.4; 2.3.1', 49: '2.2.1', 50: '2.1.3; 2.2.1', 51: '2.2.4',
    52: '2.5.2 (điều kiện tạo; màn Tạo là trang, không phải popup); Phần 4 — BR-03', 53: '2.5.4', 54: '2.5.2; 2.5.4',
    55: '2.5.2; Phần 4 — BR-03 (1 phiếu giao việc chỉ 1 phiếu nhập kết quả), BR-04 (serial không trùng)',
    56: '2.5.4; 2.5.5; Phần 4 — BR-04', 57: '2.5.2; 2.5.5 (nút Lưu); 2.7.2 (Lưu và Gửi duyệt)',
    58: 'N/A: màn Tạo không có Lưu và tiếp tục (2.5.2 Yêu cầu đặc biệt)',
    59: '2.5.2 (màn Tạo là trang: rời bằng Quay lại / menu)', 60: '2.5.2; 2.5.4; 2.5.5 (hộp Thông tin chưa lưu)',
    61: '2.5.5; Phần 4 — BR-02, BR-11', 62: '2.5.5; 2.7.5',
    63: '2.6.2; 2.6.4; Phần 4 — BR-06', 64: '2.6.2', 65: '2.6.2 (Yêu cầu đặc biệt)', 66: '2.6.4; 2.6.5; Phần 4 — BR-04',
    67: '2.6.2; Phần 4 — BR-03', 68: '2.6.2 (không tính chính phiếu đang sửa); Phần 4 — BR-03', 69: '2.6.2; 2.6.5',
    70: '2.6.2; 2.6.5', 71: 'N/A: phiếu không có Khóa; phiếu đã gửi duyệt / đã duyệt không sửa (2.6.2; Phần 4 — BR-06)',
    72: '2.6.2; 2.10.1; Phần 4 — BR-11', 73: '2.6.5',
    74: '2.9.2; 2.9.4; Phần 4 — BR-08', 75: '2.9.2 (xóa hẳn dòng con, gỡ tiến độ); Phần 4 — BR-08',
    76: '2.9.2 (phiếu đã gửi / đã duyệt không xóa); Phần 4 — BR-08', 77: 'N/A: màn không có trạng thái Khóa',
    78: '2.9.4', 79: '2.9.4', 80: '2.9.2; 2.9.4', 81: '2.9.2; 2.9.5', 82: '2.9.5',
    83: 'Phần 1 Thuật ngữ (6 trạng thái); Phần 4 — BR-02 (không có Khóa / Mở khóa)',
    94: '2.10.1; 2.10.2', 95: '2.10.3', 96: '2.10.3', 97: '2.10.3', 98: '2.10.3', 99: '2.10.1', 100: '2.10.1; 2.10.4', 101: '2.10.4',
    120: '2.14.2; 2.14.3', 121: '2.14.4', 122: '2.14.2; 2.14.4', 123: '2.14.4', 124: '2.14.4; 2.14.5', 125: '2.14.2',
    126: '2.14.2 (rỗng không ra file — đúng theo code)', 127: '2.14.2; 2.14.4', 128: '2.14.4', 129: '2.14.5',
    130: '2.8.1', 131: '2.8.2', 132: '2.8.3', 133: '2.8.3', 134: 'N/A: phiếu nhập kết quả không có trạng thái Khóa',
    135: '2.8.3; 2.10.3', 136: '2.10.3', 137: '2.8.1; 2.8.4', 138: '2.8.4',
    139: '2.4.1; 2.4.2', 140: '2.4.3', 141: '2.4.1; 2.4.3', 142: '2.4.3; 2.4.4', 143: '2.4.1; 2.4.4', 144: '2.4.1',
    145: '2.4.1', 146: '2.4.4',
    147: 'Phần 4 — BR-03, BR-04', 148: 'Phần 4 — BR-04', 149: 'N/A: không có Khóa nên không có trùng với bản ghi đã khóa',
    150: 'Phần 4 — BR-02, BR-03; Phần 1 Thuật ngữ (Cấu trúc phân cấp)', 151: 'Phần 4 — BR-08',
    152: 'N/A: màn không có chức năng Khóa / Mở khóa',
    153: 'Phần 4 — BR-02, BR-09; Phần 5', 154: 'Phần 4 — BR-11', 155: 'Phần 4 — BR-01 đến BR-12',
    156: 'Phần 5', 157: 'Phần 5', 158: 'Phần 5', 159: 'Phần 5',
    160: 'Phần 5 (sửa phiếu không đổi phiếu giao việc / chứng từ nguồn; trạng thái phiếu giao việc đổi theo phiếu nhập kết quả)',
    161: 'N/A: màn không có chức năng Khóa / Mở khóa (Phần 5 theo khuôn Drive 4 cột STT | Nhóm | Màn hình | Đường dẫn)',
    162: 'Phần 5; Phần 4 — BR-08 (xóa trả phiếu giao việc về Chờ thực hiện)', 163: 'Phần 5; Phần 4 — BR-02, BR-03',
}
for _stt in range(84, 94):
    SRS_MAP[_stt] = 'N/A: màn không có chức năng Khóa / Mở khóa (Phần 1 Phạm vi chức năng)'
for _stt in range(102, 120):
    SRS_MAP[_stt] = 'N/A: màn không có chức năng Import Excel (Phần 1 Phạm vi chức năng)'

_thieu = [i for i in range(1, 325) if i not in TC_MAP]
assert not _thieu, 'Checklist Testcase còn thiếu stt: %s' % _thieu
_thieu = [i for i in range(1, 164) if i not in SRS_MAP]
assert not _thieu, 'Checklist SRS còn thiếu stt: %s' % _thieu

if __name__ == '__main__':
    out = write(HERE, TC_MAP, SRS_MAP, testcase=TC_FILE, srs=SRS_FILE)
    tc_na = sum(1 for v in TC_MAP.values() if v.startswith('N/A'))
    srs_na = sum(1 for v in SRS_MAP.values() if v.startswith('N/A'))
    print('Testcase: %d có TC / %d N/A; SRS: %d có mục / %d N/A -> %s'
          % (len(TC_MAP) - tc_na, tc_na, len(SRS_MAP) - srs_na, srs_na, out))
