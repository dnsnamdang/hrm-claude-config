# -*- coding: utf-8 -*-
"""HDSD Lập hợp đồng bán hàng — dành cho nhân viên kinh doanh (khuôn HDSD_MAU_GON.docx, skill hdsd-documenter).
Khác khuôn danh mục: mỗi PHẦN mở đầu bằng 1 dòng "Điều kiện" (user yêu cầu 27/11/2026 đi theo luồng, quyền, điều kiện).
Chạy: python3 gen_hdsd.py  → HDSD_Lap hop dong ban hang.docx (đã cập nhật mục lục bằng Word, gỡ font nhúng)."""
import os
import sys

D = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(D, '..', '..', 'gop-db', '_catalog_docs_lib')
sys.path.insert(0, LIB)
from hdsd_gon import TPL, ROLES, h1_trang_moi, anh_lien_chu_thich  # noqa: E402
from qg_writer import QgWriter  # noqa: E402
from catalog_v2 import finalize  # noqa: E402

TEN = 'Lập hợp đồng bán hàng (dành cho nhân viên kinh doanh)'
OUT = os.path.join(D, 'HDSD_Lap hop dong ban hang.docx')


def ic(name):
    p = os.path.join(D, 'icons', name + '.png')
    assert os.path.exists(p), 'Thiếu icon ' + name
    return ('img', p)


w = QgWriter(TPL, ROLES, body_from=19, cover_replace={'Danh mục khu vực': TEN})
step = w.step
n = [0]
hinh = [0]


def sub(segs):
    w.raw('sub', segs)


def dk(text):
    w.p([('b', 'Điều kiện: '), text])


def img(name, cap):
    w.image(os.path.join(D, 'shots', name + '.png'), caption=cap)
    anh_lien_chu_thich(w)


def phan(title):
    n[0] += 1
    h1_trang_moi(w, 'PHẦN %d: %s' % (n[0], title))


MO_HD = ['Bước 1: Tại màn Danh sách hợp đồng (PHẦN 1), bấm vào mã hợp đồng để mở chi tiết']

# ------------------------------------------------------------------ TỔNG QUAN
h1_trang_moi(w, 'TỔNG QUAN')
w.h2('1. Thuật ngữ sử dụng trong tài liệu')
w.table([['Thuật ngữ', 'Giải thích'],
         ['Hợp đồng (HĐ)', 'Hợp đồng bán hàng lập từ báo giá, màn "Hợp đồng (dự án TKT)"'],
         ['Báo giá Trúng thầu', 'Báo giá đã chốt Trúng thầu — nguồn duy nhất để lập hợp đồng'],
         ['Người lập', 'Nhân viên kinh doanh lập hợp đồng; cũng phải là người đã lập báo giá'],
         ['Đang tạo', 'Hợp đồng mới lưu nháp, chưa gửi duyệt'],
         ['Chờ TP duyệt', 'Đã gửi duyệt, chờ trưởng phòng quản lý phòng của người lập duyệt'],
         ['Chờ pháp chế duyệt', 'Chỉ có khi người lập đã sửa lời văn mẫu in'],
         ['Chờ BGĐ duyệt', 'Chỉ có khi người duyệt chuyển cho Ban giám đốc'],
         ['Không duyệt', 'Bị từ chối, người lập sửa rồi gửi duyệt lại'],
         ['Chờ KH ký', 'Đã duyệt xong, chờ khách hàng ký'],
         ['Có hiệu lực', 'Khách đã ký và tới ngày hiệu lực — được lập yêu cầu xuất hàng'],
         ['Yêu cầu xuất hàng (YCXH)', 'Phiếu đề nghị kho xuất hàng theo hợp đồng']],
        widths=[2.0, 4.5])
w.h2('2. Cập nhật tài liệu')
w.table([['Phiên bản', 'Ngày', 'Người cập nhật', 'Nội dung'],
         ['1.0', '27/11/2026', 'Nhóm phát triển', 'Tạo mới tài liệu']], widths=[0.9, 1.1, 1.5, 3.0])
