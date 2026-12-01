# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo kết quả meeting theo thị trường" (phân hệ CSKH trước bán › Báo cáo › Báo cáo thị trường) — xuất LẠI theo chuẩn
hiện hành (01/12/2026): form 2026-09-24 + quy định màn báo cáo (bảng Cách lấy dữ liệu, bảng popup mở từ số liệu, Mục đích thiết kế
popup) + chuẩn 04/11 (Mục lục trang riêng căn giữa, Phần 5 bảng 4 cột STT | Nhóm | Màn hình | Đường dẫn).

Chạy: python gen_srs.py  → SRS - Báo cáo kết quả meeting theo thị trường.docx
Bản cũ (form 2026-08-28, nhánh gop_db 03/10/2026, chưa có cấp Khu vực kinh doanh): gen_srs_cu.py — chỉ để tham khảo.
Khuôn chép: ../gop-db/hoat-dong-kho/gen_srs.py + ../gop-db/tong-hop-xuat-nhap-ton/gen_srs.py (khung, cách viết, Phần 5).
Nguồn đọc 01/12/2026 (nhánh develop cả 2 repo — commit #12091 báo cáo thị trường theo Khu vực kinh doanh):
  FE  pages/assign/report/meeting-by-market/{index.vue, components/MeetingByMarketSummary.vue, MeetingByMarketTable.vue,
      MeetingMembersModal.vue, MeetingAttendanceModal.vue}; components/report/ReportMeetingDetailDrawer.vue →
      pages/assign/my-todo/components/calendar/{WorkItemDetailDrawer.vue, drawer/MeetingDrawerBody.vue};
      components/print/ReportPrintPreviewModal.vue + utils/mixins/reportPrintPreviewMixin.js; components/V2BaseSmartFilterPanel.vue,
      V2BaseCompanyDepartmentFilter.vue, modal/filter-customization-modal.vue; utils/business-area-options.js;
      components/subsystem-menu/presale.js (nhóm "Báo cáo thị trường", mục không gắn quyền).
  BE  Modules/Assign/{Routes/api.php (GET assign/report/meeting-by-market, /export, /{meeting}/attendance — KHÔNG checkPermission),
      Http/Controllers/Api/V1/MeetingByMarketReportController.php, Services/Report/MeetingByMarketService.php,
      Support/CustomerBusinessArea.php (luật L1), Export/MeetingByMarketExport.php, Entities/Meeting/Meeting.php (canView ↔ phạm vi báo cáo)},
      resources/views/exports/assign/meeting_by_market_report.blade.php;
      app/Support/Permissions/Catalog/presale.php (mã presale.bao_cao_ket_qua_meeting_theo_thi_truong.view, scopes 2/3/4).
  Tài liệu: design.md, plan.md (Phase 13), gen_srs_cu.py.
Ảnh: ./mbm_shots — dev-hrm 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt). Kỳ mặc định (Tất cả) có 2.174 meeting.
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
sys.path.insert(0, os.path.join(HRM, '.plans', 'gop-db', 'phieu-theo-form-quoc-gia'))
from srs_docx_lib import SrsDoc  # noqa: E402
from srs_split_rows import split_ui_rows  # noqa: E402

TEN = 'Báo cáo kết quả meeting theo thị trường'
SHOTS = os.path.join(HERE, 'mbm_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => Báo cáo kết quả meeting theo thị trường'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn %s.' % TEN
EMPTY = '“Không có dữ liệu”'
LOADERR = '“Lỗi khi tải dữ liệu”'
TIP_TITLE = ('Theo dõi mỗi thị trường (tỉnh/thành ▸ khu vực kinh doanh) đã tổ chức bao nhiêu cuộc meeting với khách hàng nào, kết '
             'quả ra sao.')
CODE = 'presale.bao_cao_ket_qua_meeting_theo_thi_truong.view'
QNAME = 'Xem báo cáo kết quả meeting theo thị trường'
FILE = 'bao-cao-ket-qua-meeting-theo-thi-truong.xlsx'

A1 = 'Nhân viên kinh doanh'
A2 = 'Trưởng phòng / Ban giám đốc'
TN = ('Nhân viên kinh doanh; Trưởng phòng kinh doanh; Ban giám đốc; Người dùng đã đăng nhập (màn không chặn theo quyền — quyền chỉ '
      'quyết định phạm vi dữ liệu, Phần 2).')
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Người dùng đang ở màn %s, báo cáo đã nạp xong.' % TEN)
DKROW = DK + '\n3. Bảng có ít nhất 1 meeting.'

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/meeting-by-market', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_rail', 'Báo cáo thị trường': 'menu_nhom',
    'Báo cáo kết quả meeting theo thị trường': 'menu_muc',
    'Tìm kiếm nâng cao': 'btn_timkiemnangcao', 'Cài đặt bộ lọc': 'btn_caidatboloc', 'Thu gọn': 'btn_thugon',
    'Xuất Excel': 'btn_xuatexcel', '+N': 'chip_more', 'Xem lịch sử chấm công': 'btn_chamcong', 'Tên meeting': 'link_meeting',
    'Xem biên bản': 'btn_xembienban', 'Mã dự án TKT': 'chip_duan',
}.items() if os.path.exists(os.path.join(ICONS, v + '.png'))})

UI_OVER = {}
UI_EXPLICIT = {}


