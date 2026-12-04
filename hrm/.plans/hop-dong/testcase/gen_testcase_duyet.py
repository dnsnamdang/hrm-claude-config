# -*- coding: utf-8 -*-
"""Testcase LUỒNG DUYỆT Hợp đồng bán hàng HRM — 2 file: (1) Duyệt hợp đồng (Gửi duyệt → TP → Pháp chế → BGĐ → Chờ KH ký
→ KH đã ký → Có hiệu lực, Từ chối / Trả lại sửa / Hủy duyệt / Đóng); (2) Danh sách HĐ chờ duyệt.
Nguồn: design-phase24-trang-thai.md, design-phase26-man-duyet.md, design-phase31-dieu-kien-duyet.md, design-phase32-*.md
+ code origin/gop_db 01/12/2026 (ContractService approve/reject/transferToBgd/cancelApprove/close/confirmCustomerSigned,
ContractController, ContractSupportAccountingService::assertHthtValid, ContractLegalNoteService, ContractNotificationService,
pages/assign/contracts/_id/support-accounting.vue, _id/index.vue, pending-approval/index.vue, sale-hub.js).
Chạy: python3 gen_testcase_duyet.py
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", ".claude", "skills", "testcase-documenter", "assets"))
from tc_chuan import build_chuan  # noqa: E402

MENU_DS = 'Vào phân hệ Bán hàng > nhóm "Hợp đồng bán hàng" > bấm "Hợp đồng (dự án TKT)"'
MENU_CHO = 'Vào menu Bán hàng, khu "Phê Duyệt" > nhóm "HĐ Dự án" > bấm "Danh sách HĐ chờ duyệt"'
DUYET = MENU_CHO + '\n2. Bấm "Duyệt" ở dòng hợp đồng'

SYM = [("⋮", "ba chấm"), (" → ", " > "), ("→", ">"), ("⇒", "thì"), ("−", "-"), ("≤", "<="), ("≥", ">=")]


def clean(t):
    for a, b in SYM:
        t = t.replace(a, b)
    return t


def L(*lines):
    return "\n".join(lines)


def steps(*s):
    return "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(s))


def exp(*s):
    return "\n".join("-  " + x for x in s)


ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


class Doc:
    def __init__(self):
        self.secs = []

    def section(self, title):
        self.secs.append([ROMAN[len(self.secs)], title, []])

    def tc(self, name, pri, pre, stp, data, ex):
        cases = self.secs[-1][2]
        cases.append(("%d" % (len(cases) + 1),) + tuple(clean(x) for x in (name, pri, pre, stp, data, ex)))

    def out(self):
        return [tuple(s) for s in self.secs]


# =====================================================================================================
# FILE 1 — LUỒNG DUYỆT
# =====================================================================================================
DESC_DUYET = [
    ("1. Mục đích tính năng",
     L("Đưa hợp đồng bán hàng từ Đang tạo tới Có hiệu lực qua các bước duyệt: Gửi duyệt (người lập) > Trưởng phòng duyệt > Pháp chế duyệt (chỉ khi hợp đồng sửa mẫu in) > Ban giám đốc duyệt (chỉ khi dính điều kiện, qua Chuyển duyệt BGĐ) > Chờ KH ký > Xác nhận KH đã ký > Có hiệu lực.",
       "Màn Duyệt hợp đồng gồm 3 tab: Hỗ trợ hạch toán · Bản in hợp đồng · Phân tích lãi lỗ, panel thông tin + Tuyến duyệt bên phải, thanh nút dưới đáy.")),
    ("2. Đối tượng được tính / hiển thị",
     L("Trạng thái trong luồng: Đang tạo · Chờ TP duyệt · Chờ pháp chế duyệt · Chờ BGĐ duyệt · Chờ KH ký · KH đã ký · Có hiệu lực · Không duyệt · Đóng.",
       "Bước TP: người có quyền Trưởng phòng duyệt hợp đồng bán hàng VÀ quản lý phòng của hợp đồng.",
       "Bước Pháp chế: người có quyền Pháp chế duyệt hợp đồng bán hàng, hợp đồng thuộc công ty đang làm việc.",
       "Bước BGĐ: chỉ đúng người Ban giám đốc được chọn lúc Chuyển duyệt BGĐ (có quyền Ban giám đốc duyệt hợp đồng bán hàng, cùng công ty).")),
    ("3. Đối tượng bị ẩn / không tính",
     L("Hợp đồng ẩn giá (xem được nhờ quyền Xem hợp đồng ẩn giá, ngoài phạm vi xem thật): không có Duyệt, không vào được màn Duyệt (tự chuyển về màn Chi tiết).",
       "Bước Pháp chế bị bỏ qua khi hợp đồng không sửa mẫu in; bước BGĐ bị bỏ qua khi không dính điều kiện nào.",
       "Phụ lục giảm duyệt trên màn chi tiết phụ lục, không qua màn Duyệt hợp đồng.")),
    ("4. Bộ lọc thời gian áp dụng cho",
     L("Không áp dụng cho màn Duyệt.", "Ngày hiệu lực so với ngày hôm nay: KH đã ký chỉ chuyển Có hiệu lực khi đủ điều kiện hiệu lực VÀ ngày hiệu lực <= hôm nay (lúc xác nhận hoặc lệnh chạy tự động hằng ngày 00:20).")),
    ("5. Cấu trúc dữ liệu / cây phân cấp",
     L("Mỗi lượt duyệt ghi người duyệt từng bước (TP, Pháp chế, BGĐ). Gửi duyệt lại sau Không duyệt xoá trắng người duyệt lượt trước và người BGĐ đã chọn, chạy lại từ Chờ TP duyệt.",
       "Ý kiến Pháp chế: đánh dấu trên bản in, trạng thái Cần sửa > Đã sửa (người lập) > Đạt (Pháp chế); Chưa đạt đưa về Cần sửa.")),
    ("6. Quy tắc cộng dồn / deduplicate",
     L("Hỗ trợ hạch toán được ghi lại ở bước TP và bước BGĐ (theo số đang sửa trên tab), bước Pháp chế chỉ xem.",
       "Nhiều lý do chuyển BGĐ cùng lúc thì liệt kê đủ, mỗi lý do 1 dòng; số lý do ghi trong ngoặc.")),
    ("7. Phân quyền cấp",
     L("Trưởng phòng duyệt hợp đồng bán hàng — bước Chờ TP duyệt, chỉ hợp đồng của phòng mình quản lý (không có phạm vi).",
       "Pháp chế duyệt hợp đồng bán hàng — bước Chờ pháp chế duyệt, hợp đồng của công ty đang làm (không có phạm vi).",
       "Ban giám đốc duyệt hợp đồng bán hàng — bước Chờ BGĐ duyệt (chỉ người được chọn); người có quyền này ở bước TP / Pháp chế được Duyệt thẳng dù dính điều kiện BGĐ.",
       "Xem giá vốn hàng hoá — cần để xem tab Phân tích lãi lỗ (kể cả người duyệt).",
       "Gửi duyệt, Xác nhận KH đã ký, Xác nhận bảo lãnh, Cập nhật ngày mốc: KHÔNG cần quyền, chỉ NGƯỜI LẬP hợp đồng.",
       "Hủy duyệt: chỉ người duyệt bước cuối. Đóng hợp đồng: người lập · người quản lý phòng của hợp đồng · người duyệt bước cuối.")),
    ("8. Cách tính các ô thống kê",
     L("Lý do chuyển BGĐ (bất kỳ lý do nào ⇒ phải Chuyển duyệt BGĐ):",
       "Có doanh số vượt trội / Doanh số vượt trội x% vượt hạn mức y% của phòng · Đổi tỷ lệ / thưởng so với quy chế · Có chi phí dự phòng (mục 16) · Quy chế của phòng yêu cầu chuyển duyệt Ban giám đốc · Bán dưới giá net · Trưởng phòng của phòng không được duyệt hợp đồng · Giá trị HĐ x vượt mức Trưởng phòng được duyệt y · Khách hàng thuộc nhóm không ràng buộc phân chia thị trường · Công nợ khách hàng x vượt hạn mức y · Công nợ nhân viên lập HĐ x vượt hạn mức y.",
       "Ngày hiệu lực: Kể từ ngày ký = ngày ký nhập lúc Xác nhận KH đã ký; Theo bảo lãnh được duyệt = ngày bảo lãnh; Theo ngày đặt cọc lần đầu = ngày thu cọc lần đầu.")),
    ("9. Ghi chú đọc bảng",
     L("Lưu ý: Duyệt / Từ chối / Chuyển duyệt BGĐ xong quay về danh sách nơi đi vào (vào từ HĐ chờ duyệt thì về HĐ chờ duyệt, ngược lại về Danh sách hợp đồng).",
       "Lưu ý: 2 người cùng bấm ở cùng 1 bước thì người sau bị từ chối (trạng thái không hợp lệ), không ghi đè.",
       "Ghi chú Duyệt / Gửi duyệt không bắt buộc, tối đa 255 ký tự; lý do Từ chối / Hủy duyệt / Đóng / ghi chú Chuyển duyệt BGĐ BẮT BUỘC, tối đa 255 ký tự.",
       "Mỗi bước gửi thông báo dạng [HDB] {hành động}: <mã HĐ>. {ghi chú}. Nút Từ chối trên màn Duyệt (tên trạng thái vẫn là Không duyệt).",
       "Lưu ý: chuyển Có hiệu lực / Hết hiệu lực do lệnh chạy tự động hằng ngày lúc 00:20 nếu lúc xác nhận chưa tới ngày.")),
]

D = Doc()

# ---------------------------------------------------------------- I. HIỂN THỊ
D.section("HIỂN THỊ TRANG & TRUY CẬP")
D.tc("Mở màn Duyệt từ HĐ chờ duyệt", "P0", "TP1 có quyền Trưởng phòng duyệt hợp đồng bán hàng, quản lý phòng KD2; HĐ-1 phòng KD2 Chờ TP duyệt.",
     steps("Đăng nhập TP1", MENU_CHO, 'Bấm "Duyệt" ở dòng HĐ-1'), "—",
     exp('Mở màn tiêu đề "Duyệt hợp đồng: <mã HĐ-1> (Chờ TP duyệt)"', "Có 3 tab: Hỗ trợ hạch toán · Bản in hợp đồng · Phân tích lãi lỗ (tab cuối chỉ khi có quyền Xem giá vốn hàng hoá)",
         "Panel phải: thông tin hợp đồng + Tuyến duyệt (Trưởng phòng / Pháp chế / Ban giám đốc), thu gọn / mở được",
         'Thanh đáy: "Duyệt", "Chuyển duyệt BGĐ", "Từ chối", "Quay lại"'))
D.tc("Mở màn Duyệt từ màn Chi tiết", "P1", "Như trên.", steps("Mở màn Chi tiết HĐ-1", 'Bấm "Duyệt"'), "—",
     exp("Sang màn Duyệt hợp đồng của HĐ-1", "Duyệt xong quay về Danh sách hợp đồng"))
D.tc("Mở màn Duyệt từ danh sách hợp đồng", "P1", "Như trên.", steps(MENU_DS, 'Bấm "Duyệt" ở dòng HĐ-1'), "—",
     exp("Không duyệt tại chỗ, chuyển sang màn Duyệt hợp đồng"))
D.tc("Người không duyệt được bước này chỉ xem", "P0", "NV X có quyền xem HĐ-1 (mức Công ty) nhưng không có quyền duyệt.",
     steps("Đăng nhập NV X", "Mở Xem hỗ trợ hạch toán HĐ-1"), "—",
     exp("Tab Hỗ trợ hạch toán chỉ đọc", "Không có Duyệt / Chuyển duyệt BGĐ / Từ chối, chỉ có Quay lại"))
D.tc("Pháp chế chỉ có tab Bản in", "P0", "HĐ-2 Chờ pháp chế duyệt; PC1 có quyền Pháp chế duyệt hợp đồng bán hàng.",
     steps("Đăng nhập PC1", MENU_CHO, "Bấm Duyệt HĐ-2"), "—",
     exp('Chỉ có tab "Bản in hợp đồng" (kèm số ý kiến chưa đạt nếu có)', 'Bên phải bản in có khung "Ý kiến Pháp chế": "Bôi đen đoạn trên bản in để đánh dấu nội dung cần sửa."',
         "Không có tab Hỗ trợ hạch toán, Phân tích lãi lỗ"))
D.tc("Người lập HĐ Không duyệt mở màn Duyệt", "P1", "HĐ-3 của A bị Pháp chế trả lại sửa (Không duyệt) còn 2 ý kiến Cần sửa.",
     steps("Đăng nhập A", "Mở Xem hỗ trợ hạch toán HĐ-3"), "—",
     exp("Thấy đủ tab: Hỗ trợ hạch toán (chỉ xem), Bản in hợp đồng (kèm khung ý kiến + số ý kiến), Phân tích lãi lỗ nếu có quyền",
         'Thanh đáy ghi "Còn 2 ý kiến chưa đánh dấu Đã sửa."; có nút "Sửa hợp đồng"; chưa có "Gửi duyệt lại"'))
D.tc("Hợp đồng ẩn giá không vào màn Duyệt", "P1", "B có quyền Xem hợp đồng ẩn giá, HĐ-4 ngoài phạm vi xem thật của B.",
     steps("Đăng nhập B", "Mở link màn Duyệt của HĐ-4"), "—", exp("Tự chuyển sang màn Chi tiết HĐ-4, không hiện số tiền Hỗ trợ hạch toán"))
D.tc("Mở màn Duyệt của hợp đồng không có quyền xem", "P1", "HĐ-5 phòng khác, C không có quyền xem / duyệt.",
     steps("Đăng nhập C", "Mở link màn Duyệt HĐ-5"), "—", exp("Chuyển sang trang không tìm thấy, không lộ dữ liệu"))
D.tc("Dải nhắc cần Ban giám đốc duyệt", "P0", "HĐ-6 Chờ TP duyệt, có doanh số vượt trội 5% trong khi hạn mức phòng 3%; TP1 không có quyền BGĐ.",
     steps("Đăng nhập TP1", "Mở màn Duyệt HĐ-6"), "—",
     exp('Dải vàng: "Hợp đồng cần Ban giám đốc duyệt (1 lý do). Vui lòng Chuyển duyệt BGĐ." kèm dòng "Doanh số vượt trội 5.00% vượt hạn mức 3.00% của phòng"',
         'KHÔNG có nút "Duyệt"; nút "Chuyển duyệt BGĐ" nổi bật (nút chính)'))
D.tc("Dải nhắc cần Pháp chế duyệt sau TP", "P1", "HĐ-7 Chờ TP duyệt, người lập đã bấm Sửa mẫu in và sửa lời văn.",
     steps("TP1 mở màn Duyệt HĐ-7"), "—",
     exp('Dải: "Hợp đồng cần Pháp chế duyệt sau Trưởng phòng (1 lý do)." - "Người lập sửa lời văn mẫu in so với mẫu gốc"', 'Có nút "Xem phần sửa" mở popup so chữ thêm (xanh) / xoá (đỏ gạch)'))
D.tc("Tab Bản in hợp đồng chia tờ A4", "P1", "HĐ-1 đã chọn mẫu in.", steps("TP1 mở màn Duyệt HĐ-1", 'Bấm tab "Bản in hợp đồng"'), "—",
     exp("Bản in chia tờ A4, có thanh công cụ: trang x/y, phóng to / thu nhỏ, vừa khung, In", "Đổi tab qua lại không phải chia tờ lại, số đang nhập ở tab Hỗ trợ hạch toán không mất"))
D.tc("Tab Phân tích lãi lỗ theo quyền giá vốn", "P1", "TP1 lần 1 có, lần 2 không có quyền Xem giá vốn hàng hoá.",
     steps("TP1 mở màn Duyệt HĐ-1 ở 2 lần"), "—", exp("Có quyền: có tab Phân tích lãi lỗ", "Không có quyền: không có tab, kể cả người BGĐ"))
D.tc("Lịch sử duyệt", "P1", "HĐ-8 đã qua 2 lượt duyệt (1 lần bị Từ chối).",
     steps("Mở màn Duyệt HĐ-8", 'Bấm "Lịch sử duyệt: 2 lượt" ở Tuyến duyệt'), "—",
     exp('Ngăn "Lịch sử duyệt" liệt kê từng lượt: Người lập gửi, Trưởng phòng / Pháp chế / Ban giám đốc duyệt hoặc từ chối, thời điểm, ghi chú',
         'Bước không có ghi chú hiện "Không có ghi chú"; chưa có lượt nào hiện "Chưa có lịch sử duyệt."'))

# ---------------------------------------------------------------- II. GỬI DUYỆT
D.section("GỬI DUYỆT")
D.tc("Gửi duyệt từ màn Chi tiết", "P0", "A lập HĐ-1 Đang tạo, điền đủ mọi ô bắt buộc; TP1 quản lý phòng KD2 của HĐ-1.",
     steps("A mở màn Chi tiết HĐ-1", 'Bấm "Gửi duyệt"', "Nhập ghi chú, bấm Gửi duyệt"), "Ghi chú: Nhờ anh duyệt",
     exp('Popup "Gửi duyệt hợp đồng" có ô Ghi chú (không bắt buộc)', 'Báo "Đã gửi duyệt hợp đồng", HĐ-1 thành Chờ TP duyệt',
         "TP1 nhận thông báo [HDB] Chờ duyệt: <mã HĐ-1>, kèm Người gửi và KH", "TP không quản lý phòng KD2 KHÔNG nhận thông báo"))
D.tc("Chỉ người lập được gửi duyệt", "P0", "HĐ-7 Không duyệt do A lập; B có quyền xem mức Tổng công ty.",
     steps("B mở màn Chi tiết HĐ-7"), "—", exp('B không có nút "Gửi duyệt lại"', "Chỉ A thấy nút"))
D.tc("Ghi chú gửi duyệt quá 255 ký tự", "P2", "—", steps("A bấm Gửi duyệt HĐ-1", "Nhập ghi chú 256 ký tự, Gửi"), "256 ký tự",
     exp("Báo lỗi dưới ô Ghi chú, không gửi"))
D.tc("Gửi duyệt khi còn thiếu ô bắt buộc", "P0", "HĐ-1 thiếu kế hoạch giao hàng và mẫu in.",
     steps("A bấm Gửi duyệt ở màn Chi tiết HĐ-1", "Bấm Gửi duyệt ở popup"), "—",
     exp("Báo tên các mục còn thiếu, chuyển sang màn Sửa", "Màn Sửa hiện sẵn lỗi dưới ô, mở đúng tab, cuộn tới ô đầu", "HĐ-1 vẫn Đang tạo"))
D.tc("Gửi duyệt lại sau Không duyệt", "P0", "HĐ-3 Không duyệt, đã từng qua TP1 duyệt và Chuyển BGĐ cho GĐ1.",
     steps("A sửa HĐ-3, Lưu nháp", 'Bấm "Gửi duyệt lại", Gửi'), "—",
     exp("HĐ-3 về Chờ TP duyệt (chạy lại từ bước TP)", "Dấu duyệt lượt trước và người BGĐ đã chọn bị xoá — GĐ1 không còn thấy HĐ-3 trong HĐ chờ duyệt", 'Dải đỏ "Không duyệt: …" ở màn Chi tiết biến mất'))
D.tc("Còn ý kiến Pháp chế Cần sửa thì chưa gửi duyệt lại", "P0", "HĐ-3 Không duyệt còn 1 ý kiến Pháp chế Cần sửa.",
     steps("A mở màn Chi tiết HĐ-3"), "—",
     exp('Có nút "Ý kiến cần sửa"; KHÔNG có nút "Gửi duyệt lại" tới khi mọi ý kiến đã đánh dấu Đã sửa',
         'Cố gửi (vd từ màn Sửa) bị chặn: "Còn ý kiến Pháp chế ở trạng thái Cần sửa, chưa gửi duyệt lại được."'))

# ---------------------------------------------------------------- III. DUYỆT
D.section("DUYỆT PHIẾU")
D.tc("TP duyệt — không có Pháp chế, không dính BGĐ", "P0", "HĐ-1 Chờ TP duyệt, không sửa mẫu in, không dính lý do BGĐ; TP1 hợp lệ.",
     steps("TP1 mở màn Duyệt HĐ-1", 'Bấm "Duyệt"', "Nhập ghi chú, bấm Duyệt"), "Ghi chú: OK",
     exp('Popup "Duyệt hợp đồng" ô Ghi chú không bắt buộc', 'Báo "Đã duyệt — hợp đồng chờ khách hàng ký", quay về hàng chờ / danh sách', "HĐ-1 thành Chờ KH ký",
         "Người lập nhận [HDB] Đã duyệt: <mã>. Chờ khách hàng ký; Người duyệt: TP1", "Hỗ trợ hạch toán được ghi theo số trên tab"))
D.tc("TP duyệt — hợp đồng sửa mẫu in sang Pháp chế", "P0", "HĐ-7 Chờ TP duyệt, cần pháp chế duyệt.",
     steps("TP1 Duyệt HĐ-7"), "—",
     exp('Báo "Đã duyệt — chuyển Pháp chế duyệt", HĐ-7 thành Chờ pháp chế duyệt',
         "Mọi người có quyền Pháp chế duyệt hợp đồng bán hàng ở công ty nhận [HDB] Chờ duyệt: Bước: Pháp chế; Mẫu in có sửa so với mẫu gốc",
         "Lưu ý: bước TP sang Pháp chế KHÔNG xét điều kiện BGĐ (xét ở bước Pháp chế)"))
D.tc("Ghi chú duyệt quá 255 ký tự", "P2", "—", steps("TP1 bấm Duyệt", "Nhập 256 ký tự, Duyệt"), "256 ký tự",
     exp('Báo "Vui lòng nhập tối đa 255 ký tự.", không duyệt'))
D.tc("Dính điều kiện BGĐ thì không Duyệt được", "P0", "HĐ-6 dính lý do vượt hạn mức; TP1 không có quyền BGĐ.",
     steps("TP1 mở màn Duyệt HĐ-6"), "—",
     exp("Không có nút Duyệt", 'Nếu cố duyệt (tab cũ còn nút) bị chặn: "Hợp đồng cần Ban giám đốc duyệt. Vui lòng Chuyển duyệt BGĐ." kèm danh sách lý do'))
D.tc("Người có quyền BGĐ duyệt thẳng ở bước TP", "P1", "TP2 vừa quản lý phòng của HĐ-6 vừa có quyền Ban giám đốc duyệt hợp đồng bán hàng.",
     steps("TP2 mở màn Duyệt HĐ-6", "Bấm Duyệt"), "—", exp("Có nút Duyệt dù dính lý do BGĐ", "HĐ-6 sang Chờ KH ký"))
D.tc("Từng lý do chuyển BGĐ", "P0", L("Lần lượt dựng 10 hợp đồng, mỗi cái dính đúng 1 điều kiện:", "vượt trội (chế độ Có vượt trội là chuyển / Vượt hạn mức), đổi tỷ lệ-thưởng so với quy chế, chi phí dự phòng mục 16, quy chế phòng có cờ Chuyển duyệt BGĐ, bán dưới giá net, TP không được duyệt, giá trị HĐ vượt mức TP được duyệt, khách thuộc nhóm không ràng buộc phân chia thị trường, công nợ khách / nhân viên vượt hạn mức"),
     steps("TP1 mở màn Duyệt từng hợp đồng"), "—",
     exp("Mỗi hợp đồng hiện đúng 1 lý do, câu như mục 8 phần mô tả (số tiền có dấu phẩy, % 2 số lẻ)", "Hợp đồng dính nhiều điều kiện hiện đủ các lý do, số lý do đúng"))
D.tc("Sửa Hỗ trợ hạch toán làm đổi lý do BGĐ", "P1", "HĐ-9 Chờ TP duyệt chưa dính BGĐ.",
     steps("TP1 mở màn Duyệt HĐ-9", "Ở tab Hỗ trợ hạch toán đổi tỷ lệ so với quy chế"), "—",
     exp('Dải "Hợp đồng cần Ban giám đốc duyệt" hiện ngay với lý do "Đổi tỷ lệ / thưởng so với quy chế", nút Duyệt ẩn'))
D.tc("Hỗ trợ hạch toán không hợp lệ chặn Duyệt", "P0", "HĐ-1 Chờ TP duyệt.",
     steps("TP1 sửa tổng tỷ lệ Doanh số tính thưởng năng suất các phòng thành 90%", "Bấm Duyệt"), "—",
     exp('Báo "Tổng tỷ lệ Doanh số tính thưởng năng suất của các phòng phải là 100%."',
         'Tương tự: "Tổng % phân chia tỷ lệ Thưởng thực hiện hợp đồng phải là 100%." / "Tổng % phân chia tỷ lệ Thưởng năng suất phải là 100%." / "Thưởng thực hiện hợp đồng vượt mức tối đa. Vui lòng giảm mục 14.1."',
         "HĐ-1 giữ Chờ TP duyệt"))
D.tc("Không tìm được quy chế", "P2", "Phòng của HĐ-1 chưa cài quy chế phù hợp.", steps("TP1 Duyệt HĐ-1"), "—",
     exp('Báo "Không tìm được quy chế phù hợp. Vui lòng kiểm tra cài đặt quy chế phòng ban, bộ phận."'))
D.tc("Hàng chưa có giá vốn tại công ty", "P1", "HĐ-1 có hàng PULI-01 chưa có giá vốn ở công ty TPE.", steps("TP1 Duyệt HĐ-1"), "—",
     exp('Báo "Không thể duyệt: hàng hoá chưa có giá vốn tại công ty <tên công ty> (PULI-01). Vui lòng nhập giá vốn ở màn Cập nhật giá bán."', "Mọi bước duyệt đều bị chặn như vậy"))
D.tc("Chuyển duyệt BGĐ", "P0", "HĐ-6 dính lý do BGĐ; GĐ1, GĐ2 có quyền Ban giám đốc duyệt hợp đồng bán hàng ở công ty TPE.",
     steps("TP1 mở màn Duyệt HĐ-6", 'Bấm "Chuyển duyệt BGĐ"', "Chọn GĐ1, nhập ghi chú, bấm Chuyển duyệt"), "Người duyệt: GĐ1\nGhi chú: Vượt hạn mức",
     exp('Popup "Chuyển Ban giám đốc duyệt": dòng "Hợp đồng cần Ban giám đốc duyệt vì:" + lý do; ô "Người duyệt (Ban giám đốc)" chỉ có GĐ1, GĐ2',
         'Báo "Đã chuyển Ban giám đốc duyệt", HĐ-6 thành Chờ BGĐ duyệt',
         "GĐ1 nhận [HDB] Chờ duyệt: Bước: Ban giám đốc; Người chuyển: TP1; Lý do: Vượt hạn mức", "GĐ2 không thấy HĐ-6 trong HĐ chờ duyệt"))
D.tc("Chuyển duyệt BGĐ bỏ trống", "P0", "—", steps("TP1 bấm Chuyển duyệt BGĐ", "Không chọn người, không ghi chú, bấm Chuyển duyệt"), "—",
     exp('Báo cùng lúc: "Vui lòng chọn người Ban giám đốc duyệt" và "Bắt buộc phải nhập" (ô Ghi chú)', "Ghi chú quá 255 ký tự cũng bị chặn"))
D.tc("Chuyển BGĐ khi không dính điều kiện", "P2", "HĐ-1 không dính lý do BGĐ.", steps("TP1 mở màn Duyệt HĐ-1"), "—",
     exp('Vẫn có nút "Chuyển duyệt BGĐ" (nút phụ) bên cạnh Duyệt — cho chuyển tự do như cũ'))
D.tc("Chuyển cho người không có quyền BGĐ", "P2", "GĐ3 vừa bị gỡ quyền BGĐ sau khi popup đã mở.",
     steps("Mở popup Chuyển duyệt BGĐ, chọn GĐ3", "Quản trị gỡ quyền GĐ3", "Bấm Chuyển duyệt"), "—",
     exp('Báo "Người được chọn không có quyền Ban giám đốc duyệt hợp đồng bán hàng ở công ty của hợp đồng."'))
D.tc("BGĐ duyệt", "P0", "HĐ-6 Chờ BGĐ duyệt, GĐ1 được chọn.",
     steps("GĐ1 vào HĐ chờ duyệt, bấm Duyệt HĐ-6", "Có thể sửa Hỗ trợ hạch toán, bấm Duyệt"), "—",
     exp("HĐ-6 thành Chờ KH ký", "Người lập nhận [HDB] Đã duyệt: Chờ khách hàng ký"))
D.tc("BGĐ xác nhận thưởng vượt quy chế", "P1", "HĐ-6 có thưởng thực hiện hợp đồng (14.1) vượt quy chế.",
     steps("GĐ1 bấm Duyệt HĐ-6"), "—",
     exp("Hiện hộp xác nhận thưởng vượt quy chế; đồng ý mới duyệt", 'Không xác nhận thì báo "Tiền thưởng thực hiện hợp đồng vượt quy chế. Vui lòng xác nhận để duyệt."'))
D.tc("Pháp chế đánh dấu ý kiến trên bản in", "P0", "HĐ-2 Chờ pháp chế duyệt; PC1.",
     steps("PC1 mở màn Duyệt HĐ-2", "Bôi đen 1 đoạn trên bản in", 'Nhập "Sửa điều 5 cho rõ", Lưu ý kiến'), "Ý kiến: Sửa điều 5 cho rõ",
     exp("Đoạn được đánh dấu trên tờ in, ý kiến hiện ở khung với trạng thái Cần sửa", 'Thanh đáy: "Còn 1 ý kiến chưa đạt nên chưa Duyệt được."; KHÔNG có Duyệt / Chuyển duyệt BGĐ',
         'Nút đỏ đổi thành "Trả lại sửa (1)"', "Bôi đoạn quá dài thì báo chọn đoạn ngắn hơn"))
D.tc("Pháp chế xoá ý kiến", "P2", "HĐ-2 có 1 ý kiến Cần sửa.", steps("PC1 bấm xoá ý kiến", "Xác nhận"), "—",
     exp('Hỏi "Xóa ý kiến này?"; đồng ý thì ý kiến biến mất', "Chỉ xoá được ý kiến còn Cần sửa"))
D.tc("Pháp chế duyệt khi mọi ý kiến Đạt", "P0", "HĐ-2 lượt 2, người lập đã đánh dấu Đã sửa 1 ý kiến.",
     steps("PC1 mở màn Duyệt HĐ-2", 'Bấm "Đạt" ở ý kiến', "Bấm Duyệt"), "—",
     exp("Ý kiến chuyển Đạt, nút Duyệt hiện", "Không dính BGĐ: HĐ-2 sang Chờ KH ký; dính BGĐ: phải Chuyển duyệt BGĐ",
         'Bấm "Chưa đạt" thì ý kiến về Cần sửa, nút lại thành Trả lại sửa'))
D.tc("Pháp chế duyệt khi còn ý kiến chưa Đạt bị chặn", "P1", "HĐ-2 còn 1 ý kiến Đã sửa chưa chấm Đạt; tab cũ còn nút Duyệt.",
     steps("PC1 bấm Duyệt ở tab cũ"), "—", exp('Báo "Còn ý kiến Pháp chế chưa Đạt, chưa duyệt được."'))
D.tc("Xác nhận KH đã ký — đủ điều kiện hiệu lực", "P0", "HĐ-1 của A Chờ KH ký, Điều kiện hiệu lực = Kể từ ngày ký.",
     steps("A mở màn Chi tiết HĐ-1", 'Bấm "KH đã ký"', "Chọn ngày ký hôm nay, chọn file PDF, Xác nhận"), "Ngày ký: hôm nay\nFile: hd-da-ky.pdf",
     exp('Popup "Xác nhận khách hàng đã ký" có Ngày ký* và file (PDF, ảnh, Word — tối đa 20MB), ghi chú hợp đồng sẽ chuyển Có hiệu lực',
         'Báo "Đã xác nhận khách hàng ký — hợp đồng có hiệu lực", HĐ-1 thành Có hiệu lực, Ngày hiệu lực = ngày ký',
         "A nhận [HDB] Cập nhật: Hợp đồng có hiệu lực từ dd/mm/yyyy"))
D.tc("Xác nhận KH đã ký — chưa đủ điều kiện", "P0", "HĐ-10 Chờ KH ký, Điều kiện hiệu lực = Theo bảo lãnh được duyệt.",
     steps("A xác nhận KH đã ký HĐ-10"), "—",
     exp('Báo "Đã xác nhận khách hàng ký — chờ đủ điều kiện hiệu lực", HĐ-10 thành KH đã ký', 'Xuất hiện nút "Bảo lãnh đã duyệt"'))
D.tc("Xác nhận KH đã ký — kiểm ô nhập", "P1", "HĐ-1 Chờ KH ký.",
     steps("A bấm KH đã ký", "Bỏ trống cả 2 ô, Xác nhận", "Chọn ngày mai", "Chọn file 25MB"), "—",
     exp('"Vui lòng chọn ngày ký", "Vui lòng tải lên file hợp đồng đã ký"', '"Ngày ký không được sau hôm nay"', '"File tối đa 20MB"'))
D.tc("Ngày ký trong quá khứ", "P2", "HĐ-1 Kể từ ngày ký.", steps("A xác nhận với ngày ký 10 ngày trước"), "—",
     exp("HĐ-1 Có hiệu lực ngay, Ngày hiệu lực = ngày ký đã chọn; ngày kết thúc thực hiện tính lại theo ngày này (nếu mốc là Kể từ ngày hiệu lực)"))
D.tc("Xác nhận bảo lãnh được duyệt", "P0", "HĐ-10 KH đã ký, điều kiện Theo bảo lãnh được duyệt.",
     steps("A bấm Bảo lãnh đã duyệt", "Chọn ngày hôm nay + file, Xác nhận"), "—",
     exp('Popup "Xác nhận bảo lãnh được duyệt": Ngày bảo lãnh được duyệt*, File bảo lãnh*', 'Báo "Đã xác nhận bảo lãnh — hợp đồng có hiệu lực", HĐ-10 Có hiệu lực',
         "Bỏ trống báo \"Bắt buộc phải nhập\"; ngày tương lai báo \"Ngày không được sau hôm nay\"", "Nút ẩn sau khi đã xác nhận"))
D.tc("Có hiệu lực tự động khi tới ngày", "P1", "HĐ-11 KH đã ký, ngày hiệu lực tính ra là ngày mai.",
     steps("Xác nhận KH đã ký hôm nay", "Chờ qua 00:20 ngày mai (lệnh tự động)"), "—",
     exp("Hôm nay vẫn KH đã ký", "Sau lệnh chạy: Có hiệu lực, người lập nhận thông báo có hiệu lực"))
D.tc("Cập nhật ngày mốc thực hiện", "P1", "HĐ-12 Có hiệu lực, Mốc tính thời hạn = KH bàn giao mặt bằng, Thời hạn 60 ngày.",
     steps("A bấm \"Cập nhật mốc\" ở màn Chi tiết", "Chọn ngày 01/12/2026, Xác nhận"), "Ngày mốc: 01/12/2026",
     exp('Popup "Cập nhật ngày mốc thực hiện": ngày* + Biên bản (không bắt buộc, tối đa 20MB)', 'Báo "Đã cập nhật ngày mốc thực hiện"; Ngày kết thúc thực hiện = 30/01/2027',
         "Nút vẫn còn để sửa lại; mốc = Kể từ ngày hiệu lực thì không có nút"))

# ---------------------------------------------------------------- IV. KHÔNG DUYỆT
D.section("KHÔNG DUYỆT PHIẾU")
D.tc("TP từ chối", "P0", "HĐ-1 Chờ TP duyệt.",
     steps("TP1 mở màn Duyệt HĐ-1", 'Bấm "Từ chối"', "Nhập lý do, Xác nhận từ chối"), "Lý do: Sai đơn giá",
     exp('Popup "Từ chối hợp đồng", ô "Lý do từ chối*"', 'Báo "Đã không duyệt hợp đồng", quay về danh sách', "HĐ-1 thành Không duyệt",
         "Người lập nhận [HDB] Không duyệt: Người duyệt: TP1; Lý do: Sai đơn giá", 'Màn Chi tiết có dải đỏ "Không duyệt: Sai đơn giá"'))
D.tc("Lý do từ chối bắt buộc", "P0", "—", steps("TP1 bấm Từ chối", "Bỏ trống, Xác nhận", "Nhập 256 ký tự, Xác nhận"), "—",
     exp('"Bắt buộc phải nhập"', '"Vui lòng nhập tối đa 255 ký tự."', "Không đổi trạng thái"))
D.tc("BGĐ từ chối", "P1", "HĐ-6 Chờ BGĐ duyệt, GĐ1.", steps("GĐ1 Từ chối HĐ-6 với lý do"), "—",
     exp("HĐ-6 Không duyệt, người BGĐ đã chọn bị xoá"))
D.tc("Pháp chế trả lại sửa", "P0", "HĐ-2 Chờ pháp chế duyệt, 2 ý kiến Cần sửa.",
     steps("PC1 bấm \"Trả lại sửa (2)\"", "Nhập lý do, bấm Trả lại sửa"), "Lý do: Sửa theo 2 ý kiến",
     exp('Popup "Trả lại sửa": "Gửi 2 ý kiến cho người lập. Sửa xong hợp đồng đi lại từ Trưởng phòng." + ô "Lý do trả lại*"', "HĐ-2 Không duyệt, ý kiến giữ nguyên"))
D.tc("Người lập đánh dấu Đã sửa", "P0", "HĐ-2 Không duyệt, 2 ý kiến Cần sửa.",
     steps("A bấm \"Ý kiến cần sửa\" ở màn Chi tiết", "Sửa mẫu in ở màn Sửa, Lưu nháp", 'Bấm "Đã sửa" ở từng ý kiến, nhập phản hồi'), "Phản hồi: Đã sửa điều 5",
     exp('Popup "Đánh dấu đã sửa" có ô phản hồi', "Ý kiến chuyển Đã sửa", 'Đủ 2 ý kiến Đã sửa thì hiện nút "Gửi duyệt lại"',
         'Màn Sửa còn thay đổi chưa lưu thì nút Đã sửa khoá, nhắc "Lưu nháp trước khi bấm Đã sửa"', "Chỉ người lập bấm được Đã sửa"))
D.tc("Sửa và gửi lại sau Không duyệt", "P0", "HĐ-1 Không duyệt.",
     steps("A sửa HĐ-1, Gửi duyệt lại"), "—", exp("HĐ-1 về Chờ TP duyệt, đi lại từ bước TP (kể cả lần trước đã qua Pháp chế / BGĐ)"))

# ---------------------------------------------------------------- V. HỦY
D.section("HỦY PHIẾU")
D.tc("Hủy duyệt bởi người duyệt bước cuối", "P0", "HĐ-1 Chờ KH ký, TP1 duyệt bước cuối.",
     steps("TP1 mở màn Chi tiết HĐ-1", 'Bấm "Hủy duyệt"', "Nhập lý do, Xác nhận hủy duyệt"), "Lý do: KH đổi số lượng",
     exp('Popup "Hủy duyệt hợp đồng", ô "Lý do hủy duyệt*"', 'Báo "Đã hủy duyệt hợp đồng", HĐ-1 về Không duyệt', 'Dải đỏ "Hủy duyệt: KH đổi số lượng"',
         "Người lập + những người đã duyệt lượt này nhận [HDB] Không duyệt: Hủy duyệt; Người hủy; Lý do"))
D.tc("Hủy duyệt — chỉ người duyệt bước cuối", "P0", "HĐ-6 Chờ KH ký, đã qua TP1 rồi GĐ1 duyệt.",
     steps("TP1 mở Chi tiết HĐ-6", "GĐ1 mở Chi tiết HĐ-6", "A (người lập) mở Chi tiết HĐ-6"), "—",
     exp("TP1 KHÔNG có Hủy duyệt", "GĐ1 có Hủy duyệt", "A không có Hủy duyệt (có Đóng hợp đồng)"))
D.tc("Đóng hợp đồng", "P0", "HĐ-1 Chờ KH ký.",
     steps("A bấm \"Đóng hợp đồng\"", "Nhập lý do, Xác nhận đóng hợp đồng"), "Lý do: Khách hàng không ký",
     exp('Popup "Đóng hợp đồng", ô "Lý do đóng hợp đồng*" (gợi ý "VD: Khách hàng không ký...")', 'Báo "Đã đóng hợp đồng", HĐ-1 thành Đóng',
         'Dải xám "Đã đóng: Khách hàng không ký"', "Hợp đồng Đóng không sửa / xoá / mở lại được", "Người nhận thông báo [HDB] Cập nhật: Đã đóng hợp đồng; Lý do"))
D.tc("Ai được Đóng hợp đồng", "P1", "HĐ-1 Chờ KH ký phòng KD2; TP1 quản lý KD2 nhưng không duyệt bước cuối (GĐ1 duyệt cuối); NV X cùng phòng không quản lý.",
     steps("Lần lượt A, TP1, GĐ1, NV X mở Chi tiết HĐ-1"), "—",
     exp("A, TP1, GĐ1 có nút Đóng hợp đồng", "NV X không có"))
D.tc("Lý do Hủy duyệt / Đóng bắt buộc", "P1", "—", steps("Mở popup Hủy duyệt hoặc Đóng", "Bỏ trống, xác nhận", "Nhập 256 ký tự"), "—",
     exp('"Bắt buộc phải nhập"; quá 255 ký tự bị chặn'))
D.tc("Hủy duyệt / Đóng chỉ ở Chờ KH ký", "P1", "HĐ-1 KH đã ký.", steps("Mở Chi tiết HĐ-1"), "—",
     exp("Không còn nút Hủy duyệt / Đóng hợp đồng", "Không có ở danh sách hợp đồng (chỉ ở màn Chi tiết)"))
D.tc("Không hủy / đóng hợp đồng đã có phụ lục có hiệu lực", "P2", "HĐ gốc có phụ lục Có hiệu lực (trường hợp đặc biệt).",
     steps("Thử Hủy duyệt / Đóng"), "—", exp('Báo "Không thể … hợp đồng đã có phụ lục có hiệu lực: <mã phụ lục>."'))

# ---------------------------------------------------------------- VI. LỊCH SỬ
D.section("LỊCH SỬ THAY ĐỔI")
D.tc("Lịch sử ghi từng bước duyệt", "P1", "HĐ-6 đi trọn: Gửi duyệt > TP chuyển BGĐ > BGĐ duyệt > KH đã ký.",
     steps(MENU_DS, "Menu ba chấm HĐ-6 > Lịch sử"), "—",
     exp("Có dòng cho từng bước: Gửi duyệt, Chuyển duyệt BGĐ, Ban giám đốc duyệt, Xác nhận KH đã ký, Có hiệu lực — người làm, thời điểm, ghi chú/lý do"))
D.tc("Lịch sử Từ chối / Hủy duyệt / Đóng ghi lý do", "P2", "HĐ-1 bị từ chối rồi gửi lại rồi đóng.", steps("Mở Lịch sử HĐ-1"), "—",
     exp("Các dòng Không duyệt, Gửi duyệt lại, Đóng hợp đồng có lý do đúng như đã nhập"))

# ---------------------------------------------------------------- VII. IN
D.section("IN PHIẾU")
D.tc("In từ tab Bản in hợp đồng", "P2", "TP1 đang ở màn Duyệt HĐ-1.", steps('Tab "Bản in hợp đồng", bấm In'), "—",
     exp("Mở hộp in của trình duyệt đúng các tờ A4 như đang thấy (ngắt trang trùng popup In ở màn Chi tiết)"))
D.tc("QR trên bản in theo trạng thái", "P2", "HĐ-1 lần lượt Chờ TP duyệt và Có hiệu lực.", steps("In hợp đồng ở 2 thời điểm"), "—",
     exp("Chờ TP duyệt: không có QR", "Có hiệu lực: có QR trỏ màn Chi tiết hợp đồng"))

# ---------------------------------------------------------------- VIII. RÀNG BUỘC
D.section("RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC")
D.tc("Hai người cùng duyệt 1 bước", "P1", "HĐ-1 Chờ TP duyệt phòng KD2 có 2 TP (TP1, TP3) cùng mở màn Duyệt.",
     steps("TP1 bấm Duyệt", "TP3 bấm Duyệt ở màn đang mở"), "—",
     exp("TP1 thành công", 'TP3 bị từ chối "Trạng thái không hợp lệ", Hỗ trợ hạch toán của TP1 không bị ghi đè'))
D.tc("Người lập sửa lúc đang chờ duyệt", "P1", "HĐ-1 Chờ TP duyệt.", steps("A mở link Sửa HĐ-1"), "—",
     exp('Báo "Hợp đồng đang ở trạng thái "Chờ TP duyệt", không sửa được nữa.", chuyển về Chi tiết'))
D.tc("Có hiệu lực mở các thao tác sau ký", "P1", "HĐ-1 vừa Có hiệu lực, A người lập.", steps("A mở menu ba chấm HĐ-1 ở danh sách"), "—",
     exp("Có Yêu cầu xuất hàng, Lập phụ lục bổ sung / giảm, Thanh lý (nếu có quyền)", "Trước Có hiệu lực các mục này không có"))
D.tc("Hết hiệu lực tự động", "P2", "HĐ-1 Có hiệu lực, Ngày kết thúc thực hiện = hôm qua.", steps("Chờ lệnh tự động 00:20"), "—",
     exp("HĐ-1 thành Hết hiệu lực, người lập nhận thông báo; hợp đồng không có ngày kết thúc thực hiện thì không bao giờ tự Hết hiệu lực"))
D.tc("Duyệt hợp đồng ẩn giá ở màn Chi tiết", "P2", "B có quyền ẩn giá và quyền duyệt TP, HĐ-4 Chờ TP duyệt ngoài phạm vi xem thật của B.",
     steps("B mở Chi tiết HĐ-4"), "—", exp("Không có Duyệt (ẩn giá thì không duyệt được)"))

# ---------------------------------------------------------------- IX. PHÂN QUYỀN
D.section("PHÂN QUYỀN")
D.tc("Trưởng phòng duyệt hợp đồng bán hàng — đúng phòng quản lý", "P0", "TP1 có quyền, quản lý KD2; HĐ-1 phòng KD2, HĐ-5 phòng KD1 cùng Chờ TP duyệt.",
     steps("TP1 mở màn Duyệt HĐ-1", "TP1 mở màn Duyệt HĐ-5"), "—", exp("HĐ-1: có Duyệt / Từ chối", "HĐ-5: không có nút duyệt nào"))
D.tc("Có quyền TP nhưng không quản lý phòng", "P1", "TP4 có quyền nhưng không quản lý phòng nào.", steps("TP4 mở HĐ chờ duyệt"), "—",
     exp('Danh sách trống "Không có hợp đồng nào chờ duyệt."'))
D.tc("Pháp chế duyệt hợp đồng bán hàng — theo công ty đang làm", "P0", "PC1 có quyền ở TPE và ETEK; HĐ-2 (TPE) Chờ pháp chế duyệt.",
     steps("PC1 đang ở công ty ETEK mở màn Duyệt HĐ-2", "Đổi sang TPE, mở lại"), "—", exp("Ở ETEK: không duyệt được", "Ở TPE: duyệt được"))
D.tc("Ban giám đốc duyệt hợp đồng bán hàng — chỉ người được chọn", "P0", "HĐ-6 Chờ BGĐ duyệt, chọn GĐ1; GĐ2 cũng có quyền.",
     steps("GĐ1, GĐ2 lần lượt mở màn Duyệt HĐ-6"), "—", exp("GĐ1 duyệt được", "GĐ2 chỉ xem"))
D.tc("Người duyệt xem được hợp đồng ngoài phạm vi xem", "P1", "TP1 không có quyền xem danh sách hợp đồng nhưng là người duyệt HĐ-1.",
     steps("TP1 bấm thông báo / mở HĐ-1"), "—", exp("Mở được Chi tiết + màn Duyệt HĐ-1, thấy giá", "Sau khi HĐ-1 rời bước của TP1 thì không mở được nữa (nếu không có quyền xem khác)"))
D.tc("Không có quyền duyệt nào", "P0", "NV X không có 3 quyền duyệt.", steps("NV X mở link màn Duyệt HĐ-1"), "—",
     exp("Chỉ xem (nếu có quyền xem) hoặc không vào được; không có nút Duyệt / Từ chối / Chuyển duyệt BGĐ"))
D.tc("Gửi duyệt / KH đã ký / Bảo lãnh / Cập nhật mốc chỉ người lập", "P0", "HĐ-1 do A lập; B có quyền xem mức Công ty và quyền TP.",
     steps("B mở Chi tiết HĐ-1 ở các trạng thái Đang tạo-Không duyệt / Chờ KH ký / KH đã ký"), "—",
     exp("B không thấy Gửi duyệt, KH đã ký, Bảo lãnh đã duyệt, Cập nhật mốc", "A thấy đủ ở đúng trạng thái"))
D.tc("Xem giá vốn hàng hoá — tab Phân tích lãi lỗ", "P1", "GĐ1 không có quyền Xem giá vốn hàng hoá.", steps("GĐ1 mở màn Duyệt HĐ-6"), "—",
     exp("Không có tab Phân tích lãi lỗ"))
D.tc("Đổi quyền giữa thao tác", "P2", "TP1 đang mở màn Duyệt HĐ-1.", steps("Quản trị gỡ quyền TP của TP1", "TP1 bấm Duyệt"), "—",
     exp('Bị từ chối "Bạn không có quyền duyệt bước này của hợp đồng.", HĐ-1 giữ nguyên'))

# =====================================================================================================
# FILE 2 — DANH SÁCH HĐ CHỜ DUYỆT
# =====================================================================================================
DESC_CHO = list(DESC_DUYET)
DESC_CHO[0] = ("1. Mục đích tính năng", "Màn Danh sách HĐ chờ duyệt: gom đúng các hợp đồng / phụ lục đang chờ bước duyệt của chính người đăng nhập (TP / Pháp chế / BGĐ) để duyệt tập trung; cùng bộ lọc, cột, hành động như Danh sách hợp đồng, thêm cột Loại.")
DESC_CHO[1] = ("2. Đối tượng được tính / hiển thị",
               L("Chờ TP duyệt: hợp đồng của phòng mình quản lý (cần quyền Trưởng phòng duyệt hợp đồng bán hàng).",
                 "Chờ pháp chế duyệt: hợp đồng của công ty đang làm (quyền Pháp chế duyệt hợp đồng bán hàng).",
                 "Chờ BGĐ duyệt: hợp đồng công ty đang làm mà mình là người BGĐ được chọn.",
                 "Gồm cả phụ lục bổ sung / phụ lục giảm đang chờ bước của mình (cột Loại)."))
DESC_CHO[3] = ("4. Bộ lọc thời gian áp dụng cho", "Như Danh sách hợp đồng: Ngày ký · Ngày hiệu lực · Ngày hết hạn · Ngày kết thúc thực hiện · Ngày tạo (so theo ngày, gồm 2 đầu mút).")
DESC_CHO[8] = ("9. Ghi chú đọc bảng",
               L("Ô Trạng thái chỉ có 3 lựa chọn: Chờ TP duyệt · Chờ pháp chế duyệt · Chờ BGĐ duyệt.",
                 'Góc bảng có ô "Tổng: N" = số hợp đồng chờ duyệt khớp bộ lọc.',
                 "Mục menu ẩn hẳn với người không có quyền duyệt nào; mở link trực tiếp ra trang không tìm thấy.",
                 "Duyệt / Từ chối / Chuyển BGĐ xong quay lại đúng màn này."))

C = Doc()
C.section("HIỂN THỊ TRANG & TRUY CẬP")
C.tc("Mở màn từ menu", "P0", "TP1 có quyền Trưởng phòng duyệt hợp đồng bán hàng, quản lý KD2; KD2 có 3 hợp đồng Chờ TP duyệt.",
     steps("Đăng nhập TP1", MENU_CHO), "—",
     exp('Mở màn "HĐ chờ duyệt", bảng có 3 dòng, ô "Tổng: 3"',
         "Cột: STT · Mã hợp đồng · Loại · Mã báo giá · Khách hàng · Ngày ký · Ngày hiệu lực · Ngày hết hiệu lực · Giá trị hợp đồng · Giá trị phát sinh · Người tạo · Ngày tạo · Người cập nhật · Ngày cập nhật · Trạng thái · Hành động",
         "Có Xuất Excel, Cấu hình cột hiển thị; không có nút Tạo hợp đồng"))
C.tc("Không có hợp đồng nào chờ", "P1", "GĐ2 có quyền BGĐ nhưng chưa được chọn duyệt hợp đồng nào.", steps("Đăng nhập GĐ2", MENU_CHO), "—",
     exp('Bảng hiện "Không có hợp đồng nào chờ duyệt.", Tổng: 0'))
C.tc("Có cả phụ lục chờ duyệt", "P1", "KD2 có 1 hợp đồng và 1 phụ lục bổ sung, 1 phụ lục giảm Chờ TP duyệt.", steps("TP1", MENU_CHO), "—",
     exp("Cột Loại ghi đúng Hợp đồng / Phụ lục bổ sung / Phụ lục giảm", "Phụ lục giảm hiện giá trị âm (-…)", "Bấm mã phụ lục giảm mở màn chi tiết phụ lục giảm; mã hợp đồng / PLBS mở màn Chi tiết hợp đồng"))
C.tc("Hành động trên dòng", "P0", "Như trên.", steps("TP1", MENU_CHO, "Quan sát cột Hành động"), "—",
     exp("Dòng hợp đồng / PLBS: Duyệt (đi màn Duyệt hợp đồng)", "Dòng phụ lục giảm: Duyệt mở màn chi tiết phụ lục giảm", "Không có Xem hỗ trợ hạch toán ở dòng đang có Duyệt"))
C.tc("Phân trang, sắp xếp", "P2", "Có 25 hợp đồng chờ.", steps(MENU_CHO, "Sang trang 2", "Sắp xếp theo Giá trị hợp đồng"), "—",
     exp("20 dòng / trang, STT liên tục", "Sắp xếp xong về trang 1"))

C.section("TÌM KIẾM & LỌC DANH SÁCH")
C.tc("Ô Trạng thái chỉ 3 bước duyệt", "P0", "PC1 vừa có quyền TP (quản lý KD2) vừa có quyền Pháp chế.", steps(MENU_CHO, "Mở Bộ lọc, mở ô Trạng thái"), "—",
     exp("Chỉ có: Chờ TP duyệt · Chờ pháp chế duyệt · Chờ BGĐ duyệt", "Chọn Chờ pháp chế duyệt chỉ còn hợp đồng ở bước Pháp chế"))
C.tc("Tìm nhanh, lọc khác như danh sách hợp đồng", "P1", "Có HĐ-1 khách KH01.", steps(MENU_CHO, 'Gõ "KH01" + Enter', "Lọc Khách hàng, Ngày tạo"), "—",
     exp("Chỉ lọc trong tập chờ duyệt của mình, không lộ hợp đồng khác", "Làm mới xoá điều kiện, giữ phạm vi chờ duyệt"))

C.section("DUYỆT PHIẾU")
C.tc("Duyệt xong quay về hàng chờ", "P0", "HĐ-1 Chờ TP duyệt.", steps(MENU_CHO, "Bấm Duyệt HĐ-1", "Duyệt ở màn Duyệt hợp đồng"), "—",
     exp("Quay về HĐ chờ duyệt (không về danh sách hợp đồng)", "HĐ-1 biến khỏi danh sách, Tổng giảm 1"))
C.tc("Từ chối / Chuyển BGĐ xong quay về hàng chờ", "P1", "HĐ-6 dính BGĐ.", steps(MENU_CHO, "Duyệt HĐ-6 > Chuyển duyệt BGĐ cho GĐ1"), "—",
     exp("Về HĐ chờ duyệt, HĐ-6 biến khỏi danh sách TP1", "HĐ-6 xuất hiện trong HĐ chờ duyệt của GĐ1"))
C.tc("Hợp đồng đi qua các bước", "P1", "HĐ-7 sửa mẫu in.", steps("TP1 duyệt HĐ-7", "PC1 mở HĐ chờ duyệt"), "—",
     exp("HĐ-7 rời danh sách TP1, vào danh sách PC1 với trạng thái Chờ pháp chế duyệt"))

C.section("XUẤT DANH SÁCH EXCEL")
C.tc("Xuất Excel hàng chờ", "P1", "TP1 có 3 hợp đồng chờ.", steps(MENU_CHO, "Xuất Excel, Xuất"), "—",
     exp("Tải tệp danh_sach_hop_dong_cho_duyet.xlsx, đúng 3 dòng và các cột đã chọn"))

C.section("PHÂN QUYỀN")
C.tc("Không có quyền duyệt nào — ẩn menu", "P0", "NV X không có 3 quyền duyệt.", steps("Đăng nhập NV X", 'Mở khu "Phê Duyệt"', "Mở link màn HĐ chờ duyệt"), "—",
     exp('Không có mục "Danh sách HĐ chờ duyệt"', "Mở link ra trang không tìm thấy"))
C.tc("Trưởng phòng duyệt hợp đồng bán hàng — chỉ phòng quản lý", "P0", "TP1 quản lý KD2; KD1 có 2 hợp đồng Chờ TP duyệt.", steps("TP1", MENU_CHO), "—",
     exp("Chỉ hợp đồng KD2, không có hợp đồng KD1"))
C.tc("Pháp chế duyệt hợp đồng bán hàng — theo công ty đang làm", "P0", "PC1 có quyền ở TPE, ETEK; TPE có 2, ETEK có 1 hợp đồng Chờ pháp chế duyệt.",
     steps("PC1 ở TPE mở màn", "Đổi sang ETEK, mở lại"), "—", exp("Ở TPE thấy 2, ở ETEK thấy 1"))
C.tc("Ban giám đốc duyệt hợp đồng bán hàng — chỉ hợp đồng được chọn", "P0", "HĐ-6 chuyển cho GĐ1.", steps("GĐ1 và GĐ2 mở màn"), "—",
     exp("GĐ1 thấy HĐ-6", "GĐ2 không thấy"))
C.tc("Nhiều quyền duyệt cùng lúc", "P1", "NV Y có quyền TP (KD2) + Pháp chế.", steps("NV Y mở màn"), "—",
     exp("Thấy cả hợp đồng Chờ TP duyệt của KD2 lẫn Chờ pháp chế duyệt của công ty"))
C.tc("Quyền Xem hợp đồng ẩn giá thu hẹp hàng chờ", "P2", "TP1 có quyền ẩn giá + mức xem Bộ phận; HĐ-4 phòng KD2 ngoài phạm vi xem thật.",
     steps("TP1 mở màn"), "—", exp("HĐ-4 không có trong hàng chờ (hợp đồng ẩn giá không duyệt được)"))

# =====================================================================================================
for doc, desc, name, fname in [
    (D, DESC_DUYET, "Duyệt hợp đồng bán hàng", "Duyet hop dong"),
    (C, DESC_CHO, "Danh sách HĐ chờ duyệt", "Danh sach HD cho duyet"),
]:
    print("=====", name)
    build_chuan(os.path.join(HERE, "testcase - Hop dong ban hang - %s.xlsx" % fname), "Testcase", name, "Hợp đồng bán hàng",
                [(a, clean(b)) for a, b in desc], doc.out(), "phieu")
