# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo phát triển thị trường - Khách hàng" (phân hệ CSKH trước bán › Báo cáo › Báo cáo thị trường) — form chuẩn
+ quy định màn BÁO CÁO (bảng Cách lấy dữ liệu, Danh sách popup mở từ số liệu, Mục đích thiết kế popup, Các biến thể) + chuẩn 04/11
(Mục lục trang riêng căn giữa, Phần 5 bảng 4 cột). Bản form CŨ (2026-08-28) đổi tên thành gen_srs_cu.py.

Chạy: python gen_srs.py  → SRS - Báo cáo phát triển thị trường - Khách hàng.docx
Khuôn chép: ../gop-db/tong-hop-xuat-nhap-ton/gen_srs.py + ../gop-db/hoat-dong-kho/gen_srs.py (khung fr(), selfcheck).
Nguồn đọc 01/12/2026 (nhánh develop cả 2 repo):
  FE  pages/assign/report/customer-market-development/{index.vue, components/DevelopmentSummary.vue, DevelopmentTable.vue,
      DevelopmentDrillModal.vue, DrillCell.vue, InfoTip.vue}, components/report/{V2BaseReportModal, V2BaseReportPrintModal,
      ReportMeetingDetailDrawer}.vue, components/print/ReportPrintPreviewModal.vue, utils/mixins/reportPrintPreviewMixin.js,
      components/V2BaseCompanyDepartmentFilter.vue, components/subsystem-menu/presale.js (nhóm "Báo cáo thị trường").
  BE  Modules/Assign/{Http/Controllers/Api/V1/CustomerMarketDevelopmentReportController.php,
      Services/Report/CustomerMarketDevelopmentService.php, Services/Report/CustomerMarketDevelopmentPrintService.php,
      Export/CustomerMarketDevelopment(Drill)Export.php, Routes/api.php (5 route GET, không gắn checkPermission)},
      resources/views/{prints,exports}/assign/customer_market_development_*.blade.php,
      app/Support/Permissions/Catalog/presale.php (mã presale.bao_cao_phat_trien_thi_truong_khach_hang.view, scopes 2/3/4).
  Tài liệu: design.md + plan.md (Phase 1–7, 09/2026) — code đã đi xa hơn design (xem plan.md mục Tài liệu SRS 01/12/2026).
Ảnh: ./bcpttkh_shots — dev-hrm 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt), kỳ mẫu Năm nay.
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
from srs_split_rows import split_ui_rows  # noqa: E402

TEN = 'Báo cáo phát triển thị trường - Khách hàng'
SHOTS = os.path.join(HERE, 'bcpttkh_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => Báo cáo phát triển thị trường - Khách hàng'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo phát triển thị trường - Khách hàng.'
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung '
       '(SRS_Các quy tắc chung_VN_1.0), không thực hiện bước After.')
Q = 'Xem báo cáo phát triển thị trường - khách hàng'
M_LOADERR = '“Lỗi khi tải dữ liệu”'
M_DRILLERR = '“Lỗi khi tải danh sách chi tiết”'
M_XLSERR = '“Lỗi khi xuất Excel”'
M_EMPTY = '“Không có meeting nào khớp bộ lọc.”'
M_NOCOL = '“Vui lòng chọn ít nhất 1 cột để in”'
M_NOPRINT = '“Không có dữ liệu để in”'
M_PRINTERR = '“Không tải được dữ liệu in”'
FILE = 'bao-cao-phat-trien-thi-truong-khach-hang.xlsx'

A = 'Nhân viên kinh doanh / Trưởng phòng kinh doanh / Ban giám đốc'
TN = ('Người dùng có quyền thực hiện chức năng: mọi người dùng đăng nhập (mục menu không ẩn theo quyền); phạm vi dữ liệu theo mức '
      'của quyền “%s” (Tổng công ty / Công ty / Phòng ban), không có quyền thì chỉ thấy meeting mình chủ trì hoặc tham gia (Phần 2).' % Q)
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Phạm vi dữ liệu xác định theo mức quyền “%s” (không có quyền vẫn mở được màn, chỉ thấy dữ liệu của mình).\n'
      '3. Có meeting với khách hàng (đã gắn khách hàng) có ngày họp trong kỳ, hoặc khách hàng được tạo trong kỳ.' % Q)

# ---- Nội dung icon ⓘ — chép NGUYÊN VĂN từ FE
TIP_PAGE = ('Theo dõi kế hoạch và kết quả phát triển thị trường - khách hàng của các Phòng ban - Nhân viên thông qua các cuộc meeting '
            'với khách hàng.')
TIP_GOAL = ('MỤC TIÊU BÁO CÁO • Theo dõi KẾ HOẠCH và KẾT QUẢ phát triển thị trường - khách hàng của các Phòng ban - Nhân viên • Nguồn: '
            'các cuộc meeting với khách hàng trong kỳ')
TIP_BLK1 = ('TOÀN BỘ MEETING VỚI KHÁCH HÀNG CÓ NGÀY HỌP TRONG KỲ • Mọi trạng thái: Lên lịch / Chốt lịch / Hoàn thành / Huỷ • Bổ dọc theo '
            'NGÀY TẠO phiếu: lập trước kỳ <a> · lập trong kỳ <b> • Bấm vào số để mở danh sách chi tiết')
TIP_TONGMT = ('TỔNG MEETING KẾ HOẠCH TRONG KỲ • Đếm theo NGÀY HỌP nằm trong kỳ • Tiếp cận <N> khách hàng khác nhau • Lập trước kỳ + Lập '
              'trong kỳ = Tổng meeting')
TIP_PRE = ('MEETING ĐÃ LÊN LỊCH TỪ KỲ TRƯỚC • Ngày TẠO phiếu trước ngày đầu kỳ, ngày HỌP rơi vào kỳ này • Là phần kế hoạch tồn từ kỳ '
           'trước phải làm nốt trong kỳ')
TIP_INP = ('MEETING MỚI LẬP TRONG KỲ • Ngày TẠO phiếu nằm trong kỳ đang xem • Đo mức chủ động phát triển thị trường của phòng ban / '
           'nhân viên')
TIP_BLK2 = ('KẾT QUẢ THU ĐƯỢC TỪ CÁC MEETING TRONG KỲ • Meeting hoàn thành (có biên bản): <n> • Meeting bị huỷ: <n> (quá hạn huỷ tự '
            'động <a> · huỷ có lý do <b>) • Nhu cầu đầu tư thu thập: <n> nhu cầu từ <m> meeting hoàn thành · <giá trị> • Khách hàng mới '
            'tạo trong kỳ: <n> (đếm theo NGÀY TẠO khách hàng)')
TIP_HT = ('MEETING CÓ TRẠNG THÁI "HOÀN THÀNH" • Đã họp xong và đã chốt biên bản • Chỉ meeting hoàn thành mới ghi nhận được nhu cầu đầu '
          'tư')
TIP_HUY = ('MEETING CÓ TRẠNG THÁI "HUỶ" • Là phần kế hoạch không thực hiện được trong kỳ • Quá hạn = Quá hạn huỷ tự động (<a>): quá hạn '
           'nhập biên bản mà chưa Hoàn thành -> hệ thống tự chuyển Huỷ • Có lý do = Huỷ có lý do (<b>): người dùng chủ động huỷ, ghi lý '
           'do trong chi tiết meeting (gồm cả huỷ chưa ghi lý do) • Quá hạn + Có lý do = Meeting bị huỷ · bấm từng số để xem danh sách')
TIP_NC = ('NHU CẦU ĐẦU TƯ GHI NHẬN ĐƯỢC • Đếm theo SỐ NHU CẦU (1 meeting có thể có nhiều nhu cầu), không phải số meeting • Chỉ nhu cầu '
          'ghi trong biên bản của meeting HOÀN THÀNH: <n> nhu cầu từ <m> meeting • Giá trị = tổng giá trị đầu tư dự kiến của các nhu cầu '
          'đó • Bấm vào số để xem danh sách — mỗi dòng 1 nhu cầu')
TIP_C_PLAN = ('MEETING KẾ HOẠCH • Toàn bộ meeting với khách hàng có ngày họp trong kỳ • Mọi trạng thái: Lên lịch / Chốt lịch / Hoàn '
              'thành / Huỷ • Bấm vào số để mở danh sách chi tiết')
TIP_C_HT = 'HOÀN THÀNH • Meeting đã có biên bản họp (trạng thái Hoàn thành) • Chỉ meeting hoàn thành mới ghi nhận được nhu cầu đầu tư'
TIP_C_HUY = 'HUỶ • Meeting bị huỷ trong kỳ • Bấm vào số để xem danh sách kèm LÝ DO HUỶ và ghi chú'
TIP_C_RATE = ('TỶ LỆ HOÀN THÀNH • Hoàn thành ÷ Meeting kế hoạch của CHÍNH dòng đó • Đo hiệu quả thực hiện kế hoạch của từng thị '
              'trường / phòng ban / nhân viên')
TIP_C_KH = ('SỐ LƯỢNG KHÁCH HÀNG • Số khách hàng KHÁC NHAU có meeting trong kỳ (mọi trạng thái) • 1 khách họp nhiều lần vẫn đếm 1 — nên '
            'số dòng cha có thể NHỎ HƠN tổng các dòng con • Bấm vào số để mở danh sách khách hàng')
TIP_C_NEW = ('KHÁCH HÀNG MỚI • Khách hàng được TẠO trong kỳ, tính cho NGƯỜI TẠO khách hàng • Không cần có meeting trong kỳ vẫn được '
             'đếm • Không chịu ảnh hưởng của bộ lọc Loại meeting / Trạng thái')
TIP_C_NC = ('NHU CẦU ĐẦU TƯ THU THẬP • Số NHU CẦU đầu tư (không phải số meeting) ghi trong biên bản của meeting Hoàn thành — 1 meeting '
            'có thể có nhiều nhu cầu • Bấm vào số để mở danh sách — mỗi dòng 1 nhu cầu')
TIP_C_GT = 'GIÁ TRỊ ĐẦU TƯ DỰ KIẾN • Tổng giá trị đầu tư dự kiến của các nhu cầu ở cột Nhu cầu (chỉ meeting Hoàn thành)'
TIP_K_HT = 'CÔNG THỨC • Meeting hoàn thành ÷ Meeting trong danh sách • Kết quả: <a> / <b> = <x>% • Tính trên danh sách đang lọc'
TIP_K_NEW = ('KHÁCH HÀNG MỚI TẠO TRONG KỲ • Đếm khách hàng có NGÀY TẠO trong kỳ, tính cho NGƯỜI TẠO khách hàng • Của riêng nhánh đang '
             'xem, KHÔNG đổi theo bộ lọc trong popup vì khách hàng mới không gắn với meeting nào')