def fr(no, title, intro, layout, ui, ev, ui_kw=None, usecase=None, rule=None, extra=None):
    """Một chức năng 2.x: (Biểu đồ Usecase) · Giới thiệu · Layout · Mô tả giao diện · Event. Trả số mục con kế tiếp."""
    d.h3('2.%d %s' % (no, title))
    k = 1
    if usecase:
        d.p('2.%d.%d Biểu đồ Usecase' % (no, k))
        code, name, group, actor = usecase
        d.uc_figure(code, name, group, actor=actor, caption='Biểu đồ Use Case — %s %s' % (code, name))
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
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình %s thuộc phân hệ CSKH trước bán (nhóm Báo cáo thị trường), nhằm:' % TEN)
d.bullets([
    'Là căn cứ nghiệm thu báo cáo liệt kê các cuộc meeting CÓ GẮN KHÁCH HÀNG, nhóm theo 4 cấp Thị trường (tỉnh/thành) ▸ Khu vực kinh '
    'doanh ▸ Khách hàng ▸ Meeting, kèm kết quả từng cuộc (trạng thái, biên bản / lý do hủy, dự án TKT, phiếu công tác, chấm công GPS).',
    'Ghi rõ cách tính từng chỉ tiêu của dải tổng hợp (Số meeting, Dự án, KH mới, Tỷ lệ hoàn thành, phân bổ theo trạng thái / phòng chủ '
    'trì / thị trường / khu vực kinh doanh) để người nghiệm thu đối soát được với bảng chi tiết và file Excel.',
    'Ghi rõ phạm vi dữ liệu theo 3 mức của quyền xem báo cáo và trường hợp không có quyền (chỉ meeting của chính mình).',
])
d.p('Phạm vi chức năng (10 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (dải tổng hợp + bảng phân cấp, phân trang theo meeting); Tìm kiếm và lọc báo cáo; Cài đặt bộ lọc; Mở hết / thu gọn '
    'nhóm; Xuất Excel.',
    'Các popup / panel mở từ bảng: Xem thành phần tham dự; Xem lịch sử chấm công GPS; Xem chi tiết meeting (panel bên phải); Xem biên '
    'bản cuộc họp (xem trước bản in); Mở dự án TKT.',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Sửa, Xóa, Khóa / Mở khóa, Duyệt, Import, In danh sách, Lịch sử thay đổi. '
    'Dòng yêu cầu gốc “Thêm mới Báo cáo meeting thị trường và xóa dữ liệu cuộc họp”: phần “xóa dữ liệu cuộc họp” KHÔNG nằm trên màn '
    'báo cáo này (màn không có nút xóa) — xóa / hủy meeting làm ở màn Tổng hợp meeting (Phần 5); meeting đã xóa tự rời báo cáo ở lần '
    'tải sau, meeting bị hủy hiện với trạng thái Hủy + lý do hủy.',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Ban giám đốc / trưởng phòng kinh doanh xem mỗi tỉnh/thành, mỗi khu vực kinh doanh đã có bao nhiêu cuộc meeting, với khách hàng '
    'nào, ai chủ trì, kết quả ra sao — để đánh giá mức độ phủ thị trường và phân bổ lực lượng.',
    'Nhân viên kinh doanh tra lại các cuộc meeting của mình theo khách hàng, mở biên bản, xem lịch sử chấm công GPS của phiếu công tác.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Chỉ meeting có gắn khách hàng và ở 1 trong 4 trạng thái Lên lịch, Chốt lịch, Hoàn thành, Hủy (bỏ Đang tạo) — BR-01.',
    'Thị trường + Khu vực kinh doanh suy từ phường/xã của khách hàng (luật L1: khách thuộc khu vực kinh doanh thì tỉnh = tỉnh của khu '
    'vực) — BR-02.',
    'Quyền không chặn mở màn; quyền quyết định phạm vi dữ liệu theo 3 mức Tổng công ty / Công ty / Phòng ban; không có quyền → chỉ '
    'meeting mình tạo hoặc mình là thành phần (BR-03).',
    'Dải tổng hợp tính trên TOÀN BỘ tập đã lọc; bảng phân trang theo MEETING, số đếm trên dòng nhóm chỉ tính trên trang đang xem (BR-06).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Meeting', 'Cuộc họp lập ở phân hệ Meeting. Báo cáo chỉ lấy meeting có gắn khách hàng, trạng thái Lên lịch / Chốt lịch / Hoàn '
                'thành / Hủy.'),
    ('Thị trường', 'Tỉnh/thành của khách hàng theo luật L1 (BR-02). Không xác định được → “Chưa xác định thị trường”.'),
    ('Khu vực kinh doanh (KVKD)', 'Nhóm phường/xã của một tỉnh/thành, khai ở danh mục Khu vực kinh doanh. Khách hàng thuộc KVKD qua '
                                  'phường/xã của khách. Không thuộc KVKD nào → “Chưa xác định khu vực” (riêng trong từng tỉnh).'),
    ('Kỳ báo cáo', 'Khoảng thời gian xét theo NGÀY BẮT ĐẦU của meeting. Để trống = không giới hạn thời gian (Tất cả).'),
    ('Người chủ trì', 'Người chủ trì ghi trên meeting; meeting cũ chưa ghi người chủ trì thì lấy người tạo meeting.'),
    ('Phòng chủ trì', 'Phòng ban trong hồ sơ nhân sự của người chủ trì; không xác định → “—”.'),
    ('Thành phần công ty / bên KH', 'Danh sách người dự họp phía công ty / phía khách hàng của meeting.'),
    ('Dự án TKT', 'Dự án tiền khả thi gắn với meeting.'),
    ('Phiếu công tác', 'Phiếu công tác lập từ meeting. Chấm công GPS trên phiếu công tác là nguồn của Lịch sử chấm công.'),
    ('KH mới', 'Khách hàng (khác nhau) có ngày tạo khách hàng nằm trong Kỳ báo cáo, trong số khách của các meeting đang lọc (BR-05).'),
    ('Panel chi tiết', 'Khung trượt từ bên phải màn hình hiển thị thông tin đầy đủ của 1 meeting, không rời màn báo cáo.'),
    ('Cấu trúc phân cấp', 'Thị trường (I, II…) ▸ Khu vực kinh doanh (1, 2…) ▸ Khách hàng (1.1, 1.2…) ▸ Meeting (1.1.1, 1.1.2…).'),
], widths=[1.9, 4.1])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Mục menu không gắn quyền (ai đăng nhập cũng thấy) và máy chủ không chặn theo quyền: mọi người dùng đều mở được màn và dùng mọi '
    'chức năng xem / lọc / xuất Excel. Màn dùng MỘT mã quyền Xem có 3 mức phạm vi để quyết định dữ liệu nhìn thấy.')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('Q1', '%s (mã %s)' % (QNAME, CODE),
     'Không chặn chức năng nào; chỉ mở rộng phạm vi dữ liệu theo mức V1–V3 và mở các ô lọc tổ chức (Công ty / Phòng ban / Bộ phận '
     '/ Nhân viên).'),
    ('—', 'Không có quyền riêng (mọi người dùng đã đăng nhập)',
     'Thấy menu, mở màn, dùng mọi chức năng; dữ liệu chỉ gồm meeting của chính mình.'),
], widths=[0.8, 2.3, 2.9])
d.p('Nhóm quyền quyết định phạm vi dữ liệu (mức của mã %s, xét từ trên xuống):' % CODE)
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', '%s – Tổng công ty' % QNAME, 'Mọi meeting của mọi công ty. Bộ lọc hiện đủ Công ty, Phòng ban, Bộ phận, Nhân viên.'),
    ('V2', '%s – Công ty' % QNAME, 'Meeting thuộc công ty đang làm việc của người dùng, cộng meeting do chính người dùng tạo. Bộ lọc '
                                   'hiện Phòng ban, Bộ phận, Nhân viên (không có ô Công ty).'),
    ('V3', '%s – Phòng ban' % QNAME, 'Meeting thuộc các phòng ban / bộ phận người dùng được giao quản lý, cộng meeting do chính người '
                                     'dùng tạo. Bộ lọc hiện Phòng ban, Bộ phận, Nhân viên.'),
    ('—', 'Không có mức nào', 'Chỉ meeting người dùng tạo HOẶC là thành phần tham dự. Ẩn cả 4 ô Công ty, Phòng ban, Bộ phận, Nhân viên.'),
], widths=[0.8, 2.3, 2.9])
d.h2('2 Ma trận phân quyền')
ALL = ('✅', '✅', '✅', '✅ (chỉ meeting của mình)')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo',) + ALL,
    ('FR-02 Tìm kiếm và lọc báo cáo', '✅', '✅ (không có ô Công ty)', '✅ (không có ô Công ty)',
     '✅ (chỉ Kỳ, Thị trường, KVKD, Trạng thái, Loại meeting)'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅'),
    ('FR-04 Mở hết / thu gọn nhóm',) + ALL,
    ('FR-05 Xuất Excel',) + ALL,
    ('FR-06 Xem thành phần tham dự',) + ALL,
    ('FR-07 Xem lịch sử chấm công GPS',) + ALL,
    ('FR-08 Xem chi tiết meeting',) + ALL,
    ('FR-09 Xem biên bản cuộc họp',) + ALL,
    ('FR-10 Mở dự án TKT', '✅ (theo quyền màn Dự án TKT)', '✅ (theo quyền màn Dự án TKT)', '✅ (theo quyền màn Dự án TKT)',
     '✅ (theo quyền màn Dự án TKT)'),
], widths=[2.1, 0.8, 1.0, 1.0, 1.1])
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có mức nào của mã %s → vẫn mở màn, chỉ thấy meeting mình tạo hoặc mình là thành phần; khối tổng hợp, file Excel, lịch sử '
    'chấm công đều tính trên đúng tập đó.' % CODE,
    'Lịch sử chấm công GPS (FR-07): meeting ngoài phạm vi xem → popup hiện “Chưa có lịch sử chấm công” (máy chủ trả rỗng, không báo lỗi).',
    'Panel chi tiết (FR-08): quyền xem chi tiết meeting được nới đúng bằng phạm vi báo cáo này, nên meeting nào hiện trên báo cáo thì '
    'mở được panel.',
    'Nút Sửa trên panel chỉ hiện khi người dùng có quyền sửa chính meeting đó (theo màn Meeting); mở màn Sửa ở tab mới.',
    'Mở dự án TKT (FR-10): màn Dự án TKT tự áp quyền xem của nó.',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Ô lọc Công ty', 'Chỉ V1', 'Cùng cụm Phòng ban – Bộ phận – Nhân viên'),
    ('Ô lọc Phòng ban, Bộ phận, Nhân viên', 'V1, V2, V3', 'Danh sách chọn thu hẹp theo phạm vi quyền'),
    ('Nút Xuất Excel, Cài đặt bộ lọc, Tìm kiếm nâng cao', 'Luôn hiện', 'Không gắn quyền'),
    ('Nút “Xem biên bản” (bảng)', 'Meeting Hoàn thành và đã có biên bản', '—'),
    ('Nút “Xem lịch sử chấm công”', 'Meeting có phiếu công tác đã có chấm công GPS', '—'),
    ('Nút Sửa trên panel', 'Người dùng có quyền sửa meeting đó', 'Mở màn Sửa meeting ở tab mới'),
], widths=[2.2, 2.3, 1.5])
d.p('Ghi chú: mức V2 / V3 cộng thêm meeting “do chính mình tạo” nhưng KHÔNG cộng meeting “mình là thành phần” như trường hợp không có '
    'quyền — đây là hành vi hiện tại của hệ thống (xem Phần 4, BR-03).')

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A1, [0, 1]), (A2, [0, 1])],
    [('FR-01', 'Xem báo cáo', 'view'),
     ('FR-05', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc báo cáo', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Mở hết / thu gọn nhóm', 'view', 'extend', [0], None),
     ('FR-06', 'Xem thành phần tham dự', 'view', 'extend', [0], None),
     ('FR-07', 'Xem lịch sử chấm công GPS', 'view', 'extend', [0], None),
     ('FR-08', 'Xem chi tiết meeting', 'view', 'extend', [0], None),
     ('FR-09', 'Xem biên bản cuộc họp', 'io', 'extend', [0], None),
     ('FR-10', 'Mở dự án TKT', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn %s' % TEN)
d.p('Các popup / panel (FR-06 … FR-10) không có lối vào riêng trên menu: mở từ ô trên bảng của báo cáo (FR-01). Xem biên bản (FR-09) '
    'mở được từ cả bảng lẫn panel chi tiết meeting (FR-08).')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo',
       rule=('- Màn Danh sách, Phân trang.', 'list'),
       intro=dict(
           ten='Xem báo cáo kết quả meeting theo thị trường',
           mota='Liệt kê các meeting có gắn khách hàng, nhóm 4 cấp Thị trường ▸ Khu vực kinh doanh ▸ Khách hàng ▸ Meeting, kèm dải tổng '
                'hợp (Số meeting, Tổng hợp, Theo trạng thái, Theo phòng chủ trì, Theo thị trường, Theo khu vực kinh doanh). Màn chỉ đọc.',
           tacnhan=TN,
           dieukien='1. Người dùng đăng nhập thành công.\n2. Người dùng vào màn từ menu phân hệ CSKH trước bán.',
           chinh='1. Người dùng vào màn theo đường dẫn ở mục Layout.\n'
                 '2. Hệ thống xác định mức phạm vi của quyền xem (V1 → V2 → V3 → không có quyền) và hiện các ô lọc tương ứng.\n'
                 '3. Hệ thống nạp danh sách Thị trường, Khu vực kinh doanh, Loại meeting cho bộ lọc; Kỳ báo cáo mặc định để trống (Tất cả).\n'
                 '4. Hệ thống lấy các meeting trong phạm vi theo BR-01, xác định thị trường + khu vực của khách (BR-02), sắp theo BR-04.\n'
                 '5. Hệ thống tính dải tổng hợp trên toàn bộ tập (BR-05) và hiển thị trang 1 của bảng (20 meeting), mọi nhóm đang mở.\n'
                 '6. Người dùng cuộn bảng (thanh cuộn ngang ở cả trên và dưới bảng), đổi trang / số dòng mỗi trang, bấm vào các ô để '
                 'mở popup (bảng mục 2.1.7).',
           phu='• Đang nạp → thay bảng bằng dòng “Đang tải dữ liệu...”.\n'
               '• Không có meeting nào khớp → bảng thay bằng ' + EMPTY + '; dải tổng hợp vẫn hiện với các số 0.\n'
               '• Máy chủ lỗi → thông báo ' + LOADERR + '; ẩn dải tổng hợp.\n'
               '• Bấm dòng nhóm Thị trường / Khu vực / Khách hàng → thu gọn / mở riêng nhóm đó (FR-04).\n'
               '• Đổi trang / số dòng → tải lại theo bộ lọc hiện tại; đổi số dòng thì về trang 1; mọi nhóm của trang mới đều mở.',
           dacbiet='Phân trang theo MEETING (10 / 20 / 50 / 100, mặc định 20): nhóm Thị trường / Khu vực / Khách hàng dựng lại trên '
                   'từng trang, số thứ tự nhóm đánh lại từ I trên mỗi trang, số “N khách hàng · M meeting” trên dòng nhóm chỉ đếm trên '
                   'trang đang xem. Bảng không có sắp xếp theo cột, không có cấu hình cột.'),
       layout=dict(menu=MENU, shot=shot('01_list'), shot_caption='Màn %s lúc mới vào (Kỳ báo cáo: Tất cả — dev 2.174 meeting)' % TEN),
       extra=[(shot('00_menu'), 'Vị trí mục menu: CSKH trước bán › Báo cáo › Báo cáo thị trường'),
              (shot('01c_title_tip'), 'Icon ⓘ cạnh tiêu đề trang'),
              (shot('01e_table'), 'Bảng chi tiết báo cáo: dòng Thị trường, Khu vực kinh doanh, Khách hàng, Meeting'),
              (shot('01f_table_right'), 'Phần cuối bảng: Trạng thái, Biên bản họp / Lý do huỷ, Dự án TKT, Phiếu công tác'),
              (shot('01d_pager'), 'Phân trang theo meeting')],
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề màn hình', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- “%s” trên thanh tiêu đề trang và tab trình duyệt' % TEN, '- Icon ⓘ: “' + TIP_TITLE + '”']),
           ('Khối Bộ lọc', 'Label', 'Hiển thị', '–', 'Thu gọn',
            ['- Tiêu đề “Bộ lọc báo cáo kết quả meeting theo thị trường”',
             '- Nút Xuất Excel, Cài đặt bộ lọc, Tìm kiếm nâng cao ở góc phải', '- Chi tiết ô lọc ở mục 2.2']),
           ('Nút Xuất Excel', 'Button', 'Enable', '–', 'Hiển thị', '- Bấm → tải file Excel theo bộ lọc đang áp (mục 2.5).'),
           ('Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', 'Hiển thị', '- Bấm → mở cửa sổ Cài đặt bộ lọc (mục 2.3).'),
           ('Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', 'Hiển thị',
            ['- Bấm → mở khối ô lọc, chữ đổi thành “Ẩn tìm kiếm nâng cao”', '- Bấm lại → thu khối ô lọc']),
           ('Ô Số meeting', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số lớn kèm đơn vị “meeting”', '- = tổng meeting của TOÀN BỘ tập đang lọc (không theo trang)', '- Không bấm được']),
           ('Khối Tổng hợp – ô Dự án', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số dự án TKT KHÁC NHAU gắn với các meeting đang lọc', '- Không bấm được']),
           ('Khối Tổng hợp – ô KH mới', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số khách hàng khác nhau có ngày tạo khách hàng nằm trong Kỳ báo cáo',
             '- Kỳ để trống (Tất cả): = mọi khách hàng khác nhau của tập', '- Không bấm được']),
           ('Khối Tổng hợp – ô Tỷ lệ hoàn thành', 'Number', 'Read-only', '0 – 100%', 'Theo dữ liệu',
            ['- = số meeting Hoàn thành ÷ Số meeting × 100, làm tròn 1 chữ số thập phân, vd “76.9%”', '- Không có meeting: “0%”']),
           ('Khối Theo trạng thái', 'Number', 'Read-only', '4 giá trị', 'Theo dữ liệu',
            ['- 4 ô: Lên lịch, Chốt lịch, Hoàn thành, Hủy; số mang màu của trạng thái',
             '- Ô bằng 0 hiện mờ', '- Không bấm được']),
           ('Khối Theo phòng chủ trì', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Mỗi phòng của người chủ trì 1 ô “Tên phòng – số meeting”, 3 cột, sắp A→Z, “—” cuối',
             '- Ẩn khi không có meeting', '- Không bấm được']),
           ('Khối Theo thị trường', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Mỗi tỉnh/thành 1 ô “Tên – số meeting”, sắp A→Z, “Chưa xác định thị trường” cuối',
             '- Ẩn khi không có meeting', '- Không bấm được']),
           ('Khối Theo khu vực kinh doanh', 'Number', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Mỗi cặp (tỉnh, khu vực) 1 ô; khu vực chưa xác định ghi “Chưa xác định khu vực · <tên tỉnh>”',
             '- Rê chuột vào ô → hiện tên tỉnh', '- Sắp theo tỉnh A→Z rồi khu vực A→Z, chưa xác định cuối', '- Không bấm được']),
           ('Dải tổng hợp', 'Label', 'Hiển thị', '–', 'Hiển thị',
            ['- Các khối nằm trên 1 hàng ngang; tràn bề ngang thì cuộn ngang trong dải',
             '- Ẩn khi máy chủ lỗi']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- 13 cột, mỗi cột mô tả 1 dòng bên dưới: STT, Tên meeting, Loại meeting, Thời gian, Địa điểm, Người chủ trì, Phòng chủ '
             'trì, Thành phần công ty, Thành phần bên KH, Trạng thái, Biên bản họp / Lý do huỷ, Dự án TKT, Phiếu công tác / Lịch sử '
             'chấm công',
             '- Thanh cuộn ngang ở cả phía trên và phía dưới bảng, 2 thanh chạy cùng nhau', '- Không có sắp xếp theo cột']),
           ('Nút Thu gọn / Mở hết (tiêu đề cột Tên meeting)', 'Button', 'Enable', '–', '“Thu gọn”',
            ['- Rê chuột: “Thu gọn toàn bộ nhóm” / “Mở toàn bộ nhóm”', '- Bấm → mục 2.4']),
           ('Dòng Thị trường', 'Table/Grid', 'Enable', '–', 'Đang mở',
            ['- STT số La Mã (I, II…), tên tỉnh/thành VIẾT HOA, chữ tím',
             '- “N khách hàng · M meeting”: N = số khách hàng, M = số meeting của tỉnh TRÊN TRANG ĐANG XEM',
             '- Bấm cả dòng → thu gọn / mở nhóm (ẩn cả khu vực, khách hàng, meeting bên dưới)']),
           ('Dòng Khu vực kinh doanh', 'Table/Grid', 'Enable', '–', 'Đang mở',
            ['- STT 1, 2… đếm lại trong từng tỉnh; tên khu vực hoặc “Chưa xác định khu vực”',
             '- “N khách hàng · M meeting” đếm trên trang đang xem', '- Bấm → thu gọn / mở nhóm khu vực']),
           ('Dòng Khách hàng', 'Table/Grid', 'Enable', '–', 'Đang mở',
            ['- STT <số khu vực>.<thứ tự>, vd 1.1; tên khách hàng VIẾT HOA + mã khách hàng (chữ xám)',
             '- “M meeting” = số meeting của khách trên trang', '- Bấm → thu gọn / mở meeting của khách']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo vị trí',
            ['- Dòng meeting: <số khách hàng>.<thứ tự>, vd 1.1.1', '- Đánh lại từ đầu trên mỗi trang']),
           ('Cột Tên meeting', 'Link', 'Enable', '–', 'Theo dữ liệu',
            ['- Tên meeting, chữ xanh', '- Bấm → mở panel Chi tiết meeting bên phải (mục 2.8)', '- Không có tên: “—”']),
           ('Cột Loại meeting', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Tên loại meeting; không có: “—”.'),
           ('Cột Thời gian', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Cùng ngày, khác giờ: “HH:mm–HH:mm dd/mm/yyyy”', '- Khác ngày: “dd/mm/yyyy – dd/mm/yyyy”',
             '- Không có / trùng giờ kết thúc: “HH:mm dd/mm/yyyy”', '- Không có ngày bắt đầu: “—”']),
           ('Cột Địa điểm', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Họp trực tuyến: “Trực tuyến” + đường link bên dưới; link http/https bấm được, mở tab mới',
             '- Họp trực tiếp: địa điểm; trống: “—”']),
           ('Cột Người chủ trì', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            '- Họ tên người chủ trì; chưa ghi người chủ trì thì lấy người tạo meeting; không xác định: “—”.'),
           ('Cột Phòng chủ trì', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Phòng ban của người chủ trì; không có: “—”.'),
           ('Cột Thành phần công ty', 'Table/Grid', 'Enable', '–', 'Theo dữ liệu',
            ['- Chỉ hiện NGƯỜI ĐẦU TIÊN (avatar chữ cái đầu + họ tên)',
             '- Có từ 2 người: thêm chip “+N” (N = tổng số người − 1), rê chuột “Xem đầy đủ thành phần công ty”',
             '- Bấm “+N” → popup Thành phần công ty (mục 2.6)', '- Không có người: “—”']),
           ('Cột Thành phần bên KH', 'Table/Grid', 'Enable', '–', 'Theo dữ liệu',
            ['- Người đầu tiên: họ tên + chức vụ bên dưới', '- Chip “+N” như cột trên → popup Thành phần bên khách hàng (mục 2.6)',
             '- Không có người: “—”']),
           ('Cột Trạng thái', 'Badge', 'Read-only', '4 giá trị', 'Theo dữ liệu',
            '- Nhãn Lên lịch / Chốt lịch / Hoàn thành / Hủy, màu theo màn danh sách meeting.'),
           ('Cột Biên bản họp / Lý do huỷ', 'Button', 'Enable', '–', 'Theo dữ liệu',
            ['- Hoàn thành + đã lập biên bản: nút “Xem biên bản” → popup Xem biên bản cuộc họp (mục 2.9)',
             '- Hủy: lý do hủy, chữ đỏ (vd “Tự động hủy: quá hạn nhập biên bản cuộc họp.”); không có lý do: “—”',
             '- Trạng thái khác / Hoàn thành chưa có biên bản: “—”']),
           ('Cột Dự án TKT', 'Button', 'Enable', '–', 'Theo dữ liệu',
            ['- Mã các dự án TKT gắn với meeting, mỗi mã 1 chip', '- Bấm mã → chuyển sang màn chi tiết Dự án TKT (mục 2.10)',
             '- Không có: “—”']),
           ('Cột Phiếu công tác / Lịch sử chấm công', 'Button', 'Enable', '–', 'Theo dữ liệu',
            ['- Mã các phiếu công tác lập từ meeting (chip, KHÔNG bấm được)',
             '- Có ít nhất 1 phiếu đã có chấm công GPS: nút “Xem lịch sử chấm công” → popup (mục 2.7)',
             '- Không có phiếu: “—”']),
           ('Dòng “Hiển thị a–b / N meeting”', 'Label', 'Read-only', '–', 'Theo kết quả',
            ['- a–b: thứ tự meeting đầu / cuối của trang, N: tổng meeting khớp bộ lọc', '- N = 0: “Không có meeting nào.”']),
           ('Ô Số dòng/trang', 'Dropdown', 'Enable', '10 / 20 / 50 / 100', '20',
            ['- Mặc định: 20', '- Đổi → tải lại từ trang 1']),
           ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1', '- Bấm số trang / « ‹ › » → tải trang tương ứng, giữ bộ lọc.'),
           ('Trạng thái đang tải', 'Loading', 'Hiển thị', '–', 'Ẩn', '- “Đang tải dữ liệu...” thay chỗ bảng.'),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', '- ' + EMPTY + ' thay chỗ bảng.'),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- ' + LOADERR + ' khi máy chủ lỗi.'),
       ],
       ev=[
           ('Mở màn hình', 'System',
            'Before:\n– Không chặn theo quyền; đọc mức phạm vi của quyền xem (V1 → V2 → V3 → không có).\n'
            'During:\n– Nạp danh sách Thị trường, Khu vực kinh doanh, Loại meeting.\n'
            '– Lấy meeting theo BR-01, BR-03; xác định thị trường / khu vực (BR-02); sắp theo BR-04.\n'
            '– Máy chủ lỗi → ' + LOADERR + '.\n'
            'After:\n– Hiển thị dải tổng hợp + trang 1 (20 meeting), mọi nhóm đang mở.'),
           ('Bấm dòng Thị trường / Khu vực kinh doanh / Khách hàng', 'Click',
            'Before:\n– Dòng nhóm đang hiện.\nAfter:\n– Thu gọn / mở riêng nhóm đó, không tải lại dữ liệu (mục 2.4).'),
           ('Bấm tên meeting', 'Click', 'After:\n– Mở panel Chi tiết meeting (mục 2.8), bảng giữ nguyên.'),
           ('Bấm chip “+N” ở cột Thành phần', 'Click', 'After:\n– Mở popup Thành phần công ty / bên khách hàng (mục 2.6).'),
           ('Bấm “Xem biên bản”', 'Click', 'After:\n– Mở popup Xem biên bản cuộc họp (mục 2.9).'),
           ('Bấm “Xem lịch sử chấm công”', 'Click', 'After:\n– Mở popup Lịch sử chấm công GPS (mục 2.7).'),
           ('Bấm mã dự án TKT', 'Click', 'After:\n– Chuyển sang màn chi tiết Dự án TKT ngay trên tab hiện tại (mục 2.10).'),
           ('Bấm link họp trực tuyến', 'Click', 'Before:\n– Chỉ link bắt đầu http:// hoặc https://.\nAfter:\n– Mở link ở tab mới.'),
           ('Đổi trang / đổi số dòng mỗi trang', 'Click / Change',
            'Before:\n– Giữ bộ lọc đang áp.\nDuring:\n– Đổi số dòng → về trang 1.\n– Máy chủ lỗi → ' + LOADERR + '.\n'
            'After:\n– Hiển thị trang mới, mọi nhóm đang mở, số thứ tự nhóm đánh lại từ I.'),
           ('Kéo thanh cuộn ngang trên / dưới bảng', 'Change', 'After:\n– Thanh còn lại chạy theo; bảng cuộn ngang.'),
           ('Rê chuột vào icon ⓘ cạnh tiêu đề', 'Hover', 'After:\n– Hiện “' + TIP_TITLE + '”'),
       ])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng ô tổng hợp, từng cấp dòng và từng cột của bảng. “Tập dữ liệu” là mọi meeting có gắn khách '
    'hàng, trạng thái Lên lịch / Chốt lịch / Hoàn thành / Hủy, sau khi áp phạm vi quyền (Phần 2) và bộ lọc (mục 2.2). Màn chỉ có 1 icon ⓘ '
    '(cạnh tiêu đề trang); các ô số không có icon riêng.')
