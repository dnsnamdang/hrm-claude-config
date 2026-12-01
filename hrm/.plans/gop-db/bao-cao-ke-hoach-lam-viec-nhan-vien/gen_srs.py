# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo kế hoạch & kết quả làm việc theo nhân viên" (phân hệ CSKH trước bán › Báo cáo › Báo cáo thị trường; cũng có ở
phân hệ Công việc › Báo cáo) — form chuẩn + quy định màn BÁO CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup) +
chuẩn 04/11 (Mục lục trang riêng căn giữa, Phần 5 bảng 4 cột) + độ chi tiết BRIEF_SRS_DETAIL (31/10).

Chạy: python gen_srs.py  → SRS - Báo cáo kế hoạch & kết quả làm việc theo nhân viên.docx
Bản cũ (form 13/10/2026, trước khi đổi tên Task/Issue → Nhiệm vụ/Vấn đề, trước GĐ3 phân quyền theo mã): gen_srs_cu.py (giữ lại, không chạy).
Khuôn chép: ../tong-hop-xuat-nhap-ton/gen_srs.py + ../hoat-dong-kho/gen_srs.py (09–10/11, báo cáo đạt chuẩn mới nhất).
Nguồn đọc 01/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/assign/report/employee-work-performance/{index.vue, format.js, components/{WorkSummary, WorkTable, WorkDrillModal,
      PrintOptionsModal, DrillNum, InfoTip}.vue}, components/report/{ReportMeetingDetailDrawer, V2BaseReportModal}.vue,
      components/print/ReportPrintPreviewModal.vue, utils/mixins/reportPrintPreviewMixin.js, components/CheckboxMultiSelect.vue,
      components/V2BaseCompanyDepartmentFilter.vue, components/subsystem-menu/presale.js (nhóm Báo cáo thị trường),
      components/menu-sidebar.js (phân hệ Công việc › Báo cáo), middleware/checkPermission.js.
  BE  Modules/Assign/{Routes/api.php (7 route GET, không checkPermission — gate trong service),
      Http/Controllers/Api/V1/EmployeeWorkPerformanceReportController.php, Services/Report/EmployeeWorkPerformanceService.php,
      Services/Report/EmployeeWorkPerformancePrintService.php, Services/Report/EmployeeWorkPerformance/{WorkAssignmentCollector,
      EmployeeWorkTreeBuilder, WorkMetrics, WorkStatusLabel}.php, Services/MyTodo/WorkItemStatusGroup.php},
      app/Support/Permissions/Catalog/assign.php (mã assign.bao_cao_ke_hoach_ket_qua_lam_viec.view, scopes 1/2/3).
  Tài liệu: design.md, design-phase4.md, plan.md cùng thư mục.
Ảnh: ./bckhlv_shots — dev http://hrm-crm.eteksofts.com 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt).
  Kỳ mẫu "Quý này" (01/10–31/12/2026); panel Nhiệm vụ / Phiếu giao việc chụp ở kỳ "Năm nay" (quý này dev không có 2 loại đó).
Đối soát dev 01/12/2026 (chỉ GET): Quý này — Tổng đầu việc 1,220 = Meeting 857 + P. công tác 363 (Nhiệm vụ / Vấn đề / P. giao việc 0)
  = Đã hoàn thành 668 + Đang thực hiện 1 + Quá hạn 352 + Dừng / Huỷ / Từ chối 199; ô Tổng dòng TỔNG 1,220 (rê chuột “1,220 phiếu ·
  1,636 lượt tham gia” = ⓘ khối Khối lượng); popup Tổng 1,220 / 1,220 dòng, popup Meeting 857, popup P. công tác 363 (547 lượt),
  popup Quá hạn 352, popup PHÒNG THIẾT BỊ Ô TÔ 2 = 75 = ô Tổng của dòng phòng (100 lượt); bản in danh sách chi tiết 1,220 đầu việc
  (1,636 lượt). Năm nay 5,977 đầu việc → In danh sách chi tiết báo vượt trần 2,000 dòng.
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

TEN = 'Báo cáo kế hoạch & kết quả làm việc theo nhân viên'
MAN = TEN
SHOTS = os.path.join(HERE, 'bckhlv_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => %s' % MAN
MENU_CV = 'Phân hệ Công việc => Báo cáo => %s' % MAN
RIENG = 'Chỉ bổ sung quy tắc riêng của %s.' % MAN
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung '
       '(SRS_Các quy tắc chung_VN_1.0), không thực hiện bước After.')
QUYEN = 'Xem báo cáo kế hoạch & kết quả làm việc theo nhân viên'
MA_QUYEN = 'assign.bao_cao_ke_hoach_ket_qua_lam_viec.view'
M_NOPERM_PAGE = '“Bạn không có quyền xem báo cáo này.”'
M_NOPERM_CTY = '“Bạn không có quyền xem báo cáo của công ty này.”'
M_EMPTY = '“Không có đầu việc nào khớp bộ lọc.”'
M_NOTYPE = '“Chưa bật loại công việc nào trong bộ lọc nên bảng và khối tổng hợp đang trống.”'
M_LOADERR = '“Không tải được báo cáo. Vui lòng thử lại.”'
M_NOTREADY = '“Báo cáo chưa tải xong, vui lòng thử lại.”'
M_XLS_ERR = '“Lỗi khi xuất Excel”'
M_DRILL_ERR = '“Lỗi khi tải danh sách chi tiết”'
M_NOPRINT = '“Không có dữ liệu để in”'
M_PRINTERR = '“Không tải được dữ liệu in”'
M_LIMIT = ('“Danh sách có N dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng '
           'thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.”')
FILE_MAIN = 'bao-cao-ke-hoach-lam-viec-nhan-vien.xlsx'
FILE_DRILL = 'danh-sach-dau-viec.xlsx'

A = 'Quản lý (Ban giám đốc / Trưởng phòng / Trưởng bộ phận)'
TN = ('Người dùng có quyền thực hiện chức năng: “%s” ở 1 trong 3 mức phạm vi Công ty / Phòng ban / Bộ phận (V1–V3, Phần 2); phạm vi '
      'nhân viên theo mức cao nhất.' % QUYEN)
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Người dùng có quyền “%s” (mức Công ty, Phòng ban hoặc Bộ phận) tại công ty đang làm việc.\n'
      '3. Công ty đang làm việc có nhân viên trong phạm vi quyền.' % QUYEN)

# ------------------------------------------------------------------ nội dung icon ⓘ — chép NGUYÊN VĂN từ code FE
TIP_TITLE = ('Theo dõi khối lượng và kết quả làm việc của từng nhân viên, biết được ai đang nhiều việc, có khả năng thực hiện công việc '
             'hay không.')
TIP_MUC_DICH = ('MỤC ĐÍCH BÁO CÁO • Theo dõi KHỐI LƯỢNG và KẾT QUẢ làm việc của Phòng ban - Bộ phận - Nhân viên trong kỳ • Gom 5 '
                'nguồn: Meeting · Nhiệm vụ · Vấn đề · Phiếu công tác · Phiếu giao việc • Biết được ai đang nhiều việc, việc nào quá '
                'hạn, tỷ lệ hoàn thành của từng người • Bấm vào con số để mở danh sách đầu việc chi tiết')
TIP_KHOI_LUONG = ('KHỐI LƯỢNG CÔNG VIỆC TRONG KỲ • Mọi đầu việc có khoảng thời gian GIAO NHAU với kỳ; gom 5 nguồn Meeting · Nhiệm vụ '
                  '· Vấn đề · Phiếu công tác · Phiếu giao việc • Tổng đầu việc: số CẤP CÔNG TY nên đếm theo PHIẾU (<S> lượt tham gia '
                  'gộp còn <T> phiếu) • Nhân viên có việc: số người có ít nhất 1 đầu việc / <N> nhân viên trong phạm vi đang lọc • Ai '
                  'có tên trong danh sách thực hiện của phiếu đều được tính (chỉ meeting mới có người chủ trì) • Tắt bớt loại ở ô '
                  '"Loại công việc" thì các số giảm theo')
TIP_TRANG_THAI = ('TRẠNG THÁI XỬ LÝ • Đã hoàn thành + Đang thực hiện + Quá hạn + Dừng / Huỷ / Từ chối = Tổng đầu việc • Đã hoàn '
                  'thành — Meeting / Nhiệm vụ Hoàn thành · Vấn đề Đã xử lý / Đã đóng · Phiếu công tác & giao việc đã duyệt kết quả • '
                  'Đang thực hiện — chưa xong, chưa dừng/huỷ, CHƯA quá hạn (gồm cả nháp / chờ duyệt còn hạn) • Quá hạn — hạn đã qua '
                  'ĐẦU NGÀY hôm nay mà việc chưa xong • Dừng / Huỷ / Từ chối — vẫn tính vào Tổng, không tính quá hạn (gồm Nhiệm vụ '
                  'Tạm dừng) • Nhóm nào bằng 0 thì không hiện')
TIP_CACH_DEM = ('CÁCH ĐẾM • Ai có tên trong danh sách thực hiện của phiếu đều được tính (chỉ meeting mới có người chủ trì) • Dòng '
                'Nhân viên tính +1 cho MỖI người tham gia (1 cuộc họp 3 người dự = 3) • Dòng Bộ phận / Phòng ban / TỔNG đếm theo '
                'PHIẾU (cuộc họp đó chỉ là 1) nên dòng cha nhỏ hơn tổng các dòng con • 1 phiếu có người ở 2 phòng được tính 1 ở MỖI '
                'phòng nên cộng các phòng có thể lớn hơn dòng TỔNG • Hover ô Tổng của dòng cha để xem số lượt tham gia • Dòng TỔNG '
                'tính trên toàn bộ dữ liệu đã lọc, không theo trang')
TIP_TYPE = {
    'Meeting': ('SỐ MEETING • Nguồn: màn Lịch meeting (/assign/meeting) • Mốc thời gian: ngày họp nằm trong kỳ • Tính cho chủ trì + '
                'mọi thành viên dự họp • Cấp Bộ phận / Phòng ban đếm theo phiếu: 1 cuộc họp nhiều người dự vẫn là 1'),
    'Nhiệm vụ': ('SỐ NHIỆM VỤ • Nguồn: màn Công việc (/assign/tasks) • Mốc thời gian: khoảng Ngày bắt đầu – Hạn hoàn thành giao nhau '
                 'với kỳ • Tính cho người được giao'),
    'Vấn đề': ('SỐ VẤN ĐỀ • Nguồn: màn Vấn đề (/assign/issues) • Mốc thời gian: khoảng Ngày phát hiện – Hạn xử lý giao nhau với kỳ • '
               'Tính cho người được giao'),
    'P. công tác': ('SỐ PHIẾU CÔNG TÁC • Nguồn: màn Phiếu giao công tác (/assign/assign_business) • Mốc thời gian: khoảng Ngày đi – '
                    'Ngày về giao nhau với kỳ • Tính cho MỌI nhân viên trong đoàn • Cấp Bộ phận / Phòng ban đếm theo phiếu: cả đoàn '
                    'đi chung vẫn là 1'),
    'P. giao việc': ('SỐ PHIẾU GIAO VIỆC • Nguồn: màn Phiếu giao việc tại Công ty (/assign/assign_jobs) • Mốc thời gian: khoảng Ngày '
                     'giao – Hạn hoàn thành giao nhau với kỳ • Tính cho mọi nhân viên thực hiện • Cấp Bộ phận / Phòng ban đếm theo '
                     'phiếu: nhiều người thực hiện vẫn là 1'),
}
TIP_TONG = ('TỔNG KHỐI LƯỢNG • Cộng ngang các cột loại công việc ĐANG BẬT của chính dòng đó • Dòng NHÂN VIÊN: mỗi người tham gia tính '
            '+1 • Dòng BỘ PHẬN / PHÒNG BAN / TỔNG: đếm theo PHIẾU, nhiều người vẫn là 1 • Hover vào ô số của dòng cha để xem "N phiếu · '
            'M lượt tham gia"')
TIP_DA_HT = 'ĐÃ HOÀN THÀNH • Số đầu việc thuộc nhóm trạng thái "Đã hoàn thành" • Bấm vào số để mở danh sách chi tiết'
TIP_TY_LE = ('TỶ LỆ HOÀN THÀNH • Đã HT ÷ Tổng của CHÍNH dòng đó • Mẫu số gồm cả việc đang thực hiện, quá hạn và huỷ/từ chối')
TIP_KPI_HT = 'CÔNG THỨC • Đã hoàn thành ÷ Tổng đầu việc trong danh sách đang lọc'
TIP_KPI_QH = 'CÔNG THỨC • Quá hạn ÷ Tổng đầu việc trong danh sách đang lọc'


def tip(text):
    """Icon ⓘ: “nguyên văn” — mỗi ý 1 dòng (quy tắc 1 + 2 "Viết bảng giao diện cho người đọc")."""
    parts = text.split(' • ')
    out = ['- Icon ⓘ: “%s' % parts[0]]
    out += ['   • %s' % x for x in parts[1:]]
    out[-1] += '”'
    return out


