# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo tổng hợp nhu cầu làm dịch vụ" (phân hệ CSKH trước bán › Báo cáo › Báo cáo thị trường) — form chuẩn +
quy định màn BÁO CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup, Các biến thể) + chuẩn 04/11 (Mục lục trang
riêng căn giữa, Phần 5 bảng 4 cột STT | Nhóm | Màn hình | Đường dẫn).

Chạy: python gen_srs.py  → SRS - Báo cáo tổng hợp nhu cầu làm dịch vụ.docx
Khuôn chép: ../tong-hop-xuat-nhap-ton/gen_srs.py + ../hoat-dong-kho/gen_srs.py (khung, fr(), Phần 5) và cách viết popup của
  ../bao-cao-tong-hop-cskh-tiem-nang/gen_srs_cu.py (2.5 / 2.6).
Nguồn đọc 01/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/assign/report/service-demand/{index.vue, api.js, format.js, components/{DemandSummary, DemandTable, DemandListModal,
      PrintOptionsModal, DrillNum, InfoTip}.vue}, components/report/ReportMeetingDetailDrawer.vue, components/subsystem-menu/presale.js.
  BE  Modules/Assign/{Http/Controllers/Api/V1/ServiceDemandReportController.php, Services/Report/ServiceDemandReportService.php,
      Services/Report/ServiceDemandReportPrintService.php, Export/ServiceDemand{,List}Export.php, Entities/Meeting/MeetingServiceDemand.php,
      Entities/Meeting/Meeting.php (canViewByServiceDemandReport), Services/ServiceDemand/{ServiceDemandStatusService, ServiceDemandNotifier}.php,
      Routes/api.php (nhóm report/service-demand, chỉ GET)}, app/Console/Commands/Assign/CloseExpiredServiceDemandsCommand.php,
      app/Support/Permissions/Catalog/presale.php (mã presale.bao_cao_tong_hop_nhu_cau_lam_dich_vu.view, scopes [3, 4]),
      resources/views/{prints/assign/service_demand_{summary,detail}, exports/assign/service_demand_{report,list}}.blade.php.
  Tài liệu: design.md, plan.md cùng thư mục (design 2 cấp Tỉnh ▸ Khách hàng — code hiện 3 cấp Tỉnh ▸ Khu vực KD ▸ Khách hàng, #12091).
Ảnh: ./bcncdv_shots — dev-hrm 01/12/2026, DNS Admin (_capture/capture.js, chặn mọi yêu cầu ghi: 0 lọt). Kỳ Năm nay (341 nhu cầu).
  Dev chỉ có nhu cầu Đang theo dõi → ảnh 01f_fake_states GIẢ LẬP trạng thái Đã lập báo giá / Đã lập hợp đồng / Đóng / báo giá nháp
  (chỉ đổi dữ liệu trong trình duyệt, mã BG-MINHHOA-xx / HD-MINHHOA-xx).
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

TEN = 'Báo cáo tổng hợp nhu cầu làm dịch vụ'
SHOTS = os.path.join(HERE, 'bcncdv_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH trước bán => Báo cáo => Báo cáo thị trường => Báo cáo tổng hợp nhu cầu làm dịch vụ'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo tổng hợp nhu cầu làm dịch vụ.'
PERM = 'Xem báo cáo tổng hợp nhu cầu làm dịch vụ'
M_EMPTY = '“Không có nhu cầu khớp bộ lọc.”'
M_EMPTY_POP = '“Không có nhu cầu nào khớp bộ lọc.”'
M_RANGE = '“Chọn đủ ngày bắt đầu và ngày kết thúc của kỳ Tuỳ chọn.”'
M_NGUOC = '“Ngày kết thúc phải sau hoặc bằng ngày bắt đầu”'
M_LOAD = '“Không tải được báo cáo. Vui lòng thử lại.”'
M_NOTREADY = '“Báo cáo chưa tải xong, vui lòng thử lại.”'
M_XLS = '“Lỗi khi xuất Excel”'
M_NOTFOUND = '“Không tìm thấy nhu cầu hoặc bạn không có quyền xem”'
M_LIMIT = ('“Danh sách có N dòng, vượt mức in tối đa 2.000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng '
           'thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.”')
F_REPORT = 'bao-cao-tong-hop-nhu-cau-lam-dich-vu.xlsx'
F_LIST = 'danh-sach-nhu-cau-lam-dich-vu.xlsx'

A = 'Quản lý kinh doanh / Nhân viên kinh doanh'
TN = ('Người dùng có quyền thực hiện chức năng: %s. Màn không chặn quyền khi vào — mọi tài khoản đăng nhập đều dùng được; phạm vi dữ '
      'liệu theo mức của quyền “%s” (V1 Tổng công ty / V2 Công ty), không có quyền thì chỉ thấy nhu cầu của mình (Phần 2).' % (A, PERM))
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Không cần quyền để vào màn; mức quyền “%s” quyết định phạm vi dữ liệu (không có quyền: meeting mình chủ trì / tham dự, nhu '
      'cầu mình là người xử lý).' % PERM)
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung (SRS_Các quy tắc chung_VN_1.0), không thực hiện bước '
       'After.')

# ---- nội dung icon ⓘ — chép NGUYÊN VĂN từ code FE (InfoTip: tiêu đề + các dòng nối bằng “ • ”)
TIP_PANEL = ('MỤC ĐÍCH BÁO CÁO • Tổng hợp nhu cầu sửa chữa – bảo dưỡng thu thập được từ meeting tìm hiểu & giới thiệu sản phẩm • '
             'Theo dõi nhu cầu đã được lập báo giá, lập hợp đồng hay đã đóng • Xem theo Tỉnh / thành phố ▸ Khách hàng; mỗi dòng là 1 '
             'nhu cầu')
TIP_GOAL = ('MỤC ĐÍCH BÁO CÁO • Theo dõi nhu cầu sửa chữa – bảo dưỡng phát sinh từ meeting tìm hiểu & giới thiệu sản phẩm • Kỳ theo '
            'dõi lọc theo NGÀY HOÀN THÀNH meeting xác định nhu cầu • Trạng thái luôn là trạng thái HIỆN TẠI của nhu cầu • Bấm vào bất kỳ '
            'con số nào để mở danh sách chi tiết')
TIP_SCOPE = ('PHẠM VI THEO DÕI • 1 meeting "Họp tìm hiểu & giới thiệu SP" hoàn thành có nhu cầu SC-BD = 1 nhu cầu làm dịch vụ • '
             'Khách hàng, Tỉnh / thành phố là ĐẾM KHÁC NHAU (distinct) — không cộng dồn được • Bấm vào số để mở danh sách toàn bộ nhu '
             'cầu')
TIP_STATUS_BLK = ('TRẠNG THÁI HIỆN TẠI CỦA NHU CẦU • Đang theo dõi: chưa có báo giá, còn trong hạn theo dõi • Đã lập báo giá: đã có '
                  'báo giá dịch vụ lập từ nhu cầu • Đã lập hợp đồng: hợp đồng lập từ báo giá đã được duyệt • Đóng: hết hạn theo dõi, '
                  'hoặc hợp đồng không duyệt / huỷ duyệt / đóng • Tỷ lệ % tính trên tổng số nhu cầu trong kỳ')
TIP_STATUS_COL = ('TRẠNG THÁI HIỆN TẠI CỦA NHU CẦU • Đang theo dõi: chưa có báo giá — dòng phụ ghi số ngày còn lại của hạn theo dõi '
                  '(cam khi còn dưới 10 ngày) • Đã lập báo giá: đã có báo giá dịch vụ lập từ nhu cầu • Đã lập hợp đồng: hợp đồng lập '
                  'từ báo giá đã được duyệt • Đóng: dòng phụ ghi lý do — hết hạn theo dõi / HĐ không duyệt / huỷ duyệt HĐ / đóng HĐ')
TIP_TREE = ('TỈNH / THÀNH PHỐ / KHU VỰC KINH DOANH / KHÁCH HÀNG • Cấp 1 Tỉnh / thành phố ▸ cấp 2 Khu vực kinh doanh (theo phường / xã '
            'của khách hàng) ▸ cấp 3 Khách hàng ▸ mỗi dòng = 1 nhu cầu • Khách hàng thuộc khu vực kinh doanh thì tính vào tỉnh của '
            'khu vực đó • Khách hàng chưa có tỉnh / thành phố gom vào nhóm “Chưa xác định thị trường” ở cuối; chưa thuộc khu vực nào '
            'gom vào “Chưa xác định khu vực” cuối mỗi tỉnh • Dòng TỔNG tính trên toàn bộ dữ liệu đã lọc, không theo trang')
HINT_KY = 'Lọc theo NGÀY HOÀN THÀNH của meeting xác định nhu cầu.'
HINT_ORG = ('Lọc theo công ty / phòng ban của NGƯỜI CHỦ TRÌ meeting thu thập nhu cầu — không phải công ty / phòng ban của khách '
            'hàng hay người lập báo giá.')
HINT_HANDLER = 'Người xử lý = người lập báo giá dịch vụ từ nhu cầu. Nhu cầu chưa lập báo giá thì chưa có người xử lý.'

d = SrsDoc(out=OUT, menu=MENU, route='/assign/report/service-demand', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH trước bán': 'menu_phanhe', 'Báo cáo': 'menu_rail', 'Báo cáo thị trường': 'menu_nhom',
    'Báo cáo tổng hợp nhu cầu làm dịch vụ': 'menu_muc', 'Cài đặt bộ lọc': 'btn_caidatboloc', 'In danh sách': 'btn_inds',
    'Xuất Excel': 'btn_xuatexcel',
}.items()})