w.h2('3. Quyền sử dụng')
w.table([['Chức năng', 'Quyền / điều kiện'],
         ['Xem danh sách hợp đồng', 'Quyền "Xem danh sách hợp đồng dự án TKT" theo phạm vi Bộ phận / Phòng ban / Công ty / Tổng công ty. Không có quyền vẫn xem được hợp đồng do mình lập'],
         ['Lập hợp đồng', 'Là người lập báo giá Trúng thầu, báo giá tiền VNĐ, chưa có hợp đồng; không có hàng quá hạn bị chặn'],
         ['Sửa, Xóa, Gửi duyệt', 'Người lập hợp đồng; hợp đồng ở trạng thái Đang tạo hoặc Không duyệt. Màn Sửa cần thêm quyền "Sửa hợp đồng"'],
         ['KH đã ký', 'Người lập hợp đồng; hợp đồng ở trạng thái Chờ KH ký'],
         ['Yêu cầu xuất hàng', 'Người lập hợp đồng; hợp đồng Có hiệu lực hoặc Đang thực hiện; còn hàng chưa yêu cầu đủ'],
         ['In, Xem lịch sử', 'Người xem được hợp đồng']],
        widths=[1.8, 4.7])
w.h2('4. Sơ đồ chức năng tổng quan')
w.image(os.path.join(D, 'uml', 'overview.png'), caption='Sơ đồ luồng hợp đồng bán hàng')
anh_lien_chu_thich(w)

# ------------------------------------------------------------------ PHẦN 1
phan('TRUY CẬP VÀ TÌM KIẾM')
step(['Bước 1: Từ trang chủ chọn ', ic('menu_ban_hang_home'), ', tại menu ', ic('menu_ban_hang'),
      ', chọn ', ic('menu_nhom_hop_dong_ban_hang'), ' → ', ic('menu_hop_dong_du_an_tkt')])
img('01_danh_sach', 'Màn hình Danh sách hợp đồng')
step(['Bước 2: Nhập mã hợp đồng, số hợp đồng, mã báo giá, mã / tên khách hàng hoặc MST vào ô ', ic('o_tim_nhanh')])
step(['Bước 3: Nhấn ', ic('btn_tim_kiem')])
step(['Bước 4: Bấm ', ic('btn_tim_kiem_nang_cao'), ', chọn giá trị trong ', ic('o_trang_thai'), ' để lọc theo trạng thái'])
sub(['Hoặc lọc theo công ty, phòng ban, người tạo, khách hàng, ngày ký, ngày hiệu lực, giá trị hợp đồng…'])
sub(['Hoặc bấm ', ic('btn_cai_dat_bo_loc'), ' để chọn ô lọc muốn hiển thị'])
step(['Bước 5: Chọn ', ic('btn_lam_moi'), ' để xóa giá trị đã lọc'])
sub(['Hoặc bấm ', ic('btn_cau_hinh_cot'), ' để chọn cột hiển thị, bấm ', ic('btn_xuat_excel'), ' để tải danh sách'])

# ------------------------------------------------------------------ PHẦN 2
phan('LẬP HỢP ĐỒNG — CHỌN BÁO GIÁ')
dk('chỉ hiện báo giá Trúng thầu, tiền VNĐ, do chính bạn lập và chưa có hợp đồng. Hàng hoá trong báo giá phải đủ điều kiện tính doanh số tiêu chuẩn (đã gắn tính chất hàng hoá có hệ số), nếu không hệ thống chặn lưu và liệt kê mã hàng thiếu.')
step(['Bước 1: Tại màn Danh sách hợp đồng, bấm ', ic('btn_tao_hop_dong')])
step(['Bước 2: Ở ô Báo giá nguồn bấm ', ic('btn_chon'), ', hệ thống mở cửa sổ "Chọn báo giá trúng thầu"'])
img('02_chon_bao_gia', 'Cửa sổ Chọn báo giá trúng thầu')
step(['Bước 3: Bấm vào dòng báo giá cần lập hợp đồng'])
step(['Bước 4: Hệ thống tự điền bảng giá, Bên B (khách hàng), hàng hoá, nhóm ngành, bảo hành từ báo giá'])
sub(['Hoặc bấm ', ic('btn_dong'), ' để đóng cửa sổ không chọn'])

# ------------------------------------------------------------------ PHẦN 3
phan('LẬP HỢP ĐỒNG — THÔNG TIN HỢP ĐỒNG VÀ CÁC BÊN KÝ KẾT')
dk('các ô có dấu * bắt buộc khi Gửi duyệt. Lưu nháp cũng phải có Báo giá nguồn, Số hợp đồng, Tài khoản ngân hàng / Người ký / Chức danh người ký Bên A, Người đại diện Bên B (khách cá nhân: Số CCCD/CMND) và chọn Lắp đặt ở tab Giao hàng.')
step(['Bước 1: Nhập Số hợp đồng'])
step(['Bước 2: Chọn Ngày ký, Điều kiện hiệu lực (Kể từ ngày ký / Theo ngày đặt cọc lần đầu / Theo bảo lãnh được duyệt)'])
sub(['Chọn "Kể từ ngày ký" thì Ngày hiệu lực tự tính theo Ngày ký'])
step(['Bước 3: Nhập Thời hạn thực hiện (ngày), chọn Mốc tính thời hạn'])
img('03_thong_tin_cac_ben', 'Màn hình Lập hợp đồng — Thông tin hợp đồng, Các bên ký kết')
step(['Bước 4: Bên A: chọn Tài khoản ngân hàng, Người ký, Chức danh người ký'])
step(['Bước 5: Bên B: kiểm tra Người đại diện; cần tài khoản ngân hàng của khách mà chưa có thì bấm ', ic('btn_them_tk_kh')])

