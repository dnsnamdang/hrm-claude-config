# -*- coding: utf-8 -*-
"""Đối chiếu tài liệu màn "Báo cáo tồn hàng nhập xuất thẳng theo nhân viên" (Hàng xuất nhập thẳng) với checklist "Mẫu tài liệu.xlsx"
của tester (03/12/2026).

Chạy: python gen_checklist.py  -> "Đối chiếu checklist.xlsx" (chạy sau gen_testcase.py và gen_srs.py).
TC_MAP : stt checklist Testcase (1..324) -> TC ID (lấy từ tham số ck của gen_testcase.py), hoặc 'N/A: <lý do>'.
SRS_MAP: stt checklist SRS (1..163)      -> mục trong SRS (2.x / 2.x.y / Phần n), hoặc 'N/A: <lý do>'.
Màn BÁO CÁO CHỈ ĐỌC: không có Thêm mới, Chỉnh sửa, Xóa, Khóa/Mở khóa, Lịch sử thay đổi, Import Excel, Duyệt, Không duyệt.
CÓ Tùy chỉnh cột (SRS 2.6, testcase nhóm V). "Xem chi tiết" của checklist = popup danh sách chi tiết (SRS 2.5, testcase nhóm IV).
Khuôn: ../tong-hop-xuat-nhap-ton/gen_checklist.py.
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
import gen_testcase  # noqa: E402

RO = 'N/A: màn báo cáo chỉ đọc, không có chức năng %s'
NA_CREATE = RO % 'Thêm mới'
NA_EDIT = RO % 'Chỉnh sửa'
NA_DEL = RO % 'Xóa'
NA_LOCK = RO % 'Khóa / Mở khóa (dòng báo cáo không có trạng thái)'
NA_HIS = RO % 'Lịch sử thay đổi'
NA_IMPORT = RO % 'Import Excel'
NA_APPROVE = RO % 'Duyệt phiếu'
NA_REJECT = RO % 'Không duyệt phiếu'

NOTE_TC = {
    20: '(sắp xếp chỉ có trong popup chi tiết; bảng chính cố định thứ tự)', 21: '(sắp xếp chỉ có trong popup chi tiết)',
    22: '(màn không có cột ngày tạo / cập nhật)', 25: '(popup: sắp trên toàn tập rồi mới cắt trang)',
    29: '(không phân biệt có dấu / không dấu)', 31: '(% và _ là ký tự đại diện của tìm chứa — giữ như hệ thống cũ)',
    48: '(bộ lọc ghi tạm theo trình duyệt, không tách theo tài khoản)',
    186: '(chi tiết = popup danh sách mở từ con số)', 218: '(Excel: không chọn trường = xuất đủ; bản in popup bắt chọn ≥ 1 cột)',
}

TC_MAP = {}
for i in range(1, 325):
    ids = sorted(set(gen_testcase.CK.get(i, [])))
    if ids:
        TC_MAP[i] = ', '.join(ids) + ((' ' + NOTE_TC[i]) if i in NOTE_TC else '')
for i in range(49, 103):
    TC_MAP.setdefault(i, NA_CREATE)
for i in range(103, 130):
    TC_MAP.setdefault(i, NA_EDIT)
for i in range(130, 142):
    TC_MAP.setdefault(i, NA_DEL)
for i in range(142, 162):
    TC_MAP.setdefault(i, NA_LOCK)
for i in range(162, 186):
    TC_MAP.setdefault(i, NA_HIS)
for i in range(231, 268):
    TC_MAP.setdefault(i, NA_IMPORT)
for i in range(300, 313):
    TC_MAP.setdefault(i, NA_APPROVE)
for i in range(313, 325):
    TC_MAP.setdefault(i, NA_REJECT)
TC_MAP.setdefault(7, 'N/A: dòng báo cáo không có trạng thái bản ghi')
TC_MAP.setdefault(194, 'N/A: dòng báo cáo không có trạng thái Khóa')
TC_MAP.setdefault(195, 'N/A: popup chi tiết không có khu vực lịch sử (màn chỉ đọc, không ghi lịch sử)')
TC_MAP.setdefault(268, 'N/A: màn báo cáo không tạo bản ghi cấp cha / con')
TC_MAP.setdefault(269, 'N/A: màn báo cáo không tạo bản ghi cấp cha / con')
TC_MAP.setdefault(271, NA_LOCK)
TC_MAP.setdefault(273, NA_LOCK)
TC_MAP.setdefault(275, NA_IMPORT)
TC_MAP.setdefault(277, NA_LOCK)

SRS_MAP = {
    1: 'Phần 1', 2: 'Phần 1', 3: 'Phần 1', 4: 'Phần 1', 5: 'Phần 1', 6: 'Phần 1 (dòng báo cáo không có trạng thái — thuật ngữ Trạng thái bản ghi)',
    7: 'Phần 1', 8: 'Phần 1',
    9: 'Phần 2', 10: 'Phần 2', 11: 'Phần 2', 12: 'Phần 2', 13: 'Phần 2 (chỉ có quyền xem 4 mức; không có thêm / sửa / xóa / khóa)',
    14: 'Phần 2 (In, Xuất Excel theo cùng phạm vi xem; không có import / lịch sử)', 15: 'Phần 2', 16: 'Phần 2',
    17: '2.7.1; 2.8.1 (chức năng chỉ đọc bỏ biểu đồ Use Case theo skill)', 18: '2.1.1; 2.2.1; 2.5.1; 2.7.2', 19: '2.1.1',
    20: '2.1.1; 2.5.1', 21: '2.1.1; 2.2.1', 22: '2.1.1; 2.5.1; 2.7.2; 2.8.2', 23: '2.1.1', 24: '2.1.2', 25: '2.1.2; 2.2.2; 2.5.2; 2.7.3',
    26: '2.1.3', 27: '2.2.3; 2.5.3', 28: '2.1.3; 2.5.3', 29: '2.1.4', 30: '2.1.4; 2.5.4',
    31: '2.1.1; 2.1.2', 32: '2.1.3; 2.1.5', 33: '2.1.3; 2.6.3', 34: '2.1.3; Phần 2',
    35: '2.1.5 (bảng chính cố định thứ tự; sắp xếp tăng / giảm ở popup 2.5.3)', 36: '2.1.3', 37: '2.1.3; 2.1.5', 38: '2.1.1; 2.1.3',
    39: '2.1.1; 2.1.4', 40: '2.1.4',
    41: '2.2.1; 2.2.5', 42: '2.2.1; 2.2.5', 43: '2.2.3', 44: '2.2.3; 2.2.5', 45: '2.2.3', 46: '2.2.1', 47: '2.2.1; 2.2.4',
    48: '2.2.3', 49: '2.2.1', 50: '2.1.3; 2.2.1', 51: '2.2.4',
    120: '2.8.2', 121: '2.8.4', 122: '2.8.4', 123: '2.8.4', 124: '2.8.4; 2.8.5', 125: '2.8.2',
    126: '2.8.5', 127: '2.8.2; 2.8.4', 128: '2.8.5', 129: '2.8.5',
    130: '2.5.1; 2.1.6', 131: '2.5.2', 132: '2.5.3; 2.5.6; 2.5.7', 133: '2.5.1; 2.5.3', 134: NA_LOCK,
    135: 'N/A: popup chi tiết không có khối lịch sử (màn chỉ đọc)', 136: 'N/A: popup chi tiết không có khối lịch sử', 137: '2.5.4',
    138: '2.5.4',
    139: '2.6.1; 2.6.3', 140: '2.6.3', 141: '2.6.3', 142: '2.6.3', 143: '2.6.4', 144: '2.6.4', 145: '2.6.1; 2.6.4', 146: '2.6.4',
    147: 'Phần 4', 148: 'Phần 4', 149: NA_LOCK, 150: 'Phần 4', 151: NA_DEL, 152: NA_LOCK, 153: 'Phần 5', 154: 'Phần 4', 155: 'Phần 4',
    156: 'Phần 5', 157: 'Phần 5', 158: 'Phần 5', 159: 'Phần 5', 160: 'Phần 5',
    161: 'N/A: màn không có chức năng Khóa / Mở khóa (Phần 5 theo khuôn Drive 4 cột STT | Nhóm | Màn hình | Đường dẫn)',
    162: 'N/A: báo cáo không lưu tham chiếu tới bản ghi nào nên không chặn xóa ở màn khác', 163: 'Phần 4; Phần 5',
}
for i in range(52, 63):
    SRS_MAP[i] = NA_CREATE
for i in range(63, 74):
    SRS_MAP[i] = NA_EDIT
for i in range(74, 83):
    SRS_MAP[i] = NA_DEL
for i in range(83, 94):
    SRS_MAP[i] = NA_LOCK
for i in range(94, 102):
    SRS_MAP[i] = NA_HIS
for i in range(102, 120):
    SRS_MAP[i] = NA_IMPORT

if __name__ == '__main__':
    missing = [i for i in range(1, 325) if i not in TC_MAP]
    assert not missing, 'Thiếu TC_MAP: %s' % missing
    write(HERE, TC_MAP, SRS_MAP)
    na_tc = sum(1 for v in TC_MAP.values() if v.startswith('N/A'))
    na_srs = sum(1 for v in SRS_MAP.values() if v.startswith('N/A'))
    print('Testcase: %d có TC / %d N/A | SRS: %d có mục / %d N/A' % (324 - na_tc, na_tc, 163 - na_srs, na_srs))
