# -*- coding: utf-8 -*-
"""Testcase LUỒNG XUẤT HÀNG từ Hợp đồng bán hàng HRM — 3 file:
  (1) 20 – Xuất sản xuất hợp đồng (hàng con, tự nhập + tự xuất bán hàng cha khi đủ bộ)
  (2) 21 – Xuất bán hợp đồng (hàng cha / hàng thường)
  (3) 22 – Xuất khuyến mại hợp đồng (quà khuyến mại của HĐ)
Chuỗi mỗi file: Yêu cầu xuất hàng > Đề nghị xuất kho > Phiếu xuất kho (lấy hàng, xuất kho, từ chối, nhập lại, xuất lại)
> Phiếu xuất hàng (Hoàn tất = hạch toán) + tab Xuất hàng trên màn xem HĐ.
Nguồn: design-phase29/30/32/38/39 + khao-sat-luong-xuat-hang-hrm-2611.md + code origin/gop_db 02/12/2026
(hrm-api c186086db · hrm-client b2490a5cc): ProductExportRequest*, WarehouseExportRequest*, WarehouseExport*,
WarehouseReImport*, ProductExport*, ProductExportPostingService, ContractParentImportService, ContractExportProgressService,
ContractPromotionExportModal.vue, ContractExportTab.vue. Dữ kiện chi tiết (file:dòng): scratchpad facts-ycxh/kho/pxh.md.
Expected viết theo hành vi ĐÚNG (thiết kế + mã); chỗ mã nghi lệch đã báo riêng cho user.
Chạy: python3 gen_testcase_xuat.py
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


ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]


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


MENU_HD = 'Vào phân hệ Bán hàng > nhóm "Hợp đồng bán hàng" > bấm "Hợp đồng (dự án TKT)"'
MENU_YC = 'Vào phân hệ Tài chính > nhóm "Xuất hàng" > bấm "Yêu cầu xuất hàng"'
MENU_DN = 'Vào phân hệ Tài chính > nhóm "Xuất hàng" > bấm "Đề nghị xuất kho"'
MENU_PXK = 'Vào phân hệ Tài chính > nhóm "Xuất hàng" > bấm "Phiếu xuất kho"'
MENU_PNL = 'Vào phân hệ Tài chính > nhóm "Xuất hàng" > bấm "Phiếu nhập lại"'
MENU_PXH = 'Vào phân hệ Tài chính > nhóm "Xuất hàng" > bấm "Phiếu xuất hàng"'

NHAN_VAT = L(
    "Nhân vật dùng chung (công ty TPE):",
    "A — nhân viên kinh doanh phòng KD2, người lập HĐ-1, không có quyền kho.",
    "B — nhân viên kinh doanh khác (không lập HĐ-1).",
    'KT — có quyền "Kế toán kho" ở TPE. KT2 — có quyền "Kế toán kho" nhưng đang làm việc ở công ty ETEK.',
    "TK — thủ kho của kho K1 (không có quyền Kế toán kho). TK2 — thủ kho kho K2.",
    'TP1 — có quyền "Trưởng phòng duyệt hợp đồng bán hàng", quản lý phòng KD2. GĐ1 — có quyền "Ban giám đốc duyệt hợp đồng bán hàng" ở TPE.',
)

# ======================================================================================
# Cấu hình theo loại
# ======================================================================================
T20 = dict(
    code=20, ten="Xuất sản xuất hợp đồng", ngan="Xuất sản xuất", fname="Xuat san xuat hang con",
    feature="Xuất sản xuất hàng hoá con theo hợp đồng",
    data_hd=L("HĐ-1 (A lập, phòng KD2) Có hiệu lực, đã nhập đủ mốc thực hiện.",
              "Dòng cha 1: Tủ điện T1, SL 2. Hàng con: Vỏ tủ V1 SL 2 (1 bộ cần 1), Aptomat A1 SL 6 (1 bộ cần 3).",
              "Dòng thường 2: Cáp C1, SL 100 (không có con)."),
    dong="hàng con", vd_line="Aptomat A1", vd_sl="3",
)
T21 = dict(
    code=21, ten="Xuất bán hợp đồng", ngan="Xuất bán", fname="Xuat ban hang cha",
    feature="Xuất bán hàng hoá cha theo hợp đồng",
    data_hd=T20["data_hd"], dong="hàng cha / hàng thường", vd_line="Cáp C1", vd_sl="40",
)
T22 = dict(
    code=22, ten="Xuất khuyến mại hợp đồng", ngan="Xuất khuyến mại", fname="Xuat khuyen mai",
    feature="Xuất khuyến mại theo hợp đồng",
    data_hd=L("HĐ-1 (A lập, phòng KD2) Có hiệu lực, có chương trình khuyến mại tặng: Ổ cắm Q1 SL tặng 5, Đèn L1 SL tặng 2.",
              "Công ty TPE khai 1 kho khuyến mại KM1 (TK là thủ kho của KM1)."),
    dong="hàng tặng", vd_line="Ổ cắm Q1", vd_sl="3",
)


# ======================================================================================
# Khối mô tả 9 mục
# ======================================================================================
def desc(t):
    c = t["code"]
    if c == 20:
        muc = L("Kinh doanh (người lập hợp đồng) yêu cầu xuất HÀNG CON của hợp đồng để sản xuất / lắp ráp hàng cha.",
                "Chuỗi: Yêu cầu xuất hàng (loại 20 – Xuất sản xuất hợp đồng) > Kế toán kho lập Đề nghị xuất kho > Thủ kho lập Phiếu xuất kho, đi lấy hàng, Gửi xuất kho > Kế toán kho lập Phiếu xuất hàng và Hoàn tất (ghi sổ Nợ 1541 / Có 1561).",
                "Khi hàng con đã xuất đủ 1 hay nhiều BỘ của dòng cha: hệ thống tự lập Phiếu nhập hàng cha vào Kho lắp ráp hợp đồng (Nợ 155 / Có 1541) và tự lập Phiếu xuất hàng loại 21 xuất bán hàng cha (đủ 8 cụm hạch toán, giá vốn Có 155).")
        doituong = L("Chỉ dòng HÀNG CON của hợp đồng (dòng có dòng cha). Dòng cha hiện làm tiêu đề, không chọn được.",
                     "Hợp đồng do chính người đăng nhập lập, ở Có hiệu lực / Đang thực hiện, cùng công ty đang làm việc.")
        an = L("Dòng cha, dòng thường không có con, dịch vụ không hiện ở loại 20.",
               "Phụ lục giảm không xuất hàng; Phụ lục bổ sung Có hiệu lực xuất được khi hợp đồng gốc xuất được.",
               "Phiếu nhập hàng cha và Phiếu xuất hàng 21 tự động không hiện như việc của kinh doanh (tab Xuất hàng chỉ hiện số bộ đã lắp).")
        cau_truc = L("Mỗi dòng phiếu (yêu cầu > đề nghị > phiếu xuất kho > phiếu xuất hàng) mang theo dòng hợp đồng gốc, nên 2 dòng cha trùng mã hàng không bị gộp.",
                     "Định mức con = SL con trên HĐ / SL cha trên HĐ. Số bộ đủ = phần nguyên của nhỏ nhất (SL con đã xuất hạch toán / định mức) qua mọi phiếu loại 20 của dòng cha, không vượt SL cha trên HĐ.")
        cong_don = L("Số bộ cộng dồn qua nhiều phiếu: phiếu 1 xuất thiếu, phiếu 2 bù đủ thì lúc phiếu 2 Hoàn tất mới nhập + xuất bán bộ đó. Phần con dư chưa đủ bộ nằm lại 1541.",
                     "Giới hạn CHUNG theo dòng cha: SL cha còn được yêu cầu = SL HĐ cha - SL đã yêu cầu xuất bán tay (loại 21) - số bộ con đã chiếm (làm tròn lên). Con còn lại = nhỏ nhất (SL HĐ con - đã yêu cầu, phần cha còn lại x định mức - đã yêu cầu).")
        tinh = L("Giá vốn con: giá vốn FIFO của kho xuất. Giá vốn 1 lần nhập cha = tổng giá vốn con dùng cho số bộ mới.",
                 "Phiếu xuất hàng 21 tự động: giá bán theo dòng cha của hợp đồng (giá niêm yết + vượt trội, đơn giá sau giảm), 8 cụm: doanh thu (1311/5111/33311), giảm trừ (5213), giá vốn (632/155), thưởng, thuế TNCN, hoa hồng tháng + quý, quỹ rủi ro.")
    elif c == 21:
        muc = L("Kinh doanh (người lập hợp đồng) yêu cầu xuất bán HÀNG CHA / hàng thường của hợp đồng cho khách hàng.",
                "Chuỗi: Yêu cầu xuất hàng (loại 21 – Xuất bán hợp đồng) > Kế toán kho lập Đề nghị xuất kho > Thủ kho lập Phiếu xuất kho, đi lấy hàng, Gửi xuất kho > Kế toán kho lập Phiếu xuất hàng và Hoàn tất (ghi sổ 8 cụm: doanh thu, giảm trừ, giá vốn Nợ 632 / Có 1561, thưởng, thuế TNCN, hoa hồng tháng + quý, quỹ rủi ro).",
                "Có thể Xuất thẳng (không qua kho): Kế toán kho lập Phiếu xuất hàng ngay từ yêu cầu.")
        doituong = L("Chỉ dòng CẤP CHA của hợp đồng (dòng cha có con + dòng thường). Dòng con chỉ đọc.",
                     "Hợp đồng do chính người đăng nhập lập, ở Có hiệu lực / Đang thực hiện, cùng công ty đang làm việc.")
        an = L("Dòng con không chọn được ở loại 21.",
               "Dòng cha đã được lắp đủ từ hàng con (loại 20) không còn số lượng để xuất bán tay.",
               "Phụ lục giảm không xuất hàng; Phụ lục bổ sung Có hiệu lực xuất được khi hợp đồng gốc xuất được.")
        cau_truc = L("Mỗi dòng phiếu mang theo dòng hợp đồng gốc (2 dòng trùng mã không gộp).",
                     "Tab Xuất hàng của hợp đồng gom số theo dòng: Đã yêu cầu, Đã xuất kho, Đã hạch toán, Trả lại, Còn lại.")
        cong_don = L("Còn lại dòng cha = SL HĐ (sau phụ lục giảm) - SL trên mọi yêu cầu chưa hủy (TÍNH CẢ NHÁP) - số bộ hàng con đã chiếm.",
                     "Hàng trả lại không cộng lại vào Còn lại (xuất bù đi qua phụ lục).")
        tinh = L("Doanh thu: giá trị trước giảm; Giảm trừ = phần giảm giá; Giá vốn = FIFO kho xuất (Có 1561 khi lập tay).",
                 "Hợp đồng thiếu bảng Hỗ trợ hạch toán / thiếu phòng chính / phòng chưa cấu hình trưởng phòng thì KHÔNG Hoàn tất được (báo lỗi, không ghi gì).")
    else:
        muc = L("Kinh doanh (người lập hợp đồng) yêu cầu xuất HÀNG TẶNG khuyến mại đã chốt trên hợp đồng.",
                "Chuỗi: popup Yêu cầu xuất khuyến mại ở tab Xuất hàng của hợp đồng (loại 22 – Xuất khuyến mại hợp đồng) > Kế toán kho lập Đề nghị xuất kho (kho = kho khuyến mại của yêu cầu) > Thủ kho lập Phiếu xuất kho > Kế toán kho lập Phiếu xuất hàng và Hoàn tất (chỉ giá vốn Nợ 632 / Có 1561, giá bán 0).",
                "Hoàn tất cộng SL đã xuất vào dòng quà của hợp đồng; còn quà chưa xuất thì hợp đồng không thanh lý được.")
        doituong = L("Dòng quà snapshot trên hợp đồng (SL tặng) còn lại > 0.",
                     "Kho: chỉ các kho khuyến mại của công ty hợp đồng, đang hoạt động.")
        an = L("Loại 22 KHÔNG có trong ô Loại yêu cầu ở màn Tạo yêu cầu xuất hàng, chỉ lập từ tab Xuất hàng của hợp đồng.",
               "Loại 22 không Xuất thẳng, không qua bước Trưởng phòng / Ban giám đốc duyệt khi thiếu mốc.")
        cau_truc = L("Mỗi dòng phiếu mang theo dòng quà của hợp đồng (2 dòng quà cùng hàng không gộp).")
        cong_don = L("Còn lại quà = SL tặng - SL giảm bằng phụ lục - Đã xuất - Đang xuất.",
                     "Đang xuất chỉ đếm yêu cầu 22 ở Chờ duyệt / Đang lập đề nghị (và đề nghị đang chờ); yêu cầu 22 Lưu nháp KHÔNG giữ chỗ quà.")
        tinh = L("Giá vốn FIFO tại kho khuyến mại; giá bán, VAT = 0.")
    tg = L("Ngày hạch toán của Phiếu xuất hàng = ngày bấm Hoàn tất (không chọn được).",
           "Hợp đồng chuyển Có hiệu lực > Đang thực hiện khi Phiếu xuất kho đầu tiên của hợp đồng được Gửi xuất kho" + (
               "." if c == 22 else "; xuất thẳng (không qua kho) thì chuyển ở lần quét tự động lúc 00:20."))
    quyen = L("Lập / sửa / gửi / xóa yêu cầu: KHÔNG cần quyền, chỉ NGƯỜI LẬP hợp đồng.",
              '"Xem yêu cầu xuất hàng" (phạm vi Bộ phận / Phòng ban / Công ty / Tổng công ty): xem danh sách; nháp của người khác luôn ẩn.',
              '"Kế toán kho": lập / sửa / hủy Đề nghị xuất kho, Không duyệt yêu cầu ở Chờ duyệt, Từ chối Phiếu xuất kho, lập / sửa / duyệt Phiếu xuất hàng (cùng công ty đang làm).',
              "Thủ kho của kho trên đề nghị (không cần quyền): xem đề nghị gửi tới kho mình, Từ chối đề nghị, lập Phiếu xuất kho. Người lập Phiếu xuất kho: lấy hàng, sửa, Gửi xuất kho, hủy nháp, nhập lại, xuất lại.",
              '"Xem đề nghị xuất kho" · "Xem phiếu xuất kho" · "Xem phiếu xuất hàng" · "Xem phiếu nhập lại": xem theo phạm vi.',
              '"Xem giá vốn hàng hoá": cột giá vốn và tab Hạch toán ở Phiếu xuất hàng đã hoàn tất.')
    if c != 22:
        quyen += "\n" + L('Hợp đồng chưa đủ mốc thực hiện: "Trưởng phòng duyệt hợp đồng bán hàng" (quản lý phòng của hợp đồng) Chuyển BGĐ duyệt; "Ban giám đốc duyệt hợp đồng bán hàng" (cùng công ty) duyệt.')
    ghichu = L("Trạng thái Yêu cầu xuất hàng: Đang tạo · Chờ duyệt · Đợi TP duyệt · Đợi BGD duyệt · Đang lập đề nghị · Đã đề nghị · Đang xuất kho · Đã xuất kho · Đang hạch toán · Đã hạch toán · Đã hủy.",
               "Đề nghị xuất kho: Đang tạo · Chờ duyệt · Đang xuất kho · Đã xuất kho · Đang hạch toán · Đã hạch toán · Đã hủy.",
               "Phiếu xuất kho: Đang tạo (bước đi lấy hàng / xuất kho) · Chờ duyệt · Không duyệt · Đã nhập lại · Đã xuất lại · Đang hạch toán · Đã hạch toán · Đã hủy. Phiếu xuất hàng: Đang tạo · Đã hoàn thành.",
               'Lưu ý: nút "Gửi duyệt" ở màn Lập phiếu xuất hàng là HOÀN TẤT ngay (trừ tồn kế toán + ghi sổ), không có bước duyệt riêng. Sửa phiếu Đang tạo dùng "Lưu và duyệt".',
               "Lưu ý: sau khi Phiếu xuất hàng hoàn tất, cả chuỗi (yêu cầu, đề nghị, phiếu xuất kho) bị KHOÁ mọi đường Hủy / Không duyệt / Từ chối.",
               "Chỉ có 1 thông báo chuông trong chuỗi kho: thủ kho Từ chối đề nghị xuất kho thì báo người lập đề nghị." + (
                   "" if c == 22 else " Yêu cầu vào Đợi TP duyệt / Đợi BGD duyệt thì báo TP / BGĐ."))
    return [
        ("1. Mục đích tính năng", muc),
        ("2. Đối tượng được tính / hiển thị", doituong),
        ("3. Đối tượng bị ẩn / không tính", an),
        ("4. Bộ lọc thời gian áp dụng cho", tg),
        ("5. Cấu trúc dữ liệu / cây phân cấp", cau_truc),
        ("6. Quy tắc cộng dồn / deduplicate", cong_don),
        ("7. Phân quyền cấp", quyen),
        ("8. Cách tính các ô thống kê", tinh),
        ("9. Ghi chú đọc bảng", NHAN_VAT + "\n" + ghichu),
    ]


# ======================================================================================
# Bộ ca theo loại
# ======================================================================================
def build(t):
    c, ten, D = t["code"], t["ten"], Doc()
    hd = t["data_hd"]
    is22 = c == 22
    yc_lbl = "Yêu cầu xuất khuyến mại" if is22 else "Yêu cầu xuất hàng"

    def tao_yc():
        if is22:
            return 'A mở màn xem HĐ-1, tab "Xuất hàng", khối "Hàng khuyến mại", bấm "Xuất khuyến mại"'
        if c == 21:
            return 'A mở màn xem HĐ-1, bấm "Yêu cầu xuất hàng" ở thanh nút dưới đáy'
        return 'A vào màn Tạo yêu cầu xuất hàng (' + MENU_YC + ', bấm "Tạo mới"), chọn Loại yêu cầu "Xuất sản xuất hợp đồng", bấm ô Hợp đồng chọn HĐ-1'

    # ---------------------------------------------------------------- I. HIỂN THỊ
    D.section("HIỂN THỊ TRANG & TRUY CẬP")
    if c == 21:
        D.tc("Nút Yêu cầu xuất hàng trên hợp đồng", "P0", hd, steps("Đăng nhập A", MENU_HD, "Mở màn xem HĐ-1"), "—",
             exp('Thanh nút dưới đáy có "Yêu cầu xuất hàng"', 'Menu hành động dòng HĐ-1 ở danh sách hợp đồng cũng có "Yêu cầu xuất hàng"',
                 "Bấm thì sang màn Tạo yêu cầu xuất hàng, Loại yêu cầu = Xuất bán hợp đồng, ô Hợp đồng đã chọn sẵn HĐ-1, bảng hàng nạp sẵn dòng cha + dòng thường, tick sẵn, SL xuất = Còn lại"))
        D.tc("Nút ẩn với người không lập hợp đồng", "P0", hd + "\nB có quyền xem HĐ-1 mức Công ty.", steps("Đăng nhập B", "Mở màn xem HĐ-1"), "—",
             exp('Không có nút "Yêu cầu xuất hàng"'))
        D.tc("Nút ẩn khi hợp đồng chưa có hiệu lực / đã xuất hết", "P1", "HĐ-2 của A ở KH đã ký; HĐ-3 của A Có hiệu lực nhưng mọi dòng đã yêu cầu hết.",
             steps("A mở màn xem HĐ-2, rồi HĐ-3"), "—", exp('Cả 2 không có nút "Yêu cầu xuất hàng"', 'HĐ-2 không có tab "Xuất hàng" (chỉ hiện từ Có hiệu lực trở đi)'))
    elif c == 20:
        D.tc("Mở màn Tạo yêu cầu, chọn loại Xuất sản xuất", "P0", hd, steps("Đăng nhập A", MENU_YC, 'Bấm "Tạo mới"', 'Ô Loại yêu cầu chọn "Xuất sản xuất hợp đồng"'), "—",
             exp('Khối "Thông tin chung": Loại yêu cầu (*), Hợp đồng (*) với chữ mờ "Nhấn vào đây để chọn hợp đồng", Khách hàng / Mã số thuế / Địa chỉ / Người liên hệ chỉ đọc, Hình thức xuất (Qua kho / Xuất thẳng), Kho xuất (*), Vận chuyển (*), Cần lắp đặt, nút "Thêm ghi chú"',
                 'Thanh nút: "Lưu nháp", "Lưu và gửi duyệt", "Lưu và tiếp tục", "Quay lại"'))
        D.tc("Nút Yêu cầu xuất hàng trên hợp đồng mặc định loại Xuất bán", "P1", hd, steps("A mở màn xem HĐ-1", 'Bấm "Yêu cầu xuất hàng"'), "—",
             exp("Sang màn Tạo yêu cầu với Loại yêu cầu = Xuất bán hợp đồng", 'Muốn xuất hàng con: A đổi Loại yêu cầu sang "Xuất sản xuất hợp đồng" rồi chọn lại hợp đồng'))
    else:
        D.tc("Khối Hàng khuyến mại ở tab Xuất hàng", "P0", hd, steps("Đăng nhập A", "Mở màn xem HĐ-1", 'Bấm tab "Xuất hàng"'), "—",
             exp('Khối "Hàng khuyến mại" ghi "2 mặt hàng", cột: STT, Mã hàng, Tên hàng hóa (kèm mã chương trình), ĐVT, SL tặng, Đã xuất, Đang xuất, Còn lại',
                 'Có nút "Xuất khuyến mại"'))
        D.tc("Nút Xuất khuyến mại ẩn đúng điều kiện", "P0", hd + "\nB có quyền xem HĐ-1. HĐ-4 của A đã xuất hết quà.",
             steps("B mở tab Xuất hàng HĐ-1", "A mở tab Xuất hàng HĐ-4"), "—",
             exp('B không có nút "Xuất khuyến mại" (không phải người lập)', 'HĐ-4 không có nút (không còn quà còn lại)'))
        D.tc("Loại 22 không có ở màn Tạo yêu cầu xuất hàng", "P1", "—", steps(MENU_YC, 'Bấm "Tạo mới"', "Mở ô Loại yêu cầu"), "—",
             exp('Không có "Xuất khuyến mại hợp đồng" trong danh sách', "Loại này chỉ lập từ tab Xuất hàng của hợp đồng"))
        D.tc("Popup Yêu cầu xuất khuyến mại", "P0", hd, steps("A bấm \"Xuất khuyến mại\" ở tab Xuất hàng HĐ-1"), "—",
             exp('Popup tiêu đề "Yêu cầu xuất khuyến mại: <mã HĐ-1>": Kho khuyến mại (*) (chỉ 1 kho thì chọn sẵn KM1), Vận chuyển (*), Ghi chú',
                 "Bảng: ô chọn, STT, Mã hàng, Tên hàng hóa, ĐVT, SL tặng, Còn lại, SL xuất; chỉ dòng còn lại > 0, tick sẵn, SL xuất = Còn lại",
                 'Nút "Lưu nháp", "Gửi duyệt", "Đóng"'))
    if not is22:
        D.tc("Popup Chọn hợp đồng", "P0", hd + "\nHĐ-5 của B Có hiệu lực; HĐ-2 của A ở KH đã ký.",
             steps("A ở màn Tạo yêu cầu, Loại = " + ten, "Bấm ô Hợp đồng"), "—",
             exp('Popup "Chọn hợp đồng": ô tìm "Tìm theo mã hợp đồng hoặc tên khách hàng", nút "Tìm kiếm" / "Làm mới"; cột STT, Mã HĐ, Khách hàng, Ngày ký, Ngày hiệu lực, Hạn thực hiện',
                 "Chỉ có hợp đồng A lập, Có hiệu lực / Đang thực hiện, cùng công ty, còn dòng " + t["dong"] + " chưa yêu cầu hết",
                 "Không có HĐ-5 (người khác lập), HĐ-2 (chưa có hiệu lực)", 'Không có hợp đồng nào: "Không có hợp đồng đủ điều kiện xuất hàng."'))
        D.tc("Chọn hợp đồng nạp thông tin + bảng hàng", "P0", hd, steps("A chọn HĐ-1 ở popup"), "—",
             exp('Ô Hợp đồng hiện "<mã> · Ngày ký · Hạn thực hiện"; Khách hàng ("mã - tên"), Mã số thuế, Địa chỉ, Người liên hệ ("Tên • SĐT") tự điền, chỉ đọc',
                 "Bảng: ô chọn, STT (cây 1, 1.1…), Mã, Tên hàng (dòng phụ Model · Thương hiệu), ĐVT, Theo HĐ, Đã YC, Còn lại, Tồn kho, SL xuất" + (
                     "; thêm cột giá: Giá niêm yết, Giá bán, TT bán, Đơn giá sau giảm, TT sau giảm, VAT%, Tiền VAT, TT sau VAT" if c == 21 else ""),
                 ("Chọn / sửa ở dòng CHA và dòng thường; dòng con chỉ đọc" if c == 21 else "Dòng cha là tiêu đề chỉ đọc; chọn / sửa ở dòng CON (Vỏ tủ V1, Aptomat A1); Cáp C1 không có con nên không chọn được"),
                 'Dòng tổng "Tổng (N dòng đã chọn)"'))
    D.tc("Tab Xuất hàng trên hợp đồng", "P0", hd + "\nĐã có 1 yêu cầu " + ten + " Đã hạch toán.",
         steps("A mở màn xem HĐ-1", 'Bấm tab "Xuất hàng"'), "—",
         exp('Thẻ "Tiến độ xuất hàng (theo giá trị)" (% + đã / tổng), 4 thẻ đếm dòng cấp 1: "Chưa yêu cầu", "Đang xử lý", "Đã xuất kho", "Đã hạch toán"; thẻ "Trả lại" chỉ khi có',
             "Bảng: STT, Mã, Tên hàng, ĐVT, SL HĐ, Đã yêu cầu, Đã xuất kho, Đã hạch toán, Trả lại, Còn lại, Tiến độ, Trạng thái",
             'Khối "Các đợt xuất": mỗi yêu cầu 1 mốc (ngày · mã · "' + t["ngan"] + '" · số dòng) với 4 bước Đã yêu cầu > Kho đang soạn > Đã xuất khỏi kho > Đã hạch toán',
             'Chú thích "Bấm vào con số để xem các phiếu tạo nên số đó"'))
    D.tc("Bấm con số ở tab Xuất hàng mở danh sách phiếu", "P1", "Như trên.", steps('Ở tab Xuất hàng HĐ-1, bấm số ở cột "Đã hạch toán" của 1 dòng'), "—",
         exp('Popup tiêu đề "Đã hạch toán · <mã hàng>": cột Mã phiếu, Ngày, SL, Trạng thái; bấm mã mở phiếu ở tab mới', 'Không có phiếu: "Không có phiếu"'))
    D.tc("Bấm thẻ trạng thái lọc bảng", "P2", "Như trên.", steps('Bấm thẻ "Chưa yêu cầu"', "Bấm lại thẻ đó"), "—",
         exp("Bảng chỉ còn dòng Chưa yêu cầu; không có dòng nào: \"Không có dòng hàng ở trạng thái này\"", "Bấm lại thì bỏ lọc"))
    D.tc("Ẩn tiến độ theo giá trị với hợp đồng ẩn giá", "P2", "NV X xem được HĐ-1 nhờ quyền Xem hợp đồng ẩn giá (ngoài phạm vi xem thật).",
         steps("NV X mở tab Xuất hàng HĐ-1"), "—", exp('Không có thẻ "Tiến độ xuất hàng (theo giá trị)"; các cột số lượng vẫn hiện'))

    # ---------------------------------------------------------------- II. THÊM MỚI
    D.section("THÊM MỚI")
    if is22:
        D.tc("Lưu nháp yêu cầu xuất khuyến mại", "P0", hd, steps(tao_yc(), "Bỏ trống Vận chuyển", 'Bấm "Lưu nháp"'), "SL xuất Ổ cắm Q1 = 3, bỏ tick Đèn L1",
             exp('Không hỏi xác nhận; báo "Đã tạo yêu cầu xuất hàng <mã>", đóng popup', "Yêu cầu loại Xuất khuyến mại hợp đồng ở Đang tạo, 1 dòng Ổ cắm Q1 SL 3, giá 0",
                 "Lưu nháp không bắt Kho / Vận chuyển nhưng dòng quà vẫn phải đúng", "Còn lại của Ổ cắm Q1 trên tab vẫn = 5 (nháp không giữ chỗ quà)"))
        D.tc("Gửi duyệt yêu cầu xuất khuyến mại", "P0", hd, steps(tao_yc(), "Chọn Vận chuyển = Nhân viên vận chuyển", 'Bấm "Gửi duyệt"', 'Bấm "Gửi duyệt" ở hộp xác nhận'), "Ổ cắm Q1 = 3",
             exp('Hộp "Xác nhận gửi duyệt": "Gửi duyệt yêu cầu xuất khuyến mại của hợp đồng "<mã HĐ-1>"?"', "Báo thành công, yêu cầu ở Chờ duyệt, kho = KM1",
                 "Tab Xuất hàng: Ổ cắm Q1 Đang xuất = 3, Còn lại = 2"))
        D.tc("Bắt buộc ô khi Gửi duyệt — báo cùng lúc", "P0", hd + "\nCông ty có 2 kho khuyến mại (không chọn sẵn).", steps(tao_yc(), 'Bỏ trống Kho khuyến mại, Vận chuyển', 'Bấm "Gửi duyệt"'), "—",
             exp('Dưới cả 2 ô cùng lúc: "Bắt buộc phải nhập"', "Không gửi"))
        D.tc("Công ty vận chuyển bắt Số km dự kiến", "P1", hd, steps(tao_yc(), 'Vận chuyển = "Công ty vận chuyển"', "Bỏ trống Số km dự kiến, Gửi duyệt"), "—",
             exp('Hiện ô "Số km dự kiến" (*)', 'Dưới ô: "Bắt buộc phải nhập"'))
        D.tc("SL xuất vượt còn lại / <= 0", "P0", hd, steps(tao_yc(), "Nhập SL Ổ cắm Q1 = 6, SL Đèn L1 = 0", "Bấm Gửi duyệt"), "6 / 0",
             exp('Dưới ô Ổ cắm Q1: "Vượt SL còn lại (5)"; dưới ô Đèn L1: "Số lượng phải lớn hơn 0."', "Số đã gõ giữ nguyên, không gửi"))
        D.tc("Không chọn dòng quà nào", "P1", hd, steps(tao_yc(), "Bỏ tick cả 2 dòng", "Bấm Lưu nháp"), "—",
             exp('Báo "Vui lòng chọn ít nhất 1 hàng tặng để xuất."'))
        D.tc("Bỏ 1 dòng không bỏ hết", "P2", hd, steps(tao_yc(), "Bỏ tick dòng Đèn L1"), "—", exp("Chỉ dòng Đèn L1 bỏ tick, mờ đi; ô chọn tất cả bỏ tick; dòng Ổ cắm Q1 vẫn tick"))
        D.tc("Hai yêu cầu chờ cùng giữ quà", "P1", "HĐ-1 đã có yêu cầu 22 Chờ duyệt Ổ cắm Q1 = 3.", steps(tao_yc()), "—",
             exp("Popup: Ổ cắm Q1 Còn lại = 2, SL xuất mặc định 2", 'Nhập 3 thì "Vượt SL còn lại (2)"'))
        D.tc("Hợp đồng không còn quà", "P2", "HĐ-4 của A còn quà nhưng tất cả đang nằm ở yêu cầu chờ.", steps("Mở tab Xuất hàng HĐ-4"), "—",
             exp('Không có nút "Xuất khuyến mại"; nếu mở popup từ trước thì bảng ghi "Hợp đồng không còn hàng tặng nào để xuất"'))
    else:
        lb = "Lưu và gửi duyệt"
        D.tc("Lưu nháp yêu cầu " + ten, "P0", hd, steps(tao_yc(), "Hình thức xuất Qua kho, chọn Kho xuất K1, Vận chuyển Nhân viên vận chuyển",
                                                         "Bỏ tick các dòng khác, giữ " + t["vd_line"] + " SL " + t["vd_sl"], 'Bấm "Lưu nháp"'), t["vd_line"] + " = " + t["vd_sl"],
             exp('Báo "Tạo yêu cầu xuất hàng thành công.", về danh sách', "Yêu cầu loại " + ten + " ở Đang tạo, 1 dòng",
                 "Tab Xuất hàng HĐ-1: Đã yêu cầu của dòng tăng " + t["vd_sl"] + " (nháp có giữ chỗ), Còn lại giảm tương ứng"))
        D.tc("Lưu và gửi duyệt — hợp đồng đủ mốc", "P0", hd, steps(tao_yc(), "Điền đủ, giữ dòng " + t["vd_line"], 'Bấm "' + lb + '"', 'Xác nhận ở hộp "Xác nhận lưu và gửi duyệt"'), "—",
             exp("Yêu cầu ở Chờ duyệt (không qua TP / BGĐ)", "Không gửi thông báo cho Kế toán kho (chỉ hiện ở danh sách chờ)"))
        D.tc("Lưu và tiếp tục", "P2", hd, steps(tao_yc(), 'Bấm "Lưu và tiếp tục"'), "—",
             exp("Yêu cầu được lưu ở Đang tạo (nháp)", "Form trở về trống để lập yêu cầu mới"))
        D.tc("Bảng mặc định tick hết, SL = Còn lại", "P1", hd, steps(tao_yc()), "—",
             exp("Mọi dòng chọn được còn hàng tự tick", "SL xuất = Còn lại của dòng", ("Aptomat A1 Còn lại = 6, Vỏ tủ V1 Còn lại = 2" if c == 20 else "Tủ điện T1 Còn lại = 2, Cáp C1 Còn lại = 100")))
        D.tc("SL xuất vượt Còn lại khi gửi duyệt", "P0", hd, steps(tao_yc(), "Nhập SL " + t["vd_line"] + " lớn hơn Còn lại", 'Bấm "' + lb + '"'), ("7" if c == 20 else "101"),
             exp('Báo: Sản phẩm "' + t["vd_line"] + '" vượt số lượng còn được xuất (' + ("6" if c == 20 else "100") + ").", "Không lưu"))
        D.tc("SL xuất = 0 khi gửi duyệt", "P1", hd, steps(tao_yc(), "Nhập SL 1 dòng đang tick = 0", "Bấm " + lb), "0",
             exp('Báo "Số lượng phải lớn hơn 0."'))
        D.tc("SL xuất sai khi Lưu nháp", "P1", hd, steps(tao_yc(), "Nhập SL 1 dòng = 0, dòng khác hợp lệ", 'Bấm "Lưu nháp"'), "0",
             exp('Báo lỗi dòng SL = 0 như khi gửi, KHÔNG âm thầm bỏ dòng đó khỏi phiếu'))
        D.tc("Không chọn dòng nào", "P1", hd, steps(tao_yc(), "Bỏ tick tất cả", "Bấm " + lb), "—",
             exp('Báo "Vui lòng chọn ít nhất một hàng hoá có số lượng hợp lệ."', 'Bấm "Lưu nháp" khi bỏ tick hết: cũng báo, KHÔNG tự lưu toàn bộ dòng của hợp đồng'))
        D.tc("Bắt buộc ô khi gửi duyệt", "P0", "—", steps(tao_yc(), "Bỏ trống Kho xuất, Vận chuyển", "Bấm " + lb), "—",
             exp('Báo "Vui lòng chọn kho xuất." / "Vui lòng chọn hình thức vận chuyển."', 'Chưa chọn hợp đồng: "Vui lòng chọn hợp đồng."'))
        D.tc("Công ty vận chuyển bắt Số km", "P1", "—", steps(tao_yc(), 'Vận chuyển = "Công ty vận chuyển"', "Bỏ trống Số km, gửi"), "—",
             exp('Hiện ô "Số km" (*); báo "Vui lòng nhập số km dự kiến."'))
        D.tc("Xuất thẳng ẩn Kho và Vận chuyển", "P1", hd, steps(tao_yc(), 'Gạt Hình thức xuất sang "Xuất thẳng"'), "—",
             exp('Ẩn Kho xuất, Vận chuyển; dòng nhắc "Xuất thẳng — không qua kho, không cần chọn Kho xuất / Vận chuyển"', "Lưu được không cần kho"))
        D.tc("Tồn kho không đủ chỉ cảnh báo", "P2", "Kho K1 còn 1 " + t["vd_line"] + ".", steps(tao_yc(), "Chọn kho K1, SL " + t["vd_line"] + " = " + t["vd_sl"]), "—",
             exp('Ô Tồn kho chữ vàng, rê chuột "Tồn kho không đủ"', "Vẫn lưu / gửi được (kho sẽ chặn ở bước đề nghị)"))
        D.tc("Đổi hợp đồng khi đã có dòng", "P2", hd + "\nA có HĐ-6 Có hiệu lực.", steps(tao_yc(), "Bấm ô Hợp đồng, chọn HĐ-6"), "—",
             exp('Hộp "Đổi nguồn": "Đổi nguồn sẽ thay toàn bộ danh sách hàng hoá. Tiếp tục?"', 'Bấm "Tiếp tục" thì bảng thay bằng dòng của HĐ-6'))
        D.tc("Ghi chú tối đa 255 ký tự", "P2", "—", steps(tao_yc(), 'Bấm "Thêm ghi chú", nhập 256 ký tự, Lưu nháp'), "256 ký tự",
             exp("Báo lỗi ghi chú vượt 255 ký tự, không lưu", 'Bấm "Bỏ ghi chú" khi đã gõ: hỏi "Bỏ ghi chú?" - "Nội dung ghi chú vừa nhập sẽ bị xoá."'))
    if c == 20:
        D.tc("Giới hạn chung theo dòng cha — con bị chặn bởi cha đã bán tay", "P0", hd + "\nĐã có yêu cầu Xuất bán hợp đồng (chưa hủy) Tủ điện T1 = 1 bộ.",
             steps(tao_yc()), "—",
             exp("Vỏ tủ V1 Còn lại = 1 (= (2 - 1) x 1); Aptomat A1 Còn lại = 3 (= (2 - 1) x 3)", 'Nhập Aptomat A1 = 4: "Sản phẩm "Aptomat A1" vượt số lượng còn được xuất (3)."'))
        D.tc("Con đã chiếm bộ thì giảm phần cha còn bán tay", "P0", hd + "\nĐã có yêu cầu Xuất sản xuất (chưa hủy): Aptomat A1 = 4.",
             steps("A mở màn Tạo yêu cầu, Loại = Xuất bán hợp đồng, chọn HĐ-1"), "—",
             exp("Tủ điện T1 Còn lại = 0 (4 / 3 làm tròn lên = 2 bộ đã chiếm)", "Không chọn được Tủ điện T1 để bán tay"))
    if c == 21:
        D.tc("Dòng cha đã lắp đủ từ hàng con không bán tay được", "P0", hd + "\nĐã có Phiếu xuất hàng Xuất sản xuất hoàn tất đủ 2 bộ Tủ điện T1.",
             steps("A mở màn Tạo yêu cầu Xuất bán hợp đồng, chọn HĐ-1"), "—",
             exp("Tủ điện T1 Còn lại = 0; chỉ còn Cáp C1 chọn được", "Tab Xuất hàng: Tủ điện T1 nhãn \"Đã lắp 2/2 bộ\", Đã hạch toán = 2"))
        D.tc("Phụ lục giảm làm giảm Còn lại", "P1", "HĐ-1 có phụ lục giảm Có hiệu lực giảm Cáp C1 còn 80.", steps("A tạo yêu cầu Xuất bán HĐ-1"), "—",
             exp("Cáp C1 Còn lại = 80", 'Tab Xuất hàng có cột "SL sau giảm"'))
    D.tc("Người không lập hợp đồng không lập được yêu cầu", "P0", hd, steps("B mở tab / màn Tạo yêu cầu và cố chọn HĐ-1 (ví dụ mở link có sẵn hợp đồng)"), "—",
         exp("Không thấy HĐ-1 trong popup chọn hợp đồng / không có nút trên hợp đồng",
             'Nếu cố gửi vẫn bị chặn: "Chỉ người lập hợp đồng mới được tạo yêu cầu xuất hàng."'))
    D.tc("Hợp đồng chưa có hiệu lực", "P1", "HĐ-2 của A ở KH đã ký.", steps("A mở link màn Tạo yêu cầu kèm HĐ-2" if not is22 else "A cố lập yêu cầu xuất khuyến mại cho HĐ-2"), "—",
         exp('Báo "Hợp đồng không đủ điều kiện tạo yêu cầu xuất hàng" / "Hợp đồng chưa có hiệu lực nên chưa xuất hàng được."', "Không tạo phiếu"))
    if not is22:
        D.tc("Đang có hàng giữ / mượn quá hạn", "P2", "A có hàng giữ quá hạn; cấu hình chặn \"Lập yêu cầu xuất hàng\" bật.", steps(tao_yc(), "Bấm " + "Lưu và gửi duyệt"), "—",
             exp('Popup chặn "Có hàng giữ quá hạn!" (hoặc mượn / nhập thẳng quá hạn)', "Xuất thẳng không bị chặn bởi cấu hình này"))

    # ---------------------------------------------------------------- III. CHỈNH SỬA
    D.section("CHỈNH SỬA")
    D.tc("Sửa yêu cầu nháp", "P0", "A có yêu cầu " + ten + " YC-1 Đang tạo.",
         steps(MENU_YC, "Mở YC-1, bấm \"Sửa\"", "Đổi SL " + t["vd_line"] + ", Lưu nháp"), "SL mới hợp lệ",
         exp("Ô Loại yêu cầu khoá" + ("; ô Hợp đồng chỉ đọc (link sang hợp đồng); có ô Kho khuyến mại (*); bảng quà: STT, Cần xuất, Mã hàng, Tên hàng, Model, ĐVT, Số lượng (Tặng · Đã xuất · Đang xuất · Còn lại · Đề nghị), Giá" if is22 else ""),
             'Báo "Cập nhật yêu cầu xuất hàng thành công.", về màn chi tiết', "Lịch sử thêm dòng \"Thay đổi thông tin\" (SL cũ > mới)"))
    D.tc("Sửa rồi gửi duyệt", "P0", "Như trên.", steps("Mở Sửa YC-1", 'Bấm "Lưu và gửi duyệt"'), "—", exp("YC-1 sang Chờ duyệt"))
    D.tc("Không sửa được phiếu không còn nháp / của người khác", "P0", "YC-2 của A Chờ duyệt; YC-3 nháp của B.",
         steps("A mở YC-2, rồi mở link Sửa YC-3"), "—",
         exp('YC-2 không có nút "Sửa"', 'Mở link Sửa YC-3: "Bạn không có quyền sửa yêu cầu này (chỉ sửa được phiếu nháp do bạn tạo)."'))
    if is22:
        D.tc("Đổi kho khuyến mại ghi lịch sử", "P2", "YC-1 loại 22 nháp, kho KM1; công ty có thêm KM2.", steps("Sửa YC-1, đổi Kho khuyến mại sang KM2, Lưu nháp"), "—",
             exp("Lưu thành công", 'Lịch sử YC-1 có dòng "Thay đổi thông tin" ghi Kho khuyến mại KM1 > KM2'))
        D.tc("Sửa nháp vượt còn lại", "P1", "YC-1 nháp Ổ cắm Q1 = 3; có yêu cầu khác Chờ duyệt Ổ cắm Q1 = 2.", steps("Sửa YC-1, giữ SL 3, Lưu nháp"), "—",
             exp('Dưới ô: "Vượt SL còn lại (3)" nếu còn lại < 3; toast "Số lượng đề nghị của hàng khuyến mại chưa hợp lệ."'))
    else:
        D.tc("Đổi hợp đồng ở phiếu nháp", "P2", "YC-1 nháp.", steps("Sửa YC-1, chọn hợp đồng khác"), "—",
             exp("Đổi được (hỏi Đổi nguồn)", 'Phiếu không còn nháp mà cố đổi: "Chỉ được đổi nguồn khi phiếu đang nháp."'))
        D.tc("Lý do không duyệt hiện khi sửa lại", "P1", "YC-4 bị Không duyệt với lý do \"Sai kho\".", steps("A mở YC-4"), "—",
             exp('Khối "Ghi chú duyệt" hiện "Sai kho"', "A sửa và gửi lại được"))

    # ---------------------------------------------------------------- IV. XÓA
    D.section("XÓA")
    D.tc("Xóa yêu cầu nháp", "P1", "YC-1 của A Đang tạo.", steps("A mở YC-1, bấm \"Xóa\"", "Xác nhận"), "—",
         exp('Hộp "Xóa yêu cầu xuất hàng": "Xóa yêu cầu xuất hàng "<mã>"? Hành động không thể hoàn tác."', 'Báo "Đã xóa yêu cầu xuất hàng.", về danh sách',
             "Số lượng giữ chỗ được trả lại Còn lại trên tab Xuất hàng"))
    D.tc("Không có nút Xóa ngoài nháp / người khác", "P1", "YC-2 Chờ duyệt của A; YC-3 nháp của B.", steps("A mở YC-2", "Người có quyền xem tổng công ty mở danh sách"), "—",
         exp('YC-2 không có "Xóa"', "YC-3 (nháp của B) không hiện ở danh sách của người khác"))

    # ---------------------------------------------------------------- V. GỬI DUYỆT
    D.section("GỬI DUYỆT")
    if is22:
        D.tc("Yêu cầu 22 không qua Trưởng phòng / BGĐ", "P0", "HĐ-7 của A Có hiệu lực nhưng chưa nhập ngày mốc thực hiện, có quà.",
             steps("A lập yêu cầu xuất khuyến mại HĐ-7, Gửi duyệt"), "—",
             exp("Yêu cầu vào thẳng Chờ duyệt, không hỏi về mốc, không vào Đợi TP duyệt"))
        D.tc("Kho khuyến mại không thuộc công ty", "P2", "Kho KM9 là kho khuyến mại của công ty khác.", steps("Gửi yêu cầu 22 với kho KM9 (vd sửa nháp cũ)"), "—",
             exp('Dưới ô kho: "Vui lòng chọn kho khuyến mại thuộc danh sách kho khuyến mại của công ty."'))
    else:
        base = "HĐ-7 của A Có hiệu lực, mốc thực hiện \"Theo ngày KH bàn giao mặt bằng\", CHƯA nhập ngày mốc (chưa có ngày kết thúc thực hiện)."
        D.tc("Hợp đồng chưa đủ mốc vẫn lập được yêu cầu", "P0", base,
             steps("A mở màn xem HĐ-7", 'Bấm "Yêu cầu xuất hàng"'), "—",
             exp('Màn xem HĐ-7 có dải vàng "Hợp đồng chưa đủ mốc tính thời gian thực hiện (chưa nhập ngày KH bàn giao mặt bằng) — Yêu cầu xuất hàng lập lúc này cần Trưởng phòng và Ban giám đốc duyệt."',
                 "HĐ-7 có trong popup Chọn hợp đồng và được nạp sẵn ở màn Tạo yêu cầu (không báo \"Hợp đồng không đủ điều kiện tạo yêu cầu xuất hàng\")"))
        D.tc("Gửi duyệt khi chưa đủ mốc hỏi chuyển TP / BGĐ", "P0", base, steps("A lập yêu cầu " + ten + " cho HĐ-7", 'Bấm "Lưu và gửi duyệt"'), "—",
             exp('Hộp "Xác nhận!": "Hợp đồng <mã HĐ-7> chưa đủ mốc tính thời gian thực hiện (chưa nhập ngày KH bàn giao mặt bằng), cần Trưởng phòng và Ban giám đốc duyệt. Bạn có muốn gửi duyệt không?"',
                 'Bấm "Xác nhận": yêu cầu sang Đợi TP duyệt', "TP1 nhận thông báo [YCXH] Chờ duyệt: <mã>. Hợp đồng chưa đủ mốc tính thời gian thực hiện. Người lập: A. Khách hàng: <KH>"))
        D.tc("Gửi khi chưa đủ mốc vẫn kiểm số lượng", "P0", base, steps("A lập yêu cầu HĐ-7 với SL vượt Còn lại", "Gửi, Xác nhận ở hộp chưa đủ mốc"), "—",
             exp('Vẫn báo vượt số lượng còn được xuất, không tạo phiếu Đợi TP duyệt'))
        D.tc("Không hỏi mốc khi hợp đồng đã đủ mốc", "P1", hd, steps("A gửi duyệt yêu cầu HĐ-1"), "—", exp("Vào thẳng Chờ duyệt, không có hộp chưa đủ mốc"))
        D.tc("Phiếu Đợi TP duyệt hiện cảnh báo", "P1", "YC-5 (HĐ-7) Đợi TP duyệt.", steps("Mở YC-5"), "—",
             exp('Khối cảnh báo "Cần Trưởng phòng và Ban giám đốc duyệt: phiếu gửi khi hợp đồng <mã HĐ-7> chưa đủ mốc tính thời gian thực hiện."'))

    # ---------------------------------------------------------------- VI. DUYỆT PHIẾU (cả chuỗi)
    D.section("DUYỆT PHIẾU")
    if not is22:
        D.tc("TP Chuyển BGĐ duyệt", "P0", "YC-5 Đợi TP duyệt (HĐ-7 phòng KD2).", steps("Đăng nhập TP1", "Mở YC-5", 'Bấm "Chuyển BGĐ duyệt"', "Nhập ghi chú, Xác nhận"), "Ghi chú: Đồng ý xuất trước",
             exp('Hộp "Chuyển BGĐ duyệt": "Chuyển yêu cầu xuất hàng "<mã>" lên Ban giám đốc duyệt?" có ô "Ghi chú duyệt" bắt buộc',
                 'Báo "Chuyển BGD duyệt thành công!", về danh sách; YC-5 ở Đợi BGD duyệt',
                 "GĐ1 nhận thông báo [YCXH] Chờ duyệt: <mã>. TP chuyển BGĐ duyệt — hợp đồng chưa đủ mốc tính thời gian thực hiện…"))
        D.tc("Ghi chú TP bắt buộc / tối đa 1000 ký tự", "P1", "Như trên.", steps("TP1 bấm Chuyển BGĐ duyệt", "Để trống, Xác nhận", "Nhập 1001 ký tự, Xác nhận"), "1001 ký tự",
             exp('Trống: "Vui lòng nhập ghi chú duyệt"', 'Quá dài: "Ghi chú duyệt không được vượt quá 1000 ký tự"'))
        D.tc("BGĐ duyệt", "P0", "YC-5 Đợi BGD duyệt.", steps("Đăng nhập GĐ1", "Mở YC-5", 'Bấm "BGĐ duyệt"', 'Bấm "Duyệt"'), "—",
             exp('Hộp "Xác nhận duyệt": "Duyệt yêu cầu xuất hàng "<mã>"? Phiếu sẽ chuyển sang Chờ duyệt cho Kế toán kho."', 'Báo "Phiếu đã được duyệt thành công"; YC-5 ở Chờ duyệt'))
        D.tc("BGĐ duyệt khi hợp đồng đã bổ sung mốc", "P2", "YC-5 Đợi BGD duyệt; A vừa cập nhật ngày mốc cho HĐ-7.", steps("GĐ1 duyệt YC-5"), "—",
             exp("Duyệt bình thường, không hỏi lại"))
    D.tc("Kế toán kho lập đề nghị xuất kho (Gửi thủ kho)", "P0", "YC-2 Chờ duyệt, kho " + ("KM1" if is22 else "K1") + ".",
         steps("Đăng nhập KT", MENU_YC, 'Mở YC-2, bấm "Lập đề nghị xuất kho"', 'Giữ nguyên SL, bấm "Gửi thủ kho"'), "—",
         exp('Màn "Lập đề nghị xuất kho": ô khoá Mã YCXH, Số hợp đồng, Ngày yêu cầu, Người yêu cầu, Khách hàng, Địa chỉ…; "Kho xuất" (*) khoá, đã điền sẵn ' + ("kho khuyến mại KM1 của yêu cầu" if is22 else "K1 theo yêu cầu") + '; ô "KD chịu vận chuyển"; Ghi chú',
             "Bảng Hàng hóa: Mã, Tên hàng, Thương hiệu, Model, ĐVT, SL yêu cầu, SL được xuất" + (" (tồn của kho khuyến mại)" if is22 else "") + ", SL xuất kho, Hình ảnh tham khảo; tab \"Danh sách tổng hợp\"",
             'Báo "Đã tạo đề nghị xuất kho PDNXK-xxxxx", về danh sách đề nghị; đề nghị ở Chờ duyệt; YC-2 ở Đã đề nghị'))
    D.tc("Lập đề nghị Lưu nháp rồi gửi sau", "P1", "Như trên.", steps("KT lập đề nghị, bấm \"Lưu nháp\"", "Mở đề nghị, Sửa, bấm \"Gửi thủ kho\""), "—",
         exp("Lưu nháp: đề nghị Đang tạo, YC-2 Đang lập đề nghị", "Gửi: đề nghị Chờ duyệt, YC-2 Đã đề nghị"))
    D.tc("Chọn bớt dòng / giảm SL ở đề nghị", "P1", "YC-2 có 2 dòng.", steps("KT lập đề nghị, bỏ tick 1 dòng, giảm SL dòng kia", "Gửi thủ kho"), "—",
         exp("Đề nghị chỉ có 1 dòng với SL đã giảm", 'SL xuất kho > SL yêu cầu hoặc <= 0: "Số lượng xuất của "<tên>" phải lớn hơn 0 và không vượt quá SL yêu cầu (<SL>)."',
             'Bỏ tick hết: "Vui lòng chọn ít nhất một hàng hoá."'))
    D.tc("Kho không đủ tồn khi gửi thủ kho", "P0", "Kho " + ("KM1" if is22 else "K1") + " chỉ còn 1 " + t["vd_line"] + ", yêu cầu " + t["vd_sl"] + ".",
         steps("KT lập đề nghị, Gửi thủ kho"), "—",
         exp(("Kho khuyến mại không đủ số lượng để xuất: " if is22 else "Kho không đủ số lượng để xuất: ") + t["vd_line"] + " (cần " + t["vd_sl"] + ", được xuất 1). Vui lòng cập nhật lại số liệu!",
             "Lưu nháp thì không kiểm tồn"))
    D.tc("Thủ kho thấy đề nghị của kho mình", "P0", "Đề nghị DN-1 (kho " + ("KM1" if is22 else "K1") + ") Chờ duyệt; TK không có quyền Xem đề nghị xuất kho.",
         steps("Đăng nhập TK", MENU_DN), "—", exp("Thấy DN-1", "TK2 (thủ kho kho khác) không thấy DN-1, mở link thì không xem được"))
    D.tc("Thủ kho lập phiếu xuất kho", "P0", "DN-1 Chờ duyệt.",
         steps("TK mở DN-1, bấm \"Tạo phiếu xuất kho\"", "Ở mỗi hàng nhập SL xuất theo vị trí cho đủ", 'Bấm "Lưu"'), "—",
         exp('Màn "Lập phiếu xuất kho": ô khoá Mã ĐNXK, Loại xuất (' + ten + '), Kho xuất, Khách hàng, Nơi giao hàng; ô "Hàng cồng kềnh", Ghi chú; khối Hình thức vận chuyển; mỗi hàng 1 bảng Vị trí / Tồn khả dụng / SL xuất',
             'Báo "Phiếu đã được lưu. Hãy tạo phiếu đi lấy hàng", sang chi tiết phiếu xuất kho (Đang tạo, bước đi lấy hàng)', "DN-1 ở Đang xuất kho; yêu cầu ở Đang xuất kho; tồn CHƯA bị trừ"))
    D.tc("Phiếu xuất kho kiểm số lượng theo vị trí", "P1", "Như trên.", steps("TK nhập SL 1 vị trí vượt tồn khả dụng", "Bấm Lưu", "Để 1 hàng không nhập SL nào, Lưu"), "—",
         exp('Dưới ô: "Không được lớn hơn <tồn>."; khi Lưu: "Có vị trí nhập số lượng vượt tồn khả dụng."', 'Không nhập SL nào: "Chưa chọn số lượng xuất."',
             'Một hàng chưa có vị trí nào: báo "Dữ liệu không khớp" bằng TIẾNG VIỆT (không hiện câu tiếng Anh)'))
    D.tc("Phiếu lấy hàng — giao người đi lấy, In", "P0", "PXK-1 của TK Đang tạo, bước đi lấy hàng.",
         steps("TK mở PXK-1, bấm \"Phiếu lấy hàng\"", 'Ở "Phiếu 1" chọn người đi lấy', 'Bấm "In"'), "—",
         exp('Màn "Phiếu đi lấy hàng" có khối PHIẾU ĐI LẤY HÀNG và CÁC PHIẾU LẤY HÀNG (nút "Thêm phiếu", kéo thả dòng giữa các phiếu)',
             'Nút "In" chỉ hiện khi phiếu có dòng + đã chọn người; In mở "Xem trước phiếu lấy hàng 1"',
             'Mọi dòng đã có người đi lấy thì hiện nút "Xuất kho" (sang màn Sửa)'))
    D.tc("Chưa hoàn thành lấy hàng thì không Gửi xuất kho", "P0", "PXK-1 còn dòng chưa giao người đi lấy.", steps("TK mở link Sửa PXK-1"), "—",
         exp('Báo "Chưa hoàn thành lấy hàng!"', 'Chi tiết / danh sách không có nút "Sửa"'))
    D.tc("Gửi xuất kho trừ tồn, hợp đồng sang Đang thực hiện", "P0", "PXK-1 đã lấy xong; HĐ-1 đang Có hiệu lực, chưa xuất lần nào.",
         steps("TK mở Sửa PXK-1", 'Bấm "Gửi xuất kho"'), "—",
         exp('Báo "Phiếu đã được gửi", về chi tiết; PXK-1 Chờ duyệt', "Tồn kho vật lý kho " + ("KM1" if is22 else "K1") + " giảm đúng SL", "DN-1 Đã xuất kho; yêu cầu Đã xuất kho",
             'HĐ-1 chuyển "Đang thực hiện", lịch sử HĐ-1 ghi "Xuất kho lần đầu: <mã PXK-1>"', 'Tab Xuất hàng: cột "Đã xuất kho" tăng'))
    D.tc("Công ty vận chuyển: bắt chuyến xe", "P1", "Yêu cầu có Vận chuyển = Công ty vận chuyển.", steps("TK lập phiếu xuất kho, không chọn chuyến, Lưu"), "—",
         exp('Báo "Bạn chưa nhập đầy đủ thông tin." + dưới ô "Bắt buộc phải chọn chuyến xe"', 'Gửi xuất kho khi chuyến chưa duyệt xuất phát: "Chuyến xe chưa được duyệt — duyệt chuyến xe trước khi gửi."'))
    pxh_btn = "Gửi duyệt"
    D.tc("Kế toán kho lập Phiếu xuất hàng — Hoàn tất", "P0", "PXK-1 Chờ duyệt (đã gửi xuất kho), cùng công ty KT.",
         steps("KT mở PXK-1, bấm \"Tạo phiếu xuất hàng\"", "Kiểm phân bổ kho kế toán, bấm \"" + pxh_btn + "\"", 'Xác nhận ở hộp "Xác nhận gửi duyệt"'), "—",
         exp('Màn "Lập phiếu xuất hàng": Loại xuất = ' + ten + ", Phiếu xuất kho, Thủ kho, Kho, Người nhận hàng, Người yêu cầu, Phòng ban, Hợp đồng (link), NVKD, Tỷ giá 1 / VND, Khách hàng; tab Vận chuyển, Bốc xếp; bảng Hàng hoá có cột Kho kế toán / SL xuất / SL được xuất",
             "KHÔNG có ô Ghi chú, File đính kèm, khối Tài khoản hạch toán với loại này",
             'Báo "Đã tạo phiếu xuất hàng PXH-xxxxx", về danh sách; phiếu Đã hoàn thành, Ngày hạch toán = hôm nay',
             "PXK-1 Đã hạch toán; DN-1 Đã hạch toán; yêu cầu Đã hạch toán (lịch sử \"Tự động chuyển do Hoàn tất Phiếu xuất hàng <mã>\")"))
    if c == 20:
        D.tc("Bút toán xuất hàng con", "P0", "Như trên (PXH loại 20, Aptomat A1 x3 giá vốn 100.000).", steps("Người có quyền Xem giá vốn hàng hoá mở PXH, tab \"Hạch toán\""), "—",
             exp("Nợ 1541 / Có 1561 = 300.000 (mỗi hàng 1 dòng Có, tổng Nợ)", "Không có doanh thu, không có 131"))
        D.tc("Đủ 1 bộ: tự nhập + tự xuất bán hàng cha", "P0", hd + "\nĐã hoàn tất xuất con: Vỏ tủ V1 x1, Aptomat A1 x3 (đúng 1 bộ).",
             steps("Hoàn tất phiếu xuất hàng con cuối cùng của bộ"), "—",
             exp('Tự sinh Phiếu nhập hàng PNH-xxxxx vào "Kho lắp ráp hợp đồng" (ghi chú "Tự động nhập hàng cha lắp từ hàng con (phiếu xuất <mã>)"): Nợ 155 / Có 1541 = tổng giá vốn con của bộ',
                 'Tự sinh Phiếu xuất hàng loại Xuất bán hợp đồng, Đã hoàn thành, xuất thẳng: 1 Tủ điện T1, giá bán theo dòng cha HĐ, 8 cụm hạch toán, giá vốn Nợ 632 / Có 155',
                 'Tab Xuất hàng: Tủ điện T1 nhãn "Đã lắp 1/2 bộ", Đã xuất kho = 1, Đã hạch toán = 1; popup số hiện mã PNH với trạng thái "Lắp ráp tự động từ hàng con" (không link)'))
        D.tc("Chưa đủ bộ thì chờ, cộng dồn qua phiếu sau", "P0", hd, steps("Hoàn tất PXH con 1: Aptomat A1 x2, Vỏ tủ V1 x1", "Hoàn tất PXH con 2: Aptomat A1 x1"), "—",
             exp("Sau phiếu 1: không sinh phiếu nhập cha (A1 mới đủ 2/3); giá vốn nằm lại 1541", "Sau phiếu 2: đủ 1 bộ, sinh nhập cha + xuất bán 1 Tủ điện T1"))
        D.tc("Một lần đủ 2 bộ", "P1", hd, steps("Hoàn tất 1 PXH con gồm Vỏ tủ V1 x2, Aptomat A1 x6"), "—",
             exp("Sinh 1 phiếu nhập cha 2 bộ + 1 phiếu xuất bán 2 Tủ điện T1", "Không vượt SL cha trên hợp đồng (2)"))
        D.tc("Thiếu Kho lắp ráp hợp đồng thì không Hoàn tất", "P0", "Công ty chưa có Kho lắp ráp hợp đồng; PXH con đủ 1 bộ.", steps("KT bấm Gửi duyệt ở màn Lập phiếu xuất hàng"), "—",
             exp('Báo "Công ty chưa có Kho lắp ráp hợp đồng nên không thể tự nhập và xuất bán hàng cha. Vui lòng liên hệ quản trị để khởi tạo kho lắp ráp hợp đồng."',
                 "KHÔNG tạo phiếu xuất hàng con, không trừ tồn, không ghi sổ (hoàn lại toàn bộ)"))
        D.tc("Thiếu Hỗ trợ hạch toán chặn cả lần hoàn tất con", "P1", "HĐ-1 chưa có bảng Hỗ trợ hạch toán; PXH con đủ 1 bộ.", steps("KT hoàn tất PXH con"), "—",
             exp('Báo "Hợp đồng <mã> chưa có bảng Hỗ trợ hạch toán (HTHT)!"', "Không lưu gì (phiếu con, nhập cha, xuất bán cha)"))
        D.tc("Hai dòng cha trùng mã không gộp", "P2", "HĐ-8 có 2 dòng cha cùng mã Tủ điện T1, mỗi dòng có con riêng.", steps("Xuất đủ bộ con của dòng cha thứ 2"), "—",
             exp("Chỉ dòng cha thứ 2 được nhập + xuất bán; dòng cha thứ 1 không đổi"))
    elif c == 21:
        D.tc("Bút toán xuất bán lập tay — 8 cụm", "P0", "PXH loại 21 Cáp C1 x40, đơn giá bán 10.000, sau giảm 9.000, VAT 10%, giá vốn 7.000.", steps("Người có quyền Xem giá vốn mở PXH, tab \"Hạch toán\""), "—",
             exp("Doanh thu: Nợ 1311 / Có 5111 + Có 33311 (theo giá trước giảm)", "Giảm trừ: Nợ 5213 + Nợ 33311 / Có 1311 (phần giảm 1.000 x 40)", "Giá vốn: Nợ 632 / Có 1561 = 280.000",
                 "Thưởng thực hiện HĐ (Nợ 5211 / Có 35241), thuế TNCN (Nợ 35241 / Có 3335), hoa hồng tháng + quý, quỹ quản lý rủi ro (Nợ 6411 / Có 35241)", "Tổng Nợ = tổng Có"))
        D.tc("Thiếu cấu hình hạch toán thì không Hoàn tất", "P0", "HĐ-9 chưa có bảng Hỗ trợ hạch toán; PXK của HĐ-9 Chờ duyệt.", steps("KT lập PXH, Gửi duyệt"), "—",
             exp('Báo "Hợp đồng <mã> chưa có bảng Hỗ trợ hạch toán (HTHT)!"', 'Tương tự: "HĐ <mã> chưa cấu hình phòng chính (HTHT)!", "Chưa cấu hình trưởng phòng <tên phòng>!"', "Không trừ tồn, không ghi sổ"))
        D.tc("Xuất thẳng: lập Phiếu xuất hàng từ yêu cầu", "P0", "YC-6 Xuất bán, Xuất thẳng, Chờ duyệt; A có hàng nhập thẳng đủ.",
             steps("KT mở YC-6, bấm \"Lập phiếu xuất hàng\"", "Gửi duyệt"), "—",
             exp("Không qua đề nghị / phiếu xuất kho; PXH Đã hoàn thành, YC-6 Đã hạch toán", "Trừ hàng nhập thẳng của người lập yêu cầu",
                 'Không đủ hàng nhập thẳng: "Hàng nhập thẳng của "<tên>" không đủ để xuất (còn x, cần y theo đơn vị gốc)."',
                 "HĐ chuyển Đang thực hiện ở lần quét tự động 00:20 (không ngay)"))
        D.tc("Khách trả hàng chọn được phiếu đã hạch toán", "P1", "YC-2 Xuất bán đã hạch toán.", steps("A lập Yêu cầu nhập hàng loại Nhập bán trả lại, nguồn hợp đồng"), "—",
             exp("YC-2 có trong danh sách nguồn", 'Sau khi nhập kho: tab Xuất hàng có thẻ "Trả lại", cột Trả lại tăng; Còn lại không tăng'))
    else:
        D.tc("Bút toán xuất khuyến mại", "P0", "PXH loại 22 Ổ cắm Q1 x3 giá vốn 50.000.", steps("Người có quyền Xem giá vốn mở PXH, tab \"Hạch toán\""), "—",
             exp("Chỉ giá vốn: Nợ 632 / Có 1561 = 150.000", "Không doanh thu, giá bán / VAT = 0"))
        D.tc("Hoàn tất cộng Đã xuất của quà", "P0", "Như trên.", steps("A mở tab Xuất hàng HĐ-1"), "—",
             exp("Ổ cắm Q1: Đã xuất = 3, Đang xuất = 0, Còn lại = 2", "Yêu cầu Đã hạch toán"))
        D.tc("Còn quà chưa xuất thì không thanh lý", "P0", "HĐ-1 còn Ổ cắm Q1 = 2 chưa xuất.", steps("A bấm Thanh lý HĐ-1"), "—",
             exp('Báo "Hợp đồng chưa xuất hết hàng khuyến mại: <mã Q1> (2 <ĐVT>), …"'))
        D.tc("Không xác định được quà", "P2", "Phiếu xuất kho cũ không mang liên kết quà, yêu cầu có 2 dòng quà cùng hàng / ĐVT.", steps("KT hoàn tất PXH"), "—",
             exp('Báo "Sản phẩm "<tên>": không xác định được hàng khuyến mại của hợp đồng (phiếu xuất kho không mang liên kết quà; yêu cầu xuất hàng có 2 dòng quà cùng hàng/đơn vị). Vui lòng lập lại phiếu xuất kho."'))
    D.tc("Lưu nháp Phiếu xuất hàng rồi Lưu và duyệt", "P0", "PXK-1 Chờ duyệt.", steps("KT lập PXH, bấm \"Lưu nháp\"", "Mở PXH, bấm \"Sửa\"", 'Bấm "Lưu và duyệt", xác nhận'), "—",
         exp("Lưu nháp: PXH Đang tạo; PXK-1, đề nghị sang Đang hạch toán, yêu cầu Đang hạch toán; chưa trừ tồn / ghi sổ",
             'Màn "Sửa phiếu xuất hàng <mã>": SL thực xuất không sửa được, chỉ phân bổ kho kế toán',
             'Hộp "Xác nhận duyệt": "Lưu và duyệt phiếu xuất hàng <mã>? Sau khi duyệt, tồn kho và hạch toán được cập nhật, phiếu không sửa được nữa."',
             "Sau duyệt: như Hoàn tất (đủ hệ quả" + (" nhập + xuất bán hàng cha" if c == 20 else " cộng Đã xuất quà" if is22 else " 8 cụm") + "); Ngày hạch toán = ngày duyệt"))
    D.tc("Duyệt Phiếu xuất hàng nháp ở màn chi tiết", "P1", "PXH-1 Đang tạo do KT lập.", steps("KT mở PXH-1", 'Bấm "Duyệt", xác nhận'), "—",
         exp('Hộp "Xác nhận duyệt": "Duyệt phiếu xuất hàng <mã>? Sau khi duyệt, tồn kho và hạch toán được cập nhật, phiếu không sửa được nữa."', 'Báo "Đã duyệt phiếu xuất hàng <mã>"'))
    D.tc("Phân bổ kho kế toán khi Hoàn tất", "P1", "PXK-1 Chờ duyệt.", steps("KT lập PXH, xoá kho kế toán của 1 dòng / chọn 2 kho trùng / tổng SL các kho khác SL thực xuất", "Gửi duyệt"), "—",
         exp('Báo lần lượt: "Sản phẩm "<tên>" chưa chọn kho kế toán để xuất." / "Sản phẩm "<tên>" bị chọn trùng kho kế toán." / "Tổng SL các kho kế toán của "<tên>" phải bằng SL thực xuất (<x>)."',
             "Tab lỗi sáng dấu !"))
    D.tc("Bốc xếp khi Hoàn tất", "P2", "Như trên.", steps("Tab Bốc xếp chọn Hình thức thuê = Công ty, không thêm người thực hiện", "Gửi duyệt"), "—",
         exp('Báo "Bốc xếp: thêm ít nhất 1 người thực hiện."', 'Tổng tiền người thực hiện lệch: "Bốc xếp: tổng tiền người thực hiện phải bằng số tiền bốc xếp."'))

    # ---------------------------------------------------------------- VII. KHÔNG DUYỆT
    D.section("KHÔNG DUYỆT PHIẾU")
    D.tc("Kế toán kho Không duyệt yêu cầu", "P0", "YC-2 Chờ duyệt.", steps("KT mở YC-2", 'Bấm "Không duyệt"', "Nhập lý do, bấm Không duyệt"), "Lý do: Sai kho",
         exp('Hộp "Không duyệt yêu cầu xuất hàng": "Không duyệt yêu cầu xuất hàng "<mã>"? Phiếu sẽ chuyển về trạng thái Đang tạo." với ô "Lý do không duyệt" bắt buộc',
             'Báo "Đã không duyệt yêu cầu xuất hàng.", về danh sách; YC-2 Đang tạo, khối "Ghi chú duyệt" = Sai kho'))
    D.tc("Không duyệt thiếu lý do", "P1", "Như trên.", steps("KT bấm Không duyệt, để trống lý do"), "—", exp('Báo "Vui lòng nhập lý do không duyệt."'))
    if not is22:
        D.tc("TP / BGĐ Không duyệt yêu cầu chưa đủ mốc", "P1", "YC-5 Đợi TP duyệt.", steps("TP1 mở YC-5, Không duyệt với lý do"), "—", exp("YC-5 về Đang tạo; BGĐ ở Đợi BGD duyệt làm tương tự"))
    D.tc("Thủ kho Từ chối đề nghị xuất kho", "P0", "DN-1 Chờ duyệt, kho của TK.", steps("TK mở DN-1", 'Bấm "Từ chối"', "Nhập lý do, bấm Từ chối"), "Lý do: Thiếu hàng",
         exp('Hộp "Từ chối đề nghị xuất kho": "Từ chối đề nghị xuất kho "<mã>"? Phiếu sẽ trả về trạng thái Đang tạo cho người lập sửa lại." ô "Lý do từ chối" bắt buộc (chữ mờ "Nhập lý do từ chối (tối đa 255 ký tự)")',
             'Báo "Đã từ chối đề nghị xuất kho PDNXK-xxxxx", về danh sách đề nghị; DN-1 Đang tạo; yêu cầu Đang lập đề nghị',
             "Người lập DN-1 (KT) nhận thông báo [PDNXK] Từ chối: <mã>. Người từ chối: TK. Lý do: Thiếu hàng"))
    D.tc("Từ chối đề nghị: lý do trống / quá 255", "P1", "Như trên.", steps("TK bấm Từ chối, để trống", "Nhập 256 ký tự"), "256 ký tự",
         exp('Trống: "Vui lòng nhập nội dung"', 'Quá dài: "Lý do từ chối không được vượt quá 255 ký tự"'))
    D.tc("Sửa và gửi lại đề nghị bị từ chối", "P1", "DN-1 bị từ chối.", steps("KT mở DN-1, bấm \"Sửa\"", "Giảm SL, Gửi thủ kho"), "—",
         exp('Màn Sửa có khối "Lý do từ chối" (chỉ đọc): Thiếu hàng', 'Báo "Đã cập nhật đề nghị xuất kho <mã>"; DN-1 Chờ duyệt; yêu cầu Đã đề nghị',
             "Màn Sửa chỉ giảm được SL các dòng đang có, không thêm lại dòng đã bỏ"))
    D.tc("Chỉ thủ kho của kho thấy nút Từ chối", "P0", "DN-1 Chờ duyệt kho của TK.", steps("TK2 và KT lần lượt mở DN-1"), "—",
         exp('Không có nút "Từ chối" (không phải thủ kho của kho)', 'Danh sách đề nghị không có mục Từ chối (chỉ ở màn chi tiết)'))
    D.tc("Kế toán kho Từ chối phiếu xuất kho", "P0", "PXK-1 Chờ duyệt, cùng công ty KT.", steps("KT mở PXK-1", 'Bấm "Từ chối"', "Nhập lý do, Từ chối"), "Lý do: Sai lô",
         exp('Hộp "Không duyệt phiếu": "Từ chối phiếu xuất kho "<mã>"?" ô "Lý do từ chối" bắt buộc', 'Báo "Thao tác thành công"; PXK-1 Không duyệt',
             "Đề nghị / yêu cầu giữ Đã xuất kho; tồn CHƯA hoàn lại tới khi nhập lại"))
    D.tc("Từ chối phiếu xuất kho: lý do quá 255", "P2", "Như trên.", steps("KT nhập lý do 256 ký tự, Từ chối"), "256 ký tự",
         exp('Báo bằng tiếng Việt "Vui lòng nhập tối đa 255 ký tự." (không hiện câu tiếng Anh)'))
    D.tc("Nhập lại sau khi phiếu xuất kho bị từ chối", "P0", "PXK-1 Không duyệt, TK là người lập.", steps("TK mở PXK-1, bấm \"Nhập lại\"", 'Bấm "Nhập lại", xác nhận'), "—",
         exp('Màn "Nhập lại hàng": ô khoá Mã PXK gốc, Mã ĐNXK, Loại xuất, Kho xuất, Khách hàng, Ghi chú PXK; bảng nhập lại toàn bộ (không chọn bớt); "Ghi chú phiếu nhập lại" (tối đa 255)',
             'Hộp "Xác nhận nhập lại": "Nhập lại toàn bộ hàng của phiếu "<mã>"?"', 'Báo "Hàng đã được nhập lại", về danh sách phiếu nhập lại; PNL Chờ xuất lại; PXK-1 Đã nhập lại; tồn hoàn đúng vị trí / lô'))
    D.tc("Xuất lại", "P0", "PXK-1 Đã nhập lại.", steps("TK mở PXK-1, bấm \"Xuất lại\"", "Chọn Người nhận, nhập SL vị trí", 'Bấm "Gửi xuất lại", xác nhận'), "—",
         exp('Màn "Xuất lại phiếu xuất kho": "Người nhận" bắt buộc, Ghi chú, bảng có cột Lô nhập; hộp "Xác nhận gửi xuất lại": "Gửi xuất lại phiếu xuất kho "<mã>"?"',
             'Báo "Phiếu đã được gửi", về danh sách; sinh phiếu xuất kho con Chờ duyệt, trừ tồn; PXK-1 Đã xuất lại; PNL Đã xuất lại', "Kế toán kho lập Phiếu xuất hàng từ phiếu con như bình thường"))
    D.tc("Xuất lại thiếu người nhận", "P2", "Như trên.", steps("Bấm Gửi xuất lại khi chưa chọn Người nhận"), "—", exp('Báo "Bạn chưa nhập đầy đủ thông tin."'))

    # ---------------------------------------------------------------- VIII. HỦY
    D.section("HỦY PHIẾU")
    D.tc("Hủy đề nghị xuất kho nháp", "P1", "DN-2 Đang tạo do KT lập.", steps("KT mở DN-2", 'Bấm "Hủy"', "Nhập lý do, bấm Hủy đề nghị"), "Lý do: Lập nhầm",
         exp('Hộp "Xác nhận hủy": "Hủy đề nghị xuất kho "<mã>"? Phiếu sẽ chuyển sang trạng thái Đã hủy." ô "Lý do hủy" bắt buộc',
             'Báo "Đã hủy đề nghị xuất kho <mã>"; DN-2 Đã hủy; yêu cầu nguồn Đã hủy (kết thúc)'))
    D.tc("Hủy phiếu xuất kho nháp", "P1", "PXK-2 Đang tạo do TK lập.", steps("TK mở PXK-2", 'Bấm "Hủy", bấm "Hủy phiếu"'), "—",
         exp('Hộp "Xác nhận hủy": "Hủy phiếu xuất kho "<mã>"?" (không nhập lý do)', 'Báo "Hủy thành công"; PXK-2 Đã hủy; đề nghị Đã hủy; yêu cầu Đã hủy; tồn không đổi'))
    D.tc("Khoá hủy / từ chối sau khi Phiếu xuất hàng đã hoàn tất", "P0", "Chuỗi YC-2 > DN-1 > PXK-1 đã có PXH Đã hoàn thành.",
         steps("KT mở PXK-1, DN-1, YC-2", "Cố Từ chối / Hủy / Không duyệt (vd bằng link cũ)"), "—",
         exp('Không còn nút Hủy / Từ chối / Không duyệt ở cả 3 phiếu',
             'Cố thao tác bị chặn: "Phiếu xuất kho đã chốt phiếu xuất hàng, không được từ chối." / "Đề nghị xuất kho đã chốt phiếu xuất hàng, không được hủy." / "Yêu cầu xuất hàng đã chốt phiếu xuất hàng, không được hủy, xóa hoặc không duyệt."',
             "Phiếu xuất hàng đã hoàn tất không có chức năng hủy"))
    D.tc("Hủy yêu cầu nháp", "P2", "YC-1 Đang tạo của A.", steps("A mở YC-1, tìm nút Hủy"), "—",
         exp('Yêu cầu nháp bỏ bằng "Xóa"; trạng thái Đã hủy chỉ do hủy đề nghị / phiếu xuất kho kéo theo'))

    # ---------------------------------------------------------------- IX. LỊCH SỬ
    D.section("LỊCH SỬ THAY ĐỔI")
    D.tc("Lịch sử yêu cầu qua cả chuỗi", "P1", "YC-2 đã đi tới Đã hạch toán.", steps("Mở YC-2, xem khối Lịch sử"), "—",
         exp('Có "Tạo mới" (dòng hàng: Mã hàng, ĐVT, Số lượng, Đơn giá, VAT)', 'Các dòng "Thay đổi trạng thái": "Tự động chuyển do lập Đề nghị xuất kho <mã>", "Duyệt do lập Phiếu xuất kho", "Tự động chuyển do lập Phiếu xuất hàng <mã>", "Tự động chuyển do Hoàn tất Phiếu xuất hàng <mã>"'))
    D.tc("Lịch sử đề nghị xuất kho", "P2", "DN-1 bị từ chối 1 lần rồi gửi lại.", steps("Mở DN-1, xem Lịch sử"), "—",
         exp('"Tạo mới"; "Thay đổi trạng thái" Chờ duyệt > Đang tạo kèm lý do từ chối; "Thay đổi thông tin" khi sửa; gửi lại'))
    D.tc("Lịch sử phiếu xuất hàng", "P2", "PXH-1 lưu nháp rồi duyệt.", steps("Mở PXH-1, xem Lịch sử"), "—",
         exp('"Tạo mới"; dòng đổi trạng thái Đang tạo > Đã hoàn thành ghi chú "Lưu & Duyệt phiếu xuất hàng"'))

    # ---------------------------------------------------------------- X. XEM CHI TIẾT
    D.section("XEM CHI TIẾT")
    D.tc("Nút trên chi tiết yêu cầu theo trạng thái", "P1", "Các yêu cầu ở Đang tạo / Chờ duyệt.", steps("A mở yêu cầu Đang tạo", "KT mở yêu cầu Chờ duyệt"), "—",
         exp('Đang tạo (A): "Sửa", "Xóa", "In yêu cầu", "In biên bản giao nhận - bàn giao", "Xuất excel danh sách hàng"',
             'Chờ duyệt (KT cùng công ty): "Lập đề nghị xuất kho"' + (', "Lập phiếu xuất hàng" (khi Xuất thẳng)' if c == 21 else "") + ', "Không duyệt"'))
    D.tc("Nút trên chi tiết phiếu xuất kho", "P1", "PXK ở các bước.", steps("Mở PXK theo từng bước"), "—",
         exp('Đang tạo bước lấy hàng (người lập): "Phiếu lấy hàng", "Hủy"; lấy xong: "Sửa"', 'Chờ duyệt (KT): "Tạo phiếu xuất hàng", "Từ chối"',
             'Không duyệt (người lập): "Nhập lại"; Đã nhập lại: "Xuất lại"; luôn có "In phiếu", "Quay lại"'))
    D.tc("Chi tiết phiếu xuất hàng: giá vốn theo quyền", "P1", "PXH-1 Đã hoàn thành.", steps("Người có / không có quyền Xem giá vốn hàng hoá mở PXH-1"), "—",
         exp('Có quyền: cột Đơn giá vốn, Thành tiền vốn, "Tổng tiền vốn" và tab "Hạch toán"', "Không quyền: không có các cột / tab đó"))
    D.tc("Đợt xuất ở tab Xuất hàng theo bước", "P1", "YC-2 lần lượt Chờ duyệt > Đang xuất kho > Đã xuất kho > Đã hạch toán.", steps("Mở tab Xuất hàng HĐ-1 sau mỗi bước"), "—",
         exp("Mốc YC-2 lần lượt ở: Đã yêu cầu > Kho đang soạn > Đã xuất khỏi kho > Đã hạch toán", 'Yêu cầu đã hủy hiện mờ kèm "· Đã hủy"'))

    # ---------------------------------------------------------------- XI. IN
    D.section("IN PHIẾU")
    D.tc("In yêu cầu xuất hàng", "P2", "YC-2.", steps("Mở YC-2, bấm \"In yêu cầu\""), "—", exp("Mở bản in đúng mẫu, đủ dòng hàng" + ("" if c == 21 else ", không có giá") ))
    D.tc("In đề nghị / giấy tờ đi đường", "P2", "DN-1.", steps("Mở DN-1, bấm \"In đề nghị\", rồi \"In giấy tờ đi đường\""), "—", exp("Mở 2 bản in đúng mẫu"))
    D.tc("In phiếu xuất kho", "P2", "PXK-1.", steps("Mở PXK-1, bấm \"In phiếu\""), "—", exp('In mẫu "Phiếu xuất kho" (không phải "Phiếu lấy hàng")'))

    # ---------------------------------------------------------------- XII. RÀNG BUỘC
    D.section("RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC")
    D.tc("Số Còn lại khớp giữa tab Xuất hàng và màn Tạo yêu cầu", "P0", "HĐ-1 có nhiều yêu cầu ở các trạng thái (có nháp, có đã hủy).",
         steps("So cột Còn lại ở tab Xuất hàng với cột Còn lại ở màn Tạo yêu cầu / popup"), "—",
         exp("Hai số trùng nhau cho từng dòng", "Yêu cầu đã hủy không tính; " + ("nháp 22 không tính" if is22 else "nháp có tính")))
    D.tc("Hai người cùng xử lý 1 phiếu", "P2", "DN-1 Chờ duyệt; TK đang mở form lập phiếu xuất kho, thủ kho phụ cùng kho vừa Từ chối.", steps("TK bấm Lưu"), "—",
         exp('Báo "Đề nghị xuất kho vừa được người khác xử lý (không còn "Chờ duyệt"). Vui lòng tải lại trang."'))
    D.tc("Tồn bán được sau khi hoàn tất", "P1", "Trước / sau khi PXH hoàn tất.", steps("Xem số lượng được xuất của hàng ở màn lập đề nghị khác cùng kho"), "—",
         exp("Sau hoàn tất, đề nghị đã chốt không còn tính vào \"đang xuất\" (không bị trừ đôi)"))
    if c == 20:
        D.tc("Hàng cha lắp tự động không hiện như việc của kinh doanh", "P2", "Đã có bộ lắp tự động.", steps("A xem tab Xuất hàng"), "—",
             exp("Không hiện tài khoản, kho lắp ráp; chỉ số bộ đã lắp và mã phiếu nhập tự động (không link)"))
        D.tc("Kho lắp ráp ẩn ở ô chọn kho", "P2", "—", steps("Mở ô chọn kho kế toán ở màn Lập phiếu xuất hàng"), "—",
             exp('Không có "Kho lắp ráp hợp đồng" (chỉ luồng tự động dùng); kho vẫn có trong danh mục kho và báo cáo tồn'))

    # ---------------------------------------------------------------- XIII. PHÂN QUYỀN
    D.section("PHÂN QUYỀN")
    D.tc("Không có quyền Xem yêu cầu xuất hàng — chỉ thấy phiếu mình lập", "P0", "A không có quyền xem; có YC của A và của B.", steps("Đăng nhập A", MENU_YC), "—",
         exp("Chỉ thấy yêu cầu do A lập"))
    D.tc("Xem yêu cầu xuất hàng — theo phạm vi", "P0", 'NV Y có "Xem yêu cầu xuất hàng" mức Phòng ban (KD2).', steps("NV Y mở danh sách"), "—",
         exp("Thấy yêu cầu không nháp của phòng KD2 + của mình", "Không thấy phòng khác; nháp người khác luôn ẩn"))
    D.tc("Không có Kế toán kho — không lập đề nghị / phiếu xuất hàng", "P0", "B (không có Kế toán kho) mở YC-2 Chờ duyệt.", steps("B mở YC-2", "Mở link Lập đề nghị của YC-2"), "—",
         exp('Không có "Lập đề nghị xuất kho", "Không duyệt"', 'Mở link: "Bạn cần quyền "Kế toán kho" để lập đề nghị xuất kho."'))
    D.tc("Kế toán kho khác công ty", "P0", "KT2 có Kế toán kho, đang làm việc ở ETEK; YC-2 thuộc TPE.", steps("KT2 mở YC-2 / PXK-1"), "—",
         exp('Không có nút "Lập đề nghị xuất kho", "Không duyệt", "Tạo phiếu xuất hàng", "Từ chối"', 'Cố thao tác: "Yêu cầu không thuộc công ty của bạn." / "Phiếu xuất kho không thuộc công ty bạn đang làm."'))
    D.tc("Chỉ thủ kho của kho lập phiếu xuất kho", "P0", "DN-1 kho của TK.", steps("TK2 và KT mở DN-1"), "—",
         exp('Không có "Tạo phiếu xuất kho"', 'Mở link: "Bạn cần là thủ kho của kho này để lập phiếu xuất kho."'))
    D.tc("Thủ kho không cần Kế toán kho để lập / gửi phiếu xuất kho", "P1", "TK không có quyền Kế toán kho.", steps("TK lập, lấy hàng, Gửi xuất kho PXK của DN-1"), "—",
         exp("Làm được đủ các bước"))
    D.tc("Người không lập phiếu xuất kho không lấy hàng / gửi", "P1", "PXK-1 do TK lập; TK3 cũng là thủ kho kho K1.", steps("TK3 mở link Phiếu lấy hàng / Sửa PXK-1"), "—",
         exp('"Bạn không có quyền xem phiếu lấy hàng này." / "Bạn không có quyền sửa / gửi phiếu xuất kho này."'))
    D.tc("Sửa / duyệt Phiếu xuất hàng nháp chỉ người lập", "P1", "PXH-1 Đang tạo do KT lập; KT3 cũng có Kế toán kho.", steps("KT3 mở link Sửa PXH-1"), "—",
         exp('"Chỉ người lập phiếu được sửa / duyệt phiếu xuất hàng đang tạo."', "Danh sách của KT3 không hiện PXH-1 (nháp của người khác)"))
    if not is22:
        D.tc("TP khác phòng không Chuyển BGĐ được", "P0", "YC-5 (HĐ-7 phòng KD2) Đợi TP duyệt; TP3 có quyền Trưởng phòng duyệt hợp đồng bán hàng nhưng quản lý KD1.",
             steps("TP3 mở YC-5"), "—", exp('Không có "Chuyển BGĐ duyệt"; cố thao tác: "Bạn không có quyền thực hiện chức năng này."'))
        D.tc("Chỉ có quyền duyệt hợp đồng (không có quyền vượt hạn mức công nợ) vẫn duyệt được", "P0",
             'TP1 chỉ có "Trưởng phòng duyệt hợp đồng bán hàng"; GĐ1 chỉ có "Ban giám đốc duyệt hợp đồng bán hàng".',
             steps("TP1 Chuyển BGĐ duyệt YC-5", "GĐ1 duyệt YC-5"), "—", exp("Cả 2 bước thành công"))
        D.tc("Chỉ có quyền duyệt xuất hàng vượt hạn mức công nợ không duyệt được phiếu chưa đủ mốc", "P1",
             'NV Z chỉ có "Trưởng phòng duyệt xuất hàng vượt hạn mức công nợ".', steps("NV Z mở YC-5"), "—",
             exp('Không có "Chuyển BGĐ duyệt"; cố thao tác: "Bạn không có quyền thực hiện chức năng này."'))
    D.tc("Xem giá vốn hàng hoá", "P1", "PXH-1 Đã hoàn thành.", steps("Người có / không có quyền mở PXH-1"), "—",
         exp("Chỉ người có quyền thấy giá vốn và tab Hạch toán"))
    return D


# ======================================================================================
for t in (T20, T21, T22):
    D = build(t)
    print("=====", t["feature"])
    build_chuan(os.path.join(HERE, "testcase - Xuat hang tu hop dong - %s.xlsx" % t["fname"]), "Testcase", t["feature"], "Hợp đồng bán hàng",
                [(a, clean(b)) for a, b in desc(t)], D.out(), "phieu")