d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/employee-work-performance', full_url='', img_dir=UML)
ICONS_PRESALE = {k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_baocao', 'Báo cáo thị trường': 'menu_nhom', MAN: 'menu_muc',
    'In danh sách': 'btn_in', 'Xuất Excel': 'btn_xuat', 'Cài đặt bộ lọc': 'btn_caidat', 'Ẩn tìm kiếm nâng cao': 'btn_antimkiem',
    'Ô chọn cấp xem': 'o_capxem', 'Con số': 'so_drill', 'Mã/Số phiếu': 'link_ma', 'Xem tổng hợp': 'btn_xemtonghop',
    'In danh sách chi tiết': 'btn_in_ds', 'Xuất Excel danh sách': 'btn_xuat_ds',
}.items()}
ICONS_CV = {k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ Công việc': 'menu_phanhe_cv', 'Báo cáo': 'menu_baocao_cv', MAN: 'menu_muc_cv',
}.items()}
d.set_menu_icons(ICONS_PRESALE)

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
    menus = layout.pop('menus', None)
    if menus:   # màn có 2 lối vào: mỗi lối 1 dòng Menu + phạm vi hiển thị
        d.p('Đường dẫn màn hình (2 lối vào, cùng một màn, cùng phạm vi dữ liệu):')
        for icons, menu, note in menus:
            d.set_menu_icons(icons)
            d._menu_para(menu)
            d.p(note)
        d.set_menu_icons(ICONS_PRESALE)
        d.figure(layout['shot'], layout['shot_caption'], width_in=6.2)
    else:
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
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo kế hoạch & kết quả làm việc theo nhân viên — báo cáo mới xây dựng trên '
    'HRM (không chuyển từ ERP), đặt ở phân hệ CSKH trước bán (nhóm Báo cáo thị trường) và phân hệ Công việc (nhóm Báo cáo), nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo cho biết, TRONG MỘT KỲ, mỗi phòng ban, bộ phận, nhân viên có bao nhiêu đầu việc thuộc 5 loại '
    '(Meeting, Nhiệm vụ, Vấn đề, Phiếu công tác, Phiếu giao việc), đã hoàn thành bao nhiêu, bao nhiêu đang quá hạn, tỷ lệ hoàn thành '
    'ra sao — để quản lý biết ai đang nhiều việc, ai đang trễ việc.',
    'Ghi rõ cách tính từng con số (dòng tóm tắt, 2 khối tổng hợp, dòng TỔNG, từng cột của bảng chi tiết báo cáo) và cách đếm theo '
    'PHIẾU ở dòng cha / theo NGƯỜI ở dòng nhân viên, để người nghiệm thu đối soát được số trên bảng với số dòng của popup danh sách '
    'đầu việc chi tiết, bản in và file Excel (mục 2.1.5, 2.5.7).',
    'Đặc tả mọi chỗ bấm được: bấm số mở popup Danh sách đầu việc chi tiết (mục 2.5, 6 biến thể); bấm mã / tên đầu việc trong popup mở '
    'chi tiết theo loại (mục 2.6).',
])
d.p('Phạm vi chức năng (8 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (dòng tóm tắt, 2 khối tổng hợp, bảng chi tiết báo cáo Phòng ban ▸ Bộ phận ▸ Nhân viên, phân trang theo phòng ban); '
    'Tìm kiếm và lọc (Kỳ báo cáo, Công ty, Trạng thái, Phòng ban – Bộ phận – Nhân viên, Loại công việc); Cài đặt bộ lọc; Chọn cấp xem '
    'và bung / thu gọn dòng; Xem danh sách đầu việc chi tiết (popup); Xem chi tiết đầu việc; In danh sách (2 chế độ); Xuất Excel.',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt, Import Excel, Lịch sử thay đổi, '
    'Tùy chỉnh cột (bộ cột tự theo ô Loại công việc). Đầu việc được tạo / sửa / đổi trạng thái ở màn của từng loại (Phần 5).',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Ban giám đốc / trưởng phòng / trưởng bộ phận xem khối lượng việc trong kỳ của từng người, việc nào quá hạn để nhắc đúng người; so '
    'tỷ lệ hoàn thành giữa các phòng, bộ phận, nhân viên.',
    'Bấm con số để xem đúng danh sách đầu việc đứng sau con số đó; in hoặc xuất Excel bảng theo dõi / danh sách để họp giao ban.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Đầu việc thuộc kỳ khi khoảng thời gian của nó GIAO NHAU với kỳ; ai có tên trong danh sách thực hiện của phiếu đều được tính '
    '(BR-01, BR-02).',
    'Dòng nhân viên đếm +1 cho mỗi người; dòng phòng ban / bộ phận / TỔNG và khối tổng hợp đếm theo PHIẾU (BR-03).',
    '4 nhóm trạng thái chia hết tổng: Đã hoàn thành · Đang thực hiện · Quá hạn · Dừng / Huỷ / Từ chối (BR-04).',
    'Phạm vi nhân viên theo mức quyền Công ty / Phòng ban / Bộ phận, luôn trong công ty đang làm việc; không có quyền thì không thấy '
    'menu, không vào được màn (BR-05).',
])
d.p('Thay đổi so với thiết kế ban đầu (design.md, design-phase4.md — ghi theo code hiện tại):')
d.bullets([
    'Tên 2 loại “Task”, “Issue” đổi thành “Nhiệm vụ”, “Vấn đề” trên màn, ⓘ, bản in và Excel.',
    'Phân quyền chuyển từ 3 quyền rời sang 1 quyền “%s” có 3 mức phạm vi (GĐ3 phân quyền theo mã, 28/10/2026).' % QUYEN,
    'Bỏ panel xem nhanh tự dựng cho đầu việc: Meeting mở panel chi tiết meeting dùng chung của các báo cáo; Nhiệm vụ / Vấn đề mở '
    'panel chi tiết có sẵn của màn đó ở chế độ chỉ xem; Phiếu công tác / Phiếu giao việc mở màn chi tiết ở tab mới.',
    'Bỏ ô “Chỉ tính việc chủ trì” và cột Vai trò (06/10/2026); ô “Chỉ hiện nhân viên có việc” dời từ bộ lọc lên dòng tóm tắt.',
    'Nhân viên đã nghỉ việc chỉ xuất hiện khi có đầu việc trong kỳ; nhân viên chưa gán bộ phận ở phòng CÓ chia bộ phận gom vào nhóm '
    '“Không thuộc bộ phận”.',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Đầu việc', 'Một chứng từ công việc thuộc 1 trong 5 loại: Meeting, Nhiệm vụ, Vấn đề, Phiếu công tác (phiếu giao công tác), Phiếu '
                 'giao việc (phiếu giao việc tại công ty).'),
    ('Người thực hiện', 'Người có tên trong danh sách thực hiện của đầu việc: Meeting = chủ trì + thành phần dự họp phía công ty; Nhiệm '
                        'vụ / Vấn đề = người được giao; Phiếu công tác = mọi nhân viên trong đoàn; Phiếu giao việc = mọi nhân viên '
                        'thực hiện.'),
    ('Lượt tham gia', 'Một cặp (đầu việc × người thực hiện). 1 cuộc họp 3 người dự = 1 đầu việc, 3 lượt tham gia.'),
    ('Đếm theo phiếu', 'Dòng Phòng ban / Bộ phận / TỔNG và khối tổng hợp đếm số ĐẦU VIỆC khác nhau (1 phiếu nhiều người vẫn là 1).'),
    ('Kỳ báo cáo', 'Khoảng thời gian xem: Ngày hôm nay, Tuần này, Tuần tiếp theo, Tháng này (mặc định), Tháng tiếp theo, Quý này, Năm '
                   'nay, Tuỳ chọn (tự chọn khoảng ngày).'),
    ('Nhóm trạng thái', '4 nhóm theo dõi chia hết tổng: Đã hoàn thành · Đang thực hiện · Quá hạn · Dừng / Huỷ / Từ chối. Khác “trạng '
                        'thái gốc” là trạng thái ghi trên từng phiếu.'),
    ('Cấp xem', 'Mức bung sẵn của bảng: Chỉ Phòng ban · Đến Bộ phận (mặc định) · Tất cả cấp (đến Nhân viên).'),
    ('P. công tác / P. giao việc', 'Viết tắt của Phiếu công tác / Phiếu giao việc trên tiêu đề cột.'),
    ('Đã HT / Tỷ lệ HT', 'Số đầu việc đã hoàn thành / Đã HT ÷ Tổng của chính dòng.'),
    ('Trạng thái bản ghi', 'Dòng báo cáo không có trạng thái Khóa / Hoạt động.'),
    ('Cấu trúc phân cấp', 'Phòng ban ▸ Bộ phận ▸ Nhân viên theo hồ sơ hiện tại của nhân viên.'),
    ('ⓘ', 'Icon thông tin; rê chuột để xem giải thích.'),
], widths=[1.8, 4.2])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 quyền xem “%s” (mã %s, phân hệ Công việc, nhóm Báo cáo) với 3 mức phạm vi gán theo vai trò ở từng công ty. Có quyền ở '
    'bất kỳ mức nào là thấy mục menu ở cả 2 phân hệ và dùng được MỌI chức năng; mức phạm vi quyết định nhân viên nào lên báo cáo. Máy '
    'chủ kiểm quyền và công ty ở mọi lần lấy số liệu, popup, in, xuất.' % (QUYEN, MA_QUYEN))
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Màn chỉ đọc. Xem báo cáo, lọc, cài đặt bộ lọc, chọn cấp xem, xem danh sách chi tiết, xem '
                                            'chi tiết đầu việc, In, Xuất Excel: ai có quyền V1 / V2 / V3 đều dùng được, các cột như nhau.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', '%s – Công ty' % QUYEN, 'Mọi nhân viên có hồ sơ thuộc công ty đang làm việc.'),
    ('V2', '%s – Phòng ban' % QUYEN, 'Nhân viên thuộc các phòng ban người dùng được phân công quản lý (trong công ty đang làm việc).'),
    ('V3', '%s – Bộ phận' % QUYEN, 'Nhân viên thuộc các bộ phận người dùng được phân công quản lý (trong công ty đang làm việc).'),
], widths=[0.8, 2.3, 2.9])
d.p('Ràng buộc bổ sung: có nhiều vai trò thì lấy mức cao nhất (V1 > V2 > V3). Quyền không có mức Tổng công ty: ô Công ty luôn khóa ở '
    'công ty đang làm việc, gửi công ty khác bị chặn ' + M_NOPERM_CTY + ' Không có ngoại lệ “chỉ xem việc của mình”. Phạm vi áp lên '
    'NGƯỜI THỰC HIỆN: đầu việc lên báo cáo khi có ít nhất 1 người thực hiện trong phạm vi; popup, chi tiết phiếu, bản in, Excel cùng '
    'phạm vi.')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo', '✅ cả công ty', '✅ phòng được quản lý', '✅ bộ phận được quản lý', '❌'),
    ('FR-02 Tìm kiếm và lọc', '✅ (Công ty khóa)', '✅ (Công ty khóa)', '✅ (Công ty khóa)', '❌'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '❌'),
    ('FR-04 Chọn cấp xem và bung / thu gọn dòng', '✅', '✅', '✅', '❌'),
    ('FR-05 Xem danh sách đầu việc chi tiết', '✅', '✅', '✅', '❌'),
    ('FR-06 Xem chi tiết đầu việc', '✅', '✅', '✅', '❌'),
    ('FR-07 In danh sách', '✅', '✅', '✅', '❌'),
    ('FR-08 Xuất Excel', '✅', '✅', '✅', '❌'),
], widths=[2.2, 0.9, 1.0, 1.0, 0.9])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền ở mức nào: mục “%s” không hiện ở menu của cả 2 phân hệ.' % MAN,
    'Mở thẳng đường dẫn màn khi không có quyền: hệ thống chuyển sang trang báo không được cấp quyền truy cập; nếu vẫn vào được màn thì '
    'màn chỉ hiện khung ' + M_NOPERM_PAGE + ', không gọi số liệu.',
    'Bị gỡ quyền khi đang mở màn: lần lọc / bấm số / in / xuất kế tiếp bị máy chủ chặn và báo ' + M_NOPERM_PAGE + '; báo cáo đang hiện '
    'giữ nguyên.',
    'Có quyền mức Phòng ban / Bộ phận nhưng chưa được phân công quản lý phòng / bộ phận nào: báo cáo 0 nhân viên, bảng hiện ' + M_EMPTY,
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Nút In danh sách, Xuất Excel', 'Luôn hiện ở đầu khối bộ lọc', 'Báo cáo chưa tải xong → báo ' + M_NOTREADY),
    ('Ô Công ty', 'Luôn hiện, luôn khóa', 'Công ty đang làm việc'),
    ('Ô Thời gian', 'Chỉ khi Kỳ báo cáo = Tuỳ chọn', 'Chưa đủ 2 ngày thì chưa tải lại'),
    ('Cột Meeting … P. giao việc', 'Loại đang bật ở ô Loại công việc', 'Tắt loại → ẩn cột loại đó'),
    ('Ô của khối Trạng thái xử lý', 'Nhóm có số > 0', 'Ô Tổng đầu việc luôn hiện'),
    ('Con số bấm được', 'Số > 0', 'Số 0 chữ xám, không bấm'),
], widths=[2.0, 2.0, 2.0])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A, [0, 1, 2])],
    [('FR-01', 'Xem báo cáo kế hoạch & kết quả làm việc', 'view'),
     ('FR-07', 'In danh sách', 'io'),
     ('FR-08', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp xem và bung / thu gọn dòng', 'view', 'extend', [0], None),
     ('FR-05', 'Xem danh sách đầu việc chi tiết (popup)', 'view', 'extend', [0], None),
     ('FR-06', 'Xem chi tiết đầu việc', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn %s' % MAN)

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
NUM_UI = []
for label in ['Meeting', 'Nhiệm vụ', 'Vấn đề', 'P. công tác', 'P. giao việc']:
    NUM_UI.append(('Cột %s' % label, 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu', [
        '- Số đầu việc loại %s của dòng: dòng nhân viên mỗi đầu việc +1; dòng phòng ban / bộ phận / TỔNG đếm theo phiếu' % label,
        '- Chỉ hiện khi loại đang bật ở ô Loại công việc',
        '- Bấm số → mở popup Danh sách đầu việc chi tiết (mục 2.5), chỉ gồm loại %s của dòng đó' % label,
        '- Số 0: chữ xám, không bấm được',
    ] + tip(TIP_TYPE[label])))

k = fr(1, 'Xem báo cáo kế hoạch & kết quả làm việc theo nhân viên',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập màn %s và xem báo cáo' % MAN,
           mota='Mở màn và hiển thị khối lượng, kết quả làm việc trong kỳ (mặc định Tháng này) của các nhân viên trong phạm vi quyền: '
                'dòng tóm tắt, khối Khối lượng trong kỳ, khối Trạng thái xử lý và bảng chi tiết báo cáo Phòng ban ▸ Bộ phận ▸ Nhân viên '
                'kèm dòng TỔNG, phân trang theo phòng ban. Mọi số đếm đầu việc khác 0 bấm được để mở danh sách chi tiết. Màn chỉ đọc.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng vào menu theo 1 trong 2 đường dẫn ở mục Layout.\n'
                 '2. Hệ thống kiểm quyền: không có quyền ở mức nào → không vào được màn (Phần 2).\n'
                 '3. Hệ thống lấy công ty đang làm việc làm Công ty (ô khóa) và nạp báo cáo với bộ lọc mặc định: Kỳ báo cáo = Tháng '
                 'này, cả 5 loại công việc, không lọc trạng thái / phòng ban / bộ phận / nhân viên, tích “Chỉ hiện nhân viên có việc”.\n'
                 '4. Máy chủ xác định phạm vi nhân viên theo mức quyền cao nhất, gom đầu việc của 5 loại có thời gian giao nhau với kỳ, '
                 'tính dòng tóm tắt, 2 khối tổng hợp, dòng TỔNG trên TOÀN BỘ dữ liệu; dựng bảng cho trang 1 (20 phòng ban / trang).\n'
                 '5. Hệ thống hiển thị dòng tóm tắt, 2 khối tổng hợp, bảng bung sẵn tới cấp “Đến Bộ phận”, dòng “Hiển thị 1–20 / N '
                 'phòng ban”. Không cần bấm Tìm kiếm.',
           phu='• Không có đầu việc nào → các số = 0, bảng hiện ' + M_EMPTY + ', phân trang không có trang.\n'
               '• Nhóm trạng thái có 0 đầu việc → không hiện ô của nhóm đó ở khối Trạng thái xử lý.\n'
               '• Bỏ tích “Chỉ hiện nhân viên có việc” → tải lại, bảng hiện cả nhân viên không có đầu việc (dòng toàn số 0); số ở khối '
               'tổng hợp và dòng TỔNG không đổi.\n'
               '• Nhân viên chưa gán phòng ban → nhóm “Chưa phân phòng ban” (chữ nghiêng). Phòng CÓ chia bộ phận mà nhân viên chưa gán '
               'bộ phận → nhóm “Không thuộc bộ phận”; phòng KHÔNG chia bộ phận → dòng nhân viên nằm thẳng dưới phòng.\n'
               '• Bấm Thu gọn → ẩn 2 khối tổng hợp, còn dòng tóm tắt; bấm Mở rộng để hiện lại.\n'
               '• Đang tải lại (đổi lọc, đổi trang) → dữ liệu cũ mờ đi, không bấm được; lỗi tải thì giữ dữ liệu cũ và báo lỗi ' +
               M_LOADERR + ' hoặc câu máy chủ trả.\n'
               '• Đổi trang / Số dòng/trang → nạp lại đúng trang; dòng tóm tắt, khối tổng hợp, dòng TỔNG không đổi; trang vượt quá → '
               'về trang cuối.\n'
               '• Không có quyền / bị gỡ quyền → ' + M_NOPERM_PAGE + '\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet='Bộ cột động: STT, Nội dung theo dõi, các loại đang bật, Tổng, Đã HT, Tỷ lệ HT — không có Tùy chỉnh cột, không sắp '
                   'xếp theo cột. Phân trang theo PHÒNG BAN (mặc định 20; 10 / 20 / 50 / 100), 1 phòng không bị cắt giữa 2 trang. Số '
                   'dùng dấu phẩy ngăn cách hàng nghìn, tỷ lệ 1 chữ số thập phân. Tiêu đề cột dính khi cuộn dọc.'),
       layout=dict(menus=[
           (ICONS_PRESALE, MENU, 'Hiển thị: toàn bộ đầu việc trong phạm vi quyền của người đang đăng nhập — lối vào chính.'),
           (ICONS_CV, MENU_CV, 'Hiển thị: giống lối vào trên (cùng màn, cùng phạm vi quyền).'),
       ], shot=shot('01_bao_cao'),
           shot_caption='Màn %s — kỳ Quý này (01/10/2026 – 31/12/2026), DNS Admin, công ty TPE' % MAN,
           extra=[(shot('00_menu'), 'Mục %s trong nhóm Báo cáo thị trường của phân hệ CSKH trước bán' % MAN),
                  (shot('00_menu_cv'), 'Mục %s trong nhóm Báo cáo của phân hệ Công việc' % MAN),
                  (shot('01c_tip'), 'Rê chuột vào ⓘ khối Trạng thái xử lý'),
                  (shot('01d_phan_trang'), 'Cuối bảng: dòng “Hiển thị 1–20 / 22 phòng ban” và phân trang theo phòng ban'),
                  (shot('01e_thu_gon'), 'Bấm Thu gọn: chỉ còn dòng tóm tắt')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '“%s”' % MAN,
            ['- Ở thanh trên cùng, cũng là tiêu đề tab trình duyệt'] + tip('GIẢI THÍCH • ' + TIP_TITLE)[0:0] +
            ['- Icon ⓘ: “%s”' % TIP_TITLE]),
           ('Dòng tóm tắt', 'Label', 'Read-only', 'dd/mm/yyyy', 'Theo dữ liệu', [
               '- “Tổng hợp <kỳ> (<từ ngày> – <đến ngày>)”: <kỳ> là tên kỳ viết thường (tháng này, quý này…)',
               '- Nối tiếp “· a đầu việc · b nhân viên có việc · Meeting x · Nhiệm vụ y · Vấn đề z · P. công tác u · P. giao việc v”',
               '- a = ô Tổng đầu việc; b = ô Nhân viên có việc; x…v = số đầu việc từng loại ĐANG BẬT (loại tắt không ghi)',
               '- Số không bấm được']),
           ('Ô tích Chỉ hiện nhân viên có việc', 'Checkbox', 'Enable', 'Có hoặc Không', 'Có', [
               '- Bên phải dòng tóm tắt', '- Mặc định: tích',
               '- Tích: ẩn dòng nhân viên có Tổng = 0 và phòng / bộ phận không còn dòng con',
               '- Bỏ tích: tải lại, hiện cả nhân viên không có đầu việc', '- Không đổi số ở khối tổng hợp, dòng TỔNG']),
           ('Nút Thu gọn', 'Button', 'Enable', '–', 'Hiển thị', [
               '- Bấm → ẩn 2 khối tổng hợp, chữ đổi thành “Mở rộng”', '- Không gọi lại dữ liệu']),
           ('Khối Khối lượng trong kỳ', 'Label', 'Hiển thị', '≥ 0', 'Theo dữ liệu', [
               '- Tiêu đề “KHỐI LƯỢNG TRONG KỲ”, bên phải chữ “Đếm theo phiếu”'] + tip(TIP_KHOI_LUONG) + [
               '- <S>, <T>, <N> là số thật: S = số lượt tham gia, T = Tổng đầu việc, N = số nhân viên trong phạm vi đang lọc']),
           ('Ô Tổng đầu việc', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số đầu việc (đếm theo phiếu) + chữ phụ “k/5 loại”: k = số loại đang bật ở ô Loại công việc',
               '- Luôn hiện', '- Bấm số → mở popup Danh sách đầu việc chi tiết (mục 2.5), toàn bộ đầu việc',
               '- Số 0: hiện thường, không bấm được']),
           ('Ô Nhân viên có việc', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Dạng “b / N NV”: b = số nhân viên có ít nhất 1 đầu việc; N = số nhân viên trong phạm vi đang lọc',
               '- Không bấm được (đếm người, không có danh sách đầu việc tương ứng)']),
           ('Khối Trạng thái xử lý', 'Label', 'Hiển thị', '≥ 0', 'Theo dữ liệu', [
               '- Tiêu đề “TRẠNG THÁI XỬ LÝ”, bên phải chữ “4 nhóm chia hết tổng”'] + tip(TIP_TRANG_THAI)),
           ('Ô Đã hoàn thành', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số đầu việc nhóm Đã hoàn thành + tỷ lệ % = số ÷ Tổng đầu việc (1 chữ số thập phân)', '- Ẩn khi = 0',
               '- Bấm số → popup Danh sách đầu việc chi tiết (mục 2.5), chỉ đầu việc đã hoàn thành']),
           ('Ô Đang thực hiện', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số + tỷ lệ %', '- Ẩn khi = 0', '- Bấm số → popup chỉ đầu việc đang thực hiện']),
           ('Ô Quá hạn', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số + tỷ lệ %, nền cam, số màu cam', '- Ẩn khi = 0', '- Bấm số → popup chỉ đầu việc quá hạn']),
           ('Ô Dừng, Huỷ, Từ chối', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Nhãn “Dừng / Huỷ / Từ chối”: số + tỷ lệ %', '- Ẩn khi = 0',
               '- Bấm số → popup chỉ đầu việc dừng / huỷ / từ chối']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', [
               '- Cột: STT', '- Nội dung theo dõi', '- Meeting, Nhiệm vụ, Vấn đề, P. công tác, P. giao việc (loại đang bật)',
               '- Tổng', '- Đã HT', '- Tỷ lệ HT', '- Mỗi cột mô tả ở 1 dòng bên dưới',
               '- Tiêu đề cột dính khi cuộn dọc; thanh cuộn ngang trên và dưới khi bảng rộng hơn khung']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG: chữ “TỔNG”', '- Phòng ban: số La Mã I, II… chạy tiếp theo trang (trang 2 cỡ 20 bắt đầu từ XXI)',
               '- Bộ phận (hoặc nhân viên nằm thẳng dưới phòng): 1, 2…', '- Nhân viên dưới bộ phận: 1.1, 1.2…']),
           ('Cột Nội dung theo dõi', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG: “PHÒNG BAN / BỘ PHẬN / NHÂN VIÊN” kèm icon thông tin “CÁCH ĐẾM” (nội dung nguyên văn ở dòng “Dòng TỔNG”)',
               '- Tên phòng ban / bộ phận / nhân viên, thụt lề + vạch màu bên trái theo cấp',
               '- Dòng có cấp con có mũi tên bung / thu (mục 2.4)', '- Nhóm “Chưa phân phòng ban” chữ nghiêng',
               '- Tiêu đề cột chứa ô chọn cấp xem (mục 2.4)']),
           ('Ô chọn cấp xem', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', 'Đến Bộ phận', [
               '- Nằm trong tiêu đề cột Nội dung theo dõi', '- Mặc định: Đến Bộ phận', '- Chỉ Phòng ban', '- Đến Bộ phận',
               '- Tất cả cấp (đến Nhân viên)', '- Chỉ là cách xem, không tải lại số liệu (mục 2.4)']),
       ] + NUM_UI + [
           ('Cột Tổng', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Tổng đầu việc của dòng (các loại đang bật)',
               '- Rê chuột ô Tổng ở dòng phòng ban / bộ phận / TỔNG: “N phiếu · M lượt tham gia” — N = số đầu việc, M = số lượt tham gia',
               '- Bấm số → popup Danh sách đầu việc chi tiết (mục 2.5), mọi đầu việc của dòng', '- Số 0: chữ xám, không bấm được']
            + tip(TIP_TONG)),
           ('Cột Đã HT', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số đầu việc nhóm Đã hoàn thành của dòng',
               '- Bấm số → popup Danh sách đầu việc chi tiết (mục 2.5), chỉ đầu việc đã hoàn thành của dòng',
               '- Số 0: chữ xám, không bấm được'] + tip(TIP_DA_HT)),
           ('Cột Tỷ lệ HT', 'Table/Grid', 'Read-only', '0.0% – 100.0%', 'Theo dữ liệu', [
               '- = Đã HT ÷ Tổng của chính dòng, 1 chữ số thập phân (vd 54.8%)', '- Tổng = 0 → 0.0%', '- Không bấm được']
            + tip(TIP_TY_LE)),
           ('Dòng TỔNG', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Dòng đầu bảng, nền cam', '- Số tính trên toàn bộ dữ liệu đã lọc, không theo trang; bằng các ô của khối tổng hợp',
               '- Bấm số ở từng cột → popup toàn bộ báo cáo theo cột đó (mục 2.5)'] + tip(TIP_CACH_DEM)),
           ('Dòng Hiển thị a–b / N phòng ban', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- a–b: thứ tự phòng ban của trang đang xem', '- N: tổng số phòng ban của báo cáo']),
           ('Ô Số dòng/trang', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', '20', [
               '- Mặc định: 20', '- Lựa chọn: 10, 20, 50, 100 (phòng ban)', '- Đổi → về trang 1, nạp lại']),
           ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1', [
               '- Nút «, ‹, số trang, ›, »', '- Phân trang theo phòng ban, 1 phòng không bị cắt giữa 2 trang',
               '- Giữ bộ lọc, cấp xem khi đổi trang']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', [
               '- Không có dữ liệu: ' + M_EMPTY, '- Chưa bật loại nào: dòng nhắc ' + M_NOTYPE + ' phía trên khối tổng hợp']),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', [
               '- Lỗi tải: ' + M_LOADERR + ' hoặc câu máy chủ trả', '- Không có quyền: ' + M_NOPERM_PAGE,
               '- Hết phiên đăng nhập: chuyển về màn đăng nhập']),
       ],
       ev=[('Mở màn hình', 'System',
            'Before:\n– Kiểm tra quyền “%s”; không có → không hiện menu, mở thẳng đường dẫn thì chuyển trang báo không được cấp quyền '
            '(hoặc khung %s) và dừng xử lý.\n'
            'During:\n– Lấy công ty đang làm việc, nạp ô Công ty (khóa); nạp báo cáo kỳ Tháng này, cả 5 loại, trang 1, 20 phòng ban.\n'
            '– Máy chủ kiểm có công ty, đúng công ty đang làm việc; sai → %s.\n'
            'After:\n– Hiển thị dòng tóm tắt, 2 khối tổng hợp, dòng TỔNG, trang 1 bung tới cấp Đến Bộ phận.' % (QUYEN, M_NOPERM_PAGE,
                                                                                                         M_NOPERM_CTY)),
           ('Bấm một con số đếm khác 0', 'Click',
            'Before:\n– Áp cho khối tổng hợp (trừ ô Nhân viên có việc), dòng TỔNG, dòng phòng ban / bộ phận / nhân viên; cột Tỷ lệ HT '
            'không bấm.\n– Báo cáo đã tải xong.\nDuring:\n– Ghi nhận dòng đã bấm + chỉ tiêu đã bấm (loại hoặc nhóm trạng thái hoặc Tổng).\n'
            'After:\n– Mở popup Danh sách đầu việc chi tiết đúng phạm vi dòng và chỉ tiêu (mục 2.5; vị trí bấm: mục 2.1.6).'),
           ('Tích hoặc bỏ tích Chỉ hiện nhân viên có việc', 'Change',
            'Before:\n– Báo cáo đang hiển thị.\nDuring:\n– Gửi lại bộ lọc kèm lựa chọn mới.\n'
            'After:\n– Về trang 1, tải lại; số ở khối tổng hợp và dòng TỔNG không đổi.'),
           ('Bấm số trang hoặc nút tiến lùi', 'Click',
            'Before:\n– Giữ nguyên bộ lọc, cấp xem.\nDuring:\n– Lấy lại trang mới; trang vượt quá → về trang cuối.\n'
            'After:\n– Hiển thị phòng ban của trang mới, STT La Mã chạy tiếp; tóm tắt, khối tổng hợp, dòng TỔNG giữ nguyên.'),
           ('Đổi Số dòng/trang', 'Change',
            'Before:\n– Chọn 10, 20, 50 hoặc 100.\nDuring:\n– Ghi nhận số phòng ban mỗi trang.\nAfter:\n– Về trang 1 và nạp lại.'),
           ('Bấm Thu gọn hoặc Mở rộng', 'Click',
            'Before:\n– Báo cáo đã hiển thị.\nDuring:\n– Ẩn / hiện 2 khối tổng hợp, không gọi lại dữ liệu.\n'
            'After:\n– Chữ nút đổi “Thu gọn” ↔ “Mở rộng”.'),
           ('Rê chuột ô Tổng của dòng cha hoặc ⓘ', 'Hover',
            'Before:\n– Ô Tổng ở dòng phòng ban / bộ phận / TỔNG, hoặc icon ⓘ ở tiêu đề trang, tiêu đề bộ lọc, khối tổng hợp, tiêu đề cột, '
            'dòng TỔNG.\nDuring:\n– Lấy nội dung giải thích.\n'
            'After:\n– Hiện “N phiếu · M lượt tham gia” hoặc khung giải thích (nguyên văn ở mục 2.1.5).'),
           ('Lỗi tải hoặc phiên hết hạn', 'System',
            'Before:\n– Áp cho mọi lần nạp báo cáo.\nDuring:\n– Máy chủ trả lỗi.\n' + ERR + '\n'
            'After:\n– Giữ báo cáo cũ, báo ' + M_LOADERR + ' hoặc câu máy chủ trả; hết phiên → về màn đăng nhập.')])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện; <S>, <T>, <N> là '
    'số thật). “Tập dữ liệu” là toàn bộ cặp (đầu việc × người thực hiện) của 5 loại có thời gian giao nhau với kỳ, người thực hiện thuộc '
    'phạm vi quyền (và ô Phòng ban / Bộ phận / Nhân viên), sau khi áp ô Loại công việc và ô Trạng thái.')