d.data_table([
    ('Thời điểm số liệu', 'Lấy tại lúc nạp / bấm Tìm kiếm / đổi ô lọc. Kỳ báo cáo xét NGÀY BẮT ĐẦU của meeting: Hôm nay / Tuần này / '
                          'Tháng này / Quý này / Năm nay tính theo ngày hiện tại; Tuỳ chỉnh lấy theo ô Thời gian (chỉ nhập 1 đầu thì '
                          'lọc 1 phía); để trống = không giới hạn.', TIP_TITLE),
    ('Ô Số meeting', 'Đếm meeting của tập dữ liệu (toàn bộ, không theo trang). = N ở dòng “Hiển thị a–b / N meeting” = số dòng file '
                     'Excel.', '—'),
    ('Ô Dự án', 'Đếm dự án TKT KHÁC NHAU gắn với các meeting của tập (1 dự án gắn nhiều meeting đếm 1).', '—'),
    ('Ô KH mới', 'Đếm khách hàng KHÁC NHAU của tập có ngày tạo khách hàng nằm trong khoảng của Kỳ báo cáo. Kỳ để trống (Tất cả) → '
                 'không xét ngày tạo, = số khách hàng khác nhau của tập.', '—'),
    ('Ô Tỷ lệ hoàn thành', 'Số meeting Hoàn thành ÷ Số meeting × 100, làm tròn 1 chữ số thập phân; Số meeting = 0 → 0%.', '—'),
    ('Khối Theo trạng thái', 'Đếm meeting theo 4 trạng thái. Lên lịch + Chốt lịch + Hoàn thành + Hủy = Số meeting.', '—'),
    ('Khối Theo phòng chủ trì', 'Đếm meeting theo phòng ban của người chủ trì (meeting chưa ghi người chủ trì → người tạo). Tổng các ô '
                                '= Số meeting.', '—'),
    ('Khối Theo thị trường', 'Đếm meeting theo tỉnh/thành của khách hàng (BR-02). Tổng các ô = Số meeting; mỗi ô = Số meeting khi lọc '
                             'đúng tỉnh đó.', '—'),
    ('Khối Theo khu vực kinh doanh', 'Đếm meeting theo cặp (tỉnh, khu vực kinh doanh); “Chưa xác định khu vực” tách riêng theo từng '
                                     'tỉnh. Tổng các ô = Số meeting.', '—'),
    ('Dòng Thị trường / Khu vực / Khách hàng', 'Gom các meeting của TRANG ĐANG XEM theo tỉnh → khu vực → khách hàng. “N khách hàng”: '
                                               'số khách hàng khác nhau trong nhóm; “M meeting”: số meeting trong nhóm — chỉ trên trang '
                                               'hiện tại (1 tỉnh trải 2 trang thì mỗi trang ghi phần của trang đó). Nhóm không còn '
                                               'meeting nào trên trang thì không hiện.', '—'),
    ('Thứ tự dòng', 'Tỉnh A→Z (“Chưa xác định thị trường” cuối) → khu vực A→Z (“Chưa xác định khu vực” cuối) → tên khách hàng A→Z → '
                    'thời gian bắt đầu tăng dần. Phân trang cắt trên thứ tự này.', '—'),
    ('Cột Người chủ trì / Phòng chủ trì', 'Người chủ trì ghi trên meeting, thiếu thì lấy người tạo; phòng = phòng ban trong hồ sơ nhân '
                                          'sự của người đó.', '—'),
    ('Cột Biên bản họp / Lý do huỷ', 'Hoàn thành + đã có ít nhất 1 biên bản → nút Xem biên bản. Hủy → lý do hủy theo danh mục lý do '
                                     '(kèm ghi chú), dữ liệu cũ / tự động hủy dùng lý do đã ghi.', '—'),
    ('Cột Dự án TKT', 'Các dự án TKT gắn với meeting.', '—'),
    ('Cột Phiếu công tác / Lịch sử chấm công', 'Phiếu công tác lập từ meeting (phiếu lập trước khi có liên kết meeting không hiện). Nút '
                                               'Xem lịch sử chấm công hiện khi ít nhất 1 phiếu có lượt chấm công GPS.', '—'),
    ('Ràng buộc khớp số', 'Số meeting = tổng Theo trạng thái = tổng Theo thị trường = tổng Theo khu vực = tổng Theo phòng chủ trì = N '
                          'phân trang = số dòng Excel. Đo dev 01/12/2026 kỳ Tất cả: 2.174 = 1.672 Hoàn thành + 502 Hủy; ô Thành phố Hà '
                          'Nội 357 = tổng khi lọc Hà Nội 357 (chi tiết đối soát ở plan.md).', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Số ở ô Số meeting, khối Tổng hợp, Theo trạng thái, Theo phòng chủ trì, Theo thị trường, Theo khu vực kinh doanh',
     'Không có popup — số không bấm được', 'Nắm nhanh quy mô và kết quả meeting của tập đang lọc',
     'Muốn xem chi tiết thì lọc theo tỉnh / khu vực / trạng thái (mục 2.2) để bảng chỉ còn các meeting đó'),
    ('Tên meeting (cột Tên meeting)', 'Panel Chi tiết meeting (mục 2.8)',
     'Meeting này họp gì, với ai, kết luận ra sao — mà không rời báo cáo', 'Toàn bộ thông tin 1 meeting'),
    ('Chip “+N” ở cột Thành phần công ty / Thành phần bên KH', 'Popup Thành phần tham dự (mục 2.6)',
     'Đủ danh sách người dự họp mà bảng chỉ hiện 1 người', 'N + 1 người = toàn bộ thành phần của phía đó'),
    ('Nút “Xem biên bản” (cột Biên bản họp / Lý do huỷ)', 'Popup Xem biên bản cuộc họp (mục 2.9)',
     'Nội dung biên bản đã ký của meeting Hoàn thành', 'Bản in biên bản của meeting'),
    ('Nút “Xem lịch sử chấm công” (cột Phiếu công tác)', 'Popup Lịch sử chấm công GPS (mục 2.7)',
     'Người đi công tác có thật sự có mặt tại khách hàng không, lúc nào, ở đâu',
     'Các lượt chấm công GPS của mọi phiếu công tác lập từ meeting, theo từng người'),
    ('Mã dự án TKT (cột Dự án TKT)', 'Không phải popup — chuyển sang màn chi tiết Dự án TKT trên tab hiện tại (mục 2.10)',
     'Xem dự án phát sinh từ meeting', 'Màn chi tiết dự án'),
    ('Link họp trực tuyến (cột Địa điểm)', 'Không phải popup — mở link ở tab mới', 'Vào phòng họp trực tuyến', '—'),
    ('Mã phiếu công tác (cột Phiếu công tác)', 'Không bấm được', '—', '—'),
])

