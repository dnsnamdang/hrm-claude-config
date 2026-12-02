# -*- coding: utf-8 -*-
"""Testcase #10972 — Phiếu gia hạn / kết thúc sớm phiếu giao công tác theo "Đối tượng".

Chạy: python gen_testcase_10972.py  ra "testcase - Gia hạn kết thúc sớm theo đối tượng (#10972).xlsx"
Nguồn: design.md + spec 2026-11-26 + code nhánh task_10972 (api 164db9d4d, client b32866181) + ảnh QA Redmine 25/11/2026.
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

MENU_DS = "Vào phân hệ Công việc > nhóm Phân công công việc > bấm Danh sách gia hạn, kết thúc sớm"
MENU_PCT = "Vào phân hệ Công việc > nhóm Phân công công việc > bấm Phiếu giao công tác"


def tao(loai, pct="PCT-A", nguoi="An"):
    """Các bước mở màn tạo phiếu gia hạn / kết thúc sớm từ danh sách phiếu giao công tác."""
    return ("1. Đăng nhập tài khoản " + nguoi + "\n2. " + MENU_PCT + "\n3. Ở dòng " + pct
            + " bấm nút hành động, chọn " + loai)


DATA = ("Dữ liệu mẫu dùng chung:\n"
        "- PCT-A (Đã duyệt): Từ ngày 26/11/2026 8:00, Đến ngày 05/12/2026 17:30, nhân sự nhận việc: An, Bình\n"
        "- PCT-B (Đã duyệt): Từ ngày 26/11/2026 8:00, Đến ngày 05/12/2026 17:30, chỉ 1 nhân sự: Cường\n"
        "- Tài khoản Trưởng phòng có quyền \"Trưởng phòng duyệt phiếu giao công tác\"")

DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     "Phiếu gia hạn / kết thúc sớm (GHKTS) của phiếu giao công tác (PCT) có thêm trường \"Đối tượng\": Tất cả nhân viên (đổi "
     "ngày kết thúc của cả phiếu công tác như trước) hoặc Chỉ mình tôi (chỉ đổi ngày kết thúc của chính người tạo phiếu). "
     "Trước đây bất kỳ nhân viên nào gia hạn / kết thúc sớm cũng làm đổi ngày của cả đoàn."),
    ("2. Đối tượng được tính / hiển thị",
     "- Màn tạo / sửa / xem phiếu GHKTS: ô Đối tượng nằm giữa \"Đến ngày\" và \"Gia hạn đến ngày\" (hoặc \"Ngày kết thúc sớm\").\n"
     "- Danh sách gia hạn, kết thúc sớm: thêm cột Loại phiếu, Đối tượng ngay sau STT; thêm ô lọc Loại phiếu, Đối tượng; file Excel thêm 2 cột.\n"
     "- Chi tiết phiếu giao công tác, tab Nhân sự nhận việc: thêm cột \"Ngày gia hạn/kết thúc\" giữa \"Có chiều về\" và \"Ghi chú\"."),
    ("3. Đối tượng bị ẩn / không tính",
     "- Phiếu GHKTS Đang tạo, Chờ duyệt, Từ chối KHÔNG làm đổi ngày nào.\n"
     "- Báo cáo, lịch làm việc, Việc của tôi, nhắc việc vẫn theo \"Đến ngày\" của phiếu công tác, không theo ngày riêng."),
    ("4. Bộ lọc thời gian áp dụng cho",
     "Không đổi: ô Ngày tạo của danh sách lọc theo ngày tạo phiếu GHKTS. Thay đổi này không thêm bộ lọc thời gian."),
    ("5. Cấu trúc dữ liệu / cây phân cấp",
     "- 1 phiếu công tác : nhiều phiếu GHKTS (trước là 1 : 1).\n"
     "- Mỗi nhân viên trong phiếu công tác có \"ngày kết thúc hiệu lực\" = ngày riêng (do phiếu Chỉ mình tôi đã duyệt) nếu có, "
     "không thì bằng \"Đến ngày\" của phiếu công tác."),
    ("6. Quy tắc cộng dồn / deduplicate",
     "- Phiếu công tác từ 2 nhân sự: Đối tượng bắt buộc, mặc định trống.\n"
     "- Phiếu công tác 1 nhân sự: Đối tượng khoá ở \"Chỉ mình tôi\" nhưng khi duyệt vẫn đổi Đến ngày của cả phiếu công tác.\n"
     "- Duyệt \"Chỉ mình tôi\" (phiếu từ 2 nhân sự): chỉ ngày riêng của người tạo đổi; Đến ngày của phiếu công tác giữ nguyên.\n"
     "- Duyệt \"Tất cả nhân viên\": Đến ngày của phiếu công tác = ngày mới. Người đã có ngày riêng gia hạn: ngày mới từ ngày riêng trở về sau thì theo phiếu, sớm hơn thì giữ ngày riêng. "
     "Người đã có ngày riêng kết thúc sớm: ngày mới từ ngày riêng trở về trước thì theo phiếu, muộn hơn thì giữ ngày riêng.\n"
     "- Chặn tạo trùng: 1 người chỉ được có 1 phiếu GHKTS Đang tạo hoặc Chờ duyệt trên cùng 1 phiếu công tác; người khác vẫn tạo được."),
    ("7. Phân quyền cấp",
     "- Duyệt / Từ chối phiếu GHKTS: quyền \"Trưởng phòng duyệt phiếu giao công tác\" (không đổi).\n"
     "- Sửa / Xóa phiếu GHKTS: chỉ người tạo, khi phiếu Đang tạo (không đổi).\n"
     "- Nút Gia hạn / Kết thúc sớm ở phiếu công tác: chỉ nhân sự nhận việc của phiếu; hạn được bấm tính theo ngày kết thúc hiệu lực của CHÍNH người đăng nhập."),
    ("8. Cách tính các ô thống kê",
     "- Chấm công theo phiếu công tác, kiểm trùng lịch công tác, số ngày công tác ở hồ sơ / đề nghị thanh toán và kỳ quyết toán tính theo ngày kết thúc hiệu lực của TỪNG nhân viên.\n"
     "- Phiếu không ai có ngày riêng thì số ngày ra đúng như trước."),
    ("9. Ghi chú đọc bảng",
     "- Lưu ý: phiếu GHKTS cũ (tạo trước khi có tính năng) không có Đối tượng, được hiểu và hiển thị là \"Tất cả nhân viên\".\n"
     "- Lưu ý: cột \"Ngày gia hạn/kết thúc\" chỉ có ở màn XEM chi tiết phiếu công tác, không có ở màn sửa.\n"
     "- Lưu ý: định dạng ngày giờ dd/mm/yyyy h:mm, ví dụ 30/11/2026 17:30.\n"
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
g.tc("Danh sách có cột Loại phiếu và Đối tượng sau STT", "P0",
     "Có phiếu gia hạn và phiếu kết thúc sớm.",
     "1. " + MENU_DS + "\n2. Đọc tiêu đề các cột",
     "—",
     "- Thứ tự cột: STT, Loại phiếu, Đối tượng, Mã phiếu, Mã phiếu công tác, Ngày tạo, Người tạo, Trạng thái, Hành động")
g.tc("Cột Loại phiếu và Đối tượng hiện đúng giá trị", "P0",
     "GHKTS-1: Gia hạn, Tất cả nhân viên.\nGHKTS-2: Kết thúc sớm, Chỉ mình tôi.",
     "1. " + MENU_DS + "\n2. Đọc 2 dòng GHKTS-1, GHKTS-2",
     "—",
     "- GHKTS-1: Loại phiếu \"Gia hạn\", Đối tượng \"Tất cả nhân viên\"\n- GHKTS-2: Loại phiếu \"Kết thúc sớm\", Đối tượng \"Chỉ mình tôi\"")
g.tc("Phiếu cũ không có Đối tượng hiện Tất cả nhân viên", "P1",
     "Có phiếu GHKTS tạo trước khi cập nhật tính năng.",
     "1. " + MENU_DS + "\n2. Tìm phiếu cũ đó",
     "—",
     "- Cột Đối tượng hiện \"Tất cả nhân viên\", không để trống")
g.tc("Mở màn tạo từ danh sách phiếu giao công tác", "P0",
     DATA,
     tao("Gia hạn"),
     "PCT-A",
     "- Mở màn \"Phiếu gia hạn, kết thúc sớm\", Loại phiếu = Gia hạn, Phiếu công tác = PCT-A\n- Có ô \"Đối tượng (*)\" nằm giữa ô Đến ngày và ô Gia hạn đến ngày")
g.tc("Mở màn tạo từ Việc của tôi", "P1",
     DATA,
     "1. Đăng nhập tài khoản An\n2. Vào phân hệ Công việc > Công việc của tôi > tab Phiếu công tác\n3. Ở PCT-A bấm nút hành động, chọn Kết thúc sớm",
     "PCT-A",
     "- Mở màn tạo phiếu, Loại phiếu = Kết thúc sớm\n- Có ô Đối tượng như khi mở từ danh sách phiếu giao công tác")
g.tc("Chi tiết phiếu công tác có cột Ngày gia hạn/kết thúc", "P0",
     DATA,
     "1. " + MENU_PCT + "\n2. Bấm mã PCT-A\n3. Mở tab Nhân sự nhận việc",
     "PCT-A",
     "- Có cột \"Ngày gia hạn/kết thúc\" nằm giữa cột \"Có chiều về\" và \"Ghi chú\"\n- Chưa có phiếu GHKTS nào: cả An và Bình hiện 05/12/2026 17:30 (bằng Đến ngày)")

# ---------------------------------------------------------------- II
g.sec("TÌM KIẾM & LỌC DANH SÁCH")
g.tc("Lọc theo Loại phiếu = Gia hạn", "P0",
     "Có 3 phiếu Gia hạn và 2 phiếu Kết thúc sớm.",
     "1. " + MENU_DS + "\n2. Ô Loại phiếu chọn Gia hạn\n3. Bấm Tìm kiếm",
     "Loại phiếu: Gia hạn",
     "- Chỉ còn 3 phiếu, cột Loại phiếu đều là \"Gia hạn\"")
g.tc("Lọc theo Loại phiếu = Kết thúc sớm", "P1",
     "Như trên.",
     "1. Ô Loại phiếu chọn Kết thúc sớm\n2. Bấm Tìm kiếm",
     "Loại phiếu: Kết thúc sớm",
     "- Chỉ còn 2 phiếu Kết thúc sớm")
g.tc("Lọc theo Đối tượng = Chỉ mình tôi", "P0",
     "Có 2 phiếu Chỉ mình tôi, 4 phiếu Tất cả nhân viên (trong đó 1 phiếu cũ).",
     "1. Ô Đối tượng chọn Chỉ mình tôi\n2. Bấm Tìm kiếm",
     "Đối tượng: Chỉ mình tôi",
     "- Chỉ còn 2 phiếu, cột Đối tượng đều là \"Chỉ mình tôi\"")
g.tc("Lọc Đối tượng = Tất cả nhân viên gồm cả phiếu cũ", "P0",
     "Như trên.",
     "1. Ô Đối tượng chọn Tất cả nhân viên\n2. Bấm Tìm kiếm",
     "Đối tượng: Tất cả nhân viên",
     "- Ra đủ 4 phiếu, CÓ cả phiếu cũ không có Đối tượng")
g.tc("Bỏ trống Đối tượng thì ra mọi phiếu", "P1",
     "Như trên.",
     "1. Xoá giá trị ô Đối tượng\n2. Bấm Tìm kiếm",
     "—",
     "- Ra đủ 6 phiếu\n- Ô hiện chữ gợi ý \"Chọn đối tượng\"")
g.tc("Kết hợp Loại phiếu và Đối tượng", "P1",
     "Có 1 phiếu Kết thúc sớm + Chỉ mình tôi.",
     "1. Loại phiếu chọn Kết thúc sớm, Đối tượng chọn Chỉ mình tôi\n2. Bấm Tìm kiếm",
     "—",
     "- Chỉ ra đúng 1 phiếu thỏa cả 2 điều kiện")
g.tc("Làm mới xoá 2 ô lọc mới", "P2",
     "Đang lọc Loại phiếu và Đối tượng.",
     "1. Bấm nút Làm mới",
     "—",
     "- 2 ô Loại phiếu, Đối tượng trở về trống\n- Danh sách hiện lại mọi phiếu")

# ---------------------------------------------------------------- III
g.sec("THÊM MỚI")
g.tc("Phiếu công tác 2 nhân sự: Đối tượng mặc định trống", "P0",
     DATA,
     tao("Gia hạn"),
     "PCT-A",
     "- Ô Đối tượng trống, hiện \"Chọn đối tượng\"\n- Danh sách chọn có đúng 2 mục: Tất cả nhân viên, Chỉ mình tôi")
g.tc("Bỏ trống Đối tượng thì bị chặn", "P0",
     DATA,
     tao("Gia hạn") + "\n4. Nhập Gia hạn đến ngày, để trống Đối tượng\n5. Bấm Lưu và gửi duyệt",
     "Gia hạn đến ngày: 08/12/2026 17:30",
     "- Không lưu, ở lại màn tạo\n- Dưới ô Đối tượng báo đỏ \"Bắt buộc phải nhập\"")
g.tc("Chọn Đối tượng thì lỗi đỏ biến mất", "P2",
     "Đang báo đỏ ở ô Đối tượng.",
     "1. Chọn Đối tượng = Chỉ mình tôi",
     "—",
     "- Dòng đỏ dưới ô biến mất ngay")
g.tc("Phiếu công tác 1 nhân sự: Đối tượng khoá Chỉ mình tôi", "P0",
     DATA,
     tao("Gia hạn", "PCT-B", "Cường"),
     "PCT-B",
     "- Ô Đối tượng hiện sẵn \"Chỉ mình tôi\" và bị khoá, không đổi được")
g.tc("Tạo phiếu gia hạn Tất cả nhân viên", "P0",
     DATA,
     tao("Gia hạn") + "\n4. Đối tượng chọn Tất cả nhân viên, nhập Gia hạn đến ngày\n5. Bấm Lưu và gửi duyệt",
     "Đối tượng: Tất cả nhân viên\nGia hạn đến ngày: 08/12/2026 17:30",
     "- Báo thành công, phiếu ở trạng thái Chờ duyệt\n- Danh sách hiện Loại phiếu Gia hạn, Đối tượng Tất cả nhân viên")
g.tc("Tạo phiếu kết thúc sớm Chỉ mình tôi", "P0",
     DATA,
     tao("Kết thúc sớm") + "\n4. Đối tượng chọn Chỉ mình tôi, nhập Ngày kết thúc sớm\n5. Bấm Lưu và gửi duyệt",
     "Đối tượng: Chỉ mình tôi\nNgày kết thúc sớm: 30/11/2026 17:30",
     "- Lưu thành công, Chờ duyệt\n- Danh sách hiện Kết thúc sớm, Chỉ mình tôi")
g.tc("Gia hạn sớm hơn Đến ngày bị chặn", "P1",
     DATA,
     tao("Gia hạn") + "\n4. Đối tượng Tất cả nhân viên, Gia hạn đến ngày trước Đến ngày\n5. Bấm Lưu và gửi duyệt",
     "Gia hạn đến ngày: 04/12/2026 17:30",
     "- Không lưu\n- Ô Gia hạn đến ngày báo \"Không hợp lệ\"")
g.tc("Kết thúc sớm ngoài khoảng Từ ngày - Đến ngày bị chặn", "P1",
     DATA,
     tao("Kết thúc sớm") + "\n4. Đối tượng Tất cả nhân viên, ngày kết thúc sau Đến ngày\n5. Bấm Lưu và gửi duyệt",
     "Ngày kết thúc sớm: 06/12/2026 17:30",
     "- Không lưu\n- Ô ngày báo \"Không hợp lệ\"")
g.tc("Chỉ mình tôi so với ngày riêng của chính mình", "P1",
     "PCT-A: An đã được duyệt kết thúc sớm riêng tới 30/11/2026 17:30; Đến ngày của phiếu vẫn 05/12/2026 17:30.",
     tao("Gia hạn") + "\n4. Đối tượng Chỉ mình tôi, Gia hạn đến ngày 02/12/2026 17:30\n5. Bấm Lưu và gửi duyệt",
     "Gia hạn đến ngày: 02/12/2026 17:30",
     "- Lưu thành công (so với ngày riêng 30/11 của An, không so với 05/12)")
g.tc("Đã có phiếu Chờ duyệt thì không tạo thêm được", "P0",
     "An đã có phiếu gia hạn GHKTS-10 Chờ duyệt trên PCT-A.",
     tao("Kết thúc sớm") + "\n4. Nhập đủ thông tin, bấm Lưu và gửi duyệt",
     "—",
     "- Không tạo được\n- Báo: Bạn đã có phiếu gia hạn \"GHKTS-10\" đang chờ duyệt cho phiếu công tác này. Vui lòng xử lý xong phiếu đó trước khi tạo phiếu mới.")
g.tc("Đã có phiếu Đang tạo cũng bị chặn", "P1",
     "An có phiếu kết thúc sớm GHKTS-11 Đang tạo trên PCT-A.",
     tao("Gia hạn") + "\n4. Nhập đủ thông tin, bấm Lưu và gửi duyệt",
     "—",
     "- Không tạo được\n- Báo: Bạn đã có phiếu kết thúc sớm \"GHKTS-11\" đang tạo cho phiếu công tác này. Vui lòng xử lý xong phiếu đó trước khi tạo phiếu mới.")
g.tc("Người khác trong đoàn vẫn tạo được phiếu", "P0",
     "An có phiếu GHKTS-10 Chờ duyệt trên PCT-A.",
     tao("Gia hạn", "PCT-A", "Bình") + "\n4. Đối tượng Chỉ mình tôi, nhập ngày, bấm Lưu và gửi duyệt",
     "Gia hạn đến ngày: 07/12/2026 17:30",
     "- Bình tạo thành công\n- PCT-A có 2 phiếu GHKTS cùng lúc (của An và của Bình)")
g.tc("Phiếu cũ đã duyệt / từ chối không chặn tạo mới", "P1",
     "An có phiếu GHKTS-9 Đã duyệt và GHKTS-8 Từ chối trên PCT-A, không còn phiếu nào Đang tạo / Chờ duyệt.",
     tao("Gia hạn") + "\n4. Nhập đủ, bấm Lưu và gửi duyệt",
     "—",
     "- Tạo thành công")

# ---------------------------------------------------------------- IV
g.sec("CHỈNH SỬA")
g.tc("Sửa phiếu Đang tạo hiện đúng Đối tượng", "P1",
     "An có phiếu GHKTS-11 Đang tạo, Đối tượng Chỉ mình tôi.",
     "1. " + MENU_DS + "\n2. Ở GHKTS-11 bấm nút hành động, chọn Sửa",
     "—",
     "- Ô Đối tượng hiện \"Chỉ mình tôi\", đổi được")
g.tc("Đổi Đối tượng khi sửa rồi lưu", "P1",
     "Như trên.",
     "1. Đổi Đối tượng sang Tất cả nhân viên\n2. Bấm Lưu và gửi duyệt",
     "Đối tượng: Tất cả nhân viên",
     "- Lưu thành công\n- Danh sách hiện Đối tượng \"Tất cả nhân viên\"")
g.tc("Sửa mà xoá trống Đối tượng thì bị chặn", "P1",
     "Như trên, PCT-A có 2 nhân sự.",
     "1. Xoá giá trị ô Đối tượng\n2. Bấm Lưu và gửi duyệt",
     "—",
     "- Không lưu, dưới ô báo đỏ \"Bắt buộc phải nhập\"")
g.tc("Sửa phiếu của PCT 1 nhân sự vẫn khoá Đối tượng", "P2",
     "Cường có phiếu Đang tạo trên PCT-B.",
     "1. Mở Sửa phiếu đó",
     "—",
     "- Ô Đối tượng \"Chỉ mình tôi\", bị khoá")

# ---------------------------------------------------------------- V
g.sec("DUYỆT PHIẾU")
g.tc("Duyệt Chỉ mình tôi: chỉ đổi ngày người tạo", "P0",
     DATA + "\n- An tạo phiếu kết thúc sớm Chỉ mình tôi tới 30/11/2026 17:30, Chờ duyệt.",
     "1. Đăng nhập Trưởng phòng\n2. " + MENU_DS + "\n3. Duyệt phiếu của An\n4. Mở chi tiết PCT-A, tab Nhân sự nhận việc",
     "—",
     "- Đến ngày của PCT-A VẪN là 05/12/2026 17:30\n- Cột Ngày gia hạn/kết thúc: An 30/11/2026 17:30, Bình 05/12/2026 17:30")
g.tc("Duyệt Tất cả nhân viên: đổi ngày cả phiếu", "P0",
     DATA + "\n- An tạo phiếu gia hạn Tất cả nhân viên tới 08/12/2026 17:30, Chờ duyệt.",
     "1. Trưởng phòng duyệt phiếu\n2. Mở chi tiết PCT-A",
     "—",
     "- Đến ngày của PCT-A = 08/12/2026 17:30\n- Cột Ngày gia hạn/kết thúc của An và Bình đều 08/12/2026 17:30")
g.tc("Duyệt phiếu của PCT 1 nhân sự đổi ngày cả phiếu", "P0",
     DATA + "\n- Cường tạo phiếu gia hạn (Chỉ mình tôi, khoá sẵn) tới 09/12/2026 17:30.",
     "1. Trưởng phòng duyệt phiếu\n2. Mở chi tiết PCT-B",
     "—",
     "- Đến ngày của PCT-B = 09/12/2026 17:30\n- Cột ngày của Cường 09/12/2026 17:30")
g.tc("Tất cả nhân viên muộn hơn gia hạn riêng thì theo phiếu", "P1",
     "PCT-A: An gia hạn riêng tới 07/12/2026 17:30 (đã duyệt). Bình tạo phiếu gia hạn Tất cả nhân viên tới 10/12/2026 17:30.",
     "1. Trưởng phòng duyệt phiếu của Bình\n2. Xem tab Nhân sự nhận việc PCT-A",
     "—",
     "- Đến ngày PCT-A = 10/12/2026 17:30\n- An và Bình đều 10/12/2026 17:30")
g.tc("Tất cả nhân viên sớm hơn gia hạn riêng thì giữ ngày riêng", "P1",
     "PCT-A: An gia hạn riêng tới 09/12/2026 17:30. Bình tạo phiếu gia hạn Tất cả nhân viên tới 07/12/2026 17:30.",
     "1. Duyệt phiếu của Bình\n2. Xem tab Nhân sự nhận việc",
     "—",
     "- Đến ngày PCT-A = 07/12/2026 17:30\n- An GIỮ 09/12/2026 17:30, Bình 07/12/2026 17:30")
g.tc("Kết thúc sớm cả đoàn sớm hơn ngày riêng thì theo đoàn", "P1",
     "PCT-A: An kết thúc sớm riêng tới 02/12/2026 17:30. Bình tạo phiếu kết thúc sớm Tất cả nhân viên tới 30/11/2026 17:30.",
     "1. Duyệt phiếu của Bình\n2. Xem tab Nhân sự nhận việc",
     "—",
     "- Đến ngày PCT-A = 30/11/2026 17:30\n- An và Bình đều 30/11/2026 17:30")
g.tc("Kết thúc sớm cả đoàn muộn hơn ngày riêng thì giữ ngày riêng", "P1",
     "PCT-A: An kết thúc sớm riêng tới 29/11/2026 17:30. Bình tạo phiếu kết thúc sớm Tất cả nhân viên tới 02/12/2026 17:30.",
     "1. Duyệt phiếu của Bình\n2. Xem tab Nhân sự nhận việc",
     "—",
     "- Đến ngày PCT-A = 02/12/2026 17:30\n- An GIỮ 29/11/2026 17:30, Bình 02/12/2026 17:30")
g.tc("2 người cùng Chỉ mình tôi, mỗi người 1 ngày riêng", "P1",
     "PCT-A: An gia hạn Chỉ mình tôi tới 07/12, Bình kết thúc sớm Chỉ mình tôi tới 01/12 (giờ 17:30), cả 2 Chờ duyệt.",
     "1. Duyệt lần lượt 2 phiếu\n2. Xem tab Nhân sự nhận việc",
     "—",
     "- Đến ngày PCT-A giữ 05/12/2026 17:30\n- An 07/12/2026 17:30, Bình 01/12/2026 17:30")
g.tc("Người tạo đã bị bỏ khỏi phiếu công tác thì không duyệt được", "P2",
     "An có phiếu Chỉ mình tôi Chờ duyệt; sau đó PCT-A được sửa bỏ An khỏi danh sách nhân sự.",
     "1. Trưởng phòng bấm Duyệt phiếu của An",
     "—",
     "- Không duyệt được, báo: Người tạo phiếu không còn trong danh sách nhân sự nhận việc của phiếu công tác.")

# ---------------------------------------------------------------- VI
g.sec("KHÔNG DUYỆT PHIẾU (TỪ CHỐI)")
g.tc("Từ chối phiếu thì không đổi ngày nào", "P0",
     DATA + "\n- An tạo phiếu kết thúc sớm Chỉ mình tôi tới 30/11/2026 17:30, Chờ duyệt.",
     "1. Trưởng phòng bấm Từ chối phiếu\n2. Xem chi tiết PCT-A",
     "—",
     "- Phiếu chuyển Từ chối\n- Đến ngày PCT-A và ngày của An, Bình giữ 05/12/2026 17:30")
g.tc("Bị từ chối rồi thì tạo được phiếu mới", "P1",
     "Như trên, phiếu của An đã Từ chối.",
     tao("Kết thúc sớm") + "\n4. Nhập đủ, bấm Lưu và gửi duyệt",
     "—",
     "- Tạo thành công, không bị báo trùng")

# ---------------------------------------------------------------- VII
g.sec("XEM CHI TIẾT PHIẾU GIA HẠN, KẾT THÚC SỚM")
g.tc("Xem chi tiết hiện Đối tượng, không sửa được", "P0",
     "Phiếu GHKTS-2: Kết thúc sớm, Chỉ mình tôi, Chờ duyệt.",
     "1. " + MENU_DS + "\n2. Bấm mã GHKTS-2",
     "—",
     "- Ô Đối tượng hiện \"Chỉ mình tôi\" và bị khoá")
g.tc("Xem phiếu cũ không có Đối tượng", "P2",
     "Phiếu GHKTS cũ tạo trước khi cập nhật.",
     "1. Bấm mã phiếu cũ",
     "—",
     "- Màn mở bình thường, không lỗi\n- Ô Đối tượng hiện Tất cả nhân viên hoặc trống, không báo lỗi")

# ---------------------------------------------------------------- VIII
g.sec("XUẤT DANH SÁCH EXCEL")
g.tc("File Excel có 2 cột Loại phiếu, Đối tượng", "P0",
     "Có phiếu Gia hạn / Kết thúc sớm, Tất cả nhân viên / Chỉ mình tôi.",
     "1. " + MENU_DS + "\n2. Bấm Xuất excel\n3. Mở file",
     "—",
     "- File có cột Loại phiếu và Đối tượng\n- Giá trị khớp từng dòng trên màn hình")
g.tc("Xuất Excel theo bộ lọc Đối tượng", "P1",
     "Đang lọc Đối tượng = Chỉ mình tôi (2 phiếu).",
     "1. Bấm Xuất excel\n2. Mở file",
     "—",
     "- File có đúng 2 dòng, Đối tượng đều là Chỉ mình tôi")

# ---------------------------------------------------------------- IX
g.sec("RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC")
g.tc("Cột ngày ở phiếu công tác: định dạng và gộp dòng", "P1",
     "PCT-A: An có 2 tuyến đường (2 dòng phương tiện), ngày riêng 30/11/2026 17:30.",
     "1. Mở chi tiết PCT-A, tab Nhân sự nhận việc",
     "—",
     "- Ô ngày của An gộp cho cả 2 dòng tuyến đường, hiện 30/11/2026 17:30\n- Tiêu đề nhóm Chi tiết rộng thêm 1 cột, không lệch cột")
g.tc("Màn sửa phiếu công tác không có cột ngày", "P2",
     "PCT-A còn sửa được.",
     "1. Mở Sửa PCT-A, tab Nhân sự nhận việc",
     "—",
     "- Không có cột Ngày gia hạn/kết thúc")
g.tc("Sửa phiếu công tác không làm mất ngày riêng", "P0",
     "PCT-A: An ngày riêng 30/11/2026 17:30.",
     "1. Sửa PCT-A, thêm nhân viên Chi, bấm Lưu\n2. Mở chi tiết PCT-A",
     "Thêm nhân viên: Chi",
     "- An vẫn 30/11/2026 17:30\n- Bình và Chi theo Đến ngày 05/12/2026 17:30")
g.tc("Nút Kết thúc sớm theo ngày riêng của người đăng nhập", "P1",
     "PCT-A: An kết thúc sớm riêng tới 30/11/2026 17:30; hôm nay 02/12/2026; Bình theo phiếu tới 05/12.",
     "1. Đăng nhập An, mở menu hành động PCT-A\n2. Đăng nhập Bình, mở menu hành động PCT-A",
     "—",
     "- An KHÔNG còn nút Kết thúc sớm (đã quá ngày riêng)\n- Bình vẫn có nút Kết thúc sớm")
g.tc("Chấm công theo phiếu công tác dừng ở ngày riêng", "P0",
     "PCT-A: An kết thúc sớm riêng tới 30/11/2026 17:30, Bình theo phiếu tới 05/12.",
     "1. Mở bảng chấm công tháng 12/2026 của An và Bình\n2. Xem các ngày 01–05/12",
     "—",
     "- An KHÔNG còn công tác theo PCT-A từ 01/12\n- Bình vẫn có công tác theo PCT-A tới 05/12")
g.tc("Chấm công kéo dài theo gia hạn riêng", "P0",
     "PCT-A: An gia hạn riêng tới 08/12/2026 17:30, Đến ngày phiếu 05/12.",
     "1. Mở bảng chấm công của An các ngày 06–08/12",
     "—",
     "- An có công tác theo PCT-A tới hết 08/12\n- Bình dừng ở 05/12")
g.tc("Kiểm trùng lịch theo ngày riêng", "P1",
     "PCT-A: An kết thúc sớm riêng tới 30/11/2026 17:30.",
     "1. Tạo phiếu giao công tác mới cho An từ 01/12/2026 8:00\n2. Bấm Lưu",
     "—",
     "- KHÔNG báo trùng lịch với PCT-A\n- Tạo cho Bình cùng thời gian thì vẫn báo trùng")
g.tc("Số ngày công tác ở đề nghị thanh toán theo từng người", "P1",
     "PCT-A (phiếu công tác khác): An kết thúc sớm riêng tới 30/11 (5 ngày), Bình tới 05/12 (10 ngày).",
     "1. Lập đề nghị thanh toán cho PCT-A\n2. Xem số ngày công tác",
     "—",
     "- Tổng số ngày = tổng ngày của từng người (15), không phải 10 × 2\n- Phiếu không ai có ngày riêng thì số ngày như trước")
g.tc("Báo cáo, lịch vẫn theo Đến ngày của phiếu", "P2",
     "PCT-A: An ngày riêng 30/11, Đến ngày phiếu 05/12.",
     "1. Xem lịch làm việc / báo cáo công tác có PCT-A",
     "—",
     "- PCT-A vẫn hiện tới 05/12/2026 (đúng thiết kế, không theo ngày riêng)")

# ---------------------------------------------------------------- X
g.sec("PHÂN QUYỀN")
g.tc("Không có quyền duyệt thì không thấy nút Duyệt", "P0",
     "Tài khoản Bình KHÔNG có quyền \"Trưởng phòng duyệt phiếu giao công tác\"; có phiếu Chờ duyệt.",
     "1. Đăng nhập Bình\n2. " + MENU_DS + "\n3. Mở nút hành động của phiếu Chờ duyệt",
     "—",
     "- Không có mục Duyệt / Từ chối")
g.tc("Có quyền duyệt thì thấy Duyệt / Từ chối", "P0",
     "Tài khoản Trưởng phòng có quyền.",
     "1. Mở nút hành động phiếu Chờ duyệt",
     "—",
     "- Có Duyệt và Từ chối")
g.tc("Chỉ người tạo sửa / xoá phiếu Đang tạo", "P1",
     "An tạo phiếu Đang tạo.",
     "1. Đăng nhập Bình, mở nút hành động phiếu của An",
     "—",
     "- Bình không có Sửa / Xóa\n- An có Sửa / Xóa")
g.tc("Người ngoài phiếu công tác không có nút Gia hạn / Kết thúc sớm", "P1",
     "Tài khoản Dũng không có trong nhân sự nhận việc PCT-A.",
     "1. Đăng nhập Dũng, mở danh sách phiếu giao công tác, nút hành động PCT-A",
     "—",
     "- Không có mục Gia hạn, Kết thúc sớm")

SECTIONS = []
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
for i, (_, title, tcs) in enumerate(g.sections):
    SECTIONS.append((ROMAN[i], title, tcs))

if __name__ == "__main__":
    out = os.path.join(HERE, "testcase - Gia hạn kết thúc sớm theo đối tượng (#10972).xlsx")
    build_chuan(output_file=out, sheet_name="Trang tính1",
                feature_name="#10972 Gia hạn, kết thúc sớm theo đối tượng",
                module_name="Phiếu gia hạn, kết thúc sớm",
                description_block=DESCRIPTION_BLOCK, sections=SECTIONS, loai="phieu")
    print("Ghi:", out)
