# -*- coding: utf-8 -*-
"""Testcase màn "Danh sách loại hình XNK" theo KHUÔN CHUẨN tab "13. DM quốc gia" (03/11/2026).

Không có testcase cũ. Khuôn: danh-muc-kho/docs/warehouses/gen_testcase.py.
  - Case chung lấy từ danh-muc-kho/docs/warehouses/_tc_dm_kho_chung.py (hàm gen(C) — CHỈ import, không sửa), chỉ chọn
    case có câu chữ khớp màn này; câu "Lưu & Tiếp tục" đổi thành nhãn thật "Lưu và tiếp tục".
  - Case riêng của màn viết theo code develop (FE pages/purchase/import-export-types, BE Modules/Purchase ImportExportType*).
  - Nhóm khuôn danh_muc không có nhóm In: case In đặt trong nhóm "XUẤT DANH SÁCH EXCEL VÀ IN DANH SÁCH".
Chạy: python gen_testcase.py  (build_chuan tự gọi check_tc.py, phải 0 lỗi)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs')
sys.path.insert(0, os.path.join(KHO, 'warehouses'))
sys.path.insert(0, KHO)
import _lib_win  # noqa: E402,F401  (nạp đường dẫn skill testcase-documenter/assets cho _tc_chuan)
import _tc_dm_kho_chung as CH  # noqa: E402
from _tc_dm_kho_chung import K  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

TEN = 'Danh sách loại hình XNK'
MENU = 'Phân hệ Mua hàng => Danh mục => Danh sách loại hình XNK'
QUYEN = 'Quản lý danh sách loại hình XNK'
DUP = 'Đã tồn tại trên hệ thống'
SAI = 'Chỉ gồm chữ không dấu, số, dấu - và _'
KHOA423 = 'Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật.'
TRUNG = 'Trạng thái đã bị thay đổi. Vui lòng load lại trang'
DUNG = 'Loại hình XNK đang được sử dụng, không thể xóa.'

C = dict(
    out=os.path.join(HERE, 'testcase - %s.xlsx' % TEN), ten=TEN, ngay='08/12/2026',
    menu=MENU, menu_item='Danh sách loại hình XNK', title='Danh sách loại hình XNK', obj='loại hình', label='loại hình XNK',
    ma='Mã loại hình', tenf='Tên loại hình',
    A=('LH-TEST-01', 'Loại hình test 01'), B=('LH-TEST-02', 'Loại hình test 02'), K=('LH-TEST-05', 'Loại hình test 05'),
    new=('LH-TEST-20', 'Loại hình test 20'), new2=('LH-TEST-21', 'Loại hình test 21'), new3=('LH-TEST-22', 'Loại hình test 22'),
    new4=('LH-TEST-23', 'Loại hình test 23'), imp=('LH-IMP-01', 'Loại hình import 01'),
    mot_phan='test 0', tu_khoa_chung='LH-TEST', ten_dau=('Nhập kinh doanh tiêu dùng test', 'nhap kinh doanh tieu dung test'),
    ten_dac_biet='Nhập khẩu, tạm nhập: tái xuất', ma_sai='Loại @22',
    man_khac='Cảng đến - Cảng đi', man_dung=('', ''),
    form_min=['Mã loại hình: LH-TEST-21', 'Tên loại hình: Loại hình test 21'],
    form_hai_tab=['Mã loại hình: LH-TEST-23', 'Tên loại hình: Loại hình test 23'],
    title_tao='Tạo loại hình XNK', title_xem='Xem loại hình XNK',
    dup=DUP, trung_ghi_chu='mã đã có trong công ty', trung_pham_vi='thuộc Công ty A',
    sort_cols=['Mã loại hình', 'Tên loại hình', 'Ngày tạo', 'Ngày cập nhật'],
    nosort_cols=['STT', 'Khai kết hợp', 'Hướng dẫn sử dụng', 'Ghi chú', 'Người tạo', 'Người cập nhật', 'Trạng thái', 'Hành động'],
    locked_cols=['STT', 'Mã loại hình', 'Hành động'], n_cols=12, cols_an=['Người cập nhật', 'Ngày cập nhật'],
    cot_tat='Ghi chú',
    K_lich_su='LH-TEST-04', K_lich_su_ten='Loại hình test 04', dk_khoa='chưa có tờ khai hải quan dùng',
    K_xoa='LH-TEST-24', K_xoa_dk='chưa có tờ khai hải quan dùng',
    export_file='danh_sach_loai_hinh_xnk.xlsx',
    export_fields=['Mã loại hình', 'Tên loại hình', 'Khai kết hợp', 'Hướng dẫn sử dụng', 'Ghi chú', 'Trạng thái',
                   'Người tạo', 'Ngày tạo', 'Người cập nhật', 'Ngày cập nhật'],
    import_title='Import loại hình XNK', import_ok='Import thành công {n} loại hình XNK', import_cot_xoa='Tên loại hình *',
    import_header_err='File không đúng mẫu: thiếu header Mã loại hình */Tên loại hình */Khai kết hợp/Hướng dẫn sử dụng/'
                      'Ghi chú/Trạng thái (sheet Data).',
)
_G = CH.gen(C)


def g(key):
    """Case chung, đổi nhãn nút "Lưu & Tiếp tục" về đúng nhãn của màn."""
    return tuple(s.replace('Lưu & Tiếp tục', 'Lưu và tiếp tục') for s in _G[key])


A, B, KC = C['A'], C['B'], C['K']

DESC = [
    ('1. Mục đích tính năng',
     'Quản lý danh sách loại hình xuất nhập khẩu (XNK) dùng khi lập tờ khai hải quan: xem, tìm kiếm, thêm mới, chỉnh sửa, '
     'xóa, khóa / mở khóa, xem lịch sử, xem chi tiết, in, xuất Excel, import Excel, tùy chỉnh cột. Đường vào: ' + MENU + '.'),
    ('2. Đối tượng được tính / hiển thị',
     '- Mọi loại hình XNK thuộc CÔNG TY người dùng đang làm việc, gồm cả trạng thái Hoạt động và Khóa.\n'
     '- Mỗi dòng: Mã loại hình, Tên loại hình, Khai kết hợp (Có / Không), Hướng dẫn sử dụng (chữ thường, tối đa 2 dòng), '
     'Ghi chú, Người tạo, Ngày tạo, Trạng thái; Người cập nhật, Ngày cập nhật mặc định ẩn.'),
    ('3. Đối tượng bị ẩn / không tính',
     '- Loại hình của công ty khác (dù trùng mã vẫn không thấy).\n'
     '- Loại hình đã bị xóa (xóa hẳn, không còn trong hệ thống).\n'
     '- Tài khoản không xác định được công ty đang làm việc: không thấy loại hình nào.'),
    ('4. Bộ lọc thời gian áp dụng cho', 'Không áp dụng: màn không có ô lọc theo ngày. Sắp xếp được theo Ngày tạo, Ngày cập nhật.'),
    ('5. Cấu trúc dữ liệu / cây phân cấp',
     'Danh mục phẳng, không phân cấp. Trường: Mã loại hình (bắt buộc, tối đa 50 ký tự, chỉ chữ không dấu, số, dấu - và _, '
     'duy nhất trên TOÀN hệ thống), Tên loại hình (bắt buộc, tối đa 255 ký tự, được trùng), Khai kết hợp (ô tích), Trạng thái '
     '(Hoạt động / Khóa), Hướng dẫn sử dụng (ô soạn thảo có định dạng), Ghi chú.'),
    ('6. Quy tắc cộng dồn / deduplicate',
     '- Mã loại hình không được trùng với bất kỳ loại hình nào đã có, kể cả của công ty khác và đang Khóa; so trùng không phân '
     'biệt chữ hoa / thường.\n- Import: trùng mã giữa các dòng trong file bị báo "Mã loại hình bị trùng với dòng n trong file".'),
    ('7. Phân quyền cấp',
     'Một quyền duy nhất "%s" cho cả xem lẫn thao tác (không chia mức phạm vi). Thiếu quyền: không có mục trên menu, mở '
     'màn bị từ chối. Dữ liệu luôn bó theo công ty đang làm việc.' % QUYEN),
    ('8. Cách tính các ô thống kê',
     'Dòng dưới bảng "Hiển thị a–b / N": a là dòng đầu trang, b là dòng cuối trang, N là tổng số loại hình khớp bộ lọc '
     '(tính cả Hoạt động và Khóa). Không có kết quả: "Không có loại hình nào." Cửa sổ Import: Tổng / Hợp lệ / Lỗi đếm theo '
     'dòng của file.'),
    ('9. Ghi chú đọc bảng',
     '- Phân trang mặc định 10 dòng; sắp xếp mặc định Ngày tạo giảm dần.\n'
     '- Nút Xóa CHỈ hiện khi loại hình Hoạt động và chưa có tờ khai hải quan nào dùng (trên dữ liệu thật A11, H11 đang được '
     'dùng nên không có nút Xóa). Khóa thì luôn được.\n'
     '- Bẫy: loại hình cũ có mã chứa ký tự đặc biệt hoặc dài hơn 50 ký tự phải đổi mã đúng chuẩn mới lưu được khi Sửa.\n'
     '- Bẫy: mã đã có ở công ty khác (người dùng không nhìn thấy) vẫn báo "%s".\n'
     '- Hướng dẫn sử dụng: cửa sổ Xem / Sửa giữ định dạng; bảng, file Excel, bản in, lịch sử hiện chữ thường.\n'
     '- Bộ lọc không được giữ khi rời màn hoặc tải lại trang.\n'
     '- Tài khoản dùng khi test: TK-A, TK-H (Công ty A, có quyền), TK-B (Công ty B, có quyền), TK-N (không có quyền).' % DUP),
]

# ------------------------------------------------------------------ I. HIỂN THỊ TRANG & TRUY CẬP
S_HIEN = [
    K('Mở màn hình từ menu', 'P0', 'TK-A có quyền "%s".' % QUYEN,
      ['Đăng nhập bằng TK-A', 'Vào menu ' + MENU], '',
      ['Mở màn có tiêu đề trang và tiêu đề bảng "Danh sách loại hình XNK"',
       'Bảng tải dữ liệu, không báo lỗi']),
    K('Các ô lọc và các nút chức năng được hiển thị', 'P0', 'Vừa vào màn từ menu, chưa đặt bộ lọc.',
      ['Quan sát khu vực Bộ lọc danh sách và hàng nút trên bảng', 'Bấm Tìm kiếm nâng cao'], '',
      ['Có ô tìm nhanh với gợi ý "Tìm theo mã, tên loại hình", các nút Cài đặt bộ lọc, Tìm kiếm nâng cao, Tìm kiếm, Làm mới',
       'Hàng nút trên bảng theo thứ tự: Tạo mới, In, Xuất Excel, Import Excel, nút biểu tượng cột (Cấu hình cột hiển thị)',
       'Bước 2: hiện 3 ô lọc Khai kết hợp, Trạng thái, Người cập nhật; nút đổi thành "Ẩn tìm kiếm nâng cao"']),
    K('Kiểm tra đủ các cột mặc định của bảng', 'P0', 'Chưa từng chỉnh cấu hình cột ở màn này.',
      ['Vào menu ' + MENU, 'Đọc tiêu đề các cột từ trái sang phải'], '',
      ['Có đúng các cột: STT, Mã loại hình, Tên loại hình, Khai kết hợp, Hướng dẫn sử dụng, Ghi chú, Người tạo, Ngày tạo, Trạng thái, Hành động',
       'Cột Người cập nhật, Ngày cập nhật KHÔNG hiển thị mặc định']),
    K('Các cột mặc định ẩn: bật lên và đọc giá trị', 'P1', '%s vừa được TK-H sửa lúc 10:15 ngày hôm nay.' % A[0],
      ['Mở Cấu hình cột hiển thị, tích Người cập nhật, Ngày cập nhật, bấm Lưu', 'Đọc 2 cột ở dòng ' + A[0]], '',
      ['Người cập nhật dạng "Họ tên - Mã phòng ban" của TK-H', 'Ngày cập nhật dạng dd/mm/yyyy hh:mm, đúng thời điểm sửa']),
    K('Dữ liệu đúng với dữ liệu đã tạo', 'P0',
      '%s được TK-A tạo: Tên "%s", tích Khai kết hợp, Hướng dẫn sử dụng có 2 đoạn in đậm, Ghi chú "Ghi chú 01".' % (A[0], A[1]),
      ['Tìm "%s"' % A[0], 'Đọc từng cột của dòng'], '',
      ['Mã loại hình, Tên loại hình đúng như đã nhập; Khai kết hợp "Có"',
       'Hướng dẫn sử dụng hiện dạng chữ thường (không in đậm), không hiện thẻ định dạng',
       'Người tạo "Họ tên - Mã phòng ban" của TK-A; Ngày tạo dd/mm/yyyy hh:mm; Trạng thái "Hoạt động"']),
    K('Cột Hướng dẫn sử dụng và Ghi chú dài hiện tối đa 2 dòng', 'P1',
      'Loại hình A11 có Hướng dẫn sử dụng dài khoảng 350 ký tự.',
      ['Tìm "A11"', 'Quan sát ô Hướng dẫn sử dụng', 'Rê chuột lên ô đó'], '',
      ['Ô chỉ hiện 2 dòng, cuối dòng 2 có dấu "…"', 'Rê chuột hiện đủ nội dung', 'Chiều cao các dòng trên bảng đều nhau']),
    g('h_trangthai'),
    K('Nút ở cột Hành động theo trạng thái và việc sử dụng', 'P0',
      '%s Hoạt động, chưa có tờ khai hải quan dùng; A11 Hoạt động, đã có tờ khai dùng; %s đang Khóa.' % (A[0], KC[0]),
      ['Quan sát cột Hành động của 3 dòng', 'Ở dòng %s bấm nút ba chấm "Hành động khác"' % A[0]], '',
      ['%s: hiện Sửa, Xóa và nút ba chấm; trong nút ba chấm có Khóa, Lịch sử' % A[0],
       'A11: hiện Sửa, Khóa, Lịch sử; KHÔNG có Xóa',
       '%s: chỉ có Mở khóa, Lịch sử; KHÔNG có Sửa, Xóa' % KC[0],
       'Nút không dùng được thì ẩn hẳn, không hiện dạng mờ']),
    g('h_rong_dm'), g('h_khong_khop'),
    g('h_so_dong_md'), g('h_doi_so_dong'), g('h_truoc_sau'), g('h_dau_cuoi'), g('h_nut_mo'), g('h_stt'),
    g('h_tong'), g('h_loc_ve_1'),
    g('h_sx_md'), g('h_sx_ma'), g('h_sx_ten'), g('h_sx_ngay'), g('h_khong_sx'), g('h_sx_giu'), g('h_sx_ve_1'),
]

# ------------------------------------------------------------------ II. TÌM KIẾM & LỌC DANH SÁCH
S_TIM = [
    g('t_chinh_xac'), g('t_mot_phan'), g('t_hoa_thuong'), g('t_dau'),
    K('Tìm với ký tự đặc biệt % và _', 'P1', 'Không có loại hình nào có mã hoặc tên chứa "%" hay "_".',
      ['Gõ "%" vào ô tìm kiếm, nhấn Enter', 'Xóa, gõ "_", nhấn Enter'], ['Lần 1: %', 'Lần 2: _'],
      ['Cả 2 lần bảng hiện "Không có dữ liệu phù hợp."', 'Ký tự được hiểu đúng là ký tự thường, KHÔNG ra toàn bộ danh sách']),
    g('t_khoang_trang'), g('t_gioi_han'), g('t_xoa'),
    K('Ô tìm kiếm chỉ lọc khi nhấn Enter hoặc bấm Tìm kiếm', 'P1', 'Đang ở màn danh sách, chưa lọc.',
      ['Gõ "A11" vào ô tìm kiếm, chờ 3 giây, không nhấn gì', 'Bấm Tìm kiếm'], 'Từ khóa: A11',
      ['Bước 1: bảng chưa thay đổi', 'Bước 2: bảng chỉ còn các loại hình có mã hoặc tên chứa "A11"']),
    K('Mặc định khi vào màn không lọc gì', 'P0', 'Có ít nhất 1 loại hình đang Khóa. Vào màn lần đầu trong phiên.',
      ['Vào menu ' + MENU + ', không đụng vào bộ lọc', 'Bấm Tìm kiếm nâng cao, đọc các ô lọc', 'Tìm loại hình đang Khóa trên bảng'], '',
      ['Ô tìm kiếm và 3 ô lọc Khai kết hợp, Trạng thái, Người cập nhật đều trống',
       'Loại hình đang Khóa VẪN hiện cùng loại hình Hoạt động']),
    K('Lọc theo Khai kết hợp', 'P0', 'Công ty A có 3 loại hình tích Khai kết hợp, 4 loại hình không tích.',
      ['Bấm Tìm kiếm nâng cao', 'Ô Khai kết hợp chọn "Có"', 'Đổi sang "Không"', 'Bấm nút × xóa lựa chọn'],
      'Khai kết hợp: Có / Không',
      ['Ô có đúng 2 giá trị Có, Không', 'Chọn Có: bảng tải lại ngay, còn 3 dòng, cột Khai kết hợp đều "Có"',
       'Chọn Không: còn 4 dòng, đều "Không"', 'Xóa lựa chọn: về đủ 7 dòng']),
    K('Lọc theo Trạng thái', 'P0', 'Công ty A có 6 loại hình Hoạt động, 1 loại hình Khóa (%s).' % KC[0],
      ['Bấm Tìm kiếm nâng cao', 'Ô Trạng thái chọn "Khóa"', 'Đổi sang "Hoạt động"'], 'Trạng thái: Khóa / Hoạt động',
      ['Ô có đúng 2 giá trị Hoạt động, Khóa', 'Chọn Khóa: chỉ còn %s' % KC[0], 'Chọn Hoạt động: còn 6 dòng, không có ' + KC[0]]),
    K('Lọc theo Người cập nhật', 'P0', 'TK-H là người sửa gần nhất của %s; các loại hình khác do người khác cập nhật.' % A[0],
      ['Bấm Tìm kiếm nâng cao', 'Ô Người cập nhật gõ tên TK-H, chọn'], 'Người cập nhật: TK-H',
      ['Ô có ô tìm, gõ tên lọc được danh sách nhân viên', 'Bảng chỉ còn các loại hình có người cập nhật gần nhất là TK-H, có ' + A[0]]),
    K('Kết hợp tìm kiếm với nhiều ô lọc rồi bấm Làm mới', 'P0', 'Có LH-TEST-01 (Khai kết hợp Có, Hoạt động) và LH-TEST-02 (Không, Hoạt động).',
      ['Gõ "LH-TEST", nhấn Enter', 'Chọn Khai kết hợp = Có, Trạng thái = Hoạt động', 'Bấm Làm mới'],
      ['Từ khóa: LH-TEST', 'Khai kết hợp: Có', 'Trạng thái: Hoạt động'],
      ['Bước 2: chỉ còn các dòng thỏa đồng thời 3 điều kiện, có LH-TEST-01, không có LH-TEST-02',
       'Bước 3: ô tìm kiếm và các ô lọc về trống, danh sách đầy đủ ở trang 1']),
    g('t_tong_loc'), g('t_trang_loc'), g('t_sx_loc'), g('t_lam_moi_tong'),
    K('Rời sang màn khác rồi quay lại thì bộ lọc trở về mặc định', 'P1', 'Đang ở màn Danh sách loại hình XNK.',
      ['Gõ "LH-TEST", nhấn Enter, chọn Trạng thái = Hoạt động', 'Vào menu Phân hệ Mua hàng => Danh mục => Cảng đến - Cảng đi',
       'Khoảng 1 phút sau quay lại bằng menu ' + MENU, 'Quan sát khối tìm kiếm và bảng'],
      ['Từ khóa: LH-TEST', 'Trạng thái: Hoạt động'],
      ['Ô tìm kiếm trống, các ô lọc trở về rỗng', 'Bảng hiện toàn bộ danh sách ở trang 1']),
    g('t_f5'), g('t_tab'),
    K('Đăng xuất, đăng nhập tài khoản khác trên cùng trình duyệt', 'P1',
      'TK-A và TK-H cùng Công ty A, đều có quyền "%s". Dùng chung một trình duyệt.' % QUYEN,
      ['Đăng nhập TK-A, vào menu ' + MENU, 'Gõ từ khóa, nhấn Enter, chọn Trạng thái = Khóa', 'Đăng xuất',
       'Đăng nhập TK-H, vào lại màn'], ['Từ khóa: LH-TEST', 'Trạng thái: Khóa'],
      ['TK-H thấy ô tìm kiếm và các ô lọc rỗng, bảng hiện toàn bộ danh sách ở trang 1',
       'Từ khóa và giá trị lọc của TK-A KHÔNG hiện sang TK-H']),
]

# ------------------------------------------------------------------ III. THÊM MỚI
S_THEM = [
    K('Mở cửa sổ Tạo mới - đúng ô, nút và giá trị mặc định', 'P0', 'Đang ở màn danh sách.',
      ['Bấm Tạo mới', 'Quan sát cửa sổ'], '',
      ['Cửa sổ tiêu đề "Tạo loại hình XNK"',
       'Có ô Mã loại hình (*) gợi ý "VD: A11", Tên loại hình (*) gợi ý "Nhập tên loại hình", ô tích Khai kết hợp (chưa tích), '
       'Trạng thái (mặc định Hoạt động), Hướng dẫn sử dụng (ô soạn thảo có thanh công cụ), Ghi chú gợi ý "Nhập ghi chú"',
       'Nút Lưu, Lưu và tiếp tục, Đóng']),
    K('Thêm mới đủ thông tin hợp lệ', 'P0', 'Chưa có loại hình mã "%s".' % C['new'][0],
      ['Bấm Tạo mới', 'Nhập đủ các ô theo Test data', 'Bấm Lưu', 'Mở cửa sổ Xem loại hình vừa tạo'],
      ['Mã loại hình: %s' % C['new'][0], 'Tên loại hình: %s' % C['new'][1], 'Khai kết hợp: tích',
       'Trạng thái: Hoạt động', 'Hướng dẫn sử dụng: 1 đoạn in đậm + 1 danh sách 2 dòng', 'Ghi chú: Ghi chú 20'],
      ['Hiện "Thêm mới thành công.", cửa sổ đóng, danh sách tải lại, dòng mới đứng đầu',
       'Cột Khai kết hợp "Có"; Hướng dẫn sử dụng hiện chữ thường',
       'Cửa sổ Xem: Hướng dẫn sử dụng giữ đúng định dạng in đậm và danh sách đã soạn']),
    K('Thêm mới chỉ nhập các ô bắt buộc', 'P0', 'Chưa có loại hình mã "%s".' % C['new2'][0],
      ['Bấm Tạo mới', 'Chỉ nhập Mã loại hình, Tên loại hình', 'Bấm Lưu'], C['form_min'],
      ['Hiện "Thêm mới thành công."', 'Khai kết hợp "Không", Trạng thái "Hoạt động"',
       'Hướng dẫn sử dụng, Ghi chú để TRỐNG, không in dấu gạch']),
    K('Tạo mới với Trạng thái Khóa', 'P1', 'Chưa có loại hình mã LH-TEST-25.',
      ['Bấm Tạo mới, nhập Mã, Tên', 'Ô Trạng thái chọn Khóa', 'Bấm Lưu'],
      ['Mã loại hình: LH-TEST-25', 'Tên loại hình: Loại hình test 25', 'Trạng thái: Khóa'],
      ['Lưu thành công, dòng mới có nhãn "Khóa" màu đỏ', 'Dòng chỉ có nút Mở khóa, Lịch sử']),
    g('a_lich_su'),
    K('Bỏ trống mọi ô bắt buộc thì bị chặn', 'P0', 'Đang mở cửa sổ Tạo loại hình XNK, các ô trống.',
      ['Bấm Lưu'], '',
      ['Hiện "Bạn chưa nhập đầy đủ thông tin."', 'Báo đỏ "Bắt buộc phải nhập" dưới CẢ 2 ô Mã loại hình, Tên loại hình cùng lúc',
       'Cửa sổ không đóng, không tạo bản ghi']),
    K('Mã loại hình sai định dạng thì báo lỗi ngay khi gõ', 'P0', 'Đang mở cửa sổ Tạo loại hình XNK.',
      ['Lần lượt gõ từng giá trị Test data vào ô Mã loại hình'],
      ['Loại01 (chữ có dấu)', 'A 11 (có khoảng trắng)', 'A@11', 'A.11'],
      ['Mỗi giá trị đều báo đỏ ngay dưới ô: "%s"' % SAI, 'Bấm Lưu không lưu được']),
    K('Mã loại hình hợp lệ gồm chữ hoa, chữ thường, số, dấu - và _', 'P1', 'Chưa có mã "lh_Test-26".',
      ['Bấm Tạo mới, nhập Mã theo Test data, nhập Tên', 'Bấm Lưu', 'Đọc cột Mã loại hình'],
      ['Mã loại hình: lh_Test-26', 'Tên loại hình: Loại hình test 26'],
      ['Không báo lỗi, lưu thành công', 'Mã hiện đúng "lh_Test-26", giữ nguyên chữ hoa / thường']),
    g('a_loi_mat'),
    K('Trùng Mã loại hình với loại hình cùng công ty bị chặn', 'P0', 'Công ty A đã có %s.' % A[0],
      ['Bấm Tạo mới, nhập Mã = %s, Tên mới' % A[0], 'Bấm Lưu'], 'Mã loại hình: ' + A[0],
      ['Báo đỏ dưới ô Mã loại hình: "%s"' % DUP, 'Cửa sổ không đóng, không tạo bản ghi']),
    K('Trùng mã không phân biệt chữ hoa / thường', 'P1', 'Đã có %s.' % A[0],
      ['Bấm Tạo mới, nhập Mã = "%s", Tên mới' % A[0].lower(), 'Bấm Lưu'], 'Mã loại hình: ' + A[0].lower(),
      ['Báo đỏ "%s" dưới ô Mã loại hình' % DUP]),
    K('Trùng mã với loại hình của công ty khác (không nhìn thấy) vẫn bị chặn', 'P0',
      'Công ty B có loại hình mã LH-CTB-01; TK-A (Công ty A) không thấy mã này trên danh sách.',
      ['Đăng nhập TK-A, tìm "LH-CTB-01"', 'Bấm Tạo mới, nhập Mã = LH-CTB-01, Tên mới, bấm Lưu'], 'Mã loại hình: LH-CTB-01',
      ['Bước 1: "Không có dữ liệu phù hợp."', 'Bước 2: báo đỏ "%s" dưới ô Mã loại hình' % DUP,
       'Lưu ý: mã loại hình là duy nhất trên toàn hệ thống, không riêng từng công ty']),
    K('Trùng mã với loại hình đang Khóa vẫn bị chặn', 'P1', '%s đang Khóa.' % KC[0],
      ['Bấm Tạo mới, nhập Mã = %s, Tên mới, bấm Lưu' % KC[0]], 'Mã loại hình: ' + KC[0],
      ['Báo đỏ "%s"' % DUP]),
    K('Tên loại hình được phép trùng', 'P1', 'Đã có %s tên "%s".' % (A[0], A[1]),
      ['Bấm Tạo mới, nhập Mã LH-TEST-27, Tên = "%s"' % A[1], 'Bấm Lưu'], ['Mã loại hình: LH-TEST-27', 'Tên loại hình: ' + A[1]],
      ['Lưu thành công, danh sách có 2 loại hình cùng tên khác mã']),
    g('a_ma_khoang_trang'), g('a_chi_khoang_trang'), g('a_dung_max'),
    K('Vượt độ dài tối đa: Mã 50, Tên 255 ký tự', 'P0', 'Đang mở cửa sổ Tạo loại hình XNK.',
      ['Gõ Mã loại hình 51 ký tự (chỉ chữ không dấu, số)', 'Gõ Tên loại hình 256 ký tự'],
      ['Mã loại hình: chuỗi 51 ký tự', 'Tên loại hình: chuỗi 256 ký tự'],
      ['Báo đỏ ngay dưới ô Mã: "Vui lòng nhập tối đa 50 ký tự."', 'Báo đỏ ngay dưới ô Tên: "Vui lòng nhập tối đa 255 ký tự."',
       'Ô KHÔNG tự cắt bớt; Lưu không thành công']),
    K('Hướng dẫn sử dụng chỉ có dòng trống thì coi như trống', 'P2', 'Đang mở cửa sổ Tạo loại hình XNK.',
      ['Nhập Mã LH-TEST-28, Tên hợp lệ', 'Ở ô Hướng dẫn sử dụng nhấn Enter 3 lần, gõ vài khoảng trắng', 'Bấm Lưu', 'Mở cửa sổ Xem'],
      'Mã loại hình: LH-TEST-28',
      ['Lưu thành công', 'Cột Hướng dẫn sử dụng trống; cửa sổ Xem ô Hướng dẫn sử dụng trống']),
    K('Lưu và tiếp tục với dữ liệu hợp lệ giữ cửa sổ mở', 'P0', 'Chưa có LH-TEST-29.',
      ['Bấm Tạo mới, nhập Mã LH-TEST-29, Tên, tích Khai kết hợp', 'Bấm "Lưu và tiếp tục"'],
      ['Mã loại hình: LH-TEST-29', 'Tên loại hình: Loại hình test 29'],
      ['Hiện "Thêm mới thành công.", danh sách phía sau có LH-TEST-29',
       'Cửa sổ vẫn mở, mọi ô về trống, Khai kết hợp bỏ tích, Trạng thái về Hoạt động']),
    g('a_ltt_thieu'), g('a_ltt_sai'), g('a_ltt_trung'), g('a_ltt_dong'),
    K('Bấm Đóng khi chưa nhập thông tin nào', 'P1', 'Vừa mở cửa sổ Tạo loại hình XNK.',
      ['Bấm Đóng'], '', ['Cửa sổ đóng ngay, KHÔNG hiện hộp "Thông tin chưa lưu"']),
    g('a_dong'), g('a_x'), g('a_xoa_het'), g('a_de_lau'),
    K('Bấm Lưu liên tục nhiều lần không sinh bản ghi trùng', 'P1', 'Chưa có LH-TEST-30.',
      ['Bấm Tạo mới, nhập Mã LH-TEST-30, Tên', 'Bấm nhanh nút Lưu 3 lần liên tiếp'], 'Mã loại hình: LH-TEST-30',
      ['Nút bị khóa trong lúc đang lưu', 'Chỉ 1 thông báo "Thêm mới thành công."; danh sách có đúng 1 dòng LH-TEST-30']),
    g('a_hai_tab'),
]

# ------------------------------------------------------------------ IV. CHỈNH SỬA
S_SUA = [
    K('Mở cửa sổ Sửa - dữ liệu điền sẵn, ô và nút', 'P0', '%s Hoạt động, có đủ dữ liệu mọi ô.' % A[0],
      ['Bấm nút Sửa ở dòng ' + A[0]], '',
      ['Cửa sổ tiêu đề "Sửa loại hình XNK"', 'Mọi ô điền đúng dữ liệu hiện tại, Hướng dẫn sử dụng giữ định dạng',
       'Chỉ có nút Lưu và Đóng, KHÔNG có Lưu và tiếp tục']),
    K('Sửa nhiều trường và lưu thành công', 'P0', '%s Hoạt động, Khai kết hợp Không.' % B[0],
      ['Mở Sửa %s' % B[0], 'Đổi Tên, tích Khai kết hợp, sửa Hướng dẫn sử dụng, Ghi chú', 'Bấm Lưu'],
      ['Tên loại hình: %s sửa' % B[1], 'Khai kết hợp: tích', 'Hướng dẫn sử dụng: Dùng cho hàng tạm nhập', 'Ghi chú: Đã sửa'],
      ['Hiện "Cập nhật thành công.", cửa sổ đóng, danh sách tải lại',
       'Dòng %s hiện đúng giá trị mới; Người cập nhật, Ngày cập nhật đổi theo người và thời điểm sửa' % B[0]]),
    K('Sửa một trường và lưu thành công', 'P0', '%s đang có Ghi chú trống.' % B[0],
      ['Mở Sửa %s, chỉ nhập Ghi chú' % B[0], 'Bấm Lưu'], 'Ghi chú: Sửa một trường',
      ['"Cập nhật thành công."', 'Cột Ghi chú hiện "Sửa một trường", các cột khác giữ nguyên']),
    K('Giữ nguyên mã của chính mình khi sửa', 'P0', '%s Hoạt động.' % A[0],
      ['Mở Sửa %s, giữ nguyên Mã, đổi Ghi chú' % A[0], 'Bấm Lưu'], 'Mã loại hình: ' + A[0],
      ['Không báo trùng, "Cập nhật thành công."']),
    K('Loại hình cũ có mã sai chuẩn phải đổi mã mới lưu được', 'P0',
      'Có loại hình cũ mã "XK.01" (có dấu chấm, tạo trước khi áp chuẩn mã).',
      ['Mở Sửa loại hình XK.01', 'Chỉ sửa Ghi chú, bấm Lưu', 'Đổi Mã thành "XK-01", bấm Lưu'], 'Mã loại hình: XK.01 -> XK-01',
      ['Bước 1: ô Mã báo đỏ ngay "%s"' % SAI, 'Bước 2: không lưu được',
       'Bước 3: "Cập nhật thành công.", mã mới XK-01']),
    g('e_trong'), g('e_sai'), g('e_vuot'), g('e_trung'),
    K('Sửa mã trùng với loại hình của công ty khác bị chặn', 'P1', 'Công ty B có LH-CTB-01.',
      ['TK-A mở Sửa %s, đổi Mã thành LH-CTB-01' % B[0], 'Bấm Lưu'], 'Mã loại hình: LH-CTB-01',
      ['Báo đỏ "%s" dưới ô Mã loại hình, cửa sổ không đóng' % DUP]),
    g('e_loi_mat'), g('e_ls'), g('e_khong_doi'), g('e_tra_lai'),
    K('Bấm Đóng khi đã thay đổi - chọn Ở lại / Thoát', 'P1', 'Đang mở Sửa %s.' % B[0],
      ['Đổi Tên loại hình', 'Bấm Đóng', 'Bấm Ở lại', 'Bấm Đóng, bấm Thoát'], 'Tên loại hình: Tên thử',
      ['Bước 2: hiện hộp "Thông tin chưa lưu" "Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?"',
       'Bước 3: về cửa sổ Sửa, dữ liệu đang sửa còn nguyên', 'Bước 4: cửa sổ đóng, dữ liệu không đổi']),
    g('e_khong_ls'),
    K('Đổi Trạng thái sang Khóa ngay trong cửa sổ Sửa', 'P1', '%s Hoạt động.' % C['K_lich_su'],
      ['Mở Sửa %s, chọn Trạng thái = Khóa' % C['K_lich_su'], 'Bấm Lưu'], 'Trạng thái: Khóa',
      ['"Cập nhật thành công."', 'Dòng hiện nhãn "Khóa", chỉ còn Mở khóa, Lịch sử']),
    K('Loại hình đã Khóa không sửa được', 'P0', '%s đang Khóa.' % KC[0],
      ['Quan sát cột Hành động dòng %s' % KC[0], 'Bấm mã %s để mở cửa sổ Xem' % KC[0]], '',
      ['Không có nút Sửa', 'Cửa sổ Xem chỉ đọc, không có nút Lưu']),
    K('Lưu khi loại hình vừa bị người khác khóa', 'P1', 'TK-A đang mở Sửa %s. TK-H khóa %s.' % (B[0], B[0]),
      ['TK-A đổi Ghi chú, bấm Lưu'], '',
      ['Hiện thông báo "%s"' % KHOA423, 'Không lưu thay đổi']),
    K('Mở Sửa loại hình đã bị người khác xóa', 'P1', 'TK-A đang xem danh sách có LH-TEST-31. TK-H vừa xóa LH-TEST-31.',
      ['TK-A (chưa tải lại) bấm Sửa ở dòng LH-TEST-31'], '',
      ['Hiện "%s", cửa sổ đóng, không treo trang' % TRUNG]),
    K('Hai người cùng sửa một loại hình', 'P1', 'TK-A và TK-H cùng mở Sửa %s.' % B[0],
      ['TK-A đổi Ghi chú thành "Sửa của A", Lưu', 'TK-H (cửa sổ mở từ trước) đổi Ghi chú thành "Sửa của H", Lưu',
       'Tải lại, mở Lịch sử %s' % B[0]], '',
      ['Cả 2 lần đều "Cập nhật thành công."', 'Giữ giá trị của người lưu SAU: Ghi chú "Sửa của H"',
       'Lịch sử có 2 mốc Thay đổi thông tin của TK-A và TK-H']),
]

# ------------------------------------------------------------------ V. XÓA
S_XOA = [
    K('Xóa loại hình chưa được sử dụng', 'P0', 'LH-TEST-24 Hoạt động, chưa có tờ khai hải quan dùng.',
      ['Bấm Xóa ở dòng LH-TEST-24', 'Đọc hộp xác nhận', 'Bấm Xóa'], '',
      ['Hộp tiêu đề "Xóa loại hình XNK", nội dung "Bạn có chắc muốn xóa loại hình XNK "LH-TEST-24 - <Tên>"?", 2 nút Xóa, Hủy',
       'Hiện "Xóa thành công.", danh sách tải lại, không còn LH-TEST-24, tổng giảm 1']),
    K('Bấm Hủy thì không xóa', 'P1', 'LH-TEST-24 Hoạt động, chưa dùng.',
      ['Bấm Xóa ở dòng LH-TEST-24', 'Bấm Hủy'], '', ['Hộp đóng, loại hình vẫn còn, không có thông báo']),
    K('Loại hình đã có tờ khai hải quan dùng thì không có nút Xóa', 'P0', 'A11 và H11 đang được tờ khai hải quan sử dụng.',
      ['Quan sát cột Hành động dòng A11, H11'], '',
      ['Không có nút Xóa; vẫn có Sửa, Khóa, Lịch sử', 'Muốn ngừng dùng thì Khóa']),
    K('Loại hình đang Khóa không có nút Xóa', 'P0', '%s đang Khóa, chưa dùng.' % KC[0],
      ['Quan sát cột Hành động dòng ' + KC[0]], '', ['Không có nút Xóa; chỉ có Mở khóa, Lịch sử']),
    K('Xóa loại hình vừa bị người khác khóa', 'P1', 'TK-A đang xem danh sách có LH-TEST-24 (Hoạt động). TK-H khóa LH-TEST-24.',
      ['TK-A (chưa tải lại) bấm Xóa LH-TEST-24, xác nhận Xóa'], '',
      ['Hiện "%s"' % KHOA423, 'Loại hình không bị xóa']),
    K('Xóa loại hình vừa được tờ khai hải quan sử dụng', 'P2', 'LH-TEST-24 đang hiện nút Xóa; trong lúc đó có tờ khai hải quan chọn LH-TEST-24.',
      ['Bấm Xóa LH-TEST-24, xác nhận Xóa'], '', ['Hiện "%s"' % DUNG, 'Loại hình không bị xóa']),
    K('Xóa loại hình đã bị người khác xóa', 'P2', 'TK-A và TK-H cùng mở danh sách có LH-TEST-24.',
      ['TK-H xóa LH-TEST-24', 'TK-A (chưa tải lại) bấm Xóa LH-TEST-24, xác nhận'], '',
      ['TK-A nhận "%s"' % TRUNG, 'Không treo trang']),
    K('Mã đã xóa được dùng lại khi tạo mới', 'P1', 'Vừa xóa LH-TEST-24.',
      ['Bấm Tạo mới, nhập Mã LH-TEST-24, Tên mới, Lưu'], 'Mã loại hình: LH-TEST-24',
      ['"Thêm mới thành công." — loại hình xóa là xóa hẳn nên mã dùng lại được']),
]

# ------------------------------------------------------------------ VI. KHÓA / MỞ KHÓA
S_KHOA = [
    K('Khóa loại hình chưa được sử dụng', 'P0', '%s Hoạt động, chưa dùng.' % A[0],
      ['Bấm nút ba chấm dòng %s, chọn Khóa' % A[0], 'Đọc hộp xác nhận', 'Bấm Khóa'], '',
      ['Hộp "Khóa loại hình XNK", nội dung "Bạn có chắc muốn khóa loại hình XNK "%s - %s"?"' % (A[0], A[1]),
       '"Khóa thành công.", dòng hiện nhãn "Khóa" màu đỏ, chỉ còn Mở khóa, Lịch sử']),
    K('Khóa loại hình đang được tờ khai hải quan sử dụng', 'P0', 'A11 Hoạt động, đã có tờ khai dùng.',
      ['Bấm Khóa ở dòng A11 (hiện thẳng trên dòng)', 'Bấm Khóa trong hộp'], '',
      ['"Khóa thành công." — khóa được cả khi đã có tờ khai dùng', 'Mở khóa lại sau khi test']),
    K('Bấm Hủy ở hộp xác nhận khóa', 'P1', '%s Hoạt động.' % B[0],
      ['Chọn Khóa ở dòng %s' % B[0], 'Bấm Hủy'], '', ['Hộp đóng, vẫn Hoạt động, lịch sử không thêm mốc']),
    K('Mở khóa loại hình', 'P0', '%s đang Khóa.' % KC[0],
      ['Bấm Mở khóa ở dòng %s' % KC[0], 'Đọc hộp xác nhận', 'Bấm Mở khóa'], '',
      ['Hộp "Mở khóa loại hình XNK", nội dung "Bạn có chắc muốn mở khóa loại hình XNK "%s - %s"?"' % KC,
       '"Mở khóa thành công.", nhãn "Hoạt động", nút Sửa hiện lại']),
    g('k_huy_mo'),
    K('Khóa loại hình đã bị người khác khóa', 'P1', '%s Hoạt động. TK-A, TK-H cùng mở danh sách.' % B[0],
      ['TK-H khóa %s' % B[0], 'TK-A (chưa tải lại) chọn Khóa %s, xác nhận' % B[0]], '',
      ['TK-A nhận "%s"' % TRUNG, 'Lịch sử chỉ có 1 mốc Khóa (của TK-H)']),
    g('k_mo_dong_thoi'), g('k_bi_xoa'),
]

# ------------------------------------------------------------------ VII. LỊCH SỬ THAY ĐỔI
S_LS = [
    g('l_mo'), g('l_bo_loc'), g('l_loai'), g('l_nguoi'), g('l_tg'), g('l_ket_hop'), g('l_khong_kq'),
    g('l_lam_moi'), g('l_dong_loc'), g('l_thu_tu'),
    K('Lịch sử ngay sau khi Tạo mới', 'P0', 'TK-A vừa tạo %s.' % C['new'][0],
      ['Mở Lịch sử %s' % C['new'][0]], '',
      ['Tiêu đề "Lịch sử thay đổi: %s - %s"' % C['new'], 'Có đúng 1 mốc "Tạo mới", người thực hiện TK-A']),
    K('Mỗi mốc nêu đủ thông tin khi sửa một trường', 'P0', 'Vừa đổi Ghi chú của %s từ trống thành "Sửa một trường".' % B[0],
      ['Mở Lịch sử %s, đọc mốc trên cùng' % B[0]], '',
      ['Mốc "Thay đổi thông tin" nêu Ghi chú: (trống) -> "Sửa một trường"', 'Có người thực hiện và thời điểm',
       'Trường không đổi KHÔNG xuất hiện']),
    K('Lịch sử khi sửa Khai kết hợp và Hướng dẫn sử dụng', 'P0',
      'Vừa sửa %s: tích Khai kết hợp, đổi Hướng dẫn sử dụng (có in đậm) thành "Dùng cho hàng tạm nhập".' % B[0],
      ['Mở Lịch sử %s' % B[0]], '',
      ['Khai kết hợp: "Không" -> "Có"', 'Hướng dẫn sử dụng ghi dạng chữ thường, không hiện thẻ định dạng',
       'Mỗi trường đổi ghi giá trị cũ -> mới']),
    g('l_khoa'), g('l_import'), g('l_trang_thai_va_ten'),
    K('Loại hình cũ chưa có lịch sử', 'P2', 'A11 tạo từ năm 2023, chưa từng được sửa trên màn này.',
      ['Mở Lịch sử A11'], '', ['Hiện "Chưa có lịch sử thao tác nào."']),
    K('Lịch sử của loại hình đang Khóa', 'P1', '%s đang Khóa.' % KC[0],
      ['Bấm Lịch sử dòng %s' % KC[0]], '', ['Mở được, có mốc Khóa gần nhất ở trên cùng']),
    K('Lịch sử xem từ cửa sổ Xem loại hình XNK', 'P1', '%s có 3 mốc lịch sử.' % B[0],
      ['Bấm mã %s' % B[0], 'Bấm Xem lịch sử'], '',
      ['Khối Lịch sử mở ngay trong cửa sổ, hiện số mốc 3', 'Có nút Làm mới, Thu gọn, Bộ lọc; nội dung giống cửa sổ Lịch sử']),
    g('l_dong'),
]

# ------------------------------------------------------------------ VIII. XEM CHI TIẾT LOẠI HÌNH XNK
S_XEM = [
    K('Mở cửa sổ Xem bằng cách bấm Mã loại hình', 'P0', 'Có ' + A[0] + '.',
      ['Bấm mã %s trên bảng' % A[0]], '',
      ['Mở cửa sổ "Xem loại hình XNK"', 'Hướng dẫn sử dụng hiển thị đúng định dạng, không có thanh công cụ, nền xám',
       'Có khối Lịch sử với nút Xem lịch sử']),
    g('v_khop'),
    K('Các ô trong cửa sổ Xem không sửa được và không có nút Lưu', 'P0', 'Đang mở Xem %s.' % A[0],
      ['Bấm vào từng ô, thử gõ, thử tích Khai kết hợp', 'Quan sát vùng nút cuối cửa sổ'], '',
      ['Mọi ô khóa, không gõ / tích được; nhãn không có dấu (*)', 'Chỉ có nút Đóng; KHÔNG có Lưu, Lưu và tiếp tục']),
    g('v_khoa'), g('v_dong'),
]

# ------------------------------------------------------------------ IX. TÙY CHỈNH CỘT
S_COT = [g('c_mo'), g('c_hien'), g('c_an'), g('c_bat_buoc'), g('c_keo'), g('c_co_dinh'), g('c_dong'), g('c_nho'),
         g('c_tk'), g('c_du_lieu')]

# ------------------------------------------------------------------ X. XUẤT DANH SÁCH EXCEL VÀ IN DANH SÁCH
S_XUAT = [
    K('Mở cửa sổ chọn trường xuất file', 'P0', 'Cấu hình cột mặc định.',
      ['Bấm Xuất Excel'], '',
      ['Cửa sổ "Chọn trường xuất file" có 10 trường: ' + ', '.join(C['export_fields']),
       'Tích sẵn theo cột đang hiện trên bảng; có Chọn tất cả, Bỏ chọn hết, dòng "Đang chọn x/10 trường", Xuất file, Đóng']),
    g('x_md'),
    K('Xuất theo đúng bộ lọc và thứ tự sắp xếp, lấy tất cả các trang', 'P0', 'Có 12 loại hình Hoạt động, Khai kết hợp Không.',
      ['Lọc Trạng thái = Hoạt động, Khai kết hợp = Không, số dòng / trang 5', 'Sắp xếp Mã loại hình tăng dần',
       'Bấm Xuất Excel, Xuất file, mở file'], '',
      ['File có đủ 12 dòng (không chỉ 5 dòng của trang đang xem)', 'Thứ tự dòng theo Mã tăng dần như trên bảng']),
    g('x_mot_so'),
    K('Không chọn trường nào thì không xuất được; chọn tất cả và đổi thứ tự', 'P1', 'Đang mở cửa sổ Chọn trường xuất file.',
      ['Bấm Bỏ chọn hết', 'Bấm Chọn tất cả, kéo Ghi chú lên đầu, Xuất file'], '',
      ['Bước 1: nút Xuất file không bấm được', 'Bước 2: file đủ 10 cột, Ghi chú là cột đầu']),
    g('x_tim'), g('x_rong'), g('x_ten_cot'),
    K('Định dạng dữ liệu trong file', 'P1', 'Có loại hình tên "%s", Hướng dẫn sử dụng có in đậm và danh sách.' % C['ten_dac_biet'],
      ['Xuất Excel đủ mọi trường, mở file'], '',
      ['Tên đúng "%s", không lỗi font' % C['ten_dac_biet'], 'Hướng dẫn sử dụng là chữ thường, không có thẻ định dạng',
       'Khai kết hợp "Có" / "Không"; Trạng thái "Hoạt động" / "Khóa"; ngày dd/mm/yyyy hh:mm', 'Ô không có dữ liệu để TRỐNG']),
    K('Xem trước bản in danh sách', 'P0', 'Có N loại hình trong công ty, không lọc.',
      ['Bấm In', 'Quan sát cửa sổ xem trước'], '',
      ['Cửa sổ "Xem trước: DANH SÁCH LOẠI HÌNH XNK" có nút In',
       'Bản in có phần đầu công ty, tiêu đề "DANH SÁCH LOẠI HÌNH XNK", 9 cột: STT, Mã loại hình, Tên loại hình, Khai kết hợp, '
       'Hướng dẫn sử dụng, Ghi chú, Người tạo, Ngày tạo, Trạng thái', 'Đủ N dòng; cuối có "Người lập (Ký, họ tên)"']),
    K('In theo bộ lọc và thứ tự sắp xếp đang áp dụng', 'P0', 'Lọc Trạng thái = Khóa còn 2 dòng; sắp xếp Tên giảm dần.',
      ['Bấm In'], '', ['Bản in chỉ có 2 dòng đang Khóa, đúng thứ tự Tên giảm dần']),
    K('Bản in không phụ thuộc Tùy chỉnh cột', 'P1', 'Đã ẩn cột Ghi chú ở Tùy chỉnh cột.',
      ['Bấm In'], '', ['Bản in vẫn đủ 9 cột, có cột Ghi chú']),
    K('Bấm In trong cửa sổ xem trước và đóng cửa sổ', 'P1', 'Đang mở cửa sổ xem trước.',
      ['Bấm In', 'Hủy hộp thoại in của trình duyệt', 'Bấm nút x'], '',
      ['Bước 1: mở hộp thoại in của trình duyệt', 'Bước 3: cửa sổ xem trước đóng, danh sách giữ nguyên bộ lọc']),
    K('Hướng dẫn sử dụng dài trên bản in', 'P2', 'A11 có Hướng dẫn sử dụng khoảng 350 ký tự.',
      ['Bấm In'], '', ['Cột Hướng dẫn sử dụng xuống dòng đủ nội dung, không cắt chữ',
                       'Tiêu đề các cột ngắn không bị gãy giữa chữ']),
]

# ------------------------------------------------------------------ XI. IMPORT TỪ FILE EXCEL
S_IMP = [
    K('Mở cửa sổ Import và tải file mẫu', 'P0', 'Đang ở màn danh sách.',
      ['Bấm Import Excel', 'Bấm Tải file mẫu, mở file'], '',
      ['Cửa sổ "Import loại hình XNK" có Chọn file Excel, Tải file mẫu, Load lên bảng, Validate, Import (3 nút sau mờ), "Tổng: 0"',
       'File Mau_import_loai_hinh_xnk.xlsx: cột STT, Mã loại hình *, Tên loại hình *, Khai kết hợp, Hướng dẫn sử dụng, Ghi chú, Trạng thái',
       'Dòng 2 hướng dẫn (vd "(Bắt buộc, tối đa 50 ký tự: chữ không dấu, số, - và _)", "(Bỏ trống = Không)", "(Bỏ trống = Hoạt động)"), 2 dòng ví dụ']),
    K('Tải lên file đúng mẫu, Load lên bảng xem trước', 'P0', 'File mẫu điền 5 dòng.',
      ['Chọn file Excel', 'Bấm Load lên bảng'], 'File: 5 dòng',
      ['Bảng xem trước hiện 5 dòng đúng cột, "Tổng: 5"', 'Nút Validate bấm được, Import còn mờ']),
    g('i_sai_dinh_dang'), g('i_thieu_cot'), g('i_sai_ten_cot'), g('i_rong'), g('i_dong_trong'),
    K('File vượt quá 500 dòng', 'P1', 'File có 501 dòng dữ liệu.',
      ['Chọn file, bấm Load lên bảng'], 'File: 501 dòng',
      ['Báo "File có 501 dòng dữ liệu, vượt quá giới hạn 500 dòng mỗi lần import. Vui lòng tách file và import nhiều lần."']),
    K('Kiểm tra dữ liệu - báo lỗi từng dòng', 'P0', 'Đã có A11. File 5 dòng theo Test data.',
      ['Load lên bảng', 'Bấm Validate'],
      ['Dòng 1, 2: hợp lệ', 'Dòng 3: Mã A11', 'Dòng 4: Mã "Loại @04", Tên trống, Khai kết hợp "Chưa rõ", Trạng thái "Tạm dừng"',
       'Dòng 5: trùng mã dòng 1'],
      ['"Validate xong: 2 hợp lệ, 3 không hợp lệ"; Tổng 5, Hợp lệ 2, Lỗi 3',
       'Dòng 3: "Mã loại hình đã tồn tại trong hệ thống"',
       'Dòng 4: "Mã loại hình chỉ gồm chữ không dấu, số, dấu - và _", "Tên loại hình không được để trống", '
       '"Khai kết hợp chỉ nhận "Có" hoặc "Không"", "Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa""',
       'Dòng 5: "Mã loại hình bị trùng với dòng 2 trong file"', 'Dòng lỗi tô đỏ, dòng hợp lệ bị khóa']),
    K('Kiểm tra dữ liệu - vượt độ dài', 'P1', 'File 2 dòng: Mã 51 ký tự; Tên 256 ký tự.',
      ['Load lên bảng, Validate'], '',
      ['Dòng 1: "Mã loại hình tối đa 50 ký tự"', 'Dòng 2: "Tên loại hình tối đa 255 ký tự"']),
    K('Kiểm tra dữ liệu - mã trùng khác hoa thường và khoảng trắng', 'P2', 'Đã có %s.' % A[0],
      ['Load lên bảng, Validate'], ['Dòng 1: Mã "%s"' % A[0].lower(), 'Dòng 2: Tên "   %s   ", mã mới' % C['imp'][1]],
      ['Dòng 1: "Mã loại hình đã tồn tại trong hệ thống"', 'Dòng 2 hợp lệ, khoảng trắng 2 đầu tự bỏ']),
    K('Sửa dòng lỗi trên bảng rồi Validate lại; Xoá trạng thái validate', 'P1', 'Đã Validate, có dòng lỗi.',
      ['Sửa Mã dòng lỗi thành mã hợp lệ, Validate', 'Bấm Xoá trạng thái validate'], '',
      ['Dòng đã sửa thành hợp lệ, số Lỗi giảm', 'Mọi dòng mở khóa để sửa, phải Validate lại']),
    g('i_tron'), g('i_khong_hop_le'),
    K('Bỏ dòng lỗi rồi Import thành công', 'P0', 'Đã Validate: 2 hợp lệ, 3 lỗi.',
      ['Bấm Bỏ dòng lỗi', 'Bấm Import'], '',
      ['Còn 2 dòng, nút Import bấm được', '"Import thành công 2 loại hình XNK", cửa sổ đóng, danh sách có 2 loại hình mới']),
    g('i_tat_ca_hop_le'),
    K('Giá trị mặc định và dữ liệu sau Import', 'P0', 'File 1 dòng: Khai kết hợp, Trạng thái để trống; Hướng dẫn sử dụng 2 dòng trong ô.',
      ['Import thành công', 'Mở Xem loại hình vừa import'], '',
      ['Khai kết hợp "Không", Trạng thái "Hoạt động"', 'Hướng dẫn sử dụng thành 2 đoạn', 'Thuộc công ty người import']),
    K('Import dòng có Trạng thái Khóa', 'P1', 'File 1 dòng Trạng thái "Khóa".',
      ['Validate, Import'], '', ['Loại hình mới ở trạng thái Khóa, chỉ có Mở khóa, Lịch sử']),
    K('Đóng / Làm mới cửa sổ Import không ghi dữ liệu', 'P1', 'Đã Load và Validate 3 dòng hợp lệ.',
      ['Bấm Làm mới', 'Load lại, bấm Đóng'], '',
      ['Làm mới: xóa file và bảng', 'Đóng: cửa sổ đóng; không có loại hình nào được tạo']),
    K('Import lại đúng file vừa import', 'P1', 'Vừa import thành công file 3 dòng.',
      ['Chọn lại file đó, Load, Validate'], '',
      ['Cả 3 dòng "Mã loại hình đã tồn tại trong hệ thống"', 'Nút Import mờ']),
    K('Mã bị người khác tạo sau lúc Validate thì dòng đó bị bỏ qua', 'P1',
      'TK-A Validate file 2 dòng hợp lệ (LH-IMP-01, LH-IMP-02). Trước khi TK-A bấm Import, TK-H tạo tay LH-IMP-02.',
      ['TK-A bấm Import'], '',
      ['"Import xong: 1 thành công, 1 dòng lỗi bị bỏ qua", bảng lỗi nêu dòng LH-IMP-02', 'Chỉ LH-IMP-01 được tạo']),
    K('Hai người cùng import một file', 'P2', 'TK-A, TK-H cùng Validate xong file 2 dòng hợp lệ.',
      ['TK-A bấm Import', 'TK-H bấm Import ngay sau'], '',
      ['TK-A: "Import thành công 2 loại hình XNK"', 'TK-H: "Không import được dòng nào: 2 dòng lỗi"',
       'Mỗi mã chỉ có 1 loại hình']),
]

# ------------------------------------------------------------------ XII. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC
S_RB = [
    K('Vòng đời một loại hình từ lúc tạo tới lúc xóa', 'P0', 'Chưa có LH-TEST-40.',
      ['Tạo LH-TEST-40', 'Sửa Ghi chú', 'Khóa', 'Mở khóa', 'Xóa', 'Tạo lại LH-TEST-40'], 'Mã loại hình: LH-TEST-40',
      ['Mỗi bước báo thành công đúng câu', 'Lịch sử trước khi xóa có đủ mốc Tạo mới, Thay đổi thông tin, Khóa, Mở khóa',
       'Bước 6 tạo lại được (mã đã xóa dùng lại được), lịch sử của bản mới chỉ có Tạo mới']),
    K('Tờ khai hải quan dùng loại hình thì loại hình mất nút Xóa', 'P0', 'LH-TEST-41 Hoạt động, đang có nút Xóa.',
      ['Lập 1 tờ khai hải quan chọn loại hình LH-TEST-41', 'Tải lại màn Danh sách loại hình XNK'], '',
      ['Dòng LH-TEST-41 không còn nút Xóa, vẫn Khóa được']),
    K('Loại hình của công ty này không hiện ở công ty khác', 'P0', 'TK-A thuộc Công ty A, TK-B thuộc Công ty B, đều có quyền.',
      ['TK-A tạo LH-TEST-42', 'TK-B vào menu ' + MENU + ', tìm "LH-TEST-42"'], '',
      ['TK-B: "Không có dữ liệu phù hợp."', 'TK-B tạo mã LH-TEST-42 bị báo "%s"' % DUP]),
]

# ------------------------------------------------------------------ XIII. PHÂN QUYỀN
S_QUYEN = [
    K('Có quyền "%s": dùng được mọi chức năng' % QUYEN, 'P0', 'TK-A chỉ có quyền "%s" (gán qua vai trò).' % QUYEN,
      ['Đăng nhập TK-A, vào menu ' + MENU, 'Thử lần lượt các nút trên màn'], '',
      ['Có mục menu; thấy đủ Tạo mới, In, Xuất Excel, Import Excel, Cấu hình cột, Sửa, Xóa, Khóa / Mở khóa, Lịch sử',
       'Mọi thao tác thực hiện được; không có quyền "chỉ xem" riêng']),
    K('Không có quyền nào: không thấy menu', 'P0', 'TK-N không có quyền "%s".' % QUYEN,
      ['Đăng nhập TK-N', 'Mở phân hệ Mua hàng => Danh mục'], '',
      ['Không có mục "Danh sách loại hình XNK"']),
    K('Không có quyền: mở thẳng màn bị từ chối', 'P0', 'TK-N không có quyền; TK-A gửi đường dẫn màn cho TK-N.',
      ['TK-N dán đường dẫn màn vào thanh địa chỉ'], '',
      ['Bị chặn, báo không có quyền; bảng không có dữ liệu, không lộ nút thao tác']),
    K('Phạm vi dữ liệu theo công ty đang làm việc', 'P0', 'Công ty A có 7 loại hình, Công ty B có 3 loại hình.',
      ['TK-A vào màn, đọc tổng', 'TK-B vào màn, đọc tổng'], '',
      ['TK-A: "/ 7", chỉ loại hình Công ty A', 'TK-B: "/ 3", chỉ loại hình Công ty B']),
    K('Đổi công ty đang làm việc thì danh sách đổi theo', 'P0', 'TK-A có vai trò ở cả Công ty A và Công ty B, đều có quyền.',
      ['TK-A đang ở Công ty A, vào màn', 'Đổi công ty đang làm việc sang Công ty B', 'Vào lại màn, tạo LH-TEST-43'], '',
      ['Bước 1 chỉ thấy loại hình Công ty A', 'Bước 3 chỉ thấy loại hình Công ty B; LH-TEST-43 thuộc Công ty B']),
    K('Có quyền ở công ty này nhưng không có ở công ty kia', 'P1', 'TK-A có quyền ở Công ty A, không có ở Công ty B.',
      ['Đổi công ty đang làm việc sang Công ty B', 'Mở phân hệ Mua hàng => Danh mục'], '',
      ['Không có mục "Danh sách loại hình XNK"; mở thẳng màn bị từ chối']),
    K('Bị gỡ quyền khi đang mở màn', 'P1', 'TK-A đang mở Sửa %s. Quản trị gỡ quyền "%s" của TK-A.' % (B[0], QUYEN),
      ['TK-A đổi Ghi chú, bấm Lưu', 'TK-A tải lại trang', 'Đăng xuất, đăng nhập lại'], '',
      ['Bước 1: bị từ chối, Ghi chú không đổi', 'Bước 2: màn bị chặn, bảng không có dữ liệu',
       'Bước 3: mục "Danh sách loại hình XNK" không còn trên menu', 'Gán lại quyền sau khi test']),
]

GROUPS = [
    ('HIỂN THỊ TRANG & TRUY CẬP', S_HIEN),
    ('TÌM KIẾM & LỌC DANH SÁCH', S_TIM),
    ('THÊM MỚI', S_THEM),
    ('CHỈNH SỬA', S_SUA),
    ('XÓA', S_XOA),
    ('KHÓA / MỞ KHÓA', S_KHOA),
    ('LỊCH SỬ THAY ĐỔI', S_LS),
    ('XEM CHI TIẾT LOẠI HÌNH XNK', S_XEM),
    ('TÙY CHỈNH CỘT', S_COT),
    ('XUẤT DANH SÁCH EXCEL VÀ IN DANH SÁCH', S_XUAT),
    ('IMPORT TỪ FILE EXCEL', S_IMP),
    ('RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC', S_RB),
    ('PHÂN QUYỀN', S_QUYEN),
]

if __name__ == '__main__':
    import re
    blob = '\n'.join(v for _, v in DESC) + '\n' + '\n'.join('\n'.join(c) for _, cs in GROUPS for c in cs)
    bad = [w for w in ('Quản lý kho', 'Lưu & Tiếp tục', 'Mô tả:', 'Phân hệ Kho', 'Super admin') if w in blob]
    assert not bad, 'Còn chữ của màn khuôn: %r' % bad
    assert not re.search('[←-⯿\U0001F300-\U0001FAFF]', blob), 'Còn ký hiệu / emoji trong ô'
    CH.build(C, GROUPS, DESC)
    print('So nhom:', len(GROUPS), '| so case:', sum(len(cs) for _, cs in GROUPS))