d.data_table([
    ('Tiêu đề trang', 'Không phải số liệu.', TIP_TITLE),
    ('Tiêu đề bộ lọc', 'Không phải số liệu.', TIP_MUC_DICH),
    ('Kỳ và ngày đầu / cuối kỳ (dòng tóm tắt)', 'Ngày hôm nay → hôm nay; Tuần này / Tuần tiếp theo → thứ Hai – Chủ nhật; Tháng này / '
     'Tháng tiếp theo → ngày 1 – ngày cuối tháng; Quý này; Năm nay; Tuỳ chọn → khoảng ngày người dùng chọn (ngày đầu sau ngày cuối thì '
     'tự đảo). Đầu ngày 00:00, cuối ngày 23:59.', '—'),
    ('Mốc thời gian từng loại (xét giao nhau với kỳ)', 'Meeting: thời gian họp. Nhiệm vụ: Ngày bắt đầu – Hạn hoàn thành. Vấn đề: Ngày '
     'phát hiện – Hạn xử lý. Phiếu công tác: Ngày đi – Ngày về. Phiếu giao việc: Ngày giao – Hạn hoàn thành. Thiếu mốc thì lấy ngày tạo '
     'phiếu. Đầu việc vào báo cáo khi khoảng này chạm kỳ.', '(ⓘ ở tiêu đề từng cột loại — xem các dòng Cột … bên dưới)'),
    ('Người thực hiện được tính', 'Meeting: chủ trì + thành phần phía công ty (không tính khách). Nhiệm vụ / Vấn đề: người được giao. '
     'Phiếu công tác: mọi nhân viên trong đoàn. Phiếu giao việc: mọi nhân viên thực hiện. Ai có tên đều tính như nhau.',
     '(dùng chung ⓘ khối Khối lượng và dòng TỔNG)'),
    ('Nhân viên lên báo cáo', 'Nhân viên đang làm việc trong phạm vi; nhân viên đã nghỉ chỉ lên khi có đầu việc trong kỳ. Phòng ban / bộ '
     'phận theo hồ sơ HIỆN TẠI của nhân viên, không theo phòng ghi trên phiếu.', '—'),
    ('Ô Tổng đầu việc', 'Đếm số ĐẦU VIỆC khác nhau trong tập dữ liệu (1 phiếu nhiều người = 1). Chữ phụ k/5 loại = số loại đang bật. '
     'Vd dev Quý này: 1,220 (1,636 lượt tham gia).', TIP_KHOI_LUONG),
    ('Ô Nhân viên có việc — b / N', 'b = số nhân viên KHÁC NHAU có ít nhất 1 lượt tham gia. N = số nhân viên trong phạm vi + ô Phòng ban / '
     'Bộ phận / Nhân viên (kể cả người không có việc; người đã nghỉ chỉ tính khi có việc).', '(dùng chung ⓘ của khối)'),
    ('Ô Đã hoàn thành', 'Đầu việc ở trạng thái: Meeting Hoàn thành; Nhiệm vụ Hoàn thành; Vấn đề Đã xử lý / Đã đóng / Hoàn thành; Phiếu '
     'công tác Đã duyệt KQ và các bước hồ sơ / đề nghị thanh toán sau đó; Phiếu giao việc Đã duyệt KQ. Tỷ lệ = ô ÷ Tổng đầu việc.',
     TIP_TRANG_THAI),
    ('Ô Đang thực hiện', 'Đầu việc chưa hoàn thành, chưa dừng / huỷ / từ chối và mốc kết thúc CHƯA qua 00:00 hôm nay (gồm Nháp, Chờ duyệt, '
     'Chờ phân công, Cần làm, Đang làm, Review; Meeting Đang tạo / Lên lịch / Chốt lịch; phiếu Đang tạo / Chờ duyệt / Đã duyệt / Đã nhập '
     'KQ…). Việc hạn hôm nay vẫn là Đang thực hiện.', '(dùng chung ⓘ của khối)'),
    ('Ô Quá hạn', 'Như Đang thực hiện nhưng mốc kết thúc đã qua 00:00 hôm nay.', '(dùng chung ⓘ của khối)'),
    ('Ô Dừng / Huỷ / Từ chối', 'Meeting Hủy; Nhiệm vụ Tạm dừng / Từ chối / Huỷ / Từ chối bắt đầu; Vấn đề Từ chối; Phiếu công tác Không '
     'duyệt; Phiếu giao việc Từ chối. Vẫn nằm trong Tổng, không tính quá hạn.', '(dùng chung ⓘ của khối)'),
    ('Ràng buộc khớp số khối Trạng thái', 'Đã hoàn thành + Đang thực hiện + Quá hạn + Dừng / Huỷ / Từ chối = Tổng đầu việc (dev Quý này: '
     '668 + 1 + 352 + 199 = 1,220). Nhóm = 0 thì ẩn ô.', '(dùng chung ⓘ của khối)'),
    ('Dòng TỔNG', 'Mọi cột tính trên toàn bộ tập dữ liệu, đếm theo phiếu — bằng ô Tổng đầu việc / Đã hoàn thành; rê ô Tổng: “T phiếu · S '
     'lượt tham gia”.', TIP_CACH_DEM),
    ('Dòng Phòng ban', 'Đầu việc có ít nhất 1 người thực hiện thuộc phòng, đếm theo phiếu. Phiếu có người ở 2 phòng được tính ở cả 2 phòng '
     '→ cộng các phòng có thể lớn hơn dòng TỔNG.', '(dùng chung ⓘ dòng TỔNG)'),
    ('Dòng Bộ phận, nhóm Không thuộc bộ phận', 'Như dòng Phòng ban, thu hẹp theo bộ phận; nhóm “Không thuộc bộ phận” gom nhân viên chưa gán '
     'bộ phận của phòng có chia bộ phận.', '(dùng chung ⓘ dòng TỔNG)'),
    ('Dòng Nhân viên', 'Số đầu việc người đó có tên trong danh sách thực hiện (mỗi đầu việc +1).', '(dùng chung ⓘ dòng TỔNG)'),
    ('Cột Meeting', 'Đếm đầu việc loại Meeting của dòng.', TIP_TYPE['Meeting']),
    ('Cột Nhiệm vụ', 'Đếm Nhiệm vụ của dòng (thiếu hạn → lấy ngày tạo làm mốc).', TIP_TYPE['Nhiệm vụ']),
    ('Cột Vấn đề', 'Đếm Vấn đề của dòng; mốc kết thúc = hạn xử lý (không có thì hạn chót), mốc bắt đầu lùi về ngày phát hiện nếu sớm hơn.',
     TIP_TYPE['Vấn đề']),
    ('Cột P. công tác', 'Đếm Phiếu công tác của dòng.', TIP_TYPE['P. công tác']),
    ('Cột P. giao việc', 'Đếm Phiếu giao việc của dòng.', TIP_TYPE['P. giao việc']),
    ('Cột Tổng', 'Tổng đầu việc của dòng (các loại đang bật). Dòng cha đếm theo phiếu; rê chuột: N phiếu · M lượt tham gia.', TIP_TONG),
    ('Cột Đã HT', 'Đầu việc nhóm Đã hoàn thành của dòng.', TIP_DA_HT),
    ('Cột Tỷ lệ HT', 'Đã HT ÷ Tổng của chính dòng, 1 chữ số thập phân; Tổng = 0 → 0.0%.', TIP_TY_LE),
    ('Thứ tự dòng', 'Phòng ban theo thứ tự danh mục tổ chức, trong phòng theo bộ phận rồi theo tên nhân viên.', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.p('Mọi vị trí bấm được trên báo cáo và cửa sổ mở ra. Đặc tả chi tiết từng loại popup ở mục được trỏ tới.')
d.popup_table([
    ('Số ở ô Tổng đầu việc (khối Khối lượng)', 'Danh sách đầu việc chi tiết (mục 2.5)',
     'Tất cả đầu việc trong kỳ là những việc gì, của ai, đang ở trạng thái nào', 'Mọi đầu việc, gộp theo phiếu; số dòng = số trên ô'),
    ('Số ở ô Đã hoàn thành, Đang thực hiện, Quá hạn, Dừng / Huỷ / Từ chối', 'Danh sách đầu việc chi tiết (mục 2.5)',
     'Việc nào đã xong, việc nào đang trễ để nhắc người thực hiện', 'Đầu việc đúng nhóm trạng thái; số dòng = số trên ô'),
    ('Số ở dòng TỔNG (cột loại, Tổng, Đã HT)', 'Danh sách đầu việc chi tiết (mục 2.5)',
     'Toàn bộ đầu việc của một loại / đã hoàn thành, dạng phẳng để lọc, in, xuất', 'Đầu việc theo cột đã bấm; số dòng = số đã bấm'),
    ('Số ở dòng Phòng ban hoặc Bộ phận', 'Danh sách đầu việc chi tiết (mục 2.5)', 'Phòng / bộ phận đó đang gánh những việc gì',
     'Thu hẹp theo phòng / bộ phận, gộp theo phiếu; số dòng = số đã bấm'),
    ('Số ở dòng Nhân viên', 'Danh sách đầu việc chi tiết (mục 2.5)', 'Nhân viên đó có những việc nào, việc nào đã xong / trễ',
     'Đầu việc người đó có tên, mỗi đầu việc 1 dòng; số dòng = số đã bấm'),
    ('Số 0 ở bất kỳ ô nào; ô Nhân viên có việc; cột Tỷ lệ HT', 'Không mở gì — số 0 chữ xám, không bấm được',
     'Tránh mở popup rỗng / chỉ tiêu không có danh sách đầu việc tương ứng', '–'),
    ('Mã/Số phiếu hoặc Tên công việc trong popup', 'Chi tiết đầu việc (mục 2.6) — Meeting: panel bên phải; Nhiệm vụ / Vấn đề: popup chi '
     'tiết chỉ xem; Phiếu công tác / Phiếu giao việc: KHÔNG phải popup, mở màn chi tiết ở tab mới',
     'Đầu việc đó cụ thể là gì, ai tham gia, thời gian, trạng thái', 'Thông tin của đúng đầu việc đã bấm'),
])

# ------------------------------------------------------------ 2.2
fr(2, 'Tìm kiếm và lọc báo cáo',
   rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
   intro=dict(ten='Tìm kiếm và lọc báo cáo',
              mota='Thu hẹp số liệu của toàn màn (tóm tắt, khối tổng hợp, bảng, popup, bản in, Excel) theo Kỳ báo cáo, Trạng thái, Phòng '
                   'ban, Bộ phận, Nhân viên và Loại công việc. Mọi ô là ô chọn, đổi là tải lại ngay; màn không có ô tìm nhanh bằng chữ.',
              tacnhan=TN, dieukien=DK + '\n4. Đang ở màn báo cáo, khối Tìm kiếm nâng cao đang mở (mặc định).',
              chinh='1. Người dùng chọn Kỳ báo cáo (Tuỳ chọn → chọn Từ ngày – Đến ngày ở ô Thời gian hiện ngay sau).\n'
                    '2. Người dùng chọn Trạng thái, Phòng ban (ô Bộ phận lọc theo phòng), Bộ phận, Nhân viên.\n'
                    '3. Người dùng tích / bỏ tích loại ở ô Loại công việc.\n'
                    '4. Mỗi lần đổi ô, hệ thống về trang 1 và tải lại báo cáo (ô Loại công việc gom các lần tích trong 0,2 giây).\n'
                    '5. Hệ thống hiển thị báo cáo theo bộ lọc mới; bộ cột theo loại đang bật.',
              phu='• Kỳ = Tuỳ chọn mà chưa chọn đủ 2 ngày → CHƯA tải lại.\n'
                  '• Đổi Kỳ sang giá trị khác Tuỳ chọn → ẩn ô Thời gian và xóa khoảng ngày đã chọn.\n'
                  '• Ô Công ty luôn khóa ở công ty đang làm việc; Xóa lọc vẫn giữ công ty đó.\n'
                  '• Bỏ hết Loại công việc → khung ô và nhãn chuyển đỏ, hiện dòng ' + M_NOTYPE + ', các số = 0, bảng ' + M_EMPTY + '\n'
                  '• Đổi Phòng ban → danh sách Bộ phận theo phòng mới; ô Phòng ban / Bộ phận / Nhân viên chỉ liệt kê đơn vị và nhân '
                  'viên ĐANG HOẠT ĐỘNG (người đã nghỉ vẫn hiện trong bảng nếu có việc nhưng không chọn được ở ô lọc).\n'
                  '• Bấm Xóa lọc → mọi ô về mặc định (Tháng này, cả 5 loại, tích Chỉ hiện nhân viên có việc), cấp xem về Đến Bộ phận, '
                  'trang 1, tải lại.\n'
                  '• Không có kết quả → ' + M_EMPTY,
              dacbiet='Kết hợp nhiều ô = thỏa đồng thời; Phòng ban và Bộ phận cùng thu hẹp (không bỏ ô nào). Ô Trạng thái lọc theo 4 '
                      'nhóm, không theo trạng thái gốc.'),
   layout=dict(menu=MENU + ' => Ẩn tìm kiếm nâng cao', shot=shot('02_bo_loc'),
               shot_caption='Khối Bộ lọc báo cáo (mở sẵn khi vào màn)',
               extra=[(shot('02b_ky_bao_cao'), 'Ô Kỳ báo cáo: 8 lựa chọn, mặc định Tháng này'),
                      (shot('02c_loai_cong_viec'), 'Ô Loại công việc: Thao tác nhanh Chọn tất cả / Xóa tất cả, ô tìm, ô tích từng loại'),
                      (shot('02d_tuy_chon'), 'Kỳ Tuỳ chọn: ô Thời gian hiện ngay sau ô Kỳ báo cáo'),
                      (shot('02e_bo_het_loai'), 'Bỏ hết loại công việc: ô đỏ, dòng nhắc, báo cáo trống')]),
   ui=[('Tiêu đề khối lọc', 'Label', 'Hiển thị', '–', '–', '“Bộ lọc báo cáo kế hoạch & kết quả làm việc theo nhân viên”',
        ['- Kèm biểu tượng phễu'] + tip(TIP_MUC_DICH)),
       ('Kỳ báo cáo', 'Dropdown', 'Enable', 'Danh sách 8 giá trị', 'Có', 'Tháng này', [
           '- Mặc định: Tháng này', '- Lựa chọn: Ngày hôm nay', '- Tuần này', '- Tuần tiếp theo', '- Tháng này', '- Tháng tiếp theo',
           '- Quý này', '- Năm nay', '- Tuỳ chọn', '- Đứng đầu bộ lọc, không có nút × bỏ chọn', '- Đổi → tải lại']),
       ('Thời gian', 'Datepicker', 'Enable / Ẩn', 'dd/mm/yyyy', 'Có khi Kỳ = Tuỳ chọn', 'Ẩn', [
           '- Chỉ hiện khi Kỳ = Tuỳ chọn, ngay sau ô Kỳ báo cáo', '- 1 ô chọn khoảng Từ ngày – Đến ngày',
           '- Chưa đủ 2 ngày thì chưa tải lại', '- Ngày đầu sau ngày cuối → máy chủ tự đảo']),
       ('Công ty', 'Dropdown', 'Disable', 'Danh sách 1 giá trị', 'Có', 'Công ty đang làm việc', [
           '- Luôn khóa ở công ty đang làm việc (quyền không có mức Tổng công ty)', '- Không có nút × bỏ chọn']),
       ('Trạng thái', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', 'Không', 'Trống', [
           '- Mặc định: trống (tất cả)', '- Đã hoàn thành', '- Đang thực hiện', '- Quá hạn', '- Dừng / Huỷ / Từ chối',
           '- Có nút × bỏ chọn']),
       ('Phòng ban', 'Dropdown', 'Enable', 'Danh sách theo quyền', 'Không', 'Trống', [
           '- Phòng ban đang hoạt động của công ty', '- Placeholder “Chọn Phòng ban”', '- Đổi → ô Bộ phận lọc theo phòng']),
       ('Bộ phận', 'Dropdown', 'Enable', 'Danh sách theo phòng', 'Không', 'Trống', [
           '- Bộ phận đang hoạt động thuộc phòng đang chọn (chưa chọn phòng: mọi bộ phận)', '- Placeholder “Chọn Bộ phận”']),
       ('Nhân viên', 'Dropdown', 'Enable', 'Danh sách theo quyền', 'Không', 'Trống', [
           '- Nhân viên đang làm việc, dạng “Tên - Mã phòng - Mã nhân viên”', '- Placeholder “Chọn Nhân viên”']),
       ('Loại công việc', 'Checkbox', 'Enable', 'Chọn nhiều, 5 giá trị', 'Không', 'Cả 5 loại', [
           '- Mặc định: cả 5 loại, hiện dạng chip có dấu × trên 1 dòng', '- Meeting', '- Nhiệm vụ', '- Vấn đề', '- Phiếu công tác',
           '- Phiếu giao việc', '- Bấm mũi tên → bảng chọn: “THAO TÁC NHANH” Chọn tất cả / Xóa tất cả, ô tìm “Tìm loại công việc...”, '
           'ô tích từng loại', '- Bỏ hết → khung ô và nhãn đỏ, báo cáo trống', '- Loại tắt → cột loại đó ẩn khỏi bảng']),
       ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Về trang 1, tải lại theo bộ lọc hiện tại']),
       ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', [
           '- Mọi ô về mặc định, giữ công ty bị khóa', '- Cấp xem về Đến Bộ phận, tải lại']),
       ('Nút Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Hiển thị', [
           '- Thu gọn / mở khối ô lọc', '- Khi thu gọn nhãn là “Tìm kiếm nâng cao”', '- Mặc định mở']),
       ('Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mở cửa sổ Cài đặt bộ lọc (mục 2.3)']),
       ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mục 2.7']),
       ('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mục 2.8']),
       ('Dòng nhắc chưa bật loại', 'Label', 'Hiển thị', '–', '–', 'Ẩn', [
           '- ' + M_NOTYPE, '- Nền xám nhạt, không phải lỗi; hiện khi ô Loại công việc trống']),
       ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_EMPTY])],
   ev=[('Đổi Kỳ, Trạng thái, Phòng ban, Bộ phận hoặc Nhân viên', 'Change',
        'Before:\n– Ô Công ty khóa thì bỏ qua thay đổi; giá trị không đổi thì không tải.\n'
        'During:\n– Kỳ đổi khác Tuỳ chọn → xóa khoảng ngày; Kỳ = Tuỳ chọn mà chưa đủ 2 ngày → dừng, chưa tải.\n'
        '– Máy chủ kiểm công ty đang làm việc, áp phạm vi quyền rồi mới áp ô Phòng ban / Bộ phận / Nhân viên.\n' + ERR +
        '\nAfter:\n– Về trang 1, hiển thị báo cáo mới; lỗi thì giữ báo cáo cũ.'),
       ('Chọn Kỳ = Tuỳ chọn', 'Change',
        'Before:\n– Ô Thời gian chưa có.\nDuring:\n– Hiện ô Thời gian ngay sau Kỳ báo cáo; chưa đủ 2 ngày thì chưa tính.\n'
        'After:\n– Chọn đủ Từ ngày – Đến ngày → tự tải lại; dòng tóm tắt ghi “Tổng hợp tuỳ chọn (…)”.'),
       ('Tích hoặc bỏ tích ở ô Loại công việc', 'Change',
        'Before:\n– Bảng chọn đang mở.\nDuring:\n– Gộp các lần tích liên tiếp (0,2 giây) thành 1 lần tải; bỏ hết → gửi “chưa bật loại '
        'nào”.\nAfter:\n– Tải lại; bảng chỉ còn cột của loại đang bật; bỏ hết → ô đỏ + dòng nhắc, báo cáo trống.'),
       ('Bấm Chọn tất cả hoặc Xóa tất cả', 'Click',
        'Before:\n– Trong bảng chọn của ô Loại công việc.\nDuring:\n– Tích cả 5 loại hoặc bỏ hết.\nAfter:\n– Tải lại như trên.'),
       ('Bấm Tìm kiếm', 'Click',
        'Before:\n– Kỳ Tuỳ chọn thiếu ngày → không tải.\nDuring:\n– Gửi bộ lọc hiện tại.\nAfter:\n– Về trang 1, tải lại.'),
       ('Bấm Xóa lọc', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đặt lại mọi ô (giữ công ty), cấp xem Đến Bộ phận, trang 1.\n'
        'After:\n– Tải lại báo cáo mặc định.'),
       ('Bấm Ẩn tìm kiếm nâng cao', 'Click',
        'Before:\n– Khối đang mở hoặc thu gọn.\nDuring:\n– Đổi trạng thái khối.\nAfter:\n– Giá trị đã chọn vẫn áp dụng.')])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   usecase=('FR-03', 'Cài đặt bộ lọc', 'view', A),
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(ten='Cài đặt bộ lọc',
              mota='Cho mỗi người dùng chọn các tiêu chí lọc hiển thị trên khối bộ lọc và thứ tự của chúng. Cấu hình lưu theo người '
                   'dùng, riêng cho màn này; không đổi số liệu.',
              tacnhan=TN, dieukien=DK + '\n4. Đang ở màn báo cáo.',
              chinh='1. Người dùng bấm nút Cài đặt bộ lọc.\n'
                    '2. Hệ thống mở cửa sổ với 5 tiêu chí (Kỳ báo cáo, Công ty, Trạng thái, Phòng ban – Bộ phận – Nhân viên, Loại công '
                    'việc), tích và thứ tự theo cấu hình đang lưu.\n'
                    '3. Người dùng tích / bỏ tích, kéo tay kéo để đổi thứ tự.\n'
                    '4. Người dùng bấm Lưu → hệ thống lưu cấu hình, đóng cửa sổ và vẽ lại khối lọc.',
              phu='• Bấm Khôi phục mặc định → về thứ tự gốc, tích đủ 5 tiêu chí; phải bấm Lưu mới ghi.\n'
                  '• Bấm Đóng, (x) hoặc click ra ngoài cửa sổ → đóng, bỏ thay đổi chưa lưu, không hỏi xác nhận.\n'
                  '• Ẩn một ô đang có giá trị → giá trị của ô đó bị xóa khỏi bộ lọc.\n'
                  '• Ô Thời gian không có trong danh sách: là ô con của Kỳ báo cáo, chỉ hiện khi Kỳ = Tuỳ chọn.\n'
                  '• Lưu lỗi → báo lỗi, giữ cửa sổ.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', modal='Cài đặt bộ lọc', shot=shot('03_cai_dat_bo_loc'),
               shot_caption='Cửa sổ Cài đặt bộ lọc với 5 tiêu chí'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Cài đặt bộ lọc”', ['- Kèm nút (x) đóng']),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        ['- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”']),
       ('Ô tích Kỳ báo cáo', 'Checkbox', 'Enable', 'Có hoặc Không', 'Không', 'Theo cấu hình đã lưu', ['- Mặc định: tích']),
       ('Ô tích Công ty', 'Checkbox', 'Enable', 'Có hoặc Không', 'Không', 'Theo cấu hình đã lưu', ['- Mặc định: tích']),
       ('Ô tích Trạng thái', 'Checkbox', 'Enable', 'Có hoặc Không', 'Không', 'Theo cấu hình đã lưu', ['- Mặc định: tích']),
       ('Ô tích Phòng ban – Bộ phận – Nhân viên', 'Checkbox', 'Enable', 'Có hoặc Không', 'Không', 'Theo cấu hình đã lưu',
        ['- Mặc định: tích', '- 1 tiêu chí gồm 3 ô Phòng ban, Bộ phận, Nhân viên']),
       ('Ô tích Loại công việc', 'Checkbox', 'Enable', 'Có hoặc Không', 'Không', 'Theo cấu hình đã lưu', ['- Mặc định: tích']),
       ('Tay kéo', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Kéo thả để đổi thứ tự tiêu chí']),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Lưu cấu hình theo người dùng, đóng cửa sổ']),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Trả về thứ tự gốc, tích đủ 5; chưa ghi']),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng, bỏ thay đổi chưa lưu'])],
   ev=[('Bấm Cài đặt bộ lọc', 'Click',
        'Before:\n– Đang ở màn báo cáo.\nDuring:\n– Nạp cấu hình đang lưu của người dùng.\nAfter:\n– Mở cửa sổ, tích theo cấu hình.'),
       ('Kéo thả tiêu chí', 'Drag',
        'Before:\n– Cửa sổ đang mở.\nDuring:\n– Đổi vị trí tiêu chí trong danh sách.\nAfter:\n– Thứ tự mới chờ Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình đã chọn.\nDuring:\n– Ghi cấu hình (tiêu chí hiển thị + thứ tự) cho người dùng hiện tại.\n' + ERR +
        '\nAfter:\n– Đóng cửa sổ, vẽ lại khối lọc; ô bị ẩn đang có giá trị → xóa giá trị, tải lại.'),
       ('Bấm Khôi phục mặc định', 'Click',
        'Before:\n– Cửa sổ đang mở.\nDuring:\n– Đưa danh sách về thứ tự gốc, tích đủ 5 tiêu chí.\nAfter:\n– Chưa ghi, chờ Lưu.'),
       ('Bấm Đóng, (x) hoặc click ra ngoài', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ, khối lọc giữ nguyên.')])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp xem và bung / thu gọn dòng',
   rule=('- Màn Danh sách và Cấu hình cột.', 'list'),
   intro=dict(ten='Chọn cấp xem và bung / thu gọn dòng',
              mota='Chọn bảng chi tiết báo cáo bung sẵn tới cấp nào, hoặc bung / thu từng dòng bằng mũi tên. Chỉ là cách xem trên trang '
                   'đang hiển thị, không tải lại số liệu.',
              tacnhan=TN, dieukien=DK + '\n4. Bảng chi tiết báo cáo có dữ liệu.',
              chinh='1. Người dùng mở ô chọn cấp xem trong tiêu đề cột Nội dung theo dõi.\n'
                    '2. Người dùng chọn Chỉ Phòng ban / Đến Bộ phận / Tất cả cấp (đến Nhân viên).\n'
                    '3. Hệ thống bung / thu các dòng của trang đang xem tới đúng cấp đã chọn.',
              phu='• Bung theo TÊN CẤP: ở “Đến Bộ phận”, phòng có bộ phận bung ra bộ phận (kể cả nhóm “Không thuộc bộ phận”); phòng '
                  'KHÔNG chia bộ phận bung thẳng ra nhân viên (coi như cấp Bộ phận).\n'
                  '• Bấm mũi tên ở một dòng → chỉ bung / thu dòng đó và hiện hết dòng con thật của nó.\n'
                  '• Đổi trang, đổi bộ lọc → áp lại đúng cấp đang chọn. Xóa lọc → về Đến Bộ phận.\n'
                  '• Bản in và file Excel luôn đủ 3 cấp, không theo cấp đang chọn.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Ô chọn cấp xem', shot=shot('04_tat_ca_cap'), shot_caption='Cấp xem “Tất cả cấp (đến Nhân viên)”',
               extra=[(shot('04a_cap_xem_mo'), 'Ô chọn cấp xem đang mở: 3 lựa chọn'),
                      (shot('04b_chi_phong_ban'), 'Cấp xem “Chỉ Phòng ban”')]),
   ui=[('Ô chọn cấp xem', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', 'Có', 'Đến Bộ phận', [
        '- Mặc định: Đến Bộ phận', '- Chỉ Phòng ban: chỉ dòng phòng ban', '- Đến Bộ phận: phòng ban + bộ phận',
        '- Tất cả cấp (đến Nhân viên): đủ 3 cấp', '- Rê chuột: “Chọn cấp muốn bung sẵn trong bảng”', '- Không có nút × bỏ chọn']),
       ('Mũi tên bung thu', 'Icon Button', 'Enable', '–', '–', 'Theo cấp đang chọn', [
        '- Ở dòng phòng ban, bộ phận có dòng con; xoay xuống khi đang bung',
        '- Rê chuột: “Hiện bộ phận / nhân viên”, “Ẩn bộ phận / nhân viên” (dòng phòng) hoặc “Hiện nhân viên”, “Ẩn nhân viên” (dòng '
        'bộ phận)']),
       ('Thụt lề và vạch cấp', 'Label', 'Hiển thị', '3 cấp', '–', 'Hiển thị', [
        '- Mỗi cấp lùi thêm một nấc, vạch trái nhạt dần theo cấp', '- Dòng đang bung tô nền xanh nhạt; dòng nhân viên nền trắng']),
       ('Dòng phòng ban', 'Table/Grid', 'Read-only', '–', '–', 'Hiển thị', ['- STT La Mã, chữ in đậm, nền xanh nhạt']),
       ('Dòng bộ phận', 'Table/Grid', 'Read-only', '–', '–', 'Theo cấp', ['- STT 1, 2…; gồm nhóm “Không thuộc bộ phận”']),
       ('Dòng nhân viên', 'Table/Grid', 'Read-only', '–', '–', 'Theo cấp', ['- STT 1.1… (dưới bộ phận) hoặc 1, 2… (thẳng dưới phòng)'])],
   ev=[('Đổi ô chọn cấp xem', 'Change',
        'Before:\n– Bảng có dữ liệu.\nDuring:\n– Xác định các dòng cần bung theo tên cấp.\n'
        'After:\n– Bung / thu các dòng của trang đang xem theo cấp mới, không gọi máy chủ.'),
       ('Bấm mũi tên ở một dòng', 'Click',
        'Before:\n– Dòng có dòng con.\nDuring:\n– Đảo trạng thái bung của riêng dòng đó.\nAfter:\n– Hiện / ẩn mọi dòng con thật.'),
       ('Dữ liệu mới về', 'System',
        'Before:\n– Đổi trang, đổi bộ lọc.\nDuring:\n– Áp lại cấp đang chọn cho dữ liệu mới.\nAfter:\n– Bảng bung đúng cấp.')])