# ------------------------------------------------------------ 2.2
k2 = fr(2, 'Tìm kiếm và lọc báo cáo',
   rule=('- Kịch bản tìm kiếm, Bộ lọc, Dropdown.', 'search'),
   intro=dict(
       ten='Lọc báo cáo theo kỳ, thị trường, khu vực, trạng thái, loại meeting và tổ chức',
       mota='Thu hẹp tập meeting của báo cáo. Mọi ô lọc là ô CHỌN: đổi giá trị là báo cáo tải lại ngay; dải tổng hợp, bảng và file Excel '
            'đều tính theo bộ lọc đang áp.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm “Tìm kiếm nâng cao” để mở khối ô lọc.\n'
             '2. Người dùng chọn Kỳ báo cáo (chọn “Tuỳ chỉnh” thì hiện thêm ô Thời gian), Thị trường, Khu vực kinh doanh, Trạng thái, '
             'Loại meeting, và (theo quyền) Công ty, Phòng ban, Bộ phận, Nhân viên.\n'
             '3. Mỗi lần đổi ô, hệ thống tải lại báo cáo từ trang 1.\n'
             '4. Người dùng bấm “Xóa lọc” để trả mọi ô về trống và tải lại.',
       phu='• Đổi Kỳ sang giá trị khác “Tuỳ chỉnh” → ô Thời gian biến mất và giá trị của nó bị xóa.\n'
           '• Đổi Thị trường → danh sách Khu vực kinh doanh chỉ còn khu vực của tỉnh đó + “Chưa xác định khu vực”; khu vực đang chọn '
           'không thuộc tỉnh mới thì bị bỏ.\n'
           '• Đổi Công ty → Phòng ban / Bộ phận / Nhân viên thu hẹp theo cấp trên.\n'
           '• Không có meeting khớp → ' + EMPTY + ', các số tổng hợp về 0.\n'
           '• Máy chủ lỗi → ' + LOADERR + '.',
       dacbiet='Kỳ để trống = Tất cả (không có lựa chọn tên “Tất cả”, bấm × để bỏ). Ô Nhân viên lọc meeting do nhân viên đó tạo HOẶC '
               'nhân viên là thành phần. Công ty / Phòng ban / Bộ phận lọc theo đơn vị ghi trên meeting.'),
   layout=dict(menu=MENU + ' => Tìm kiếm nâng cao', shot=shot('02_filter'), shot_caption='Khối ô lọc đang mở (người dùng mức V1)'),
   extra=[(shot('02b_ky_opts'), 'Danh sách Kỳ báo cáo'),
          (shot('02c_kvkd_opts'), 'Đã chọn Thành phố Hà Nội: ô Khu vực kinh doanh chỉ còn khu vực của Hà Nội'),
          (shot('02e_custom'), 'Kỳ “Tuỳ chỉnh”: hiện ô Thời gian'),
          (shot('02f_empty'), 'Bộ lọc không có meeting nào: bảng trống, số tổng hợp bằng 0')],
   ui=[
       ('Ô Kỳ báo cáo', 'Dropdown', 'Enable', 'Danh sách 6 giá trị', 'Không', 'Trống',
        ['- Mặc định: trống (Tất cả)', '- Hôm nay', '- Tuần này', '- Tháng này', '- Quý này', '- Năm nay', '- Tuỳ chỉnh',
         '- Xét theo ngày bắt đầu meeting']),
       ('Ô Thời gian', 'Datepicker', 'Enable / Ẩn', 'dd/mm/yyyy – dd/mm/yyyy', 'Không', 'Ẩn',
        ['- Chỉ hiện khi Kỳ = Tuỳ chỉnh', '- 1 ô chọn khoảng ngày (từ – đến)', '- Bỏ trống = không giới hạn']),
       ('Ô Thị trường', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
        ['- Danh mục tỉnh/thành (gồm cả tỉnh nước ngoài có trong danh mục)', '- Mặc định: trống (mọi thị trường)']),
       ('Ô Khu vực kinh doanh', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
        ['- Chưa chọn Thị trường: mọi khu vực + “Chưa xác định khu vực”',
         '- Đã chọn Thị trường: khu vực của tỉnh đó + “Chưa xác định khu vực”',
         '- Công tắc 🔒 cạnh nhãn: “Hiện cả khu vực kinh doanh đã khoá” — mặc định chỉ hiện khu vực đang hoạt động',
         '- Mặc định: trống']),
       ('Ô Trạng thái', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', 'Không', 'Trống',
        ['- Lên lịch', '- Chốt lịch', '- Hoàn thành', '- Hủy', '- Mặc định: trống (cả 4)']),
       ('Ô Loại meeting', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
        ['- Danh mục Loại meeting', '- Mặc định: trống']),
       ('Ô Công ty', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
        ['- Chỉ hiện với mức V1', '- Công tắc 🔒: “Hiện cả công ty đã khoá”', '- Đổi → Phòng ban / Bộ phận / Nhân viên thu hẹp theo']),
       ('Ô Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
        ['- Hiện với V1, V2, V3', '- V2: phòng của công ty đang làm việc; V3: phòng mình quản lý', '- Công tắc 🔒 như ô Công ty']),
       ('Ô Bộ phận', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
        ['- Hiện với V1, V2, V3', '- Thu hẹp theo Phòng ban đã chọn']),
       ('Ô Nhân viên', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
        ['- Hiện với V1, V2, V3', '- Lọc meeting nhân viên đó tạo hoặc là thành phần']),
       ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải lại báo cáo theo bộ lọc, về trang 1.'),
       ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Trả mọi ô về trống, Số dòng/trang về 20', '- Tải lại từ trang 1']),
       ('Nút Tìm kiếm nâng cao / Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', '“Tìm kiếm nâng cao”', '- Mở / thu khối ô lọc.'),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + LOADERR),
   ],
   ev=[
       ('Đổi giá trị 1 ô lọc', 'Change',
        'Before:\n– Kỳ ≠ Tuỳ chỉnh → xóa ô Thời gian; đổi Thị trường → bỏ khu vực không thuộc tỉnh mới.\n'
        'During:\n– Tải lại báo cáo từ trang 1 theo mọi ô đang chọn; máy chủ lỗi → ' + LOADERR + '.\n'
        'After:\n– Cập nhật dải tổng hợp + bảng; không khớp → ' + EMPTY + '.'),
       ('Bấm Tìm kiếm', 'Click', 'After:\n– Tải lại báo cáo theo bộ lọc hiện tại, về trang 1.'),
       ('Bấm Xóa lọc', 'Click', 'After:\n– Xóa mọi ô lọc, Số dòng/trang = 20, tải lại toàn bộ phạm vi.'),
       ('Bấm công tắc 🔒 cạnh nhãn ô', 'Click', 'After:\n– Hiện / ẩn các mục danh mục đã khoá trong danh sách chọn; không tải lại báo cáo.'),
       ('Bấm Tìm kiếm nâng cao', 'Click', 'After:\n– Mở / thu khối ô lọc; giá trị đã chọn giữ nguyên.'),
   ])

