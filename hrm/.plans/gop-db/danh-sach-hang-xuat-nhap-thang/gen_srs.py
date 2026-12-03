# -*- coding: utf-8 -*-
"""SRS màn "Báo cáo tồn hàng nhập xuất thẳng theo nhân viên" (/finance/import-direct-stocks) — form chuẩn + quy định màn BÁO
CÁO (bảng Cách lấy dữ liệu, bảng popup, Mục đích thiết kế popup, biến thể theo con số bấm) + chuẩn 04/11 (Mục lục trang riêng
căn giữa, Phần 5 bảng 4 cột STT | Nhóm | Màn hình | Đường dẫn).

Chạy: python gen_srs.py  → SRS - Hàng xuất nhập thẳng.docx (tên file theo brief; tên màn thật trên thanh đầu trang là
  "Báo cáo tồn hàng nhập xuất thẳng theo nhân viên").
Khuôn chép: ../tong-hop-xuat-nhap-ton/gen_srs.py (09/11) + ../bao-cao-nhu-cau-dich-vu/gen_srs.py (khối .rsum + popup drill).
Nguồn đọc 03/12/2026 (nhánh develop — con của gop_db — cả 2 repo):
  FE  pages/finance/import-direct-stocks/{index.vue, components/ImportDirectSummary.vue, ImportDirectTable.vue,
      ImportDirectDrillModal.vue, export-excel.js}, components/report/V2BaseReportModal.vue, utils/mixins/{reportDrillListMixin,
      reportDrillListPrintMixin, reportPrintPreviewMixin, columnCustomizationMixin}.js, V2BaseCompanyDepartmentFilter.vue,
      components/subsystem-menu/{finance,lookup}.js, components/subsystems.js.
  BE  Modules/Finance/{Services/ImportDirectStockReportService.php, Http/Controllers/V1/ImportDirectStockController.php,
      Routes/api.php (nhóm import-direct-stocks, chỉ GET), Resources/views/prints/import-direct-stock-list.blade.php},
      app/Support/Permissions/Catalog/accounting.php, Modules/Assign/Services/WarehouseExportAccountingService.php (trừ tồn).
Ảnh: ./hxnt_shots — dev-hrm 03/12/2026, DNS Admin (phạm vi Tổng công ty), _capture/capture.js chặn mọi yêu cầu ghi: 0 lọt.
Đối soát số dev 03/12/2026 (_capture/doisoat.js, chỉ GET): 11 phòng ban · 16 nhân viên · 48 mặt hàng · SL 1,013 = tổng 11 dòng phòng
  = tổng 16 dòng nhân viên = tổng 48 dòng hàng; popup Phòng ban 11 dòng / Nhân viên 16 / Mặt hàng 48 / Hàng đang giữ 48, mỗi popup
  Tổng SL 1,013.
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

TEN = 'Báo cáo tồn hàng nhập xuất thẳng theo nhân viên'
SHOTS = os.path.join(HERE, 'hxnt_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')   # HDSD dùng lại uml/overview.png
OUT = os.path.join(HERE, 'SRS - Hàng xuất nhập thẳng.docx')
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = ('Phân hệ Tài chính => Hàng hoá - Dịch vụ - Vận chuyển => Báo cáo hàng tồn kho => Báo cáo tồn hàng nhập xuất thẳng')
MENU2 = 'Phân hệ Thông báo => Thông báo => Hàng xuất nhập thẳng'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên.'
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung '
       '(SRS_Các quy tắc chung_VN_1.0), không thực hiện bước After.')
PERM = 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên'
M_LOADERR = '“Lỗi khi tải dữ liệu”'
M_EMPTY = '“Không có dữ liệu phù hợp”'
M_EMPTY_POP = '“Không có dòng nào khớp bộ lọc.”'
M_DRILLERR = '“Lỗi khi tải danh sách chi tiết.”'
M_XLS_OK = '“Xuất Excel thành công.”'
M_XLS_FAIL = '“Xuất Excel thất bại.”'
M_XLS_ERR = '“Lỗi khi xuất Excel.”'
M_NOCOL = '“Vui lòng chọn ít nhất 1 cột để in”'
M_NOPRINT = '“Không có dữ liệu để in”'
M_PRINTERR = '“Không tải được dữ liệu in”'
M_LIMIT = ('“Danh sách có N dòng, vượt mức in tối đa … dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng '
           'thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.”')
F_REPORT = 'bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.xlsx'
F_LIST = 'chi_tiet_hang_nhap_xuat_thang.xlsx'
NO_DEPT = '“Chưa gán phòng ban”'

A = 'Kế toán kho / Quản lý / Nhân viên giữ hàng'
TN = ('Mọi người dùng đăng nhập. Có quyền “%s” thì xem theo phạm vi Bộ phận / Phòng ban / Công ty / Tổng công ty; không có quyền vẫn '
      'vào được màn nhưng chỉ thấy hàng nhập thẳng của chính mình (Phần 2).' % PERM)
DK = ('1. Người dùng đăng nhập thành công.\n'
      '2. Phạm vi dữ liệu theo mức quyền “%s” (không có quyền → chỉ hàng của chính mình).\n'
      '3. Có hàng nhập thẳng còn tồn > 0 trong phạm vi thì báo cáo mới có số.' % PERM)

TIP_TITLE = ('Theo dõi hàng nhập thẳng (hàng về thẳng tay nhân viên, không qua kho) mà nhân viên còn đang giữ, gom theo Phòng ban → '
             'Nhân viên → Hàng; số lượng là tồn hiện tại theo đơn vị cơ bản. Phiếu xuất thẳng trừ vào tồn của người lập Phiếu yêu cầu '
             'xuất hàng (không phải người lập phiếu xuất). Chỉ hiện hàng còn tồn > 0. Bấm vào con số ở khối thống kê hoặc cột SL tồn '
             'để xem danh sách chi tiết.')
TIP_GOAL = ('BÁO CÁO TỒN HÀNG NHẬP XUẤT THẲNG THEO NHÂN VIÊN • Hàng NHẬP THẲNG (về thẳng tay nhân viên, không qua kho) mà nhân viên '
            'còn đang giữ — chỉ tính hàng còn tồn > 0 • Số liệu tính tại <ngày giờ>')
TIP_TON = ('TỒN HÀNG NHẬP THẲNG • Phòng ban có tồn: phòng ban có ít nhất 1 nhân viên còn giữ hàng nhập thẳng (gồm nhóm "Chưa gán phòng '
           'ban") • Nhân viên đang giữ hàng: số nhân viên còn tồn hàng nhập thẳng • Mặt hàng còn tồn: số mặt hàng khác nhau nhân viên '
           'còn đang giữ')
TIP_PB = 'THEO PHÒNG BAN • Số nhân viên của từng phòng ban còn đang giữ hàng nhập thẳng'
TIP_SL = ('SL TỒN • Số lượng hàng nhập thẳng nhân viên còn đang giữ, theo ĐVT cơ sở • Phòng ban / nhân viên / dòng TỔNG: cộng thẳng mọi '
          'mặt hàng như ERP • Bấm vào số để xem danh sách hàng đang giữ')
TIP_TONG = ('TỔNG • Toàn bộ hàng nhập thẳng còn tồn theo bộ lọc (mọi trang) • SL tồn: tổng cộng như ERP — cộng thẳng số theo ĐVT cơ sở '
            'của mọi mặt hàng')

d = SrsDoc(out=OUT, menu=MENU, route='/finance/import-direct-stocks', full_url='', img_dir=UML)
d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ Tài chính': 'menu_phanhe_tc', 'Hàng hoá - Dịch vụ - Vận chuyển': 'menu_hub_tc', 'Báo cáo hàng tồn kho': 'menu_nhom_tc',
    'Báo cáo tồn hàng nhập xuất thẳng': 'menu_muc_tc', 'Phân hệ Thông báo': 'menu_phanhe_tb', 'Thông báo': 'menu_nhom_tb',
    'Hàng xuất nhập thẳng': 'menu_muc_tb', 'Tìm kiếm nâng cao': 'btn_timkiemnangcao', 'Cài đặt bộ lọc': 'btn_caidatboloc',
    'In danh sách': 'btn_inds', 'Xuất Excel': 'btn_xuatexcel', 'Cấu hình cột hiển thị': 'btn_cauhinhcot',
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
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Báo cáo tồn hàng nhập xuất thẳng theo nhân viên (trên menu Thông báo gọi là “Hàng '
    'xuất nhập thẳng”), chuyển từ hệ thống ERP (Kế toán › Báo cáo hàng tồn kho › Báo cáo tồn hàng nhập xuất thẳng và Thông báo › Danh '
    'sách hàng xuất nhập thẳng), nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu báo cáo cho biết hàng NHẬP THẲNG (hàng về thẳng tay nhân viên, không qua kho) mà từng nhân viên CÒN ĐANG GIỮ '
    'tại thời điểm xem: thuộc phòng ban nào, nhân viên nào, mặt hàng nào, còn bao nhiêu (theo đơn vị tính cơ sở).',
    'Ghi rõ cách tính từng con số (khối thống kê, dòng TỔNG CỘNG, dòng phòng ban / nhân viên / hàng, các popup danh sách chi tiết) để '
    'người nghiệm thu đối soát được: TỔNG = cộng các phòng ban = cộng các nhân viên = cộng các dòng hàng; số trên khối thống kê = số dòng '
    'của popup mở ra.',
    'Ghi rõ các điểm GIỮ Y HỆT ERP (phạm vi 4 mức quyền, chỉ hiện hàng còn tồn > 0, cộng thẳng số lượng mọi mặt hàng ở dòng tổng) và các '
    'điểm khác ERP có chủ đích (phân trang theo phòng ban, nhóm “Chưa gán phòng ban”, khối thống kê + popup chi tiết, ô tìm nhanh, ô '
    'Công ty chỉ hiện với người xem được mọi công ty).',
])
d.p('Phạm vi chức năng (8 chức năng, đặc tả ở Phần 3):')
d.bullets([
    'Xem báo cáo (khối thống kê + bảng cây Phòng ban ▸ Nhân viên ▸ Hàng, dòng TỔNG CỘNG, phân trang theo phòng ban); Tìm kiếm và lọc (ô '
    'tìm nhanh mã / tên hàng, Thương hiệu, Hãng sản xuất, Công ty, Phòng ban, Bộ phận, Nhân viên); Cài đặt bộ lọc; Chọn cấp bung và '
    'bung / thu gọn dòng; Xem danh sách chi tiết (popup, 4 loại); Tùy chỉnh cột; In báo cáo; Xuất Excel.',
    'Không thuộc màn này: màn CHỈ ĐỌC — không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Duyệt / Không duyệt, Import Excel, Lịch sử '
    'thay đổi. Số liệu sinh ra từ phiếu nhập hàng nhập thẳng, phiếu chuyển hàng nhập thẳng và các phiếu xuất thẳng (Phần 5).',
    'Hai lối vào menu (Tài chính và Thông báo) mở CÙNG MỘT màn, cùng quyền, cùng số liệu.',
])
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Kế toán kho / quản lý theo dõi hàng đã giao thẳng cho nhân viên (không nhập kho) mà chưa xuất cho khách, để đôn đốc xuất hoặc thu '
    'hồi; biết phòng ban nào, nhân viên nào đang giữ nhiều hàng.',
    'Nhân viên kinh doanh tự xem mình còn giữ những hàng nhập thẳng nào trước khi lập Yêu cầu xuất hàng xuất thẳng (phiếu xuất thẳng '
    'trừ vào tồn của người lập Yêu cầu xuất hàng).',
    'Bản in / file Excel dùng để ký xác nhận (Người lập) hoặc gửi đối chiếu tồn với nhân viên.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Số lượng là TỒN HIỆN TẠI (không theo kỳ), theo đơn vị tính cơ sở của hàng; chỉ hiện dòng còn tồn > 0 (BR-01, BR-02).',
    'Phòng ban = phòng ban HIỆN TẠI trên hồ sơ của nhân viên giữ hàng; nhân viên chưa gán phòng ban gom vào nhóm ' + NO_DEPT + ' (BR-03).',
    'Dòng TỔNG / phòng ban / nhân viên cộng thẳng số lượng mọi mặt hàng như ERP (dù khác đơn vị tính); khối thống kê chỉ ĐẾM phòng ban / '
    'nhân viên / mặt hàng (BR-04).',
    'Phạm vi theo mức quyền “' + PERM + '”; mọi mức đều thấy thêm hàng của chính mình; không có quyền chỉ thấy hàng của mình. Màn không '
    'ghi dữ liệu nào (BR-06, BR-11).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Hàng nhập thẳng', 'Hàng mua về giao thẳng tay nhân viên (thường là nhân viên kinh doanh phụ trách hợp đồng), không nhập vào kho; '
                        'hệ thống ghi tồn theo từng nhân viên giữ hàng.'),
    ('Xuất thẳng', 'Xuất hàng nhập thẳng cho khách: phiếu xuất hàng xuất thẳng trừ tồn của người lập Yêu cầu xuất hàng.'),
    ('SL tồn', 'Số lượng nhân viên còn đang giữ tại thời điểm xem, theo ĐVT cơ sở; chỉ hiện khi > 0.'),
    ('ĐVT cơ sở', 'Đơn vị tính nhỏ nhất của hàng (hệ số 1).'),
    ('Phạm vi Tổng công ty / Công ty / Phòng ban / Bộ phận', '4 mức của quyền “' + PERM + '” (Phần 2).'),
    ('Nhóm “Chưa gán phòng ban”', 'Nhóm gom các nhân viên giữ hàng mà hồ sơ chưa có phòng ban; luôn đứng cuối.'),
    ('Cấp bung', 'Bảng hiện sẵn tới cấp nào: Chỉ phòng ban / Đến nhân viên / Đến hàng hóa.'),
    ('Popup danh sách chi tiết', 'Cửa sổ mở khi bấm 1 con số, liệt kê phẳng các dòng đứng sau con số đó.'),
    ('Trạng thái bản ghi', 'Dòng báo cáo không có trạng thái (không Khóa / Hoạt động).'),
    ('Cấu trúc phân cấp', 'Bảng cây 3 tầng: Phòng ban (số La Mã I, II…) ▸ Nhân viên (1, 2…) ▸ Hàng (1.1, 1.2…).'),
], widths=[2.0, 4.0])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn dùng 1 quyền “' + PERM + '” (phân hệ Kế toán, nhóm Báo cáo hàng tồn kho; dùng chung cho hệ thống ERP và HRM) với 4 mức phạm vi. '
    'Tên cũ trên hệ thống ERP là 4 quyền “… - tổng công ty”, “… - công ty”, “… - phòng ban”, “… - bộ phận”. Mục menu không ẩn theo quyền; '
    'màn không chặn người không có quyền mà thu hẹp dữ liệu về hàng của chính họ. Hệ thống kiểm phạm vi ở máy chủ cho mọi lần lấy số '
    'liệu, popup, in, xuất. Super admin KHÔNG được đặc cách — theo mức quyền thật được gán.')
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('—', '(Không có quyền thao tác riêng)', 'Xem báo cáo, tìm kiếm và lọc, cài đặt bộ lọc, chọn cấp bung, popup chi tiết, tùy chỉnh '
                                            'cột, In, Xuất Excel: mọi người dùng đều dùng được; chỉ khác phạm vi dữ liệu.'),
], widths=[0.8, 1.9, 3.3])
d.p('Nhóm quyền quyết định phạm vi dữ liệu:')
d.table(['Ký hiệu', 'Tên quyền', 'Phạm vi dữ liệu'], [
    ('V1', PERM + ' — mức Tổng công ty', 'Mọi hàng nhập thẳng còn tồn. Ô lọc Công ty, Phòng ban, Bộ phận, Nhân viên đều hiện.'),
    ('V2', PERM + ' — mức Công ty', 'Hàng ghi nhận cho công ty đang làm việc của người dùng + hàng của chính mình. Ẩn ô Công ty; hiện '
                                   'Phòng ban, Bộ phận, Nhân viên.'),
    ('V3', PERM + ' — mức Phòng ban', 'Hàng của nhân viên có phòng ban hiện tại thuộc các phòng người dùng quản lý hoặc phòng của chính '
                                     'người dùng + hàng của chính mình. Hiện Phòng ban, Bộ phận, Nhân viên.'),
    ('V4', PERM + ' — mức Bộ phận', 'Hàng ghi nhận cho bộ phận của người dùng + hàng của chính mình. Hiện Bộ phận, Nhân viên.'),
], widths=[0.8, 2.3, 2.9])
d.p('Có nhiều mức: lấy mức cao nhất (V1 > V2 > V3 > V4). Không có quyền: chỉ hàng nhập thẳng do chính mình đang giữ, không có ô lọc '
    'tổ chức nào. Ô Công ty chỉ được máy chủ đọc với V1; người khác gửi kèm công ty cũng bị bỏ qua.')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'V4', 'Không có quyền'], [
    ('FR-01 Xem báo cáo', '✅ mọi hàng', '✅ công ty mình', '✅ phòng mình', '✅ bộ phận mình', '✅ hàng của mình'),
    ('FR-02 Tìm kiếm và lọc', '✅ 7 ô', '✅ không ô Công ty', '✅ không ô Công ty', '✅ Bộ phận, NV', '✅ tìm, TH, HSX'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅', '✅'),
    ('FR-04 Chọn cấp bung / thu gọn', '✅', '✅', '✅', '✅', '✅'),
    ('FR-05 Xem danh sách chi tiết (popup)', '✅', '✅', '✅', '✅', '✅'),
    ('FR-06 Tùy chỉnh cột', '✅', '✅', '✅', '✅', '✅'),
    ('FR-07 In báo cáo', '✅', '✅', '✅', '✅', '✅'),
    ('FR-08 Xuất Excel', '✅', '✅', '✅', '✅', '✅'),
], widths=[2.1, 0.75, 0.8, 0.8, 0.8, 0.75])
d.p('Màn không có Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel, Lịch sử thay đổi, Duyệt nên ma trận không có các dòng đó.')
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền: mục menu vẫn hiện, mở màn bình thường (không báo lỗi quyền); báo cáo chỉ gồm hàng do chính người dùng đang giữ; '
    'khối lọc chỉ còn ô tìm nhanh, Thương hiệu, Hãng sản xuất.',
    'Không giữ hàng nhập thẳng nào: khối thống kê 0 phòng ban / 0 nhân viên / 0 mặt hàng, bảng hiện ' + M_EMPTY + '.',
    'Mở thẳng đường dẫn màn: như mở từ menu, phạm vi theo quyền.',
    'Bị đổi mức quyền khi đang mở màn: lần tải / popup / in / xuất kế tiếp áp mức mới.',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Ô Công ty', 'Chỉ V1', 'Người khác không thấy ô; máy chủ bỏ qua giá trị công ty gửi lên'),
    ('Ô Phòng ban', 'V1, V2, V3', 'Lọc theo phòng ban hiện tại của nhân viên giữ hàng'),
    ('Ô Bộ phận, Nhân viên', 'V1, V2, V3, V4', 'Không có quyền thì ẩn'),
    ('Nút In danh sách, Xuất Excel, Cấu hình cột, Cài đặt bộ lọc', 'Luôn hiện', 'Không cần quyền riêng'),
    ('Con số bấm được (khối thống kê, cột SL tồn)', 'Số > 0', 'Số 0 hiện mờ, không bấm được'),
    ('Nhóm “Chưa gán phòng ban”', 'Có nhân viên giữ hàng chưa gán phòng ban', 'Dev 03/12/2026 không có nhóm này'),
], widths=[2.0, 2.0, 2.0])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A, [0, 1, 2])],
    [('FR-01', 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên', 'view'),
     ('FR-07', 'In báo cáo', 'io'),
     ('FR-08', 'Xuất Excel', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Chọn cấp bung và bung / thu gọn dòng', 'view', 'extend', [0], None),
     ('FR-05', 'Xem danh sách chi tiết (popup)', 'view', 'extend', [0], None),
     ('FR-06', 'Tùy chỉnh cột', 'view', 'extend', [0], None)],
    'Sơ đồ Use Case tổng quan màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
k = fr(1, 'Xem báo cáo tồn hàng nhập xuất thẳng theo nhân viên',
       rule=('- Màn Danh sách, Phân trang và Báo cáo.', 'list'),
       intro=dict(
           ten='Truy cập màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên và xem báo cáo',
           mota='Mở màn và hiển thị hàng nhập thẳng các nhân viên còn đang giữ (tồn > 0) trong phạm vi quyền: dòng “Tồn hàng nhập thẳng '
                'tính đến <ngày giờ>”, khối thống kê (Phòng ban có tồn, Nhân viên đang giữ hàng, Mặt hàng còn tồn; khối Theo phòng ban '
                '— số nhân viên giữ hàng của từng phòng), bảng cây Phòng ban ▸ Nhân viên ▸ Hàng kèm dòng TỔNG CỘNG, phân trang theo '
                'PHÒNG BAN. Có 2 lối vào menu (Tài chính, Thông báo) cùng mở màn này. Màn chỉ đọc.',
           tacnhan=TN, dieukien=DK,
           chinh='1. Người dùng vào menu theo 1 trong 2 đường dẫn ở mục Layout.\n'
                 '2. Hệ thống khôi phục bộ lọc ghi tạm dưới 10 phút (nếu có), nạp danh mục ô lọc (Thương hiệu, Hãng sản xuất kể cả mục '
                 'đã khóa còn hàng tồn) và cờ phạm vi quyền.\n'
                 '3. Hệ thống cộng tồn hàng nhập thẳng theo từng (hàng × nhân viên × công ty × phòng ban × bộ phận), giữ dòng còn tồn '
                 '> 0, áp phạm vi quyền + bộ lọc, gom cây Phòng ban ▸ Nhân viên ▸ Hàng.\n'
                 '4. Hệ thống dựng khối thống kê và dòng TỔNG CỘNG trên TOÀN tập, trả 20 phòng ban của trang 1.\n'
                 '5. Hệ thống hiển thị dòng “Tồn hàng nhập thẳng tính đến …”, khối thống kê, bảng (bung sẵn tới cấp Hàng hóa), dòng '
                 '“Hiển thị 1–N / M phòng ban”.',
           phu='• Không có dòng nào → khối thống kê 0, dòng TỔNG ghi 0, bảng hiện ' + M_EMPTY + ', ẩn khối Theo phòng ban.\n'
               '• Lỗi tải → báo ' + M_LOADERR + ' (hoặc câu máy chủ trả), bảng hiện cùng câu đó.\n'
               '• Đổi bộ lọc / trang khi đang có báo cáo → giữ số cũ làm mờ tới khi có số mới.\n'
               '• Bấm Thu gọn → ẩn các ô khối thống kê, còn dòng “tính đến”; bấm Mở rộng hiện lại.\n'
               '• Bấm số trang / đổi Số dòng/trang → nạp lại đúng trang; dòng TỔNG và khối thống kê không đổi.\n'
               '• Rê chuột ⓘ cạnh tên màn trên thanh đầu trang → hiện giải thích ý nghĩa màn.\n'
               '• Phiên đăng nhập hết hạn → chuyển về màn đăng nhập.',
           dacbiet='Bảng 7 cột: STT, Phòng ban / Nhân viên / Tên hàng, SL tồn, Model, Mã hàng, Thương hiệu, ĐVT (ẩn / đổi thứ tự được qua '
                   'Tùy chỉnh cột — mục 2.6). Phân trang theo PHÒNG BAN (mặc định 20; 10 / 20 / 50 / 100) để 1 phòng không bị cắt '
                   'sang 2 trang. Thứ tự: phòng ban theo thứ tự tạo phòng, nhóm “Chưa gán phòng ban” cuối; nhân viên và hàng theo tên.'),
       layout=dict(menu=MENU, shot=shot('01_list'),
                   shot_caption='Màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên — dev 03/12/2026, 11 phòng ban · 16 nhân viên · '
                                '48 mặt hàng, SL 1,013',
                   note='Lối vào thứ 2 (cùng màn, cùng quyền, cùng số liệu): ' + MENU2 + '. Hiển thị: hàng nhập thẳng còn tồn > 0 '
                        'trong phạm vi quyền.',
                   extra=[(shot('00_menu_tc'), 'Lối vào 1: phân hệ Tài chính › Hàng hoá - Dịch vụ - Vận chuyển › Báo cáo hàng tồn kho'),
                          (shot('00_menu_tb'), 'Lối vào 2: phân hệ Thông báo › Thông báo › Hàng xuất nhập thẳng'),
                          (shot('01b_topbar_tip'), 'Icon ⓘ cạnh tên màn trên thanh đầu trang'),
                          (shot('01d_summary'), 'Khối thống kê: Tồn hàng nhập thẳng + Theo phòng ban'),
                          (shot('04_page2'), 'Số dòng/trang 10: trang 2 còn 1 phòng ban (11 phòng ban)')]),
       ui_kw=dict(required=False),
       ui=[
           ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '“Báo cáo tồn hàng nhập xuất thẳng theo nhân viên”',
            ['- Ở thanh trên cùng, cũng là tiêu đề tab trình duyệt', '- Icon ⓘ: “' + TIP_TITLE + '”']),
           ('Dòng “Tồn hàng nhập thẳng tính đến …”', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- Giờ máy chủ tính số liệu, dạng dd/mm/yyyy hh:mm', '- Icon ⓘ: “' + TIP_GOAL + '”']),
           ('Nút Thu gọn / Mở rộng', 'Button', 'Enable', '–', 'Thu gọn',
            ['- Góc phải dòng “tính đến”', '- Bấm → ẩn / hiện các ô khối thống kê', '- Không gọi lại dữ liệu']),
           ('Khối Tồn hàng nhập thẳng', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- 3 ô: Phòng ban có tồn “N phòng ban”, Nhân viên đang giữ hàng “N nhân viên”, Mặt hàng còn tồn “N mặt hàng”',
             '- Số > 0 gạch chân, bấm mở popup (mục 2.5)', '- Icon ⓘ: “' + TIP_TON + '”']),
           ('Khối Theo phòng ban', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Mỗi phòng ban có tồn 1 ô: tên phòng + “N nhân viên”', '- Bấm số → popup nhân viên của phòng (mục 2.5)',
             '- Ẩn khi không có phòng nào', '- Icon ⓘ: “' + TIP_PB + '”']),
           ('Bảng báo cáo', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Cây 3 tầng, mỗi cột mô tả ở 1 dòng bên dưới', '- Tiêu đề dính khi cuộn dọc',
             '- Cột hiển thị / thứ tự theo Tùy chỉnh cột']),
           ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng tổng: “TỔNG”', '- Phòng ban: số La Mã I, II… liên tục giữa các trang', '- Nhân viên: 1, 2… trong phòng',
             '- Hàng: <nhân viên>.<hàng>, vd 1.1']),
           ('Cột Phòng ban / Nhân viên / Tên hàng', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu',
            ['- Dòng phòng ban: tên phòng + “N nhân viên”, mũi tên ▾ bung / thu',
             '- Dòng nhân viên: họ tên + “N mặt hàng”, mũi tên ▾', '- Dòng hàng: tên hàng, thụt lề',
             '- Tiêu đề cột chứa ô chọn cấp bung (mục 2.4)']),
           ('Cột SL tồn', 'Table/Grid', 'Read-only', 'Số, tối đa 2 số lẻ', 'Theo dữ liệu',
            ['- Có ở mọi dòng (TỔNG, phòng ban, nhân viên, hàng), căn phải, dấu phẩy phân cách hàng nghìn',
             '- Gạch chân, bấm mở popup Danh sách hàng đang giữ (mục 2.5)', '- Icon ⓘ: “' + TIP_SL + '”']),
           ('Cột Model', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Chỉ ở dòng hàng; trống khi hàng chưa khai']),
           ('Cột Mã hàng', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Chỉ ở dòng hàng']),
           ('Cột Thương hiệu', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- Chỉ ở dòng hàng; trống khi chưa khai']),
           ('Cột ĐVT', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', ['- ĐVT cơ sở của hàng, chỉ ở dòng hàng']),
           ('Dòng TỔNG CỘNG', 'Label', 'Read-only', '≥ 0', 'Theo dữ liệu',
            ['- Nền cam, ngay dưới tiêu đề: “TỔNG CỘNG · N phòng ban · N nhân viên”', '- SL tồn = toàn tập (mọi trang)',
             '- Icon ⓘ: “' + TIP_TONG + '”']),
           ('Dòng “Hiển thị a–b / N phòng ban”', 'Label', 'Read-only', '–', 'Theo dữ liệu',
            ['- a–b: thứ tự phòng ban của trang đang xem', '- N: tổng phòng ban có tồn']),
           ('Ô Số dòng/trang', 'Dropdown', 'Enable', 'Danh sách 4 giá trị', '20',
            ['- Lựa chọn: 10, 20, 50, 100 (phòng ban)', '- Đổi → về trang 1, nạp lại']),
           ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1',
            ['- Nút «, ‹, số trang, ›, »', '- Giữ bộ lọc và cấp bung khi đổi trang']),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn',
            ['- Không có dữ liệu: ' + M_EMPTY, '- Đang tải lần đầu: “Đang tải dữ liệu...”']),
           ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn',
            ['- Lỗi tải: câu máy chủ trả hoặc ' + M_LOADERR, '- Hết phiên đăng nhập: chuyển về màn đăng nhập']),
       ],
       ev=[('Mở màn hình', 'System',
            'Before:\n– Không chặn theo quyền; xác định mức phạm vi của người dùng (V1–V4 hoặc không có quyền).\n'
            '– Có bộ lọc ghi tạm dưới 10 phút → khôi phục.\n'
            'During:\n– Nạp danh mục Thương hiệu / Hãng sản xuất và cờ phạm vi (quyết định ô tổ chức nào hiện).\n'
            '– Tính tồn hàng nhập thẳng > 0 theo phạm vi + bộ lọc, gom cây, dựng khối thống kê.\n' + ERR + '\n'
            'After:\n– Hiển thị dòng “tính đến”, khối thống kê, bảng trang 1 (20 phòng ban), bung sẵn tới cấp Hàng hóa.'),
           ('Bấm Thu gọn hoặc Mở rộng', 'Click',
            'Before:\n– Chỉ khi đã có báo cáo.\nDuring:\n– Ẩn / hiện các ô khối thống kê, không gọi lại dữ liệu.\n'
            'After:\n– Chữ nút đổi “Thu gọn” ↔ “Mở rộng”.'),
           ('Bấm số trang hoặc nút tiến lùi', 'Click',
            'Before:\n– Giữ nguyên bộ lọc, cấp bung.\nDuring:\n– Lấy lại báo cáo cho trang mới (mỗi trang N phòng ban đầy đủ nhân viên '
            'và hàng).\n' + ERR + '\nAfter:\n– Hiển thị trang mới, STT phòng ban tiếp tục; dòng TỔNG, khối thống kê không đổi.'),
           ('Đổi Số dòng/trang', 'Change',
            'Before:\n– Chọn 10, 20, 50 hoặc 100.\nDuring:\n– Ghi nhận số phòng ban mỗi trang.\nAfter:\n– Về trang 1 và nạp lại.'),
           ('Rê chuột vào biểu tượng ⓘ', 'Hover',
            'Before:\n– Ở tên màn trên thanh đầu trang, dòng “tính đến”, khối Tồn hàng nhập thẳng, khối Theo phòng ban, dòng TỔNG '
            'CỘNG, tiêu đề cột SL tồn.\nDuring:\n– Lấy nội dung giải thích.\nAfter:\n– Hiện khung giải thích (nguyên văn ở mục 2.1.5).'),
           ('Bấm con số > 0', 'Click',
            'Before:\n– Ở khối thống kê hoặc cột SL tồn.\nDuring:\n– Mở popup danh sách chi tiết tương ứng.\nAfter:\n– Xem mục 2.5.'),
           ('Phiên đăng nhập hết hạn khi thao tác', 'System',
            'Before:\n– Áp cho mọi lần nạp báo cáo, popup, in, xuất.\nDuring:\n– Máy chủ từ chối yêu cầu.\n'
            'After:\n– Chuyển về màn đăng nhập, không hiện dữ liệu.')])

d.p('2.1.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột và nội dung icon ⓘ (nguyên văn trên giao diện). “Tập dữ liệu” là các '
    'dòng tồn hàng nhập thẳng: cộng mọi lần ghi tăng (phiếu nhập hàng nhập thẳng, phiếu chuyển hàng nhập thẳng — bên nhận) và ghi giảm '
    '(phiếu xuất hàng xuất thẳng, phiếu chuyển hàng nhập thẳng — bên chuyển) theo từng hàng × nhân viên × công ty × phòng ban × bộ phận, '
    'chỉ giữ dòng còn tồn > 0, sau khi áp phạm vi quyền (Phần 2) và bộ lọc. Số liệu là tồn hiện tại tại giờ “tính đến”, không theo kỳ.')
d.data_table([
    ('Dòng “Tồn hàng nhập thẳng tính đến …”', 'Giờ máy chủ tính số liệu (dd/mm/yyyy hh:mm).', TIP_GOAL),
    ('Ô Phòng ban có tồn', 'Đếm phòng ban (theo phòng ban HIỆN TẠI của nhân viên giữ hàng) có ít nhất 1 dòng tồn; nhóm “Chưa gán phòng '
                           'ban” tính là 1. = N ở dòng TỔNG “N phòng ban” = N ở “Hiển thị a–b / N phòng ban” = số dòng popup Danh sách '
                           'phòng ban có tồn. Dev 03/12/2026: 11.', TIP_TON),
    ('Ô Nhân viên đang giữ hàng', 'Đếm nhân viên KHÁC NHAU có ít nhất 1 dòng tồn. = “N nhân viên” ở dòng TỔNG = số dòng popup Danh sách '
                                  'nhân viên đang giữ hàng. Dev: 16.', '(dùng chung ⓘ của khối)'),
    ('Ô Mặt hàng còn tồn', 'Đếm mặt hàng KHÁC NHAU (1 hàng nhiều nhân viên giữ tính 1). = số dòng popup Danh sách mặt hàng còn tồn. '
                           'Dev: 48.', '(dùng chung ⓘ của khối)'),
    ('Khối Theo phòng ban — số của 1 phòng', 'Đếm nhân viên khác nhau của phòng còn giữ hàng; = “N nhân viên” ở dòng phòng ban trong '
                                             'bảng (vd PHÒNG THIẾT BỊ Ô TÔ 1: 3).', TIP_PB),
    ('Cột SL tồn — dòng hàng', 'Tổng số lượng còn tồn của mặt hàng do nhân viên đó giữ (cộng các lần nhập / chuyển / xuất), theo ĐVT cơ '
                               'sở; chỉ hiện khi > 0.', TIP_SL),
    ('Cột SL tồn — dòng nhân viên / phòng ban', 'Cộng thẳng SL tồn các dòng hàng bên dưới (cộng cả các hàng khác ĐVT, như ERP). Vd '
                                                'PHÒNG THIẾT BỊ Ô TÔ 1 = 2 + 1 + 2 = 5.', '(dùng chung ⓘ của cột SL tồn)'),
    ('Dòng TỔNG CỘNG', 'Cộng SL tồn TOÀN tập (mọi trang) = cộng các dòng phòng ban = cộng các dòng nhân viên = cộng các dòng hàng. Dev '
                       '03/12/2026: 1,013.', TIP_TONG),
    ('“N mặt hàng” ở dòng nhân viên', 'Số dòng hàng bên dưới nhân viên (1 hàng ghi nhận cho 2 công ty / bộ phận khác nhau hiện 2 dòng).',
     '—'),
    ('Cột Model / Mã hàng / Thương hiệu / ĐVT', 'Lấy từ danh mục hàng hóa hiện tại; ĐVT = đơn vị cơ sở của hàng.', '—'),
    ('Thứ tự dòng', 'Phòng ban theo thứ tự tạo phòng, “Chưa gán phòng ban” cuối; nhân viên và hàng theo tên (cách so chữ hiện tại đưa '
                    'tên bắt đầu bằng chữ có dấu như Đ… xuống sau — xem BR-05).', '—'),
    ('Ràng buộc khớp số', 'TỔNG = Σ phòng ban = Σ nhân viên = Σ dòng hàng; mỗi ô khối thống kê = số dòng popup mở từ ô đó (trước khi tìm '
                          'trong popup); Tổng SL ở đầu popup = SL tồn của con số đã bấm. Dev 03/12/2026: 1,013 / 11 / 16 / 48 đều khớp.',
     '—'),
])
k += 1
d.p('2.1.%d Danh sách popup mở từ số liệu' % k)
d.popup_table([
    ('Ô Phòng ban có tồn (khối thống kê)', 'Danh sách chi tiết — loại Phòng ban (mục 2.5)', 'Những phòng nào đang có người giữ hàng nhập '
     'thẳng, mỗi phòng mấy người, mấy mặt hàng, bao nhiêu', 'Mỗi phòng ban 1 dòng: Phòng ban, Số nhân viên, Số mặt hàng, SL tồn'),
    ('Ô Nhân viên đang giữ hàng', 'Danh sách chi tiết — loại Nhân viên (mục 2.5)', 'Ai đang giữ hàng, giữ bao nhiêu',
     'Mỗi nhân viên 1 dòng: Phòng ban, Nhân viên, Số mặt hàng, SL tồn'),
    ('Ô Mặt hàng còn tồn', 'Danh sách chi tiết — loại Mặt hàng (mục 2.5)', 'Những mặt hàng nào còn nằm ở tay nhân viên, tổng bao nhiêu',
     'Mỗi mặt hàng 1 dòng: Mã, Tên, Model, Thương hiệu, ĐVT, Số nhân viên, SL tồn'),
    ('Số ở khối Theo phòng ban', 'Danh sách chi tiết — loại Nhân viên của 1 phòng (mục 2.5)', 'Phòng này những ai đang giữ hàng',
     'Nhân viên của phòng: Nhân viên, Số mặt hàng, SL tồn'),
    ('SL tồn ở dòng TỔNG / phòng ban / nhân viên / hàng', 'Danh sách chi tiết — loại Hàng đang giữ (mục 2.5)', 'Con số này gồm những '
     'dòng hàng nào của ai', 'Từng dòng hàng × nhân viên; cột đã cố định theo dòng bấm thì ẩn'),
    ('Số 0', 'Không mở — hiện mờ, không bấm được', '—', '—'),
])

# ------------------------------------------------------------ 2.2
k = fr(2, 'Tìm kiếm và lọc',
       rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
       intro=dict(ten='Tìm kiếm và lọc báo cáo tồn hàng nhập xuất thẳng',
                  mota='Khối “Bộ lọc danh sách” thu hẹp báo cáo theo mã / tên hàng (ô tìm nhanh), Thương hiệu, Hãng sản xuất và tổ '
                       'chức của nhân viên giữ hàng (Công ty, Phòng ban, Bộ phận, Nhân viên — hiện theo mức quyền). Ô chọn áp ngay khi '
                       'đổi; ô tìm nhanh áp khi bấm Enter hoặc nút Tìm kiếm. Bộ lọc áp cho cả khối thống kê, bảng, popup, In, Excel.',
                  tacnhan=TN, dieukien=DK,
                  chinh='1. Người dùng gõ mã hoặc tên hàng vào ô tìm nhanh rồi bấm Enter / Tìm kiếm, hoặc chọn giá trị ở 1 ô lọc.\n'
                        '2. Hệ thống về trang 1, tải lại báo cáo theo toàn bộ điều kiện (VÀ giữa các ô).\n'
                        '3. Hệ thống ghi tạm bộ lọc trên trình duyệt (giữ 10 phút, mở lại màn / F5 khôi phục).\n'
                        '4. Hệ thống hiển thị khối thống kê, dòng TỔNG và bảng theo điều kiện mới.',
                  phu='• Không có kết quả → khối thống kê 0, dòng TỔNG “0 phòng ban · 0 nhân viên” SL 0, bảng ' + M_EMPTY + '.\n'
                      '• Gõ ô tìm nhanh mà chưa bấm Enter / Tìm kiếm → báo cáo chưa đổi.\n'
                      '• Ô tìm không phân biệt hoa thường và có dấu / không dấu (gõ “dau thuy” ra “Dầu thủy lực…”), tìm chứa trong '
                      'mã hàng HOẶC tên hàng.\n'
                      '• Đổi Công ty → xóa Phòng ban, Bộ phận, Nhân viên; đổi Phòng ban → xóa Bộ phận, Nhân viên.\n'
                      '• Công tắc 🔒 trên nhãn ô → hiện cả mục đã khóa (thương hiệu, hãng, phòng ban… ngừng hoạt động).\n'
                      '• Bấm Xóa lọc → bỏ mọi ô, xóa bộ lọc ghi tạm, nạp lại.\n'
                      '• Bấm Ẩn / Tìm kiếm nâng cao → thu / mở hàng ô lọc.',
                  dacbiet='Ô Phòng ban lọc theo phòng ban HIỆN TẠI của nhân viên giữ hàng; Công ty và Bộ phận lọc theo công ty / bộ phận ghi '
                          'trên dòng tồn; Nhân viên lọc đúng người giữ hàng. Ký tự đặc biệt “%”, “_” trong ô tìm được hiểu như ký tự đại '
                          'diện của tìm chứa (giữ như ERP).'),
       layout=dict(menu=MENU + ' => Tìm kiếm nâng cao', shot=shot('02_filter'),
                   shot_caption='Khối Bộ lọc danh sách mở đủ 6 ô (DNS Admin — phạm vi Tổng công ty)',
                   extra=[(shot('02c_search'), 'Tìm “ENEO-800”: còn 1 phòng · 1 nhân viên · SL 800'),
                          (shot('02e_dept'), 'Lọc Phòng ban = PHÒNG DỰ ÁN TRỌNG ĐIỂM: 1 phòng · 3 nhân viên · SL 117'),
                          (shot('02d_empty'), 'Tìm mã không tồn tại: khối thống kê 0, bảng “Không có dữ liệu phù hợp”')]),
       ui=[('Tiêu đề khối', 'Label', 'Hiển thị', '–', '–', '“Bộ lọc danh sách”', ['- Kèm biểu tượng phễu']),
           ('Ô tìm nhanh', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống',
            ['- Placeholder “Tìm theo mã hàng, tên hàng”', '- Áp khi bấm Enter hoặc nút Tìm kiếm', '- Nút × xóa nhanh nội dung']),
           ('Thương hiệu', 'Dropdown', 'Enable', 'Danh mục thương hiệu', 'Không', 'Trống',
            ['- Chọn 1', '- Mặc định ẩn thương hiệu đã khóa; công tắc 🔒 “Hiện cả thương hiệu đã khoá”', '- Đổi → nạp lại ngay']),
           ('Hãng sản xuất', 'Dropdown', 'Enable', 'Danh mục hãng', 'Không', 'Trống',
            ['- Chọn 1', '- Công tắc 🔒 hiện cả hãng đã khóa', '- Đổi → nạp lại ngay']),
           ('Công ty', 'Dropdown', 'Enable / Ẩn', 'Danh sách công ty', 'Không', 'Trống',
            ['- Chỉ hiện với V1', '- Đổi → xóa Phòng ban, Bộ phận, Nhân viên', '- Quyết định letterhead bản in']),
           ('Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Danh sách theo quyền', 'Không', 'Trống',
            ['- Hiện với V1, V2, V3', '- Lọc theo phòng ban hiện tại của nhân viên giữ hàng']),
           ('Bộ phận', 'Dropdown', 'Enable / Ẩn', 'Danh sách theo quyền', 'Không', 'Trống', ['- Hiện với V1–V4']),
           ('Nhân viên', 'Dropdown', 'Enable / Ẩn', 'Danh sách theo quyền', 'Không', 'Trống',
            ['- Hiện với V1–V4', '- Nhãn “Tên - Mã phòng - Mã NV”']),
           ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Áp ô tìm nhanh, về trang 1, nạp lại']),
           ('Nút Xóa lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Bỏ mọi ô và ô tìm, xóa bộ lọc ghi tạm, nạp lại']),
           ('Nút Tìm kiếm nâng cao / Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Thu gọn',
            ['- Mở / thu hàng ô lọc', '- Mặc định thu gọn (chỉ còn ô tìm nhanh)']),
           ('Kết quả rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_EMPTY])],
       ev=[('Gõ ô tìm nhanh rồi bấm Enter / Tìm kiếm', 'Click',
            'Before:\n– Bỏ khoảng trắng 2 đầu; trống = không lọc chữ.\nDuring:\n– Tìm chứa trong mã hàng hoặc tên hàng, không phân biệt '
            'hoa thường / dấu.\n' + ERR + '\nAfter:\n– Về trang 1, nạp lại khối thống kê + bảng, ghi tạm bộ lọc.'),
           ('Chọn / bỏ giá trị 1 ô chọn', 'Change',
            'Before:\n– Bỏ qua nếu giá trị không đổi.\nDuring:\n– Xóa ô con phụ thuộc (Công ty → Phòng ban, Bộ phận, Nhân viên; Phòng '
            'ban → Bộ phận, Nhân viên); máy chủ bỏ qua ô Công ty nếu không phải V1.\n' + ERR + '\nAfter:\n– Về trang 1, nạp lại, ghi '
            'tạm bộ lọc.'),
           ('Bật công tắc 🔒 trên nhãn ô', 'Click',
            'Before:\n– Ô Thương hiệu / Hãng sản xuất / ô tổ chức.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Danh sách hiện thêm mục '
            'đã khóa (có 🔒); tắt thì ẩn lại.'),
           ('Bấm Xóa lọc', 'Click',
            'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ mọi ô và ô tìm, xóa bộ lọc ghi tạm.\nAfter:\n– Nạp lại trang 1 toàn phạm vi.'),
           ('Bấm Tìm kiếm nâng cao / Ẩn tìm kiếm nâng cao', 'Click',
            'Before:\n– Nút luôn hiện ở đầu khối lọc.\nDuring:\n– Không gọi máy chủ, giữ giá trị các ô.\nAfter:\n– Mở / thu hàng ô lọc; '
            'chữ nút đổi tương ứng; trạng thái thu / mở được ghi tạm.'),
           ('Mở lại màn trong 10 phút', 'System',
            'Before:\n– Có bộ lọc ghi tạm.\nDuring:\n– Khôi phục giá trị các ô.\nAfter:\n– Báo cáo nạp theo bộ lọc cũ; quá 10 phút '
            'thì về mặc định.')])
d.p('2.2.%d Cách lấy dữ liệu của ô lọc' % k)
d.data_table([
    ('Ô tìm nhanh', 'Mã hàng HOẶC tên hàng chứa chuỗi gõ (không phân biệt hoa thường, dấu). Vd “ENEO-800” → 1 dòng SL 800.', '—'),
    ('Thương hiệu / Hãng sản xuất', 'Thương hiệu / hãng của hàng trong danh mục hàng hóa. Danh sách ô: mọi mục đang hoạt động + mục đã '
                                    'khóa còn được dùng.', '—'),
    ('Công ty', 'Công ty ghi trên dòng tồn (công ty nhập / nhận hàng). Chỉ hiệu lực với V1.', '—'),
    ('Phòng ban', 'Phòng ban hiện tại trên hồ sơ nhân viên giữ hàng (không phải phòng lúc nhập). Dev: PHÒNG DỰ ÁN TRỌNG ĐIỂM → 3 '
                  'nhân viên · SL 117.', '—'),
    ('Bộ phận / Nhân viên', 'Bộ phận ghi trên dòng tồn / người đang giữ hàng.', '—'),
])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(ten='Cài đặt các ô lọc hiển thị',
              mota='Mỗi người dùng tự chọn ô lọc muốn thấy ở khối Bộ lọc danh sách và sắp xếp lại thứ tự; cấu hình lưu theo người dùng cho '
                   'riêng màn này. Danh sách gồm 3 mục: Thương hiệu, Hãng sản xuất, Công ty – Phòng ban (cụm ô tổ chức Công ty / Phòng '
                   'ban / Bộ phận / Nhân viên, hiện theo mức quyền). Ô tìm nhanh luôn hiện, không nằm trong cài đặt.',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm Cài đặt bộ lọc.\n2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê 3 mục kèm ô tích.\n'
                    '3. Người dùng tích / bỏ tích, kéo thả đổi thứ tự.\n4. Người dùng bấm Lưu.\n'
                    '5. Hệ thống ghi cấu hình, báo “Cập nhật thành công”, áp ngay lên khối lọc.',
              phu='• Bấm Khôi phục mặc định → tích lại đủ 3 mục theo thứ tự gốc; phải bấm Lưu mới có hiệu lực.\n'
                  '• Bấm Đóng / (x) / ra ngoài → đóng, không lưu.\n'
                  '• Ẩn 1 ô đang có giá trị thì giá trị vẫn áp cho báo cáo cho tới khi bấm Xóa lọc.\n'
                  '• Cấu hình gắn với từng người dùng, không ảnh hưởng người khác.',
              dacbiet='Tài liệu chỉ mở cửa sổ để chụp, không bấm Lưu trên môi trường dev.'),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('10_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc (chỉ mở, không lưu)',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Cài đặt bộ lọc”', '- Kèm nút (x) đóng'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '“Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách ô lọc', 'Table/Grid', 'Enable', '3 mục', 'Không', 'Theo cấu hình đã lưu',
        ['- Thương hiệu', '- Hãng sản xuất', '- Công ty – Phòng ban']),
       ('Ô tích của ô lọc', 'Checkbox', 'Enable', '–', 'Không', 'Theo cấu hình đã lưu', ['- Tích: hiện', '- Bỏ tích: ẩn']),
       ('Tay nắm kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo để đổi thứ tự'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Ghi cấu hình cho người dùng, đóng cửa sổ, áp ngay'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích lại đủ 3 mục, thứ tự gốc; chưa lưu'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, bỏ thay đổi chưa lưu'),
       ('Nút (x) đóng cửa sổ', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Như nút Đóng, không lưu'),
       ('Nút Cài đặt bộ lọc (đầu khối lọc)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở cửa sổ; không cần quyền riêng'),
       ('Ô tìm nhanh', 'Textbox', 'Enable', '–', '–', 'Luôn hiện', '- Không nằm trong danh sách cài đặt, không ẩn được'),
       ('Thông báo kết quả', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- “Cập nhật thành công”', '- Lỗi: thông báo lỗi'])],
   ev=[('Bấm Cài đặt bộ lọc', 'Click',
        'Before:\n– Nút luôn hiện ở đầu khối lọc; không cần quyền riêng.\nDuring:\n– Nạp cấu hình đang lưu của người dùng cho màn này '
        '(chưa lưu lần nào → đủ 3 mục, thứ tự gốc).\nAfter:\n– Mở cửa sổ “Cài đặt bộ lọc”.'),
       ('Kéo đổi vị trí ô lọc', 'Drag',
        'Before:\n– Kéo bằng tay nắm của dòng.\nDuring:\n– Đổi thứ tự trong cửa sổ.\nAfter:\n– Chưa áp lên màn cho tới khi bấm Lưu.'),
       ('Tích / bỏ tích 1 ô lọc', 'Change',
        'Before:\n– Áp cho mọi mục.\nDuring:\n– Ghi nhận trạng thái tích trong cửa sổ.\nAfter:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình gắn với người dùng đang đăng nhập và màn này.\nDuring:\n– Ghi cấu hình; lỗi → hiển thị thông báo lỗi.\n' +
        ERR + '\nAfter:\n– Hiển thị “Cập nhật thành công”; đóng cửa sổ; khối lọc chỉ còn các ô được tích, đúng thứ tự.'),
       ('Bấm Khôi phục mặc định', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Tích lại toàn bộ 3 mục, thứ tự gốc.\nAfter:\n– Chưa lưu; phải bấm Lưu.'),
       ('Bấm Đóng, (x) hoặc click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ mọi thay đổi chưa lưu.\nAfter:\n– Đóng cửa sổ, khối lọc giữ nguyên.')])

# ------------------------------------------------------------ 2.4
fr(4, 'Chọn cấp bung và bung / thu gọn dòng',
   rule=('- Màn Danh sách và Báo cáo.', 'list'),
   intro=dict(ten='Chọn cấp muốn bung sẵn và bung / thu từng dòng của bảng cây',
              mota='Ô chọn cấp nằm trong tiêu đề cột “Phòng ban / Nhân viên / Tên hàng” quyết định bảng bung sẵn tới cấp nào: Chỉ phòng '
                   'ban · Đến nhân viên · Đến hàng hóa (mặc định). Mũi tên ▾ ở dòng phòng ban / nhân viên bung hoặc thu riêng dòng đó. '
                   'Chỉ là cách xem: không tải lại dữ liệu, không đổi số, dòng TỔNG và khối thống kê giữ nguyên.',
              tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong.',
              chinh='1. Người dùng chọn cấp ở ô chọn cấp.\n'
                    '2. Hệ thống bung / thu mọi dòng của trang hiện tại theo cấp.\n'
                    '3. Người dùng bấm ▾ ở 1 dòng phòng ban / nhân viên để thu / bung riêng dòng đó.',
              phu='• Đổi trang / đổi bộ lọc → áp lại đúng cấp đang chọn cho dữ liệu mới.\n'
                  '• Phân trang theo phòng ban nên bung / thu không đẩy dòng sang trang khác, không đổi số trang.\n'
                  '• Dòng phòng ban ở cấp “Chỉ phòng ban” vẫn hiện SL tồn và “N nhân viên”, bấm SL tồn vẫn mở popup.',
              dacbiet=None),
   layout=dict(menu=MENU, shot=shot('03a_level_opts'), shot_caption='Ô chọn cấp bung trong tiêu đề cột: 3 lựa chọn',
               extra=[(shot('03b_level1'), 'Cấp “Chỉ phòng ban”: 11 dòng phòng ban'),
                      (shot('03c_level2'), 'Cấp “Đến nhân viên”')]),
   ui=[('Ô chọn cấp', 'Dropdown', 'Enable', 'Danh sách 3 giá trị', 'Không', 'Đến hàng hóa',
        ['- Chỉ phòng ban', '- Đến nhân viên', '- Đến hàng hóa (mặc định)']),
       ('Tiêu đề cột Phòng ban / Nhân viên / Tên hàng', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- Chứa ô chọn cấp; dính khi cuộn dọc'),
       ('Mũi tên ▾ dòng phòng ban', 'Icon Button', 'Enable', '–', '–', 'Theo cấp',
        ['- Bấm → thu / bung riêng các dòng nhân viên của phòng', '- Mũi tên xoay khi đang bung']),
       ('Mũi tên ▾ dòng nhân viên', 'Icon Button', 'Enable', '–', '–', 'Theo cấp', ['- Bấm → thu / bung riêng các dòng hàng']),
       ('Dòng phòng ban', 'Table/Grid', 'Read-only', '–', '–', 'Luôn hiện',
        ['- Cấp 1, nền xanh nhạt, vạch cấp bên trái', '- STT số La Mã', '- Ở mọi cấp đều hiện']),
       ('Dòng nhân viên', 'Table/Grid', 'Read-only', '–', '–', 'Hiện từ cấp 2', ['- Chỉ hiện khi dòng phòng ban cha đang bung']),
       ('Dòng hàng', 'Table/Grid', 'Read-only', '–', '–', 'Hiện ở cấp 3', ['- Chỉ hiện khi dòng nhân viên cha đang bung']),
       ('Dòng TỔNG CỘNG', 'Table/Grid', 'Read-only', '–', '–', 'Luôn hiện', '- Không thu / bung được; số không đổi theo cấp'),
       ('Phân trang', 'Pagination', 'Enable', '10 / 20 / 50 / 100', '–', '20', '- Đếm theo phòng ban, không đổi khi bung / thu'),
       ('Cột SL tồn', 'Table/Grid', 'Read-only', '–', '–', 'Hiển thị', '- Bấm được ở mọi dòng đang hiện, kể cả khi thu gọn'),
       ('Số “N nhân viên” / “N mặt hàng”', 'Label', 'Read-only', '–', '–', 'Hiển thị', '- Hiện cạnh tên phòng / nhân viên ở mọi cấp')],
   ev=[('Đổi cấp', 'Change',
        'Before:\n– Báo cáo đã có dữ liệu; chọn cấp khác cấp hiện tại.\nDuring:\n– Không gọi máy chủ; tính lại các dòng cần bung của '
        'TRANG hiện tại (cấp 1: không bung; cấp 2: bung phòng ban; cấp 3: bung phòng ban + nhân viên).\nAfter:\n– Bảng hiển thị đúng '
        'cấp; số liệu không đổi.'),
       ('Bấm ▾ ở dòng phòng ban', 'Click',
        'Before:\n– Dòng phòng ban bất kỳ.\nDuring:\n– Đảo trạng thái bung của riêng dòng đó; ô chọn cấp giữ nguyên.\nAfter:\n– Hiện / ẩn '
        'các dòng nhân viên (và hàng bên dưới).'),
       ('Bấm ▾ ở dòng nhân viên', 'Click',
        'Before:\n– Dòng phòng ban cha đang bung.\nDuring:\n– Đảo trạng thái bung của riêng dòng nhân viên.\nAfter:\n– Hiện / ẩn các '
        'dòng hàng của nhân viên.'),
       ('Bấm SL tồn ở dòng đang thu gọn', 'Click',
        'Before:\n– Dòng phòng ban / nhân viên đang thu gọn vẫn hiện SL tồn đã cộng sẵn của mọi dòng con.\nDuring:\n– Không bung dòng; '
        'mở popup Hàng đang giữ của dòng đó (mục 2.5).\nAfter:\n– Đóng popup thì bảng giữ nguyên trạng thái thu / bung và cấp đang chọn.'),
       ('Dữ liệu mới (đổi trang / đổi lọc)', 'System',
        'Before:\n– Báo cáo vừa tải xong.\nDuring:\n– Bỏ các thu / bung riêng lẻ trước đó.\nAfter:\n– Áp lại đúng cấp đang chọn cho '
        'trang mới.')])

# ------------------------------------------------------------ 2.5
k = fr(5, 'Xem danh sách chi tiết (popup)',
       rule=('- Màn Danh sách, Kịch bản tìm kiếm, Sắp xếp dữ liệu bảng và Phân trang.', 'list'),
       intro=dict(
           ten='Xem danh sách các dòng đứng sau một con số',
           mota='Popup “Bạn đang xem: <tiêu đề>” liệt kê phẳng các dòng của con số vừa bấm, cùng phạm vi quyền và bộ lọc của báo cáo đang '
                'hiển thị. Có 4 loại theo con số: Phòng ban, Nhân viên, Mặt hàng, Hàng đang giữ — mỗi loại 1 bộ cột; cột đã cố định theo '
                'dòng bấm thì ẩn. Trong popup: tìm, sắp xếp, phân trang ngay tại chỗ; In danh sách / Xuất Excel danh sách đúng tập đang '
                'thấy.',
           tacnhan=TN, dieukien=DK + '\n4. Báo cáo đã tải xong; con số > 0 (danh sách vị trí: mục 2.1.6).',
           chinh='1. Người dùng bấm 1 con số ở khối thống kê hoặc cột SL tồn.\n'
                 '2. Hệ thống mở popup, tải TOÀN BỘ dòng của con số đó (không cắt trang phía máy chủ).\n'
                 '3. Popup hiển thị tiêu đề, dòng “N dòng · Tổng SL x · Số liệu tính tại …”, bảng 20 dòng / trang, dòng đếm “x / y '
                 'dòng”.\n'
                 '4. Người dùng gõ ô tìm → lọc ngay tại chỗ, về trang 1; bấm tiêu đề cột có mũi tên → sắp tăng / giảm.',
           phu='• Ô tìm không phân biệt hoa thường và dấu; có nội dung tìm → hiện nút Xoá lọc (biểu tượng làm mới).\n'
               '• Không còn dòng khớp → ' + M_EMPTY_POP + '\n'
               '• Lỗi tải → báo ' + M_DRILLERR + '\n'
               '• Mỗi lần mở là trạng thái sạch (không giữ tìm / sắp / trang của lần trước).\n'
               '• Bấm Phóng to → popup toàn màn hình; bấm × / Đóng → đóng, báo cáo giữ nguyên bộ lọc, trang, cấp bung.',
           dacbiet='Sắp xếp: chữ so theo tiếng Việt, số so theo giá trị, ô trống luôn cuối. Số dòng/trang 20 / 50 / 100.'),
       layout=dict(menu=MENU, modal='Danh sách chi tiết', shot=shot('05d_drill_items'),
                   shot_caption='Popup mở từ SL tồn dòng TỔNG: “Danh sách hàng đang giữ” 48 dòng · Tổng SL 1,013',
                   extra=[(shot('05a_drill_dept'), 'Ô Phòng ban có tồn → “Danh sách phòng ban có tồn” 11 dòng'),
                          (shot('05b_drill_emp'), 'Ô Nhân viên đang giữ hàng → 16 dòng'),
                          (shot('05c_drill_prod'), 'Ô Mặt hàng còn tồn → 48 dòng'),
                          (shot('05e_drill_deptrow'), 'Ô PHÒNG THIẾT BỊ Ô TÔ 1 ở khối Theo phòng ban → 3 nhân viên, Tổng SL 5'),
                          (shot('05f_drill_emprow'), 'SL tồn dòng nhân viên Nguyễn Thành Tuấn → “Hàng Nguyễn Thành Tuấn đang giữ”'),
                          (shot('05g_drill_prodrow'), 'SL tồn dòng hàng → “CH-DHDL — Nguyễn Thành Tuấn đang giữ”'),
                          (shot('05h_drill_search'), 'Tìm “KOURITSU” trong popup: 20 / 48 dòng')]),
       ui=[
           ('Đầu popup', 'Label', 'Hiển thị', '–', '–', 'Theo con số đã bấm',
            ['- “Bạn đang xem: <tiêu đề theo biến thể>” (mục 2.5.6)', '- Dòng dưới “N dòng · Tổng SL x · Số liệu tính tại <giờ>”',
             '- Đang tải: “Đang tải…”']),
           ('Nút Phóng to / ×', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Phóng toàn màn hình / đóng popup'),
           ('Ô tìm', 'Textbox', 'Enable', '0–255 ký tự', 'Không', 'Trống',
            ['- Placeholder theo loại: “Tìm phòng ban…” / “Tìm phòng ban / nhân viên…” / “Tìm mã hàng / tên hàng / model / thương '
             'hiệu…” / “Tìm phòng ban / nhân viên / mã hàng / tên hàng…”', '- Lọc ngay khi gõ']),
           ('Nút Xoá lọc', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Chỉ hiện khi ô tìm có nội dung; xóa ô tìm'),
           ('Dòng đếm', 'Label', 'Hiển thị', '≥ 0', '–', 'Theo dữ liệu',
            ['- “x / y dòng”', '- x = sau tìm; y = tổng dòng của con số đã bấm']),
           ('Bảng — loại Phòng ban', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu', '- STT · Phòng ban · Số nhân viên · Số mặt hàng · SL tồn'),
           ('Bảng — loại Nhân viên', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            '- STT · Phòng ban · Nhân viên · Số mặt hàng · SL tồn (mở từ 1 phòng: ẩn cột Phòng ban)'),
           ('Bảng — loại Mặt hàng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            '- STT · Mã hàng · Tên hàng · Model · Thương hiệu · ĐVT · Số nhân viên · SL tồn'),
           ('Bảng — loại Hàng đang giữ', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
            ['- STT · Phòng ban · Nhân viên · Mã hàng · Tên hàng · Model · Thương hiệu · ĐVT · SL tồn',
             '- Ẩn cột đã cố định theo dòng bấm (mục 2.5.6)']),
           ('Tiêu đề cột sắp được', 'Label', 'Enable', '–', '–', 'Chưa sắp', '- Mọi cột trừ STT; có mũi tên ⇅'),
           ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', '–', 'Ẩn', '- ' + M_EMPTY_POP),
           ('Phân trang', 'Pagination', 'Enable', '20 / 50 / 100', '–', '20 dòng / trang', '- “Hiển thị a–b / N dòng” + Số dòng/trang'),
           ('Nút In danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở cửa sổ Chọn cột in (mục 2.7)'),
           ('Nút Xuất Excel danh sách', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải ' + F_LIST + ' (mục 2.8); đang xuất: “Đang xuất…”'),
           ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng popup, báo cáo giữ nguyên'),
       ],
       ev=[
           ('Mở popup', 'System',
            'Before:\n– Báo cáo đã tải xong; con số > 0; phạm vi quyền áp ở máy chủ.\nDuring:\n– Tải toàn bộ dòng của con số theo bộ lọc '
            'báo cáo đang hiển thị + dòng đã bấm (phòng ban / nhân viên / hàng); “Đang tải…”.\n' + ERR +
            '\nAfter:\n– Ẩn cột đã cố định, trang 1, không giữ tìm / sắp / trang của lần trước.'),
           ('Gõ ô tìm', 'Change',
            'Before:\n– Tìm trong các cột của loại popup (vd loại Hàng đang giữ: phòng ban, nhân viên, mã, tên, model, thương hiệu).\n'
            'During:\n– Lọc tại chỗ (không gọi máy chủ), bỏ dấu, không phân biệt hoa thường.\n'
            'After:\n– Về trang 1, cập nhật “x / y dòng”; hiện nút Xoá lọc; không còn dòng → ' + M_EMPTY_POP),
           ('Bấm tiêu đề cột sắp được', 'Click',
            'Before:\n– Cột có mũi tên ⇅.\nDuring:\n– Lần 1 tăng dần, lần 2 giảm dần; chữ so theo tiếng Việt, số so giá trị; ô trống '
            'cuối.\nAfter:\n– Sắp trên toàn bộ dòng đã lọc rồi mới cắt trang.'),
           ('Bấm Xoá lọc', 'Click', 'Before:\n– Ô tìm có nội dung.\nDuring:\n– Xóa ô tìm.\nAfter:\n– Hiện lại đủ y dòng, trang 1.'),
           ('Bấm In danh sách / Xuất Excel danh sách', 'Click',
            'Before:\n– Tập của con số + ô tìm + cách sắp đang áp.\nDuring:\n– Máy chủ áp lại cùng điều kiện.\n' + ERR +
            '\nAfter:\n– In: mở cửa sổ Chọn cột in (mục 2.7). Excel: tải ' + F_LIST + ' (mục 2.8).'),
           ('Bấm Đóng / ×', 'Click', 'Before:\n– Không hỏi xác nhận (popup chỉ đọc).\nDuring:\n– Không gọi máy chủ.\n'
                                    'After:\n– Đóng popup; báo cáo giữ bộ lọc, trang, cấp bung.'),
       ])
d.p('2.5.%d Mục đích thiết kế popup' % k)
d.bullets([
    'Trả lời câu hỏi “con số này gồm những gì”: những phòng nào, những ai, mặt hàng nào đang nằm ở tay nhân viên và bao nhiêu — để kế toán '
    'đôn đốc xuất / thu hồi đúng người, đúng hàng.',
    'Là POPUP để giữ nguyên ngữ cảnh báo cáo (bộ lọc, trang, cấp bung); danh sách PHẲNG (không phải cây) để tìm, sắp xếp, in và xuất đúng '
    'tập dòng đó. 4 loại popup ứng với 4 câu hỏi: theo phòng ban, theo nhân viên, theo mặt hàng (cộng mọi người giữ), theo từng dòng hàng × '
    'nhân viên.',
    'Khớp số: popup tải TRỌN tập dòng nên “N dòng” = con số đã bấm ở khối thống kê và “Tổng SL” = SL tồn của dòng đã bấm, trước khi tìm '
    'trong popup (dev 03/12/2026: 11 / 16 / 48 / 48 dòng, mỗi popup Tổng SL 1,013).',
    'Cột đã cố định theo dòng bấm được ẩn để popup gọn (vd mở từ 1 nhân viên thì không lặp lại Phòng ban, Nhân viên). Mỗi lần mở là '
    'trạng thái sạch.',
])
k += 1
d.p('2.5.%d Các biến thể theo con số bấm' % k)
d.p('Cùng một popup; con số bấm quyết định loại (bộ cột), tập dòng, tiêu đề và cột bị ẩn:')
d.popup_variant_table([
    ('Ô Phòng ban có tồn', 'Mỗi phòng ban có tồn 1 dòng (kèm nhóm Chưa gán phòng ban nếu có)', 'Danh sách phòng ban có tồn',
     'Không ẩn cột'),
    ('Ô Nhân viên đang giữ hàng', 'Mỗi nhân viên giữ hàng 1 dòng', 'Danh sách nhân viên đang giữ hàng', 'Không ẩn cột'),
    ('Ô 1 phòng ở khối Theo phòng ban', 'Nhân viên của phòng đó', 'Danh sách nhân viên <phòng ban> đang giữ hàng', 'Ẩn Phòng ban'),
    ('Ô Mặt hàng còn tồn', 'Mỗi mặt hàng 1 dòng (cộng mọi nhân viên giữ)', 'Danh sách mặt hàng còn tồn', 'Không ẩn cột'),
    ('SL tồn dòng TỔNG CỘNG', 'Mọi dòng hàng × nhân viên', 'Danh sách hàng đang giữ', 'Không ẩn cột'),
    ('SL tồn dòng phòng ban', 'Dòng hàng của mọi nhân viên trong phòng', 'Hàng <phòng ban> đang giữ', 'Ẩn Phòng ban'),
    ('SL tồn dòng nhân viên', 'Dòng hàng của nhân viên', 'Hàng <nhân viên> đang giữ', 'Ẩn Phòng ban, Nhân viên'),
    ('SL tồn dòng hàng', 'Dòng của đúng hàng đó do nhân viên đó giữ', '<mã hàng> — <nhân viên> đang giữ',
     'Ẩn Phòng ban, Nhân viên, Mã hàng, Tên hàng'),
])
k += 1
d.p('2.5.%d Cách lấy dữ liệu và giải thích chỉ tiêu' % k)
d.p('Popup không có icon ⓘ riêng; các cột dùng đúng cách tính của báo cáo (mục 2.1.5).')
d.data_table([
    ('Tập dòng của popup', 'Tập dữ liệu báo cáo (phạm vi + bộ lọc đang hiển thị) thu hẹp theo dòng đã bấm (phòng ban / nhân viên / '
                           'hàng), rồi gom theo loại popup.', '—'),
    ('Số nhân viên', 'Đếm nhân viên KHÁC NHAU trong nhóm (phòng ban / mặt hàng).', '—'),
    ('Số mặt hàng', 'Đếm mặt hàng KHÁC NHAU trong nhóm (phòng ban / nhân viên).', '—'),
    ('SL tồn', 'Cộng SL tồn các dòng hàng trong nhóm, theo ĐVT cơ sở.', '—'),
    ('Đầu popup — N dòng · Tổng SL', 'N = số dòng của tập; Tổng SL = cộng cột SL tồn của tập; giờ = giờ tính số liệu.', '—'),
    ('Dòng đếm x / y', 'x = số dòng còn lại sau tìm trong popup.', '—'),
    ('Thứ tự mặc định', 'Như thứ tự dòng của bảng chính (phòng ban → nhân viên → hàng).', '—'),
])

# ------------------------------------------------------------ 2.6
fr(6, 'Tùy chỉnh cột',
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(ten='Chọn cột hiển thị và đổi thứ tự cột của bảng báo cáo',
              mota='Nút Cấu hình cột hiển thị (biểu tượng cột) ở đầu khối lọc mở cửa sổ “Tuỳ chỉnh cột” liệt kê 7 cột của bảng: STT, '
                   'Phòng ban / Nhân viên / Tên hàng (2 cột khóa, luôn hiện), SL tồn, Model, Mã hàng, Thương hiệu, ĐVT. Người dùng tích / '
                   'bỏ tích và kéo thả đổi thứ tự; cấu hình lưu theo người dùng cho màn này. Chỉ ảnh hưởng bảng trên màn — bản in và file '
                   'Excel có cách chọn cột riêng.',
              tacnhan=TN, dieukien=DK,
              chinh='1. Người dùng bấm nút Cấu hình cột hiển thị.\n2. Hệ thống mở cửa sổ “Tuỳ chỉnh cột” theo cấu hình đã lưu.\n'
                    '3. Người dùng tích / bỏ tích cột, kéo thả đổi thứ tự, hoặc bấm Chọn tất cả / Bỏ chọn hết.\n'
                    '4. Người dùng bấm Lưu.\n5. Hệ thống ghi cấu hình, đóng cửa sổ, vẽ lại bảng theo cột đã chọn.',
              phu='• Bỏ chọn hết → 2 cột khóa (STT, Phòng ban / Nhân viên / Tên hàng) vẫn giữ.\n'
                  '• Bấm Đóng / (x) → không lưu.\n'
                  '• Chưa lưu lần nào → hiện đủ 7 cột theo thứ tự mặc định.\n'
                  '• Dòng “Đang chọn x/7 cột” cập nhật theo số cột đang tích.',
              dacbiet='Tài liệu chỉ mở cửa sổ để chụp, không bấm Lưu trên môi trường dev.'),
   layout=dict(menu=MENU + ' => Cấu hình cột hiển thị', shot=shot('09_colcfg'),
               shot_caption='Cửa sổ Tuỳ chỉnh cột: 7 cột, STT và Phòng ban / Nhân viên / Tên hàng khóa',
               note='Modal Tuỳ chỉnh cột được mở ngay trên màn hình báo cáo theo đường dẫn ở trên.'),
   ui=[('Nút Cấu hình cột hiển thị', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Đầu khối lọc, rê chuột: “Cấu hình cột hiển thị”'),
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '“Tuỳ chỉnh cột”', '- Kèm nút (x)'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '“Tích chọn cột cần hiển thị, kéo ☰ để đổi thứ tự cột trên bảng.”'),
       ('Nút Chọn tất cả', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích mọi cột'),
       ('Nút Bỏ chọn hết', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bỏ tích mọi cột trừ 2 cột khóa'),
       ('Dòng STT', 'Checkbox', 'Disable', '–', '–', 'Tích, khóa 🔒', '- Luôn hiện, không kéo được'),
       ('Dòng Phòng ban / Nhân viên / Tên hàng', 'Checkbox', 'Disable', '–', '–', 'Tích, khóa 🔒', '- Luôn hiện, không kéo được'),
       ('Dòng SL tồn, Model, Mã hàng, Thương hiệu, ĐVT', 'Checkbox', 'Enable', '–', 'Không', 'Tích',
        ['- Tích: hiện', '- Bỏ tích: ẩn cột trên bảng']),
       ('Tay nắm kéo ☰', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo đổi thứ tự cột'),
       ('Dòng “Đang chọn x/7 cột”', 'Label', 'Read-only', '–', '–', '7/7', '- Đếm cột đang tích'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Ghi cấu hình, đóng, vẽ lại bảng'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không lưu')],
   ev=[('Bấm Cấu hình cột hiển thị', 'Click',
        'Before:\n– Không cần quyền riêng.\nDuring:\n– Nạp cấu hình cột đã lưu của người dùng cho màn này.\nAfter:\n– Mở cửa sổ '
        '“Tuỳ chỉnh cột”, cột khóa có 🔒.'),
       ('Tích / bỏ tích cột, Chọn tất cả, Bỏ chọn hết', 'Change',
        'Before:\n– Cột khóa không bỏ tích được.\nDuring:\n– Ghi nhận trong cửa sổ, cập nhật “Đang chọn x/7 cột”.\nAfter:\n– Chưa áp '
        'cho tới khi bấm Lưu.'),
       ('Kéo đổi thứ tự cột', 'Drag',
        'Before:\n– Kéo bằng ☰ ở cột không khóa.\nDuring:\n– Đổi thứ tự trong cửa sổ.\nAfter:\n– Chưa áp cho tới khi bấm Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình gắn với người dùng + màn này.\nDuring:\n– Ghi cấu hình; lỗi → thông báo lỗi.\n' + ERR + '\nAfter:\n– Đóng '
        'cửa sổ, bảng vẽ lại đúng cột và thứ tự; lần sau mở màn giữ cấu hình.'),
       ('Bấm Đóng / (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Bỏ thay đổi chưa lưu.\nAfter:\n– Bảng giữ nguyên.'),
       ('Mở lại màn sau khi đã lưu cấu hình', 'System',
        'Before:\n– Người dùng đã lưu cấu hình cột cho màn này.\nDuring:\n– Nạp cấu hình cột đã lưu cùng lúc nạp báo cáo; cột mới thêm '
        'vào màn sau lần lưu thì hiện ở cuối.\nAfter:\n– Bảng hiện đúng cột và thứ tự đã lưu; In báo cáo vẫn đủ 7 cột, Xuất Excel '
        'theo trường chọn riêng.')])

# ------------------------------------------------------------ 2.7
fr(7, 'In báo cáo', usecase=('FR-07', 'In báo cáo', 'io', A),
   rule=('- Quy tắc In / Xuất dữ liệu.', 'excel'),
   intro=dict(
       ten='In báo cáo tồn hàng nhập xuất thẳng / in danh sách chi tiết của popup',
       mota='Nút In danh sách ở đầu khối lọc mở ngay popup “Xem trước báo cáo tồn hàng nhập xuất thẳng theo nhân viên”: bản in A4 ngang có '
            'letterhead công ty, tiêu đề “BÁO CÁO TỒN HÀNG NHẬP XUẤT THẲNG THEO NHÂN VIÊN”, dòng “Tính đến: …”, bảng cây đủ mọi phòng '
            'ban (không theo trang / cấp bung), 7 cột cố định. Nút In danh sách trong popup chi tiết mở cửa sổ “Chọn cột in” rồi xem '
            'trước “Xem trước danh sách chi tiết”.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm In danh sách (đầu khối lọc).\n'
             '2. Hệ thống dựng bản in theo phạm vi quyền + bộ lọc đang áp (toàn bộ) và mở popup xem trước.\n'
             '3. Người dùng bấm In trong popup xem trước → hộp thoại in của trình duyệt.\n'
             '4. Ở popup chi tiết: bấm In danh sách → tích cột cần in → bấm In → xem trước → In.',
       phu='• Không có dữ liệu → popup báo ' + M_NOPRINT + '\n'
           '• Lỗi dựng bản in → ' + M_PRINTERR + '\n'
           '• Bản in báo cáo vượt 10.000 dòng / bản in danh sách chi tiết vượt 2.000 dòng → không dựng, báo ' + M_LIMIT + '\n'
           '• Cửa sổ Chọn cột in bỏ hết cột → báo ' + M_NOCOL + '\n'
           '• Bấm Hủy / (x) → đóng, không in.',
       dacbiet='Bản in báo cáo: STT (1 · 1.1 · 1.1.1), Tên hàng, SL tồn, Model, Mã hàng, Thương hiệu, ĐVT; dòng TỔNG CỘNG, phòng ban, '
               'nhân viên in đậm; không có chỗ ký. Letterhead: công ty đang lọc (V1 chọn ô Công ty) hoặc công ty đang làm việc. Bản in '
               'chi tiết: tiêu đề = tiêu đề popup viết hoa, “Tính đến: …”, đúng cột đã chọn, áp ô tìm + cách sắp của popup.'),
   layout=dict(menu=MENU + ' => In danh sách', shot=shot('07_print_preview'),
               shot_caption='Xem trước bản in báo cáo (TỔNG CỘNG 1,013)',
               extra=[(shot('06a_drill_printopts'), 'In danh sách từ popup: cửa sổ Chọn cột in'),
                      (shot('06b_drill_print_err'), 'Bỏ hết cột: “Vui lòng chọn ít nhất 1 cột để in”'),
                      (shot('06c_drill_preview'), 'Xem trước danh sách chi tiết “DANH SÁCH HÀNG ĐANG GIỮ”')]),
   ui=[('Nút In danh sách (đầu khối lọc)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Rê chuột: “In danh sách theo bộ lọc đang áp”'),
       ('Popup xem trước báo cáo', 'Popup', 'Hiển thị', '–', '–', 'Ẩn',
        ['- Tiêu đề “Xem trước báo cáo tồn hàng nhập xuất thẳng theo nhân viên”', '- Nút In, nút × đóng']),
       ('Bản in — letterhead', 'Label', 'Hiển thị', '–', '–', 'Theo công ty', '- Logo / letterhead công ty đang lọc hoặc đang làm việc'),
       ('Bản in — tiêu đề', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu',
        ['- “BÁO CÁO TỒN HÀNG NHẬP XUẤT THẲNG THEO NHÂN VIÊN”', '- “Tính đến: dd/mm/yyyy hh:mm” in nghiêng']),
       ('Bản in — bảng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- 7 cột cố định STT · Tên hàng · SL tồn · Model · Mã hàng · Thương hiệu · ĐVT', '- Đủ mọi phòng ban, không theo trang',
         '- Không có dữ liệu: “Không có dữ liệu”']),
       ('Nút In danh sách (popup chi tiết)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Mở cửa sổ Chọn cột in'),
       ('Cửa sổ Chọn cột in', 'Popup', 'Hiển thị', '–', '–', 'Ẩn', ['- Tiêu đề “In danh sách”, mục “Chọn cột in”', '- Ô Chọn tất cả']),
       ('Ô tích từng cột', 'Checkbox', 'Enable', 'Các cột đang hiện của popup', 'Có ≥ 1', 'Tích hết', '- Thiếu → ' + M_NOCOL),
       ('Nút In / Hủy (Chọn cột in)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- In: dựng bản in chi tiết; Hủy: đóng'),
       ('Popup xem trước danh sách chi tiết', 'Popup', 'Hiển thị', '–', '–', 'Ẩn', '- Tiêu đề “Xem trước danh sách chi tiết”, nút In, ×'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_NOPRINT, '- ' + M_PRINTERR, '- Vượt mức in'])],
   ev=[('Bấm In danh sách (đầu khối lọc)', 'Click',
        'Before:\n– Dùng phạm vi quyền + bộ lọc đang áp.\nDuring:\n– Dựng bản in TOÀN BỘ cây; vượt 10.000 dòng → không dựng, báo vượt '
        'mức.\n' + ERR + '\nAfter:\n– Mở popup xem trước A4 ngang.'),
       ('Bấm In danh sách (popup chi tiết)', 'Click',
        'Before:\n– Popup chi tiết đang mở.\nDuring:\n– Mở cửa sổ Chọn cột in, tích sẵn các cột đang hiện của popup.\nAfter:\n– Chờ '
        'người dùng chọn cột.'),
       ('Bấm In (cửa sổ Chọn cột in)', 'Click',
        'Before:\n– Ít nhất 1 cột; thiếu → ' + M_NOCOL + ' và dừng.\nDuring:\n– Máy chủ dựng bản in theo con số + ô tìm + cách sắp '
        'của popup; vượt 2.000 dòng → báo vượt mức.\n' + ERR + '\nAfter:\n– Mở “Xem trước danh sách chi tiết”.'),
       ('Bấm In (popup xem trước)', 'Click', 'Before:\n– Bản in đã dựng xong.\nDuring:\n– Gọi hộp thoại in của trình duyệt.\n'
                                            'After:\n– Người dùng chọn máy in / lưu PDF; màn không ghi dữ liệu.'),
       ('Bấm Hủy / (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nDuring:\n– Không gọi máy chủ.\nAfter:\n– Đóng cửa sổ; báo cáo / '
                                  'popup giữ nguyên.')])

# ------------------------------------------------------------ 2.8
fr(8, 'Xuất Excel', usecase=('FR-08', 'Xuất Excel', 'io', A),
   rule=('- Quy tắc In / Xuất dữ liệu.', 'excel'),
   intro=dict(
       ten='Xuất Excel báo cáo / danh sách chi tiết',
       mota='Nút Xuất Excel ở đầu khối lọc mở cửa sổ “Chọn trường xuất Excel” (6 trường: Tên hàng, SL tồn, Model, Mã hàng, Thương hiệu, '
            'ĐVT — tích chọn và kéo đổi thứ tự cột trong file) rồi tải ' + F_REPORT + ': letterhead, tiêu đề, bảng cây TỔNG CỘNG ▸ '
            'phòng ban (1) ▸ nhân viên (1.1) ▸ hàng (1.1.1) đủ mọi phòng ban, khối ký “Người lập”. Nút Xuất Excel danh sách ở popup chi '
            'tiết tải ngay ' + F_LIST + ' đúng tập đang xem.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm Xuất Excel.\n2. Hệ thống mở cửa sổ Chọn trường xuất Excel (tích sẵn 6 trường).\n'
             '3. Người dùng tích / bỏ tích, kéo đổi thứ tự, bấm Xuất file.\n'
             '4. Hệ thống lấy toàn bộ cây theo phạm vi + bộ lọc, dựng file trên trình duyệt, tải về, báo ' + M_XLS_OK,
       phu='• Lỗi → báo ' + M_XLS_FAIL + '\n'
           '• Đang xuất → nút đổi “Đang xuất…”, không bấm lại được.\n'
           '• Xuất từ popup: tải ' + F_LIST + ' theo con số + ô tìm + cách sắp của popup; lỗi → ' + M_XLS_ERR + '\n'
           '• Bấm Đóng / (x) ở cửa sổ chọn trường → không xuất.',
       dacbiet='File báo cáo: sheet “Tồn hàng nhập xuất thẳng”, letterhead công ty của người đăng nhập, tiêu đề “BÁO CÁO TỒN HÀNG NHẬP '
               'XUẤT THẲNG THEO NHÂN VIÊN”, cột STT luôn có + các trường đã chọn theo thứ tự tick, dòng nhóm in đậm, số có dấu phân cách '
               'hàng nghìn. File danh sách: mọi cột của loại popup (kể cả cột đang ẩn trong popup).'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('08_export'), shot_caption='Cửa sổ Chọn trường xuất Excel (6/6 trường)',
               extra=[(shot('05d_drill_items'), 'Nút Xuất Excel danh sách ở chân popup chi tiết')]),
   ui=[('Nút Xuất Excel', 'Button', 'Enable', '–', '–', 'Hiển thị',
        ['- Đầu khối lọc, viền xanh lá', '- Rê chuột: “Xuất Excel danh sách theo bộ lọc đang áp”', '- Đang xuất: “Đang xuất…”']),
       ('Cửa sổ Chọn trường xuất Excel', 'Popup', 'Hiển thị', '–', '–', 'Ẩn',
        '- Hướng dẫn “Tích chọn trường cần xuất, kéo để đổi thứ tự cột trong file.”'),
       ('Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích / bỏ tích mọi trường'),
       ('Danh sách trường', 'Checkbox', 'Enable', '6 trường', 'Không', 'Tích hết',
        ['- Tên hàng', '- SL tồn', '- Model', '- Mã hàng', '- Thương hiệu', '- ĐVT']),
       ('Dòng “Đang chọn x/6 trường”', 'Label', 'Read-only', '–', '–', '6/6', '- Đếm trường đang tích'),
       ('Nút Xuất file', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Dựng và tải ' + F_REPORT),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không xuất'),
       ('File báo cáo — đầu file', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu',
        ['- Letterhead công ty người đăng nhập', '- Tiêu đề “BÁO CÁO TỒN HÀNG NHẬP XUẤT THẲNG THEO NHÂN VIÊN”']),
       ('File báo cáo — bảng', 'Table/Grid', 'Read-only', '–', '–', 'Theo dữ liệu',
        ['- STT + trường đã chọn', '- Dòng TỔNG CỘNG ngay dưới tiêu đề cột; phòng (1), nhân viên (1.1), hàng (1.1.1)',
         '- Cuối file khối ký Ngày … tháng … năm / Người lập']),
       ('Nút Xuất Excel danh sách (popup)', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tải ' + F_LIST),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn', ['- ' + M_XLS_OK, '- ' + M_XLS_FAIL, '- ' + M_XLS_ERR])],
   ev=[('Bấm Xuất Excel', 'Click', 'Before:\n– Không cần quyền riêng.\nDuring:\n– Mở cửa sổ chọn trường, tích sẵn 6 trường.\n'
                                   'After:\n– Chờ người dùng chọn.'),
       ('Bấm Xuất file', 'Click',
        'Before:\n– Trường đã chọn theo thứ tự tick (không chọn trường nào = xuất đủ).\nDuring:\n– Lấy toàn bộ cây theo phạm vi + bộ '
        'lọc và letterhead; dựng file trên trình duyệt.\n' + ERR + '\nAfter:\n– Tải ' + F_REPORT + ', đóng cửa sổ, báo ' + M_XLS_OK),
       ('Bấm Xuất Excel danh sách (popup)', 'Click',
        'Before:\n– Popup chi tiết đang mở.\nDuring:\n– Máy chủ dựng file theo con số + ô tìm + cách sắp của popup.\n' + ERR +
        '\nAfter:\n– Tải ' + F_LIST + '; popup giữ nguyên.'),
       ('Lỗi xuất', 'System', 'Before:\n– Áp cho cả 2 nút.\nDuring:\n– Không dựng / tải được file.\n'
                              'After:\n– Báo ' + M_XLS_FAIL + ' (báo cáo) hoặc ' + M_XLS_ERR + ' (popup), không tải file.'),
       ('Kết quả rỗng', 'System', 'Before:\n– Bộ lọc không có dòng nào.\nDuring:\n– Vẫn dựng file.\n'
                                  'After:\n– File có letterhead, tiêu đề, dòng tiêu đề cột và dòng TỔNG CỘNG 0.')])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Báo cáo tồn hàng nhập xuất thẳng theo nhân viên; không lặp lại các quy tắc '
           'đã có trong SRS quy tắc chung.', anchor='list', head='Quy tắc áp dụng',
           lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Nguồn tồn hàng nhập thẳng', [
        '– Tăng: phiếu nhập hàng nhập thẳng (hàng về tay nhân viên), bên nhận của phiếu chuyển hàng nhập thẳng.',
        '– Giảm: bên chuyển của phiếu chuyển hàng nhập thẳng; phiếu xuất hàng xuất thẳng trừ tồn của NGƯỜI LẬP Yêu cầu xuất hàng (không '
        'phải người lập phiếu xuất); điều chuyển kho chi nhánh trừ người lập yêu cầu chuyển đầu tiên; xuất ghép trừ người tạo phiếu yêu '
        'cầu xuất ghép. Lô nhập trước trừ trước.'],
     ['Xem báo cáo']),
    ('BR-02', 'Chỉ hiện tồn > 0, tồn hiện tại', [
        '– Gom theo hàng × nhân viên × công ty × bộ phận × phòng ban hiện tại; giữ nhóm có tổng > 0.',
        '– Không theo kỳ; số theo ĐVT cơ sở.'],
     ['Xem báo cáo', 'Xem danh sách chi tiết']),
    ('BR-03', 'Phòng ban của nhân viên', [
        '– Phòng ban = phòng ban HIỆN TẠI trên hồ sơ người giữ hàng; chuyển phòng thì hàng đi theo người sang phòng mới.',
        '– Chưa gán phòng ban → nhóm “Chưa gán phòng ban”, đứng cuối, vẫn cộng vào TỔNG (ERP bỏ khỏi cây).'],
     ['Xem báo cáo', 'Tìm kiếm và lọc']),
    ('BR-04', 'Cách cộng và đếm', [
        '– SL tồn dòng TỔNG / phòng ban / nhân viên cộng thẳng mọi mặt hàng (khác ĐVT) như ERP.',
        '– Khối thống kê chỉ đếm: phòng ban, nhân viên khác nhau, mặt hàng khác nhau.'],
     ['Xem báo cáo', 'Xem danh sách chi tiết']),
    ('BR-05', 'Sắp xếp và phân trang', [
        '– Phòng ban theo thứ tự tạo, nhân viên và hàng theo tên; phân trang theo PHÒNG BAN (1 phòng không bị cắt 2 trang).',
        '– Hiện trạng 03/12/2026: so tên theo mã ký tự nên tên bắt đầu bằng chữ có dấu (Đ…) đứng sau (vd “Đặng Đình Sứng” sau “Phạm Minh '
        'Hiếu”) — đã ghi nhận để xem xét.'],
     ['Xem báo cáo', 'In báo cáo', 'Xuất Excel']),
    ('BR-06', 'Phạm vi dữ liệu', [
        '– V1 Tổng công ty: mọi hàng. V2 Công ty: công ty đang làm việc. V3 Phòng ban: phòng quản lý + phòng mình. V4 Bộ phận: bộ phận '
        'mình. Mọi mức + hàng của chính mình.',
        '– Không có quyền: chỉ hàng của mình. Không đặc cách Super admin. Áp cho số liệu, popup, In, Excel.'],
     ['Mọi chức năng']),
    ('BR-07', 'Bộ lọc', [
        '– Ô chọn áp ngay; ô tìm nhanh áp khi Enter / Tìm kiếm, tìm chứa trong mã hoặc tên hàng.',
        '– Ô Công ty chỉ V1; bộ lọc ghi tạm 10 phút trên trình duyệt.'],
     ['Tìm kiếm và lọc', 'Cài đặt bộ lọc']),
    ('BR-08', 'Popup chi tiết', [
        '– Tải trọn tập dòng; N dòng = con số khối thống kê; Tổng SL = SL tồn dòng bấm.',
        '– Tìm / sắp / phân trang tại chỗ; mỗi lần mở trạng thái sạch.'],
     ['Xem danh sách chi tiết']),
    ('BR-09', 'In', [
        '– Bản in báo cáo: 7 cột cố định, toàn bộ cây, tối đa 10.000 dòng; letterhead công ty đang lọc hoặc đang làm việc.',
        '– Bản in chi tiết: chọn cột, tối đa 2.000 dòng.'],
     ['In báo cáo']),
    ('BR-10', 'Xuất Excel', [
        '– File báo cáo: chọn trường + thứ tự, toàn bộ cây, letterhead công ty người đăng nhập, khối ký Người lập.',
        '– File danh sách: đúng tập popup (con số + ô tìm + cách sắp).'],
     ['Xuất Excel']),
    ('BR-11', 'Chỉ đọc', [
        '– Màn không tạo / sửa / xóa dữ liệu nghiệp vụ, không có lịch sử thay đổi; chỉ ghi cấu hình cột / bộ lọc của chính người dùng.'],
     ['Mọi chức năng']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây là lối vào của báo cáo hoặc ghi dữ liệu mà Báo cáo tồn hàng nhập xuất thẳng theo nhân viên đọc (tăng / giảm '
    'tồn hàng nhập thẳng, danh mục hàng hóa, phòng ban của nhân viên). Mọi màn đã có trên HRM.')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'Tài chính', 'Báo cáo tồn hàng nhập xuất thẳng (lối vào 1 của chính màn này)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Báo cáo hàng tồn kho'),
    ('2', 'Thông báo', 'Hàng xuất nhập thẳng (lối vào 2, cùng màn, cùng số liệu)', 'Thông báo -> Thông báo'),
    ('3', 'Tài chính', 'Phiếu nhập hàng (phiếu nhập thẳng: hàng về tay nhân viên → tăng tồn)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Nhập hàng'),
    ('4', 'Tài chính', 'Phiếu chuyển hàng nhập thẳng (chuyển tồn từ nhân viên này sang nhân viên khác)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Điều chuyển'),
    ('5', 'Tài chính', 'Yêu cầu xuất hàng (người lập yêu cầu xuất thẳng là người bị trừ tồn)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Xuất hàng'),
    ('6', 'Tài chính', 'Phiếu xuất hàng (xuất thẳng → giảm tồn của người lập Yêu cầu xuất hàng)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Xuất hàng'),
    ('7', 'Tài chính', 'Phiếu yêu cầu chuyển hàng (điều chuyển kho chi nhánh: giảm tồn người lập yêu cầu đầu tiên)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Xuất hàng'),
    ('8', 'Tài chính', 'Phiếu yêu cầu xuất ghép (xuất ghép: giảm tồn người tạo phiếu)',
     'Tài chính -> Hàng hoá - Dịch vụ - Vận chuyển -> Tách - ghép'),
    ('9', 'Danh mục dùng chung', 'Hãng sản xuất, Thương hiệu (ô lọc + cột Thương hiệu)', 'Danh mục dùng chung -> Hàng hoá -> Nguồn gốc, '
                                                                                          'đặc tính'),
    ('10', 'Thông tin nhân sự', 'Quản lý hồ sơ nhân sự (phòng ban hiện tại của nhân viên → nhóm Phòng ban)',
     'Thông tin nhân sự -> Hồ sơ nhân sự'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
