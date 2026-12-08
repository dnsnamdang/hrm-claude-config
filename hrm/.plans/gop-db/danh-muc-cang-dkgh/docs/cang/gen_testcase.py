# -*- coding: utf-8 -*-
"""Testcase màn "Danh mục cảng đến - Cảng đi" (STT 322) theo KHUÔN CHUẨN danh_muc (tab "13. DM quốc gia").

Không có TC cũ. Dùng K / build của danh-muc-kho/docs/warehouses/_tc_dm_kho_chung.py (chỉ import, không sửa);
case viết riêng theo code hrm-client / hrm-api nhánh develop.
Chạy: python gen_testcase.py  (build_chuan tự gọi check_tc.py, phải 0 lỗi)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs', 'warehouses')))
import _tc_dm_kho_chung as CH  # noqa: E402
from _tc_dm_kho_chung import K  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'Danh mục cảng đến - Cảng đi'
MENU = 'Phân hệ Mua hàng => Danh mục => Cảng đến - Cảng đi'
QN = 'Quản lý danh mục cảng'
DLC = 'Đã đăng nhập bằng TK-A, đang ở màn ' + TEN
KHOA_MSG = 'Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật.'
DOI_MSG = 'Trạng thái đã bị thay đổi. Vui lòng load lại trang'
DLH = 'Phân hệ Mua hàng => Danh mục => Địa chỉ lấy hàng'
C = dict(out=os.path.join(HERE, 'testcase - %s.xlsx' % TEN), ten=TEN, ngay='08/12/2026')


def J(*a):
    return '\n'.join(a)


DESC = [
    ('1. Mục đích tính năng', J(
        'Màn "' + TEN + '" quản lý danh sách cảng dùng cho hàng nhập khẩu: cảng đi (nơi hàng xuất phát) và cảng đến '
        '(nơi hàng về, thuộc một Nhóm cảng đến).',
        'Chức năng: Tạo mới, Chỉnh sửa, Xem chi tiết, Xóa, Khóa / Mở khóa, Lịch sử thay đổi, In, Xuất Excel, Import Excel, '
        'Tùy chỉnh cột.',
        'Đường vào: ' + MENU + '.')),
    ('2. Đối tượng được tính / hiển thị', J(
        'Mọi cảng của hệ thống, ở 2 trạng thái: Hoạt động (nhãn xanh), Khóa (nhãn đỏ).',
        'Danh mục dùng chung cho mọi công ty, không chia theo công ty / phòng ban.',
        'Cột mặc định: STT, Tên cảng (bấm được, mở cửa sổ Xem cảng), Là cảng đến (Có / Không), Nhóm cảng đến, Người tạo, '
        'Ngày tạo, Trạng thái, Hành động. Ẩn mặc định: Người cập nhật, Ngày cập nhật.')),
    ('3. Đối tượng bị ẩn / không tính', J(
        '- Cảng đã bị Xóa: xóa hẳn khỏi hệ thống, không còn trong danh sách.',
        '- Cảng đi (không tick "Là cảng đến"): cột Nhóm cảng đến để trống, không ra khi lọc theo Nhóm cảng đến.')),
    ('4. Bộ lọc thời gian áp dụng cho', J(
        'Màn không có bộ lọc thời gian. Các ô lọc: Là cảng đến, Nhóm cảng đến, Trạng thái, Người cập nhật; ô tìm nhanh theo '
        'Tên cảng.',
        'Bộ lọc KHÔNG được giữ khi chuyển sang màn khác, tải lại trang (F5) hay mở tab mới: quay lại là về mặc định.')),
    ('5. Cấu trúc dữ liệu / cây phân cấp', J(
        'Danh mục phẳng, không phân cấp. Cửa sổ Tạo / Sửa / Xem cảng gồm: Tên cảng*, ô tick "Là cảng đến", Nhóm cảng đến* '
        '(chỉ hiện khi tick, chọn Hà Nội / Hồ Chí Minh / Nước ngoài), Trạng thái (mặc định Hoạt động).',
        'Cảng được dùng ở: phiếu vận chuyển quốc tế của đơn đặt hàng nhập khẩu (cảng đi / cảng đến) và màn Địa chỉ lấy hàng '
        '(cột Cảng đi).')),
    ('6. Quy tắc cộng dồn / deduplicate', J(
        'Không cộng dồn. Chống trùng:',
        '- Tên cảng không trùng với BẤT KỲ cảng nào trong hệ thống (mọi trạng thái), so không phân biệt hoa / thường.',
        '- Tên cảng được bỏ khoảng trắng đầu / cuối trước khi kiểm tra và lưu.',
        '- Import: 2 dòng cùng Tên cảng trong file báo "Tên cảng bị trùng với dòng n trong file".')),
    ('7. Phân quyền cấp', J(
        '- Quyền "' + QN + '" dùng cho CẢ xem lẫn thêm / sửa / xóa / khóa / in / xuất / import. Không có quyền chỉ xem.',
        '- Không có quyền: mục menu bị ẩn, mở thẳng đường dẫn màn bị chuyển sang trang không tìm thấy.',
        '- Tài khoản test: TK-A có quyền "' + QN + '"; TK-B không có quyền; TK-H tài khoản thứ hai có quyền (dùng cho '
        'các case 2 người thao tác cùng lúc).')),
    ('8. Cách tính các ô thống kê', J(
        'Không có ô thống kê.',
        'Chân bảng: "Hiển thị a–b / N" — N là tổng số cảng khớp bộ lọc. Không có dữ liệu: "Không có dữ liệu phù hợp."',
        'Ngày tạo / Ngày cập nhật dạng ngày/tháng/năm giờ:phút.',
        'Import: Tổng = số dòng đọc được; Hợp lệ / Lỗi = kết quả Validate.')),
    ('9. Ghi chú đọc bảng testcase', J(
        '- Dữ liệu mẫu: "Cảng test 01" (cảng đến, Hồ Chí Minh, Hoạt động), "Cảng test 02" (cảng đi, Hoạt động), '
        '"Cảng test 03" (cảng đi, Khóa), "Cảng test 04" (cảng đi, đã được 1 phiếu vận chuyển quốc tế chọn làm cảng đi).',
        '- Thông báo trong cột Expected ghi NGUYÊN VĂN chữ hiển thị trên màn.',
        '- Cột KQ thực tế, DNS check để trống cho người test điền.')),
]

# ------------------------------------------------------------------ I. HIỂN THỊ TRANG & TRUY CẬP
S_HIEN = [
    K('Mở màn hình từ menu', 'P0', 'TK-A có quyền "' + QN + '"',
      ['Đăng nhập bằng TK-A', 'Vào menu ' + MENU], '',
      ['Mở màn "' + TEN + '"', 'Tiêu đề trang "' + TEN + '"', 'Bảng tải dữ liệu, không báo lỗi']),
    K('Các ô lọc và các nút chức năng được hiển thị', 'P0', 'Vừa vào màn từ menu, chưa đặt bộ lọc',
      ['Quan sát thanh công cụ', 'Bấm Tìm kiếm nâng cao'], '',
      ['Có ô tìm nhanh "Tìm theo tên cảng", nút Tìm kiếm, Tìm kiếm nâng cao, Làm mới',
       'Có các nút: Tạo mới, In, Xuất Excel, Import Excel, Cấu hình cột',
       'Mở Tìm kiếm nâng cao thấy 4 ô lọc: Là cảng đến, Nhóm cảng đến, Trạng thái, Người cập nhật']),
    K('Kiểm tra đủ các cột mặc định của bảng', 'P0', DLC, ['Quan sát tiêu đề bảng'], '',
      ['Cột theo thứ tự: STT, Tên cảng, Là cảng đến, Nhóm cảng đến, Người tạo, Ngày tạo, Trạng thái, Hành động',
       'Không hiện Người cập nhật, Ngày cập nhật']),
    K('Các cột mặc định ẩn: bật lên và đọc giá trị', 'P1', DLC,
      ['Bấm Cấu hình cột', 'Tick Người cập nhật, Ngày cập nhật', 'Lưu cấu hình, xem dòng "Cảng test 01"'], '',
      ['Hiện thêm 2 cột Người cập nhật, Ngày cập nhật',
       'Người cập nhật đúng người sửa gần nhất, Ngày cập nhật dạng ngày/tháng/năm giờ:phút']),
    K('Dữ liệu đúng với dữ liệu đã tạo', 'P0', 'Đã có "Cảng test 01" (cảng đến, Hồ Chí Minh, Hoạt động)',
      ['Tìm "Cảng test 01"', 'Đối chiếu từng cột'], 'Cảng test 01',
      ['Tên cảng: Cảng test 01', 'Là cảng đến: Có', 'Nhóm cảng đến: Hồ Chí Minh',
       'Người tạo, Ngày tạo đúng người và thời điểm tạo', 'Trạng thái: nhãn Hoạt động màu xanh']),
    K('Cảng đi để trống Nhóm cảng đến', 'P1', 'Đã có "Cảng test 02" (cảng đi)', ['Tìm "Cảng test 02"'], 'Cảng test 02',
      ['Là cảng đến: Không', 'Ô Nhóm cảng đến để trống']),
    K('Trạng thái Khóa hiển thị nhãn đỏ', 'P1', 'Đã có "Cảng test 03" đang Khóa', ['Tìm "Cảng test 03"'], 'Cảng test 03',
      ['Trạng thái: nhãn Khóa màu đỏ', 'Cột Hành động không có nút Sửa, Xóa; có nút Mở khóa và Lịch sử']),
    K('Nút ở cột Hành động theo trạng thái', 'P0', 'Có cảng Hoạt động chưa dùng, cảng Hoạt động đã dùng, cảng Khóa',
      ['Quan sát cột Hành động của "Cảng test 02", "Cảng test 04", "Cảng test 03"'], '',
      ['Cảng test 02: Sửa, Xóa, Khóa, Lịch sử', 'Cảng test 04 (đã được dùng): Sửa, Khóa, Lịch sử; không có Xóa',
       'Cảng test 03 (Khóa): Mở khóa, Lịch sử']),
    K('Không có dữ liệu thì báo trong bảng', 'P1', DLC, ['Tìm từ khóa không tồn tại'], 'zzzz-khong-co',
      ['Bảng hiện "Không có dữ liệu phù hợp."', 'Không báo lỗi']),
    K('Số dòng mặc định mỗi trang', 'P1', 'Có trên 10 cảng', ['Mở màn', 'Đếm số dòng trang 1'], '',
      ['Trang 1 có 10 dòng', 'Chân bảng "Hiển thị 1–10 / N"']),
    K('Đổi số dòng mỗi trang', 'P1', 'Có trên 20 cảng', ['Đổi số dòng / trang sang 20'], '',
      ['Bảng hiện 20 dòng, về trang 1', 'Chân bảng "Hiển thị 1–20 / N"']),
    K('Chuyển trang trước / sau', 'P1', 'Có trên 10 cảng', ['Bấm trang sau', 'Bấm trang trước'], '',
      ['Trang sau hiện dòng 11–20 (STT nối tiếp)', 'Trang trước quay về dòng 1–10']),
    K('Chuyển trang đầu / cuối và trạng thái nút', 'P2', 'Có trên 30 cảng', ['Bấm trang cuối', 'Bấm trang đầu'], '',
      ['Trang cuối: nút trang sau / trang cuối không bấm được', 'Trang đầu: nút trang trước / trang đầu không bấm được']),
    K('STT liên tục giữa các trang', 'P2', 'Có trên 10 cảng', ['Xem STT trang 1 và trang 2'], '',
      ['Trang 1 STT 1–10, trang 2 STT bắt đầu từ 11']),
    K('Thứ tự mặc định: cảng tạo mới nhất lên đầu', 'P1', 'Vừa tạo "Cảng test 05"', ['Mở màn'], 'Cảng test 05',
      ['Cảng test 05 ở dòng đầu', 'Các dòng xếp theo Ngày tạo giảm dần']),
    K('Sắp xếp theo Tên cảng', 'P1', DLC, ['Bấm tiêu đề cột Tên cảng', 'Bấm lần nữa'], '',
      ['Lần 1 xếp A -> Z', 'Lần 2 xếp Z -> A', 'Về trang 1']),
    K('Sắp xếp theo Nhóm cảng đến, Ngày tạo, Ngày cập nhật', 'P2', 'Đã bật cột Ngày cập nhật',
      ['Lần lượt bấm tiêu đề cột Nhóm cảng đến, Ngày tạo, Ngày cập nhật'], '',
      ['Mỗi cột sắp xếp tăng / giảm đúng giá trị']),
    K('Cột không sắp xếp', 'P2', DLC, ['Bấm tiêu đề cột STT, Là cảng đến, Người tạo, Trạng thái, Hành động'], '',
      ['Không có biểu tượng sắp xếp, thứ tự không đổi']),
    K('Sắp xếp được giữ khi chuyển trang', 'P2', 'Đang xếp Tên cảng A -> Z', ['Bấm trang sau'], '',
      ['Trang 2 vẫn tiếp tục thứ tự A -> Z']),
    K('In danh sách theo bộ lọc', 'P1', 'Đang lọc Là cảng đến = Có',
      ['Bấm In'], '',
      ['Mở cửa sổ "Xem trước: DANH MỤC CẢNG ĐẾN - CẢNG ĐI"',
       'Bản in có tiêu đề công ty, 7 cột: STT, Tên cảng, Là cảng đến, Nhóm cảng đến, Người tạo, Ngày tạo, Trạng thái',
       'Chỉ có các cảng đến, đúng thứ tự đang sắp xếp',
       'Có nút In và nút x đóng cửa sổ']),
]

# ------------------------------------------------------------------ II. TÌM KIẾM & LỌC DANH SÁCH
S_TIM = [
    K('Tìm chính xác theo Tên cảng', 'P0', DLC, ['Nhập "Cảng test 01" vào ô tìm nhanh', 'Bấm Tìm kiếm'], 'Cảng test 01',
      ['Chỉ hiện Cảng test 01']),
    K('Tìm theo một phần tên, không phân biệt hoa thường', 'P0', DLC, ['Nhập "CẢNG TEST"', 'Nhấn Enter'], 'CẢNG TEST',
      ['Hiện mọi cảng có "cảng test" trong tên']),
    K('Tìm có dấu / không dấu', 'P2', DLC, ['Nhập "cang test"', 'Nhấn Enter'], 'cang test',
      ['Kết quả theo cách so sánh của hệ thống, không báo lỗi']),
    K('Tìm với ký tự đặc biệt', 'P1', 'Có cảng tên "Cảng 50%_A"', ['Nhập "%"', 'Nhấn Enter'], '%',
      ['Chỉ hiện cảng có ký tự % trong tên, không hiện toàn bộ danh sách']),
    K('Tìm có khoảng trắng đầu / cuối', 'P2', DLC, ['Nhập "  Cảng test 01  "', 'Nhấn Enter'], '  Cảng test 01  ',
      ['Bỏ khoảng trắng, ra Cảng test 01']),
    K('Ô tìm kiếm chỉ lọc khi nhấn Enter hoặc bấm Tìm kiếm', 'P2', DLC, ['Gõ "Cảng test 02", không nhấn gì'], 'Cảng test 02',
      ['Bảng chưa lọc lại', 'Nhấn Enter thì bảng mới lọc']),
    K('Xóa từ khóa tìm kiếm', 'P2', 'Đang tìm "Cảng test 01"', ['Xóa hết chữ trong ô tìm', 'Nhấn Enter'], '',
      ['Bảng hiện lại toàn bộ cảng']),
    K('Lọc Là cảng đến = Có', 'P0', DLC, ['Mở Tìm kiếm nâng cao', 'Chọn Là cảng đến = Có', 'Chờ 3 giây'], 'Có',
      ['Chỉ hiện cảng có Là cảng đến = Có']),
    K('Lọc Là cảng đến = Không', 'P0', DLC, ['Chọn Là cảng đến = Không', 'Chờ 3 giây'], 'Không',
      ['Chỉ hiện cảng đi, cột Nhóm cảng đến trống']),
    K('Lọc theo Nhóm cảng đến', 'P0', DLC, ['Chọn Nhóm cảng đến = Hồ Chí Minh', 'Chờ 3 giây'], 'Hồ Chí Minh',
      ['Chỉ hiện cảng đến thuộc nhóm Hồ Chí Minh', 'Không có cảng đi']),
    K('Lọc theo Trạng thái', 'P0', DLC, ['Chọn Trạng thái = Khóa', 'Chờ 3 giây', 'Đổi sang Hoạt động'], '',
      ['Khóa: chỉ hiện cảng Khóa (có Cảng test 03)', 'Hoạt động: chỉ hiện cảng Hoạt động']),
    K('Lọc theo Người cập nhật', 'P0', 'TK-A vừa sửa "Cảng test 02"', ['Chọn Người cập nhật = TK-A', 'Chờ 3 giây'], 'TK-A',
      ['Chỉ hiện cảng có người cập nhật gần nhất là TK-A']),
    K('Kết hợp tìm kiếm với nhiều ô lọc', 'P1', DLC,
      ['Nhập "Cảng test"', 'Chọn Là cảng đến = Có, Trạng thái = Hoạt động', 'Chờ 3 giây'], '',
      ['Chỉ hiện cảng thỏa mãn đồng thời cả 3 điều kiện (có Cảng test 01)']),
    K('Lọc không khớp dữ liệu', 'P2', DLC, ['Chọn Là cảng đến = Không, Nhóm cảng đến = Nước ngoài'], '',
      ['Bảng hiện "Không có dữ liệu phù hợp."']),
    K('Tổng số và phân trang sau khi lọc', 'P1', DLC, ['Chọn Trạng thái = Hoạt động', 'Xem chân bảng'], '',
      ['N ở chân bảng = số cảng Hoạt động', 'Về trang 1, phân trang tính theo kết quả lọc']),
    K('Bấm Làm mới xóa mọi điều kiện', 'P0', 'Đang tìm và lọc nhiều ô', ['Bấm Làm mới'], '',
      ['Ô tìm và các ô lọc về trống', 'Bảng hiện lại toàn bộ cảng, về trang 1']),
    K('Bộ lọc không giữ khi chuyển sang màn khác', 'P2', 'Đang lọc Trạng thái = Khóa',
      ['Vào màn khác qua menu', 'Quay lại màn ' + TEN], '', ['Bộ lọc về mặc định, bảng hiện toàn bộ cảng']),
    K('Bộ lọc không giữ khi tải lại trang (F5) hoặc mở tab mới', 'P2', 'Đang lọc Là cảng đến = Có',
      ['Nhấn F5', 'Mở màn ở tab mới'], '', ['Cả 2 trường hợp bộ lọc về mặc định']),
]

# ------------------------------------------------------------------ III. THÊM MỚI
S_THEM = [
    K('Giao diện cửa sổ Tạo cảng', 'P0', DLC, ['Bấm Tạo mới'], '',
      ['Mở cửa sổ "Tạo cảng"', 'Có ô Tên cảng (dấu *), ô tick "Là cảng đến" (chưa tick), Trạng thái mặc định Hoạt động',
       'Chưa hiện ô Nhóm cảng đến', 'Có nút Lưu, Lưu và tiếp tục, Đóng']),
    K('Tick "Là cảng đến" thì hiện Nhóm cảng đến bắt buộc', 'P0', 'Đang mở cửa sổ Tạo cảng',
      ['Tick "Là cảng đến"', 'Bỏ tick'], '',
      ['Tick: hiện ô Nhóm cảng đến (dấu *), lựa chọn Hà Nội / Hồ Chí Minh / Nước ngoài', 'Bỏ tick: ô Nhóm cảng đến ẩn đi']),
    K('Thêm cảng đi thành công', 'P0', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng', 'Không tick "Là cảng đến"', 'Bấm Lưu'],
      'Tên cảng: Cảng test 10',
      ['Báo "Thêm mới thành công."', 'Cửa sổ đóng, danh sách tải lại, Cảng test 10 ở dòng đầu',
       'Là cảng đến: Không, Nhóm cảng đến trống, Trạng thái Hoạt động']),
    K('Thêm cảng đến thành công', 'P0', 'Đang mở cửa sổ Tạo cảng',
      ['Nhập Tên cảng', 'Tick "Là cảng đến"', 'Chọn Nhóm cảng đến = Hà Nội', 'Bấm Lưu'],
      ['Tên cảng: Cảng test 11', 'Nhóm cảng đến: Hà Nội'],
      ['Báo "Thêm mới thành công."', 'Dòng mới: Là cảng đến Có, Nhóm cảng đến Hà Nội']),
    K('Thêm cảng ở trạng thái Khóa', 'P2', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng', 'Chọn Trạng thái = Khóa', 'Bấm Lưu'],
      'Tên cảng: Cảng test 12', ['Lưu thành công, dòng mới có nhãn Khóa']),
    K('Lịch sử ghi nhận Tạo mới', 'P0', 'Vừa tạo "Cảng test 11"', ['Bấm Lịch sử ở dòng Cảng test 11'], '',
      ['Có 1 mốc Tạo mới, đúng người tạo và thời điểm',
       'Ghi đủ Tên cảng, Là cảng đến: Có, Nhóm cảng đến: Hà Nội, Trạng thái: Hoạt động']),
    K('Thiếu Tên cảng thì bị chặn', 'P0', 'Đang mở cửa sổ Tạo cảng', ['Để trống Tên cảng', 'Bấm Lưu'], '',
      ['Ô Tên cảng viền đỏ, dưới ô báo "Bắt buộc phải nhập"', 'Báo "Bạn chưa nhập đầy đủ thông tin."', 'Không tạo cảng']),
    K('Tick cảng đến mà thiếu Nhóm cảng đến thì bị chặn', 'P0', 'Đang mở cửa sổ Tạo cảng',
      ['Nhập Tên cảng', 'Tick "Là cảng đến", không chọn Nhóm cảng đến', 'Bấm Lưu'], 'Tên cảng: Cảng test 13',
      ['Ô Nhóm cảng đến báo đỏ "Bắt buộc phải nhập"', 'Không tạo cảng']),
    K('Thiếu đồng thời nhiều ô thì báo đỏ cùng lúc', 'P1', 'Đang mở cửa sổ Tạo cảng',
      ['Để trống Tên cảng', 'Tick "Là cảng đến", không chọn nhóm', 'Bấm Lưu'], '',
      ['Cả Tên cảng và Nhóm cảng đến cùng báo đỏ "Bắt buộc phải nhập" trong 1 lần bấm']),
    K('Tên cảng chỉ có khoảng trắng thì bị chặn', 'P1', 'Đang mở cửa sổ Tạo cảng', ['Nhập toàn khoảng trắng', 'Bấm Lưu'],
      'Tên cảng: "     "', ['Báo đỏ "Bắt buộc phải nhập"', 'Không tạo cảng']),
    K('Tên cảng đúng 255 ký tự thì lưu được', 'P1', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng 255 ký tự', 'Bấm Lưu'],
      'Chuỗi 255 ký tự', ['Lưu thành công, tên hiển thị đủ (xuống dòng trong ô)']),
    K('Tên cảng vượt 255 ký tự thì báo đỏ', 'P0', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng 256 ký tự', 'Bấm Lưu'],
      'Chuỗi 256 ký tự', ['Báo đỏ ngay khi nhập "Vui lòng nhập tối đa 255 ký tự."', 'Không lưu được']),
    K('Tên cảng trùng cảng đã có thì bị chặn', 'P0', 'Đã có "Cảng test 01"', ['Nhập Tên cảng trùng', 'Bấm Lưu'],
      'Tên cảng: Cảng test 01', ['Ô Tên cảng báo đỏ "Đã tồn tại trên hệ thống"', 'Không tạo cảng']),
    K('Trùng tên khác hoa thường / có khoảng trắng đầu cuối', 'P0', 'Đã có "Cảng test 01"',
      ['Nhập "  CẢNG TEST 01  "', 'Bấm Lưu'], '  CẢNG TEST 01  ', ['Báo đỏ "Đã tồn tại trên hệ thống"']),
    K('Trùng tên cảng đang Khóa cũng bị chặn', 'P1', '"Cảng test 03" đang Khóa', ['Nhập "Cảng test 03"', 'Bấm Lưu'],
      'Cảng test 03', ['Báo đỏ "Đã tồn tại trên hệ thống"']),
    K('Khoảng trắng đầu / cuối được bỏ khi lưu', 'P2', 'Đang mở cửa sổ Tạo cảng', ['Nhập "  Cảng test 14  "', 'Bấm Lưu'],
      '  Cảng test 14  ', ['Lưu thành công, tên lưu là "Cảng test 14"']),
    K('Lỗi biến mất khi nhập lại', 'P2', 'Ô Tên cảng đang báo đỏ "Bắt buộc phải nhập"', ['Gõ Tên cảng'], 'Cảng test 15',
      ['Viền đỏ và dòng báo lỗi dưới ô mất ngay khi gõ']),
    K('Bỏ tick "Là cảng đến" thì không lưu Nhóm cảng đến', 'P1', 'Đang mở cửa sổ Tạo cảng',
      ['Nhập Tên cảng', 'Tick "Là cảng đến", chọn Nước ngoài', 'Bỏ tick', 'Bấm Lưu'], 'Tên cảng: Cảng test 16',
      ['Lưu thành công là cảng đi, Nhóm cảng đến trống']),
    K('Lưu và tiếp tục', 'P0', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng', 'Bấm Lưu và tiếp tục'], 'Tên cảng: Cảng test 17',
      ['Báo "Thêm mới thành công."', 'Cửa sổ vẫn mở, các ô về trắng, Trạng thái về Hoạt động', 'Danh sách phía sau đã có Cảng test 17']),
    K('Đóng khi chưa nhập gì', 'P2', 'Đang mở cửa sổ Tạo cảng', ['Bấm Đóng (hoặc dấu x)'], '',
      ['Cửa sổ đóng ngay, không hỏi']),
    K('Đóng khi đã nhập dữ liệu: Thoát / Ở lại', 'P0', 'Đã nhập Tên cảng trong cửa sổ Tạo cảng',
      ['Bấm Đóng', 'Bấm Ở lại', 'Bấm Đóng lần nữa, chọn Thoát'], 'Tên cảng: Cảng test 18',
      ['Hiện hộp hỏi rời đi khi chưa lưu', 'Ở lại: giữ nguyên dữ liệu đã nhập', 'Thoát: đóng cửa sổ, không tạo cảng']),
    K('Bấm Lưu liên tục nhiều lần', 'P1', 'Đang mở cửa sổ Tạo cảng', ['Nhập Tên cảng', 'Bấm Lưu 3 lần thật nhanh'],
      'Tên cảng: Cảng test 19', ['Chỉ tạo 1 cảng', 'Không phát sinh dòng trùng']),
    K('Hai người cùng tạo trùng tên', 'P2', 'TK-A và TK-H cùng mở cửa sổ Tạo cảng',
      ['Cả 2 nhập cùng Tên cảng', 'TK-A bấm Lưu', 'TK-H bấm Lưu'], 'Tên cảng: Cảng test 20',
      ['TK-A lưu thành công', 'TK-H bị báo "Đã tồn tại trên hệ thống"']),
]

# ------------------------------------------------------------------ IV. CHỈNH SỬA
S_SUA = [
    K('Mở cửa sổ Sửa cảng, dữ liệu điền đúng', 'P0', 'Đã có "Cảng test 01"', ['Bấm Sửa ở dòng Cảng test 01'], '',
      ['Mở cửa sổ "Sửa cảng"', 'Tên cảng, "Là cảng đến" (đã tick), Nhóm cảng đến Hồ Chí Minh, Trạng thái Hoạt động đúng như đã lưu',
       'Có nút Lưu, Đóng; không có Lưu và tiếp tục']),
    K('Sửa Tên cảng thành công', 'P0', 'Đang mở Sửa "Cảng test 02"', ['Đổi Tên cảng', 'Bấm Lưu'], 'Cảng test 02 sửa',
      ['Báo "Cập nhật thành công."', 'Cửa sổ đóng, danh sách hiện tên mới',
       'Người cập nhật = người sửa, Ngày cập nhật = thời điểm sửa']),
    K('Đổi cảng đi thành cảng đến', 'P0', 'Đang mở Sửa "Cảng test 02"',
      ['Tick "Là cảng đến"', 'Chọn Nhóm cảng đến = Nước ngoài', 'Bấm Lưu'], 'Nước ngoài',
      ['Lưu thành công', 'Là cảng đến: Có, Nhóm cảng đến: Nước ngoài']),
    K('Đổi cảng đến thành cảng đi thì xóa Nhóm cảng đến', 'P0', 'Đang mở Sửa "Cảng test 01"', ['Bỏ tick "Là cảng đến"', 'Bấm Lưu'],
      '', ['Lưu thành công', 'Là cảng đến: Không, Nhóm cảng đến trống']),
    K('Sửa nhiều trường cùng lúc', 'P1', 'Đang mở Sửa "Cảng test 02"',
      ['Đổi Tên cảng', 'Tick "Là cảng đến", chọn Hà Nội', 'Bấm Lưu'], 'Cảng test 02 B',
      ['Lưu thành công, các cột đều cập nhật']),
    K('Giữ nguyên tên của chính mình thì lưu được', 'P1', 'Đang mở Sửa "Cảng test 01"', ['Không đổi Tên cảng, đổi Nhóm cảng đến', 'Bấm Lưu'],
      'Hà Nội', ['Không báo trùng, lưu thành công']),
    K('Sửa trùng tên cảng khác thì bị chặn', 'P0', 'Đang mở Sửa "Cảng test 02"', ['Đổi Tên cảng thành "Cảng test 01"', 'Bấm Lưu'],
      'Cảng test 01', ['Báo đỏ "Đã tồn tại trên hệ thống"', 'Không lưu']),
    K('Xóa trống Tên cảng khi sửa thì bị chặn', 'P1', 'Đang mở Sửa "Cảng test 02"', ['Xóa hết Tên cảng', 'Bấm Lưu'], '',
      ['Báo đỏ "Bắt buộc phải nhập"', 'Không lưu']),
    K('Lịch sử ghi nhận sửa thông tin', 'P0', 'Vừa sửa Tên cảng của "Cảng test 02"', ['Bấm Lịch sử ở dòng vừa sửa'], '',
      ['Có mốc Thay đổi thông tin mới nhất ở trên', 'Ghi Tên cảng: giá trị cũ -> giá trị mới, đúng người sửa']),
    K('Không đổi gì thì không ghi lịch sử', 'P2', 'Đang mở Sửa "Cảng test 01"', ['Không đổi gì', 'Bấm Lưu', 'Mở Lịch sử'], '',
      ['Không phát sinh mốc lịch sử mới']),
    K('Đổi Trạng thái trong cửa sổ Sửa', 'P1', 'Đang mở Sửa "Cảng test 02"', ['Chọn Trạng thái = Khóa', 'Bấm Lưu'], '',
      ['Lưu thành công, nhãn Khóa', 'Lịch sử ghi mốc Thay đổi trạng thái: Hoạt động -> Khóa']),
    K('Hủy sửa: đóng không lưu', 'P1', 'Đã đổi Tên cảng trong cửa sổ Sửa', ['Bấm Đóng', 'Chọn Thoát'], '',
      ['Hiện hộp hỏi rời đi khi chưa lưu', 'Thoát: dữ liệu giữ như cũ']),
    K('Sửa cảng vừa bị người khác Khóa', 'P0', 'TK-A mở Sửa "Cảng test 02"; TK-H khóa cảng này',
      ['TK-A đổi Tên cảng', 'Bấm Lưu'], '', ['Báo "' + KHOA_MSG + '"', 'Không lưu']),
    K('Sửa cảng vừa bị người khác Xóa', 'P2', 'TK-A mở Sửa "Cảng test 10"; TK-H xóa cảng này', ['TK-A bấm Lưu'], '',
      ['Báo lỗi không tìm thấy bản ghi, không tạo lại cảng']),
    K('Hai người cùng sửa một cảng', 'P2', 'TK-A và TK-H cùng mở Sửa "Cảng test 01"',
      ['TK-A đổi Nhóm cảng đến, Lưu', 'TK-H đổi Tên cảng, Lưu'], '',
      ['Cả 2 lưu thành công, kết quả là lần lưu sau', 'Lịch sử có 2 mốc của 2 người']),
]

# ------------------------------------------------------------------ V. XÓA
S_XOA = [
    K('Hộp xác nhận Xóa cảng', 'P0', 'Có "Cảng test 10" Hoạt động, chưa được dùng', ['Bấm Xóa ở dòng Cảng test 10'], '',
      ['Hiện hộp "Xóa cảng" với câu "Bạn có chắc muốn xóa cảng "Cảng test 10"?"', 'Có nút Xóa và Hủy']),
    K('Xóa cảng thành công', 'P0', 'Đang mở hộp Xóa cảng "Cảng test 10"', ['Bấm Xóa'], '',
      ['Báo "Xóa thành công."', 'Cảng biến mất khỏi danh sách, tổng số giảm 1',
       'Tạo lại cảng cùng tên được (tên đã được giải phóng)']),
    K('Bấm Hủy thì không xóa', 'P1', 'Đang mở hộp Xóa cảng', ['Bấm Hủy'], '', ['Hộp đóng, cảng vẫn còn']),
    K('Cảng đã được phiếu vận chuyển dùng thì không có nút Xóa', 'P0', '"Cảng test 04" đã được 1 phiếu vận chuyển quốc tế chọn',
      ['Xem cột Hành động dòng Cảng test 04'], '', ['Không có nút Xóa, chỉ Sửa, Khóa, Lịch sử']),
    K('Cảng Khóa thì không có nút Xóa', 'P1', '"Cảng test 03" đang Khóa', ['Xem cột Hành động'], '', ['Không có nút Xóa']),
    K('Xóa cảng vừa được dùng ở nơi khác', 'P2', 'Đang mở hộp Xóa "Cảng test 11"; cùng lúc cảng được chọn trong 1 phiếu vận chuyển',
      ['Bấm Xóa'], '', ['Báo "Cảng đang được sử dụng, không thể xóa."', 'Cảng vẫn còn']),
    K('Xóa cảng vừa bị người khác Khóa', 'P2', 'TK-A mở hộp Xóa "Cảng test 11"; TK-H khóa cảng này', ['TK-A bấm Xóa'], '',
      ['Báo "' + KHOA_MSG + '"', 'Cảng không bị xóa']),
]

# ------------------------------------------------------------------ VI. KHÓA / MỞ KHÓA
S_KHOA = [
    K('Hộp xác nhận Khóa cảng', 'P0', '"Cảng test 02" Hoạt động', ['Bấm Khóa ở dòng Cảng test 02'], '',
      ['Hiện hộp "Khóa cảng" với câu hỏi kèm tên cảng', 'Có nút Khóa và Hủy']),
    K('Khóa cảng thành công', 'P0', 'Đang mở hộp Khóa cảng', ['Bấm Khóa'], '',
      ['Báo "Khóa thành công."', 'Nhãn chuyển Khóa màu đỏ', 'Cột Hành động còn Mở khóa, Lịch sử']),
    K('Khóa được cảng đang được dùng', 'P1', '"Cảng test 04" đã được phiếu vận chuyển dùng', ['Bấm Khóa', 'Bấm Khóa ở hộp xác nhận'], '',
      ['Báo "Khóa thành công."', 'Phiếu vận chuyển cũ vẫn giữ cảng này']),
    K('Mở khóa cảng thành công', 'P0', '"Cảng test 03" đang Khóa', ['Bấm Mở khóa', 'Bấm Mở khóa ở hộp xác nhận'], '',
      ['Hộp tiêu đề "Mở khóa cảng"', 'Báo "Mở khóa thành công."', 'Nhãn Hoạt động, hiện lại Sửa (và Xóa nếu chưa được dùng)']),
    K('Bấm Hủy thì không đổi trạng thái', 'P1', 'Đang mở hộp Khóa cảng', ['Bấm Hủy'], '', ['Trạng thái giữ nguyên']),
    K('Lịch sử ghi nhận Khóa / Mở khóa', 'P0', 'Vừa khóa rồi mở khóa "Cảng test 02"', ['Bấm Lịch sử'], '',
      ['Có 2 mốc Thay đổi trạng thái: Hoạt động -> Khóa và Khóa -> Hoạt động, đúng người, thời điểm']),
    K('Hai người cùng khóa một cảng', 'P2', 'TK-A và TK-H cùng mở hộp Khóa "Cảng test 02"', ['TK-A bấm Khóa', 'TK-H bấm Khóa'], '',
      ['TK-A thành công', 'TK-H nhận "' + DOI_MSG + '"', 'Lịch sử chỉ 1 mốc khóa']),
    K('Lọc lại sau khi khóa', 'P2', 'Đang lọc Trạng thái = Hoạt động', ['Khóa 1 cảng trong danh sách'], '',
      ['Danh sách tải lại, cảng vừa khóa không còn trong kết quả lọc']),
]

# ------------------------------------------------------------------ VII. LỊCH SỬ THAY ĐỔI
S_LS = [
    K('Mở Lịch sử thay đổi từ danh sách', 'P0', 'Cảng có nhiều lần thao tác', ['Bấm Lịch sử ở cột Hành động'], '',
      ['Mở cửa sổ "Lịch sử thay đổi: <Tên cảng>"', 'Các mốc xếp mới nhất ở trên',
       'Mỗi mốc có thời điểm ngày/tháng/năm giờ:phút, loại hành động, Người thực hiện']),
    K('Nội dung mốc thay đổi ghi giá trị cũ -> mới', 'P1', 'Cảng vừa đổi Nhóm cảng đến Hà Nội -> Nước ngoài', ['Mở Lịch sử'], '',
      ['Mốc Thay đổi thông tin ghi Nhóm cảng đến: Hà Nội -> Nước ngoài (chữ, không phải số)', 'Chỉ ghi trường có thay đổi']),
    K('Xem lịch sử cảng đang Khóa', 'P2', '"Cảng test 03" đang Khóa', ['Bấm Lịch sử'], '', ['Xem được đủ các mốc']),
    K('Đóng cửa sổ Lịch sử', 'P2', 'Đang mở cửa sổ Lịch sử', ['Bấm Đóng'], '', ['Cửa sổ đóng, danh sách giữ nguyên trang và bộ lọc']),
]

# ------------------------------------------------------------------ VIII. XEM CHI TIẾT CẢNG
S_XEM = [
    K('Bấm Tên cảng mở cửa sổ Xem cảng', 'P0', DLC, ['Bấm vào tên "Cảng test 01"'], '',
      ['Mở cửa sổ "Xem cảng"', 'Các ô hiển thị đúng dữ liệu, không sửa được', 'Không có nút Lưu, Lưu và tiếp tục; có nút Đóng']),
    K('Khối lịch sử trong cửa sổ Xem', 'P1', 'Đang mở cửa sổ Xem cảng', ['Bấm Xem lịch sử'], '',
      ['Hiện các mốc lịch sử của cảng, giống cửa sổ Lịch sử thay đổi']),
    K('Xem chi tiết cảng đang Khóa', 'P2', '"Cảng test 03" đang Khóa', ['Bấm tên cảng'], '', ['Mở được cửa sổ Xem, Trạng thái Khóa']),
]

# ------------------------------------------------------------------ IX. TÙY CHỈNH CỘT
S_COT = [
    K('Mở cấu hình cột', 'P1', DLC, ['Bấm Cấu hình cột'], '',
      ['Mở cửa sổ "Tuỳ chỉnh cột", liệt kê 10 cột, ghi "Đang chọn 8/10 cột"', 'STT, Tên cảng, Hành động bị khóa, không bỏ chọn được']),
    K('Ẩn / hiện cột và lưu cấu hình', 'P1', 'Đang mở Cấu hình cột', ['Bỏ chọn Người tạo', 'Bấm Lưu', 'Tải lại trang (F5)'], '',
      ['Báo "Cập nhật thành công", cột Người tạo bị ẩn', 'Sau F5 vẫn ẩn (cấu hình lưu theo tài khoản)']),
    K('Đổi thứ tự cột', 'P2', 'Đang mở Cấu hình cột', ['Kéo Trạng thái lên trước Là cảng đến', 'Lưu'], '',
      ['Bảng hiển thị theo thứ tự mới']),
    K('Chọn tất cả / Bỏ chọn hết', 'P2', 'Đang mở cửa sổ Tuỳ chỉnh cột', ['Bấm Chọn tất cả', 'Bấm Bỏ chọn hết'], '',
      ['Chọn tất cả: "Đang chọn 10/10 cột"', 'Bỏ chọn hết: các cột bị khóa (STT, Tên cảng, Hành động) vẫn được giữ']),
]

# ------------------------------------------------------------------ X. XUẤT DANH SÁCH EXCEL
S_XUAT = [
    K('Xuất Excel toàn bộ danh sách', 'P0', DLC, ['Bấm Xuất Excel', 'Ở cửa sổ "Chọn trường xuất file" giữ mặc định, bấm Xuất file'], '',
      ['Cửa sổ liệt kê 8 trường, mặc định chọn 6 (theo cột đang hiện trên bảng)', 'Tải file danh_muc_cang.xlsx', 'Báo "Xuất Excel thành công."', 'Số dòng trong file = tổng số cảng ở chân bảng']),
    K('Xuất Excel theo bộ lọc và sắp xếp', 'P0', 'Đang lọc Là cảng đến = Có, xếp Tên cảng A -> Z', ['Bấm Xuất Excel', 'Bấm Xuất file'], '',
      ['File chỉ có cảng đến, đúng thứ tự A -> Z, gồm cả các trang chưa xem']),
    K('Chọn cột khi xuất', 'P1', 'Đang mở cửa sổ chọn cột xuất', ['Bỏ chọn Người tạo, Ngày tạo', 'Kéo đổi thứ tự trường', 'Bấm Xuất file'], '',
      ['File chỉ có các cột được chọn, đúng thứ tự']),
    K('Giá trị trong file đúng với màn', 'P1', 'Đã xuất file', ['Đối chiếu dòng Cảng test 01, Cảng test 02'], '',
      ['Là cảng đến ghi Có / Không', 'Cảng đi để trống Nhóm cảng đến', 'Trạng thái ghi Hoạt động / Khóa, ngày dạng ngày/tháng/năm giờ:phút']),
]

# ------------------------------------------------------------------ XI. IMPORT TỪ FILE EXCEL
S_IMP = [
    K('Mở cửa sổ Import cảng', 'P0', DLC, ['Bấm Import Excel'], '',
      ['Mở cửa sổ "Import cảng"', 'Có nút Chọn file Excel, Tải file mẫu, Load lên bảng', 'Nút Validate, Import chưa bấm được']),
    K('Tải file mẫu', 'P1', 'Đang mở cửa sổ Import cảng', ['Bấm Tải file mẫu'], '',
      ['Tải Mau_import_cang.xlsx', 'Cột: Tên cảng *, Là cảng đến, Nhóm cảng đến, Trạng thái; có dòng hướng dẫn và dòng mẫu']),
    K('Load file lên bảng', 'P0', 'Đã chọn file đúng mẫu 5 dòng', ['Bấm Load lên bảng'], 'File 5 dòng',
      ['Bảng xem trước hiện 5 dòng', 'Ô Tổng = 5']),
    K('Load khi chưa chọn file', 'P2', 'Đang mở cửa sổ Import cảng', ['Bấm Load lên bảng khi chưa chọn file'], '',
      ['Báo "Vui lòng chọn file Excel trước."']),
    K('Validate báo lỗi từng dòng', 'P0', 'Đã Load file có dòng đúng và dòng sai', ['Bấm Validate'],
      ['Dòng 1: Cảng test 30, Có, Hồ Chí Minh, Hoạt động', 'Dòng 2: Cảng test 01 (đã có)', 'Dòng 3: (trống), Có, (trống), Tạm dừng',
       'Dòng 4: Cảng test 31, Có, Đà Nẵng'],
      ['Ô Hợp lệ / Lỗi đúng số dòng', 'Dòng 1 hợp lệ', 'Dòng 2: "Tên cảng đã tồn tại trong hệ thống"',
       'Dòng 3: "Tên cảng không được để trống", "Nhóm cảng đến không được để trống khi là cảng đến", '
       'Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa"',
       'Dòng 4: Nhóm cảng đến chỉ nhận "Hà Nội", "Hồ Chí Minh" hoặc "Nước ngoài"']),
    K('Trùng Tên cảng giữa các dòng trong file', 'P0', 'File có 2 dòng cùng Tên cảng', ['Load', 'Validate'],
      'STT 1 và STT 5 cùng "Cảng test 32"',
      ['Dòng sau báo "Tên cảng bị trùng với dòng n trong file", n chỉ đúng dòng trùng phía trên']),
    K('Là cảng đến sai giá trị', 'P2', 'File có Là cảng đến = "Có thể"', ['Load', 'Validate'], 'Có thể',
      ['Báo Là cảng đến chỉ nhận "Có" hoặc "Không"']),
    K('Tên cảng vượt 255 ký tự trong file', 'P2', 'File có Tên cảng 256 ký tự', ['Load', 'Validate'], 'Chuỗi 256 ký tự',
      ['Báo "Tên cảng tối đa 255 ký tự"']),
    K('Còn dòng lỗi thì không Import được', 'P0', 'Đã Validate, còn dòng lỗi', ['Quan sát nút Import'], '',
      ['Nút Import không bấm được']),
    K('Bỏ dòng lỗi rồi Import', 'P0', 'Đã Validate, có dòng hợp lệ và dòng lỗi', ['Bấm Bỏ dòng lỗi', 'Bấm Import'], '',
      ['Bảng chỉ còn dòng hợp lệ', 'Báo "Import thành công N cảng." (N = số dòng hợp lệ)', 'Cửa sổ đóng, danh sách có cảng mới']),
    K('Giá trị mặc định khi Import', 'P0', 'File có dòng để trống Là cảng đến và Trạng thái', ['Load', 'Validate', 'Import'],
      'Cảng test 33, (trống), (trống), (trống)', ['Cảng tạo là cảng đi, Trạng thái Hoạt động']),
    K('Lịch sử ghi Tạo mới cho cảng Import', 'P2', 'Vừa Import "Cảng test 33"', ['Bấm Lịch sử'], '',
      ['Có mốc Tạo mới đúng người Import']),
    K('File quá 500 dòng', 'P2', 'File có 501 dòng dữ liệu', ['Load lên bảng'], '', ['Báo giới hạn tối đa 500 dòng, không Load']),
    K('File không có dòng dữ liệu', 'P2', 'File chỉ có tiêu đề', ['Load lên bảng'], '', ['Báo "Không có dòng dữ liệu hợp lệ."']),
    K('Đóng cửa sổ không Import', 'P2', 'Đã Load và Validate', ['Bấm Đóng'], '', ['Cửa sổ đóng, không tạo cảng nào']),
]

# ------------------------------------------------------------------ XII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
S_RB = [
    K('Cảng mới tạo chọn được ở Địa chỉ lấy hàng', 'P0', 'Vừa tạo "Cảng test 10" Hoạt động',
      ['Vào ' + DLH, 'Tạo mới, mở ô chọn Cảng đi'], '', ['Có Cảng test 10 trong danh sách chọn']),
    K('Cảng Khóa không chọn được cho dữ liệu mới', 'P0', '"Cảng test 03" đang Khóa', ['Vào ' + DLH, 'Tạo mới, mở ô chọn Cảng đi'], '',
      ['Không chọn được Cảng test 03']),
    K('Dòng cũ đang dùng cảng vừa bị Khóa vẫn giữ giá trị', 'P0', 'Một địa chỉ lấy hàng đang dùng "Cảng test 02"; khóa cảng này',
      ['Mở Sửa địa chỉ lấy hàng đó'], '', ['Ô Cảng đi vẫn hiện Cảng test 02 kèm biểu tượng khóa, không mất giá trị']),
    K('Đổi tên cảng hiển thị ở nơi dùng', 'P2', 'Cảng đang được Địa chỉ lấy hàng dùng', ['Sửa Tên cảng', 'Mở lại Địa chỉ lấy hàng'], '',
      ['Hiển thị tên mới']),
    K('Cảng được phiếu vận chuyển quốc tế dùng thì không xóa được', 'P0', 'Đơn đặt hàng nhập khẩu có phiếu vận chuyển chọn "Cảng test 04"',
      ['Quay lại màn ' + TEN, 'Xem dòng Cảng test 04'], '', ['Không có nút Xóa', 'Vẫn Khóa được']),
]

# ------------------------------------------------------------------ XIII. PHÂN QUYỀN
S_QUYEN = [
    K('Có quyền thì thấy menu và đủ chức năng', 'P0', 'TK-A có quyền "' + QN + '"', ['Đăng nhập TK-A', 'Vào ' + MENU], '',
      ['Thấy mục menu "Cảng đến - Cảng đi"', 'Có đủ Tạo mới, In, Xuất Excel, Import Excel, Sửa, Xóa, Khóa, Lịch sử']),
    K('Không có quyền thì ẩn menu', 'P0', 'TK-B không có quyền "' + QN + '"', ['Đăng nhập TK-B', 'Mở phân hệ Mua hàng => Danh mục'], '',
      ['Danh mục của phân hệ Mua hàng không hiện mục menu của màn này']),
    K('Không có quyền mở thẳng đường dẫn màn', 'P0', 'TK-B không có quyền', ['Đăng nhập TK-B', 'Dán đường dẫn màn ' + TEN + ' vào trình duyệt'], '',
      ['Bị chuyển sang trang không tìm thấy', 'Không thấy dữ liệu cảng']),
    K('Bị thu quyền khi đang thao tác', 'P0', 'TK-A đang mở cửa sổ Tạo cảng; quản trị gỡ quyền "' + QN + '" của TK-A',
      ['TK-A bấm Lưu'], 'Cảng test 40', ['Thao tác bị từ chối, không tạo cảng', 'Tải lại trang thì không vào được màn']),
    K('Được cấp quyền thì dùng được ngay', 'P1', 'TK-B vừa được gán quyền "' + QN + '"', ['TK-B đăng nhập lại', 'Vào ' + MENU], '',
      ['Thấy menu, mở được màn và đủ chức năng']),
    K('Phạm vi dữ liệu: thấy toàn bộ cảng', 'P1', 'TK-A và TK-H thuộc 2 công ty khác nhau, cùng có quyền', ['Cả 2 mở màn'], '',
      ['Cả 2 thấy cùng một danh sách cảng (danh mục dùng chung)']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', S_HIEN), ('TÌM KIẾM & LỌC DANH SÁCH', S_TIM), ('THÊM MỚI', S_THEM),
    ('CHỈNH SỬA', S_SUA), ('XÓA', S_XOA), ('KHÓA / MỞ KHÓA', S_KHOA), ('LỊCH SỬ THAY ĐỔI', S_LS),
    ('XEM CHI TIẾT CẢNG', S_XEM), ('TÙY CHỈNH CỘT', S_COT), ('XUẤT DANH SÁCH EXCEL', S_XUAT),
    ('IMPORT TỪ FILE EXCEL', S_IMP), ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', S_RB), ('PHÂN QUYỀN', S_QUYEN),
]

if __name__ == '__main__':
    allc = [c for _, g in GROUPS for c in g]
    p0 = sum(1 for c in allc if c[1] == 'P0')
    print('Tổng %d case, P0 %d (%.0f%%)' % (len(allc), p0, 100.0 * p0 / len(allc)))
    CH.build(C, GROUPS, DESC)
    sys.path.insert(0, CH.XTL)
    import check_tc  # noqa: E402
    ok = check_tc.kiem(C['out'], 'danh_muc')
    sys.exit(0 if ok else 1)