d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k2)
d.data_table([
    ('Ô Thị trường', 'So với tỉnh/thành của khách hàng theo luật L1 (BR-02), không phải tỉnh ghi trên khách hàng khi khách thuộc khu vực '
                     'kinh doanh của tỉnh khác.', '—'),
    ('Ô Khu vực kinh doanh', 'So với khu vực kinh doanh của phường/xã của khách. “Chưa xác định khu vực” = khách không thuộc khu vực '
                             'nào. Khu vực đã khoá vẫn gom meeting của nó.', '—'),
    ('Ô Kỳ báo cáo / Thời gian', 'So với ngày bắt đầu meeting (bỏ phần giờ). Cũng là khoảng xét “KH mới”.', '—'),
    ('Ô Nhân viên', 'Meeting do nhân viên tạo HOẶC nhân viên có trong thành phần tham dự.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Kịch bản tìm kiếm, Bộ lọc.', 'search'),
   intro=dict(
       ten='Cài đặt các ô lọc hiển thị',
       mota='Cho mỗi người dùng chọn ô lọc nào hiện trong khối Tìm kiếm nâng cao và thứ tự của chúng. Cài đặt lưu theo người dùng, riêng '
            'cho màn này.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm “Cài đặt bộ lọc”.\n2. Hệ thống mở cửa sổ Cài đặt bộ lọc với danh sách 6 trường lọc.\n'
             '3. Người dùng tích / bỏ tích, kéo để đổi thứ tự.\n4. Người dùng bấm Lưu → hệ thống lưu, đóng cửa sổ, khối ô lọc đổi theo.',
       phu='• Bấm “Khôi phục mặc định” → trả về đủ 6 trường theo thứ tự gốc (chưa lưu cho tới khi bấm Lưu).\n'
           '• Bấm Đóng / × / Esc → đóng, không lưu.\n'
           '• Lưu lỗi → “Thao tác thất bại”.',
       dacbiet='Cụm “Công ty – Phòng ban – Bộ phận” là 1 trường (gồm cả Nhân viên). Ẩn 1 trường không xóa giá trị lọc đang áp.'),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', modal='Cài đặt bộ lọc', shot=shot('03_filtercfg'),
               shot_caption='Cửa sổ Cài đặt bộ lọc'),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Cài đặt bộ lọc”.'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách trường lọc', 'Table/Grid', 'Enable', 'Danh sách 6 giá trị', 'Không', 'Theo cấu hình đã lưu',
        ['- Kỳ báo cáo', '- Thị trường', '- Khu vực kinh doanh', '- Trạng thái', '- Loại meeting', '- Công ty – Phòng ban – Bộ phận',
         '- Mỗi dòng 1 ô tích + biểu tượng kéo thả']),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Lưu cấu hình theo người dùng, đóng cửa sổ, “Cập nhật thành công”.'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đủ 6 trường, thứ tự gốc; chưa lưu.'),
       ('Nút Đóng / ×', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, bỏ thay đổi chưa lưu.'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- “Cập nhật thành công”', '- “Thao tác thất bại”']),
   ],
   ev=[
       ('Bấm Cài đặt bộ lọc', 'Click', 'After:\n– Mở cửa sổ với cấu hình đã lưu (chưa lưu thì đủ 6 trường).'),
       ('Tích / bỏ tích, kéo thả', 'Change', 'After:\n– Đổi trong cửa sổ, chưa áp ra màn.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Không kiểm quyền.\nDuring:\n– Lưu cấu hình theo người dùng + màn; lỗi → “Thao tác thất bại”.\n'
        'After:\n– Đóng cửa sổ, khối ô lọc hiện đúng cấu hình, “Cập nhật thành công”.'),
       ('Bấm Khôi phục mặc định', 'Click', 'After:\n– Trả danh sách về mặc định trong cửa sổ (chưa lưu).'),
       ('Bấm Đóng / × / Esc', 'Click', 'After:\n– Đóng, không lưu.'),
   ])

# ------------------------------------------------------------ 2.4
fr(4, 'Mở hết / thu gọn nhóm',
   rule=('- Màn Danh sách.', 'list'),
   intro=dict(
       ten='Thu gọn / mở các nhóm của bảng',
       mota='Thu gọn hoặc mở từng nhóm Thị trường / Khu vực kinh doanh / Khách hàng, hoặc toàn bộ bằng nút ở tiêu đề cột Tên meeting, để '
            'xem nhanh cấu trúc thị trường.',
       tacnhan=TN, dieukien=DKROW,
       chinh='1. Người dùng bấm “Thu gọn” ở tiêu đề cột Tên meeting → mọi dòng Thị trường thu lại, chỉ còn các dòng tỉnh; nút đổi thành '
             '“Mở hết”.\n2. Người dùng bấm 1 dòng tỉnh → mở riêng tỉnh đó.\n3. Người dùng bấm “Mở hết” → mở mọi nhóm.',
       phu='• Bấm dòng Khu vực → chỉ ẩn / hiện khách hàng + meeting của khu vực đó.\n'
           '• Bấm dòng Khách hàng → chỉ ẩn / hiện meeting của khách đó.\n'
           '• Còn ít nhất 1 nhóm đang thu → nút ghi “Mở hết”.\n'
           '• Đổi trang / đổi bộ lọc → mọi nhóm mở lại.',
       dacbiet=None),
   layout=dict(menu=MENU + ' => Thu gọn', shot=shot('04_collapse'), shot_caption='Đã bấm Thu gọn: chỉ còn các dòng Thị trường'),
   ui_kw=dict(required=False),
   ui=[
       ('Nút Thu gọn / Mở hết', 'Button', 'Enable', '–', '“Thu gọn”',
        ['- Ở tiêu đề cột Tên meeting', '- “Thu gọn”: mọi nhóm đang mở; bấm → thu mọi tỉnh',
         '- “Mở hết”: có nhóm đang thu; bấm → mở mọi nhóm']),
       ('Mũi tên ở dòng nhóm', 'Icon Button', 'Enable', '–', 'Mũi tên xuống',
        ['- Xoay theo trạng thái mở / thu', '- Rê chuột: “Thu gọn nhóm” / “Mở nhóm”']),
       ('Dòng Thị trường / Khu vực / Khách hàng', 'Table/Grid', 'Enable', '–', 'Đang mở', '- Bấm bất kỳ chỗ nào trên dòng → đổi trạng thái nhóm.'),
   ],
   ev=[
       ('Bấm Thu gọn', 'Click', 'After:\n– Thu mọi dòng Thị trường; nút → “Mở hết”; không tải lại dữ liệu.'),
       ('Bấm Mở hết', 'Click', 'After:\n– Mở mọi nhóm; nút → “Thu gọn”.'),
       ('Bấm dòng nhóm', 'Click', 'After:\n– Thu / mở riêng nhóm đó và cấp con.'),
       ('Đổi trang / bộ lọc', 'System', 'After:\n– Mọi nhóm mở lại.'),
   ])