# ------------------------------------------------------------------ PHẦN 4
phan('LẬP HỢP ĐỒNG — CHI TIẾT HỢP ĐỒNG VÀ KHUYẾN MẠI')
dk('hàng hoá giữ nguyên theo báo giá, chỉ nhập Vượt trội và Giảm giá ở dòng hàng cha.')
step(['Bước 1: Chọn tab ', ic('tab_chi_tiet'), ', kiểm tra hàng hoá, dịch vụ, chi phí và khối Tổng hợp thanh toán'])
img('04_tab_chi_tiet', 'Tab Chi tiết hợp đồng')
step(['Bước 2: Nhập Vượt trội/đv, GG (%) hoặc Giảm giá ở dòng cha nếu có'])
step(['Bước 3: Chọn tab ', ic('tab_khuyen_mai'), ', bấm ', ic('btn_them_chuong_trinh'), ' nếu áp dụng chương trình khuyến mại'])

# ------------------------------------------------------------------ PHẦN 5
phan('LẬP HỢP ĐỒNG — THỰC HIỆN')
dk('mỗi phòng thực hiện phải đủ 100% đóng góp mới gửi duyệt được.')
step(['Bước 1: Chọn tab ', ic('tab_thuc_hien')])
img('05_tab_thuc_hien', 'Tab Thực hiện')
step(['Bước 2: Kiểm tra Phòng ban chính, chọn Nhân viên và nhập % đóng góp'])
sub(['Hoặc bấm ', ic('btn_them_nhan_vien'), ' để thêm nhân viên cùng phòng'])
sub(['Hoặc bấm ', ic('btn_them_phong_ho_tro'), ' để thêm phòng hỗ trợ'])

# ------------------------------------------------------------------ PHẦN 6
phan('LẬP HỢP ĐỒNG — GIAO HÀNG')
dk('bắt buộc chọn Lắp đặt, nhập Số ngày cảnh báo giao hàng, có ít nhất 1 đợt giao và mọi dòng hàng cha được xếp đủ số lượng hợp đồng vào các đợt.')
step(['Bước 1: Chọn tab ', ic('tab_giao_hang'), ', nhập Địa chỉ giao hàng, chọn Lắp đặt Có / Không'])
step(['Bước 2: Nhập Số ngày cảnh báo giao hàng'])
step(['Bước 3: Bấm ', ic('btn_them_dot_giao'), ', hệ thống mở cửa sổ "Thêm đợt giao"'])
img('06_them_dot_giao', 'Cửa sổ Thêm đợt giao')
step(['Bước 4: Chọn Ngày cụ thể hoặc Khoảng ngày, chọn Ngày giao, nhập Ghi chú'])
step(['Bước 5: Tích hàng giao trong đợt, sửa SL đợt này nếu giao nhiều đợt'])
step(['Bước 6: Bấm ', ic('btn_luu_dot')])
sub(['Hoặc bấm ', ic('btn_huy_popup'), ' để không lưu đợt'])
step(['Bước 7: Kiểm tra bảng Phân bổ số lượng: cột Còn thiếu phải bằng 0'])

# ------------------------------------------------------------------ PHẦN 7
phan('LẬP HỢP ĐỒNG — ĐIỀU KHOẢN THANH TOÁN')
dk('mỗi lần thanh toán phải có Thanh toán, % thanh toán, Điều kiện thanh toán và Số ngày (điều kiện giao hàng thì chọn Đợt giao); tổng các lần bằng giá trị hợp đồng. Từ 2 lần trở lên: lần 1 tính theo ngày ký hoặc ngày hiệu lực, lần cuối là Bàn giao nghiệm thu.')
step(['Bước 1: Chọn tab ', ic('tab_dieu_khoan_tt')])
step(['Bước 2: Chọn Thanh toán (Tạm ứng / Đặt cọc / Thanh toán), nhập % thanh toán'])
step(['Bước 3: Chọn Điều kiện thanh toán, nhập Số ngày'])
img('08_tab_dieu_khoan_tt', 'Tab Điều khoản thanh toán')
step(['Bước 4: Bấm ', ic('btn_them_dot_tt'), ' nếu chia nhiều lần thanh toán'])

