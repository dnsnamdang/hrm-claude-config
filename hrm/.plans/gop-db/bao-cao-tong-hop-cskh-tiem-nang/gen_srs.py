# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo tổng hợp chăm sóc khách hàng tiềm năng" (phân hệ CSKH trước bán › Báo cáo › Báo cáo thị trường) — xuất LẠI theo
chuẩn hiện hành 01/12/2026: form chuẩn + quy định màn BÁO CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup, Các biến
thể) + chuẩn 04/11 (Mục lục trang riêng căn giữa, Phần 5 bảng 4 cột) + 7 quy tắc viết bảng giao diện (BA 05/10).

Chạy: python gen_srs.py  → SRS - Báo cáo tổng hợp chăm sóc khách hàng tiềm năng.docx
Bản cũ (form 05/10/2026, trước khi có Bộ phận / Ngân sách dự kiến / Khu vực kinh doanh / popup phân trang server / mã quyền): gen_srs_cu.py.
Khuôn chép: ../tong-hop-xuat-nhap-ton/gen_srs.py (09/11) + ../hoat-dong-kho/gen_srs.py.
Nguồn đọc 01/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/assign/report/potential-customer-tracking/{index.vue, api.js, format.js, components/{TrackingSummary, TrackingTable,
      ItemListModal, DrillNum, InfoTip}.vue}, components/report/{V2BaseReportPrintModal, ReportMeetingDetailDrawer}.vue,
      pages/assign/report/potential-customer-care/components/CustomerMeetingHistoryModal.vue, utils/business-area-options.js,
      utils/mixins/reportPrintPreviewMixin.js, components/subsystem-menu/presale.js, components/subsystems.js.
  BE  Modules/Assign/{Services/Report/PotentialCustomerTracking{Service,PrintService}.php,
      Http/Controllers/Api/V1/PotentialCustomerTrackingReportController.php, Export/PotentialCustomerTracking{,List}Export.php,
      Routes/api.php (6 route GET, không checkPermission), Entities/Meeting/Meeting.php::canViewByPotentialCustomerTracking,
      Support/CustomerBusinessArea.php}, resources/views/{exports,prints}/assign/potential_customer_tracking_*.blade.php,
      app/Support/Permissions/Catalog/presale.php (mã presale.bao_cao_tong_hop_cskh_tiem_nang.view, phạm vi 2/3/4).
  Tài liệu: design.md, plan.md, spec docs/superpowers/specs/gop-db/2026-10-04-bao-cao-tong-hop-cskh-tiem-nang-design.md.
Ảnh: ./bcthcskhtn_shots — dev-hrm 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt; 39 GET của màn).
Đối soát dev 01/12/2026 11:20 (_capture/capture.js bước doisoat, chỉ GET): TỔNG 445 NC · 22 DA = popup NC 445 / 445 dòng = popup DA 22;
  tổng 10 phòng: 445 NC / 22 DA, Giá trị NC 100,230,329,572,880 = khối tổng hợp = popup; tổng 5 ô tiến trình (8+1+2+1+10) = 22 = ô Dự án.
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

