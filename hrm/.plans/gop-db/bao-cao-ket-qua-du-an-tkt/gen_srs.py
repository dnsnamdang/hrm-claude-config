# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo kết quả thực hiện dự án TKT" (phân hệ CSKH trước bán › Báo cáo › Báo cáo dự án tiền khả thi) — form chuẩn +
quy định màn BÁO CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup) + chuẩn 04/11 (Mục lục trang riêng căn giữa, Phần 5
bảng 4 cột). Lượt 01/12/2026: xuất SRS theo dòng 135 ảnh user ("Xây dựng báo cáo kết quả thực hiện dự án tiền khả thi").

Chạy: python gen_srs.py  → SRS - Báo cáo kết quả thực hiện dự án TKT.docx
Khuôn chép: ../tong-hop-xuat-nhap-ton/gen_srs.py + ../hoat-dong-kho/gen_srs.py (khung fr(), Phần 5 4 cột, selfcheck) +
  ../bao-cao-tong-hop-cskh-tiem-nang/gen_srs.py (cùng phân hệ, Phần 2 quyền 1 mã có phạm vi).
Nguồn đọc 01/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/assign/report/prospective-project-results/{index.vue, format.js, components/{ResultSummaryBlocks, ResultTrackingTable,
      ProjectListModal, DrillNum, InfoTip}.vue}, components/{V2BaseSmartFilterPanel.vue, modal/filter-customization-modal.vue,
      report/V2BaseReportModal.vue, report/V2BaseReportPrintModal.vue, print/ReportPrintPreviewModal.vue},
      utils/mixins/reportPrintPreviewMixin.js, components/subsystem-menu/presale.js (nhóm "Báo cáo dự án tiền khả thi"),
      components/agent/AgentMarketTree.vue (link "Mở báo cáo kết quả thực hiện dự án TKT").
  BE  Modules/Assign/{Services/Report/ProspectiveProjectResultReportService.php, Services/Report/ProspectiveProjectResultPrintService.php,
      Http/Controllers/Api/V1/ProspectiveProjectResultReportController.php, Export/ProspectiveProjectResult{,List}Export.php,
      Transformers/ProspectiveProjectResultResource/ProjectRowResource.php, Entities/ProspectiveProject.php (STATUS, statusLabel),
      Routes/api.php (6 route GET, KHÔNG checkPermission)}, resources/views/{exports,prints}/assign/prospective_project_result_*.blade.php,
      app/Support/Permissions/Catalog/presale.php (mã presale.bao_cao_ket_qua_du_an_tkt.view, phạm vi 2/3/4),
      Modules/Agent/Tools/KetQuaDuAnTktTool.php (TPE SMART AGENT dùng cùng số liệu).
  Tài liệu: design.md, logic-bao-cao.md, plan.md (Fix + Đổi 05/10/2026).
Ảnh: ./kqtkt_shots — dev-hrm 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt). Bộ lọc mẫu: công ty CỔ PHẦN CÔNG NGHỆ
  THIẾT BỊ TÂN PHÁT, Năm nay (Tháng này chỉ có 21 dự án Đang triển khai). 06_excel / 08_excel_list dựng lại từ file Excel THẬT tải về
  (_capture/xlsx2html.py + shotxlsx.js). Dữ liệu dev có Ngân sách dự kiến rất lớn (dữ liệu thử) nên cột tiền có số dài.
Đối soát dev 01/12 (_capture/doisoat.js, chỉ GET): 431 phép kiểm, 0 sai — 3 tiêu chí × (TỔNG = dải tổng hợp; lập trước + lập trong =
  tổng; mỗi nút Tổng = Đang triển khai + Đóng, Đóng = Thành công + Thất bại; cha = tổng con; số trên bảng = số dòng popup ở 66 nút ×
  5 chỉ tiêu). Năm nay: 23 = 21 + 2 (0 + 2); lập trước 0 + lập trong 23. Excel bảng theo dõi 15 dòng số (TỔNG + 14 nút, đủ mọi cấp).
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
HRM = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HRM, '.claude', 'skills', 'srs-documenter', 'assets'))
sys.path.insert(0, os.path.join(HERE, '..', 'phieu-theo-form-quoc-gia'))
from srs_docx_lib import SrsDoc  # noqa: E402
from srs_split_rows import split_ui_rows  # noqa: E402

TEN = 'Báo cáo kết quả thực hiện dự án TKT'
SHOTS = os.path.join(HERE, 'kqtkt_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo dự án tiền khả thi => Báo cáo kết quả thực hiện dự án TKT'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo kết quả thực hiện dự án TKT.'
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung '
       '(SRS_Các quy tắc chung_VN_1.0), không thực hiện bước After.')
PERM = 'Xem báo cáo kết quả dự án TKT'
V4 = PERM + ' – phạm vi Tổng công ty'
V3 = PERM + ' – phạm vi Công ty'
V2 = PERM + ' – phạm vi Phòng ban'
M_EMPTY = '“Không có dự án TKT nào khớp bộ lọc.”'
M_EMPTY_POP = '“Không có dự án nào khớp bộ lọc.”'
M_NOTLOAD = '“Báo cáo chưa tải xong, vui lòng thử lại.”'
M_NOCOL = '“Vui lòng chọn ít nhất 1 cột để in”'
M_NOPRINT = '“Không có dữ liệu để in”'
M_PRINTERR = '“Không tải được dữ liệu in”'
M_XLS_ERR = '“Lỗi khi xuất Excel”'
M_DATE = '“Ngày kết thúc phải sau ngày bắt đầu.”'
FILE1 = 'bao-cao-ket-qua-du-an-tkt.xlsx'
FILE2 = 'danh-sach-du-an-tkt.xlsx'

A = 'Quản lý kinh doanh / NVKD'
TN = ('Người dùng có quyền thực hiện chức năng: mọi người dùng đã đăng nhập (màn không gắn quyền thao tác); quyền “%s” chỉ quyết định '
      'PHẠM VI dữ liệu (Phần 2) — không có quyền thì chỉ thấy dự án mình chủ trì hoặc mình tạo.' % PERM)
DK = ('1. Người dùng đăng nhập thành công và đang làm việc ở một công ty.\n'
      '2. Người dùng mở màn từ menu CSKH trước bán (hoặc link từ TPE SMART AGENT); màn đã tải xong danh mục lọc và báo cáo.\n'
      '3. Không yêu cầu quyền để mở màn; có quyền “%s” thì thấy rộng hơn dự án của chính mình.' % PERM)

# ---- Nội dung icon ⓘ — chép NGUYÊN VĂN từ code FE (index.vue, ResultSummaryBlocks.vue, ResultTrackingTable.vue)
TIP_PURPOSE = ('MỤC ĐÍCH BÁO CÁO • Theo dõi kết quả thực hiện Dự án TKT trong kỳ: Thành công / Thất bại / Đang triển khai. • Tập dự án '
               'xác định bằng trạng thái tại ĐẦU KỲ — dự án đã tồn tại và chưa ngã ngũ. • Xem theo 3 trục: Phòng ban · Thị trường · Lĩnh '
               'vực Công ty kinh doanh.')
TIP_CRIT = ('Chọn trục cắt của bảng theo dõi: Phòng ban, Thị trường hoặc Lĩnh vực Công ty kinh doanh. Mỗi tiêu chí kèm khối lọc riêng, '
            'đổi tiêu chí sẽ xoá giá trị các ô lọc không còn hiện.')
TIP_DAI = ('DẢI TỔNG HỢP • Gồm 2 khối: nguồn gốc dự án trong kỳ (lập trước kỳ / lập trong kỳ) và kết quả chấm tại cuối kỳ. • Chỉ tiêu '
           'bằng 0 được ẩn. • Bấm vào số ở mỗi ô để mở danh sách dự án tương ứng.')
TIP_META = ('SỐ LIỆU CHUNG CỦA KỲ • Số dự án: tổng dự án TKT của kỳ (đã loại dự án cha và bản nháp Đang tạo). • Số khách hàng: số khách '
            'hàng KHÁC NHAU của các dự án đó. • % ở mỗi ô = số của ô ÷ Tổng dự án.')
TIP_BLK1 = 'DỰ ÁN TKT TRONG KỲ • Dự án lập trước kỳ + Dự án lập trong kỳ = Tổng dự án.'
TIP_BLK2 = ('KẾT QUẢ THỰC HIỆN TRONG KỲ • Chấm theo tiến trình TẠI CUỐI KỲ. • Thành công + Thất bại + Vẫn tiếp tục triển khai = Tổng '
            'dự án.')
AMT = 'Dòng VND: tổng Giá trị đầu tư dự kiến (Ngân sách dự kiến) của các dự án trong ô.'
HINT = 'Bấm vào số để mở danh sách dự án tương ứng.'
TIP_I_TOTAL = ('TỔNG DỰ ÁN • Dự án lập trước kỳ còn chưa đóng tại đầu kỳ + dự án lập trong kỳ. • Không tính dự án cha và dự án còn ở '
               'tiến trình Đang tạo. • ' + AMT + ' • ' + HINT)
TIP_I_BEFORE = 'DỰ ÁN LẬP TRƯỚC KỲ • Ngày lập trước đầu kỳ, tại đầu kỳ chưa Thành công / Thất bại. • ' + AMT + ' • ' + HINT
TIP_I_IN = 'DỰ ÁN LẬP TRONG KỲ • Ngày lập nằm trong kỳ. • ' + AMT + ' • ' + HINT
TIP_I_WON = ('CHUYỂN ĐỔI THÀNH CÔNG • Tiến trình tại cuối kỳ là 9 · 10 · 12 (đã có hợp đồng hiệu lực). • ' + AMT + ' • ' + HINT)
TIP_I_LOST = ('THẤT BẠI • Tiến trình tại cuối kỳ là 11 (Đóng / Không thực hiện, có lý do thất bại). • ' + AMT + ' • ' + HINT)
TIP_I_OPEN = 'VẪN TIẾP TỤC TRIỂN KHAI • Tiến trình tại cuối kỳ là 2 → 8 (chưa có hợp đồng). • ' + AMT + ' • ' + HINT
TIP_C_TOTAL = 'TỔNG DỰ ÁN • Tổng dự án = Đang triển khai + Đóng trong kỳ'
TIP_C_OPEN = 'VẪN TIẾP TỤC TRIỂN KHAI • Còn ở tiến trình 2 → 8 tại cuối kỳ (trước khi có hợp đồng)'
TIP_C_CLOSED = 'ĐÓNG TRONG KỲ • Đóng trong kỳ = Thành công + Thất bại'
TIP_C_WON = 'CHUYỂN ĐỔI THÀNH CÔNG • Đã có Hợp đồng CÓ HIỆU LỰC tại cuối kỳ • Tiến trình 9 · 10 · 12'
TIP_C_LOST = 'THẤT BẠI • Dự án bị HUỶ tại cuối kỳ — tiến trình 11 • Luôn kèm lý do thất bại'
TIP_C_RATE = ('TỶ LỆ THÀNH CÔNG • Thành công ÷ Đóng trong kỳ • KHÔNG chia cho Tổng dự án — dự án đang chạy thì chưa thắng cũng chưa '
              'thua')
TIP_C_HD = 'GIÁ TRỊ HỢP ĐỒNG • Giá trị HĐ cộng trên dự án Thành công • Chờ nguồn hợp đồng HRM — hiện chưa ghi nhận'
TIP_C_DT = ('GIÁ TRỊ ĐẦU TƯ DỰ KIẾN • Lấy theo ô "Ngân sách dự kiến" của Dự án TKT • Cộng trên MỌI dự án của dòng: Thành công, Thất bại '
            'và Đang triển khai')
STATUSES = ('2. Thu thập thông tin dự án, 3. Chờ tiếp nhận làm giải pháp, 4. Đang làm giải pháp, 5. Trao đổi giải pháp với khách hàng, '
            '6. Lập dự toán, 7. Thương thảo giá và giải pháp, 8. Thương thảo hợp đồng, 9. Thực hiện hợp đồng, 10. Nghiệm thu và thanh lý '
            'hợp đồng, 11. Đóng/Không thực hiện dự án, 12. Kết thúc và lưu trữ')
POPCOLS = ('STT, Mã dự án, Tên dự án TKT, Ngày lập dự án, Tiến trình, [cột chiều theo tiêu chí], Kết quả, Lý do thất bại, Giá trị đầu tư '
           'dự kiến (VND)')

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/prospective-project-results', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_rail', 'Báo cáo dự án tiền khả thi': 'menu_nhom',
    'Báo cáo kết quả thực hiện dự án TKT': 'menu_muc', 'Ẩn tìm kiếm nâng cao': 'btn_timkiemnangcao', 'Cài đặt bộ lọc': 'btn_caidatboloc',
    'Số liệu': 'so_drill', 'In báo cáo': 'btn_inbaocao', 'Xuất Excel': 'btn_xuatexcel', 'In danh sách': 'btn_inds',
    'Xuất Excel danh sách': 'btn_xuatds',
}.items()})

UI_OVER = {}
UI_EXPLICIT = {}


def uc(code, name, group, actor):
    from formqg_lib import draw_usecase_qg
    png = os.path.join(UML, 'uc_%s.png' % code.replace('-', ''))
    draw_usecase_qg(png, actor, code, name, group)
    d.figure(png, 'Biểu đồ Use Case — %s %s' % (code, name), width_in=6.2)


def fr(no, title, intro, layout, ui, ev, ui_kw=None, usecase=None, rule=None):
    """Một chức năng 2.x: (Biểu đồ Usecase) · Giới thiệu · Layout · Mô tả giao diện · Event. Trả số mục con kế tiếp."""
    d.h3('2.%d %s' % (no, title))
    k = 1
    if usecase:
        d.p('2.%d.%d Biểu đồ Usecase' % (no, k))
        uc(*usecase)
        k += 1
    d.p('2.%d.%d Giới thiệu' % (no, k))
    tail, anchor = rule
    d.rule_ref(tail + ' ' + RIENG, anchor=anchor)
    d.intro_table(**intro)
    k += 1
    d.p('2.%d.%d Layout màn hình' % (no, k))
    extra = layout.pop('extra', [])
    d.layout(**layout)
    for s, cap in extra:
        d.figure(s, cap, width_in=6.2)
    k += 1
    assert ui and ev, 'Thiếu bảng giao diện / event ở 2.%d' % no
    d.p('2.%d.%d Mô tả chi tiết giao diện' % (no, k))
    d.ui_table(split_ui_rows(ui, UI_OVER, UI_EXPLICIT), **(ui_kw or {}))
    k += 1
    d.p('2.%d.%d Danh sách event và xử lý event' % (no, k))
    d.event_table(ev)
    return k + 1


# ============================================================== TRANG ĐẦU
d.title_block(TEN)
d.doc.add_page_break()  # Mục lục sang trang riêng như bản Drive đã chuẩn hoá
d.h2('Mục lục')
d.doc.paragraphs[-1].alignment = 1  # căn giữa chữ 'Mục lục'
d.toc()