# ------------------------------------------------------------ 2.5
fr(5, 'Xuất Excel',
   usecase=('FR-05', 'Xuất Excel', 'io', A2),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(
       ten='Xuất báo cáo ra file Excel',
       mota='Tải file Excel gồm TOÀN BỘ meeting theo bộ lọc đang áp (không phân trang), mỗi meeting 1 dòng phẳng, lặp lại Thị trường / '
            'Khu vực kinh doanh / Khách hàng ở từng dòng.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm “Xuất Excel”.\n2. Trình duyệt gửi yêu cầu tải file kèm bộ lọc đang áp.\n'
             '3. Hệ thống lấy cùng tập + thứ tự như báo cáo (BR-01 … BR-04), dựng file và trả về.\n'
             '4. Trình duyệt tải file %s.' % FILE,
       phu='• Không có meeting → file chỉ có dòng “Không có dữ liệu”.\n'
           '• Máy chủ lỗi → trình duyệt không tải file (màn không hiện thông báo riêng).',
       dacbiet='Không có cửa sổ chọn trường; file không có logo / tiêu đề / dòng tổng; không có cột Phòng chủ trì (xem Phần 4, BR-08).'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('01_list'), shot_caption='Nút Xuất Excel ở khối bộ lọc'),
   ui=[
       ('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bấm → tải file ngay, không mở cửa sổ.'),
       ('File Excel', 'Table/Grid', 'Read-only', '.xlsx', '–', '–',
        ['- Tên “%s”' % FILE,
         '- 16 cột: Thị trường, Khu vực kinh doanh, Khách hàng, Mã KH, Tên meeting, Loại meeting, Thời gian, Địa điểm, Người chủ trì, '
         'Thành phần công ty, Thành phần bên KH, Trạng thái, Biên bản/Lý do huỷ, Dự án TKT, Phiếu công tác, Chấm công',
         '- Thời gian: “dd/mm/yyyy HH:mm - HH:mm” (cùng ngày) / “dd/mm/yyyy HH:mm - dd/mm/yyyy HH:mm”',
         '- Địa điểm trực tuyến: “Trực tuyến - <link>”', '- Thành phần: họ tên cách nhau dấu phẩy',
         '- Biên bản/Lý do huỷ: “Có biên bản” (Hoàn thành có biên bản) / lý do hủy / trống',
         '- Chấm công: “Có” khi có phiếu đã chấm công GPS']),
   ],
   ev=[
       ('Bấm Xuất Excel', 'Click',
        'Before:\n– Không kiểm quyền; bỏ ô lọc trống và tham số phân trang.\n'
        'During:\n– Lấy toàn bộ meeting theo phạm vi quyền + bộ lọc, cùng thứ tự báo cáo; máy chủ lỗi → không tải được file.\n'
        'After:\n– Tải file %s; không ghi lịch sử.' % FILE),
   ])

