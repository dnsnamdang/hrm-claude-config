# -*- coding: utf-8 -*-
"""Testcase #12219 — Danh mục Phường/Xã: bổ sung trường Khu vực kinh doanh.

Chạy: python gen_testcase_12219.py  ra "testcase - Phường-Xã thêm Khu vực kinh doanh (#12219).xlsx"
Nguồn: code nhánh develop (api 35abd2784, client bf1c99c1f) — WardService, CreateWardRequest, WardModel.vue, wards/index.vue.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", ".claude", "skills", "testcase-documenter", "assets")))
from tc_chuan import build_chuan  # noqa: E402

MENU = "Vào phân hệ Danh mục > nhóm Địa lý > bấm Phường/Xã"
MENU_KV = "Vào phân hệ Danh mục > nhóm Địa lý > bấm Khu vực kinh doanh"

DATA = ("Dữ liệu mẫu dùng chung:\n"
        "- Tỉnh/TP Thành phố Hà Nội có 3 khu vực kinh doanh: \"Khu Bắc Hà Nội\" (Hoạt động), \"Khu Nam Hà Nội\" (Hoạt động), \"Khu Cũ Hà Nội\" (Khóa)\n"
        "- Tỉnh/TP Thành phố Hải Phòng có khu vực \"Trung tâm Hải Phòng\" (Hoạt động)\n"
        "- Phường Bạch Mai (Hà Nội) thuộc Khu Bắc Hà Nội; Phường Cửa Nam (Hà Nội) chưa thuộc khu vực nào; Phường Láng (Hà Nội) thuộc Khu Cũ Hà Nội (đã khóa)")

DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     "Bổ sung trường \"Khu vực kinh doanh\" cho danh mục Phường/Xã để biết mỗi phường/xã đang thuộc khu vực kinh doanh nào. "
     "Trường có mặt ở: lưới danh sách, cửa sổ Cấu hình cột hiển thị, cửa sổ Tạo / Sửa / Xem phường/xã, file mẫu và lưới xem trước của Import Excel, "
     "cửa sổ Chọn trường xuất file của Xuất Excel."),
    ("2. Đối tượng được tính / hiển thị",
     "- Ô chọn Khu vực kinh doanh trong cửa sổ Tạo / Sửa chỉ liệt kê khu vực ĐANG HOẠT ĐỘNG và CÙNG Tỉnh/TP với phường/xã.\n"
     "- Khu vực đang gắn với phường/xã mà đã bị Khóa vẫn hiện đúng tên ở cửa sổ Sửa / Xem (có biểu tượng ổ khóa trước tên), ở cột lưới và ở file xuất.\n"
     "- Cột Khu vực kinh doanh hiện mặc định, đứng ngay sau cột Tỉnh/TP."),
    ("3. Đối tượng bị ẩn / không tính",
     "- Khu vực đã Khóa mà phường/xã KHÔNG đang dùng: không có trong ô chọn.\n"
     "- Khu vực của Tỉnh/TP khác: không có trong ô chọn.\n"
     "- Phường/xã chưa thuộc khu vực nào: ô Khu vực kinh doanh để TRỐNG (không ghi dấu gạch hay chữ thay thế)."),
    ("4. Bộ lọc thời gian áp dụng cho",
     "Không áp dụng — thay đổi này không thêm bộ lọc. Không có ô lọc theo Khu vực kinh doanh trên màn Phường/Xã."),
    ("5. Cấu trúc dữ liệu / cây phân cấp",
     "- Khu vực kinh doanh thuộc đúng 1 Tỉnh/TP; một khu vực gồm nhiều phường/xã của tỉnh đó.\n"
     "- Mỗi phường/xã thuộc TỐI ĐA 1 khu vực kinh doanh, có thể chưa thuộc khu vực nào (trường không bắt buộc).\n"
     "- Màn Phường/Xã và màn Khu vực kinh doanh dùng CHUNG một dữ liệu gắn giữa phường/xã và khu vực: gắn/gỡ ở màn nào thì màn kia thấy ngay."),
    ("6. Quy tắc cộng dồn / deduplicate",
     "- Phường/xã đang thuộc khu vực A, chọn khu vực B rồi Lưu thì phường/xã CHUYỂN sang B (A giảm 1 phường/xã, B tăng 1), không thuộc cả hai.\n"
     "- Xóa trắng ô Khu vực kinh doanh rồi Lưu thì phường/xã bị gỡ khỏi khu vực cũ.\n"
     "- Đổi Tỉnh/TP trong cửa sổ Sửa thì ô Khu vực kinh doanh bị xóa trắng, danh sách chọn nạp lại theo tỉnh mới.\n"
     "- Xóa phường/xã thì phường/xã đó cũng biến mất khỏi khu vực kinh doanh đang chứa nó.\n"
     "- Import: tên khu vực tra theo cặp (Tỉnh/TP của dòng + tên khu vực), không phân biệt hoa/thường, bỏ khoảng trắng đầu/cuối."),
    ("7. Phân quyền cấp",
     "- Màn Phường/Xã (nhóm Địa lý) chưa gắn quyền: mọi tài khoản đã đăng nhập đều xem, thêm, sửa, import, xuất được — kể cả trường Khu vực kinh doanh.\n"
     "- Ô chọn Khu vực kinh doanh ở màn Phường/Xã KHÔNG đòi quyền \"Xem danh mục khu vực kinh doanh\" hay \"Quản lý danh mục khu vực kinh doanh\".\n"
     "- Hai quyền trên chỉ cần khi mở màn Khu vực kinh doanh để đối chiếu số liệu (nhóm Ràng buộc)."),
    ("8. Cách tính các ô thống kê",
     "- Cột \"Số phường/xã\" ở màn Khu vực kinh doanh = số phường/xã đang gắn với khu vực đó; dùng cột này để kiểm kết quả gắn/chuyển/gỡ từ màn Phường/Xã.\n"
     "- Tổng số bản ghi của màn Phường/Xã không đổi khi gắn/gỡ khu vực."),
    ("9. Ghi chú đọc bảng",
     "- Lưu ý: chưa chọn Tỉnh/TP thì ô Khu vực kinh doanh ghi \"Chọn Tỉnh/TP trước\" và không có lựa chọn nào — đây là thiết kế.\n"
     "- Lưu ý: chỉ đổi Khu vực kinh doanh (không đổi trường khác) vẫn là một lần cập nhật: cột Người cập nhật / Ngày cập nhật đổi theo và Lịch sử có dòng \"Khu vực kinh doanh\".\n"
     "- Lưu ý: ô chọn của file mẫu Import liệt kê tên khu vực đang hoạt động của MỌI tỉnh; hệ thống vẫn kiểm khu vực phải thuộc đúng Tỉnh/TP của dòng.\n"
     "- Lưu ý: cột Khu vực kinh doanh không sắp xếp được.\n"
     "- Câu thông báo trong testcase ghi NGUYÊN VĂN, sai một chữ cũng ghi Failed.\n"
     "- " + DATA.replace("\n", "\n  ")),
]


class G:
    """Gom case theo nhóm, tự đánh số."""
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
g.tc("Lưới có cột Khu vực kinh doanh ngay sau Tỉnh/TP", "P0",
     "Tài khoản chưa chỉnh cấu hình cột của màn Phường/Xã.",
     "1. Đăng nhập\n2. " + MENU + "\n3. Đọc tên các tiêu đề cột",
     "—",
     "- Có cột \"Khu vực kinh doanh\" hiện mặc định\n- Thứ tự: STT, Tên phường/xã, Mã số, Tỉnh/TP, Khu vực kinh doanh, ...")
g.tc("Phường/xã đã thuộc khu vực hiện đúng tên khu vực", "P0",
     DATA,
     "1. " + MENU + "\n2. Gõ \"Bạch Mai\" vào ô tìm kiếm\n3. Đọc cột Khu vực kinh doanh",
     "Phường Bạch Mai",
     "- Cột Khu vực kinh doanh hiện \"Khu Bắc Hà Nội\"")
g.tc("Phường/xã chưa thuộc khu vực nào thì ô để trống", "P0",
     DATA,
     "1. " + MENU + "\n2. Tìm Phường Cửa Nam\n3. Đọc cột Khu vực kinh doanh",
     "Phường Cửa Nam",
     "- Ô Khu vực kinh doanh TRỐNG\n- KHÔNG hiện dấu gạch, chữ \"Chưa xác định\" hay ký tự thay thế")
g.tc("Khu vực đã khóa vẫn hiện tên ở lưới", "P0",
     DATA,
     "1. " + MENU + "\n2. Tìm Phường Láng\n3. Đọc cột Khu vực kinh doanh",
     "Phường Láng",
     "- Cột hiện \"Khu Cũ Hà Nội\" đúng tên gốc\n- Lưu ý: KHÔNG được để trống chỉ vì khu vực đã khóa")
g.tc("Tên khu vực dài xuống dòng trong ô", "P2",
     "Có khu vực tên dài 80 ký tự đang gắn với 1 phường/xã.",
     "1. " + MENU + "\n2. Tìm phường/xã đó\n3. Quan sát ô Khu vực kinh doanh",
     "Tên khu vực 80 ký tự",
     "- Tên hiện đủ, tự xuống dòng trong ô\n- Không đè sang cột bên cạnh")
g.tc("Cột Khu vực kinh doanh không sắp xếp được", "P2",
     "Danh sách có nhiều trang.",
     "1. " + MENU + "\n2. Bấm vào tiêu đề cột Khu vực kinh doanh",
     "—",
     "- Tiêu đề cột không có biểu tượng sắp xếp\n- Bấm vào thì thứ tự dòng không đổi")
g.tc("Chuyển trang vẫn hiện đúng khu vực", "P1",
     "Danh sách có từ 2 trang; phường/xã ở trang 2 có thuộc khu vực.",
     "1. " + MENU + "\n2. Bấm sang trang 2\n3. Đối chiếu cột Khu vực kinh doanh với màn Khu vực kinh doanh",
     "—",
     "- Mỗi dòng trang 2 hiện đúng khu vực đang gắn\n- Dòng chưa gắn để trống")

# ---------------------------------------------------------------- II
g.sec("TÌM KIẾM & LỌC DANH SÁCH")
g.tc("Lọc theo Tỉnh/TP thì cột khu vực vẫn đúng", "P1",
     DATA,
     "1. " + MENU + "\n2. Mở Tìm kiếm nâng cao, chọn Tỉnh/TP = Thành phố Hải Phòng\n3. Đọc cột Khu vực kinh doanh",
     "Tỉnh/TP: Thành phố Hải Phòng",
     "- Chỉ còn phường/xã của Hải Phòng\n- Cột Khu vực kinh doanh chỉ có \"Trung tâm Hải Phòng\" hoặc để trống\n- KHÔNG xuất hiện khu vực của Hà Nội")
g.tc("Làm mới giữ đúng giá trị cột khu vực", "P2",
     "Đang lọc theo Tỉnh/TP Thành phố Hà Nội.",
     "1. Bấm Làm mới\n2. Tìm lại Phường Bạch Mai",
     "—",
     "- Bộ lọc được xóa\n- Phường Bạch Mai vẫn hiện \"Khu Bắc Hà Nội\"")

# ---------------------------------------------------------------- III
g.sec("THÊM MỚI")
g.tc("Cửa sổ Tạo có ô Khu vực kinh doanh không bắt buộc", "P0",
     "—",
     "1. " + MENU + "\n2. Bấm Tạo mới\n3. Quan sát các ô",
     "—",
     "- Cửa sổ \"Tạo phường/xã\" có ô \"Khu vực kinh doanh\" nằm sau ô Quận/Huyện, trước ô Trạng thái\n- Nhãn KHÔNG có dấu * bắt buộc")
g.tc("Chưa chọn Tỉnh/TP thì chưa chọn được khu vực", "P1",
     "Cửa sổ Tạo vừa mở, ô Tỉnh/TP trống.",
     "1. Bấm vào ô Khu vực kinh doanh",
     "—",
     "- Ô ghi \"Chọn Tỉnh/TP trước\"\n- Danh sách chọn rỗng")
g.tc("Chỉ liệt kê khu vực đang hoạt động của Tỉnh/TP đã chọn", "P0",
     DATA,
     "1. Bấm Tạo mới\n2. Chọn Tỉnh/TP = Thành phố Hà Nội\n3. Mở ô Khu vực kinh doanh",
     "Tỉnh/TP: Thành phố Hà Nội",
     "- Danh sách có đúng \"Khu Bắc Hà Nội\", \"Khu Nam Hà Nội\", xếp theo tên\n- KHÔNG có \"Khu Cũ Hà Nội\" (đã khóa)\n- KHÔNG có \"Trung tâm Hải Phòng\" (khác tỉnh)")
g.tc("Tỉnh/TP chưa có khu vực nào thì danh sách rỗng", "P2",
     "Tỉnh/TP Tỉnh Cao Bằng chưa có khu vực kinh doanh nào.",
     "1. Bấm Tạo mới\n2. Chọn Tỉnh/TP = Tỉnh Cao Bằng\n3. Mở ô Khu vực kinh doanh",
     "Tỉnh/TP: Tỉnh Cao Bằng",
     "- Danh sách chọn rỗng\n- Vẫn Lưu được khi để trống khu vực")
g.tc("Tạo phường/xã có chọn khu vực", "P0",
     DATA + "\n- Khu Nam Hà Nội đang có 40 phường/xã.",
     "1. Bấm Tạo mới\n2. Nhập đủ các ô bắt buộc, chọn Khu vực kinh doanh\n3. Bấm Lưu\n4. " + MENU_KV + ", đọc dòng Khu Nam Hà Nội",
     "Tên phường/xã: Phường Thử KV 01\nMã số: 99001\nTỉnh/TP: Thành phố Hà Nội\nQuận/Huyện: Quận Hai Bà Trưng\nKhu vực kinh doanh: Khu Nam Hà Nội",
     "- Báo \"Thêm mới thành công\", cửa sổ đóng\n- Dòng mới ở lưới Phường/Xã hiện cột Khu vực kinh doanh = \"Khu Nam Hà Nội\"\n- Màn Khu vực kinh doanh: Khu Nam Hà Nội có Số phường/xã = 41, mở ra thấy Phường Thử KV 01")
g.tc("Tạo phường/xã để trống khu vực", "P0",
     "—",
     "1. Bấm Tạo mới\n2. Nhập đủ các ô bắt buộc, KHÔNG chọn khu vực\n3. Bấm Lưu",
     "Tên phường/xã: Phường Thử KV 02\nMã số: 99002\nTỉnh/TP: Thành phố Hà Nội\nQuận/Huyện: Quận Hai Bà Trưng",
     "- Lưu thành công, không báo lỗi gì ở ô khu vực\n- Cột Khu vực kinh doanh của dòng mới để trống")
g.tc("Đổi Tỉnh/TP thì khu vực đã chọn bị xóa", "P0",
     DATA,
     "1. Bấm Tạo mới\n2. Chọn Tỉnh/TP = Thành phố Hà Nội, chọn khu vực Khu Bắc Hà Nội\n3. Đổi Tỉnh/TP sang Thành phố Hải Phòng\n4. Mở ô Khu vực kinh doanh",
     "Tỉnh/TP: Hà Nội sang Hải Phòng",
     "- Ô Khu vực kinh doanh trở về trống\n- Danh sách chọn chỉ còn \"Trung tâm Hải Phòng\"")
g.tc("Đổi Quận/Huyện không làm mất khu vực", "P1",
     DATA,
     "1. Bấm Tạo mới, chọn Tỉnh/TP = Thành phố Hà Nội, khu vực Khu Bắc Hà Nội\n2. Đổi Quận/Huyện sang quận khác cùng tỉnh",
     "Quận/Huyện: Quận Ba Đình sang Quận Đống Đa",
     "- Ô Khu vực kinh doanh vẫn giữ \"Khu Bắc Hà Nội\"")
g.tc("Bỏ chọn khu vực bằng nút x", "P2",
     "Cửa sổ Tạo đã chọn khu vực Khu Bắc Hà Nội.",
     "1. Bấm nút x trên ô Khu vực kinh doanh\n2. Bấm Lưu",
     "—",
     "- Ô trở về trống\n- Phường/xã được tạo mà không thuộc khu vực nào")
g.tc("Lưu và tiếp tục xóa trắng ô khu vực", "P1",
     DATA,
     "1. Bấm Tạo mới, nhập đủ ô, chọn khu vực Khu Bắc Hà Nội\n2. Bấm Lưu và tiếp tục\n3. Quan sát cửa sổ",
     "Tên phường/xã: Phường Thử KV 03\nKhu vực kinh doanh: Khu Bắc Hà Nội",
     "- Bản ghi được lưu kèm khu vực\n- Cửa sổ vẫn mở, ô Khu vực kinh doanh trống, danh sách chọn rỗng cho tới khi chọn lại Tỉnh/TP")
g.tc("Khu vực bị khóa trong lúc đang nhập thì bị chặn", "P1",
     DATA,
     "1. Tab 1: Bấm Tạo mới, chọn Tỉnh/TP Hà Nội, khu vực Khu Nam Hà Nội, CHƯA lưu\n2. Tab 2: vào màn Khu vực kinh doanh, Khóa Khu Nam Hà Nội\n3. Tab 1: bấm Lưu",
     "Khu vực kinh doanh: Khu Nam Hà Nội",
     "- Không lưu, cửa sổ không đóng\n- Dưới ô Khu vực kinh doanh báo đỏ \"Khu vực kinh doanh đang bị khóa, vui lòng chọn khu vực khác\"\n- Dữ liệu đã nhập vẫn còn")
g.tc("Khu vực bị xóa trong lúc đang nhập thì bị chặn", "P2",
     "Có khu vực \"Khu Tạm Hà Nội\" (Hoạt động, chưa có phường/xã).",
     "1. Tab 1: Bấm Tạo mới, chọn Tỉnh/TP Hà Nội, khu vực Khu Tạm Hà Nội, CHƯA lưu\n2. Tab 2: xóa khu vực Khu Tạm Hà Nội\n3. Tab 1: bấm Lưu",
     "Khu vực kinh doanh: Khu Tạm Hà Nội",
     "- Không lưu\n- Dưới ô báo đỏ \"Khu vực kinh doanh không tồn tại, vui lòng chọn lại\"")
g.tc("Đổi Tỉnh/TP liên tục chỉ hiện khu vực của tỉnh cuối", "P2",
     DATA,
     "1. Bấm Tạo mới\n2. Chọn nhanh liên tiếp Tỉnh/TP: Hà Nội, rồi Hải Phòng, rồi Hà Nội\n3. Mở ô Khu vực kinh doanh",
     "—",
     "- Danh sách chỉ có khu vực của Hà Nội (Khu Bắc, Khu Nam)\n- KHÔNG lẫn khu vực Hải Phòng")

# ---------------------------------------------------------------- IV
g.sec("CHỈNH SỬA")
g.tc("Mở Sửa hiện đúng khu vực đang gắn", "P0",
     DATA,
     "1. " + MENU + "\n2. Bấm Sửa ở dòng Phường Bạch Mai",
     "Phường Bạch Mai",
     "- Cửa sổ \"Sửa phường/xã\" mở, ô Khu vực kinh doanh = \"Khu Bắc Hà Nội\"")
g.tc("Khu vực đang gắn đã khóa vẫn hiện, có ổ khóa", "P0",
     DATA,
     "1. Bấm Sửa ở dòng Phường Láng\n2. Đọc ô Khu vực kinh doanh, mở danh sách chọn",
     "Phường Láng",
     "- Ô hiện \"Khu Cũ Hà Nội\" có biểu tượng ổ khóa trước tên\n- Danh sách chọn có Khu Cũ Hà Nội (ổ khóa) cùng Khu Bắc, Khu Nam")
g.tc("Lưu lại khi giữ nguyên khu vực đã khóa", "P0",
     DATA,
     "1. Bấm Sửa ở Phường Láng\n2. Sửa Mã số, giữ nguyên khu vực\n3. Bấm Lưu",
     "Mã số: 10105",
     "- Báo \"Cập nhật thành công\"\n- KHÔNG báo lỗi khu vực bị khóa\n- Phường Láng vẫn thuộc Khu Cũ Hà Nội")
g.tc("Đổi khỏi khu vực đã khóa thì không chọn lại được", "P1",
     DATA,
     "1. Bấm Sửa ở Phường Láng\n2. Chọn khu vực Khu Bắc Hà Nội\n3. Mở lại danh sách chọn",
     "Khu vực kinh doanh: Khu Cũ Hà Nội sang Khu Bắc Hà Nội",
     "- Danh sách KHÔNG còn Khu Cũ Hà Nội\n- Chỉ còn Khu Bắc, Khu Nam")
g.tc("Chuyển phường/xã từ khu vực A sang B", "P0",
     DATA + "\n- Khu Bắc Hà Nội có 30 phường/xã, Khu Nam Hà Nội có 40.",
     "1. Bấm Sửa ở Phường Bạch Mai\n2. Chọn khu vực Khu Nam Hà Nội, bấm Lưu\n3. " + MENU_KV + ", đọc cột Số phường/xã",
     "Khu vực kinh doanh: Khu Bắc Hà Nội sang Khu Nam Hà Nội",
     "- Lưới Phường/Xã: Phường Bạch Mai hiện \"Khu Nam Hà Nội\"\n- Màn Khu vực kinh doanh: Khu Bắc = 29, Khu Nam = 41\n- Phường Bạch Mai KHÔNG còn trong Khu Bắc")
g.tc("Xóa trắng khu vực thì phường/xã bị gỡ", "P0",
     DATA,
     "1. Bấm Sửa ở Phường Bạch Mai\n2. Bấm x xóa ô Khu vực kinh doanh, bấm Lưu\n3. Mở màn Khu vực kinh doanh, xem Khu Bắc Hà Nội",
     "Khu vực kinh doanh: (trống)",
     "- Lưới Phường/Xã: ô khu vực của Phường Bạch Mai để trống\n- Khu Bắc giảm 1 phường/xã, không còn Phường Bạch Mai")
g.tc("Gắn khu vực cho phường/xã đang trống", "P0",
     DATA,
     "1. Bấm Sửa ở Phường Cửa Nam\n2. Chọn khu vực Khu Bắc Hà Nội, bấm Lưu",
     "Khu vực kinh doanh: Khu Bắc Hà Nội",
     "- Cửa Nam hiện \"Khu Bắc Hà Nội\" ở lưới\n- Khu Bắc tăng 1 phường/xã")
g.tc("Đổi Tỉnh/TP khi sửa thì phải chọn lại khu vực", "P1",
     DATA,
     "1. Bấm Sửa ở Phường Bạch Mai\n2. Đổi Tỉnh/TP sang Thành phố Hải Phòng (chọn lại Quận/Huyện)\n3. Quan sát ô khu vực, bấm Lưu",
     "Tỉnh/TP: Hà Nội sang Hải Phòng",
     "- Ô Khu vực kinh doanh trở về trống, danh sách chỉ có Trung tâm Hải Phòng\n- Lưu để trống thì Phường Bạch Mai bị gỡ khỏi Khu Bắc Hà Nội")
g.tc("Chỉ đổi khu vực vẫn cập nhật Người/Ngày cập nhật", "P1",
     "Phường Cửa Nam do tài khoản B cập nhật lần cuối; đăng nhập tài khoản A.",
     "1. Bật cột Người cập nhật, Ngày cập nhật\n2. Sửa Phường Cửa Nam, CHỈ chọn khu vực Khu Nam Hà Nội, Lưu",
     "Khu vực kinh doanh: Khu Nam Hà Nội",
     "- Người cập nhật = tài khoản A\n- Ngày cập nhật = thời điểm vừa lưu")
g.tc("Không đổi gì thì không ghi cập nhật", "P2",
     DATA,
     "1. Bấm Sửa ở Phường Bạch Mai\n2. Không đổi ô nào, bấm Lưu\n3. Bấm menu ba chấm > Lịch sử ở dòng đó",
     "—",
     "- Khu vực vẫn là Khu Bắc Hà Nội\n- Lịch sử không thêm dòng thay đổi Khu vực kinh doanh")

# ---------------------------------------------------------------- V
g.sec("XÓA")
g.tc("Xóa phường/xã thì khu vực giảm 1 phường/xã", "P0",
     "Phường Thử KV 01 thuộc Khu Nam Hà Nội (41 phường/xã), chưa được dùng ở đâu.",
     "1. " + MENU + "\n2. Bấm Xóa ở Phường Thử KV 01, xác nhận Xóa\n3. " + MENU_KV + ", mở Khu Nam Hà Nội",
     "Phường Thử KV 01",
     "- Phường/xã bị xóa khỏi lưới\n- Khu Nam Hà Nội còn 40 phường/xã, không còn Phường Thử KV 01")

# ---------------------------------------------------------------- VI
g.sec("KHÓA / MỞ KHÓA")
g.tc("Khóa phường/xã không làm mất khu vực", "P1",
     DATA,
     "1. Khóa Phường Bạch Mai\n2. Đọc cột Khu vực kinh doanh\n3. Mở khóa lại",
     "Phường Bạch Mai",
     "- Sau khi khóa và sau khi mở khóa, cột vẫn hiện \"Khu Bắc Hà Nội\"\n- Số phường/xã của Khu Bắc không đổi")

# ---------------------------------------------------------------- VII
g.sec("LỊCH SỬ THAY ĐỔI")
g.tc("Ghi lịch sử khi chuyển khu vực", "P0",
     DATA,
     "1. Sửa Phường Bạch Mai: chuyển sang Khu Nam Hà Nội, Lưu\n2. Bấm menu ba chấm > Lịch sử ở dòng Phường Bạch Mai",
     "Khu vực kinh doanh: Khu Bắc Hà Nội sang Khu Nam Hà Nội",
     "- Có dòng mới: trường \"Khu vực kinh doanh\", giá trị cũ \"Khu Bắc Hà Nội\", giá trị mới \"Khu Nam Hà Nội\"\n- Đúng người thao tác và thời gian")
g.tc("Ghi lịch sử khi gắn lần đầu", "P1",
     DATA,
     "1. Sửa Phường Cửa Nam: chọn Khu Bắc Hà Nội, Lưu\n2. Bấm menu ba chấm > Lịch sử ở dòng đó",
     "—",
     "- Dòng \"Khu vực kinh doanh\": giá trị cũ trống, giá trị mới \"Khu Bắc Hà Nội\"")
g.tc("Ghi lịch sử khi gỡ khỏi khu vực", "P1",
     DATA,
     "1. Sửa Phường Bạch Mai: xóa trắng khu vực, Lưu\n2. Bấm menu ba chấm > Lịch sử ở dòng đó",
     "—",
     "- Dòng \"Khu vực kinh doanh\": giá trị cũ \"Khu Bắc Hà Nội\", giá trị mới trống")
g.tc("Tạo mới có khu vực thì lịch sử ghi khu vực", "P2",
     "Đã tạo Phường Thử KV 01 kèm khu vực Khu Nam Hà Nội (TC_03.005).",
     "1. Bấm menu ba chấm > Lịch sử ở dòng Phường Thử KV 01",
     "—",
     "- Dòng tạo mới có Khu vực kinh doanh = \"Khu Nam Hà Nội\"")

# ---------------------------------------------------------------- VIII
g.sec("XEM CHI TIẾT PHƯỜNG/XÃ")
g.tc("Xem chi tiết hiện đúng khu vực, không sửa được", "P0",
     DATA,
     "1. Bấm vào tên Phường Bạch Mai trên lưới\n2. Đọc ô Khu vực kinh doanh, thử bấm vào ô",
     "Phường Bạch Mai",
     "- Cửa sổ \"Xem phường/xã\" hiện \"Khu Bắc Hà Nội\"\n- Ô bị khóa, không mở được danh sách chọn")
g.tc("Xem chi tiết phường/xã thuộc khu vực đã khóa", "P0",
     DATA,
     "1. Bấm vào tên Phường Láng trên lưới",
     "Phường Láng",
     "- Ô Khu vực kinh doanh hiện đúng \"Khu Cũ Hà Nội\", có biểu tượng ổ khóa trước tên\n- KHÔNG để trống")
g.tc("Xem chi tiết phường/xã chưa có khu vực", "P1",
     DATA,
     "1. Bấm vào tên Phường Cửa Nam trên lưới",
     "Phường Cửa Nam",
     "- Ô Khu vực kinh doanh trống")

# ---------------------------------------------------------------- IX
g.sec("TÙY CHỈNH CỘT")
g.tc("Cửa sổ cấu hình cột có Khu vực kinh doanh", "P0",
     "—",
     "1. " + MENU + "\n2. Bấm nút Cấu hình cột hiển thị",
     "—",
     "- Danh sách có mục \"Khu vực kinh doanh\" đang được tích")
g.tc("Bỏ tích thì cột ẩn khỏi lưới", "P0",
     "—",
     "1. Bỏ tích Khu vực kinh doanh, áp dụng",
     "—",
     "- Cột Khu vực kinh doanh biến mất khỏi lưới\n- Các cột khác giữ nguyên")
g.tc("Kéo thả đổi vị trí cột", "P1",
     "—",
     "1. Mở Cấu hình cột hiển thị\n2. Kéo Khu vực kinh doanh xuống sau Ngày tạo, áp dụng",
     "—",
     "- Cột Khu vực kinh doanh nằm sau Ngày tạo trên lưới")
g.tc("Cấu hình cột được giữ sau khi tải lại trang", "P1",
     "Đã ẩn hoặc đổi vị trí cột Khu vực kinh doanh.",
     "1. Nhấn F5\n2. Quan sát lưới",
     "—",
     "- Cột vẫn ẩn / đúng vị trí đã cấu hình")

# ---------------------------------------------------------------- X
g.sec("XUẤT DANH SÁCH EXCEL")
g.tc("Cửa sổ Chọn trường xuất file có Khu vực kinh doanh", "P0",
     "—",
     "1. " + MENU + "\n2. Bấm Xuất Excel",
     "—",
     "- Cửa sổ chọn trường có mục \"Khu vực kinh doanh\" nằm sau Tỉnh/TP")
g.tc("Xuất file có cột Khu vực kinh doanh đúng dữ liệu", "P0",
     DATA,
     "1. Lọc Tỉnh/TP = Thành phố Hà Nội\n2. Bấm Xuất Excel, tích Khu vực kinh doanh, xuất\n3. Mở file, tìm Bạch Mai, Cửa Nam, Láng",
     "Tỉnh/TP: Thành phố Hà Nội",
     "- File có cột \"Khu vực kinh doanh\"\n- Bạch Mai = Khu Bắc Hà Nội; Láng = Khu Cũ Hà Nội; ô của Cửa Nam để trống\n- Số dòng bằng tổng bản ghi đang lọc")
g.tc("Bỏ tích thì file không có cột", "P1",
     "—",
     "1. Bấm Xuất Excel, bỏ tích Khu vực kinh doanh, xuất",
     "—",
     "- File không có cột Khu vực kinh doanh")
g.tc("Cột trong file đọc đủ tên khu vực dài", "P2",
     "Có khu vực tên dài 80 ký tự đang gắn với 1 phường/xã.",
     "1. Xuất Excel có cột Khu vực kinh doanh\n2. Mở file",
     "—",
     "- Tên khu vực hiện đầy đủ, không bị cắt")

# ---------------------------------------------------------------- XI
g.sec("IMPORT TỪ FILE EXCEL")
g.tc("File mẫu có cột Khu vực kinh doanh", "P0",
     "—",
     "1. " + MENU + "\n2. Bấm Import Excel > Tải file mẫu\n3. Mở file",
     "—",
     "- Có cột \"Khu vực kinh doanh\" sau Quận/Huyện\n- Dòng mô tả ghi \"(Không bắt buộc; nếu nhập phải là khu vực đang hoạt động thuộc Tỉnh/TP của dòng)\"\n- Ô có danh sách chọn các khu vực đang hoạt động, không có Khu Cũ Hà Nội")
g.tc("Lưới xem trước có cột Khu vực kinh doanh", "P0",
     "File có 2 dòng hợp lệ, 1 dòng điền Khu Bắc Hà Nội, 1 dòng để trống khu vực.",
     "1. Bấm Import Excel, chọn file\n2. Xem lưới xem trước",
     "Dòng 1: Tỉnh/TP Thành phố Hà Nội, Khu vực: Khu Bắc Hà Nội\nDòng 2: Khu vực để trống",
     "- Lưới có cột Khu vực kinh doanh, dòng 1 hiện \"Khu Bắc Hà Nội\", dòng 2 trống\n- Cả 2 dòng hợp lệ")
g.tc("Import dòng có khu vực hợp lệ", "P0",
     "Như TC trên; Khu Bắc Hà Nội đang có 30 phường/xã.",
     "1. Bấm Import\n2. Tìm phường/xã vừa nhập\n3. Mở màn Khu vực kinh doanh",
     "Tên phường/xã: Phường Import KV 01\nKhu vực kinh doanh: Khu Bắc Hà Nội",
     "- Phường Import KV 01 có cột khu vực = \"Khu Bắc Hà Nội\"\n- Khu Bắc = 31 phường/xã\n- Dòng để trống khu vực được tạo, không thuộc khu vực nào")
g.tc("Khu vực không thuộc Tỉnh/TP của dòng bị báo lỗi", "P0",
     DATA,
     "1. Import file có dòng Tỉnh/TP Thành phố Hà Nội, Khu vực kinh doanh = Trung tâm Hải Phòng",
     "Tỉnh/TP: Thành phố Hà Nội\nKhu vực kinh doanh: Trung tâm Hải Phòng",
     "- Dòng không hợp lệ, báo \"Khu vực kinh doanh \"Trung tâm Hải Phòng\" không thuộc Tỉnh/TP Thành phố Hà Nội\"")
g.tc("Khu vực không tồn tại bị báo lỗi", "P1",
     "—",
     "1. Import file có dòng Tỉnh/TP Thành phố Hà Nội, Khu vực kinh doanh = Khu Không Có Hà Nội",
     "Khu vực kinh doanh: Khu Không Có Hà Nội",
     "- Dòng không hợp lệ, báo \"Khu vực kinh doanh \"Khu Không Có Hà Nội\" không thuộc Tỉnh/TP Thành phố Hà Nội\"")
g.tc("Khu vực đã khóa bị báo lỗi", "P0",
     DATA,
     "1. Gõ tay vào file dòng Tỉnh/TP Thành phố Hà Nội, Khu vực kinh doanh = Khu Cũ Hà Nội\n2. Import",
     "Khu vực kinh doanh: Khu Cũ Hà Nội",
     "- Dòng không hợp lệ, báo \"Khu vực kinh doanh \"Khu Cũ Hà Nội\" đang bị khóa\"")
g.tc("Không phân biệt hoa/thường và khoảng trắng thừa", "P1",
     DATA,
     "1. Import dòng Tỉnh/TP Thành phố Hà Nội, khu vực gõ \"  khu bắc hà nội  \"",
     "Khu vực kinh doanh: \"  khu bắc hà nội  \"",
     "- Dòng hợp lệ\n- Sau khi import, phường/xã thuộc \"Khu Bắc Hà Nội\"")
g.tc("Hai tỉnh có khu vực trùng tên thì lấy theo tỉnh của dòng", "P1",
     "Thành phố Hà Nội và Thành phố Hải Phòng đều có khu vực tên \"Khu Trung Tâm\" (đều Hoạt động).",
     "1. Import 2 dòng: dòng 1 Tỉnh/TP Hà Nội, dòng 2 Tỉnh/TP Hải Phòng, cùng khu vực \"Khu Trung Tâm\"\n2. Mở màn Khu vực kinh doanh",
     "Khu vực kinh doanh: Khu Trung Tâm",
     "- Cả 2 dòng hợp lệ\n- Phường/xã dòng 1 vào Khu Trung Tâm của Hà Nội, dòng 2 vào Khu Trung Tâm của Hải Phòng")
g.tc("Dòng sai khu vực vẫn báo đủ các lỗi khác", "P2",
     "—",
     "1. Import dòng thiếu Tên phường/xã và khu vực khác tỉnh",
     "Tên phường/xã: (trống)\nTỉnh/TP: Thành phố Hà Nội\nKhu vực kinh doanh: Trung tâm Hải Phòng",
     "- Dòng báo cả \"Tên phường/xã không được để trống\" lẫn lỗi khu vực không thuộc Tỉnh/TP")

# ---------------------------------------------------------------- XII
g.sec("RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC")
g.tc("Gắn phường/xã ở màn Khu vực kinh doanh thì màn Phường/Xã thấy", "P0",
     "Tài khoản có quyền \"Quản lý danh mục khu vực kinh doanh\". Phường Cửa Nam chưa thuộc khu vực.",
     "1. " + MENU_KV + "\n2. Sửa Khu Bắc Hà Nội, tích thêm Phường Cửa Nam, Lưu\n3. " + MENU + ", tìm Cửa Nam",
     "Phường Cửa Nam",
     "- Cột Khu vực kinh doanh của Cửa Nam = \"Khu Bắc Hà Nội\"\n- Mở Sửa Cửa Nam thấy ô khu vực = Khu Bắc Hà Nội")
g.tc("Bỏ tích ở màn Khu vực kinh doanh thì màn Phường/Xã để trống", "P0",
     DATA,
     "1. " + MENU_KV + "\n2. Sửa Khu Bắc Hà Nội, bỏ tích Phường Bạch Mai, Lưu\n3. Mở màn Phường/Xã, tìm Bạch Mai",
     "Phường Bạch Mai",
     "- Cột Khu vực kinh doanh của Bạch Mai để trống")
g.tc("Chuyển ở màn Phường/Xã thì màn Khu vực kinh doanh thấy", "P0",
     DATA,
     "1. Màn Phường/Xã: chuyển Bạch Mai sang Khu Nam Hà Nội\n2. " + MENU_KV + ", mở Khu Bắc Hà Nội và Khu Nam Hà Nội",
     "—",
     "- Bạch Mai có trong Khu Nam, không còn trong Khu Bắc\n- Cột Số phường/xã của 2 khu vực đổi tương ứng")
g.tc("Khóa khu vực thì phường/xã vẫn hiện tên khu vực", "P0",
     DATA,
     "1. " + MENU_KV + ", Khóa Khu Bắc Hà Nội\n2. Mở màn Phường/Xã, tìm Bạch Mai; mở Sửa Bạch Mai",
     "—",
     "- Cột vẫn hiện \"Khu Bắc Hà Nội\"\n- Ô Sửa hiện Khu Bắc Hà Nội kèm ổ khóa\n- Cửa sổ Tạo phường/xã mới (Hà Nội) KHÔNG còn chọn được Khu Bắc")
g.tc("Đổi tên khu vực thì cột phường/xã hiện tên mới", "P1",
     DATA,
     "1. " + MENU_KV + ", đổi tên Khu Bắc Hà Nội thành Khu Bắc 1 Hà Nội\n2. Mở màn Phường/Xã, tìm Bạch Mai",
     "Tên khu vực mới: Khu Bắc 1 Hà Nội",
     "- Cột Khu vực kinh doanh của Bạch Mai = \"Khu Bắc 1 Hà Nội\"")
g.tc("Mở khóa khu vực thì chọn lại được ở màn Phường/Xã", "P1",
     DATA,
     "1. " + MENU_KV + ", Mở khóa Khu Cũ Hà Nội\n2. Màn Phường/Xã: Tạo mới, chọn Tỉnh/TP Hà Nội, mở ô khu vực",
     "—",
     "- Danh sách có Khu Cũ Hà Nội, không còn ổ khóa")

# ---------------------------------------------------------------- XIII
g.sec("PHÂN QUYỀN")
g.tc("Không có quyền khu vực kinh doanh vẫn chọn được khu vực", "P0",
     "Tài khoản C KHÔNG có quyền \"Xem danh mục khu vực kinh doanh\" và \"Quản lý danh mục khu vực kinh doanh\".",
     "1. Đăng nhập tài khoản C\n2. " + MENU + "\n3. Tạo mới, chọn Tỉnh/TP Hà Nội, mở ô khu vực, chọn Khu Bắc Hà Nội, Lưu",
     "Tài khoản C",
     "- Danh sách chọn có đủ Khu Bắc, Khu Nam\n- Lưu thành công, không báo thiếu quyền")
g.tc("Không có quyền vẫn xem cột, xuất và import khu vực", "P1",
     "Tài khoản C như trên.",
     "1. Xem cột Khu vực kinh doanh\n2. Xuất Excel có cột Khu vực kinh doanh\n3. Tải file mẫu Import",
     "Tài khoản C",
     "- Cột hiện đủ tên khu vực\n- File xuất có dữ liệu khu vực\n- File mẫu có danh sách chọn khu vực")
g.tc("Không có quyền Xem thì không vào được màn Khu vực kinh doanh", "P2",
     "Tài khoản C như trên.",
     "1. Tìm mục Khu vực kinh doanh trong nhóm Địa lý",
     "Tài khoản C",
     "- Không thấy mục menu hoặc vào thì bị báo không có quyền\n- Màn Phường/Xã vẫn dùng bình thường")

SECTIONS = []
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV"]
for i, (_, title, tcs) in enumerate(g.sections):
    SECTIONS.append((ROMAN[i], title, tcs))

if __name__ == "__main__":
    out = os.path.join(HERE, "testcase - Phường-Xã thêm Khu vực kinh doanh (#12219).xlsx")
    build_chuan(output_file=out, sheet_name="Trang tính1",
                feature_name="#12219 Phường/Xã - Khu vực kinh doanh",
                module_name="DM Phường/Xã",
                description_block=DESCRIPTION_BLOCK, sections=SECTIONS, loai="danh_muc")
    print("Ghi:", out)