# ------------------------------------------------------------ 2.5
k = fr(5, 'Xem danh sách đầu việc chi tiết',
       rule=('- Màn Danh sách, Kịch bản tìm kiếm, Bộ lọc, Sắp xếp dữ liệu bảng và Phân trang.', 'list'),
       intro=dict(ten='Xem danh sách đầu việc chi tiết',
                  mota='Popup liệt kê phẳng từng đầu việc đứng sau con số vừa bấm, cùng phạm vi quyền và bộ lọc của báo cáo đang hiển '
                       'thị; tìm, lọc, sắp xếp ngay trong popup; có khối tổng hợp riêng của danh sách đang xem; in và xuất Excel đúng '
                       'tập dòng đang xem.',
                  tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong; người dùng bấm một số đếm khác 0 (vị trí bấm: mục 2.1.6).',
                  chinh='1. Người dùng bấm một con số ở khối tổng hợp, dòng TỔNG hoặc dòng phòng ban / bộ phận / nhân viên.\n'
                        '2. Hệ thống mở popup, tải toàn bộ đầu việc của con số đó theo bộ lọc của báo cáo ĐANG HIỂN THỊ.\n'
                        '3. Popup hiển thị tiêu đề, dòng thống kê, ô lọc, danh sách 20 dòng / trang, sắp theo Bắt đầu tăng dần.\n'
                        '4. Người dùng gõ ô tìm / chọn ô lọc → danh sách lọc, về trang 1; bấm tiêu đề cột → sắp tăng / giảm.\n'
                        '5. Người dùng bấm Mã/Số phiếu hoặc Tên công việc để xem chi tiết (mục 2.6), hoặc In / Xuất Excel danh sách.',
                  phu='• Ô lọc và cột đã bị con số cố định thì ẩn — từng trường hợp ở mục 2.5.6.\n'
                      '• Danh sách chỉ gồm Phiếu công tác / Phiếu giao việc → không có cột Tên công việc; lẫn loại khác → dòng của 2 loại '
                      'này ghi “—”.\n'
                      '• Danh sách chỉ gồm Meeting → cột và ô lọc Trạng thái dùng trạng thái gốc của meeting (Đang tạo, Lên lịch, Chốt '
                      'lịch, Hoàn thành, Hủy) thay cho 4 nhóm.\n'
                      '• Chọn Phòng ban / Bộ phận / Nhân viên trong popup → tải lại từ máy chủ (đổi ô cha thì xóa ô con); chọn Loại / '
                      'Trạng thái / gõ ô tìm → lọc ngay trên danh sách đã tải.\n'
                      '• Bấm chip ở khối “Phân bổ đầu việc theo cơ cấu” → lọc nhanh theo mục đó; bấm lần nữa → bỏ lọc.\n'
                      '• Có ô lọc / ô tìm đang áp → hiện nút Xoá lọc. Ô trống luôn xếp cuối khi sắp xếp.\n'
                      '• Không còn dòng nào → ' + M_EMPTY + '\n'
                      '• Lỗi tải → báo ' + M_DRILL_ERR + ', danh sách trống.\n'
                      '• Bấm Đóng hoặc (x) → đóng popup, báo cáo giữ nguyên (bộ lọc, trang, cấp đang bung). Mỗi lần mở là trạng thái '
                      'sạch (không giữ tìm / lọc / sắp / trang lần trước).',
                  dacbiet='Popup có nút phóng to toàn màn hình. Số có dấu phẩy ngăn cách hàng nghìn; ngày giờ dd/mm/yyyy hh:mm.'),
       layout=dict(menu=MENU + ' => Con số', modal='Danh sách đầu việc chi tiết', shot=shot('06_popup_tong'),
                   shot_caption='Popup mở từ ô Tổng ở dòng TỔNG (1,220 / 1,220 đầu việc)',
                   extra=[(shot('06b_popup_tong_hop'), 'Bấm Xem tổng hợp: Tỷ lệ hoàn thành, Tỷ lệ quá hạn, Phân bổ đầu việc theo cơ cấu'),
                          (shot('07_popup_phieu_cong_tac'), 'Popup mở từ cột P. công tác: ẩn cột Loại và Tên công việc'),
                          (shot('07b_popup_meeting'), 'Popup mở từ cột Meeting: cột Trạng thái là trạng thái gốc của meeting'),
                          (shot('07c_popup_phong_ban'), 'Popup mở từ dòng phòng ban không chia bộ phận: ẩn Phòng ban và Bộ phận'),
                          (shot('07d_popup_nhan_vien'), 'Popup mở từ dòng nhân viên: ẩn Phòng ban, Bộ phận, Nhân viên')]),
       ui=[('Đầu popup', 'Label', 'Hiển thị', '–', '–', 'Theo con số đã bấm', [
               '- Dòng 1: “Đang xem <chỉ tiêu> — toàn bộ báo cáo” hoặc “Đang xem <chỉ tiêu> theo <Phòng ban | Bộ phận | Nhân viên>: '
               '<tên>” (mục 2.5.6)',
               '- Dòng 2: “<đường dẫn cấp cha> · a đầu việc · b lượt tham gia · hoàn thành c · quá hạn d · Kỳ <từ> – <đến>”',
               '- a = số dòng sau lọc trong popup; b = tổng số người trên các dòng (chỉ ghi khi khác a); c, d = số dòng nhóm Đã hoàn '
               'thành, Quá hạn']),
           ('Nút phóng to', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Phóng popup toàn màn hình / thu lại']),
           ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng popup']),
           ('Ô tìm', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống', [
               '- Placeholder “Tìm mã, tên công việc…”',
               '- Không phân biệt hoa thường, trong: tên công việc, mã/số phiếu, tên nhân viên, phòng ban, bộ phận']),
           ('Ô lọc Loại công việc', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', '“Loại công việc: tất cả”', [
               '- Các loại có trong danh sách', '- Ẩn khi đã bấm số của 1 loại', '- Lọc ngay trên dữ liệu đã tải']),
           ('Ô lọc Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', '“Phòng ban: tất cả”', [
               '- Phòng của mọi người thực hiện trong danh sách', '- Ẩn khi đã bấm số của dòng phòng / bộ phận / nhân viên',
               '- Đổi → tải lại, xóa Bộ phận, Nhân viên']),
           ('Ô lọc Bộ phận', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', '“Bộ phận: tất cả”', [
               '- Bộ phận thuộc phòng đang chọn', '- Ẩn khi đã cố định bộ phận, hoặc phòng cố định không chia bộ phận',
               '- Đổi → tải lại, xóa Nhân viên']),
           ('Ô lọc Nhân viên', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', '“Nhân viên: tất cả”', [
               '- Nhân viên thuộc phòng / bộ phận đang chọn', '- Ẩn khi đã bấm số của dòng nhân viên', '- Đổi → tải lại']),
           ('Ô lọc Trạng thái', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', '“Trạng thái: tất cả”', [
               '- 4 nhóm trạng thái có trong danh sách; danh sách toàn Meeting → trạng thái gốc của meeting',
               '- Ẩn khi đã bấm số của 1 nhóm trạng thái']),
           ('Nút Xoá lọc', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn', ['- Chỉ hiện khi có ô lọc / ô tìm đang áp', '- Bỏ mọi ô lọc, ô tìm']),
           ('Dòng đếm', 'Label', 'Hiển thị', '≥ 0', '–', 'Theo dữ liệu', [
               '- “x / y đầu việc”: x = số dòng sau tìm / lọc, y = tổng dòng của con số đã bấm', '- Vd “465 / 1,220 đầu việc”']),
           ('Nút Xem tổng hợp', 'Button', 'Enable', '–', '–', 'Thu gọn', [
               '- Mặc định khối “Tổng hợp danh sách đang xem” thu gọn', '- Bấm → mở khối, chữ đổi thành “Thu gọn”']),
           ('Ô Tỷ lệ hoàn thành', 'Label', 'Read-only', '0.0% – 100.0%', '–', 'Theo dữ liệu', [
               '- “x%” + “c/a” + thanh tiến độ: x = c ÷ a, 1 chữ số thập phân', '- a = 0 → “—”'] + tip(TIP_KPI_HT)),
           ('Ô Tỷ lệ quá hạn', 'Label', 'Read-only', '0.0% – 100.0%', '–', 'Theo dữ liệu', [
               '- “x%” + “d/a” + thanh tiến độ: x = d ÷ a', '- a = 0 → “—”'] + tip(TIP_KPI_QH)),
           ('Khối Phân bổ đầu việc theo cơ cấu', 'Button', 'Enable', 'Tối đa 12 chip / nhóm', '–', 'Theo dữ liệu', [
               '- 2 nhóm chip: LOẠI CÔNG VIỆC và PHÒNG BAN (nhóm bị cố định thì ẩn)', '- Mỗi chip “tên · số · %”, % = số ÷ a làm tròn',
               '- Bấm chip → lọc nhanh theo mục đó; bấm lại → bỏ lọc']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Chạy liên tục qua các trang']),
           ('Cột Loại', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Chấm màu + Meeting, Nhiệm vụ, Vấn đề, P. công tác, P. giao việc', '- Sắp xếp được', '- Ẩn khi đã bấm số của 1 loại']),
           ('Cột Phòng ban', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Phòng của người đại diện + “+N”: N = số phòng khác của những người cùng phiếu', '- Rê chuột: “<số> người tham gia: …”',
               '- Sắp xếp được']),
           ('Cột Bộ phận', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Bộ phận của người đại diện + “+N”; không có bộ phận → “—”', '- Sắp xếp được']),
           ('Cột Nhân viên', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Người đại diện (Meeting ưu tiên chủ trì) + “+N”: N = số người thực hiện còn lại', '- Rê chuột: danh sách đủ người',
               '- Sắp xếp được']),
           ('Cột Mã/Số phiếu', 'Link', 'Enable', '–', '–', 'Theo dữ liệu', [
               '- Mã chứng từ của đầu việc (vd TPE.MET.KH.26.0705, PCT-13044)', '- Bấm mã → xem chi tiết đầu việc (mục 2.6)']),
           ('Cột Tên công việc', 'Link', 'Enable / Ẩn', '–', '–', 'Theo dữ liệu', [
               '- Meeting, Nhiệm vụ, Vấn đề: tên đầu việc, bấm → mục 2.6', '- Phiếu công tác, Phiếu giao việc: “—”',
               '- Ẩn cả cột khi danh sách chỉ gồm 2 loại phiếu này']),
           ('Cột Bắt đầu', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', '–', 'Theo dữ liệu', [
               '- Mốc bắt đầu theo loại (mục 2.1.5)', '- Sắp xếp được; mặc định tăng dần']),
           ('Cột Kết thúc/Hạn', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', '–', 'Theo dữ liệu', [
               '- Mốc kết thúc / hạn theo loại', '- Sắp xếp được']),
           ('Cột Trạng thái', 'Badge', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- 1 trong 4 nhóm, màu theo nhóm (xanh lá, xanh dương, cam, xám)', '- Danh sách toàn Meeting: trạng thái gốc, màu theo meeting',
               '- Sắp theo vòng đời: Đã hoàn thành → Đang thực hiện → Quá hạn → Dừng / Huỷ / Từ chối', '- Ẩn khi đã bấm số 1 nhóm']),
           ('Phân trang', 'Pagination', 'Enable', '–', '–', '20 dòng / trang', [
               '- “Hiển thị a–b / N đầu việc”', '- Ô Số dòng/trang']),
           ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- In đúng tập dòng + thứ tự đang hiện (mục 2.7)']),
           ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Tải file đúng tập dòng + thứ tự (mục 2.8)']),
           ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng popup, giữ báo cáo']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_EMPTY]),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_DRILL_ERR])],
       ev=[('Mở popup', 'System',
            'Before:\n– Máy chủ kiểm quyền + công ty như báo cáo; không có → ' + M_NOPERM_PAGE + '\n'
            'During:\n– Lấy các cặp (đầu việc × người) của tập dữ liệu, lọc theo dòng + chỉ tiêu đã bấm TRƯỚC rồi mới gộp theo phiếu '
            '(trừ dòng nhân viên).\n' + ERR + '\n'
            'After:\n– Ẩn ô lọc / cột đã bị cố định, hiển thị trang 1 sắp theo Bắt đầu tăng dần, khối tổng hợp thu gọn.'),
           ('Chọn Phòng ban, Bộ phận hoặc Nhân viên trong popup', 'Change',
            'Before:\n– Đổi ô cha → xóa ô con.\nDuring:\n– Tải lại từ máy chủ theo ô vừa chọn (lọc trên từng người rồi mới gộp).\n'
            'After:\n– Danh sách và x / y cập nhật, về trang 1; danh mục ô lọc giữ theo lần mở đầu.'),
           ('Gõ ô tìm, chọn Loại hoặc Trạng thái, bấm chip', 'Change',
            'Before:\n– Dữ liệu đã tải.\nDuring:\n– Lọc tại chỗ trên các dòng đã tải.\nAfter:\n– Về trang 1, cập nhật x / y, khối tổng hợp.'),
           ('Bấm tiêu đề cột', 'Click',
            'Before:\n– Cột sắp xếp được (Loại, Phòng ban, Bộ phận, Nhân viên, Bắt đầu, Kết thúc/Hạn, Trạng thái).\n'
            'During:\n– Sắp trên toàn bộ dòng đã lọc, ô trống luôn cuối.\nAfter:\n– Hiển thị lại từ trang đang xem.'),
           ('Bấm Mã/Số phiếu hoặc Tên công việc', 'Click',
            'Before:\n– Dòng có mã đầu việc.\nDuring:\n– Xác định loại đầu việc.\nAfter:\n– Mở chi tiết theo loại (mục 2.6).'),
           ('Bấm Xem tổng hợp hoặc Thu gọn', 'Click',
            'Before:\n– Popup đang mở.\nDuring:\n– Mở / đóng khối Tổng hợp danh sách đang xem.\nAfter:\n– Đổi chữ nút.'),
           ('Bấm Đóng, (x) hoặc click ra ngoài', 'Click',
            'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đóng popup.\nAfter:\n– Báo cáo giữ nguyên bộ lọc, trang, cấp đang bung.')])
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “con số này gồm những đầu việc nào”: loại gì, của phòng / bộ phận / nhân viên nào, thời gian bắt đầu – kết thúc, '
    'đang ở trạng thái nào — để quản lý nhắc đúng người, đúng việc đang trễ.',
    'Là POPUP để giữ nguyên ngữ cảnh báo cáo: bộ lọc, trang và cấp đang bung không đổi, đóng popup là về đúng chỗ đang xem. Danh sách '
    'phẳng để tìm, lọc, sắp xếp, in và xuất đúng tập dòng đó.',
    'Khớp số: popup lấy cùng tập dữ liệu, cùng phạm vi quyền + bộ lọc của báo cáo đang hiển thị nên số dòng = con số đã bấm trước khi '
    'lọc thêm (dev Quý này: Tổng 1,220 = 1,220 dòng; Meeting 857; P. công tác 363; Quá hạn 352; PHÒNG THIẾT BỊ Ô TÔ 2: 75). Dòng phòng '
    '/ bộ phận / TỔNG gộp theo phiếu (1 phiếu = 1 dòng, “+N” người); dòng nhân viên mỗi đầu việc 1 dòng.',
    'Từ popup người dùng làm tiếp: lọc theo phòng / bộ phận / nhân viên / loại / trạng thái, mở chi tiết đầu việc, in hoặc xuất Excel '
    'đúng danh sách. Mỗi lần mở là trạng thái sạch.',
])
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.p('Cùng một popup; con số bấm vào quyết định tập dòng, tiêu đề và ô lọc / cột nào bị ẩn:')
d.popup_variant_table([
    ('Ô Tổng đầu việc (khối tổng hợp), ô Tổng ở dòng TỔNG', 'Mọi đầu việc của tập dữ liệu, gộp theo phiếu',
     'Đang xem Tổng đầu việc — toàn bộ báo cáo', 'Không ẩn ô lọc nào'),
    ('Ô một nhóm trạng thái (khối tổng hợp), ô Đã HT ở dòng TỔNG', 'Đầu việc của đúng nhóm đó',
     'Đang xem Đầu việc <đã hoàn thành | đang thực hiện | quá hạn | dừng / huỷ / từ chối> — toàn bộ báo cáo', 'Ẩn ô + cột Trạng thái'),
    ('Cột một loại ở dòng TỔNG', 'Đầu việc của đúng loại đó',
     'Đang xem <Meeting | Nhiệm vụ | Vấn đề | Phiếu công tác | Phiếu giao việc> — toàn bộ báo cáo',
     'Ẩn ô + cột Loại; P. công tác / P. giao việc → ẩn thêm cột Tên công việc; Meeting → Trạng thái là trạng thái gốc'),
    ('Số ở dòng Phòng ban', 'Đầu việc có người thực hiện thuộc phòng, gộp theo phiếu',
     'Đang xem <chỉ tiêu> theo Phòng ban: <tên phòng>', 'Ẩn ô + cột Phòng ban; phòng không chia bộ phận → ẩn thêm Bộ phận'),
    ('Số ở dòng Bộ phận', 'Đầu việc có người thực hiện thuộc bộ phận, gộp theo phiếu',
     'Đang xem <chỉ tiêu> theo Bộ phận: <tên> (dòng 2 có “Phòng ban: <tên phòng>”)', 'Ẩn ô + cột Phòng ban, Bộ phận'),
    ('Số ở dòng Nhân viên', 'Đầu việc người đó có tên, mỗi đầu việc 1 dòng (không gộp)',
     'Đang xem <chỉ tiêu> theo Nhân viên: <tên> (dòng 2 có đường dẫn phòng › bộ phận)', 'Ẩn ô + cột Phòng ban, Bộ phận, Nhân viên'),
])
k += 1
d.p('2.5.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('“Tập dòng” của popup là các cặp (đầu việc × người) của tập dữ liệu báo cáo (mục 2.1.5), lọc theo dòng đã bấm và chỉ tiêu đã bấm, '
    'rồi gộp theo phiếu (trừ dòng nhân viên); sau đó áp ô lọc / ô tìm của popup.')
