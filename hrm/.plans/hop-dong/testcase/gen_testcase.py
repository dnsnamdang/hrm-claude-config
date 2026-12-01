# -*- coding: utf-8 -*-
"""Testcase Hợp đồng bán hàng HRM — màn Danh sách + Lập + Sửa hợp đồng.
Nguồn: .plans/hop-dong/ (design.md, design-phase11..40, plan.md, ra-soat-*) + code origin/gop_db 01/12/2026
(pages/assign/contracts/index.vue, _id/edit.vue, ContractController, ContractService, ContractStoreRequest,
ContractViewScope, Catalog quyền sale.php). Chạy: python3 gen_testcase.py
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

OUT = os.path.join(HERE, "testcase - Hop dong ban hang (Danh sach, Lap, Sua).xlsx")

MENU = 'Vào phân hệ Bán hàng → nhóm "Hợp đồng bán hàng" → bấm "Hợp đồng (dự án TKT)"'
LAP = MENU + '\n2. Bấm nút "Tạo hợp đồng"'


def L(*lines):
    return "\n".join(lines)


def steps(*s):
    return "\n".join("%d. %s" % (i + 1, x) for i, x in enumerate(s))


def exp(*s):
    return "\n".join("-  " + x for x in s)


DESCRIPTION_BLOCK = [
    ("1. Mục đích tính năng",
     L("Quản lý hợp đồng bán hàng lập từ báo giá đã trúng thầu (1 báo giá → 1 hợp đồng).",
       "Màn Danh sách: tra cứu, lọc, xuất Excel, thao tác nhanh trên từng hợp đồng.",
       "Màn Lập / Sửa: nhập thông tin hợp đồng, các bên ký kết, vượt trội / giảm giá dòng hàng cha, khuyến mại, phòng thực hiện, kế hoạch giao hàng, tiến độ thanh toán, mẫu in, đính kèm; Lưu nháp hoặc Gửi duyệt.")),
    ("2. Đối tượng được tính / hiển thị",
     L("Danh sách chỉ hiện HỢP ĐỒNG GỐC (không hiện phụ lục bổ sung / phụ lục giảm).",
       "16 trạng thái theo vòng đời: Đang tạo · Không duyệt · Chờ TP duyệt · Chờ pháp chế duyệt · Chờ BGĐ duyệt · Chờ KH ký · KH đã ký · Có hiệu lực · Đóng · Đang thực hiện · Hết hiệu lực · Gia hạn chờ duyệt · Chờ quyết toán · Đang quyết toán · Đã quyết toán · Đã thanh lý.",
       "Trạng thái do hệ thống tự chuyển theo nghiệp vụ, người dùng không tự chọn. 4 trạng thái Gia hạn chờ duyệt / Chờ quyết toán / Đang quyết toán / Đã quyết toán CHƯA có luồng dẫn tới (chỉ có trong ô lọc).",
       "Báo giá được chọn để lập: trạng thái Trúng thầu + do chính mình lập + chưa có hợp đồng + tiền VNĐ.")),
    ("3. Đối tượng bị ẩn / không tính",
     L("Hợp đồng Đang tạo của NGƯỜI KHÁC bị ẩn ở mọi mức quyền (chỉ người lập thấy hợp đồng Đang tạo của mình).",
       "Phụ lục bổ sung, phụ lục giảm không hiện ở danh sách hợp đồng (xem ở menu Phụ lục hợp đồng).",
       "Báo giá ngoại tệ, báo giá chưa trúng thầu, báo giá người khác lập, báo giá đã có hợp đồng: không có trong popup chọn báo giá.",
       "Hợp đồng ngoài phạm vi xem thật nhưng xem được nhờ quyền Xem hợp đồng ẩn giá: mọi ô tiền hiện *****.")),
    ("4. Bộ lọc thời gian áp dụng cho",
     L("5 ô khoảng ngày (cột phải bộ lọc), so theo NGÀY (bỏ giờ), gồm cả 2 đầu mút:",
       "Ngày ký · Ngày hiệu lực · Ngày hết hạn · Ngày kết thúc thực hiện · Ngày tạo.",
       "Hợp đồng chưa có ngày tương ứng (vd chưa ký) không khớp khi lọc theo ngày đó.")),
    ("5. Cấu trúc dữ liệu / cây phân cấp",
     L("Hợp đồng: Thông tin hợp đồng + Các bên ký kết (Bên A công ty, Bên B khách hàng) + 7 tab: Chi tiết hợp đồng · Khuyến mại · Thực hiện · Giao hàng · Điều khoản thanh toán · Mẫu in · Đính kèm.",
       "Bảng Chi tiết hợp đồng: A — Hàng hoá (nhóm La Mã I, I.1; hàng cha → hàng con) + B — Dịch vụ & Chi phí khác (nhãn DV / CP) + C — Chi phí vận chuyển (khi báo giá có phí vận chuyển) + dòng TỔNG.",
       "Dòng hàng chép nguyên từ báo giá, KHÔNG sửa SL / đơn giá; chỉ dòng CHA nhập Vượt trội/đv và Giảm giá.",
       "Mã hợp đồng sinh tự động: HĐ_{mã công ty}_{mã phòng}_{2 số năm}_{STT 4 số}_{Số hợp đồng nhập tay}.")),
    ("6. Quy tắc cộng dồn / deduplicate",
     L("Dòng TỔNG = A + B (+ C); phần hàng hoá chỉ cộng dòng CHA (dòng con là thành phần của cha).",
       "Bảng Tổng hợp thanh toán: dòng giá trị 0 không hiện (luôn hiện Tổng giá trị hợp đồng, Thưởng NVKD).",
       "Cột Giá trị sau phụ lục = giá trị hợp đồng gốc + tổng phụ lục bổ sung Có hiệu lực − tổng phụ lục giảm Có hiệu lực.",
       "Một báo giá chỉ lập được 1 hợp đồng; lập rồi thì báo giá biến khỏi popup chọn.")),
    ("7. Phân quyền cấp",
     L("Xem danh sách hợp đồng dự án TKT — mức: Tổng công ty / Công ty / Phòng ban / Bộ phận (mọi mức luôn thấy hợp đồng mình lập; không có quyền ⇒ chỉ thấy hợp đồng mình lập).",
       "Xem hợp đồng ẩn giá — thấy mọi hợp đồng (trừ Đang tạo của người khác), hợp đồng ngoài phạm vi xem thật hiện ***** ở ô tiền, ẩn Duyệt / Hỗ trợ hạch toán / In hợp đồng.",
       "Sửa hợp đồng — cần để nhập Vượt trội / Giảm giá / Khuyến mại ở MÀN SỬA (màn Lập không cần).",
       "Trưởng phòng duyệt hợp đồng bán hàng · Pháp chế duyệt hợp đồng bán hàng · Ban giám đốc duyệt hợp đồng bán hàng — quyết định nút Duyệt trên danh sách.",
       "Thanh lý hợp đồng — nút Thanh lý (kèm: người lập + Có hiệu lực).",
       "Lập / Sửa / Xóa / Gửi duyệt KHÔNG cần quyền riêng: chỉ NGƯỜI LẬP; Lập phải là người lập báo giá; Sửa / Xóa chỉ khi Đang tạo hoặc Không duyệt.")),
    ("8. Cách tính các ô thống kê",
     L("Ô 'Hiển thị a–b / N': a là dòng đầu trang, N là tổng hợp đồng khớp bộ lọc; mặc định 20 dòng / trang.",
       "Thành tiền = SL × Đơn giá bán; TT sau điều chỉnh = (Đơn giá bán + Vượt trội/đv) × SL; TT sau GG = TT sau điều chỉnh − giảm giá; Tiền VAT = TT sau GG × VAT%; TT sau VAT = TT sau GG + Tiền VAT.",
       "Ngày hiệu lực tự tính: Kể từ ngày ký ⇒ = Ngày ký; Theo bảo lãnh được duyệt ⇒ = ngày bảo lãnh; Theo ngày đặt cọc lần đầu ⇒ theo đặt cọc.",
       "Tiến độ thanh toán: Số tiền = % thanh toán × Tổng giá trị hợp đồng; tổng các đợt phải bằng giá trị hợp đồng (lệch ≤ 1 đồng).",
       "Giảm giá tổng: khoản theo % = % × (tổng giá bán hàng cha + dịch vụ/chi phí + phí vận chuyển, KHÔNG cộng vượt trội).")),
    ("9. Ghi chú đọc bảng",
     L("Lưu ý: Lưu nháp VẪN bắt Số hợp đồng, Tài khoản ngân hàng Bên A, Người ký, Chức danh người ký, Người đại diện (khách tổ chức) / Số CCCD/CMND (khách cá nhân), Lắp đặt, ≥ 1 đợt thanh toán.",
       "Lưu ý: chỉ khi Gửi duyệt mới bắt Điều kiện hiệu lực, Thời hạn thực hiện (ngày) > 0, Mốc tính thời hạn, % đóng góp mỗi phòng đủ 100%, kế hoạch giao hàng, chi tiết tiến độ thanh toán, mẫu in, phân bổ giảm giá tổng, khuyến mại còn hiệu lực — mọi lỗi báo CÙNG LÚC.",
       "Ngày ký KHÔNG bắt buộc (chỉ có khi Xác nhận KH đã ký ở màn Chi tiết). Ngày bảo lãnh / Ngày mốc thực hiện KHÔNG nhập ở form (nhập bằng nút ở màn Chi tiết).",
       "Số tiền định dạng có dấu phẩy ngăn nghìn (1,234,567). Ngày dạng dd/mm/yyyy; Ngày tạo / cập nhật kèm giờ phút.",
       "Nút không dùng được thì ẨN hẳn (không làm mờ). Hành động trên danh sách khớp nút màn Chi tiết.")),
]

S = []  # (roman, title, [cases])


def section(roman, title):
    S.append([roman, title, []])


SYM = [("menu ⋮", "menu ba chấm"), ("⋮", "ba chấm"), (" → ", " > "), ("→", ">"), ("⇒", "thì"), ("−", "-"), ("≤", "<="), ("≥", ">=")]


def clean(t):
    for a, b in SYM:
        t = t.replace(a, b)
    return t


def tc(name, pri, pre, stp, data, ex):
    cases = S[-1][2]
    cases.append(("%d" % (len(cases) + 1),) + tuple(clean(x) if isinstance(x, str) else x for x in (name, pri, pre, stp, data, ex)))


# ============================================================ I
section("I", "HIỂN THỊ TRANG & TRUY CẬP")
tc("Mở màn danh sách từ menu", "P0", "Tài khoản A có quyền Xem danh sách hợp đồng dự án TKT mức Công ty; công ty có 25 hợp đồng.",
   steps("Đăng nhập tài khoản A", MENU),
   "—",
   exp('Mở màn "Danh sách hợp đồng"', 'Có khối "Bộ lọc danh sách" (mặc định thu gọn) và bảng "Danh sách hợp đồng"',
       'Góc phải bảng có nút "Tạo hợp đồng", "Xuất Excel" (xanh lá) và nút biểu tượng "Cấu hình cột hiển thị"'))
tc("Đủ cột mặc định đúng thứ tự", "P0", "Có ít nhất 1 hợp đồng trong phạm vi xem.",
   steps(MENU, "Quan sát hàng tiêu đề bảng"), "—",
   exp("Mặc định hiện hết cột theo thứ tự: STT · Mã hợp đồng · Mã báo giá · Khách hàng · Ngày ký · Ngày hiệu lực · Ngày hết hiệu lực · Giá trị hợp đồng · Giá trị sau phụ lục · Giá trị phát sinh · Người tạo · Ngày tạo · Người cập nhật · Ngày cập nhật · Trạng thái · Hành động",
       "STT và Mã hợp đồng ghim bên trái khi cuộn ngang"))
tc("Định dạng dữ liệu từng cột", "P1", "Hợp đồng HĐ-1: khách KH01 - Công ty An Phát, người liên hệ Nguyễn Văn B • 0901234567, giá trị 1,234,567,000.",
   steps(MENU, "Tìm dòng HĐ-1, quan sát từng ô"), "Mã khách: KH01",
   exp("Mã hợp đồng là liên kết, bấm mở màn Chi tiết hợp đồng (chuột phải mở được tab mới)",
       'Khách hàng hiện "KH01 - Công ty An Phát", dòng phụ xám "Người liên hệ: Nguyễn Văn B • 0901234567"',
       "Ngày ký / hiệu lực / hết hiệu lực dạng dd/mm/yyyy; Ngày tạo / cập nhật dạng dd/mm/yyyy HH:mm",
       "Các cột tiền căn phải, có dấu phẩy ngăn nghìn: 1,234,567,000",
       'Người tạo / Người cập nhật dạng "Tên nhân viên - Mã phòng"'))
tc("Trạng thái hiện nhãn màu", "P1", "Có hợp đồng ở các trạng thái Đang tạo, Chờ TP duyệt, Có hiệu lực, Không duyệt.",
   steps(MENU, "Quan sát cột Trạng thái"), "—",
   exp("Mỗi dòng có nhãn màu: Đang tạo xám, Chờ TP duyệt cam, Có hiệu lực xanh dương, Không duyệt đỏ, KH đã ký xanh lá",
       "Cột Trạng thái nằm ngay trước cột Hành động"))
tc("Chỉ hiện hợp đồng gốc, không hiện phụ lục", "P0", "HĐ-1 Có hiệu lực có 1 phụ lục bổ sung HĐ-1_PLBS1 và 1 phụ lục giảm.",
   steps(MENU, 'Gõ "HĐ-1" ở ô tìm nhanh, Enter'), "Từ khoá: HĐ-1",
   exp("Chỉ có 1 dòng HĐ-1", "KHÔNG có dòng HĐ-1_PLBS1 hay phụ lục giảm",
       "Cột Giá trị sau phụ lục = giá trị HĐ-1 + giá trị PLBS Có hiệu lực − giá trị phụ lục giảm Có hiệu lực"))
tc("Danh sách trống khi không khớp lọc", "P1", "—",
   steps(MENU, 'Gõ "XYZ_KHONG_TON_TAI" ở ô tìm nhanh, Enter'), "Từ khoá: XYZ_KHONG_TON_TAI",
   exp('Bảng hiện "Không có dữ liệu phù hợp bộ lọc."', "Không báo lỗi, phân trang về 0"))
tc("Phân trang mặc định 20 dòng", "P0", "Phạm vi xem có 45 hợp đồng.",
   steps(MENU, "Quan sát chân bảng"), "—",
   exp("Trang 1 hiện 20 dòng, STT 1–20", "Tổng ghi 45 hợp đồng, có 3 trang"))
tc("Chuyển trang, STT liên tục", "P1", "Phạm vi xem có 45 hợp đồng.",
   steps(MENU, "Bấm sang trang 2", "Bấm trang cuối"), "—",
   exp("Trang 2: STT 21–40", "Trang 3: STT 41–45, nút Sau / Cuối bị khoá ở trang cuối"))
tc("Đổi số dòng / trang thì về trang 1", "P1", "Phạm vi xem có 45 hợp đồng, đang ở trang 2.",
   steps(MENU, "Sang trang 2", "Đổi số dòng / trang sang 50"), "Số dòng: 50",
   exp("Về trang 1, hiện đủ 45 dòng trên 1 trang"))
tc("Sắp xếp mặc định theo Ngày tạo mới nhất", "P0", "HĐ-1 tạo 01/11/2026, HĐ-2 tạo 20/11/2026.",
   steps(MENU), "—", exp("HĐ-2 đứng trên HĐ-1 (Ngày tạo giảm dần)"))
tc("Sắp xếp tăng / giảm theo cột", "P1", "Có ≥ 3 hợp đồng giá trị khác nhau.",
   steps(MENU, "Bấm tiêu đề cột Giá trị hợp đồng", "Bấm lần nữa"), "—",
   exp("Lần 1 xếp theo một chiều, lần 2 đảo chiều", "Sau khi sắp xếp, về trang 1",
       "Các cột sắp xếp được: Mã hợp đồng, Ngày ký, Ngày hiệu lực, Ngày hết hiệu lực, Giá trị hợp đồng, Giá trị phát sinh, Ngày tạo, Ngày cập nhật",
       "Cột Mã báo giá, Khách hàng, Giá trị sau phụ lục, Người tạo, Trạng thái KHÔNG sắp xếp được"))
tc("Sắp xếp giữ nguyên khi chuyển trang", "P2", "Phạm vi có 45 hợp đồng.",
   steps(MENU, "Sắp xếp Giá trị hợp đồng tăng dần", "Sang trang 2"), "—",
   exp("Trang 2 tiếp tục thứ tự tăng dần, không lặp / mất dòng giữa 2 trang"))
tc("Hành động trên dòng theo trạng thái — HĐ Đang tạo của mình", "P0", "Tài khoản A lập HĐ-3 trạng thái Đang tạo.",
   steps(MENU, "Quan sát cột Hành động dòng HĐ-3", "Mở menu ⋮"), "—",
   exp("Hiện Sửa (bút chì) và Xóa (thùng rác đỏ) là 2 nút chính",
       "Menu ⋮ có: Xem hỗ trợ hạch toán, In hợp đồng, Lịch sử",
       "KHÔNG có Duyệt, Thanh lý, Lập phụ lục, Yêu cầu xuất hàng"))
tc("Hành động trên dòng — HĐ Có hiệu lực của mình", "P0", "Tài khoản A (có quyền Thanh lý hợp đồng) lập HĐ-4 Có hiệu lực, có ngày hiệu lực, còn hàng chưa yêu cầu xuất.",
   steps(MENU, "Mở menu ⋮ dòng HĐ-4"), "—",
   exp("KHÔNG có Sửa, Xóa",
       "Có: Xem hỗ trợ hạch toán, Thanh lý, Lập phụ lục bổ sung, Lập phụ lục giảm, Yêu cầu xuất hàng, In hợp đồng, Lịch sử",
       "Có YC hạch toán DV / CP / VC khi hợp đồng có dịch vụ / chi phí / vận chuyển chưa yêu cầu hạch toán"))
tc("Hành động trên dòng — HĐ của người khác", "P1", "Tài khoản A có quyền Xem mức Công ty; HĐ-5 Có hiệu lực do B lập.",
   steps(MENU, "Mở menu ⋮ dòng HĐ-5"), "—",
   exp("Không có Sửa, Xóa, Thanh lý, Lập phụ lục, Yêu cầu xuất hàng, YC hạch toán", "Chỉ có Xem hỗ trợ hạch toán, In hợp đồng, Lịch sử"))
tc("Bấm Duyệt đi sang màn Duyệt", "P1", "Tài khoản TP có quyền Trưởng phòng duyệt hợp đồng bán hàng, quản lý phòng của HĐ-6 Chờ TP duyệt.",
   steps("Đăng nhập TP", MENU, "Bấm Duyệt ở dòng HĐ-6"), "—",
   exp("Không duyệt tại chỗ — chuyển sang màn Duyệt hợp đồng (Hỗ trợ hạch toán) của HĐ-6", "Menu dòng này không còn mục Xem hỗ trợ hạch toán (đã có Duyệt)"))
tc("Lối vào Tạo hợp đồng", "P0", "—",
   steps(MENU, 'Bấm "Tạo hợp đồng"'), "—",
   exp('Mở màn "Lập hợp đồng", ô Báo giá nguồn ghi "Chưa chọn báo giá" kèm nút "Chọn"'))

# ============================================================ II
section("II", "TÌM KIẾM & LỌC DANH SÁCH")
tc("Tìm nhanh theo mã hợp đồng (một phần)", "P0", "Có HĐ_TPE_HN_KD2_26_0001_ABC.",
   steps(MENU, 'Gõ "0001_ABC" vào ô tìm nhanh', "Bấm Enter"), "Từ khoá: 0001_ABC",
   exp("Ra đúng hợp đồng có mã chứa chuỗi", "Chưa bấm Enter thì danh sách chưa lọc"))
tc("Tìm nhanh theo số hợp đồng, mã báo giá, mã KH, tên KH, MST", "P0", "HĐ-1: số HĐ 123/2026, báo giá BG-2026-00311, KH01 - Công ty An Phát, MST 0101234567.",
   steps(MENU, "Lần lượt gõ từng từ khoá + Enter"), L("123/2026", "BG-2026-00311", "KH01", "An Phát", "0101234567"),
   exp("Mỗi từ khoá đều ra HĐ-1", "Placeholder ô: Tìm theo mã hợp đồng, số hợp đồng, mã báo giá, mã khách hàng, tên khách hàng, MST"))
tc("Tìm nhanh không phân biệt hoa thường, cắt khoảng trắng", "P1", "Khách Công ty An Phát.",
   steps(MENU, 'Gõ "  an phát  " + Enter'), "Từ khoá:   an phát  ",
   exp("Vẫn ra hợp đồng của Công ty An Phát"))
tc("Tìm nhanh ký tự đặc biệt", "P2", "—", steps(MENU, "Gõ %_' + Enter"), "Từ khoá: %_'",
   exp("Không lỗi trang, trả đúng (thường là rỗng)", "Ký tự % / _ không làm ra toàn bộ danh sách"))
tc("Tìm nhanh không vượt phạm vi quyền", "P0", "Tài khoản A chỉ có quyền mức Bộ phận; HĐ-9 thuộc bộ phận khác có khách An Phát.",
   steps("Đăng nhập A", MENU, 'Gõ "An Phát" + Enter'), "Từ khoá: An Phát",
   exp("KHÔNG ra HĐ-9 (ngoài phạm vi)", "Chỉ ra hợp đồng An Phát trong phạm vi bộ phận + hợp đồng mình lập"))
tc("Lọc Công ty – Phòng ban – Bộ phận – Người tạo", "P0", "Tài khoản quyền Xem mức Tổng công ty; HĐ-1 công ty TPE phòng KD2 do NV C tạo.",
   steps(MENU, "Mở Bộ lọc", "Chọn Công ty TPE → Phòng ban KD2 → Người tạo NV C"), "Công ty: TPE\nPhòng ban: KD2\nNgười tạo: NV C",
   exp("Chọn xong tự tìm, không cần bấm Tìm", "Chỉ ra hợp đồng do NV C tạo thuộc phòng KD2", 'Nhãn ô thứ 4 là "Người tạo"'))
tc("Ô Công ty / Phòng ban khoá theo mức quyền", "P1", "Tài khoản quyền Xem mức Phòng ban.",
   steps(MENU, "Mở Bộ lọc"), "—", exp("Ô Công ty không chọn được công ty khác", "Ô Phòng ban chỉ có các phòng mình quản lý"))
tc("Lọc Khách hàng (tìm từ xa)", "P1", "KH01 có 2 hợp đồng.",
   steps(MENU, 'Ô Khách hàng gõ "KH01", chọn'), "Khách hàng: KH01",
   exp("Chọn xong tự tìm, ra 2 hợp đồng của KH01", "Bấm x xoá chọn thì trở lại danh sách đầy đủ"))
tc("Lọc Trạng thái chọn nhiều", "P0", "Có 3 HĐ Chờ TP duyệt, 4 HĐ Có hiệu lực, 2 HĐ Đang tạo của mình.",
   steps(MENU, "Ô Trạng thái chọn Chờ TP duyệt và Có hiệu lực"), "Trạng thái: Chờ TP duyệt, Có hiệu lực",
   exp("Ra 7 hợp đồng", "Ô Trạng thái có đủ 16 trạng thái theo thứ tự vòng đời (Đang tạo … Đã thanh lý)"))
tc("Lọc Nhóm ngành — hợp đồng có / không gắn Dự án TKT", "P1", "HĐ-1 từ báo giá gắn dự án nhóm ngành Thép; HĐ-2 từ báo giá độc lập chọn nhóm ngành Thép.",
   steps(MENU, "Ô Nhóm ngành chọn Thép"), "Nhóm ngành: Thép",
   exp("Ra cả HĐ-1 và HĐ-2", "Nhóm ngành đã khoá mà còn hợp đồng dùng vẫn có trong danh sách chọn, có biểu tượng ổ khóa trước tên"))
tc("Lọc Ứng dụng (chọn nhiều) kết hợp Nhóm ngành", "P1", "HĐ-1 dự án ứng dụng Băng tải; HĐ-2 từ báo giá độc lập (không có ứng dụng).",
   steps(MENU, "Chọn Nhóm ngành Thép", "Ô Ứng dụng tick Băng tải"), "Ứng dụng: Băng tải",
   exp("Chỉ ra HĐ-1", "Lưu ý: khi đã chọn Ứng dụng thì hợp đồng từ báo giá độc lập (không có dự án) KHÔNG khớp"))
tc("Lọc 5 khoảng ngày", "P0", "HĐ-1 ký 05/11/2026, hiệu lực 05/11, hết hạn 31/12, kết thúc thực hiện 04/01/2027, tạo 01/11.",
   steps(MENU, "Lần lượt lọc từng ô: Ngày ký 05/11–05/11; Ngày hiệu lực 01/11–30/11; Ngày hết hạn 31/12–31/12; Ngày kết thúc thực hiện 01/01/2027–10/01/2027; Ngày tạo 01/11–01/11"),
   "Như bước thực hiện",
   exp("Mỗi lần lọc đều ra HĐ-1 (tính cả ngày đầu mút)", "5 ô ngày nằm một cột bên phải khối bộ lọc",
       "Hợp đồng chưa ký không ra khi lọc Ngày ký"))
tc("Lọc Bảng giá, Người duyệt, Lắp đặt", "P1", "HĐ-1 bảng giá Đại lý, người duyệt TP D, có lắp đặt.",
   steps(MENU, "Chọn Bảng giá Đại lý", "Chọn Người duyệt TP D", "Chọn Lắp đặt Có"), "Bảng giá: Đại lý\nNgười duyệt: TP D\nLắp đặt: Có",
   exp("Mỗi ô chọn xong tự tìm, kết quả là giao của các điều kiện", 'Người duyệt hiện dạng "Tên - Mã phòng - Mã NV"'))
tc("Lọc Hàng hoá theo mã / tên / model", "P1", "HĐ-1 có hàng mã PULI-01, model M300.",
   steps(MENU, 'Ô Hàng hoá (mã, tên, model) gõ "M300" + Enter'), "Hàng hoá: M300",
   exp("Ra HĐ-1", "Gõ chưa Enter thì chưa tìm"))
tc("Lọc Giá trị hợp đồng từ – đến", "P1", "HĐ-1 giá trị 100,000,000; HĐ-2 500,000,000.",
   steps(MENU, "Nhập từ 200,000,000 đến 600,000,000 + Enter"), "Từ: 200,000,000\nĐến: 600,000,000",
   exp("Chỉ ra HĐ-2", "Chỉ nhập 1 đầu vẫn lọc đúng (≥ hoặc ≤)"))
tc("Lọc Phòng thực hiện và Phòng hỗ trợ", "P1", "HĐ-1 phòng chính KD1, hỗ trợ KD3; HĐ-2 phòng chính KD3.",
   steps(MENU, "Ô Phòng thực hiện chọn KD3", "Làm mới, ô Phòng hỗ trợ chọn KD3"), "Phòng: KD3",
   exp("Phòng thực hiện = KD3 ⇒ ra HĐ-1 và HĐ-2 (khớp cả chính lẫn hỗ trợ)", "Phòng hỗ trợ = KD3 ⇒ chỉ ra HĐ-1"))
tc("Kết hợp nhiều ô lọc, tổng + phân trang tính lại", "P1", "Có 45 hợp đồng, 22 hợp đồng Có hiệu lực của KH01.",
   steps(MENU, "Đứng ở trang 3", "Lọc Trạng thái Có hiệu lực + Khách hàng KH01"), "—",
   exp("Về trang 1, tổng ghi 22, có 2 trang"))
tc("Làm mới xoá hết điều kiện lọc", "P0", "Đang lọc 3 điều kiện.",
   steps(MENU, 'Bấm "Làm mới"'), "—",
   exp("Mọi ô lọc và ô tìm nhanh về trống, sắp xếp về Ngày tạo giảm dần", "Danh sách tải lại đúng 1 lần, về trang 1"))
tc("Ghi nhớ bộ lọc khi đi màn khác rồi quay lại", "P1", "—",
   steps(MENU, "Lọc Trạng thái Có hiệu lực", "Bấm mã 1 hợp đồng sang màn Chi tiết", "Bấm Quay lại"), "Trạng thái: Có hiệu lực",
   exp("Bộ lọc Có hiệu lực vẫn giữ, danh sách đúng kết quả lọc", "Sau 10 phút không dùng thì bộ lọc không còn được ghi nhớ"))
tc("Cài đặt bộ lọc: ẩn / hiện, kéo đổi thứ tự ô", "P2", "—",
   steps(MENU, "Mở Cài đặt bộ lọc", "Bỏ tick ô Bảng giá, kéo Trạng thái lên đầu, Lưu"), "—",
   exp("Ô Bảng giá ẩn, Trạng thái đứng đầu", "Tải lại trang vẫn giữ cài đặt"))

# ============================================================ III
section("III", "THÊM MỚI")
tc("Lập hợp đồng từ nút trên báo giá (khoá báo giá)", "P0", "Tài khoản A lập BG-01 Trúng thầu, VNĐ, chưa có hợp đồng.",
   steps("Mở chi tiết báo giá BG-01", 'Bấm "Lập hợp đồng"'), "—",
   exp('Mở màn "Lập hợp đồng", ô Báo giá nguồn hiện BG-01 (bấm mở báo giá ở tab mới)', 'KHÔNG có nút "Chọn / Đổi" báo giá',
       "Bảng Chi tiết hợp đồng nạp đủ dòng hàng, dịch vụ, vận chuyển của BG-01"))
tc("Chọn báo giá bằng popup", "P0", "Tài khoản A có 3 báo giá Trúng thầu VNĐ chưa có hợp đồng.",
   steps(LAP, 'Bấm "Chọn" ở ô Báo giá nguồn', "Bấm 1 dòng"), "—",
   exp('Popup "Chọn báo giá trúng thầu" liệt kê 3 báo giá: #, Mã báo giá, Khách hàng, Tổng (sau VAT)',
       'Ghi chú: "Chỉ hiện báo giá Trúng thầu, do bạn lập, chưa có hợp đồng."',
       'Chọn xong popup đóng, form nạp dữ liệu báo giá, nút đổi thành "Đổi"'))
tc("Popup không liệt kê báo giá không đủ điều kiện", "P0", "A có: BG-02 Chờ duyệt; BG-03 Trúng thầu nhưng USD; BG-04 Trúng thầu đã có hợp đồng; BG-05 Trúng thầu do B lập.",
   steps(LAP, 'Bấm "Chọn"', "Tìm lần lượt BG-02…BG-05"), "—",
   exp("Không báo giá nào trong 4 báo giá trên xuất hiện", 'Không có kết quả thì hiện "Không có báo giá phù hợp"'))
tc("Tìm trong popup theo mã / tên khách", "P1", "BG-01 khách An Phát.", steps(LAP, 'Bấm "Chọn"', 'Gõ "an phát"'), "an phát",
   exp("Danh sách lọc theo mã báo giá hoặc tên khách"))
tc("Lưu khi chưa chọn báo giá", "P0", "—", steps(LAP, 'Bấm "Lưu nháp"'), "—",
   exp('Báo "Vui lòng chọn báo giá trước khi lưu hợp đồng.", không tạo hợp đồng', "Khối Thông tin hợp đồng tự mở nếu đang thu gọn"))
tc("Điền sẵn Bên A, Bên B từ báo giá", "P0", "BG-01 của công ty TPE, khách tổ chức KH01 có 1 người đại diện Trần Văn E - Giám đốc.",
   steps(LAP, "Chọn BG-01", "Quan sát khối Các bên ký kết"), "—",
   exp("Bên A: Tên công ty, Mã số thuế, Địa chỉ, Điện thoại điền sẵn, CHỈ ĐỌC (ô nền xám, không mờ, chọn copy được chữ)",
       "Tài khoản ngân hàng Bên A KHÔNG chọn sẵn",
       'Bên B: nhãn loại khách (vd "Doanh nghiệp tư nhân"), Tên khách hàng, MST, Địa chỉ, Người liên hệ, SĐT liên hệ, Email khách hàng chỉ đọc',
       "Người đại diện chọn sẵn Trần Văn E, Chức vụ đại diện = Giám đốc (chỉ đọc)"))
tc("Ô chỉ đọc lấy từ báo giá", "P1", "BG-01 bảng giá Đại lý, bảo hành 12 tháng, gắn dự án nhóm ngành Thép.",
   steps(LAP, "Chọn BG-01"), "—",
   exp("Bảng giá = Đại lý (chỉ đọc)", "Bảo hành (tháng) = 12 (chỉ đọc)",
       'Nhãn ô "Nhóm ngành (theo Dự án TKT)" = Thép; báo giá không gắn dự án thì nhãn là "Nhóm ngành"',
       "Địa chỉ giao hàng (tab Giao hàng) lấy theo địa chỉ giao hàng của báo giá, sửa được"))
tc("Mặc định phòng thực hiện, đợt thanh toán", "P1", "A thuộc phòng KD2.",
   steps(LAP, "Chọn BG-01", "Mở tab Thực hiện, rồi Điều khoản thanh toán"), "—",
   exp('Tab Thực hiện: thẻ "Chính" = phòng KD2, nhân viên = A với 100%, góc thẻ ghi Σ 100%', 'Tab Điều khoản thanh toán có sẵn 1 đợt 100% (Số tiền = Tổng giá trị hợp đồng), ô Thanh toán và Điều kiện thanh toán còn trống ("-- Chọn --")'))
tc("Lưu nháp bỏ trống — báo đỏ đồng thời mọi ô bắt buộc", "P0", "Đã chọn BG-01 (khách tổ chức), xoá Người đại diện.",
   steps(LAP, "Chọn BG-01", "Bỏ trống Số hợp đồng, Tài khoản ngân hàng, Người ký, Người đại diện", 'Bấm "Lưu nháp"'), "—",
   exp('Cùng lúc báo đỏ dưới ô: "Vui lòng nhập số hợp đồng", "Vui lòng chọn tài khoản ngân hàng công ty", "Vui lòng chọn người ký", "Vui lòng chọn chức danh người ký", "Vui lòng chọn người đại diện"',
       "Trang cuộn tới ô lỗi đầu tiên, không tạo hợp đồng", "Sửa 1 ô thì chỉ lỗi ô đó mất"))
tc("Khách cá nhân bắt Số CCCD/CMND", "P0", "BG-06 khách cá nhân Nguyễn Văn F.",
   steps(LAP, "Chọn BG-06", "Bỏ trống Số CCCD/CMND", 'Bấm "Lưu nháp"'), "—",
   exp('Bên B nhãn "Cá nhân"; có ô Số CCCD/CMND*, Nơi cấp, Ngày cấp; Người đại diện / Chức vụ đại diện là ô gõ tự do',
       'Báo "Vui lòng nhập số CCCD/CMND"', "KHÔNG có ô Mã số thuế / Người liên hệ của tổ chức"))
tc("Khách tổ chức không bắt CCCD", "P1", "BG-01 khách tổ chức.", steps(LAP, "Chọn BG-01"), "—",
   exp("Không có ô CCCD/CMND", "Người đại diện là ô chọn bắt buộc từ danh sách người đại diện của khách"))
tc("Số hợp đồng — đúng / vượt độ dài", "P1", "—", steps(LAP, "Chọn BG-01, điền đủ ô bắt buộc", "Nhập Số hợp đồng 256 ký tự", "Lưu nháp"),
   "Số hợp đồng: 256 ký tự",
   exp("Báo lỗi dưới ô Số hợp đồng, không tạo", "Nhập 255 ký tự thì lưu được"))
tc("Mã hợp đồng sinh theo quy tắc", "P0", "A thuộc công ty mã TPE, phòng HN_KD2; năm 2026 phòng đã có 3 hợp đồng.",
   steps(LAP, "Chọn BG-01, điền đủ, Số hợp đồng = ABC", "Lưu nháp"), "Số hợp đồng: ABC",
   exp('Báo "Đã tạo hợp đồng", chuyển sang màn Chi tiết', "Mã hợp đồng = HĐ_TPE_HN_KD2_26_0004_ABC", "Trạng thái Đang tạo"))
tc("Ngày ký không bắt buộc", "P1", "—", steps(LAP, "Chọn BG-01, điền đủ ô bắt buộc, bỏ trống Ngày ký", "Lưu nháp"), "—",
   exp("Lưu được, Ngày ký trống", "Ngày hiệu lực hiện (theo ngày ký) khi Điều kiện hiệu lực = Kể từ ngày ký"))
tc("Điều kiện hiệu lực tự tính Ngày hiệu lực", "P1", "—",
   steps(LAP, "Chọn BG-01", "Chọn Điều kiện hiệu lực lần lượt 3 giá trị, có Ngày ký 05/11/2026"),
   L("Kể từ ngày ký", "Theo ngày đặt cọc lần đầu", "Theo bảo lãnh được duyệt"),
   exp("Kể từ ngày ký ⇒ Ngày hiệu lực 05/11/2026", "Theo ngày đặt cọc lần đầu ⇒ (theo đặt cọc lần đầu)",
       "Theo bảo lãnh được duyệt ⇒ (chờ ngày bảo lãnh duyệt)", "Ô Ngày hiệu lực chỉ đọc",
       "Form KHÔNG có ô Ngày bảo lãnh được duyệt / Ngày mốc thực hiện"))
tc("Lưu nháp không bắt thời hạn thực hiện", "P1", "—",
   steps(LAP, "Chọn BG-01, điền đủ ô bắt buộc lưu nháp, bỏ trống Điều kiện hiệu lực, Thời hạn thực hiện (ngày), Mốc tính thời hạn", "Lưu nháp"),
   "—", exp("Lưu được (3 ô này chỉ bắt khi Gửi duyệt)", "Mốc tính thời hạn có 4 lựa chọn: Kể từ ngày hiệu lực · KH bàn giao mặt bằng · KH bàn giao childpart · 2 bên chốt thiết kế"))
tc("Lắp đặt bắt buộc chọn", "P0", "—", steps(LAP, "Chọn BG-01, không chọn Lắp đặt ở tab Giao hàng", "Lưu nháp"), "—",
   exp('Báo "Vui lòng chọn có lắp đặt hay không", tab Giao hàng có dấu đỏ và tự mở khi khối trên không có lỗi'))
tc("Địa chỉ giao hàng tối đa 500 ký tự", "P2", "—", steps(LAP, "Chọn BG-01, nhập Địa chỉ giao hàng 501 ký tự", "Lưu nháp"), "501 ký tự",
   exp('Báo "Vui lòng nhập tối đa 500 ký tự.", tab Giao hàng đỏ, chữ không bị cắt'))
tc("Chọn người ký tự điền chức danh", "P1", "NV G có 1 chức danh Giám đốc; NV H có 2 chức danh.",
   steps(LAP, "Chọn BG-01", "Người ký chọn G", "Đổi sang H"), "—",
   exp("Chọn G ⇒ Chức danh người ký tự chọn Giám đốc", "Chọn H ⇒ Chức danh xoá trắng, phải chọn 1 trong 2",
       'Người ký hiện dạng "Tên - Mã phòng - Mã NV"'))
tc("Tài khoản ngân hàng Bên A chọn từ danh sách", "P1", "Công ty có 2 tài khoản.",
   steps(LAP, "Chọn BG-01", "Mở ô Tài khoản ngân hàng Bên A"), "—",
   exp('Mỗi lựa chọn dạng "Số TK - Tiền tệ tại Ngân hàng…"', "Chọn xong rê chuột thấy đủ nhãn khi bị cắt"))
tc("Thêm tài khoản ngân hàng Bên B ngay tại form", "P1", "Khách KH01 chưa có tài khoản ngân hàng.",
   steps(LAP, "Chọn BG-01", 'Bấm nút "+" cạnh ô Tài khoản ngân hàng Bên B', "Nhập Số TK 123456, Ngân hàng VCB, Lưu"),
   "Số TK: 123456\nNgân hàng: VCB",
   exp("Popup ghi khách hàng chỉ đọc; bắt buộc Số TK và Ngân hàng", "Lưu xong tài khoản mới được chọn sẵn ở ô",
       "Nhập trùng số TK đã có của khách ⇒ báo trùng, không lưu", "Tài khoản ngân hàng Bên B KHÔNG bắt buộc"))
tc("Nhập Vượt trội/đv ở dòng cha", "P0", "BG-01: dòng cha PULI-01 SL 2, đơn giá 10,000,000, VAT 10%.",
   steps(LAP, "Chọn BG-01", "Dòng PULI-01 nhập Vượt trội/đv 500,000"), "Vượt trội/đv: 500,000",
   exp("TT sau điều chỉnh = 21,000,000; TT sau GG = 21,000,000; Tiền VAT 2,100,000; TT sau VAT 23,100,000",
       'Bảng Tổng hợp thanh toán có dòng "Doanh số vượt trội" 1,000,000', "Dòng con KHÔNG có ô nhập (chỉ hiện số)"))
tc("Giảm giá mặt hàng: quy đổi % ↔ ₫/đv", "P0", "BG-01 phương thức GG mặt hàng; dòng PULI-01 đơn giá 10,000,000.",
   steps(LAP, "Chọn BG-01", "Nhập GG (%) = 10", "Xoá, nhập GG (₫/đv) = 2,000,000"), "GG (%): 10\nGG (₫/đv): 2,000,000",
   exp("Nhập 10% ⇒ GG (₫/đv) = 1,000,000, Đơn giá sau GG 9,000,000", "Nhập 2,000,000 ⇒ GG (%) = 20"))
tc("Giảm giá mặt hàng vượt giới hạn", "P0", "Dòng PULI-01 đơn giá 10,000,000; vận chuyển 1,000,000.",
   steps(LAP, "Chọn BG-01", "Nhập GG (%) 120", "Nhập GG (₫/đv) 11,000,000", "Nhập GG vận chuyển 2,000,000", "Lưu nháp"), "—",
   exp('Báo đỏ dưới ô: "GG (%) phải trong 0–100%", "GG không được lớn hơn đơn giá bán", "GG vận chuyển không được lớn hơn chi phí"',
       "Không tự kéo số về giới hạn; không tạo hợp đồng"))
tc("Giảm giá tổng: khoản GG + phân bổ", "P0", "BG-07 phương thức GG tổng, khoản GG 5% trên nền 200,000,000.",
   steps(LAP, "Chọn BG-07", 'Quan sát khối "Giảm giá tổng đơn hàng"', 'Bấm "Phân bổ tự động", xác nhận'), "—",
   exp("Khối có cột Loại GG, Kiểu, Giá trị, Thành tiền GG; khoản 5% ⇒ 10,000,000",
       "Cột bảng hàng đổi thành GG phân bổ tự động + Phân bổ GG (tiêu đề có Còn: X)",
       'Phân bổ tự động hỏi xác nhận, xong báo "Đã cập nhật cột Phân bổ GG theo phân bổ tự động", Còn: 0'))
tc("Giảm giá tổng: Xóa phân bổ và lưu nháp khi lệch", "P1", "BG-07 đã phân bổ đủ.",
   steps(LAP, "Chọn BG-07", 'Bấm "Xóa phân bổ", xác nhận', "Lưu nháp"), "—",
   exp("Cột Phân bổ GG về 0, Còn: 10,000,000 (đỏ)", "Lưu nháp VẪN được khi phân bổ lệch"))
tc("Khoản giảm giá tổng không hợp lệ", "P1", "BG-07.", steps(LAP, "Chọn BG-07", "Thêm khoản GG không chọn Loại GG, Giá trị 0", "Lưu nháp"), "—",
   exp('Báo lỗi tại khoản: thiếu Loại GG; giá trị phải > 0; % không quá 100', "Không tạo hợp đồng"))
tc("Báo giá Không GG — chọn phương thức trên hợp đồng", "P1", "BG-08 phương thức Không GG.",
   steps(LAP, "Chọn BG-08", 'Ở hàng tab chọn "Giảm giá: GG mặt hàng"', "Nhập GG 5% 1 dòng", 'Đổi sang "GG tổng"'), "—",
   exp('Ô "Giảm giá:" có Không GG / GG mặt hàng / GG tổng', "Chọn GG mặt hàng ⇒ hiện ô GG (%) / GG (₫/đv)",
       'Đổi phương thức khi đã có số ⇒ hỏi "Thay đổi phương thức sẽ xóa dữ liệu giảm giá hiện tại. Tiếp tục?"; Hủy thì giữ phương thức cũ'))
tc("Báo giá đã chọn phương thức thì không đổi được", "P2", "BG-01 GG mặt hàng.", steps(LAP, "Chọn BG-01"), "—",
   exp('Không có ô "Giảm giá:" ở hàng tab'))
tc("Bảng Chi tiết hợp đồng — cấu trúc", "P1", "BG-01 có 2 nhóm hàng, hàng cha có 2 con, 2 dịch vụ (1 DV, 1 CP), phí vận chuyển 1,500,000.",
   steps(LAP, "Chọn BG-01", "Quan sát bảng"), "—",
   exp("Dòng mục A — Hàng hoá, B — Dịch vụ & Chi phí khác (2 dòng), C — Chi phí vận chuyển, có tổng phụ",
       "Dòng nhóm số La Mã I, I.1, có Thành tiền · Sau VAT, bấm thu gọn được",
       "Dòng con lùi lề, STT dạng 1.1; dòng cha có nút thu gọn hàng con và nhãn 'n hàng con'",
       "Dịch vụ có nhãn DV (xanh), chi phí có nhãn CP (cam)",
       "Cột TT sau VAT ghim bên phải khi cuộn ngang; khung cao tối đa 500px, dòng TỔNG luôn thấy"))
tc("Ẩn con / Hiện con dòng cha", "P2", "Dòng cha có 2 hàng con.", steps(LAP, "Chọn BG-01", 'Bấm "Ẩn con" ở dòng cha'), "—",
   exp('Hàng con ẩn, nút đổi thành "Hiện con"', "Lưu nháp, mở Sửa vẫn giữ trạng thái Ẩn con"))
tc("Tổng hợp thanh toán", "P0", "BG-01: hàng 103,572,000; DV 30,780,000; CP 2,160,000; VC 1,620,000 (đã gồm VAT).",
   steps(LAP, "Chọn BG-01", "Quan sát khối dưới bảng"), "—",
   exp("Khối Tổng hợp thanh toán canh phải: Hàng hóa, Dịch vụ, Chi phí, Vận chuyển, (Doanh số vượt trội), (Giảm giá đơn hàng), Tổng trước thuế, VAT, Tổng giá trị hợp đồng 138,132,000, Thưởng NVKD",
       "Dòng giá trị 0 không hiện", "Thưởng NVKD nhập được, kèm (x%) nếu có"))
tc("Tab con Tổng hợp theo VAT", "P2", "BG-01 có hàng VAT 8% và 10%.", steps(LAP, "Chọn BG-01", "Bấm tab con Tổng hợp theo VAT"), "—",
   exp("Hiện bảng tổng theo từng mức VAT, chỉ đọc"))
tc("Khuyến mại chép từ báo giá", "P1", "BG-09 có chương trình KM-01 (đã hết hiệu lực) với 1 quà.",
   steps(LAP, "Chọn BG-09", "Mở tab Khuyến mại", "Điền đủ, Lưu nháp"), "—",
   exp("Tab Khuyến mại có KM-01 và quà như báo giá", "Màn Lập KHÔNG chặn lưu vì chương trình hết hiệu lực"))
tc("Phòng thực hiện: thêm phòng hỗ trợ, nhân viên", "P1", "—",
   steps(LAP, "Chọn BG-01", 'Tab Thực hiện bấm "Thêm phòng hỗ trợ"', 'Chọn phòng KD3, "Thêm nhân viên" X 60% và Y 30%'), "—",
   exp('Thẻ "Hỗ trợ 1" hiện Σ 90% màu đỏ', 'Ghi chú: "Mỗi phòng phải đủ 100% đóng góp mới trình duyệt được."',
       "Lưu nháp vẫn được khi chưa đủ 100%"))
tc("Kế hoạch giao hàng: thêm đợt", "P0", "BG-01 có 2 dòng cha SL 2 và 5.",
   steps(LAP, "Chọn BG-01", 'Tab Giao hàng bấm thẻ "Thêm đợt"', "Chọn ngày 10/12/2026, tick cả 2 dòng, Lưu đợt"), "—",
   exp('Thẻ "ĐỢT 1" hiện trong dải đợt (sắp theo ngày), có nút Sửa đợt / Xóa đợt',
       "Chỉ dòng hàng CHA được xếp vào đợt", 'Có ô "Số ngày cảnh báo giao hàng"'))
tc("Kế hoạch giao hàng: ngày đến trước ngày từ", "P1", "—",
   steps(LAP, "Chọn BG-01", "Thêm đợt từ 10/12/2026 đến 05/12/2026", "Lưu nháp"), "—",
   exp("Báo lỗi ngày đến phải ≥ ngày từ; định dạng kế hoạch giao hàng bị chặn cả khi Lưu nháp"))
tc("Tiến độ thanh toán: thêm đợt, tự tính số tiền", "P0", "Tổng giá trị hợp đồng 100,000,000.",
   steps(LAP, "Chọn báo giá", "Tab Điều khoản thanh toán, sửa đợt 1 còn 30%", 'Bấm "Thêm đợt"'), "—",
   exp("Bảng cột: Lần · Thanh toán* · % thanh toán* · Số tiền · Số tiền thanh toán* · Điều kiện thanh toán* · Số ngày / Đợt giao · Hạn dự kiến · Nội dung bổ sung",
       "Đợt 1 Số tiền 30,000,000; đợt mới tự điền 70% = 70,000,000",
       "Thanh toán có Tạm ứng / Đặt cọc / Thanh toán"))
tc("Tiến độ thanh toán: cảnh báo lệch tổng", "P1", "Tổng 100,000,000.",
   steps(LAP, "Chọn báo giá", "Sửa tay Số tiền thanh toán đợt 1 thành 90,000,000"), "—",
   exp("Hiện cảnh báo tổng số tiền các đợt khác giá trị hợp đồng (chỉ cảnh báo, Lưu nháp vẫn được)"))
tc("Xóa hết đợt thanh toán", "P0", "—", steps(LAP, "Chọn báo giá", "Xóa đợt duy nhất", "Lưu nháp"), "—",
   exp('Báo "Vui lòng nhập ít nhất 1 đợt thanh toán", tab Điều khoản thanh toán đỏ'))
tc("Tab Mẫu in: chọn mẫu chép lời văn", "P1", "Danh mục mẫu in loại Hợp đồng bán hàng có HD-02A.",
   steps(LAP, "Chọn báo giá", "Tab Mẫu in, chọn Mẫu hợp đồng HD-02A"), "—",
   exp('Lời văn hiện dạng các tờ A4, chữ khoá (chỉ dàn trang được)', 'Có nút "Sửa mẫu in"', 'Tab con "Mẫu in phụ lục hàng hoá" điền sẵn mẫu đầu tiên',
       'Chưa chọn mẫu: "Chọn mẫu sẽ chép lời văn vào hợp đồng này."'))
tc("Sửa mẫu in bật cờ Pháp chế", "P1", "Đã chọn mẫu HD-02A.",
   steps(LAP, "Chọn báo giá", 'Tab Mẫu in bấm "Sửa mẫu in"', "Đồng ý", "Sửa 1 câu lời văn"), "—",
   exp('Hỏi "Chọn sửa mẫu in thì hợp đồng này cần gửi duyệt qua Pháp chế. Bạn chắc chắn cần sửa?"',
       'Đồng ý ⇒ nhãn "Cần pháp chế duyệt", nút "Xem thay đổi", "Khôi phục mẫu gốc"; chữ sửa được',
       "Đổi cỡ chữ / ngắt trang khi chưa bấm Sửa mẫu in KHÔNG bật cờ"))
tc("Khôi phục mẫu gốc và đổi mẫu", "P2", "Đang ở chế độ Cần pháp chế duyệt.",
   steps(LAP, 'Bấm "Khôi phục mẫu gốc", xác nhận', "Chọn mẫu khác, xác nhận"), "—",
   exp("Khôi phục ⇒ lời văn về mẫu gốc, mất nhãn Cần pháp chế duyệt",
       'Đổi mẫu khi đã có nội dung ⇒ hỏi "Đổi mẫu hợp đồng"; Hủy thì giữ mẫu cũ'))
tc("Đính kèm khi chưa lưu", "P2", "—", steps(LAP, "Chọn báo giá", "Mở tab Đính kèm"), "—",
   exp('Hiện "Lưu hợp đồng trước rồi mới đính kèm được tệp.", không có nút "Thêm file"'))
tc("Đóng / mở 2 khối trên", "P2", "—", steps(LAP, 'Bấm thanh tiêu đề "Thông tin hợp đồng"', "Bấm lại"), "—",
   exp("Khối thu gọn rồi mở lại; có lỗi trong khối đang thu gọn thì khi Lưu khối tự mở"))
tc("Thoát khi chưa lưu", "P0", "—",
   steps(LAP, "Chọn báo giá, nhập Số hợp đồng ABC", "Bấm menu khác", 'Bấm "Ở lại"', "Bấm menu khác, bấm Thoát"), "—",
   exp("Hiện hộp cảnh báo thông tin chưa lưu", 'Ở lại ⇒ giữ "ABC"', "Thoát ⇒ rời màn, không tạo hợp đồng",
       "Chưa sửa gì thì thoát thẳng không hỏi; F5 khi đã sửa ⇒ trình duyệt hỏi rời trang"))
tc("Bấm Lưu nháp liên tục", "P1", "—", steps(LAP, "Điền đủ", "Bấm Lưu nháp 3 lần thật nhanh"), "—",
   exp("Nút khoá + hiện đang xử lý trong lúc lưu", "Chỉ tạo 1 hợp đồng"))
tc("Cùng báo giá lập ở 2 tab", "P1", "BG-01 chưa có hợp đồng.",
   steps("Mở 2 tab Lập hợp đồng cùng chọn BG-01", "Tab 1 Lưu nháp", "Tab 2 Lưu nháp"), "—",
   exp('Tab 1 thành công; tab 2 báo "Báo giá đã lập hợp đồng" dưới ô Báo giá nguồn'))
tc("Chặn lập khi hàng hoá chưa đủ điều kiện doanh số tiêu chuẩn", "P1", "BG-10 có hàng PULI-02 chưa gắn tính chất hàng hoá.",
   steps(LAP, "Chọn BG-10, điền đủ", "Lưu nháp"), "—",
   exp('Đầu tab Chi tiết hợp đồng báo: "Không thể lập hợp đồng. Các hàng hoá sau chưa đủ điều kiện tính doanh số tiêu chuẩn:"', 'Bên dưới mỗi mặt hàng 1 dòng: "• PULI-02 - <tên hàng>: chưa gắn tính chất hàng hoá" (hoặc "tính chất hàng hoá chưa cài hệ số quy đổi DSTC" / "hệ số quy đổi DSTC phải lớn hơn 0")',
       'Toast "Vui lòng kiểm tra lại thông tin đã nhập"; không tạo'))
tc("Còn hàng quá hạn thì không mở màn Lập", "P1", "Tài khoản A đang có hàng quá hạn theo cấu hình hạn.",
   steps(LAP), "—", exp('Báo cảnh báo hàng quá hạn (vd "Bạn còn hàng quá hạn, không thể thực hiện thao tác này."), quay về danh sách'))

# ============================================================ IV
section("IV", "CHỈNH SỬA")
tc("Mở màn Sửa từ danh sách, dữ liệu điền đúng", "P0", "A lập HĐ-3 Đang tạo, đã lưu đủ thông tin.",
   steps(MENU, "Bấm Sửa ở dòng HĐ-3"), "—",
   exp('Tiêu đề "Sửa hợp đồng: <mã HĐ-3> (Đang tạo)"', "Mọi ô, tab (đợt thanh toán, phòng thực hiện, kế hoạch giao hàng, mẫu in, khuyến mại) đúng như đã lưu",
       "Tài khoản ngân hàng Bên B chọn lại đúng tài khoản đã lưu", "Không có nút Chọn/Đổi báo giá", 'Có nút "Lịch sử" ở góc phải hàng tab'))
tc("Sửa lưu nháp thành công", "P0", "HĐ-3 Đang tạo.",
   steps(MENU, "Sửa HĐ-3", "Đổi Ngày hết hạn sang 31/12/2026", "Lưu nháp"), "Ngày hết hạn: 31/12/2026",
   exp('Báo "Đã cập nhật hợp đồng", chuyển màn Chi tiết', "Ngày hết hạn 31/12/2026, không lùi 1 ngày", "Cột Người cập nhật / Ngày cập nhật ở danh sách đổi"))
tc("Sửa HĐ Không duyệt — nút Gửi duyệt lại", "P0", "HĐ-7 của A bị Không duyệt.",
   steps(MENU, "Sửa HĐ-7"), "—", exp("Sửa được như Đang tạo", 'Nút footer là "Lưu nháp" và "Gửi duyệt lại"'))
tc("Không sửa được dòng hàng", "P1", "HĐ-3.", steps(MENU, "Sửa HĐ-3"), "—",
   exp("SL, đơn giá, VAT, mã, tên hàng chỉ đọc", 'Ghi chú hàng tab: "Lấy từ báo giá — chỉ nhập Vượt trội và Giảm giá ở dòng cha"'))
tc("Sửa vượt trội / giảm giá cần quyền Sửa hợp đồng", "P0", "A lập HĐ-3 nhưng KHÔNG có quyền Sửa hợp đồng.",
   steps(MENU, "Sửa HĐ-3", "Quan sát cột Vượt trội/đv, GG"), "—",
   exp("Ô Vượt trội / Giảm giá / Khuyến mại chỉ hiện số, không nhập được", "Các ô khác (Số HĐ, ngày, tab khác) vẫn sửa được",
       "Cấp quyền Sửa hợp đồng rồi mở lại ⇒ nhập được"))
tc("Mở link Sửa của HĐ đã gửi duyệt", "P0", "HĐ-6 của A đang Chờ TP duyệt.",
   steps("Mở thẳng màn Sửa HĐ-6 bằng link cũ / tab cũ"), "—",
   exp('Báo cảnh báo "Hợp đồng đang ở trạng thái "Chờ TP duyệt", không sửa được nữa."', "Chuyển sang màn Chi tiết; bấm Back không quay lại màn Sửa"))
tc("Mở link Sửa HĐ của người khác", "P0", "HĐ-8 Đang tạo do B lập; A có quyền xem mức Tổng công ty.",
   steps("Đăng nhập A", "Mở link Sửa HĐ-8"), "—",
   exp("A không thấy HĐ-8 (Đang tạo của người khác bị ẩn) ⇒ báo không có quyền xem hợp đồng này, về danh sách"))
tc("2 người cùng mở, HĐ đã chuyển trạng thái", "P1", "A mở Sửa HĐ-3 ở 2 tab.",
   steps("Tab 1 Gửi duyệt HĐ-3", "Tab 2 sửa Số HĐ, Lưu nháp"), "—",
   exp('Tab 2 bị từ chối: "Chỉ người lập mới sửa/xoá được hợp đồng khi còn đang tạo."', "Dữ liệu không bị ghi đè"))
tc("Khuyến mại hết hiệu lực chặn khi Lưu ở màn Sửa", "P1", "HĐ-9 Đang tạo có KM-01 đã hết hiệu lực.",
   steps(MENU, "Sửa HĐ-9", "Lưu nháp"), "—",
   exp("Tab Khuyến mại đỏ, chương trình KM-01 báo lỗi, không lưu", "Bỏ chương trình KM-01 rồi Lưu ⇒ được"))
tc("Khuyến mại: tổng SL mua không vượt SL hàng", "P1", "HĐ-9 dòng PULI-01 SL 2.",
   steps(MENU, "Sửa HĐ-9", "Thêm chương trình áp PULI-01 SL mua 3", "Lưu nháp"), "SL mua: 3",
   exp("Báo lỗi tại dòng khuyến mại, không lưu"))
tc("Sửa giảm giá dòng chỉ kiểm ô thay đổi", "P2", "HĐ cũ có sẵn 1 dòng GG lớn hơn đơn giá.",
   steps(MENU, "Sửa HĐ đó", "Chỉ đổi Ngày hết hạn", "Lưu nháp"), "—",
   exp("Lưu được (dòng sai cũ không bị kiểm khi không đổi)"))
tc("Đổi giảm giá thì Đơn giá sau GG cập nhật", "P1", "HĐ-3 GG mặt hàng, dòng PULI-01 đơn giá 10,000,000, GG 0.",
   steps(MENU, "Sửa HĐ-3", "Nhập GG (%) 10", "Lưu nháp, mở lại"), "—", exp("Đơn giá sau GG = 9,000,000 ở màn Sửa và màn Chi tiết"))
tc("Đính kèm tệp ở màn Sửa", "P1", "HĐ-3 Đang tạo.",
   steps(MENU, "Sửa HĐ-3", 'Tab Đính kèm bấm "Thêm file", chọn 2 tệp', "Xóa 1 tệp"), "2 tệp PDF",
   exp('Báo tải lên thành công, chip ghi "2 file"', "Xóa 1 tệp ⇒ còn 1, lưu ngay không cần bấm Lưu nháp"))
tc("Không đổi gì thì thoát không hỏi", "P2", "HĐ-3.", steps(MENU, "Sửa HĐ-3", "Bấm Quay lại"), "—",
   exp("Về màn trước, không hiện cảnh báo chưa lưu"))
tc("Sửa mẫu in khi có ý kiến Pháp chế", "P2", "HĐ-7 Không duyệt, có ý kiến Pháp chế Cần sửa.",
   steps(MENU, "Sửa HĐ-7", "Tab Mẫu in"), "—",
   exp("Ý kiến Pháp chế ghim trên trang soạn + cột ý kiến bên phải", 'Đang có thay đổi chưa lưu thì nhắc "Lưu nháp trước khi bấm Đã sửa"'))

# ============================================================ V
section("V", "XÓA")
tc("Xóa HĐ Đang tạo của mình", "P0", "A lập HĐ-3 Đang tạo từ BG-01.",
   steps(MENU, "Bấm Xóa dòng HĐ-3", "Bấm Xóa ở hộp xác nhận"), "—",
   exp("Hộp \"Xác nhận xóa\": \"Bạn có chắc muốn xóa hợp đồng '<mã HĐ-3>'?\"", 'Báo "Xóa hợp đồng thành công", dòng biến mất',
       "BG-01 lại xuất hiện trong popup chọn báo giá"))
tc("Bấm Hủy thì không xóa", "P1", "HĐ-3.", steps(MENU, "Bấm Xóa", "Bấm Hủy"), "—", exp("Hộp đóng, HĐ-3 còn nguyên"))
tc("Xóa HĐ Không duyệt", "P0", "HĐ-7 của A Không duyệt.", steps(MENU, "Xóa HĐ-7, xác nhận"), "—", exp("Xóa được"))
tc("Không xóa được HĐ đã gửi duyệt", "P0", "HĐ-6 của A Chờ TP duyệt; trang danh sách mở từ trước khi gửi duyệt.",
   steps("Mở danh sách (còn nút Xóa ở HĐ-6 do mở trước)", "Ở tab khác gửi duyệt HĐ-6", "Quay lại bấm Xóa, xác nhận"), "—",
   exp('Báo lỗi "Chỉ người lập mới sửa/xoá được hợp đồng khi còn đang tạo.", hợp đồng không bị xóa'))

# ============================================================ VI
section("VI", "GỬI DUYỆT")
tc("Gửi duyệt thành công", "P0", "HĐ-3 điền đủ mọi ô bắt buộc khi gửi duyệt.",
   steps(MENU, "Sửa HĐ-3", 'Bấm "Gửi duyệt"', "Nhập ghi chú, bấm Gửi duyệt"), "Ghi chú: Nhờ anh duyệt gấp",
   exp('Lưu xong mở popup "Gửi duyệt hợp đồng" có ô Ghi chú (không bắt buộc)', "Gửi xong về danh sách, HĐ-3 thành Chờ TP duyệt",
       "Dòng HĐ-3 không còn Sửa / Xóa"))
tc("Gửi duyệt thiếu — báo đồng thời mọi lỗi", "P0", "HĐ-3 bỏ trống Điều kiện hiệu lực, Thời hạn thực hiện, Mốc tính thời hạn, chưa chọn mẫu in, chưa có kế hoạch giao hàng.",
   steps(MENU, "Sửa HĐ-3", 'Bấm "Gửi duyệt"'), "—",
   exp('3 ô trên báo "Bắt buộc phải nhập"', 'Tab Mẫu in đỏ: "Vui lòng chọn mẫu hợp đồng", "Vui lòng nhập nội dung mẫu in hợp đồng"',
       "Tab Giao hàng đỏ (kế hoạch giao hàng bắt buộc)", "Không mở popup Gửi duyệt, cuộn tới lỗi đầu"))
tc("Thời hạn thực hiện phải > 0", "P1", "—", steps(MENU, "Sửa HĐ-3, Thời hạn thực hiện (ngày) = 0", "Gửi duyệt"), "Thời hạn: 0",
   exp('Báo "Bắt buộc phải nhập" ở ô Thời hạn thực hiện (ngày)'))
tc("Phòng thực hiện chưa đủ 100%", "P0", "Phòng hỗ trợ KD3 tổng 90%.", steps(MENU, "Sửa HĐ-3", "Gửi duyệt"), "—",
   exp('Báo "Tổng % đóng góp của nhân viên trong mỗi phòng phải đủ 100%", tab Thực hiện đỏ'))
tc("Kế hoạch giao hàng xếp thiếu số lượng", "P0", "Dòng cha SL 5 mới xếp 3 vào đợt; Số ngày cảnh báo trống.",
   steps(MENU, "Sửa HĐ-3", "Gửi duyệt"), "—",
   exp('Báo "Còn 1 dòng hàng chưa xếp đúng số lượng HĐ vào các đợt giao."', 'Ô Số ngày cảnh báo giao hàng báo "Bắt buộc phải nhập"',
       'Đợt không có hàng báo "Đợt chưa có hàng"'))
tc("Tiến độ thanh toán sai thứ tự mốc", "P0", "3 đợt: đợt 1 Lắp đặt có chữ ký của KH, đợt 2 Kể từ ngày ký, đợt 3 Phê duyệt thiết kế.",
   steps(MENU, "Sửa HĐ-3", "Gửi duyệt"), "—",
   exp('Đợt 1: "Lần 1 phải tính theo ngày ký hoặc ngày hiệu lực"', 'Đợt 2: "Lần giữa chỉ chọn Duyệt thiết kế / Giao hàng / Lắp đặt / Chạy thử"',
       'Đợt 3: "Lần cuối phải là Bàn giao nghiệm thu"', "Chỉ 1 đợt thì chọn mốc nào cũng được"))
tc("Tiến độ thanh toán thiếu ô và lệch tổng", "P0", "Giá trị HĐ 100,000,000; đợt 1 50% không chọn Thanh toán, không nhập số ngày; đợt 2 40%.",
   steps(MENU, "Sửa HĐ-3", "Gửi duyệt"), "—",
   exp('Ô Thanh toán, Số ngày báo "Bắt buộc phải nhập"', 'Báo "Tổng các lần thanh toán phải bằng giá trị hợp đồng (100,000,000)."'))
tc("Mốc Giao hàng phải chọn đợt có trong kế hoạch", "P1", "Kế hoạch có 2 đợt; đợt thanh toán mốc Giao hàng có chữ ký KH chọn đợt 3.",
   steps(MENU, "Sửa HĐ-3", "Gửi duyệt"), "Đợt giao: 3",
   exp('Báo "Đợt 3 không có trong kế hoạch giao hàng"', 'Bỏ trống đợt ⇒ "Bắt buộc phải nhập"'))
tc("Giảm giá tổng phân bổ lệch", "P0", "HĐ GG tổng: khoản 10,000,000, đã phân bổ 9,000,000.",
   steps(MENU, "Sửa HĐ", "Gửi duyệt"), "—",
   exp('Dưới khối giảm giá: "Tổng phân bổ giảm giá (9,000,000) chưa khớp tổng giảm giá (10,000,000). Vui lòng phân bổ lại trước khi gửi duyệt."',
       "Tự mở tab Chi tiết hợp đồng"))
tc("Còn ý kiến Pháp chế Cần sửa", "P1", "HĐ-7 Không duyệt còn 1 ý kiến Pháp chế Cần sửa.",
   steps(MENU, "Sửa HĐ-7", "Gửi duyệt lại, xác nhận"), "—",
   exp('Báo "Còn ý kiến Pháp chế ở trạng thái Cần sửa, chưa gửi duyệt lại được."'))
tc("Ghi chú gửi duyệt quá 255 ký tự", "P2", "—", steps(MENU, "Sửa HĐ-3, Gửi duyệt", "Ghi chú 256 ký tự, Gửi"), "256 ký tự",
   exp("Báo lỗi dưới ô Ghi chú, không gửi"))
tc("Gửi duyệt từ màn Chi tiết khi còn thiếu", "P1", "HĐ-3 thiếu kế hoạch giao hàng.",
   steps("Mở màn Chi tiết HĐ-3", "Bấm Gửi duyệt"), "—",
   exp("Báo tên các mục còn thiếu (vd Kế hoạch giao hàng), chuyển sang màn Sửa", "Màn Sửa hiện sẵn lỗi dưới ô, mở đúng tab, cuộn tới ô đầu"))

# ============================================================ VII
section("VII", "LỊCH SỬ THAY ĐỔI")
tc("Xem lịch sử từ danh sách", "P1", "HĐ-3 đã tạo rồi sửa Ngày hết hạn.",
   steps(MENU, "Menu ⋮ dòng HĐ-3 bấm Lịch sử"), "—",
   exp('Popup "Lịch sử hợp đồng" có dòng Tạo và dòng Sửa ghi Ngày hết hạn cũ → mới, người sửa, thời điểm', "Hành động ghi tiếng Việt"))
tc("Lịch sử ở màn Sửa", "P2", "HĐ-3.", steps(MENU, "Sửa HĐ-3", 'Bấm "Lịch sử" ở góc phải hàng tab'), "—",
   exp("Mở cùng popup như danh sách", "Màn Lập (chưa có hợp đồng) KHÔNG có nút Lịch sử"))
tc("Lưu không đổi thì không ghi lịch sử", "P2", "HĐ-3.", steps(MENU, "Sửa HĐ-3", "Không đổi gì, Lưu nháp", "Mở Lịch sử"), "—",
   exp("Không thêm dòng sửa mới"))
tc("Lịch sử ghi đổi giảm giá, khuyến mại", "P2", "HĐ-3 GG mặt hàng.", steps(MENU, "Sửa HĐ-3 đổi GG (%) 1 dòng, thêm 1 chương trình KM, Lưu nháp", "Mở Lịch sử"), "—",
   exp('Có dòng ghi "GG (%)" cũ → mới và dòng "Khuyến mại"'))

# ============================================================ VIII
section("VIII", "IN PHIẾU")
tc("In hợp đồng từ danh sách", "P1", "HĐ-4 Có hiệu lực, đã chọn mẫu HD-02A.",
   steps(MENU, "Menu ⋮ dòng HĐ-4 bấm In hợp đồng", "Chọn In hợp đồng — Tổng hợp, In"), "—",
   exp("Popup chọn chế độ: hợp đồng (Tổng hợp / Chi tiết theo nhóm), phụ lục hàng hoá mẫu 1 / mẫu 2, biên bản giao nhận",
       "Xem trước chia tờ A4, letterhead công ty của hợp đồng, có mã QR góc phải", "Đoạn thanh toán ghi đúng số tiền từng đợt + bằng chữ"))
tc("HĐ Đang tạo in không có QR", "P2", "HĐ-3 Đang tạo đã chọn mẫu.", steps(MENU, "In hợp đồng HĐ-3"), "—", exp("Bản in không có QR"))
tc("HĐ ẩn giá chỉ in biên bản", "P1", "Tài khoản có quyền Xem hợp đồng ẩn giá, HĐ-9 ngoài phạm vi xem.",
   steps(MENU, "Menu ⋮ dòng HĐ-9 bấm In hợp đồng"), "—",
   exp("Popup chỉ còn chế độ Biên bản giao nhận", "Biên bản in không có cột Đơn giá / Thành tiền"))

# ============================================================ IX
section("IX", "TÙY CHỈNH CỘT")
tc("Ẩn cột và kéo đổi thứ tự", "P1", "—",
   steps(MENU, 'Bấm "Cấu hình cột hiển thị"', "Bỏ tick Mã báo giá, kéo Trạng thái lên sau Mã hợp đồng, Lưu"), "—",
   exp("Bảng mất cột Mã báo giá, Trạng thái đứng sau Mã hợp đồng", "Tải lại trang vẫn giữ"))
tc("Cột khoá không bỏ được", "P2", "—", steps(MENU, 'Mở "Cấu hình cột hiển thị"'), "—",
   exp("STT, Mã hợp đồng, Hành động hiện xám, không bỏ tick / kéo được"))

# ============================================================ X
section("X", "XUẤT DANH SÁCH EXCEL")
tc("Xuất theo bộ lọc, lấy hết các trang", "P0", "Lọc Có hiệu lực ra 45 hợp đồng (3 trang).",
   steps(MENU, "Lọc Có hiệu lực", 'Bấm "Xuất Excel"', "Giữ các cột tick sẵn, bấm Xuất"), "—",
   exp('Popup chọn trường tick sẵn đúng các cột đang hiện', 'Tải tệp danh_sach_hop_dong.xlsx có 45 dòng', 'Báo "Xuất Excel thành công"'))
tc("Chọn cột và thứ tự cột trong tệp", "P1", "—", steps(MENU, "Xuất Excel, chỉ tick Mã hợp đồng, Trạng thái, Giá trị hợp đồng"), "—",
   exp("Tệp chỉ có 3 cột theo thứ tự đã tick"))
tc("Xuất không vượt phạm vi quyền", "P0", "Tài khoản quyền mức Bộ phận.", steps("Đăng nhập", MENU, "Xuất Excel"), "—",
   exp("Tệp chỉ có hợp đồng trong bộ phận + hợp đồng mình lập; không có hợp đồng Đang tạo của người khác"))
tc("Xuất HĐ ẩn giá", "P1", "Tài khoản quyền Xem hợp đồng ẩn giá; HĐ-9 ngoài phạm vi.", steps(MENU, "Xuất Excel"), "—",
   exp("Dòng HĐ-9: cột Giá trị hợp đồng, Giá trị sau phụ lục, Giá trị phát sinh ghi *****"))
tc("Bấm Xuất liên tục", "P2", "—", steps(MENU, "Bấm Xuất 2 lần nhanh"), "—", exp("Nút khoá khi đang xuất, chỉ tải 1 tệp"))

# ============================================================ XI
section("XI", "RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC")
tc("Báo giá: nút Lập / Xem hợp đồng", "P0", "BG-01 Trúng thầu VNĐ do A lập.",
   steps("Mở chi tiết BG-01 trước khi lập", "Lập + lưu hợp đồng", "Mở lại BG-01"), "—",
   exp('Trước: có nút "Lập hợp đồng"', 'Sau: nút đổi sang xem hợp đồng đã lập', "Báo giá ngoại tệ không có nút Lập hợp đồng"))
tc("Báo giá đổi khỏi Trúng thầu khi đang lập", "P0", "BG-02 Trúng thầu do A lập.",
   steps(LAP, "Chọn BG-02, điền đủ", "Ở tab khác chuyển BG-02 khỏi trạng thái Trúng thầu", "Quay lại bấm Lưu nháp"), "—",
   exp('Từ chối: "Chỉ lập được hợp đồng từ báo giá đã trúng thầu"'))
tc("Báo giá ngoại tệ không lập được", "P1", "BG-03 USD Trúng thầu do A lập.", steps("Mở chi tiết BG-03", "Mở màn Lập hợp đồng, popup chọn báo giá tìm BG-03"), "—",
   exp("Chi tiết BG-03 không có nút Lập hợp đồng", "Popup không có BG-03", 'Nếu báo giá đổi sang ngoại tệ sau khi chọn thì Lưu bị từ chối: "Chỉ lập được hợp đồng từ báo giá VNĐ"'))
tc("Lập từ báo giá BOM giữ đúng SL và cha–con", "P1", "BG-11 lập từ BOM, hàng cha SL 2 có 3 con.",
   steps(LAP, "Chọn BG-11"), "—", exp("SL đúng như báo giá (không về 0), đúng quan hệ cha–con và nhóm"))
tc("Phụ lục bổ sung dùng chung form", "P1", "HĐ-4 Có hiệu lực của A; BG-12 cùng khách, cùng dự án, Trúng thầu.",
   steps(MENU, "Menu ⋮ HĐ-4 bấm Lập phụ lục bổ sung"), "—",
   exp('Tiêu đề "Lập phụ lục bổ sung"; ô "Hợp đồng gốc" chỉ đọc thay Số hợp đồng; có ô Diễn giải (tối đa 2000 ký tự)',
       'Khối Các bên ký kết chỉ đọc "Theo hợp đồng gốc — không sửa ở phụ lục"; không có tab Thực hiện, không có Điều kiện hiệu lực / thời hạn',
       "Popup báo giá chỉ có báo giá cùng khách, cùng dự án, do mình lập"))
tc("Yêu cầu xuất hàng từ danh sách", "P1", "HĐ-4 Có hiệu lực của A.",
   steps(MENU, "Menu ⋮ HĐ-4 bấm Yêu cầu xuất hàng"), "—",
   exp("Mở màn Tạo yêu cầu xuất hàng loại xuất bán hợp đồng, ô Hợp đồng nạp sẵn HĐ-4, khách điền sẵn"))
tc("Hợp đồng ở ô chọn của cuộc họp", "P2", "HĐ-3 Đang tạo, HĐ-4 Có hiệu lực.",
   steps("Mở form tạo cuộc họp, ô chọn hợp đồng"), "—", exp("Không có HĐ Đang tạo và Đã thanh lý"))
tc("Ẩn mục menu theo cài đặt phân hệ", "P2", "Cài đặt phân hệ đang tắt mục Hợp đồng (dự án TKT).",
   steps("Mở phân hệ Bán hàng"), "—", exp("Không thấy mục Hợp đồng (dự án TKT)"))

# ============================================================ XII
section("XII", "PHÂN QUYỀN")
tc("Không có quyền xem nào — chỉ thấy hợp đồng mình lập", "P0", "Tài khoản A không có quyền Xem danh sách hợp đồng dự án TKT; A lập 2 hợp đồng; công ty có 30 hợp đồng.",
   steps("Đăng nhập A", MENU), "—", exp("Vào được màn, chỉ thấy đúng 2 hợp đồng của A", "Nút Tạo hợp đồng vẫn có (lập không cần quyền)"))
tc("Mức Bộ phận", "P0", "Vai trò cấp Xem danh sách hợp đồng dự án TKT mức Bộ phận; bộ phận A quản lý có 5 hợp đồng (1 Đang tạo của người khác).",
   steps("Đăng nhập", MENU), "—", exp("Thấy 4 hợp đồng của bộ phận + hợp đồng mình lập", "Không thấy hợp đồng bộ phận khác"))
tc("Mức Phòng ban", "P0", "Mức Phòng ban; phòng quản lý có 12 hợp đồng (2 Đang tạo của người khác).",
   steps("Đăng nhập", MENU), "—", exp("Thấy 10 hợp đồng + hợp đồng mình lập", "Không thấy phòng khác"))
tc("Mức Công ty", "P0", "Mức Công ty; công ty đang làm có 30 hợp đồng.",
   steps("Đăng nhập", MENU), "—", exp("Thấy hợp đồng của công ty đang làm (trừ Đang tạo của người khác) + hợp đồng mình lập"))
tc("Mức Tổng công ty", "P0", "Mức Tổng công ty; 3 công ty có tổng 80 hợp đồng.",
   steps("Đăng nhập", MENU), "—", exp("Thấy hợp đồng mọi công ty, TRỪ hợp đồng Đang tạo của người khác"))
tc("Có 2 vai trò khác mức thì áp mức lớn hơn", "P1", "Vai trò 1 mức Bộ phận, vai trò 2 mức Công ty.",
   steps("Đăng nhập", MENU), "—", exp("Kết quả như mức Công ty"))
tc("Đổi công ty đang làm việc", "P1", "Tài khoản thuộc 2 công ty TPE, ETEK; mức Công ty ở cả 2.",
   steps("Đang ở TPE mở danh sách", "Đổi công ty sang ETEK", "Mở lại danh sách"), "—",
   exp("Chỉ thấy hợp đồng ETEK (+ hợp đồng mình lập), không còn hợp đồng TPE"))
tc("Xem hợp đồng ẩn giá", "P0", "Tài khoản quyền Xem hợp đồng ẩn giá + mức Bộ phận; HĐ-9 thuộc công ty khác, Chờ TP duyệt.",
   steps("Đăng nhập", MENU), "—",
   exp("Thấy HĐ-9, các cột tiền hiện *****", "Menu ⋮ HĐ-9 không có Duyệt, Xem hỗ trợ hạch toán", "Mở Chi tiết HĐ-9 mọi ô tiền *****"))
tc("Mở link chi tiết hợp đồng ngoài phạm vi", "P0", "HĐ-10 phòng khác, A không có quyền tới.",
   steps("Đăng nhập A", "Mở link chi tiết HĐ-10"), "—", exp('Hiện "Bạn không có quyền xem hợp đồng này."', "Hợp đồng không tồn tại ⇒ báo không tìm thấy"))
tc("Phòng hỗ trợ xem được hợp đồng", "P1", "A thuộc phòng KD3 là phòng hỗ trợ của HĐ-1 (Có hiệu lực), A không có quyền xem.",
   steps("Đăng nhập A", "Mở link chi tiết HĐ-1"), "—", exp("Xem được, thấy giá", "HĐ-1 không có trong danh sách của A"))
tc("Lập hợp đồng: chỉ người lập báo giá", "P0", "BG-05 Trúng thầu do B lập.",
   steps("Đăng nhập A", "Thử lập hợp đồng từ BG-05 (vd mở màn Lập từ link báo giá)"), "—",
   exp('Từ chối "Chỉ người lập báo giá mới được lập hợp đồng."', "BG-05 không có trong popup của A"))
tc("Sửa / Xóa chỉ người lập", "P0", "HĐ-3 Đang tạo do A lập; B có quyền Sửa hợp đồng + xem mức Tổng công ty.",
   steps("Đăng nhập B", MENU), "—", exp("B không thấy HĐ-3 (Đang tạo của người khác)", "HĐ-7 Không duyệt của A: B thấy nhưng không có Sửa / Xóa"))
tc("Quyền Sửa hợp đồng chỉ mở ô vượt trội / giảm giá / khuyến mại", "P1", "A người lập HĐ-3; lần 1 không có quyền Sửa hợp đồng, lần 2 có.",
   steps("Mở Sửa HĐ-3 ở 2 lần"), "—", exp("Lần 1 ô vượt trội / GG / KM chỉ đọc; lần 2 nhập được", "Cả 2 lần đều Lưu nháp được"))
tc("Nút Duyệt theo quyền duyệt từng bước", "P0", "HĐ-6 Chờ TP duyệt phòng KD2; TP1 có quyền Trưởng phòng duyệt hợp đồng bán hàng + quản lý KD2; TP2 có quyền nhưng quản lý KD1.",
   steps("Đăng nhập TP1 mở danh sách", "Đăng nhập TP2 mở danh sách"), "—",
   exp("TP1 thấy nút Duyệt ở HĐ-6", "TP2 không có nút Duyệt",
       "HĐ Chờ pháp chế duyệt: chỉ người có quyền Pháp chế duyệt hợp đồng bán hàng thấy Duyệt; Chờ BGĐ duyệt: chỉ người BGĐ được chọn (quyền Ban giám đốc duyệt hợp đồng bán hàng)"))
tc("Thanh lý: quyền + người lập", "P0", "HĐ-4 Có hiệu lực do A lập; B có quyền Thanh lý hợp đồng + xem mức Công ty.",
   steps("A (có quyền Thanh lý) mở menu ⋮ HĐ-4", "B mở menu ⋮ HĐ-4", "Gỡ quyền Thanh lý của A, mở lại"), "—",
   exp("A có Thanh lý", "B không có Thanh lý", "A sau khi gỡ quyền không còn Thanh lý"))
tc("Đổi quyền giữa chừng", "P2", "A đang mở danh sách mức Công ty.",
   steps("Quản trị hạ quyền A xuống mức Bộ phận", "A bấm Làm mới"), "—", exp("Danh sách thu về phạm vi Bộ phận"))


# ============================================================ TÁCH 3 FILE (mỗi màn 1 file — quy ước skill)
DS, LAP_F, SUA = "ds", "lap", "sua"
DEFAULT = {
    "HIỂN THỊ TRANG & TRUY CẬP": DS, "TÌM KIẾM & LỌC DANH SÁCH": DS, "THÊM MỚI": LAP_F, "CHỈNH SỬA": SUA,
    "XÓA": DS, "GỬI DUYỆT": SUA, "LỊCH SỬ THAY ĐỔI": DS, "IN PHIẾU": DS, "TÙY CHỈNH CỘT": DS,
    "XUẤT DANH SÁCH EXCEL": DS, "RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC": DS, "PHÂN QUYỀN": DS,
}
HT = "HIỂN THỊ TRANG & TRUY CẬP"
# tên case -> [(màn, nhóm)] ; nhóm None = giữ nhóm gốc
OVERRIDE = {
    "Lối vào Tạo hợp đồng": [(LAP_F, HT)],
    "Mở màn Sửa từ danh sách, dữ liệu điền đúng": [(SUA, HT)],
    "Mở link Sửa của HĐ đã gửi duyệt": [(SUA, HT)],
    "Mở link Sửa HĐ của người khác": [(SUA, HT)],
    "Lịch sử ở màn Sửa": [(SUA, None)],
    "Lưu không đổi thì không ghi lịch sử": [(SUA, None)],
    "Lịch sử ghi đổi giảm giá, khuyến mại": [(SUA, None)],
    "Báo giá: nút Lập / Xem hợp đồng": [(LAP_F, None)],
    "Báo giá đổi khỏi Trúng thầu khi đang lập": [(LAP_F, None)],
    "Báo giá ngoại tệ không lập được": [(LAP_F, None)],
    "Lập từ báo giá BOM giữ đúng SL và cha–con": [(LAP_F, None)],
    "Phụ lục bổ sung dùng chung form": [(LAP_F, None)],
    "Lập hợp đồng: chỉ người lập báo giá": [(LAP_F, None)],
    "Sửa / Xóa chỉ người lập": [(DS, None), (SUA, None)],
    "Quyền Sửa hợp đồng chỉ mở ô vượt trội / giảm giá / khuyến mại": [(SUA, None)],
    "Sửa vượt trội / giảm giá cần quyền Sửa hợp đồng": [(SUA, None)],
}

EXTRA = [  # (màn, nhóm, case không số)
    (LAP_F, "GỬI DUYỆT", ("Lưu và gửi duyệt ngay từ màn Lập", "P0", "A lập từ BG-01, điền đủ mọi ô bắt buộc khi gửi duyệt.",
        steps(LAP, "Chọn BG-01, điền đủ", 'Bấm "Gửi duyệt"', "Bấm Gửi duyệt ở popup"), "—",
        exp("Hợp đồng được tạo rồi mở popup Gửi duyệt hợp đồng có ô Ghi chú", "Gửi xong về danh sách, hợp đồng mới ở trạng thái Chờ TP duyệt"))),
    (LAP_F, "GỬI DUYỆT", ("Gửi duyệt từ màn Lập còn thiếu ô", "P0", "Chọn BG-01, điền đủ ô bắt buộc Lưu nháp, bỏ trống Điều kiện hiệu lực và mẫu in.",
        steps(LAP, "Chọn BG-01", 'Bấm "Gửi duyệt"'), "—",
        exp('Báo "Bắt buộc phải nhập" ở Điều kiện hiệu lực, Thời hạn thực hiện (ngày), Mốc tính thời hạn; tab Mẫu in đỏ',
            "KHÔNG tạo hợp đồng, không mở popup Gửi duyệt"))),
    (LAP_F, "GỬI DUYỆT", ("Gửi duyệt khi phòng thực hiện chưa đủ 100%", "P1", "Thẻ phòng Chính tổng 80%; mọi ô khác đủ.",
        steps(LAP, "Chọn báo giá, sửa % nhân viên phòng chính còn 80", 'Bấm "Gửi duyệt"'), "—",
        exp('Báo "Tổng % đóng góp của nhân viên trong mỗi phòng phải đủ 100%", tab Thực hiện đỏ và tự mở'))),
    (LAP_F, "PHÂN QUYỀN", ("Lập không cần quyền riêng", "P0", "Tài khoản A không có quyền nào về hợp đồng; A lập BG-01 Trúng thầu VNĐ.",
        steps("Đăng nhập A", LAP, "Chọn BG-01, điền đủ, Lưu nháp"), "—",
        exp('Nút "Tạo hợp đồng" có; lập + lưu thành công', "Ô Vượt trội / Giảm giá / Khuyến mại ở màn Lập nhập được dù không có quyền Sửa hợp đồng"))),
    (SUA, "PHÂN QUYỀN", ("Màn Sửa không có quyền xem nào vẫn sửa được hợp đồng của mình", "P1", "A không có quyền Xem danh sách hợp đồng dự án TKT; A lập HĐ-3 Đang tạo.",
        steps("Đăng nhập A", MENU, "Sửa HĐ-3, đổi Ngày hết hạn, Lưu nháp"), "—", exp("Mở được màn Sửa, lưu thành công"))),
]

DESC_OVERRIDE = {
    DS: {0: ("1. Mục đích tính năng", "Màn Danh sách hợp đồng bán hàng: tra cứu, lọc 17 ô, xuất Excel, cấu hình cột, thao tác nhanh trên từng hợp đồng (Sửa, Xóa, Duyệt, Xem hỗ trợ hạch toán, Thanh lý, Lập phụ lục, Yêu cầu xuất hàng, YC hạch toán, In, Lịch sử)."),
         8: ("9. Ghi chú đọc bảng", L("Mặc định 20 dòng / trang, sắp theo Ngày tạo mới nhất.", "Ô chọn: chọn xong tự tìm; ô gõ (tìm nhanh, Hàng hoá, Giá trị): phải bấm Enter.",
             "Nút không dùng được thì ẨN hẳn; hành động trên danh sách khớp nút màn Chi tiết.", "Số tiền có dấu phẩy ngăn nghìn; ngày dd/mm/yyyy; Ngày tạo / cập nhật kèm giờ phút.",
             "Lưu ý: hợp đồng Đang tạo của người khác bị ẩn ở MỌI mức quyền, kể cả Tổng công ty."))},
    LAP_F: {0: ("1. Mục đích tính năng", "Màn Lập hợp đồng: chọn báo giá trúng thầu (hoặc vào từ nút Lập hợp đồng trên báo giá), nhập thông tin hợp đồng, các bên ký kết, vượt trội / giảm giá dòng cha, khuyến mại, phòng thực hiện, giao hàng, tiến độ thanh toán, mẫu in; Lưu nháp hoặc Gửi duyệt. Cùng form dùng để Lập phụ lục bổ sung.")},
    SUA: {0: ("1. Mục đích tính năng", "Màn Sửa hợp đồng: người lập sửa hợp đồng ở trạng thái Đang tạo / Không duyệt, Lưu nháp hoặc Gửi duyệt (Gửi duyệt lại khi Không duyệt), đính kèm tệp, xem lịch sử.")},
}
FILES = {DS: "Danh sach", LAP_F: "Lap", SUA: "Sua"}
NAMES = {DS: "Danh sách hợp đồng bán hàng", LAP_F: "Lập hợp đồng bán hàng", SUA: "Sửa hợp đồng bán hàng"}
ORDER = ["HIỂN THỊ TRANG & TRUY CẬP", "TÌM KIẾM & LỌC DANH SÁCH", "THÊM MỚI", "CHỈNH SỬA", "XÓA", "GỬI DUYỆT",
         "LỊCH SỬ THAY ĐỔI", "IN PHIẾU", "TÙY CHỈNH CỘT", "XUẤT DANH SÁCH EXCEL", "RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC", "PHÂN QUYỀN"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]

buckets = {k: {t: [] for t in ORDER} for k in FILES}
seen = set()
for _, title, cases in S:
    for c in cases:
        name = c[1]
        assert name not in seen, "Trùng tên case: " + name
        seen.add(name)
        for screen, grp in OVERRIDE.get(name, [(DEFAULT[title], None)]):
            buckets[screen][grp or title].append(c[1:])
for screen, grp, c in EXTRA:
    buckets[screen][grp].append(tuple(clean(x) for x in c))
unused = set(OVERRIDE) - seen
assert not unused, unused

for screen, fname in FILES.items():
    secs, n = [], 0
    for t in ORDER:
        lst = buckets[screen][t]
        if not lst:
            continue
        secs.append((ROMAN[n], t, [("%d" % (i + 1),) + c for i, c in enumerate(lst)]))
        n += 1
    desc = [(a, clean(b)) for a, b in DESCRIPTION_BLOCK]
    for idx, (a, b) in DESC_OVERRIDE.get(screen, {}).items():
        desc[idx] = (a, clean(b))
    out = os.path.join(HERE, "testcase - Hop dong ban hang - %s.xlsx" % fname)
    print("=====", NAMES[screen])
    build_chuan(out, "Testcase", NAMES[screen], "Hợp đồng bán hàng", desc, secs, "phieu")