UI_OVER = {}
UI_EXPLICIT = {}
KEEP = {'Ô Tỉnh / thành phố', 'Cột Thị trường / Khu vực KD / Khách hàng', 'Tiêu đề cột Thị trường / Khu vực KD / Khách hàng',
        'Dòng Tỉnh / thành phố'}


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
    d.ui_table(split_ui_rows(ui, UI_OVER, UI_EXPLICIT, KEEP), **(ui_kw or {}))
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
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo tổng hợp nhu cầu làm dịch vụ thuộc phân hệ CSKH trước bán, nhóm Báo '
    'cáo › Báo cáo thị trường (thêm mới báo cáo nhu cầu thị trường dịch vụ — màn mới của HRM, không chuyển từ ERP), nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo theo dõi TRẠNG THÁI HIỆN TẠI của các nhu cầu sửa chữa – bảo dưỡng mà nhân viên kinh doanh thu thập '
    'qua meeting “Họp tìm hiểu & giới thiệu sản phẩm”: nhu cầu nào đang theo dõi, đã lập báo giá dịch vụ, đã lập hợp đồng dịch vụ '
    'hay đã đóng; xem theo Tỉnh / thành phố ▸ Khu vực kinh doanh ▸ Khách hàng.',
    'Ghi rõ cách tính từng con số (khối tổng hợp, dòng TỔNG, dòng tỉnh / khu vực, tỷ lệ lập hợp đồng) và từng popup mở từ con số để '
    'người nghiệm thu đối soát được: khối tổng hợp = dòng TỔNG = số dòng popup.',
    'Ghi rõ nguồn sinh nhu cầu và vòng đời trạng thái tự động (meeting → báo giá → hợp đồng → đóng) do các màn khác ghi (Phần 5).',
])
d.p('Phạm vi chức năng (8 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (dòng tóm tắt, khối tổng hợp 2 khối, bảng chi tiết báo cáo 3 cấp có dòng TỔNG, phân trang theo tỉnh / thành phố); '
    'Tìm kiếm và lọc (Kỳ theo dõi, Thời gian, Công ty, Phòng ban, Người chủ trì meeting, Tỉnh / thành phố, Khu vực kinh doanh, Khách '
    'hàng, Trạng thái nhu cầu, Người xử lý nhu cầu); Cài đặt bộ lọc; Chọn cấp xem và bung / thu gọn dòng; Xem danh sách nhu cầu '
    '(popup mở từ con số); Xem chi tiết meeting (panel); In danh sách (2 bản in + in từ popup); Xuất Excel (báo cáo + danh sách popup).',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt, Import Excel, Lịch sử thay đổi, '
    'Tùy chỉnh cột; không có màn quản lý / đóng tay nhu cầu (nhu cầu tự sinh và tự đổi trạng thái theo meeting, báo giá, hợp đồng và '
    'lịch tự đóng hằng ngày). Không theo dõi giá trị báo giá / hợp đồng.',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Quản lý kinh doanh xem trong kỳ có bao nhiêu nhu cầu dịch vụ, ở tỉnh / khu vực / khách hàng nào, ai thu thập, đã được lập báo '
    'giá, hợp đồng chưa; tỷ lệ chuyển thành hợp đồng; nhu cầu nào sắp hết hạn theo dõi để nhắc lập báo giá.',
    'Nhân viên kinh doanh xem nhu cầu của chính mình (meeting mình chủ trì / tham dự, nhu cầu mình xử lý) và mở meeting gốc để xem lại '
    'biên bản.',
    'Bản in / file Excel dùng để báo cáo, gửi đối chiếu.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    '1 meeting “Họp tìm hiểu & giới thiệu sản phẩm” chuyển Hoàn thành có câu nhu cầu sửa chữa – bảo dưỡng = Có sinh đúng 1 nhu cầu, '
    'hạn theo dõi = ngày hoàn thành + số ngày cấu hình của công ty (BR-01).',
    'Kỳ theo dõi lọc theo NGÀY HOÀN THÀNH meeting; trạng thái luôn là trạng thái HIỆN TẠI (BR-03).',
    'Số “báo giá” chỉ tính báo giá ĐÃ DUYỆT; số “hợp đồng” chỉ tính hợp đồng đang hiệu lực (nhu cầu ở trạng thái Đã lập hợp đồng) '
    '(BR-07).',
    'Phạm vi dữ liệu theo mức của 1 quyền xem (Tổng công ty / Công ty); không có quyền vẫn thấy nhu cầu của mình (BR-04).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Nhu cầu làm dịch vụ', 'Nhu cầu sửa chữa – bảo dưỡng (SC-BD) của khách hàng ghi nhận từ 1 meeting “Họp tìm hiểu & giới thiệu sản '
                            'phẩm” đã Hoàn thành, có câu hỏi nhu cầu sửa chữa / bảo trì = Có. Mỗi meeting tối đa 1 nhu cầu.'),
    ('Meeting xác định nhu cầu', 'Meeting sinh ra nhu cầu; mã meeting dạng TPE.MET.KH.26.xxxx.'),
    ('Người chủ trì meeting', 'Nhân viên chủ trì meeting. Công ty / phòng ban của nhu cầu tính theo người này.'),
    ('Người xử lý nhu cầu', 'Người lập báo giá dịch vụ từ nhu cầu, ghi nhận khi báo giá được duyệt. Chưa có báo giá duyệt → trống.'),
    ('Hạn theo dõi', 'Ngày hoàn thành meeting + N ngày (N = “Thời gian theo dõi nhu cầu dịch vụ (ngày)” của công ty lúc sinh nhu cầu, '
                     'mặc định 30). N = 0 → không hết hạn. Quá hạn mà vẫn Đang theo dõi thì lịch hằng ngày tự đóng.'),
    ('Trạng thái nhu cầu', 'Đang theo dõi · Đã lập báo giá · Đã lập hợp đồng · Đóng (kèm lý do: Hết hạn theo dõi / HĐ không duyệt / Huỷ '
                           'duyệt HĐ / Đóng HĐ).'),
    ('Kỳ theo dõi', 'Tuần này (thứ Hai → Chủ nhật), Tháng này, Năm nay (mặc định), Năm trước, Tuỳ chọn (Từ ngày – Đến ngày).'),
    ('Thị trường / Tỉnh / thành phố', 'Tỉnh của khu vực kinh doanh nếu khách hàng thuộc 1 khu vực kinh doanh (theo phường / xã), không '
                                      'thì tỉnh trên hồ sơ khách hàng. Không có → “Chưa xác định thị trường”.'),
    ('Khu vực kinh doanh (KVKD)', 'Khu vực gom theo phường / xã của khách hàng. Không thuộc khu vực nào → “Chưa xác định khu vực”.'),
    ('Báo giá nháp', 'Báo giá dịch vụ đã gắn nhu cầu nhưng còn Đang tạo — hiện “(nháp)”, chưa tính vào số báo giá.'),
    ('Bảng chi tiết báo cáo', 'Bảng 3 cấp: dòng Tỉnh / thành phố ▸ dòng Khu vực kinh doanh ▸ dòng Khách hàng (mỗi dòng con = 1 nhu cầu).'),
    ('Trạng thái bản ghi', 'Báo cáo không có trạng thái Khóa / Hoạt động; chỉ có trạng thái nhu cầu ở trên.'),
], widths=[2.0, 4.0])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 mã quyền xem “%s” (mã presale.bao_cao_tong_hop_nhu_cau_lam_dich_vu.view, phân hệ CSKH trước bán) có 2 mức phạm vi: '
    'Tổng công ty, Công ty. Mục menu KHÔNG ẩn theo quyền và các lần lấy dữ liệu không chặn theo quyền: mọi người dùng đăng nhập vào '
    'được màn và dùng MỌI chức năng; máy chủ tự thu hẹp dữ liệu theo mức quyền ở mọi lần lấy số liệu, danh mục lọc, popup, In, Xuất '
    'Excel. Không có ngoại lệ cho Super admin (Super admin cũng theo mức quyền được gán).' % PERM)
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Xem báo cáo, lọc, cài đặt bộ lọc, chọn cấp, mở popup, mở panel meeting, In, Xuất Excel: '
                                            'ai vào màn cũng dùng được; các cột hiển thị như nhau.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', PERM + ' – mức Tổng công ty', 'Mọi nhu cầu của mọi công ty. Ô Công ty mở, chọn được mọi công ty (để trống = tất cả).'),
    ('V2', PERM + ' – mức Công ty', 'Nhu cầu thuộc công ty đang làm việc (công ty của người chủ trì lúc sinh nhu cầu) CỘNG nhu cầu “của '
                                    'mình” ở công ty khác. Ô Công ty khoá ở công ty đang làm việc.'),
], widths=[0.8, 2.3, 2.9])
d.p('Không có quyền: chỉ nhu cầu “của mình” = meeting mình chủ trì hoặc tham dự, hoặc nhu cầu mình là người xử lý. Ô Công ty khoá ở '
    'công ty đang làm việc. Có nhiều mức lấy mức cao nhất.')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'Không có quyền nào'], [
    ('FR-01 Xem báo cáo', '✅ mọi công ty', '✅ công ty mình + của mình', '✅ chỉ của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ chọn được Công ty', '✅ Công ty khoá', '✅ Công ty khoá'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅'),
    ('FR-04 Chọn cấp xem và bung / thu gọn dòng', '✅', '✅', '✅'),
    ('FR-05 Xem danh sách nhu cầu (popup)', '✅', '✅', '✅ chỉ của mình'),
    ('FR-06 Xem chi tiết meeting (panel)', '✅ mọi meeting có nhu cầu', '✅ nhu cầu thuộc công ty mình',
     '✅ meeting mình chủ trì / tham dự / theo quyền meeting'),
    ('FR-07 In danh sách', '✅', '✅', '✅ chỉ của mình'),
    ('FR-08 Xuất Excel', '✅', '✅', '✅ chỉ của mình'),
], widths=[2.6, 1.2, 1.3, 1.4])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền: menu vẫn hiện, vào màn bình thường; khối tổng hợp, bảng, popup, In, Excel chỉ gồm nhu cầu của mình; danh mục các ô '
    'lọc cũng chỉ rút từ các nhu cầu đó (không lộ nhân viên / khách hàng ngoài phạm vi).',
    'Mở từ thông báo nhu cầu ngoài phạm vi quyền → báo ' + M_NOTFOUND + ', không mở panel.',
    'Người xử lý nhu cầu không có quyền báo cáo, meeting không do mình chủ trì / tham dự: mở panel meeting theo quy tắc của màn meeting '
    '(có thể bị báo không có quyền).',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Ô Công ty', 'Luôn hiện', 'Chỉ mở với V1; còn lại khoá ở công ty đang làm việc'),
    ('Ô Thời gian', 'Chỉ khi Kỳ theo dõi = Tuỳ chọn', 'Bắt buộc đủ 2 ngày mới tải báo cáo'),
    ('Nút In danh sách, Xuất Excel', 'Luôn hiện', 'Chưa có báo cáo tải thành công → báo ' + M_NOTREADY),
    ('Con số bấm được', 'Số > 0', 'Số 0 hiện mờ, không bấm được'),
    ('Mã báo giá / Mã hợp đồng trên dòng', 'Nhu cầu đã gắn báo giá / hợp đồng', 'Không có → “—”'),
], widths=[2.0, 2.0, 2.0])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A, [0, 1, 2])],
    [('FR-01', 'Xem báo cáo tổng hợp nhu cầu làm dịch vụ', 'view'),
     ('FR-07', 'In danh sách', 'io'),
     ('FR-08', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp xem và bung / thu gọn dòng', 'view', 'extend', [0], None),
     ('FR-05', 'Xem danh sách nhu cầu (popup)', 'view', 'extend', [0], None),
     ('FR-06', 'Xem chi tiết meeting (panel)', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo tổng hợp nhu cầu làm dịch vụ')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo tổng hợp nhu cầu làm dịch vụ',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập màn Báo cáo tổng hợp nhu cầu làm dịch vụ và xem báo cáo',
           mota='Mở màn và hiển thị các nhu cầu làm dịch vụ có meeting xác định nhu cầu hoàn thành trong kỳ, trong phạm vi quyền: dòng '
                'tóm tắt, khối Phạm vi theo dõi (số nhu cầu, khách hàng, tỉnh / thành phố, khu vực kinh doanh), khối Trạng thái hiện '
                'tại của nhu cầu (4 trạng thái + %), bảng chi tiết báo cáo 3 cấp Tỉnh / thành phố ▸ Khu vực kinh doanh ▸ Khách hàng (mỗi '
                'dòng con = 1 nhu cầu) kèm dòng TỔNG, phân trang theo tỉnh / thành phố. Mọi con số > 0 bấm được để mở danh sách nhu cầu.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng vào menu theo đường dẫn ở mục Layout (hoặc bấm thông báo “NCDV … Sắp đến hạn” — mục 2.6).\n'
                 '2. Hệ thống nạp ĐỒNG THỜI danh mục các ô lọc và số liệu báo cáo với bộ lọc mặc định: Kỳ theo dõi = Năm nay, Công ty = '
                 'trống (V1) hoặc công ty đang làm việc (khoá), các ô khác trống.\n'
                 '3. Hệ thống áp phạm vi quyền, lấy các nhu cầu có meeting hoàn thành trong kỳ, gom theo Tỉnh / thành phố ▸ Khu vực kinh '
                 'doanh ▸ Khách hàng, đếm khối tổng hợp và dòng TỔNG trên TOÀN tập, trả 10 tỉnh / thành phố đầu tiên.\n'
                 '4. Hệ thống hiển thị dòng tóm tắt, 2 khối tổng hợp, bảng bung sẵn tới cấp Khách hàng, dòng “Hiển thị 1–10 / N tỉnh / '
                 'thành phố”.',
           phu='• Không có nhu cầu nào khớp → khối tổng hợp hiện 0, bảng hiện ' + M_EMPTY + '\n'
               '• Đổi bộ lọc khi đang có báo cáo → giữ số cũ làm mờ tới khi có số mới; lỗi tải thì giữ số cũ và báo lỗi (vd ' + M_NGUOC +
               ', ' + M_LOAD + ').\n'
               '• Bấm Thu gọn → ẩn 2 khối tổng hợp, còn dòng tóm tắt; bấm Mở rộng để hiện lại.\n'
               '• Bấm số trang / đổi Số dòng/trang (10 / 25 / 50 / 100 tỉnh) → nạp lại trang đó; dòng TỔNG và khối tổng hợp không đổi.\n'
               '• Bấm mã báo giá / mã hợp đồng trên dòng → chuyển sang màn chi tiết báo giá dịch vụ / hợp đồng dịch vụ (cùng tab).\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet='Bảng cố định 9 cột: STT, Thị trường / Khu vực KD / Khách hàng, Người liên hệ, Meeting xác định nhu cầu, Ngày hoàn '
                   'thành meeting, Người chủ trì meeting, Trạng thái, Báo giá, Hợp đồng — tiêu đề luôn 1 dòng, bảng cuộn ngang (2 thanh '
                   'cuộn trên / dưới) và cuộn dọc riêng với tiêu đề cột ghim. Không có Tùy chỉnh cột, không sắp xếp theo cột (thứ tự cố '
                   'định — BR-06). Phân trang theo TỈNH / THÀNH PHỐ (mặc định 10).'),
       layout=dict(menu=MENU, shot=shot('01_main'),
                   shot_caption='Màn Báo cáo tổng hợp nhu cầu làm dịch vụ — kỳ Năm nay (dev 01/12/2026: 341 nhu cầu)',
                   note='Lối vào: menu trên (mục không ẩn theo quyền) và thông báo nhu cầu sắp hết hạn (mở màn kèm panel meeting của '
                        'nhu cầu — mục 2.6). Hiển thị: nhu cầu trong phạm vi quyền (Phần 2).',
                   extra=[(shot('00_menu'), 'Mục Báo cáo tổng hợp nhu cầu làm dịch vụ trong nhóm Báo cáo thị trường'),
                          (shot('01e_right'), 'Phần bên phải của bảng (cuộn ngang): cột Trạng thái, Báo giá, Hợp đồng'),
                          (shot('01f_fake_states'), 'MINH HOẠ (giả lập trên trình duyệt — dev chưa có nhu cầu đã lập báo giá / hợp '
                                                    'đồng / đóng): đủ 4 trạng thái, báo giá nháp, “còn N ngày”'),
                          (shot('01d_bottom'), 'Cuối bảng: phân trang theo tỉnh / thành phố')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '“Báo cáo tổng hợp nhu cầu làm dịch vụ”',
            '- Ở thanh trên cùng, cũng là tiêu đề tab trình duyệt'),
           ('Dòng tóm tắt', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- “Nhu cầu làm dịch vụ <kỳ> (<từ ngày> – <đến ngày>)” + “· a nhu cầu · b khách hàng · c tỉnh / thành phố · d khu vực '
               'kinh doanh”',
               '- <kỳ>: “năm 2026”, “tháng 12/2026”, “tuần này”, “năm 2025”; kỳ Tuỳ chọn ghi “từ dd/mm/yyyy đến dd/mm/yyyy” (không lặp '
               'khoảng ngày)',
               '- a, b, c, d = 4 ô của khối Phạm vi theo dõi',
               '- Icon ⓘ: “' + TIP_GOAL + '”']),
           ('Nút Thu gọn / Mở rộng', 'Button', 'Enable', '–', '“Thu gọn”',
            ['- Bấm → ẩn / hiện 2 khối tổng hợp, dòng tóm tắt vẫn hiện', '- Mỗi lần vào màn: đang mở']),
           ('Khối Phạm vi theo dõi', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Tiêu đề kèm “a nhu cầu” bên phải (a = tổng nhu cầu)',
               '- Icon ⓘ: “' + TIP_SCOPE + '”',
               '- 4 ô số mô tả ở 4 dòng dưới; mọi ô bấm số → popup Danh sách nhu cầu (mục 2.5) với TOÀN BỘ nhu cầu']),
           ('Ô Nhu cầu làm dịch vụ', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số nhu cầu + chữ nhỏ “nhu cầu”', '- Bấm số → popup Danh sách nhu cầu, tiêu đề “Tất cả nhu cầu” (mục 2.5)',
             '- Số 0: hiện thường, không bấm được']),
           ('Ô Khách hàng', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số khách hàng KHÁC NHAU có nhu cầu + chữ “khách”',
             '- Bấm số → popup tiêu đề “Khách hàng có nhu cầu”, liệt kê mọi NHU CẦU (số dòng = ô Nhu cầu, không bằng số khách)']),
           ('Ô Tỉnh / thành phố', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số tỉnh / thành phố khác nhau có nhu cầu (tính cả nhóm “Chưa xác định thị trường” nếu có) + chữ “tỉnh”',
             '- Bấm số → popup “Tỉnh / thành phố có nhu cầu”, mọi nhu cầu']),
           ('Ô Khu vực kinh doanh', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số khu vực kinh doanh khác nhau có nhu cầu (KHÔNG đếm “Chưa xác định khu vực”) + chữ “khu vực”',
             '- Bấm số → popup “Khu vực kinh doanh có nhu cầu”, mọi nhu cầu']),
           ('Khối Trạng thái hiện tại của nhu cầu', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Tiêu đề kèm “a nhu cầu · lập hợp đồng x%” bên phải; x = Đã lập hợp đồng ÷ tổng nhu cầu × 100, 1 chữ số thập phân; '
               'không có nhu cầu → “—”',
               '- Icon ⓘ: “' + TIP_STATUS_BLK + '”',
               '- 4 ô trạng thái, viền / màu số theo trạng thái']),
           ('Ô Đang theo dõi / Đã lập báo giá / Đã lập hợp đồng / Đóng', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu', [
               '- Số nhu cầu đang ở trạng thái đó + tỷ lệ % trên tổng nhu cầu (1 chữ số thập phân, vd “100.0%”)',
               '- Bấm số → popup Danh sách nhu cầu tiêu đề = tên trạng thái, chỉ nhu cầu ở trạng thái đó; ô lọc Trạng thái trong popup bị ẩn',
               '- Số 0: không bấm được']),
           ('Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', '–', 'Bung tới Khách hàng', [
               '- Các cột (mỗi cột mô tả 1 dòng riêng bên dưới): STT · Thị trường / Khu vực KD / Khách hàng · Người liên hệ · Meeting '
               'xác định nhu cầu · Ngày hoàn thành meeting · Người chủ trì meeting · Trạng thái · Báo giá · Hợp đồng',
               '- Dòng: TỔNG (nền cam nhạt) ▸ dòng Tỉnh / thành phố ▸ dòng Khu vực kinh doanh ▸ dòng nhu cầu của từng khách hàng',
               '- Tiêu đề cột ghim khi cuộn dọc; cuộn ngang bằng thanh cuộn trên và dưới']),
           ('Cột STT', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG: “TỔNG”',
               '- Dòng tỉnh: 1, 2… (đánh tiếp theo trang: trang 2 bắt đầu 11)',
               '- Dòng khu vực: <tỉnh>.<khu vực> (vd 2.1)',
               '- Dòng khách hàng: <tỉnh>.<khu vực>.<khách> (vd 2.1.3); 1 khách nhiều nhu cầu thì ô STT gộp dọc']),
           ('Cột Thị trường / Khu vực KD / Khách hàng', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Tiêu đề kèm ô chọn cấp muốn bung (mục 2.4)',
               '- Dòng TỔNG: “TỈNH / THÀNH PHỐ / KHU VỰC KINH DOANH / KHÁCH HÀNG” + icon ⓘ: “' + TIP_TREE + '”',
               '- Dòng tỉnh: mũi tên ▾ + tên tỉnh / thành phố (hoặc “Chưa xác định thị trường”)',
               '- Dòng khu vực: mũi tên ▾ + tên khu vực kinh doanh (hoặc “Chưa xác định khu vực”)',
               '- Dòng khách hàng: tên khách hàng + mã khách hàng chữ nhỏ; 1 khách nhiều nhu cầu thì ô gộp dọc']),
           ('Cột Người liên hệ', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Chỉ dòng nhu cầu: họ tên người liên hệ của khách ghi trên meeting',
               '- Dòng dưới: icon điện thoại + số điện thoại (chữ nhỏ); thiếu thì bỏ trống',
               '- Dòng TỔNG / tỉnh / khu vực: trống']),
           ('Cột Meeting xác định nhu cầu', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG / tỉnh / khu vực: số nhu cầu + chữ nhỏ “nhu cầu”. Bấm số → popup Danh sách nhu cầu của dòng đó (mục 2.5). '
               'Số 0: chữ mờ “0”, không bấm được',
               '- Dòng nhu cầu: mã meeting gạch chân. Bấm mã → mở panel Chi tiết meeting (mục 2.6)']),
           ('Cột Ngày hoàn thành meeting', 'Label', 'Read-only', 'dd/mm/yyyy', 'Theo dữ liệu',
            ['- Chỉ dòng nhu cầu: ngày meeting chuyển Hoàn thành (căn giữa)', '- Đây là ngày dùng để lọc Kỳ theo dõi']),
           ('Cột Người chủ trì meeting', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Chỉ dòng nhu cầu: họ tên người chủ trì'),
           ('Cột Trạng thái', 'Badge', 'Read-only', 'Danh sách 4 giá trị', 'Theo dữ liệu', [
               '- Chỉ dòng nhu cầu: badge màu do hệ thống trả — Đang theo dõi (xanh da trời), Đã lập báo giá (xanh dương), Đã lập hợp '
               'đồng (xanh lá), Đóng (xám)',
               '- Dòng phụ khi Đang theo dõi có hạn: “còn N ngày” (N = ngày hạn − hôm nay), “hết hạn hôm nay”, “quá hạn N ngày”; chữ cam '
               'khi N < 10 hoặc đã quá hạn',
               '- Dòng phụ khi Đóng: lý do đóng (Hết hạn theo dõi / HĐ không duyệt / Huỷ duyệt HĐ / Đóng HĐ)',
               '- Icon ⓘ: “' + TIP_STATUS_COL + '” (ở tiêu đề cột)']),
           ('Cột Báo giá', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG / tỉnh / khu vực: số nhu cầu đã có báo giá ĐƯỢC DUYỆT + chữ nhỏ “báo giá”; bấm số → popup tiêu đề “… · Đã có '
               'báo giá” (mục 2.5); số 0 chữ mờ',
               '- Dòng nhu cầu: mã báo giá dịch vụ đang gắn (gạch chân); báo giá còn nháp thêm “(nháp)”; dòng dưới “Người xử lý: <tên>” '
               'khi đã duyệt. Bấm mã → chuyển sang màn chi tiết báo giá dịch vụ (cùng tab)',
               '- Chưa gắn báo giá: “—”']),
           ('Cột Hợp đồng', 'Label', 'Read-only', '–', 'Theo dữ liệu', [
               '- Dòng TỔNG / tỉnh / khu vực: số nhu cầu ở trạng thái Đã lập hợp đồng + chữ nhỏ “hợp đồng”; bấm số → popup tiêu đề “… · '
               'Hợp đồng có hiệu lực”; số 0 chữ mờ',
               '- Dòng nhu cầu: mã hợp đồng dịch vụ (gạch chân); dòng dưới “Duyệt dd/mm/yyyy” khi nhu cầu đang Đã lập hợp đồng. Bấm mã → '
               'chuyển sang màn chi tiết hợp đồng dịch vụ (cùng tab)',
               '- Nhu cầu Đóng vì HĐ không duyệt / huỷ duyệt / đóng vẫn hiện mã HĐ nhưng không có “Duyệt …” và không được đếm',
               '- Chưa có hợp đồng: “—”']),
           ('Dòng TỔNG', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Số ở cột Meeting / Báo giá / Hợp đồng tính trên TOÀN BỘ dữ liệu đã lọc, không theo trang',
             '- Bấm số → popup “Tất cả nhu cầu” / “Đã có báo giá” / “Hợp đồng có hiệu lực”']),
           ('Mũi tên ▾ dòng tỉnh', 'Icon Button', 'Enable', '–', 'Đang bung', '- Bấm → thu / bung các dòng khu vực của tỉnh (mục 2.4)'),
           ('Mũi tên ▾ dòng khu vực', 'Icon Button', 'Enable', '–', 'Đang bung', '- Bấm → thu / bung các dòng nhu cầu của khu vực (mục 2.4)'),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', '- Hiện ' + M_EMPTY + ' khi không có nhu cầu'),
           ('Phân trang', 'Pagination', 'Enable', '10 / 25 / 50 / 100', '10',
            ['- “Hiển thị a–b / N tỉnh / thành phố” + Số dòng/trang + nút trang', '- Đếm theo tỉnh / thành phố, không theo nhu cầu']),
           ('Làm mờ khi đang tải', 'Label', 'Hiển thị', '–', 'Ẩn', '- Báo cáo cũ mờ đi, không bấm được cho tới khi có số mới'),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', ['- Lỗi kiểm tra kỳ: câu lỗi của hệ thống (vd ' + M_NGUOC + ')',
                                                                       '- Lỗi khác: ' + M_LOAD]),
       ],
       ev=[
           ('Mở màn', 'System',
            'Before:\n– Không kiểm quyền vào màn; xác định mức quyền V1 / V2 / không quyền.\nDuring:\n– Nạp đồng thời danh mục ô lọc và '
            'báo cáo kỳ Năm nay; áp phạm vi quyền; V1 mở ô Công ty, còn lại khoá ở công ty đang làm việc.\n'
            'After:\n– Hiển thị dòng tóm tắt, 2 khối tổng hợp, bảng bung tới Khách hàng, trang 1.'),
           ('Bấm số ở khối tổng hợp / dòng TỔNG / dòng tỉnh / dòng khu vực', 'Click',
            'Before:\n– Báo cáo đã tải xong; số > 0 (số 0 không bấm được).\nDuring:\n– Ghép bộ lọc của lần tải báo cáo thành công gần '
            'nhất + điều kiện của ô số (trạng thái / tỉnh / khu vực / đã có báo giá / HĐ hiệu lực); nhóm “Chưa xác định” gửi đúng nhóm '
            'đó.\n' + ERR + '\nAfter:\n– Mở popup Danh sách nhu cầu với tiêu đề theo ô đã bấm (mục 2.5).'),
           ('Bấm mã meeting', 'Click',
            'Before:\n– Dòng nhu cầu có mã meeting.\n– Quyền xem meeting kiểm ở mục 2.6.\nDuring:\n– Lấy dòng nhu cầu ứng với meeting '
            'trong báo cáo đang hiển thị.\nAfter:\n– Mở panel Chi tiết meeting kèm khối “Nhu cầu làm dịch vụ” (mục 2.6).'),
           ('Bấm mã báo giá / mã hợp đồng', 'Click',
            'Before:\n– Dòng nhu cầu đã gắn báo giá / hợp đồng.\nDuring:\n– Quyền xem chứng từ do màn chi tiết báo giá / hợp đồng tự '
            'kiểm.\nAfter:\n– Chuyển sang màn chi tiết báo giá dịch vụ / hợp đồng dịch vụ (cùng tab); quay lại bằng nút Back của trình '
            'duyệt thì báo cáo tải lại với bộ lọc mặc định.'),
           ('Bấm Thu gọn / Mở rộng', 'Click',
            'Before:\n– Báo cáo đã có dữ liệu.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Ẩn / hiện 2 khối tổng hợp; dòng tóm tắt luôn hiện.'),
           ('Đổi trang / Số dòng/trang', 'Click',
            'Before:\n– Giữ nguyên bộ lọc đang áp.\nDuring:\n– Nạp lại đúng trang theo bộ lọc hiện tại; đổi Số dòng/trang (10 / 25 / 50 / '
            '100 tỉnh) về trang 1.\n' + ERR + '\nAfter:\n– Áp lại cấp đang chọn; dòng TỔNG và khối tổng hợp không đổi; STT tỉnh đánh '
            'tiếp theo trang.'),
           ('Lỗi tải báo cáo', 'System',
            'Before:\n– Áp cho mọi lần tải báo cáo.\nDuring:\n– Lỗi kiểm tra → báo đúng câu lỗi; lỗi khác → ' + M_LOAD + '\n' + ERR +
            '\nAfter:\n– Giữ báo cáo đang hiển thị (không xoá trắng); bỏ làm mờ.'),
       ])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện). “Tập dữ '
    'liệu” là các nhu cầu làm dịch vụ có meeting xác định nhu cầu HOÀN THÀNH trong kỳ (từ 00:00 ngày đầu kỳ tới 23:59:59 ngày cuối kỳ), '
    'sau khi áp phạm vi quyền (Phần 2) và các ô lọc. Mỗi nhu cầu đếm 1 lần; trạng thái là trạng thái HIỆN TẠI tại lúc mở báo cáo.')