d.data_table([
    ('Tập dòng của popup', 'Lọc phòng / bộ phận / nhân viên và loại / nhóm trạng thái TRƯỚC, rồi mới gộp theo phiếu — nhờ vậy lọc 1 nhân '
     'viên không kéo theo người khác cùng phiếu. Số dòng ban đầu = con số đã bấm.', '—'),
    ('a đầu việc · b lượt tham gia (đầu popup)', 'a = số dòng sau lọc; b = tổng số người trên các dòng (dòng gộp: số người của phiếu '
     'thuộc phạm vi). Chỉ ghi b khi khác a.', '—'),
    ('hoàn thành c · quá hạn d', 'Số dòng nhóm Đã hoàn thành / Quá hạn trong danh sách sau lọc.', '—'),
    ('Dòng đếm x / y', 'x = số dòng sau tìm / lọc; y = số dòng tải về.', '—'),
    ('Ô Tỷ lệ hoàn thành', 'c ÷ a, 1 chữ số thập phân (dev Quý này 668/1,220 = 54.8%).', TIP_KPI_HT),
    ('Ô Tỷ lệ quá hạn', 'd ÷ a, 1 chữ số thập phân (352/1,220 = 28.9%).', TIP_KPI_QH),
    ('Chip phân bổ (Loại công việc, Phòng ban)', 'Đếm số dòng theo loại / phòng của người đại diện; % = số ÷ a làm tròn; tối đa 12 chip, '
     'nhiều nhất đứng trước.', '—'),
    ('Cột Phòng ban, Bộ phận, Nhân viên (+N)', 'Người đại diện của phiếu (Meeting ưu tiên chủ trì) và phòng / bộ phận theo hồ sơ hiện '
     'tại; +N = số giá trị khác nhau còn lại của những người cùng phiếu.', '—'),
    ('Cột Bắt đầu, Kết thúc/Hạn', 'Mốc thời gian theo loại (mục 2.1.5).', '—'),
    ('Cột Trạng thái', 'Nhóm trạng thái (mục 2.1.5); danh sách toàn Meeting → trạng thái gốc của meeting.', '—'),
])