# ------------------------------------------------------------------ PHẦN 8
phan('LẬP HỢP ĐỒNG — MẪU IN VÀ ĐÍNH KÈM')
dk('bắt buộc chọn Mẫu hợp đồng khi Gửi duyệt. Sửa lời văn mẫu in thì hợp đồng phải qua thêm bước Pháp chế duyệt.')
step(['Bước 1: Chọn tab ', ic('tab_mau_in'), ', chọn Mẫu hợp đồng'])
img('09_tab_mau_in', 'Tab Mẫu in')
step(['Bước 2: Kiểm tra bản xem trước theo từng trang'])
sub(['Hoặc bấm ', ic('btn_sua_mau_in'), ' để sửa lời văn (hệ thống hỏi xác nhận vì phải qua Pháp chế)'])
step(['Bước 3: Chọn tab ', ic('tab_dinh_kem'), ' để tải tài liệu kèm theo (sau khi đã lưu hợp đồng)'])

# ------------------------------------------------------------------ PHẦN 9
phan('LƯU NHÁP HỢP ĐỒNG')
step(['Bước 1: Bấm ', ic('btn_luu_nhap'), ' ở cuối màn Lập hợp đồng'])
step(['Bước 2: Hệ thống sinh mã hợp đồng, hợp đồng ở trạng thái Đang tạo'])
img('10_chi_tiet_dang_tao', 'Màn hình chi tiết hợp đồng Đang tạo')
sub(['Hoặc bấm ', ic('btn_gui_duyet'), ' để lưu và gửi duyệt luôn (PHẦN 10)'])
sub(['Hoặc bấm ', ic('btn_quay_lai'), ' để thoát không lưu'])

# ------------------------------------------------------------------ PHẦN 10
phan('GỬI DUYỆT HỢP ĐỒNG')
dk('chỉ người lập; hợp đồng Đang tạo hoặc Không duyệt; đủ các điều kiện ở PHẦN 3 → PHẦN 8. Thiếu điều kiện nào hệ thống báo đỏ tất cả các ô thiếu cùng lúc.')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_gui_duyet_ct'), ', hệ thống mở cửa sổ "Gửi duyệt hợp đồng"'])
img('12_gui_duyet', 'Cửa sổ Gửi duyệt hợp đồng')
step(['Bước 3: Nhập Ghi chú cho người duyệt (không bắt buộc)'])
step(['Bước 4: Bấm ', ic('btn_gui_duyet_popup'), ', hợp đồng chuyển Chờ TP duyệt, trưởng phòng nhận thông báo'])
sub(['Hoặc bấm ', ic('btn_huy_popup'), ' để không gửi'])
step(['Bước 5: Theo dõi kết quả ở cột Trạng thái của danh sách: Chờ TP duyệt → (Chờ pháp chế duyệt / Chờ BGĐ duyệt) → Chờ KH ký, hoặc Không duyệt'])

# ------------------------------------------------------------------ PHẦN 11
phan('SỬA VÀ GỬI DUYỆT LẠI KHI BỊ TỪ CHỐI')
dk('hợp đồng ở trạng thái Không duyệt; lý do từ chối hiện ở dòng đỏ đầu màn chi tiết.')
step(MO_HD)
img('15_khong_duyet', 'Màn hình chi tiết hợp đồng Không duyệt')
step(['Bước 2: Đọc lý do từ chối, bấm ', ic('btn_sua')])
step(['Bước 3: Sửa nội dung theo lý do (quy tắc nhập như PHẦN 3 → PHẦN 8)'])
step(['Bước 4: Bấm ', ic('btn_gui_duyet_lai_sua'), ', nhập ghi chú rồi bấm ', ic('btn_gui_duyet_lai'), ' trong cửa sổ "Gửi duyệt lại hợp đồng"'])
sub(['Hoặc bấm ', ic('btn_luu_nhap'), ' để lưu, gửi duyệt lại sau bằng ', ic('btn_gui_duyet_lai'), ' ở màn chi tiết'])
step(['Bước 5: Hợp đồng chạy lại từ bước Chờ TP duyệt'])

# ------------------------------------------------------------------ PHẦN 12
phan('XÓA HỢP ĐỒNG')
dk('chỉ người lập; hợp đồng Đang tạo hoặc Không duyệt. Xóa xong báo giá được chọn lại để lập hợp đồng khác.')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_xoa'), ', hệ thống hiện hộp xác nhận "Xác nhận xóa"'])
img('11_xoa_xac_nhan', 'Hộp xác nhận xóa hợp đồng')
step(['Bước 3: Bấm ', ic('btn_confirm_xoa'), ' để xác nhận'])
sub(['Hoặc bấm ', ic('btn_huy_confirm'), ' nếu bấm nhầm'])