TEN = 'Báo cáo tổng hợp chăm sóc khách hàng tiềm năng'
NGAN = 'Báo cáo tổng hợp CSKH tiềm năng'
SHOTS = os.path.join(HERE, 'bcthcskhtn_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => Báo cáo tổng hợp CSKH tiềm năng'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo tổng hợp CSKH tiềm năng.'
PERM = 'Xem báo cáo tổng hợp CSKH tiềm năng'
V1 = PERM + ' – phạm vi Tổng công ty'
V2 = PERM + ' – phạm vi Công ty'
V3 = PERM + ' – phạm vi Phòng ban'
M_EMPTY = '“Không có nhu cầu / dự án nào khớp bộ lọc.”'
M_NOTLOADED = '“Báo cáo chưa tải xong, vui lòng thử lại.”'
M_LOADERR = '“Không tải được báo cáo. Vui lòng thử lại.”'
M_XLS = '“Lỗi khi xuất Excel”'
M_NOCOL = '“Vui lòng chọn ít nhất 1 cột để in”'
M_NOPRINT = '“Không có dữ liệu để in”'
M_LIMIT = ('“Danh sách có N dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng '
           'thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.”')
FILE1 = 'bao-cao-tong-hop-cskh-tiem-nang.xlsx'
FILE2 = 'danh-sach-cskh-tiem-nang-dang-theo-doi.xlsx'

A_QL = 'Trưởng phòng / Quản lý kinh doanh'
A_SALES = 'Nhân viên kinh doanh (Sales)'
TN = ('%s; %s; Người dùng đã đăng nhập (mọi người dùng đều mở được màn; quyền “%s” chỉ quyết định phạm vi dữ liệu — Phần 2).'
      % (A_QL, A_SALES, PERM))
DK = ('1. Người dùng đăng nhập thành công và đang làm việc ở một công ty.\n'
      '2. Không yêu cầu quyền để mở màn; có quyền “%s” thì thấy rộng hơn việc của chính mình.' % PERM)

# ---- Nội dung icon ⓘ: chép NGUYÊN VĂN từ code FE (index.vue, TrackingSummary.vue, TrackingTable.vue)
TIP_PURPOSE = ('MỤC ĐÍCH BÁO CÁO • Xem tại thời điểm mở báo cáo mỗi Sales đang theo dõi những nhu cầu và dự án TKT nào • Nhu cầu: '
               'còn Đang theo dõi · Dự án TKT: chưa Đóng / chưa hoàn thành • Xem theo Phòng ▸ Sales ▸ Khách hàng; mỗi dòng lá là 1 '
               'nhu cầu hoặc 1 dự án')
TIP_GOAL = ('MỤC ĐÍCH BÁO CÁO • Số liệu chụp TẠI THỜI ĐIỂM MỞ báo cáo — không theo kỳ • Nhu cầu: nhu cầu làm dự án còn Đang theo dõi '
            '(thu từ meeting tìm hiểu & giới thiệu sản phẩm) • Dự án TKT: tiến trình từ Thu thập thông tin tới Thực hiện hợp đồng • '
            'Bấm vào bất kỳ con số nào để mở danh sách chi tiết')
TIP_CHUNG = ('SỐ LIỆU CHUNG • Số khách hàng / số Sales: đếm KHÁC NHAU trên các nhu cầu và dự án đang theo dõi • Số liệu tại thời điểm '
             'xem, không theo kỳ')
TIP_BLK_NC = ('NHU CẦU ĐANG THEO DÕI • Nhu cầu làm dự án còn trạng thái Đang theo dõi, meeting thu thập đã Hoàn thành • Sales phụ '
              'trách = người nhận bàn giao, chưa bàn giao thì là người chủ trì meeting • Sắp hết hạn: còn trong số ngày "Cảnh báo '
              'trước khi đóng nhu cầu" của công ty')
TIP_BLK_DA = ('DỰ ÁN TKT ĐANG TRIỂN KHAI • Tiến trình từ Thu thập thông tin dự án tới Thực hiện hợp đồng • Không tính dự án Đang '
              'tạo, Nghiệm thu & thanh lý, Đóng, Kết thúc • Tiến trình chưa có dự án nào thì không hiện')
HINT = 'Bấm vào số để mở danh sách'
TIP_IT_NC = ('NHU CẦU ĐANG THEO DÕI • Nhu cầu trạng thái Đang theo dõi, meeting thu thập đã Hoàn thành • Dòng VND: tổng Giá trị '
             'nhu cầu • ' + HINT)
TIP_IT_SOON = ('SẮP HẾT HẠN THEO DÕI • Còn trong số ngày "Cảnh báo trước khi đóng nhu cầu" của công ty • Dòng VND: tổng Giá trị nhu '
               'cầu của các nhu cầu này • ' + HINT)
TIP_IT_DA = 'DỰ ÁN ĐANG TRIỂN KHAI • Tiến trình 2 → 9 • Dòng VND: tổng Ngân sách dự kiến • ' + HINT
TIP_IT_ST = ('<TÊN TIẾN TRÌNH, IN HOA> • Dự án đang ở đúng tiến trình này • Dòng VND: tổng Ngân sách dự kiến • ' + HINT)
TIP_TONG = ('PHÒNG / BỘ PHẬN / SALES / KHÁCH HÀNG • Phòng / bộ phận / công ty lấy theo nơi Sales ĐANG làm việc tại thời điểm xem • '
            'Cấp Bộ phận chỉ có ở phòng có chia bộ phận; Sales chưa gán bộ phận vào nhóm “Không thuộc bộ phận” cuối phòng • Mỗi dòng '
            'lá là 1 nhu cầu hoặc 1 dự án TKT; nhu cầu xếp trước • Việc chưa có Sales gom vào nhóm “Chưa xác định” ở cuối • Dòng TỔNG '
            'tính trên toàn bộ dữ liệu đã lọc, không theo trang')
TIP_LOAI = 'LOẠI • Dòng cha: số nhu cầu (NC) · số dự án TKT (DA) — bấm số để xem danh sách • Dòng lá: Nhu cầu hoặc Dự án TKT'
TIP_VNC = 'GIÁ TRỊ NHU CẦU • Giá trị dự kiến khách hàng đầu tư, ghi ở biên bản meeting'
TIP_VDA = ('NGÂN SÁCH DỰ KIẾN • Ngân sách dự kiến ghi trên dự án tiền khả thi • Dự án cha (có dự án con) không đưa vào báo cáo — chỉ '
           'tính các dự án con')
TIP_MOC = 'MỐC THỜI GIAN • Nhu cầu: ngày dự kiến triển khai • Dự án TKT: ngày khách hàng cần giải pháp'
TIP_HAN = ('HẠN THEO DÕI • Hạn tự đóng nhu cầu = ngày hoàn thành meeting + thời gian hiệu lực của lĩnh vực • Màu cam: đã vào số ngày '
           'cảnh báo trước khi đóng • Không có hạn: lĩnh vực chưa đặt thời gian hiệu lực, nhu cầu không tự đóng')
TIP_CARE = ('LẦN CHĂM SÓC GẦN NHẤT • Meeting Hoàn thành gần nhất với khách hàng (bất kỳ ai chủ trì) và số ngày tới hôm nay • Bấm '
            'ngày để xem lịch sử meeting')
TIP_NGUON = 'NGUỒN • Meeting thu thập nhu cầu • Với dự án TKT: meeting của nhu cầu gốc (nếu dự án lập từ nhu cầu)'
H_ORG = 'Phòng ban / công ty lấy theo nơi SALES phụ trách ĐANG làm việc tại thời điểm xem — không theo phòng ghi trên dự án.'
H_SALES = ('Sales phụ trách nhu cầu = người nhận bàn giao, chưa bàn giao thì là người chủ trì meeting. Dự án: Sales chủ trì của dự '
           'án.')
H_DUE = 'Chỉ áp cho nhu cầu. Sắp hết hạn = đã vào số ngày cảnh báo trước khi đóng nhu cầu.'

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/potential-customer-tracking', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_baocao', 'Báo cáo thị trường': 'menu_nhom',
    'Báo cáo tổng hợp CSKH tiềm năng': 'menu_muc', 'Cài đặt bộ lọc': 'btn_caidatboloc', 'In danh sách': 'btn_inds',
    'Xuất Excel': 'btn_xuatexcel', 'Ẩn tìm kiếm nâng cao': 'btn_timkiemnangcao',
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
d.doc.add_page_break()
d.h2('Mục lục')
d.doc.paragraphs[-1].alignment = 1
d.toc()

# ============================================================== PHẦN 1
d.h1('Phần 1. Giới thiệu')
d.h2('1 Mục đích')
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo tổng hợp chăm sóc khách hàng tiềm năng (tên trên menu: “Báo cáo tổng hợp '
    'CSKH tiềm năng”) thuộc phân hệ CSKH trước bán, nhóm Báo cáo thị trường. Báo cáo hiển thị danh sách nhu cầu làm dự án và dự án '
    'tiền khả thi (TKT) đang theo dõi của Sales, nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo cho biết, TẠI THỜI ĐIỂM XEM (không theo kỳ), mỗi Sales đang theo dõi những nhu cầu làm dự án và dự '
    'án TKT nào, với khách hàng nào (kèm Khu vực kinh doanh · Tỉnh/TP), giá trị / ngân sách bao nhiêu, lần chăm sóc gần nhất khi nào, '
    'nhu cầu nào sắp hết hạn theo dõi.',
    'Ghi rõ cách tính từng con số (dòng tóm tắt, 2 khối tổng hợp kèm số tiền, dòng TỔNG, từng cột của bảng chi tiết báo cáo) để người '
    'nghiệm thu đối soát được: khối tổng hợp = dòng TỔNG = số dòng của popup danh sách chi tiết.',
    'Đặc tả mọi popup mở ra khi bấm số liệu (mục 2.1.7), mục đích thiết kế và các biến thể của từng loại popup (mục 2.5 – 2.7).',
])
d.p('Phạm vi chức năng (9 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (dòng tóm tắt, khối Nhu cầu đang theo dõi, khối Dự án TKT đang triển khai, bảng chi tiết báo cáo Phòng ▸ [Bộ phận] ▸ '
    'Sales ▸ Khách hàng ▸ nhu cầu / dự án, phân trang theo phòng); Tìm kiếm và lọc (11 ô); Cài đặt bộ lọc; Chọn cấp xem và bung / thu '
    'gọn dòng; Xem danh sách chi tiết (popup); Xem chi tiết meeting (panel); Xem lịch sử meeting với khách hàng (popup); In danh sách '
    '(chọn bản in + chọn cột, xem trước); Xuất Excel.',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt, Import Excel, Lịch sử thay đổi, '
    'không có Tùy chỉnh cột (bảng cố định 10 cột; chọn cột chỉ có ở bản in). Số liệu sinh ra từ các màn ở Phần 5.',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Trưởng phòng / quản lý kinh doanh rà tình hình theo dõi khách hàng tiềm năng của phòng: Sales nào đang giữ bao nhiêu nhu cầu, dự '
    'án; nhu cầu nào sắp tự đóng để nhắc chăm sóc hoặc lập dự án kịp; khách nào lâu chưa được gặp.',
    'Sales tự xem danh sách việc mình đang theo dõi (người không có quyền chỉ thấy việc của mình).',
    'Bản in / file Excel để họp giao ban, gửi báo cáo.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Không có kỳ: mỗi lần mở / tải lại là ảnh chụp tại thời điểm đó (BR-01).',
    'Nhu cầu: trạng thái Đang theo dõi, meeting đã Hoàn thành. Dự án TKT: tiến trình 2 → 9 (Thu thập thông tin dự án → Thực hiện hợp '
    'đồng), chỉ dự án con — dự án cha không vào báo cáo (BR-02, BR-03).',
    'Phòng / bộ phận / công ty lấy theo nơi Sales ĐANG làm việc, không theo phòng ghi trên dự án (BR-05).',
    'Phạm vi theo 1 mã quyền có 3 mức (Tổng công ty / Công ty / Phòng ban); không có quyền vẫn xem được việc mình là Sales (BR-06).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Nhu cầu (NC)', 'Nhu cầu làm dự án của khách hàng, ghi ở biên bản meeting “Họp tìm hiểu & giới thiệu sản phẩm”; mỗi dòng là một '
                     'Lĩnh vực ▸ Nhóm ngành kèm giá trị dự kiến và ngày dự kiến triển khai.'),
    ('Nhu cầu đang theo dõi', 'Nhu cầu ở trạng thái Đang theo dõi (chưa lập dự án TKT, chưa đóng) và meeting ghi nhận nó đã Hoàn thành.'),
    ('Dự án TKT (DA)', 'Dự án tiền khả thi. Báo cáo chỉ lấy dự án con (dự án không có dự án con trỏ tới và không đánh dấu là dự án cha).'),
    ('Dự án đang triển khai', 'Dự án TKT ở 1 trong 8 tiến trình: 2. Thu thập thông tin dự án, 3. Chờ tiếp nhận làm giải pháp, 4. Đang '
                              'làm giải pháp, 5. Trao đổi giải pháp với khách hàng, 6. Lập dự toán, 7. Thương thảo giá và giải pháp, 8. '
                              'Thương thảo hợp đồng, 9. Thực hiện hợp đồng.'),
    ('Sales phụ trách', 'Nhu cầu: người đã nhận bàn giao nhu cầu; chưa bàn giao thì là người chủ trì meeting. Dự án TKT: Sales chủ trì '
                        'của dự án.'),
    ('Phòng / Bộ phận / Công ty của Sales', 'Nơi Sales ĐANG làm việc tại thời điểm xem (theo hồ sơ nhân sự).'),
    ('Giá trị nhu cầu', 'Giá trị dự kiến khách hàng đầu tư, ghi ở biên bản meeting (VND).'),
    ('Ngân sách dự kiến', 'Ngân sách dự kiến ghi trên dự án TKT (VND).'),
    ('Hạn theo dõi', 'Ngày nhu cầu tự đóng nếu chưa lập dự án = ngày hoàn thành meeting + N ngày (thời gian hiệu lực nhu cầu của Lĩnh '
                     'vực, lấy tại lúc tạo nhu cầu). N = 0 → không có hạn.'),
    ('M ngày (Cảnh báo trước khi đóng nhu cầu)', 'Tham số theo công ty của meeting (chưa cấu hình = 3). Nhu cầu đã vào M ngày trước '
                                                 'hạn, với N > M > 0, là “Sắp hết hạn theo dõi”.'),
    ('Lần chăm sóc gần nhất', 'Ngày họp của meeting Hoàn thành mới nhất với khách hàng, bất kể ai chủ trì.'),
    ('KVKD', 'Khu vực kinh doanh: nhóm phường/xã của 1 Tỉnh/TP; khách hàng thuộc KVKD theo phường/xã của khách.'),
    ('Tỉnh/TP của khách', 'Tỉnh/TP của KVKD nếu khách thuộc KVKD, không thì Tỉnh/TP ghi trên khách hàng.'),
    ('Nhóm cấp 1', 'Dòng Phòng ban — đơn vị phân trang của bảng.'),
    ('Trạng thái bản ghi', 'Dòng báo cáo không có trạng thái Khóa / Hoạt động; cột Trạng thái là trạng thái của nhu cầu / tiến trình dự án.'),
    ('ⓘ', 'Icon thông tin; rê chuột để xem giải thích.'),
], widths=[2.0, 4.0])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 mã quyền “' + PERM + '” (phân hệ CSKH trước bán, chức năng “Báo cáo tổng hợp CSKH tiềm năng” trên màn Phân quyền), '
    'gán cho vai trò kèm 1 trong 3 mức phạm vi. Màn KHÔNG gắn quyền thao tác: mọi người dùng đã đăng nhập đều mở được màn và dùng được '
    'mọi chức năng; quyền chỉ quyết định PHẠM VI dữ liệu. Mục menu không ẩn theo quyền. Máy chủ áp phạm vi cho mọi lần lấy danh mục '
    'lọc, số liệu, popup, bản in, Excel.')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Xem báo cáo, lọc, cài đặt bộ lọc, chọn cấp xem, popup danh sách chi tiết, panel meeting, '
                                            'lịch sử meeting, In, Xuất Excel: mọi người dùng đều dùng được, các cột hiển thị như nhau.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', V1, 'Mọi nhu cầu / dự án của mọi công ty; ô Công ty chọn được (để trống = tất cả công ty). Chỉ có hiệu lực ở công ty được '
               'phép cấp phạm vi Tổng công ty; công ty khác tự hạ về mức Công ty.'),
    ('V2', V2, 'Việc của các Sales đang làm việc ở công ty hiện tại + việc mình là Sales phụ trách. Ô Công ty khoá ở công ty hiện tại.'),
    ('V3', V3, 'Việc của các Sales thuộc các phòng ban mình được phân công quản lý + việc mình là Sales phụ trách. Ô Công ty khoá.'),
    ('—', '(Không có quyền)', 'Chỉ việc mình là Sales phụ trách. Ô Công ty khoá.'),
], widths=[0.8, 2.3, 2.9])
d.p('Có mức cao hơn thì mức cao thắng (V1 > V2 > V3). Không có ngoại lệ cho tài khoản quản trị: Super admin cũng chỉ xét theo quyền '
    'được gán qua vai trò. Người có V1 / V2 / V3 còn xem được chi tiết meeting có nhu cầu trong phạm vi quyền ngay từ báo cáo (BR-11).')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo', '✅ mọi công ty', '✅ công ty hiện tại', '✅ phòng được quản lý', '✅ việc của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ chọn được Công ty', '✅ Công ty khoá', '✅ Công ty khoá', '✅ Công ty khoá'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅'),
    ('FR-04 Chọn cấp xem và bung / thu gọn dòng', '✅', '✅', '✅', '✅'),
    ('FR-05 Xem danh sách chi tiết', '✅', '✅', '✅', '✅ việc của mình'),
    ('FR-06 Xem chi tiết meeting', '✅', '✅ Sales ở công ty hiện tại', '✅ Sales thuộc phòng được quản lý', '✅ meeting mình tạo / chủ trì / dự'),
    ('FR-07 Xem lịch sử meeting với khách hàng', '✅', '✅', '✅', '✅'),
    ('FR-08 In danh sách', '✅', '✅', '✅', '✅ việc của mình'),
    ('FR-09 Xuất Excel', '✅', '✅', '✅', '✅ việc của mình'),
], widths=[2.2, 0.9, 1.0, 1.0, 0.9])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền: vẫn mở được màn qua menu, chỉ thấy nhu cầu / dự án mình là Sales phụ trách; ô Công ty khoá; danh mục Phòng ban, '
    'Bộ phận, Sales, Khách hàng chỉ gồm giá trị có trong việc của mình.',
    'Người dùng gửi công ty khác khi không có V1: máy chủ bỏ qua, không lộ số liệu công ty khác.',
    'V3 nhưng không được phân công quản lý phòng nào: như không có quyền (chỉ việc của mình).',
    'Bị gỡ quyền khi đang mở màn: lần tải lại kế tiếp áp phạm vi mới.',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Nút In danh sách, Xuất Excel', 'Luôn hiện ở đầu khối bộ lọc', 'Báo cáo chưa tải xong → báo ' + M_NOTLOADED),
    ('Ô Công ty', 'Luôn hiện', 'Chỉ chọn được khi có V1; còn lại khoá ở công ty hiện tại'),
    ('Ô Sắp hết hạn theo dõi, ô từng tiến trình', 'Khi số > 0', 'Ô tổng của mỗi khối luôn hiện'),
    ('Cấp Bộ phận trong bảng', 'Phòng có chia bộ phận', 'Phòng không chia: Sales nằm thẳng dưới phòng'),
    ('Ô lọc trong popup danh sách chi tiết', 'Ô chưa bị con số đã bấm cố định', 'Biến thể ở mục 2.5'),
], widths=[2.0, 2.0, 2.0])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A_QL, [0, 1, 2]), (A_SALES, [0, 1, 2])],
    [('FR-01', 'Xem báo cáo tổng hợp CSKH tiềm năng', 'view'),
     ('FR-08', 'In danh sách', 'io'),
     ('FR-09', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp xem và bung / thu gọn dòng', 'view', 'extend', [0], None),
     ('FR-05', 'Xem danh sách chi tiết (popup)', 'view', 'extend', [0], None),
     ('FR-06', 'Xem chi tiết meeting (panel)', 'view', 'extend', [0], None),
     ('FR-07', 'Xem lịch sử meeting với khách hàng (popup)', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo tổng hợp CSKH tiềm năng')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo tổng hợp CSKH tiềm năng',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập màn Báo cáo tổng hợp CSKH tiềm năng và xem báo cáo',
           mota='Hiển thị TẠI THỜI ĐIỂM XEM các nhu cầu làm dự án đang theo dõi và các dự án TKT đang triển khai trong phạm vi quyền: '
                'dòng tóm tắt, 2 khối tổng hợp (Nhu cầu đang theo dõi; Dự án TKT đang triển khai — mỗi ô kèm số tiền), bảng chi tiết '
                'báo cáo Phòng ▸ [Bộ phận] ▸ Sales ▸ Khách hàng ▸ nhu cầu / dự án kèm dòng TỔNG, phân trang theo phòng. Mọi con số khác '
                '0 bấm được để mở danh sách chi tiết.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng vào menu theo đường dẫn ở mục Layout.\n'
                 '2. Hệ thống xác định mức phạm vi cao nhất người dùng có (Tổng công ty → Công ty → Phòng ban → việc của mình).\n'
                 '3. Hệ thống nạp danh mục ô lọc (chỉ giá trị có trong phạm vi) và lấy nhu cầu đang theo dõi + dự án đang triển khai, '
                 'gắn phòng / bộ phận / công ty nơi Sales đang làm việc.\n'
                 '4. Hệ thống tính dòng tóm tắt, 2 khối tổng hợp, dòng TỔNG trên TOÀN BỘ dữ liệu đã lọc; dựng bảng cho trang 1 (20 '
                 'phòng / trang), cấp xem mặc định “Đến Sales”.\n'
                 '5. Màn hiển thị kết quả, không cần bấm Tìm kiếm.',
           phu='• Không có việc nào trong phạm vi → bảng hiện ' + M_EMPTY + ', các số = 0.\n'
               '• Tiến trình có 0 dự án → không hiện ô tiến trình đó; không có nhu cầu sắp hết hạn → không hiện ô Sắp hết hạn theo dõi.\n'
               '• Việc chưa có Sales (hoặc Sales không còn hồ sơ) → nhóm “Chưa xác định phòng ▸ Chưa xác định Sales” cuối bảng.\n'
               '• Phòng có chia bộ phận mà Sales chưa gán bộ phận → nhóm “Không thuộc bộ phận” cuối phòng.\n'
               '• Nhu cầu của meeting không gắn khách hàng → dòng khách hàng để trống tên (không có KVKD, không có lần chăm sóc).\n'
               '• Đổi lọc khi đang có báo cáo → dữ liệu cũ mờ đi tới khi có số mới; lỗi tải thì giữ số cũ, báo lỗi.\n'
               '• Bấm Thu gọn → ẩn 2 khối tổng hợp, còn dòng tóm tắt.',
           dacbiet='Bảng cố định 10 cột, không có Tùy chỉnh cột, không sắp xếp theo cột (thứ tự: phòng → [bộ phận] → Sales → khách '
                   'hàng → nhu cầu trước dự án → mốc thời gian). Phân trang theo PHÒNG (10 / 20 / 50 / 100). Số dùng dấu phẩy ngăn '
                   'cách hàng nghìn, ngày dd/mm/yyyy.'),
       layout=dict(menu=MENU, shot=shot('01_bao_cao'),
                   shot_caption='Màn Báo cáo tổng hợp CSKH tiềm năng lúc mới vào (tài khoản có phạm vi Tổng công ty, dev 01/12/2026)',
                   note='Lối vào duy nhất (phân hệ CSKH trước bán, nhóm Báo cáo thị trường). Hiển thị: việc trong phạm vi quyền của '
                        'người đang đăng nhập.',
                   extra=[(shot('00_menu'), 'Mục Báo cáo tổng hợp CSKH tiềm năng trong nhóm Báo cáo thị trường'),
                          (shot('01b_bao_cao_gon'), 'Khối lọc thu gọn: dòng tóm tắt, 2 khối tổng hợp và bảng chi tiết báo cáo'),
                          (shot('01d_tip'), 'Rê chuột vào ⓘ của khối tổng hợp')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '“Báo cáo tổng hợp CSKH tiềm năng”', ['- Ở thanh trên cùng, cũng là tiêu đề tab']),
           ('Dòng tóm tắt', 'Label', 'Read-only', 'dd/mm/yyyy hh:mm', 'Theo dữ liệu',
            ['- “Đang theo dõi tại <ngày giờ>”: thời điểm máy chủ tính số liệu', '- Icon ⓘ: “' + TIP_GOAL + '”',
             '- Tiếp theo: “· a nhu cầu · b dự án TKT · c khách hàng · d Sales” (a, b: số nhu cầu, số dự án; c, d: số khách hàng, '
             'số Sales KHÁC NHAU)', '- Icon ⓘ: “' + TIP_CHUNG + '”', '- Các số này không bấm được']),
           ('Nút Thu gọn', 'Button', 'Enable', '–', 'Hiển thị',
            ['- Góc phải dòng tóm tắt', '- Bấm → ẩn 2 khối tổng hợp, chữ đổi thành “Mở rộng”', '- Không gọi lại dữ liệu']),
           ('Khối Nhu cầu đang theo dõi', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Tiêu đề kèm Icon ⓘ: “' + TIP_BLK_NC + '”',
             '- Ô Nhu cầu đang theo dõi: luôn hiện, “N nhu cầu · <tổng Giá trị nhu cầu> VND”; Icon ⓘ: “' + TIP_IT_NC + '”',
             '- Bấm số → mở popup Danh sách chi tiết (mục 2.5), toàn bộ nhu cầu',
             '- Ô Sắp hết hạn theo dõi: nền cam, chỉ hiện khi > 0; Icon ⓘ: “' + TIP_IT_SOON + '”',
             '- Bấm số → popup chỉ các nhu cầu sắp hết hạn', '- Số 0: hiện chữ thường, không bấm được']),
           ('Khối Dự án TKT đang triển khai', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Tiêu đề kèm Icon ⓘ: “' + TIP_BLK_DA + '”',
             '- Ô Dự án đang triển khai: luôn hiện, “N dự án · <tổng Ngân sách dự kiến> VND”; Icon ⓘ: “' + TIP_IT_DA + '”',
             '- Bấm số → popup Danh sách chi tiết, toàn bộ dự án',
             '- Mỗi tiến trình có ≥ 1 dự án 1 ô (vd “2. Thu thập thông tin dự án”), cùng khuôn số + VND; Icon ⓘ: “' + TIP_IT_ST + '”',
             '- Bấm số ô tiến trình → popup chỉ dự án ở tiến trình đó', '- Thiếu chỗ thì các ô tự xuống hàng']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- 10 cột, mỗi cột mô tả ở 1 dòng bên dưới', '- Tiêu đề cột dính khi cuộn dọc',
             '- Thanh cuộn ngang ở cả trên và dưới bảng khi bảng rộng hơn khung']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng TỔNG: “TỔNG”', '- Phòng: I, II, III… chạy tiếp giữa các trang', '- Bộ phận: 1, 2…',
             '- Sales: 1, 2… (dưới bộ phận: 1.1, 1.2…)', '- Khách hàng, nhu cầu / dự án: đánh tiếp theo cấp cha (1.1, 1.1.1…)']),
           ('Cột Nội dung theo dõi', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng TỔNG: “Phòng / Bộ phận / Sales / Khách hàng / Nội dung”; Icon ⓘ: “' + TIP_TONG + '”',
             '- Dòng Phòng: tên phòng + mã phòng', '- Dòng Bộ phận: tên bộ phận hoặc “Không thuộc bộ phận”',
             '- Dòng Sales: tên + mã nhân viên', '- Dòng Khách hàng: tên + mã khách hàng + “· <Khu vực kinh doanh> · <Tỉnh/TP>”',
             '- Dòng nhu cầu: “Lĩnh vực ▸ Nhóm ngành”',
             '- Dòng dự án: mã dự án (bấm → mở màn chi tiết dự án TKT ở tab mới) - tên dự án',
             '- Mũi tên ở dòng Phòng / Bộ phận / Sales / Khách hàng: bấm để bung / thu (mục 2.4)', '- Tên dài cắt “…”, rê chuột xem đủ',
             '- Tiêu đề cột chứa ô chọn cấp xem (mục 2.4)']),
           ('Cột Loại', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Dòng TỔNG / Phòng / Bộ phận / Sales / Khách hàng: “a NC · b DA” — a = số nhu cầu, b = số dự án TKT của các dòng con',
             '- Bấm a hoặc b → popup Danh sách chi tiết (mục 2.5) đúng phạm vi dòng và đúng loại',
             '- Số 0: chữ xám, không bấm được', '- Dòng nhu cầu / dự án: “Nhu cầu” hoặc “Dự án TKT”', '- Icon ⓘ: “' + TIP_LOAI + '”']),
           ('Cột Trạng thái', 'Badge', 'Read-only', '–', 'Theo dữ liệu',
            ['- Chỉ dòng nhu cầu / dự án', '- Nhu cầu: “Đang theo dõi”', '- Dự án: tiến trình kèm số bước (vd “8. Thương thảo hợp đồng”)',
             '- Màu theo hệ thống']),
           ('Cột Giá trị nhu cầu (VND)', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Dòng nhu cầu: giá trị dự kiến của nhu cầu', '- Dòng TỔNG / cha: tổng giá trị dự kiến các nhu cầu thuộc dòng, 0 hiện “0”',
             '- Dòng dự án: để trống', '- Căn phải, dấu phẩy ngăn nghìn', '- Icon ⓘ: “' + TIP_VNC + '”']),
           ('Cột Ngân sách dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Dòng dự án: ngân sách dự kiến của dự án', '- Dòng TỔNG / cha: tổng ngân sách các dự án thuộc dòng',
             '- Dòng nhu cầu: để trống', '- Icon ⓘ: “' + TIP_VDA + '”']),
           ('Cột Mốc thời gian', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', 'Theo dữ liệu',
            ['- Dòng nhu cầu: ngày dự kiến triển khai', '- Dòng dự án: ngày khách hàng cần giải pháp',
             '- Rê chuột: chú thích loại ngày', '- Dòng cha: để trống', '- Icon ⓘ: “' + TIP_MOC + '”']),
           ('Cột Hạn theo dõi', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', 'Theo dữ liệu',
            ['- Chỉ dòng nhu cầu: ngày hạn + dòng phụ', '- “còn N ngày”: N = ngày hạn − hôm nay; “hết hạn hôm nay” khi N = 0; “quá '
             'hạn N ngày” khi đã qua hạn', '- Chữ cam khi nhu cầu thuộc “Sắp hết hạn theo dõi”',
             '- Lĩnh vực không đặt thời gian hiệu lực → “Không có hạn”', '- Dự án và dòng cha: để trống', '- Icon ⓘ: “' + TIP_HAN + '”']),
           ('Cột Lần chăm sóc gần nhất', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', 'Theo dữ liệu',
            ['- Chỉ dòng Khách hàng: ngày + “N ngày” (N = hôm nay − ngày đó)',
             '- Bấm ngày → mở popup Lịch sử meeting với khách hàng (mục 2.7)', '- Chưa có meeting nào → “Chưa có meeting”',
             '- Icon ⓘ: “' + TIP_CARE + '”']),
           ('Cột Nguồn', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng nhu cầu: mã meeting ghi nhận nhu cầu', '- Dòng dự án: mã meeting của nhu cầu gốc; dự án lập trực tiếp → trống',
             '- Bấm mã → mở panel Chi tiết meeting (mục 2.6)', '- Icon ⓘ: “' + TIP_NGUON + '”']),
           ('Dòng TỔNG', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Nền cam, ngay dưới tiêu đề cột', '- Tính trên toàn bộ dữ liệu đã lọc, không theo trang',
             '- Bấm số NC / DA → popup toàn bộ nhu cầu / dự án']),
           ('Dòng “Hiển thị a–b / N phòng ban”', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- a–b: thứ tự phòng của trang', '- N: tổng số nhóm phòng (kể cả nhóm Chưa xác định)']),
           ('Ô Số dòng/trang', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', '20',
            ['- Mặc định: 20 (phòng)', '- Lựa chọn: 10, 20, 50, 100', '- Đổi → về trang 1, tải lại']),
           ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1', ['- Nút «, ‹, số trang, ›, »', '- Đổi trang giữ bộ lọc, cấp xem']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', ['- ' + M_EMPTY]),
           ('Lớp mờ khi đang tải', 'Loading', 'Hiển thị', '–', 'Ẩn', ['- Dữ liệu cũ mờ đi, không bấm được trong lúc tải lại']),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn',
            ['- Câu lỗi máy chủ trả, hoặc ' + M_LOADERR, '- Hết phiên đăng nhập: chuyển về màn đăng nhập']),
       ],
       ev=[('Mở màn hình', 'System',
            'Before:\n– Xác định mức phạm vi cao nhất của người dùng (V1 / V2 / V3 / không quyền).\n'
            'During:\n– Nạp danh mục ô lọc và dữ liệu báo cáo song song; không có V1 → khoá ô Công ty ở công ty hiện tại.\n'
            'After:\n– Hiển thị dòng tóm tắt, 2 khối tổng hợp, dòng TỔNG, trang 1 của bảng ở cấp “Đến Sales”.'),
           ('Bấm một con số khác 0 (khối tổng hợp / cột Loại)', 'Click',
            'Before:\n– Báo cáo đã tải xong.\nDuring:\n– Ghép bộ lọc báo cáo đang hiển thị + phạm vi dòng + chỉ tiêu đã bấm.\n'
            'After:\n– Mở popup Danh sách chi tiết (mục 2.5; bảng vị trí bấm ở mục 2.1.7).'),
           ('Bấm mã dự án', 'Click', 'Before:\n– Dòng dự án.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Mở màn chi tiết dự án TKT ở tab mới.'),
           ('Bấm mã meeting ở cột Nguồn', 'Click', 'Before:\n– Dòng có mã meeting.\nDuring:\n– Kiểm quyền xem meeting.\n'
            'After:\n– Mở panel Chi tiết meeting (mục 2.6).'),
           ('Bấm ngày ở cột Lần chăm sóc gần nhất', 'Click', 'Before:\n– Dòng khách hàng có ngày.\nDuring:\n– Tải meeting Hoàn thành của '
            'khách.\nAfter:\n– Mở popup Lịch sử meeting với khách hàng (mục 2.7).'),
           ('Bấm số trang / đổi Số dòng/trang', 'Click',
            'Before:\n– Giữ bộ lọc.\nDuring:\n– Tải trang mới; đổi số dòng → về trang 1.\n'
            'After:\n– Dòng tóm tắt, khối tổng hợp, dòng TỔNG giữ nguyên; bảng áp lại cấp xem đang chọn.'),
           ('Bấm Thu gọn / Mở rộng', 'Click', 'Before:\n– Đã có báo cáo.\nDuring:\n– Ẩn / hiện 2 khối tổng hợp.\nAfter:\n– Đổi chữ trên nút.'),
           ('Rê chuột vào biểu tượng ⓘ', 'Hover', 'Before:\n– Ở tiêu đề khối lọc, dòng tóm tắt, khối / ô tổng hợp, dòng TỔNG, tiêu đề cột.\n'
            'During:\n– Lấy nội dung giải thích.\nAfter:\n– Hiện khung giải thích (nguyên văn ở mục 2.1.5).'),
           ('Cuộn thanh cuộn ngang trên hoặc dưới', 'Change', 'Before:\n– Bảng rộng hơn khung.\nDuring:\n– Đồng bộ vị trí cuộn.\n'
            'After:\n– Thanh còn lại cuộn theo.')])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện). “Tập dữ liệu” '
    'là toàn bộ nhu cầu đang theo dõi (trạng thái Đang theo dõi, meeting đã Hoàn thành) và dự án TKT đang triển khai (tiến trình 2 → 9, '
    'chỉ dự án con) sau khi áp phạm vi quyền và bộ lọc. Mọi con số (tóm tắt, khối tổng hợp, dòng TỔNG, popup, bản in, Excel) tính từ '
    'cùng một tập nên luôn khớp nhau.')