# ------------------------------------------------------------ 2.6
k6 = fr(6, 'Xem thành phần tham dự',
        rule=('- Màn Xem chi tiết.', 'detail'),
        intro=dict(
            ten='Xem đầy đủ thành phần tham dự của 1 meeting',
            mota='Popup liệt kê đủ người dự họp phía công ty hoặc phía khách hàng, mở từ chip “+N” ở cột Thành phần.',
            tacnhan=TN, dieukien=DKROW + '\n4. Meeting có từ 2 người ở phía đó.',
            chinh='1. Người dùng bấm chip “+N” ở cột Thành phần công ty (hoặc Thành phần bên KH).\n'
                  '2. Hệ thống mở popup “Thành phần công ty” / “Thành phần bên khách hàng”, dòng phụ là tên meeting.\n'
                  '3. Popup hiện “n người tham dự” và danh sách STT – avatar – họ tên – chức vụ.\n4. Người dùng bấm × hoặc ra ngoài để đóng.',
            phu='• Không có người → “Chưa có thành phần tham dự” (chỉ xảy ra khi dữ liệu đổi giữa chừng).\n'
                '• Dữ liệu lấy từ bảng đang hiện, không gọi máy chủ.',
            dacbiet=None),
        layout=dict(menu=MENU + ' => +N', modal='Thành phần tham dự', shot=shot('05_members'),
                    shot_caption='Popup Thành phần công ty'),
        ui_kw=dict(required=False),
        ui=[
            ('Tiêu đề popup', 'Label', 'Hiển thị', '2 giá trị', 'Theo chip bấm',
             ['- “Thành phần công ty” (bấm ở cột Thành phần công ty)', '- “Thành phần bên khách hàng” (bấm ở cột Thành phần bên KH)',
              '- Dòng phụ: tên meeting']),
            ('Dòng “n người tham dự”', 'Label', 'Read-only', '≥ 1', 'Theo dữ liệu', '- n = số người của phía đó = N + 1 của chip.'),
            ('Danh sách người', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
             ['- Mỗi người 1 dòng: STT, avatar 2 chữ cái đầu, họ tên, chức vụ (nếu có)', '- Thứ tự như trên meeting']),
            ('Nút ×', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng popup.'),
        ],
        ev=[
            ('Bấm chip “+N”', 'Click', 'After:\n– Mở popup đúng phía (công ty / khách hàng); không gọi máy chủ.'),
            ('Bấm × / ra ngoài / Esc', 'Click', 'After:\n– Đóng popup, bảng giữ nguyên.'),
        ])
d.p('2.6.%d Mục đích thiết kế popup' % k6)
d.bullets([
    'Trả lời: meeting này có những ai tham dự (phía công ty / phía khách hàng), chức vụ gì — vì bảng chỉ hiện 1 người để giữ dòng gọn.',
    'Là popup để giữ nguyên bảng, bộ lọc, trang và vị trí cuộn; không cần mở cả panel chi tiết chỉ để xem danh sách người.',
    'Khớp số: số người trong popup = N + 1 của chip đã bấm.',
    'Chỉ đọc; đóng là quay lại đúng chỗ. Mỗi lần mở dựng lại từ dữ liệu của dòng, không giữ trạng thái cũ.',
])
d.p('2.6.%d Các biến thể theo con số bấm' % (k6 + 1))
d.popup_variant_table([
    ('Chip “+N” cột Thành phần công ty', 'Mọi người dự phía công ty của meeting', 'Thành phần công ty', '— (không có ô lọc)'),
    ('Chip “+N” cột Thành phần bên KH', 'Mọi người dự phía khách hàng (kèm chức vụ)', 'Thành phần bên khách hàng', '— (không có ô lọc)'),
])
d.p('2.6.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % (k6 + 2))
d.data_table([
    ('Dòng “n người tham dự”', 'Đếm người trong danh sách thành phần của phía đã bấm (có sẵn trong dữ liệu báo cáo).', '—'),
])

# ------------------------------------------------------------ 2.7
k7 = fr(7, 'Xem lịch sử chấm công GPS',
        rule=('- Màn Xem chi tiết.', 'detail'),
        intro=dict(
            ten='Xem lịch sử chấm công GPS của các phiếu công tác lập từ meeting',
            mota='Popup liệt kê các lượt chấm công GPS (thời gian, địa điểm, tọa độ) trên mọi phiếu công tác lập từ meeting, theo từng '
                 'nhân viên, để kiểm chứng việc đi gặp khách hàng.',
            tacnhan=TN, dieukien=DKROW + '\n4. Meeting có phiếu công tác đã có chấm công GPS.',
            chinh='1. Người dùng bấm “Xem lịch sử chấm công” ở cột Phiếu công tác.\n'
                  '2. Hệ thống mở popup “Lịch sử chấm công GPS”, dòng phụ “<mã meeting> — <tên meeting>”, hiện “Đang tải lịch sử chấm '
                  'công...”.\n3. Hệ thống kiểm meeting thuộc phạm vi xem, lấy các lượt chấm công GPS, nhóm theo nhân viên.\n'
                  '4. Popup hiện từng nhân viên với bảng Thời gian – Vị trí chấm công (GPS).\n5. Người dùng bấm “Xem bản đồ” để mở Google '
                  'Maps ở tab mới, hoặc bấm Đóng.',
            phu='• Meeting ngoài phạm vi xem / không có lượt chấm công → “Chưa có lịch sử chấm công”.\n'
                '• Máy chủ lỗi → “Lỗi khi tải lịch sử chấm công”.\n'
                '• Lượt chấm công không có tọa độ hợp lệ → hiện địa điểm, không có link “Xem bản đồ”.',
            dacbiet='Hệ thống không lưu “vào / ra” → nhãn SUY ĐOÁN theo thứ tự trong từng ngày (BR-07).'),
        layout=dict(menu=MENU + ' => Xem lịch sử chấm công', modal='Lịch sử chấm công GPS', shot=shot('06_attendance'),
                    shot_caption='Popup Lịch sử chấm công GPS'),
        ui_kw=dict(required=False),
        ui=[
            ('Tiêu đề popup', 'Label', 'Hiển thị', '–', 'Hiển thị', ['- “Lịch sử chấm công GPS”', '- Dòng phụ “<mã meeting> — <tên meeting>”']),
            ('Tên nhân viên', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Mỗi nhân viên có chấm công 1 khối, đầu khối là họ tên.'),
            ('Cột Thời gian', 'Text', 'Read-only', 'HH:mm:ss dd/mm/yyyy', 'Theo dữ liệu',
             ['- Nhãn trên: “Vào (suy đoán)”, “Ra (suy đoán)”, “Chấm công giữa”, “Chấm công (chưa rõ vào/ra)” (BR-07)',
              '- Dưới: thời điểm chấm công']),
            ('Cột Vị trí chấm công (GPS)', 'Text', 'Read-only', '–', 'Theo dữ liệu',
             ['- Địa điểm chấm công (vd địa chỉ, “Tra soát công”); trống: “—”',
              '- “GPS: <vĩ độ>, <kinh độ> · Xem bản đồ” khi có tọa độ hợp lệ',
              '- Bấm “Xem bản đồ” → Google Maps ở tab mới']),
            ('Trạng thái đang tải / rỗng', 'Label', 'Hiển thị', '–', 'Ẩn',
             ['- “Đang tải lịch sử chấm công...”', '- “Chưa có lịch sử chấm công”']),
            ('Nút Đóng / ×', 'Button', 'Enable', '–', 'Hiển thị', '- Đóng popup.'),
            ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- “Lỗi khi tải lịch sử chấm công”.'),
        ],
        ev=[
            ('Bấm “Xem lịch sử chấm công”', 'Click',
             'Before:\n– Meeting phải thuộc phạm vi xem của người dùng (cùng phạm vi báo cáo); ngoài phạm vi → trả rỗng.\n'
             'During:\n– Lấy lượt chấm công GPS của mọi phiếu công tác lập từ meeting, xếp theo thời gian; lỗi → “Lỗi khi tải lịch sử chấm '
             'công”.\nAfter:\n– Hiện theo nhân viên, gán nhãn vào / ra theo ngày.'),
            ('Bấm “Xem bản đồ”', 'Click', 'After:\n– Mở Google Maps tại tọa độ ở tab mới.'),
            ('Bấm Đóng / × / Esc', 'Click', 'After:\n– Đóng popup, xóa dữ liệu đã tải.'),
        ])
d.p('2.7.%d Mục đích thiết kế popup' % k7)
d.bullets([
    'Trả lời: người đi công tác cho meeting này có thật sự có mặt ở khách hàng không — lúc nào, ở địa điểm nào, tọa độ nào.',
    'Là popup để quản lý kiểm chứng ngay trên báo cáo, không phải mở phiếu công tác hay màn chấm công.',
    'Ràng buộc: chỉ trả dữ liệu khi meeting thuộc phạm vi xem của báo cáo; nút chỉ hiện khi đã có lượt chấm công.',
    'Người dùng có thể mở bản đồ từng lượt; đóng popup là dữ liệu bị xóa, lần mở sau tải lại.',
])
d.p('2.7.%d Các biến thể theo con số bấm' % (k7 + 1))
d.popup_variant_table([
    ('Nút “Xem lịch sử chấm công” của 1 meeting', 'Lượt chấm công GPS của mọi phiếu công tác lập từ meeting, nhóm theo nhân viên',
     'Lịch sử chấm công GPS — <mã> — <tên meeting>', '— (không có ô lọc)'),
])
d.p('2.7.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % (k7 + 2))
d.data_table([
    ('Tập lượt chấm công', 'Các lượt chấm công GPS loại công tác của mọi phiếu công tác lập từ meeting, xếp theo thời gian, nhóm theo '
                           'nhân viên.', '—'),
    ('Nhãn Vào / Ra', 'Trong từng ngày của từng nhân viên: lượt đầu “Vào (suy đoán)”, lượt cuối “Ra (suy đoán)”, ở giữa “Chấm công '
                      'giữa”; ngày chỉ 1 lượt “Chấm công (chưa rõ vào/ra)”.', '—'),
])

# ------------------------------------------------------------ 2.8
k8 = fr(8, 'Xem chi tiết meeting',
        rule=('- Màn Xem chi tiết.', 'detail'),
        intro=dict(
            ten='Xem chi tiết meeting trên panel bên phải',
            mota='Panel trượt từ bên phải hiển thị đầy đủ thông tin 1 meeting (thông tin cuộc họp, khách hàng & người liên hệ, thành phần, '
                 'kết luận, khảo sát nhu cầu, file đính kèm, thông tin khác) mà không rời báo cáo.',
            tacnhan=TN, dieukien=DKROW,
            chinh='1. Người dùng bấm tên meeting.\n2. Hệ thống mở panel, hiện “Đang tải chi tiết…”, lấy chi tiết meeting.\n'
                  '3. Panel hiện đầu panel (tên, nhãn Meeting, trạng thái, mã, thời gian) và các khối thông tin.\n'
                  '4. Người dùng bấm “Xem biên bản” (mục 2.9), “Xem chi tiết” (màn chi tiết meeting ở tab mới), “Sửa” (nếu có quyền) '
                  'hoặc × để đóng.',
            phu='• Lỗi tải → “Không tải được chi tiết”, panel trống.\n'
                '• Khối không có dữ liệu → không hiện.\n'
                '• Bấm ra vùng mờ ngoài panel → đóng panel.',
            dacbiet=None),
        layout=dict(menu=MENU + ' => Tên meeting', shot=shot('07_drawer'), shot_caption='Panel Chi tiết meeting',
                    note='Panel được mở ngay trên màn báo cáo theo đường dẫn ở trên.'),
        extra=[(shot('07b_meeting_show'), 'Bấm “Xem chi tiết” trên panel: màn chi tiết meeting mở ở tab mới')],
        ui_kw=dict(required=False),
        ui=[
            ('Đầu panel', 'Label', 'Hiển thị', '–', 'Theo dữ liệu',
             ['- Tên meeting; nhãn “Meeting”; chấm màu + tên trạng thái; mã meeting',
              '- Thời gian: “dd/mm/yyyy · HH:mm–HH:mm” (khác ngày: “Từ dd/mm/yyyy – dd/mm/yyyy · giờ”)']),
            ('Khối Thông tin cuộc họp', 'Text', 'Read-only', '–', 'Theo dữ liệu', '- Loại meeting, Hình thức, Địa điểm.'),
            ('Khối Khách hàng & người liên hệ', 'Text', 'Read-only', '–', 'Theo dữ liệu', '- Khách hàng, Người liên hệ (tên – chức vụ – điện thoại).'),
            ('Khối Thành phần tham dự', 'Text', 'Read-only', '–', 'Theo dữ liệu', '- Người chủ trì, Thành phần công ty, Thành phần khách hàng.'),
            ('Khối Kết luận cuộc họp', 'Text', 'Read-only', '–', 'Ẩn khi trống', '- Kết luận của biên bản.'),
            ('Khối Khảo sát nhu cầu khách hàng', 'Text', 'Read-only', '–', 'Ẩn khi trống',
             '- Chỉ meeting “Họp tìm hiểu & Giới thiệu SP” có khảo sát: nhu cầu theo lĩnh vực + trạng thái xử lý.'),
            ('Khối File đính kèm', 'Text', 'Read-only', '–', 'Ẩn khi trống', '- Tài liệu chuẩn bị / file biên bản; Xem trước, Tải xuống.'),
            ('Khối Thông tin khác', 'Text', 'Read-only', '–', 'Theo dữ liệu', '- Người tạo.'),
            ('Nút Xem biên bản', 'Button', 'Enable / Ẩn', '–', 'Ẩn', ['- Hiện khi meeting đã có biên bản', '- Bấm → mục 2.9']),
            ('Nút Xem chi tiết', 'Button', 'Enable', '–', 'Hiển thị', '- Mở màn chi tiết meeting ở tab mới.'),
            ('Nút Sửa', 'Button', 'Enable / Ẩn', '–', 'Ẩn khi thiếu quyền',
             ['- Chỉ hiện khi người dùng có quyền sửa meeting đó', '- Bấm → mở màn Sửa meeting ở tab mới']),
            ('Nút ×', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng panel.'),
            ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- “Không tải được chi tiết”.'),
        ],
        ev=[
            ('Bấm tên meeting', 'Click',
             'Before:\n– Quyền xem meeting gồm cả phạm vi của báo cáo này.\nDuring:\n– Lấy chi tiết; lỗi → “Không tải được chi tiết”.\n'
             'After:\n– Hiện panel; nút Sửa theo quyền sửa do máy chủ trả.'),
            ('Bấm Xem chi tiết', 'Click', 'After:\n– Mở màn chi tiết meeting ở tab mới; panel giữ nguyên.'),
            ('Bấm Sửa', 'Click', 'Before:\n– Chỉ khi có quyền sửa.\nAfter:\n– Mở màn Sửa meeting ở tab mới (báo cáo không tự tải lại).'),
            ('Bấm Xem biên bản', 'Click', 'After:\n– Mở popup Xem biên bản cuộc họp (mục 2.9).'),
            ('Bấm × / vùng mờ', 'Click', 'After:\n– Đóng panel, xóa dữ liệu đã tải.'),
        ])
d.p('2.8.%d Mục đích thiết kế popup' % k8)
d.bullets([
    'Trả lời: meeting trên dòng này họp nội dung gì, với ai, ai tham dự, kết luận ra sao, có file gì.',
    'Là panel bên phải (không chuyển màn) để giữ nguyên bảng, bộ lọc và trang; muốn thao tác tiếp thì mở màn chi tiết / sửa ở tab mới.',
    'Ràng buộc: meeting nào hiện trên báo cáo thì mở được panel (quyền xem chi tiết nới đúng bằng phạm vi báo cáo).',
    'Từ panel có thể xem biên bản, mở màn chi tiết, sửa (theo quyền). Mỗi lần mở tải lại chi tiết mới nhất.',
])
d.p('2.8.%d Các biến thể theo con số bấm' % (k8 + 1))
d.popup_variant_table([
    ('Tên meeting ở bảng', 'Chi tiết 1 meeting', '<Tên meeting>', '— (không có ô lọc)'),
])

# ------------------------------------------------------------ 2.9
k9 = fr(9, 'Xem biên bản cuộc họp',
        usecase=('FR-09', 'Xem biên bản cuộc họp', 'io', A2),
        rule=('- Màn Xem chi tiết.', 'detail'),
        intro=dict(
            ten='Xem trước bản in biên bản cuộc họp',
            mota='Popup xem trước bản in biên bản (khổ dọc) của meeting đã Hoàn thành, có nút In.',
            tacnhan=TN, dieukien=DKROW + '\n4. Meeting Hoàn thành và đã lập biên bản.',
            chinh='1. Người dùng bấm “Xem biên bản” ở bảng hoặc trên panel chi tiết.\n'
                  '2. Hệ thống mở popup “Xem biên bản cuộc họp”, tải bản in biên bản.\n'
                  '3. Popup hiện biên bản (Số biên bản, Ngày lập, Thông tin cuộc họp, Thời gian, thành phần, nội dung, kết luận…).\n'
                  '4. Người dùng bấm In để in, hoặc × để đóng.',
            phu='• Lỗi tải → popup hiện thông báo lỗi thay cho bản in.\n'
                '• Meeting chưa có biên bản → không có nút (bảng hiện “—”).',
            dacbiet='Letterhead theo công ty ghi trên meeting (quy tắc in chung).'),
        layout=dict(menu=MENU + ' => Xem biên bản', modal='Xem biên bản cuộc họp', shot=shot('08_minutes'),
                    shot_caption='Popup Xem biên bản cuộc họp'),
        ui_kw=dict(required=False),
        ui=[
            ('Tiêu đề popup', 'Label', 'Hiển thị', '–', 'Hiển thị', '- “Xem biên bản cuộc họp”.'),
            ('Vùng xem trước', 'Text', 'Read-only', 'Khổ dọc', 'Theo dữ liệu',
             '- Bản in “BIÊN BẢN CUỘC HỌP (MEETING RECORD)” của meeting.'),
            ('Nút In', 'Button', 'Enable', '–', 'Hiển thị', '- Mở hộp thoại in của trình duyệt.'),
            ('Nút ×', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng popup.'),
            ('Trạng thái đang tải / lỗi', 'Loading', 'Hiển thị', '–', 'Ẩn', '- Vòng tải khi đang dựng bản in; thông báo lỗi nếu thất bại.'),
        ],
        ev=[
            ('Bấm Xem biên bản', 'Click',
             'Before:\n– Meeting Hoàn thành, có biên bản.\nDuring:\n– Lấy bản in biên bản; lỗi → thông báo lỗi trong popup.\n'
             'After:\n– Hiện bản xem trước.'),
            ('Bấm In', 'Click', 'After:\n– Mở hộp thoại in; không ghi dữ liệu.'),
            ('Bấm × / Esc', 'Click', 'After:\n– Đóng popup.'),
        ])
d.p('2.9.%d Mục đích thiết kế popup' % k9)
d.bullets([
    'Trả lời: meeting Hoàn thành này đã kết luận gì, ai đề xuất / thực hiện, hạn ra sao — đúng nội dung biên bản.',
    'Là popup xem trước bản in để đọc và in ngay, không rời báo cáo.',
    'Ràng buộc: chỉ meeting Hoàn thành đã có biên bản mới có nút; nội dung = biên bản in từ màn Meeting.',
    'Người dùng có thể In; đóng là quay lại đúng chỗ.',
])
d.p('2.9.%d Các biến thể theo con số bấm' % (k9 + 1))
d.popup_variant_table([
    ('Nút “Xem biên bản” ở bảng', 'Biên bản của meeting trên dòng', 'Xem biên bản cuộc họp', '—'),
    ('Nút “Xem biên bản” trên panel chi tiết', 'Biên bản của meeting đang mở ở panel', 'Xem biên bản cuộc họp', '—'),
])

# ------------------------------------------------------------ 2.10
fr(10, 'Mở dự án TKT',
   rule=('- Màn Xem chi tiết.', 'detail'),
   intro=dict(
       ten='Mở màn chi tiết dự án TKT từ mã dự án',
       mota='Từ mã dự án TKT ở cột Dự án TKT, chuyển sang màn chi tiết dự án tiền khả thi.',
       tacnhan=TN, dieukien=DKROW + '\n4. Meeting có gắn dự án TKT.',
       chinh='1. Người dùng bấm mã dự án ở cột Dự án TKT.\n2. Hệ thống chuyển sang màn chi tiết Dự án TKT NGAY TRÊN TAB HIỆN TẠI.\n'
             '3. Người dùng bấm Quay lại của trình duyệt để về báo cáo.',
       phu='• Thiếu quyền xem dự án → màn Dự án TKT xử lý theo quy tắc của nó.\n'
           '• Quay lại báo cáo → báo cáo nạp lại từ đầu, bộ lọc về mặc định.',
       dacbiet=None),
   layout=dict(menu=MENU + ' => Mã dự án TKT', shot=shot('09_project'), shot_caption='Màn chi tiết Dự án TKT mở từ mã dự án'),
   extra=[(shot('09a_project_chip'), 'Mã dự án TKT ở cột Dự án TKT')] if os.path.exists(shot('09a_project_chip')) else None,
   ui_kw=dict(required=False),
   ui=[
       ('Mã dự án ở cột Dự án TKT', 'Button', 'Enable', '–', 'Theo dữ liệu',
        ['- Chip mã dự án, bấm được', '- Bấm → chuyển màn trên tab hiện tại (không mở tab mới)']),
       ('Màn chi tiết Dự án TKT', 'Modal', 'Read-only', '–', '–', '- Màn của phân hệ CSKH trước bán › Dự án TKT, theo đặc tả riêng.'),
   ],
   ev=[
       ('Bấm mã dự án', 'Click', 'After:\n– Chuyển sang màn chi tiết dự án; rời màn báo cáo.'),
   ])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn %s; không lặp lại các quy tắc đã có trong SRS quy tắc chung.' % TEN,
           anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Tập meeting của báo cáo', [
        '– Chỉ meeting có gắn khách hàng.',
        '– Trạng thái Lên lịch, Chốt lịch, Hoàn thành, Hủy (không lấy Đang tạo).',
        '– Kỳ báo cáo xét ngày bắt đầu meeting.'],
     ['Xem báo cáo', 'Lọc', 'Xuất Excel']),
    ('BR-02', 'Thị trường và khu vực kinh doanh', [
        '– Khu vực kinh doanh = khu vực chứa phường/xã của khách hàng; khu vực đã khoá vẫn được gom.',
        '– Khách thuộc khu vực → thị trường = tỉnh của khu vực; không thuộc → tỉnh ghi trên khách (luật L1).',
        '– Không xác định tỉnh → “Chưa xác định thị trường”; không thuộc khu vực → “Chưa xác định khu vực” (riêng từng tỉnh).',
        '– Tên / mã khách hàng trống trên meeting → lấy theo danh mục khách hàng.'],
     ['Xem báo cáo', 'Lọc', 'Xuất Excel']),
    ('BR-03', 'Phạm vi theo quyền', [
        '– Mã %s: mức Tổng công ty → mọi meeting; Công ty → meeting của công ty đang làm việc + meeting mình tạo; Phòng ban → meeting '
        'của phòng ban / bộ phận mình quản lý + meeting mình tạo.' % CODE,
        '– Không có mức nào → meeting mình tạo hoặc mình là thành phần.',
        '– Không chặn mở màn; menu không gắn quyền.'],
     ['Tất cả chức năng']),
    ('BR-04', 'Thứ tự và đánh số', [
        '– Tỉnh A→Z (chưa xác định cuối) → khu vực A→Z (chưa xác định cuối) → khách hàng A→Z → thời gian bắt đầu tăng dần.',
        '– STT: Thị trường I, II…; Khu vực 1, 2… (đếm lại trong tỉnh); Khách hàng 1.1…; Meeting 1.1.1…'],
     ['Xem báo cáo', 'Xuất Excel']),
    ('BR-05', 'Chỉ tiêu tổng hợp', [
        '– Tính trên toàn bộ tập (không theo trang).',
        '– Dự án: số dự án TKT khác nhau. KH mới: khách khác nhau có ngày tạo trong kỳ (kỳ trống = mọi khách của tập).',
        '– Tỷ lệ hoàn thành = Hoàn thành ÷ tổng × 100, 1 chữ số thập phân.',
        '– Theo phòng chủ trì: phòng của người chủ trì (thiếu → người tạo).'],
     ['Xem báo cáo', 'Lọc']),
    ('BR-06', 'Phân trang theo meeting', [
        '– 10 / 20 / 50 / 100 meeting mỗi trang, mặc định 20.',
        '– Nhóm dựng lại trên từng trang; số khách hàng / meeting trên dòng nhóm chỉ của trang đang xem; STT nhóm đánh lại mỗi trang.'],
     ['Xem báo cáo']),
    ('BR-07', 'Nhãn chấm công GPS', [
        '– Lấy lượt chấm công GPS của các phiếu công tác lập từ meeting; meeting ngoài phạm vi xem → rỗng.',
        '– Theo từng ngày: đầu “Vào (suy đoán)”, cuối “Ra (suy đoán)”, giữa “Chấm công giữa”, 1 lượt “Chấm công (chưa rõ vào/ra)”.'],
     ['Xem lịch sử chấm công GPS']),
    ('BR-08', 'Xuất Excel', [
        '– Toàn bộ meeting theo bộ lọc + thứ tự báo cáo, mỗi meeting 1 dòng, 16 cột cố định; không phân trang.',
        '– File không có logo, tiêu đề, cột Phòng chủ trì (khác bảng trên màn).'],
     ['Xuất Excel']),
    ('BR-09', 'Chỉ đọc', [
        '– Màn không ghi dữ liệu meeting (không thêm, sửa, xóa, hủy); Sửa meeting mở màn Meeting ở tab mới.',
        '– Chỉ “Cài đặt bộ lọc” lưu cấu hình hiển thị ô lọc của người dùng.'],
     ['Tất cả chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây là nguồn dữ liệu của báo cáo (meeting, khách hàng, khu vực kinh doanh, dự án TKT, phiếu công tác, chấm công) '
    'hoặc được mở từ báo cáo. Báo cáo chỉ đọc, không ghi lại màn nào.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (nguồn meeting: trạng thái, thời gian, chủ trì, thành phần, lý do hủy; tạo / sửa / hủy / xóa meeting '
                     'làm ở đây; màn chi tiết + màn Sửa mở từ panel)', 'Meeting -> Tổng hợp meeting'),
    ('2', 'Meeting', 'Biên bản meeting (lập biên bản → nút Xem biên bản, khối Kết luận; meeting quá hạn biên bản tự hủy)',
     'Meeting -> Tổng hợp meeting'),
    ('3', 'Meeting', 'Loại meeting (nguồn ô lọc Loại meeting, cột Loại meeting)', 'Meeting -> Danh mục'),
    ('4', 'Danh mục dùng chung', 'Khách hàng (tên, mã, phường/xã, tỉnh, ngày tạo → Thị trường, Khu vực, KH mới)', 'Danh mục dùng chung -> Đối tác'),
    ('5', 'Danh mục dùng chung', 'Khu vực kinh doanh, Tỉnh/TP, Phường/xã (gom phường/xã thành khu vực → cấp Khu vực kinh doanh)',
     'Danh mục dùng chung -> Địa lý'),
    ('6', 'CSKH trước bán', 'Dự án TKT (cột Dự án TKT, ô Dự án; mã dự án mở màn chi tiết dự án)', 'CSKH trước bán -> Dự án TKT'),
    ('7', 'Công việc', 'Phiếu đề xuất công tác (nghiệp vụ) lập từ meeting (cột Phiếu công tác) và chấm công GPS của phiếu (popup Lịch sử '
                       'chấm công)', 'Công việc -> Phân công công việc'),
    ('8', 'Hành chính nhân sự', 'Hồ sơ nhân sự (phòng ban của người chủ trì → cột / khối Phòng chủ trì)', 'Hành chính nhân sự -> Nhân sự'),
    ('9', 'CSKH trước bán', 'Các báo cáo thị trường cùng luật Thị trường / Khu vực kinh doanh (#12091): Báo cáo phát triển thị trường - '
                            'Khách hàng, Báo cáo kết quả CSKH tiềm năng…', 'CSKH trước bán -> Báo cáo thị trường'),
], widths=[0.5, 1.3, 2.9, 1.8])

d.save()
print('Đã ghi', OUT)
