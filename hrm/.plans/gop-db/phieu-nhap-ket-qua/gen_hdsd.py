# -*- coding: utf-8 -*-
"""HDSD bản GỌN — Phiếu nhập kết quả (lối vào ?type=all, form chuẩn Danh mục quốc gia, 04/12/2026).

Chạy: python gen_hdsd.py  → HDSD_Phieu nhap ket qua.docx (PDF + ảnh soát ghi vào thư mục tạm)
Phần chung: ../phieu-theo-form-quoc-gia/hdsd_phieu_lib.py. Sơ đồ tổng quan dùng lại ảnh gen_srs.py sinh ra (pnkq_shots/uml/overview.png).
Khuôn cấu trúc: ../phieu-giao-viec/gen_hdsd.py (chỉ đọc, không sửa / không chạy lại).
Ảnh + icon: pnkq_shots (dev-hrm 04/12/2026, _capture/capture.js, chặn mọi yêu cầu ghi — 0 yêu cầu ghi). Không bấm nút ghi nào: hộp xác nhận
Lưu và Gửi duyệt / Duyệt chỉ gọi đúng câu của hệ thống rồi bấm Hủy; ảnh lỗi kiểm tra là giả lập trên trình duyệt.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phieu-theo-form-quoc-gia'))
from hdsd_phieu_lib import PhieuHdsd, finalize_word, toc_lines, render_check  # noqa: E402

TEN = 'Phiếu nhập kết quả'
SHOTS = os.path.join(HERE, 'pnkq_shots')
OUT = os.path.join(HERE, 'HDSD_Phieu nhap ket qua.docx')
CHECK_DIR = os.path.join(tempfile.gettempdir(), 'hdsd_pnkq')

THUAT_NGU = [
    ['Phiếu nhập kết quả', 'Chứng từ ghi kết quả thực hiện của 1 phiếu giao việc (mỗi phiếu giao việc chỉ có 1 phiếu).'],
    ['Phiếu giao việc', 'Chứng từ giao việc cho kỹ thuật; phiếu nhập kết quả được lập từ đây.'],
    ['ĐM công', 'Định mức công của 1 dòng việc.'],
    ['CK đề xuất duyệt / CK duyệt', 'Công khoán người thực hiện đề xuất / công khoán người duyệt chốt (không vượt ĐM công).'],
    ['Đang tạo', 'Trạng thái (nhãn xám) phiếu lưu nháp — chỉ người lập thấy, được Sửa, Xóa.'],
    ['Chờ duyệt kết quả', 'Trạng thái (nhãn cam) sau khi Lưu và Gửi duyệt.'],
    ['Đang duyệt kết quả', 'Trạng thái (nhãn cam) khi người duyệt đã Lưu nhưng chưa Duyệt.'],
    ['Đã duyệt kết quả', 'Trạng thái (nhãn xanh lá) sau khi Duyệt.'],
    ['Không duyệt kết quả', 'Trạng thái (nhãn đỏ) khi bị trả về kèm lý do — người lập sửa và gửi lại.'],
]
PHIEN_BAN = [['1.0', '04/12/2026', 'Tạo mới tài liệu theo form chuẩn']]
QUYEN = [
    ['Xem danh sách, tìm kiếm, chi tiết, lịch sử, in, xuất Excel', 'Không cần quyền riêng. Phạm vi theo quyền Xem phiếu nhập kết quả (Tổng '
                                                                    'công ty / Công ty / Phòng ban); không có quyền thì phiếu bạn lập.'],
    ['Tạo phiếu nhập kết quả', 'Là người thực hiện của phiếu giao việc; Phiếu giao công tác đã duyệt; phiếu giao việc chưa có phiếu nhập kết quả.'],
    ['Sửa, Xóa, Lưu và Gửi duyệt', 'Là người lập phiếu; phiếu Đang tạo hoặc Không duyệt kết quả.'],
    ['Duyệt kết quả, Không duyệt', 'Có quyền Duyệt phiếu nhập kết quả, cùng công ty với phiếu; phiếu Chờ duyệt / Đang duyệt kết quả.'],
]


def build():
    d = PhieuHdsd(TEN, SHOTS)
    d.tong_quan(THUAT_NGU, PHIEN_BAN, QUYEN, os.path.join(SHOTS, 'uml', 'overview.png'))

    d.truy_cap([('CSKH sau bán', 'menu_phanhe'), ('Giao việc', 'menu_nhom'), ('Phiếu nhập kết quả', 'menu_muc')],
               'số phiếu nhập kết quả',
               bo_loc=[('Công ty', 'o_congty'), ('Phòng ban', 'o_phongban'), ('Số phiếu giao việc', 'o_sopgv'), ('Số hợp đồng', 'o_sohd'),
                       ('Số phiếu Y/C', 'o_soyc'), ('Khách hàng', 'o_khachhang'), ('Người tạo', 'o_nguoitao'),
                       ('Người duyệt', 'o_nguoiduyet'), ('Trạng thái', 'o_trangthai'), ('Ngày tạo', 'o_ngaytao')])

    d.phan('TẠO PHIẾU NHẬP KẾT QUẢ')
    d.step(['Bước 1: Từ phân hệ CSKH sau bán ', '@menu_phanhe', ', tại menu Giao việc ', '@menu_nhom', ', chọn Phiếu giao việc được giao ',
            '@menu_muc_pgvdg'])
    d.step(['Bước 2: Ở dòng phiếu giao việc Chờ thực hiện, tại cột Hành động bấm ', '@btn_nhapkq_row'])
    d.step('Bước 3: Hệ thống mở màn Tạo phiếu nhập kết quả, điền sẵn thông tin khách hàng, chấm công và các dòng việc đã giao.')
    d.img('40_create', 'Màn hình Tạo phiếu nhập kết quả')
    d.step('Bước 4: Ở từng dòng việc, tích Đã hoàn thành hoặc nhập % hoàn thành, nhập Serial (bắt buộc với dòng bảo hành / lắp đặt đã '
           'hoàn thành), CK đề xuất duyệt (không vượt ĐM công) và Ghi chú.')
    d.step('Bước 5: Ở khối Chấm công, chọn giờ Checkin / Checkout điều chỉnh theo thực tế nếu cần.')
    d.step('Bước 6: Ở khối File ảnh đính kèm, bấm Thêm tài liệu để thêm Ảnh công trình và Ảnh biên bản bàn giao (bắt buộc khi có dòng '
           'hoàn thành 100%; tệp ảnh, PDF, Word, Excel tối đa 5MB).')
    d.step(['Bước 7: Nếu có công phụ, bấm ', '@btn_themdong', ', nhập Công phụ tính P3 và ĐM công (bắt buộc)'])
    d.sub(['Hoặc bấm ', '@btn_xoadong_p3', ' để xóa dòng công phụ'])
    d.step(['Bước 8: Bấm ', '@btn_luu_form', ' để lưu nháp (phiếu ở trạng thái Đang tạo)'])
    d.sub(['Hoặc bấm ', '@btn_luuguiduyet', ' để lưu và gửi duyệt (xem PHẦN LƯU VÀ GỬI DUYỆT)'])
    d.sub(['Hoặc bấm ', '@btn_quaylai_create', ' để không lưu, chọn ', '@btn_thoat', ' hoặc ', '@btn_olai'])

    d.phan('SỬA PHIẾU NHẬP KẾT QUẢ')
    d.step(d.vao)
    d.step(['Bước 2: Ở dòng phiếu Đang tạo hoặc Không duyệt kết quả do bạn lập, tại cột Hành động bấm ', '@btn_sua_row'])
    d.sub(['Hoặc mở chi tiết phiếu rồi bấm ', '@btn_sua_detail'])
    d.step('Bước 3: Hệ thống mở màn Sửa phiếu nhập kết quả với dữ liệu đã lưu.')
    d.img('45_edit', 'Màn hình Sửa phiếu nhập kết quả')
    d.step('Bước 4: Sửa kết quả, ảnh, công phụ, ghi chú như khi tạo.')
    d.step(['Bước 5: Bấm ', '@btn_luu_form', ' để lưu'])
    d.sub(['Hoặc bấm ', '@btn_luuguiduyet', ' để lưu và gửi duyệt'])
    d.sub(['Hoặc bấm ', '@btn_quaylai_create', ' để không lưu.'])

    d.phan('LƯU VÀ GỬI DUYỆT')
    d.step('Bước 1: Ở màn Tạo hoặc Sửa phiếu nhập kết quả, nhập đủ thông tin.')
    d.step(['Bước 2: Bấm ', '@btn_luuguiduyet', '. Hệ thống hiện hộp “Xác nhận lưu và gửi duyệt”.'])
    d.img('43_confirm_send', 'Hộp Xác nhận lưu và gửi duyệt')
    d.step(['Bước 3: Bấm ', '@btn_luuguiduyet_confirm', ' để gửi'])
    d.sub(['Hoặc bấm ', '@btn_huy_confirm2', ' để quay lại sửa.'])

    d.xoa('Xác nhận xóa', doi_tuong='phiếu nhập kết quả',
          them_cach=['Hoặc mở chi tiết phiếu rồi bấm ', '@btn_xoa_detail', ' ở cuối trang'])

    d.phan('DUYỆT KẾT QUẢ')
    d.step(d.vao)
    d.step(['Bước 2: Ở dòng phiếu Chờ duyệt kết quả, tại cột Hành động bấm ', '@btn_duyetkq_row'])
    d.sub(['Hoặc mở chi tiết phiếu rồi bấm ', '@btn_duyetkq_detail'])
    d.sub(['Phiếu Đang duyệt kết quả do bạn lưu: mở chi tiết rồi bấm ', '@btn_tieptucduyet_detail'])
    d.step('Bước 3: Hệ thống mở màn Duyệt kết quả phiếu nhập kết quả.')
    d.img('46_approve', 'Màn hình Duyệt kết quả')
    d.step('Bước 4: Kiểm tra Ngày bàn giao (bắt buộc, mặc định hôm nay), nhập CK duyệt từng dòng (không vượt ĐM công).')
    d.step(['Bước 5: Bấm ', '@btn_duyet_approve', ', rồi bấm ', '@btn_duyet_confirm', ' để duyệt'])
    d.sub(['Hoặc bấm ', '@btn_luu_approve', ' để lưu nháp, duyệt tiếp sau'])
    d.sub(['Hoặc bấm ', '@btn_khongduyet_approve', ' để không duyệt (xem PHẦN KHÔNG DUYỆT KẾT QUẢ).'])

    d.phan('KHÔNG DUYỆT KẾT QUẢ')
    d.step(d.vao)
    d.step(['Bước 2: Ở dòng phiếu Chờ duyệt / Đang duyệt kết quả, tại cột Hành động bấm ', '@btn_khongduyet_row'])
    d.sub(['Hoặc mở chi tiết phiếu rồi bấm ', '@btn_khongduyet_detail'])
    d.step('Bước 3: Hệ thống hiện hộp “Xác nhận không duyệt”. Nhập Lý do không duyệt (bắt buộc).')
    d.img('14_reject', 'Hộp Xác nhận không duyệt')
    d.step(['Bước 4: Bấm ', '@btn_confirm_khongduyet', ' để xác nhận'])
    d.sub(['Hoặc bấm ', '@btn_huy_reject', ' nếu bấm nhầm.'])

    d.phan('XEM LỊCH SỬ THAY ĐỔI')
    d.p('Cách 1: Xem lịch sử từ màn danh sách:')
    d.step(['Ở cột Hành động, bấm ', '@btn_lichsu_row'])
    d.p('Cách 2: Xem lịch sử từ màn chi tiết:')
    d.step(['Bước 1: Bấm vào Số phiếu nhập kết quả ', '@link_sophieu', ' để mở màn chi tiết'])
    d.step(['Bước 2: Ở khối Lịch sử, chọn nút ', '@btn_xemlichsu'])
    d.img('16_history', 'Cửa sổ Lịch sử thay đổi')
    d.step(['Bước 3: Bấm ', '@btn_boloc_ls', ' để lọc theo Loại hành động, Người thực hiện, Từ ngày, Đến ngày'])
    d.step(['Bước 4: Bấm ', '@btn_dong_ls', ' để đóng cửa sổ.'])

    d.phan('XEM CHI TIẾT')
    d.step(d.vao)
    d.step(['Bước 2: Bấm vào Số phiếu nhập kết quả ', '@link_sophieu', '. Hệ thống mở màn Chi tiết phiếu nhập kết quả.'])
    d.img('17_detail', 'Màn hình Chi tiết phiếu nhập kết quả')
    d.step(['Bước 3: Bấm ', '@btn_quaylai', ' để về danh sách.'])

    d.xuat_excel(cua_so='Chọn trường xuất file')
    d.tuy_chinh_cot()
    d.cai_dat_bo_loc()

    d.phan('IN DANH SÁCH')
    d.step('Bước 1: Lọc danh sách theo đúng dữ liệu cần in, tối đa 2.000 dòng (xem PHẦN 1).')
    d.step(['Bước 2: Bấm ', '@btn_indanhsach', '. Hệ thống mở cửa sổ “Xem trước danh sách phiếu nhập kết quả”.'])
    d.img('19_printlist', 'Cửa sổ Xem trước danh sách phiếu nhập kết quả')
    d.step(['Bước 3: Bấm ', '@btn_in_popup', ' để in'])
    d.sub(['Hoặc bấm ', '@btn_x_print', ' để đóng.'])
    return d.save(OUT)


if __name__ == '__main__':
    out = build()
    os.makedirs(CHECK_DIR, exist_ok=True)
    pdf = os.path.join(CHECK_DIR, 'HDSD.pdf')
    size = finalize_word(out, pdf)
    print('docx', out, size)
    for line in toc_lines(out):
        print('  ', line)
    n, warn, sheets = render_check(pdf, os.path.join(CHECK_DIR, 'render'))
    print('pages', n)
    for w_ in warn:
        print('WARN', w_)
    for s in sheets:
        print(s)