TIP_K_HUY = 'CÔNG THỨC • Meeting huỷ ÷ Meeting trong danh sách • Kết quả: <a> / <b> = <x>% • Tính trên danh sách đang lọc'

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/customer-market-development', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_rail', 'Báo cáo thị trường': 'menu_nhom',
    'Báo cáo phát triển thị trường - Khách hàng': 'menu_muc', 'Tìm kiếm nâng cao': 'btn_timkiemnangcao',
    'Cài đặt bộ lọc': 'btn_caidatboloc', 'Cấp xem': 'o_capbung', 'Số liệu': 'so_drill', 'Tên meeting': 'link_meeting',
    'In báo cáo': 'btn_inbaocao', 'Xuất Excel': 'btn_xuatexcel', 'In danh sách': 'btn_indanhsach',
    'Xuất Excel danh sách': 'btn_xuatexcel_ds',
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
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo phát triển thị trường - Khách hàng thuộc phân hệ CSKH trước bán, mục Báo cáo, '
    'nhóm Báo cáo thị trường. Đây là báo cáo MỚI xây dựng trên HRM (không chuyển từ ERP), ứng với đầu việc “Xây dựng báo cáo kế hoạch và '
    'làm việc thị trường và khách hàng”. Tài liệu nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo theo dõi KẾ HOẠCH (số meeting với khách hàng có ngày họp trong kỳ, lập trước kỳ / lập trong kỳ) và KẾT '
    'QUẢ (meeting hoàn thành, meeting bị huỷ theo 2 nguồn huỷ, số khách hàng được tiếp cận, khách hàng mới tạo trong kỳ, nhu cầu đầu tư thu '
    'thập được và giá trị dự kiến) của các Phòng ban - Nhân viên theo Thị trường, Khu vực kinh doanh hoặc Khách hàng.',
    'Ghi rõ cách tính từng con số (khối tổng hợp, dòng TỔNG, 8 cột số của bảng chi tiết báo cáo, số trên đầu popup) và nguyên văn nội '
    'dung icon ⓘ để nghiệp vụ / tester đối soát được với danh sách meeting, danh mục khách hàng và biên bản meeting.',
    'Đặc tả 5 loại popup mở từ con số (danh sách meeting, meeting bị huỷ, khách hàng có meeting, khách hàng mới, nhu cầu đầu tư), panel '
    'chi tiết meeting, In / Xuất Excel của báo cáo và của từng popup.',
])
d.p('Phạm vi chức năng (14 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (khối tổng hợp + bảng chi tiết báo cáo nhiều cấp + dòng TỔNG, phân trang theo dòng cấp 1); Tìm kiếm và lọc (Kỳ báo cáo, '
    'Tiêu chí theo dõi, Thời gian, Thị trường, Khu vực kinh doanh, Khách hàng, Loại meeting, Trạng thái, Công ty – Phòng ban – Bộ phận – '
    'Nhân viên); Cài đặt bộ lọc; Chọn cấp xem và bung / thu gọn dòng.',
    '5 popup danh sách chi tiết mở khi bấm số; Xem chi tiết meeting (panel bên phải, xem biên bản); In báo cáo (2 bản in, chọn cột, xem '
    'trước); Xuất Excel báo cáo; In danh sách chi tiết và Xuất Excel danh sách chi tiết của popup.',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt, Import Excel, Lịch sử thay đổi, Tùy chỉnh '
    'cột. Nút Sửa trên panel meeting chỉ chuyển sang màn sửa meeting (thuộc phân hệ Meeting), không sửa tại báo cáo.',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Trưởng phòng / ban giám đốc xem mỗi thị trường, khu vực kinh doanh, phòng ban, nhân viên đã lên bao nhiêu meeting với khách hàng trong '
    'kỳ, hoàn thành bao nhiêu, huỷ bao nhiêu (huỷ do quá hạn biên bản hay chủ động huỷ), tiếp cận bao nhiêu khách, tạo mới bao nhiêu khách '
    'và thu được bao nhiêu nhu cầu đầu tư.',
    'Nhân viên kinh doanh tự rà kế hoạch meeting sắp tới (kỳ Tuần tiếp theo / Tháng tiếp theo) và kết quả của mình.',
    'Bản in / file Excel dùng để báo cáo định kỳ; popup danh sách dùng để đi tới từng meeting, từng khách hàng, từng nhu cầu cụ thể.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Chỉ tính meeting ĐÃ GẮN khách hàng, có ngày họp trong kỳ, ở 4 trạng thái Lên lịch / Chốt lịch / Hoàn thành / Huỷ. Kỳ mặc định Tháng này '
    '(BR-01, BR-02).',
    'Phòng ban / Bộ phận / Nhân viên của meeting lấy theo HỒ SƠ NGƯỜI CHỦ TRÌ; Thị trường / Khu vực kinh doanh lấy theo thông tin ghi trên '
    'meeting (BR-03).',
    'KH mới = khách hàng được TẠO trong kỳ, tính cho NGƯỜI TẠO khách hàng, không cần có meeting; không chịu bộ lọc Loại meeting / Trạng '
    'thái (BR-05).',
    'Nhu cầu = SỐ NHU CẦU ghi trong biên bản của meeting Hoàn thành (không đếm số meeting) (BR-06).',
    'Số lượng KH đếm khách hàng KHÁC NHAU nên dòng cha có thể nhỏ hơn tổng các dòng con; các cột còn lại dòng cha = tổng dòng con (BR-04).',
    'Phạm vi dữ liệu theo mức quyền “' + Q + '”; không có quyền vẫn mở được màn nhưng chỉ thấy meeting mình chủ trì / tham gia và khách hàng '
    'mình tạo (BR-08).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Meeting', 'Cuộc họp được lập ở phân hệ Meeting; báo cáo chỉ lấy meeting có gắn khách hàng.'),
    ('Kỳ báo cáo', 'Khoảng ngày xét NGÀY HỌP: Ngày hôm nay, Tuần này, Tuần tiếp theo, Tháng này (mặc định), Tháng tiếp theo, Quý này, Năm '
                   'nay, Tuỳ chọn (tự chọn Từ ngày – Đến ngày).'),
    ('Tiêu chí theo dõi', 'Cách dựng cây của bảng: Thị trường ▸ Khu vực kinh doanh ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên (mặc định); Khách '
                          'hàng ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên; Phòng ban ▸ Bộ phận ▸ Nhân viên ▸ Thị trường ▸ Khu vực kinh doanh.'),
    ('Meeting kế hoạch', 'Mọi meeting có ngày họp trong kỳ, mọi trạng thái (Lên lịch, Chốt lịch, Hoàn thành, Huỷ).'),
    ('Lập trước kỳ / Lập trong kỳ', 'Chia Meeting kế hoạch theo NGÀY TẠO phiếu: tạo trước ngày đầu kỳ / tạo từ ngày đầu kỳ trở đi.'),
    ('Quá hạn huỷ tự động / Huỷ có lý do', 'Meeting Huỷ do hệ thống tự chuyển vì quá hạn nhập biên bản / do người dùng chủ động huỷ (kể '
                                           'cả huỷ không ghi lý do).'),
    ('Số lượng KH', 'Số khách hàng khác nhau có meeting trong kỳ (mọi trạng thái).'),
    ('KH mới', 'Khách hàng có ngày tạo trong kỳ, tính cho người tạo khách hàng.'),
    ('Nhu cầu đầu tư', 'Nhu cầu ghi trong biên bản meeting (Lĩnh vực › Nhóm ngành + giá trị đầu tư dự kiến); chỉ tính meeting Hoàn thành.'),
    ('Người chủ trì', 'Nhân viên chủ trì meeting; quyết định Phòng ban / Bộ phận / Nhân viên của dòng meeting.'),
    ('Dòng TỔNG', 'Dòng đầu bảng mang tổng cả kỳ (không theo trang), nhãn = tên các cấp của tiêu chí viết hoa.'),
    ('Cấp xem', 'Ô chọn trong tiêu đề cột Nội dung theo dõi: bung sẵn bảng tới cấp nào (vd “Chỉ Thị trường”, “Tất cả cấp”).'),
    ('Popup danh sách chi tiết', 'Cửa sổ mở khi bấm 1 con số, liệt kê đúng các bản ghi tạo nên con số đó.'),
    ('Nhóm “Chưa xác định …”', 'Nhóm gom dòng không xác định được thị trường / khu vực / phòng ban; “Không thuộc bộ phận” gom nhân viên chưa '
                               'gán bộ phận ở phòng có chia bộ phận.'),
    ('Trạng thái bản ghi', 'Dòng báo cáo không có trạng thái riêng; trạng thái trong popup là trạng thái của meeting.'),
], widths=[2.0, 4.0])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 mã quyền Xem có phạm vi trong danh mục quyền: “' + Q + '” (phân hệ CSKH trước bán, mã '
    'presale.bao_cao_phat_trien_thi_truong_khach_hang.view, mức Phòng ban / Công ty / Tổng công ty). Quyền KHÔNG chặn việc mở màn: mục menu '
    'luôn hiện, máy chủ không chặn yêu cầu nào; quyền chỉ quyết định phạm vi dữ liệu. Hệ thống áp phạm vi ở máy chủ cho mọi lần lấy số '
    'liệu, popup, in, xuất.')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Xem, lọc, cài đặt bộ lọc, chọn cấp, mở popup, panel meeting, In, Xuất Excel: mọi người dùng '
                                            'đăng nhập đều dùng được, các cột như nhau; dữ liệu theo phạm vi ở bảng dưới.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', Q + ' – Tổng công ty', 'Mọi meeting và mọi khách hàng mới của mọi công ty. Ô lọc hiện đủ Công ty, Phòng ban, Bộ phận, Nhân viên.'),
    ('V2', Q + ' – Công ty', 'Meeting ghi nhận cho công ty đang làm việc của người dùng + meeting người dùng chủ trì; KH mới do nhân viên '
                             'của công ty đó tạo. Ô lọc không có Công ty.'),
    ('V3', Q + ' – Phòng ban', 'Meeting thuộc phòng ban / bộ phận người dùng quản lý (theo phòng ban ghi trên meeting) + meeting người dùng '
                               'chủ trì; KH mới do nhân viên các phòng / bộ phận đó tạo. Ô lọc không có Công ty.'),
], widths=[0.8, 2.3, 2.9])
d.p('Không có mức nào: chỉ thấy meeting mình chủ trì hoặc là thành viên tham dự, và khách hàng mới do chính mình tạo; khối ô lọc Công ty – '
    'Phòng ban – Bộ phận – Nhân viên bị ẩn. Có nhiều mức: lấy mức cao nhất (V1 > V2 > V3).')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo', '✅ mọi công ty', '✅ công ty mình', '✅ phòng mình quản lý', '✅ chỉ của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ có ô Công ty', '✅', '✅', '✅ không có khối tổ chức'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅'),
    ('FR-04 Chọn cấp xem', '✅', '✅', '✅', '✅'),
    ('FR-05 → FR-09 Popup danh sách chi tiết', '✅', '✅', '✅', '✅ chỉ của mình'),
    ('FR-10 Xem chi tiết meeting', '✅', '✅', '✅', '✅ meeting của mình'),
    ('FR-11 In báo cáo', '✅', '✅', '✅', '✅'),
    ('FR-12 Xuất Excel', '✅', '✅', '✅', '✅'),
    ('FR-13 In danh sách chi tiết', '✅', '✅', '✅', '✅'),
    ('FR-14 Xuất Excel danh sách chi tiết', '✅', '✅', '✅', '✅'),
], widths=[2.6, 0.9, 0.9, 0.9, 0.7])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có mức nào của quyền: vẫn vào được màn, số liệu chỉ gồm dữ liệu của chính người dùng (không báo lỗi không có quyền).',
    'Mở thẳng đường dẫn màn: như vào từ menu, phạm vi theo quyền.',
    'Bị gỡ quyền khi đang mở màn: lần lọc / popup / in / xuất kế tiếp tự thu hẹp theo phạm vi mới.',
    'Panel chi tiết meeting: được xem meeting nằm trong phạm vi của báo cáo (hệ thống nới quyền xem meeting theo phạm vi báo cáo).',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Ô Công ty', 'Mức V1', 'Ô Phòng ban, Bộ phận, Nhân viên hiện khi có V1 / V2 / V3'),
    ('Ô Thời gian', 'Kỳ báo cáo = Tuỳ chọn', 'Ẩn và xoá ngày khi đổi sang kỳ khác'),
    ('Ô Thị trường, Khu vực kinh doanh', 'Tiêu chí Thị trường hoặc Phòng kinh doanh', 'Ẩn ở tiêu chí Khách hàng'),
    ('Ô Khách hàng', 'Tiêu chí Khách hàng', 'Ẩn ở 2 tiêu chí còn lại'),
    ('Số bấm được', 'Giá trị khác 0', 'Số 0 xám, không bấm được'),
    ('Nút Sửa trên panel meeting', 'Máy chủ cho phép sửa meeting', 'Chuyển sang màn sửa meeting'),
    ('Nút Xem biên bản trên panel', 'Meeting đã có biên bản', '—'),
], widths=[2.0, 2.0, 2.0])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A, [0, 1, 2, 3, 4])],
    [('FR-01', 'Xem báo cáo phát triển thị trường - khách hàng', 'view'),
     ('FR-11', 'In báo cáo', 'io'),
     ('FR-12', 'Xuất Excel', 'io'),
     ('FR-13', 'In danh sách chi tiết', 'io'),
     ('FR-14', 'Xuất Excel danh sách chi tiết', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp xem', 'view', 'extend', [0], None),
     ('FR-05', 'Popup danh sách meeting', 'view', 'extend', [0], None),
     ('FR-06', 'Popup meeting bị huỷ', 'view', 'extend', [0], None),
     ('FR-07', 'Popup khách hàng có meeting', 'view', 'extend', [0], None),
     ('FR-08', 'Popup khách hàng mới', 'view', 'extend', [0], None),
     ('FR-09', 'Popup nhu cầu đầu tư', 'view', 'extend', [0], None),
     ('FR-10', 'Xem chi tiết meeting', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo phát triển thị trường - Khách hàng')
d.p('Xem chi tiết meeting (FR-10) mở từ tên meeting trong các popup FR-05, FR-06, FR-09; In danh sách chi tiết (FR-13) và Xuất Excel danh '
    'sách chi tiết (FR-14) là nút ở chân mọi popup FR-05 → FR-09.')
d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo phát triển thị trường - khách hàng',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập màn Báo cáo phát triển thị trường - Khách hàng và xem báo cáo',
           mota='Mở màn và hiển thị, cho kỳ đang chọn, kế hoạch và kết quả phát triển thị trường - khách hàng: dòng tóm tắt kỳ, 2 khối tổng '
                'hợp (Kế hoạch meeting trong kỳ; Kết quả phát triển trong kỳ), bảng chi tiết báo cáo nhiều cấp theo Tiêu chí theo dõi kèm '
                'dòng TỔNG và 8 cột số. Mọi con số khác 0 bấm được để mở popup danh sách chi tiết. Màn chỉ đọc; phạm vi theo quyền.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng vào menu theo đường dẫn ở mục Layout.\n'
                 '2. Hệ thống xác định mức phạm vi của người dùng, nạp danh mục Loại meeting, Thị trường (tỉnh / thành), Khu vực kinh doanh.\n'
                 '3. Hệ thống đặt bộ lọc mặc định: Kỳ báo cáo = Tháng này, Tiêu chí theo dõi = Thị trường ▸ Khu vực kinh doanh ▸ Phòng ban ▸ '
                 'Bộ phận ▸ Nhân viên, các ô khác trống; khối ô lọc thu gọn.\n'
                 '4. Hệ thống lấy meeting có gắn khách hàng, ngày họp trong kỳ, 4 trạng thái, trong phạm vi quyền; gán Phòng ban / Bộ phận / '
                 'Nhân viên theo hồ sơ người chủ trì, gắn nhu cầu đầu tư của biên bản; lấy khách hàng tạo trong kỳ (KH mới).\n'
                 '5. Hệ thống dựng cây theo tiêu chí, tính 8 chỉ tiêu cho từng dòng, dòng TỔNG và khối tổng hợp trên TOÀN tập; trả 50 dòng '
                 'cấp 1 đầu tiên (mỗi dòng kèm đủ nhánh con).\n'
                 '6. Hệ thống hiển thị dòng tóm tắt, 2 khối tổng hợp, bảng (bung theo Cấp xem “Chỉ <cấp 1>”), dòng “Hiển thị a–b / N <cấp 1>”.',
           phu='• Không có meeting / khách hàng mới nào trong kỳ → khối tổng hợp hiện toàn số 0, bảng hiện dòng TỔNG bằng 0 và ' + M_EMPTY + '\n'
               '• Không có mức quyền nào → vẫn hiển thị, chỉ gồm meeting mình chủ trì / tham gia và KH mới mình tạo.\n'
               '• Đang tải → bảng thay bằng dòng “Đang tải dữ liệu...”.\n'
               '• Lỗi tải → thông báo ' + M_LOADERR + ', bảng và khối tổng hợp trống.\n'
               '• Bấm Thu gọn → ẩn 2 khối tổng hợp, còn dòng tóm tắt; bấm Mở rộng để hiện lại.\n'
               '• Bấm số trang / đổi Số dòng/trang → nạp lại đúng trang; dòng TỔNG và khối tổng hợp không đổi.\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet='Bảng cố định 10 cột (không có Tùy chỉnh cột, không sắp xếp theo cột). Phân trang ở máy chủ theo dòng CẤP 1 (mặc định 50; '
                   '20 / 50 / 100), không cắt ngang nhánh. Số dạng 1,234; tỷ lệ 1 chữ số thập phân dấu chấm (76.9%); tiền đầy đủ, không '
                   'quy ra tỷ.'),
       layout=dict(menu=MENU, shot=shot('01_main'),
                   shot_caption='Màn Báo cáo phát triển thị trường - Khách hàng — kỳ Năm nay, tiêu chí Thị trường (dev 01/12/2026)',
                   note='Lối vào duy nhất (phân hệ CSKH trước bán, mục Báo cáo, nhóm Báo cáo thị trường). Hiển thị: dữ liệu trong phạm vi quyền.',
                   extra=[(shot('00_menu'), 'Mục Báo cáo phát triển thị trường - Khách hàng trong nhóm Báo cáo thị trường'),
                          (shot('01a_default'), 'Mở màn lần đầu: kỳ mặc định Tháng này (12/2026 trên dev chưa có meeting)'),
                          (shot('01b_tip'), 'Rê chuột vào icon ⓘ của dòng tóm tắt: “MỤC TIÊU BÁO CÁO …”'),
                          (shot('01c_collapsed'), 'Bấm Thu gọn: ẩn 2 khối tổng hợp')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '“Báo cáo phát triển thị trường - Khách hàng”',
            ['- Ở thanh trên cùng, cũng là tiêu đề tab trình duyệt', '- Icon ⓘ: “' + TIP_PAGE + '”']),
           ('Dòng tóm tắt', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- “Tổng hợp kỳ dd/mm/yyyy – dd/mm/yyyy · <N> meeting · <M> khách hàng · <K> nhu cầu thu thập (<giá trị>)”',
             '- N = Tổng meeting, M = Số lượng KH (khách khác nhau), K = Nhu cầu, giá trị = Giá trị dự kiến',
             '- Icon ⓘ: “' + TIP_GOAL + '”', '- Số không bấm được']),
           ('Nút Thu gọn', 'Button', 'Enable', '–', 'Hiển thị',
            ['- Góc phải dòng tóm tắt', '- Bấm → ẩn 2 khối tổng hợp, chữ đổi “Mở rộng”', '- Không gọi lại dữ liệu']),
           ('Khối Kế hoạch meeting trong kỳ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Tiêu đề kèm “<M> khách hàng” bên phải (M = Số lượng KH)', '- Icon ⓘ: “' + TIP_BLK1 + '” (a, b = số Lập trước kỳ, Lập trong kỳ)']),
           ('Ô Tổng meeting', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Số to + “<M> KH”', '- Icon ⓘ: “' + TIP_TONGMT + '”',
             '- Bấm số → popup Danh sách meeting (mục 2.5), mọi meeting trong kỳ', '- Số 0: không bấm được']),
           ('Ô Lập trước kỳ', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Số + tỷ lệ trên Tổng meeting (vd “0.0%”)', '- Icon ⓘ: “' + TIP_PRE + '”',
             '- Bấm số → popup Danh sách meeting (mục 2.5), chỉ meeting lập trước kỳ', '- Số 0: không bấm được']),
           ('Ô Lập trong kỳ', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Số + tỷ lệ trên Tổng meeting', '- Icon ⓘ: “' + TIP_INP + '”',
             '- Bấm số → popup Danh sách meeting (mục 2.5), chỉ meeting lập trong kỳ', '- Số 0: không bấm được']),
           ('Khối Kết quả phát triển trong kỳ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Tiêu đề kèm “<n> KH mới tạo trong kỳ” bên phải', '- Icon ⓘ: “' + TIP_BLK2 + '”']),
           ('Ô Meeting hoàn thành', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Nền xanh lá; số + tỷ lệ trên Tổng meeting', '- Icon ⓘ: “' + TIP_HT + '”',
             '- Bấm số → popup Danh sách meeting (mục 2.5), chỉ meeting Hoàn thành']),
           ('Ô Meeting bị huỷ', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Nền đỏ nhạt; số + tỷ lệ trên Tổng meeting', '- Cùng dòng: “Quá hạn <a>” và “Có lý do <b>”, a + b = số huỷ',
             '- Icon ⓘ: “' + TIP_HUY + '”', '- Bấm số chính / số Quá hạn / số Có lý do → popup Meeting bị huỷ (mục 2.6) đúng tập tương ứng',
             '- Số 0: không bấm được']),
           ('Ô Nhu cầu thu thập được', 'Link', 'Enable', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu + tổng giá trị dự kiến', '- Icon ⓘ: “' + TIP_NC + '”', '- Bấm số → popup Nhu cầu đầu tư (mục 2.9)']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- 10 cột, mỗi cột mô tả ở 1 dòng bên dưới', '- Bề rộng tối thiểu 1.290px, màn hẹp thì cuộn ngang',
             '- Dòng cấp 1 kẻ đậm phía trên; mỗi cấp thụt lề và nền khác nhau']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng TỔNG: “TỔNG”', '- Cấp 1: 1, 2… liên tục giữa các trang (trang 2 cỡ 50 bắt đầu từ 51)', '- Cấp dưới: 1.1, 1.1.1…']),
           ('Cột Nội dung theo dõi', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng TỔNG: tên các cấp của tiêu chí viết hoa, vd “THỊ TRƯỜNG / KHU VỰC KINH DOANH / PHÒNG BAN / BỘ PHẬN / NHÂN VIÊN”',
             '- Dòng khác: tên thị trường / khu vực / khách hàng / phòng ban / bộ phận / nhân viên',
             '- Dòng có cấp con: mũi tên › bên trái, bấm → bung / thu gọn (mục 2.4)',
             '- Tiêu đề cột có ô chọn Cấp xem (mục 2.4)']),
           ('Cột Meeting kế hoạch', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số meeting có ngày họp trong kỳ của dòng', '- Icon ⓘ: “' + TIP_C_PLAN + '”',
             '- Bấm số → popup Danh sách meeting (mục 2.5) của đúng dòng', '- Số 0: xám, không bấm được']),
           ('Cột Hoàn thành', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Chữ xanh lá', '- Icon ⓘ: “' + TIP_C_HT + '”', '- Bấm số → popup Danh sách meeting (mục 2.5), chỉ Hoàn thành']),
           ('Cột Huỷ', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Chữ đỏ', '- Icon ⓘ: “' + TIP_C_HUY + '”', '- Bấm số → popup Meeting bị huỷ (mục 2.6) của dòng']),
           ('Cột Tỷ lệ HT', 'Table/Grid', 'Read-only', '0.0% – 100.0%', 'Theo dữ liệu',
            ['- = Hoàn thành ÷ Meeting kế hoạch của chính dòng, 1 chữ số thập phân', '- Dòng 0 meeting: “0.0%”',
             '- Icon ⓘ: “' + TIP_C_RATE + '”', '- Không bấm được']),
           ('Cột Số lượng KH', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số khách hàng khác nhau có meeting của dòng', '- Icon ⓘ: “' + TIP_C_KH + '”',
             '- Bấm số → popup Khách hàng có meeting (mục 2.7)']),
           ('Cột KH mới', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số khách hàng tạo trong kỳ do nhân viên của dòng tạo', '- Icon ⓘ: “' + TIP_C_NEW + '”',
             '- Bấm số → popup Khách hàng mới (mục 2.8)']),
           ('Cột Nhu cầu', 'Link', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu đầu tư của meeting Hoàn thành', '- Icon ⓘ: “' + TIP_C_NC + '”', '- Bấm số → popup Nhu cầu đầu tư (mục 2.9)']),
           ('Cột Giá trị dự kiến (VND)', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Tổng giá trị dự kiến của các nhu cầu ở cột Nhu cầu, căn phải, dạng 1,234,567', '- 0 hiện xám',
             '- Icon ⓘ: “' + TIP_C_GT + '”', '- Không bấm được']),
           ('Dòng TỔNG', 'Table/Grid', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Nền cam nhạt, đầu bảng, tổng cả kỳ (không theo trang)', '- Số bấm được như các dòng khác, popup mang tiêu đề “… trên toàn bộ báo cáo”']),
           ('Dòng “Hiển thị a–b / N <cấp 1>”', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- a–b: thứ tự dòng cấp 1 của trang', '- N: tổng dòng cấp 1; đơn vị = tên cấp 1 của tiêu chí (Thị trường / Khách hàng / Phòng ban)']),
           ('Ô Số dòng/trang', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', '50',
            ['- Mặc định: 50', '- Lựa chọn: 20, 50, 100 (dòng cấp 1)', '- Đổi → về trang 1, nạp lại']),
           ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1', ['- Nút trang đầu, trước, số trang, sau, trang cuối', '- Giữ bộ lọc và cấp xem']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', ['- ' + M_EMPTY, '- Đang tải: “Đang tải dữ liệu...”']),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', ['- ' + M_LOADERR, '- Hết phiên: chuyển về màn đăng nhập']),
       ],
       ev=[('Mở màn hình', 'System',
            'Before:\n– Xác định mức phạm vi của quyền “' + Q + '” (không có → phạm vi “của mình”, không chặn).\n'
            'During:\n– Nạp danh mục Loại meeting, Thị trường, Khu vực kinh doanh; đặt Kỳ Tháng này, tiêu chí Thị trường; lấy số liệu trang 1.\n'
            + ERR + '\nAfter:\n– Hiển thị dòng tóm tắt, khối tổng hợp, bảng bung “Chỉ <cấp 1>”; lỗi → ' + M_LOADERR + '.'),
           ('Bấm một con số khác 0 (khối tổng hợp, dòng TỔNG, dòng bất kỳ)', 'Click',
            'Before:\n– Số 0 không bấm được.\n– Ghi nhận dòng (khoá đường dẫn cấp) + chỉ tiêu + bộ lọc đang áp dụng.\n'
            'During:\n– Mở popup đúng loại theo chỉ tiêu (mục 2.5 – 2.9), popup tự lấy trang 1.\n'
            'After:\n– Popup hiển thị; số dòng popup (trước khi lọc trong popup) = con số đã bấm.'),
           ('Bấm Thu gọn hoặc Mở rộng', 'Click',
            'Before:\n– Đã có báo cáo.\nDuring:\n– Ẩn / hiện 2 khối tổng hợp, không gọi lại dữ liệu.\nAfter:\n– Chữ nút đổi “Thu gọn” ↔ “Mở rộng”.'),
           ('Bấm số trang hoặc nút tiến lùi', 'Click',
            'Before:\n– Giữ nguyên bộ lọc, cấp xem.\nDuring:\n– Lấy lại trang mới ở máy chủ.\n'
            'After:\n– STT cấp 1 tiếp tục, bảng bung lại theo cấp xem; dòng TỔNG, khối tổng hợp không đổi.'),
           ('Đổi Số dòng/trang', 'Change',
            'Before:\n– Chọn 20, 50 hoặc 100.\nDuring:\n– Ghi nhận cỡ trang (máy chủ chặn tối đa 200).\nAfter:\n– Về trang 1 và nạp lại.'),
           ('Phiên đăng nhập hết hạn khi thao tác', 'System',
            'Before:\n– Áp cho mọi lần nạp báo cáo, popup, in, xuất.\nDuring:\n– Máy chủ từ chối yêu cầu.\n'
            'After:\n– Chuyển về màn đăng nhập, không hiện dữ liệu.')])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện; <…> là số thay theo '
    'dữ liệu). “Tập meeting” là các meeting ĐÃ GẮN khách hàng, có NGÀY HỌP trong kỳ, trạng thái Lên lịch / Chốt lịch / Hoàn thành / Huỷ, '
    'sau khi áp phạm vi quyền và bộ lọc báo cáo. “Tập KH mới” là khách hàng có ngày tạo trong kỳ, sau khi áp phạm vi quyền và các ô lọc '
    'Thị trường, Khu vực kinh doanh, Khách hàng, Công ty, Phòng ban, Bộ phận, Nhân viên (không áp Loại meeting, Trạng thái). Số mẫu: dev '
    '01/12/2026, kỳ Năm nay, tài khoản phạm vi Tổng công ty.')