# ------------------------------------------------------------------ PHẦN 13
phan('XÁC NHẬN KHÁCH HÀNG ĐÃ KÝ')
dk('chỉ người lập; hợp đồng ở trạng thái Chờ KH ký.')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_kh_da_ky'), ', hệ thống mở cửa sổ "Xác nhận khách hàng đã ký"'])
img('19_kh_da_ky', 'Cửa sổ Xác nhận khách hàng đã ký')
step(['Bước 3: Chọn Ngày ký, tải lên File hợp đồng đã ký (PDF, ảnh, Word — tối đa 20MB)'])
step(['Bước 4: Bấm ', ic('btn_xac_nhan'), ', hợp đồng chuyển Có hiệu lực khi đủ điều kiện hiệu lực và tới ngày hiệu lực'])
sub(['Hoặc bấm ', ic('btn_huy_popup'), ' để không xác nhận'])

# ------------------------------------------------------------------ PHẦN 14
phan('LẬP YÊU CẦU XUẤT HÀNG TỪ HỢP ĐỒNG')
dk('chỉ người lập hợp đồng; hợp đồng Có hiệu lực hoặc Đang thực hiện; còn hàng chưa yêu cầu đủ. Số lượng xuất không vượt số Còn lại.')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_yeu_cau_xuat_hang'), ', hệ thống mở màn "Tạo yêu cầu xuất hàng" đã điền sẵn Loại yêu cầu Xuất bán hợp đồng, hợp đồng và khách hàng'])
img('25_tao_ycxh', 'Màn hình Tạo yêu cầu xuất hàng')
step(['Bước 3: Chọn Hình thức xuất ', ic('o_hinh_thuc_xuat'), ', Kho xuất (khi Qua kho), Vận chuyển, Cần lắp đặt'])
step(['Bước 4: Tích dòng hàng cần xuất, nhập SL xuất'])
sub(['Hoặc bấm ', ic('btn_them_ghi_chu'), ' để ghi chú, ', ic('btn_them_tai_lieu'), ' để đính kèm tài liệu'])
step(['Bước 5: Bấm ', ic('btn_luu_va_gui_duyet'), ' để gửi kho xử lý'])
sub(['Nếu hợp đồng chưa đủ mốc thời gian thực hiện, hệ thống hỏi xác nhận; đồng ý thì yêu cầu qua Trưởng phòng → Ban giám đốc duyệt trước'])
sub(['Hoặc bấm ', ic('btn_luu_nhap_yc'), ' để lưu nháp, ', ic('btn_luu_va_tiep_tuc'), ' để lưu và lập tiếp'])
step(['Bước 6: Theo dõi tiến độ xuất ở tab ', ic('tab_xuat_hang'), ' của hợp đồng'])

# ------------------------------------------------------------------ PHẦN 15
phan('IN HỢP ĐỒNG')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_in'), ', hệ thống mở cửa sổ "In hợp đồng"'])
step(['Bước 3: Chọn Chế độ in (In hợp đồng / phụ lục hàng hoá mẫu 1, mẫu 2 / biên bản giao nhận), chọn bảng hàng hoá Tổng hợp hoặc Chi tiết theo nhóm'])
step(['Bước 4: Bấm ', ic('btn_in_popup'), ', hệ thống hiện bản xem trước'])
img('22_ban_in', 'Bản xem trước hợp đồng')
step(['Bước 5: Bấm ', ic('btn_in_preview'), ' để mở hộp thoại in của trình duyệt'])
sub(['Hoặc bấm ', ic('btn_dong'), ' ở cửa sổ chọn chế độ để không in'])

# ------------------------------------------------------------------ PHẦN 16
phan('XEM LỊCH SỬ HỢP ĐỒNG')
step(MO_HD)
step(['Bước 2: Bấm ', ic('btn_lich_su'), ', hệ thống mở cửa sổ "Lịch sử hợp đồng"'])
img('23_lich_su', 'Cửa sổ Lịch sử hợp đồng')
step(['Bước 3: Xem từng lần thay đổi: thời gian, người thực hiện, trạng thái trước → sau, ghi chú'])
step(['Bước 4: Bấm ', ic('btn_dong'), ' để đóng'])

w.rebuild_toc(levels=(1, 2))
w.save(OUT)
print('saved', OUT)
if '--no-word' not in sys.argv:
    print(finalize(OUT))
