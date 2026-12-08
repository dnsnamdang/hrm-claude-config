# -*- coding: utf-8 -*-
"""HDSD_Danh mục cảng đến - Cảng đi — bản GỌN (skill hdsd-documenter). Khuôn: danh-muc-kho/docs/warehouses/gen_hdsd.py.
Ảnh + icon: hdsd_shots/ (capture.js). Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs')))
import _lib_win as L  # noqa: E402

TEN = 'Danh mục cảng đến - Cảng đi'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập vào màn hình %s.' % TEN
HUY = ('sub', 'Hoặc bấm {icon:btn_huy_confirm} nếu bấm nhầm.')
NGAY = '08/12/2026'

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['Cảng đi', 'Cảng nơi hàng xuất phát (không tick "Là cảng đến").'],
        ['Cảng đến', 'Cảng nơi hàng về (tick "Là cảng đến"), thuộc một Nhóm cảng đến.'],
        ['Nhóm cảng đến', 'Hà Nội, Hồ Chí Minh hoặc Nước ngoài.'],
        ['Trạng thái Hoạt động', 'Cảng dùng được ở các màn nghiệp vụ (vd Địa chỉ lấy hàng).'],
        ['Trạng thái Khóa', 'Cảng vẫn nằm trong danh mục, xem được lịch sử nhưng không sửa, không xóa và không chọn được cho dữ liệu mới.'],
    ],
    'phien_ban': [['1.0', NGAY, 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Người dùng có quyền "Quản lý danh mục cảng" được dùng mọi chức năng của màn hình: xem, tìm kiếm, thêm mới, chỉnh sửa, xóa, khóa / mở khóa, xem lịch sử, xem chi tiết, in, xuất Excel, import Excel, tùy chỉnh cột.',
        'Danh mục dùng chung cho mọi công ty: người có quyền thấy toàn bộ cảng của hệ thống.',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Mua hàng {icon:menu_phanhe}, tại menu Danh mục {icon:menu_nhom}, chọn Cảng đến - Cảng đi {icon:menu_muc}'),
            ('img', '01_list', 'Màn hình Danh mục cảng đến - Cảng đi'),
            ('step', 'Bước 2: Nhập tên cảng vào ô tìm kiếm nhanh {icon:o_timnhanh}'),
            ('step', 'Bước 3: Nhấn {icon:btn_timkiem}'),
            ('step', 'Bước 4: Bấm {icon:btn_timkiemnangcao}, chọn giá trị trong {icon:o_lacangden} để lọc cảng đến / cảng đi'),
            ('sub', 'Hoặc chọn giá trị {icon:o_nhomcangden} để lọc theo nhóm cảng đến'),
            ('sub', 'Hoặc chọn giá trị {icon:o_trangthai} để lọc theo trạng thái'),
            ('sub', 'Hoặc chọn giá trị {icon:o_nguoicapnhat} để lọc theo người cập nhật'),
            ('step', 'Bước 5: Chọn {icon:btn_lammoi} để xóa giá trị đã lọc'),
        ]),
        ('THÊM MỚI CẢNG', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_taomoi}'),
            ('img', '10_create', 'Cửa sổ Tạo cảng'),
            ('step', 'Bước 3: Nhập thông tin:'),
            ('sub2', 'Tên cảng (bắt buộc): tối đa 255 ký tự, không trùng cảng khác.'),
            ('sub2', 'Là cảng đến (tùy chọn): tick nếu là cảng đến; khi tick phải chọn Nhóm cảng đến (Hà Nội / Hồ Chí Minh / Nước ngoài).'),
            ('sub2', 'Trạng thái (tùy chọn): mặc định Hoạt động.'),
            ('img', '11_endport', 'Tick "Là cảng đến" thì phải chọn Nhóm cảng đến'),
            ('step', 'Bước 4: Bấm {icon:btn_luu} để lưu và đóng cửa sổ,'),
            ('sub', 'Hoặc {icon:btn_luutieptuc} để lưu rồi nhập tiếp cảng khác.'),
            ('sub', 'Hoặc {icon:btn_dong} để không lưu thông tin; đã nhập dữ liệu thì bấm {icon:btn_thoat} để thoát hoặc {icon:btn_olai} để ở lại.'),
        ]),
        ('CHỈNH SỬA', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm nút {icon:btn_sua} ở cột Hành động của cảng đang Hoạt động.'),
            ('step', 'Bước 3: Hệ thống hiển thị cửa sổ "Sửa cảng".'),
            ('img', '12_edit', 'Cửa sổ Sửa cảng'),
            ('step', 'Bước 4: Nhập thông tin cần sửa (quy tắc nhập như Thêm mới).'),
            ('step', 'Bước 5: Bấm {icon:btn_luu} để xác nhận thay đổi'),
            ('sub', 'Hoặc {icon:btn_dong} nếu muốn hủy.'),
        ]),
        ('XÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_xoa} ở cột Hành động của cảng chưa được phiếu vận chuyển nào dùng.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Xóa cảng"'),
            ('img', '13_delete', 'Hộp xác nhận xóa cảng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_xoa} để xác nhận xóa'),
            HUY,
        ]),
        ('KHÓA', [
            ('step', 'Bước 1: Chọn Khóa {icon:btn_khoa_row} hoặc {icon:btn_bacham_row} {icon:item_khoa} ở cột Hành động của cảng đang Hoạt động.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Khóa cảng"'),
            ('img', '14_lock', 'Hộp xác nhận khóa cảng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_khoa} để xác nhận'),
            HUY,
        ]),
        ('MỞ KHÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_mokhoa_row} ở cột Hành động của cảng đang Khóa.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Mở khóa cảng"'),
            ('img', '15_unlock', 'Hộp xác nhận mở khóa cảng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_mokhoa} để xác nhận'),
            HUY,
        ]),
        ('XEM LỊCH SỬ THAY ĐỔI', [
            ('p', 'Cách 1: Xem từ màn danh sách:'),
            ('step', 'Ở cột Hành động, bấm {icon:btn_lichsu_row}'),
            ('sub', 'Hoặc bấm {icon:btn_bacham_row} rồi chọn {icon:item_lichsu}'),
            ('p', 'Cách 2: Xem từ màn chi tiết:'),
            ('step', 'Bước 1: Bấm vào tên cảng để mở cửa sổ xem chi tiết'),
            ('step', 'Bước 2: Chọn nút {icon:btn_xemlichsu}'),
            ('img', '16_history', 'Cửa sổ Lịch sử thay đổi'),
        ]),
        ('XEM CHI TIẾT CẢNG', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm vào tên cảng. Hệ thống mở cửa sổ "Xem cảng".'),
            ('img', '17_detail', 'Xem cảng ở chế độ chỉ đọc'),
        ]),
        ('IN DANH SÁCH', [
            ('step', 'Bước 1: Lọc danh sách theo đúng dữ liệu cần in (xem PHẦN 1).'),
            ('step', 'Bước 2: Bấm nút {icon:btn_in}. Hệ thống mở cửa sổ xem trước bản in.'),
            ('img', '19_print', 'Cửa sổ xem trước bản in danh sách cảng'),
            ('step', 'Bước 3: Bấm {icon:btn_in_popup} để in.'),
        ]),
        ('XUẤT DANH SÁCH RA EXCEL', [
            ('step', 'Bước 1: Lọc danh sách theo đúng dữ liệu cần lấy (xem PHẦN 1).'),
            ('step', 'Bước 2: Bấm nút {icon:btn_xuatexcel}. Hệ thống mở cửa sổ "Chọn trường xuất file".'),
            ('img', '20_export', 'Cửa sổ Chọn trường xuất file'),
            ('step', 'Bước 3: Tích chọn, kéo biểu tượng ☰ để đổi vị trí các trường cần xuất.'),
            ('sub', 'Hoặc bấm {icon:btn_chontatca} / {icon:btn_bochonhet} để chọn / bỏ chọn nhanh.'),
            ('step', 'Bước 4: Bấm {icon:btn_xuatfile}'),
            ('step', 'Bước 5: Mở file Excel đã xuất.'),
        ]),
        ('IMPORT CẢNG TỪ FILE EXCEL', [
            ('step', 'Bước 1: Tại màn hình danh sách, bấm {icon:btn_import}. Hệ thống mở cửa sổ "Import cảng".'),
            ('img', '21_import_open', 'Cửa sổ Import cảng khi vừa mở'),
            ('step', 'Bước 2: Bấm {icon:btn_taifilemau} để lấy file mẫu'),
            ('step', 'Bước 3: Điền dữ liệu vào file mẫu: Tên cảng là bắt buộc; Là cảng đến (Có / Không), Nhóm cảng đến (bắt buộc khi là cảng đến), Trạng thái tùy chọn. Mỗi lần tối đa 500 dòng.'),
            ('step', 'Bước 4: Bấm {icon:btn_chonfile}, chọn file vừa điền'),
            ('step', 'Bước 5: Bấm {icon:btn_load}'),
            ('img', '22_import_loaded', 'Dữ liệu đã được load lên bảng xem trước'),
            ('step', 'Bước 6: Bấm {icon:btn_validate} để hệ thống kiểm tra từng dòng.'),
            ('img', '23_import_validated', 'Kết quả kiểm tra — mỗi dòng lỗi nêu rõ lý do'),
            ('step', 'Bước 7:'),
            ('sub2', 'Sửa trực tiếp các dòng lỗi trên bảng rồi bấm Validate lại.'),
            ('sub2', 'Nếu không muốn nhập các dòng lỗi thì bấm {icon:btn_bodongloi}'),
            ('sub2', 'Muốn sửa lại những dòng đã khoá, bấm {icon:btn_xoavalidate}'),
            ('step', 'Bước 8: Bấm {icon:btn_import_modal} (chỉ bấm được khi không còn dòng lỗi).'),
        ]),
        ('TÙY CHỈNH CỘT HIỂN THỊ', [
            ('step', 'Bước 1: Ở màn danh sách, bấm biểu tượng {icon:btn_cauhinhcot}'),
            ('img', '25_colcfg', 'Cửa sổ Tùy chỉnh cột'),
            ('step', 'Bước 2: Tích để hiện cột, bỏ tích để ẩn cột.'),
            ('step', 'Bước 3: Bấm {icon:btn_chontatca} để hiện tất cả các cột.'),
            ('sub', 'Hoặc bấm {icon:btn_bochonhet} để ẩn tất cả các cột (trừ các cột bắt buộc).'),
            ('step', 'Bước 4: Kéo biểu tượng ba gạch ở cuối mỗi dòng để đổi thứ tự cột.'),
            ('step', 'Bước 5: Bấm {icon:btn_luu} để áp dụng'),
            ('sub', 'Hoặc bấm {icon:btn_dong} nếu muốn bỏ thay đổi.'),
        ]),
    ],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    L.shorten_field_icons(scr)
    print('docx:', L.build_hdsd(scr, H, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        L.check_docx(OUT)