d.data_table([
    ('Dòng tóm tắt', 'Kỳ = ngày đầu – ngày cuối của kỳ đang chọn; N = Tổng meeting; M = số khách hàng khác nhau của tập meeting; K = Nhu cầu; '
                     '(…) = Giá trị dự kiến. Mẫu: 2174 meeting · 1521 khách hàng · 503 nhu cầu (100,261,544,543,193).', TIP_GOAL),
    ('Ô Tổng meeting', 'Đếm meeting của tập meeting (mỗi meeting 1, không đếm khác nhau). = Meeting kế hoạch dòng TỔNG. Phần “<M> KH” = Số '
                       'lượng KH dòng TỔNG.', TIP_TONGMT),
    ('Ô Lập trước kỳ', 'Meeting có ngày TẠO phiếu trước 00:00 ngày đầu kỳ. Tỷ lệ = số này ÷ Tổng meeting. Mẫu: 0 (mọi meeting trên dev tạo '
                       'năm 2026).', TIP_PRE),
    ('Ô Lập trong kỳ', 'Meeting có ngày tạo từ ngày đầu kỳ trở đi. Lập trước kỳ + Lập trong kỳ = Tổng meeting (2174 = 0 + 2174).', TIP_INP),
    ('Ô Meeting hoàn thành', 'Meeting trạng thái Hoàn thành. Tỷ lệ trên Tổng meeting (1672 / 2174 = 76.9%).', TIP_HT),
    ('Ô Meeting bị huỷ', 'Meeting trạng thái Huỷ. Quá hạn = meeting Huỷ do hệ thống tự huỷ vì quá hạn nhập biên bản; Có lý do = phần còn '
                         'lại (người dùng huỷ, kể cả không ghi lý do). Quá hạn + Có lý do = Meeting bị huỷ (486 + 16 = 502).', TIP_HUY),
    ('Ô Nhu cầu thu thập được', 'Đếm SỐ NHU CẦU ghi trong biên bản của meeting Hoàn thành (meeting 3 nhu cầu đếm 3); giá trị = tổng giá trị '
                                'đầu tư dự kiến của các nhu cầu đó. Nhu cầu ghi ở meeting chưa Hoàn thành / Huỷ không tính. Mẫu: 503 nhu cầu '
                                'từ 482 meeting.', TIP_NC),
    ('Dòng meta khối 2 “<n> KH mới tạo trong kỳ”', 'Đếm tập KH mới (= KH mới dòng TỔNG). Mẫu: 157.', TIP_BLK2),
    ('Cột Meeting kế hoạch', 'Dòng bất kỳ: số meeting của tập meeting thuộc nhánh dòng đó. Dòng cha = tổng dòng con; dòng TỔNG = tổng các dòng '
                             'cấp 1 (đối soát dev: 34 dòng Thị trường cộng 2174 = TỔNG).', TIP_C_PLAN),
    ('Cột Hoàn thành', 'Số meeting Hoàn thành của nhánh; cộng được theo cấp.', TIP_C_HT),
    ('Cột Huỷ', 'Số meeting Huỷ (cả 2 nguồn) của nhánh; cộng được theo cấp.', TIP_C_HUY),
    ('Cột Tỷ lệ HT', 'Hoàn thành × 100 ÷ Meeting kế hoạch của CHÍNH dòng, làm tròn 1 chữ số; 0 meeting → 0.0%. Không cộng theo cấp.',
     TIP_C_RATE),
    ('Cột Số lượng KH', 'Số khách hàng KHÁC NHAU trong các meeting của nhánh (mọi trạng thái). Không cộng được: tổng 34 dòng Thị trường = 1668 '
                        '> 1521 của dòng TỔNG vì 1 khách họp ở nhiều nơi; = số dòng popup Khách hàng có meeting.', TIP_C_KH),
    ('Cột KH mới', 'Mỗi khách hàng mới rơi vào đúng 1 nhánh theo: thị trường / khu vực của khách hàng, phòng ban / bộ phận / nhân viên của '
                   'NGƯỜI TẠO. Cộng được theo cấp. Dòng chỉ có KH mới mà không có meeting vẫn hiện (các cột meeting = 0).', TIP_C_NEW),
    ('Cột Nhu cầu', 'Số nhu cầu của meeting Hoàn thành trong nhánh; cộng được theo cấp.', TIP_C_NC),
    ('Cột Giá trị dự kiến (VND)', 'Tổng giá trị đầu tư dự kiến của các nhu cầu ở cột Nhu cầu; cộng được theo cấp.', TIP_C_GT),
    ('Cấp Phòng ban, Bộ phận, Nhân viên', 'Theo hồ sơ hiện tại của NGƯỜI CHỦ TRÌ meeting (KH mới: người tạo). Phòng không chia bộ phận thì '
                                          'bỏ cấp Bộ phận; phòng có chia bộ phận thì nhân viên chưa gán vào nhóm “Không thuộc bộ phận” đứng '
                                          'cuối. Không xác định được → “Chưa xác định phòng ban”.', '—'),
    ('Cấp Thị trường, Khu vực kinh doanh', 'Theo tỉnh / khu vực kinh doanh ghi trên meeting (KH mới: theo khách hàng). Trống → “Chưa xác '
                                           'định thị trường”, “Chưa xác định khu vực” (đứng cuối các khu vực của tỉnh).', '—'),
    ('Thứ tự dòng', 'Trong mỗi cấp: nhiều bản ghi (meeting + KH mới) trước, bằng nhau theo tên A→Z; nhóm “Không thuộc bộ phận”, “Chưa xác '
                    'định khu vực” luôn cuối.', '—'),
    ('Ràng buộc khớp số', 'Khối tổng hợp = dòng TỔNG = tổng dòng cấp 1 (trừ Số lượng KH) = số dòng popup tương ứng (dev: plan 2174, hoàn '
                          'thành 1672, huỷ 502, quá hạn 486, có lý do 16, KH 1521, KH mới 157, nhu cầu 503 — popup trả đúng các số này).',
     '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Số ở ô Tổng meeting, cột Meeting kế hoạch (dòng TỔNG và mọi dòng)', 'Danh sách meeting (mục 2.5)',
     'Meeting nào nằm trong kế hoạch của thị trường / phòng ban / nhân viên này, họp lúc nào, với khách nào', 'Mọi meeting của nhánh; số dòng = số đã bấm'),
    ('Số ở ô Lập trước kỳ, Lập trong kỳ', 'Danh sách meeting (mục 2.5)',
     'Bao nhiêu kế hoạch tồn từ kỳ trước, bao nhiêu kế hoạch mới lập', 'Meeting của toàn báo cáo, lọc theo ngày tạo'),
    ('Số ở ô Meeting hoàn thành, cột Hoàn thành', 'Danh sách meeting (mục 2.5)',
     'Meeting nào đã họp xong, có biên bản, thu được nhu cầu gì', 'Meeting Hoàn thành của nhánh'),
    ('Số ở ô Meeting bị huỷ, số Quá hạn, số Có lý do, cột Huỷ', 'Meeting bị huỷ (mục 2.6)',
     'Kế hoạch nào không thực hiện, vì sao huỷ (quá hạn biên bản hay chủ động)', 'Meeting Huỷ (hoặc từng nguồn huỷ) kèm Lý do huỷ'),
    ('Số ở cột Số lượng KH', 'Khách hàng có meeting (mục 2.7)', 'Đã tiếp cận những khách nào, mỗi khách họp mấy lần',
     'Mỗi khách 1 dòng; số dòng = số khách khác nhau'),
    ('Số ở cột KH mới (kể cả dòng TỔNG)', 'Khách hàng mới (mục 2.8)', 'Ai tạo khách hàng mới nào trong kỳ', 'Khách hàng tạo trong kỳ của nhánh'),
    ('Số ở ô Nhu cầu thu thập được, cột Nhu cầu', 'Nhu cầu đầu tư (mục 2.9)', 'Thu được nhu cầu đầu tư gì, giá trị bao nhiêu, từ meeting nào',
     'Mỗi nhu cầu 1 dòng; tổng giá trị = cột Giá trị dự kiến'),
    ('Tên meeting trong popup 2.5, 2.6, 2.9', 'Panel chi tiết meeting (mục 2.10) — không phải popup, panel trượt bên phải',
     'Xem đủ thông tin meeting mà không rời báo cáo', 'Meeting đã bấm'),
    ('Số 0 ở mọi vị trí; cột Tỷ lệ HT, Giá trị dự kiến; dòng tóm tắt', 'Không mở gì', '—', 'Số xám / không gạch chân'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc',
       rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
       intro=dict(ten='Tìm kiếm và lọc báo cáo phát triển thị trường - khách hàng',
                  mota='Chọn kỳ báo cáo (8 lựa chọn, Tuỳ chọn thì tự chọn khoảng ngày), tiêu chí theo dõi (3 cách dựng cây) và thu hẹp theo '
                       'Thị trường, Khu vực kinh doanh, Khách hàng, Loại meeting, Trạng thái, Công ty – Phòng ban – Bộ phận – Nhân viên. Màn '
                       'không có ô tìm nhanh bằng chữ.',
                  tacnhan=TN, dieukien=DK,
                  chinh='1. Người dùng bấm Tìm kiếm nâng cao để mở khối ô lọc (mặc định thu gọn).\n'
                        '2. Người dùng chọn Kỳ báo cáo (Tuỳ chọn → chọn Từ ngày – Đến ngày ở ô Thời gian).\n'
                        '3. Người dùng chọn Tiêu chí theo dõi; hệ thống hiện / ẩn ô Thị trường, Khu vực kinh doanh, Khách hàng theo tiêu chí, '
                        'xoá giá trị ô bị ẩn, đưa Cấp xem về “Chỉ <cấp 1>”.\n'
                        '4. Người dùng chọn các ô lọc khác; mỗi lần đổi 1 ô chọn trong khối lọc chính hệ thống về trang 1 và nạp lại ngay.\n'
                        '5. Với khối Công ty – Phòng ban – Bộ phận – Nhân viên, người dùng chọn xong bấm Tìm kiếm để nạp lại.\n'
                        '6. Hệ thống hiển thị báo cáo theo bộ lọc mới.',
                  phu='• Đổi Thị trường → bỏ Khu vực kinh doanh không thuộc tỉnh mới (giữ “Chưa xác định khu vực”).\n'
                      '• Đổi Kỳ từ Tuỳ chọn sang kỳ khác → xoá khoảng ngày, ẩn ô Thời gian.\n'
                      '• Tuỳ chọn chưa chọn ngày → máy chủ dùng tháng hiện tại; Từ ngày sau Đến ngày → hệ thống tự đảo 2 ngày.\n'
                      '• Bấm Xóa lọc → về Tháng này + tiêu chí Thị trường, bỏ mọi ô khác, Cấp xem về mức 1, nạp lại.\n'
                      '• Không có kết quả → ' + M_EMPTY + '\n'
                      '• Tải lại trang (F5) / vào lại màn → bộ lọc về mặc định (không ghi nhớ bộ lọc).',
                  dacbiet='Mỗi ô 1 giá trị; nhiều ô = thoả đồng thời. Ô Loại meeting, Trạng thái chỉ áp cho meeting, không áp cho KH mới.'),
       layout=dict(menu=MENU + ' => Tìm kiếm nâng cao', shot=shot('03_filter'),
                   shot_caption='Khối Bộ lọc báo cáo phát triển thị trường - khách hàng đang mở (tiêu chí Thị trường)',
                   extra=[(shot('03d_filter_custom'), 'Kỳ Tuỳ chọn 01/11/2026 – 30/11/2026: ô Thời gian hiện, dòng tóm tắt theo khoảng ngày'),
                          (shot('03b_criteria_cus'), 'Tiêu chí Khách hàng ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên (1.629 dòng khách hàng)'),
                          (shot('03c_criteria_dp'), 'Tiêu chí Phòng ban ▸ Bộ phận ▸ Nhân viên ▸ Thị trường ▸ Khu vực kinh doanh'),
                          (shot('03e_empty'), 'Kỳ không có meeting: khối tổng hợp toàn 0, bảng “Không có meeting nào khớp bộ lọc.”')]),
       ui=[('Tiêu đề khối', 'Label', 'Hiển thị', '–', '–', '“Bộ lọc báo cáo phát triển thị trường - khách hàng”', '- Kèm biểu tượng phễu'),
           ('Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Mở / thu gọn khối ô lọc', '- Khi mở nhãn là “Ẩn tìm kiếm nâng cao”', '- Mặc định thu gọn']),
           ('Kỳ báo cáo', 'Dropdown', 'Enable', '8 giá trị', 'Có', 'Tháng này',
            ['- Mặc định: Tháng này', '- Lựa chọn: Ngày hôm nay, Tuần này, Tuần tiếp theo, Tháng này, Tháng tiếp theo, Quý này, Năm nay, Tuỳ chọn',
             '- Không có nút × bỏ chọn', '- Đổi → nạp lại']),
           ('Tiêu chí theo dõi', 'Dropdown', 'Enable', '3 giá trị', 'Có', 'Thị trường ▸ …',
            ['- Mặc định: Thị trường ▸ Khu vực kinh doanh ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên',
             '- Khách hàng ▸ Phòng ban ▸ Bộ phận ▸ Nhân viên', '- Phòng ban ▸ Bộ phận ▸ Nhân viên ▸ Thị trường ▸ Khu vực kinh doanh',
             '- Không có nút × bỏ chọn', '- Đổi → dựng lại cây, Cấp xem về mức 1']),
           ('Thời gian', 'Datepicker', 'Enable', 'dd/mm/yyyy – dd/mm/yyyy', 'Không', 'Trống',
            ['- 1 ô khoảng ngày, chỉ hiện khi Kỳ = Tuỳ chọn', '- Bỏ trống → tháng hiện tại']),
           ('Thị trường', 'Dropdown', 'Enable', 'Danh mục tỉnh / thành', 'Không', 'Trống',
            ['- Chỉ hiện ở tiêu chí Thị trường, Phòng kinh doanh', '- Chọn 1, có nút × bỏ chọn']),
           ('Khu vực kinh doanh', 'Dropdown', 'Enable', 'Khu vực của tỉnh đang chọn', 'Không', 'Trống',
            ['- Hiện cùng ô Thị trường', '- Chưa chọn tỉnh: mọi khu vực', '- Luôn có “Chưa xác định khu vực”', '- Hiện cả khu vực đã khoá (🔒)']),
           ('Khách hàng', 'Dropdown', 'Enable', 'Danh sách khách hàng', 'Không', 'Trống',
            ['- Chỉ hiện ở tiêu chí Khách hàng, rộng gấp đôi ô khác']),
           ('Loại meeting', 'Dropdown', 'Enable', 'Danh mục loại meeting', 'Không', 'Trống', ['- Chọn 1', '- Không áp cho KH mới']),
           ('Trạng thái', 'Dropdown', 'Enable', '4 giá trị', 'Không', 'Trống',
            ['- Lựa chọn: Lên lịch, Chốt lịch, Hoàn thành, Hủy', '- Không áp cho KH mới']),
           ('Công ty', 'Dropdown', 'Enable', 'Danh sách công ty', 'Không', 'Trống', ['- Chỉ hiện với mức Tổng công ty', '- Công tắc 🔒 hiện công ty đã khoá']),
           ('Phòng ban', 'Dropdown', 'Enable', 'Theo công ty', 'Không', 'Trống', ['- Hiện với mọi mức quyền', '- Lọc theo phòng ban hồ sơ người chủ trì']),
           ('Bộ phận', 'Dropdown', 'Enable', 'Theo phòng ban', 'Không', 'Trống', ['- Hiện với mọi mức quyền']),
           ('Nhân viên', 'Dropdown', 'Enable', 'Theo phòng ban, bộ phận', 'Không', 'Trống',
            ['- Lọc theo người chủ trì (KH mới: người tạo)', '- Công tắc 🔒 hiện nhân viên đã nghỉ']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Về trang 1, nạp lại theo mọi ô đang chọn']),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Về mặc định, Cấp xem mức 1, nạp lại', '- Không hỏi xác nhận']),
           ('Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở cửa sổ Cài đặt bộ lọc (mục 2.3).'),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_EMPTY)],
       ev=[('Đổi một ô chọn của khối lọc chính', 'Change',
            'Before:\n– Áp cho Kỳ báo cáo, Tiêu chí, Thời gian, Thị trường, Khu vực kinh doanh, Khách hàng, Loại meeting, Trạng thái.\n'
            '– Đổi Kỳ khác Tuỳ chọn → xoá Từ ngày / Đến ngày; đổi Thị trường → bỏ khu vực không thuộc tỉnh.\n'
            'During:\n– Về trang 1, lấy lại báo cáo theo bộ lọc.\n' + ERR + '\nAfter:\n– Hiển thị báo cáo mới; lỗi → ' + M_LOADERR + '.'),
           ('Đổi Tiêu chí theo dõi', 'Change',
            'Before:\n– Ô bị ẩn theo tiêu chí mới (Thị trường / Khu vực hoặc Khách hàng) → xoá giá trị để không lọc ngầm.\n'
            'During:\n– Cấp xem về mức 1; dựng lại cây.\nAfter:\n– Bảng mới, nhãn dòng TỔNG và đơn vị phân trang đổi theo tiêu chí.'),
           ('Chọn ô Công ty, Phòng ban, Bộ phận hoặc Nhân viên', 'Change',
            'Before:\n– Chọn cấp trên thì danh sách cấp dưới lọc theo.\nDuring:\n– Ghi nhận giá trị, CHƯA nạp lại báo cáo.\n'
            'After:\n– Bấm Tìm kiếm để áp dụng.'),
           ('Bấm Tìm kiếm', 'Click',
            'Before:\n– Không có ô bắt buộc.\nDuring:\n– Về trang 1, lấy lại báo cáo.\n' + ERR + '\nAfter:\n– Hiển thị báo cáo mới.'),
           ('Bấm Xóa lọc', 'Click',
            'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đặt lại Tháng này, tiêu chí Thị trường, các ô khác trống, Cấp xem mức 1.\n'
            'After:\n– Nạp lại trang 1.'),
           ('Bấm Tìm kiếm nâng cao hoặc Ẩn tìm kiếm nâng cao', 'Click',
            'Before:\n– Khối đang thu gọn / mở.\nDuring:\n– Đổi trạng thái khối.\nAfter:\n– Giá trị đã chọn vẫn áp dụng.')])