d.data_table([
    ('Tiêu đề bộ lọc', 'Không phải số liệu.', TIP_PURPOSE),
    ('Đang theo dõi tại <ngày giờ>', 'Thời điểm máy chủ tính số liệu (mở màn / tải lại). Không có kỳ.', TIP_GOAL),
    ('… nhu cầu / … dự án TKT (dòng tóm tắt)', 'Đếm số nhu cầu / số dự án trong tập dữ liệu.', '(dùng chung ⓘ của dòng tóm tắt)'),
    ('… khách hàng · … Sales', 'Đếm KHÁC NHAU số khách hàng (có gắn khách) và số Sales phụ trách có ít nhất 1 việc; không tính dòng '
                               'chưa có khách / chưa xác định Sales.', TIP_CHUNG),
    ('Ô Nhu cầu đang theo dõi', 'Số = “… nhu cầu” ở dòng tóm tắt. VND = tổng Giá trị nhu cầu của tập.', TIP_IT_NC),
    ('Ô Sắp hết hạn theo dõi', 'Đếm nhu cầu có hạn, N > M > 0 và hôm nay ≥ hạn − M (M theo công ty của meeting, chưa cấu hình = 3). VND '
                               '= tổng Giá trị nhu cầu của các nhu cầu này. Chỉ hiện khi > 0. Cùng luật với lệnh tự đóng nhu cầu và '
                               'màn Nhu cầu khách hàng.', TIP_IT_SOON),
    ('Ô Dự án đang triển khai', 'Số = “… dự án TKT” ở dòng tóm tắt. VND = tổng Ngân sách dự kiến của tập.', TIP_IT_DA),
    ('Ô từng tiến trình', 'Đếm dự án đang ở đúng tiến trình đó; VND = tổng ngân sách của các dự án đó. Ô = 0 thì ẩn. Tổng các ô tiến '
                          'trình = ô Dự án đang triển khai (dev 01/12/2026: 8 + 1 + 2 + 1 + 10 = 22).', TIP_IT_ST),
    ('Dòng TỔNG', 'Cột Loại = số nhu cầu · số dự án của tập; 2 cột tiền = tổng của tập. Không theo trang. = khối tổng hợp.', TIP_TONG),
    ('Dòng Phòng / Bộ phận / Sales / Khách hàng', 'Gom theo phòng / bộ phận nơi Sales đang làm việc, theo Sales phụ trách, theo khách '
                                                  'hàng của nhu cầu (khách của meeting) / của dự án. Tổng các dòng Phòng = dòng TỔNG.',
     '(dùng chung ⓘ của dòng TỔNG)'),
    ('Cột Loại', '“a NC · b DA”: a = số nhu cầu, b = số dự án của các dòng con. Dòng lá: loại của dòng.', TIP_LOAI),
    ('Cột Trạng thái', 'Nhu cầu: luôn “Đang theo dõi”. Dự án: tiến trình hiện tại kèm số bước.', '—'),
    ('Cột Giá trị nhu cầu', 'Dòng nhu cầu: giá trị dự kiến. Dòng cha: tổng giá trị các nhu cầu thuộc dòng. Dòng dự án: trống.', TIP_VNC),
    ('Cột Ngân sách dự kiến', 'Dòng dự án: ngân sách dự kiến. Dòng cha: tổng ngân sách các dự án thuộc dòng. Dòng nhu cầu: trống. Dự '
                              'án cha không có trong báo cáo nên không cộng trùng.', TIP_VDA),
    ('Cột Mốc thời gian', 'Nhu cầu: ngày dự kiến triển khai. Dự án: ngày khách hàng cần giải pháp.', TIP_MOC),
    ('Cột Hạn theo dõi', 'Hạn = ngày hoàn thành meeting + N ngày (N của nhu cầu, lấy tại lúc tạo). N = 0 → “Không có hạn”. Chữ cam khi '
                         'thuộc Sắp hết hạn.', TIP_HAN),
    ('Cột Lần chăm sóc gần nhất', 'Ngày họp lớn nhất trong các meeting Hoàn thành với khách hàng, mọi người chủ trì, mọi loại meeting.',
     TIP_CARE),
    ('Cột Nguồn', 'Nhu cầu: mã meeting. Dự án: mã meeting của nhu cầu gốc (nhu cầu đã lập ra dự án); không có → trống.', TIP_NGUON),
    ('Khu vực kinh doanh · Tỉnh/TP (dòng khách hàng)', 'KVKD theo phường/xã của khách; Tỉnh/TP theo KVKD, không có KVKD thì theo Tỉnh/TP '
                                                       'của khách.', '—'),
    ('Ràng buộc khớp số', 'Khối tổng hợp = dòng TỔNG = số dòng popup tương ứng. Dev 01/12/2026: 445 NC / 22 DA ở TỔNG = popup 445 / 445 '
                          'dòng và 22 dòng; Giá trị NC 100,230,329,572,880 VND khớp khối tổng hợp, dòng TỔNG, popup.', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.p('Mọi vị trí bấm được trên báo cáo và cửa sổ mở ra. Đặc tả chi tiết ở mục được trỏ tới.')
d.popup_table([
    ('Số ở ô Nhu cầu đang theo dõi / ô Sắp hết hạn theo dõi', 'Danh sách chi tiết (mục 2.5)',
     'Những nhu cầu nào đang theo dõi / sắp tự đóng, của khách nào, Sales nào — để nhắc chăm sóc hoặc lập dự án kịp',
     'Nhu cầu của tập dữ liệu (ô Sắp hết hạn: chỉ nhu cầu sắp hết hạn); số dòng = số trên ô'),
    ('Số ở ô Dự án đang triển khai / ô một tiến trình', 'Danh sách chi tiết (mục 2.5)',
     'Những dự án nào đang ở giai đoạn nào, ngân sách bao nhiêu, ai phụ trách', 'Dự án của tập (ô tiến trình: chỉ tiến trình đó)'),
    ('Số NC / DA ở dòng TỔNG', 'Danh sách chi tiết (mục 2.5)', 'Toàn bộ nhu cầu / dự án dạng phẳng để lọc, in, xuất',
     'Nhu cầu hoặc dự án của tập; số dòng = số đã bấm'),
    ('Số NC / DA ở dòng Phòng / Bộ phận / Sales / Khách hàng', 'Danh sách chi tiết (mục 2.5)',
     'Đơn vị / người / khách đó đang theo dõi những việc nào', 'Thu hẹp theo phạm vi dòng (mục 2.5.7); số dòng = số đã bấm'),
    ('Số 0 ở bất kỳ ô nào', 'Không mở gì — số 0 hiện thường / xám, không bấm được', 'Tránh mở popup rỗng', '–'),
    ('Mã meeting ở cột Nguồn (bảng hoặc popup)', 'Chi tiết meeting — panel bên phải (mục 2.6)',
     'Nhu cầu / dự án bắt nguồn từ buổi họp nào, kết luận gì', 'Nội dung meeting + khối thông tin của chính dòng đã bấm'),
    ('Ngày ở cột Lần chăm sóc gần nhất (dòng khách hàng)', 'Lịch sử meeting với khách hàng (mục 2.7)',
     'Khách được chăm sóc đều đặn không, lần nào, ai chủ trì', 'Meeting Hoàn thành của khách'),
    ('Mã dự án (bảng hoặc popup)', 'Không phải popup — mở màn chi tiết dự án TKT ở tab mới',
     'Xem đủ hồ sơ dự án mà không mất báo cáo', 'Màn chi tiết dự án TKT'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc',
       rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
       intro=dict(ten='Tìm kiếm và lọc báo cáo tổng hợp CSKH tiềm năng',
                  mota='Thu hẹp số liệu toàn màn (tóm tắt, khối tổng hợp, bảng, popup, bản in, Excel) theo 11 ô: Công ty, Phòng ban, '
                       'Bộ phận, Sales phụ trách, Khách hàng, Loại, Hạn theo dõi, Tiến trình dự án (chọn nhiều), Lĩnh vực, Tỉnh/TP, '
                       'Khu vực kinh doanh. Mọi ô là ô chọn, áp ngay khi đổi; không có ô tìm nhanh.',
                  tacnhan=TN, dieukien=DK,
                  chinh='1. Khối Tìm kiếm nâng cao mở sẵn khi vào màn.\n'
                        '2. Người dùng chọn giá trị ở một ô lọc.\n'
                        '3. Hệ thống xoá các ô phụ thuộc (nếu có), tải lại danh mục ô lọc và báo cáo, về trang 1.\n'
                        '4. Bấm Tìm kiếm để tải lại với bộ lọc hiện tại; bấm Xóa lọc để về mặc định.',
                  phu='• Không có V1 → ô Công ty khoá ở công ty hiện tại, Xóa lọc vẫn giữ công ty đó.\n'
                      '• Đổi Công ty → xoá Phòng ban, Bộ phận, Sales; đổi Phòng ban → xoá Bộ phận, Sales; đổi Bộ phận → xoá Sales.\n'
                      '• Loại = Nhu cầu → xoá Tiến trình dự án; Loại = Dự án TKT → xoá Hạn theo dõi.\n'
                      '• Đổi Tỉnh/TP → bỏ Khu vực kinh doanh không thuộc tỉnh mới.\n'
                      '• Lọc Tỉnh/TP hoặc KVKD → dòng không gắn khách hàng bị loại.\n'
                      '• Ô Khách hàng: gõ tối thiểu 2 ký tự, tìm theo mã hoặc tên (tối đa 20 kết quả).\n'
                      '• Giá trị đang chọn không còn trong danh mục mới vẫn giữ trên ô (không lọc ngầm).',
                  dacbiet='Ô chọn khớp chính xác; nhiều tiến trình trong 1 ô = HOẶC; nhiều ô = VÀ. Danh mục Phòng ban, Bộ phận, Sales, '
                          'Khách hàng chỉ gồm giá trị có việc trong phạm vi quyền.'),
       layout=dict(menu=MENU + ' => Ẩn tìm kiếm nâng cao', shot=shot('02_bo_loc'),
                   shot_caption='Khối Bộ lọc báo cáo tổng hợp CSKH tiềm năng, ô Tiến trình dự án đang mở',
                   extra=[(shot('02b_kvkd'), 'Ô Tỉnh/TP đang mở (ô Khu vực kinh doanh chạy theo Tỉnh/TP)'),
                          (shot('02c_loc_du_an'), 'Lọc Loại = Dự án TKT: khối Nhu cầu về 0, chỉ còn dự án')]),
       ui=[('Tiêu đề khối', 'Label', 'Hiển thị', '–', '–', '“Bộ lọc báo cáo tổng hợp CSKH tiềm năng”', ['- Kèm biểu tượng phễu', '- Icon ⓘ: “' + TIP_PURPOSE + '”']),
           ('Công ty', 'Dropdown', 'Enable / Disable', 'Danh sách', 'Không', 'V1: trống; còn lại: công ty hiện tại',
            ['- V1: chọn được, trống = tất cả công ty', '- Không có V1: khoá, không có nút ×', '- Icon ⓘ: “' + H_ORG + '”']),
           ('Phòng ban', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- “Tên phòng (mã)” — phòng của các Sales có việc trong phạm vi', '- Icon ⓘ: “' + H_ORG + '”']),
           ('Bộ phận', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- Bộ phận có việc, chỉ của Phòng ban đang chọn', '- Icon ⓘ: “' + H_ORG + '”']),
           ('Sales phụ trách', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- “Tên - Mã phòng - Mã nhân viên”, chạy theo Phòng ban + Bộ phận', '- Icon ⓘ: “' + H_SALES + '”']),
           ('Khách hàng', 'Dropdown', 'Enable', 'Tối thiểu 2 ký tự', 'Không', 'Trống',
            ['- Gõ mã hoặc tên; hiện “Mã - Tên”', '- Placeholder “Gõ tối thiểu 2 ký tự”']),
           ('Loại', 'Dropdown', 'Enable', 'Danh sách 2 giá trị', 'Không', 'Trống', ['- Nhu cầu', '- Dự án TKT']),
           ('Hạn theo dõi', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', 'Không', 'Trống',
            ['- Sắp hết hạn', '- Có hạn theo dõi', '- Không có hạn', '- Icon ⓘ: “' + H_DUE + '”']),
           ('Tiến trình dự án', 'Dropdown', 'Enable', 'Danh sách 8 giá trị, chọn nhiều', 'Không', 'Trống',
            ['- “2. Thu thập thông tin dự án” … “9. Thực hiện hợp đồng”', '- Chỉ áp cho dự án']),
           ('Lĩnh vực', 'Dropdown', 'Enable', 'Danh mục lĩnh vực', 'Không', 'Trống',
            ['- Nhu cầu: lĩnh vực của nhu cầu', '- Dự án: lĩnh vực của nhu cầu gốc']),
           ('Tỉnh/TP', 'Dropdown', 'Enable', 'Danh mục Tỉnh/TP', 'Không', 'Trống',
            ['- Tỉnh/TP của khách hàng', '- Biểu tượng 🔒 ở nhãn: bật / tắt hiện tỉnh đã khoá']),
           ('Khu vực kinh doanh', 'Dropdown', 'Enable', 'Danh mục KVKD', 'Không', 'Trống',
            ['- KVKD của Tỉnh/TP đang chọn (không chọn tỉnh = tất cả) + “Chưa xác định khu vực”',
             '- Biểu tượng 🔒 ở nhãn: bật / tắt hiện KVKD đã khoá']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải lại báo cáo, về trang 1']),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mọi ô về trống (giữ công ty bị khoá), tải lại']),
           ('Nút Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Thu / mở khối ô lọc', '- Khi thu gọn nhãn là “Tìm kiếm nâng cao”', '- Mặc định mở']),
           ('Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mở cửa sổ Cài đặt bộ lọc (mục 2.3)'])],
       ev=[('Đổi một ô lọc', 'Change',
            'Before:\n– Ô Công ty bị khoá thì bỏ qua thay đổi.\n'
            'During:\n– Xoá ô phụ thuộc (Công ty → Phòng ban, Bộ phận, Sales; Phòng ban → Bộ phận, Sales; Bộ phận → Sales; Loại → '
            'Tiến trình hoặc Hạn; Tỉnh/TP → KVKD không còn thuộc tỉnh).\n'
            'After:\n– Tải lại danh mục ô lọc và báo cáo, về trang 1.'),
           ('Gõ tìm khách hàng', 'Keypress', 'Before:\n– Ô Khách hàng.\nDuring:\n– Từ 2 ký tự: lọc theo mã / tên trong danh mục khách của '
            'phạm vi, tối đa 20.\nAfter:\n– Chọn 1 khách → tải lại báo cáo.'),
           ('Bấm Tìm kiếm', 'Click', 'Before:\n– Không có ô bắt buộc.\nDuring:\n– Tải lại danh mục và báo cáo.\nAfter:\n– Về trang 1.'),
           ('Bấm Xóa lọc', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Mọi ô về trống, giữ công ty bị khoá.\nAfter:\n– Tải lại.'),
           ('Bấm Ẩn / Tìm kiếm nâng cao', 'Click', 'Before:\n– Khối đang mở / thu.\nDuring:\n– Đổi trạng thái khối.\n'
            'After:\n– Giá trị đã chọn vẫn áp dụng.')])
d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k)
d.data_table([
    ('Ô Công ty', 'Công ty nơi Sales phụ trách ĐANG làm việc (không phải công ty của dự án / meeting). Chỉ V1 đổi được.', H_ORG),
    ('Ô Phòng ban / Bộ phận', 'Phòng / bộ phận Sales đang làm việc. Danh mục lấy từ chính tập việc người xem thấy.', H_ORG),
    ('Ô Sales phụ trách', 'Nhu cầu: người nhận bàn giao, chưa bàn giao → người chủ trì meeting. Dự án: Sales chủ trì.', H_SALES),
    ('Ô Hạn theo dõi', 'Sắp hết hạn = như ô Sắp hết hạn theo dõi (2.1.5); Có hạn = có ngày hạn; Không có hạn = N = 0. Đang chọn thì '
                       'dự án không hiện.', H_DUE),
    ('Ô Tiến trình dự án', 'Chỉ dự án ở các tiến trình đã chọn; đang chọn thì nhu cầu không hiện.', '—'),
    ('Ô Lĩnh vực', 'Nhu cầu theo lĩnh vực của nhu cầu; dự án theo lĩnh vực của nhu cầu gốc (dự án lập trực tiếp không khớp).', '—'),
    ('Ô Tỉnh/TP · Khu vực kinh doanh', 'Theo khách hàng của dòng (2.1.5). “Chưa xác định khu vực” = khách không thuộc KVKD nào. Dòng '
                                       'không gắn khách hàng bị loại.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc', usecase=('FR-03', 'Cài đặt bộ lọc', 'view', 'Người dùng đã đăng nhập'),
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(ten='Cài đặt các ô lọc hiển thị',
              mota='Mỗi người dùng tự chọn các ô lọc muốn thấy ở khối Bộ lọc và thứ tự của chúng; cấu hình lưu theo người dùng cho riêng '
                   'màn này (11 mục: Công ty, Phòng ban, Bộ phận, Sales phụ trách, Khách hàng, Loại, Hạn theo dõi, Tiến trình dự án, '
                   'Lĩnh vực, Tỉnh/TP, Khu vực kinh doanh).',
              tacnhan='Người dùng đã đăng nhập', dieukien='Đang ở màn Báo cáo tổng hợp CSKH tiềm năng.',
              chinh='1. Người dùng bấm Cài đặt bộ lọc.\n'
                    '2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê 11 mục kèm ô tích, theo cấu hình đang lưu.\n'
                    '3. Người dùng tích / bỏ tích, kéo để đổi thứ tự.\n'
                    '4. Người dùng bấm Lưu → hệ thống lưu cấu hình, đóng cửa sổ, vẽ lại khối lọc.',
              phu='• Bấm Khôi phục mặc định → tích lại đủ 11 mục theo thứ tự gốc; phải bấm Lưu mới có hiệu lực.\n'
                  '• Bấm Đóng / × → bỏ mọi thay đổi chưa lưu.\n'
                  '• Còn ≤ 3 ô hiển thị → khối lọc bày thành 1 hàng, không còn nút Tìm kiếm nâng cao.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('03_cai_dat_bo_loc'), shot_caption='Cửa sổ Cài đặt bộ lọc',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Cài đặt bộ lọc”', ['- Kèm nút × đóng']),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        ['- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”']),
       ('Danh sách ô lọc', 'Table/Grid', 'Enable', '11 mục', 'Không', 'Theo cấu hình đã lưu',
        ['- Công ty, Phòng ban, Bộ phận, Sales phụ trách, Khách hàng, Loại, Hạn theo dõi, Tiến trình dự án, Lĩnh vực, Tỉnh/TP, Khu vực '
         'kinh doanh', '- Mỗi mục có ô tích (tích = hiện) và tay kéo đổi thứ tự']),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ghi cấu hình cho người dùng, đóng cửa sổ, áp ngay']),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tích lại đủ 11 mục, thứ tự gốc; chưa lưu']),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng; thay đổi chưa lưu bị bỏ']),
       ('Thông báo kết quả', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- Thành công: “Cập nhật thành công”', '- Thất bại: thông báo lỗi'])],
   ev=[('Bấm Cài đặt bộ lọc', 'Click', 'Before:\n– Nút luôn hiện.\nDuring:\n– Nạp cấu hình đang lưu.\nAfter:\n– Mở cửa sổ.'),
       ('Kéo đổi vị trí / bỏ tích ô lọc', 'Change', 'Before:\n– Trong cửa sổ.\nDuring:\n– Ghi nhận trong cửa sổ.\n'
        'After:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Bấm Lưu', 'Click', 'Before:\n– Cấu hình gắn với người dùng và màn này.\nDuring:\n– Ghi cấu hình; lỗi → báo lỗi, giữ cửa sổ.\n'
        'After:\n– “Cập nhật thành công”, khối lọc cập nhật; ô bị ẩn đang có giá trị thì bỏ giá trị đó.'),
       ('Bấm Khôi phục mặc định', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Tích lại toàn bộ, thứ tự gốc.\nAfter:\n– Chưa lưu.'),
       ('Bấm Đóng / ×', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ.')])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp xem và bung / thu gọn dòng',
   rule=('- Màn Danh sách.', 'list'),
   intro=dict(ten='Chọn cấp xem và bung / thu gọn dòng',
              mota='Chọn bảng chi tiết báo cáo bung sẵn tới cấp nào, hoặc bung / thu từng dòng bằng mũi tên. Chỉ là cách xem, không '
                   'tải lại số liệu.',
              tacnhan=TN, dieukien='Bảng có dữ liệu.',
              chinh='1. Người dùng mở ô chọn cấp trong tiêu đề cột Nội dung theo dõi.\n'
                    '2. Người dùng chọn 1 trong 5 cấp.\n'
                    '3. Hệ thống bung các dòng tới đúng cấp trên trang đang xem.',
              phu='• “Đến Bộ phận” chỉ bung phòng có chia bộ phận; phòng không chia dừng ở dòng phòng.\n'
                  '• Bấm mũi tên ở 1 dòng → chỉ bung / thu dòng đó.\n'
                  '• Đổi trang / đổi bộ lọc → bảng áp lại cấp đang chọn.',
              dacbiet=None),
   layout=dict(menu=MENU, shot=shot('04_tat_ca_cap'), shot_caption='Cấp “Tất cả cấp (đến Nhu cầu / Dự án)”',
               extra=[(shot('04a_chon_cap'), 'Ô chọn cấp xem đang mở: 5 lựa chọn')]),
   ui=[('Ô chọn cấp xem', 'Dropdown', 'Enable', 'Danh sách 5 giá trị', 'Có', 'Đến Sales',
        ['- Mặc định: Đến Sales', '- Chỉ Phòng ban', '- Đến Bộ phận', '- Đến Sales', '- Đến Khách hàng',
         '- Tất cả cấp (đến Nhu cầu / Dự án)', '- Không có nút × bỏ chọn']),
       ('Mũi tên bung / thu', 'Icon Button', 'Enable', '–', '–', 'Theo cấp đang chọn',
        ['- Ở dòng Phòng, Bộ phận, Sales, Khách hàng', '- Xoay xuống khi đang bung', '- Rê chuột: “Hiện / Ẩn <cấp con>”']),
       ('Thụt lề và vạch cấp', 'Label', 'Hiển thị', '5 cấp', '–', 'Hiển thị',
        ['- Mỗi cấp lùi thêm 1 nấc, vạch trái nhạt dần', '- Dòng nhu cầu / dự án chữ xám'])],
   ev=[('Đổi ô chọn cấp xem', 'Change', 'Before:\n– Bảng có dữ liệu.\nDuring:\n– Không gọi máy chủ.\n'
        'After:\n– Bung / thu toàn bộ dòng của trang theo cấp mới.'),
       ('Bấm mũi tên ở một dòng', 'Click', 'Before:\n– Dòng cha.\nDuring:\n– Đổi trạng thái riêng dòng đó.\nAfter:\n– Hiện / ẩn dòng con.')])

# ------------------------------------------------------------ 2.5
k = fr(5, 'Xem danh sách chi tiết',
       rule=('- Màn Danh sách, Kịch bản tìm kiếm, Sắp xếp dữ liệu bảng và Phân trang.', 'list'),
       intro=dict(ten='Xem danh sách chi tiết (popup)',
                  mota='Popup liệt kê phẳng từng nhu cầu / dự án đứng sau con số vừa bấm, cùng phạm vi quyền và bộ lọc của báo cáo đang '
                       'hiển thị; tìm, lọc, sắp xếp, phân trang ở máy chủ; In danh sách / Xuất Excel danh sách đúng tập đang xem.',
                  tacnhan=TN, dieukien='Báo cáo đã tải xong; người dùng bấm một con số khác 0 (mục 2.1.7).',
                  chinh='1. Người dùng bấm một con số ở khối tổng hợp, dòng TỔNG hoặc dòng Phòng / Bộ phận / Sales / Khách hàng.\n'
                        '2. Hệ thống mở popup, tải trang 1 (20 dòng) của tập dòng đó.\n'
                        '3. Người dùng gõ ô tìm / chọn ô lọc → tải lại, về trang 1; bấm tiêu đề cột → sắp tăng / giảm.',
                  phu='• Ô lọc đã bị con số cố định thì ẩn (mục 2.5.7).\n'
                      '• Nhóm “Chưa xác định phòng / Sales”, “Không thuộc bộ phận” mở đúng tập của nhóm đó.\n'
                      '• Ô tìm (không phân biệt hoa thường) tìm trong: tên / mã khách hàng, mã / tên dự án, mã meeting, Sales, nội dung; '
                      'gõ xong 0,3 giây mới tải.\n'
                      '• Có ô lọc / ô tìm đang áp → hiện nút Xoá lọc. Ô trống luôn xếp cuối khi sắp.\n'
                      '• Mỗi lần mở là trạng thái sạch (không giữ tìm / lọc / sắp / trang lần trước).',
                  dacbiet=None),
       layout=dict(menu=MENU, modal='Danh sách chi tiết', shot=shot('05_popup_chi_tiet'),
                   shot_caption='Popup mở từ số nhu cầu ở dòng TỔNG (445 / 445 dòng)',
                   extra=[(shot('05b_popup_status'), 'Popup mở từ ô tiến trình “2. Thu thập thông tin dự án” (8 dự án)'),
                          (shot('05c_popup_dong'), 'Popup mở từ số dự án ở dòng Sales: ô Sales ẩn, ô Tiến trình lọc được')]),
       ui_kw=dict(required=True),
       ui=[('Đầu popup', 'Label', 'Hiển thị', '–', '–', 'Theo con số đã bấm',
            ['- “Bạn đang xem: <tiêu đề theo biến thể>” (mục 2.5.7)',
             '- Dòng phụ: “a nhu cầu · b dự án TKT · Tổng giá trị dự kiến <x> VND · Đang theo dõi tại <ngày giờ>” — a, b, x tính trên '
             'tập ĐANG lọc trong popup; loại nào = 0 thì bỏ']),
           ('Nút Phóng to / ×', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Phóng toàn màn / đóng popup']),
           ('Ô tìm', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống', ['- Placeholder “Tìm khách hàng / dự án / meeting / Sales…”']),
           ('Ô Loại', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- “Chọn loại”: Nhu cầu / Dự án TKT', '- Mọi con số đều cố định loại nên luôn ẩn khi mở từ báo cáo']),
           ('Ô Sales phụ trách', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- “Chọn Sales phụ trách”: Sales có trong tập', '- Ẩn khi bấm số ở dòng Sales / Khách hàng']),
           ('Ô Tiến trình dự án', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- “Chọn tiến trình dự án”: tiến trình có trong tập', '- Ẩn khi con số là nhu cầu hoặc 1 tiến trình']),
           ('Nút Xoá lọc', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Ẩn', ['- Chỉ hiện khi có ô lọc / ô tìm đang áp']),
           ('Dòng đếm “x / y dòng”', 'Label', 'Hiển thị', '≥ 0', '–', 'Theo dữ liệu',
            ['- x = số dòng sau tìm / lọc trong popup', '- y = tổng dòng của con số đã bấm']),
           ('Bảng danh sách', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', ['- 11 cột kể cả STT, mỗi cột 1 dòng dưới đây']),
           ('Cột Loại', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Nhu cầu / Dự án TKT', '- Sắp xếp được']),
           ('Cột Nội dung', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Nhu cầu: Lĩnh vực ▸ Nhóm ngành', '- Dự án: mã dự án (bấm → tab mới) + tên dự án ở dòng dưới']),
           ('Cột Khách hàng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Tên + mã khách hàng dòng dưới']),
           ('Cột Khu vực kinh doanh', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Tên KVKD + Tỉnh/TP dòng dưới', '- Không thuộc KVKD: chỉ Tỉnh/TP', '- Không sắp xếp']),
           ('Cột Sales phụ trách', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- “Tên - Mã phòng - Mã nhân viên”', '- Chưa xác định: trống']),
           ('Cột Trạng thái', 'Badge', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Nhu cầu: Đang theo dõi', '- Dự án: tiến trình']),
           ('Cột Giá trị dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0', '–', 'Theo dữ liệu',
            ['- Nhu cầu: Giá trị nhu cầu', '- Dự án: Ngân sách dự kiến', '- Căn phải']),
           ('Cột Mốc thời gian', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', '–', 'Theo dữ liệu',
            ['- Ngày + chú thích “dự kiến triển khai” (nhu cầu) / “KH cần giải pháp” (dự án)']),
           ('Cột Hạn theo dõi', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', '–', 'Theo dữ liệu', ['- Như cột Hạn theo dõi của báo cáo']),
           ('Cột Nguồn', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Mã meeting, bấm → panel Chi tiết meeting nổi trên popup (mục 2.6)', '- Không sắp xếp']),
           ('Tiêu đề cột sắp xếp', 'Icon Button', 'Enable', '–', '–', 'Chưa sắp',
            ['- Bấm lần đầu: tăng dần; bấm lại: đảo chiều', '- Sắp trên toàn tập rồi mới cắt trang']),
           ('Phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '–', '20 dòng / trang', ['- “Hiển thị a–b / N dòng”']),
           ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mở cửa sổ chọn cột in (mục 2.8)']),
           ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải “' + FILE2 + '” (mục 2.9)']),
           ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng popup, giữ nguyên báo cáo']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_EMPTY])],
       ev=[('Mở popup', 'System',
            'Before:\n– Ghép bộ lọc báo cáo đang hiển thị + phạm vi dòng + chỉ tiêu đã bấm.\n'
            'During:\n– Máy chủ áp quyền, lấy tập dòng, cắt trang 1; dựng danh mục ô lọc popup từ cả tập.\n'
            'After:\n– Ẩn các ô lọc đã cố định, hiển thị trang 1.'),
           ('Gõ ô tìm / chọn ô lọc', 'Change', 'Before:\n– Ô tìm chờ 0,3 giây sau khi gõ.\nDuring:\n– Tải lại từ máy chủ.\n'
            'After:\n– Về trang 1, cập nhật dòng đếm x / y và dòng phụ đầu popup.'),
           ('Bấm tiêu đề cột', 'Click', 'Before:\n– Cột sắp được.\nDuring:\n– Sắp ở máy chủ, ô trống cuối.\nAfter:\n– Về trang 1.'),
           ('Bấm Xoá lọc', 'Click', 'Before:\n– Có ô đang áp.\nDuring:\n– Bỏ ô tìm, ô lọc.\nAfter:\n– Tải lại trang 1.'),
           ('Bấm mã meeting', 'Click', 'Before:\n– Dòng có mã meeting.\nDuring:\n– Kiểm quyền xem meeting.\nAfter:\n– Panel nổi trên popup.'),
           ('Bấm Đóng / ×', 'Click', 'Before:\n– Không hỏi.\nDuring:\n– Không gọi máy chủ.\n'
            'After:\n– Đóng popup, báo cáo giữ nguyên bộ lọc, trang, cấp.')])
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “con số này gồm những nhu cầu / dự án nào”: khách nào, Sales nào, giá trị / ngân sách bao nhiêu, mốc thời gian, hạn theo dõi '
    '— để quản lý nhắc Sales chăm sóc đúng việc, đúng hạn.',
    'Là POPUP để giữ nguyên ngữ cảnh báo cáo (bộ lọc, trang, cấp đang bung); danh sách phẳng để tìm, lọc, sắp, in và xuất đúng tập dòng.',
    'Khớp số: tổng dòng y = con số đã bấm trước khi lọc thêm trong popup; cùng phạm vi quyền + bộ lọc của báo cáo đang hiển thị (dev '
    '01/12/2026: bấm 445 → 445 / 445 dòng; bấm 8 ở ô “2. Thu thập thông tin dự án” → 8 / 8 dòng).',
    'Người dùng làm tiếp: lọc theo Sales / tiến trình, mở dự án ở tab mới, mở meeting nguồn, In / Xuất Excel đúng danh sách. Mỗi lần mở '
    'là trạng thái sạch.',
])
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô Nhu cầu đang theo dõi', 'Mọi nhu cầu của tập', 'Nhu cầu đang theo dõi', 'Ẩn Loại, Tiến trình'),
    ('Ô Sắp hết hạn theo dõi', 'Nhu cầu sắp hết hạn (BR-07)', 'Nhu cầu sắp hết hạn theo dõi', 'Ẩn Loại, Tiến trình'),
    ('Ô Dự án đang triển khai', 'Mọi dự án của tập', 'Dự án TKT đang triển khai', 'Ẩn Loại; Tiến trình lọc được'),
    ('Ô một tiến trình', 'Dự án ở đúng tiến trình đó', 'Dự án TKT: <tên tiến trình>', 'Ẩn Loại, Tiến trình'),
    ('Số NC / DA ở dòng TỔNG', 'Mọi nhu cầu / dự án của tập', 'toàn bộ báo cáo · nhu cầu | dự án TKT',
     'Ẩn Loại (+ Tiến trình nếu NC)'),
    ('Số NC / DA ở dòng Phòng', 'Việc của Sales đang làm ở phòng đó; “Chưa xác định phòng” = việc chưa có Sales',
     '<Tên phòng> · nhu cầu | dự án TKT', 'Ẩn Loại (+ Tiến trình nếu NC); Sales lọc được'),
    ('Số NC / DA ở dòng Bộ phận', 'Việc của Sales thuộc bộ phận (trong phòng); “Không thuộc bộ phận” = Sales chưa gán bộ phận',
     '<Tên bộ phận> · nhu cầu | dự án TKT', 'Ẩn Loại (+ Tiến trình nếu NC); Sales lọc được'),
    ('Số NC / DA ở dòng Sales', 'Việc Sales đó phụ trách (trong phòng / bộ phận của dòng cha)', '<Tên Sales> · nhu cầu | dự án TKT',
     'Ẩn Loại, Sales (+ Tiến trình nếu NC)'),
    ('Số NC / DA ở dòng Khách hàng', 'Việc của khách đó do Sales của dòng cha phụ trách', '<Tên khách hàng> · nhu cầu | dự án TKT',
     'Ẩn Loại, Sales (+ Tiến trình nếu NC)'),
])
k += 1
d.p('2.5.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Popup không có icon ⓘ riêng; các cột dùng đúng cách tính của báo cáo (2.1.5).')
d.data_table([
    ('Tập dòng của popup', 'Nhu cầu / dự án của tập báo cáo, thu hẹp theo phạm vi dòng (Phòng, Bộ phận, Sales, Khách hàng) và chỉ tiêu '
                           'đã bấm (Loại, Sắp hết hạn, 1 tiến trình), rồi theo ô tìm / ô lọc trong popup.', '—'),
    ('Dòng phụ đầu popup', 'a, b = số nhu cầu, số dự án; Tổng giá trị dự kiến = tổng cột Giá trị dự kiến — đều trên tập đang lọc.', '—'),
    ('Dòng đếm x / y dòng', 'y = số dòng của con số đã bấm; x = số dòng sau tìm / lọc.', '—'),
    ('Cột Giá trị dự kiến', 'Nhu cầu: giá trị dự kiến của nhu cầu. Dự án: ngân sách dự kiến.', '—'),
    ('Cột Sales phụ trách', '“Tên - Mã phòng - Mã nhân viên” của Sales; phòng là phòng Sales đang làm việc.', '—'),
    ('Cột Khu vực kinh doanh', 'KVKD theo phường/xã của khách; dòng dưới Tỉnh/TP (theo KVKD, không có thì của khách).', '—'),
    ('Cột Mốc thời gian / Hạn theo dõi / Nguồn', 'Như cột cùng tên của báo cáo (2.1.5).', '—'),
])

# ------------------------------------------------------------ 2.6
k = fr(6, 'Xem chi tiết meeting',
       rule=('- Màn Xem chi tiết và Phân quyền.', 'detail'),
       intro=dict(ten='Xem chi tiết meeting (panel)',
                  mota='Panel bên phải hiển thị chi tiết meeting dùng chung (thông tin cuộc họp, khách hàng & người liên hệ, thành phần '
                       'tham dự, kết luận, khảo sát nhu cầu…) kèm khối thông tin của chính dòng đã bấm: “Nhu cầu làm dự án” hoặc “Dự án TKT”.',
                  tacnhan=TN, dieukien='Người dùng bấm mã meeting ở cột Nguồn (bảng báo cáo hoặc popup danh sách chi tiết).',
                  chinh='1. Người dùng bấm mã meeting.\n2. Hệ thống kiểm quyền xem meeting.\n'
                        '3. Panel mở; mở từ popup thì panel nổi trên popup.',
                  phu='• Người có V1 / V2 / V3 xem được meeting có nhu cầu trong phạm vi quyền báo cáo dù không chủ trì / tham dự.\n'
                      '• Không đủ quyền → hệ thống báo không có quyền, panel không hiện nội dung.\n'
                      '• Bấm × / ra ngoài panel → đóng, popup bên dưới giữ nguyên.',
                  dacbiet=None),
       layout=dict(menu=MENU, modal='Chi tiết meeting', shot=shot('06_panel_meeting'),
                   shot_caption='Panel chi tiết meeting mở từ popup danh sách chi tiết'),
       ui_kw=dict(required=False),
       ui=[('Đầu panel', 'Label', 'Hiển thị', '–', 'Theo dữ liệu',
            ['- Tên meeting, nhãn Meeting, trạng thái, mã meeting, ngày giờ họp', '- Nút × đóng']),
           ('Các khối nội dung meeting', 'Text', 'Read-only', '–', 'Theo dữ liệu',
            ['- Thông tin cuộc họp, Khách hàng & người liên hệ, Thành phần tham dự, Kết luận cuộc họp, Khảo sát nhu cầu khách hàng…',
             '- Nội dung chuẩn của panel meeting dùng chung']),
           ('Khối Nhu cầu làm dự án', 'Text', 'Read-only', '–', 'Theo dữ liệu',
            ['- Khi bấm từ dòng nhu cầu', '- Lĩnh vực / Nhóm ngành, Trạng thái, Giá trị dự kiến, Dự kiến triển khai',
             '- Hạn theo dõi: “dd/mm/yyyy (còn N ngày)” hoặc “Không có hạn”']),
           ('Khối Dự án TKT', 'Text', 'Read-only', '–', 'Theo dữ liệu',
            ['- Khi bấm từ dòng dự án', '- Dự án (mã - tên), Tiến trình', '- Ô nhãn “Giá trị HĐ dự kiến”: hiện Ngân sách dự kiến của dự án',
             '- KH cần giải pháp']),
           ('Nút Xem biên bản', 'Button', 'Enable', '–', 'Hiển thị', ['- Mở popup xem trước biên bản cuộc họp']),
           ('Nút Xem chi tiết', 'Button', 'Enable', '–', 'Hiển thị', ['- Mở màn chi tiết meeting'])],
       ev=[('Bấm mã meeting', 'Click',
            'Before:\n– Kiểm quyền xem meeting: người tạo / chủ trì / thành phần / quyền xem meeting; hoặc quyền báo cáo V1 (mọi '
            'meeting có nhu cầu), V2 (Sales của nhu cầu ở công ty hiện tại), V3 (Sales thuộc phòng được quản lý).\n'
            '– Không đủ quyền → báo không có quyền và dừng.\nDuring:\n– Tải chi tiết meeting.\nAfter:\n– Mở panel + khối thông tin của dòng.'),
           ('Bấm Xem biên bản', 'Click', 'Before:\n– Meeting có biên bản.\nDuring:\n– Dựng bản in biên bản.\nAfter:\n– Mở popup xem trước.'),
           ('Bấm × / ra ngoài panel', 'Click', 'Before:\n– Panel đang mở.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Đóng panel.')])
d.p('2.6.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “nhu cầu / dự án này từ đâu ra”: meeting nào thu thập, họp với ai, ai chủ trì, kết luận gì — để đánh giá chất lượng nhu cầu '
    'mà không rời báo cáo.',
    'Là PANEL trượt bên phải để bảng / popup bên dưới vẫn còn; đóng panel là về đúng chỗ đang xem.',
    'Đối chiếu: panel kèm khối thông tin của CHÍNH dòng đã bấm (giá trị, mốc, hạn / tiến trình) để so với số trên báo cáo; không tính lại.',
    'Người xem báo cáo (V1 / V2 / V3) mở được meeting có nhu cầu trong phạm vi quyền báo cáo (BR-11).',
])
k += 1
d.p('2.6.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Mã meeting ở dòng nhu cầu', 'Meeting ghi nhận nhu cầu', 'Tên meeting', 'Không có ô lọc; kèm khối Nhu cầu làm dự án'),
    ('Mã meeting ở dòng dự án', 'Meeting của nhu cầu gốc của dự án', 'Tên meeting', 'Không có ô lọc; kèm khối Dự án TKT'),
    ('Mã meeting trong popup danh sách chi tiết', 'Như 2 dòng trên', 'Tên meeting', 'Panel nổi TRÊN popup; đóng panel giữ popup'),
])

# ------------------------------------------------------------ 2.7
k = fr(7, 'Xem lịch sử meeting với khách hàng',
       rule=('- Màn Danh sách và Phân trang.', 'list'),
       intro=dict(ten='Xem lịch sử meeting với khách hàng (popup)',
                  mota='Popup liệt kê meeting đã Hoàn thành với khách hàng (dùng lại popup của Báo cáo kết quả CSKH tiềm năng), phân '
                       'trang, sắp theo thời gian họp.',
                  tacnhan=TN, dieukien='Dòng khách hàng có ngày ở cột Lần chăm sóc gần nhất.',
                  chinh='1. Người dùng bấm ngày ở cột Lần chăm sóc gần nhất.\n'
                        '2. Hệ thống mở popup “Lịch sử meeting với khách hàng”, tải meeting Hoàn thành của khách.\n'
                        '3. Người dùng bấm tên meeting (tab mới) hoặc icon Xem biên bản.',
                  phu='• Phạm vi meeting theo quyền của Báo cáo kết quả CSKH tiềm năng nên có thể ít hơn số meeting tính vào “Lần chăm '
                      'sóc gần nhất”.\n'
                      '• Meeting chưa lập biên bản → không có icon Xem biên bản.\n'
                      '• Không có meeting → “Chưa có meeting nào đã hoàn thành với khách hàng này”.',
                  dacbiet=None),
       layout=dict(menu=MENU, modal='Lịch sử meeting với khách hàng', shot=shot('07_lich_su_meeting'),
                   shot_caption='Popup Lịch sử meeting với khách hàng'),
       ui_kw=dict(required=False),
       ui=[('Đầu popup', 'Label', 'Hiển thị', '–', 'Theo dữ liệu', ['- “Lịch sử meeting với khách hàng”', '- “Khách hàng: <tên>”', '- Nút ×']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Chạy tiếp giữa các trang']),
           ('Cột Tên meeting', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Bấm tên → mở chi tiết meeting ở tab mới', '- Icon Xem biên bản dưới tên (khi có biên bản)']),
           ('Cột Thời gian họp', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', 'Theo dữ liệu',
            ['- “Từ …” / “Đến …”', '- Bấm tiêu đề → đảo chiều sắp']),
           ('Cột Người chủ trì', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Tên người chủ trì']),
           ('Cột Người liên hệ KH', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Trống → “—”']),
           ('Cột Nhu cầu', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- “Có” / “Không” (meeting có ghi nhu cầu)']),
           ('Phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '20 dòng / trang', ['- “Hiển thị a–b / N meeting”'])],
       ev=[('Bấm ngày Lần chăm sóc gần nhất', 'Click', 'Before:\n– Dòng khách hàng có ngày.\nDuring:\n– Tải meeting Hoàn thành.\n'
            'After:\n– Mở popup.'),
           ('Bấm tên meeting', 'Click', 'Before:\n– Có quyền xem meeting.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Mở tab mới.'),
           ('Bấm icon Xem biên bản', 'Click', 'Before:\n– Có biên bản.\nDuring:\n– Dựng bản in.\nAfter:\n– Popup xem trước biên bản.'),
           ('Bấm × / Esc', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Đóng, báo cáo giữ nguyên.')])
d.p('2.7.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “khách hàng này được chăm sóc đều đặn không”: các lần gặp đã hoàn thành theo thời gian, ai chủ trì, gặp ai, lần nào thu '
    'được nhu cầu — bổ sung cho con số “N ngày”.',
    'Dùng lại nguyên popup của Báo cáo kết quả CSKH tiềm năng để 2 báo cáo hiển thị lịch sử giống nhau; đóng là về đúng dòng đang xem.',
    'Khớp số: meeting mới nhất thường trùng ngày ở cột Lần chăm sóc gần nhất (dev: 24/10/2026 = 24/10/2026); popup lọc theo quyền của '
    'báo cáo kia nên có thể ít hơn (BR-08) — chủ đích.',
    'Người dùng mở meeting ở tab mới hoặc xem biên bản. Mỗi lần mở tải lại theo khách vừa bấm.',
])
k += 1
d.p('2.7.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ngày ở cột Lần chăm sóc gần nhất (dòng khách hàng)', 'Meeting Hoàn thành của khách', 'Lịch sử meeting với khách hàng · '
     'Khách hàng: <tên>', 'Không có ô lọc'),
])

# ------------------------------------------------------------ 2.8
fr(8, 'In danh sách', usecase=('FR-08', 'In danh sách', 'io', A_QL),
   rule=('- Quy tắc In và Báo cáo.', 'list'),
   intro=dict(ten='In báo cáo / In danh sách (xem trước rồi in)',
              mota='Nút In danh sách ở đầu khối lọc mở cửa sổ “In báo cáo”: chọn 1 trong 2 bản in (In bảng theo dõi — đúng bảng, đủ '
                   'mọi cấp, kèm dòng TỔNG; In danh sách chi tiết — mỗi nhu cầu / dự án 1 dòng) và chọn cột in, rồi xem trước bản in A4 '
                   'ngang. Nút In danh sách ở chân popup danh sách chi tiết mở cửa sổ “In danh sách” chỉ chọn cột, in đúng tập của popup.',
              tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải xong.',
              chinh='1. Người dùng bấm In danh sách.\n'
                    '2. Hệ thống mở cửa sổ “In báo cáo”: chọn sẵn In bảng theo dõi, tích sẵn mọi cột.\n'
                    '3. Người dùng chọn bản in, tích / bỏ cột, bấm In.\n'
                    '4. Hệ thống lấy TOÀN BỘ dữ liệu theo bộ lọc của báo cáo đang hiển thị (không theo trang, không theo cấp đang bung).\n'
                    '5. Popup xem trước hiện bản in; bấm In để mở hộp thoại in của trình duyệt.',
              phu='• Bỏ hết cột rồi bấm In → chữ đỏ ' + M_NOCOL + ', không đóng cửa sổ.\n'
                  '• Vượt 2,000 dòng (nhu cầu + dự án) → không in, popup xem trước hiện ' + M_LIMIT + '\n'
                  '• Không có dòng nào → ' + M_NOPRINT + '.\n'
                  '• Báo cáo chưa tải xong → ' + M_NOTLOADED + '\n'
                  '• Bấm Hủy / × → đóng, không in.',
              dacbiet='Bản in có letterhead công ty đang đăng nhập, tiêu đề, dòng điều kiện (“Đang theo dõi tại …” + các ô đang lọc), dòng '
                      'TỔNG / tổng cộng và Ngày in. STT và cột Phòng / Bộ phận / Sales / Khách hàng / Nội dung (bản bảng) hoặc STT (bản '
                      'danh sách) luôn được in.'),
   layout=dict(menu=MENU + ' => In danh sách', shot=shot('08_in_chon_che_do'), shot_caption='Cửa sổ In báo cáo — In bảng theo dõi',
               note='Modal In báo cáo được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.',
               extra=[(shot('09_ban_in_bang'), 'Xem trước In bảng theo dõi'),
                      (shot('08b_in_chi_tiet_chon_cot'), 'Chọn In danh sách chi tiết: danh sách cột đổi theo'),
                      (shot('10_ban_in_chi_tiet'), 'Xem trước In danh sách chi tiết'),
                      (shot('10b_in_popup_chon_cot'), 'Cửa sổ In danh sách mở từ popup danh sách chi tiết (chỉ chọn cột)'),
                      (shot('10c_ban_in_popup'), 'Xem trước bản in của popup: tiêu đề theo con số đã bấm')]),
   ui=[('Nút In danh sách (đầu khối lọc)', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mở cửa sổ “In báo cáo”']),
       ('Bản in', 'Radio', 'Enable', 'Danh sách 2 giá trị', 'Có', 'In bảng theo dõi',
        ['- In bảng theo dõi: “Đúng bảng đang xem, đủ mọi cấp, kèm dòng TỔNG.”',
         '- In danh sách chi tiết: “Từng nhu cầu / dự án một dòng.”', '- Chỉ có ở cửa sổ mở từ màn chính']),
       ('Chọn cột in', 'Checkbox', 'Enable', 'Danh sách cột', 'Có', 'Tích hết',
        ['- Bảng theo dõi: Loại, Trạng thái, Giá trị nhu cầu (VND), Ngân sách dự kiến (VND), Mốc thời gian, Hạn theo dõi, Lần chăm sóc '
         'gần nhất, Nguồn', '- Danh sách chi tiết / popup: Loại, Nội dung, Khách hàng, Khu vực kinh doanh, Sales phụ trách, Trạng thái, '
         'Giá trị dự kiến (VND), Mốc thời gian, Hạn theo dõi, Nguồn',
         '- Icon ⓘ: “Cột STT và Phòng / Bộ phận / Sales / Khách hàng / Nội dung luôn được in.” (bảng) / “Cột STT luôn được in.”',
         '- Ô Chọn tất cả: bán chọn khi tích 1 phần', '- Bỏ hết → ' + M_NOCOL]),
       ('Nút In / Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- In: dựng bản xem trước', '- Hủy: đóng cửa sổ']),
       ('Bản in bảng theo dõi', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Tiêu đề “BÁO CÁO TỔNG HỢP CHĂM SÓC KHÁCH HÀNG TIỀM NĂNG”', '- Dòng TỔNG, Phòng (I), Bộ phận, Sales, Khách hàng (kèm KVKD · '
         'Tỉnh/TP), nhu cầu / dự án', '- Cột Loại dòng cha: “a nhu cầu · b dự án”']),
       ('Bản in danh sách chi tiết', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Tiêu đề theo con số: “DANH SÁCH NHU CẦU VÀ DỰ ÁN TKT ĐANG THEO DÕI” (màn chính), “DANH SÁCH NHU CẦU ĐANG THEO DÕI”, '
         '“DANH SÁCH NHU CẦU SẮP HẾT HẠN THEO DÕI”, “DANH SÁCH DỰ ÁN TKT ĐANG TRIỂN KHAI”, “DANH SÁCH DỰ ÁN TKT: <TIẾN TRÌNH>”',
         '- Dòng phạm vi (tiêu đề popup) khi in từ popup', '- Dòng tổng “a nhu cầu · b dự án TKT · Tổng giá trị dự kiến: x VND”']),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_LIMIT, '- ' + M_NOPRINT, '- ' + M_NOTLOADED])],
   ev=[('Bấm In danh sách (đầu khối lọc)', 'Click', 'Before:\n– Báo cáo chưa tải xong → ' + M_NOTLOADED + ' và dừng.\n'
        'During:\n– Không gọi máy chủ.\nAfter:\n– Mở cửa sổ In báo cáo.'),
       ('Bấm In trong cửa sổ', 'Click',
        'Before:\n– Ít nhất 1 cột được tích; không → ' + M_NOCOL + '.\n'
        'During:\n– Máy chủ áp quyền, lấy toàn bộ dữ liệu theo bộ lọc đang hiển thị (+ phạm vi, ô lọc, ô tìm, cột sắp của popup nếu in '
        'từ popup); vượt 2,000 dòng → chỉ trả thông báo.\nAfter:\n– Mở popup xem trước; bấm In → hộp thoại in.'),
       ('Bấm In danh sách ở chân popup', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Gửi kèm các cột của popup.\n'
        'After:\n– Mở cửa sổ “In danh sách” chỉ chọn cột.'),
       ('Bấm Hủy / ×', 'Click', 'Before:\n– Không hỏi.\nDuring:\n– Không in.\nAfter:\n– Đóng cửa sổ.')])

# ------------------------------------------------------------ 2.9
fr(9, 'Xuất Excel', usecase=('FR-09', 'Xuất Excel', 'io', A_QL),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(ten='Xuất báo cáo / danh sách chi tiết ra Excel',
              mota='Nút Xuất Excel ở đầu khối lọc tải file bảng theo dõi đủ mọi cấp; nút Xuất Excel danh sách ở chân popup tải file danh '
                   'sách chi tiết đúng tập của popup. Không có bước chọn cột; lấy toàn bộ dữ liệu, không theo trang.',
              tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải xong.',
              chinh='1. Người dùng bấm Xuất Excel.\n'
                    '2. Hệ thống dựng file theo bộ lọc của báo cáo đang hiển thị, đủ mọi cấp.\n'
                    '3. Trình duyệt tải file “' + FILE1 + '”.',
              phu='• Bấm Xuất Excel danh sách ở popup → tải “' + FILE2 + '” (12 cột, dòng phạm vi, dòng điều kiện, dòng TỔNG cuối).\n'
                  '• Báo cáo chưa tải xong → ' + M_NOTLOADED + '\n'
                  '• Lỗi khi tạo đường tải → ' + M_XLS + '.',
              dacbiet='Không giới hạn số dòng. Ô tiền là số thật, dấu phẩy ngăn nghìn. Đầu file có logo công ty, tiêu đề, dòng “Đang theo '
                      'dõi tại <ngày giờ>”.'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('01_bao_cao'), shot_caption='Nút Xuất Excel ở đầu khối Bộ lọc',
               extra=[(shot('05_popup_chi_tiet'), 'Nút Xuất Excel danh sách ở chân popup danh sách chi tiết')]),
   ui=[('Nút Xuất Excel (đầu khối lọc)', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải file bảng theo dõi']),
       ('Nút Xuất Excel danh sách (popup)', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải file danh sách chi tiết']),
       ('File bảng theo dõi', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Tiêu đề “BÁO CÁO TỔNG HỢP CHĂM SÓC KHÁCH HÀNG TIỀM NĂNG”', '- 10 cột như bảng', '- Dòng TỔNG, Phòng, Bộ phận, Sales, Khách '
         'hàng (kèm KVKD · Tỉnh/TP), nhu cầu / dự án', '- Cột Loại dòng cha: “a nhu cầu · b dự án”']),
       ('File danh sách chi tiết', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- STT, Loại, Nội dung, Khách hàng, Tỉnh/TP, Khu vực kinh doanh, Sales phụ trách, Trạng thái, Giá trị dự kiến (VND), Mốc thời '
         'gian, Hạn theo dõi, Nguồn', '- Tiêu đề theo con số đã bấm, dòng TỔNG cuối bảng']),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTLOADED, '- ' + M_XLS])],
   ev=[('Bấm Xuất Excel', 'Click', 'Before:\n– Báo cáo chưa tải xong → ' + M_NOTLOADED + ' và dừng.\n'
        'During:\n– Máy chủ áp quyền, dựng file toàn bộ dữ liệu theo bộ lọc đang hiển thị.\nAfter:\n– Trình duyệt tải “' + FILE1 + '”.'),
       ('Bấm Xuất Excel danh sách (popup)', 'Click', 'Before:\n– Popup đang mở.\n'
        'During:\n– Dựng file theo phạm vi + ô lọc / ô tìm / cột sắp của popup.\nAfter:\n– Tải “' + FILE2 + '”.')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của Báo cáo tổng hợp CSKH tiềm năng; không lặp lại các quy tắc đã có trong SRS quy '
           'tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Số liệu tại thời điểm xem', ['– Không có kỳ; mỗi lần mở / tải lại là ảnh chụp tại thời điểm đó (“Đang theo dõi tại”).'],
     ['Xem báo cáo', 'In danh sách', 'Xuất Excel']),
    ('BR-02', 'Nhu cầu được tính', ['– Trạng thái Đang theo dõi, meeting đã Hoàn thành.',
                                    '– Không tính nhu cầu đã lập dự án / đã đóng → không đếm trùng với dự án.'],
     ['Xem báo cáo', 'Danh sách chi tiết']),
    ('BR-03', 'Dự án được tính', ['– Tiến trình 2 → 9 (Thu thập thông tin dự án → Thực hiện hợp đồng).',
                                  '– Chỉ dự án con: bỏ dự án đánh dấu là dự án cha và dự án đang có dự án con trỏ tới.'],
     ['Xem báo cáo', 'Danh sách chi tiết']),
    ('BR-04', 'Sales phụ trách', ['– Nhu cầu: người nhận bàn giao; chưa bàn giao → người chủ trì meeting.', '– Dự án: Sales chủ trì.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc']),
    ('BR-05', 'Tổ chức theo nơi Sales đang làm việc', [
        '– Phòng / bộ phận / công ty theo hồ sơ hiện tại của Sales; Sales chuyển phòng thì việc đi theo Sales.',
        '– Không có Sales / Sales không còn hồ sơ → nhóm “Chưa xác định phòng ▸ Chưa xác định Sales” cuối bảng.',
        '– Phòng có chia bộ phận → thêm cấp Bộ phận; Sales chưa gán bộ phận → “Không thuộc bộ phận” cuối phòng.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc']),
    ('BR-06', 'Phạm vi dữ liệu theo quyền', [
        '– Tổng công ty: mọi công ty, chọn được Công ty. Công ty: Sales ở công ty hiện tại + việc của mình. Phòng ban: Sales thuộc phòng '
        'được phân công quản lý + việc của mình. Không quyền: việc của mình.',
        '– Mức cao nhất thắng; không ngoại lệ Super admin; công ty không được phép phạm vi Tổng công ty thì hạ về Công ty.',
        '– Popup, bản in, Excel cùng phạm vi với màn.'], ['Mọi chức năng']),
    ('BR-07', 'Hạn theo dõi và Sắp hết hạn', [
        '– Hạn = ngày hoàn thành meeting + N ngày (thời gian hiệu lực của Lĩnh vực lấy tại lúc tạo nhu cầu); N = 0 → không có hạn.',
        '– Sắp hết hạn khi N > M > 0 và hôm nay ≥ hạn − M; M = “Cảnh báo trước khi đóng nhu cầu” của công ty sở hữu meeting, chưa cấu '
        'hình = 3. Cùng luật với lệnh tự đóng nhu cầu.'], ['Xem báo cáo', 'Tìm kiếm và lọc', 'Danh sách chi tiết']),
    ('BR-08', 'Lần chăm sóc gần nhất', [
        '– Meeting Hoàn thành mới nhất với khách hàng, mọi người chủ trì, mọi loại meeting.',
        '– Popup lịch sử dùng lại của Báo cáo kết quả CSKH tiềm năng nên phạm vi meeting theo quyền của báo cáo đó.'],
     ['Xem báo cáo', 'Lịch sử meeting']),
    ('BR-09', 'Hai cột tiền tách riêng', [
        '– Giá trị nhu cầu chỉ cộng nhu cầu; Ngân sách dự kiến chỉ cộng dự án; không cộng lẫn.',
        '– Popup gộp 2 loại vào cột Giá trị dự kiến; tổng đầu popup cộng cả hai.'], ['Xem báo cáo', 'Danh sách chi tiết']),
    ('BR-10', 'Khớp số và ẩn chỉ tiêu 0', [
        '– Tóm tắt, khối tổng hợp, dòng TỔNG, popup, bản in, Excel tính từ cùng một tập.',
        '– Ô Sắp hết hạn và ô tiến trình bằng 0 thì ẩn; ô tổng của khối luôn hiện. Số 0 không bấm được.'], ['Xem báo cáo']),
    ('BR-11', 'Xem chi tiết meeting từ báo cáo', [
        '– Ngoài quy tắc xem meeting sẵn có: V1 xem mọi meeting có nhu cầu; V2 khi Sales của nhu cầu ở công ty hiện tại; V3 khi Sales '
        'thuộc phòng được quản lý. Meeting không có nhu cầu: giữ quy tắc cũ.'], ['Xem chi tiết meeting']),
    ('BR-12', 'Quy tắc ô lọc', [
        '– Đổi Công ty xoá Phòng ban, Bộ phận, Sales; đổi Phòng ban xoá Bộ phận, Sales; đổi Bộ phận xoá Sales.',
        '– Loại = Nhu cầu xoá Tiến trình; Loại = Dự án TKT xoá Hạn theo dõi. Tiến trình chỉ áp dự án, Hạn chỉ áp nhu cầu.',
        '– Lĩnh vực của dự án = lĩnh vực nhu cầu gốc. Lọc Tỉnh/TP, KVKD loại dòng không gắn khách hàng.'], ['Tìm kiếm và lọc']),
    ('BR-13', 'In và Excel lấy toàn bộ dữ liệu', [
        '– Theo bộ lọc của báo cáo ĐANG HIỂN THỊ, đủ mọi phòng / cấp bất kể cấp đang bung; từ popup thì theo phạm vi + ô lọc / ô tìm / '
        'cột sắp của popup.',
        '– Bản in A4 ngang, tối đa 2,000 dòng; Excel không giới hạn. Letterhead theo công ty đang đăng nhập.'],
     ['In danh sách', 'Xuất Excel']),
    ('BR-14', 'Chỉ đọc', ['– Màn không tạo / sửa / xóa dữ liệu, không có lịch sử thay đổi; số liệu đổi theo các màn ở Phần 5.'],
     ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Báo cáo chỉ đọc, không ghi dữ liệu và không màn nào khác mở sang báo cáo này. Các màn dưới đây sinh ra nhu cầu / dự án mà báo cáo '
    'đếm, cung cấp danh mục cho ô lọc, quyết định cách gom cây / phạm vi, hoặc được mở từ báo cáo.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (biên bản meeting Họp tìm hiểu & giới thiệu sản phẩm ghi nhu cầu làm dự án; meeting Hoàn thành → '
                     'Lần chăm sóc gần nhất; mã meeting ở cột Nguồn mở panel chi tiết)', 'Meeting -> Tổng hợp meeting'),
    ('2', 'Meeting', 'Nhu cầu khách hàng (bàn giao nhu cầu → Sales phụ trách; trạng thái Đang theo dõi; cùng luật hạn / sắp hết hạn)',
     'Meeting -> Nhu cầu khách hàng'),
    ('3', 'CSKH trước bán', 'Dự án TKT (tiến trình, Sales chủ trì, Ngân sách dự kiến, ngày KH cần giải pháp, dự án cha / con; mã dự án mở '
                            'màn chi tiết ở tab mới)', 'CSKH trước bán -> Dự án TKT'),
    ('4', 'CSKH trước bán', 'Báo cáo kết quả CSKH tiềm năng (popup Lịch sử meeting với khách hàng dùng chung)',
     'CSKH trước bán -> Báo cáo thị trường'),
    ('5', 'Danh mục dùng chung', 'Lĩnh vực Công ty kinh doanh (ô Lĩnh vực; thời gian hiệu lực nhu cầu N ngày → Hạn theo dõi)',
     'Danh mục dùng chung -> Catalog kinh doanh'),
    ('6', 'Danh mục dùng chung', 'Khách hàng (tên, mã, phường/xã, Tỉnh/TP của khách)', 'Danh mục dùng chung -> Đối tác'),
    ('7', 'Danh mục dùng chung', 'Tỉnh/TP, Phường/xã, Khu vực kinh doanh (ô Tỉnh/TP, Khu vực kinh doanh; KVKD · Tỉnh/TP của dòng khách)',
     'Danh mục dùng chung -> Địa lý'),
    ('8', 'Công việc', 'Cấu hình chung — Cảnh báo trước khi đóng nhu cầu (M ngày → Sắp hết hạn theo dõi)', 'Công việc -> Thiết lập'),
    ('9', 'Thông tin nhân sự', 'Quản lý hồ sơ nhân sự (công ty / phòng ban / bộ phận hiện tại của Sales → gom cây, phạm vi)',
     'Thông tin nhân sự -> Hồ sơ nhân sự'),
    ('10', 'Thông tin nhân sự', 'Danh mục phòng ban, Danh mục bộ phận (phòng có chia bộ phận → cấp Bộ phận)',
     'Thông tin nhân sự -> Danh mục'),
    ('11', 'Quản trị hệ thống', 'Vai trò (gán quyền “' + PERM + '” kèm phạm vi Tổng công ty / Công ty / Phòng ban)',
     'Quản trị hệ thống -> Người dùng & phân quyền'),
], widths=[0.65, 1.3, 2.75, 1.8])

d.save()
print('Đã ghi', OUT)