# ------------------------------------------------------------ 2.6
k = fr(6, 'Xem chi tiết đầu việc',
       rule=('- Màn Xem chi tiết và Phân quyền.', 'detail'),
       intro=dict(ten='Xem chi tiết đầu việc',
                  mota='Từ popup danh sách, bấm Mã/Số phiếu (hoặc Tên công việc) để xem chi tiết đầu việc theo loại: Meeting mở panel '
                       'chi tiết meeting bên phải; Nhiệm vụ / Vấn đề mở panel chi tiết có sẵn của màn đó ở chế độ chỉ xem (ẩn nút thao '
                       'tác); Phiếu công tác / Phiếu giao việc mở màn chi tiết của phiếu ở tab mới.',
                  tacnhan=TN, dieukien=DK + '\n4. Đang mở popup Danh sách đầu việc chi tiết (mục 2.5).',
                  chinh='1. Người dùng bấm Mã/Số phiếu (hoặc Tên công việc với Meeting / Nhiệm vụ / Vấn đề).\n'
                        '2. Meeting: hệ thống mở panel chi tiết meeting nổi trên popup, tải thông tin cuộc họp.\n'
                        '3. Nhiệm vụ / Vấn đề: hệ thống mở panel chi tiết của màn Nhiệm vụ / Vấn đề ở chế độ chỉ xem.\n'
                        '4. Phiếu công tác / Phiếu giao việc: hệ thống mở màn chi tiết của phiếu ở tab mới của trình duyệt.\n'
                        '5. Người dùng đóng panel chi tiết → về đúng popup danh sách đang lọc.',
                  phu='• Panel meeting: nút “Xem biên bản” (chỉ khi meeting đã có biên bản) → mở xem trước bản in biên bản; nút “Xem chi '
                      'tiết” → mở màn chi tiết meeting ở tab mới.\n'
                      '• Meeting ngoài phạm vi quyền báo cáo → máy chủ chặn, panel trống kèm báo lỗi quyền.\n'
                      '• Tab mới của Phiếu công tác / Phiếu giao việc kiểm quyền theo màn phiếu đó; không có quyền → trang báo không '
                      'được cấp quyền.\n'
                      '• Bấm (x) / Escape ở panel → đóng panel, popup danh sách giữ nguyên.',
                  dacbiet=None),
       layout=dict(menu=MENU + ' => Con số => Mã/Số phiếu', modal='Chi tiết đầu việc', shot=shot('08_panel_meeting'),
                   shot_caption='Bấm mã Meeting: panel chi tiết meeting nổi trên popup danh sách',
                   extra=[(shot(n), c) for n, c in [
                       ('08c_panel_nhiem_vu', 'Bấm mã Nhiệm vụ: panel chi tiết nhiệm vụ ở chế độ chỉ xem (kỳ Năm nay)'),
                       ('08b_phieu_cong_tac_tab_moi', 'Bấm mã Phiếu công tác: màn chi tiết phiếu mở ở tab mới'),
                       ('08e_phieu_giao_viec_tab_moi', 'Bấm mã Phiếu giao việc: màn chi tiết phiếu mở ở tab mới (kỳ Năm nay)'),
                   ] if os.path.exists(shot(n))]),
       ui=[('Mã/Số phiếu trong popup', 'Link', 'Enable', '–', '–', 'Theo dữ liệu', ['- Chữ xanh, rê chuột “Xem chi tiết”']),
           ('Tên công việc trong popup', 'Link', 'Enable', '–', '–', 'Theo dữ liệu', ['- Chỉ Meeting, Nhiệm vụ, Vấn đề']),
           ('Đầu panel meeting', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Tên cuộc họp, chip Meeting, trạng thái gốc, mã meeting', '- Dòng thời gian “Từ <ngày> – <ngày> · <giờ>–<giờ>”']),
           ('Khối Thông tin cuộc họp', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Loại meeting', '- Hình thức', '- Địa điểm', '- Mục tiêu / Nội dung']),
           ('Khối Khách hàng & người liên hệ', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Khách hàng', '- Người liên hệ']),
           ('Khối Thành phần tham dự', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Người chủ trì', '- Thành phần công ty', '- Thành phần khách hàng']),
           ('Khối Kết luận cuộc họp', 'Label', 'Read-only', '–', '–', 'Ẩn khi trống', ['- Kết luận']),
           ('Khối Khảo sát nhu cầu khách hàng', 'Label', 'Read-only', '–', '–', 'Ẩn khi trống', [
               '- Nhu cầu đầu tư, Nhu cầu sửa chữa / bảo trì, Tổng mức đầu tư dự kiến']),
           ('Nút Xem biên bản', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn khi chưa có biên bản', ['- Mở xem trước bản in biên bản cuộc họp']),
           ('Nút Xem chi tiết', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Mở màn chi tiết meeting ở tab mới']),
           ('Nút (x) của panel', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng panel, giữ popup']),
           ('Panel chi tiết Nhiệm vụ', 'Popup', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Panel bên phải có sẵn của màn Nhiệm vụ, nổi trên popup danh sách',
               '- Đầu panel: trạng thái, mã, mức độ ưu tiên, tên nhiệm vụ; tab Chi tiết, Kết quả và tiến độ, Bình luận, Lịch sử',
               '- Chế độ chỉ xem: ẩn nút sửa / đổi trạng thái; Theo dõi và Bình luận theo quyền của màn Nhiệm vụ']),
           ('Panel chi tiết Vấn đề', 'Popup', 'Read-only', '–', '–', 'Theo dữ liệu', [
               '- Panel bên phải có sẵn của màn Vấn đề, nổi trên popup danh sách', '- Chế độ chỉ xem: ẩn nút thao tác']),
           ('Tab chi tiết Phiếu công tác', 'Link', 'Enable', '–', '–', 'Theo dữ liệu', [
               '- Mở màn xem chi tiết của Phiếu giao công tác ở tab mới', '- Thao tác trên phiếu theo quyền của màn đó']),
           ('Tab chi tiết Phiếu giao việc', 'Link', 'Enable', '–', '–', 'Theo dữ liệu', [
               '- Mở màn xem chi tiết của Phiếu giao việc tại công ty ở tab mới'])],
       ev=[('Bấm mã hoặc tên Meeting', 'Click',
            'Before:\n– Máy chủ kiểm meeting thuộc phạm vi quyền báo cáo (có người thực hiện trong phạm vi).\n'
            'During:\n– Tải thông tin cuộc họp, thành phần, kết luận.\n' + ERR + '\n'
            'After:\n– Mở panel bên phải nổi trên popup danh sách.'),
           ('Bấm mã hoặc tên Nhiệm vụ, Vấn đề', 'Click',
            'Before:\n– Lần đầu bấm thì dựng panel chi tiết của màn tương ứng.\nDuring:\n– Nạp chi tiết theo mã, chế độ chỉ xem.\n'
            'After:\n– Mở panel chi tiết, ẩn nút thao tác; popup danh sách vẫn ở phía sau.'),
           ('Bấm mã Phiếu công tác, Phiếu giao việc', 'Click',
            'Before:\n– Dòng có mã phiếu.\nDuring:\n– Dựng đường dẫn màn xem chi tiết phiếu.\n'
            'After:\n– Mở tab mới; popup danh sách ở tab cũ giữ nguyên.'),
           ('Bấm Xem biên bản', 'Click',
            'Before:\n– Meeting đã có biên bản.\nDuring:\n– Dựng bản in biên bản.\nAfter:\n– Mở popup xem trước bản in biên bản.'),
           ('Bấm (x), Escape hoặc Đóng', 'Click',
            'Before:\n– Panel chi tiết đang mở.\nDuring:\n– Đóng.\nAfter:\n– Về popup danh sách, giữ lọc / trang.')])
d.p('2.6.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “đầu việc này cụ thể là gì”: ai tham gia, thời gian, trạng thái gốc, nội dung — điều mà danh sách phẳng không ghi '
    'đủ (Phiếu công tác / Phiếu giao việc không có tên rõ nghĩa ở cột Tên công việc).',
    'Meeting dùng PANEL bên phải nổi trên popup để đọc nhanh mà không mất danh sách đang lọc; Nhiệm vụ / Vấn đề dùng lại panel chi tiết '
    'có sẵn ở chế độ chỉ xem (không thao tác từ báo cáo); Phiếu công tác / Phiếu giao việc là màn chi tiết lớn nên mở tab mới.',
    'Đối chiếu số: chi tiết chỉ hiển thị, không tính lại số nào; thành phần tham dự / đoàn công tác khớp “+N” ở cột Nhân viên.',
    'Đóng chi tiết là về đúng dòng đang xem của popup danh sách.',
])
k += 1
d.p('2.6.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Mã hoặc tên Meeting', 'Meeting đã bấm', 'Tên cuộc họp', 'Panel bên phải; có nút Xem biên bản (khi có), Xem chi tiết'),
    ('Mã hoặc tên Nhiệm vụ', 'Nhiệm vụ đã bấm', 'Tên nhiệm vụ', 'Panel chi tiết Nhiệm vụ chỉ xem, ẩn nút thao tác'),
    ('Mã hoặc tên Vấn đề', 'Vấn đề đã bấm', 'Tên vấn đề', 'Panel chi tiết Vấn đề chỉ xem, ẩn nút thao tác'),
    ('Mã Phiếu công tác', 'Phiếu đã bấm', 'Màn chi tiết Phiếu giao công tác', 'Không phải popup — tab mới'),
    ('Mã Phiếu giao việc', 'Phiếu đã bấm', 'Màn chi tiết Phiếu giao việc', 'Không phải popup — tab mới'),
])

# ------------------------------------------------------------ 2.7
fr(7, 'In danh sách',
   usecase=('FR-07', 'In danh sách', 'io', A),
   rule=('- Thông báo và UI/UX.', 'notice'),
   intro=dict(ten='In danh sách',
              mota='In khổ A4 ngang qua popup xem trước, 2 chế độ: In bảng theo dõi (Phòng ban ▸ Bộ phận ▸ Nhân viên, đủ mọi phòng kèm '
                   'dòng TỔNG) hoặc In danh sách chi tiết đầu việc (mỗi đầu việc 1 dòng, gộp theo phiếu). Từ popup danh sách: in đúng '
                   'tập dòng đang xem.',
              tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong (nút ở đầu khối lọc) hoặc đang mở popup danh sách (nút ở chân popup).',
              chinh='1. Người dùng bấm In danh sách ở đầu khối lọc.\n'
                    '2. Hệ thống mở cửa sổ “In danh sách”, mặc định chọn In bảng theo dõi.\n'
                    '3. Người dùng chọn chế độ và bấm In.\n'
                    '4. Hệ thống dựng bản in theo bộ lọc của báo cáo ĐANG HIỂN THỊ, lấy toàn bộ dữ liệu (không theo trang, không theo '
                    'cấp đang bung), letterhead theo công ty đang xem.\n'
                    '5. Popup xem trước hiện bản in; bấm In để mở hộp thoại in của trình duyệt.',
              phu='• Báo cáo chưa tải xong → báo ' + M_NOTREADY + '\n'
                  '• Bấm In danh sách ở chân popup danh sách → in danh sách chi tiết đúng tập dòng + thứ tự đang hiện (con số đã bấm + '
                  'ô lọc + ô tìm + cột đang sắp).\n'
                  '• Danh sách chi tiết vượt 2,000 dòng → không có bản xem trước, ẩn nút In, hiện ' + M_LIMIT + '\n'
                  '• Không có dữ liệu → ' + M_NOPRINT + '; lỗi → ' + M_PRINTERR + ' hoặc câu máy chủ trả.\n'
                  '• Bấm Hủy, (x) hoặc click ra ngoài cửa sổ chọn chế độ → đóng, không in; lần mở sau về In bảng theo dõi.',
              dacbiet='Bản in có letterhead công ty đang xem, tiêu đề, dòng mô tả kỳ + bộ lọc, dòng “a đầu việc (b lượt tham gia) — đếm '
                      'theo PHIẾU: 1 phiếu nhiều người tham gia vẫn tính 1 đầu việc.” và giờ in. Trần in danh sách chi tiết 2,000 dòng.'),
   layout=dict(menu=MENU + ' => In danh sách', modal='In danh sách', shot=shot('09_in_chon_che_do'),
               shot_caption='Cửa sổ “In danh sách” chọn chế độ',
               extra=[(shot('10_ban_in_bang'), 'Bản xem trước In bảng theo dõi (kỳ Quý này)'),
                      (shot('11_ban_in_chi_tiet'), 'Bản xem trước In danh sách chi tiết đầu việc (1,220 đầu việc)'),
                      (shot('11b_vuot_tran_in'), 'Năm nay 5,977 đầu việc: vượt trần 2,000 dòng, chỉ hiện dòng nhắc')]),
   ui=[('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ở đầu khối lọc; mở cửa sổ chọn chế độ']),
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“In danh sách”', ['- Nền gradient, nút (x) đóng']),
       ('Dòng ghi chú', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', ['- “Bản in A4 ngang, bám đúng bộ lọc báo cáo đang hiển thị.”']),
       ('Chế độ in', 'Radio', 'Enable', 'Danh sách 2 giá trị', 'Có', 'In bảng theo dõi', [
           '- Mặc định: In bảng theo dõi',
           '- In bảng theo dõi: “Bảng Phòng ban ▸ Bộ phận ▸ Nhân viên, đủ mọi phòng kèm dòng TỔNG — không theo trang hay cấp đang thu '
           'gọn trên màn.”',
           '- In danh sách chi tiết đầu việc: “Từng đầu việc một dòng (đã gộp theo phiếu): loại · người tham gia · thời gian · trạng '
           'thái, đúng bộ lọc báo cáo hiện tại.”']),
       ('Nút In', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Dựng bản xem trước theo chế độ đã chọn']),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đóng cửa sổ, không in']),
       ('Popup xem trước', 'Popup', 'Read-only', '–', '–', 'Theo dữ liệu', [
           '- Tiêu đề “Xem trước báo cáo kế hoạch & kết quả làm việc theo nhân viên” hoặc “Xem trước danh sách chi tiết đầu việc”',
           '- Nút In (mở hộp thoại in trình duyệt), nút (x) đóng']),
       ('Bản in bảng theo dõi', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
           '- Tiêu đề “BÁO CÁO KẾ HOẠCH & KẾT QUẢ LÀM VIỆC THEO NHÂN VIÊN”',
           '- Cột: STT, Nội dung theo dõi, các loại đang bật, Tổng, Đã HT, Tỷ lệ HT',
           '- Dòng “TỔNG HỢP TOÀN CÔNG TY”; phòng 1, 2…; bộ phận 1.1…; nhân viên 1.1.1…']),
       ('Bản in danh sách chi tiết', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
           '- Tiêu đề “DANH SÁCH CHI TIẾT ĐẦU VIỆC”', '- Cột như popup (bỏ cột bị cố định; chỉ 2 loại phiếu thì bỏ Tên công việc)',
           '- Ngày giờ dd/mm/yyyy hh:mm']),
       ('Thông báo vượt trần in', 'Toast / Alert', 'Hiển thị', '> 2,000 dòng', '–', 'Ẩn', ['- ' + M_LIMIT]),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTREADY, '- ' + M_NOPRINT, '- ' + M_PRINTERR])],
   ev=[('Bấm In danh sách ở đầu khối lọc', 'Click',
        'Before:\n– Báo cáo chưa tải xong → hiển thị ' + M_NOTREADY + ' và dừng xử lý.\nDuring:\n– Đặt chế độ mặc định In bảng theo '
        'dõi.\nAfter:\n– Mở cửa sổ chọn chế độ.'),
       ('Bấm In trong cửa sổ chọn chế độ', 'Click',
        'Before:\n– Máy chủ kiểm quyền + công ty như báo cáo; không có quyền → ' + M_NOPERM_PAGE + '\n'
        'During:\n– Dựng toàn bộ dữ liệu theo bộ lọc của báo cáo đang hiển thị; danh sách chi tiết vượt 2,000 dòng → chỉ trả số dòng.\n'
        + ERR + '\nAfter:\n– Mở popup xem trước; vượt trần → ' + M_LIMIT),
       ('Bấm In danh sách ở chân popup danh sách', 'Click',
        'Before:\n– Popup danh sách đang mở.\nDuring:\n– Gửi dòng + chỉ tiêu đã bấm, ô lọc, ô tìm, cột đang sắp của popup.\n'
        'After:\n– Mở xem trước danh sách chi tiết đúng tập dòng + thứ tự đang hiện.'),
       ('Bấm In trên popup xem trước', 'Click',
        'Before:\n– Có bản xem trước.\nDuring:\n– Gửi nội dung sang trình duyệt.\nAfter:\n– Mở hộp thoại in của trình duyệt.'),
       ('Bấm Hủy, (x) hoặc click ra ngoài', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không in.\nAfter:\n– Đóng cửa sổ.')])

# ------------------------------------------------------------ 2.8
fr(8, 'Xuất Excel',
   usecase=('FR-08', 'Xuất Excel', 'io', A),
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(ten='Xuất Excel',
              mota='Tải file Excel bảng theo dõi (nút ở đầu khối lọc) hoặc danh sách đầu việc chi tiết (nút ở chân popup), lấy toàn bộ '
                   'dữ liệu theo bộ lọc. File tải trực tiếp từ máy chủ (dùng được trên Safari / ứng dụng), không qua cửa sổ chọn cột.',
              tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong hoặc đang mở popup danh sách.',
              chinh='1. Người dùng bấm Xuất Excel ở đầu khối lọc.\n'
                    '2. Hệ thống dựng file bảng theo dõi theo bộ lọc của báo cáo đang hiển thị, đủ mọi phòng, đủ 3 cấp.\n'
                    '3. Trình duyệt tải file “%s”.' % FILE_MAIN,
              phu='• Báo cáo chưa tải xong → báo ' + M_NOTREADY + '\n'
                  '• Bấm Xuất Excel danh sách ở chân popup → tải “' + FILE_DRILL + '”, đúng tập dòng + thứ tự đang hiện trong popup.\n'
                  '• Lỗi khi tạo đường tải → ' + M_XLS_ERR + '; máy chủ lỗi → câu lỗi của máy chủ.\n'
                  '• Không có quyền → máy chủ chặn, không tải file.',
              dacbiet='File Excel không giới hạn số dòng. Ô số là số thật, có dấu phẩy ngăn cách hàng nghìn.'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('02_bo_loc'), shot_caption='Nút Xuất Excel ở đầu khối lọc',
               extra=[(shot('06_popup_tong'), 'Nút Xuất Excel danh sách ở chân popup danh sách đầu việc')]),
   ui=[('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ở đầu khối lọc, viền xanh lá', '- Tải file bảng theo dõi']),
       ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ở chân popup', '- Tải file danh sách chi tiết']),
       ('File bảng theo dõi', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
           '- Tên file “%s”' % FILE_MAIN, '- Cột: STT, Nội dung theo dõi, các loại đang bật, Tổng, Đã HT, Tỷ lệ HT',
           '- Dòng TỔNG HỢP TOÀN CÔNG TY, phòng, bộ phận, nhân viên; tên thụt lề theo cấp']),
       ('File danh sách chi tiết', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', [
           '- Tên file “%s”' % FILE_DRILL, '- Cột: STT + đúng bộ cột đang hiện của popup',
           '- Chỉ 2 loại phiếu → bỏ cột Tên công việc; lẫn loại → dòng 2 loại này ghi “—”']),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTREADY, '- ' + M_XLS_ERR])],
   ev=[('Bấm Xuất Excel', 'Click',
        'Before:\n– Báo cáo chưa tải xong → hiển thị ' + M_NOTREADY + ' và dừng xử lý.\n– Máy chủ kiểm quyền + công ty như báo cáo.\n'
        'During:\n– Dựng file theo bộ lọc của báo cáo đang hiển thị, đủ 3 cấp.\n' + ERR + '\n'
        'After:\n– Trình duyệt tải file “' + FILE_MAIN + '”.'),
       ('Bấm Xuất Excel danh sách', 'Click',
        'Before:\n– Popup danh sách đang mở.\nDuring:\n– Gửi dòng + chỉ tiêu đã bấm, ô lọc, ô tìm, cột đang sắp; dựng file cùng bộ '
        'cột với bản in danh sách.\n' + ERR + '\nAfter:\n– Trình duyệt tải file “' + FILE_DRILL + '”.'),
       ('Lỗi tạo đường tải', 'System',
        'Before:\n– Không lấy được phiên đăng nhập hoặc lỗi trình duyệt.\nDuring:\n– Dừng tải.\nAfter:\n– Hiển thị ' + M_XLS_ERR + '.')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của %s; không lặp lại các quy tắc đã có trong SRS quy tắc chung.' % MAN,
           anchor='list', head='Quy tắc áp dụng', lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Đầu việc thuộc kỳ', [
        '– Đầu việc vào báo cáo khi khoảng thời gian của nó GIAO NHAU với kỳ (mốc theo loại — mục 2.1.5).',
        '– Thiếu mốc thời gian → lấy ngày tạo phiếu; Vấn đề lùi mốc bắt đầu về ngày phát hiện nếu sớm hơn.',
        '– Kỳ Tuỳ chọn: ngày đầu sau ngày cuối thì tự đảo; đầu kỳ 00:00, cuối kỳ 23:59.'],
     ['Xem báo cáo', 'Danh sách chi tiết', 'In danh sách', 'Xuất Excel']),
    ('BR-02', 'Người thực hiện được tính', [
        '– Ai có tên trong danh sách thực hiện của phiếu đều được tính như nhau; chỉ Meeting có người chủ trì.',
        '– Meeting: chủ trì + thành phần phía công ty; Nhiệm vụ / Vấn đề: người được giao; Phiếu công tác: cả đoàn; Phiếu giao việc: mọi '
        'người thực hiện.'],
     ['Xem báo cáo', 'Danh sách chi tiết']),
    ('BR-03', 'Cách đếm', [
        '– Dòng nhân viên: mỗi đầu việc +1 cho người đó.',
        '– Dòng phòng ban / bộ phận / TỔNG và khối tổng hợp: đếm theo phiếu (1 phiếu nhiều người = 1).',
        '– Phiếu có người ở 2 phòng được tính ở cả 2 phòng.'],
     ['Xem báo cáo', 'In danh sách', 'Xuất Excel']),
    ('BR-04', 'Nhóm trạng thái', [
        '– 4 nhóm chia hết tổng: Đã hoàn thành · Đang thực hiện · Quá hạn · Dừng / Huỷ / Từ chối.',
        '– Quá hạn: chưa xong, chưa dừng / huỷ, mốc kết thúc đã qua 00:00 hôm nay; hạn hôm nay vẫn là Đang thực hiện.',
        '– Nhiệm vụ Tạm dừng thuộc Dừng / Huỷ / Từ chối; Phiếu công tác từ Đã duyệt KQ (kể cả các bước thanh toán sau đó) là Đã hoàn thành.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc', 'Danh sách chi tiết']),
    ('BR-05', 'Phạm vi dữ liệu theo quyền', [
        '– 1 quyền “%s”, 3 mức: Công ty (mọi nhân viên của công ty đang làm việc), Phòng ban (phòng được quản lý), Bộ phận (bộ phận được '
        'quản lý); nhiều vai trò lấy mức cao nhất.' % QUYEN,
        '– Không có quyền: không thấy menu, không vào được màn. Không có mức Tổng công ty: chỉ công ty đang làm việc, công ty khác bị chặn.',
        '– Popup, chi tiết đầu việc, bản in, Excel cùng phạm vi với màn hình.'],
     ['Mọi chức năng']),
    ('BR-06', 'Phòng ban / bộ phận theo hồ sơ nhân viên', [
        '– Gom theo phòng ban / bộ phận hiện tại trong hồ sơ người thực hiện, không theo phòng ghi trên phiếu.',
        '– Chưa gán phòng → “Chưa phân phòng ban”; phòng có chia bộ phận mà chưa gán bộ phận → “Không thuộc bộ phận”; phòng không chia bộ '
        'phận → nhân viên nằm thẳng dưới phòng.',
        '– Nhân viên đã nghỉ chỉ lên báo cáo khi có đầu việc trong kỳ; ô lọc chỉ liệt kê đơn vị / nhân viên đang hoạt động.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc']),
    ('BR-07', 'Phân trang theo phòng ban', [
        '– Phân trang theo nhóm phòng ban (10 / 20 / 50 / 100, mặc định 20); 1 phòng không bị cắt giữa 2 trang.',
        '– Khối tổng hợp và dòng TỔNG tính trên toàn bộ dữ liệu, không theo trang.'],
     ['Xem báo cáo']),
    ('BR-08', 'Khớp số và ẩn chỉ tiêu bằng 0', [
        '– Tóm tắt, khối tổng hợp, dòng TỔNG, popup, bản in, Excel tính từ cùng một tập dữ liệu.',
        '– Khối Trạng thái xử lý không hiện nhóm bằng 0; ô Tổng đầu việc luôn hiện; số 0 không bấm được.'],
     ['Xem báo cáo', 'Danh sách chi tiết']),
    ('BR-09', 'Chỉ hiện nhân viên có việc', [
        '– Mặc định tích: ẩn dòng nhân viên có Tổng = 0; không đổi số ở khối tổng hợp và dòng TỔNG.'],
     ['Xem báo cáo']),
    ('BR-10', 'Danh sách chi tiết', [
        '– Lọc theo dòng + chỉ tiêu TRƯỚC rồi mới gộp theo phiếu; dòng nhân viên không gộp.',
        '– Chỉ Phiếu công tác / Phiếu giao việc → bỏ cột Tên công việc; toàn Meeting → trạng thái gốc của meeting.'],
     ['Danh sách chi tiết', 'In danh sách', 'Xuất Excel']),
    ('BR-11', 'Xem chi tiết theo loại', [
        '– Meeting: panel chi tiết meeting dùng chung của các báo cáo, xem được meeting có người trong phạm vi báo cáo.',
        '– Nhiệm vụ / Vấn đề: panel chi tiết của màn đó, chỉ xem; Phiếu công tác / Phiếu giao việc: màn chi tiết ở tab mới.'],
     ['Xem chi tiết đầu việc']),
    ('BR-12', 'In và Excel lấy toàn bộ dữ liệu', [
        '– Theo bộ lọc của báo cáo ĐANG HIỂN THỊ, đủ mọi phòng, đủ 3 cấp; từ popup thì đúng tập dòng + thứ tự đang hiện.',
        '– Bản in A4 ngang, letterhead theo công ty đang xem; danh sách chi tiết tối đa 2,000 dòng; Excel không giới hạn.'],
     ['In danh sách', 'Xuất Excel']),
    ('BR-13', 'Chỉ đọc, không ghi lịch sử', [
        '– Màn không tạo / sửa / xóa dữ liệu, không có lịch sử thay đổi; số liệu đổi theo các màn nguồn ở Phần 5.'],
     ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Báo cáo kế hoạch & kết quả làm việc theo nhân viên chỉ đọc, không ghi dữ liệu. Các màn hình dưới đây ghi các đầu việc mà báo cáo đếm '
    '(tạo, giao người thực hiện, đổi thời gian, đổi trạng thái), quyết định phòng ban / bộ phận và phạm vi quyền, hoặc mở ra từ báo cáo.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (cuộc họp, chủ trì, thành phần, thời gian, trạng thái → cột Meeting; mở màn chi tiết meeting từ '
                     'panel)', 'Meeting'),
    ('2', 'Công việc', 'Nhiệm vụ (người được giao, ngày bắt đầu, hạn, trạng thái → cột Nhiệm vụ; panel chi tiết mở chỉ xem từ báo cáo)',
     'Công việc -> Nhiệm vụ'),
    ('3', 'Công việc', 'Vấn đề (người được giao, ngày phát hiện, hạn xử lý, trạng thái → cột Vấn đề; panel chi tiết mở chỉ xem)',
     'Công việc -> Nhiệm vụ'),
    ('4', 'Công việc', 'Phiếu giao công tác (đoàn công tác, ngày đi – về, trạng thái, duyệt kết quả → cột P. công tác; màn chi tiết mở ở '
                       'tab mới)', 'Công việc -> Phân công công việc'),
    ('5', 'Công việc', 'Phiếu giao việc tại công ty (người thực hiện, ngày giao, hạn, duyệt kết quả → cột P. giao việc; màn chi tiết mở '
                       'ở tab mới)', 'Công việc -> Phân công công việc'),
    ('6', 'Thông tin nhân sự', 'Quản lý hồ sơ nhân sự (phòng ban, bộ phận, trạng thái làm việc của nhân viên → cây Phòng ban ▸ Bộ phận ▸ '
                               'Nhân viên)', 'Thông tin nhân sự -> Hồ sơ nhân sự'),
    ('7', 'Thông tin nhân sự', 'Sơ đồ cơ cấu tổ chức (phòng ban, bộ phận đang hoạt động → nhóm dòng, ô lọc Phòng ban / Bộ phận)',
     'Thông tin nhân sự -> Cơ cấu tổ chức'),
    ('8', 'Quản trị hệ thống', 'Vai trò, Vai trò nhân viên (gán quyền “%s” mức Công ty / Phòng ban / Bộ phận theo công ty)' % QUYEN,
     'Quản trị hệ thống -> Người dùng & phân quyền'),
    ('9', 'Công việc', 'Báo cáo kế hoạch & kết quả làm việc theo nhân viên (cùng màn — lối vào thứ 2)', 'Công việc -> Báo cáo'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