d.data_table([
    ('Dòng tóm tắt', 'Kỳ = nhãn kỳ + khoảng ngày (Tuần này: thứ Hai → Chủ nhật tuần hiện tại; Tháng này; Năm nay 01/01 → 31/12; Năm '
                     'trước; Tuỳ chọn). 4 số = 4 ô khối Phạm vi theo dõi.', TIP_GOAL),
    ('Ô Nhu cầu làm dịch vụ / khối Phạm vi theo dõi (a nhu cầu)', 'Đếm nhu cầu của tập dữ liệu. = số ở dòng TỔNG cột Meeting = tổng '
                                                                  '4 ô trạng thái = số dòng popup “Tất cả nhu cầu”.', TIP_SCOPE),
    ('Ô Khách hàng', 'Đếm khách hàng KHÁC NHAU có ít nhất 1 nhu cầu trong tập (1 khách nhiều meeting tính 1).', '(dùng chung ⓘ của khối)'),
    ('Ô Tỉnh / thành phố', 'Đếm số nhóm tỉnh của tập (tỉnh của khu vực kinh doanh nếu khách thuộc khu vực, không thì tỉnh của khách; '
                           'nhóm “Chưa xác định thị trường” tính là 1). = N ở “Hiển thị a–b / N tỉnh / thành phố”.',
     '(dùng chung ⓘ của khối)'),
    ('Ô Khu vực kinh doanh', 'Đếm khu vực kinh doanh khác nhau của khách trong tập; KHÔNG đếm “Chưa xác định khu vực”.',
     '(dùng chung ⓘ của khối — ⓘ chưa nhắc khu vực kinh doanh)'),
    ('4 ô trạng thái', 'Đếm nhu cầu theo trạng thái hiện tại: Đang theo dõi / Đã lập báo giá / Đã lập hợp đồng / Đóng. % = số ô ÷ tổng '
                       'nhu cầu × 100, làm tròn 1 chữ số thập phân; tổng không có nhu cầu → “—”.', TIP_STATUS_BLK),
    ('Tỷ lệ “lập hợp đồng x%”', 'Đã lập hợp đồng ÷ tổng nhu cầu × 100, 1 chữ số thập phân; tổng 0 → “—”.', '(dùng chung ⓘ của khối)'),
    ('Dòng TỔNG — số nhu cầu / báo giá / hợp đồng', 'Toàn tập, không theo trang. Nhu cầu = số nhu cầu; Báo giá = số nhu cầu đã có báo '
                                                    'giá ĐƯỢC DUYỆT (đã ghi người xử lý; báo giá nháp không tính, kể cả nhu cầu đang '
                                                    'Đã lập hợp đồng hay Đóng vẫn tính nếu báo giá đã duyệt); Hợp đồng = số nhu cầu ở '
                                                    'trạng thái Đã lập hợp đồng (= ô Đã lập hợp đồng).', TIP_TREE),
    ('Dòng Tỉnh / thành phố', 'Như dòng TỔNG nhưng chỉ nhu cầu của tỉnh đó. Tổng các dòng tỉnh (mọi trang) = dòng TỔNG.', '(dùng chung '
                                                                                                                  'ⓘ của dòng TỔNG)'),
    ('Dòng Khu vực kinh doanh', 'Như dòng tỉnh nhưng chỉ khách thuộc khu vực đó (trong tỉnh); “Chưa xác định khu vực” = khách của tỉnh '
                                'chưa thuộc khu vực nào. Tổng các dòng khu vực của 1 tỉnh = dòng tỉnh.', '(dùng chung ⓘ của dòng TỔNG)'),
    ('Dòng nhu cầu', 'Mỗi nhu cầu 1 dòng, gom dưới khách hàng của meeting.', '—'),
    ('Cột Người liên hệ', 'Họ tên + số điện thoại người liên hệ của khách hàng ghi trên meeting.', '—'),
    ('Cột Meeting xác định nhu cầu', 'Mã meeting sinh nhu cầu.', '—'),
    ('Cột Ngày hoàn thành meeting', 'Ngày meeting chuyển Hoàn thành (ghi 1 lần). Nhu cầu sinh bù cho dữ liệu cũ vẫn giữ ngày hoàn thành '
                                    'thật.', '—'),
    ('Cột Người chủ trì meeting', 'Người chủ trì trên meeting.', '—'),
    ('Cột Trạng thái — dòng phụ hạn', 'Chỉ nhu cầu Đang theo dõi có hạn: N = ngày hạn − hôm nay. Ngày hạn = ngày bắt đầu theo dõi + N '
                                      'ngày cấu hình của công ty lúc sinh nhu cầu. Lịch tự đóng chạy 01:25 hằng ngày nên “quá hạn” chỉ tồn '
                                      'tại tạm thời.', TIP_STATUS_COL),
    ('Cột Báo giá', 'Báo giá dịch vụ đang gắn với nhu cầu (kể cả nháp → “(nháp)”); Người xử lý = người lập báo giá, ghi khi báo giá được '
                    'duyệt.', '—'),
    ('Cột Hợp đồng', 'Hợp đồng dịch vụ lập từ báo giá đã gắn; “Duyệt dd/mm/yyyy” = ngày duyệt hợp đồng, chỉ khi nhu cầu đang Đã lập '
                     'hợp đồng.', '—'),
    ('Thứ tự dòng', 'Tỉnh theo tên A→Z (“Chưa xác định thị trường” cuối) → khu vực theo tên (“Chưa xác định khu vực” cuối) → khách hàng '
                    'theo tên → nhu cầu meeting hoàn thành mới nhất trước.', '—'),
    ('Ràng buộc khớp số', 'Khối tổng hợp = dòng TỔNG = số dòng popup cùng ô (trước khi lọc trong popup); dòng TỔNG = tổng các dòng tỉnh; '
                          'dòng tỉnh = tổng các dòng khu vực. Dev 01/12/2026 kỳ Năm nay: 341 nhu cầu = 341 Đang theo dõi = 341 dòng '
                          'popup.', '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Số ở 4 ô khối Phạm vi theo dõi', 'Danh sách nhu cầu (mục 2.5)', 'Các nhu cầu trong kỳ là những nhu cầu nào, của khách nào, ai '
     'thu thập', 'Mọi nhu cầu của tập dữ liệu; số dòng = ô Nhu cầu (ô Khách hàng / Tỉnh / Khu vực mở cùng tập, số dòng ≠ số trên ô)'),
    ('Số ở 4 ô trạng thái', 'Danh sách nhu cầu (mục 2.5)', 'Nhu cầu nào đang theo dõi / đã báo giá / đã có HĐ / đã đóng',
     'Nhu cầu ở đúng trạng thái đó; số dòng = số trên ô'),
    ('Số nhu cầu / báo giá / hợp đồng ở dòng TỔNG', 'Danh sách nhu cầu (mục 2.5)', 'Toàn bộ nhu cầu / nhu cầu đã có báo giá duyệt / '
     'nhu cầu có HĐ hiệu lực', 'Toàn tập (không theo trang); số dòng = số trên ô'),
    ('Số nhu cầu / báo giá / hợp đồng ở dòng Tỉnh / thành phố', 'Danh sách nhu cầu (mục 2.5)', 'Thị trường này có những nhu cầu nào, '
     'đã chuyển thành báo giá / HĐ chưa', 'Nhu cầu của tỉnh (nhóm “Chưa xác định thị trường” mở đúng nhóm đó); số dòng = số trên ô'),
    ('Số nhu cầu / báo giá / hợp đồng ở dòng Khu vực kinh doanh', 'Danh sách nhu cầu (mục 2.5)', 'Khu vực này có những nhu cầu nào',
     'Nhu cầu của khu vực trong tỉnh (“Chưa xác định khu vực” mở đúng nhóm đó của tỉnh); số dòng = số trên ô'),
    ('Mã meeting ở dòng nhu cầu (bảng hoặc popup)', 'Chi tiết meeting (mục 2.6)', 'Nhu cầu này từ meeting nào, họp với ai, kết luận gì',
     'Meeting sinh nhu cầu + khối “Nhu cầu làm dịch vụ”'),
    ('Mã báo giá / mã hợp đồng ở dòng nhu cầu', 'Không phải popup — chuyển sang màn chi tiết báo giá / hợp đồng dịch vụ (cùng tab)',
     'Xem chứng từ đã lập từ nhu cầu', 'Chi tiết chứng từ theo quyền của màn đó'),
    ('Số 0 ở mọi vị trí', 'Không mở — hiện mờ, không bấm được', '—', '—'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc',
       rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
       intro=dict(
           ten='Tìm kiếm và lọc báo cáo tổng hợp nhu cầu làm dịch vụ',
           mota='Khối “Bộ lọc báo cáo tổng hợp nhu cầu làm dịch vụ” thu hẹp báo cáo theo kỳ, tổ chức của người chủ trì, thị trường, khách '
                'hàng, trạng thái và người xử lý. Đổi bất kỳ ô nào là báo cáo tải lại ngay (về trang 1); danh mục các ô (trừ Kỳ, Công '
                'ty, Trạng thái) chỉ gồm giá trị có trong kỳ + phạm vi quyền + các ô khác đang chọn.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng chọn giá trị ở 1 ô lọc.\n'
                 '2. Hệ thống xoá các ô con phụ thuộc (đổi Công ty → xoá Phòng ban, Người chủ trì; đổi Phòng ban → xoá Người chủ trì; '
                 'đổi Tỉnh → xoá Khu vực kinh doanh; đổi Kỳ khác Tuỳ chọn → xoá Thời gian).\n'
                 '3. Hệ thống nạp lại đồng thời danh mục ô lọc và báo cáo, về trang 1.\n'
                 '4. Hệ thống hiển thị báo cáo mới; giá trị đang chọn không còn trong danh mục mới vẫn được giữ nhãn trên ô.',
           phu='• Chọn Kỳ = Tuỳ chọn → hiện ô Thời gian; chưa đủ 2 ngày thì chưa tải; bấm Tìm kiếm khi thiếu → báo ' + M_RANGE + '\n'
               '• Đến ngày trước Từ ngày → báo ' + M_NGUOC + ', giữ báo cáo cũ.\n'
               '• Ô Khách hàng: gõ tối thiểu 2 ký tự, tìm theo mã hoặc tên trong danh sách khách có nhu cầu (tối đa 20 gợi ý).\n'
               '• Bấm Xóa lọc → mọi ô về mặc định (Năm nay); không có V1 thì giữ công ty bị khoá.\n'
               '• Bấm Ẩn / Tìm kiếm nâng cao → thu / mở khối ô lọc.',
           dacbiet=None),
       layout=dict(menu=MENU, shot=shot('02_filter'), shot_caption='Khối Bộ lọc báo cáo tổng hợp nhu cầu làm dịch vụ',
                   extra=[(shot('02b_ky_opts'), 'Ô Kỳ theo dõi: 5 lựa chọn'),
                          (shot('02d_custom_incomplete'), 'Kỳ Tuỳ chọn chưa đủ ngày: bấm Tìm kiếm báo ' + M_RANGE),
                          (shot('02e_custom'), 'Kỳ Tuỳ chọn 01/01/2026 – 01/12/2026: dòng tóm tắt ghi “từ … đến …”'),
                          (shot('02c_status_opts'), 'Ô Trạng thái nhu cầu: 4 trạng thái')]),
       ui=[
           ('Tiêu đề khối lọc', 'Label', 'Hiển thị', '–', '–', '“Bộ lọc báo cáo tổng hợp nhu cầu làm dịch vụ”',
            ['- Ở góc trái khối lọc, kèm icon phễu', '- Icon ⓘ: “' + TIP_PANEL + '”']),
           ('Ô Kỳ theo dõi', 'Dropdown', 'Enable', 'Danh sách 5 giá trị', 'Có', 'Năm nay', [
               '- Mặc định: Năm nay; không xoá trống được', '- Tuần này', '- Tháng này', '- Năm nay', '- Năm trước',
               '- Tuỳ chọn → hiện ô Thời gian ngay sau', '- Icon ⓘ: “' + HINT_KY + '”']),
           ('Ô Thời gian', 'Datepicker', 'Enable / Ẩn', 'dd/mm/yyyy', 'Có khi Kỳ = Tuỳ chọn', 'Trống',
            ['- 1 ô chọn khoảng Từ ngày – Đến ngày', '- Chỉ hiện khi Kỳ = Tuỳ chọn; chưa đủ 2 ngày thì chưa tải báo cáo']),
           ('Ô Công ty', 'Dropdown', 'Enable / Disable', 'Danh sách', 'Không', 'Trống (V1) / công ty đang làm việc',
            ['- V1: mọi công ty, để trống = tất cả công ty', '- V2 / không quyền: khoá ở công ty đang làm việc, không xoá được',
             '- Lọc theo công ty của nhu cầu (công ty người chủ trì lúc sinh nhu cầu)', '- Icon ⓘ: “' + HINT_ORG + '”']),
           ('Ô Phòng ban', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- Phòng ban HIỆN TẠI của người chủ trì có nhu cầu trong tập; thu hẹp theo Công ty đang chọn', '- Icon ⓘ: “' + HINT_ORG + '”']),
           ('Ô Người chủ trì meeting', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            '- Nhãn “Tên - Mã phòng - Mã NV”; chỉ người có nhu cầu trong tập'),
           ('Ô Tỉnh / thành phố', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống', '- Tỉnh có nhu cầu trong tập (tỉnh theo khu vực kinh doanh)'),
           ('Ô Khu vực kinh doanh', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- Khu vực có nhu cầu trong tập', '- Đã chọn Tỉnh → chỉ khu vực thuộc tỉnh đó']),
           ('Ô Khách hàng', 'Textbox', 'Enable', '≥ 2 ký tự', 'Không', 'Trống',
            ['- Placeholder “Gõ tối thiểu 2 ký tự”', '- Gợi ý “Mã - Tên” khách có nhu cầu trong tập, tối đa 20; chọn là tải ngay',
             '- Nút × bỏ chọn']),
           ('Ô Trạng thái nhu cầu', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', 'Không', 'Trống',
            ['- Đang theo dõi', '- Đã lập báo giá', '- Đã lập hợp đồng', '- Đóng']),
           ('Ô Người xử lý nhu cầu', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống',
            ['- Người xử lý có trong tập (rỗng khi chưa có nhu cầu nào được lập báo giá duyệt)', '- Icon ⓘ: “' + HINT_HANDLER + '”']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị',
            ['- Tải lại báo cáo, về trang 1', '- Kỳ Tuỳ chọn thiếu ngày → báo ' + M_RANGE]),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mọi ô về mặc định, tải lại'),
           ('Nút Ẩn tìm kiếm nâng cao / Tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Đang mở', '- Thu / mở khối ô lọc'),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_RANGE, '- ' + M_NGUOC]),
       ],
       ev=[
           ('Chọn / xoá giá trị 1 ô lọc', 'Change',
            'Before:\n– Bỏ qua nếu giá trị không đổi; không có V1 thì bỏ qua thay đổi ô Công ty.\nDuring:\n– Xoá ô con phụ thuộc '
            '(Công ty → Phòng ban, Người chủ trì; Phòng ban → Người chủ trì; Tỉnh → Khu vực kinh doanh; Kỳ khác Tuỳ chọn → Thời gian).\n'
            '– Kỳ Tuỳ chọn chưa đủ ngày thì dừng, chưa tải.\n' + ERR + '\nAfter:\n– Nạp lại danh mục + báo cáo, trang 1; mục đang chọn '
            'không còn trong danh mục mới vẫn giữ nhãn trên ô.'),
           ('Gõ ô Khách hàng', 'Change',
            'Before:\n– Gõ tối thiểu 2 ký tự.\nDuring:\n– Lọc tại chỗ danh sách khách có nhu cầu trong tập theo mã hoặc tên (không gọi '
            'máy chủ), tối đa 20 gợi ý “Mã - Tên”.\nAfter:\n– Hiện gợi ý; không khớp thì danh sách gợi ý rỗng.'),
           ('Chọn khách hàng', 'Change',
            'Before:\n– Chọn 1 gợi ý hoặc bấm × để bỏ chọn.\nDuring:\n– Giữ nhãn khách đã chọn; Kỳ Tuỳ chọn chưa đủ ngày thì dừng.\n' +
            ERR + '\nAfter:\n– Nạp lại danh mục + báo cáo, trang 1.'),
           ('Bấm Tìm kiếm', 'Click',
            'Before:\n– Kỳ Tuỳ chọn phải đủ 2 ngày.\nDuring:\n– Thiếu → báo ' + M_RANGE + ' và dừng.\n– Máy chủ kiểm định dạng ngày '
            'dd/mm/yyyy và Đến ngày ≥ Từ ngày; sai → báo ' + M_NGUOC + '\n' + ERR + '\nAfter:\n– Tải lại danh mục + báo cáo trang 1.'),
           ('Bấm Xóa lọc', 'Click',
            'Before:\n– Không hỏi xác nhận.\nDuring:\n– Mọi ô về mặc định: Kỳ = Năm nay, ô khác trống; không có V1 thì giữ công ty bị '
            'khoá; bỏ nhãn khách hàng.\nAfter:\n– Nạp lại danh mục + báo cáo, trang 1.'),
           ('Bấm Ẩn / Tìm kiếm nâng cao', 'Click',
            'Before:\n– Nút luôn hiện ở đầu khối lọc.\nDuring:\n– Không gọi máy chủ; giá trị các ô giữ nguyên.\nAfter:\n– Thu / mở khối '
            'ô lọc; chữ nút đổi “Ẩn tìm kiếm nâng cao” ↔ “Tìm kiếm nâng cao”.'),
       ])
d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k)
d.data_table([
    ('Kỳ theo dõi / Thời gian', 'Lọc nhu cầu có ngày hoàn thành meeting nằm trong kỳ (00:00 ngày đầu → 23:59:59 ngày cuối).', HINT_KY),
    ('Công ty', 'Công ty của nhu cầu = công ty người chủ trì tại thời điểm sinh nhu cầu (thiếu thì công ty của meeting). Chỉ có hiệu '
                'lực với V1.', HINT_ORG),
    ('Phòng ban', 'Phòng ban hiện tại trên hồ sơ người chủ trì meeting.', HINT_ORG),
    ('Tỉnh / thành phố, Khu vực kinh doanh', 'Theo quy tắc tỉnh / khu vực ở BR-06.', '—'),
    ('Người xử lý nhu cầu', 'Người lập báo giá dịch vụ, ghi nhận khi báo giá được duyệt.', HINT_HANDLER),
    ('Danh mục các ô', 'Rút từ chính tập đã áp kỳ + quyền + các ô khác (mỗi ô bỏ chính nó và ô con để còn đổi được); Công ty: V1 mọi '
                       'công ty, còn lại chỉ công ty đang làm việc; Trạng thái: cố định 4 giá trị.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(ten='Cài đặt các ô lọc hiển thị',
              mota='Mỗi người dùng tự chọn ô lọc muốn thấy ở khối Bộ lọc và sắp xếp lại thứ tự; cấu hình lưu theo người dùng cho riêng '
                   'màn này (9 mục: Kỳ theo dõi, Công ty, Phòng ban, Người chủ trì meeting, Tỉnh / thành phố, Khu vực kinh doanh, Khách '
                   'hàng, Trạng thái nhu cầu, Người xử lý nhu cầu).',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm Cài đặt bộ lọc.\n2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê 9 mục kèm ô tích.\n'
                    '3. Người dùng tích / bỏ tích, kéo thả đổi thứ tự.\n4. Người dùng bấm Lưu.\n'
                    '5. Hệ thống ghi cấu hình, báo “Cập nhật thành công”, áp ngay lên khối lọc.',
              phu='• Bấm Khôi phục mặc định → tích lại đủ 9 mục theo thứ tự gốc; phải bấm Lưu mới có hiệu lực.\n'
                  '• Bấm Đóng / (x) / ra ngoài → đóng, không lưu.\n'
                  '• Ẩn 1 ô đang có giá trị thì giá trị vẫn áp; ô Thời gian đi theo ô Kỳ.',
              dacbiet=None),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('03_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc (chỉ mở, không lưu)',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Cài đặt bộ lọc”', '- Kèm nút (x) đóng'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '“Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách ô lọc', 'Table/Grid', 'Enable', '9 mục', 'Không', 'Theo cấu hình đã lưu',
        ['- Kỳ theo dõi, Công ty, Phòng ban, Người chủ trì meeting, Tỉnh / thành phố, Khu vực kinh doanh, Khách hàng, Trạng thái nhu cầu, '
         'Người xử lý nhu cầu']),
       ('Ô tích của ô lọc', 'Checkbox', 'Enable', '–', 'Không', 'Theo cấu hình đã lưu', ['- Tích: hiện', '- Bỏ tích: ẩn']),
       ('Tay nắm kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo để đổi thứ tự'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Ghi cấu hình cho người dùng, đóng cửa sổ, áp ngay'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích lại đủ 9 mục, thứ tự gốc; chưa lưu'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, bỏ thay đổi chưa lưu'),
       ('Thông báo kết quả', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- “Cập nhật thành công”', '- Lỗi: thông báo lỗi'])],
   ev=[('Bấm Cài đặt bộ lọc', 'Click',
        'Before:\n– Nút luôn hiện ở đầu khối lọc; không cần quyền riêng.\nDuring:\n– Nạp cấu hình đang lưu của người dùng cho màn này '
        '(chưa lưu lần nào → đủ 9 mục, thứ tự gốc).\nAfter:\n– Mở cửa sổ “Cài đặt bộ lọc”.'),
       ('Kéo đổi vị trí ô lọc', 'Drag',
        'Before:\n– Kéo bằng tay nắm của dòng.\nDuring:\n– Đổi thứ tự trong cửa sổ.\nAfter:\n– Chưa áp lên màn cho tới khi bấm Lưu.'),
       ('Tích / bỏ tích 1 ô lọc', 'Change',
        'Before:\n– Áp cho mọi mục.\nDuring:\n– Ghi nhận trạng thái tích trong cửa sổ.\nAfter:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình gắn với người dùng đang đăng nhập và màn này (không ảnh hưởng người khác).\nDuring:\n– Ghi cấu hình; lỗi → '
        'hiển thị thông báo lỗi.\n' + ERR + '\nAfter:\n– Hiển thị “Cập nhật thành công”; đóng cửa sổ; khối lọc chỉ còn các ô được tích, '
        'đúng thứ tự.'),
       ('Bấm Khôi phục mặc định', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Tích lại toàn bộ 9 mục, thứ tự gốc.\nAfter:\n– Chưa lưu; phải bấm Lưu.'),
       ('Bấm Đóng, (x) hoặc click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ mọi thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ, khối lọc giữ nguyên.')])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp xem và bung / thu gọn dòng',
   rule=('- Màn Danh sách và Báo cáo.', 'list'),
   intro=dict(ten='Chọn cấp muốn bung sẵn và bung / thu từng dòng của bảng chi tiết báo cáo',
              mota='Ô chọn cấp ở tiêu đề cột Thị trường / Khu vực KD / Khách hàng quyết định bảng bung sẵn tới cấp nào; mũi tên ▾ ở dòng '
                   'tỉnh / khu vực bung / thu riêng từng dòng. Chỉ là cách xem, không tải lại dữ liệu, không đổi số.',
              tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải xong.',
              chinh='1. Người dùng chọn cấp: Chỉ Tỉnh / thành phố · Đến Khu vực kinh doanh · Đến Khách hàng.\n'
                    '2. Hệ thống bung / thu mọi dòng của trang hiện tại theo cấp.\n'
                    '3. Người dùng bấm ▾ ở 1 dòng tỉnh / khu vực để thu / bung riêng dòng đó.',
              phu='• Đổi trang / đổi bộ lọc → áp lại đúng cấp đang chọn.\n• Phân trang theo tỉnh nên bung / thu không đẩy dòng sang trang khác.',
              dacbiet=None),
   layout=dict(menu=MENU, shot=shot('04a_level_opts'), shot_caption='Ô chọn cấp muốn bung ở tiêu đề cột',
               extra=[(shot('04b_level1'), 'Cấp “Chỉ Tỉnh / thành phố”'), (shot('04c_level2'), 'Cấp “Đến Khu vực kinh doanh”')]),
   ui=[('Ô chọn cấp', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', 'Không', 'Đến Khách hàng',
        ['- Mặc định: Đến Khách hàng', '- Chỉ Tỉnh / thành phố', '- Đến Khu vực kinh doanh', '- Đến Khách hàng',
         '- Rê chuột: “Chọn cấp muốn bung sẵn trong bảng”']),
       ('Tiêu đề cột Thị trường / Khu vực KD / Khách hàng', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- Chứa ô chọn cấp; tiêu đề ghim khi cuộn dọc bảng'),
       ('Mũi tên ▾ dòng tỉnh', 'Icon Button', 'Enable', '–', '–', 'Theo cấp',
        ['- Rê chuột: “Hiện khu vực kinh doanh” (đang thu) / “Ẩn khu vực kinh doanh” (đang bung)', '- Bấm → thu / bung riêng dòng tỉnh',
         '- Mũi tên xoay xuống khi đang bung']),
       ('Mũi tên ▾ dòng khu vực', 'Icon Button', 'Enable', '–', '–', 'Theo cấp',
        ['- Rê chuột: “Hiện khách hàng” / “Ẩn khách hàng”', '- Bấm → thu / bung riêng dòng khu vực']),
       ('Dòng Tỉnh / thành phố', 'Table/Grid', 'Read-only', '–', '–', 'Luôn hiện',
        ['- Cấp 1, nền xanh nhạt, vạch cấp bên trái', '- STT 1, 2… (đánh tiếp theo trang)', '- Ở mọi cấp đều hiện']),
       ('Dòng Khu vực kinh doanh', 'Table/Grid', 'Read-only', '–', '–', 'Hiện từ cấp 2',
        ['- Cấp 2, STT <tỉnh>.<khu vực>', '- Chỉ hiện khi dòng tỉnh cha đang bung']),
       ('Dòng nhu cầu (cấp Khách hàng)', 'Table/Grid', 'Read-only', '–', '–', 'Hiện ở cấp 3',
        ['- STT <tỉnh>.<khu vực>.<khách>; 1 khách nhiều nhu cầu → ô STT + tên khách gộp dọc',
         '- Chỉ hiện khi dòng khu vực cha đang bung']),
       ('Dòng TỔNG', 'Table/Grid', 'Read-only', '–', '–', 'Luôn hiện', '- Không thu / bung được; số không đổi theo cấp'),
       ('Phân trang', 'Pagination', 'Enable', '10 / 25 / 50 / 100', '–', '10',
        '- Đếm theo tỉnh nên bung / thu không đổi số trang, không đẩy dòng sang trang khác')],
   ev=[('Đổi cấp', 'Change',
        'Before:\n– Báo cáo đã có dữ liệu; chọn cấp khác cấp hiện tại.\nDuring:\n– Không gọi máy chủ; tính lại các dòng tỉnh / khu vực '
        'cần bung của TRANG hiện tại (cấp 1: không bung; cấp 2: bung tỉnh; cấp 3: bung tỉnh + khu vực).\nAfter:\n– Bảng hiển thị đúng '
        'cấp; số liệu không đổi.'),
       ('Bấm ▾ ở dòng tỉnh', 'Click',
        'Before:\n– Dòng tỉnh bất kỳ.\nDuring:\n– Đảo trạng thái bung của riêng dòng đó; ô chọn cấp giữ nguyên.\nAfter:\n– Hiện / ẩn '
        'các dòng khu vực (và nhu cầu bên dưới).'),
       ('Bấm ▾ ở dòng khu vực', 'Click',
        'Before:\n– Dòng tỉnh cha đang bung.\nDuring:\n– Đảo trạng thái bung của riêng dòng khu vực.\nAfter:\n– Hiện / ẩn các dòng '
        'nhu cầu của khu vực.'),
       ('Dữ liệu mới (đổi trang / đổi lọc)', 'System',
        'Before:\n– Báo cáo vừa tải xong.\nDuring:\n– Bỏ các thu / bung riêng lẻ trước đó.\nAfter:\n– Áp lại đúng cấp đang chọn cho '
        'trang mới.')])

# ------------------------------------------------------------ 2.5
k = fr(5, 'Xem danh sách nhu cầu (popup)',
       rule=('- Màn Danh sách, Kịch bản tìm kiếm, Bộ lọc, Sắp xếp dữ liệu bảng và Phân trang.', 'list'),
       intro=dict(
           ten='Xem danh sách nhu cầu đứng sau một con số',
           mota='Popup liệt kê phẳng từng nhu cầu của con số vừa bấm, cùng phạm vi quyền và bộ lọc của báo cáo đang hiển thị; tìm, lọc, '
                'sắp xếp, phân trang ngay trong popup trên tập dòng đã tải; In / Xuất Excel đúng danh sách đang thấy.',
           tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải xong.\n4. Người dùng bấm 1 con số > 0 (danh sách vị trí: mục 2.1.6).',
           chinh='1. Người dùng bấm 1 con số ở khối tổng hợp, dòng TỔNG, dòng tỉnh hoặc dòng khu vực.\n'
                 '2. Hệ thống mở popup, tải TOÀN BỘ nhu cầu của con số đó (lặp từng lượt 500 dòng tới hết).\n'
                 '3. Popup hiển thị danh sách, 20 dòng / trang, dòng đếm “x / y nhu cầu”.\n'
                 '4. Người dùng gõ ô tìm / chọn ô lọc → lọc ngay tại chỗ, về trang 1; bấm tiêu đề cột có mũi tên → sắp tăng / giảm.',
           phu='• Ô lọc đã bị con số cố định thì ẩn (mục 2.5.6).\n'
               '• Ô tìm không phân biệt hoa thường và dấu (riêng đ ≠ d), tìm trong tên khách, mã khách, mã meeting, mã báo giá, mã hợp đồng.\n'
               '• Có ô lọc đang áp → hiện nút Xoá lọc (icon làm mới).\n'
               '• Không còn dòng khớp → ' + M_EMPTY_POP + '\n'
               '• Mỗi lần mở là trạng thái sạch (không giữ tìm / lọc / sắp / trang của lần trước).',
           dacbiet=None),
       layout=dict(menu=MENU, modal='Danh sách nhu cầu', shot=shot('05a_drill_total'),
                   shot_caption='Popup mở từ số nhu cầu ở dòng TỔNG (“Tất cả nhu cầu”)',
                   extra=[(shot('05b_drill_status'), 'Popup mở từ ô Đang theo dõi: ẩn ô lọc trạng thái'),
                          (shot('05c_drill_province'), 'Popup mở từ dòng tỉnh: ẩn ô lọc tỉnh / thành phố')]),
       ui=[
           ('Đầu popup', 'Label', 'Hiển thị', '–', '–', 'Theo con số đã bấm',
            ['- “Bạn đang xem nhu cầu làm dịch vụ: <tiêu đề theo biến thể>” (mục 2.5.6)',
             '- Dòng dưới “y nhu cầu · Kỳ <kỳ> (<từ> – <đến>)”; đang tải: “Đang tải…”']),
           ('Nút Phóng to / ×', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Phóng toàn màn hình / đóng popup'),
           ('Ô tìm', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống',
            ['- Placeholder “Tìm khách hàng / meeting / báo giá / hợp đồng…”', '- Lọc ngay khi gõ']),
           ('Ô Tỉnh / thành phố', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Placeholder “Chọn tỉnh / thành phố”; giá trị lấy từ chính các dòng', '- Ẩn khi bấm số ở dòng tỉnh / khu vực']),
           ('Ô Khu vực kinh doanh', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Placeholder “Chọn khu vực kinh doanh”', '- Ẩn khi bấm số ở dòng khu vực']),
           ('Ô Phòng ban', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống', '- Placeholder “Chọn phòng ban” (phòng của người chủ trì)'),
           ('Ô Người chủ trì', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống', '- Placeholder “Chọn người chủ trì”'),
           ('Ô Trạng thái nhu cầu', 'Dropdown', 'Enable / Ẩn', 'Danh sách', 'Không', 'Trống',
            ['- Placeholder “Chọn trạng thái nhu cầu”', '- Ẩn khi bấm ô trạng thái']),
           ('Ô Người xử lý', 'Dropdown', 'Enable', 'Danh sách', 'Không', 'Trống', '- Placeholder “Chọn người xử lý”'),
           ('Nút Xoá lọc', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Chỉ hiện khi có ô lọc đang áp; bỏ mọi ô lọc'),
           ('Dòng đếm', 'Label', 'Hiển thị', '≥ 0', '–', 'Theo dữ liệu',
            ['- “x / y nhu cầu”', '- x = sau tìm / lọc trong popup; y = tổng nhu cầu của con số đã bấm']),
           ('Bảng danh sách', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- Cột STT · Tỉnh / thành phố · Khu vực kinh doanh · Khách hàng · Người liên hệ · Meeting xác định nhu cầu · Ngày hoàn '
             'thành · Người chủ trì · Trạng thái · Báo giá · Hợp đồng (nội dung như bảng chính — mục 2.1.3)',
             '- Sắp được: Tỉnh, Khu vực, Khách hàng, Ngày hoàn thành; ô trống luôn cuối',
             '- Mã meeting: bấm → panel Chi tiết meeting nổi trên popup (mục 2.6)',
             '- Mã báo giá / hợp đồng: bấm → chuyển sang màn chi tiết (cùng tab)']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_EMPTY_POP),
           ('Phân trang', 'Pagination', 'Enable', 'Theo lựa chọn', '–', '20 dòng / trang', '- “Hiển thị a–b / N nhu cầu” + Số dòng/trang'),
           ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- In đúng tập của con số + ô tìm / lọc đang áp (mục 2.7)'),
           ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải file ' + F_LIST + ' cùng điều kiện (mục 2.8)'),
           ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup, báo cáo giữ nguyên'),
       ],
       ev=[
           ('Mở popup', 'System',
            'Before:\n– Báo cáo đã tải xong; con số > 0; phạm vi quyền áp ở máy chủ.\nDuring:\n– Tải toàn bộ nhu cầu của con số theo bộ '
            'lọc báo cáo đang hiển thị, lặp từng lượt 500 dòng tới hết; đang tải hiện “Đang tải…”.\n' + ERR +
            '\nAfter:\n– Ẩn ô lọc đã cố định, trang 1, không giữ tìm / lọc / sắp / trang của lần trước.'),
           ('Gõ ô tìm / chọn ô lọc', 'Change',
            'Before:\n– Ô lọc chỉ có giá trị xuất hiện trong chính các dòng của popup.\nDuring:\n– Lọc tại chỗ (không gọi máy chủ); ô '
            'tìm bỏ dấu, không phân biệt hoa thường, so từng trường: tên khách, mã khách, mã meeting, mã báo giá, mã hợp đồng.\n'
            'After:\n– Về trang 1, cập nhật “x / y nhu cầu”; hiện nút Xoá lọc khi có ô đang áp; không còn dòng → ' + M_EMPTY_POP),
           ('Bấm tiêu đề cột sắp được', 'Click',
            'Before:\n– Chỉ các cột Tỉnh / thành phố, Khu vực kinh doanh, Khách hàng, Ngày hoàn thành.\nDuring:\n– Lần 1 tăng dần, lần 2 '
            'giảm dần; chữ so theo tiếng Việt, ngày so theo dd/mm/yyyy; ô trống luôn cuối.\nAfter:\n– Sắp trên toàn bộ dòng đã lọc rồi '
            'mới cắt trang.'),
           ('Bấm Xoá lọc', 'Click', 'Before:\n– Có ít nhất 1 ô lọc đang áp.\nDuring:\n– Bỏ mọi ô lọc và ô tìm của popup.\n'
                                    'After:\n– Hiện lại đủ y dòng, trang 1.'),
           ('Bấm mã meeting', 'Click', 'Before:\n– Dòng có mã meeting.\nDuring:\n– Kiểm quyền xem meeting (mục 2.6).\n'
                                      'After:\n– Mở panel Chi tiết meeting nổi trên popup, kèm khối Nhu cầu làm dịch vụ của dòng.'),
           ('Bấm In danh sách / Xuất Excel danh sách', 'Click',
            'Before:\n– Bộ lọc của con số + ô tìm / ô lọc đang áp của popup.\nDuring:\n– Máy chủ áp lại cùng điều kiện (ô tìm = cùng 5 '
            'trường).\n' + ERR + '\nAfter:\n– In: mở xem trước bản chi tiết (mục 2.7). Excel: tải ' + F_LIST + ' (mục 2.8).'),
           ('Bấm Đóng / ×', 'Click', 'Before:\n– Không hỏi xác nhận (popup chỉ đọc).\nDuring:\n– Không gọi máy chủ.\n'
                                    'After:\n– Đóng popup; báo cáo giữ bộ lọc, trang, cấp đang bung.'),
       ])
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “con số này gồm những nhu cầu nào”: của khách hàng nào, ở tỉnh / khu vực nào, ai chủ trì meeting, đang ở trạng '
    'thái nào, đã có báo giá / hợp đồng nào — để quản lý nhắc lập báo giá đúng nhu cầu, đúng hạn.',
    'Là POPUP để giữ nguyên ngữ cảnh báo cáo (bộ lọc, trang, cấp đang bung); danh sách PHẲNG (không phải cây) để tìm, lọc, sắp xếp, in '
    'và xuất đúng tập dòng đó.',
    'Khớp số: popup tải TRỌN tập dòng (không cắt trang phía máy chủ) nên số dòng y = con số đã bấm, trước khi lọc thêm trong popup; '
    'cùng phạm vi quyền + bộ lọc của báo cáo đang hiển thị. Riêng 3 ô Khách hàng / Tỉnh / Khu vực kinh doanh mở danh sách mọi nhu cầu '
    '(y = ô Nhu cầu).',
    'Từ popup làm tiếp: lọc theo tỉnh / khu vực / phòng ban / người chủ trì / trạng thái / người xử lý, mở meeting gốc, mở báo giá / hợp '
    'đồng, In hoặc Xuất Excel đúng danh sách. Mỗi lần mở là trạng thái sạch.',
])
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.p('Cùng một popup, bộ cột giống nhau; con số bấm quyết định tập dòng, tiêu đề và ô lọc bị ẩn:')
d.popup_variant_table([
    ('Ô Nhu cầu làm dịch vụ (khối tổng hợp)', 'Mọi nhu cầu của tập dữ liệu', 'Tất cả nhu cầu', 'Không ẩn ô nào'),
    ('Ô Khách hàng / Tỉnh / thành phố / Khu vực kinh doanh', 'Mọi nhu cầu của tập dữ liệu (không phải danh sách khách / tỉnh / khu vực)',
     'Khách hàng có nhu cầu / Tỉnh / thành phố có nhu cầu / Khu vực kinh doanh có nhu cầu', 'Không ẩn ô nào'),
    ('Ô 1 trạng thái (khối tổng hợp)', 'Nhu cầu đang ở trạng thái đó', 'Đang theo dõi / Đã lập báo giá / Đã lập hợp đồng / Đóng',
     'Ẩn Trạng thái nhu cầu'),
    ('Số nhu cầu ở dòng TỔNG', 'Mọi nhu cầu', 'Tất cả nhu cầu', 'Không ẩn ô nào'),
    ('Số báo giá ở dòng TỔNG', 'Nhu cầu đã có báo giá được duyệt', 'Đã có báo giá', 'Không ẩn ô nào'),
    ('Số hợp đồng ở dòng TỔNG', 'Nhu cầu ở trạng thái Đã lập hợp đồng', 'Hợp đồng có hiệu lực', 'Không ẩn ô nào'),
    ('Số nhu cầu / báo giá / hợp đồng ở dòng tỉnh', 'Như 3 dòng trên, chỉ nhu cầu của tỉnh (nhóm chưa xác định → khách chưa có tỉnh)',
     '<Tên tỉnh> | <Tên tỉnh> · Đã có báo giá | <Tên tỉnh> · Hợp đồng có hiệu lực', 'Ẩn Tỉnh / thành phố'),
    ('Số nhu cầu / báo giá / hợp đồng ở dòng khu vực', 'Như trên, chỉ nhu cầu của khu vực trong tỉnh',
     '<Tỉnh> › <Khu vực> | … · Đã có báo giá | … · Hợp đồng có hiệu lực', 'Ẩn Tỉnh / thành phố, Khu vực kinh doanh'),
])
k += 1
d.p('2.5.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Popup không có icon ⓘ riêng; các cột dùng đúng cách tính của báo cáo (mục 2.1.5).')
d.data_table([
    ('Tập dòng của popup', 'Nhu cầu của tập dữ liệu báo cáo (kỳ + quyền + bộ lọc đang hiển thị) thu hẹp theo dòng đã bấm (tỉnh / khu vực) '
                           'và chỉ tiêu đã bấm (trạng thái / đã có báo giá duyệt / HĐ hiệu lực) — mục 2.5.6.', '—'),
    ('Đầu popup — y nhu cầu · Kỳ', 'y = số dòng của tập; kỳ = kỳ của báo cáo lúc bấm.', '—'),
    ('Dòng đếm x / y', 'x = số dòng còn lại sau tìm / lọc trong popup.', '—'),
    ('Các cột', 'Như các cột cùng tên của bảng chính (2.1.5); thêm cột Tỉnh / thành phố và Khu vực kinh doanh của dòng.', '—'),
    ('Thứ tự mặc định', 'Như thứ tự dòng của bảng chính.', '—'),
])

# ------------------------------------------------------------ 2.6
k = fr(6, 'Xem chi tiết meeting (panel)',
       rule=('- Màn Xem chi tiết và Phân quyền.', 'detail'),
       intro=dict(
           ten='Xem chi tiết meeting xác định nhu cầu',
           mota='Panel trượt bên phải hiển thị chi tiết meeting (thông tin cuộc họp, khách hàng & người liên hệ, thành phần tham dự, kết '
                'luận, khảo sát nhu cầu…) kèm khối “Nhu cầu làm dịch vụ” của chính dòng đã bấm.',
           tacnhan=TN, dieukien=DK + '\n3. Người dùng bấm mã meeting (bảng hoặc popup), hoặc bấm thông báo nhu cầu sắp hết hạn.\n4. Có quyền xem '
                   'meeting (người tạo / chủ trì / thành viên / quyền meeting) hoặc meeting có nhu cầu trong phạm vi quyền báo cáo.',
           chinh='1. Người dùng bấm mã meeting.\n2. Hệ thống kiểm quyền xem meeting.\n'
                 '3. Panel mở, đầu panel nền gradient xanh; mở từ popup thì panel nổi trên popup.',
           phu='• Mở từ thông báo (“NCDV … Sắp đến hạn”): màn tra đúng nhu cầu theo quyền, BỎ QUA kỳ và bộ lọc, rồi mở panel; nhu cầu không '
               'còn / ngoài quyền → báo ' + M_NOTFOUND + '\n'
               '• Không đủ quyền xem meeting → báo không có quyền, panel không có nội dung.\n'
               '• Bấm Xem biên bản → popup xem trước biên bản cuộc họp; Xem chi tiết → mở màn chi tiết meeting ở tab mới; Sửa (nếu meeting '
               'còn sửa được) → chuyển sang màn sửa meeting.\n'
               '• Bấm × / ra ngoài panel → đóng; popup bên dưới giữ nguyên.',
           dacbiet=None),
       layout=dict(menu=MENU, modal='Chi tiết meeting', shot=shot('06b_drawer_from_popup'),
                   shot_caption='Panel chi tiết meeting mở từ popup Danh sách nhu cầu',
                   extra=[(shot('06c_drawer_block'), 'Cuối panel: khối “Nhu cầu làm dịch vụ” của dòng đã bấm')]),
       ui_kw=dict(required=False),
       ui=[
           ('Đầu panel', 'Label', 'Hiển thị', '–', 'Theo dữ liệu',
            ['- Tên meeting, badge Meeting + trạng thái, mã meeting, ngày giờ họp', '- Nền gradient xanh của báo cáo', '- Nút × đóng']),
           ('Khối Thông tin cuộc họp / Khách hàng & người liên hệ / Thành phần tham dự / Kết luận / Khảo sát nhu cầu', 'Label', 'Read-only',
            '–', 'Theo dữ liệu', '- Nội dung chuẩn của panel meeting dùng chung'),
           ('Khối Nhu cầu làm dịch vụ', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- Trạng thái (màu theo trạng thái)', '- Hạn theo dõi: “còn N ngày” / “hết hạn hôm nay” / “quá hạn N ngày”, không có → “—”',
             '- Báo giá (mã, “(nháp)” nếu nháp)', '- Người xử lý', '- Hợp đồng', '- Lý do đóng', '- Thiếu dữ liệu → “—”']),
           ('Nút Xem biên bản', 'Button', 'Enable', '–', 'Hiển thị', '- Popup xem trước biên bản cuộc họp'),
           ('Nút Xem chi tiết', 'Button', 'Enable', '–', 'Hiển thị', '- Mở màn chi tiết meeting ở tab mới'),
           ('Nút Sửa', 'Button', 'Enable / Ẩn', '–', 'Theo quy tắc meeting', '- Chỉ hiện khi meeting còn sửa được (meeting Hoàn thành thì ẩn)'),
       ],
       ev=[
           ('Bấm mã meeting', 'Click',
            'Before:\n– Kiểm quyền xem meeting: người tạo / chủ trì / thành viên / quyền xem meeting; hoặc theo quyền báo cáo: V1 → mọi '
            'meeting có nhu cầu; V2 → nhu cầu thuộc công ty đang làm việc.\n– Không đủ quyền → báo không có quyền và dừng.\n'
            'After:\n– Mở panel + khối Nhu cầu làm dịch vụ.'),
           ('Mở màn từ thông báo', 'System',
            'Before:\n– Đường dẫn có mã nhu cầu.\nDuring:\n– Gỡ mã khỏi đường dẫn (F5 không mở lại); tra nhu cầu theo quyền, bỏ qua kỳ.\n'
            'After:\n– Thấy → mở panel; không thấy → báo ' + M_NOTFOUND),
           ('Bấm Xem biên bản', 'Click',
            'Before:\n– Panel đang mở meeting.\nDuring:\n– Lấy bản in biên bản cuộc họp của meeting.\n' + ERR + '\nAfter:\n– Mở popup '
            '“Xem biên bản cuộc họp” (xem trước, có nút In).'),
           ('Bấm Xem chi tiết', 'Click', 'Before:\n– Panel đang mở meeting.\nDuring:\n– Quyền do màn chi tiết meeting tự kiểm.\n'
                                        'After:\n– Mở màn chi tiết meeting ở tab mới; báo cáo giữ nguyên.'),
           ('Bấm Sửa', 'Click', 'Before:\n– Nút chỉ hiện khi meeting còn sửa được theo quy tắc của meeting.\nDuring:\n– Không ghi dữ '
                               'liệu ở màn này.\nAfter:\n– Chuyển sang màn sửa meeting (cùng tab).'),
           ('Bấm × / ra ngoài panel', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không gọi máy chủ.\n'
                                              'After:\n– Đóng panel; bảng / popup bên dưới giữ nguyên.'),
       ])
d.p('2.6.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “nhu cầu này từ đâu ra”: meeting nào, họp với ai, ai chủ trì, kết luận và khảo sát gì — để đánh giá chất lượng '
    'nhu cầu mà không rời báo cáo.',
    'Là PANEL trượt bên phải để bảng / popup bên dưới vẫn còn; mở từ popup thì panel nổi trên popup, đóng là về đúng chỗ đang xem.',
    'Đối chiếu số: khối “Nhu cầu làm dịch vụ” lấy từ chính dòng đã bấm (trạng thái, hạn, báo giá, hợp đồng, lý do đóng) — không tính '
    'lại số nào.',
    'Người có quyền báo cáo xem được meeting có nhu cầu trong phạm vi quyền dù không chủ trì / tham dự (BR-09); là đích của thông báo '
    'nhu cầu sắp hết hạn.',
])
k += 1
d.p('2.6.%d Các biến thể theo con số bấm' % k)
d.popup_variant_table([
    ('Mã meeting ở dòng nhu cầu (bảng chính)', 'Meeting sinh nhu cầu', 'Tên meeting',
     'Không có ô lọc; theo thiết kế kèm khối Nhu cầu làm dịch vụ — HIỆN TẠI khối này KHÔNG hiện khi mở từ bảng chính (lỗi đã báo, '
     'xem BR-09)'),
    ('Mã meeting ở popup Danh sách nhu cầu', 'Meeting sinh nhu cầu', 'Tên meeting', 'Panel nổi TRÊN popup; đóng panel giữ popup'),
    ('Bấm thông báo NCDV sắp hết hạn', 'Meeting của nhu cầu trong thông báo (bỏ qua kỳ, theo quyền)', 'Tên meeting',
     'Không có ô lọc; kèm khối Nhu cầu làm dịch vụ'),
])

# ------------------------------------------------------------ 2.7
fr(7, 'In danh sách', usecase=('FR-07', 'In danh sách', 'io', A),
   rule=('- Quy tắc In / Xuất dữ liệu.', 'excel'),
   intro=dict(
       ten='In báo cáo tổng hợp nhu cầu làm dịch vụ',
       mota='Nút In danh sách ở đầu khối lọc mở cửa sổ chọn bản in: “In bảng tổng hợp” (bảng TỔNG ▸ tỉnh ▸ khu vực ▸ khách hàng ▸ nhu '
            'cầu, đủ mọi tỉnh) hoặc “In danh sách chi tiết” (mỗi nhu cầu 1 dòng); sau đó mở popup xem trước bản in A4 ngang có '
            'letterhead công ty đang làm việc. Nút In danh sách ở popup Danh sách nhu cầu in thẳng bản chi tiết của popup.',
       tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải thành công ít nhất 1 lần.',
       chinh='1. Người dùng bấm In danh sách.\n2. Hệ thống mở cửa sổ “In danh sách”, mặc định In bảng tổng hợp.\n'
             '3. Người dùng chọn bản in, bấm In.\n'
             '4. Hệ thống dựng bản in theo bộ lọc của báo cáo ĐANG HIỂN THỊ (toàn bộ, không theo trang / cấp đang thu) và mở popup xem '
             'trước.\n5. Người dùng bấm In trong popup xem trước để in.',
       phu='• Báo cáo chưa tải xong → báo ' + M_NOTREADY + '\n'
           '• Quá 2.000 nhu cầu → không dựng bản in, báo ' + M_LIMIT + '\n'
           '• In từ popup: bản chi tiết, tiêu đề phụ = tiêu đề popup, áp cả ô tìm / ô lọc của popup.\n'
           '• Bấm Hủy / (x) → đóng cửa sổ, lần mở sau về In bảng tổng hợp.',
       dacbiet='Bản in A4 ngang. Bản tổng hợp: tiêu đề “BÁO CÁO TỔNG HỢP NHU CẦU LÀM DỊCH VỤ”, dòng “Kỳ báo cáo: …”, 9 cột, dòng TỔNG / '
               'tỉnh / khu vực ghi “n nhu cầu · n báo giá · n hợp đồng”, cuối bảng “Tổng cộng: … nhu cầu · … khách hàng · … thị trường · '
               '… khu vực kinh doanh”. Bản chi tiết: 12 cột STT, Tỉnh / TP, Khu vực kinh doanh, Khách hàng, Người liên hệ, Meeting xác '
               'định nhu cầu, Ngày hoàn thành meeting, Người chủ trì meeting, Trạng thái (kèm lý do đóng), Báo giá (kèm “(nháp)”), '
               'Người xử lý, Hợp đồng.'),
   layout=dict(menu=MENU + ' => In danh sách', shot=shot('07a_print_options'), shot_caption='Cửa sổ chọn bản in',
               note='Cửa sổ In danh sách được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.',
               extra=[(shot('07b_print_preview'), 'Xem trước bản in bảng tổng hợp'),
                      (shot('07d_print_detail'), 'Xem trước bản in danh sách chi tiết'),
                      (shot('07c_print_popup'), 'In danh sách từ popup Danh sách nhu cầu')]),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“In danh sách”', '- Kèm nút (x)'),
       ('Dòng ghi chú', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '“Bản in A4 ngang, bám đúng bộ lọc báo cáo đang hiển thị.”'),
       ('Lựa chọn In bảng tổng hợp', 'Radio', 'Enable', '–', 'Có', 'Được chọn',
        '“Bảng Tỉnh / thành phố ▸ Khách hàng ▸ nhu cầu, đủ mọi tỉnh kèm dòng tổng — không theo trang hay cấp đang thu gọn trên màn.”'),
       ('Lựa chọn In danh sách chi tiết', 'Radio', 'Enable', '–', 'Có', 'Không chọn',
        '“Từng nhu cầu một dòng (tỉnh, khách hàng, người liên hệ, meeting, trạng thái, báo giá, hợp đồng), đúng bộ lọc báo cáo hiện tại.”'),
       ('Nút In', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng cửa sổ, mở popup xem trước'),
       ('Nút Hủy', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không in'),
       ('Popup xem trước bản in', 'Popup', 'Hiển thị', '–', '–', 'Ẩn',
        ['- Tiêu đề “Xem trước báo cáo tổng hợp nhu cầu làm dịch vụ” / “Xem trước danh sách nhu cầu làm dịch vụ”', '- Nút In, Đóng',
         '- Quá 2.000 dòng: báo ' + M_LIMIT])],
   ev=[('Bấm In danh sách (đầu khối lọc)', 'Click',
        'Before:\n– Báo cáo đã tải thành công; thiếu → ' + M_NOTREADY + '\nAfter:\n– Mở cửa sổ chọn bản in.'),
       ('Bấm In (cửa sổ chọn)', 'Click',
        'Before:\n– Phạm vi quyền + bộ lọc của lần tải báo cáo thành công gần nhất.\nDuring:\n– Dựng bản in toàn bộ; quá 2.000 dòng → '
        'không dựng, báo vượt mức.\nAfter:\n– Mở popup xem trước.'),
       ('Chọn bản in', 'Change', 'Before:\n– Mặc định In bảng tổng hợp mỗi lần mở cửa sổ.\nDuring:\n– Chỉ chọn được 1 trong 2.\n'
                                 'After:\n– Ghi nhận lựa chọn, chưa dựng bản in.'),
       ('Bấm In danh sách (popup)', 'Click',
        'Before:\n– Popup Danh sách nhu cầu đang mở.\nDuring:\n– Dựng bản chi tiết theo con số + ô tìm / ô lọc của popup; tiêu đề phụ = '
        'tiêu đề popup; quá 2.000 dòng → không dựng, báo vượt mức.\n' + ERR + '\nAfter:\n– Mở popup “Xem trước danh sách nhu cầu làm '
        'dịch vụ”.'),
       ('Bấm In (popup xem trước)', 'Click', 'Before:\n– Bản in đã dựng xong.\nDuring:\n– Gọi hộp thoại in của trình duyệt.\n'
                                            'After:\n– Người dùng chọn máy in / lưu PDF; màn không ghi dữ liệu.'),
       ('Bấm Hủy / (x) / Đóng xem trước', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không gọi máy chủ.\n'
                                                  'After:\n– Đóng cửa sổ; báo cáo giữ nguyên.')])

# ------------------------------------------------------------ 2.8
fr(8, 'Xuất Excel', usecase=('FR-08', 'Xuất Excel', 'io', A),
   rule=('- Quy tắc In / Xuất dữ liệu.', 'excel'),
   intro=dict(
       ten='Xuất Excel báo cáo / danh sách nhu cầu',
       mota='Nút Xuất Excel ở đầu khối lọc tải ngay file ' + F_REPORT + ' (bảng 3 cấp đủ mọi tỉnh kèm dòng TỔNG, logo công ty đang '
            'làm việc); nút Xuất Excel danh sách ở popup tải ' + F_LIST + ' (mỗi nhu cầu 1 dòng, đúng tập của popup).',
       tacnhan=TN, dieukien=DK + '\n3. Báo cáo đã tải thành công ít nhất 1 lần.',
       chinh='1. Người dùng bấm Xuất Excel.\n2. Hệ thống dựng file theo bộ lọc của báo cáo đang hiển thị (không phân trang).\n'
             '3. Trình duyệt tải file về.',
       phu='• Báo cáo chưa tải xong → báo ' + M_NOTREADY + '\n'
           '• Lỗi tạo đường tải → báo ' + M_XLS + '\n'
           '• Xuất từ popup: áp cả ô tìm / ô lọc của popup.',
       dacbiet='File báo cáo: tiêu đề “BÁO CÁO TỔNG HỢP NHU CẦU LÀM DỊCH VỤ”, “Kỳ báo cáo: …”, 9 cột như màn (cột 2 “Thị trường / Khu vực '
               'kinh doanh / Khách hàng”); dòng TỔNG / tỉnh / khu vực ghi số ở 3 cột cuối (Trạng thái, Báo giá, Hợp đồng). File danh '
               'sách: 11 cột STT, Tỉnh / TP, Khu vực kinh doanh, Khách hàng, Người liên hệ, Meeting xác định nhu cầu, Ngày hoàn thành '
               'meeting, Người chủ trì meeting, Trạng thái, Báo giá, Hợp đồng.'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('01_main'), shot_caption='Nút Xuất Excel ở đầu khối lọc (tải file ngay)',
               extra=[(shot('05a_drill_total'), 'Nút Xuất Excel danh sách ở chân popup Danh sách nhu cầu')]),
   ui=[('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ở đầu khối lọc, viền xanh lá', '- Tải ' + F_REPORT]),
       ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Ở chân popup', '- Tải ' + F_LIST]),
       ('File báo cáo — logo', 'Label', 'Hiển thị', '–', '–', 'Theo công ty', '- Logo / letterhead của công ty đang làm việc ở đầu sheet'),
       ('File báo cáo — tiêu đề và kỳ', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu',
        ['- “BÁO CÁO TỔNG HỢP NHU CẦU LÀM DỊCH VỤ”', '- “Kỳ báo cáo: <kỳ> (<từ> - <đến>)”']),
       ('File báo cáo — bảng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- 9 cột như màn: STT, Thị trường / Khu vực kinh doanh / Khách hàng, Người liên hệ (“Tên – SĐT”), Meeting xác định nhu cầu, '
         'Ngày hoàn thành meeting, Người chủ trì meeting, Trạng thái (kèm lý do đóng), Báo giá (kèm “(nháp)”), Hợp đồng',
         '- Dòng TỔNG / tỉnh / khu vực in đậm, ghi “n nhu cầu”, “n báo giá”, “n hợp đồng” ở 3 cột cuối (khác màn: màn ghi số nhu cầu ở '
         'cột Meeting)', '- Đủ mọi tỉnh, không theo trang / cấp đang thu']),
       ('File danh sách — tiêu đề', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', ['- Logo công ty đang làm việc', '- Tiêu đề “DANH SÁCH NHU CẦU LÀM DỊCH VỤ” (không ghi kỳ)']),
       ('File danh sách — bảng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- 11 cột: STT, Tỉnh / TP, Khu vực kinh doanh, Khách hàng, Người liên hệ, Meeting xác định nhu cầu, Ngày hoàn thành meeting, '
         'Người chủ trì meeting, Trạng thái, Báo giá, Hợp đồng', '- Mỗi nhu cầu 1 dòng, đúng tập của popup']),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOTREADY, '- ' + M_XLS])],
   ev=[('Bấm Xuất Excel', 'Click',
        'Before:\n– Báo cáo đã tải thành công; thiếu → ' + M_NOTREADY + '\nDuring:\n– Tải bằng đường dẫn trực tiếp (kèm phiên đăng '
        'nhập); máy chủ dựng file TOÀN BỘ tỉnh theo phạm vi quyền + bộ lọc của lần tải báo cáo thành công gần nhất.\n' + ERR +
        '\nAfter:\n– Trình duyệt tải ' + F_REPORT + '; màn không đổi.'),
       ('Bấm Xuất Excel danh sách', 'Click',
        'Before:\n– Popup Danh sách nhu cầu đang mở.\nDuring:\n– Máy chủ dựng file theo con số đã bấm + ô tìm / ô lọc của popup (kiểm '
        'lại kỳ Tuỳ chọn).\n' + ERR + '\nAfter:\n– Trình duyệt tải ' + F_LIST + '; popup giữ nguyên.'),
       ('Lỗi tạo đường tải', 'System', 'Before:\n– Áp cho cả 2 nút.\nDuring:\n– Không tạo được đường tải trên trình duyệt.\n'
                                      'After:\n– Báo ' + M_XLS + ', không tải file.'),
       ('Kết quả rỗng', 'System', 'Before:\n– Bộ lọc không có nhu cầu nào.\nDuring:\n– Vẫn dựng file.\n'
                                  'After:\n– File có logo, tiêu đề, kỳ và dòng tiêu đề cột (dòng TỔNG ghi 0).')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Báo cáo tổng hợp nhu cầu làm dịch vụ; không lặp lại các quy tắc đã có '
           'trong SRS quy tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Sinh nhu cầu làm dịch vụ', [
        '– Meeting loại “Họp tìm hiểu & giới thiệu sản phẩm” chuyển Hoàn thành, câu nhu cầu sửa chữa / bảo trì = Có → sinh 1 nhu cầu '
        '(mỗi meeting tối đa 1), trạng thái Đang theo dõi.',
        '– Công ty của nhu cầu = công ty người chủ trì lúc sinh; khách hàng lấy từ meeting.',
        '– Hạn theo dõi = ngày hoàn thành + N ngày (“Thời gian theo dõi nhu cầu dịch vụ (ngày)” của công ty, mặc định 30, chụp lúc sinh); '
        'N = 0 → không hết hạn. Dữ liệu cũ sinh bù: hạn tính từ ngày triển khai.'],
     ['Xem báo cáo']),
    ('BR-02', 'Vòng đời trạng thái', [
        '– Báo giá dịch vụ chọn nhu cầu (chỉ nhu cầu Đang theo dõi, đúng khách, chưa gắn báo giá khác): lưu nháp vẫn Đang theo dõi; '
        'báo giá được duyệt → Đã lập báo giá, Người xử lý = người lập báo giá.',
        '– Hợp đồng lập từ báo giá được duyệt → Đã lập hợp đồng; HĐ không duyệt / huỷ duyệt / đóng → Đóng (lý do tương ứng), giữ mã.',
        '– Lịch hằng ngày 01:25 đóng nhu cầu Đang theo dõi tới hạn → Đóng (Hết hạn theo dõi).',
        '– Chứng từ phía sau được duyệt luôn ghi đè trạng thái (kể cả nhu cầu đã Đóng). Báo giá hết hiệu lực giữ Đã lập báo giá.'],
     ['Xem báo cáo', 'Xem danh sách nhu cầu']),
    ('BR-03', 'Kỳ và trạng thái', [
        '– Kỳ lọc theo ngày hoàn thành meeting; bắt buộc có kỳ (mặc định Năm nay), Tuỳ chọn phải đủ 2 ngày, Đến ngày ≥ Từ ngày.',
        '– Trạng thái là trạng thái HIỆN TẠI, không phải trạng thái trong kỳ.'],
     ['Xem báo cáo', 'Tìm kiếm và lọc']),
    ('BR-04', 'Phạm vi dữ liệu', [
        '– V1 (Tổng công ty): mọi nhu cầu, ô Công ty mở.',
        '– V2 (Công ty): nhu cầu thuộc công ty đang làm việc + nhu cầu của mình ở công ty khác; ô Công ty khoá.',
        '– Không quyền: meeting mình chủ trì / tham dự + nhu cầu mình là người xử lý; ô Công ty khoá.',
        '– Áp cho mọi số liệu, danh mục ô lọc, popup, In, Excel, tra nhu cầu từ thông báo; không ngoại lệ Super admin.'],
     ['Mọi chức năng']),
    ('BR-05', 'Lọc theo tổ chức của người chủ trì', [
        '– Công ty: công ty của nhu cầu (chốt lúc sinh). Phòng ban: phòng ban hiện tại của người chủ trì.',
        '– Không lọc theo công ty / phòng ban của khách hàng hay người lập báo giá.'],
     ['Tìm kiếm và lọc']),
    ('BR-06', 'Cây Tỉnh ▸ Khu vực kinh doanh ▸ Khách hàng', [
        '– Tỉnh = tỉnh của khu vực kinh doanh nếu khách thuộc 1 khu vực (theo phường / xã), không thì tỉnh của khách; không có → “Chưa '
        'xác định thị trường” (cuối).',
        '– Khách chưa thuộc khu vực nào → “Chưa xác định khu vực” (cuối mỗi tỉnh).',
        '– Sắp: tỉnh A→Z → khu vực A→Z → khách hàng A→Z → meeting hoàn thành mới nhất trước. Phân trang theo tỉnh.'],
     ['Xem báo cáo', 'Chọn cấp xem', 'In danh sách', 'Xuất Excel']),
    ('BR-07', 'Cách đếm báo giá, hợp đồng, tỷ lệ', [
        '– Báo giá = nhu cầu có báo giá ĐƯỢC DUYỆT (báo giá nháp không tính).',
        '– Hợp đồng = nhu cầu ở trạng thái Đã lập hợp đồng (HĐ đang hiệu lực).',
        '– Khách hàng / tỉnh / khu vực đếm KHÁC NHAU; khu vực không đếm nhóm chưa xác định. Tỷ lệ = Đã lập hợp đồng ÷ tổng × 100.'],
     ['Xem báo cáo', 'Xem danh sách nhu cầu']),
    ('BR-08', 'Hiển thị hạn theo dõi', [
        '– Chỉ nhu cầu Đang theo dõi có hạn: “còn N ngày” / “hết hạn hôm nay” / “quá hạn N ngày”, chữ cam khi N < 10.',
        '– Nhu cầu Đóng hiện lý do đóng.'],
     ['Xem báo cáo', 'Xem danh sách nhu cầu', 'Xem chi tiết meeting']),
    ('BR-09', 'Xem meeting từ báo cáo', [
        '– Ngoài quy tắc xem meeting thông thường: V1 xem mọi meeting có nhu cầu; V2 xem meeting có nhu cầu thuộc công ty đang làm việc.',
        '– Panel luôn kèm khối “Nhu cầu làm dịch vụ” của dòng đã bấm. Hiện trạng 01/12/2026: mở từ bảng chính thì khối này không hiện '
        '(chỉ hiện khi mở từ popup / thông báo) — lệch thiết kế, đã báo để sửa.'],
     ['Xem chi tiết meeting']),
    ('BR-10', 'Cảnh báo sắp hết hạn', [
        '– Gửi 1 lần khi N > M > 0 và hôm nay ≥ hạn − M (M = “Cảnh báo trước khi đóng nhu cầu” của công ty).',
        '– Người nhận: người chủ trì + người tạo meeting; bấm thông báo mở màn này kèm panel meeting của nhu cầu (bỏ qua kỳ, theo quyền).'],
     ['Xem chi tiết meeting']),
    ('BR-11', 'In / Excel theo báo cáo đang hiển thị', [
        '– Dùng đúng bộ lọc của lần tải báo cáo thành công gần nhất, toàn bộ dữ liệu (không theo trang / cấp).',
        '– In tối đa 2.000 nhu cầu; Excel không giới hạn. Letterhead / logo: công ty đang làm việc.'],
     ['In danh sách', 'Xuất Excel']),
    ('BR-12', 'Chỉ đọc', [
        '– Màn không tạo / sửa / xóa dữ liệu, không có lịch sử thay đổi; số liệu đổi theo meeting, báo giá, hợp đồng (Phần 5).'],
     ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây đọc hoặc ghi ngược dữ liệu của Báo cáo tổng hợp nhu cầu làm dịch vụ (sinh nhu cầu, đổi trạng thái nhu '
    'cầu, cấu hình hạn theo dõi, tỉnh / khu vực của khách hàng, hoặc được mở từ báo cáo).')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Meeting', 'Tổng hợp meeting (biên bản meeting “Họp tìm hiểu & giới thiệu sản phẩm”, câu nhu cầu sửa chữa / bảo trì; chuyển '
                     'Hoàn thành → sinh nhu cầu; mở từ panel: Xem chi tiết, Sửa, Xem biên bản)', 'Meeting'),
    ('2', 'Bán hàng', 'Danh sách báo giá (báo giá dịch vụ SC-BD-BT: ô Nhu cầu dịch vụ gắn / gỡ nhu cầu; báo giá được duyệt → Đã lập báo '
                      'giá, ghi Người xử lý; mở từ mã báo giá)', 'Bán hàng -> Bán dịch vụ -> Báo giá dịch vụ SC-BD-BT'),
    ('3', 'Bán hàng', 'Danh sách hợp đồng (HĐ sửa chữa - bảo dưỡng - bảo trì: duyệt → Đã lập hợp đồng; không duyệt / huỷ duyệt / đóng → '
                      'Đóng; mở từ mã hợp đồng)', 'Bán hàng -> Bán dịch vụ -> HĐ Sửa chữa - Bảo dưỡng - Bảo trì'),
    ('4', 'Công việc', 'Cấu hình chung (Quy chế thu nhập kỹ thuật - công nghệ) (“Thời gian theo dõi nhu cầu dịch vụ (ngày)” và “Cảnh báo '
                       'trước khi đóng nhu cầu” theo công ty → hạn theo dõi, cảnh báo sắp hết hạn)', 'Công việc -> Thiết lập'),
    ('5', 'Danh mục dùng chung', 'Khách hàng (tỉnh, phường / xã của khách → nhóm Tỉnh / thành phố, Khu vực kinh doanh)',
     'Danh mục dùng chung -> Đối tác'),
    ('6', 'Danh mục dùng chung', 'Khu vực kinh doanh (gom phường / xã thành khu vực; tỉnh của khu vực quyết định nhóm tỉnh — BR-06)',
     'Danh mục dùng chung -> Địa lý'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
