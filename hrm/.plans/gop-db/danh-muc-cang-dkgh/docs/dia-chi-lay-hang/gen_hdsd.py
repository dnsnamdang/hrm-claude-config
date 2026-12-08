# -*- coding: utf-8 -*-
"""HDSD_Danh mục địa chỉ lấy hàng — bản GỌN (skill hdsd-documenter, khuôn HDSD_MAU_GON.docx).
Khuôn: danh-muc-kho/docs/warehouses/gen_hdsd.py. Ảnh + icon: hdsd_shots/ (capture.js). Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402

TEN = 'Danh mục địa chỉ lấy hàng'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập vào màn hình %s.' % TEN
HUY = ('sub', 'Hoặc bấm {icon:btn_huy_confirm} nếu bấm nhầm.')

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['NCC', 'Nhà cung cấp.'],
        ['Địa chỉ lấy hàng', 'Nơi nhận hàng của nhà cung cấp: Điều kiện giao hàng + Địa điểm giao hàng và/hoặc Cảng đi. Một nhà cung cấp có thể có nhiều địa chỉ.'],
        ['Dòng nhà cung cấp / dòng địa chỉ', 'Trên bảng, mỗi nhà cung cấp là một dòng, các địa chỉ của nhà cung cấp đó nằm ngay bên dưới.'],
        ['Trạng thái Hoạt động', 'Địa chỉ đang dùng được.'],
        ['Trạng thái Khóa', 'Địa chỉ vẫn nằm trong danh mục, xem được lịch sử nhưng không xóa được, không sửa được nội dung cho tới khi mở khóa.'],
    ],
    'phien_ban': [['1.0', '08/12/2026', 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Người dùng có quyền "Cập nhật địa chỉ lấy hàng" được dùng mọi chức năng của màn hình: xem, tìm kiếm, thêm mới, chỉnh sửa, xóa, khóa / mở khóa, xem lịch sử, xem địa chỉ của nhà cung cấp, in, xuất Excel, import Excel, tùy chỉnh cột.',
        'Không có quyền này thì không thấy mục "Địa chỉ lấy hàng" trên menu.',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Mua hàng {icon:menu_phanhe}, tại menu Danh mục {icon:menu_nhom}, chọn Địa chỉ lấy hàng {icon:menu_muc}'),
            ('img', '01_list', 'Màn hình Danh mục địa chỉ lấy hàng'),
            ('step', 'Bước 2: Bấm {icon:btn_thugon} ở cột STT để thu gọn các địa chỉ của một nhà cung cấp, bấm {icon:btn_morong} để mở lại.'),
            ('step', 'Bước 3: Nhập mã, tên nhà cung cấp hoặc địa điểm giao hàng vào ô tìm kiếm nhanh {icon:o_timnhanh}'),
            ('step', 'Bước 4: Nhấn {icon:btn_timkiem}'),
            ('step', 'Bước 5: Bấm {icon:btn_timkiemnangcao}, chọn giá trị trong {icon:o_dkgh} để lọc theo điều kiện giao hàng'),
            ('sub', 'Hoặc chọn giá trị {icon:o_cangdi} để lọc theo cảng đi'),
            ('sub', 'Hoặc chọn giá trị {icon:o_trangthai} để lọc theo trạng thái địa chỉ'),
            ('sub', 'Hoặc chọn giá trị {icon:o_nguoicapnhat} để lọc theo người cập nhật'),
            ('step', 'Bước 6: Chọn {icon:btn_lammoi} để xóa giá trị đã lọc'),
        ]),
        ('THÊM MỚI ĐỊA CHỈ LẤY HÀNG', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_taomoi}'),
            ('img', '10_create', 'Cửa sổ Tạo địa chỉ lấy hàng'),
            ('step', 'Bước 3: Chọn Nhà cung cấp (gõ mã hoặc tên để tìm). Nhà cung cấp đã có địa chỉ thì các địa chỉ cũ được nạp sẵn vào bảng để sửa tiếp.'),
            ('step', 'Bước 4: Nhập từng dòng địa chỉ:'),
            ('sub2', 'Điều kiện giao hàng: bắt buộc.'),
            ('sub2', 'Địa điểm giao hàng (tối đa 255 ký tự) hoặc Cảng đi: phải có ít nhất 1 trong 2.'),
            ('sub2', 'Trạng thái: mặc định Hoạt động.'),
            ('sub2', 'Bấm {icon:btn_themdong} để thêm dòng, {icon:btn_xoadong} để bỏ dòng.'),
            ('step', 'Bước 5: Bấm {icon:btn_luu} để lưu và đóng cửa sổ,'),
            ('sub', 'Hoặc {icon:btn_luutieptuc} để lưu rồi nhập tiếp cho nhà cung cấp khác.'),
            ('sub', 'Hoặc {icon:btn_dong} để không lưu thông tin; đã nhập dữ liệu thì bấm {icon:btn_thoat} để thoát hoặc {icon:btn_olai} để ở lại.'),
        ]),
        ('CHỈNH SỬA', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm nút {icon:btn_sua} ở dòng nhà cung cấp.'),
            ('step', 'Bước 3: Hệ thống hiển thị cửa sổ "Sửa địa chỉ lấy hàng" với mọi địa chỉ của nhà cung cấp.'),
            ('img', '12_edit', 'Cửa sổ Sửa địa chỉ lấy hàng'),
            ('step', 'Bước 4: Sửa, thêm hoặc bỏ dòng địa chỉ (quy tắc nhập như Thêm mới). Dòng có biểu tượng {icon:o_dongkhoa} đang Khóa: chỉ đổi được Trạng thái.'),
            ('step', 'Bước 5: Bấm {icon:btn_luu} để xác nhận thay đổi'),
            ('sub', 'Hoặc {icon:btn_dong} nếu muốn hủy.'),
        ]),
        ('XÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_xoa} ở dòng địa chỉ đang Hoạt động.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Xóa địa chỉ lấy hàng"'),
            ('img', '13_delete', 'Hộp xác nhận xóa địa chỉ lấy hàng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_xoa} để xác nhận xóa'),
            HUY,
        ]),
        ('KHÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_khoa_row} ở dòng địa chỉ đang Hoạt động.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Khóa địa chỉ lấy hàng"'),
            ('img', '14_lock', 'Hộp xác nhận khóa địa chỉ lấy hàng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_khoa} để xác nhận'),
            HUY,
        ]),
        ('MỞ KHÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_mokhoa_row} ở dòng địa chỉ đang Khóa.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Mở khóa địa chỉ lấy hàng"'),
            ('img', '15_unlock', 'Hộp xác nhận mở khóa địa chỉ lấy hàng'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_mokhoa} để xác nhận'),
            HUY,
        ]),
        ('XEM LỊCH SỬ THAY ĐỔI', [
            ('step', 'Bước 1: Ở dòng địa chỉ cần xem, bấm {icon:btn_lichsu_row}'),
            ('img', '16_history', 'Cửa sổ Lịch sử thay đổi của một địa chỉ'),
        ]),
        ('XEM ĐỊA CHỈ LẤY HÀNG CỦA NHÀ CUNG CẤP', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm vào tên nhà cung cấp. Hệ thống mở cửa sổ "Xem địa chỉ lấy hàng".'),
            ('img', '17_detail', 'Xem địa chỉ lấy hàng ở chế độ chỉ đọc'),
        ]),
        ('IN DANH SÁCH', [
            ('step', 'Bước 1: Lọc danh sách theo đúng dữ liệu cần in (xem PHẦN 1).'),
            ('step', 'Bước 2: Bấm nút {icon:btn_in}. Hệ thống mở cửa sổ xem trước bản in.'),
            ('img', '19_print', 'Cửa sổ xem trước bản in'),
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
        ('IMPORT ĐỊA CHỈ LẤY HÀNG TỪ FILE EXCEL', [
            ('step', 'Bước 1: Tại màn hình danh sách, bấm {icon:btn_import}. Hệ thống mở cửa sổ "Import địa chỉ lấy hàng".'),
            ('img', '21_import_open', 'Cửa sổ Import địa chỉ lấy hàng khi vừa mở'),
            ('step', 'Bước 2: Bấm {icon:btn_taifilemau} để lấy file mẫu'),
            ('step', 'Bước 3: Điền dữ liệu vào file mẫu, mỗi dòng là một địa chỉ mới: Mã nhà cung cấp, Mã điều kiện giao hàng là bắt buộc; Địa điểm giao hàng hoặc Cảng đi (tên cảng) có ít nhất 1; Trạng thái tùy chọn. Mỗi lần tối đa 500 dòng.'),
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
        r = L.check_docx(OUT)
        assert r['ok'], r