# ============================================================== PHẦN 1
d.h1('Phần 1. Giới thiệu')
d.h2('1 Mục đích')
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo kết quả thực hiện dự án TKT (dự án tiền khả thi) thuộc phân hệ CSKH trước bán, '
    'nhóm Báo cáo dự án tiền khả thi — xây dựng mới trên HRM (hệ thống ERP không có báo cáo này), nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo cho biết, trong một KỲ và trong ĐÚNG MỘT công ty: có bao nhiêu dự án TKT đang được thực hiện, kết quả '
    'tại cuối kỳ ra sao (Thành công / Thất bại / Vẫn tiếp tục triển khai), tỷ lệ thành công và tổng giá trị đầu tư dự kiến — cắt theo 3 '
    'tiêu chí: Phòng ban (▸ Bộ phận ▸ Nhân viên chủ trì ▸ Thị trường), Thị trường (▸ Phòng ban ▸ Bộ phận ▸ Nhân viên) và Lĩnh vực Công ty '
    'kinh doanh (▸ Nhóm ngành ▸ Phòng ban).',
    'Ghi rõ điều kiện một dự án được đưa vào kỳ (lập trong kỳ, hoặc lập trước kỳ mà tại đầu kỳ chưa ngã ngũ), cách chấm kết quả theo '
    'TIẾN TRÌNH TẠI CUỐI KỲ (lấy từ nhật ký chuyển tiến trình, không phải tiến trình hôm nay) và cách tính từng chỉ tiêu, để người '
    'nghiệm thu đối soát được với màn Dự án TKT và giữa các con số trên màn (2 đẳng thức bất biến, dòng cha = tổng dòng con, số trên '
    'bảng = số dòng popup).',
    'Ghi rõ các điểm đã chốt sau thiết kế ban đầu: cột tiền thứ 2 là “Giá trị đầu tư dự kiến” = Ngân sách dự kiến của MỌI dự án (chốt '
    '05/10/2026, thay cách tính cũ trong design.md / logic-bao-cao.md); cột “Giá trị HĐ” còn chờ nguồn hợp đồng HRM nên luôn “—”.',
])
d.p('Phạm vi chức năng (8 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (dải tổng hợp 2 khối + bảng theo dõi nhiều cấp 10 cột, chọn cấp bung sẵn, bung / thu từng dòng, phân trang theo nhóm cấp '
    'gốc); Tìm kiếm và lọc (Kỳ theo dõi, Thời gian, Công ty, Tiêu chí theo dõi và 7–8 ô lọc đổi thứ tự theo tiêu chí); Cài đặt bộ lọc; '
    'Xem danh sách dự án theo con số (popup mở từ mọi con số); In báo cáo (2 bản in, chọn cột); Xuất Excel bảng theo dõi; In danh sách '
    'dự án (từ popup); Xuất Excel danh sách dự án (từ popup).',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt / Không duyệt, Import Excel, Lịch sử '
    'thay đổi, Tùy chỉnh cột bảng; không có ô tìm nhanh ở màn chính (ô tìm chỉ có trong popup). Mọi thay đổi dự án (lập, chuyển tiến '
    'trình, đóng kèm lý do thất bại) làm ở màn Dự án TKT (Phần 5).',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Ban giám đốc / trưởng phòng kinh doanh trả lời 3 câu hỏi quản trị cho từng tiêu chí: thực hiện BAO NHIÊU dự án TKT (cột Tổng dự '
    'án), Ở ĐÂU / AI PHỤ TRÁCH (bung các cấp của cây), KẾT QUẢ RA SAO (Đang triển khai · Đóng trong kỳ · Thành công · Thất bại · Tỷ lệ).',
    'Nhân viên kinh doanh xem kết quả các dự án mình chủ trì; bấm số để ra đúng danh sách dự án, mở dự án ở tab mới để xử lý tiếp.',
    'In / xuất Excel bảng theo dõi (đủ mọi cấp) hoặc danh sách dự án để báo cáo định kỳ.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Kỳ theo dõi và Công ty BẮT BUỘC chọn (không có mục Tất cả): mọi chỉ tiêu tính theo kỳ, báo cáo luôn nằm trong đúng 1 công ty; mặc '
    'định Tháng này + công ty của người dùng (BR-01).',
    'Tập dự án = lập trong kỳ HOẶC lập trước kỳ mà tại đầu kỳ chưa ở tiến trình 9 / 10 / 11 / 12; loại dự án cha và dự án còn Đang tạo '
    'tại cuối kỳ (BR-02, BR-03).',
    'Kết quả chấm theo tiến trình TẠI CUỐI KỲ: 9 · 10 · 12 Thành công, 11 Thất bại, 2 → 8 Đang triển khai; Tổng = Đang triển khai + Đóng '
    'trong kỳ; Đóng = Thành công + Thất bại; Tỷ lệ = Thành công ÷ Đóng (BR-04, BR-05).',
    'Phạm vi dữ liệu theo quyền “' + PERM + '” 3 mức; không có quyền vẫn mở được màn nhưng chỉ thấy dự án mình chủ trì / mình tạo '
    '(BR-08). Màn không ghi dữ liệu nghiệp vụ, không ghi lịch sử (BR-12).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Dự án TKT', 'Dự án tiền khả thi — cơ hội kinh doanh dạng dự án theo dõi ở màn Dự án TKT, đi qua 12 tiến trình.'),
    ('Tiến trình', '12 bước của dự án: 1. Đang tạo, ' + STATUSES + '. Báo cáo hiện dạng “số. tên”.'),
    ('Kỳ theo dõi', 'Đoạn [đầu kỳ, cuối kỳ]: Tháng này (mặc định), Tháng trước, Quý này, Quý trước, Năm nay, Năm trước, Tuỳ chọn (chọn '
                    'Thời gian Từ – Đến). Đầu kỳ tính từ 00:00, cuối kỳ tới 23:59:59.'),
    ('Tiến trình tại một thời điểm', 'Tiến trình của dự án ở lần chuyển tiến trình cuối cùng tính tới thời điểm đó, lấy từ nhật ký '
                                     'chuyển tiến trình của dự án (không lấy tiến trình hiện tại).'),
    ('Dự án lập trước kỳ / lập trong kỳ', 'Bổ dọc theo NGÀY LẬP DỰ ÁN: trước 00:00 ngày đầu kỳ / trong kỳ. Chip “Lập trong kỳ” trong popup.'),
    ('Kết quả (nhóm kết quả)', 'Thành công (Chuyển đổi thành công) = tiến trình 9, 10, 12 tại cuối kỳ; Thất bại = 11; Đang triển khai '
                               '(Vẫn tiếp tục triển khai) = 2 → 8.'),
    ('Đóng trong kỳ', 'Thành công + Thất bại (dự án đã ngã ngũ tại cuối kỳ).'),
    ('Tỷ lệ thành công', 'Thành công ÷ Đóng trong kỳ × 100, 1 chữ số thập phân; Đóng = 0 thì hiện “—”.'),
    ('Giá trị đầu tư dự kiến', 'Ô “Ngân sách dự kiến” trên Dự án TKT; cộng trên mọi dự án (cả Thất bại). Đơn vị VND.'),
    ('Giá trị HĐ', 'Giá trị hợp đồng của dự án Thành công — chờ nguồn hợp đồng HRM, hiện luôn “—”.'),
    ('Tiêu chí theo dõi', 'Trục cắt của bảng: Theo Phòng ban · Theo Thị trường · Theo Lĩnh vực Công ty KD.'),
    ('Thị trường', 'Tỉnh / thành phố của KHÁCH HÀNG gắn với dự án (không phải địa chỉ dự án).'),
    ('Lĩnh vực / Nhóm ngành', 'Nhóm ngành = ô Nhóm ngành ghi trên dự án; Lĩnh vực = Lĩnh vực Công ty kinh doanh mà Nhóm ngành đó thuộc về.'),
    ('Phòng ban / Bộ phận / Nhân viên chủ trì', 'Phòng ban, bộ phận, nhân viên kinh doanh chủ trì ghi trên dự án.'),
    ('Dự án cha', 'Dự án gom nhiều dự án con; KHÔNG đưa vào báo cáo (số của dự án cha là tổng các dự án con).'),
    ('Popup danh sách dự án', 'Cửa sổ “Bạn đang xem: …” mở khi bấm một con số, liệt kê đúng các dự án tạo nên con số đó.'),
    ('Cấu trúc phân cấp', 'Cây nhiều cấp theo tiêu chí; dòng cha = tổng dòng con ở mọi cột số; 1 dòng TỔNG cả kỳ.'),
], widths=[2.0, 4.0])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 mã quyền “' + PERM + '” (phân hệ CSKH trước bán, chức năng “Báo cáo dự án tiền khả thi” trên màn Phân quyền, mã '
    'presale.bao_cao_ket_qua_du_an_tkt.view), gán cho vai trò kèm 1 trong 3 mức phạm vi (Tổng công ty / Công ty / Phòng ban). Màn KHÔNG '
    'gắn quyền thao tác: mục menu luôn hiện, mọi người dùng đã đăng nhập đều mở được màn và dùng mọi chức năng; quyền chỉ quyết định '
    'PHẠM VI dữ liệu. Máy chủ áp phạm vi cho mọi lần lấy danh mục lọc, số liệu, popup, bản in và Excel (không dựa vào giao diện).')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Xem báo cáo, lọc, cài đặt bộ lọc, chọn cấp, popup danh sách dự án, In, Xuất Excel: mọi '
                                            'người dùng đều dùng được; các cột (kể cả cột tiền) hiển thị như nhau.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', V4, 'Ô Công ty mở, chọn được mọi công ty (khi có từ 2 công ty); xem mọi dự án của công ty đang chọn.'),
    ('V2', V3, 'Ô Công ty khóa ở công ty đang làm việc; xem mọi dự án của công ty đó.'),
    ('V3', V2, 'Ô Công ty khóa; xem dự án có Phòng ban chủ trì thuộc các phòng ban mình được phân công quản lý, hoặc Bộ phận chủ trì '
               'thuộc các bộ phận mình quản lý, hoặc mình là nhân viên chủ trì.'),
    ('—', '(Không có quyền)', 'Ô Công ty khóa; chỉ dự án mình là nhân viên chủ trì hoặc mình là người tạo.'),
], widths=[0.8, 2.3, 2.9])
d.p('Có nhiều mức: lấy mức cao nhất (V1 > V2 > V3), tính theo công ty đang làm việc. Người không có V1 gửi công ty khác vẫn bị máy chủ ép '
    'về công ty mình (không báo lỗi). Phạm vi luôn theo mức đã gán cho vai trò, không đặc cách theo tên vai trò.')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không có quyền'], [
    ('FR-01 Xem báo cáo', '✅ mọi công ty', '✅ công ty mình', '✅ phòng ban quản lý', '✅ dự án của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ đổi được Công ty', '✅ Công ty khóa', '✅ Công ty khóa', '✅ Công ty khóa'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅'),
    ('FR-04 Xem danh sách dự án theo con số', '✅', '✅', '✅', '✅'),
    ('FR-05 In báo cáo', '✅', '✅', '✅', '✅'),
    ('FR-06 Xuất Excel báo cáo', '✅', '✅', '✅', '✅'),
    ('FR-07 In danh sách dự án', '✅', '✅', '✅', '✅'),
    ('FR-08 Xuất Excel danh sách dự án', '✅', '✅', '✅', '✅'),
], widths=[2.3, 1.0, 0.9, 1.0, 0.8])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó. '
    'Số liệu của In / Excel luôn cùng phạm vi với màn hình.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền: vẫn mở màn, không báo lỗi; số liệu chỉ gồm dự án mình chủ trì / mình tạo trong công ty của mình (thường rỗng nếu không '
    'làm kinh doanh) → bảng hiện ' + M_EMPTY,
    'Bấm tên dự án trong popup: màn chi tiết Dự án TKT (tab mới) tự áp quyền xem của nó.',
    'Bị đổi quyền khi đang mở màn: lần tải / lọc / bấm số / in / xuất kế tiếp áp phạm vi mới.',
    'Phiên đăng nhập hết hạn → chuyển về màn đăng nhập (quy tắc chung).',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Nút In báo cáo, Xuất Excel', 'Luôn hiện ở đầu khối bộ lọc', 'Báo cáo chưa tải xong → ' + M_NOTLOAD),
    ('Ô Công ty', 'Luôn hiện', 'Chỉ chọn được khi có V1 và có từ 2 công ty; còn lại khóa'),
    ('Ô Thời gian', 'Chỉ khi Kỳ theo dõi = Tuỳ chọn', 'Chưa đủ 2 ngày thì chưa tải báo cáo'),
    ('Ô Thị trường', 'Tiêu chí Theo Phòng ban / Theo Thị trường', 'Ẩn ở Theo Lĩnh vực (xóa giá trị)'),
    ('Ô Lĩnh vực, Nhóm ngành', 'Chỉ tiêu chí Theo Lĩnh vực Công ty KD', 'Ẩn ở 2 tiêu chí còn lại (xóa giá trị)'),
    ('Số bấm được (gạch chân đứt)', 'Số khác 0 ở dải tổng hợp, dòng TỔNG, mọi dòng cây (trừ Tỷ lệ)', 'Số 0 / “—” không bấm được'),
    ('Mũi tên bung / thu dòng', 'Dòng có cấp con', 'Dòng lá không có mũi tên'),
], widths=[2.0, 2.2, 1.8])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A, [0, 1, 2, 3, 4])],
    [('FR-01', 'Xem báo cáo kết quả thực hiện dự án TKT', 'view'),
     ('FR-05', 'In báo cáo', 'io'),
     ('FR-06', 'Xuất Excel báo cáo', 'io'),
     ('FR-07', 'In danh sách dự án', 'io'),
     ('FR-08', 'Xuất Excel danh sách dự án', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Xem danh sách dự án theo con số', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo kết quả thực hiện dự án TKT')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo kết quả thực hiện dự án TKT',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập và xem báo cáo kết quả thực hiện dự án TKT',
           mota='Hiển thị, cho kỳ và công ty đang chọn: (1) dải tổng hợp gồm dòng tóm tắt kỳ và 2 khối “Dự án TKT trong kỳ” (Tổng dự án, '
                'Dự án lập trước kỳ, Dự án lập trong kỳ) và “Kết quả thực hiện trong kỳ” (Chuyển đổi thành công, Thất bại, Vẫn tiếp tục '
                'triển khai); (2) bảng theo dõi dạng cây nhiều cấp theo Tiêu chí theo dõi, 10 cột, 1 dòng TỔNG. Mọi con số (trừ Tỷ lệ) '
                'bấm được để xem danh sách dự án. Màn chỉ đọc.',
           tacnhan=TN,
           dieukien='1. Người dùng đăng nhập thành công.\n2. Người dùng vào màn từ menu CSKH trước bán › Báo cáo › Báo cáo dự án tiền '
                    'khả thi (hoặc link “Mở báo cáo kết quả thực hiện dự án TKT” của TPE SMART AGENT).',
           chinh='1. Người dùng vào màn theo đường dẫn ở mục Layout.\n'
                 '2. Hệ thống tải danh mục lọc trong 1 lần (công ty được phép, phòng ban / bộ phận / nhân viên của công ty, thị trường, '
                 'lĩnh vực, nhóm ngành, tiến trình, kết quả) và chọn sẵn: Kỳ theo dõi = Tháng này, Công ty = công ty của người dùng, Tiêu '
                 'chí = Theo Phòng ban.\n'
                 '3. Hệ thống xác định đầu kỳ / cuối kỳ, lấy tập dự án của công ty trong phạm vi quyền (BR-02, BR-03), tra tiến trình tại '
                 'đầu kỳ và cuối kỳ từ nhật ký chuyển tiến trình, chấm kết quả (BR-04).\n'
                 '4. Hệ thống dựng dải tổng hợp và cây theo tiêu chí, tính chỉ tiêu cho từng dòng và dòng TỔNG (BR-05, BR-06).\n'
                 '5. Hệ thống hiển thị trang 1 (20 nhóm cấp gốc / trang), cây bung sẵn tới cấp đang chọn ở ô “Chọn cấp” (mặc định chỉ '
                 'cấp gốc).\n'
                 '6. Người dùng đổi ô Chọn cấp hoặc bấm mũi tên từng dòng để bung / thu; rê chuột icon ⓘ để đọc giải thích; bấm Thu gọn '
                 'để ẩn 2 khối tổng hợp; bấm số để mở popup danh sách dự án (mục 2.4).',
           phu='• Đang tải → vùng báo cáo mờ đi, không bấm được; dữ liệu cũ giữ nguyên tới khi có dữ liệu mới.\n'
               '• Không có dự án nào → bảng hiện ' + M_EMPTY + ', dòng TỔNG toàn 0 / “—”, khối 1 chỉ còn ô Tổng dự án = 0, khối 2 giữ '
               'ô đầu tiên (Chuyển đổi thành công 0 —).\n'
               '• Máy chủ lỗi khi tải → hiện thông báo lỗi (quy tắc chung), GIỮ báo cáo đang hiển thị, không xóa trắng màn.\n'
               '• Nhiều lần đổi lọc liên tiếp → chỉ kết quả của lần cuối được hiển thị (kết quả về muộn của lần trước bị bỏ).\n'
               '• Người dùng không có quyền → chỉ dự án mình chủ trì / mình tạo (Phần 2).\n'
               '• Tải lại trang (F5) → mọi ô lọc, cấp bung, trang về mặc định (màn không ghi nhớ bộ lọc).\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet='Phân trang theo NHÓM CẤP GỐC (phòng ban / thị trường / lĩnh vực) 10 / 20 / 50 / 100, mặc định 20 — không cắt cha khỏi '
                   'con; dòng TỔNG và dải tổng hợp luôn tính trên toàn tập. Không có Tùy chỉnh cột. Số theo chuẩn quốc tế: dấu phẩy '
                   'ngăn nghìn, dấu chấm thập phân (vd 1,000,000,000; 8.7%). Khác thiết kế ban đầu: cột tiền thứ 2 đổi thành Giá trị '
                   'đầu tư dự kiến của mọi dự án (05/10/2026).'),
       layout=dict(menu=MENU, shot=shot('01_list'), shot_caption='Màn Báo cáo kết quả thực hiện dự án TKT — Năm nay, công ty Tân Phát',
                   extra=[(shot('00_menu'), 'Vị trí mục menu: CSKH trước bán › Báo cáo › Báo cáo dự án tiền khả thi'),
                          (shot('01a_default'), 'Mở màn lần đầu: Tháng này, công ty của người dùng, Theo Phòng ban'),
                          (shot('01c_purpose'), 'Icon ⓘ “Mục đích báo cáo” cạnh tiêu đề khối lọc'),
                          (shot('01d_tip'), 'Icon ⓘ của khối “Dự án TKT trong kỳ”'),
                          (shot('01e_thtip'), 'Icon ⓘ tiêu đề cột Giá trị HĐ (VND)'),
                          (shot('01f_levels'), 'Chọn cấp “Tất cả cấp (đến Thị trường)” — cây bung đủ 4 cấp'),
                          (shot('01h_market'), 'Tiêu chí Theo Thị trường'),
                          (shot('01i_scope'), 'Tiêu chí Theo Lĩnh vực Công ty KD'),
                          (shot('01g_collapsed'), 'Dải tổng hợp đã Thu gọn'),
                          (shot('01j_empty'), 'Kỳ không có dự án (Năm trước): trạng thái rỗng')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', 'Hiển thị', ['- “Báo cáo kết quả thực hiện dự án TKT” trên thanh tiêu đề và tab trình duyệt']),
           ('Dòng tóm tắt kỳ', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- “Tổng hợp <tên kỳ viết thường> (dd/mm/yyyy – dd/mm/yyyy)”, vd “Tổng hợp năm nay (01/01/2026 – 31/12/2026)”',
             '- “· N dự án · M khách hàng”', '- Không hiện đoạn Giá trị HĐ khi chưa có nguồn hợp đồng',
             '- Icon ⓘ: “' + TIP_DAI + '”', '- Icon ⓘ: “' + TIP_META + '”']),
           ('Nút Thu gọn', 'Button', 'Enable', '–', 'Hiển thị',
            ['- Góc phải dải tổng hợp', '- Bấm → ẩn 2 khối, chữ đổi “Mở rộng”; bấm lại → hiện', '- Không ghi nhớ']),
           ('Khối Dự án TKT trong kỳ', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- 3 ô: Tổng dự án, Dự án lập trước kỳ, Dự án lập trong kỳ', '- Icon ⓘ: “' + TIP_BLK1 + '”']),
           ('Ô Tổng dự án', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Số to gạch chân đứt, bấm → popup “Tổng dự án” (mục 2.4)', '- Kèm “· <tổng> VND”', '- Icon ⓘ: “' + TIP_I_TOTAL + '”']),
           ('Ô Dự án lập trước kỳ', 'Link', 'Enable', '≥ 0', 'Ẩn khi = 0',
            ['- Số + % trên Tổng + “· <tổng> VND”', '- Icon ⓘ: “' + TIP_I_BEFORE + '”']),
           ('Ô Dự án lập trong kỳ', 'Link', 'Enable', '≥ 0', 'Ẩn khi = 0',
            ['- Số + % trên Tổng + “· <tổng> VND”', '- Icon ⓘ: “' + TIP_I_IN + '”']),
           ('Khối Kết quả thực hiện trong kỳ', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- 3 ô: Chuyển đổi thành công (viền xanh lá), Thất bại (viền cam), Vẫn tiếp tục triển khai', '- Icon ⓘ: “' + TIP_BLK2 + '”']),
           ('Ô Chuyển đổi thành công', 'Link', 'Enable', '≥ 0', 'Ẩn khi = 0', ['- Số + % + VND', '- Icon ⓘ: “' + TIP_I_WON + '”']),
           ('Ô Thất bại', 'Link', 'Enable', '≥ 0', 'Ẩn khi = 0', ['- Số + % + VND', '- Icon ⓘ: “' + TIP_I_LOST + '”']),
           ('Ô Vẫn tiếp tục triển khai', 'Link', 'Enable', '≥ 0', 'Ẩn khi = 0', ['- Số + % + VND', '- Icon ⓘ: “' + TIP_I_OPEN + '”']),
           ('Ô Chọn cấp', 'Dropdown', 'Enable', '3–4 giá trị', 'Chỉ <cấp gốc>',
            ['- Nằm trong tiêu đề cột Nội dung theo dõi', '- Theo Phòng ban: Chỉ Phòng ban · Đến Bộ phận · Đến Nhân viên · Tất cả cấp (đến '
             'Thị trường)', '- Theo Thị trường: Chỉ Thị trường · Đến Phòng ban · Đến Bộ phận · Tất cả cấp (đến Nhân viên)',
             '- Theo Lĩnh vực: Chỉ Lĩnh vực · Đến Nhóm ngành · Tất cả cấp (đến Phòng ban)',
             '- Hiểu theo TÊN cấp: phòng không chia bộ phận dừng ở Phòng ban khi chọn Đến Bộ phận',
             '- Đổi sang tiêu chí ít cấp hơn → tự kẹp về cấp sâu nhất còn hợp lệ']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Dòng TỔNG: “TỔNG”', '- Cấp gốc: số La Mã I, II… nối tiếp giữa các trang', '- Cấp dưới: 1, 2… rồi 1.1, 1.1.1']),
           ('Cột Nội dung theo dõi', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Dòng TỔNG: chuỗi cấp, vd “PHÒNG BAN / BỘ PHẬN / NHÂN VIÊN / THỊ TRƯỜNG”', '- Dòng cây: tên phòng ban / bộ phận / nhân '
             'viên / thị trường / lĩnh vực / nhóm ngành, thụt lề + vạch màu theo cấp', '- Nhóm thiếu dữ liệu: “Chưa xác định”, '
             '“Chưa xác định thị trường”, “Không thuộc bộ phận” (cuối nhóm)']),
           ('Mũi tên bung / thu', 'Icon Button', 'Enable', '–', 'Theo cấp chọn',
            ['- Chỉ ở dòng có cấp con', '- Rê chuột: “Hiện cấp chi tiết” / “Ẩn cấp chi tiết”', '- Không đổi ô Chọn cấp']),
           ('Cột Tổng dự án', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu', ['- Số bấm được (≠ 0)', '- Icon ⓘ: “' + TIP_C_TOTAL + '”']),
           ('Cột Đang triển khai', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu', ['- Icon ⓘ: “' + TIP_C_OPEN + '”']),
           ('Cột Đóng trong kỳ', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu', ['- Icon ⓘ: “' + TIP_C_CLOSED + '”']),
           ('Cột Thành công', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu', ['- Icon ⓘ: “' + TIP_C_WON + '”']),
           ('Cột Thất bại', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu', ['- Icon ⓘ: “' + TIP_C_LOST + '”']),
           ('Cột Tỷ lệ thành công', 'Table/Grid', 'Read-only', '0.0% – 100.0%', 'Theo dữ liệu',
            ['- Không bấm được', '- Đóng = 0 → “—”', '- Icon ⓘ: “' + TIP_C_RATE + '”']),
           ('Cột Giá trị HĐ (VND)', 'Table/Grid', 'Read-only', '–', '“—”',
            ['- Hiện “—” mọi dòng (chưa có nguồn)', '- Khi có số: bấm → popup Thành công', '- Icon ⓘ: “' + TIP_C_HD + '”']),
           ('Cột Giá trị đầu tư dự kiến (VND)', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Tổng Ngân sách dự kiến, bấm → popup Tổng dự án của dòng', '- Tổng = 0 → “—”', '- Icon ⓘ: “' + TIP_C_DT + '”']),
           ('Số 0 / “—”', 'Label', 'Read-only', '–', 'Theo dữ liệu', ['- Chữ màu nhạt, không gạch chân, không bấm được']),
           ('Phân trang', 'Pagination', 'Enable', '10 / 20 / 50 / 100', '20',
            ['- “Hiển thị a–b / N phòng ban” (thị trường / lĩnh vực theo tiêu chí)', '- Ô Số dòng/trang, nút trang']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', ['- Dưới dòng TỔNG: ' + M_EMPTY]),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', ['- Lỗi máy chủ khi tải báo cáo (quy tắc chung), báo cáo cũ giữ nguyên']),
       ],
       ev=[
           ('Mở màn hình', 'System',
            'Before:\n– Không kiểm quyền mở màn; xác định mức phạm vi của quyền “' + PERM + '” tại công ty đang làm việc.\n'
            'During:\n– Tải danh mục lọc; chọn Công ty = công ty của người dùng (ngoài danh sách được phép → công ty đầu danh sách).\n'
            '– Lấy tập dự án Tháng này, Theo Phòng ban; máy chủ lỗi → thông báo lỗi.\n'
            'After:\n– Hiển thị dải tổng hợp + bảng trang 1, cây chỉ cấp gốc; không ghi dữ liệu, không ghi lịch sử.'),
           ('Đổi ô Chọn cấp', 'Change',
            'Before:\n– Danh sách cấp theo tiêu chí của báo cáo đang hiển thị.\nDuring:\n– Tính lại các dòng được bung theo TÊN cấp, bỏ '
            'mọi bung / thu tay trước đó.\nAfter:\n– Bảng vẽ lại, không gọi máy chủ.'),
           ('Bấm mũi tên một dòng', 'Click',
            'Before:\n– Dòng có cấp con.\nAfter:\n– Bung / thu riêng dòng đó; ô Chọn cấp giữ nguyên.'),
           ('Bấm Thu gọn / Mở rộng', 'Click', 'Before:\n– Dải tổng hợp đang hiện.\nAfter:\n– Ẩn / hiện 2 khối; bảng không đổi.'),
           ('Rê chuột icon ⓘ', 'Click',
            'Before:\n– Ở tiêu đề khối lọc, dòng tóm tắt, tiêu đề khối, từng ô, tiêu đề 8 cột số.\nAfter:\n– Hiện khung giải thích '
            '(nguyên văn ở bảng trên).'),
           ('Bấm một con số', 'Click',
            'Before:\n– Số khác 0, không phải cột Tỷ lệ.\nDuring:\n– Xác định chỉ tiêu + dòng (đường cấp cha) đã bấm.\n'
            'After:\n– Mở popup danh sách dự án (mục 2.4); bảng giữ nguyên.'),
           ('Đổi trang / Số dòng mỗi trang', 'Click',
            'Before:\n– Giữ bộ lọc của báo cáo đang hiển thị.\nDuring:\n– Lấy nhóm cấp gốc của trang mới (đổi số dòng → về trang 1).\n'
            'After:\n– Vẽ lại bảng, áp lại cấp đang chọn; STT La Mã nối tiếp; dòng TỔNG, dải tổng hợp không đổi.'),
       ])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống lấy từng chỉ tiêu, từng cột và nội dung icon ⓘ (nguyên văn trên giao diện). “Tập dữ liệu” là các '
    'dự án TKT ghi công ty = công ty đang chọn, không phải dự án cha, ngày lập ≤ cuối kỳ, trong phạm vi quyền (Phần 2), đã áp các ô lọc '
    '(mục 2.2), thỏa điều kiện kỳ dưới đây. “Tiến trình tại X” lấy từ nhật ký chuyển tiến trình của dự án (lần chuyển cuối cùng ≤ X).')
d.data_table([
    ('Mục đích báo cáo', 'Giải thích chung của màn.', TIP_PURPOSE),
    ('Điều kiện dự án vào kỳ', 'Tiến trình tại cuối kỳ khác “1. Đang tạo”, VÀ (ngày lập trong kỳ HOẶC ngày lập trước đầu kỳ mà tại đầu '
                               'kỳ đã có tiến trình và tiến trình đó KHÔNG phải 9 / 10 / 11 / 12). Dự án lập trước kỳ mà đã Thành công / '
                               'Thất bại trước kỳ không vào kỳ.', '(dùng chung ⓘ Mục đích báo cáo)'),
    ('Dòng tóm tắt kỳ', 'Tên kỳ + đầu kỳ – cuối kỳ; N dự án = Tổng dự án; M khách hàng = số khách hàng KHÁC NHAU của tập dữ liệu (đếm '
                        'không trùng, không cộng theo cấp).', TIP_DAI + ' / ' + TIP_META),
    ('Ô Tổng dự án', 'Đếm dự án của tập dữ liệu = Dự án lập trước kỳ + Dự án lập trong kỳ = Thành công + Thất bại + Vẫn tiếp tục triển '
                     'khai. Dòng VND = tổng Ngân sách dự kiến của các dự án đó.', TIP_I_TOTAL),
    ('Ô Dự án lập trước kỳ / lập trong kỳ', 'Đếm theo ngày lập dự án trước 00:00 đầu kỳ / trong kỳ. % = số ô ÷ Tổng dự án (1 chữ số '
                                            'thập phân; Tổng = 0 → “—”). Ô = 0 bị ẩn.', TIP_I_BEFORE + ' / ' + TIP_I_IN),
    ('Ô Chuyển đổi thành công / Thất bại / Vẫn tiếp tục triển khai', 'Đếm theo tiến trình tại cuối kỳ: 9, 10, 12 / 11 / 2 → 8. Chấm bằng '
     'tiến trình nội bộ, không tra hợp đồng ERP. Ô = 0 bị ẩn (khối toàn 0 giữ ô đầu).', TIP_I_WON + ' / ' + TIP_I_LOST + ' / ' + TIP_I_OPEN),
    ('Cột Tổng dự án', 'Đếm dự án của dòng (dòng cha = tổng các dòng con). = Đang triển khai + Đóng trong kỳ.', TIP_C_TOTAL),
    ('Cột Đang triển khai', 'Đếm dự án tiến trình tại cuối kỳ 2 → 8.', TIP_C_OPEN),
    ('Cột Đóng trong kỳ', 'Thành công + Thất bại của dòng.', TIP_C_CLOSED),
    ('Cột Thành công / Thất bại', 'Đếm tiến trình tại cuối kỳ 9, 10, 12 / 11.', TIP_C_WON + ' / ' + TIP_C_LOST),
    ('Cột Tỷ lệ thành công', 'Thành công × 100 ÷ Đóng trong kỳ, làm tròn 1 chữ số thập phân; Đóng = 0 → “—” (không hiện 0.0%). Không '
                             'cộng theo cấp.', TIP_C_RATE),
    ('Cột Giá trị HĐ (VND)', 'Tổng giá trị hợp đồng của dự án Thành công — nguồn hợp đồng HRM chưa có nên mọi dòng “—” (không phải 0).',
     TIP_C_HD),
    ('Cột Giá trị đầu tư dự kiến (VND)', 'Tổng ô Ngân sách dự kiến của MỌI dự án trong dòng (cả Thất bại); dự án để trống / 0 không '
                                         'cộng; tổng 0 → “—”.', TIP_C_DT),
    ('Cây theo tiêu chí', 'Theo Phòng ban: Phòng ban ▸ Bộ phận ▸ Nhân viên chủ trì ▸ Thị trường; Theo Thị trường: Thị trường ▸ Phòng ban '
                          '▸ Bộ phận ▸ Nhân viên; Theo Lĩnh vực: Lĩnh vực ▸ Nhóm ngành ▸ Phòng ban. Phòng ban / bộ phận / nhân viên '
                          'lấy theo dự án; Thị trường = tỉnh / TP của khách hàng; Nhóm ngành theo dự án, Lĩnh vực = lĩnh vực của nhóm '
                          'ngành đó.', '—'),
    ('Cấp Bộ phận', 'Phòng ban không có bộ phận đang hoạt động → bỏ cấp (Nhân viên nằm thẳng dưới phòng). Phòng có chia bộ phận → dự án '
                    'chưa gán bộ phận gom vào “Không thuộc bộ phận” cuối phòng.', '—'),
    ('Thứ tự dòng', 'Mỗi cấp sắp theo tên A → Z; nhóm “Chưa xác định” (thiếu dữ liệu) xuống cuối.', '—'),
    ('Dòng TỔNG', 'Cùng cách tính với dải tổng hợp trên TOÀN tập (không theo trang): Tổng, Đang triển khai, Thành công, Thất bại luôn '
                  'bằng các ô tương ứng ở dải.', '—'),
    ('Ràng buộc khớp số', 'Mọi dòng: Tổng = Đang triển khai + Đóng; Đóng = Thành công + Thất bại; dòng cha = tổng dòng con; số trên '
                          'bảng = số dòng popup. Đo dev 01/12/2026 (Tân Phát, Năm nay): 23 = 21 + 2 (0 + 2); lập trước 0 + lập trong '
                          '23; 431 phép kiểm, 0 sai.', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Số ở ô Tổng dự án / Dự án lập trước kỳ / Dự án lập trong kỳ', 'Danh sách dự án (mục 2.4)',
     'Các dự án đang tính cho kỳ là dự án nào, mới lập hay chuyển từ kỳ trước', 'Đúng các dự án của ô; số dòng = số trên ô'),
    ('Số ở ô Chuyển đổi thành công / Thất bại / Vẫn tiếp tục triển khai', 'Danh sách dự án (mục 2.4)',
     'Dự án nào đã thắng / thua (lý do gì) / còn đang chạy tại cuối kỳ', 'Dự án đúng nhóm kết quả; số dòng = số trên ô'),
    ('Số ở dòng TỔNG (Tổng dự án, Đang triển khai, Đóng trong kỳ, Thành công, Thất bại)', 'Danh sách dự án (mục 2.4)',
     'Toàn công ty trong kỳ có những dự án nào ở chỉ tiêu đó', 'Toàn tập, đủ cột chiều'),
    ('Số ở dòng cây mọi cấp (5 cột đếm)', 'Danh sách dự án (mục 2.4)',
     'Phòng ban / nhân viên / thị trường / lĩnh vực… này có những dự án nào, kết quả ra sao', 'Dự án của đúng dòng (cố định các cấp '
     'cha); số dòng = số đã bấm'),
    ('Số ở cột Giá trị đầu tư dự kiến', 'Danh sách dự án — chỉ tiêu Tổng dự án (mục 2.4)', 'Tổng tiền này gồm những dự án nào',
     'Mọi dự án của dòng; tổng cột Giá trị trong popup = số đã bấm'),
    ('Số ở cột Giá trị HĐ (khi có nguồn)', 'Danh sách dự án — chỉ tiêu Thành công (mục 2.4)', 'Hợp đồng đã ký của dòng', 'Hiện luôn '
     '“—” nên chưa bấm được'),
    ('Cột Tỷ lệ thành công, số 0, “—”', 'Không có popup', 'Số dẫn xuất / không có dự án', '—'),
    ('Tên dự án trong popup', 'Không phải popup — mở màn chi tiết Dự án TKT ở tab mới', 'Xem / xử lý tiếp dự án mà không mất bộ lọc, '
     'popup đang mở', 'Toàn bộ thông tin dự án'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc',
       rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
       intro=dict(
           ten='Lọc báo cáo theo kỳ, công ty, tiêu chí và các chiều dữ liệu',
           mota='Khối “Bộ lọc báo cáo kết quả thực hiện dự án TKT” có 3 ô khung luôn đứng đầu (Kỳ theo dõi ▸ Công ty ▸ Tiêu chí theo dõi; '
                'chọn Tuỳ chọn thì có thêm ô Thời gian ngay sau Kỳ) và các ô lọc xếp ĐÚNG THỨ TỰ CẤP của tiêu chí đang xem. Ô chọn đổi '
                'giá trị là báo cáo tải lại ngay; nút Tìm kiếm tải lại theo bộ lọc hiện tại; Xóa lọc đưa về mặc định.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng chọn Kỳ theo dõi (Tuỳ chọn → chọn Thời gian Từ – Đến).\n'
                 '2. Người dùng có quyền Tổng công ty chọn Công ty; hệ thống xóa Phòng ban, Bộ phận, Nhân viên, Khách hàng đã chọn, tải '
                 'lại danh mục của công ty mới rồi tải báo cáo.\n'
                 '3. Người dùng chọn Tiêu chí theo dõi; hệ thống xếp lại các ô lọc theo cấp của tiêu chí, xóa giá trị ô bị ẩn (Thị trường '
                 'khi sang Lĩnh vực; Lĩnh vực, Nhóm ngành khi rời Lĩnh vực), tải lại báo cáo.\n'
                 '4. Người dùng chọn các ô lọc: Phòng ban → Bộ phận chỉ còn bộ phận của phòng đó (đổi phòng xóa Bộ phận); Lĩnh vực → Nhóm '
                 'ngành chỉ còn nhóm ngành thuộc lĩnh vực (đổi lĩnh vực xóa Nhóm ngành); Khách hàng gõ ≥ 2 ký tự để tìm.\n'
                 '5. Hệ thống về trang 1, tải lại dải tổng hợp + bảng theo bộ lọc mới (In / Excel / popup về sau dùng đúng bộ lọc của '
                 'báo cáo ĐANG hiển thị).\n'
                 '6. Người dùng bấm Xóa lọc → Tháng này, công ty của người dùng, Theo Phòng ban, các ô khác trống; tải lại.',
           phu='• Kỳ Tuỳ chọn chưa đủ 2 ngày → chưa tải báo cáo, giữ số cũ.\n'
               '• Ngày kết thúc trước ngày bắt đầu → máy chủ từ chối, hiện ' + M_DATE + ', giữ báo cáo cũ.\n'
               '• Bỏ Tuỳ chọn → ô Thời gian biến mất, ngày đã chọn bị xóa.\n'
               '• Không có quyền Tổng công ty → ô Công ty khóa, không đổi được; gửi công ty khác vẫn bị ép về công ty mình.\n'
               '• Ô lọc ra 0 dự án → bảng ' + M_EMPTY + '\n'
               '• Bấm × trên ô chọn → bỏ giá trị, tải lại (Kỳ, Tiêu chí bấm × thì hệ thống về giá trị trống — nên chọn lại).\n'
               '• Bấm Ẩn tìm kiếm nâng cao → khối ô lọc thu lại (nút đổi “Tìm kiếm nâng cao”); bộ lọc vẫn áp.',
           dacbiet='Ô Công ty hiển thị tên bỏ tiền tố “CÔNG TY ”, rê chuột thấy tên đầy đủ; chỉ liệt kê công ty đang hoạt động. Ô Tiến trình '
                   'chỉ 2 → 12 (bỏ Đang tạo — không bao giờ lên báo cáo). Ô Khách hàng tìm từ xa tối đa 20 kết quả. Xóa lọc KHÔNG đưa ô '
                   'Chọn cấp của bảng về “Chỉ <cấp gốc>” (lệch design — xem Phần 4). Bộ lọc không ghi nhớ khi tải lại trang.'),
       layout=dict(menu=MENU + ' => Ẩn tìm kiếm nâng cao', shot=shot('02_filter'), shot_caption='Khối Bộ lọc — Năm nay, Theo Phòng ban',
                   note='Khối bộ lọc nằm đầu màn báo cáo theo đường dẫn ở trên.',
                   extra=[(shot('02b_result'), 'Lọc Kết quả = Thất bại: 2 dự án'),
                          (shot('02c_custom'), 'Kỳ theo dõi = Tuỳ chọn: hiện ô Thời gian ngay sau Kỳ'),
                          (shot('02d_company'), 'Danh sách ô Công ty (tài khoản có phạm vi Tổng công ty)'),
                          (shot('02e_collapsed'), 'Đã bấm Ẩn tìm kiếm nâng cao')]),
       ui=[
           ('Tiêu đề khối lọc', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
            ['- “Bộ lọc báo cáo kết quả thực hiện dự án TKT”', '- Icon ⓘ: “' + TIP_PURPOSE + '”']),
           ('Ô Kỳ theo dõi', 'Dropdown', 'Enable', '7 giá trị', 'Có', 'Tháng này',
            ['- Mặc định: Tháng này', '- Tháng này, Tháng trước, Quý này, Quý trước, Năm nay, Năm trước, Tuỳ chọn',
             '- Không có Tất cả, không có kỳ tương lai', '- Đổi → tải lại ngay']),
           ('Ô Thời gian', 'Datepicker', 'Enable', 'dd/mm/yyyy – dd/mm/yyyy', 'Có khi Kỳ = Tuỳ chọn', 'Trống',
            ['- Chỉ hiện khi Kỳ = Tuỳ chọn, ngay sau Kỳ', '- Đủ 2 ngày mới tải', '- Kết thúc trước bắt đầu → ' + M_DATE]),
           ('Ô Công ty', 'Dropdown', 'Enable / Disable', 'Công ty được phép', 'Có', 'Công ty của người dùng',
            ['- Mặc định: công ty đang làm việc', '- Không có mục Tất cả, không nút ×', '- Khóa khi không có phạm vi Tổng công ty',
             '- Tên bỏ “CÔNG TY ”, rê chuột thấy tên đầy đủ', '- Đổi → xóa Phòng ban, Bộ phận, Nhân viên, Khách hàng']),
           ('Ô Tiêu chí theo dõi', 'Dropdown', 'Enable', '3 giá trị', 'Có', 'Theo Phòng ban',
            ['- Mặc định: Theo Phòng ban', '- Theo Phòng ban, Theo Thị trường, Theo Lĩnh vực Công ty KD', '- Icon ⓘ: “' + TIP_CRIT + '”']),
           ('Thứ tự ô lọc theo tiêu chí', 'Label', 'Hiển thị', '–', '–', 'Theo tiêu chí',
            ['- Phòng ban: Phòng ban · Bộ phận · Nhân viên chủ trì dự án · Thị trường · Khách hàng · Tiến trình · Kết quả',
             '- Thị trường: Thị trường · Phòng ban · Bộ phận · Nhân viên chủ trì dự án · Khách hàng · Tiến trình · Kết quả',
             '- Lĩnh vực: Lĩnh vực · Nhóm ngành · Phòng ban · Bộ phận · Nhân viên chủ trì dự án · Khách hàng · Tiến trình · Kết quả']),
           ('Ô Phòng ban', 'Dropdown', 'Enable', 'Phòng ban của công ty', 'Không', 'Trống',
            ['- Danh sách theo công ty đang chọn, A → Z', '- Lọc phòng ban chủ trì trên dự án', '- Đổi → xóa Bộ phận']),
           ('Ô Bộ phận', 'Dropdown', 'Enable', 'Bộ phận', 'Không', 'Trống', ['- Đã chọn Phòng ban: chỉ bộ phận của phòng đó']),
           ('Ô Nhân viên chủ trì dự án', 'Dropdown', 'Enable', 'Nhân viên công ty', 'Không', 'Trống',
            ['- Nhãn “Tên - Mã phòng - Mã nhân viên”', '- Lọc nhân viên chủ trì ghi trên dự án']),
           ('Ô Thị trường', 'Dropdown', 'Enable', 'Tỉnh / TP', 'Không', 'Trống',
            ['- Danh mục tỉnh / TP dùng chung', '- Lọc theo tỉnh / TP của khách hàng', '- Ẩn ở tiêu chí Lĩnh vực']),
           ('Ô Lĩnh vực', 'Dropdown', 'Enable', 'Lĩnh vực Công ty KD', 'Không', 'Trống',
            ['- Chỉ tiêu chí Lĩnh vực', '- Lọc dự án có Nhóm ngành thuộc lĩnh vực', '- Đổi → xóa Nhóm ngành']),
           ('Ô Nhóm ngành', 'Dropdown', 'Enable', 'Nhóm ngành', 'Không', 'Trống', ['- Đã chọn Lĩnh vực: chỉ nhóm ngành của lĩnh vực']),
           ('Ô Khách hàng', 'Dropdown', 'Enable', '≥ 2 ký tự', 'Không', 'Trống',
            ['- Gợi ý “Nhập tên hoặc mã khách hàng”', '- Tìm theo tên / mã, tối đa 20 kết quả “Mã - Tên”', '- Chọn → tải lại']),
           ('Ô Tiến trình', 'Dropdown', 'Enable', '11 giá trị', 'Không', 'Trống',
            ['- ' + STATUSES, '- Lọc theo tiến trình TẠI CUỐI KỲ']),
           ('Ô Kết quả', 'Dropdown', 'Enable', '3 giá trị', 'Không', 'Trống',
            ['- Chuyển đổi thành công, Thất bại, Vẫn tiếp tục triển khai', '- Lọc theo nhóm kết quả tại cuối kỳ']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải lại báo cáo theo bộ lọc hiện tại']),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Về Tháng này, công ty của người dùng, Theo Phòng ban, ô khác trống', '- Tải lại danh mục + báo cáo']),
           ('Nút Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Thu / mở khối ô lọc', '- Chữ đổi “Tìm kiếm nâng cao” khi đang thu']),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_DATE, '- Lỗi máy chủ khác theo quy tắc chung']),
       ],
       ev=[
           ('Đổi ô Kỳ theo dõi', 'Change',
            'Before:\n– Rời Tuỳ chọn → xóa Từ / Đến ngày.\nDuring:\n– Về trang 1; Tuỳ chọn chưa đủ 2 ngày thì dừng.\n'
            'After:\n– Tải lại báo cáo; dòng tóm tắt ghi tên kỳ mới.'),
           ('Chọn Thời gian (Tuỳ chọn)', 'Change',
            'Before:\n– Đủ Từ ngày và Đến ngày.\nDuring:\n– Máy chủ kiểm Đến ≥ Từ; sai → ' + M_DATE + '\n' + ERR + '\n'
            'After:\n– Báo cáo theo đoạn ngày đã chọn.'),
           ('Đổi ô Công ty', 'Change',
            'Before:\n– Chỉ khi có phạm vi Tổng công ty; ô khóa thì bỏ qua.\nDuring:\n– Xóa Phòng ban, Bộ phận, Nhân viên, Khách hàng; '
            'tải danh mục của công ty mới (giữ nhãn mục đang chọn nếu còn).\nAfter:\n– Tải lại báo cáo công ty mới.'),
           ('Đổi ô Tiêu chí theo dõi', 'Change',
            'Before:\n– 3 tiêu chí.\nDuring:\n– Xếp lại ô lọc; xóa giá trị ô bị ẩn; về trang 1.\n'
            'After:\n– Tải lại; cây, nhãn dòng TỔNG, ô Chọn cấp đổi theo (kẹp cấp nếu tiêu chí ít cấp hơn).'),
           ('Đổi một ô lọc chiều / Tiến trình / Kết quả', 'Change',
            'Before:\n– Phòng ban đổi → xóa Bộ phận; Lĩnh vực đổi → xóa Nhóm ngành.\nDuring:\n– Về trang 1.\n'
            'After:\n– Tải lại báo cáo theo bộ lọc mới.'),
           ('Gõ vào ô Khách hàng', 'Change',
            'Before:\n– Tối thiểu 2 ký tự.\nDuring:\n– Tìm khách hàng theo tên / mã (tối đa 20).\nAfter:\n– Chọn 1 khách → tải lại '
            'báo cáo; bấm × → bỏ lọc.'),
           ('Bấm Tìm kiếm', 'Click', 'Before:\n– Kỳ Tuỳ chọn phải đủ 2 ngày.\nAfter:\n– Tải lại báo cáo theo bộ lọc hiện tại.'),
           ('Bấm Xóa lọc', 'Click',
            'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đặt lại bộ lọc mặc định; tải lại danh mục.\n'
            'After:\n– Tải lại báo cáo; ô Chọn cấp của bảng giữ nguyên.'),
           ('Bấm Ẩn / Tìm kiếm nâng cao', 'Click', 'Before:\n– Khối lọc đang mở / thu.\nAfter:\n– Thu / mở khối ô lọc; không tải lại.'),
       ])
d.p('2.2.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Các ô lọc thu hẹp “Tập dữ liệu” của mục 2.1.6 TRƯỚC khi tính mọi chỉ tiêu (dải tổng hợp, bảng, popup, In, Excel).')
d.data_table([
    ('Kỳ theo dõi', 'Tháng / quý / năm này hoặc liền trước theo ngày máy chủ; Tuỳ chọn = 00:00 Từ ngày → 23:59:59 Đến ngày.', '—'),
    ('Công ty', 'Lọc dự án ghi công ty đó; ngoài phạm vi được phép → ép về công ty hợp lệ.', '—'),
    ('Phòng ban / Bộ phận / Nhân viên chủ trì dự án', 'So với phòng ban / bộ phận / nhân viên chủ trì ghi trên dự án.', '—'),
    ('Thị trường', 'So với tỉnh / TP của khách hàng gắn với dự án (khách không có tỉnh → không khớp ô nào).', '—'),
    ('Lĩnh vực / Nhóm ngành', 'Nhóm ngành so với Nhóm ngành trên dự án; Lĩnh vực = mọi nhóm ngành thuộc lĩnh vực đó.', '—'),
    ('Khách hàng', 'So với khách hàng của dự án.', '—'),
    ('Tiến trình / Kết quả', 'So với tiến trình TẠI CUỐI KỲ (không phải hôm nay) / nhóm kết quả suy từ tiến trình đó.', '—'),
    ('Tiêu chí theo dõi', 'Không thu hẹp tập dữ liệu — chỉ đổi cách bổ cây.', TIP_CRIT),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(ten='Cài đặt các ô lọc hiển thị',
              mota='Cho phép mỗi người dùng tự chọn ô lọc muốn thấy ở khối Bộ lọc và sắp lại thứ tự. Cấu hình lưu theo người dùng cho '
                   'riêng màn này. Danh sách trong cửa sổ là các ô của TIÊU CHÍ ĐANG CHỌN (vd Theo Phòng ban: Kỳ theo dõi, Công ty, Tiêu '
                   'chí theo dõi, Phòng ban, Bộ phận, Nhân viên chủ trì dự án, Thị trường, Khách hàng, Tiến trình, Kết quả).',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm Cài đặt bộ lọc.\n'
                    '2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê các ô lọc kèm ô tích, theo cấu hình đang lưu.\n'
                    '3. Người dùng tích / bỏ tích và kéo tay nắm để đổi thứ tự.\n'
                    '4. Người dùng bấm Lưu.\n'
                    '5. Hệ thống ghi cấu hình cho người dùng, hiển thị “Cập nhật thành công”, đóng cửa sổ và áp ngay lên khối lọc.',
              phu='• Bấm Khôi phục mặc định → tích lại đủ các ô theo thứ tự gốc; phải bấm Lưu mới có hiệu lực.\n'
                  '• Bấm Đóng / (x) / click ra ngoài cửa sổ → đóng, không lưu thay đổi.\n'
                  '• Lưu thất bại → “Thao tác thất bại”, cấu hình cũ giữ nguyên.\n'
                  '• Ẩn một ô lọc đang có giá trị → giá trị vẫn được áp vào báo cáo.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('03_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc (tiêu chí Theo Phòng ban)',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- “Cài đặt bộ lọc”', '- Kèm nút (x) ở góc phải']),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách ô lọc', 'Table/Grid', 'Enable', '10–11 mục', 'Không', 'Theo cấu hình đã lưu',
        ['- Theo tiêu chí đang chọn', '- Theo Phòng ban: Kỳ theo dõi, Công ty, Tiêu chí theo dõi, Phòng ban, Bộ phận, Nhân viên chủ trì '
         'dự án, Thị trường, Khách hàng, Tiến trình, Kết quả']),
       ('Ô tích của ô lọc', 'Checkbox', 'Enable', '–', 'Không', 'Theo cấu hình đã lưu', ['- Tích: ô hiện ở khối lọc', '- Bỏ tích: ẩn']),
       ('Tay nắm kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Rê chuột: “Kéo để sắp xếp”', '- Kéo để đổi thứ tự']),
       ('Nút Lưu', 'Button', 'Enable / Disable', '–', '–', 'Hiển thị', ['- Ghi cấu hình, đóng cửa sổ, áp ngay', '- Khóa khi đang lưu']),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích lại đủ, thứ tự gốc; chưa lưu.'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng cửa sổ; thay đổi chưa lưu bị bỏ.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Như nút Đóng.'),
       ('Khối lọc sau khi lưu', 'Label', 'Hiển thị', '–', '–', 'Theo cấu hình', '- Chỉ còn các ô được tích, đúng thứ tự đã kéo'),
       ('Thông báo kết quả', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- Thành công: “Cập nhật thành công”', '- Thất bại: “Thao tác thất bại”'])],
   ev=[('Bấm Cài đặt bộ lọc', 'Click',
        'Before:\n– Nút luôn hiện ở đầu khối lọc; không cần quyền riêng.\nDuring:\n– Nạp cấu hình đang lưu của người dùng cho màn.\n'
        'After:\n– Mở cửa sổ “Cài đặt bộ lọc”.'),
       ('Kéo đổi vị trí ô lọc', 'Drag',
        'Before:\n– Kéo bằng tay nắm.\nDuring:\n– Đổi thứ tự trong cửa sổ.\nAfter:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Tích / bỏ tích một ô lọc', 'Change',
        'Before:\n– Áp cho mọi ô.\nDuring:\n– Ghi nhận trạng thái tích trong cửa sổ.\nAfter:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình gắn với người dùng đang đăng nhập và màn này.\nDuring:\n– Ghi cấu hình.\n' + ERR + '\n'
        'After:\n– Hiển thị “Cập nhật thành công”; khối lọc cập nhật ngay.'),
       ('Bấm Khôi phục mặc định', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Tích lại toàn bộ, thứ tự gốc.\nAfter:\n– Chưa lưu; phải bấm Lưu.'),
       ('Bấm Đóng, (x) hoặc click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ, khối lọc giữ nguyên.')])

# ------------------------------------------------------------ 2.4 popup
k = fr(4, 'Xem danh sách dự án theo con số',
       rule=('- Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Mở popup danh sách dự án tạo nên một con số',
           mota='Bấm bất kỳ con số (khác 0) nào ở dải tổng hợp, dòng TỔNG hoặc dòng cây để mở popup “Bạn đang xem: …” liệt kê đúng các dự án '
                'của con số đó: 6 ô chỉ tiêu, chip phân bổ theo cơ cấu, bảng dự án có tìm, lọc, sắp xếp, phân trang; từ popup mở dự án ở '
                'tab mới, In danh sách (mục 2.7), Xuất Excel danh sách (mục 2.8).',
           tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã hiển thị và con số được bấm khác 0.',
           chinh='1. Người dùng bấm một con số.\n'
                 '2. Hệ thống mở popup với bộ lọc của báo cáo đang hiển thị + chỉ tiêu đã bấm + dòng đã bấm (cố định các cấp cha); ô lọc '
                 'riêng của popup nhận sẵn giá trị đang lọc ở màn chính; sắp Ngày lập dự án mới nhất trước; khối tổng hợp đang thu gọn.\n'
                 '3. Hệ thống ẩn ô lọc và CỘT của các cấp đã cố định; bỏ cột Bộ phận nếu không dự án nào của dòng thuộc bộ phận.\n'
                 '4. Hệ thống hiển thị tiêu đề “<Chỉ tiêu> theo <Cấp>: <Tên>” (dòng TỔNG / dải: “<Chỉ tiêu> — Tổng số dự án”), dòng phụ '
                 '“<cấp cha> · N dự án · Tổng giá trị đầu tư dự kiến X VND”, bảng trang 1 (20 dòng).\n'
                 '5. Người dùng gõ ô tìm, chọn ô lọc, bấm chip, bấm tiêu đề cột để sắp, đổi trang; bấm Xem tổng hợp để mở 6 ô chỉ tiêu + '
                 'chip; bấm tên dự án để mở chi tiết ở tab mới.\n'
                 '6. Người dùng bấm Đóng / (x) để quay lại báo cáo (báo cáo giữ nguyên).',
           phu='• Lọc trong popup ra 0 dự án → ' + M_EMPTY_POP + '\n'
               '• Đang tải → bảng hiện “Đang tải…”, ô đếm “Đang tải…”.\n'
               '• Chọn Nhóm ngành → ẩn ô Lĩnh vực; chọn Khách hàng → ẩn ô Thị trường; ô bị ẩn bị xóa giá trị.\n'
               '• Bấm Xóa lọc (chỉ hiện khi có lọc / ô tìm) → bỏ mọi lọc riêng của popup, kể cả giá trị nhận từ màn chính.\n'
               '• Máy chủ lỗi → bảng rỗng, 0 dự án.\n'
               '• Mở popup khác → mọi trạng thái (lọc, sắp, trang, thu gọn) đặt lại, không mang từ lần trước.\n'
               '• Bấm Phóng to → popup toàn màn hình; Esc / click ra ngoài → đóng.',
           dacbiet='Lọc, tìm, sắp xếp, phân trang đều ở máy chủ (20 / 50 / 100 dòng / trang, tối đa 200). Lọc trong popup KHÔNG ảnh hưởng '
                   'màn chính. Ô tìm trễ 300 ms sau lần gõ cuối.'),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('04_drill'), shot_caption='Popup bấm Tổng dự án ở dòng TỔNG (23 dự án)',
                   note='Popup được mở ngay trên màn báo cáo khi bấm một con số theo đường dẫn ở trên.',
                   extra=[(shot('04b_drill_sum'), 'Bấm Xem tổng hợp: 6 ô chỉ tiêu + chip phân bổ theo cơ cấu'),
                          (shot('04c_drill_lost'), 'Popup bấm số Thất bại của PHÒNG QUẢN TRỊ THÔNG TIN (2 dự án) — ẩn ô / cột Phòng ban')]),
       ui=[
           ('Tiêu đề popup', 'Label', 'Hiển thị', '–', '–', 'Theo số đã bấm',
            ['- “Bạn đang xem: <Chỉ tiêu> — Tổng số dự án” (dải / dòng TỔNG)', '- “Bạn đang xem: <Chỉ tiêu> theo <Cấp>: <Tên>” (dòng cây)',
             '- Chỉ tiêu: Tổng dự án, Đang triển khai, Đóng trong kỳ, Thành công, Thất bại, Dự án lập trước kỳ, Dự án lập trong kỳ']),
           ('Dòng phụ', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- “<Cấp cha: tên> · …” khi dòng sâu', '- “N dự án · Tổng giá trị đầu tư dự kiến X VND” (mọi trang)']),
           ('Nút Phóng to', 'Icon Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Rê chuột: “Phóng to toàn màn hình” / “Thu nhỏ popup”']),
           ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Rê chuột: “Đóng”', '- Đóng popup']),
           ('Ô tìm', 'Textbox', 'Enable', 'Không giới hạn', 'Không', 'Trống',
            ['- Gợi ý “Tìm theo mã, tên dự án, khách hàng”', '- Khớp một phần, không phân biệt hoa / thường']),
           ('Ô lọc của popup', 'Dropdown', 'Enable', 'Theo tiêu chí', 'Không', 'Giá trị ở màn chính',
            ['- Cùng bộ ô của tiêu chí: Phòng ban, Bộ phận, Nhân viên chủ trì dự án, Thị trường, Lĩnh vực, Nhóm ngành, Khách hàng, Tiến '
             'trình, Kết quả', '- Gợi ý “Chọn phòng ban”, “Chọn tiến trình”…', '- Ẩn ô của cấp đã cố định']),
           ('Nút Xóa lọc (popup)', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn', ['- Chỉ hiện khi có lọc / ô tìm', '- Bỏ hết lọc của popup']),
           ('Ô đếm', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- “N dự án” / “Đang tải…” ở góc phải hàng lọc']),
           ('Nút Xem tổng hợp', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Mặc định thu gọn mỗi lần mở', '- Bấm → hiện 6 ô + chip, chữ đổi “Thu gọn”']),
           ('6 ô chỉ tiêu', 'Label', 'Read-only', '≥ 0', '–', 'Ẩn',
            ['- Tổng dự án, Đang triển khai, Đóng trong kỳ, Thành công (xanh), Thất bại (đỏ), Tỷ lệ thành công', '- Tính trên dự án của '
             'dòng đã bấm sau lọc / tìm của popup (mọi chỉ tiêu)']),
           ('Chip Phân bổ theo cơ cấu', 'Button', 'Enable', '–', '–', 'Ẩn',
            ['- Tiêu đề “Phân bổ theo cơ cấu”', '- Hàng PHÒNG BAN, THỊ TRƯỜNG, LĨNH VỰC (tiêu chí Lĩnh vực: Phòng ban, Lĩnh vực, Thị '
             'trường), mỗi chip “Tên  số dự án”, nhiều trước', '- Bấm chip → lọc theo giá trị đó; bấm lại → bỏ lọc', '- Ẩn theo cùng '
             'luật ẩn ô lọc']),
           ('Cột Mã dự án', 'Table/Grid', 'Read-only', '–', '–', 'Hiển thị', ['- Mã dự án TKT']),
           ('Cột Tên dự án TKT', 'Link', 'Enable', '–', '–', 'Hiển thị',
            ['- Chữ xanh, rê chuột “Xem chi tiết dự án ở tab mới”', '- Bấm → mở chi tiết Dự án TKT ở TAB MỚI',
             '- Chip lam “Lập trong kỳ” với dự án lập trong kỳ']),
           ('Cột Ngày lập dự án', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', '–', 'Hiển thị', ['- Sắp xếp được; mặc định mới nhất trước']),
           ('Cột Tiến trình', 'Badge', 'Read-only', '11 giá trị', '–', 'Hiển thị',
            ['- Tiến trình TẠI CUỐI KỲ dạng “số. tên”', '- Màu theo màn Dự án TKT']),
           ('Cột chiều', 'Table/Grid', 'Read-only', '–', '–', 'Theo tiêu chí',
            ['- Phòng ban (sắp), Bộ phận, Nhân viên chủ trì dự án (sắp), Thị trường (sắp), Lĩnh vực (sắp), Nhóm ngành, Khách hàng',
             '- Thứ tự theo cấp của tiêu chí', '- Bỏ cột của cấp đã cố định; bỏ Bộ phận khi không dòng nào có', '- Trống → “—”']),
           ('Cột Kết quả', 'Badge', 'Read-only', '3 giá trị', '–', 'Hiển thị',
            ['- Thành công (xanh lá), Thất bại (đỏ), Đang triển khai (xanh dương)', '- Sắp xếp được']),
           ('Cột Lý do thất bại', 'Table/Grid', 'Read-only', '–', '–', 'Hiển thị', ['- Chỉ dòng Thất bại; còn lại “—”']),
           ('Cột Giá trị đầu tư dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0', '–', 'Hiển thị',
            ['- Ngân sách dự kiến của dự án, mọi dòng', '- Trống / 0 → “—”', '- Sắp xếp được']),
           ('Biểu tượng sắp xếp', 'Icon Button', 'Enable', '–', '–', 'Hiển thị',
            ['- 2 mũi tên ở 7 cột sắp được', '- Lần 1 tăng dần, lần 2 giảm dần']),
           ('Phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '–', '20', ['- “Hiển thị a–b / N dự án”']),
           ('Nút In danh sách / Xuất Excel danh sách / Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Chân popup', '- In danh sách: mục 2.7', '- Xuất Excel danh sách: mục 2.8', '- Đóng: đóng popup']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_EMPTY_POP, '- “Đang tải…” khi đang tải']),
       ],
       ev=[
           ('Bấm con số (mở popup)', 'Click',
            'Before:\n– Số khác 0; lấy bộ lọc của báo cáo ĐANG hiển thị (không phải ô đang chọn dở).\n'
            'During:\n– Đặt lại trạng thái popup; lấy dự án theo chỉ tiêu + dòng (cùng phạm vi quyền).\n' + ERR + '\n'
            'After:\n– Hiển thị popup trang 1, sắp Ngày lập dự án giảm dần.'),
           ('Gõ ô tìm', 'Change',
            'Before:\n– Chờ 300 ms sau lần gõ cuối.\nDuring:\n– Tìm theo mã, tên dự án, khách hàng; về trang 1.\n'
            'After:\n– Bảng, ô đếm, 6 ô chỉ tiêu, chip cập nhật.'),
           ('Đổi ô lọc / bấm chip', 'Change',
            'Before:\n– Chip là lối tắt của ô lọc cùng chiều.\nDuring:\n– Áp luật ẩn (Nhóm ngành ẩn Lĩnh vực, Khách hàng ẩn Thị '
            'trường); về trang 1.\nAfter:\n– Tải lại danh sách; màn chính không đổi.'),
           ('Bấm tiêu đề cột sắp được', 'Click',
            'Before:\n– Ngày lập dự án, Phòng ban, Nhân viên chủ trì dự án, Thị trường, Lĩnh vực, Kết quả, Giá trị đầu tư dự kiến.\n'
            'During:\n– Cột mới → tăng dần; cùng cột → đảo chiều; về trang 1.\nAfter:\n– Danh sách theo thứ tự mới (In / Excel theo thứ '
            'tự này).'),
           ('Đổi trang / Số dòng', 'Click', 'Before:\n– Giữ lọc + sắp.\nAfter:\n– Tải trang mới; STT nối tiếp.'),
           ('Bấm Xem tổng hợp / Thu gọn', 'Click', 'Before:\n– Có số liệu.\nAfter:\n– Hiện / ẩn 6 ô + chip.'),
           ('Bấm tên dự án', 'Click',
            'Before:\n– Liên kết thật.\nAfter:\n– Mở chi tiết Dự án TKT ở tab mới; popup giữ nguyên.'),
           ('Bấm Đóng, (x), Esc hoặc click ra ngoài', 'Click',
            'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng popup; báo cáo giữ nguyên.'),
       ])
d.p('2.4.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi: con số vừa bấm (vd 2 dự án Thất bại của PHÒNG QUẢN TRỊ THÔNG TIN) là NHỮNG DỰ ÁN NÀO, của khách hàng nào, ai chủ '
    'trì, đang ở tiến trình nào tại cuối kỳ, lý do thất bại gì, giá trị đầu tư bao nhiêu.',
    'Là popup để giữ nguyên ngữ cảnh báo cáo (kỳ, công ty, tiêu chí, cấp đang bung, trang đang xem); bảng theo dõi chỉ có số đếm, bung '
    'tới từng dự án ngay trong cây sẽ làm bảng quá dài và mất tính cộng dồn.',
    'Ràng buộc khớp số: số dòng popup (trước khi lọc thêm trong popup) = con số đã bấm; cùng phạm vi quyền + bộ lọc của báo cáo; tổng '
    'Giá trị ở dòng phụ = số ở cột Giá trị đầu tư dự kiến của dòng (khi mở từ cột đó). Đo dev 01/12/2026: 66 nút × 5 chỉ tiêu, 0 lệch.',
    'Người dùng làm tiếp: tìm / lọc / bấm chip thu hẹp, sắp theo cột, mở dự án ở tab mới, In danh sách (mục 2.7), Xuất Excel danh sách '
    '(mục 2.8). Mỗi lần mở popup đặt lại toàn bộ trạng thái, không mang từ lần trước.',
])
k += 1
d.p('2.4.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô Tổng dự án ở dải / số Tổng dự án ở dòng TỔNG', 'Mọi dự án của tập dữ liệu', '“Tổng dự án — Tổng số dự án”',
     'Không ẩn ô / cột nào'),
    ('Ô Dự án lập trước kỳ / lập trong kỳ', 'Dự án lập trước đầu kỳ / trong kỳ', '“Dự án lập trước kỳ — …” / “Dự án lập trong kỳ — …”',
     'Không ẩn'),
    ('Ô Chuyển đổi thành công / Thất bại / Vẫn tiếp tục triển khai; số cột Thành công / Thất bại / Đang triển khai ở dòng TỔNG',
     'Dự án đúng nhóm kết quả tại cuối kỳ', '“Thành công — …” / “Thất bại — …” / “Đang triển khai — …”', 'Không ẩn'),
    ('Số cột Đóng trong kỳ ở dòng TỔNG', 'Dự án Thành công + Thất bại', '“Đóng trong kỳ — Tổng số dự án”', 'Không ẩn'),
    ('Số ở dòng cấp gốc (Phòng ban / Thị trường / Lĩnh vực)', 'Dự án của dòng theo chỉ tiêu bấm', '“<Chỉ tiêu> theo Phòng ban: <tên>”…',
     'Ẩn ô + cột của cấp đó'),
    ('Số ở dòng cấp sâu (Bộ phận, Nhân viên, Thị trường, Nhóm ngành…)', 'Dự án thỏa ĐỒNG THỜI mọi cấp trên đường dẫn (dòng “Không thuộc '
     'bộ phận” = dự án không có bộ phận)', '“<Chỉ tiêu> theo <Cấp>: <tên>” + dòng phụ cấp cha', 'Ẩn ô + cột mọi cấp trên đường dẫn; '
     'Nhóm ngành cố định → ẩn cả Lĩnh vực'),
    ('Số ở cột Giá trị đầu tư dự kiến (mọi dòng)', 'Mọi dự án của dòng (chỉ tiêu Tổng dự án)', 'Như ô Tổng dự án của dòng',
     'Như dòng tương ứng'),
])
k += 1
d.p('2.4.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('“Tập dữ liệu” của popup = dự án của dòng đã bấm (theo mục 2.1.6), áp thêm ô lọc / ô tìm của popup.')
d.data_table([
    ('Tập dòng', 'Dự án của dòng → áp chỉ tiêu đã bấm (Tổng / Đang triển khai / Đóng / Thành công / Thất bại / lập trước kỳ / lập '
                 'trong kỳ) → sắp xếp → cắt trang.', '—'),
    ('6 ô chỉ tiêu', 'Tính trên dự án của dòng SAU ô tìm / lọc popup, TRƯỚC khi áp chỉ tiêu bấm (nên ô Tổng có thể lớn hơn N dòng khi '
                     'mở từ Thất bại); cách tính như mục 2.1.6.', '—'),
    ('Chip phân bổ', 'Đếm dự án ĐANG liệt kê (đã áp chỉ tiêu, mọi trang) theo Phòng ban / Thị trường / Lĩnh vực, nhiều trước.', '—'),
    ('Dòng phụ N dự án · Tổng giá trị', 'N = số dòng mọi trang; Tổng = cộng Ngân sách dự kiến của các dòng đó.', '—'),
    ('Cột Tiến trình / Kết quả', 'Tiến trình tại cuối kỳ (“số. tên”) / nhóm suy từ tiến trình đó.', '—'),
    ('Cột Lý do thất bại', 'Nguyên nhân thất bại chọn khi đóng dự án; chỉ dòng Thất bại.', '—'),
    ('Cột Giá trị đầu tư dự kiến', 'Ngân sách dự kiến của dự án; 0 / trống → “—”, khi sắp xếp coi như 0.', '—'),
    ('Thứ tự', 'Mặc định Ngày lập dự án giảm dần; sắp theo cột chọn (Kết quả sắp theo nhóm kết quả).', '—'),
])

# ------------------------------------------------------------ 2.5
fr(5, 'In báo cáo', usecase=('FR-05', 'In báo cáo', 'io', A),
   rule=('- Quy tắc In và Báo cáo.', 'list'),
   intro=dict(ten='In báo cáo kết quả thực hiện dự án TKT (xem trước rồi in)',
              mota='Chọn 1 trong 2 bản in — “In bảng theo dõi” (đúng bảng đang xem, ĐỦ MỌI CẤP, kèm dòng TỔNG) hoặc “In danh sách chi '
                   'tiết” (mỗi dự án 1 dòng, đủ cột theo tiêu chí) — chọn cột in, xem trước bản in có letterhead công ty ĐANG CHỌN ở ô '
                   'Công ty, tiêu đề, dòng mô tả kỳ / công ty / tiêu chí / ô lọc đang áp, bảng và “Ngày in”; bấm In.',
              tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong ít nhất 1 lần.',
              chinh='1. Người dùng bấm In báo cáo.\n'
                    '2. Hệ thống mở cửa sổ “In báo cáo”: bản In bảng theo dõi được chọn, tích sẵn mọi cột.\n'
                    '3. Người dùng chọn bản in, tích / bỏ tích cột, bấm In.\n'
                    '4. Hệ thống lấy dữ liệu theo bộ lọc của báo cáo ĐANG HIỂN THỊ (mọi trang, mọi cấp, cùng phạm vi quyền), dựng bản in.\n'
                    '5. Hệ thống mở cửa sổ xem trước (khổ ngang): “Xem trước báo cáo kết quả thực hiện dự án TKT” / “Xem trước danh sách '
                    'dự án TKT”; người dùng bấm In → hộp thoại in của trình duyệt.',
              phu='• Báo cáo chưa tải xong → ' + M_NOTLOAD + ', không mở cửa sổ.\n'
                  '• Bỏ tích hết cột → ' + M_NOCOL + ', cửa sổ không đóng.\n'
                  '• Đổi bản in → danh sách cột đổi theo, tích lại hết.\n'
                  '• Không có nội dung → ' + M_NOPRINT + '; lỗi → ' + M_PRINTERR + ' hoặc câu máy chủ trả.\n'
                  '• Bấm Hủy / (x) / click ra ngoài → đóng, không in.',
              dacbiet='Bản in bảng theo dõi KHÔNG phụ thuộc cấp đang bung trên màn — luôn đủ mọi cấp (STT I / 1 / 1.1, thụt lề). Cột STT và '
                      'Nội dung theo dõi luôn được in. Letterhead theo công ty ghi trên báo cáo (ô Công ty), không theo người in. Bản in '
                      'không có trần số dòng.'),
   layout=dict(menu=MENU + ' => In báo cáo', shot=shot('05_print'), shot_caption='Cửa sổ In báo cáo — bản In bảng theo dõi',
               note='Modal In báo cáo và Xem trước được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.',
               extra=[(shot('05b_preview'), 'Xem trước bản In bảng theo dõi (đủ mọi cấp)'),
                      (shot('05c_print_detail'), 'Bản In danh sách chi tiết — chọn cột'),
                      (shot('05e_preview_detail'), 'Xem trước bản In danh sách chi tiết'),
                      (shot('05d_print_err'), 'Bỏ tích hết cột rồi bấm In: “Vui lòng chọn ít nhất 1 cột để in”')]),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- “In báo cáo”', '- Kèm nút (x) “Đóng”']),
       ('Bản in', 'Radio', 'Enable', '2 giá trị', 'Có', 'In bảng theo dõi',
        ['- Mặc định: In bảng theo dõi (mỗi lần mở về mặc định)', '- In bảng theo dõi: “Đúng bảng đang xem, đủ mọi cấp, kèm dòng TỔNG.”',
         '- In danh sách chi tiết: “Từng dự án một dòng, đủ cột theo tiêu chí đang xem.”']),
       ('Tiêu đề Chọn cột in', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        ['- Icon ⓘ: “Cột STT và Nội dung theo dõi luôn được in.” (bảng theo dõi) / “Cột STT luôn được in.” (danh sách chi tiết)']),
       ('Ô Chọn tất cả', 'Checkbox', 'Enable', '–', 'Không', 'Tích', ['- Tích / bỏ tích mọi cột', '- Bán chọn khi tích 1 phần']),
       ('Danh sách cột (bảng theo dõi)', 'Checkbox', 'Enable', '8 cột', 'Ít nhất 1', 'Tích hết',
        ['- Tổng dự án, Đang triển khai, Đóng trong kỳ, Thành công, Thất bại, Tỷ lệ thành công, Giá trị HĐ (VND), Giá trị đầu tư dự kiến (VND)']),
       ('Danh sách cột (danh sách chi tiết)', 'Checkbox', 'Enable', '12–13 cột', 'Ít nhất 1', 'Tích hết',
        ['- Mã dự án, Tên dự án TKT, Ngày lập dự án, Tiến trình, [cột chiều theo tiêu chí], Kết quả, Lý do thất bại, Giá trị đầu tư dự kiến (VND)']),
       ('Chữ lỗi chọn cột', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_NOCOL),
       ('Nút In (cửa sổ In báo cáo)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Kiểm ≥ 1 cột rồi mở xem trước.'),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng cửa sổ, không in.'),
       ('Cửa sổ Xem trước', 'Popup', 'Read-only', '–', '–', 'Ẩn',
        ['- Letterhead công ty đang chọn', '- “BÁO CÁO KẾT QUẢ THỰC HIỆN DỰ ÁN TKT” hoặc “DANH SÁCH DỰ ÁN TKT”',
         '- “Kỳ dd/mm/yyyy – dd/mm/yyyy · Công ty: <tên đầy đủ> · Tiêu chí theo dõi: … · <ô lọc đang áp>”',
         '- Danh sách chi tiết thêm “N dự án · Tổng giá trị đầu tư dự kiến: X VND”', '- Bảng; “Ngày in: dd/mm/yyyy hh:mm”']),
       ('Nút In (cửa sổ Xem trước)', 'Button', 'Enable / Disable', '–', '–', 'Hiển thị', '- Bấm được khi bản xem trước đã tải xong.'),
       ('Nút (x) cửa sổ Xem trước', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng xem trước.'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTLOAD, '- ' + M_NOPRINT, '- ' + M_PRINTERR])],
   ev=[('Bấm In báo cáo', 'Click',
        'Before:\n– Báo cáo chưa tải xong → ' + M_NOTLOAD + ' và dừng.\nDuring:\n– Mở cửa sổ, bản In bảng theo dõi, tích hết cột.\n'
        'After:\n– Chờ người dùng chọn.'),
       ('Đổi bản in', 'Change', 'Before:\n– 2 bản in.\nDuring:\n– Đổi danh sách cột, tích hết.\nAfter:\n– Ô Chọn tất cả cập nhật.'),
       ('Bấm In (cửa sổ In báo cáo)', 'Click',
        'Before:\n– Bỏ hết cột → ' + M_NOCOL + ', không đóng.\n– Máy chủ áp phạm vi quyền của người in.\n'
        'During:\n– Lấy số liệu theo bộ lọc của báo cáo đang hiển thị (đủ mọi cấp / đủ mọi dự án), chỉ giữ cột đã chọn đúng thứ tự.\n'
        + ERR + '\nAfter:\n– Mở cửa sổ Xem trước (khổ ngang); không ghi lịch sử.'),
       ('Bấm In (cửa sổ Xem trước)', 'Click',
        'Before:\n– Bản xem trước đã tải xong.\nDuring:\n– In đúng nội dung xem trước.\nAfter:\n– Hộp thoại in của trình duyệt mở.'),
       ('Bấm Hủy, (x) hoặc click ra ngoài', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không in.\nAfter:\n– Đóng cửa sổ; báo cáo giữ nguyên.')])

# ------------------------------------------------------------ 2.6
fr(6, 'Xuất Excel báo cáo', usecase=('FR-06', 'Xuất Excel báo cáo', 'io', A),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(ten='Xuất bảng theo dõi kết quả thực hiện dự án TKT ra Excel',
              mota='Tải file Excel của bảng theo dõi theo bộ lọc của báo cáo đang hiển thị, ĐỦ MỌI CẤP (không phụ thuộc cấp đang bung hay '
                   'trang đang xem), đủ 10 cột, kèm dòng TỔNG. Không có bước chọn cột.',
              tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong ít nhất 1 lần.',
              chinh='1. Người dùng bấm Xuất Excel ở đầu khối bộ lọc.\n'
                    '2. Hệ thống kiểm báo cáo đã tải; gửi yêu cầu tải file kèm bộ lọc của báo cáo đang hiển thị.\n'
                    '3. Máy chủ áp phạm vi quyền, dựng cây đủ mọi cấp, tạo file.\n'
                    '4. Trình duyệt tải file “' + FILE1 + '”.',
              phu='• Báo cáo chưa tải xong → ' + M_NOTLOAD + ', không xuất.\n'
                  '• Báo cáo rỗng → vẫn tải file, bảng có dòng “Không có dữ liệu”.\n'
                  '• Lỗi trên trình duyệt khi tạo liên kết tải → ' + M_XLS_ERR + '.\n'
                  '• Phiên hết hạn → máy chủ từ chối, không tải được file.',
              dacbiet='Cấu trúc file (trang “Worksheet”): dòng 1 “BÁO CÁO KẾT QUẢ THỰC HIỆN DỰ ÁN TKT”; dòng 2 mô tả “Kỳ … · Công ty: … · Tiêu '
                      'chí theo dõi: … · <ô lọc>”; dòng trống; hàng tiêu đề 10 cột; dòng TỔNG (in đậm); các dòng cây với STT dạng chữ (I, '
                      '1, 1.1) và tên thụt lề theo cấp. Ô số là SỐ (cộng được), định dạng #,##0; Tỷ lệ dạng 0.0%; ô không có giá trị (Giá '
                      'trị HĐ, Tỷ lệ khi Đóng = 0) để TRỐNG, không ghi 0. File KHÔNG có logo / letterhead và khối ký (khác bản in).'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('06_excel'), shot_caption='Nội dung file ' + FILE1 + ' tải về (dựng lại từ file thật)',
               note='Nút Xuất Excel nằm ở đầu khối bộ lọc của màn báo cáo theo đường dẫn ở trên; bấm là tải file ngay.'),
   ui=[('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Nền xanh lá nhạt, icon Excel', '- Bấm → tải file ngay']),
       ('Tên file', 'Label', 'Hiển thị', '.xlsx', '–', '–', ['- “' + FILE1 + '”']),
       ('Dòng tiêu đề file', 'Label', 'Hiển thị', '–', '–', '–', ['- “BÁO CÁO KẾT QUẢ THỰC HIỆN DỰ ÁN TKT”, in đậm, căn giữa']),
       ('Dòng mô tả bộ lọc', 'Label', 'Hiển thị', '–', '–', '–',
        ['- Vd “Kỳ 01/01/2026 – 31/12/2026 · Công ty: CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT · Tiêu chí theo dõi: Phòng ban”']),
       ('Hàng tiêu đề cột', 'Table/Grid', 'Read-only', '10 cột', '–', '–',
        ['- STT, Nội dung theo dõi, Tổng dự án, Đang triển khai, Đóng trong kỳ, Thành công, Thất bại, Tỷ lệ thành công, Giá trị HĐ '
         '(VND), Giá trị đầu tư dự kiến (VND)']),
       ('Dòng TỔNG', 'Table/Grid', 'Read-only', '–', '–', '–', ['- Ô STT trống, Nội dung “TỔNG”, số in đậm']),
       ('Dòng cây', 'Table/Grid', 'Read-only', 'Đủ mọi cấp', '–', '–',
        ['- STT chữ I / 1 / 1.1 (không bị Excel đổi thành số)', '- Tên thụt 4 khoảng trắng mỗi cấp']),
       ('Ô số lượng', 'Table/Grid', 'Read-only', '#,##0', '–', '–', ['- Ô số, có dấu phân cách hàng nghìn']),
       ('Ô Tỷ lệ thành công', 'Table/Grid', 'Read-only', '0.0%', '–', '–', ['- Ô số dạng phần trăm', '- Đóng = 0 → ô trống']),
       ('Ô tiền', 'Table/Grid', 'Read-only', '#,##0', '–', '–', ['- Giá trị HĐ: trống (chưa có nguồn)', '- Giá trị đầu tư dự kiến: '
                                                                   'số; tổng 0 → trống']),
       ('Dòng rỗng', 'Label', 'Hiển thị', '–', '–', '–', ['- “Không có dữ liệu” khi không có dòng cây']),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTLOAD, '- ' + M_XLS_ERR])],
   ev=[('Bấm Xuất Excel', 'Click',
        'Before:\n– Báo cáo chưa tải xong → ' + M_NOTLOAD + ' và dừng.\n– Máy chủ áp phạm vi quyền của người xuất.\n'
        'During:\n– Lấy tập dự án theo bộ lọc của báo cáo đang hiển thị, dựng cây đủ mọi cấp, dòng TỔNG cùng cách tính màn hình.\n'
        + ERR + '\nAfter:\n– Trình duyệt tải “' + FILE1 + '”; màn không đổi; không ghi lịch sử.'),
       ('Báo cáo rỗng', 'System', 'Before:\n– Tập dữ liệu rỗng.\nAfter:\n– File vẫn tải, có dòng “Không có dữ liệu”.'),
       ('Cấp đang bung / trang đang xem', 'System',
        'Before:\n– Excel không gửi cấp đang chọn, không gửi trang.\nDuring:\n– Làm phẳng TOÀN BỘ cây (mọi nhóm cấp gốc, mọi cấp).\n'
        'After:\n– Số dòng file = 1 dòng TỔNG + mọi nút cây (dev 01/12/2026: 1 + 14).'),
       ('Mở file trong Excel', 'System',
        'Before:\n– File đã tải.\nAfter:\n– Ô số cộng được (SUM), tỷ lệ là phần trăm; STT giữ dạng chữ.'),
       ('Đổi bộ lọc khi chưa tải xong', 'System',
        'Before:\n– Excel dùng bộ lọc của báo cáo ĐANG hiển thị.\nAfter:\n– File khớp số trên màn, không theo ô đang chọn dở.')])

# ------------------------------------------------------------ 2.7
fr(7, 'In danh sách dự án', usecase=('FR-07', 'In danh sách dự án', 'io', A),
   rule=('- Quy tắc In và Báo cáo.', 'list'),
   intro=dict(ten='In danh sách dự án đang xem trong popup',
              mota='Từ popup danh sách dự án (mục 2.4), in đúng tập dự án đang liệt kê — theo chỉ tiêu + dòng đã bấm, ô lọc / ô tìm của '
                   'popup và THỨ TỰ ĐANG SẮP — mọi trang; chọn cột in trong các cột đang hiện ở popup; xem trước rồi in.',
              tacnhan=TN, dieukien=DK + '\n4. Popup danh sách dự án đang mở.',
              chinh='1. Người dùng bấm In danh sách ở chân popup.\n'
                    '2. Hệ thống mở cửa sổ “In danh sách”: tích sẵn mọi cột đang hiện ở popup (đúng thứ tự).\n'
                    '3. Người dùng bỏ tích cột không cần, bấm In.\n'
                    '4. Hệ thống lấy MỌI dự án của tập popup (không phân trang), giữ thứ tự đang sắp, dựng bản in.\n'
                    '5. Hệ thống mở “Xem trước danh sách dự án TKT” (khổ ngang): letterhead, tiêu đề theo chỉ tiêu, dòng đối tượng, dòng mô '
                    'tả bộ lọc, “N dự án · Tổng giá trị đầu tư dự kiến: X VND”, bảng, “Ngày in”; người dùng bấm In.',
              phu='• Bỏ tích hết cột → ' + M_NOCOL + ', không đóng.\n'
                  '• Cột lạ / không thuộc popup bị bỏ; không cột hợp lệ → in đủ cột của popup.\n'
                  '• Không có nội dung → ' + M_NOPRINT + '; lỗi → ' + M_PRINTERR + '.\n'
                  '• Bấm Hủy / (x) → đóng cửa sổ, popup danh sách vẫn mở.',
              dacbiet='Tiêu đề bản in theo chỉ tiêu: DANH SÁCH DỰ ÁN TKT / … ĐANG TRIỂN KHAI / … ĐÓNG TRONG KỲ / … THÀNH CÔNG / … THẤT '
                      'BẠI / … LẬP TRƯỚC KỲ / … LẬP TRONG KỲ. Dòng đối tượng dựng từ đường cấp, vd “Phòng ban: PHÒNG QUẢN TRỊ THÔNG TIN ›'
                      ' Bộ phận: …” (ẩn khi mở từ dòng TỔNG / dải). Letterhead theo công ty ở ô Công ty.'),
   layout=dict(menu=MENU + ' => Số liệu => In danh sách', shot=shot('07_print_list'), shot_caption='Cửa sổ In danh sách (chọn cột in)',
               note='Mở từ chân popup danh sách dự án trên màn báo cáo theo đường dẫn ở trên.',
               extra=[(shot('07b_preview_list'), 'Xem trước bản in danh sách 23 dự án (Tổng dự án — dòng TỔNG)')]),
   ui=[('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Chân popup, icon máy in']),
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- “In danh sách”', '- Nút (x) “Đóng”']),
       ('Tiêu đề Chọn cột in', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- Icon ⓘ: “Cột STT luôn được in.”']),
       ('Ô Chọn tất cả', 'Checkbox', 'Enable', '–', 'Không', 'Tích', ['- Bán chọn khi tích 1 phần']),
       ('Danh sách cột', 'Checkbox', 'Enable', 'Cột đang hiện ở popup', 'Ít nhất 1', 'Tích hết', ['- ' + POPCOLS + ' (trừ STT)']),
       ('Chữ lỗi chọn cột', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_NOCOL),
       ('Nút In', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở xem trước.'),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng cửa sổ.'),
       ('Tiêu đề bản in', 'Label', 'Hiển thị', '–', '–', '–', ['- “DANH SÁCH DỰ ÁN TKT …” theo chỉ tiêu']),
       ('Dòng đối tượng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- “<Cấp>: <tên> › …” khi mở từ dòng cây']),
       ('Bảng bản in', 'Table/Grid', 'Read-only', 'Mọi dự án', '–', '–', ['- STT + cột đã chọn, đúng thứ tự đang sắp']),
       ('Nút In / (x) cửa sổ Xem trước', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- In → hộp thoại in', '- (x) → đóng xem trước']),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOPRINT, '- ' + M_PRINTERR])],
   ev=[('Bấm In danh sách', 'Click',
        'Before:\n– Popup đang mở.\nDuring:\n– Lấy tham số popup (chỉ tiêu, dòng, lọc, ô tìm, cột đang sắp) + cột đang hiện.\n'
        'After:\n– Mở cửa sổ chọn cột, tích hết.'),
       ('Bấm In (cửa sổ In danh sách)', 'Click',
        'Before:\n– ≥ 1 cột; máy chủ áp phạm vi quyền.\nDuring:\n– Lấy mọi dự án của tập popup, giữ thứ tự sắp, chỉ cột hợp lệ.\n'
        + ERR + '\nAfter:\n– Mở Xem trước; không ghi lịch sử.'),
       ('Tích / bỏ tích cột, Chọn tất cả', 'Change',
        'Before:\n– Chỉ các cột đang hiện ở popup (đã bỏ cột cấp cố định).\nDuring:\n– Cập nhật ô Chọn tất cả (bán chọn khi tích 1 '
        'phần); có cột được tích thì ẩn chữ lỗi.\nAfter:\n– Chưa in cho tới khi bấm In; thứ tự cột in = thứ tự cột popup.'),
       ('Bấm In (Xem trước)', 'Click', 'Before:\n– Đã tải xong.\nAfter:\n– Hộp thoại in của trình duyệt mở.'),
       ('Bấm Hủy, (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng cửa sổ; popup danh sách giữ nguyên.')])

# ------------------------------------------------------------ 2.8
fr(8, 'Xuất Excel danh sách dự án', usecase=('FR-08', 'Xuất Excel danh sách dự án', 'io', A),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(ten='Xuất danh sách dự án đang xem trong popup ra Excel',
              mota='Từ popup danh sách dự án, tải file Excel đúng tập dự án đang liệt kê (chỉ tiêu + dòng đã bấm, ô lọc / ô tìm của popup, '
                   'thứ tự đang sắp), mọi trang, ĐỦ bộ cột của popup (không bước chọn cột).',
              tacnhan=TN, dieukien=DK + '\n4. Popup danh sách dự án đang mở.',
              chinh='1. Người dùng bấm Xuất Excel danh sách ở chân popup.\n'
                    '2. Hệ thống gửi yêu cầu tải file kèm tham số popup.\n'
                    '3. Máy chủ áp phạm vi quyền, lấy mọi dự án của tập popup theo thứ tự đang sắp, tạo file.\n'
                    '4. Trình duyệt tải “' + FILE2 + '”; popup vẫn mở.',
              phu='• Tập rỗng → vẫn tải file, có dòng “Không có dữ liệu”.\n'
                  '• Lỗi trên trình duyệt → ' + M_XLS_ERR + '.\n'
                  '• Phiên hết hạn → không tải được.',
              dacbiet='Cấu trúc file: “DANH SÁCH DỰ ÁN TKT”; dòng mô tả bộ lọc; dòng trống; tiêu đề STT + bộ cột của popup (đã bỏ cột cấp cố '
                      'định); mỗi dự án 1 dòng. Ô Giá trị đầu tư dự kiến là số #,##0, trống khi không có. Lý do thất bại chỉ ở dòng Thất '
                      'bại. Không có letterhead, khối ký.'),
   layout=dict(menu=MENU + ' => Số liệu => Xuất Excel danh sách', shot=shot('08_excel_list'),
               shot_caption='Nội dung file ' + FILE2 + ' tải về (Tổng dự án — dòng TỔNG, 23 dự án; dựng lại từ file thật)',
               note='Nút Xuất Excel danh sách ở chân popup danh sách dự án; bấm là tải file ngay.'),
   ui=[('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Chân popup, nền xanh lá nhạt', '- Bấm → tải file']),
       ('Tên file', 'Label', 'Hiển thị', '.xlsx', '–', '–', ['- “' + FILE2 + '”']),
       ('Dòng tiêu đề file', 'Label', 'Hiển thị', '–', '–', '–', ['- “DANH SÁCH DỰ ÁN TKT”']),
       ('Dòng mô tả bộ lọc', 'Label', 'Hiển thị', '–', '–', '–', ['- Kỳ · Công ty · Tiêu chí · ô lọc · “Tìm: …” nếu có ô tìm']),
       ('Hàng tiêu đề cột', 'Table/Grid', 'Read-only', 'Bộ cột popup', '–', '–', ['- ' + POPCOLS]),
       ('Cột STT', 'Table/Grid', 'Read-only', '1, 2…', '–', '–', ['- Đánh số theo thứ tự đang sắp']),
       ('Cột Ngày lập dự án', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', '–', '–', ['- Dạng chữ ngày']),
       ('Cột Tiến trình / Kết quả', 'Table/Grid', 'Read-only', '–', '–', '–', ['- Chữ, không màu', '- Tiến trình tại cuối kỳ']),
       ('Cột Lý do thất bại', 'Table/Grid', 'Read-only', '–', '–', '–', ['- Chỉ dòng Thất bại, còn lại trống']),
       ('Cột Giá trị đầu tư dự kiến (VND)', 'Table/Grid', 'Read-only', '#,##0', '–', '–', ['- Ô số; trống khi không có']),
       ('Dòng rỗng', 'Label', 'Hiển thị', '–', '–', '–', ['- “Không có dữ liệu”']),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_XLS_ERR])],
   ev=[('Bấm Xuất Excel danh sách', 'Click',
        'Before:\n– Popup đang mở; máy chủ áp phạm vi quyền.\nDuring:\n– Lấy mọi dự án của tập popup theo thứ tự đang sắp, đủ bộ cột.\n'
        + ERR + '\nAfter:\n– Tải “' + FILE2 + '”; popup giữ nguyên; không ghi lịch sử.'),
       ('Tập rỗng', 'System', 'Before:\n– Popup 0 dự án.\nAfter:\n– File có dòng “Không có dữ liệu”.'),
       ('Bộ cột theo dòng đã bấm', 'System',
        'Before:\n– Bộ cột do máy chủ quyết theo tiêu chí + đường cấp (bỏ cột cấp cố định, bỏ Bộ phận khi không dòng nào có).\n'
        'During:\n– Excel KHÔNG theo lựa chọn cột của In danh sách — luôn đủ bộ cột popup.\nAfter:\n– File, popup và bản in dùng '
        'cùng nhãn cột.'),
       ('Mở file trong Excel', 'System', 'Before:\n– File đã tải.\nAfter:\n– Cột Giá trị là ô số cộng được.'),
       ('Lọc / sắp trong popup rồi xuất', 'System',
        'Before:\n– Lấy đúng lọc, ô tìm, cột sắp của popup.\nAfter:\n– File khớp danh sách đang xem (mọi trang).')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Báo cáo kết quả thực hiện dự án TKT; không lặp lại các quy tắc đã có trong '
           'SRS quy tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Kỳ và Công ty bắt buộc', [
        '– Kỳ theo dõi: Tháng này (mặc định), Tháng trước, Quý này, Quý trước, Năm nay, Năm trước, Tuỳ chọn; không có Tất cả, không kỳ '
        'tương lai. Tuỳ chọn phải đủ 2 ngày, Đến ≥ Từ.',
        '– Công ty bắt buộc, mặc định công ty của người dùng; không có Tất cả; Xóa lọc đưa về công ty của người dùng.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc', 'In', 'Xuất Excel']),
    ('BR-02', 'Dự án vào kỳ', [
        '– Lập trong kỳ; HOẶC lập trước kỳ mà tại đầu kỳ đã có tiến trình và tiến trình đó không phải 9, 10, 11, 12.'],
     ['Xem báo cáo', 'Popup', 'In', 'Xuất Excel']),
    ('BR-03', 'Loại khỏi báo cáo', [
        '– Dự án cha (số của dự án cha là tổng các dự án con).', '– Dự án mà tại cuối kỳ còn ở “1. Đang tạo”.'],
     ['Xem báo cáo', 'Popup']),
    ('BR-04', 'Chấm kết quả tại cuối kỳ', [
        '– Tiến trình tại một thời điểm lấy từ nhật ký chuyển tiến trình, không dùng tiến trình hiện tại.',
        '– 9, 10, 12 Thành công; 11 Thất bại; 2 → 8 Đang triển khai. Không tra hợp đồng ERP.'],
     ['Xem báo cáo', 'Lọc Tiến trình / Kết quả', 'Popup']),
    ('BR-05', 'Đẳng thức bất biến', [
        '– Tổng = Đang triển khai + Đóng trong kỳ; Đóng = Thành công + Thất bại; Lập trước kỳ + Lập trong kỳ = Tổng.',
        '– Dòng cha = tổng dòng con ở mọi cột đếm và cột tiền; dòng TỔNG = dải tổng hợp.'],
     ['Xem báo cáo', 'In', 'Xuất Excel']),
    ('BR-06', 'Tỷ lệ và cột tiền', [
        '– Tỷ lệ thành công = Thành công ÷ Đóng trong kỳ (1 số lẻ); Đóng = 0 → “—”.',
        '– Giá trị đầu tư dự kiến = tổng Ngân sách dự kiến của MỌI dự án (chốt 05/10/2026); 0 → “—”.',
        '– Giá trị HĐ chờ nguồn hợp đồng HRM: luôn “—”, Excel để trống.'],
     ['Xem báo cáo', 'Popup', 'In', 'Xuất Excel']),
    ('BR-07', 'Cây theo tiêu chí', [
        '– Phòng ban ▸ Bộ phận ▸ Nhân viên ▸ Thị trường; Thị trường ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên; Lĩnh vực ▸ Nhóm ngành ▸ Phòng ban.',
        '– Thị trường = tỉnh / TP của khách hàng; Lĩnh vực = lĩnh vực của Nhóm ngành trên dự án.',
        '– Bỏ cấp Bộ phận ở phòng không chia bộ phận; “Không thuộc bộ phận”, “Chưa xác định” xếp cuối.',
        '– Chọn cấp hiểu theo tên cấp; In / Excel luôn đủ mọi cấp.'],
     ['Xem báo cáo', 'In', 'Xuất Excel']),
    ('BR-08', 'Phạm vi dữ liệu theo quyền', [
        '– “' + PERM + '”: Tổng công ty (đổi được Công ty), Công ty (công ty mình), Phòng ban (phòng ban / bộ phận quản lý + mình chủ trì).',
        '– Không có quyền: dự án mình chủ trì hoặc mình tạo. Áp ở máy chủ cho mọi đầu ra.'],
     ['Mọi chức năng']),
    ('BR-09', 'Ô lọc theo tiêu chí', [
        '– Thứ tự ô lọc theo cấp của tiêu chí; ô bị ẩn phải xóa giá trị (không lọc ngầm).',
        '– Đổi Công ty xóa Phòng ban, Bộ phận, Nhân viên, Khách hàng; đổi Phòng ban xóa Bộ phận; đổi Lĩnh vực xóa Nhóm ngành.',
        '– Ô Tiến trình chỉ 2 → 12.'],
     ['Tìm kiếm và lọc', 'Popup']),
    ('BR-10', 'Popup danh sách dự án', [
        '– Số dòng popup = con số đã bấm; bỏ ô lọc + cột của cấp đã cố định; bỏ cột Bộ phận khi không dự án nào có bộ phận.',
        '– Nhóm ngành cố định / được chọn → ẩn Lĩnh vực; Khách hàng được chọn → ẩn Thị trường.',
        '– Mặc định sắp Ngày lập dự án giảm dần, khối tổng hợp thu gọn; mở lại đặt lại toàn bộ.'],
     ['Popup', 'In danh sách', 'Xuất Excel danh sách']),
    ('BR-11', 'In / Excel bám báo cáo đang hiển thị', [
        '– Dùng bộ lọc của báo cáo ĐANG hiển thị (không ô đang chọn dở); popup dùng lọc + thứ tự của popup; đủ mọi trang.',
        '– Letterhead bản in theo công ty ở ô Công ty; Excel không có letterhead.'],
     ['In báo cáo', 'Xuất Excel', 'In danh sách', 'Xuất Excel danh sách']),
    ('BR-12', 'Chỉ đọc', [
        '– Màn không ghi dữ liệu dự án; xem / lọc / in / xuất không ghi lịch sử. Chỉ Cài đặt bộ lọc lưu cấu hình người dùng.'],
     ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây đọc hoặc ghi ngược dữ liệu của Báo cáo kết quả thực hiện dự án TKT (dự án TKT, nhật ký chuyển tiến trình, '
    'nguyên nhân thất bại, nhóm ngành / lĩnh vực, tỉnh của khách hàng, phạm vi quyền). Báo cáo chỉ đọc, không ghi lại màn nào.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'CSKH trước bán', 'Dự án TKT (nguồn của báo cáo: lập dự án, chuyển tiến trình — ghi nhật ký tiến trình, đóng dự án kèm nguyên '
                            'nhân thất bại, Ngân sách dự kiến, phòng ban / nhân viên chủ trì, khách hàng, nhóm ngành; tên dự án trong '
                            'popup mở màn chi tiết dự án ở tab mới)', 'CSKH trước bán -> Dự án TKT'),
    ('2', 'CSKH trước bán', 'Nguyên nhân thất bại dự án (danh mục của cột Lý do thất bại)', 'CSKH trước bán -> Danh mục'),
    ('3', 'CSKH trước bán', 'Nhóm ngành (cấp Nhóm ngành của tiêu chí Lĩnh vực; mỗi nhóm ngành thuộc 1 lĩnh vực)',
     'CSKH trước bán -> Danh mục'),
    ('4', 'Danh mục dùng chung', 'Lĩnh vực Công ty kinh doanh (cấp Lĩnh vực và ô lọc Lĩnh vực)',
     'Danh mục dùng chung -> Catalog kinh doanh'),
    ('5', 'Danh mục dùng chung', 'Khách hàng (Tỉnh / TP của khách hàng = Thị trường; ô lọc Khách hàng)', 'Danh mục dùng chung -> Đối tác'),
    ('6', 'CSKH trước bán', 'Báo cáo vòng đời dự án TKT (đọc cùng tập dự án TKT; dùng để đối chiếu)',
     'CSKH trước bán -> Báo cáo -> Báo cáo dự án tiền khả thi'),
    ('7', 'Dùng chung', 'TPE SMART AGENT (công cụ “kết quả dự án TKT” trả cùng số liệu, cùng quyền; nút “Mở báo cáo kết quả thực hiện dự '
                        'án TKT” mở màn này)', 'Mọi phân hệ -> icon TPE SMART AGENT trên thanh đầu trang'),
    ('8', 'Quản trị hệ thống', 'Vai trò (gán quyền “' + PERM + '” kèm mức phạm vi — quyết định phạm vi dữ liệu)',
     'Quản trị hệ thống -> Người dùng & phân quyền'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
