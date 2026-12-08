# -*- coding: utf-8 -*-
"""HDSD_Danh sách loại hình XNK — bản GỌN (skill hdsd-documenter, khuôn HDSD_MAU_GON.docx).
Khuôn chép từ danh-muc-kho/docs/warehouses/gen_hdsd.py. Ảnh + icon: hdsd_shots/ (capture.js). Sơ đồ: uml/overview.png (gen_srs.py vẽ).
Chạy:  python gen_hdsd.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402

TEN = 'Danh sách loại hình XNK'
OUT = os.path.join(HERE, 'HDSD_%s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'HDSD_%s.pdf' % TEN)
VAO = 'Bước 1: Truy cập vào màn hình %s.' % TEN
HUY = ('sub', 'Hoặc bấm {icon:btn_huy_confirm} nếu bấm nhầm.')

H = {
    'ten': TEN,
    'thuat_ngu': [
        ['XNK', 'Xuất nhập khẩu.'],
        ['Loại hình XNK', 'Mã loại hình khai báo hải quan (vd A11 – Nhập kinh doanh tiêu dùng) dùng khi lập tờ khai hải quan.'],
        ['Khai kết hợp', 'Đánh dấu loại hình được khai kết hợp; hiển thị "Có" / "Không".'],
        ['Hướng dẫn sử dụng', 'Nội dung hướng dẫn khi nào dùng loại hình, soạn có định dạng (đậm, nghiêng, danh sách, bảng…).'],
        ['Trạng thái Hoạt động', 'Loại hình đang dùng được.'],
        ['Trạng thái Khóa', 'Loại hình vẫn nằm trong danh sách, xem được lịch sử nhưng không còn được chọn khi lập chứng từ.'],
    ],
    'phien_ban': [['1.0', '08/12/2026', 'Đội phát triển phần mềm', 'Phát hành lần đầu']],
    'quyen': [
        'Người dùng có quyền "Quản lý danh sách loại hình XNK" được dùng mọi chức năng của màn hình: xem, tìm kiếm, thêm mới, chỉnh sửa, xóa, khóa / mở khóa, xem lịch sử, xem chi tiết, in, xuất Excel, import Excel, tùy chỉnh cột.',
        'Người dùng chỉ thấy loại hình của công ty đang làm việc; loại hình tạo mới thuộc công ty đó.',
    ],
    'phan': [
        ('TRUY CẬP VÀ TÌM KIẾM', [
            ('step', 'Bước 1: Từ phân hệ Mua hàng {icon:menu_phanhe}, tại menu Danh mục {icon:menu_nhom}, chọn Danh sách loại hình XNK {icon:menu_muc}'),
            ('img', '01_list', 'Màn hình Danh sách loại hình XNK'),
            ('step', 'Bước 2: Nhập mã hoặc tên loại hình vào ô tìm kiếm nhanh {icon:o_timnhanh}'),
            ('step', 'Bước 3: Nhấn {icon:btn_timkiem}'),
            ('step', 'Bước 4: Bấm {icon:btn_timkiemnangcao}, chọn giá trị trong {icon:o_khaikethop} để lọc theo khai kết hợp'),
            ('sub', 'Hoặc chọn giá trị {icon:o_trangthai} để lọc theo trạng thái'),
            ('sub', 'Hoặc chọn giá trị {icon:o_nguoicapnhat} để lọc theo người cập nhật'),
            ('step', 'Bước 5: Chọn {icon:btn_lammoi} để xóa giá trị đã lọc'),
        ]),
        ('THÊM MỚI LOẠI HÌNH XNK', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm {icon:btn_taomoi}'),
            ('img', '10_create', 'Cửa sổ Tạo loại hình XNK'),
            ('step', 'Bước 3: Nhập đầy đủ thông tin bắt buộc: Mã loại hình, Tên loại hình.'),
            ('sub2', 'Mã loại hình: chữ không dấu, số, dấu - và _, không có khoảng trắng, tối đa 50 ký tự, không trùng loại hình đã có (kể cả của công ty khác).'),
            ('sub2', 'Tên loại hình: tối đa 255 ký tự.'),
            ('sub2', 'Tùy chọn: tích Khai kết hợp, Trạng thái (mặc định Hoạt động), Hướng dẫn sử dụng (soạn có định dạng), Ghi chú.'),
            ('step', 'Bước 4: Bấm {icon:btn_luu} để lưu và đóng cửa sổ,'),
            ('sub', 'Hoặc {icon:btn_luutieptuc} để lưu rồi nhập tiếp loại hình khác.'),
            ('sub', 'Hoặc {icon:btn_dong} để không lưu thông tin; đã nhập dữ liệu thì bấm {icon:btn_thoat} để thoát hoặc {icon:btn_olai} để ở lại.'),
        ]),
        ('CHỈNH SỬA', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm nút {icon:btn_sua} ở cột Hành động của loại hình đang Hoạt động.'),
            ('step', 'Bước 3: Hệ thống hiển thị cửa sổ "Sửa loại hình XNK".'),
            ('img', '12_edit', 'Cửa sổ Sửa loại hình XNK'),
            ('step', 'Bước 4: Nhập thông tin cần sửa (quy tắc nhập như Thêm mới).'),
            ('step', 'Bước 5: Bấm {icon:btn_luu} để xác nhận thay đổi'),
            ('sub', 'Hoặc {icon:btn_dong} nếu muốn hủy.'),
        ]),
        ('XÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_xoa} ở cột Hành động của loại hình chưa được tờ khai hải quan nào sử dụng.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Xóa loại hình XNK"'),
            ('img', '13_delete', 'Hộp xác nhận xóa loại hình XNK'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_xoa} để xác nhận xóa'),
            HUY,
        ]),
        ('KHÓA', [
            ('step', 'Bước 1: Chọn Khóa {icon:btn_khoa_row} hoặc {icon:btn_bacham_row} {icon:item_khoa} ở cột Hành động của loại hình đang Hoạt động.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Khóa loại hình XNK"'),
            ('img', '14_lock', 'Hộp xác nhận khóa loại hình XNK'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_khoa} để xác nhận'),
            HUY,
        ]),
        ('MỞ KHÓA', [
            ('step', 'Bước 1: Bấm {icon:btn_mokhoa_row} ở cột Hành động của loại hình đang Khóa.'),
            ('step', 'Bước 2: Hệ thống hiện hộp xác nhận "Mở khóa loại hình XNK"'),
            ('img', '15_unlock', 'Hộp xác nhận mở khóa loại hình XNK'),
            ('step', 'Bước 3: Bấm {icon:btn_confirm_mokhoa} để xác nhận'),
            HUY,
        ]),
        ('XEM LỊCH SỬ THAY ĐỔI', [
            ('p', 'Cách 1: Xem từ màn danh sách:'),
            ('step', 'Ở cột Hành động, bấm {icon:btn_lichsu_row}'),
            ('sub', 'Hoặc bấm {icon:btn_bacham_row} rồi chọn {icon:item_lichsu}'),
            ('p', 'Cách 2: Xem từ màn chi tiết:'),
            ('step', 'Bước 1: Bấm vào mã loại hình để mở cửa sổ xem chi tiết'),
            ('step', 'Bước 2: Chọn nút {icon:btn_xemlichsu}'),
            ('img', '16_history', 'Cửa sổ Lịch sử thay đổi'),
        ]),
        ('XEM CHI TIẾT LOẠI HÌNH XNK', [
            ('step', VAO),
            ('step', 'Bước 2: Bấm vào mã loại hình. Hệ thống mở cửa sổ "Xem loại hình XNK".'),
            ('img', '17_detail', 'Xem loại hình XNK ở chế độ chỉ đọc'),
        ]),
        ('IN DANH SÁCH', [
            ('step', 'Bước 1: Lọc danh sách theo đúng dữ liệu cần in (xem PHẦN 1).'),
            ('step', 'Bước 2: Bấm nút {icon:btn_in}. Hệ thống mở cửa sổ xem trước bản in.'),
            ('img', '24_print', 'Cửa sổ xem trước bản in danh sách loại hình XNK'),
            ('step', 'Bước 3: Bấm {icon:btn_in_preview} để in.'),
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
        ('IMPORT LOẠI HÌNH XNK TỪ FILE EXCEL', [
            ('step', 'Bước 1: Tại màn hình danh sách, bấm {icon:btn_import}. Hệ thống mở cửa sổ "Import loại hình XNK".'),
            ('img', '21_import_open', 'Cửa sổ Import loại hình XNK khi vừa mở'),
            ('step', 'Bước 2: Bấm {icon:btn_taifilemau} để lấy file mẫu'),
            ('step', 'Bước 3: Điền dữ liệu vào file mẫu: Mã loại hình, Tên loại hình là bắt buộc; Khai kết hợp (Có / Không), Hướng dẫn sử dụng, Ghi chú, Trạng thái (Hoạt động / Khóa) tùy chọn. Mỗi lần tối đa 500 dòng.'),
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
        assert r['ok'], 'Tự kiểm HDSD chưa đạt: %r' % r
