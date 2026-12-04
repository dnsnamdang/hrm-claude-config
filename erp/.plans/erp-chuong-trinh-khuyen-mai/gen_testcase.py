# -*- coding: utf-8 -*-
"""Testcase màn ERP gốc "Quản lý chương trình khuyến mại" — CHỈ phần khai báo CTKM (danh sách, thêm, sửa, Duyệt,
gia hạn, tạm dừng / tiếp tục, sao chép, xem, in, phân quyền). Không gồm phần áp dụng KM vào báo giá / hợp đồng.

Chạy: python gen_testcase.py  ra "testcase - Chuong trinh khuyen mai (khai bao).xlsx"
Nguồn: TanPhatDev origin/gop_db — Sale\\NewComboCategoryController, Model\\Sale\\ComboCategory, view sale/new_combo_categories/*,
partials/classes/sale/Combo*. Khảo sát: hrm/.plans/gop-db/khai-bao-ctkm/khao-sat.md (04/12/2026).
Lỗi có sẵn của màn ghi thẳng trong Expected ("Lưu ý: hiện tại …") để QA đánh Failed — không sửa code màn này.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "hrm", ".claude", "skills", "testcase-documenter", "assets")))
from tc_chuan import build_chuan  # noqa: E402

MENU = "Vào Kinh doanh > Kế toán > Quản lý giá - CTKM > nhóm Giá bán > bấm Chương trình khuyến mại"
MENU2 = "Vào Kinh doanh > Thông báo > bấm Chương trình khuyến mại"
THEM = "1. " + MENU + "\n2. Bấm Thêm mới"


def menu_dong(ctkm, muc):
    return "1. " + MENU + "\n2. Ở dòng " + ctkm + " bấm nút bánh răng, chọn " + muc


DATA = ("Dữ liệu mẫu dùng chung:\n"
        "- Tài khoản A: có quyền \"Quản lý khuyến mại\"; tài khoản B: có quyền đó nhưng KHÔNG phải người tạo; tài khoản C: không có quyền\n"
        "- CTKM-NHAP (A tạo, Chưa duyệt, Kích hoạt), CTKM-DUYET (A tạo, Đã duyệt, Kích hoạt, Từ ngày 01/12/2026, Đến ngày 31/12/2026)\n"
        "- 2 mặt hàng bán (Hàng X, Hàng Y), 2 mặt hàng tặng (Quà P, Quà Q), file mẫu quyet-dinh.pdf")

DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     "Khai báo chương trình khuyến mại (CTKM) tặng hàng: tên, thời gian, phạm vi áp dụng (công ty, nhóm khách hàng, phòng ban), "
     "các mã khuyến mại (hàng mua + mốc số lượng + hàng tặng) và nhóm hàng tặng theo CTKM. CTKM đã duyệt và đang Kích hoạt mới được "
     "dùng ở báo giá / hợp đồng (phần áp dụng không thuộc bộ testcase này)."),
    ("2. Đối tượng được tính / hiển thị",
     "- Danh sách hiện MỌI CTKM, của mọi người tạo, mọi công ty (không lọc theo quyền).\n"
     "- Trạng thái: Kích hoạt / Chưa áp dụng (sau khi Tạm dừng cũng hiện \"Chưa áp dụng\").\n"
     "- Duyệt: Đã duyệt / Chưa duyệt."),
    ("3. Đối tượng bị ẩn / không tính",
     "- Không có chức năng Xóa CTKM.\n- Không có Xuất Excel, Import.\n- Không có lịch sử thay đổi."),
    ("4. Bộ lọc thời gian áp dụng cho",
     "Danh sách không có ô lọc ngày. Ô lọc: Tên (gõ), Trạng thái, Duyệt, Người tạo (chọn) ở hàng lọc ngay dưới tiêu đề cột. Mặc định mới tạo lên đầu."),
    ("5. Cấu trúc dữ liệu / cây phân cấp",
     "- CTKM > Mã khuyến mại (ít nhất 1; loại Đơn lẻ hoặc Combo) > A. Hàng bán (ít nhất 1) + B. Mốc \"Số lượng hàng mua\" (ít nhất 1) > nhóm hàng tặng "
     "> các phương án \"Hoặc\" > các hàng tặng \"Và\".\n"
     "- Hàng tặng theo CTKM (tùy chọn): tên nhóm + chọn các mã khuyến mại áp dụng + mốc / Hoặc / Và như trên.\n"
     "- Mã khuyến mại tự sinh dạng CTKM-xxxxx."),
    ("6. Quy tắc cộng dồn / deduplicate",
     "- Tên mã khuyến mại không được trùng mã đã có (khi tạo mới).\n"
     "- Trong 1 mã khuyến mại / 1 phương án, cùng 1 hàng hóa chỉ chọn 1 lần (\"Hàng hóa đã được chọn\").\n"
     "- Sửa CTKM = thay toàn bộ cây mã khuyến mại bằng nội dung mới."),
    ("7. Phân quyền cấp",
     "- Xem danh sách, xem chi tiết, In, Sao chép (mở form): không cần quyền.\n"
     "- Thêm mới, Lưu, Duyệt: quyền \"Quản lý khuyến mại\".\n"
     "- Sửa: chỉ người tạo + có quyền + CTKM Chưa duyệt. Gia hạn: người tạo + có quyền (kể cả chưa duyệt). "
     "Tạm dừng / Tiếp tục: người tạo + có quyền + CTKM Đã duyệt.\n"
     "- Duyệt là TỰ DUYỆT bằng nút Duyệt trên form (1 cấp), không có người duyệt riêng."),
    ("8. Cách tính các ô thống kê",
     "Không áp dụng — màn không có ô tổng / thống kê. SL giới hạn chỉ lưu, không trừ khi dùng."),
    ("9. Ghi chú đọc bảng",
     "- Lưu ý: bấm Duyệt (tạo hoặc sửa) bắt buộc có File đính kèm (pdf, png, jpg, jpeg); bấm Lưu thì không bắt buộc.\n"
     "- Lưu ý: Đã duyệt thì KHÔNG sửa được nữa (mục Sửa biến mất) — chỉ Gia hạn / Tạm dừng / Tiếp tục.\n"
     "- Lưu ý: Từ ngày khi tạo mới phải từ hôm nay trở đi; khi sửa chỉ ép điều kiện này nếu Từ ngày cũ còn ở tương lai.\n"
     "- Lưu ý: các ca có câu \"hiện tại …, ghi Failed\" là lỗi có sẵn của màn đã xác minh trong mã nguồn — QA ghi Failed, không phải lỗi dữ liệu.\n"
     "- " + DATA.replace("\n", "\n  ")),
]


class G:
    def __init__(self):
        self.sections = []

    def sec(self, title):
        self.cur = []
        self.sections.append((None, title, self.cur))

    def tc(self, func, prio, pre, steps, data, exp):
        self.cur.append((len(self.cur) + 1, func, prio, pre, steps, data, exp))


g = G()

# ---------------------------------------------------------------- I
g.sec("HIỂN THỊ TRANG & TRUY CẬP")
g.tc("Mở màn từ nhóm Quản lý giá - CTKM", "P0", "Đăng nhập tài khoản bất kỳ.",
     "1. " + MENU, "—",
     "- Tiêu đề trang \"Quản lý chương trình khuyến mại\"\n- Có nút Thêm mới và bảng danh sách CTKM")
g.tc("Mở màn từ nhóm Thông báo", "P1", "Đăng nhập tài khoản bất kỳ.",
     "1. " + MENU2, "—",
     "- Mở đúng màn \"Quản lý chương trình khuyến mại\", cùng dữ liệu như lối vào kia")
g.tc("Đủ cột danh sách", "P0", "Có sẵn CTKM.",
     "1. " + MENU + "\n2. Đọc tiêu đề cột", "—",
     "- Cột: STT, Tên, Từ ngày, Đến ngày, Trạng thái, Duyệt, Người tạo, Ngày tạo, Hành động")
g.tc("Giá trị cột hiển thị đúng", "P0", DATA,
     "1. " + MENU + "\n2. Đọc dòng CTKM-DUYET", "—",
     "- Từ ngày 01/12/2026, Đến ngày 31/12/2026 (dd/mm/yyyy)\n- Trạng thái \"Kích hoạt\", Duyệt \"Đã duyệt\"\n- Người tạo = tên tài khoản A")
g.tc("Mới tạo lên đầu", "P1", "Vừa tạo CTKM mới.",
     "1. " + MENU, "—",
     "- CTKM vừa tạo nằm dòng đầu (sắp theo Ngày tạo mới nhất)")
g.tc("Thấy CTKM của người khác", "P1", "Tài khoản B, CTKM-DUYET do A tạo.",
     "1. Đăng nhập B\n2. " + MENU, "—",
     "- B thấy CTKM-DUYET (danh sách không giới hạn theo người tạo / công ty)")
g.tc("Bấm tên mở xem chi tiết", "P1", DATA,
     "1. " + MENU + "\n2. Bấm tên CTKM-DUYET", "—",
     "- Mở màn xem chi tiết CTKM-DUYET, không sửa được")
g.tc("Nút hành động theo trạng thái", "P0", DATA,
     "1. Đăng nhập A\n2. " + MENU + "\n3. Bấm bánh răng ở CTKM-NHAP rồi ở CTKM-DUYET", "—",
     "- CTKM-NHAP: Sửa, Gia hạn, Sao chép, In (KHÔNG có Tạm dừng)\n- CTKM-DUYET: Gia hạn, Tạm dừng, Sao chép, In (KHÔNG có Sửa)")
g.tc("Phân trang", "P2", "Có hơn 10 CTKM.",
     "1. " + MENU + "\n2. Chuyển sang trang 2, đổi số dòng mỗi trang", "—",
     "- STT nối tiếp trang trước\n- Đổi số dòng thì danh sách hiện đúng số dòng")

# ---------------------------------------------------------------- II
g.sec("TÌM KIẾM & LỌC DANH SÁCH")
g.tc("Lọc theo Tên (một phần)", "P0", "Có CTKM tên \"Khuyến mại Tết 2027\".",
     "1. " + MENU + "\n2. Gõ \"tết\" ở ô lọc cột Tên", "Tên: tết",
     "- Danh sách chỉ còn CTKM có tên chứa \"tết\", không phân biệt hoa thường")
g.tc("Lọc tên không tồn tại", "P2", "—",
     "1. Gõ \"zzzz\" ở ô lọc Tên", "Tên: zzzz",
     "- Bảng báo không có dữ liệu, không lỗi")
g.tc("Lọc theo Trạng thái", "P1", "Có CTKM Kích hoạt và Chưa áp dụng.",
     "1. Ô lọc cột Trạng thái chọn Chưa áp dụng", "Trạng thái: Chưa áp dụng",
     "- Chỉ còn CTKM có Trạng thái \"Chưa áp dụng\"")
g.tc("Lọc theo Duyệt = Chưa duyệt", "P0", DATA,
     "1. Ô lọc cột Duyệt chọn Chưa duyệt", "Duyệt: Chưa duyệt",
     "- Chỉ còn CTKM \"Chưa duyệt\" (có CTKM-NHAP), không có CTKM-DUYET")
g.tc("Lọc theo Duyệt = Đã duyệt", "P1", DATA,
     "1. Ô lọc cột Duyệt chọn Đã duyệt", "Duyệt: Đã duyệt",
     "- Chỉ còn CTKM \"Đã duyệt\"")
g.tc("Lọc theo Người tạo", "P1", DATA,
     "1. Ô lọc cột Người tạo chọn tài khoản A", "Người tạo: A",
     "- Chỉ còn CTKM do A tạo")
g.tc("Kết hợp nhiều ô lọc và Làm mới", "P2", DATA,
     "1. Lọc Duyệt = Đã duyệt + Người tạo = A\n2. Bấm nút Làm mới (biểu tượng xoay)", "—",
     "- Bước 1 ra CTKM thỏa cả 2 điều kiện\n- Bước 2 xoá mọi ô lọc, hiện lại toàn bộ")

# ---------------------------------------------------------------- III
g.sec("THÊM MỚI")
g.tc("Form tạo mới đủ khối và giá trị mặc định", "P0", "Tài khoản A.",
     THEM, "—",
     "- Tab \"Thông tin khuyến mại\": Tên chương trình, Từ ngày, Đến ngày, Trạng thái (mặc định Kích hoạt), Ghi chú, File đính kèm\n"
     "- Tab \"Phạm vi áp dụng\": Toàn hệ thống / Công ty; Toàn bộ khách hàng / Nhóm khách hàng; Toàn bộ nhân viên / Phòng ban\n"
     "- Nút Thêm mã khuyến mãi, Thêm hàng tặng; cuối trang Lưu, Duyệt, Hủy")
g.tc("Lưu CTKM hợp lệ (chưa duyệt)", "P0", DATA,
     THEM + "\n3. Nhập Tên, Từ ngày, Đến ngày\n4. Thêm 1 mã khuyến mãi Đơn lẻ: Hàng X (SL giới hạn 100), mốc 10, tặng Quà P SL 1 (SL giới hạn 100)\n5. Bấm Lưu",
     "Tên chương trình: KM test 01\nTừ ngày: hôm nay\nĐến ngày: hôm nay + 30",
     "- Báo \"Tạo thành công!\", về danh sách\n- Dòng mới: Duyệt \"Chưa duyệt\", Trạng thái \"Kích hoạt\"\n- Mã khuyến mại sinh dạng CTKM-xxxxx")
g.tc("Bỏ trống ô bắt buộc tab Thông tin", "P0", "—",
     THEM + "\n3. Để trống Tên, Từ ngày, Đến ngày; có 1 mã khuyến mãi hợp lệ\n4. Bấm Lưu", "—",
     "- Báo \"Tạo thất bại!\"\n- Dưới Tên, Từ ngày, Đến ngày báo đỏ \"Bắt buộc phải nhập\"\n- Tab Thông tin khuyến mại có biểu tượng cảnh báo")
g.tc("Tên chương trình vượt 255 ký tự", "P2", "—",
     THEM + "\n3. Nhập Tên 256 ký tự, còn lại hợp lệ\n4. Bấm Lưu", "Tên: 256 ký tự",
     "- Không lưu, dưới Tên báo \"Nhập tối đa 255 ký tự\"")
g.tc("Từ ngày trước hôm nay bị chặn", "P0", "—",
     THEM + "\n3. Từ ngày = hôm qua, còn lại hợp lệ\n4. Bấm Lưu", "Từ ngày: hôm qua",
     "- Không lưu, dưới Từ ngày báo \"Không hợp lệ\"")
g.tc("Đến ngày trước Từ ngày bị chặn", "P0", "—",
     THEM + "\n3. Từ ngày 10/12/2026, Đến ngày 05/12/2026\n4. Bấm Lưu", "Từ ngày: 10/12/2026\nĐến ngày: 05/12/2026",
     "- Không lưu, dưới Đến ngày báo \"Phải kết thúc sau ngày bắt đầu\"")
g.tc("Phạm vi Công ty nhưng không chọn công ty", "P0", "—",
     THEM + "\n3. Tab Phạm vi áp dụng chọn Công ty, không chọn công ty nào\n4. Bấm Lưu", "Phạm vi: Công ty (trống)",
     "- Không lưu, báo \"Tạo thất bại!\", tab Phạm vi áp dụng có biểu tượng cảnh báo\n- Dưới ô Công ty báo đỏ \"Bắt buộc phải chọn\"\n"
     "- Lưu ý: hiện tại KHÔNG có chữ đỏ dưới ô (lỗi trả về không khớp ô), người dùng không biết sai ở đâu, ghi Failed")
g.tc("Nhóm khách hàng / Phòng ban chọn kiểu một phần nhưng để trống", "P1", "—",
     THEM + "\n3. Chọn Nhóm khách hàng và Phòng ban nhưng không chọn giá trị\n4. Bấm Lưu", "—",
     "- Không lưu, báo đỏ \"Bắt buộc phải chọn\" dưới 2 ô\n- Lưu ý: hiện tại chỉ có biểu tượng cảnh báo ở tab, không có chữ đỏ dưới ô, ghi Failed")
g.tc("Phòng ban lọc theo công ty đã chọn", "P2", "—",
     THEM + "\n3. Phạm vi chọn Công ty = 1 công ty\n4. Người bán chọn Phòng ban, mở danh sách", "—",
     "- Danh sách phòng ban chỉ gồm phòng của công ty đã chọn")
g.tc("Phải có ít nhất 1 mã khuyến mãi", "P1", "—",
     THEM + "\n3. Nhập Thông tin hợp lệ, không thêm mã khuyến mãi nào\n4. Bấm Lưu", "—",
     "- Không lưu, báo \"Tạo thất bại!\"")
g.tc("Tên mã khuyến mại trùng mã đã có", "P0", "Đã có mã khuyến mại tên \"Mua X tặng P\".",
     THEM + "\n3. Thêm mã khuyến mãi tên \"Mua X tặng P\", còn lại hợp lệ\n4. Bấm Lưu", "Tên mã khuyến mại: Mua X tặng P",
     "- Không lưu, dưới Tên mã khuyến mại báo \"Đã tồn tại\"")
g.tc("Combo bắt buộc Số lượng mua", "P1", "—",
     THEM + "\n3. Mã khuyến mãi Loại = Combo, thêm Hàng X để trống Số lượng mua\n4. Bấm Lưu", "Loại: Combo",
     "- Không lưu, ô Số lượng mua báo lỗi")
g.tc("SL giới hạn hàng bán phải từ 1", "P1", "—",
     THEM + "\n3. Hàng X nhập SL giới hạn 0\n4. Bấm Lưu", "SL giới hạn: 0",
     "- Không lưu, ô SL giới hạn báo lỗi")
g.tc("Chọn trùng hàng trong 1 mã khuyến mãi", "P1", "—",
     THEM + "\n3. Ở 1 mã khuyến mãi chọn Hàng X 2 lần", "—",
     "- Lần 2 báo \"Hàng hóa đã được chọn\", không thêm dòng trùng")
g.tc("Mốc số lượng hàng mua ngoài 1–999999", "P1", "—",
     THEM + "\n3. Mốc Số lượng hàng mua nhập 0 (lần 2 nhập 1000000)\n4. Bấm Lưu", "Mốc: 0 / 1000000",
     "- Không lưu, ô mốc báo \"Không hợp lệ\"")
g.tc("Mốc phải có hàng tặng", "P1", "—",
     THEM + "\n3. Thêm mốc 10 nhưng không chọn hàng tặng nào\n4. Bấm Lưu", "—",
     "- Không lưu, báo \"Bắt buộc phải nhập\" ở phần hàng tặng của mốc")
g.tc("Nhiều phương án Hoặc và nhiều hàng Và", "P1", DATA,
     THEM + "\n3. Mốc 10: phương án 1 = Quà P SL 1 Và Quà Q SL 2; phương án 2 (Hoặc) = Quà Q SL 3\n4. Nhập đủ, bấm Lưu", "—",
     "- Lưu thành công\n- Mở xem chi tiết thấy đúng 2 phương án và số lượng từng hàng tặng")
g.tc("Thêm hàng tặng theo CTKM", "P1", DATA,
     THEM + "\n3. Có 2 mã khuyến mãi\n4. Bấm Thêm hàng tặng: Tên nhóm, chọn Các mã khuyến mại = cả 2 mã, mốc 20 tặng Quà Q\n5. Bấm Lưu", "Tên nhóm: Tặng thêm",
     "- Lưu thành công, xem chi tiết có nhóm \"Tặng thêm\" gắn đúng 2 mã")
g.tc("Hàng tặng theo CTKM thiếu Các mã khuyến mại", "P2", "—",
     THEM + "\n3. Thêm hàng tặng, không chọn mã khuyến mại nào\n4. Bấm Lưu", "—",
     "- Không lưu, báo \"Bắt buộc phải nhập\" ở ô Các mã khuyến mại")
g.tc("Bấm Duyệt khi chưa có file đính kèm", "P0", "—",
     THEM + "\n3. Nhập đủ, không đính kèm file\n4. Bấm Duyệt", "—",
     "- Không lưu, dưới File đính kèm báo \"Bắt buộc phải chọn\"")
g.tc("File đính kèm sai định dạng khi Duyệt", "P2", "—",
     THEM + "\n3. Đính kèm file .docx\n4. Bấm Duyệt", "File: quyet-dinh.docx",
     "- Không lưu, báo \"Không hợp lệ\" ở File đính kèm")
g.tc("Hủy ở màn tạo về danh sách", "P2", "—",
     THEM + "\n3. Nhập vài ô, bấm Hủy", "—",
     "- Về danh sách CTKM, không tạo bản ghi")
g.tc("Sao chép điền sẵn nội dung", "P0", DATA,
     menu_dong("CTKM-DUYET", "Sao chép"), "—",
     "- Mở màn tạo mới đã điền sẵn thông tin, phạm vi, mã khuyến mãi, hàng tặng của CTKM-DUYET")
g.tc("Sao chép rồi Lưu ngay bị trùng tên mã khuyến mại", "P1", DATA,
     menu_dong("CTKM-DUYET", "Sao chép") + "\n3. Chỉnh Từ ngày từ hôm nay, giữ nguyên tên mã khuyến mại\n4. Bấm Lưu", "—",
     "- Không lưu, dưới tên các mã khuyến mại báo \"Đã tồn tại\"\n- Đổi tên mã khuyến mại rồi Lưu thì tạo được CTKM mới, CTKM-DUYET không đổi")

# ---------------------------------------------------------------- IV
g.sec("CHỈNH SỬA")
g.tc("Mở Sửa điền đúng dữ liệu", "P0", DATA,
     "1. Đăng nhập A\n2. " + menu_dong("CTKM-NHAP", "Sửa")[3:], "—",
     "- Form điền đúng thông tin, phạm vi, toàn bộ mã khuyến mãi, mốc, hàng tặng như lúc tạo")
g.tc("Sửa và Lưu", "P0", DATA,
     "1. Mở Sửa CTKM-NHAP\n2. Đổi Tên, thêm 1 mã khuyến mãi mới, xoá 1 mã cũ\n3. Bấm Lưu", "Tên: KM test 01 (sửa)",
     "- Báo \"Sửa thành công!\", về danh sách\n- Xem chi tiết: tên mới, mã cũ đã xoá không còn, mã mới có mã CTKM-xxxxx")
g.tc("Sửa khi Từ ngày đã qua vẫn lưu được", "P1", "CTKM Chưa duyệt có Từ ngày = 01/11/2026 (đã qua).",
     "1. Mở Sửa CTKM đó, đổi Ghi chú\n2. Bấm Lưu", "—",
     "- Lưu thành công (không ép Từ ngày từ hôm nay khi Từ ngày cũ đã qua)")
g.tc("Sửa đặt tên mã khuyến mại trùng CTKM khác", "P1", "Đã có mã khuyến mại \"Mua X tặng P\" ở CTKM khác.",
     "1. Mở Sửa CTKM-NHAP\n2. Đổi tên 1 mã khuyến mại thành \"Mua X tặng P\"\n3. Bấm Lưu", "—",
     "- Không lưu, báo \"Đã tồn tại\" như khi tạo mới\n- Lưu ý: hiện tại khi SỬA không kiểm trùng, lưu được tên trùng, ghi Failed")
g.tc("Duyệt từ màn Sửa", "P0", DATA,
     "1. Mở Sửa CTKM-NHAP, đính kèm quyet-dinh.pdf\n2. Bấm Duyệt", "File: quyet-dinh.pdf",
     "- Báo \"Sửa thành công!\"\n- Danh sách: CTKM-NHAP chuyển \"Đã duyệt\", mục Sửa biến mất, có Tạm dừng")
g.tc("Nút Hủy ở màn Sửa về danh sách CTKM", "P1", DATA,
     "1. Mở Sửa CTKM-NHAP\n2. Bấm Hủy", "—",
     "- Về danh sách \"Quản lý chương trình khuyến mại\"\n- Lưu ý: hiện tại nút Hủy mở màn danh sách mã khuyến mại cũ (màn khác), ghi Failed")
g.tc("Gia hạn CTKM đã duyệt", "P0", DATA,
     menu_dong("CTKM-DUYET", "Gia hạn") + "\n3. Hạn mới 31/01/2027, chọn file quyet-dinh.pdf\n4. Bấm Gia hạn", "Hạn mới: 31/01/2027",
     "- Báo \"Gia hạn thành công!\", popup đóng\n- Cột Đến ngày = 31/01/2027, Duyệt vẫn \"Đã duyệt\" (không phải duyệt lại)")
g.tc("Gia hạn thiếu Hạn mới / file", "P1", DATA,
     menu_dong("CTKM-DUYET", "Gia hạn") + "\n3. Để trống Hạn mới và file\n4. Bấm Gia hạn", "—",
     "- Báo \"Gia hạn thất bại!\"\n- Hạn mới báo \"Bắt buộc phải nhập\", File đính kèm báo \"Bắt buộc phải chọn\"")
g.tc("Hạn mới trước Từ ngày bị chặn", "P1", DATA,
     menu_dong("CTKM-DUYET", "Gia hạn") + "\n3. Hạn mới 25/11/2026, có file\n4. Bấm Gia hạn", "Hạn mới: 25/11/2026",
     "- Không gia hạn, Hạn mới báo \"Không hợp lệ\"")
g.tc("Hạn mới sớm hơn Đến ngày hiện tại", "P2", DATA,
     menu_dong("CTKM-DUYET", "Gia hạn") + "\n3. Hạn mới 15/12/2026 (sớm hơn 31/12/2026), có file\n4. Bấm Gia hạn", "Hạn mới: 15/12/2026",
     "- Hệ thống cho phép: Đến ngày thành 15/12/2026 (chức năng Gia hạn dùng được để rút ngắn) — ghi nhận đúng hành vi hiện có")
g.tc("Gia hạn CTKM chưa duyệt", "P2", DATA,
     menu_dong("CTKM-NHAP", "Gia hạn") + "\n3. Nhập Hạn mới hợp lệ + file, bấm Gia hạn", "—",
     "- Gia hạn thành công, Duyệt vẫn \"Chưa duyệt\"")

# ---------------------------------------------------------------- V
g.sec("KHÓA / MỞ KHÓA (TẠM DỪNG / TIẾP TỤC)")
g.tc("Tạm dừng CTKM đã duyệt", "P0", DATA,
     menu_dong("CTKM-DUYET", "Tạm dừng"), "—",
     "- Báo \"Thao tác thành công!\"\n- Trạng thái chuyển \"Chưa áp dụng\", mục trong menu đổi thành Tiếp tục")
g.tc("Tiếp tục CTKM đang tạm dừng", "P0", "CTKM-DUYET đang Chưa áp dụng sau khi Tạm dừng.",
     menu_dong("CTKM-DUYET", "Tiếp tục"), "—",
     "- Báo \"Thao tác thành công!\", Trạng thái về \"Kích hoạt\"")
g.tc("Tạm dừng không hỏi xác nhận", "P2", DATA,
     menu_dong("CTKM-DUYET", "Tạm dừng"), "—",
     "- Thực hiện ngay, không có hộp xác nhận (hành vi hiện có)")

# ---------------------------------------------------------------- VI
g.sec("DUYỆT PHIẾU")
g.tc("Tạo mới và Duyệt ngay", "P0", DATA,
     THEM + "\n3. Nhập đủ, đính kèm quyet-dinh.pdf\n4. Bấm Duyệt", "—",
     "- Báo \"Tạo thành công!\"\n- Dòng mới \"Đã duyệt\" ngay (người tạo tự duyệt, không qua người khác)")
g.tc("Đã duyệt thì không sửa được nữa", "P0", DATA,
     "1. Đăng nhập A, mở bánh răng CTKM-DUYET", "—",
     "- Không có mục Sửa\n- Chỉ còn Gia hạn, Tạm dừng / Tiếp tục, Sao chép, In")
g.tc("File đính kèm khi Duyệt được lưu", "P1", "Vừa tạo + Duyệt có file quyet-dinh.pdf.",
     "1. Bấm tên CTKM vừa tạo", "—",
     "- Mục File đính kèm có quyet-dinh.pdf, bấm mở được file")

# ---------------------------------------------------------------- VII
g.sec("XEM CHI TIẾT CHƯƠNG TRÌNH KHUYẾN MẠI")
g.tc("Xem chi tiết đủ thông tin", "P0", DATA,
     "1. " + MENU + "\n2. Bấm tên CTKM-DUYET", "—",
     "- Hiện Tên chương trình, Từ ngày, Đến ngày, Trạng thái, Ghi chú, File đính kèm\n- Từng mã khuyến mại: hàng bán (Model, Mã hàng, ĐVT, SL giới hạn), mốc, hàng tặng\n- Không có ô nào sửa được")
g.tc("Xem chi tiết hàng tặng theo CTKM", "P2", "CTKM có nhóm hàng tặng theo CTKM.",
     "1. Bấm tên CTKM đó", "—",
     "- Hiện Tên nhóm, Các mã khuyến mại, mốc và hàng tặng của nhóm")

# ---------------------------------------------------------------- VIII
g.sec("IN PHIẾU")
g.tc("In CTKM", "P1", DATA,
     menu_dong("CTKM-DUYET", "In"), "—",
     "- Mở bản in khổ ngang theo mẫu in chương trình khuyến mại\n- Có tên chương trình, Từ ngày, Đến ngày và đúng các mã khuyến mại, hàng tặng như màn xem chi tiết")
g.tc("Người không có quyền vẫn In được", "P2", "Tài khoản C.",
     "1. Đăng nhập C\n2. " + menu_dong("CTKM-DUYET", "In")[3:], "—",
     "- In được (In không cần quyền)")

# ---------------------------------------------------------------- IX
g.sec("PHÂN QUYỀN")
g.tc("Không có quyền: chỉ Sao chép và In", "P0", "Tài khoản C không có quyền \"Quản lý khuyến mại\".",
     "1. Đăng nhập C\n2. " + MENU + "\n3. Mở bánh răng CTKM-NHAP và CTKM-DUYET", "—",
     "- Chỉ có Sao chép, In; không có Sửa, Gia hạn, Tạm dừng")
g.tc("Không có quyền bấm Thêm mới", "P0", "Tài khoản C.",
     "1. Đăng nhập C\n2. " + MENU + "\n3. Bấm Thêm mới", "—",
     "- Không vào được màn tạo (hệ thống chặn vì thiếu quyền)\n- Lưu ý: nút Thêm mới vẫn hiện với người không có quyền")
g.tc("Không có quyền Sao chép rồi Lưu", "P1", "Tài khoản C.",
     "1. Đăng nhập C, chọn Sao chép ở CTKM-DUYET", "—",
     "- Không mở được màn tạo / không lưu được (thiếu quyền \"Quản lý khuyến mại\")")
g.tc("Có quyền nhưng không phải người tạo", "P0", "Tài khoản B có quyền, CTKM-NHAP do A tạo.",
     "1. Đăng nhập B\n2. " + MENU + "\n3. Mở bánh răng CTKM-NHAP và CTKM-DUYET", "—",
     "- Không có Sửa, Gia hạn, Tạm dừng (chỉ người tạo)\n- Có Sao chép, In")
g.tc("Có quyền tạo CTKM mới", "P0", "Tài khoản B có quyền.",
     "1. Đăng nhập B\n2. Thêm mới CTKM hợp lệ, bấm Lưu", "—",
     "- Tạo thành công, B là Người tạo; B thấy Sửa ở CTKM của chính mình")
g.tc("Mở thẳng màn Sửa của người khác", "P1", "Tài khoản B, biết địa chỉ màn Sửa CTKM-NHAP của A.",
     "1. Đăng nhập B, dán địa chỉ màn Sửa CTKM-NHAP vào trình duyệt", "—",
     "- Hiện trang không tìm thấy, không sửa được")

SECTIONS = []
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
for i, (_, title, tcs) in enumerate(g.sections):
    SECTIONS.append((ROMAN[i], title, tcs))

if __name__ == "__main__":
    out = os.path.join(HERE, "testcase - Chuong trinh khuyen mai (khai bao).xlsx")
    build_chuan(output_file=out, sheet_name="Trang tính1",
                feature_name="Chương trình khuyến mại — khai báo",
                module_name="Chương trình khuyến mại",
                description_block=DESCRIPTION_BLOCK, sections=SECTIONS, loai="phieu")
    print("Ghi:", out)
