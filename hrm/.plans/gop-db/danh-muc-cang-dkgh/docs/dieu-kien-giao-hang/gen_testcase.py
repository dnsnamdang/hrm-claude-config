# -*- coding: utf-8 -*-
"""Testcase màn "Danh mục điều kiện giao hàng" (STT 323) theo KHUÔN CHUẨN danh_muc (tab "13. DM quốc gia").

Không có TC cũ. Dùng K / build của danh-muc-kho/docs/warehouses/_tc_dm_kho_chung.py (chỉ import, không sửa);
case viết riêng theo code hrm-client / hrm-api nhánh develop. Khuôn: ../cang/gen_testcase.py.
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

TEN = 'Danh mục điều kiện giao hàng'
MENU = 'Phân hệ Mua hàng => Danh mục => Điều kiện giao hàng'
QN = 'Quản lý điều kiện giao hàng'
DLC = 'Đã đăng nhập bằng TK-A, đang ở màn ' + TEN
KHOA_MSG = 'Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật.'
DOI_MSG = 'Trạng thái đã bị thay đổi. Vui lòng load lại trang'
USED_MSG = 'Điều kiện giao hàng đang được sử dụng, không thể xóa.'
MA_MSG = 'Chỉ gồm chữ không dấu, số, dấu - và _'
DLH = 'Phân hệ Mua hàng => Danh mục => Địa chỉ lấy hàng'
C = dict(out=os.path.join(HERE, 'testcase - %s.xlsx' % TEN), ten=TEN, ngay='08/12/2026')


def J(*a):
    return '\n'.join(a)


DESC = [
    ('1. Mục đích tính năng', J(
        'Màn "' + TEN + '" quản lý danh sách điều kiện giao hàng quốc tế (vd FOB, CIF, DAP) dùng cho đơn hàng nhập khẩu.',
        'Chức năng: Tạo mới, Chỉnh sửa, Xem chi tiết, Xóa, Khóa / Mở khóa, Lịch sử thay đổi, In, Xuất Excel, Import Excel, '
        'Tùy chỉnh cột.',
        'Đường vào: ' + MENU + '.')),
    ('2. Đối tượng được tính / hiển thị', J(
        'Mọi điều kiện giao hàng của hệ thống, ở 2 trạng thái: Hoạt động (nhãn xanh), Khóa (nhãn đỏ).',
        'Danh mục dùng chung cho mọi công ty, không chia theo công ty / phòng ban.',
        'Cột mặc định: STT, Mã (bấm được, mở cửa sổ Xem điều kiện giao hàng), Tên, Người tạo, Ngày tạo, Trạng thái, '
        'Hành động. Ẩn mặc định: Người cập nhật, Ngày cập nhật.')),
    ('3. Đối tượng bị ẩn / không tính', J(
        '- Bản ghi đã bị Xóa: xóa hẳn khỏi hệ thống, không còn trong danh sách.',
        '- Không có đối tượng nào khác bị ẩn: người có quyền thấy cả bản ghi Khóa.')),
    ('4. Bộ lọc thời gian áp dụng cho', J(
        'Màn không có bộ lọc thời gian. Ô tìm nhanh theo Mã hoặc Tên; 2 ô lọc Trạng thái, Người cập nhật nằm cùng hàng.',
        'Bộ lọc KHÔNG được giữ khi chuyển sang màn khác, tải lại trang (F5) hay mở tab mới: quay lại là về mặc định.')),
    ('5. Cấu trúc dữ liệu / cây phân cấp', J(
        'Danh mục phẳng, không phân cấp. Cửa sổ Tạo / Sửa / Xem gồm: Mã*, Trạng thái (mặc định Hoạt động), Tên*.',
        'Được dùng ở: phiếu vận chuyển quốc tế của đơn đặt hàng nhập khẩu và màn Địa chỉ lấy hàng (ô Điều kiện giao hàng).')),
    ('6. Quy tắc cộng dồn / deduplicate', J(
        'Không cộng dồn. Chống trùng:',
        '- Mã không trùng với BẤT KỲ bản ghi nào trong hệ thống (mọi trạng thái), so không phân biệt hoa / thường.',
        '- Mã tự viết HOA, chỉ gồm chữ không dấu, số, dấu - và _, tối đa 50 ký tự.',
        '- Tên ĐƯỢC trùng giữa các bản ghi.',
        '- Import: 2 dòng cùng Mã trong file báo "Mã bị trùng với dòng n trong file".')),
    ('7. Phân quyền cấp', J(
        '- Quyền "' + QN + '" dùng cho CẢ xem lẫn thêm / sửa / xóa / khóa / in / xuất / import. Không có quyền chỉ xem.',
        '- Không có quyền: mục menu bị ẩn, mở thẳng đường dẫn màn bị chuyển sang trang không tìm thấy.',
        '- Tài khoản test: TK-A có quyền "' + QN + '"; TK-B không có quyền; TK-H tài khoản thứ hai có quyền (dùng cho '
        'các case 2 người thao tác cùng lúc).')),
    ('8. Cách tính các ô thống kê', J(
        'Không có ô thống kê.',
        'Chân bảng: "Hiển thị a–b / N" — N là tổng số bản ghi khớp bộ lọc. Không có dữ liệu: "Không có dữ liệu phù hợp."',
        'Ngày tạo / Ngày cập nhật dạng ngày/tháng/năm giờ:phút.',
        'Import: Tổng = số dòng đọc được; Hợp lệ / Lỗi = kết quả Validate.')),
    ('9. Ghi chú đọc bảng testcase', J(
        '- Dữ liệu mẫu: "TST-01" (Tên "Giao lên tàu test", Hoạt động), "TST-02" (Hoạt động), "TST-03" (Khóa), '
        '"TST-04" (Hoạt động, đã được 1 phiếu vận chuyển quốc tế chọn).',
        '- Thông báo trong cột Expected ghi NGUYÊN VĂN chữ hiển thị trên màn.',
        '- Cột KQ thực tế, DNS check để trống cho người test điền.')),
]

# ------------------------------------------------------------------ I. HIỂN THỊ TRANG & TRUY CẬP
S_HIEN = [
    K('Mở màn hình từ menu', 'P0', 'TK-A có quyền "' + QN + '"', ['Đăng nhập bằng TK-A', 'Vào menu ' + MENU], '',
      ['Mở màn "' + TEN + '"', 'Tiêu đề trang "' + TEN + '"', 'Bảng tải dữ liệu, không báo lỗi']),
    K('Các ô lọc và các nút chức năng được hiển thị', 'P0', 'Vừa vào màn từ menu, chưa đặt bộ lọc', ['Quan sát đầu màn'], '',
      ['Có ô tìm nhanh "Tìm theo mã, tên điều kiện giao hàng", ô lọc Trạng thái, Người cập nhật, nút Tìm kiếm, Làm mới',
       'Có các nút: Tạo mới, In, Xuất Excel, Import Excel, Cấu hình cột']),
    K('Kiểm tra đủ các cột mặc định của bảng', 'P0', DLC, ['Quan sát tiêu đề bảng'], '',
      ['Cột theo thứ tự: STT, Mã, Tên, Người tạo, Ngày tạo, Trạng thái, Hành động',
       'Không hiện Người cập nhật, Ngày cập nhật']),
    K('Các cột mặc định ẩn: bật lên và đọc giá trị', 'P1', DLC,
      ['Bấm Cấu hình cột', 'Tick Người cập nhật, Ngày cập nhật', 'Bấm Lưu, xem dòng "TST-01"'], '',
      ['Hiện thêm 2 cột Người cập nhật, Ngày cập nhật',
       'Người cập nhật đúng người sửa gần nhất, Ngày cập nhật dạng ngày/tháng/năm giờ:phút']),
    K('Dữ liệu đúng với dữ liệu đã tạo', 'P0', 'Đã có "TST-01"', ['Tìm "TST-01"', 'Đối chiếu từng cột'], 'TST-01',
      ['Mã: TST-01 (chữ HOA, dạng liên kết)', 'Tên: Giao lên tàu test',
       'Người tạo, Ngày tạo đúng người và thời điểm tạo', 'Trạng thái: nhãn Hoạt động màu xanh']),
    K('Trạng thái Khóa hiển thị nhãn đỏ', 'P1', 'Đã có "TST-03" đang Khóa', ['Tìm "TST-03"'], 'TST-03',
      ['Trạng thái: nhãn Khóa màu đỏ', 'Cột Hành động không có nút Sửa, Xóa; có nút Mở khóa và Lịch sử']),
    K('Nút ở cột Hành động theo trạng thái', 'P0', 'Có bản ghi Hoạt động chưa dùng, Hoạt động đã dùng, Khóa',
      ['Quan sát cột Hành động của "TST-02", "TST-04", "TST-03"'], '',
      ['TST-02: Sửa, Xóa và nút ba chấm (Khóa, Lịch sử)', 'TST-04 (đã được dùng): Sửa, Khóa, Lịch sử; không có Xóa',
       'TST-03 (Khóa): Mở khóa, Lịch sử']),
    K('Không có dữ liệu thì báo trong bảng', 'P1', DLC, ['Tìm từ khóa không tồn tại'], 'ZZZZ-KHONG-CO',
      ['Bảng hiện "Không có dữ liệu phù hợp."', 'Không báo lỗi']),
    K('Số dòng mặc định mỗi trang', 'P1', 'Có trên 10 bản ghi', ['Mở màn', 'Đếm số dòng trang 1'], '',
      ['Trang 1 có 10 dòng', 'Chân bảng "Hiển thị 1–10 / N"']),
    K('Đổi số dòng mỗi trang', 'P1', 'Có trên 10 bản ghi', ['Đổi số dòng / trang sang 20'], '',
      ['Bảng hiện tối đa 20 dòng, về trang 1']),
    K('Chuyển trang trước / sau', 'P1', 'Có trên 10 bản ghi', ['Bấm trang sau', 'Bấm trang trước'], '',
      ['Trang sau hiện dòng 11 trở đi (STT nối tiếp)', 'Trang trước quay về dòng 1–10']),
    K('Chuyển trang đầu / cuối và trạng thái nút', 'P2', 'Có trên 20 bản ghi', ['Bấm trang cuối', 'Bấm trang đầu'], '',
      ['Trang cuối: nút trang sau / trang cuối không bấm được', 'Trang đầu: nút trang trước / trang đầu không bấm được']),
    K('Thứ tự mặc định: bản ghi tạo mới nhất lên đầu', 'P1', 'Vừa tạo "TST-05"', ['Mở màn'], 'TST-05',
      ['TST-05 ở dòng đầu', 'Các dòng xếp theo Ngày tạo giảm dần']),
    K('Sắp xếp theo Mã', 'P1', DLC, ['Bấm tiêu đề cột Mã', 'Bấm lần nữa'], '',
      ['Lần 1 xếp A -> Z', 'Lần 2 xếp Z -> A', 'Về trang 1']),
    K('Sắp xếp theo Tên, Ngày tạo, Ngày cập nhật', 'P2', 'Đã bật cột Ngày cập nhật',
      ['Lần lượt bấm tiêu đề cột Tên, Ngày tạo, Ngày cập nhật'], '', ['Mỗi cột sắp xếp tăng / giảm đúng giá trị']),
    K('Cột không sắp xếp', 'P2', DLC, ['Bấm tiêu đề cột STT, Người tạo, Trạng thái, Hành động'], '',
      ['Không có biểu tượng sắp xếp, thứ tự không đổi']),
    K('Sắp xếp được giữ khi chuyển trang', 'P2', 'Đang xếp Mã A -> Z', ['Bấm trang sau'], '',
      ['Trang 2 vẫn tiếp tục thứ tự A -> Z']),
    K('In danh sách theo bộ lọc', 'P1', 'Đang lọc Trạng thái = Hoạt động', ['Bấm In'], '',
      ['Mở cửa sổ "Xem trước: DANH MỤC ĐIỀU KIỆN GIAO HÀNG"',
       'Bản in có tiêu đề công ty, 6 cột: STT, Mã, Tên, Người tạo, Ngày tạo, Trạng thái',
       'Chỉ có bản ghi Hoạt động, đúng thứ tự đang sắp xếp, gồm cả các trang chưa xem',
       'Có nút In và nút x đóng cửa sổ']),
]

# ------------------------------------------------------------------ II. TÌM KIẾM & LỌC DANH SÁCH
S_TIM = [
    K('Tìm chính xác theo Mã', 'P0', DLC, ['Nhập "TST-01" vào ô tìm nhanh', 'Bấm Tìm kiếm'], 'TST-01', ['Hiện TST-01']),
    K('Tìm theo Tên', 'P0', DLC, ['Nhập "Giao lên tàu"', 'Nhấn Enter'], 'Giao lên tàu',
      ['Hiện mọi bản ghi có "Giao lên tàu" trong Tên']),
    K('Tìm theo một phần Mã, không phân biệt hoa thường', 'P0', DLC, ['Nhập "tst"', 'Nhấn Enter'], 'tst',
      ['Hiện mọi bản ghi có "TST" trong Mã']),
    K('Tìm có dấu / không dấu', 'P2', DLC, ['Nhập "giao len tau"', 'Nhấn Enter'], 'giao len tau',
      ['Kết quả theo cách so sánh của hệ thống, không báo lỗi']),
    K('Tìm với ký tự đặc biệt', 'P1', DLC, ['Nhập "%"', 'Nhấn Enter'], '%',
      ['Chỉ hiện bản ghi có ký tự % trong Mã hoặc Tên, không hiện toàn bộ danh sách']),
    K('Tìm có khoảng trắng đầu / cuối', 'P2', DLC, ['Nhập "  TST-01  "', 'Nhấn Enter'], '  TST-01  ',
      ['Bỏ khoảng trắng, ra TST-01']),
    K('Ô tìm kiếm chỉ lọc khi nhấn Enter hoặc bấm Tìm kiếm', 'P2', DLC, ['Gõ "TST-02", không nhấn gì'], 'TST-02',
      ['Bảng chưa lọc lại', 'Nhấn Enter thì bảng mới lọc']),
    K('Xóa từ khóa tìm kiếm', 'P2', 'Đang tìm "TST-01"', ['Xóa hết chữ trong ô tìm', 'Nhấn Enter'], '',
      ['Bảng hiện lại toàn bộ bản ghi']),
    K('Lọc theo Trạng thái', 'P0', DLC, ['Chọn Trạng thái = Khóa', 'Chờ 3 giây', 'Đổi sang Hoạt động'], '',
      ['Khóa: chỉ hiện bản ghi Khóa (có TST-03)', 'Hoạt động: chỉ hiện bản ghi Hoạt động']),
    K('Lọc theo Người cập nhật', 'P0', 'TK-A vừa sửa "TST-02"', ['Chọn Người cập nhật = TK-A', 'Chờ 3 giây'], 'TK-A',
      ['Chỉ hiện bản ghi có người cập nhật gần nhất là TK-A']),
    K('Kết hợp tìm kiếm với các ô lọc', 'P1', DLC, ['Nhập "TST"', 'Chọn Trạng thái = Hoạt động', 'Chờ 3 giây'], '',
      ['Chỉ hiện bản ghi thỏa mãn đồng thời các điều kiện (không có TST-03)']),
    K('Tổng số và phân trang sau khi lọc', 'P1', DLC, ['Chọn Trạng thái = Hoạt động', 'Xem chân bảng'], '',
      ['N ở chân bảng = số bản ghi Hoạt động', 'Về trang 1, phân trang tính theo kết quả lọc']),
    K('Bấm Làm mới xóa mọi điều kiện', 'P0', 'Đang tìm và lọc', ['Bấm Làm mới'], '',
      ['Ô tìm và các ô lọc về trống', 'Bảng hiện lại toàn bộ bản ghi, về trang 1']),
    K('Bộ lọc không giữ khi chuyển sang màn khác', 'P2', 'Đang lọc Trạng thái = Khóa',
      ['Vào màn khác qua menu', 'Quay lại màn ' + TEN], '', ['Bộ lọc về mặc định, bảng hiện toàn bộ bản ghi']),
    K('Bộ lọc không giữ khi tải lại trang (F5) hoặc mở tab mới', 'P2', 'Đang lọc Trạng thái = Khóa',
      ['Nhấn F5', 'Mở màn ở tab mới'], '', ['Cả 2 trường hợp bộ lọc về mặc định']),
]

# ------------------------------------------------------------------ III. THÊM MỚI
S_THEM = [
    K('Giao diện cửa sổ Tạo điều kiện giao hàng', 'P0', DLC, ['Bấm Tạo mới'], '',
      ['Mở cửa sổ "Tạo điều kiện giao hàng"', 'Có ô Mã (dấu *, gợi ý "VD: FOB"), Trạng thái mặc định Hoạt động, Tên (dấu *)',
       'Có nút Lưu, Lưu và tiếp tục, Đóng']),
    K('Thêm mới thành công', 'P0', 'Đang mở cửa sổ Tạo', ['Nhập Mã, Tên', 'Bấm Lưu'], ['Mã: TST-10', 'Tên: Điều kiện test 10'],
      ['Báo "Thêm mới thành công."', 'Cửa sổ đóng, danh sách tải lại, TST-10 ở dòng đầu, Trạng thái Hoạt động']),
    K('Mã chữ thường tự đổi thành chữ HOA', 'P0', 'Đang mở cửa sổ Tạo', ['Gõ Mã chữ thường', 'Nhập Tên', 'Bấm Lưu'],
      ['Mã: tst-11', 'Tên: Điều kiện test 11'], ['Ô Mã hiện ngay "TST-11" khi gõ', 'Lưu thành công với Mã TST-11']),
    K('Thêm ở trạng thái Khóa', 'P2', 'Đang mở cửa sổ Tạo', ['Nhập Mã, Tên', 'Chọn Trạng thái = Khóa', 'Bấm Lưu'],
      'Mã: TST-12', ['Lưu thành công, dòng mới có nhãn Khóa']),
    K('Lịch sử ghi nhận Tạo mới', 'P0', 'Vừa tạo "TST-10"', ['Bấm Lịch sử ở dòng TST-10'], '',
      ['Cửa sổ "Lịch sử thay đổi: TST-10" có 1 mốc Tạo mới, đúng người tạo và thời điểm']),
    K('Thiếu Mã và Tên thì bị chặn', 'P0', 'Đang mở cửa sổ Tạo', ['Để trống Mã và Tên', 'Bấm Lưu'], '',
      ['Cả 2 ô Mã, Tên cùng viền đỏ, dưới ô báo "Bắt buộc phải nhập"', 'Báo "Bạn chưa nhập đầy đủ thông tin."', 'Không tạo bản ghi']),
    K('Mã có dấu cách / ký tự đặc biệt thì báo đỏ ngay', 'P0', 'Đang mở cửa sổ Tạo', ['Gõ Mã sai ký tự'], 'Mã: fob @1',
      ['Ô Mã hiện "FOB @1", viền đỏ, dưới ô báo "' + MA_MSG + '" ngay khi gõ', 'Bấm Lưu không tạo bản ghi']),
    K('Mã có chữ tiếng Việt có dấu thì báo đỏ', 'P1', 'Đang mở cửa sổ Tạo', ['Gõ Mã có dấu'], 'Mã: GIAOTÀU',
      ['Báo đỏ "' + MA_MSG + '"', 'Không lưu được']),
    K('Mã gồm chữ, số, dấu - và _ thì hợp lệ', 'P1', 'Đang mở cửa sổ Tạo', ['Gõ Mã', 'Nhập Tên', 'Bấm Lưu'], 'Mã: TST_13-A',
      ['Không báo lỗi, lưu thành công']),
    K('Mã đúng 50 ký tự thì lưu được', 'P1', 'Đang mở cửa sổ Tạo', ['Nhập Mã 50 ký tự', 'Nhập Tên', 'Bấm Lưu'], 'Chuỗi 50 ký tự A-Z',
      ['Lưu thành công']),
    K('Mã vượt 50 ký tự thì báo đỏ', 'P0', 'Đang mở cửa sổ Tạo', ['Nhập Mã 51 ký tự'], 'Chuỗi 51 ký tự A-Z',
      ['Báo đỏ ngay "Vui lòng nhập tối đa 50 ký tự."', 'Không lưu được']),
    K('Mã trùng bản ghi đã có thì bị chặn', 'P0', 'Đã có "TST-01"', ['Nhập Mã "TST-01", Tên bất kỳ', 'Bấm Lưu'], 'TST-01',
      ['Ô Mã báo đỏ "Đã tồn tại trên hệ thống"', 'Không tạo bản ghi']),
    K('Mã trùng khác hoa thường cũng bị chặn', 'P0', 'Đã có "TST-01"', ['Gõ "tst-01"', 'Bấm Lưu'], 'tst-01',
      ['Mã tự thành TST-01, báo đỏ "Đã tồn tại trên hệ thống"']),
    K('Mã trùng bản ghi đang Khóa cũng bị chặn', 'P1', '"TST-03" đang Khóa', ['Nhập Mã "TST-03"', 'Bấm Lưu'], 'TST-03',
      ['Báo đỏ "Đã tồn tại trên hệ thống"']),
    K('Tên được trùng bản ghi khác', 'P1', 'Đã có "TST-01" tên "Giao lên tàu test"', ['Nhập Mã mới, Tên trùng', 'Bấm Lưu'],
      ['Mã: TST-14', 'Tên: Giao lên tàu test'], ['Lưu thành công, không báo trùng']),
    K('Tên chỉ có khoảng trắng thì bị chặn', 'P1', 'Đang mở cửa sổ Tạo', ['Nhập Mã', 'Nhập Tên toàn khoảng trắng', 'Bấm Lưu'],
      'Tên: "     "', ['Ô Tên báo đỏ "Bắt buộc phải nhập"']),
    K('Tên đúng 255 ký tự thì lưu được', 'P2', 'Đang mở cửa sổ Tạo', ['Nhập Tên 255 ký tự', 'Bấm Lưu'], 'Chuỗi 255 ký tự',
      ['Lưu thành công, tên dài xuống dòng trong ô']),
    K('Tên vượt 255 ký tự thì báo đỏ', 'P1', 'Đang mở cửa sổ Tạo', ['Nhập Tên 256 ký tự'], 'Chuỗi 256 ký tự',
      ['Báo đỏ "Vui lòng nhập tối đa 255 ký tự."', 'Không lưu được']),
    K('Khoảng trắng đầu / cuối của Tên được bỏ khi lưu', 'P2', 'Đang mở cửa sổ Tạo', ['Nhập Tên có khoảng trắng 2 đầu', 'Bấm Lưu'],
      '  Điều kiện test 15  ', ['Tên lưu là "Điều kiện test 15"']),
    K('Lỗi biến mất khi nhập lại', 'P2', 'Ô Tên đang báo đỏ "Bắt buộc phải nhập"', ['Gõ Tên'], 'Điều kiện test 16',
      ['Viền đỏ và dòng báo lỗi dưới ô mất ngay khi gõ']),
    K('Lưu và tiếp tục', 'P0', 'Đang mở cửa sổ Tạo', ['Nhập Mã, Tên', 'Bấm Lưu và tiếp tục'], 'Mã: TST-17',
      ['Báo "Thêm mới thành công."', 'Cửa sổ vẫn mở, các ô về trắng, Trạng thái về Hoạt động', 'Danh sách phía sau đã có TST-17']),
    K('Đóng khi chưa nhập gì', 'P2', 'Đang mở cửa sổ Tạo', ['Bấm Đóng (hoặc dấu x)'], '', ['Cửa sổ đóng ngay, không hỏi']),
    K('Đóng khi đã nhập dữ liệu: Thoát / Ở lại', 'P0', 'Đã nhập Mã trong cửa sổ Tạo',
      ['Bấm Đóng', 'Bấm Ở lại', 'Bấm Đóng lần nữa, chọn Thoát'], 'Mã: TST-18',
      ['Hiện hộp "Thông tin chưa lưu"', 'Ở lại: giữ nguyên dữ liệu đã nhập', 'Thoát: đóng cửa sổ, không tạo bản ghi']),
    K('Bấm Lưu liên tục nhiều lần', 'P1', 'Đang mở cửa sổ Tạo', ['Nhập Mã, Tên', 'Bấm Lưu 3 lần thật nhanh'], 'Mã: TST-19',
      ['Chỉ tạo 1 bản ghi']),
    K('Hai người cùng tạo trùng Mã', 'P2', 'TK-A và TK-H cùng mở cửa sổ Tạo',
      ['Cả 2 nhập cùng Mã', 'TK-A bấm Lưu', 'TK-H bấm Lưu'], 'Mã: TST-20',
      ['TK-A lưu thành công', 'TK-H bị báo "Đã tồn tại trên hệ thống"']),
]

# ------------------------------------------------------------------ IV. CHỈNH SỬA
S_SUA = [
    K('Mở cửa sổ Sửa, dữ liệu điền đúng', 'P0', 'Đã có "TST-01"', ['Bấm Sửa ở dòng TST-01'], '',
      ['Mở cửa sổ "Sửa điều kiện giao hàng"', 'Mã, Tên, Trạng thái đúng như đã lưu', 'Có nút Lưu, Đóng; không có Lưu và tiếp tục']),
    K('Sửa Tên thành công', 'P0', 'Đang mở Sửa "TST-02"', ['Đổi Tên', 'Bấm Lưu'], 'Điều kiện test 02 sửa',
      ['Báo "Cập nhật thành công."', 'Danh sách hiện tên mới', 'Người cập nhật = người sửa, Ngày cập nhật = thời điểm sửa']),
    K('Sửa Mã thành công', 'P0', 'Đang mở Sửa "TST-02"', ['Đổi Mã', 'Bấm Lưu'], 'tst-02b',
      ['Mã lưu là TST-02B', 'Báo "Cập nhật thành công."']),
    K('Giữ nguyên Mã của chính mình thì lưu được', 'P1', 'Đang mở Sửa "TST-01"', ['Không đổi Mã, đổi Tên', 'Bấm Lưu'], '',
      ['Không báo trùng, lưu thành công']),
    K('Sửa Mã trùng bản ghi khác thì bị chặn', 'P0', 'Đang mở Sửa "TST-02"', ['Đổi Mã thành "TST-01"', 'Bấm Lưu'], 'TST-01',
      ['Báo đỏ "Đã tồn tại trên hệ thống"', 'Không lưu']),
    K('Sửa Mã sai ký tự thì báo đỏ', 'P1', 'Đang mở Sửa "TST-02"', ['Đổi Mã có dấu cách'], 'TST 02',
      ['Báo đỏ "' + MA_MSG + '"', 'Không lưu được']),
    K('Xóa trống Tên khi sửa thì bị chặn', 'P1', 'Đang mở Sửa "TST-02"', ['Xóa hết Tên', 'Bấm Lưu'], '',
      ['Báo đỏ "Bắt buộc phải nhập"', 'Không lưu']),
    K('Lịch sử ghi nhận sửa thông tin', 'P0', 'Vừa sửa Tên của "TST-02"', ['Bấm Lịch sử ở dòng vừa sửa'], '',
      ['Có mốc Thay đổi thông tin mới nhất ở trên', 'Ghi Tên: giá trị cũ -> giá trị mới, đúng người sửa']),
    K('Không đổi gì thì không ghi lịch sử', 'P2', 'Đang mở Sửa "TST-01"', ['Không đổi gì', 'Bấm Lưu', 'Mở Lịch sử'], '',
      ['Không phát sinh mốc lịch sử mới']),
    K('Đổi Trạng thái trong cửa sổ Sửa', 'P1', 'Đang mở Sửa "TST-02"', ['Chọn Trạng thái = Khóa', 'Bấm Lưu'], '',
      ['Lưu thành công, nhãn Khóa', 'Lịch sử ghi mốc Thay đổi trạng thái: Hoạt động -> Khóa']),
    K('Hủy sửa: đóng không lưu', 'P1', 'Đã đổi Tên trong cửa sổ Sửa', ['Bấm Đóng', 'Chọn Thoát'], '',
      ['Hiện hộp "Thông tin chưa lưu"', 'Thoát: dữ liệu giữ như cũ']),
    K('Sửa bản ghi vừa bị người khác Khóa', 'P0', 'TK-A mở Sửa "TST-02"; TK-H khóa bản ghi này', ['TK-A đổi Tên', 'Bấm Lưu'], '',
      ['Báo "' + KHOA_MSG + '"', 'Không lưu']),
    K('Sửa bản ghi vừa bị người khác Xóa', 'P2', 'TK-A mở Sửa "TST-10"; TK-H xóa bản ghi này', ['TK-A bấm Lưu'], '',
      ['Báo lỗi, không tạo lại bản ghi']),
    K('Hai người cùng sửa một bản ghi', 'P2', 'TK-A và TK-H cùng mở Sửa "TST-01"', ['TK-A đổi Tên, Lưu', 'TK-H đổi Tên khác, Lưu'], '',
      ['Cả 2 lưu thành công, kết quả là lần lưu sau', 'Lịch sử có 2 mốc của 2 người']),
]

# ------------------------------------------------------------------ V. XÓA
S_XOA = [
    K('Hộp xác nhận Xóa', 'P0', 'Có "TST-10" Hoạt động, chưa được dùng', ['Bấm Xóa ở dòng TST-10'], '',
      ['Hiện hộp "Xóa điều kiện giao hàng" với câu "Bạn có chắc muốn xóa điều kiện giao hàng "TST-10 - Điều kiện test 10"?"',
       'Có nút Xóa và Hủy']),
    K('Xóa thành công', 'P0', 'Đang mở hộp Xóa "TST-10"', ['Bấm Xóa'], '',
      ['Báo "Xóa thành công."', 'Bản ghi biến mất khỏi danh sách, tổng số giảm 1', 'Tạo lại được bản ghi cùng Mã TST-10']),
    K('Bấm Hủy thì không xóa', 'P1', 'Đang mở hộp Xóa', ['Bấm Hủy'], '', ['Hộp đóng, bản ghi vẫn còn']),
    K('Bản ghi đã được phiếu vận chuyển dùng thì không có nút Xóa', 'P0', '"TST-04" đã được 1 phiếu vận chuyển quốc tế chọn',
      ['Xem cột Hành động dòng TST-04'], '', ['Không có nút Xóa, chỉ Sửa, Khóa, Lịch sử']),
    K('Bản ghi Khóa thì không có nút Xóa', 'P1', '"TST-03" đang Khóa', ['Xem cột Hành động'], '', ['Không có nút Xóa']),
    K('Xóa bản ghi vừa được dùng ở nơi khác', 'P2', 'Đang mở hộp Xóa "TST-11"; cùng lúc bản ghi được chọn trong 1 phiếu vận chuyển',
      ['Bấm Xóa'], '', ['Báo "' + USED_MSG + '"', 'Bản ghi vẫn còn']),
    K('Xóa bản ghi vừa bị người khác Khóa', 'P2', 'TK-A mở hộp Xóa "TST-11"; TK-H khóa bản ghi này', ['TK-A bấm Xóa'], '',
      ['Báo "' + KHOA_MSG + '"', 'Bản ghi không bị xóa']),
]

# ------------------------------------------------------------------ VI. KHÓA / MỞ KHÓA
S_KHOA = [
    K('Hộp xác nhận Khóa', 'P0', '"TST-02" Hoạt động', ['Bấm nút ba chấm ở dòng TST-02, chọn Khóa'], '',
      ['Hiện hộp "Khóa điều kiện giao hàng" kèm "TST-02 - <Tên>"', 'Có nút Khóa và Hủy']),
    K('Khóa thành công', 'P0', 'Đang mở hộp Khóa', ['Bấm Khóa'], '',
      ['Báo "Khóa thành công."', 'Nhãn chuyển Khóa màu đỏ', 'Cột Hành động còn Mở khóa, Lịch sử']),
    K('Khóa được bản ghi đang được dùng', 'P1', '"TST-04" đã được phiếu vận chuyển dùng', ['Bấm Khóa', 'Bấm Khóa ở hộp xác nhận'], '',
      ['Báo "Khóa thành công."', 'Phiếu vận chuyển cũ vẫn giữ điều kiện này']),
    K('Mở khóa thành công', 'P0', '"TST-03" đang Khóa', ['Bấm Mở khóa', 'Bấm Mở khóa ở hộp xác nhận'], '',
      ['Hộp tiêu đề "Mở khóa điều kiện giao hàng"', 'Báo "Mở khóa thành công."', 'Nhãn Hoạt động, hiện lại Sửa']),
    K('Bấm Hủy thì không đổi trạng thái', 'P1', 'Đang mở hộp Khóa', ['Bấm Hủy'], '', ['Trạng thái giữ nguyên']),
    K('Lịch sử ghi nhận Khóa / Mở khóa', 'P0', 'Vừa khóa rồi mở khóa "TST-02"', ['Bấm Lịch sử'], '',
      ['Có 2 mốc Thay đổi trạng thái: Hoạt động -> Khóa và Khóa -> Hoạt động, đúng người, thời điểm']),
    K('Hai người cùng khóa một bản ghi', 'P2', 'TK-A và TK-H cùng mở hộp Khóa "TST-02"', ['TK-A bấm Khóa', 'TK-H bấm Khóa'], '',
      ['TK-A thành công', 'TK-H nhận "' + DOI_MSG + '"', 'Lịch sử chỉ 1 mốc khóa']),
]

# ------------------------------------------------------------------ VII. LỊCH SỬ THAY ĐỔI
S_LS = [
    K('Mở Lịch sử thay đổi từ danh sách', 'P0', 'Bản ghi có nhiều lần thao tác', ['Bấm Lịch sử ở cột Hành động'], '',
      ['Mở cửa sổ "Lịch sử thay đổi: <Mã>"', 'Các mốc xếp mới nhất ở trên',
       'Mỗi mốc có thời điểm ngày/tháng/năm giờ:phút, loại hành động, Người thực hiện']),
    K('Nội dung mốc thay đổi ghi giá trị cũ -> mới', 'P1', 'Bản ghi vừa đổi Mã và Tên', ['Mở Lịch sử'], '',
      ['Mốc Thay đổi thông tin ghi Mã, Tên: giá trị cũ -> mới', 'Chỉ ghi trường có thay đổi']),
    K('Lọc mốc trong cửa sổ Lịch sử', 'P2', 'Đang mở cửa sổ Lịch sử có nhiều mốc', ['Bấm Bộ lọc', 'Chọn Loại hành động = Thay đổi trạng thái'], '',
      ['Chỉ còn các mốc Thay đổi trạng thái']),
    K('Xem lịch sử bản ghi đang Khóa', 'P2', '"TST-03" đang Khóa', ['Bấm Lịch sử'], '', ['Xem được đủ các mốc']),
]

# ------------------------------------------------------------------ VIII. XEM CHI TIẾT ĐIỀU KIỆN GIAO HÀNG
S_XEM = [
    K('Bấm Mã mở cửa sổ Xem', 'P0', DLC, ['Bấm vào Mã "TST-01"'], '',
      ['Mở cửa sổ "Xem điều kiện giao hàng"', 'Các ô hiển thị đúng dữ liệu, không sửa được', 'Không có nút Lưu; có nút Đóng']),
    K('Khối lịch sử trong cửa sổ Xem', 'P1', 'Đang mở cửa sổ Xem', ['Bấm Xem lịch sử'], '',
      ['Mở khối Lịch sử kèm số mốc, hiện các mốc như cửa sổ Lịch sử thay đổi']),
    K('Xem chi tiết bản ghi đang Khóa', 'P2', '"TST-03" đang Khóa', ['Bấm Mã'], '', ['Mở được cửa sổ Xem, Trạng thái Khóa']),
]

# ------------------------------------------------------------------ IX. TÙY CHỈNH CỘT
S_COT = [
    K('Mở cấu hình cột', 'P1', DLC, ['Bấm Cấu hình cột'], '',
      ['Mở cửa sổ "Tuỳ chỉnh cột", liệt kê 9 cột, ghi "Đang chọn 7/9 cột"', 'STT, Mã, Hành động bị khóa, không bỏ chọn được']),
    K('Ẩn / hiện cột và lưu cấu hình', 'P1', 'Đang mở Cấu hình cột', ['Bỏ chọn Người tạo', 'Bấm Lưu', 'Tải lại trang (F5)'], '',
      ['Báo "Cập nhật thành công", cột Người tạo bị ẩn', 'Sau F5 vẫn ẩn (cấu hình lưu theo tài khoản)']),
    K('Đổi thứ tự cột', 'P2', 'Đang mở Cấu hình cột', ['Kéo Trạng thái lên trước Tên', 'Bấm Lưu'], '', ['Bảng hiển thị theo thứ tự mới']),
    K('Chọn tất cả / Bỏ chọn hết', 'P2', 'Đang mở cửa sổ Tuỳ chỉnh cột', ['Bấm Chọn tất cả', 'Bấm Bỏ chọn hết'], '',
      ['Chọn tất cả: "Đang chọn 9/9 cột"', 'Bỏ chọn hết: các cột bị khóa (STT, Mã, Hành động) vẫn được giữ']),
]

# ------------------------------------------------------------------ X. XUẤT DANH SÁCH EXCEL
S_XUAT = [
    K('Xuất Excel toàn bộ danh sách', 'P0', DLC, ['Bấm Xuất Excel', 'Ở cửa sổ "Chọn trường xuất file" giữ mặc định, bấm Xuất file'], '',
      ['Cửa sổ liệt kê 7 trường, mặc định chọn 5 (theo cột đang hiện trên bảng)', 'Tải file danh_muc_dieu_kien_giao_hang.xlsx',
       'Báo "Xuất Excel thành công."', 'Số dòng trong file = tổng số bản ghi ở chân bảng']),
    K('Xuất Excel theo bộ lọc và sắp xếp', 'P0', 'Đang lọc Trạng thái = Hoạt động, xếp Mã A -> Z', ['Bấm Xuất Excel', 'Bấm Xuất file'], '',
      ['File chỉ có bản ghi Hoạt động, đúng thứ tự A -> Z, gồm cả các trang chưa xem']),
    K('Chọn trường khi xuất', 'P1', 'Đang mở cửa sổ chọn trường', ['Bỏ chọn Người tạo, Ngày tạo', 'Kéo đổi thứ tự trường', 'Bấm Xuất file'], '',
      ['File chỉ có các trường được chọn, đúng thứ tự']),
    K('Giá trị trong file đúng với màn', 'P1', 'Đã xuất file', ['Đối chiếu dòng TST-01'], '',
      ['Mã, Tên, Trạng thái, Người tạo, Ngày tạo trùng với bảng', 'Ngày dạng ngày/tháng/năm giờ:phút']),
]

# ------------------------------------------------------------------ XI. IMPORT TỪ FILE EXCEL
S_IMP = [
    K('Mở cửa sổ Import', 'P0', DLC, ['Bấm Import Excel'], '',
      ['Mở cửa sổ "Import điều kiện giao hàng"', 'Có nút Chọn file Excel, Tải file mẫu, Load lên bảng', 'Nút Validate, Import chưa bấm được']),
    K('Tải file mẫu', 'P1', 'Đang mở cửa sổ Import', ['Bấm Tải file mẫu'], '',
      ['Tải Mau_import_dieu_kien_giao_hang.xlsx', 'Cột: STT, Mã *, Tên *, Trạng thái; có dòng hướng dẫn và 2 dòng mẫu FOB, CIF']),
    K('Load file lên bảng', 'P0', 'Đã chọn file đúng mẫu 5 dòng', ['Bấm Load lên bảng'], 'File 5 dòng',
      ['Bảng xem trước hiện 5 dòng', 'Ô Tổng = 5']),
    K('Load khi chưa chọn file', 'P2', 'Đang mở cửa sổ Import', ['Bấm Load lên bảng khi chưa chọn file'], '',
      ['Báo "Vui lòng chọn file Excel trước."']),
    K('Validate báo lỗi từng dòng', 'P0', 'Đã Load file có dòng đúng và dòng sai', ['Bấm Validate'],
      ['Dòng 1: TST-30, Điều kiện test 30, Hoạt động', 'Dòng 2: tst_31, Điều kiện test 31, (trống)', 'Dòng 3: TST-01 (đã có)',
       'Dòng 4: TS T@3, (trống), Tạm dừng'],
      ['Tổng 4, Hợp lệ 2, Lỗi 2; báo "Validate xong: 2 hợp lệ, 2 không hợp lệ."', 'Dòng 1, 2 hợp lệ (bị khóa, không sửa được)',
       'Dòng 3: "Mã đã tồn tại trong hệ thống"',
       'Dòng 4: "Mã chỉ gồm chữ không dấu, số, dấu - và _", "Tên không được để trống", '
       'Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa"']),
    K('Trùng Mã giữa các dòng trong file', 'P0', 'File có 2 dòng cùng Mã', ['Load', 'Validate'], 'STT 1 và STT 5 cùng "TST-32"',
      ['Dòng sau báo "Mã bị trùng với dòng n trong file", n chỉ đúng dòng trùng phía trên']),
    K('Mã quá 50 ký tự trong file', 'P2', 'File có Mã 51 ký tự', ['Load', 'Validate'], 'Chuỗi 51 ký tự', ['Báo "Mã tối đa 50 ký tự"']),
    K('Tên quá 255 ký tự trong file', 'P2', 'File có Tên 256 ký tự', ['Load', 'Validate'], 'Chuỗi 256 ký tự', ['Báo "Tên tối đa 255 ký tự"']),
    K('Còn dòng lỗi thì không Import được', 'P0', 'Đã Validate, còn dòng lỗi', ['Quan sát nút Import'], '', ['Nút Import không bấm được']),
    K('Bỏ dòng lỗi rồi Import', 'P0', 'Đã Validate, có dòng hợp lệ và dòng lỗi', ['Bấm Bỏ dòng lỗi', 'Bấm Import'], '',
      ['Bảng chỉ còn dòng hợp lệ', 'Báo "Import thành công N điều kiện giao hàng." (N = số dòng hợp lệ)',
       'Cửa sổ đóng, danh sách có bản ghi mới']),
    K('Mã chữ thường và Trạng thái trống khi Import', 'P0', 'File có dòng Mã "tst_31", Trạng thái trống', ['Load', 'Validate', 'Import'],
      'tst_31', ['Bản ghi tạo với Mã TST_31, Trạng thái Hoạt động']),
    K('Lịch sử ghi Tạo mới cho bản ghi Import', 'P2', 'Vừa Import "TST-30"', ['Bấm Lịch sử'], '', ['Có mốc Tạo mới đúng người Import']),
    K('Xoá trạng thái validate để sửa lại', 'P2', 'Đã Validate', ['Bấm Xoá trạng thái validate', 'Sửa dòng hợp lệ'], '',
      ['Mọi dòng mở lại để sửa, phải Validate lại']),
    K('File quá 500 dòng', 'P2', 'File có 501 dòng dữ liệu', ['Load lên bảng'], '', ['Báo giới hạn tối đa 500 dòng, không Load']),
    K('Đóng cửa sổ không Import', 'P2', 'Đã Load và Validate', ['Bấm Đóng'], '', ['Cửa sổ đóng, không tạo bản ghi nào']),
]

# ------------------------------------------------------------------ XII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
S_RB = [
    K('Bản ghi mới tạo chọn được ở Địa chỉ lấy hàng', 'P0', 'Vừa tạo "TST-10" Hoạt động',
      ['Vào ' + DLH, 'Tạo mới, mở ô chọn Điều kiện giao hàng'], '', ['Có TST-10 trong danh sách chọn']),
    K('Bản ghi Khóa không chọn được cho dữ liệu mới', 'P0', '"TST-03" đang Khóa',
      ['Vào ' + DLH, 'Tạo mới, mở ô chọn Điều kiện giao hàng'], '', ['Không chọn được TST-03']),
    K('Dòng cũ đang dùng bản ghi vừa bị Khóa vẫn giữ giá trị', 'P0', 'Một địa chỉ lấy hàng đang dùng "TST-02"; khóa bản ghi này',
      ['Mở Sửa địa chỉ lấy hàng đó'], '', ['Ô Điều kiện giao hàng vẫn hiện TST-02 kèm biểu tượng khóa, không mất giá trị']),
    K('Import Địa chỉ lấy hàng theo Mã điều kiện giao hàng', 'P1', 'Có "TST-01" Hoạt động',
      ['Vào ' + DLH, 'Import file có cột Mã điều kiện giao hàng = TST-01', 'Validate'], 'TST-01',
      ['Dòng hợp lệ, nhận đúng điều kiện giao hàng TST-01']),
    K('Đổi Tên hiển thị ở nơi dùng', 'P2', 'Bản ghi đang được Địa chỉ lấy hàng dùng', ['Sửa Tên', 'Mở lại Địa chỉ lấy hàng'], '',
      ['Hiển thị tên mới']),
    K('Bản ghi được phiếu vận chuyển quốc tế dùng thì không xóa được', 'P0', 'Đơn đặt hàng nhập khẩu có phiếu vận chuyển chọn "TST-04"',
      ['Quay lại màn ' + TEN, 'Xem dòng TST-04'], '', ['Không có nút Xóa', 'Vẫn Khóa được']),
]

# ------------------------------------------------------------------ XIII. PHÂN QUYỀN
S_QUYEN = [
    K('Có quyền thì thấy menu và đủ chức năng', 'P0', 'TK-A có quyền "' + QN + '"', ['Đăng nhập TK-A', 'Vào ' + MENU], '',
      ['Thấy mục menu "Điều kiện giao hàng"', 'Có đủ Tạo mới, In, Xuất Excel, Import Excel, Sửa, Xóa, Khóa, Lịch sử']),
    K('Không có quyền thì ẩn menu', 'P0', 'TK-B không có quyền "' + QN + '"', ['Đăng nhập TK-B', 'Mở phân hệ Mua hàng => Danh mục'], '',
      ['Danh mục của phân hệ Mua hàng không hiện mục menu của màn này']),
    K('Không có quyền mở thẳng đường dẫn màn', 'P0', 'TK-B không có quyền', ['Đăng nhập TK-B', 'Dán đường dẫn màn ' + TEN + ' vào trình duyệt'], '',
      ['Bị chuyển sang trang không tìm thấy', 'Không thấy dữ liệu']),
    K('Bị thu quyền khi đang thao tác', 'P0', 'TK-A đang mở cửa sổ Tạo; quản trị gỡ quyền "' + QN + '" của TK-A', ['TK-A bấm Lưu'], 'TST-40',
      ['Thao tác bị từ chối, không tạo bản ghi', 'Tải lại trang thì không vào được màn']),
    K('Được cấp quyền thì dùng được ngay', 'P1', 'TK-B vừa được gán quyền "' + QN + '"', ['TK-B đăng nhập lại', 'Vào ' + MENU], '',
      ['Thấy menu, mở được màn và đủ chức năng']),
    K('Phạm vi dữ liệu: thấy toàn bộ bản ghi', 'P1', 'TK-A và TK-H thuộc 2 công ty khác nhau, cùng có quyền', ['Cả 2 mở màn'], '',
      ['Cả 2 thấy cùng một danh sách (danh mục dùng chung)']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', S_HIEN), ('TÌM KIẾM & LỌC DANH SÁCH', S_TIM), ('THÊM MỚI', S_THEM),
    ('CHỈNH SỬA', S_SUA), ('XÓA', S_XOA), ('KHÓA / MỞ KHÓA', S_KHOA), ('LỊCH SỬ THAY ĐỔI', S_LS),
    ('XEM CHI TIẾT ĐIỀU KIỆN GIAO HÀNG', S_XEM), ('TÙY CHỈNH CỘT', S_COT), ('XUẤT DANH SÁCH EXCEL', S_XUAT),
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
