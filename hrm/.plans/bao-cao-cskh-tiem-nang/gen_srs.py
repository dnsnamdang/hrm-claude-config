# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo kết quả chăm sóc khách hàng tiềm năng" (CSKH trước bán › Báo cáo › Báo cáo thị trường) — form chuẩn + quy định
màn BÁO CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup, Các biến thể) + chuẩn 04/11 (Mục lục trang riêng căn giữa,
Phần 5 bảng 4 cột). Thay bản form cũ (nay là gen_srs_cu.py, 08/2026).

Chạy: python gen_srs.py  → SRS - Báo cáo kết quả chăm sóc khách hàng tiềm năng.docx
Khuôn chép: ../gop-db/hoat-dong-kho/gen_srs.py + ../gop-db/tong-hop-xuat-nhap-ton/gen_srs.py (chuẩn 04/11, Phần 5) và
  ../gop-db/bao-cao-tong-hop-cskh-tiem-nang/gen_srs.py (màn chị em: bảng popup, Mục đích thiết kế popup).
Nguồn đọc 01/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/assign/report/potential-customer-care/{index.vue, format.js, components/{CareSummaryBlocks, KpiBoxes, DrillNum, ShareBar,
      CareTrackingTable, DemandListModal, CustomerMeetingHistoryModal, PrintOptionsModal}.vue}, components/report/{V2BaseReportModal,
      ReportMeetingDetailDrawer}.vue, pages/assign/my-todo/components/calendar/WorkItemDetailDrawer.vue, components/V2BaseSmartFilterPanel.vue,
      components/V2BaseCompanyDepartmentFilter.vue, components/print/ReportPrintPreviewModal.vue, utils/mixins/{reportPrintPreviewMixin,
      reportDrillListMixin}.js, components/subsystem-menu/presale.js (nhóm "Báo cáo thị trường", mục "Báo cáo kết quả CSKH tiềm năng",
      KHÔNG khai codes → menu không gate).
  BE  Modules/Assign/{Routes/api.php (7 route GET, KHÔNG checkPermission), Http/Controllers/Api/V1/PotentialCustomerCareReportController.php,
      Services/Report/{PotentialCustomerCareService, PotentialCustomerCarePrintService}.php, Export/PotentialCustomerCare{,Demand}Export.php,
      Entities/Meeting/MeetingInvestmentDemand.php, Services/{CustomerDemandCloseService, ProspectiveProjectService}.php},
      app/Console/Commands/Assign/CloseExpiredCustomerDemandsCommand.php (#11377 — hạn T + N), app/Support/Permissions/Catalog/presale.php,
      resources/views/{exports,prints}/assign/potential_customer_care_*.blade.php.
  Tài liệu: design.md, plan.md (feature 08/2026, @dnsnamdang), gen_srs_cu.py.
Ảnh: ./kqcskh_shots — dev-hrm 01/12/2026, DNS Admin (Super admin, phạm vi Tổng công ty), kỳ mẫu "Năm nay" 01/01–31/12/2026
  (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt). Ảnh 09_drill_carried dùng kỳ "Quý này" để có nhu cầu kỳ trước + nút Tạo mới.
Đối soát dev 01/12 (chỉ GET): Năm nay Tổng nhu cầu 501 = 0 kỳ trước + 501 phát sinh = dòng tiêu đề 4 phần = số dòng popup (501);
  bị đóng 58 = 27 chuyển đổi + 31 đóng; KPI 27/501 = 5.4%, 27/58 = 46.6%, 31/58 = 53.4%; popup ô "Hết hạn, đã đóng" 31 dòng;
  dòng Lĩnh vực "Dịch vụ ô tô" 438 = popup 438 dòng, cột Chuyển đổi 24 = popup 24 dòng; chip "Dịch vụ ô tô" trong popup tổng → 438 / 501.
  Quý này 293 kỳ trước + 158 phát sinh = 451.
"""
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
HRM = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(HRM, '.claude', 'skills', 'srs-documenter', 'assets'))
sys.path.insert(0, os.path.join(HERE, '..', 'gop-db', 'phieu-theo-form-quoc-gia'))
from srs_docx_lib import SrsDoc  # noqa: E402

TEN = 'Báo cáo kết quả chăm sóc khách hàng tiềm năng'
SHOTS = os.path.join(HERE, 'kqcskh_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => Báo cáo kết quả CSKH tiềm năng'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo kết quả chăm sóc khách hàng tiềm năng.'
XLS_ERR = '“Lỗi khi xuất Excel”'
FILE1 = 'bao-cao-ket-qua-cham-soc-khach-hang-tiem-nang.xlsx'
FILE2 = 'danh-sach-nhu-cau-khach-hang-tiem-nang.xlsx'
EMPTY_POP = '“Không có nhu cầu nào khớp bộ lọc.”'

# ---------------------------------------------------------------- chữ icon ⓘ (nguyên văn FE, phần số ghép động ghi <…>)
TIP_PURPOSE = ('MỤC ĐÍCH BÁO CÁO • Tổng hợp được các nhu cầu KH mà nhân viên thu thập trong kỳ, bao gồm: + Nhu cầu mới phát sinh trong '
               'kỳ này + Nhu cầu thu thập được từ kỳ trước nhưng chưa đóng • Theo dõi được tỷ lệ chuyển đổi thành công NHU CẦU thành '
               'dự án TKT • Theo dõi tỷ lệ thất bại của NHÂN VIÊN khi nhu cầu bị đóng → Chi tiết theo thị trường / Lĩnh vực kinh doanh')
TIP_GOAL = ('MỤC TIÊU BÁO CÁO • Theo dõi kết quả chăm sóc các khách hàng có nhu cầu đầu tư dự án trong kỳ • Nguồn: biên bản meeting — '
            'khách trả lời CÓ ở câu "anh/chị có nhu cầu đầu tư không?" • Kỳ đang xem: <từ ngày> – <đến ngày>')
TIP_ALL = ('TỔNG NHU CẦU ĐANG CHĂM SÓC TRONG KỲ • Còn hiệu lực theo dõi (kỳ trước chuyển sang): <a> nhu cầu • Phát sinh trong kỳ này: '
           '<b> nhu cầu • Cộng: <a+b> nhu cầu · <tổng giá trị> đ • Bấm vào số để mở danh sách chi tiết')
TIP_CARRIED = ('NHU CẦU MANG SANG TỪ KỲ TRƯỚC • Meeting thu thập họp TRƯỚC ngày <ngày đầu kỳ> • Tới đầu kỳ vẫn CHƯA lập dự án TKT • '
               'Tới đầu kỳ vẫn CHƯA hết hạn theo dõi')
TIP_ARISEN = ('NHU CẦU MỚI GHI NHẬN TRONG KỲ • Xuất phát từ các meeting họp trong kỳ • Biên bản ghi khách trả lời CÓ ở câu "anh/chị có '
              'nhu cầu đầu tư không?" • Mỗi nhu cầu gắn với đúng 1 meeting thu thập')
TIP_CLOSED = ('NHU CẦU ĐÃ CHỐT XONG TRONG KỲ (không theo dõi tiếp) • Chuyển đổi thành dự án TKT: <c> nhu cầu • Hết hạn mà không thành '
              'dự án: <e> nhu cầu • Cộng: <c+e> nhu cầu · <tổng giá trị> đ • Bấm vào số để mở danh sách chi tiết')
TIP_CONV = 'CHĂM SÓC THÀNH CÔNG • Nhu cầu đã được lập thành Dự án TKT • Ngày lập dự án nằm trong kỳ đang xem'
TIP_EXP = ('CHĂM SÓC THẤT BẠI • Quá hạn theo dõi mà vẫn chưa lập được dự án TKT • Hạn theo dõi = ngày dự kiến triển khai ghi trên nhu '
           'cầu; hệ thống tự đóng bằng tác vụ chạy hằng ngày • Ngày đóng nằm trong kỳ <từ ngày> – <đến ngày>')
TIP_KPI1 = ('CÔNG THỨC • Nhu cầu chuyển đổi thành dự án ÷ Tổng nhu cầu trong kỳ • Kết quả: <tử> / <mẫu> = <x>% • Gồm cả nhu cầu chưa '
            'đóng nên tỷ lệ thấp hơn 2 chỉ số bên cạnh')
TIP_KPI2 = ('CÔNG THỨC • Nhu cầu chuyển đổi thành dự án ÷ Tổng nhu cầu bị đóng trong kỳ • Kết quả: <tử> / <mẫu> = <x>% • Chỉ xét các '
            'nhu cầu đã chốt xong trong kỳ')
TIP_KPI3 = ('CÔNG THỨC • Nhu cầu không tiếp tục ÷ Tổng nhu cầu bị đóng trong kỳ • Kết quả: <tử> / <mẫu> = <x>% • Chỉ xét các nhu cầu '
            'đã chốt xong trong kỳ')
TIP_WON = ('CHUYỂN ĐỔI THÀNH CÔNG • Số nhu cầu LẬP ĐƯỢC dự án TKT trong kỳ • Ngày lập dự án nằm trong kỳ đang xem • Bấm vào số để mở '
           'danh sách chi tiết')
TIP_RATE = ('TỶ LỆ THÀNH CÔNG • Chuyển đổi thành công ÷ Số nhu cầu của chính dòng đó • Đo hiệu quả chăm sóc của từng lĩnh vực / thị '
            'trường / phòng ban • Dòng tiêu đề phần = tỷ lệ chuyển đổi chung của kỳ')
TIP_LOST = 'HẾT HẠN THEO DÕI • Số nhu cầu hết hạn theo dõi trong kỳ mà chưa lập được dự án TKT • Bấm vào số để mở danh sách chi tiết'
COMMON_SEC = ' • Tỷ trọng tính theo GIÁ TRỊ đầu tư dự kiến • Bấm số nhu cầu / giá trị để mở danh sách chi tiết'
TIP_SEC_FIELD = ('BỔ DỌC THEO LĨNH VỰC KD NỘI BỘ • Dòng cha: lĩnh vực công ty kinh doanh • Bấm mũi tên để bung cấp con: nhóm ngành'
                 + COMMON_SEC)
TIP_SEC_MARKET = ('BỔ DỌC THEO THỊ TRƯỜNG • Dòng cha: tỉnh / thành phố • Bấm mũi tên để bung cấp con: khu vực kinh doanh' + COMMON_SEC)
TIP_SEC_DEPT = ('BỔ DỌC THEO PHÒNG BAN • Dòng cha: phòng ban theo HỒ SƠ người kinh doanh chủ trì • Bấm mũi tên để bung: bộ phận ▸ nhân '
                'viên • Phòng ban không chia bộ phận thì bỏ cấp bộ phận; nhân viên chưa gán bộ phận nằm ở nhóm "Không thuộc bộ phận" '
                'cuối phòng' + COMMON_SEC)
TIP_SEC_CUST = ('BỔ DỌC THEO KHÁCH HÀNG • Dòng cha: khách hàng có nhu cầu trong kỳ • Bấm mũi tên để bung: phòng ban ▸ bộ phận ▸ nhân '
                'viên • Phòng ban / bộ phận lấy theo HỒ SƠ người chủ trì (giống phần "Theo phòng ban") • Phòng ban không ai thuộc bộ '
                'phận nào thì bỏ luôn cấp bộ phận' + COMMON_SEC)
HINT_PERIOD = ('Báo cáo lấy: (1) nhu cầu phát sinh trong kỳ — meeting họp trong kỳ có biên bản khách trả lời CÓ nhu cầu đầu tư; (2) '
               'nhu cầu phát sinh kỳ trước nhưng tới đầu kỳ vẫn chưa lập dự án TKT và chưa bị đóng.')
HINT_CRIT = ('Chọn cách bổ dọc tổng nhu cầu trong kỳ. Chọn Tất cả để xem đủ 3 tiêu chí; chọn 1 tiêu chí thì bảng chỉ hiện tiêu chí '
             'đó. Mỗi tiêu chí kèm khối lọc riêng.')
TIP_KPI_POP1 = ('CÔNG THỨC • Nhu cầu chuyển đổi thành dự án ÷ Tổng nhu cầu trong danh sách • Kết quả: <tử> / <mẫu> = <x>% • Tính trên '
                'đúng danh sách đang lọc trong popup')
TIP_KPI_POP2 = ('CÔNG THỨC • Nhu cầu chuyển đổi thành dự án ÷ Tổng nhu cầu bị đóng trong danh sách • Kết quả: <tử> / <mẫu> = <x>% • '
                'Chỉ xét các nhu cầu đã chốt xong trong kỳ')
TIP_KPI_POP3 = ('CÔNG THỨC • Nhu cầu không tiếp tục ÷ Tổng nhu cầu bị đóng trong danh sách • Kết quả: <tử> / <mẫu> = <x>% • Chỉ xét '
                'các nhu cầu đã chốt xong trong kỳ')

A1 = 'Quản lý kinh doanh'
A2 = 'Nhân viên kinh doanh'
TN = ('Người dùng có quyền thực hiện chức năng: mọi người dùng (màn không gắn quyền chặn); phạm vi dữ liệu theo quyền “Xem báo cáo '
      'kết quả chăm sóc khách hàng tiềm năng” mức Tổng công ty / Công ty / Phòng ban — không có quyền thì chỉ thấy nhu cầu từ meeting '
      'mình chủ trì hoặc tham dự (Phần 2).')
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung (SRS_Các quy tắc chung_VN_1.0), không thực hiện '
       'bước After.')
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Người dùng đang ở màn Báo cáo kết quả chăm sóc khách hàng tiềm năng, báo cáo đã nạp xong.')
DK_POP = DK + '\n3. Người dùng đã bấm một con số trên màn báo cáo và popup Danh sách nhu cầu chi tiết đang mở (mục 2.5).'

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/potential-customer-care', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_rail', 'Báo cáo thị trường': 'menu_nhom',
    'Báo cáo kết quả CSKH tiềm năng': 'menu_muc', 'Tìm kiếm nâng cao': 'btn_timkiemnangcao', 'Cài đặt bộ lọc': 'btn_caidatboloc',
    'Chọn cấp': 'o_capbung', 'Bấm số liệu': 'ic_drill', 'Tên meeting': 'link_meeting', 'Lịch sử meeting với khách hàng': 'btn_lichsu_kh',
    'Xem biên bản': 'btn_xembienban', 'Tạo mới': 'btn_taomoi_duan', 'In báo cáo': 'btn_inbaocao', 'In danh sách': 'btn_indanhsach',
    'Xuất Excel': 'btn_xuatexcel', 'Xuất Excel danh sách': 'btn_xuatexcel_ds',
}.items()})


def uc(code, name, group, actor):
    from formqg_lib import draw_usecase_qg
    png = os.path.join(UML, 'uc_%s.png' % code.replace('-', ''))
    draw_usecase_qg(png, actor, code, name, group)
    d.figure(png, 'Biểu đồ Use Case — %s %s' % (code, name), width_in=6.2)


def fr(no, title, intro, layout, ui, ev, ui_kw=None, usecase=None, rule=None, extra=None):
    """Một chức năng 2.x: (Biểu đồ Usecase) · Giới thiệu · Layout · Mô tả giao diện · Event. Trả số mục con kế tiếp.
    UI_ADD[no] bổ sung dòng giao diện, EV_OVER[no] thay bảng event (bản chi tiết Before / During / After)."""
    ui = list(ui) + UI_ADD.get(no, [])
    ev = EV_OVER.get(no, ev)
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
    d.layout(**layout)
    for img, cap in (extra or []):
        d.figure(img, cap, width_in=6.2)
    k += 1
    assert ui and ev, 'Thiếu bảng giao diện / event ở 2.%d' % no
    d.p('2.%d.%d Mô tả chi tiết giao diện' % (no, k))
    d.ui_table(ui, **(ui_kw or {}))
    k += 1
    d.p('2.%d.%d Danh sách event và xử lý event' % (no, k))
    d.event_table(ev)
    return k + 1


# ============================================================== BỔ SUNG CHI TIẾT (BRIEF_SRS_DETAIL: ui ≥ 11, ev ≥ 4, evch ≥ 800)
NOQ = '– Màn không gắn quyền chặn: không có thông báo “không có quyền”; dữ liệu đã giới hạn theo phạm vi quyền (Phần 2).'
UI_ADD = {
    3: [
        ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Góc phải tiêu đề; giống nút Đóng.'),
        ('Mục Kỳ báo cáo', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích', ['- Ô lọc Kỳ báo cáo', '- Bỏ tích → ẩn ô, xoá giá trị']),
        ('Mục Tiêu chí theo dõi', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích',
         ['- Ô lọc Tiêu chí theo dõi', '- Bỏ tích → ẩn ô; báo cáo vẫn dựng theo giá trị mặc định Tất cả']),
        ('Mục Công ty, Phòng ban, Bộ phận, Nhân viên', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích',
         ['- 1 mục cho cả khối ô tổ chức (tiêu chí Tất cả / Phòng ban)', '- Bỏ tích → ẩn cả 4 ô và xoá 4 giá trị lọc']),
        ('Thông báo kết quả lưu', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
         ['- Thành công: “Cập nhật thành công”', '- Thất bại: “Thao tác thất bại”']),
    ],
    4: [
        ('Dòng tiêu đề phần', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
         ['- Không có mũi tên, không bị ảnh hưởng bởi ô chọn cấp', '- Luôn mang số của cả phần']),
        ('Dòng cấp 1', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
         ['- Lĩnh vực / Tỉnh / Phòng ban / Khách hàng tuỳ phần', '- STT 1, 2, 3…', '- Luôn hiện']),
        ('Dòng cấp 2', 'Table/Grid', 'Read-only', '–', 'Ẩn',
         ['- Nhóm ngành / Khu vực kinh doanh / Bộ phận (hoặc Nhân viên khi phòng không chia bộ phận) / Phòng ban chủ trì',
          '- STT 1.1…; thụt lề 34px', '- Hiện khi cấp chọn ≥ 2 hoặc bấm mũi tên dòng cha']),
        ('Dòng cấp 3', 'Table/Grid', 'Read-only', '–', 'Ẩn',
         ['- Nhân viên chủ trì (phần III) / Bộ phận (phần IV)', '- STT 1.1.1…; thụt lề 54px']),
        ('Dòng cấp 4', 'Table/Grid', 'Read-only', '–', 'Ẩn', ['- Chỉ phần IV: Nhân viên chủ trì', '- STT 1.1.1.1…; thụt lề 74px']),
        ('Nhóm “Không thuộc bộ phận”', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
         ['- Nhân viên chủ trì chưa gán bộ phận trong phòng có chia bộ phận', '- Luôn đứng cuối các bộ phận của phòng']),
        ('Nhóm “Chưa xác định khu vực”', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
         ['- Khách hàng chưa gán khu vực kinh doanh', '- Luôn đứng cuối các khu vực của tỉnh']),
        ('Thanh phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '20',
         ['- Đếm theo dòng cấp 1: bung thêm không đổi số trang', '- Trang đang xem dài ra theo số dòng con được bung']),
        ('Số liệu dòng con', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
         ['- Bấm số ở dòng con → popup mục 2.5 với nhu cầu giao mọi cấp cha (vd Nhân viên B dưới Khách hàng A)',
          '- Tỷ trọng giá trị tính trong nội bộ dòng cha']),
    ],
    6: [
        ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', ['- Góc trái đầu panel', '- Bấm → đóng panel']),
        ('Nền mờ ngoài panel', 'Label', 'Enable', '–', 'Hiển thị', '- Bấm ra ngoài panel → đóng panel.'),
        ('Khối Thông tin cuộc họp', 'Label', 'Read-only', '–', 'Theo dữ liệu',
         ['- Loại meeting, Hình thức, Địa điểm, Mục tiêu / Nội dung']),
        ('Khối Khách hàng và người liên hệ', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Tên khách hàng, người liên hệ.'),
        ('Khối Thành phần tham dự', 'Label', 'Read-only', '–', 'Theo dữ liệu',
         ['- Người chủ trì', '- Thành phần công ty', '- Thành phần khách hàng']),
        ('Khối Kết luận cuộc họp', 'Label', 'Read-only', '–', 'Theo dữ liệu',
         ['- Kết luận; Khảo sát nhu cầu khách hàng: Nhu cầu đầu tư Có / Không, Nhu cầu sửa chữa / bảo trì',
          '- Tổng mức đầu tư dự kiến + từng dòng nhu cầu (lĩnh vực, nhóm ngành, trạng thái, giá trị, ngày khánh thành)']),
        ('Trạng thái đang tải', 'Label', 'Hiển thị', '–', 'Ẩn', ['- Tiêu đề “Đang tải…”', '- Thân panel “Đang tải chi tiết…”']),
        ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- “Không tải được chi tiết”.'),
    ],
    7: [
        ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Góc phải tiêu đề; đóng popup.'),
        ('Icon Xem biên bản', 'Icon Button', 'Enable / Ẩn', '–', 'Theo dữ liệu',
         ['- Dưới tên meeting, rê chuột “Xem biên bản”', '- Chỉ hiện khi meeting đã lập biên bản', '- Bấm → mục 2.8']),
        ('Mũi tên sắp xếp', 'Icon Button', 'Enable', '–', 'Mũi tên lên',
         ['- Cạnh tiêu đề Thời gian họp', '- Lên: cũ → mới (mặc định); xuống: mới → cũ']),
        ('Trạng thái đang tải', 'Label', 'Hiển thị', '–', 'Ẩn', '- “Đang tải lịch sử meeting…”.'),
        ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', '- “Chưa có meeting nào đã hoàn thành với khách hàng này”.'),
    ],
    8: [
        ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng popup, panel / popup phía sau giữ nguyên.'),
        ('Tiêu đề biên bản', 'Label', 'Read-only', '–', 'Theo dữ liệu',
         ['- “BIÊN BẢN CUỘC HỌP (MEETING RECORD)”', '- “Số biên bản: <mã meeting>”, “Ngày lập biên bản: <ngày>”']),
        ('Mục I Thông tin cuộc họp', 'Label', 'Read-only', '–', 'Theo dữ liệu',
         ['- Tên meeting, Hình thức họp, Địa điểm, Dự án, Mục tiêu cuộc họp']),
        ('Mục II Thời gian', 'Label', 'Read-only', 'dd/mm/yyyy hh:mm:ss', 'Theo dữ liệu', '- Bắt đầu, Kết thúc.'),
        ('Mục III Thành phần tham gia', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
         ['- Phía công ty, Phía khách hàng: TT, Họ và tên, Chức vụ, Trạng thái tham dự, Chữ ký']),
        ('Mục IV Nội dung meeting', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
         ['- Khảo sát nhu cầu khách hàng: nhu cầu đầu tư, lĩnh vực / nhóm ngành quan tâm',
          '- Bảng STT, Lĩnh vực / Nhóm ngành, Mức đầu tư dự kiến (VNĐ), Thời gian khánh thành dự án (có dòng Tổng)']),
        ('Trạng thái đang tải', 'Label', 'Hiển thị', '–', 'Ẩn', '- “Đang tải dữ liệu in…”.'),
        ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn',
         ['- “Không có dữ liệu để in” khi máy chủ trả rỗng', '- “Không tải được dữ liệu in” khi lỗi (hoặc câu lỗi máy chủ trả)']),
    ],
    9: [
        ('Ô “—” ở cột Dự án TKT', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
         ['- Nhu cầu chưa có dự án nhưng không Đang theo dõi (Đóng), hoặc người dùng thiếu quyền']),
        ('Dòng Dự án TKT trong panel', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Mã dự án hoặc “Chưa tạo”.'),
        ('Tab mới form Thêm mới dự án TKT', 'Popup', 'Hiển thị', '–', '–', 'Hiển thị',
         ['- Mở bằng tab trình duyệt mới, không rời báo cáo', '- Mang sẵn mã khách, tên khách, mã nhu cầu trên đường dẫn']),
        ('Nút Lưu (form dự án)', 'Button', 'Enable', '–', '–', 'Hiển thị',
         ['- Thuộc màn Dự án TKT', '- Lưu thành công → nhu cầu Đã lập dự án TKT']),
        ('Tab chi tiết dự án', 'Popup', 'Hiển thị', '–', '–', 'Hiển thị', '- Mở từ mã dự án; màn quản lý dự án TKT.'),
        ('Nhãn Trạng thái sau khi gắn', 'Badge', 'Read-only', '–', '–', 'Theo dữ liệu',
         ['- “Đã lập dự án TKT” xanh lá + dòng “Đóng <ngày lưu dự án>”', '- Thấy khi nạp lại báo cáo / popup']),
    ],
    10: [
        ('Nút (x) popup chọn', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không in.'),
        ('Nút (x) xem trước', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup xem trước.'),
        ('Trạng thái đang tải', 'Label', 'Hiển thị', '–', '–', 'Ẩn', '- “Đang tải dữ liệu in…”; nút In khoá.'),
        ('Thông báo lỗi in', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
         ['- “Không có dữ liệu để in”', '- “Không tải được dữ liệu in” (hoặc câu lỗi máy chủ trả)']),
    ],
    11: [
        ('Tên file báo cáo', 'Label', 'Read-only', '.xlsx', '–', '–', '- ' + FILE1),
        ('Tên file danh sách', 'Label', 'Read-only', '.xlsx', '–', '–', '- ' + FILE2),
        ('Mục I. TỔNG HỢP KỲ', 'Table/Grid', 'Read-only', '–', '–', '–',
         ['- 6 chỉ tiêu: Tổng nhu cầu trong kỳ, Còn hiệu lực theo dõi, Phát sinh trong kỳ, Bị đóng trong kỳ, Chuyển đổi, Hết hạn',
          '- Cột Số nhu cầu, Giá trị dự kiến']),
        ('Mục II. KẾT QUẢ KPI', 'Table/Grid', 'Read-only', '–', '–', '–',
         ['- 3 KPI, cột Tỷ lệ (định dạng %), Tử số, Mẫu số']),
        ('Mục III. BẢNG THEO DÕI', 'Table/Grid', 'Read-only', '–', '–', '–',
         ['- Dòng tiêu đề phần in hoa, số La Mã', '- Dòng con đủ mọi cấp, STT 1.1…']),
        ('Cột Ngày đóng (file danh sách)', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', '–', '–', '- Trống khi Đang theo dõi.'),
    ],
}

EV_OVER = {
    2: [
        ('Bấm Tìm kiếm nâng cao', 'Click',
         'Before:\n– Bộ lọc có trên 3 ô (bộ lọc gọn không có nút).\nAfter:\n– Mở / đóng khối ô lọc; chữ nút đổi “Ẩn tìm kiếm nâng cao”; '
         'không nạp lại.'),
        ('Đổi Kỳ báo cáo', 'Change',
         'Before:\n– Chọn Tuỳ chỉnh → hiện ô Thời gian; chọn Tháng này / Quý này / Năm nay → ẩn ô Thời gian và xoá Từ ngày, Đến '
         'ngày.\nAfter:\n– Chưa nạp lại, chờ bấm Tìm kiếm (ngày Tuỳ chỉnh nhập ngược được đảo khi tính).'),
        ('Đổi Tiêu chí theo dõi', 'Change',
         'Before:\n– Xoá giá trị các ô lọc không thuộc tiêu chí mới (Lĩnh vực, Nhóm ngành / Tỉnh, Khu vực / Khách hàng / Công ty, '
         'Phòng ban, Bộ phận, Nhân viên).\nDuring:\n– Nạp lại báo cáo + danh mục ô lọc cùng phạm vi quyền.\n' + ERR + '\nAfter:\n– Bảng '
         'chỉ còn phần của tiêu chí (Tất cả: 4 phần), về trang 1, áp lại cấp đang chọn; khối ô lọc đổi theo tiêu chí.'),
        ('Đổi ô cha (Lĩnh vực, Tỉnh)', 'Change',
         'Before:\n– Xoá giá trị ô con (Nhóm ngành, Khu vực kinh doanh).\nAfter:\n– Ô con chỉ còn mục thuộc cha; chưa nạp lại.'),
        ('Chọn hoặc xoá Khách hàng', 'Change',
         'Before:\n– Gõ ≥ 2 ký tự để tìm theo tên / mã (tối đa 20 kết quả).\nDuring:\n– Nạp lại báo cáo ngay theo khách đã chọn.\n'
         'After:\n– Giữ nhãn “<mã> - <tên>” trong ô kể cả khi đổi kỳ / tải lại; bấm × → bỏ lọc khách, nạp lại.'),
        ('Bấm Tìm kiếm', 'Click',
         'Before:\n– ' + NOQ[2:] + '\n– Bỏ các ô trống khỏi điều kiện.\nDuring:\n– Lấy tập dữ liệu theo kỳ + phạm vi + bộ lọc; lọc Tỉnh / '
         'Khu vực áp sau khi xác định thị trường của khách.\n' + ERR + '\nAfter:\n– Cập nhật dòng tóm tắt, khối tổng hợp, KPI, bảng (trang 1); '
         'danh mục ô lọc theo kỳ mới.'),
        ('Bấm Xóa lọc', 'Click',
         'Before:\n– Có hoặc không có ô đang lọc.\nAfter:\n– Về mặc định (Tháng này, Tất cả, các ô trống, bỏ khách hàng đã chọn), nạp '
         'lại báo cáo.'),
    ],
    3: [
        ('Bấm Cài đặt bộ lọc', 'Click',
         'Before:\n– Chỉ hiện khi bộ lọc có trên 3 ô; không cần quyền riêng.\nAfter:\n– Mở cửa sổ với cấu hình đang lưu của người '
         'dùng; chưa lưu lần nào → đủ ô theo tiêu chí đang chọn, đúng thứ tự khai báo.'),
        ('Tích hoặc bỏ tích một ô', 'Change',
         'Before:\n– Thao tác trong cửa sổ.\nAfter:\n– Cập nhật danh sách tạm; khối ô lọc chưa đổi cho tới khi bấm Lưu.'),
        ('Kéo biểu tượng kéo thả', 'Drag', 'Before:\n– Kéo trong danh sách.\nAfter:\n– Đổi thứ tự tạm; chưa áp lên khối ô lọc.'),
        ('Bấm Lưu', 'Click',
         'Before:\n– Cấu hình lưu theo người dùng hiện tại, khoá theo màn báo cáo.\nDuring:\n– Gửi danh sách ô đang tích theo thứ tự.\n'
         '– Lưu không thành công → “Thao tác thất bại”.\n' + ERR + '\nAfter:\n– Hiển thị “Cập nhật thành công”, đóng cửa sổ, vẽ lại khối '
         'ô lọc; ô bị ẩn bị xoá giá trị lọc (không lọc ngầm).'),
        ('Bấm Khôi phục mặc định', 'Click',
         'Before:\n– Không hỏi xác nhận.\nAfter:\n– Danh sách về đủ ô, thứ tự khai báo ban đầu; chưa lưu.'),
        ('Bấm Đóng, (x) hoặc click ra ngoài', 'Click',
         'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng cửa sổ, bỏ thay đổi chưa lưu; khối ô lọc giữ nguyên.'),
    ],
    4: [
        ('Chọn cấp trong ô chọn cấp', 'Change',
         'Before:\n– Cấp mới khác cấp đang chọn; danh sách cấp theo tiêu chí (Tất cả: Chỉ cấp 1 → Tất cả cấp).\nDuring:\n– Tính lại TỪ ĐẦU '
         'các dòng cần bung: mọi dòng có cấp con nằm trong cấp đã chọn; bỏ các dòng đã bung lẻ trước đó.\nAfter:\n– Vẽ lại bảng, '
         'giữ trang đang xem; không gọi lại máy chủ, số liệu không đổi.'),
        ('Bấm mũi tên đầu dòng', 'Click',
         'Before:\n– Dòng có cấp con.\nAfter:\n– Bung hoặc thu riêng dòng đó (thu dòng cha thì ẩn cả cháu); số trang không đổi.'),
        ('Bấm số ở dòng con', 'Click',
         'Before:\n– Số > 0.\nAfter:\n– Mở popup mục 2.5 với nhu cầu là giao của mọi cấp cha và dòng con (vd Nhân viên B dưới Khách hàng A '
         '= nhu cầu B chủ trì với khách A).'),
        ('Đổi bộ lọc hoặc tiêu chí', 'System',
         'Before:\n– Báo cáo vừa nạp lại.\nAfter:\n– Áp lại cấp đang chọn (kẹp về cấp lớn nhất của tiêu chí mới nếu vượt), về trang 1, '
         'đo lại thanh cuộn ngang phía trên.'),
        ('Đổi trang', 'Click',
         'Before:\n– Đơn vị cắt trang là dòng cấp 1 kèm toàn bộ dòng con đang bung.\nAfter:\n– Hiện các khối của trang; dòng tiêu đề phần '
         'vẫn mang số cả phần dù phần bị chia sang nhiều trang.'),
    ],
    5: None,  # giữ bảng event gốc, bổ sung Before ở dưới
    6: [
        ('Bấm tên meeting', 'Click',
         'Before:\n– Dòng nhu cầu có meeting; giữ dòng đã bấm để dựng khối Nhu cầu thu thập được.\nDuring:\n– Tải chi tiết meeting; máy chủ '
         'cho xem nếu người dùng chủ trì / tham dự hoặc meeting nằm trong phạm vi quyền báo cáo.\n– Lỗi / không có quyền → “Không tải '
         'được chi tiết”.\nAfter:\n– Panel trượt ra đè lên popup danh sách, popup giữ nguyên phía sau.'),
        ('Bấm Xem biên bản', 'Click',
         'Before:\n– Nút chỉ hiện khi meeting đã lập biên bản.\nAfter:\n– Mở popup Xem biên bản cuộc họp (mục 2.8) đè lên panel.'),
        ('Bấm Xem chi tiết', 'Click',
         'Before:\n– Panel đã tải xong.\nAfter:\n– Mở màn chi tiết meeting ở tab mới; panel và báo cáo giữ nguyên.'),
        ('Bấm Tạo dự án TKT', 'Click',
         'Before:\n– Nút chỉ hiện khi có quyền Xem danh sách dự án tiền khả thi, nhu cầu Đang theo dõi, chưa có dự án.\nAfter:\n– Mở '
         'form Thêm mới dự án TKT ở tab mới (mục 2.9).'),
        ('Bấm Sửa', 'Click',
         'Before:\n– Nút chỉ hiện khi máy chủ cho phép sửa meeting.\nAfter:\n– Chuyển trang hiện tại sang màn sửa meeting (rời báo cáo).'),
        ('Bấm (x) hoặc nền mờ', 'Click',
         'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng panel; popup danh sách hiện lại đúng trang, bộ lọc.'),
    ],
    7: [
        ('Bấm icon lịch sử ở cột Khách hàng', 'Click',
         'Before:\n– Dòng có khách hàng; xoá dữ liệu khách xem trước, về trang 1, chiều cũ → mới.\nDuring:\n– Lấy meeting Hoàn thành '
         '(mọi loại) của khách trong phạm vi quyền báo cáo, 20 dòng/trang.\nAfter:\n– Hiện popup đè lên popup danh sách; rỗng → “Chưa có '
         'meeting nào đã hoàn thành với khách hàng này”.'),
        ('Bấm tiêu đề Thời gian họp', 'Click',
         'Before:\n– Sắp xếp làm ở máy chủ (cả danh sách, không chỉ trang đang xem).\nAfter:\n– Đảo chiều, về trang 1, tải lại; 2 meeting '
         'cùng giờ giữ thứ tự cố định.'),
        ('Bấm tên meeting', 'Click',
         'Before:\n– Link thật, mở được bằng chuột giữa / Ctrl.\nAfter:\n– Mở màn chi tiết meeting ở tab mới.'),
        ('Bấm icon Xem biên bản', 'Click', 'Before:\n– Meeting đã lập biên bản.\nAfter:\n– Mở popup mục 2.8.'),
        ('Lật trang hoặc đổi số dòng', 'Click',
         'Before:\n– Số dòng/trang 20, 50, 100 (tối đa 100).\nAfter:\n– Tải trang tương ứng từ máy chủ.'),
        ('Bấm (x) hoặc Esc', 'Click', 'Before:\n– Không hỏi xác nhận (popup chỉ đọc).\nAfter:\n– Đóng popup; popup danh sách nhu cầu '
         'giữ nguyên trang, bộ lọc; mở lại cho khách khác thì nạp mới, không hiện dữ liệu khách trước.'),
    ],
    8: [
        ('Bấm Xem biên bản', 'Click',
         'Before:\n– Meeting đã lập biên bản (nút chỉ hiện khi đó).\nDuring:\n– Tải bản in biên bản của meeting.\n– Rỗng → “Không có dữ '
         'liệu để in”; lỗi → “Không tải được dữ liệu in”.\nAfter:\n– Hiển thị bản xem trước A4 dọc.'),
        ('Bấm In', 'Click',
         'Before:\n– Bản xem trước đã tải xong (nút khoá khi đang tải).\nAfter:\n– Mở hộp thoại in của trình duyệt với đúng nội dung xem '
         'trước; không ghi lịch sử.'),
        ('Cuộn bản xem trước', 'System', 'Before:\n– Bản biên bản dài (nhiều thành phần tham gia, nhiều dòng nhu cầu).\nAfter:\n– Cuộn '
         'trong popup; tờ A4 dọc hiển thị đúng như khi in; các popup / panel phía sau không đổi.'),
        ('Mở lại biên bản meeting khác', 'System', 'Before:\n– Popup dùng chung cho mọi meeting.\nAfter:\n– Xoá nội dung cũ, hiện “Đang '
         'tải dữ liệu in…” rồi nạp biên bản của meeting mới; không lẫn nội dung meeting trước.'),
        ('Bấm (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng popup, panel / popup phía sau giữ nguyên.'),
    ],
    9: [
        ('Bấm Tạo mới ở cột Dự án TKT', 'Click',
         'Before:\n– Kiểm tra quyền Xem danh sách dự án tiền khả thi (không có → không có nút, không có thông báo).\n– Nhu cầu Đang theo '
         'dõi, chưa có dự án.\nDuring:\n– Mở tab mới form Thêm mới dự án TKT, mang mã khách, tên khách, mã nhu cầu (để ô Khách hàng không '
         'trống với người không có quyền xem khách hàng).\nAfter:\n– Tab báo cáo giữ nguyên popup, bộ lọc.'),
        ('Bấm Tạo dự án TKT ở panel', 'Click', 'Before:\n– Như nút Tạo mới.\nAfter:\n– Mở form như trên với nhu cầu của dòng đã bấm.'),
        ('Lưu dự án ở form dự án', 'Click',
         'Before:\n– Kiểm tra theo SRS màn Dự án TKT.\nDuring:\n– Nhu cầu đã gắn dự án khác → không chọn được.\n' + ERR + '\nAfter:\n– Nhu '
         'cầu chuyển Đã lập dự án TKT, ngày đóng = ngày lưu; ghi lịch sử nhu cầu “gắn dự án”.\n– Báo cáo đếm vào Chuyển đổi thành công '
         'của kỳ chứa ngày lưu (sau khi nạp lại).'),
        ('Bỏ hoặc đổi nhu cầu khi sửa dự án', 'Click',
         'Before:\n– Ở form Sửa dự án.\nAfter:\n– Nhu cầu cũ về Đang theo dõi, xoá ngày đóng và liên kết dự án; ghi lịch sử “bỏ gắn dự án”.'),
        ('Bấm mã dự án', 'Click',
         'Before:\n– Dòng đã có dự án.\nAfter:\n– Mở màn quản lý dự án TKT ở tab mới; màn đó tự kiểm quyền xem.'),
    ],
    10: [
        ('Bấm In báo cáo', 'Click',
         'Before:\n– ' + NOQ[2:] + '\nAfter:\n– Mở popup “In báo cáo”, lựa chọn về mặc định In bảng theo dõi.'),
        ('Chọn bản in', 'Change', 'Before:\n– 2 lựa chọn dạng radio.\nAfter:\n– Ghi nhận lựa chọn; chưa tải bản in.'),
        ('Bấm In ở popup chọn', 'Click',
         'Before:\n– Đóng popup chọn; lấy bộ lọc đang áp (bản danh sách luôn lấy mọi nhu cầu của kỳ, không theo ô số).\nDuring:\n– Máy '
         'chủ dựng bản in từ cùng số liệu màn hình; letterhead theo công ty người đăng nhập.\n– Rỗng → “Không có dữ liệu để in”; lỗi → '
         '“Không tải được dữ liệu in”.\nAfter:\n– Hiển thị popup xem trước A4 ngang.'),
        ('Bấm In danh sách ở popup 2.5', 'Click',
         'Before:\n– Lấy con số đã bấm + bộ lọc popup + tên chỉ tiêu.\nDuring:\n– Dựng bản in danh sách kèm KPI, phân bổ, dòng mô tả bộ lọc '
         'popup.\nAfter:\n– Hiển thị xem trước đè lên popup.'),
        ('Bấm In ở popup xem trước', 'Click',
         'Before:\n– Đã tải xong.\nAfter:\n– Mở hộp thoại in của trình duyệt; không ghi lịch sử.'),
        ('Bấm Hủy, (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng popup, không in.'),
    ],
    11: [
        ('Bấm Xuất Excel', 'Click',
         'Before:\n– ' + NOQ[2:] + '\n– Lấy bộ lọc đang áp (bỏ ô trống), gắn mã đăng nhập vào đường tải.\nDuring:\n– Máy chủ dựng file từ '
         'cùng số liệu màn hình: tiêu đề, dòng kỳ + bộ lọc, 3 mục.\n– Lỗi khi tạo đường tải → ' + XLS_ERR + '.\nAfter:\n– Trình duyệt tải '
         + FILE1 + '; không ghi lịch sử.'),
        ('Bấm Xuất Excel danh sách', 'Click',
         'Before:\n– Lấy con số đã bấm + bộ lọc popup.\nDuring:\n– Dựng file 18 cột cố định, mỗi nhu cầu 1 dòng.\n– Lỗi → ' + XLS_ERR + '.\n'
         'After:\n– Tải ' + FILE2 + '; popup giữ nguyên.'),
        ('Mở file Excel', 'System',
         'Before:\n– File tải xong.\nAfter:\n– Ô số là số thật có phân cách nghìn (cộng SUM được); tỷ lệ định dạng %, 1 chữ số thập phân.'),
        ('Tập rỗng', 'System',
         'Before:\n– Không có nhu cầu khớp.\nAfter:\n– Vẫn tải file: chỉ tiêu đề / dòng tiêu đề cột, các chỉ tiêu = 0.'),
    ],
}
EV_OVER = {k: v for k, v in EV_OVER.items() if v}

# ============================================================== TRANG ĐẦU
d.title_block(TEN)
d.doc.add_page_break()
d.h2('Mục lục')
d.doc.paragraphs[-1].alignment = 1
d.toc()

# ============================================================== PHẦN 1
d.h1('Phần 1. Giới thiệu')
d.h2('1 Mục đích')
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo kết quả chăm sóc khách hàng tiềm năng thuộc phân hệ CSKH trước bán (nhóm '
    'Báo cáo thị trường). Màn hình được thêm mới để theo dõi các NHU CẦU ĐẦU TƯ mà nhân viên kinh doanh thu thập qua meeting “Họp '
    'tìm hiểu & Giới thiệu sản phẩm” và kết quả chăm sóc chúng: chuyển đổi thành Dự án tiền khả thi (TKT) hay bị đóng. Tài liệu nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu khối tổng hợp của kỳ (nhu cầu kỳ trước còn hiệu lực, nhu cầu phát sinh trong kỳ, nhu cầu bị đóng trong kỳ), 3 '
    'hộp KPI tỷ lệ và bảng chi tiết báo cáo bổ dọc theo 4 tiêu chí: Lĩnh vực công ty kinh doanh / Nhóm ngành · Thị trường (Tỉnh / Khu vực '
    'kinh doanh) · Phòng ban / Bộ phận / Nhân viên chủ trì · Khách hàng.',
    'Ghi rõ cách hệ thống tính từng con số (mục “Cách lấy dữ liệu và giải thích chỉ tiêu”) và nội dung nguyên văn của mọi icon ⓘ, để '
    'người nghiệm thu đối soát được số trên ô tổng hợp = dòng tiêu đề từng phần = số dòng của popup danh sách chi tiết.',
    'Đặc tả các popup mở từ số liệu (Danh sách nhu cầu chi tiết, Chi tiết meeting, Lịch sử meeting với khách hàng, Xem biên bản) và các '
    'thao tác In, Xuất Excel, Tạo dự án TKT từ nhu cầu.',
])
d.p('Phạm vi chức năng (11 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo; Tìm kiếm và lọc; Cài đặt bộ lọc; Chọn cấp xem và bung / thu gọn dòng; Xem danh sách nhu cầu chi tiết (popup); Xem chi '
    'tiết meeting; Xem lịch sử meeting với khách hàng; Xem biên bản cuộc họp; Tạo / mở dự án TKT từ nhu cầu; In báo cáo; Xuất Excel.',
    'Màn CHỈ ĐỌC: không thêm, sửa, xóa dữ liệu nhu cầu. Việc gắn nhu cầu vào dự án làm ở form Dự án TKT; đóng nhu cầu do tác vụ tự động '
    'hằng ngày hoặc do Sales đóng tay ở màn nhu cầu (Phần 5).',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Ban lãnh đạo / Trưởng phòng xem tỷ lệ chuyển đổi nhu cầu thành dự án TKT và tỷ lệ thất bại trong kỳ, tách theo lĩnh vực, thị trường, '
    'phòng ban – nhân viên, khách hàng để biết nhóm nào chăm sóc tốt / kém.',
    'Nhân viên kinh doanh xem các nhu cầu mình thu thập còn đang theo dõi, mở meeting / lịch sử làm việc với khách và tạo dự án TKT kịp '
    'trước khi nhu cầu hết hạn.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Đơn vị dòng là 1 NHU CẦU (1 nhóm ngành khách quan tâm) ghi trên biên bản meeting loại “Họp tìm hiểu & Giới thiệu sản phẩm” đã Hoàn '
    'thành, khách trả lời CÓ nhu cầu đầu tư (BR-01).',
    'Mọi con số tính từ MỘT tập nhu cầu của kỳ sau khi áp phạm vi quyền và bộ lọc, nên khối tổng hợp, KPI, bảng, popup, bản in và Excel '
    'luôn khớp nhau (BR-02 … BR-05).',
    'Báo cáo luôn tính theo kỳ (mặc định Tháng này); không có lựa chọn “toàn bộ thời gian”.',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Nhu cầu', 'Một dòng nhu cầu đầu tư khách hàng nêu trong biên bản meeting: 1 Lĩnh vực công ty kinh doanh + 1 Nhóm ngành, kèm giá trị '
                'đầu tư dự kiến và thời gian dự kiến triển khai.'),
    ('Meeting thu thập', 'Meeting loại “Họp tìm hiểu & Giới thiệu sản phẩm”, trạng thái Hoàn thành, biên bản ghi khách trả lời CÓ ở câu '
                         '“anh/chị có nhu cầu đầu tư không?”. Ngày họp = ngày phát sinh nhu cầu.'),
    ('Dự án TKT', 'Dự án tiền khả thi — lập ở màn Dự án TKT; gắn đúng 1 nhu cầu.'),
    ('Trạng thái nhu cầu', '3 giá trị: Đang theo dõi (xanh dương) · Đã lập dự án TKT (xanh lá) · Đóng (xám).'),
    ('Ngày đóng', 'Ngày nhu cầu rời trạng thái Đang theo dõi: ngày gắn vào dự án TKT; hoặc ngày hết hạn T + N khi tác vụ tự động đóng; '
                  'hoặc ngày Sales bấm đóng tay.'),
    ('Hạn theo dõi (T + N)', 'T = lúc meeting thu thập chuyển Hoàn thành; N = “Thời gian hiệu lực nhu cầu (ngày)” khai ở Lĩnh vực công ty '
                             'kinh doanh. N = 0 → không tự đóng (#11377).'),
    ('Kỳ', 'Khoảng ngày đang xem: Tháng này / Quý này / Năm nay / Tuỳ chỉnh (Từ ngày – Đến ngày).'),
    ('Nhu cầu còn hiệu lực theo dõi (kỳ trước)', 'Meeting thu thập họp trước ngày đầu kỳ và tới đầu kỳ chưa đóng (chưa lập dự án, chưa '
                                                 'hết hạn).'),
    ('Nhu cầu phát sinh trong kỳ', 'Meeting thu thập có ngày họp nằm trong kỳ.'),
    ('Chuyển đổi thành công', 'Nhu cầu trạng thái Đã lập dự án TKT có ngày đóng trong kỳ.'),
    ('Hết hạn, đã đóng (Đóng)', 'Nhu cầu trạng thái Đóng có ngày đóng trong kỳ (tự động hết hạn hoặc đóng tay).'),
    ('Người chủ trì / Kinh doanh chủ trì', 'Nhân viên ở ô Người chủ trì của meeting; Phòng ban / Bộ phận trên báo cáo lấy theo HỒ SƠ '
                                           'nhân viên này.'),
    ('Thị trường / Khu vực kinh doanh', 'Tỉnh / thành phố và Khu vực kinh doanh của khách hàng; khách chưa gán → “Chưa xác định thị '
                                        'trường” / “Chưa xác định khu vực”.'),
    ('Bảng chi tiết báo cáo', 'Bảng nhiều cấp: mỗi tiêu chí là 1 phần (I, II, III, IV), dòng tiêu đề phần mang số tổng của cả phần.'),
    ('Popup drill', 'Popup Danh sách nhu cầu chi tiết mở khi bấm một con số.'),
    ('KPI', '3 tỷ lệ: Tỷ lệ chuyển đổi thành công · Thành công / tổng nhu cầu đóng · Thất bại / tổng nhu cầu đóng.'),
], widths=[1.9, 4.1])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Mục menu không gắn quyền (ai đăng nhập cũng thấy và mở được màn); các API của màn không chặn theo quyền ở cổng. Phạm vi dữ liệu do '
    'MỘT mã quyền Xem có 3 mức quyết định; không có mức nào thì vẫn xem được nhưng chỉ nhu cầu từ meeting của chính mình.')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('Q1', 'Xem báo cáo kết quả chăm sóc khách hàng tiềm năng (mã presale.bao_cao_ket_qua_cham_soc_khach_hang_tiem_nang.view, mức '
           'V1 / V2 / V3)', 'Mở rộng phạm vi dữ liệu theo mức (bảng dưới); hiện các ô lọc Công ty / Phòng ban / Bộ phận / Nhân viên theo mức; '
                            'panel chi tiết meeting mở được meeting trong phạm vi báo cáo.'),
    ('Q2', 'Xem danh sách dự án tiền khả thi (mã presale.danh_sach_du_an_tien_kha_thi.view, mức bất kỳ)',
     'Hiện nút “Tạo mới” ở cột Dự án TKT của popup và nút “Tạo dự án TKT” ở panel chi tiết meeting (nhu cầu Đang theo dõi, chưa có '
     'dự án).'),
    ('—', 'Không có quyền nào (mọi người dùng đã đăng nhập)', 'Vẫn mở màn, xem, lọc, bấm số, In, Xuất Excel — trong phạm vi meeting mình '
                                                             'chủ trì hoặc là thành viên.'),
], widths=[0.8, 2.4, 2.8])
d.p('Nhóm quyền quyết định phạm vi dữ liệu (các mức của mã Q1):')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', 'Q1 – Tổng công ty', 'Mọi nhu cầu của mọi công ty. Hiện đủ ô Công ty, Phòng ban, Bộ phận, Nhân viên.'),
    ('V2', 'Q1 – Công ty', 'Nhu cầu từ meeting thuộc công ty đang làm việc của người dùng + meeting người dùng chủ trì. Hiện ô Phòng ban, '
                           'Bộ phận, Nhân viên (trong công ty).'),
    ('V3', 'Q1 – Phòng ban', 'Nhu cầu từ meeting thuộc phòng ban / bộ phận người dùng quản lý + meeting người dùng chủ trì. Hiện ô Phòng '
                             'ban, Bộ phận, Nhân viên (các phòng mình quản lý).'),
    ('—', 'Không có mức nào', 'Chỉ nhu cầu từ meeting người dùng chủ trì hoặc là thành viên tham dự. Không hiện các ô lọc tổ chức.'),
], widths=[0.8, 1.7, 3.5])
d.p('Ghi chú: phạm vi quyền xét theo công ty / phòng ban ghi trên meeting (đơn vị của người tạo meeting), còn cột / ô lọc Phòng ban – Bộ '
    'phận trên báo cáo đọc theo hồ sơ người chủ trì (user chốt 07/10/2026).')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Q2', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo', '✅ toàn bộ', '✅ công ty', '✅ phòng ban', '—', '✅ meeting của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ + ô Công ty', '✅ (không ô Công ty)', '✅ (không ô Công ty)', '—', '✅ (không ô tổ chức)'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '—', '✅'),
    ('FR-04 Chọn cấp xem, bung / thu gọn', '✅', '✅', '✅', '—', '✅'),
    ('FR-05 Xem danh sách nhu cầu chi tiết', '✅', '✅', '✅', '—', '✅'),
    ('FR-06 Xem chi tiết meeting', '✅', '✅', '✅', '—', '✅ meeting của mình'),
    ('FR-07 Lịch sử meeting với khách hàng', '✅', '✅', '✅', '—', '✅ meeting của mình'),
    ('FR-08 Xem biên bản cuộc họp', '✅', '✅', '✅', '—', '✅'),
    ('FR-09 Tạo dự án TKT từ nhu cầu', '❌ nếu thiếu Q2', '❌ nếu thiếu Q2', '❌ nếu thiếu Q2', '✅', '❌'),
    ('FR-10 In báo cáo', '✅', '✅', '✅', '—', '✅'),
    ('FR-11 Xuất Excel', '✅', '✅', '✅', '—', '✅'),
], widths=[2.0, 0.8, 0.8, 0.8, 0.6, 1.0])
d.p('Q2 độc lập với V1–V3: người có Q2 mà không có Q1 vẫn thấy nút Tạo mới trên các nhu cầu trong phạm vi meeting của mình. Mở mã dự '
    'án TKT (FR-09) không cần Q2 trên báo cáo — màn chi tiết dự án tự kiểm quyền của nó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có Q1: không có thông báo chặn; báo cáo chỉ đếm nhu cầu từ meeting người dùng chủ trì / tham dự, có thể ra 0.',
    'Không có Q2: ẩn nút Tạo mới (popup) và Tạo dự án TKT (panel); ô Dự án TKT của nhu cầu chưa có dự án hiện “—”.',
    'Panel chi tiết meeting: người có Q1 xem được meeting trong phạm vi báo cáo; ngoài phạm vi thì panel báo “Không tải được chi tiết”.',
    'Chưa đăng nhập / phiên hết hạn → chuyển về màn đăng nhập (quy tắc chung).',
])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A1, [0, 1, 2, 3]), (A2, [0, 1, 2, 3])],
    [('FR-01', 'Xem báo cáo kết quả CSKH tiềm năng', 'view'),
     ('FR-09', 'Tạo dự án TKT từ nhu cầu', 'crud'),
     ('FR-10', 'In báo cáo', 'io'),
     ('FR-11', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc báo cáo', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp xem, bung / thu gọn dòng', 'view', 'extend', [0], None),
     ('FR-05', 'Xem danh sách nhu cầu chi tiết', 'view', 'extend', [0], None),
     ('FR-06', 'Xem chi tiết meeting', 'view', 'extend', [0], None),
     ('FR-07', 'Xem lịch sử meeting với khách hàng', 'view', 'extend', [0], None),
     ('FR-08', 'Xem biên bản cuộc họp', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo kết quả chăm sóc khách hàng tiềm năng')
d.p('FR-06, FR-07 mở từ popup Danh sách nhu cầu chi tiết (FR-05); FR-08 mở từ panel FR-06 hoặc popup FR-07. Sơ đồ gom các chức năng phụ '
    'về màn báo cáo chính.')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo kết quả chăm sóc khách hàng tiềm năng',
       rule=('- Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang.', 'list'),
       intro=dict(
           ten='Truy cập và xem báo cáo kết quả chăm sóc khách hàng tiềm năng',
           mota='Hiển thị số liệu của kỳ đang xem: dòng tóm tắt kỳ, 2 khối tổng hợp (Tổng nhu cầu trong kỳ · Tổng nhu cầu bị đóng trong '
                'kỳ), 3 hộp KPI và Bảng chi tiết báo cáo gồm các phần theo Tiêu chí theo dõi (mặc định Tất cả = 4 phần). Mọi con số > 0 '
                'bấm được để mở popup Danh sách nhu cầu chi tiết (mục 2.5).',
           tacnhan=TN,
           dieukien='1. Người dùng đăng nhập thành công.\n2. Người dùng vào màn từ menu phân hệ CSKH trước bán.',
           chinh='1. Người dùng vào màn theo đường dẫn ở mục Layout.\n'
                 '2. Hệ thống áp bộ lọc mặc định: Kỳ báo cáo = Tháng này, Tiêu chí theo dõi = Tất cả, các ô khác trống.\n'
                 '3. Hệ thống lấy tập nhu cầu của kỳ theo phạm vi quyền (Phần 2) và bộ lọc, tính khối tổng hợp, KPI và 4 phần của bảng '
                 'trong một lần (BR-02).\n'
                 '4. Hệ thống hiển thị dòng tóm tắt “Tổng hợp kỳ … · n nhu cầu · Tổng giá trị đầu tư dự kiến … đ”; khối tổng hợp + KPI '
                 'ở trạng thái THU GỌN.\n'
                 '5. Hệ thống hiển thị Bảng chi tiết báo cáo: mỗi phần 1 dòng tiêu đề (I, II, III, IV) + các dòng cấp 1, xếp theo giá '
                 'trị dự kiến giảm dần, 20 dòng cấp 1 / trang.\n'
                 '6. Người dùng bấm Mở rộng để xem 2 khối tổng hợp + 3 hộp KPI; rê chuột vào icon ⓘ để đọc giải thích.\n'
                 '7. Người dùng bấm một con số để mở popup Danh sách nhu cầu chi tiết (mục 2.5).',
           phu='• Kỳ không có nhu cầu nào → dòng tóm tắt “0 nhu cầu · … 0 đ”, bảng chỉ còn dòng tiêu đề cột (không có dòng nào, không '
               'có chữ thông báo rỗng — xem ghi chú Phần 4 BR-12).\n'
               '• Số bằng 0 → hiện chữ thường, không bấm được.\n'
               '• Máy chủ lỗi khi nạp → khối tổng hợp và bảng không hiện số liệu.\n'
               '• Người dùng không có quyền Q1 → chỉ đếm nhu cầu từ meeting mình chủ trì / tham dự.\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet=None),
       layout=dict(menu=MENU, shot=shot('01_main'), shot_caption='Màn báo cáo, kỳ Năm nay (khối tổng hợp thu gọn — mặc định)'),
       extra=[(shot('00_menu'), 'Vị trí mục menu: CSKH trước bán › Báo cáo › Báo cáo thị trường'),
              (shot('01b_summary'), 'Khối tổng hợp + 3 hộp KPI sau khi bấm Mở rộng'),
              (shot('01d_tip_all'), 'Icon ⓘ của khối Tổng nhu cầu trong kỳ'),
              (shot('01d_tip_expired'), 'Icon ⓘ của ô Hết hạn, đã đóng'),
              (shot('01e_empty'), 'Kỳ không có nhu cầu (Tuỳ chỉnh 01/01–31/12/2020)')],
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề màn hình', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- “Báo cáo kết quả chăm sóc khách hàng tiềm năng” trên thanh tiêu đề trang và tab trình duyệt']),
           ('Tiêu đề khối bộ lọc', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- “Bộ lọc báo cáo kết quả chăm sóc khách hàng tiềm năng”', '- Icon ⓘ: “' + TIP_PURPOSE + '”',
             '- Các ô lọc: mục 2.2']),
           ('Nút In báo cáo', 'Button', 'Enable', '–', 'Hiển thị', ['- Góc phải khối bộ lọc', '- Bấm → mở popup In báo cáo (mục 2.10)']),
           ('Nút Xuất Excel', 'Button', 'Enable', '–', 'Hiển thị', ['- Bấm → tải file Excel báo cáo (mục 2.11)']),
           ('Dòng tóm tắt kỳ', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- “Tổng hợp kỳ <từ ngày> – <đến ngày> · <n> nhu cầu · Tổng giá trị đầu tư dự kiến <tiền> đ”',
             '- n = số nhu cầu của ô Tổng nhu cầu trong kỳ', '- Luôn hiện, kể cả khi khối tổng hợp thu gọn',
             '- Icon ⓘ: “' + TIP_GOAL + '”']),
           ('Nút Mở rộng (Thu gọn)', 'Button', 'Enable', '–', 'Mở rộng',
            ['- Mặc định: thu gọn (nút ghi “Mở rộng”)', '- Bấm → hiện / ẩn 2 khối tổng hợp + 3 hộp KPI',
             '- Không ghi nhớ: tải lại trang thì về thu gọn']),
           ('Khối Tổng nhu cầu trong kỳ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu (chữ lớn) + tổng giá trị dự kiến', '- Bấm số hoặc tiền → mở popup Danh sách nhu cầu chi tiết (mục 2.5), '
             'tiêu đề “Tổng nhu cầu trong kỳ”', '- Số 0: chữ thường, không bấm được', '- Icon ⓘ: “' + TIP_ALL + '”']),
           ('Ô Tổng nhu cầu còn hiệu lực theo dõi', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số + giá trị dự kiến của nhu cầu kỳ trước mang sang', '- Bấm số → popup mục 2.5, chỉ nhu cầu kỳ trước',
             '- Icon ⓘ: “' + TIP_CARRIED + '”']),
           ('Ô Tổng nhu cầu phát sinh trong kỳ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số + giá trị dự kiến của nhu cầu phát sinh trong kỳ', '- Bấm số → popup mục 2.5, chỉ nhu cầu phát sinh trong kỳ',
             '- Icon ⓘ: “' + TIP_ARISEN + '”']),
           ('Khối Tổng nhu cầu bị đóng trong kỳ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số + tổng giá trị dự kiến của nhu cầu chốt xong trong kỳ', '- Bấm số hoặc tiền → popup mục 2.5, tiêu đề “Tổng nhu cầu '
             'bị đóng trong kỳ”', '- Icon ⓘ: “' + TIP_CLOSED + '”']),
           ('Ô Chuyển đổi thành dự án TKT', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số chữ xanh lá + giá trị', '- Bấm số → popup mục 2.5, chỉ nhu cầu đã lập dự án trong kỳ', '- Icon ⓘ: “' + TIP_CONV + '”']),
           ('Ô Hết hạn, đã đóng', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số chữ cam + giá trị', '- Bấm số → popup mục 2.5, chỉ nhu cầu Đóng trong kỳ (popup không có hộp KPI)',
             '- Icon ⓘ: “' + TIP_EXP + '”']),
           ('Hộp KPI Tỷ lệ chuyển đổi thành công', 'Label', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- Tỷ lệ % (1 chữ số thập phân) + “tử / mẫu” + thanh tiến độ', '- Bấm “tử / mẫu” → popup mục 2.5 các nhu cầu chuyển đổi '
             'thành công', '- Tử = 0: không bấm được', '- Icon ⓘ: “' + TIP_KPI1 + '”']),
           ('Hộp KPI Thành công / tổng nhu cầu đóng', 'Label', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- Tông xanh lá', '- Bấm “tử / mẫu” → popup mục 2.5 các nhu cầu chuyển đổi thành công', '- Icon ⓘ: “' + TIP_KPI2 + '”']),
           ('Hộp KPI Thất bại / tổng nhu cầu đóng', 'Label', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- Tông cam', '- Bấm “tử / mẫu” → popup mục 2.5 các nhu cầu Hết hạn, đã đóng', '- Icon ⓘ: “' + TIP_KPI3 + '”']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Các cột: STT, Nội dung theo dõi, Số nhu cầu, Giá trị dự kiến (VND), Chuyển đổi thành công, Tỷ lệ thành công, Đóng, Tỷ '
             'trọng giá trị (mỗi cột mô tả ở dòng riêng bên dưới)', '- Thanh cuộn ngang phía trên bảng khi bảng rộng hơn khung',
             '- Các phần theo Tiêu chí theo dõi: Tất cả → 4 phần; chọn 1 tiêu chí → chỉ phần đó']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng tiêu đề phần: I, II, III, IV', '- Dòng cấp 1: 1, 2, 3…; cấp con: 1.1, 1.1.1…']),
           ('Cột Nội dung theo dõi', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Tiêu đề cột: “Nội dung theo dõi” (chỉ 1 phần thì lấy tên phần đó), kèm ô chọn cấp (mục 2.4)',
             '- Dòng tiêu đề phần: tên phần, nền màu theo phần (I xanh lá, II tím, III cam, IV theo khách hàng)',
             '- Dòng con: tên lĩnh vực / nhóm ngành / tỉnh / khu vực / phòng ban / bộ phận / nhân viên / khách hàng; có mũi tên bung khi '
             'có cấp con', '- Nhóm không xác định: “Chưa xác định …”, “Không thuộc bộ phận”, đứng cuối cấp (khu vực, bộ phận)']),
           ('Dòng tiêu đề phần I – Theo lĩnh vực công ty kinh doanh / Nhóm ngành', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Mang số tổng của cả phần (= ô Tổng nhu cầu trong kỳ)', '- Cấp con: Lĩnh vực ▸ Nhóm ngành',
             '- Icon ⓘ: “' + TIP_SEC_FIELD + '”']),
           ('Dòng tiêu đề phần II – Theo thị trường', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Cấp con: Tỉnh / thành phố ▸ Khu vực kinh doanh', '- Icon ⓘ: “' + TIP_SEC_MARKET + '”']),
           ('Dòng tiêu đề phần III – Theo phòng ban / Bộ phận / Nhân viên', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Cấp con: Phòng ban ▸ Bộ phận (nếu phòng có chia) ▸ Nhân viên chủ trì', '- Icon ⓘ: “' + TIP_SEC_DEPT + '”']),
           ('Dòng tiêu đề phần IV – Theo khách hàng', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
            ['- Cấp con: Khách hàng ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên chủ trì', '- Icon ⓘ: “' + TIP_SEC_CUST + '”']),
           ('Cột Số nhu cầu', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu của dòng', '- Bấm số → popup mục 2.5 với đúng nhu cầu của dòng (dòng con: giao với mọi cấp cha)',
             '- Số 0: không bấm được']),
           ('Cột Giá trị dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0, phân cách “,”', 'Theo dữ liệu',
            ['- Tổng giá trị đầu tư dự kiến của nhu cầu thuộc dòng, đầy đủ chữ số', '- Bấm số → popup giống cột Số nhu cầu']),
           ('Cột Chuyển đổi thành công', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu của dòng đã lập dự án TKT trong kỳ', '- Bấm số → popup mục 2.5 chỉ các nhu cầu đó (ẩn ô lọc Trạng thái)',
             '- Icon ⓘ: “' + TIP_WON + '”']),
           ('Cột Tỷ lệ thành công', 'Table/Grid', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- Chuyển đổi thành công ÷ Số nhu cầu của chính dòng, 1 chữ số thập phân', '- Không bấm được',
             '- Icon ⓘ: “' + TIP_RATE + '”']),
           ('Cột Đóng', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu của dòng bị Đóng trong kỳ, chữ cam', '- Bấm số → popup mục 2.5 chỉ các nhu cầu đó',
             '- Icon ⓘ: “' + TIP_LOST + '”']),
           ('Cột Tỷ trọng giá trị', 'Table/Grid', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- Thanh ngang + số % làm tròn', '- Dòng cấp 1: giá trị dòng ÷ tổng giá trị kỳ; dòng con: ÷ giá trị dòng cha',
             '- Dòng tiêu đề phần: để trống', '- Thanh tối thiểu 2% bề rộng để tỷ trọng nhỏ vẫn thấy vệt màu']),
           ('Thanh phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '20',
            ['- “Hiển thị a–b / N dòng”: N = tổng số dòng CẤP 1 của mọi phần (dòng con đang bung không tính)',
             '- Số dòng/trang: 20 (mặc định), 50, 100', '- Dòng tiêu đề phần luôn mang số của cả phần dù phần bị cắt sang trang khác']),
       ],
       ev=[
           ('Mở màn hình', 'System',
            'Before:\n– Không chặn quyền ở cổng; xác định mức phạm vi của Q1.\nDuring:\n– Nạp số liệu báo cáo + danh mục ô lọc của kỳ '
            'Tháng này, cùng phạm vi.\nAfter:\n– Hiển thị dòng tóm tắt, khối tổng hợp (thu gọn), bảng trang 1, chỉ dòng cấp 1.'),
           ('Bấm Mở rộng / Thu gọn', 'Click', 'Before:\n– Khối tổng hợp đang hiện.\nAfter:\n– Hiện / ẩn 2 khối + 3 hộp KPI; không nạp lại.'),
           ('Rê chuột vào icon ⓘ', 'Click', 'Before:\n– Ở tiêu đề bộ lọc, dòng tóm tắt, khối, ô, hộp KPI, tiêu đề cột, dòng tiêu đề '
                                             'phần.\nAfter:\n– Hiện khung giải thích (nguyên văn ở mục 2.1.5).'),
           ('Bấm một con số (> 0)', 'Click', 'Before:\n– Xác định tập dòng của con số đã bấm (ô / dòng / cột).\nDuring:\n– Mở popup '
                                             'Danh sách nhu cầu chi tiết, nạp danh sách cùng kỳ + phạm vi + bộ lọc của báo cáo.\nAfter:\n– '
                                             'Hiển thị popup (mục 2.5); số dòng popup = con số đã bấm.'),
           ('Đổi trang / số dòng mỗi trang', 'Click',
            'Before:\n– Cắt trang trên dữ liệu đã nạp, không gọi lại máy chủ.\nAfter:\n– Hiện các dòng cấp 1 (kèm dòng con đang bung) '
            'của trang; đổi số dòng/trang → về trang 1.'),
       ])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện; phần trong '
    '<…> là số liệu ghép theo dữ liệu đang xem). “Tập dữ liệu” là các nhu cầu ghi trên biên bản meeting “Họp tìm hiểu & Giới thiệu sản '
    'phẩm” đã Hoàn thành, khách trả lời CÓ nhu cầu đầu tư, ngày họp ≤ ngày cuối kỳ, chưa đóng trước ngày đầu kỳ — sau khi áp phạm vi '
    'quyền (Phần 2) và bộ lọc (mục 2.2).')
d.data_table([
    ('Kỳ (dòng tóm tắt)', 'Tháng này / Quý này / Năm nay tính theo ngày hiện tại; Tuỳ chỉnh lấy Từ ngày – Đến ngày (nhập ngược thì tự '
                          'đảo; thiếu ngày thì lấy đầu / cuối tháng này). Ngày tính theo ngày họp của meeting thu thập.', TIP_GOAL),
    ('Dòng tóm tắt “n nhu cầu · Tổng giá trị đầu tư dự kiến”', '= số nhu cầu và tổng giá trị của ô Tổng nhu cầu trong kỳ.',
     '(dùng chung ⓘ của dòng tóm tắt)'),
    ('Ô Tổng nhu cầu còn hiệu lực theo dõi', 'Đếm nhu cầu có ngày họp TRƯỚC ngày đầu kỳ mà tới đầu kỳ chưa đóng (chưa có ngày đóng, hoặc '
                                             'ngày đóng ≥ ngày đầu kỳ). Giá trị = tổng giá trị dự kiến.', TIP_CARRIED),
    ('Ô Tổng nhu cầu phát sinh trong kỳ', 'Đếm nhu cầu có ngày họp nằm trong kỳ (bất kể trạng thái hiện tại).', TIP_ARISEN),
    ('Khối Tổng nhu cầu trong kỳ', '= Còn hiệu lực theo dõi + Phát sinh trong kỳ (2 nhóm rời nhau). = dòng tiêu đề của MỖI phần trong '
                                   'bảng = số dòng popup khi bấm.', TIP_ALL),
    ('Ô Chuyển đổi thành dự án TKT', 'Đếm nhu cầu trạng thái Đã lập dự án TKT có ngày đóng (= ngày gắn vào dự án) trong kỳ.', TIP_CONV),
    ('Ô Hết hạn, đã đóng', 'Đếm nhu cầu trạng thái Đóng có ngày đóng trong kỳ — gồm nhu cầu tác vụ tự động đóng khi hết hạn T + N (ngày '
                           'đóng = ngày hết hạn) VÀ nhu cầu Sales đóng tay (ngày đóng = ngày bấm đóng). Lưu ý: chữ ⓘ còn ghi luật cũ '
                           '“hạn = ngày dự kiến triển khai” — lệch luật đang chạy (#11377), đã báo.', TIP_EXP),
    ('Khối Tổng nhu cầu bị đóng trong kỳ', '= Chuyển đổi thành dự án TKT + Hết hạn, đã đóng. Luôn là tập con của Tổng nhu cầu trong kỳ.',
     TIP_CLOSED),
    ('Hộp Tỷ lệ chuyển đổi thành công', 'Chuyển đổi thành dự án TKT ÷ Tổng nhu cầu trong kỳ × 100, làm tròn 1 chữ số; mẫu = 0 → 0.0%.',
     TIP_KPI1),
    ('Hộp Thành công / tổng nhu cầu đóng', 'Chuyển đổi thành dự án TKT ÷ Tổng nhu cầu bị đóng trong kỳ × 100.', TIP_KPI2),
    ('Hộp Thất bại / tổng nhu cầu đóng', 'Hết hạn, đã đóng ÷ Tổng nhu cầu bị đóng trong kỳ × 100. Thành công % + Thất bại % = 100% '
                                         '(khi có nhu cầu đóng).', TIP_KPI3),
    ('Dòng tiêu đề phần (I–IV)', 'Số của CẢ tập dữ liệu: Số nhu cầu = khối Tổng nhu cầu trong kỳ; Chuyển đổi = ô Chuyển đổi; Đóng = ô Hết '
                                 'hạn, đã đóng; Tỷ lệ = Tỷ lệ chuyển đổi chung. 4 phần cùng một tập nên số tiêu đề 4 phần bằng nhau.',
     'Phần I: ' + TIP_SEC_FIELD),
    ('Phần I – dòng Lĩnh vực / Nhóm ngành', 'Gom theo Lĩnh vực công ty kinh doanh rồi Nhóm ngành ghi trên nhu cầu; thiếu → “Chưa xác định '
                                           'lĩnh vực / nhóm ngành”.', '(dùng chung ⓘ của dòng tiêu đề phần)'),
    ('Phần II – dòng Tỉnh / Khu vực kinh doanh', 'Theo Tỉnh / thành phố và Khu vực kinh doanh của khách hàng (khách thuộc khu vực → tỉnh '
                                                 'của khu vực). Không xác định → “Chưa xác định thị trường” / “Chưa xác định khu '
                                                 'vực” (khu vực rỗng đứng cuối tỉnh).', 'Phần II: ' + TIP_SEC_MARKET),
    ('Phần III – dòng Phòng ban / Bộ phận / Nhân viên', 'Theo hồ sơ người chủ trì meeting. Cấp Bộ phận chỉ có khi phòng có chia bộ phận '
                                                        '(theo danh mục); nhân viên chưa gán → “Không thuộc bộ phận” (cuối phòng). '
                                                        'Thiếu → “Chưa xác định phòng ban / người chủ trì”.', 'Phần III: ' + TIP_SEC_DEPT),
    ('Phần IV – dòng Khách hàng ▸ tổ chức', 'Theo khách hàng của meeting, rồi Phòng ban ▸ Bộ phận ▸ Nhân viên chủ trì như phần III.',
     'Phần IV: ' + TIP_SEC_CUST),
    ('Cột Số nhu cầu / Giá trị dự kiến', 'Đếm / cộng nhu cầu của dòng. Dòng con là giao của mọi cấp cha (vd Nhân viên B dưới Khách hàng '
                                         'A = nhu cầu của B với A). Tổng dòng con = dòng cha.', '—'),
    ('Cột Chuyển đổi thành công', 'Số nhu cầu của dòng thuộc nhóm Chuyển đổi thành dự án TKT.', TIP_WON),
    ('Cột Tỷ lệ thành công', 'Chuyển đổi thành công ÷ Số nhu cầu của chính dòng × 100.', TIP_RATE),
    ('Cột Đóng', 'Số nhu cầu của dòng thuộc nhóm Hết hạn, đã đóng.', TIP_LOST),
    ('Cột Tỷ trọng giá trị', 'Dòng cấp 1: giá trị dòng ÷ tổng giá trị kỳ; cấp con: ÷ giá trị dòng cha; làm tròn %. Dòng tiêu đề phần '
                             'trống.', '—'),
    ('Thứ tự dòng', 'Mọi cấp: giá trị dự kiến giảm dần; nhóm “Chưa xác định khu vực” / “Không thuộc bộ phận” luôn cuối cấp.', '—'),
    ('Ràng buộc khớp số (đo dev 01/12/2026, Năm nay)', 'Tổng 501 = 0 + 501 = tiêu đề 4 phần = 501 dòng popup; Bị đóng 58 = 27 + 31; '
                                                       'KPI 27/501 = 5.4%, 27/58 = 46.6%, 31/58 = 53.4%; dòng Dịch vụ ô tô 438 = '
                                                       'popup 438 dòng, Chuyển đổi 24 = popup 24 dòng.', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Số / tiền ở khối Tổng nhu cầu trong kỳ', 'Danh sách nhu cầu chi tiết (mục 2.5)',
     'Toàn bộ nhu cầu đang chăm sóc trong kỳ gồm những nhu cầu nào, của khách nào, ai chủ trì', 'Mọi nhu cầu của tập dữ liệu; số dòng = '
                                                                                                'số trên ô (vd 501)'),
    ('Số ở ô Tổng nhu cầu còn hiệu lực theo dõi', 'Danh sách nhu cầu chi tiết (mục 2.5)',
     'Nhu cầu kỳ trước còn phải chăm sóc tiếp là những nhu cầu nào', 'Nhu cầu kỳ trước, cột Meeting gắn nhãn “Kỳ trước”'),
    ('Số ở ô Tổng nhu cầu phát sinh trong kỳ', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Kỳ này thu thập thêm được những nhu cầu nào',
     'Nhu cầu có ngày họp trong kỳ'),
    ('Số / tiền ở khối Tổng nhu cầu bị đóng trong kỳ', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Những nhu cầu đã chốt xong trong kỳ',
     'Chuyển đổi + Đóng trong kỳ'),
    ('Số ở ô Chuyển đổi thành dự án TKT', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Nhu cầu nào đã thành dự án TKT, mã dự án nào',
     'Nhu cầu Đã lập dự án TKT trong kỳ; ẩn ô lọc Trạng thái'),
    ('Số ở ô Hết hạn, đã đóng', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Nhu cầu nào bị mất, của nhân viên nào', 'Nhu cầu Đóng trong '
                                                                                                                  'kỳ; không có hộp KPI'),
    ('“tử / mẫu” ở 3 hộp KPI', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Tử số của tỷ lệ là những nhu cầu nào',
     'Hộp 1, 2: nhu cầu chuyển đổi thành công; hộp 3: nhu cầu Đóng'),
    ('Số ở dòng tiêu đề phần I–IV (Số nhu cầu, Giá trị)', 'Danh sách nhu cầu chi tiết (mục 2.5)', 'Như ô Tổng nhu cầu trong kỳ',
     'Mọi nhu cầu của tập dữ liệu'),
    ('Số ở cột Số nhu cầu / Giá trị dự kiến của một dòng', 'Danh sách nhu cầu chi tiết (mục 2.5)',
     'Lĩnh vực / tỉnh / phòng / nhân viên / khách này có những nhu cầu nào', 'Nhu cầu của dòng (giao các cấp cha); ẩn ô lọc của các cấp '
                                                                             'đã cố định'),
    ('Số ở cột Chuyển đổi thành công / Đóng của một dòng', 'Danh sách nhu cầu chi tiết (mục 2.5)',
     'Trong dòng này, nhu cầu nào thành công / thất bại', 'Nhu cầu của dòng ∩ nhóm Chuyển đổi (hoặc Đóng); số dòng = số trên ô'),
    ('Tên meeting (trong popup 2.5)', 'Chi tiết meeting — panel bên phải (mục 2.6)', 'Nhu cầu này thu thập ở cuộc họp nào, ai dự, kết '
                                                                                    'luận gì', 'Thông tin meeting + khối “Nhu cầu thu '
                                                                                               'thập được” của dòng'),
    ('Icon lịch sử cạnh tên khách hàng (trong popup 2.5)', 'Lịch sử meeting với khách hàng (mục 2.7)',
     'Khách này đã được chăm sóc mấy lần, lần nào, ai chủ trì', 'Mọi meeting Hoàn thành với khách, cũ → mới'),
    ('Nút Xem biên bản (panel 2.6, popup 2.7)', 'Xem biên bản cuộc họp (mục 2.8)', 'Nội dung biên bản đã ký của cuộc họp',
     'Bản in biên bản cuộc họp'),
    ('Mã dự án TKT ở cột Dự án TKT (popup 2.5)', 'Không phải popup — mở màn chi tiết dự án TKT ở tab mới (mục 2.9)',
     'Xem dự án đã lập từ nhu cầu', 'Màn quản lý dự án TKT'),
    ('Nút Tạo mới ở cột Dự án TKT / Tạo dự án TKT ở panel', 'Không phải popup — mở form Thêm mới dự án TKT ở tab mới (mục 2.9)',
     'Lập dự án từ nhu cầu đang theo dõi', 'Form dự án có sẵn khách hàng + nhu cầu'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc báo cáo',
       rule=('- Kịch bản tìm kiếm và Bộ lọc, Dropdown.', 'search'),
       intro=dict(
           ten='Tìm kiếm và lọc báo cáo',
           mota='Chọn kỳ báo cáo, tiêu chí theo dõi và các ô lọc đi kèm tiêu chí để thu hẹp tập dữ liệu. Mỗi tiêu chí chỉ hiện khối lọc '
                'của riêng nó; đổi tiêu chí thì xoá giá trị của khối lọc không còn hiện (không lọc ngầm). Đổi Tiêu chí theo dõi và chọn '
                'Khách hàng thì nạp lại ngay; các ô khác áp khi bấm Tìm kiếm.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng bấm “Tìm kiếm nâng cao” để mở khối ô lọc (khi bộ lọc có trên 3 ô).\n'
                 '2. Người dùng chọn Kỳ báo cáo; chọn Tuỳ chỉnh thì hiện thêm ô Thời gian (Từ ngày → Đến ngày).\n'
                 '3. Người dùng chọn Tiêu chí theo dõi → hệ thống đổi bộ ô lọc đi kèm và nạp lại báo cáo ngay:\n'
                 '   – Tất cả / Phòng ban / Bộ phận / Nhân viên: Công ty, Phòng ban, Bộ phận, Nhân viên (theo mức quyền).\n'
                 '   – Lĩnh vực công ty kinh doanh / Nhóm ngành: Lĩnh vực công ty kinh doanh, Nhóm ngành.\n'
                 '   – Thị trường: Tỉnh / Thành phố, Khu vực kinh doanh.\n'
                 '   – Khách hàng: Khách hàng (gõ tìm).\n'
                 '4. Người dùng chọn các ô lọc rồi bấm Tìm kiếm.\n'
                 '5. Hệ thống nạp lại khối tổng hợp, KPI, bảng (về trang 1, thu gọn cấp con) và danh mục ô lọc theo kỳ mới.\n'
                 '6. Người dùng bấm Xóa lọc để về mặc định (Tháng này, Tất cả) và nạp lại.',
           phu='• Chọn ô cha (Lĩnh vực, Tỉnh / Thành phố) → ô con (Nhóm ngành, Khu vực kinh doanh) bị xoá và chỉ còn mục thuộc cha.\n'
               '• Đổi Kỳ báo cáo từ Tuỳ chỉnh sang mốc dựng sẵn → ô Thời gian biến mất và ngày đã nhập bị xoá.\n'
               '• Tuỳ chỉnh nhập Từ ngày sau Đến ngày → hệ thống tự đảo; để trống → lấy đầu / cuối tháng này.\n'
               '• Ô Khách hàng gõ dưới 2 ký tự → chưa tìm; chọn / bấm × → nạp lại ngay.\n'
               '• Bộ lọc ≤ 3 ô (tiêu chí Khách hàng) → bày thẳng trên 1 hàng, không có nút Tìm kiếm nâng cao / Cài đặt bộ lọc.\n'
               '• Không có nhu cầu khớp → dòng tóm tắt 0 nhu cầu, bảng không có dòng.',
           dacbiet='Danh mục các ô Lĩnh vực, Nhóm ngành, Tỉnh / Thành phố, Khu vực kinh doanh chỉ liệt kê mục CÓ nhu cầu trong kỳ + phạm vi '
                   '(nạp lại sau mỗi lần tải báo cáo). Ô Khách hàng tìm trên danh mục khách hàng, tối đa 20 kết quả. Ô Phòng ban / Bộ '
                   'phận lọc theo hồ sơ người chủ trì; ô Công ty lọc theo công ty ghi trên meeting.'),
       layout=dict(menu=MENU + ' => Tìm kiếm nâng cao', shot=shot('02_filter'),
                   shot_caption='Khối bộ lọc mở rộng — Tiêu chí Tất cả (ô Công ty / Phòng ban / Bộ phận / Nhân viên)'),
       extra=[(shot('02b_field'), 'Tiêu chí Lĩnh vực công ty kinh doanh / Nhóm ngành'),
              (shot('02c_market'), 'Tiêu chí Thị trường'),
              (shot('02d_customer'), 'Tiêu chí Khách hàng — bộ lọc gọn trên 1 hàng'),
              (shot('02e_custom'), 'Kỳ Tuỳ chỉnh: ô Thời gian Từ ngày → Đến ngày')],
       ui=[
           ('Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Chữ đổi “Tìm kiếm nâng cao” / “Ẩn tìm kiếm nâng cao”', '- Mặc định: khối ô lọc ẩn', '- Không có khi bộ lọc ≤ 3 ô']),
           ('Ô Kỳ báo cáo', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', 'Có', 'Tháng này',
            ['- Mặc định: Tháng này', '- Lựa chọn:', '  Tháng này', '  Quý này', '  Năm nay', '  Tuỳ chỉnh',
             '- Icon ⓘ: “' + HINT_PERIOD + '”']),
           ('Ô Thời gian', 'Datepicker', 'Enable / Ẩn', 'dd/mm/yyyy → dd/mm/yyyy', 'Không', 'Ẩn',
            ['- Chỉ hiện khi Kỳ báo cáo = Tuỳ chỉnh', '- 2 ô Từ ngày → Đến ngày trong 1 ô', '- Trống: lấy đầu / cuối tháng này']),
           ('Ô Tiêu chí theo dõi', 'Dropdown', 'Enable', 'Danh sách 5 giá trị', 'Có', 'Tất cả',
            ['- Mặc định: Tất cả', '- Lựa chọn:', '  Tất cả', '  Lĩnh vực công ty kinh doanh / Nhóm ngành', '  Thị trường',
             '  Phòng ban / Bộ phận / Nhân viên', '  Khách hàng', '- Đổi → đổi bộ ô lọc + nạp lại ngay',
             '- Icon ⓘ: “' + HINT_CRIT + '”']),
           ('Ô Công ty', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Tất cả / Phòng ban…, người có mức V1', '- Nút ổ khoá cạnh nhãn: hiện cả công ty đã khoá']),
           ('Ô Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Hiện với mức V1 / V2 / V3 (V3: chỉ phòng mình quản lý)', '- Lọc theo phòng ban của người chủ trì',
             '- Nút ổ khoá: hiện cả phòng ban đã khoá']),
           ('Ô Bộ phận', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Hiện với mức V1 / V2 / V3', '- Lọc theo bộ phận của người chủ trì']),
           ('Ô Nhân viên', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Hiện với mức V1 / V2 / V3', '- Lọc theo người chủ trì meeting']),
           ('Ô Lĩnh vực công ty kinh doanh', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Lĩnh vực…', '- Chỉ liệt kê lĩnh vực có nhu cầu trong kỳ', '- Đổi → xoá ô Nhóm ngành']),
           ('Ô Nhóm ngành', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Lĩnh vực…', '- Đã chọn Lĩnh vực → chỉ nhóm ngành thuộc lĩnh vực đó']),
           ('Ô Tỉnh / Thành phố', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Thị trường', '- Tỉnh của khách hàng có nhu cầu trong kỳ', '- Đổi → xoá ô Khu vực kinh doanh']),
           ('Ô Khu vực kinh doanh', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Thị trường', '- Đã chọn Tỉnh → chỉ khu vực thuộc tỉnh đó']),
           ('Ô Khách hàng', 'Dropdown', 'Enable / Ẩn', '≥ 2 ký tự để tìm', 'Không', 'Trống',
            ['- Chỉ hiện với tiêu chí Khách hàng, rộng gấp đôi', '- Gợi ý “Nhập tên hoặc mã khách hàng”',
             '- Hiện “<mã> - <tên>”, tối đa 20 kết quả', '- Chọn / bấm × → nạp lại ngay']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Bấm → áp bộ lọc, nạp lại báo cáo']),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Bấm → về mặc định (Tháng này, Tất cả, các ô trống) và nạp lại']),
       ],
       ev=[
           ('Đổi Kỳ báo cáo', 'Change',
            'Before:\n– Chọn Tuỳ chỉnh → hiện ô Thời gian; chọn mốc khác → ẩn và xoá ngày.\nAfter:\n– Chưa nạp lại, chờ bấm Tìm kiếm.'),
           ('Đổi Tiêu chí theo dõi', 'Change',
            'Before:\n– Xoá giá trị các ô lọc không thuộc tiêu chí mới.\nDuring:\n– Nạp lại báo cáo + danh mục ô lọc.\nAfter:\n– Bảng '
            'chỉ còn phần của tiêu chí (Tất cả: 4 phần), về trang 1, thu gọn cấp con.'),
           ('Đổi ô cha (Lĩnh vực / Tỉnh)', 'Change', 'Before:\n– Xoá ô con.\nAfter:\n– Ô con chỉ còn mục thuộc cha; chưa nạp lại.'),
           ('Chọn / xoá Khách hàng', 'Change', 'Before:\n– Gõ ≥ 2 ký tự để tìm.\nAfter:\n– Nạp lại báo cáo ngay.'),
           ('Bấm Tìm kiếm', 'Click',
            'Before:\n– Bỏ các ô trống khỏi điều kiện.\nDuring:\n– Lấy tập dữ liệu theo kỳ + phạm vi + bộ lọc.\nAfter:\n– Cập nhật '
            'dòng tóm tắt, khối tổng hợp, KPI, bảng; danh mục ô lọc theo kỳ mới.'),
           ('Bấm Xóa lọc', 'Click', 'Before:\n– Có / không có ô đang lọc.\nAfter:\n– Về mặc định, nạp lại.'),
       ])
d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k)
d.data_table([
    ('Ô Kỳ báo cáo', 'Lấy (1) nhu cầu có ngày họp trong kỳ và (2) nhu cầu họp trước kỳ mà tới đầu kỳ chưa đóng. Nhu cầu đã đóng trước '
                     'ngày đầu kỳ không thuộc kỳ.', HINT_PERIOD),
    ('Ô Tiêu chí theo dõi', 'Không đổi tập dữ liệu, chỉ đổi phần nào của bảng được dựng (Tất cả = 4 phần) và bộ ô lọc đi kèm.',
     HINT_CRIT + ' (Lưu ý: chữ ⓘ ghi “đủ 3 tiêu chí” nhưng Tất cả hiện 4 phần — có thêm phần Theo khách hàng.)'),
    ('Ô Công ty', 'Công ty ghi trên meeting thu thập.', '—'),
    ('Ô Phòng ban / Bộ phận / Nhân viên', 'Phòng ban / bộ phận trong hồ sơ người chủ trì meeting; Nhân viên = người chủ trì.', '—'),
    ('Ô Lĩnh vực / Nhóm ngành', 'Lĩnh vực công ty kinh doanh / Nhóm ngành ghi trên nhu cầu.', '—'),
    ('Ô Tỉnh / Khu vực kinh doanh', 'Tỉnh / Khu vực kinh doanh của khách hàng của meeting.', '—'),
    ('Ô Khách hàng', 'Khách hàng ghi trên meeting thu thập.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Kịch bản tìm kiếm và Bộ lọc.', 'search'),
   intro=dict(
       ten='Cài đặt bộ lọc báo cáo',
       mota='Cho mỗi người dùng chọn ô lọc nào hiện trong khối Tìm kiếm nâng cao và thứ tự của chúng; danh sách ô theo Tiêu chí theo dõi '
            'đang chọn. Cài đặt lưu theo người dùng, theo màn. Ẩn một ô thì giá trị lọc của ô đó bị xoá.',
       tacnhan=TN, dieukien=DK + '\n3. Bộ lọc có trên 3 ô (nút Cài đặt bộ lọc chỉ hiện khi đó).',
       chinh='1. Người dùng bấm “Cài đặt bộ lọc”.\n'
             '2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê các ô lọc đang có (vd Kỳ báo cáo, Tiêu chí theo dõi, Công ty / Phòng ban / '
             'Bộ phận / Nhân viên).\n'
             '3. Người dùng tích / bỏ tích, kéo biểu tượng kéo thả để đổi thứ tự.\n'
             '4. Người dùng bấm Lưu → hệ thống lưu cấu hình, đóng cửa sổ, vẽ lại khối ô lọc.',
       phu='• Bấm Khôi phục mặc định → trả danh sách và thứ tự ban đầu (chưa lưu).\n'
           '• Bấm Đóng / × → không lưu.\n'
           '• Đổi Tiêu chí theo dõi → danh sách ô trong cửa sổ đổi theo; ô mới xuất hiện mặc định hiện.',
       dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('02h_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn báo cáo theo đường dẫn ở trên.'),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Cài đặt bộ lọc”.'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách ô lọc', 'Table/Grid', 'Enable', 'Danh sách', '–', 'Theo cấu hình đã lưu',
        ['- Theo tiêu chí đang chọn, vd Tất cả: Kỳ báo cáo, Tiêu chí theo dõi, Công ty / Phòng ban / Bộ phận / Nhân viên (1 mục)']),
       ('Ô tích từng ô lọc', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích', ['- Bỏ tích → ô ẩn khỏi bộ lọc, giá trị bị xoá']),
       ('Biểu tượng kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo để đổi thứ tự ô.'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Lưu theo người dùng, đóng cửa sổ.'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Trả về danh sách + thứ tự ban đầu, chưa lưu.'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, bỏ thay đổi chưa lưu.'),
   ],
   ev=[
       ('Bấm Cài đặt bộ lọc', 'Click', 'Before:\n– Không cần quyền riêng.\nAfter:\n– Mở cửa sổ với cấu hình đang lưu.'),
       ('Tích / bỏ tích, kéo thả', 'Change', 'Before:\n– Trong cửa sổ.\nAfter:\n– Cập nhật danh sách tạm; chưa áp.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình theo người dùng hiện tại.\nDuring:\n– Lỗi lưu → thông báo theo quy tắc chung.\nAfter:\n– Đóng cửa sổ, vẽ lại '
        'khối ô lọc; ô bị ẩn bị xoá giá trị.'),
       ('Bấm Khôi phục mặc định / Đóng', 'Click', 'Before:\n– Không hỏi xác nhận.\nAfter:\n– Khôi phục: trả mặc định (chưa lưu); Đóng: '
                                                  'đóng cửa sổ.'),
   ])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp xem, bung / thu gọn dòng',
   rule=('- Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang.', 'list'),
   intro=dict(
       ten='Chọn cấp muốn bung sẵn và bung / thu gọn từng dòng',
       mota='Ô chọn cấp ở tiêu đề cột Nội dung theo dõi bung sẵn mọi dòng tới cấp đã chọn; mũi tên đầu dòng bung / thu từng dòng. Chỉ đổi '
            'cách hiển thị, không nạp lại số liệu.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng chọn cấp trong ô chọn cấp (mặc định “Chỉ cấp 1”).\n'
             '2. Hệ thống bung mọi dòng có cấp con nằm trong cấp đã chọn (tính lại từ đầu, bỏ các dòng đã bung lẻ).\n'
             '3. Người dùng bấm mũi tên đầu một dòng để bung / thu riêng dòng đó.\n'
             '4. Phân trang vẫn đếm theo dòng cấp 1: bung thêm chỉ làm trang dài ra.',
       phu='• Lựa chọn của ô cấp đổi theo tiêu chí:\n'
           '   – Tất cả: Chỉ cấp 1 / Đến cấp 2 / Đến cấp 3 / Tất cả cấp.\n'
           '   – Lĩnh vực: Chỉ Lĩnh vực / Tất cả cấp (đến Nhóm ngành).\n'
           '   – Thị trường: Chỉ Tỉnh / thành phố / Tất cả cấp (đến Khu vực kinh doanh).\n'
           '   – Phòng ban: Chỉ Phòng ban / Đến Bộ phận / Tất cả cấp (đến Nhân viên).\n'
           '   – Khách hàng: Chỉ Khách hàng / Đến Phòng ban / Đến Bộ phận / Tất cả cấp (đến Nhân viên).\n'
           '• Đổi bộ lọc / tiêu chí → bảng thu về theo cấp đang chọn (kẹp lại nếu tiêu chí mới ít cấp hơn), về trang 1.\n'
           '• Phòng ban không chia bộ phận: dòng nhân viên nằm ngay dưới phòng ban.',
       dacbiet=None),
   layout=dict(menu=MENU + ' => Chọn cấp', shot=shot('03_level'), shot_caption='Tiêu chí Lĩnh vực — chọn “Tất cả cấp (đến Nhóm ngành)”'),
   extra=[(shot('03b_level_dept'), 'Tiêu chí Phòng ban — “Tất cả cấp (đến Nhân viên)”')],
   ui_kw=dict(required=False),
   ui=[
       ('Ô chọn cấp', 'Dropdown', 'Enable', 'Danh sách 2–4 giá trị', 'Chỉ cấp 1',
        ['- Ở tiêu đề cột Nội dung theo dõi; rê chuột: “Chọn cấp muốn bung sẵn trong bảng”',
         '- Mặc định: Chỉ cấp 1 (Chỉ Lĩnh vực / Chỉ Tỉnh / thành phố…)', '- Lựa chọn theo tiêu chí (xem Dòng sự kiện phụ)',
         '- Chỉ hiện khi bảng có dữ liệu']),
       ('Mũi tên đầu dòng', 'Icon Button', 'Enable', '–', 'Hiển thị',
        ['- Chỉ ở dòng có cấp con', '- Rê chuột: “Hiện cấp chi tiết” / “Ẩn cấp chi tiết”', '- Bấm → bung / thu dòng']),
       ('Dòng cấp con', 'Table/Grid', 'Read-only', '–', 'Ẩn',
        ['- Thụt lề theo cấp, STT dạng 1.1, 1.1.1', '- Đủ các cột số như dòng cha (mục 2.1)']),
   ],
   ev=[
       ('Chọn cấp', 'Change', 'Before:\n– Cấp mới khác cấp hiện tại.\nAfter:\n– Bung lại toàn bảng tới cấp đã chọn; không nạp lại.'),
       ('Bấm mũi tên đầu dòng', 'Click', 'Before:\n– Dòng có cấp con.\nAfter:\n– Bung / thu riêng dòng đó.'),
       ('Đổi bộ lọc / tiêu chí', 'System', 'Before:\n– Báo cáo vừa nạp lại.\nAfter:\n– Áp lại cấp đang chọn (kẹp theo số cấp), về trang 1.'),
   ])

# ------------------------------------------------------------ 2.5 popup drill
k = fr(5, 'Xem danh sách nhu cầu chi tiết',
       rule=('- Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang, Kịch bản tìm kiếm và Bộ lọc.', 'list'),
       intro=dict(
           ten='Xem danh sách nhu cầu chi tiết của một con số',
           mota='Popup mở khi bấm một con số trên màn báo cáo: liệt kê từng nhu cầu tạo nên con số đó, kèm 3 hộp KPI + khối “Phân bổ '
                'nhu cầu theo cơ cấu” tính trên đúng danh sách, bộ lọc riêng (tìm kiếm, cơ cấu, trạng thái), sắp xếp, phân trang, In / '
                'Xuất Excel danh sách. Từ popup mở được chi tiết meeting, lịch sử meeting với khách, dự án TKT.',
           tacnhan=TN, dieukien=DK + '\n3. Con số được bấm > 0.',
           chinh='1. Người dùng bấm một con số (mục 2.1.6).\n'
                 '2. Hệ thống mở popup, tiêu đề “Bạn đang xem kết quả CSKH tiềm năng: <tên chỉ tiêu / tên dòng>”, nạp danh sách cùng kỳ + '
                 'phạm vi + bộ lọc của báo cáo.\n'
                 '3. Hệ thống hiển thị dòng meta “<n> nhu cầu · <tiền> đ · Kỳ <từ> – <đến>”, hàng ô lọc, số “n / M nhu cầu”, bảng 20 '
                 'dòng/trang; khối KPI + phân bổ THU GỌN.\n'
                 '4. Người dùng gõ tìm, chọn ô lọc hoặc bấm chip ở khối phân bổ → hệ thống lọc lại ở máy chủ, về trang 1.\n'
                 '5. Người dùng bấm “tử / mẫu” trong hộp KPI → lọc sâu vào nhu cầu thành công (hoặc thất bại); hiện nút “Quay lại”.\n'
                 '6. Người dùng bấm tên meeting / icon lịch sử / mã dự án / Tạo mới (mục 2.6, 2.7, 2.9), In danh sách / Xuất Excel danh '
                 'sách (mục 2.10, 2.11), hoặc Đóng.',
           phu='• Đang tải → meta “Đang tải… · Kỳ …”, bảng trống; dữ liệu lượt trước bị xoá trước khi mở.\n'
               '• Bộ lọc popup loại hết → bảng hiện ' + EMPTY_POP + '\n'
               '• Popup mở từ ô Hết hạn, đã đóng / cột Đóng → không có hộp KPI.\n'
               '• Ô lọc của cấp đã cố định bởi con số bấm (vd bấm dòng Lĩnh vực) bị ẩn; Trạng thái ẩn khi tập đã cố định trạng thái.\n'
               '• Không nhân viên chủ trì nào thuộc bộ phận → ẩn ô Bộ phận.\n'
               '• Bấm Phóng to → popup toàn màn hình; mở popup mới → về kích thước thường, bộ lọc / sắp xếp / thu gọn về mặc định.',
           dacbiet=None),
       layout=dict(menu=MENU + ' => Bấm số liệu', shot=shot('04_drill'),
                   shot_caption='Popup mở từ khối Tổng nhu cầu trong kỳ (501 nhu cầu)',
                   note='Popup được mở ngay trên màn báo cáo khi bấm một con số.'),
       extra=[(shot('04b_drill_summary'), 'Khối KPI + Phân bổ nhu cầu theo cơ cấu (sau khi bấm Mở rộng), cột Dự án TKT'),
              (shot('04c_drill_chip'), 'Bấm chip “Dịch vụ ô tô”: 438 / 501 nhu cầu, “đang lọc trong 501 nhu cầu”'),
              (shot('04d_drill_kpi'), 'Lọc sâu từ hộp KPI: nút Quay lại + “Đang xem sâu trong: Tổng nhu cầu trong kỳ”'),
              (shot('04g_drill_row_won'), 'Mở từ cột Chuyển đổi thành công của dòng Dịch vụ ô tô (24 nhu cầu)'),
              (shot('04h_drill_customer'), 'Mở từ dòng phần Theo khách hàng: bộ ô lọc khách hàng / tổ chức chủ trì')],
       ui=[
           ('Dải tiêu đề popup', 'Label', 'Hiển thị', '–', '–', 'Theo con số bấm',
            ['- “Bạn đang xem kết quả CSKH tiềm năng: <tên chỉ tiêu / tên dòng>”',
             '- Dòng meta: “<n> nhu cầu · <tổng giá trị> đ · Kỳ <từ> – <đến>”; khi bộ lọc popup cắt bớt dòng thêm “· đang lọc trong '
             '<M> nhu cầu”']),
           ('Nút Phóng to (Thu nhỏ)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Rê chuột: “Phóng to toàn màn hình” / “Thu nhỏ popup”']),
           ('Nút × (Đóng)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup.'),
           ('Ô tìm kiếm', 'Textbox', 'Enable', 'Không giới hạn', 'Không', 'Trống',
            ['- Gợi ý “Tìm khách hàng / meeting...”', '- Gõ là lọc ngay (ở máy chủ)',
             '- Tìm trong: tên / mã khách hàng, tên / mã meeting, người chủ trì, tỉnh, khu vực, nhóm ngành, lĩnh vực; không phân biệt '
             'hoa thường']),
           ('Ô Chọn lĩnh vực công ty kinh doanh', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Ẩn khi con số bấm đã cố định lĩnh vực / nhóm ngành', '- Đổi → xoá Nhóm ngành']),
           ('Ô Chọn nhóm ngành', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống', ['- Lọc theo lĩnh vực đang chọn']),
           ('Ô Chọn tỉnh / thành phố', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Ẩn khi đã cố định tỉnh / khu vực', '- Đổi → xoá Khu vực kinh doanh']),
           ('Ô Chọn khu vực kinh doanh', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống', ['- Lọc theo tỉnh đang chọn']),
           ('Ô Chọn phòng ban', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Phòng ban theo hồ sơ chủ trì', '- Đổi → xoá Bộ phận, Nhân viên chủ trì']),
           ('Ô Chọn bộ phận', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Ẩn khi không nhân viên chủ trì nào thuộc bộ phận']),
           ('Ô Chọn nhân viên chủ trì', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống', ['- Lọc theo phòng ban đang chọn']),
           ('Ô Chọn khách hàng, Chọn phòng ban chủ trì', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Chỉ khi mở từ phần Theo khách hàng (thay cho bộ ô Lĩnh vực / Tỉnh / Phòng ban)']),
           ('Ô Chọn trạng thái nhu cầu', 'Dropdown', 'Enable / Ẩn', 'Danh sách 3 giá trị', 'Không', 'Trống',
            ['- Lựa chọn:', '  Đang theo dõi', '  Đã lập dự án TKT', '  Đóng',
             '- Ẩn khi mở từ ô / cột Chuyển đổi, Hết hạn, Đóng hoặc lọc sâu từ KPI']),
           ('Nút Xoá lọc (icon)', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Ẩn',
            ['- Chỉ hiện khi có ô lọc / từ khoá', '- Bấm → xoá lọc popup, nạp lại']),
           ('Nút Mở rộng (Thu gọn)', 'Button', 'Enable / Ẩn', '–', '–', 'Mở rộng',
            ['- Mặc định thu gọn', '- Ẩn khi không có KPI và phân bổ']),
           ('Số “n / M nhu cầu”', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu',
            ['- n = số dòng sau bộ lọc popup', '- M = số nhu cầu của con số đã bấm']),
           ('Nút Quay lại', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn',
            ['- Chỉ khi đang lọc sâu từ hộp KPI', '- Kèm chữ “Đang xem sâu trong: <chỉ tiêu trước>”', '- Bấm → về chỉ tiêu trước']),
           ('3 hộp KPI (bản thu nhỏ)', 'Label', 'Read-only', '0 – 100%', '–', 'Ẩn',
            ['- Tính trên danh sách đang lọc', '- Bấm “tử / mẫu” → lọc sâu (bước 5)', '- Không có khi tập là nhu cầu Đóng',
             '- Icon ⓘ: “' + TIP_KPI_POP1 + '” (hộp 1); hộp 2, 3 xem mục 2.5.8']),
           ('Khối Phân bổ nhu cầu theo cơ cấu', 'Label', 'Read-only', '–', '–', 'Ẩn',
            ['- Các hàng Lĩnh vực KD, Thị trường, Phòng ban (bỏ cơ cấu đang xem)', '- Mỗi chip: tên · số nhu cầu · %; rê chuột: tổng '
             'tiền', '- Bấm chip → lọc theo mục đó (= chọn ô lọc tương ứng); bấm lại → bỏ']),
           ('Bảng danh sách nhu cầu', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Cột cơ cấu đứng trước (thứ tự theo khối phân bổ), sau đó: Khách hàng, Giá trị đầu tư dự kiến (VND), Thời gian triển khai, '
             'DV sửa chữa, Meeting thu thập nhu cầu, Trạng thái, Dự án TKT', '- Mặc định: ngày họp mới nhất trước']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- Đánh số liên tục qua các trang.'),
           ('Cột Lĩnh vực công ty kinh doanh', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- Sắp xếp được.'),
           ('Cột Nhóm ngành', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- Sắp xếp được.'),
           ('Cột Thị trường / Khu vực KD', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Dòng trên: tỉnh; dòng dưới: khu vực kinh doanh', '- Sắp xếp theo tỉnh rồi khu vực']),
           ('Cột Phòng ban chủ trì', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- Phòng theo hồ sơ chủ trì; sắp xếp được.'),
           ('Cột Bộ phận', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- “Không thuộc bộ phận” khi chưa gán; sắp xếp được.'),
           ('Cột Kinh doanh chủ trì', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- Người chủ trì meeting; sắp xếp được.'),
           ('Cột Khách hàng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Tên khách (chữ thường, không phải link), dòng dưới mã khách',
             '- Icon lịch sử (rê chuột “Lịch sử meeting với khách hàng”) → popup mục 2.7']),
           ('Cột Giá trị đầu tư dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0, phân cách “,”', '–', 'Theo dữ liệu',
            '- Giá trị của nhu cầu.'),
           ('Cột Thời gian triển khai', 'Table/Grid', 'Read-only', 'mm/yyyy', '–', 'Theo dữ liệu',
            ['- Tháng/năm dự kiến triển khai', '- Trống: “—”']),
           ('Cột DV sửa chữa', 'Table/Grid', 'Read-only', 'Có / Không', '–', 'Theo dữ liệu',
            '- Biên bản ghi khách có nhu cầu sửa chữa / bảo trì.'),
           ('Cột Meeting thu thập nhu cầu', 'Link', 'Enable', '–', '–', 'Theo dữ liệu',
            ['- Tên meeting (link) → panel chi tiết meeting (mục 2.6)', '- Dòng dưới: “<mã meeting> · Họp <ngày giờ>”',
             '- Nhu cầu kỳ trước: nhãn “Kỳ trước”', '- Sắp xếp theo ngày họp']),
           ('Cột Trạng thái', 'Badge', 'Read-only', '3 giá trị', '–', 'Theo dữ liệu',
            ['- Đang theo dõi / Đã lập dự án TKT / Đóng (màu theo trạng thái)', '- Dòng dưới “Đóng <ngày>” khi có ngày đóng']),
           ('Cột Dự án TKT', 'Link', 'Enable', '–', '–', 'Theo dữ liệu',
            ['- Có dự án: mã dự án (link) → màn chi tiết dự án ở tab mới (mục 2.9)',
             '- Chưa có dự án, Đang theo dõi, có quyền Q2: nút “Tạo mới” (mục 2.9)', '- Còn lại: “—”']),
           ('Thanh phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '–', '20',
            ['- “Hiển thị a–b / n nhu cầu”', '- Cắt trang tại chỗ, không gọi lại máy chủ']),
           ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mục 2.10.'),
           ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mục 2.11.'),
           ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup.'),
       ],
       ev=[
           ('Mở popup', 'System', 'Before:\n– Xoá dữ liệu lượt trước; bộ lọc, sắp xếp, thu gọn về mặc định.\nDuring:\n– Lấy danh sách theo '
                                  'con số bấm + kỳ + phạm vi + bộ lọc báo cáo.\nAfter:\n– Hiển thị popup, số dòng = con số bấm.'),
           ('Gõ tìm / chọn ô lọc / bấm chip', 'Change',
            'Before:\n– Đổi ô cha → xoá ô con; ô đang ẩn không tham gia lọc.\nDuring:\n– Lọc lại ở máy chủ.\nAfter:\n– Về trang 1; KPI, '
            'phân bổ, meta tính lại trên danh sách mới; “n / M”.'),
           ('Bấm Xoá lọc', 'Click', 'Before:\n– Có ô lọc / từ khoá.\nAfter:\n– Xoá hết lọc popup, nạp lại.'),
           ('Bấm “tử / mẫu” ở hộp KPI', 'Click', 'Before:\n– Ghi nhớ chỉ tiêu hiện tại.\nAfter:\n– Lọc sâu vào nhu cầu thành công (hộp 1, 2) '
                                                 'hoặc Đóng (hộp 3) của tập hiện tại; hiện Quay lại.'),
           ('Bấm Quay lại', 'Click', 'Before:\n– Đang lọc sâu.\nAfter:\n– Về chỉ tiêu trước, bộ lọc popup xoá.'),
           ('Bấm tiêu đề cột sắp xếp được', 'Click', 'Before:\n– Sắp tại chỗ.\nAfter:\n– Tăng / giảm dần; về trang 1.'),
           ('Bấm Phóng to / Thu nhỏ', 'Click', 'Before:\n– Popup đang mở.\nAfter:\n– Đổi kích thước popup (toàn màn hình / thường); dữ '
                                               'liệu, bộ lọc, trang giữ nguyên; mở popup mới thì về kích thước thường.'),
           ('Bấm Đóng / × / Esc', 'Click', 'Before:\n– Không hỏi xác nhận (popup chỉ đọc).\nAfter:\n– Đóng popup, kết thúc mạch lọc sâu '
                                          '(mở lại không còn nút Quay lại); màn báo cáo giữ nguyên bộ lọc, trang, cấp đang bung.'),
       ])
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “con số này là những nhu cầu nào”: của khách nào, lĩnh vực / nhóm ngành gì, thị trường nào, ai chủ trì, họp ngày '
    'nào, đang ở trạng thái gì, đã có dự án TKT chưa — để nghiệm thu được từng con số và để Sales hành động tiếp.',
    'Là popup (không chuyển màn, không bung trong bảng): giữ nguyên bộ lọc, trang và cấp đang bung của báo cáo; đóng là quay lại đúng '
    'chỗ. Bảng báo cáo nhiều cấp không chứa nổi 14 cột chi tiết của từng nhu cầu.',
    'Ràng buộc khớp số: số dòng popup (trước bộ lọc popup) = con số đã bấm; cùng kỳ, phạm vi quyền và bộ lọc báo cáo. Đo dev: ô Tổng 501 '
    '→ 501 dòng; ô Hết hạn, đã đóng 31 → 31 dòng; dòng Dịch vụ ô tô 438 → 438; cột Chuyển đổi 24 → 24.',
    'Người dùng làm tiếp: tìm, lọc, bấm chip, lọc sâu theo KPI, sắp xếp, mở meeting / lịch sử khách / dự án, tạo dự án, In, Xuất Excel. '
    'Mỗi lần mở popup mới: bộ lọc, sắp xếp, thu gọn về mặc định; mở lại từ chính popup (KPI, Quay lại) giữ kích thước.',
])
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô / tiền khối Tổng nhu cầu trong kỳ, dòng tiêu đề phần', 'Mọi nhu cầu của tập dữ liệu', 'Tổng nhu cầu trong kỳ / tên phần',
     'Không ẩn ô nào'),
    ('Ô Tổng nhu cầu còn hiệu lực theo dõi', 'Nhu cầu kỳ trước còn hiệu lực', 'Tổng nhu cầu còn hiệu lực theo dõi', 'Không'),
    ('Ô Tổng nhu cầu phát sinh trong kỳ', 'Nhu cầu họp trong kỳ', 'Tổng nhu cầu phát sinh trong kỳ', 'Không'),
    ('Ô / tiền khối Tổng nhu cầu bị đóng trong kỳ', 'Chuyển đổi + Đóng trong kỳ', 'Tổng nhu cầu bị đóng trong kỳ', 'Không'),
    ('Ô Chuyển đổi thành dự án TKT; “tử / mẫu” hộp KPI 1, 2', 'Nhu cầu Đã lập dự án TKT trong kỳ', 'Chuyển đổi thành dự án TKT / tên hộp '
                                                                                                  'KPI', 'Ẩn Trạng thái'),
    ('Ô Hết hạn, đã đóng; “tử / mẫu” hộp KPI 3', 'Nhu cầu Đóng trong kỳ', 'Hết hạn, đã đóng / tên hộp KPI',
     'Ẩn Trạng thái; không có hộp KPI'),
    ('Số / tiền ở dòng phần I (Lĩnh vực / Nhóm ngành)', 'Nhu cầu của lĩnh vực (và nhóm ngành)', 'Tên lĩnh vực / nhóm ngành',
     'Ẩn Lĩnh vực (+ Nhóm ngành)'),
    ('Số / tiền ở dòng phần II (Tỉnh / Khu vực)', 'Nhu cầu của tỉnh (và khu vực)', 'Tên tỉnh / khu vực', 'Ẩn Tỉnh (+ Khu vực)'),
    ('Số / tiền ở dòng phần III (Phòng ban / Bộ phận / Nhân viên)', 'Nhu cầu của phòng / bộ phận / nhân viên chủ trì',
     'Tên phòng / bộ phận / nhân viên', 'Bộ ô lọc theo khách hàng; ẩn Phòng ban chủ trì (+ cấp dưới đã cố định)'),
    ('Số / tiền ở dòng phần IV (Khách hàng ▸ …)', 'Nhu cầu của khách (giao các cấp tổ chức)', 'Tên khách / phòng / nhân viên',
     'Bộ ô lọc theo khách hàng; ẩn Khách hàng và các cấp đã cố định'),
    ('Cột Chuyển đổi thành công / Đóng của một dòng', 'Nhu cầu của dòng ∩ Chuyển đổi (hoặc Đóng)', 'Tên dòng',
     'Ẩn ô của các cấp đã cố định + Trạng thái'),
    ('“tử / mẫu” hộp KPI trong popup', 'Tập đang xem ∩ Chuyển đổi (hoặc Đóng)', 'Tên hộp KPI', 'Ẩn Trạng thái; hiện Quay lại'),
])
k += 1
d.p('2.5.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('“Tập popup” = các nhu cầu của con số đã bấm (cùng kỳ, phạm vi, bộ lọc báo cáo), sau đó áp bộ lọc riêng của popup.')
d.data_table([
    ('Dòng meta “n nhu cầu · tiền đ”', 'n = số dòng sau bộ lọc popup; tiền = tổng giá trị của chúng. “đang lọc trong M” khi n ≠ M.', '—'),
    ('Số “n / M nhu cầu”', 'M = số nhu cầu của con số bấm trước bộ lọc popup (= con số trên màn báo cáo).', '—'),
    ('Hộp Tỷ lệ chuyển đổi thành công', 'Nhu cầu của tập popup thuộc nhóm Chuyển đổi ÷ số nhu cầu tập popup.', TIP_KPI_POP1),
    ('Hộp Thành công / tổng nhu cầu đóng', 'Chuyển đổi ÷ (Chuyển đổi + Đóng) trong tập popup.', TIP_KPI_POP2),
    ('Hộp Thất bại / tổng nhu cầu đóng', 'Đóng ÷ (Chuyển đổi + Đóng) trong tập popup. Không hiện khi tập là nhu cầu Đóng.', TIP_KPI_POP3),
    ('Chip phân bổ (Lĩnh vực KD / Thị trường / Phòng ban)', 'Đếm nhu cầu tập popup theo từng mục; % = số ÷ tổng tập popup (1 chữ số); '
                                                           'xếp số giảm dần; bỏ cơ cấu đã cố định. Phòng ban theo hồ sơ chủ trì.', '—'),
    ('Cột Trạng thái / Đóng <ngày>', 'Trạng thái hiện tại của nhu cầu và ngày đóng.', '—'),
    ('Nhãn “Kỳ trước”', 'Nhu cầu thuộc nhóm còn hiệu lực theo dõi (họp trước ngày đầu kỳ).', '—'),
])

# ------------------------------------------------------------ 2.6 panel meeting
k = fr(6, 'Xem chi tiết meeting',
       rule=('- Màn Xem chi tiết.', 'detail'),
       intro=dict(
           ten='Xem chi tiết meeting thu thập nhu cầu',
           mota='Panel trượt bên phải, mở ĐÈ lên popup danh sách khi bấm tên meeting: thông tin cuộc họp, thành phần, kết luận, khảo sát '
                'nhu cầu và khối “Nhu cầu thu thập được” của chính dòng đã bấm; nút Tạo dự án TKT, Xem biên bản, Xem chi tiết.',
           tacnhan=TN, dieukien=DK_POP,
           chinh='1. Người dùng bấm tên meeting ở cột Meeting thu thập nhu cầu.\n'
                 '2. Hệ thống mở panel (popup danh sách vẫn mở phía sau), tải chi tiết meeting.\n'
                 '3. Panel hiện tiêu đề (tên meeting, loại, trạng thái, mã, giờ họp) và các khối thông tin + khối Nhu cầu thu thập được.\n'
                 '4. Người dùng bấm Xem biên bản (mục 2.8), Xem chi tiết (màn chi tiết meeting ở tab mới), Tạo dự án TKT (mục 2.9), Sửa '
                 '(nếu được phép) hoặc × để đóng.',
           phu='• Đang tải → “Đang tải chi tiết…”.\n'
               '• Không có quyền xem meeting / lỗi → thông báo “Không tải được chi tiết”.\n'
               '• Meeting chưa lập biên bản → ẩn Xem biên bản.\n'
               '• Nút Sửa chỉ hiện khi người dùng được sửa meeting; bấm → chuyển sang màn sửa meeting (rời báo cáo).\n'
               '• Đóng panel → thấy lại popup danh sách đúng trang, bộ lọc.',
           dacbiet=None),
       layout=dict(menu=MENU + ' => Bấm số liệu => Tên meeting', shot=shot('05_meeting'), shot_caption='Panel chi tiết meeting',
                   note='Panel mở đè lên popup Danh sách nhu cầu chi tiết.'),
       ui_kw=dict(required=False),
       ui=[
           ('Đầu panel', 'Label', 'Hiển thị', '–', 'Theo dữ liệu',
            ['- Tên meeting, loại “Meeting”, trạng thái (chấm màu), mã meeting', '- Giờ họp “dd/mm/yyyy · hh:mm–hh:mm”',
             '- Nút × đóng panel']),
           ('Khối thông tin meeting', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- Thông tin cuộc họp (loại, hình thức, địa điểm, mục tiêu)', '- Khách hàng & người liên hệ, Thành phần tham dự',
             '- Kết luận cuộc họp, Khảo sát nhu cầu khách hàng', '- Thông tin khác (người tạo…)']),
           ('Khối Nhu cầu thu thập được', 'Label', 'Read-only', '–', 'Theo dòng đã bấm',
            ['- Khách hàng “<mã> - <tên>”', '- Thị trường / Khu vực kinh doanh', '- Kinh doanh chủ trì “<tên> — <phòng ban>”',
             '- Lĩnh vực công ty kinh doanh, Nhóm ngành', '- Trạng thái nhu cầu (màu)', '- Tổng giá trị đầu tư dự kiến',
             '- Thời gian dự kiến triển khai', '- Nhu cầu dịch vụ sửa chữa Có / Không', '- Dự án TKT: mã hoặc “Chưa tạo”']),
           ('Nút Tạo dự án TKT', 'Button', 'Enable / Ẩn', '–', 'Ẩn khi thiếu quyền',
            ['- Hiện khi có Q2, nhu cầu Đang theo dõi, chưa có dự án', '- Bấm → mục 2.9']),
           ('Nút Xem biên bản', 'Button', 'Enable / Ẩn', '–', 'Theo dữ liệu', ['- Hiện khi meeting đã lập biên bản', '- Bấm → mục 2.8']),
           ('Nút Xem chi tiết', 'Button', 'Enable', '–', 'Hiển thị', '- Mở màn chi tiết meeting ở tab mới.'),
           ('Nút Sửa', 'Button', 'Enable / Ẩn', '–', 'Ẩn', '- Chỉ khi người dùng được sửa meeting; chuyển sang màn sửa meeting.'),
       ],
       ev=[
           ('Bấm tên meeting', 'Click', 'Before:\n– Dòng có meeting.\nDuring:\n– Tải chi tiết meeting (máy chủ kiểm quyền xem, nới theo phạm '
                                        'vi báo cáo).\nAfter:\n– Hiện panel; lỗi → “Không tải được chi tiết”.'),
           ('Bấm Xem chi tiết', 'Click', 'After:\n– Mở màn chi tiết meeting ở tab mới; panel giữ nguyên.'),
           ('Bấm Sửa', 'Click', 'Before:\n– Chỉ khi được phép.\nAfter:\n– Chuyển sang màn sửa meeting.'),
           ('Bấm × / nền mờ', 'Click', 'After:\n– Đóng panel, popup danh sách giữ nguyên.'),
       ])
d.p('2.6.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “nhu cầu này thu thập ở cuộc họp nào, ai chủ trì, ai dự, khách nói gì” mà không phải mở màn meeting.',
    'Là panel đè lên popup: giữ nguyên danh sách đang lọc phía sau; đóng là xem tiếp dòng khác.',
    'Khối “Nhu cầu thu thập được” lấy đúng dòng đã bấm nên luôn khớp dòng trong popup (cùng giá trị, trạng thái, dự án).',
    'Từ panel làm tiếp: Xem biên bản, mở màn chi tiết meeting, Tạo dự án TKT, Sửa meeting (khi được phép).',
])

# ------------------------------------------------------------ 2.7 lịch sử meeting KH
k = fr(7, 'Xem lịch sử meeting với khách hàng',
       rule=('- Màn Danh sách, Phân trang.', 'list'),
       intro=dict(
           ten='Xem lịch sử meeting với khách hàng',
           mota='Popup mở đè lên popup danh sách khi bấm icon lịch sử ở cột Khách hàng: mọi meeting (mọi loại) đã Hoàn thành với khách '
                'đó trong phạm vi quyền của báo cáo, sắp cũ → mới, 20 dòng/trang.',
           tacnhan=TN, dieukien=DK_POP,
           chinh='1. Người dùng bấm icon lịch sử cạnh tên khách hàng.\n'
                 '2. Hệ thống mở popup “Lịch sử meeting với khách hàng”, dòng phụ “Khách hàng: <tên>”, tải trang 1.\n'
                 '3. Người dùng bấm tên meeting (tab mới), icon Xem biên bản (mục 2.8), bấm tiêu đề Thời gian họp để đảo chiều, lật '
                 'trang, hoặc đóng.',
           phu='• Đang tải → “Đang tải lịch sử meeting…”.\n'
               '• Không có meeting → “Chưa có meeting nào đã hoàn thành với khách hàng này”.\n'
               '• Meeting chưa có biên bản → không có icon Xem biên bản.\n'
               '• Mở lại popup → về trang 1, chiều cũ → mới.',
           dacbiet=None),
       layout=dict(menu=MENU + ' => Bấm số liệu => Lịch sử meeting với khách hàng', shot=shot('07_history'),
                   shot_caption='Popup Lịch sử meeting với khách hàng', note='Popup mở đè lên popup Danh sách nhu cầu chi tiết.'),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề popup', 'Label', 'Hiển thị', '–', 'Theo dữ liệu',
            ['- “Lịch sử meeting với khách hàng”', '- Dòng phụ “Khách hàng: <tên khách>” (chữ nhạt)', '- Nút × đóng']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Liên tục qua các trang.'),
           ('Cột Tên meeting', 'Link', 'Enable', '–', 'Theo dữ liệu',
            ['- Bấm → màn chi tiết meeting ở tab mới (rê chuột: “Mở chi tiết meeting ở tab mới”)',
             '- Dòng dưới: icon Xem biên bản (chỉ khi đã lập biên bản) → mục 2.8']),
           ('Cột Thời gian họp', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', 'Theo dữ liệu',
            ['- “Từ …” / “Đến …”; trống “—”', '- Bấm tiêu đề → đảo chiều sắp xếp (cũ → mới mặc định)']),
           ('Cột Người chủ trì', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- “Chưa xác định người chủ trì” khi thiếu.'),
           ('Cột Người liên hệ KH', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Trống: “—”.'),
           ('Cột Nhu cầu', 'Table/Grid', 'Read-only', 'Có / Không', 'Theo dữ liệu', '- Meeting có ghi nhu cầu đầu tư hay không.'),
           ('Thanh phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '20', '- “Hiển thị a–b / n meeting”; phân trang ở máy chủ.'),
       ],
       ev=[
           ('Mở popup', 'System', 'Before:\n– Xoá dữ liệu khách trước.\nDuring:\n– Lấy meeting Hoàn thành của khách trong phạm vi báo cáo.\n'
                                  'After:\n– Hiển thị trang 1, cũ → mới.'),
           ('Bấm tiêu đề Thời gian họp', 'Click', 'After:\n– Đảo chiều, về trang 1, tải lại từ máy chủ.'),
           ('Lật trang / đổi số dòng', 'Click', 'After:\n– Tải trang tương ứng.'),
           ('Bấm × / Esc', 'Click', 'After:\n– Đóng popup, popup danh sách giữ nguyên.'),
       ])
d.p('2.7.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “khách này đã được chăm sóc mấy lần, lần nào, ai chủ trì, có nêu nhu cầu không” — lịch sử làm việc, không chỉ meeting thu '
    'thập của báo cáo.',
    'Là popup đè lên danh sách: không mất danh sách đang lọc.',
    'Phạm vi dùng lại đúng phạm vi quyền của báo cáo nên không rộng / hẹp hơn chính báo cáo; số dòng = số meeting Hoàn thành của khách '
    'trong phạm vi (đo dev: MR HOANG A — 2 meeting).',
    'Làm tiếp: mở meeting ở tab mới, xem biên bản, đảo chiều, lật trang; mở lại thì về mặc định.',
])
k += 1
d.p('2.7.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.data_table([
    ('Danh sách meeting', 'Meeting của khách hàng có trạng thái Hoàn thành, MỌI loại meeting, trong phạm vi quyền của báo cáo (Phần 2); '
                          'sắp theo thời gian họp.', '—'),
    ('Cột Nhu cầu', '“Có” khi meeting có ít nhất 1 dòng nhu cầu đầu tư.', '—'),
    ('Icon Xem biên bản', 'Hiện khi meeting đã lập biên bản.', '—'),
])

# ------------------------------------------------------------ 2.8 biên bản
k = fr(8, 'Xem biên bản cuộc họp',
       rule=('- Màn Xem chi tiết.', 'detail'),
       intro=dict(
           ten='Xem trước biên bản cuộc họp',
           mota='Popup xem trước bản in biên bản cuộc họp (A4 dọc) mở từ nút Xem biên bản của panel chi tiết meeting hoặc icon trong popup '
                'Lịch sử meeting; có nút In.',
           tacnhan=TN, dieukien=DK_POP + '\n4. Meeting đã lập biên bản.',
           chinh='1. Người dùng bấm Xem biên bản.\n2. Hệ thống mở popup “Xem biên bản cuộc họp”, tải bản in.\n'
                 '3. Người dùng bấm In để in, hoặc × để đóng.',
           phu='• Đang tải → “Đang tải dữ liệu in…”, nút In khoá.\n• Không có nội dung → “Không có dữ liệu để in”; lỗi → “Không tải được '
               'dữ liệu in” (hoặc câu lỗi máy chủ trả).\n• Meeting chưa lập biên bản → không có nút / icon Xem biên bản (máy chủ không '
               'dựng được bản in).\n• Bấm (x) → đóng popup, panel chi tiết meeting hoặc popup lịch sử phía sau giữ nguyên.',
           dacbiet=None),
       layout=dict(menu=MENU + ' => Bấm số liệu => Tên meeting => Xem biên bản', shot=shot('06_bienban'),
                   shot_caption='Popup Xem biên bản cuộc họp'),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề popup', 'Label', 'Hiển thị', '–', 'Hiển thị', '- “Xem biên bản cuộc họp”, nút In, nút ×.'),
           ('Bản xem trước', 'Label', 'Read-only', 'A4 dọc', 'Theo dữ liệu',
            ['- “BIÊN BẢN CUỘC HỌP (MEETING RECORD)”, số biên bản, ngày lập, thông tin cuộc họp, nội dung, kết luận, chữ ký']),
           ('Nút In', 'Button', 'Enable / Disable', '–', 'Hiển thị', ['- Khoá khi đang tải', '- Bấm → hộp thoại in của trình duyệt']),
       ],
       ev=[
           ('Bấm Xem biên bản', 'Click', 'Before:\n– Meeting đã có biên bản.\nDuring:\n– Tải bản in.\nAfter:\n– Hiển thị bản xem trước.'),
           ('Bấm In', 'Click', 'After:\n– Mở hộp thoại in của trình duyệt.'),
           ('Bấm ×', 'Click', 'After:\n– Đóng popup, panel / popup phía sau giữ nguyên.'),
       ])
d.p('2.8.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời “biên bản đã chốt với khách ghi gì” — căn cứ của nhu cầu trên báo cáo.',
    'Là popup xem trước: không rời báo cáo, in được ngay.',
    'Nội dung là biên bản của đúng meeting đã bấm.',
    'Làm tiếp: In hoặc đóng.',
])

# ------------------------------------------------------------ 2.9 Tạo dự án
fr(9, 'Tạo / mở dự án TKT từ nhu cầu', usecase=('FR-09', 'Tạo dự án TKT từ nhu cầu', 'crud', A2),
   rule=('- Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX.', 'create'),
   intro=dict(
       ten='Tạo dự án TKT từ nhu cầu đang theo dõi / mở dự án đã lập',
       mota='Từ popup danh sách (nút Tạo mới ở cột Dự án TKT) hoặc panel meeting (nút Tạo dự án TKT), mở form Thêm mới dự án TKT ở TAB '
            'MỚI với khách hàng và nhu cầu chọn sẵn. Việc lưu và gắn nhu cầu làm ở form dự án; báo cáo không tạo tại chỗ. Mã dự án đã '
            'có thì bấm để mở màn dự án ở tab mới.',
       tacnhan='Người dùng có quyền thực hiện chức năng: quyền “Xem danh sách dự án tiền khả thi” (mức bất kỳ) — nút Tạo mới / Tạo dự án TKT chỉ hiện khi có quyền này; mở mã dự án thì không cần.',
       dieukien=DK_POP + '\n4. Nhu cầu Đang theo dõi, chưa có dự án; người dùng có quyền Q2.',
       chinh='1. Người dùng bấm Tạo mới (popup) hoặc Tạo dự án TKT (panel).\n'
             '2. Hệ thống mở tab mới: form Thêm mới dự án TKT, ô Khách hàng (mã + tên) và ô Nhu cầu khách hàng chọn sẵn.\n'
             '3. Người dùng điền và lưu ở form dự án (theo SRS màn Dự án TKT).\n'
             '4. Khi lưu thành công: nhu cầu chuyển “Đã lập dự án TKT”, ngày đóng = ngày lưu; báo cáo cập nhật ở lần tải lại.\n'
             '5. Với nhu cầu đã có dự án: người dùng bấm mã dự án → màn chi tiết dự án ở tab mới.',
       phu='• Không có Q2 → không có nút; ô hiện “—”.\n'
           '• Bỏ / đổi nhu cầu khi sửa dự án → nhu cầu cũ về Đang theo dõi, xoá ngày đóng.\n'
           '• Tab báo cáo giữ nguyên bộ lọc, popup đang mở.',
       dacbiet='1 dự án gắn đúng 1 nhu cầu; nhu cầu đã gắn dự án khác không chọn lại được ở form dự án.'),
   layout=dict(menu=MENU + ' => Bấm số liệu => Tạo mới', shot=shot('09_drill_carried'),
               shot_caption='Nút Tạo mới ở cột Dự án TKT (kỳ Quý này, nhu cầu còn hiệu lực theo dõi)'),
   extra=[(shot('09b_create_project'), 'Form Thêm mới dự án TKT mở ở tab mới, khách hàng + nhu cầu chọn sẵn (không lưu)')],
   ui=[
       ('Nút Tạo mới (cột Dự án TKT)', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn khi thiếu quyền',
        ['- Hiện khi có Q2, nhu cầu Đang theo dõi, chưa có dự án', '- Bấm → form Thêm mới dự án TKT ở tab mới']),
       ('Nút Tạo dự án TKT (panel meeting)', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn khi thiếu quyền', '- Như nút Tạo mới.'),
       ('Mã dự án TKT', 'Link', 'Enable', '–', '–', 'Theo dữ liệu',
        ['- Rê chuột: “Xem dự án <mã>”', '- Bấm → màn chi tiết dự án ở tab mới']),
       ('Ô Khách hàng (form dự án)', 'Dropdown', 'Enable', '–', 'Có', 'Khách của nhu cầu', '- Điền sẵn mã + tên khách.'),
       ('Ô Nhu cầu khách hàng (form dự án)', 'Dropdown', 'Enable', '–', 'Không', 'Nhu cầu đã bấm', '- Chọn sẵn nhu cầu.'),
   ],
   ev=[
       ('Bấm Tạo mới / Tạo dự án TKT', 'Click',
        'Before:\n– Kiểm quyền Q2 (nút chỉ hiện khi có).\nDuring:\n– Mở tab mới form dự án với khách + nhu cầu.\nAfter:\n– Tab báo cáo '
        'giữ nguyên.'),
       ('Lưu dự án (ở form dự án)', 'Click',
        'Before:\n– Kiểm tra theo SRS màn Dự án TKT.\nDuring:\n– Lỗi → báo tại form dự án, không gắn nhu cầu.\nAfter:\n– Nhu cầu → Đã lập '
        'dự án TKT, ngày đóng = hôm nay; ghi lịch sử nhu cầu.'),
       ('Bấm mã dự án', 'Click', 'After:\n– Mở màn chi tiết dự án ở tab mới (màn đó tự kiểm quyền).'),
   ])

# ------------------------------------------------------------ 2.10 In
fr(10, 'In báo cáo', usecase=('FR-10', 'In báo cáo', 'io', A1),
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(
       ten='In báo cáo / In danh sách nhu cầu',
       mota='Nút In báo cáo mở popup chọn 1 trong 2 bản in (In bảng theo dõi / In danh sách chi tiết) rồi mở popup xem trước A4 ngang có '
            'letterhead công ty của người in; nút In danh sách trong popup 2.5 in đúng danh sách đang xem. Bản in bám bộ lọc đang áp.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm In báo cáo.\n'
             '2. Hệ thống mở popup “In báo cáo” (mặc định In bảng theo dõi).\n'
             '3. Người dùng chọn bản in, bấm In.\n'
             '4. Hệ thống mở popup xem trước:\n'
             '   – In bảng theo dõi: “BÁO CÁO KẾT QUẢ CHĂM SÓC KHÁCH HÀNG TIỀM NĂNG”, dòng kỳ + bộ lọc, bảng chỉ tiêu + KPI, bảng theo '
             'dõi đủ mọi cấp, mọi trang.\n'
             '   – In danh sách chi tiết: “DANH SÁCH NHU CẦU KHÁCH HÀNG TIỀM NĂNG”, KPI, phân bổ theo cơ cấu, mọi nhu cầu của kỳ.\n'
             '5. Người dùng bấm In → hộp thoại in của trình duyệt.\n'
             '6. Trong popup 2.5, bấm In danh sách → xem trước danh sách với tên chỉ tiêu đã bấm + bộ lọc popup.',
       phu='• Bấm Hủy / × ở popup chọn → không in.\n'
           '• Không có dữ liệu → “Không có dữ liệu để in”; lỗi → “Không tải được dữ liệu in”.\n'
           '• Mở lại popup chọn → về In bảng theo dõi.',
       dacbiet='Bản in bảng theo dõi in ĐỦ mọi cấp và mọi trang (không phụ thuộc cấp đang bung / trang đang xem). Letterhead lấy theo '
               'công ty của người đang đăng nhập (báo cáo, không phải chứng từ).'),
   layout=dict(menu=MENU + ' => In báo cáo', shot=shot('08_print_opts'), shot_caption='Popup In báo cáo'),
   extra=[(shot('08b_print_summary'), 'Xem trước In bảng theo dõi'), (shot('08c_print_detail'), 'Xem trước In danh sách chi tiết'),
          (shot('08d_print_popup'), 'In danh sách từ popup ô Hết hạn, đã đóng')],
   ui=[
       ('Tiêu đề popup chọn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- “In báo cáo”, nút ×',
                                                                          '- “Bản in A4 ngang, bám đúng bộ lọc đang áp dụng.”']),
       ('Lựa chọn In bảng theo dõi', 'Radio', 'Enable', '–', 'Có', 'Đang chọn',
        ['- “Đúng bảng đang xem, kèm khối tổng hợp và kết quả KPI.”', '- Mặc định']),
       ('Lựa chọn In danh sách chi tiết', 'Radio', 'Enable', '–', 'Có', 'Không chọn',
        ['- “Từng nhu cầu một dòng, đủ cột Lĩnh vực KD ▸ Thị trường ▸ Khách hàng.”']),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không in.'),
       ('Nút In (popup chọn)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở popup xem trước.'),
       ('Popup xem trước', 'Popup', 'Hiển thị', 'A4 ngang', '–', 'Theo dữ liệu',
        ['- Tiêu đề “Xem trước báo cáo kết quả chăm sóc khách hàng tiềm năng” / “Xem trước danh sách nhu cầu khách hàng tiềm năng”',
         '- Nút In (khoá khi đang tải), nút ×']),
       ('Nội dung bản in bảng theo dõi', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Letterhead, tiêu đề, dòng kỳ + tiêu chí + bộ lọc', '- Bảng Chỉ tiêu / Số nhu cầu / Giá trị dự kiến / Kết quả KPI / Tỷ lệ',
         '- Bảng STT, Nội dung theo dõi, Số nhu cầu, Giá trị dự kiến, Chuyển đổi thành công, Tỷ lệ thành công, Đóng, Tỷ trọng giá trị']),
       ('Nội dung bản in danh sách', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Letterhead, tiêu đề, tên chỉ tiêu (khi in từ popup), dòng bộ lọc + bộ lọc popup', '- KPI, Phân bổ nhu cầu theo cơ cấu',
         '- Bảng: STT, Lĩnh vực KD, Nhóm ngành, Tỉnh / TP, Khu vực kinh doanh, Phòng ban, Bộ phận, Kinh doanh chủ trì, Khách hàng, '
         'Giá trị dự kiến, Triển khai, Meeting thu thập nhu cầu, Trạng thái…']),
       ('Nút In danh sách (popup 2.5)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- In đúng tập đang xem trong popup.'),
   ],
   ev=[
       ('Bấm In báo cáo', 'Click', 'After:\n– Mở popup chọn, mặc định In bảng theo dõi.'),
       ('Bấm In (popup chọn)', 'Click',
        'Before:\n– Đóng popup chọn.\nDuring:\n– Lấy bản in theo bộ lọc đang áp (bản danh sách: mọi nhu cầu của kỳ, không theo ô số).\n– '
        'Lỗi → “Không tải được dữ liệu in”.\nAfter:\n– Hiển thị xem trước.'),
       ('Bấm In danh sách (popup 2.5)', 'Click', 'During:\n– Lấy bản in theo con số đã bấm + bộ lọc popup.\nAfter:\n– Hiển thị xem trước.'),
       ('Bấm In (xem trước)', 'Click', 'After:\n– Mở hộp thoại in của trình duyệt; không ghi lịch sử.'),
   ])

# ------------------------------------------------------------ 2.11 Xuất Excel
fr(11, 'Xuất Excel', usecase=('FR-11', 'Xuất Excel', 'io', A1),
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(
       ten='Xuất Excel báo cáo / danh sách nhu cầu',
       mota='Nút Xuất Excel ở khối bộ lọc tải file báo cáo theo bộ lọc đang áp; nút Xuất Excel danh sách trong popup 2.5 tải danh sách '
            'nhu cầu đang xem. Tải trực tiếp, không có cửa sổ chọn trường.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm Xuất Excel.\n'
             '2. Hệ thống tải file ' + FILE1 + ': tiêu đề “BÁO CÁO KẾT QUẢ CHĂM SÓC KHÁCH HÀNG TIỀM NĂNG”, dòng kỳ + bộ lọc, “I. TỔNG '
             'HỢP KỲ”, “II. KẾT QUẢ KPI”, “III. BẢNG THEO DÕI” (đủ mọi cấp, 8 cột).\n'
             '3. Trong popup 2.5, người dùng bấm Xuất Excel danh sách → tải file ' + FILE2 + ' (18 cột cố định: STT, Lĩnh vực công ty kinh '
             'doanh, Nhóm ngành, Tỉnh / Thành phố, Khu vực kinh doanh, Phòng ban chủ trì, Bộ phận, Kinh doanh chủ trì, Mã KH, Khách hàng, '
             'Giá trị đầu tư dự kiến, Thời gian triển khai, DV sửa chữa, Meeting thu thập nhu cầu, Trạng thái, Ngày đóng, Dự án TKT…).',
       phu='• Lỗi khi tạo đường tải → thông báo ' + XLS_ERR + '.\n• Không có dữ liệu → file vẫn tạo, chỉ có tiêu đề / dòng tiêu đề cột.',
       dacbiet='Ô số ghi số thô có định dạng phân cách nghìn, tỷ lệ định dạng %. File danh sách không theo thứ tự cột của popup (cố định '
               '18 cột). File không có letterhead công ty (xem ghi chú Phần 4 BR-11).'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('01_main'), shot_caption='Nút Xuất Excel ở khối bộ lọc'),
   extra=[(shot('04_drill'), 'Nút Xuất Excel danh sách ở chân popup Danh sách nhu cầu chi tiết')],
   ui=[
       ('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải ' + FILE1 + '.'),
       ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Trong popup 2.5; tải ' + FILE2 + '.'),
       ('File Excel báo cáo', 'Table/Grid', 'Read-only', '.xlsx', '–', '–',
        ['- Tiêu đề + dòng kỳ / bộ lọc', '- I. TỔNG HỢP KỲ: Chỉ tiêu / Số nhu cầu / Giá trị dự kiến',
         '- II. KẾT QUẢ KPI: Chỉ tiêu KPI / Tỷ lệ / Tử số / Mẫu số',
         '- III. BẢNG THEO DÕI: STT, Nội dung theo dõi, Số nhu cầu, Giá trị dự kiến, Chuyển đổi thành công, Tỷ lệ thành công, Đóng, Tỷ '
         'trọng giá trị — đủ mọi cấp']),
       ('File Excel danh sách', 'Table/Grid', 'Read-only', '.xlsx', '–', '–',
        ['- 18 cột cố định, mỗi nhu cầu 1 dòng', '- Theo con số đã bấm + bộ lọc popup']),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + XLS_ERR),
   ],
   ev=[
       ('Bấm Xuất Excel', 'Click', 'Before:\n– Lấy bộ lọc đang áp.\nDuring:\n– Máy chủ dựng file từ cùng số liệu màn hình.\nAfter:\n– Trình '
                                   'duyệt tải file; không ghi lịch sử.'),
       ('Bấm Xuất Excel danh sách', 'Click', 'Before:\n– Lấy con số đã bấm + bộ lọc popup.\nAfter:\n– Tải file danh sách.'),
   ])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Báo cáo kết quả chăm sóc khách hàng tiềm năng; không lặp lại các quy tắc '
           'đã có trong SRS quy tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Nguồn nhu cầu', ['– Nhu cầu đầu tư trên biên bản meeting “Họp tìm hiểu & Giới thiệu sản phẩm” trạng thái Hoàn thành, khách '
                                'trả lời CÓ nhu cầu đầu tư.', '– 1 nhu cầu = 1 nhóm ngành; ngày phát sinh = ngày họp.'],
     ['Xem báo cáo', 'Popup', 'In', 'Xuất Excel']),
    ('BR-02', 'Tập dữ liệu của kỳ', ['– Ngày họp ≤ cuối kỳ và chưa đóng trước đầu kỳ; áp phạm vi quyền + bộ lọc.',
                                     '– Mọi con số (khối, KPI, bảng, popup, in, Excel) tính từ MỘT tập này.'],
     ['Xem báo cáo', 'Lọc', 'Popup', 'In', 'Xuất Excel']),
    ('BR-03', 'Phân nhóm chỉ tiêu', ['– Còn hiệu lực = họp trước kỳ, chưa đóng tới đầu kỳ; Phát sinh = họp trong kỳ; Tổng = 2 nhóm cộng.',
                                     '– Chuyển đổi = Đã lập dự án TKT, ngày đóng trong kỳ; Đóng = trạng thái Đóng, ngày đóng trong kỳ.'],
     ['Xem báo cáo', 'Popup']),
    ('BR-04', 'KPI', ['– Chuyển đổi ÷ Tổng; Chuyển đổi ÷ Bị đóng; Đóng ÷ Bị đóng; ×100, 1 chữ số; mẫu 0 → 0.0%.',
                      '– Trong popup tính trên danh sách đang lọc; tập Đóng không có KPI.'], ['Xem báo cáo', 'Popup']),
    ('BR-05', 'Bảng chi tiết báo cáo', ['– 4 phần theo tiêu chí; dòng tiêu đề phần mang số cả phần; dòng con = giao các cấp cha.',
                                        '– Tổ chức theo hồ sơ người chủ trì; xếp theo giá trị giảm dần; nhóm không xác định cuối cấp.',
                                        '– Phân trang 20 dòng cấp 1 / trang, cắt trên dữ liệu đã nạp.'], ['Xem báo cáo', 'Chọn cấp']),
    ('BR-06', 'Vòng đời nhu cầu', ['– Đang theo dõi → Đã lập dự án TKT khi gắn vào dự án (ngày đóng = ngày lưu dự án).',
                                   '– → Đóng khi hết hạn T + N (tác vụ hằng ngày, ngày đóng = ngày hết hạn; N = 0 không tự đóng) hoặc '
                                   'Sales đóng tay (ngày đóng = ngày bấm, bắt buộc ghi chú).',
                                   '– Bỏ nhu cầu khỏi dự án → về Đang theo dõi, xoá ngày đóng.'], ['Xem báo cáo', 'Tạo dự án TKT']),
    ('BR-07', 'Phạm vi quyền', ['– Mức Tổng công ty: tất cả; Công ty: meeting công ty mình + mình chủ trì; Phòng ban: phòng / bộ phận '
                                'quản lý + mình chủ trì; không quyền: meeting mình chủ trì / tham dự.',
                                '– Xét theo đơn vị ghi trên meeting; không chặn quyền ở cổng.'], ['Tất cả chức năng']),
    ('BR-08', 'Bộ lọc', ['– Mỗi tiêu chí chỉ hiện khối lọc của nó; đổi tiêu chí xoá ô không còn hiện.',
                         '– Danh mục ô lọc chỉ gồm mục có nhu cầu trong kỳ; ô cha – con xoá ô con khi đổi cha.'], ['Lọc', 'Popup']),
    ('BR-09', 'Popup danh sách', ['– Số dòng (trước lọc popup) = con số bấm; ô của cấp đã cố định bị ẩn và không lọc ngầm.',
                                  '– Lọc ở máy chủ; sắp xếp, phân trang tại chỗ.'], ['Popup']),
    ('BR-10', 'Tạo dự án TKT', ['– Chỉ nhu cầu Đang theo dõi, chưa có dự án, người có quyền Xem danh sách dự án TKT.',
                                '– Mở form ở tab mới; 1 dự án gắn đúng 1 nhu cầu.'], ['Tạo dự án TKT']),
    ('BR-11', 'In / Xuất Excel', ['– Bám bộ lọc đang áp, đủ mọi cấp / mọi trang; letterhead bản in theo công ty người in.',
                                  '– Excel ô số là số thật; hiện file chưa có letterhead công ty.'], ['In', 'Xuất Excel']),
    ('BR-12', 'Chỉ đọc', ['– Màn không ghi dữ liệu; xem, in, xuất không ghi lịch sử.',
                          '– Kỳ không có nhu cầu: bảng không hiện dòng nào (chưa có chữ thông báo rỗng).'], ['Tất cả chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây đọc hoặc ghi ngược dữ liệu của Báo cáo kết quả chăm sóc khách hàng tiềm năng (meeting thu thập, nhu cầu và '
    'vòng đời nhu cầu, dự án TKT, danh mục lĩnh vực / khách hàng). Báo cáo chỉ đọc, không ghi lại màn nào.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (lập meeting “Họp tìm hiểu & Giới thiệu sản phẩm”, biên bản khảo sát nhu cầu đầu tư, người chủ trì, '
                     'khách hàng = nguồn nhu cầu; panel chi tiết, Xem chi tiết, Sửa, biên bản mở từ báo cáo)', 'Meeting'),
    ('2', 'Meeting', 'Nhu cầu khách hàng (Sales đóng nhu cầu thủ công → trạng thái Đóng, ngày đóng = ngày bấm; bàn giao nhu cầu)', 'Meeting'),
    ('3', 'CSKH trước bán', 'Dự án TKT (form Thêm mới / Sửa gắn nhu cầu → Đã lập dự án TKT, bỏ gắn → Đang theo dõi; mở từ nút Tạo mới / '
                            'mã dự án của popup)', 'CSKH trước bán'),
    ('4', 'CSKH trước bán', 'Báo cáo tổng hợp CSKH tiềm năng (cùng nguồn nhu cầu; dùng chung popup Lịch sử meeting với khách hàng)',
     'CSKH trước bán -> Báo cáo thị trường'),
    ('5', 'CSKH trước bán', 'Nhóm ngành (tên nhóm ngành trên nhu cầu, cấp 2 phần I)', 'CSKH trước bán -> Danh mục'),
    ('6', 'Danh mục dùng chung', 'Lĩnh vực Công ty kinh doanh (tên lĩnh vực phần I; Thời gian hiệu lực nhu cầu N quyết định hạn tự đóng)',
     'Danh mục dùng chung -> Catalog kinh doanh'),
    ('7', 'Danh mục dùng chung', 'Khách hàng (mã, tên, khu vực kinh doanh của khách → phần II, phần IV)', 'Danh mục dùng chung -> Đối tác'),
    ('8', 'Danh mục dùng chung', 'Khu vực kinh doanh (tỉnh của khu vực → Tỉnh / thành phố phần II)', 'Danh mục dùng chung -> Địa lý'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