d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k)
d.p('Bảng dưới giải thích cách hệ thống áp từng ô lọc lên tập meeting và tập KH mới (mục 2.1.5).')
d.data_table([
    ('Kỳ báo cáo', 'Xét NGÀY HỌP (ngày bắt đầu meeting). Ngày hôm nay; Tuần này / Tuần tiếp theo: thứ Hai → Chủ nhật; Tháng này / Tháng tiếp '
                   'theo: ngày 1 → cuối tháng; Quý này; Năm nay: 01/01 → 31/12; Tuỳ chọn: Từ ngày → Đến ngày. KH mới xét NGÀY TẠO khách hàng '
                   'trong cùng khoảng. Kỳ tương lai: Hoàn thành / Huỷ / Nhu cầu thường = 0.', '—'),
    ('Tiêu chí theo dõi', 'Không lọc dữ liệu, chỉ đổi cấp của cây; dòng TỔNG và khối tổng hợp không đổi khi đổi tiêu chí (dev: 3 tiêu chí đều '
                          '2174 meeting).', '—'),
    ('Thị trường, Khu vực kinh doanh', 'Meeting: tỉnh / khu vực ghi trên meeting; KH mới: tỉnh / khu vực của khách hàng. “Chưa xác định khu '
                                       'vực” = không có khu vực.', '—'),
    ('Khách hàng', 'Meeting của khách hàng đó + khách hàng đó nếu tạo trong kỳ.', '—'),
    ('Loại meeting, Trạng thái', 'Chỉ lọc meeting; KH mới giữ nguyên.', '—'),
    ('Công ty', 'Meeting: công ty ghi trên meeting; KH mới: công ty của người tạo.', '—'),
    ('Phòng ban, Bộ phận, Nhân viên', 'Theo hồ sơ NGƯỜI CHỦ TRÌ meeting (Nhân viên = người chủ trì); KH mới theo NGƯỜI TẠO.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Kịch bản tìm kiếm, Bộ lọc.', 'search'),
   intro=dict(ten='Cài đặt các ô lọc hiển thị',
              mota='Chọn ô lọc nào hiện trong khối Bộ lọc và thứ tự của chúng; cấu hình lưu theo từng người dùng, cho riêng màn này.',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm Cài đặt bộ lọc.\n2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê các ô lọc kèm ô tích.\n'
                    '3. Người dùng tích / bỏ tích, kéo để đổi thứ tự.\n4. Người dùng bấm Lưu.\n'
                    '5. Hệ thống lưu cấu hình theo người dùng, đóng cửa sổ, khối lọc hiển thị theo cấu hình.',
              phu='• Bấm Khôi phục mặc định → hiện lại mọi ô theo thứ tự gốc.\n• Bấm Đóng / (x) → không lưu thay đổi.\n'
                  '• Ô lọc bị ẩn không còn hiện nhưng giá trị đang chọn (nếu có) vẫn áp dụng cho tới khi Xóa lọc.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('04_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Cài đặt bộ lọc”', '- Kèm nút (x)'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách ô lọc', 'Checkbox', 'Enable', '7 ô', 'Không', 'Theo cấu hình đã lưu',
        ['- Kỳ báo cáo, Tiêu chí theo dõi, Thị trường, Khu vực kinh doanh, Loại meeting, Trạng thái, Công ty – Phòng ban – Bộ phận',
         '- Ô Thời gian, Khách hàng hiện theo kỳ / tiêu chí, không có trong danh sách khi đang ẩn', '- Kéo thả để đổi thứ tự']),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Lưu cấu hình, đóng cửa sổ'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đặt lại tích + thứ tự gốc'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không lưu'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- Lỗi lưu theo quy tắc thông báo chung')],
   ev=[('Bấm Cài đặt bộ lọc', 'Click', 'Before:\n– Không cần quyền riêng.\nDuring:\n– Nạp cấu hình đã lưu.\nAfter:\n– Mở cửa sổ.'),
       ('Tích hoặc bỏ tích ô lọc', 'Change', 'Before:\n– Ô trong danh sách.\nDuring:\n– Ghi tạm lựa chọn.\nAfter:\n– Chưa áp cho tới khi Lưu.'),
       ('Kéo thả ô lọc', 'Drag', 'Before:\n– Giữ chuột trên dòng.\nDuring:\n– Đổi vị trí.\nAfter:\n– Thứ tự mới chờ Lưu.'),
       ('Bấm Lưu', 'Click', 'Before:\n– Có ít nhất 1 ô được tích.\nDuring:\n– Lưu cấu hình theo người dùng và màn.\n' + ERR +
        '\nAfter:\n– Đóng cửa sổ, khối lọc theo cấu hình mới.'),
       ('Bấm Khôi phục mặc định', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đặt lại cấu hình gốc.\nAfter:\n– Danh sách hiển thị mặc định.'),
       ('Bấm Đóng hoặc (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ.')])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp xem và bung / thu gọn dòng',
   rule=('- Màn Danh sách.', 'list'),
   intro=dict(ten='Chọn cấp bung sẵn của bảng chi tiết báo cáo',
              mota='Ô chọn trong tiêu đề cột Nội dung theo dõi quyết định bảng bung sẵn tới cấp nào; mũi tên › ở từng dòng cho bung / thu '
                   'gọn riêng nhánh đó. Chỉ đổi cách hiển thị, không lấy lại dữ liệu.',
              tacnhan=TN, dieukien=DK + '\n4. Bảng đang có ít nhất 1 dòng.',
              chinh='1. Người dùng mở ô Cấp xem.\n2. Hệ thống liệt kê các mức theo tiêu chí, vd “Chỉ Thị trường”, “Đến Khu vực kinh doanh”, '
                    '“Đến Phòng ban”, “Đến Bộ phận”, “Tất cả cấp (đến Nhân viên)”.\n3. Người dùng chọn 1 mức.\n'
                    '4. Hệ thống bung mọi dòng tới đúng cấp đã chọn (tính theo TÊN cấp, cấp Bộ phận bị bỏ ở phòng không chia bộ phận).\n'
                    '5. Người dùng bấm mũi tên › của 1 dòng để bung / thu gọn riêng dòng đó.',
              phu='• Đổi trang / đổi bộ lọc → bảng bung lại theo mức đang chọn.\n• Đổi tiêu chí / Xóa lọc → mức về “Chỉ <cấp 1>”.\n'
                  '• Dòng không có cấp con → không có mũi tên.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cấp xem', shot=shot('02_level_all'),
               shot_caption='Cấp xem “Tất cả cấp (đến Nhân viên)”: STT 1, 1.1, 1.1.1, 1.1.1.1',
               note='Thao tác ngay trên bảng của màn báo cáo theo đường dẫn ở trên.'),
   ui=[('Ô Cấp xem', 'Dropdown', 'Enable', 'Theo số cấp của tiêu chí', 'Không', 'Chỉ <cấp 1>',
        ['- Mặc định: “Chỉ Thị trường” (tiêu chí Thị trường)', '- Mức giữa: “Đến <tên cấp>”', '- Mức cuối: “Tất cả cấp (đến <cấp cuối>)”',
         '- Rê chuột: “Chọn cấp muốn bung sẵn trong bảng”', '- Không có nút × bỏ chọn']),
       ('Mũi tên › trên dòng', 'Icon Button', 'Enable', '–', '–', 'Hiển thị',
        ['- Chỉ ở dòng có cấp con', '- Bấm → bung / thu gọn, mũi tên xoay xuống khi đang mở']),
       ('Dòng theo cấp', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- Thụt lề + vạch màu bên trái theo cấp', '- Dòng cha đang mở nền đậm hơn', '- STT nối chuỗi 1 › 1.1 › 1.1.1'])],
   ev=[('Chọn mức ở ô Cấp xem', 'Change', 'Before:\n– Bảng có dữ liệu.\nDuring:\n– Tính lại tập dòng bung theo tên cấp, không gọi máy chủ.\n'
        'After:\n– Bảng hiển thị tới cấp đã chọn.'),
       ('Bấm mũi tên › trên dòng', 'Click', 'Before:\n– Dòng có cấp con.\nDuring:\n– Thêm / bỏ dòng khỏi tập đang mở.\n'
        'After:\n– Hiện / ẩn các dòng con trực tiếp.'),
       ('Đổi trang, đổi bộ lọc hoặc tiêu chí', 'System', 'Before:\n– Có dữ liệu mới.\nDuring:\n– Áp lại mức đang chọn (đổi tiêu chí → mức 1).\n'
        'After:\n– Bảng bung theo mức.')])

# ------------------------------------------------------------ 2.5 → 2.9 popup danh sách chi tiết
DRILL_EV_TAIL = [
    ('Gõ ô tìm trong popup', 'Change',
     'Before:\n– Tìm theo tên meeting, khách hàng, nhân viên, nhu cầu (không phân biệt hoa thường).\nDuring:\n– Chờ 0,3 giây sau lần gõ cuối, '
     'về trang 1, lấy lại ở máy chủ.\nAfter:\n– Bảng + dòng “x / y” cập nhật; hiện nút Xoá lọc.'),
    ('Chọn ô lọc riêng của popup hoặc bấm 1 chip phân bổ', 'Change',
     'Before:\n– Tuỳ chọn ô lọc lấy từ chính tập gốc của popup.\nDuring:\n– Bấm chip = bật / tắt ô lọc cùng chiều; về trang 1, lấy lại.\n'
     + ERR + '\nAfter:\n– Bảng, khối tổng hợp popup, dòng “x / y” theo tập đã lọc; lỗi → ' + M_DRILLERR + '.'),
    ('Bấm Xoá lọc trong popup', 'Click', 'Before:\n– Có ít nhất 1 điều kiện.\nDuring:\n– Bỏ ô tìm + mọi ô lọc riêng.\nAfter:\n– Về tập gốc, trang 1.'),
    ('Bấm tiêu đề cột sắp xếp được', 'Click',
     'Before:\n– Cùng cột → đảo chiều; cột khác → tăng dần.\nDuring:\n– Sắp ở máy chủ, trùng giá trị sắp thêm theo mã.\nAfter:\n– Về trang 1, mũi tên chỉ chiều.'),
    ('Đổi trang hoặc Số dòng/trang của popup', 'Click',
     'Before:\n– Giữ ô tìm, ô lọc, cột sắp.\nDuring:\n– Lấy trang mới (20 / 50 / 100 dòng).\nAfter:\n– Bảng cuộn về đầu.'),
    ('Bấm Phóng to toàn màn hình hoặc Thu nhỏ popup', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Đổi cỡ popup.\nAfter:\n– Bảng giãn theo.'),
    ('Bấm In danh sách', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Gửi tập đang xem + bộ cột đang hiện.\nAfter:\n– Mở cửa sổ Chọn cột in (mục 2.13).'),
    ('Bấm Xuất Excel danh sách', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Gửi tập đang xem + bộ cột.\nAfter:\n– Tải file (mục 2.14).'),
    ('Bấm Đóng, (x) hoặc click ra ngoài cửa sổ', 'Click',
     'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không đổi báo cáo.\nAfter:\n– Đóng popup; mở lại = trạng thái đầu (bỏ lọc, trang 1, sắp mặc định).'),
]


def drill_ui(unit, cols, sum_rows, extra_filters=None):
    rows = [
        ('Dải tiêu đề', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
         ['- “Bạn đang xem <danh sách theo chỉ tiêu> <đối tượng>”, vd “… trên toàn bộ báo cáo” (dòng TỔNG / khối tổng hợp) hoặc “… tại thị '
          'trường: Thành phố Hà Nội”', '- Dòng phụ: “Thuộc: <các cấp cha>” (khi bấm từ cấp 2 trở xuống) + “<số dòng gốc> ' + unit + '”']),
        ('Nút Phóng to toàn màn hình', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đổi giữa phóng to / thu nhỏ'),
        ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup'),
        ('Ô tìm', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống',
         ['- Gợi ý “Tìm trong <số dòng gốc> ' + unit + '…”', '- Tìm theo tên meeting, khách hàng, nhân viên, nhu cầu']),
        ('Các ô lọc riêng', 'Dropdown', 'Enable', 'Giá trị có trong tập gốc', 'Không', 'Trống',
         ['- Thị trường, Khu vực kinh doanh, Khách hàng, Phòng ban, Bộ phận, Nhân viên chủ trì' + (extra_filters or ', Loại meeting, Trạng thái'),
          '- Gợi ý dạng “Thị trường: tất cả”', '- Ẩn ô của cấp đã cố định bởi dòng đã bấm; cố định Khách hàng thì ẩn cả Thị trường, Khu vực',
          '- Ô Bộ phận chỉ hiện khi có dòng thuộc bộ phận']),
        ('Nút Xoá lọc', 'Button', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Chỉ hiện khi có ô tìm / ô lọc'),
        ('Dòng đếm “x / y ' + unit + '”', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu', ['- x: số dòng sau lọc popup', '- y: số dòng gốc = số đã bấm']),
    ] + sum_rows + cols + [
        ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- “Không có ' + unit + ' nào khớp bộ lọc.”', '- Đang tải: “Đang tải…”']),
        ('Phân trang popup', 'Pagination', 'Enable', '20, 50, 100', 'Không', '20', ['- “Hiển thị a–b / N ' + unit + '”', '- Mặc định 20 dòng']),
        ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở Chọn cột in (mục 2.13)'),
        ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải file (mục 2.14)'),
        ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup'),
        ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_DRILLERR),
    ]
    return rows


SUM_MEETING = [
    ('Nút Xem tổng hợp', 'Button', 'Enable', '–', '–', 'Thu gọn',
     ['- Dòng “Tổng hợp danh sách đang xem”', '- Mặc định thu gọn; bấm → “Thu gọn” và hiện 3 ô KPI + chip']),
    ('Ô Tỷ lệ hoàn thành meeting', 'Label', 'Read-only', '0.0% – 100.0%', '–', 'Theo dữ liệu',
     ['- “<x>%” + “<a> / <b>” + thanh tỷ lệ', '- Icon ⓘ: “' + TIP_K_HT + '”']),
    ('Ô KH mới tạo trong kỳ', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu',
     ['- Số KH mới của nhánh đã bấm (không đổi khi lọc popup)', '- Icon ⓘ: “' + TIP_K_NEW + '”']),
    ('Ô Tỷ lệ meeting huỷ', 'Label', 'Read-only', '0.0% – 100.0%', '–', 'Theo dữ liệu', ['- “<x>%” + “<a> / <b>”', '- Icon ⓘ: “' + TIP_K_HUY + '”']),
    ('Chip Phân bổ theo cơ cấu', 'Button', 'Enable', '≤ 12 chip mỗi nhóm', '–', 'Theo dữ liệu',
     ['- Nhóm Thị trường, Khu vực KD, Phòng ban (nhóm của ô lọc đang ẩn thì không có)', '- Mỗi chip: tên + số + %',
      '- Bấm chip → lọc theo chip; bấm lại → bỏ lọc']),
]

COL_NAME = ('Cột Tên meeting', 'Link', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Bấm tên → panel chi tiết meeting (mục 2.10)', '- Chip “KH mới” khi khách hàng tạo trong kỳ (nếu cột Khách hàng bị ẩn)'])
COL_DATE = ('Cột Thời gian meeting', 'Label', 'Read-only', 'dd/mm/yyyy hh:mm', '–', 'Theo dữ liệu',
            ['- “Từ → Đến”, cùng ngày thì vế sau chỉ giờ (vd “23/05/2026 10:00 → 11:00”)', '- Sắp xếp được'])
COL_CREATED = ('Cột Ngày tạo meeting', 'Label', 'Read-only', 'dd/mm/yyyy', '–', 'Theo dữ liệu', '- Sắp xếp được')
COL_TYPE = ('Cột Loại meeting', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Trống: “—”')
COL_CUS = ('Cột Khách hàng', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
           ['- Chip “KH mới” khi khách hàng tạo trong kỳ', '- Ẩn khi dòng đã bấm là 1 khách hàng'])
COL_DIMS = [
    ('Cột Thị trường', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Ẩn khi cấp Thị trường đã cố định'),
    ('Cột Khu vực kinh doanh', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Ẩn khi cấp đã cố định'),
    ('Cột Phòng ban', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Theo hồ sơ người chủ trì', '- Sắp xếp được']),
    ('Cột Bộ phận', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Ẩn khi không dòng nào có bộ phận', '- Trống: “—”']),
    ('Cột Nhân viên chủ trì', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Sắp xếp được'),
]


def purpose(q, why, match, next_):
    return [q, why, match, next_]


k = fr(5, 'Popup Danh sách meeting',
       rule=('- Màn Xem chi tiết và Báo cáo.', 'detail'),
       intro=dict(ten='Xem danh sách meeting đằng sau con số',
                  mota='Mở khi bấm số Meeting kế hoạch, Hoàn thành, Lập trước kỳ, Lập trong kỳ: liệt kê từng meeting tạo nên con số, có ô tìm, '
                       'ô lọc riêng, khối tổng hợp (tỷ lệ hoàn thành / huỷ, KH mới, chip phân bổ), sắp xếp, phân trang ở máy chủ, In / Xuất '
                       'Excel danh sách.',
                  tacnhan=TN, dieukien=DK + '\n4. Con số đã bấm khác 0.',
                  chinh='1. Người dùng bấm 1 con số (mục 2.1.6).\n2. Hệ thống mở popup, lấy trang 1 (20 dòng, sắp theo Thời gian meeting tăng dần) '
                        'của tập meeting thuộc dòng + chỉ tiêu + bộ lọc báo cáo.\n3. Hệ thống hiển thị dải tiêu đề, ô lọc, bảng, phân trang.\n'
                        '4. Người dùng tìm / lọc / sắp / lật trang; bấm tên meeting để xem chi tiết (mục 2.10).\n5. Người dùng bấm Đóng.',
                  phu='• Bấm Xem tổng hợp → hiện 3 ô KPI + chip; Thu gọn → ẩn.\n• Không có dòng khớp → “Không có meeting nào khớp bộ lọc.”\n'
                      '• Lỗi tải → ' + M_DRILLERR + '.\n• Bấm Đóng / (x) / click ra ngoài → đóng; mở lại là trạng thái đầu.',
                  dacbiet='Lọc / sắp / phân trang ở máy chủ, tối đa 200 dòng / lần.'),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('05_drill_plan'),
                   shot_caption='Popup danh sách meeting kế hoạch trong kỳ trên toàn bộ báo cáo — 2174 meeting',
                   note='Popup mở ngay trên màn báo cáo khi bấm số, theo đường dẫn ở trên.',
                   extra=[(shot('05b_drill_summary'), 'Bấm Xem tổng hợp: 3 ô KPI (76.9%, 157 KH mới, 23.1%) + chip phân bổ'),
                          (shot('05d_drill_row'), 'Bấm số 698 dòng Thành phố Hà Nội: ẩn cột / ô lọc Thị trường')]),
       ui=drill_ui('meeting', [COL_NAME, COL_DATE, COL_CREATED, COL_TYPE,
                               ('Cột Trạng thái', 'Badge', 'Read-only', '4 giá trị', '–', 'Theo dữ liệu',
                                ['- Lên lịch, Chốt lịch, Hoàn thành, Hủy, màu do hệ thống quy định']), COL_CUS] + COL_DIMS + [
           ('Cột Nhu cầu đầu tư ghi nhận', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Tên các nhu cầu của biên bản, cách nhau dấu phẩy', '- Trống: “—”']),
           ('Cột Giá trị dự kiến (VND)', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu', ['- Tổng giá trị nhu cầu của meeting', '- Trống: “—”'])],
           SUM_MEETING),
       ev=[('Mở popup', 'System', 'Before:\n– Ghi nhận dòng, chỉ tiêu, bộ lọc báo cáo.\nDuring:\n– Lấy trang 1 + tổng hợp + tuỳ chọn ô lọc.\n' + ERR +
            '\nAfter:\n– Hiển thị; lỗi → ' + M_DRILLERR + '.'),
           ('Bấm Xem tổng hợp hoặc Thu gọn', 'Click', 'Before:\n– Popup có khối tổng hợp.\nDuring:\n– Ẩn / hiện.\nAfter:\n– Không gọi lại dữ liệu.'),
           ('Bấm tên meeting', 'Click', 'Before:\n– Meeting có trong phạm vi báo cáo.\nDuring:\n– Mở panel chi tiết.\nAfter:\n– Panel nằm trên popup (mục 2.10).')]
       + DRILL_EV_TAIL)
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets(purpose(
    'Trả lời câu hỏi: con số meeting này (vd 698 meeting của Thành phố Hà Nội) gồm những meeting nào, họp lúc nào, loại gì, trạng thái gì, với '
    'khách nào, ai chủ trì, thu được nhu cầu gì.',
    'Là popup để giữ nguyên bảng báo cáo, bộ lọc, trang và cấp đang bung; danh sách có thể hàng nghìn dòng nên không bung trong bảng.',
    'Ràng buộc khớp số: số dòng gốc (y ở “x / y”) = con số đã bấm; cùng phạm vi quyền + bộ lọc báo cáo (dev: 2174, 1672, 0, 2174; dòng Hà Nội 698).',
    'Người dùng làm tiếp: tìm, lọc, bấm chip, sắp xếp, mở chi tiết meeting, In / Xuất Excel danh sách. Mỗi lần mở là trạng thái đầu.'))
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô Tổng meeting; cột Meeting kế hoạch', 'Mọi meeting của nhánh', 'Bạn đang xem danh sách meeting kế hoạch trong kỳ <đối tượng>',
     'Ẩn ô / cột của cấp đã cố định'),
    ('Ô Meeting hoàn thành; cột Hoàn thành', 'Meeting Hoàn thành', 'Bạn đang xem danh sách meeting hoàn thành trong kỳ <đối tượng>',
     'Ẩn ô Trạng thái (giữ cột)'),
    ('Ô Lập trước kỳ', 'Meeting tạo trước ngày đầu kỳ', 'Bạn đang xem danh sách meeting lập trước kỳ trên toàn bộ báo cáo', 'Không ẩn thêm'),
    ('Ô Lập trong kỳ', 'Meeting tạo từ ngày đầu kỳ', 'Bạn đang xem danh sách meeting lập trong kỳ trên toàn bộ báo cáo', 'Không ẩn thêm'),
])

k = fr(6, 'Popup Meeting bị huỷ',
       rule=('- Màn Xem chi tiết và Báo cáo.', 'detail'),
       intro=dict(ten='Xem danh sách meeting bị huỷ kèm lý do huỷ',
                  mota='Mở khi bấm số Meeting bị huỷ, số Quá hạn, số Có lý do hoặc cột Huỷ: liệt kê meeting Huỷ, Ngày tạo đứng trước Thời gian '
                       'meeting, thêm cột Lý do huỷ (danh mục + ghi chú), bỏ cột Trạng thái và 2 cột nhu cầu.',
                  tacnhan=TN, dieukien=DK + '\n4. Con số đã bấm khác 0.',
                  chinh='1. Người dùng bấm số huỷ.\n2. Hệ thống lấy meeting Huỷ của nhánh (hoặc chỉ huỷ tự động / chỉ huỷ có lý do).\n'
                        '3. Hệ thống hiển thị popup trang 1, sắp theo Thời gian meeting tăng dần.\n4. Người dùng tìm / lọc / sắp / mở meeting / In / Xuất.',
                  phu='• Lý do không chọn từ danh mục → “—”; có ghi chú → dòng 2.\n• Không có dòng khớp → “Không có meeting nào khớp bộ lọc.”\n'
                      '• Bấm Đóng / (x) / click ra ngoài → đóng.',
                  dacbiet=None),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('06_drill_cancel'),
                   shot_caption='Popup danh sách meeting bị huỷ trong kỳ — 502 meeting',
                   note='Popup mở ngay trên màn báo cáo khi bấm số huỷ.',
                   extra=[(shot('06b_drill_cancel_auto'), 'Bấm số Quá hạn: 486 meeting huỷ tự động, lý do “Tự động hủy: quá hạn nhập biên bản cuộc họp.”')]),
       ui=drill_ui('meeting', [COL_NAME, COL_CREATED, COL_DATE,
                               ('Cột Lý do huỷ', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu',
                                ['- Dòng 1: lý do trong danh mục Lý do hủy cuộc họp (trống “—”)', '- Dòng 2: ghi chú nhập tay khi huỷ']),
                               COL_TYPE, COL_CUS] + COL_DIMS, SUM_MEETING, ', Loại meeting (không có ô Trạng thái)'),
       ev=[('Mở popup', 'System', 'Before:\n– Chỉ tiêu huỷ / quá hạn / có lý do.\nDuring:\n– Lấy meeting Huỷ tương ứng.\n' + ERR +
            '\nAfter:\n– Hiển thị; lỗi → ' + M_DRILLERR + '.'),
           ('Bấm tên meeting', 'Click', 'Before:\n– Có trong phạm vi.\nDuring:\n– Mở panel.\nAfter:\n– Panel chi tiết (mục 2.10).')] + DRILL_EV_TAIL)
d.p('2.6.%d Mục đích thiết kế popup' % k)
d.bullets(purpose(
    'Trả lời: phần kế hoạch không thực hiện được là những meeting nào, huỷ vì quá hạn nhập biên bản hay chủ động huỷ, lý do gì.',
    'Popup giữ ngữ cảnh báo cáo; bộ cột riêng (Lý do huỷ) nên tách khỏi popup Danh sách meeting.',
    'Khớp số: tổng = số huỷ; Quá hạn + Có lý do = Meeting bị huỷ (dev 486 + 16 = 502).',
    'Làm tiếp: lọc, mở chi tiết meeting, In / Xuất Excel danh sách.'))
k += 1
d.p('2.6.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô Meeting bị huỷ; cột Huỷ', 'Mọi meeting Huỷ của nhánh', 'Bạn đang xem danh sách meeting bị huỷ trong kỳ <đối tượng>', 'Không có ô Trạng thái'),
    ('Số Quá hạn', 'Meeting hệ thống tự huỷ vì quá hạn biên bản', 'Bạn đang xem danh sách meeting bị huỷ tự động do quá hạn trong kỳ trên toàn bộ báo cáo',
     'Không có ô Trạng thái'),
    ('Số Có lý do', 'Meeting Huỷ còn lại', 'Bạn đang xem danh sách meeting huỷ có lý do trong kỳ trên toàn bộ báo cáo', 'Không có ô Trạng thái'),
])

k = fr(7, 'Popup Khách hàng có meeting',
       rule=('- Màn Xem chi tiết và Báo cáo.', 'detail'),
       intro=dict(ten='Xem danh sách khách hàng có meeting trong kỳ',
                  mota='Mở khi bấm cột Số lượng KH: mỗi khách hàng 1 dòng kèm số meeting, số hoàn thành, số huỷ, lần họp gần nhất; khách họp với '
                       'nhiều phòng / nhân viên thì gộp tên. Không có khối tổng hợp KPI.',
                  tacnhan=TN, dieukien=DK + '\n4. Con số đã bấm khác 0.',
                  chinh='1. Người dùng bấm số ở cột Số lượng KH.\n2. Hệ thống lấy meeting của nhánh, áp ô lọc popup trên MEETING rồi gom theo khách.\n'
                        '3. Hệ thống hiển thị trang 1, khách họp nhiều nhất lên đầu.\n4. Người dùng tìm / lọc / sắp / In / Xuất.',
                  phu='• Lọc Loại meeting / Trạng thái / Nhân viên → số meeting của khách đếm lại theo meeting còn lại.\n'
                      '• Không có dòng khớp → “Không có khách hàng nào khớp bộ lọc.”\n• Bấm Đóng / (x) / click ra ngoài → đóng.',
                  dacbiet=None),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('07_drill_customers'),
                   shot_caption='Popup danh sách khách hàng có meeting trong kỳ — 1521 khách hàng',
                   note='Popup mở ngay trên màn báo cáo khi bấm số Số lượng KH.'),
       ui=drill_ui('khách hàng', [
           ('Cột Khách hàng', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Tối đa 2 dòng chữ', '- Chip “KH mới” khi tạo trong kỳ']),
           ('Cột Thị trường', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Theo meeting gần nhất của khách'),
           ('Cột Khu vực kinh doanh', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Theo meeting gần nhất'),
           ('Cột Phòng ban', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Gộp nhiều tên, cách nhau dấu phẩy', '- Sắp xếp được']),
           ('Cột Bộ phận', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Gộp nhiều tên; ẩn khi không có bộ phận'),
           ('Cột Nhân viên chủ trì', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Gộp nhiều tên', '- Sắp xếp được']),
           ('Cột Số meeting', 'Label', 'Read-only', '≥ 1', '–', 'Theo dữ liệu', ['- Số meeting của khách trong tập', '- Sắp xếp được, mặc định giảm dần']),
           ('Cột Hoàn thành', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu', '- Số meeting Hoàn thành của khách'),
           ('Cột Huỷ', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu', '- Số meeting Huỷ của khách'),
           ('Cột Lần họp gần nhất', 'Label', 'Read-only', 'dd/mm/yyyy', '–', 'Theo dữ liệu', ['- Ngày họp mới nhất', '- Sắp xếp được'])],
           [('Chip Phân bổ theo cơ cấu', 'Button', 'Enable', '≤ 12 chip mỗi nhóm', '–', 'Theo dữ liệu',
             ['- Không có nút Xem tổng hợp, không có KPI', '- Đếm số khách khác nhau; khách ở 2 phòng có mặt ở cả 2 chip nên tổng % có thể > 100'])]),
       ev=[('Mở popup', 'System', 'Before:\n– Chỉ tiêu Số lượng KH.\nDuring:\n– Lọc meeting rồi gom theo khách, sắp Số meeting giảm dần.\n' + ERR +
            '\nAfter:\n– Hiển thị; lỗi → ' + M_DRILLERR + '.')] + DRILL_EV_TAIL)
d.p('2.7.%d Mục đích thiết kế popup' % k)
d.bullets(purpose(
    'Trả lời: đã tiếp cận những khách hàng nào, mỗi khách bao nhiêu lần, kết quả ra sao, lần cuối khi nào.',
    'Popup giữ ngữ cảnh; 1 dòng = 1 khách nên khác loại với danh sách meeting.',
    'Khớp số: số dòng gốc = số Số lượng KH đã bấm (dev 1521); tổng cột Số meeting = Meeting kế hoạch của dòng (2174).',
    'Làm tiếp: lọc theo phòng ban / nhân viên, sắp theo số meeting, In / Xuất Excel danh sách.'))
k += 1
d.p('2.7.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Cột Số lượng KH dòng TỔNG', 'Mọi khách có meeting', 'Bạn đang xem danh sách khách hàng có meeting trong kỳ trên toàn bộ báo cáo',
     'Không ẩn'),
    ('Cột Số lượng KH dòng nhân viên', 'Khách có meeting do nhân viên chủ trì', 'Bạn đang xem danh sách khách hàng có meeting trong kỳ với nhân viên: <tên>',
     'Ẩn ô / cột các cấp cha + Nhân viên'),
])

k = fr(8, 'Popup Khách hàng mới',
       rule=('- Màn Xem chi tiết và Báo cáo.', 'detail'),
       intro=dict(ten='Xem danh sách khách hàng mới tạo trong kỳ',
                  mota='Mở khi bấm cột KH mới: liệt kê khách hàng có ngày tạo trong kỳ thuộc nhánh, kèm người tạo và ngày tạo. Không có khối KPI, '
                       'không có ô Loại meeting / Trạng thái.',
                  tacnhan=TN, dieukien=DK + '\n4. Con số đã bấm khác 0.',
                  chinh='1. Người dùng bấm số ở cột KH mới.\n2. Hệ thống lấy tập KH mới của nhánh.\n3. Hệ thống hiển thị trang 1, sắp theo Ngày tạo KH '
                        'tăng dần.\n4. Người dùng tìm / lọc / sắp / In / Xuất.',
                  phu='• Không có dòng khớp → “Không có khách hàng nào khớp bộ lọc.”\n• Bấm Đóng / (x) / click ra ngoài → đóng.',
                  dacbiet=None),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('08_drill_new'),
                   shot_caption='Popup danh sách khách hàng mới tạo trong kỳ — 157 khách hàng', note='Popup mở ngay trên màn báo cáo.'),
       ui=drill_ui('khách hàng', [
           ('Cột Khách hàng', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Tên khách hàng'),
           ('Cột Thị trường', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Tỉnh của khách hàng'),
           ('Cột Khu vực kinh doanh', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Khu vực của khách hàng'),
           ('Cột Phòng ban', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Theo hồ sơ người tạo', '- Sắp xếp được']),
           ('Cột Bộ phận', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', '- Ẩn khi không có bộ phận'),
           ('Cột Người tạo KH', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- Không xác định: “Không xác định người tạo”', '- Sắp xếp được']),
           ('Cột Ngày tạo KH', 'Label', 'Read-only', 'dd/mm/yyyy', '–', 'Theo dữ liệu', '- Sắp xếp được, mặc định tăng dần')],
           [('Chip Phân bổ theo cơ cấu', 'Button', 'Enable', '≤ 12 chip mỗi nhóm', '–', 'Theo dữ liệu',
             ['- Trong khối Xem tổng hợp, không có 3 ô KPI', '- Bấm chip → lọc'])], ' (ô Nhân viên đổi nhãn “Người tạo KH: tất cả”, không có Loại meeting, Trạng thái)'),
       ev=[('Mở popup', 'System', 'Before:\n– Chỉ tiêu KH mới.\nDuring:\n– Lấy khách hàng tạo trong kỳ của nhánh.\n' + ERR +
            '\nAfter:\n– Hiển thị; lỗi → ' + M_DRILLERR + '.')] + DRILL_EV_TAIL)
d.p('2.8.%d Mục đích thiết kế popup' % k)
d.bullets(purpose(
    'Trả lời: trong kỳ ai đã tạo những khách hàng mới nào, ở thị trường nào.',
    'Popup giữ ngữ cảnh; nguồn là danh mục khách hàng (không phải meeting) nên là loại riêng.',
    'Khớp số: số dòng gốc = số KH mới đã bấm (dev 157); KHÔNG đổi theo Loại meeting / Trạng thái.',
    'Làm tiếp: lọc theo thị trường / phòng ban / người tạo, In / Xuất Excel danh sách.'))
k += 1
d.p('2.8.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Cột KH mới dòng TỔNG', 'Mọi khách hàng mới', 'Bạn đang xem danh sách khách hàng mới tạo trong kỳ trên toàn bộ báo cáo', 'Không ẩn'),
    ('Cột KH mới dòng nhân viên', 'Khách hàng do nhân viên tạo', 'Bạn đang xem danh sách khách hàng mới tạo trong kỳ do nhân viên tạo: <tên>',
     'Ẩn ô / cột các cấp cha + Người tạo'),
])

k = fr(9, 'Popup Nhu cầu đầu tư',
       rule=('- Màn Xem chi tiết và Báo cáo.', 'detail'),
       intro=dict(ten='Xem danh sách nhu cầu đầu tư thu thập được',
                  mota='Mở khi bấm ô Nhu cầu thu thập được hoặc cột Nhu cầu: mỗi NHU CẦU 1 dòng (meeting 3 nhu cầu thành 3 dòng), cột nhu cầu và '
                       'giá trị đứng đầu, kèm thông tin meeting; tiêu đề có tổng giá trị dự kiến.',
                  tacnhan=TN, dieukien=DK + '\n4. Con số đã bấm khác 0.',
                  chinh='1. Người dùng bấm số nhu cầu.\n2. Hệ thống lấy meeting Hoàn thành có nhu cầu của nhánh, tách mỗi nhu cầu 1 dòng.\n'
                        '3. Hệ thống hiển thị trang 1 + tổng giá trị.\n4. Người dùng tìm / lọc / sắp / mở meeting / In / Xuất.',
                  phu='• Không có dòng khớp → “Không có nhu cầu nào khớp bộ lọc.”\n• Bấm Đóng / (x) / click ra ngoài → đóng.',
                  dacbiet=None),
       layout=dict(menu=MENU + ' => Số liệu', shot=shot('09_drill_demand'),
                   shot_caption='Popup danh sách nhu cầu đầu tư thu thập được — 503 nhu cầu · 100,261,544,543,193 đ',
                   note='Popup mở ngay trên màn báo cáo.'),
       ui=drill_ui('nhu cầu', [
           ('Cột Nhu cầu đầu tư ghi nhận', 'Label', 'Read-only', '–', '–', 'Theo dữ liệu', ['- “Lĩnh vực › Nhóm ngành”', '- Thiếu Lĩnh vực: chỉ Nhóm ngành']),
           ('Cột Giá trị dự kiến (VND)', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu', ['- Giá trị của riêng nhu cầu', '- Sắp xếp được']),
           COL_NAME, COL_DATE, COL_CREATED, COL_CUS] + COL_DIMS,
           SUM_MEETING + [('Tổng giá trị trên dòng đếm', 'Label', 'Read-only', '≥ 0', '–', 'Theo dữ liệu',
                           ['- Dải tiêu đề: “· Tổng giá trị dự kiến <tổng gốc> đ”', '- Dòng đếm: “x / y nhu cầu · <tổng sau lọc> đ”'])],
           ' (không có Loại meeting, Trạng thái)'),
       ev=[('Mở popup', 'System', 'Before:\n– Chỉ tiêu Nhu cầu.\nDuring:\n– Lấy nhu cầu của meeting Hoàn thành, mỗi nhu cầu 1 dòng.\n' + ERR +
            '\nAfter:\n– Hiển thị; lỗi → ' + M_DRILLERR + '.'),
           ('Bấm tên meeting', 'Click', 'Before:\n– Có trong phạm vi.\nDuring:\n– Mở panel.\nAfter:\n– Panel chi tiết (mục 2.10).')] + DRILL_EV_TAIL)
d.p('2.9.%d Mục đích thiết kế popup' % k)
d.bullets(purpose(
    'Trả lời: thu được những nhu cầu đầu tư gì, giá trị bao nhiêu, từ meeting nào, khách nào, ai chủ trì.',
    'Popup giữ ngữ cảnh; 1 dòng = 1 nhu cầu nên khác loại với danh sách meeting.',
    'Khớp số: số dòng gốc = số Nhu cầu đã bấm (dev 503); tổng giá trị = cột Giá trị dự kiến (100,261,544,543,193); số meeting trong KPI = 482.',
    'Làm tiếp: sắp theo giá trị, mở chi tiết meeting / biên bản, In / Xuất Excel danh sách (file có dòng TỔNG giá trị).'))
k += 1
d.p('2.9.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Ô Nhu cầu thu thập được; cột Nhu cầu dòng TỔNG', 'Mọi nhu cầu', 'Bạn đang xem danh sách nhu cầu đầu tư thu thập được trong kỳ trên toàn bộ báo cáo',
     'Không có Loại meeting, Trạng thái'),
    ('Cột Nhu cầu dòng bất kỳ', 'Nhu cầu của nhánh', 'Bạn đang xem danh sách nhu cầu đầu tư thu thập được trong kỳ <đối tượng>',
     'Ẩn thêm ô / cột của cấp đã cố định'),
])
d.p('2.9.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % (k + 1))
d.p('Số trên đầu và trong khối tổng hợp của các popup 2.5 – 2.9; “tập popup” = tập gốc của dòng + chỉ tiêu đã bấm, sau ô tìm / ô lọc popup.')
d.data_table([
    ('Số dòng gốc (y)', 'Số dòng của nhánh + chỉ tiêu trước bộ lọc popup = con số đã bấm.', '—'),
    ('Ô Tỷ lệ hoàn thành meeting', 'Meeting Hoàn thành ÷ số meeting KHÁC NHAU của tập popup (popup Nhu cầu đếm theo meeting, không theo dòng).',
     TIP_K_HT),
    ('Ô KH mới tạo trong kỳ', 'KH mới của nhánh đã bấm (dòng TỔNG: của cả báo cáo); không đổi khi lọc trong popup.', TIP_K_NEW),
    ('Ô Tỷ lệ meeting huỷ', 'Meeting Huỷ ÷ số meeting khác nhau của tập popup.', TIP_K_HUY),
    ('Chip phân bổ', 'Đếm dòng của tập popup theo Thị trường / Khu vực / Phòng ban (popup Số lượng KH: đếm khách khác nhau), lấy 12 mục nhiều '
                     'nhất; % = số ÷ tổng dòng, làm tròn số nguyên. Nhóm “Chưa xác định” không thành chip.', '—'),
    ('Tổng giá trị (popup Nhu cầu)', 'Tổng giá trị của các dòng nhu cầu: tổng gốc ở dải tiêu đề, tổng sau lọc ở dòng đếm.', '—'),
])

# ------------------------------------------------------------ 2.10
fr(10, 'Xem chi tiết meeting',
   rule=('- Màn Xem chi tiết và Phân quyền.', 'detail'),
   intro=dict(ten='Xem chi tiết meeting từ popup danh sách',
              mota='Bấm tên meeting trong popup Danh sách meeting, Meeting bị huỷ, Nhu cầu đầu tư → panel trượt bên phải hiển thị thông tin '
                   'cuộc họp, khách hàng và người liên hệ, thành phần tham dự, kết luận, thông tin khác; nút Xem biên bản, Xem chi tiết, Sửa.',
              tacnhan=TN + ' Xem meeting trong phạm vi báo cáo.', dieukien=DK + '\n4. Popup danh sách đang mở.',
              chinh='1. Người dùng bấm tên meeting.\n2. Hệ thống kiểm quyền xem meeting (nới theo phạm vi báo cáo), lấy chi tiết.\n'
                    '3. Hệ thống mở panel nằm trên popup.\n4. Người dùng bấm Xem biên bản → cửa sổ “Xem biên bản cuộc họp” (bản in biên bản); '
                    'Xem chi tiết → mở màn chi tiết meeting ở tab mới; Sửa → chuyển sang màn sửa meeting.\n5. Người dùng bấm (x) đóng panel.',
              phu='• Meeting chưa có biên bản → không có nút Xem biên bản.\n• Không được sửa → không có nút Sửa.\n'
                  '• Không có quyền xem → panel không có dữ liệu.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Số liệu => Tên meeting', shot=shot('10_meeting_drawer'),
               shot_caption='Panel chi tiết meeting mở từ popup Meeting hoàn thành',
               note='Panel mở ngay trên popup danh sách.',
               extra=[(shot('10b_bienban'), 'Bấm Xem biên bản: cửa sổ “Xem biên bản cuộc họp”')]),
   ui_kw=dict(required=False),
   ui=[('Đầu panel', 'Label', 'Read-only', '–', 'Theo dữ liệu',
        ['- Tên meeting, chip “Meeting”, trạng thái, số biên bản', '- Thời gian “dd/mm/yyyy · hh:mm–hh:mm”']),
       ('Khối Thông tin cuộc họp', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Loại meeting, Hình thức, Địa điểm'),
       ('Khối Khách hàng và người liên hệ', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Khách hàng, Người liên hệ'),
       ('Khối Thành phần tham dự', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Người chủ trì, Thành phần công ty, Thành phần khách hàng'),
       ('Khối Kết luận cuộc họp', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Kết luận'),
       ('Khối Thông tin khác', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Người tạo'),
       ('Nút Xem biên bản', 'Button', 'Enable / Ẩn', '–', 'Ẩn khi chưa có biên bản', '- Mở xem trước biên bản cuộc họp'),
       ('Nút Xem chi tiết', 'Button', 'Enable', '–', 'Hiển thị', '- Mở màn chi tiết meeting ở tab mới'),
       ('Nút Sửa', 'Button', 'Enable / Ẩn', '–', 'Ẩn khi không được sửa', '- Chuyển sang màn sửa meeting'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng panel, popup vẫn mở')],
   ev=[('Bấm tên meeting', 'Click', 'Before:\n– Kiểm quyền xem meeting theo phạm vi báo cáo.\nDuring:\n– Lấy chi tiết meeting.\n' + ERR +
        '\nAfter:\n– Mở panel.'),
       ('Bấm Xem biên bản', 'Click', 'Before:\n– Meeting có biên bản.\nDuring:\n– Lấy bản in biên bản.\nAfter:\n– Mở cửa sổ xem trước (có nút In).'),
       ('Bấm Xem chi tiết', 'Click', 'Before:\n– —\nDuring:\n– Mở tab mới.\nAfter:\n– Màn chi tiết meeting (phân hệ Meeting).'),
       ('Bấm Sửa', 'Click', 'Before:\n– Máy chủ cho phép sửa.\nDuring:\n– Rời báo cáo.\nAfter:\n– Màn sửa meeting.'),
       ('Bấm (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Đóng panel.\nAfter:\n– Quay lại popup.')])

# ------------------------------------------------------------ 2.11
fr(11, 'In báo cáo', usecase=('FR-11', 'In báo cáo', 'io', A),
   rule=('- Quy tắc In và Báo cáo.', 'list'),
   intro=dict(ten='In báo cáo phát triển thị trường - khách hàng (xem trước rồi in)',
              mota='Chọn bản in “In bảng theo dõi” (bảng đủ mọi cấp + dòng TỔNG) hoặc “In danh sách chi tiết meeting” (mỗi meeting 1 dòng), '
                   'chọn cột in, xem trước bản in khổ ngang theo đúng bộ lọc đang hiển thị, bấm In.',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm In báo cáo.\n2. Hệ thống mở cửa sổ “In báo cáo”, chọn sẵn In bảng theo dõi, tích hết cột.\n'
                    '3. Người dùng chọn bản in, tích / bỏ cột, bấm In.\n4. Hệ thống lấy dữ liệu theo bộ lọc (toàn bộ, không theo trang).\n'
                    '5. Hệ thống mở cửa sổ xem trước; người dùng bấm In → hộp thoại in của trình duyệt.',
              phu='• Bỏ hết cột → ' + M_NOCOL + ', không đóng.\n• Bản in rỗng → dòng “Không có dữ liệu”.\n'
                  '• Lỗi → ' + M_PRINTERR + ' hoặc câu máy chủ trả; không có nội dung → ' + M_NOPRINT + '.\n• Bấm Hủy / (x) / click ra ngoài → đóng.',
              dacbiet='Bản in đủ mọi cấp, không theo cấp đang bung. Letterhead theo công ty đang lọc (không lọc: công ty của người dùng). Không '
                      'giới hạn số dòng.'),
   layout=dict(menu=MENU + ' => In báo cáo', shot=shot('11_print_options'), shot_caption='Cửa sổ In báo cáo — bản In bảng theo dõi',
               note='Modal In báo cáo và Xem trước mở ngay trên màn báo cáo.',
               extra=[(shot('11b_print_err'), 'Bỏ hết cột rồi bấm In: “Vui lòng chọn ít nhất 1 cột để in”'),
                      (shot('11c_preview_summary'), 'Xem trước bảng theo dõi — Năm nay'),
                      (shot('11d_print_detail_opts'), 'Chọn In danh sách chi tiết meeting: 11 cột'),
                      (shot('11e_preview_detail'), 'Xem trước danh sách chi tiết meeting')]),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“In báo cáo”', '- Kèm nút (x)'),
       ('Bản in', 'Radio', 'Enable', '2 giá trị', 'Có', 'In bảng theo dõi',
        ['- In bảng theo dõi: “Đúng bảng đang xem, đủ mọi cấp, kèm dòng TỔNG.”',
         '- In danh sách chi tiết meeting: “Từng meeting một dòng, kèm thị trường / khu vực kinh doanh / phòng ban / bộ phận / người chủ trì / khách hàng.”',
         '- Đổi bản in → danh sách cột đổi, tích lại hết']),
       ('Tiêu đề Chọn cột in', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- Icon ⓘ: “Cột STT và Nội dung theo dõi luôn được in.” (bảng theo dõi)'),
       ('Ô Chọn tất cả', 'Checkbox', 'Enable', '–', 'Không', 'Tích', ['- Tích / bỏ mọi cột', '- Bán chọn khi tích 1 phần']),
       ('Danh sách cột', 'Checkbox', 'Enable', '8 hoặc 11 cột', 'Ít nhất 1', 'Tích hết',
        ['- Bảng theo dõi: Meeting kế hoạch, Hoàn thành, Huỷ, Tỷ lệ HT, Số lượng KH, KH mới, Nhu cầu, Giá trị dự kiến (VND)',
         '- Danh sách: Tên meeting, Thời gian meeting, Ngày tạo meeting, Loại meeting, Trạng thái, Thị trường, Khu vực kinh doanh, Phòng ban, '
         'Bộ phận, Nhân viên chủ trì, Khách hàng']),
       ('Chữ lỗi chọn cột', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_NOCOL),
       ('Nút In', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Kiểm ≥ 1 cột rồi mở xem trước'),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không in'),
       ('Cửa sổ Xem trước', 'Popup', 'Read-only', '–', '–', 'Ẩn',
        ['- Tiêu đề “Xem trước báo cáo phát triển thị trường - khách hàng” / “Xem trước danh sách chi tiết meeting”',
         '- Letterhead, “BÁO CÁO PHÁT TRIỂN THỊ TRƯỜNG - KHÁCH HÀNG” / “DANH SÁCH CHI TIẾT MEETING”, dòng điều kiện “Kỳ … · Tiêu chí theo dõi: …” '
         '+ các ô đang lọc, bảng, “Ngày in: dd/mm/yyyy hh:mm”']),
       ('Nút In (xem trước)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở hộp thoại in'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_PRINTERR, '- ' + M_NOPRINT])],
   ev=[('Bấm In báo cáo', 'Click', 'Before:\n– Không cần quyền riêng.\nDuring:\n– Mở cửa sổ, chọn sẵn bảng theo dõi, tích hết.\nAfter:\n– Chờ chọn.'),
       ('Đổi bản in', 'Change', 'Before:\n– 2 lựa chọn.\nDuring:\n– Đổi danh sách cột, tích hết.\nAfter:\n– Ô Chọn tất cả cập nhật.'),
       ('Bấm In (cửa sổ In báo cáo)', 'Click',
        'Before:\n– Bỏ hết cột → ' + M_NOCOL + ', không đóng, không gọi máy chủ.\n'
        'During:\n– Lấy dữ liệu theo bộ lọc + phạm vi quyền; cột lạ bỏ, rỗng = đủ cột; bảng theo dõi theo thứ tự cột của bảng.\n' + ERR +
        '\nAfter:\n– Mở xem trước.'),
       ('Bấm In (xem trước)', 'Click', 'Before:\n– Đã tải xong.\nDuring:\n– In qua khung ẩn.\nAfter:\n– Hộp thoại in mở.'),
       ('Bấm Hủy, (x) hoặc click ra ngoài cửa sổ', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không in.\nAfter:\n– Đóng; mở lại về mặc định.')])

# ------------------------------------------------------------ 2.12
fr(12, 'Xuất Excel', usecase=('FR-12', 'Xuất Excel', 'io', A),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(ten='Xuất bảng theo dõi ra Excel',
              mota='Tải file Excel bảng theo dõi ĐỦ MỌI CẤP theo bộ lọc đang hiển thị (không theo trang, không theo cấp đang bung), đủ 10 cột, '
                   'không qua bước chọn cột.',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm Xuất Excel ở đầu khối bộ lọc.\n2. Hệ thống áp phạm vi quyền + bộ lọc, dựng cây đủ cấp.\n'
                    '3. Trình duyệt tải file “' + FILE + '”.',
              phu='• Lỗi dựng link → ' + M_XLSERR + '.\n• Lỗi ở máy chủ → trình duyệt nhận thông báo lỗi thay vì file.\n'
                  '• Không có dữ liệu → file có dòng “Không có dữ liệu khớp bộ lọc.”',
              dacbiet='Tải thẳng từ máy chủ (không qua bộ nhớ trình duyệt). File: 1 bảng 10 cột STT, Nội dung theo dõi (thụt lề theo cấp), '
                      'Meeting kế hoạch, Hoàn thành, Huỷ, Tỷ lệ HT, Số lượng KH, KH mới, Nhu cầu, Giá trị dự kiến (VND); dòng TỔNG đầu bảng. '
                      'File không có letterhead / tiêu đề.'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('01_main'), shot_caption='Nút Xuất Excel ở đầu khối bộ lọc',
               note='Bấm nút là tải file ngay, không mở cửa sổ.'),
   ui=[('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Đầu khối bộ lọc, cạnh In báo cáo', '- Bấm → tải file']),
       ('File tải về', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- Tên “' + FILE + '”', '- 10 cột như bảng, đủ mọi cấp']),
       ('Cột Nội dung theo dõi trong file', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- Thụt lề 4 dấu cách mỗi cấp'),
       ('Dòng TỔNG trong file', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- Nhãn tiêu chí viết hoa'),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_XLSERR)],
   ev=[('Bấm Xuất Excel', 'Click',
        'Before:\n– Không cần quyền riêng; phạm vi theo quyền.\nDuring:\n– Gửi bộ lọc đang áp dụng; máy chủ dựng cây đủ cấp, dựng file.\n' + ERR +
        '\nAfter:\n– Tải “' + FILE + '”; lỗi → ' + M_XLSERR + '.'),
       ('Mở file tải về', 'System', 'Before:\n– File đã tải.\nDuring:\n– —\nAfter:\n– Số khớp dòng TỔNG / các dòng trên màn cùng bộ lọc.')])

# ------------------------------------------------------------ 2.13
fr(13, 'In danh sách chi tiết', usecase=('FR-13', 'In danh sách chi tiết', 'io', A),
   rule=('- Quy tắc In và Báo cáo.', 'list'),
   intro=dict(ten='In danh sách của popup chi tiết',
              mota='Từ chân popup 2.5 – 2.9 bấm In danh sách → cửa sổ “In danh sách” chỉ có Chọn cột in với ĐÚNG các cột đang hiện trên popup; '
                   'bản in theo đúng tập đang xem (ô tìm, ô lọc riêng, cột đang sắp), không theo trang.',
              tacnhan=TN, dieukien=DK + '\n4. Popup danh sách đang mở.',
              chinh='1. Người dùng bấm In danh sách.\n2. Hệ thống mở “In danh sách”, tích hết cột của popup.\n3. Người dùng bỏ / giữ cột, bấm In.\n'
                    '4. Hệ thống lấy tập dòng giống popup, mở xem trước; người dùng bấm In.',
              phu='• Bỏ hết cột → ' + M_NOCOL + '.\n• Lỗi → ' + M_PRINTERR + '.\n• Hủy / (x) → đóng, popup vẫn mở.',
              dacbiet='Tiêu đề bản in theo chỉ tiêu, vd “DANH SÁCH MEETING BỊ HUỶ”; dòng đối tượng “Thị trường: … › Phòng ban: …”; dòng điều kiện '
                      'gồm cả ô lọc popup + “Từ khoá”. Popup Nhu cầu có dòng TỔNG giá trị.'),
   layout=dict(menu=MENU + ' => Số liệu => In danh sách', shot=shot('12_drill_print_cols'),
               shot_caption='Cửa sổ In danh sách từ popup Meeting bị huỷ — 11 cột của popup',
               note='Cửa sổ nằm trên popup danh sách.',
               extra=[(shot('12b_drill_preview'), 'Xem trước “DANH SÁCH MEETING BỊ HUỶ”')]),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“In danh sách”', '- Kèm nút (x)'),
       ('Ô Chọn tất cả', 'Checkbox', 'Enable', '–', 'Không', 'Tích', '- Bán chọn khi tích 1 phần'),
       ('Danh sách cột', 'Checkbox', 'Enable', 'Cột đang hiện trên popup', 'Ít nhất 1', 'Tích hết', '- Đúng thứ tự cột popup'),
       ('Chữ lỗi chọn cột', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_NOCOL),
       ('Nút In', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở xem trước'),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng'),
       ('Cửa sổ Xem trước', 'Popup', 'Read-only', '–', '–', 'Ẩn',
        ['- Tiêu đề “Xem trước danh sách chi tiết meeting” (KH mới: “… khách hàng mới”; Số lượng KH: “… khách hàng có meeting”)',
         '- Letterhead, tiêu đề theo chỉ tiêu, bảng, “Ngày in”'])],
   ev=[('Bấm In danh sách', 'Click', 'Before:\n– Popup đang mở.\nDuring:\n– Mở cửa sổ với cột đang hiện.\nAfter:\n– Chờ chọn cột.'),
       ('Bấm In', 'Click', 'Before:\n– Bỏ hết cột → ' + M_NOCOL + '.\nDuring:\n– Lấy tập dòng như popup (tìm, lọc, sắp), bộ cột đã chọn.\n' + ERR +
        '\nAfter:\n– Xem trước; popup vẫn mở.'),
       ('Bấm Hủy, (x) hoặc click ra ngoài cửa sổ', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không in.\nAfter:\n– Đóng, về popup.')])

# ------------------------------------------------------------ 2.14
fr(14, 'Xuất Excel danh sách chi tiết', usecase=('FR-14', 'Xuất Excel danh sách chi tiết', 'io', A),
   rule=('- Quy tắc Excel.', 'excel'),
   intro=dict(ten='Xuất Excel danh sách của popup chi tiết',
              mota='Từ chân popup 2.5 – 2.9 bấm Xuất Excel danh sách → tải file gồm đúng tập đang xem (ô tìm, ô lọc, cột đang sắp) và đúng bộ '
                   'cột đang hiện, không theo trang.',
              tacnhan=TN, dieukien=DK + '\n4. Popup danh sách đang mở.',
              chinh='1. Người dùng bấm Xuất Excel danh sách.\n2. Hệ thống lấy tập dòng như popup, dựng file.\n'
                    '3. Trình duyệt tải “danh-sach-meeting.xlsx” / “danh-sach-khach-hang-moi.xlsx” / “danh-sach-nhu-cau.xlsx”.',
              phu='• Lỗi dựng link → ' + M_XLSERR + '.\n• Tập rỗng → file chỉ có tiêu đề cột.',
              dacbiet='Không qua bước chọn cột. Cột tiền là số thật (cộng được); có cột Giá trị dự kiến thì thêm dòng TỔNG. Popup Số lượng KH '
                      'tải tên “danh-sach-meeting.xlsx”.'),
   layout=dict(menu=MENU + ' => Số liệu => Xuất Excel danh sách', shot=shot('09_drill_demand'),
               shot_caption='Nút Xuất Excel danh sách ở chân popup Nhu cầu đầu tư', note='Bấm là tải file ngay.'),
   ui=[('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Nền xanh lá nhạt, biểu tượng Excel', '- Bấm → tải file']),
       ('File tải về', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- STT + các cột đang hiện trên popup', '- Dòng TỔNG khi có cột Giá trị dự kiến']),
       ('Cột Thời gian meeting trong file', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- Dạng “Từ → Đến” như popup'),
       ('Cột Lý do huỷ trong file', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- “<lý do> — <ghi chú>”'),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_XLSERR)],
   ev=[('Bấm Xuất Excel danh sách', 'Click',
        'Before:\n– Popup đang mở; phạm vi theo quyền.\nDuring:\n– Gửi dòng + chỉ tiêu + ô tìm + ô lọc + cột sắp + bộ cột; máy chủ lấy tập như popup.\n'
        + ERR + '\nAfter:\n– Tải file; popup vẫn mở.'),
       ('Mở file tải về', 'System', 'Before:\n– File đã tải.\nDuring:\n– —\nAfter:\n– Số dòng = x của dòng đếm popup.')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Báo cáo phát triển thị trường - Khách hàng; không lặp lại các quy tắc đã có '
           'trong SRS quy tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Tập meeting của báo cáo', [
        '– Meeting đã gắn khách hàng, trạng thái Lên lịch / Chốt lịch / Hoàn thành / Huỷ, NGÀY HỌP trong kỳ.',
        '– Meeting không gắn khách hàng (họp nội bộ thuần) không tính.'], ['Xem báo cáo', 'Popup danh sách']),
    ('BR-02', 'Kỳ báo cáo', [
        '– 8 kỳ, mặc định Tháng này; Tuỳ chọn thiếu ngày → tháng hiện tại; Từ ngày sau Đến ngày → tự đảo.',
        '– Kỳ tương lai dùng để soát kế hoạch: Hoàn thành / Huỷ / Nhu cầu thường bằng 0.'], ['Tìm kiếm và lọc']),
    ('BR-03', 'Nguồn từng cấp', [
        '– Phòng ban / Bộ phận / Nhân viên: hồ sơ hiện tại của người chủ trì (KH mới: người tạo).',
        '– Thị trường / Khu vực: ghi trên meeting (KH mới: của khách hàng); không xác định → nhóm “Chưa xác định …”.',
        '– Phòng không chia bộ phận bỏ cấp Bộ phận; phòng có chia: nhân viên chưa gán → “Không thuộc bộ phận”.'], ['Xem báo cáo', 'Chọn cấp xem']),
    ('BR-04', 'Cộng theo cấp', [
        '– Meeting kế hoạch, Hoàn thành, Huỷ, KH mới, Nhu cầu, Giá trị: dòng cha = tổng dòng con.',
        '– Số lượng KH đếm khách khác nhau: dòng cha ≤ tổng dòng con. Tỷ lệ HT tính riêng từng dòng.'], ['Xem báo cáo']),
    ('BR-05', 'KH mới', [
        '– Khách hàng có ngày tạo trong kỳ, tính cho người tạo; không cần meeting.',
        '– Không áp ô Loại meeting, Trạng thái; vẫn áp phạm vi quyền và ô tổ chức / thị trường / khách hàng.'], ['Xem báo cáo', 'Popup Khách hàng mới']),
    ('BR-06', 'Nhu cầu đầu tư', [
        '– Đếm SỐ NHU CẦU trong biên bản của meeting Hoàn thành; giá trị = tổng giá trị dự kiến của các nhu cầu đó.',
        '– Popup Nhu cầu: 1 dòng = 1 nhu cầu.'], ['Xem báo cáo', 'Popup Nhu cầu đầu tư']),
    ('BR-07', 'Huỷ quá hạn và huỷ có lý do', [
        '– Quá hạn = meeting hệ thống tự huỷ vì quá hạn nhập biên bản; Có lý do = các meeting Huỷ còn lại.',
        '– Quá hạn + Có lý do = Meeting bị huỷ.'], ['Xem báo cáo', 'Popup Meeting bị huỷ']),
    ('BR-08', 'Phạm vi theo quyền', [
        '– Tổng công ty: tất cả; Công ty: công ty ghi trên meeting = công ty đang làm việc, hoặc mình chủ trì; Phòng ban: phòng / bộ phận ghi '
        'trên meeting thuộc phạm vi mình quản lý, hoặc mình chủ trì.',
        '– Không có quyền: meeting mình chủ trì / tham dự, KH mới mình tạo. Không chặn mở màn.'], ['Mọi chức năng']),
    ('BR-09', 'Phân trang và thứ tự', [
        '– Bảng phân trang ở máy chủ theo dòng cấp 1 (mặc định 50), không cắt nhánh; tổng hợp / dòng TỔNG tính toàn tập.',
        '– Mỗi cấp: nhiều bản ghi trước, bằng nhau theo tên; nhóm chưa xác định / không thuộc bộ phận đứng cuối.'], ['Xem báo cáo']),
    ('BR-10', 'Khớp số popup', [
        '– Số dòng gốc của popup = con số đã bấm; popup cùng phạm vi + bộ lọc báo cáo.',
        '– Ô lọc / chip popup chỉ thu hẹp trong popup; In / Excel danh sách theo đúng tập đang xem.'], ['Popup danh sách', 'In danh sách chi tiết',
                                                                                              'Xuất Excel danh sách chi tiết']),
    ('BR-11', 'In và xuất', [
        '– Theo bộ lọc đang hiển thị, đủ mọi cấp, không theo trang; In chọn cột, Excel đủ cột.',
        '– Letterhead bản in theo công ty đang lọc, không lọc thì công ty của người dùng.'], ['In báo cáo', 'Xuất Excel']),
    ('BR-12', 'Chỉ đọc', ['– Màn không tạo / sửa / xóa dữ liệu, không ghi lịch sử; số đổi theo meeting và khách hàng ở Phần 5.'], ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Báo cáo phát triển thị trường - Khách hàng chỉ đọc. Các màn hình dưới đây ghi dữ liệu mà báo cáo tổng hợp (meeting, biên bản, nhu cầu, '
    'khách hàng, danh mục, hồ sơ nhân sự) hoặc đọc lại cùng số liệu của báo cáo.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (tạo / sửa / huỷ meeting, nhập biên bản và nhu cầu đầu tư → mọi cột meeting, Nhu cầu, Giá trị dự kiến; '
                     'màn chi tiết / sửa meeting mở từ panel mục 2.10)', 'Meeting'),
    ('2', 'Meeting', 'Nhu cầu khách hàng (theo dõi cùng nhu cầu đầu tư ghi trong biên bản meeting)', 'Meeting'),
    ('3', 'Meeting', 'Loại meeting, Lý do hủy cuộc họp (ô lọc Loại meeting, cột Loại meeting, cột Lý do huỷ)', 'Meeting -> Danh mục'),
    ('4', 'Danh mục dùng chung', 'Khách hàng (khách hàng của meeting, KH mới theo ngày tạo / người tạo, tỉnh / khu vực của KH mới)',
     'Danh mục dùng chung -> Đối tác'),
    ('5', 'Danh mục dùng chung', 'Tỉnh/TP, Khu vực kinh doanh (ô lọc Thị trường, Khu vực kinh doanh; cấp Thị trường / Khu vực của cây)',
     'Danh mục dùng chung -> Địa lý'),
    ('6', 'Thông tin nhân sự', 'Hồ sơ nhân sự (phòng ban / bộ phận của người chủ trì, người tạo khách hàng)', 'Thông tin nhân sự -> Hồ sơ nhân sự'),
    ('7', 'Trợ lý AI', 'Trợ lý AI (công cụ “Phát triển thị trường” đọc chính số liệu của báo cáo này, cùng phạm vi quyền, kèm liên kết mở báo cáo)',
     'Thanh trên cùng -> Trợ lý AI'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
