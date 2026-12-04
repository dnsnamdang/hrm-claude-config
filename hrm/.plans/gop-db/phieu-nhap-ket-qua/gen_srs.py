# -*- coding: utf-8 -*-
"""SRS màn "Phiếu nhập kết quả" (phân hệ CSKH sau bán › Giao việc, lối vào ?type=all) — form chuẩn SRS_MAU (04/12/2026).

Chạy: python gen_srs.py  -> "SRS - Phiếu nhập kết quả.docx" (SrsDoc.save() tự chạy srs_selfcheck).
Khuôn: ../phieu-giao-viec/gen_srs.py (màn anh em, 19/11 — chỉ đọc, KHÔNG sửa / không chạy lại).
Mục lục sang trang riêng + căn giữa, Phần 5 bảng 4 cột STT | Nhóm | Màn hình | Đường dẫn.
Nguồn đọc 04/12/2026:
  BE  Modules/CustomerCare/Services/WrImportResultService.php (phạm vi 3 lối vào, lọc, cờ hành động canView / canEdit / canApproveResult /
      canRejectResult, xóa, không duyệt, lịch sử), WrImportResultStoreService (lưu / gửi duyệt, mã phiếu, đổi trạng thái phiếu giao việc),
      WrApproveResultStoreService (chế độ duyệt: Lưu / Duyệt), WrImportResultNotifier, WrImportResultPrintService, Http/Requests/WrImportResult*,
      Routes/api.php (không gắn checkPermission; Duyệt gắn dueConfig:Duyệt kết quả công việc,manager), app/Support/Permissions/Catalog/customer_care.php.
  FE  pages/customer-care/wr-import-results/{index.vue, create.vue, _id/index.vue, _id/edit.vue, _id/approve.vue, components/*}
      (WrImportResultForm + bảng con, wrImportResultBuild.js, wrApproveResultBuild.js, wrImportResultActions.js),
      components/subsystem-menu/customer-care.js (nhóm "Giao việc"), wr-assign-tasks/components/wrAssignTaskLinks.js.
  Bối cảnh: design.md, plan.md (Phase 0–5, #12139, #12146, #12189), khảo sát A/B/C, spec 2026-11-02-phieu-nhap-ket-qua-design.md.
Ảnh: ./pnkq_shots — dev-hrm 04/12/2026 (_capture/capture.js, DNS Admin, chặn mọi yêu cầu ghi). GIẢ TRẠNG THÁI trên trình duyệt (không gửi
  gì lên máy chủ): 42_validate / 42b_validate_p3 / 47_approve_validate (gán câu lỗi đúng code), 43_confirm_send / 48_confirm_approve (gọi hộp
  xác nhận đúng câu code rồi Hủy), 14b_reject_error (chèn câu lỗi lý do). Còn lại là dữ liệu thật trên dev.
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

TEN = 'Phiếu nhập kết quả'
SHOTS = os.path.join(HERE, 'pnkq_shots')
ICONS = os.path.join(SHOTS, 'icons')
UML = os.path.join(SHOTS, 'uml')   # HDSD dùng lại uml/overview.png
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
os.makedirs(UML, exist_ok=True)


def shot(n):
    return os.path.join(SHOTS, n + '.png')


MENU = 'Phân hệ CSKH sau bán => Giao việc => Phiếu nhập kết quả'
MENU_DG = 'Phân hệ CSKH sau bán => Giao việc => Phiếu giao việc được giao'
RIENG = 'Chỉ bổ sung quy tắc riêng của màn Phiếu nhập kết quả.'
ERR = ('– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung '
       '(SRS_Các quy tắc chung_VN_1.0), không thực hiện bước After.')
QV = 'Xem phiếu nhập kết quả'
QD = 'Duyệt phiếu nhập kết quả'
QN = 'Nhập kết quả thực hiện'
A_QL = 'Người quản lý (quyền Xem phiếu nhập kết quả)'
A_TH = 'Người thực hiện (người lập phiếu)'
A_DK = 'Người duyệt kết quả (quyền Duyệt phiếu nhập kết quả)'
TN = ('Người dùng có quyền thực hiện chức năng: mọi người đăng nhập (màn không gắn quyền khi mở); tập phiếu thấy được theo quyền '
      '“%s” (Tổng công ty / Công ty / Phòng ban), quyền “%s”, hoặc phiếu do chính mình lập.' % (QV, QD))
DK = ('1. Người dùng đăng nhập thành công.\n2. Người dùng đang ở màn Phiếu nhập kết quả.\n'
      '3. Danh sách có ít nhất 1 phiếu trong phạm vi được xem.')
EMPTY = '“Không có dữ liệu phù hợp.”'
LOAD_ERR = '“Lỗi khi tải dữ liệu”'
CONFLICT = '“Trạng thái đã bị thay đổi. Vui lòng load lại trang”'
NO_PERM = '“Không có quyền!”'
REQ = '“Bắt buộc phải nhập”'
MAXV = '“Giá trị nhập vào không được vượt quá N.”'
NOT0 = '“Không ghi nhận số 0”'
OVER = '“Công khoán đề xuất duyệt không được lớn hơn định mức công”'
OVER_A = '“Công khoán duyệt không được lớn hơn định mức công”'
G1 = '“Ảnh công trình là bắt buộc khi có sản phẩm hoàn thành 100%”'
G2 = '“Ảnh biên bản bàn giao là bắt buộc khi có sản phẩm hoàn thành 100%”'
HAND = '“Bắt buộc phải nhập ngày bàn giao.”'
NOTDONE = '“Phiếu không hoàn thành công việc, bạn có đồng ý không?”'
REASON = '“Bạn phải nhập lý do không duyệt”'
DUP = ('“Phiếu giao việc này đã có phiếu nhập kết quả, không thể tạo thêm. Vui lòng mở phiếu kết quả đã có để chỉnh sửa.”')
PCT = '“Chỉ được nhập kết quả khi phiếu công tác (PCT) đã được duyệt”'
ST = 'Đang tạo, Chờ duyệt kết quả, Đang duyệt kết quả, Đã duyệt kết quả, Chờ BKS duyệt kết quả, Không duyệt kết quả'

d = SrsDoc(out=OUT, menu=MENU, route='/customer-care/wr-import-results', full_url='', img_dir=UML)

d.set_menu_icons({k: os.path.join(ICONS, v + '.png') for k, v in {
    'Phân hệ CSKH sau bán': 'menu_phanhe', 'Giao việc': 'menu_nhom', 'Phiếu nhập kết quả': 'menu_muc',
    'Phiếu giao việc được giao': 'menu_muc_pgvdg', 'Nhập kết quả': 'btn_nhapkq_row',
    'Tìm kiếm nâng cao': 'btn_timkiemnangcao', 'Cài đặt bộ lọc': 'btn_caidatboloc', 'Cấu hình cột': 'btn_cauhinhcot',
    'Xuất Excel': 'btn_xuatexcel', 'In danh sách': 'btn_indanhsach', 'Số phiếu nhập kết quả': 'link_sophieu',
    'Sửa': 'btn_sua_row', 'Xóa': 'btn_xoa_row', 'Lịch sử': 'btn_lichsu_row', 'Duyệt kết quả': 'btn_duyetkq_row',
    'Không duyệt kết quả': 'btn_khongduyet_row', 'Lưu và Gửi duyệt': 'btn_luuguiduyet',
}.items()})

UI_OVER = {}
UI_EXPLICIT = {}


def uc(code, name, group, actor):
    """Biểu đồ Use Case 1 chức năng theo khổ mẫu quốc gia (actor + 1 use case)."""
    from formqg_lib import draw_usecase_qg
    png = os.path.join(UML, 'uc_%s.png' % code.replace('-', ''))
    draw_usecase_qg(png, actor, code, name, group)
    d.figure(png, 'Biểu đồ Use Case — %s %s' % (code, name), width_in=6.2)


def fr(no, title, intro, layout, ui, ev, ui_kw=None, usecase=None, rule=None, extra=None):
    """Một chức năng 2.x: (Biểu đồ Usecase) · Giới thiệu · Layout · Mô tả giao diện · Event."""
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
    if 'entries' in layout:
        d.p('Đường dẫn màn hình:')
        for m, note in layout['entries']:
            if m:
                d._menu_para(m)
            d.p(note)
        d.figure(layout['shot'], layout['shot_caption'], width_in=6.2)
    else:
        d.layout(**layout)
    for img, cap in (extra or []):
        if os.path.exists(img):
            d.figure(img, cap, width_in=6.2)
        else:
            print('!!! THIẾU ẢNH', img)
    k += 1
    assert ui and ev, 'Thiếu bảng giao diện / event ở 2.%d' % no
    d.p('2.%d.%d Mô tả chi tiết giao diện' % (no, k))
    d.ui_table(split_ui_rows(ui, UI_OVER, UI_EXPLICIT), **(ui_kw or {}))
    k += 1
    d.p('2.%d.%d Danh sách event và xử lý event' % (no, k))
    d.event_table(ev)


# ============================================================== TRANG ĐẦU
d.title_block(TEN)
d.doc.add_page_break()  # Mục lục sang trang riêng như bản Drive đã chuẩn hoá
d.h2('Mục lục')
d.doc.paragraphs[-1].alignment = 1  # căn giữa chữ 'Mục lục'
d.toc()

# ============================================================== PHẦN 1
d.h1('Phần 1. Giới thiệu')
d.h2('1 Mục đích')
d.p('Tài liệu đặc tả yêu cầu phần mềm cho màn hình Phiếu nhập kết quả (phân hệ CSKH sau bán, nhóm Giao việc) — màn ghi nhận KẾT QUẢ '
    'THỰC HIỆN của phiếu giao việc: người thực hiện lập phiếu nhập kết quả từ phiếu giao việc được giao, lưu nháp, gửi duyệt; người duyệt '
    'kết quả duyệt / không duyệt; quản lý theo dõi danh sách theo phạm vi quyền, in và xuất danh sách, nhằm:')
d.bullets([
    'Là căn cứ nghiệm thu chức năng, phân quyền và luồng xử lý của màn hình.',
    'Làm rõ phạm vi dữ liệu theo quyền “Xem phiếu nhập kết quả” 3 mức (Tổng công ty / Công ty / Phòng ban), quyền “Duyệt phiếu nhập kết '
    'quả” và trường hợp không có quyền (chỉ phiếu mình lập).',
    'Làm rõ form Tạo / Sửa phiếu nhập kết quả theo 4 loại phiếu giao việc nguồn (hợp đồng dịch vụ / phụ lục, phiếu bảo hành, phiếu yêu cầu '
    'lắp đặt bàn giao, phiếu yêu cầu giao việc khác): từng khối, từng trường, quy tắc kiểm tra, ảnh bắt buộc, công khoán.',
    'Làm rõ luồng trạng thái Đang tạo → Chờ duyệt kết quả → Đang duyệt kết quả → Đã duyệt kết quả / Không duyệt kết quả và tác động lên '
    'trạng thái phiếu giao việc nguồn, tiến độ giao việc, thông báo.',
])
d.p('Phạm vi chức năng: Xem danh sách, Tìm kiếm và lọc, Cài đặt bộ lọc, Tùy chỉnh cột, Tạo phiếu nhập kết quả (Lưu nháp), Chỉnh sửa, Lưu '
    'và gửi duyệt, Xem chi tiết, Xóa, Xem lịch sử thay đổi, Duyệt kết quả (Lưu / Tiếp tục duyệt / Duyệt), Không duyệt kết quả, In danh '
    'sách, Xuất Excel danh sách. Màn KHÔNG có nút Thêm mới trên danh sách (phiếu lập từ nút Nhập kết quả của phiếu giao việc), KHÔNG có '
    'Lưu và tiếp tục, Khóa / Mở khóa, In phiếu, Import. Cùng đường dẫn có 2 lối vào phụ không nằm trên menu: “Phiếu nhập kết quả chờ duyệt” '
    'và “Phiếu nhập kết quả của tôi”; bộ lọc, cấu hình cột, cài đặt bộ lọc của 3 lối vào lưu riêng.')
d.p('Mục đích sử dụng dữ liệu:')
d.bullets([
    'Người thực hiện ghi kết quả từng dòng việc (hoàn thành, % hoàn thành, serial), chấm công thực tế, ảnh công trình và biên bản bàn giao, '
    'công phụ tính P3 — làm căn cứ tính công khoán.',
    'Người duyệt kết quả chốt công khoán được duyệt, ngày bàn giao; phiếu đã duyệt chuyển Kế toán kho hạch toán (phiếu từ hợp đồng / bảo hành).',
    'Quản lý theo dõi kết quả theo công ty, phòng ban, trạng thái, khách hàng, người tạo, người duyệt, ngày tạo.',
])
d.p('Ràng buộc nghiệp vụ quan trọng:')
d.bullets([
    'Mỗi phiếu giao việc chỉ có 1 phiếu nhập kết quả; chỉ lập khi phiếu giao công tác chứa phiếu giao việc đã được duyệt (BR-03).',
    'Chỉ người lập được sửa / xóa, khi phiếu Đang tạo hoặc Không duyệt kết quả (BR-06, BR-08).',
    'Ảnh công trình + ảnh biên bản bàn giao bắt buộc khi có dòng hoàn thành 100%; công khoán đề xuất không vượt định mức công (BR-04).',
    'Duyệt / Không duyệt cần quyền “Duyệt phiếu nhập kết quả” và cùng công ty với phiếu (BR-09, BR-10).',
])
d.h2('2 Thuật ngữ và viết tắt')
d.table(['Thuật ngữ', 'Mô tả'], [
    ('Phiếu nhập kết quả (PNKQ)', 'Chứng từ ghi kết quả thực hiện của 1 phiếu giao việc, mã <mã công ty>.PNKQ.<năm><6 số>, vd TPE.PNKQ.2026009122.'),
    ('Phiếu giao việc (PGV)', 'Chứng từ giao việc cho kỹ thuật (màn Phiếu giao việc); nguồn duy nhất của phiếu nhập kết quả.'),
    ('Phiếu giao công tác (PCT)', 'Chứng từ phân công nhân sự (phân hệ Công việc); phải được duyệt thì mới nhập kết quả.'),
    ('Phiếu duyệt kết quả (PDKQ)', 'Bản ghi do người duyệt lập ở chế độ Duyệt kết quả (công khoán được duyệt, ngày bàn giao); trạng thái Đang tạo, '
                                   'Chờ hạch toán, Chờ BKS duyệt kết quả, Đã hạch toán.'),
    ('Chứng từ nguồn', 'Chứng từ của phiếu giao việc: hợp đồng dịch vụ / phụ lục, phiếu bảo hành, phiếu yêu cầu lắp đặt bàn giao, phiếu yêu cầu '
                       'giao việc khác.'),
    ('ĐM công (Định mức công)', 'Số công chuẩn của 1 dòng việc, chép từ phiếu giao việc.'),
    ('CK đề xuất duyệt / CK được tính dự kiến', 'Công khoán người thực hiện đề xuất (≤ ĐM công) / công khoán tính theo % hoàn thành.'),
    ('Công khoán chính / phụ', 'Chính = tổng công các bảng A; phụ = tổng công phụ tính P3 (bảng B); Tổng công định mức = chính + phụ (ngày).'),
    ('Đang tạo', 'Nhãn xám: phiếu lưu nháp — chỉ người lập thấy, sửa, xóa, gửi duyệt.'),
    ('Chờ duyệt kết quả', 'Nhãn cam: đã gửi duyệt, chờ người có quyền Duyệt.'),
    ('Đang duyệt kết quả', 'Nhãn cam: người duyệt đã Lưu phiếu duyệt nháp, chưa bấm Duyệt (nút “Tiếp tục duyệt”).'),
    ('Đã duyệt kết quả', 'Nhãn xanh lá: người duyệt đã Duyệt.'),
    ('Chờ BKS duyệt kết quả', 'Nhãn cam: bước sau duyệt do hệ thống ERP xử lý (chưa chuyển sang HRM).'),
    ('Không duyệt kết quả', 'Nhãn đỏ: bị trả về kèm lý do; người lập sửa và gửi lại.'),
    ('Cấu trúc phân cấp', 'Chứng từ nguồn > phiếu giao việc > phiếu nhập kết quả (1–1) > phiếu duyệt kết quả; phiếu nhập kết quả > (thiết bị > '
                          'dịch vụ / vật tư), lắp đặt > serial, công phụ P3, chấm công, ảnh.'),
], widths=[1.9, 4.1])

# ============================================================== PHẦN 2
d.h1('Phần 2. Phân quyền')
d.h2('1 Danh sách quyền')
d.p('Màn không gắn quyền ở menu và không chặn quyền khi mở (giữ như ERP): ai đăng nhập cũng vào được, dữ liệu theo phạm vi dưới đây. Các '
    'mã quyền: customer_care.phieu_nhap_ket_qua.view (“%s”, 3 mức Phòng ban / Công ty / Tổng công ty), customer_care.phieu_nhap_ket_qua.approve '
    '(“%s”, phụ thuộc quyền Xem), customer_care.phieu_nhap_ket_qua.create (“%s”, chỉ khai cho hệ thống ERP — dùng ở màn Phiếu giao việc). '
    'Quyền tính theo công ty đang làm việc; KHÔNG có đặc cách Super admin.' % (QV, QD, QN))
d.p('Nhóm quyền thao tác:')
d.table(['Ký hiệu', 'Tên quyền', 'Tác dụng trên màn hình'], [
    ('Q1', QD, 'Duyệt kết quả / Tiếp tục duyệt / Không duyệt kết quả phiếu Chờ duyệt kết quả, Đang duyệt kết quả CÙNG công ty với phiếu; '
               'mở lối vào “Phiếu nhập kết quả chờ duyệt”; được nhận thông báo phiếu chờ duyệt. Cũng cho xem chi tiết phiếu mình duyệt được.'),
    ('Q2', QN, 'Không dùng trên màn này: quyết định nút Nhập kết quả ở màn Phiếu giao việc (khai cho ERP).'),
    ('—', 'Người lập phiếu', 'Không phải quyền: điều kiện Sửa, Xóa, Lưu và gửi duyệt (phiếu Đang tạo / Không duyệt kết quả).'),
    ('—', 'Người thực hiện phiếu giao việc', 'Không phải quyền: thấy nút Nhập kết quả ở “Phiếu giao việc được giao” để lập phiếu.'),
], widths=[0.8, 2.2, 3.0])
d.p('Nhóm quyền quyết định phạm vi dữ liệu (một mã Xem, 3 mức):')
d.table(['Ký hiệu', 'Quyền – mức phạm vi', 'Phạm vi dữ liệu'], [
    ('V1', QV + ' – Tổng công ty', 'Mọi phiếu của mọi công ty (trừ phiếu Đang tạo của người khác); có ô lọc Công ty và Phòng ban.'),
    ('V2', QV + ' – Công ty', 'Phiếu thuộc công ty của người xem + phiếu mình lập; có ô lọc Phòng ban.'),
    ('V3', QV + ' – Phòng ban', 'Phiếu thuộc các phòng mình quản lý (trong công ty mình) + phiếu mình lập; có ô lọc Phòng ban.'),
    ('—', 'Không có quyền Xem', 'Chỉ phiếu mình lập. Không có ô lọc Công ty – Phòng ban.'),
], widths=[0.8, 2.2, 3.0])
d.p('Có nhiều mức cùng lúc thì áp mức rộng nhất (Tổng công ty > Công ty > Phòng ban). Phiếu Đang tạo chỉ người lập thấy, kể cả với V1.')
d.h2('2 Ma trận phân quyền')
d.table(['Chức năng', 'V1', 'V2', 'V3', 'Không quyền Xem', 'Q1 (cùng công ty)', 'Người lập'], [
    ('FR-01 Xem danh sách', '✅ mọi phiếu', '✅ công ty + mình lập', '✅ phòng quản lý + mình lập', '✅ mình lập', '✅ + lối chờ duyệt', '✅'),
    ('FR-02 Tìm kiếm và lọc', '✅ + Công ty, Phòng ban', '✅ + Phòng ban', '✅ + Phòng ban', '✅', '✅', '✅'),
    ('FR-03 Cài đặt bộ lọc', '✅', '✅', '✅', '✅', '✅', '✅'),
    ('FR-04 Tùy chỉnh cột', '✅', '✅', '✅', '✅', '✅', '✅'),
    ('FR-05 Tạo phiếu nhập kết quả', '—', '—', '—', '—', '—', '✅ người thực hiện PGV'),
    ('FR-06 Chỉnh sửa', '❌', '❌', '❌', '❌', '❌', '✅ Đang tạo / Không duyệt'),
    ('FR-07 Lưu và gửi duyệt', '❌', '❌', '❌', '❌', '❌', '✅ khi Tạo / Sửa'),
    ('FR-08 Xem chi tiết', '✅', '✅ theo mức', '✅ theo mức', '✅ mình lập', '✅ phiếu duyệt được', '✅'),
    ('FR-09 Xóa', '❌', '❌', '❌', '❌', '❌', '✅ Đang tạo / Không duyệt'),
    ('FR-10 Xem lịch sử', '✅', '✅', '✅', '✅', '✅', '✅'),
    ('FR-11 Duyệt kết quả', '❌', '❌', '❌', '❌', '✅ Chờ duyệt / Đang duyệt', '❌ (trừ khi có Q1)'),
    ('FR-12 Không duyệt kết quả', '❌', '❌', '❌', '❌', '✅ Chờ duyệt / Đang duyệt', '❌'),
    ('FR-13 In danh sách', '✅', '✅', '✅', '✅', '✅', '✅'),
    ('FR-14 Xuất Excel danh sách', '✅', '✅', '✅', '✅', '✅', '✅'),
    ('Khóa / In phiếu / Import', '—', '—', '—', '—', '—', '— (màn không có chức năng này)'),
], widths=[1.35, 0.85, 0.8, 0.8, 0.8, 0.9, 0.8])
d.p('Trường hợp không có quyền:')
d.bullets([
    'Không có quyền Xem và chưa lập phiếu nào → danh sách “Không có dữ liệu phù hợp.”.',
    'Mở thẳng chi tiết phiếu ngoài phạm vi, hoặc phiếu Đang tạo của người khác → chuyển trang 404.',
    'Mở thẳng màn Sửa phiếu không phải mình lập / sai trạng thái → chuyển trang 404.',
    'Bấm Duyệt / Không duyệt khi không có Q1 hoặc khác công ty → hệ thống từ chối “Không có quyền!” (nút vốn không hiện).',
    'Người duyệt là trưởng phòng mà phòng mình quản lý có nhân viên còn hàng quá hạn → bị chặn khi Lưu / Duyệt, hiện cửa sổ danh sách nhân '
    'viên quá hạn.',
])
d.p('Điều kiện hiển thị và thao tác:')
d.table(['Đối tượng', 'Điều kiện hiển thị', 'Ghi chú'], [
    ('Ô lọc Công ty', 'Có V1', 'Ô Phòng ban: có V1, V2 hoặc V3'),
    ('Nút Sửa, Xóa', 'Mình là người lập + Đang tạo / Không duyệt kết quả', 'Không đặc cách Super admin'),
    ('Nút Duyệt kết quả', 'Chờ duyệt kết quả + Q1 + cùng công ty', 'Mở chế độ duyệt'),
    ('Nút Tiếp tục duyệt', 'Đang duyệt kết quả + mình là người lập phiếu duyệt nháp', 'Mở lại chế độ duyệt'),
    ('Nút Không duyệt kết quả', 'Chờ duyệt / Đang duyệt kết quả + Q1 + cùng công ty (Đang duyệt: thêm là người lập phiếu duyệt nháp)', 'Hỏi lý do'),
    ('Lịch sử, In danh sách, Xuất Excel, Cấu hình cột, Cài đặt bộ lọc', 'Luôn hiện', 'Dữ liệu = phạm vi của người dùng'),
], widths=[1.9, 2.6, 1.5])

# ============================================================== PHẦN 3
d.h1('Phần 3. Đặc tả chi tiết theo từng chức năng')
d.h2('1 Sơ đồ UML tổng quan')
d.overview_figure2(
    [(A_QL, [0, 5, 6]), (A_TH, [1, 2, 3]), (A_DK, [4])],
    [('FR-01', 'Xem danh sách phiếu nhập kết quả', 'view'),
     ('FR-05', 'Tạo phiếu nhập kết quả', 'crud'),
     ('FR-06', 'Chỉnh sửa phiếu nhập kết quả', 'crud'),
     ('FR-09', 'Xóa phiếu nhập kết quả', 'action'),
     ('FR-11', 'Duyệt kết quả', 'action'),
     ('FR-13', 'In danh sách', 'io'),
     ('FR-14', 'Xuất Excel danh sách', 'io')],
    [('FR-02', 'Tìm kiếm và lọc', 'view', 'extend', [0], None),
     ('FR-03', 'Cài đặt bộ lọc', 'view', 'extend', [0], None),
     ('FR-04', 'Tùy chỉnh cột hiển thị', 'view', 'extend', [0], None),
     ('FR-07', 'Lưu và gửi duyệt', 'action', 'extend', [1, 2], None),
     ('FR-08', 'Xem chi tiết phiếu nhập kết quả', 'view', 'extend', [0], None),
     ('FR-10', 'Xem lịch sử thay đổi', 'view', 'extend', [0], None),
     ('FR-12', 'Không duyệt kết quả', 'action', 'extend', [4], None)],
    'Sơ đồ Use Case tổng quan màn Phiếu nhập kết quả')

d.h2('2 Đặc tả chi tiết từng chức năng')

# ------------------------------------------------------------ 2.1
fr(1, 'Xem danh sách phiếu nhập kết quả',
   rule=('- Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang và Cấu hình cột.', 'list'),
   intro=dict(
       ten='Truy cập và xem danh sách phiếu nhập kết quả theo phạm vi quyền',
       mota='Hiển thị các phiếu nhập kết quả trong phạm vi của người đăng nhập (quyền “%s” 3 mức; không có quyền thì phiếu mình lập), ở '
            'mọi trạng thái (%s); phiếu Đang tạo chỉ người lập thấy. Bảng 14 cột, cột Hành động tính nút theo từng dòng. Ngoài lối vào '
            'chính trên menu còn 2 lối vào cùng màn: “Phiếu nhập kết quả chờ duyệt” (phiếu Chờ duyệt kết quả cùng công ty, cho người có '
            'quyền Duyệt) và “Phiếu nhập kết quả của tôi” (phiếu mình lập). Danh sách không có nút Tạo mới: phiếu lập từ nút Nhập kết quả '
            'của phiếu giao việc (mục 2.5).' % (QV, ST),
       tacnhan=TN,
       dieukien='1. Người dùng đăng nhập thành công.\n2. Không cần quyền riêng để mở màn; dữ liệu giới hạn theo phạm vi quyền.',
       chinh='1. Người dùng vào màn theo đường dẫn ở mục Layout.\n'
             '2. Hệ thống xác định lối vào (Phiếu nhập kết quả / chờ duyệt / của tôi), đặt tiêu đề trang tương ứng, khôi phục bộ lọc đã '
             'ghi nhớ (nếu còn trong 10 phút) và cấu hình cột đã lưu của người dùng cho lối vào đó.\n'
             '3. Hệ thống đọc quyền Xem theo mức và quyền Duyệt ở công ty đang làm việc để xác định phạm vi, hiện ô lọc Công ty / Phòng ban.\n'
             '4. Hệ thống lấy phiếu trong phạm vi, khớp bộ lọc; sắp Ngày tạo mới nhất ở trên.\n'
             '5. Hệ thống hiển thị trang 1, 10 dòng/trang, dòng “Hiển thị a–b / N” và phân trang.\n'
             '6. Với từng dòng, hệ thống tính các nút ở cột Hành động: Sửa, Xóa (BR-06, BR-08), Duyệt kết quả / Tiếp tục duyệt (BR-09), '
             'Không duyệt kết quả (BR-10), Lịch sử (luôn có); 2 nút đầu hiện thẳng, các nút sau vào “Hành động khác” khi có trên 3 nút.\n'
             '7. Người dùng bấm Số phiếu nhập kết quả để mở chi tiết (mục 2.8); bấm Số phiếu giao việc / Số hợp đồng / Số phiếu Y/C để mở '
             'chứng từ ở tab trình duyệt mới.',
       phu='• Không có phiếu trong phạm vi / không khớp bộ lọc → bảng hiện %s.\n'
           '• Máy chủ lỗi khi nạp → thông báo %s, bảng trống.\n'
           '• Đổi giữa 3 lối vào → hệ thống bỏ bộ lọc của lối vào trước, nạp bộ lọc + cấu hình cột của lối vào mới.\n'
           '• Vừa Lưu / Gửi duyệt / Duyệt / Không duyệt / Xóa ở các màn con → quay về danh sách lối vào chính, dữ liệu nạp lại.\n'
           '• Phiên đăng nhập hết hạn → hệ thống báo hết phiên, chuyển về màn đăng nhập.' % (EMPTY, LOAD_ERR),
       dacbiet='Cột mặc định hiện: tất cả 14 cột. Cột khóa: STT, Số phiếu nhập kết quả, Hành động. Sắp xếp được: Số phiếu nhập kết quả, '
               'Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Ngày tạo, Ngày cập nhật; mặc định Ngày tạo mới nhất. Trạng thái không sắp xếp. '
               'Mỗi trang tối đa 100 dòng. Lối vào “chờ duyệt” không có trên menu (như ERP).'),
   layout=dict(entries=[
       (MENU, 'Lối vào chính. Hiển thị: phiếu nhập kết quả theo phạm vi quyền Xem, tiêu đề “Phiếu nhập kết quả”.'),
       ('', 'Lối vào khác (cùng màn, không có trên menu): “Phiếu nhập kết quả chờ duyệt” và “Phiếu nhập kết quả của tôi”; sau khi lưu / '
            'duyệt / xóa ở các màn con hệ thống quay về lối vào chính.')],
       shot=shot('01_list'), shot_caption='Màn Phiếu nhập kết quả (DNS Admin — quyền Tổng công ty)'),
   extra=[(shot('00_menu'), 'Mục Phiếu nhập kết quả trong nhóm Giao việc (phân hệ CSKH sau bán)'),
          (shot('05_wait_approve'), 'Lối vào Phiếu nhập kết quả chờ duyệt'),
          (shot('06_mine'), 'Lối vào Phiếu nhập kết quả của tôi'),
          (shot('03_empty'), 'Trạng thái không có dữ liệu phù hợp')],
   ui_kw=dict(required=False),
   ui=[
       ('Tiêu đề màn hình', 'Label', 'Hiển thị', '–', 'Hiển thị',
        ['- “Phiếu nhập kết quả” / “Phiếu nhập kết quả chờ duyệt” / “Phiếu nhập kết quả của tôi” theo lối vào', '- Cũng là tiêu đề bảng']),
       ('Nút In danh sách', 'Button', 'Enable', '–', 'Hiển thị', '- Bấm → mở cửa sổ Xem trước danh sách (mục 2.13).'),
       ('Nút Xuất Excel', 'Button', 'Enable', '–', 'Hiển thị', ['- Bấm → mở cửa sổ Chọn trường xuất file (mục 2.14)', '- Khóa khi đang xuất']),
       ('Nút Cấu hình cột hiển thị', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Bấm → mở cửa sổ Tuỳ chỉnh cột (mục 2.4).'),
       ('Cột STT', 'Table/Grid', 'Read-only', '–', 'Hiển thị', ['- Đánh số liên tục theo trang', '- Cột khóa, cố định khi cuộn ngang']),
       ('Cột Số phiếu nhập kết quả', 'Link', 'Enable', '–', 'Hiển thị',
        ['- Bấm → mở Chi tiết phiếu nhập kết quả trong cùng tab (mục 2.8)', '- Sắp xếp được; cột khóa, cố định khi cuộn ngang']),
       ('Cột Số phiếu giao việc', 'Link', 'Enable', '–', 'Hiển thị', ['- Bấm → chi tiết phiếu giao việc, tab mới', '- Sắp xếp được']),
       ('Cột Số hợp đồng', 'Link', 'Enable', '–', 'Hiển thị',
        ['- Hợp đồng dịch vụ / phụ lục → chi tiết hợp đồng; phiếu bảo hành → mã phiếu bảo hành, chi tiết phiếu bảo hành',
         '- Phiếu lắp đặt: số hợp đồng bán (mở hệ thống ERP)', '- Giao việc khác: trống; tab mới; sắp xếp được']),
       ('Cột Số phiếu Y/C', 'Link', 'Enable', '–', 'Hiển thị',
        ['- Phiếu yêu cầu lắp đặt bàn giao hoặc yêu cầu giao việc khác; bấm → chi tiết, tab mới', '- Sắp xếp được']),
       ('Cột Khách hàng', 'Table/Grid', 'Read-only', '–', 'Hiển thị', ['- Dạng “Mã KH-Tên khách hàng”', '- Tối đa 2 dòng']),
       ('Cột Người tạo / Người cập nhật / Người duyệt', 'Table/Grid', 'Read-only', '–', 'Hiển thị',
        ['- Dạng “Họ tên - Mã phòng ban”', '- Người duyệt trống khi chưa duyệt']),
       ('Cột Ngày tạo / Ngày cập nhật / Ngày duyệt', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', 'Hiển thị',
        ['- Ngày tạo, Ngày cập nhật sắp xếp được', '- Ngày duyệt trống khi chưa duyệt']),
       ('Cột Trạng thái', 'Badge', 'Read-only', 'Danh sách 6 giá trị', 'Hiển thị',
        ['- Xám: Đang tạo', '- Cam: Chờ duyệt kết quả, Đang duyệt kết quả, Chờ BKS duyệt kết quả', '- Xanh lá: Đã duyệt kết quả',
         '- Đỏ: Không duyệt kết quả', '- Không sắp xếp']),
       ('Cột Hành động', 'Table/Grid', 'Enable', '–', 'Hiển thị', [
           '- Sửa (bút) → 2.6', '- Xóa (thùng rác đỏ) → 2.9', '- Duyệt kết quả / Tiếp tục duyệt (dấu tích tròn) → 2.11',
           '- Không duyệt kết quả (dấu × tròn đỏ) → 2.12', '- Lịch sử (đồng hồ) → 2.10', '- Nút không đủ điều kiện thì ẩn; cột khóa']),
       ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', '- Giữa bảng: “Không có dữ liệu phù hợp.” khi N = 0.'),
       ('Dòng “Hiển thị a–b / N”', 'Label', 'Read-only', '–', 'Theo kết quả',
        ['- a–b: thứ tự dòng đầu – cuối của trang', '- N: tổng số phiếu trong phạm vi khớp bộ lọc']),
       ('Ô Số dòng/trang', 'Dropdown', 'Enable', '5, 10, 20, 50, 100', '10', ['- Mặc định: 10', '- Đổi giá trị → về trang 1']),
       ('Phân trang', 'Pagination', 'Enable', '–', 'Trang 1',
        ['- Nút về đầu, lùi, số trang, tiến, về cuối', '- Trang đầu: về đầu / lùi mờ; trang cuối: tiến / về cuối mờ']),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- “Lỗi khi tải dữ liệu” khi máy chủ lỗi.'),
   ],
   ev=[
       ('Mở màn hình', 'System',
        'Before:\n– Xác định lối vào theo đường dẫn; không chặn quyền khi mở.\n– Khôi phục bộ lọc (10 phút) và cấu hình cột của lối vào.\n'
        '– Đọc quyền Xem theo mức, quyền Duyệt → phạm vi + ô lọc Công ty / Phòng ban.\n'
        'During:\n– Lấy phiếu trong phạm vi, khớp bộ lọc; phiếu Đang tạo chỉ lấy của chính người xem; tính cờ nút từng dòng.\n'
        '– Máy chủ lỗi → hiển thị “Lỗi khi tải dữ liệu”.\n'
        'After:\n– Hiển thị trang 1, 10 dòng, phiếu mới tạo nhất ở trên, kèm dòng “Hiển thị a–b / N”.'),
       ('Bấm tiêu đề cột có sắp xếp', 'Click',
        'Before:\n– Chỉ 6 cột Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Ngày tạo, Ngày cập nhật hỗ trợ sắp xếp.\n'
        'During:\n– Ghi cột + chiều sắp xếp vào bộ lọc.\n'
        'After:\n– Lần 1 tăng dần, lần 2 giảm dần; nạp lại từ trang 1, giữ bộ lọc; độ rộng cột cố định nên bảng không nhảy bố cục.'),
       ('Bấm số trang hoặc nút tiến / lùi', 'Click',
        'Before:\n– Giữ nguyên bộ lọc và sắp xếp; bấm lại trang đang xem thì bỏ qua.\nDuring:\n– Nạp dữ liệu trang mới.\n'
        'After:\n– Hiển thị trang mới; STT tiếp tục liên tục.'),
       ('Đổi Số dòng/trang', 'Change',
        'Before:\n– Giữ nguyên bộ lọc và sắp xếp.\nDuring:\n– Tối đa 100 dòng/trang.\nAfter:\n– Về trang 1 và nạp lại theo số dòng mới.'),
       ('Bấm Số phiếu giao việc / Số hợp đồng / Số phiếu Y/C', 'Click',
        'Before:\n– Dòng có chứng từ tương ứng.\nDuring:\n– Màn đích tự kiểm quyền xem của nó.\n'
        'After:\n– Mở chi tiết chứng từ ở tab trình duyệt mới (hợp đồng bán hãng mở hệ thống ERP); danh sách giữ nguyên.'),
       ('Đổi lối vào (chính / chờ duyệt / của tôi)', 'System',
        'Before:\n– Cùng màn, khác tham số lối vào.\nDuring:\n– Xóa bộ lọc đã ghi nhớ của lối vào trước.\n'
        'After:\n– Nạp tiêu đề, bộ lọc, cấu hình cột của lối vào mới; chờ duyệt: phiếu Chờ duyệt kết quả cùng công ty (khi có quyền Duyệt).'),
   ])

# ------------------------------------------------------------ 2.2
fr(2, 'Tìm kiếm và lọc',
   rule=('- Kịch bản tìm kiếm, Bộ lọc và Dropdown.', 'search'),
   intro=dict(
       ten='Tìm kiếm và lọc danh sách phiếu nhập kết quả',
       mota='Thu hẹp danh sách trong phạm vi quyền. Ô tìm nhanh tìm theo số phiếu nhập kết quả; khối Tìm kiếm nâng cao có ô Công ty – Phòng '
            'ban (chỉ khi có quyền Xem theo mức) và 8 ô: Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Người duyệt, '
            'Trạng thái, Ngày tạo; bật / tắt bằng Cài đặt bộ lọc. Mọi điều kiện chỉ lọc TRONG phạm vi quyền, không mở rộng phạm vi.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng nhập số phiếu nhập kết quả vào ô tìm nhanh rồi bấm Tìm kiếm (hoặc nhấn Enter).\n'
             '2. Hoặc bấm Tìm kiếm nâng cao để mở khối ô lọc, chọn / nhập một hoặc nhiều tiêu chí.\n'
             '3. Ô chọn (Công ty, Phòng ban, Khách hàng, Người tạo, Người duyệt, Trạng thái, Ngày tạo) lọc ngay khi đổi; ô gõ chữ (Số phiếu '
             'giao việc, Số hợp đồng, Số phiếu Y/C) lọc khi bấm Tìm kiếm / nhấn Enter; về trang 1.\n'
             '4. Hệ thống nạp lại danh sách theo tất cả tiêu chí (kết hợp VÀ), cập nhật dòng “Hiển thị a–b / N” và phân trang.\n'
             '5. Khi người dùng mở chi tiết phiếu, hệ thống ghi nhớ bộ lọc 10 phút để khôi phục lúc quay lại.',
       phu='• Bấm Làm mới → xóa mọi tiêu chí kể cả ô tìm nhanh, bỏ sắp xếp, nạp lại từ trang 1.\n'
           '• Không có kết quả → bảng hiện %s.\n'
           '• Đổi Công ty → ô Phòng ban được xóa giá trị, danh sách phòng theo công ty mới.\n'
           '• Ô Khách hàng: gõ tối thiểu 2 ký tự mới hiện gợi ý.\n'
           '• Sang lối vào khác → bộ lọc của lối vào này bị xóa.' % EMPTY,
       dacbiet='Ô tìm nhanh, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C: khớp một phần, không phân biệt hoa / thường, bỏ khoảng trắng '
               'đầu / cuối, không giới hạn ký tự. Số hợp đồng tìm trên số hợp đồng dịch vụ / mã phiếu bảo hành / số hợp đồng bán. Ngày tạo: '
               'từ đầu ngày Từ ngày đến hết ngày Đến ngày. Công ty / Phòng ban lọc theo công ty / phòng của phiếu.'),
   layout=dict(menu=MENU + ' => Tìm kiếm nâng cao', shot=shot('02_filter'),
               shot_caption='Khối Bộ lọc danh sách đang mở tìm kiếm nâng cao (có ô Công ty, Phòng ban — quyền Tổng công ty)'),
   extra=[(shot('02b_filter_status'), 'Ô Trạng thái đang mở')],
   ui=[
       ('Ô tìm nhanh', 'Textbox', 'Enable', 'Không giới hạn ký tự', 'Không', 'Trống',
        ['- Gợi ý “Tìm theo số phiếu nhập kết quả”', '- Khớp một phần số phiếu', '- Chỉ lọc khi bấm Tìm kiếm / nhấn Enter']),
       ('Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bấm → áp ô tìm nhanh và ô gõ chữ, về trang 1.'),
       ('Nút Làm mới', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Xóa mọi tiêu chí kể cả ô tìm nhanh', '- Bỏ sắp xếp, về trang 1']),
       ('Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', 'Thu gọn',
        ['- Bấm → mở khối ô lọc, chữ đổi thành “Ẩn tìm kiếm nâng cao”', '- Bấm lại → thu gọn']),
       ('Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bấm → mở cửa sổ Cài đặt bộ lọc (mục 2.3).'),
       ('Công ty', 'Dropdown', 'Enable / Ẩn', 'Danh sách công ty', 'Không', 'Trống',
        ['- Chỉ hiện khi có quyền Xem mức Tổng công ty', '- Đổi → xóa ô Phòng ban, lọc ngay']),
       ('Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Phòng ban theo quyền', 'Không', 'Trống',
        ['- Hiện khi có quyền Xem (mọi mức)', '- Lọc ngay khi chọn']),
       ('Số phiếu giao việc', 'Textbox', 'Enable', 'Không giới hạn ký tự', 'Không', 'Trống',
        ['- Khớp một phần', '- Lọc khi bấm Tìm kiếm / nhấn Enter']),
       ('Số hợp đồng', 'Textbox', 'Enable', 'Không giới hạn ký tự', 'Không', 'Trống',
        ['- Khớp một phần số hợp đồng / mã phiếu bảo hành', '- Lọc khi bấm Tìm kiếm / nhấn Enter']),
       ('Số phiếu Y/C', 'Textbox', 'Enable', 'Không giới hạn ký tự', 'Không', 'Trống',
        ['- Khớp một phần số phiếu yêu cầu lắp đặt / giao việc khác', '- Lọc khi bấm Tìm kiếm / nhấn Enter']),
       ('Khách hàng', 'Dropdown', 'Enable', 'Tìm trong danh mục khách hàng', 'Không', 'Trống',
        ['- Gợi ý “Gõ để tìm khách hàng...”', '- Gõ tối thiểu 2 ký tự', '- Lọc đúng khách hàng đã chọn']),
       ('Người tạo', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Không', 'Trống', '- Lọc theo người lập phiếu nhập kết quả.'),
       ('Người duyệt', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Không', 'Trống', '- Lọc theo người đã duyệt kết quả.'),
       ('Trạng thái', 'Dropdown', 'Enable', 'Danh sách 6 giá trị', 'Không', 'Trống',
        ['- Mặc định: trống (mọi trạng thái)', '- Lựa chọn: Đang tạo', '- Chờ duyệt kết quả', '- Đang duyệt kết quả', '- Đã duyệt kết quả',
         '- Chờ BKS duyệt kết quả', '- Không duyệt kết quả']),
       ('Ngày tạo', 'Datepicker', 'Enable', 'dd/mm/yyyy', 'Không', 'Trống',
        ['- 2 ô Từ ngày, Đến ngày', '- Được bỏ trống một đầu', '- Lọc ngay khi chọn']),
       ('Nút × trong ô chọn', 'Icon Button', 'Enable', '–', '–', 'Ẩn', '- Xóa giá trị của ô đó và lọc lại.'),
   ],
   ev=[
       ('Đổi giá trị một ô chọn', 'Change',
        'Before:\n– Ô lọc đang bật trong Cài đặt bộ lọc.\nDuring:\n– Ghi nhận giá trị mới; giá trị không đổi thì bỏ qua.\n'
        'After:\n– Về trang 1 và nạp lại danh sách theo toàn bộ tiêu chí, trong phạm vi quyền.'),
       ('Bấm Tìm kiếm / nhấn Enter', 'Click',
        'Before:\n– Lấy giá trị ô tìm nhanh, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C; bỏ khoảng trắng đầu / cuối.\nDuring:\n– Tìm phiếu '
        'có số tương ứng chứa chuỗi nhập.\nAfter:\n– Về trang 1, nạp lại danh sách, cập nhật tổng số.'),
       ('Bấm Làm mới', 'Click',
        'Before:\n– Có hoặc không có tiêu chí đang áp.\nDuring:\n– Đưa mọi ô về trống, bỏ khách hàng đã chọn.\n'
        'After:\n– Bỏ sắp xếp, nạp lại trang 1; phạm vi quyền giữ nguyên.'),
       ('Đổi Công ty', 'Change',
        'Before:\n– Có quyền Xem mức Tổng công ty.\nDuring:\n– Xóa giá trị Phòng ban, nạp danh sách phòng của công ty mới.\n'
        'After:\n– Lọc phiếu thuộc công ty đó.'),
       ('Gõ vào ô Khách hàng', 'Change',
        'Before:\n– Đã gõ tối thiểu 2 ký tự.\nDuring:\n– Tìm trong danh mục khách hàng.\nAfter:\n– Hiện khách hàng khớp; chọn → lọc ngay.'),
       ('Quay lại từ màn chi tiết trong 10 phút', 'System',
        'Before:\n– Người dùng vừa mở chi tiết phiếu từ danh sách.\nDuring:\n– Đọc bộ lọc đã ghi nhớ.\n'
        'After:\n– Khôi phục bộ lọc, khách hàng đã chọn, trạng thái khối lọc; quá 10 phút thì bộ lọc về trống.'),
   ])

# ------------------------------------------------------------ 2.3
fr(3, 'Cài đặt bộ lọc',
   rule=('- Bộ lọc và Cấu hình cột.', 'search'),
   intro=dict(
       ten='Cài đặt các ô lọc hiển thị',
       mota='Cho mỗi người dùng tự chọn những ô lọc muốn thấy trong khối Tìm kiếm nâng cao và sắp lại thứ tự. Cấu hình lưu riêng theo '
            'người dùng và riêng cho từng lối vào (Phiếu nhập kết quả / chờ duyệt / của tôi), không đổi dữ liệu, không đổi phạm vi quyền.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm Cài đặt bộ lọc.\n'
             '2. Hệ thống mở cửa sổ “Cài đặt bộ lọc” liệt kê các mục lọc kèm ô tích, theo cấu hình đang lưu (9 mục khi có quyền Xem theo '
             'mức, 8 mục khi không có).\n'
             '3. Người dùng tích / bỏ tích và kéo biểu tượng kéo thả để đổi thứ tự.\n'
             '4. Người dùng bấm Lưu.\n'
             '5. Hệ thống lưu cấu hình theo người dùng + lối vào, báo “Cập nhật thành công”, đóng cửa sổ và vẽ lại khối lọc.',
       phu='• Bấm Khôi phục mặc định → tích lại đủ các mục theo thứ tự thiết kế; vẫn phải bấm Lưu.\n'
           '• Bỏ tích mục đang có giá trị lọc → ô bị ẩn.\n'
           '• Bấm Đóng / (x) / click ra ngoài cửa sổ → đóng, bỏ thay đổi chưa lưu.\n'
           '• Lưu không thành công → thông báo “Thao tác thất bại”, cấu hình cũ giữ nguyên.',
       dacbiet='9 mục: Công ty – Phòng ban (chỉ khi có quyền Xem theo mức), Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, '
               'Người tạo, Người duyệt, Trạng thái, Ngày tạo. Ô tìm nhanh luôn hiện, không nằm trong danh sách cài đặt.'),
   layout=dict(menu=MENU + ' => Cài đặt bộ lọc', shot=shot('26_filtercfg'), shot_caption='Cửa sổ Cài đặt bộ lọc',
               note='Modal Cài đặt bộ lọc được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Cài đặt bộ lọc”.'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị',
        '- “Tích chọn trường lọc muốn hiển thị; kéo để sắp xếp thứ tự. Cài đặt được lưu theo từng màn hình.”'),
       ('Danh sách mục lọc', 'Table/Grid', 'Enable', 'Danh sách 9 mục', '–', 'Theo cấu hình đã lưu',
        ['- Công ty – Phòng ban', '- Số phiếu giao việc', '- Số hợp đồng', '- Số phiếu Y/C', '- Khách hàng', '- Người tạo', '- Người duyệt',
         '- Trạng thái', '- Ngày tạo']),
       ('Ô tích từng mục', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích', '- Bỏ tích → ô lọc đó không hiện.'),
       ('Biểu tượng kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo để đổi vị trí mục lọc.'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bấm → lưu cấu hình theo người dùng, đóng cửa sổ.'),
       ('Nút Khôi phục mặc định', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích lại đủ các mục theo thứ tự thiết kế; chưa lưu.'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng cửa sổ, bỏ thay đổi chưa lưu.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Góc phải tiêu đề; giống nút Đóng.'),
       ('Thông báo kết quả lưu', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
        ['- Thành công: “Cập nhật thành công”', '- Thất bại: “Thao tác thất bại”']),
       ('Khối Tìm kiếm nâng cao sau khi lưu', 'Label', 'Hiển thị', '–', '–', 'Theo cấu hình', '- Chỉ hiện ô đã tích, đúng thứ tự.'),
   ],
   ev=[
       ('Bấm Cài đặt bộ lọc', 'Click',
        'Before:\n– Không cần quyền riêng.\nDuring:\n– Đọc cấu hình đang lưu của lối vào.\n'
        'After:\n– Mở cửa sổ (chưa lưu lần nào → đủ các mục).'),
       ('Kéo đổi vị trí một mục', 'Drag',
        'Before:\n– Kéo bằng biểu tượng kéo thả.\nAfter:\n– Cập nhật thứ tự trong cửa sổ; chỉ áp lên màn khi bấm Lưu.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình lưu theo người dùng hiện tại và lối vào đang mở.\nDuring:\n– Gửi danh sách mục đã tích theo '
        'đúng thứ tự.\n' + ERR + '\nAfter:\n– Hiển thị “Cập nhật thành công”, đóng cửa sổ, vẽ lại khối lọc.'),
       ('Bấm Khôi phục mặc định', 'Click',
        'Before:\n– Không hỏi xác nhận.\nAfter:\n– Tích lại đủ các mục, thứ tự thiết kế gốc; chưa lưu.'),
       ('Bấm Đóng / (x) / click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận kể cả khi đã đổi.\nAfter:\n– Đóng cửa sổ, bỏ thay đổi chưa lưu.'),
       ('Tải lại trang / đăng nhập lại / đổi trình duyệt', 'System',
        'Before:\n– Cấu hình đã lưu trên máy chủ theo người dùng và lối vào.\nDuring:\n– Đọc lại cấu hình khi mở màn; lối vào khác dùng '
        'cấu hình riêng của nó.\nAfter:\n– Khối Tìm kiếm nâng cao hiện đúng các ô đã tích, đúng thứ tự; người dùng khác không bị ảnh hưởng.'),
   ])

# ------------------------------------------------------------ 2.4
fr(4, 'Tùy chỉnh cột hiển thị',
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(
       ten='Tùy chỉnh cột của bảng danh sách',
       mota='Cho mỗi người dùng bật / tắt và kéo sắp xếp 14 cột của bảng. Ba cột STT, Số phiếu nhập kết quả, Hành động bị khóa; cấu hình lưu '
            'theo người dùng và riêng cho từng lối vào trên máy chủ, chỉ đổi cách hiển thị, không đổi dữ liệu, bộ lọc hay tổng số.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm nút Cấu hình cột hiển thị.\n'
             '2. Hệ thống mở cửa sổ “Tuỳ chỉnh cột” liệt kê 14 cột theo cấu hình đang lưu.\n'
             '3. Người dùng tích / bỏ tích, kéo biểu tượng kéo thả để đổi thứ tự.\n'
             '4. Người dùng bấm Lưu.\n'
             '5. Hệ thống lưu cấu hình, báo “Cập nhật thành công” và vẽ lại bảng.',
       phu='• Bấm Chọn tất cả / Bỏ chọn hết → tích / bỏ tích mọi cột không khóa; chưa lưu.\n'
           '• Bấm Đóng / (x) / click ra ngoài cửa sổ → đóng, bảng giữ đúng cấu hình đang áp.\n'
           '• Lưu không thành công → thông báo “Thao tác thất bại”.',
       dacbiet='Mặc định hiện đủ 14 cột. Cấu hình ghi nhớ theo người dùng trên máy chủ: giữ sau khi tải lại trang, đăng nhập lại, đổi '
               'trình duyệt; người dùng khác không bị ảnh hưởng. Cột đang hiện được tích sẵn khi Xuất Excel.'),
   layout=dict(menu=MENU + ' => Cấu hình cột', shot=shot('25_colcfg'), shot_caption='Cửa sổ Tùy chỉnh cột',
               note='Modal Tùy chỉnh cột được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Tuỳ chỉnh cột”.'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Tích chọn cột cần hiển thị, kéo để đổi thứ tự cột trên bảng.”'),
       ('Danh sách cột', 'Table/Grid', 'Enable', 'Danh sách 14 cột', '–', 'Theo cấu hình đã lưu',
        '- STT, Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Ngày tạo, Người cập nhật, '
        'Ngày cập nhật, Người duyệt, Ngày duyệt, Trạng thái, Hành động.'),
       ('Ô tích cột thường', 'Checkbox', 'Enable', '–', 'Không', 'Đang tích', '- Bỏ tích → cột ẩn khỏi bảng.'),
       ('Ô tích cột khóa', 'Checkbox', 'Disable', '–', '–', 'Đang tích',
        ['- STT, Số phiếu nhập kết quả, Hành động', '- Có biểu tượng ổ khóa; không ẩn, không đổi vị trí được']),
       ('Biểu tượng kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo để đổi vị trí cột; cột khóa không kéo được.'),
       ('Nút Chọn tất cả', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích mọi cột không khóa.'),
       ('Nút Bỏ chọn hết', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bỏ tích mọi cột không khóa.'),
       ('Dòng “Đang chọn n/14 cột”', 'Label', 'Read-only', '–', '–', 'Theo cấu hình', '- n = số cột đang tích.'),
       ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Lưu cấu hình theo người dùng, vẽ lại bảng.'),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, bỏ thay đổi chưa lưu.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Góc phải tiêu đề; giống nút Đóng.'),
       ('Thông báo kết quả lưu', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
        ['- Thành công: “Cập nhật thành công”', '- Thất bại: “Thao tác thất bại”']),
   ],
   ev=[
       ('Bấm Cấu hình cột hiển thị', 'Click',
        'Before:\n– Không cần quyền riêng.\nDuring:\n– Đọc cấu hình cột của người dùng cho lối vào.\nAfter:\n– Mở cửa sổ.'),
       ('Kéo biểu tượng kéo thả', 'Drag',
        'Before:\n– Cột khóa không đổi được vị trí.\nAfter:\n– Đổi thứ tự cột trong danh sách; chưa áp lên bảng.'),
       ('Tích / bỏ tích một cột', 'Change',
        'Before:\n– Cột khóa không cho bỏ tích.\nAfter:\n– Cập nhật dòng “Đang chọn n/14 cột”.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Cấu hình lưu theo người dùng hiện tại và lối vào.\nDuring:\n– Gửi danh sách cột đã tích theo thứ tự.\n' + ERR + '\n'
        'After:\n– Hiển thị “Cập nhật thành công”, đóng cửa sổ, vẽ lại bảng.'),
       ('Bấm Đóng / (x) / click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng cửa sổ; bảng giữ cấu hình đang áp.'),
       ('Bấm Chọn tất cả / Bỏ chọn hết', 'Click',
        'Before:\n– Chỉ tác động cột không khóa; 3 cột khóa luôn tích.\nDuring:\n– Tích / bỏ tích hàng loạt, cập nhật dòng “Đang chọn '
        'n/14 cột”.\nAfter:\n– Chưa áp lên bảng cho tới khi bấm Lưu; tải lại trang / đăng nhập lại vẫn giữ cấu hình đã lưu trên máy chủ.'),
   ])

# ------------------------------------------------------------ 2.5
FORM_UI = [
    ('Dòng người tạo', 'Label', 'Read-only', '–', '–', 'Người đăng nhập', '- Góc phải khối Thông tin khách hàng: người lập + ngày giờ.'),
    ('Phiếu giao việc', 'Link', 'Read-only', '–', 'Có (*)', 'Theo phiếu giao việc',
     ['- Mã phiếu giao việc chọn sẵn, không đổi được', '- Bấm → chi tiết phiếu giao việc, tab mới']),
    ('Ô chứng từ nguồn', 'Link', 'Read-only', '–', 'Có (*)', 'Theo phiếu giao việc',
     ['- Phiếu YCGV khác (giao việc khác) / Hợp đồng (lắp đặt)', '- Bấm → chi tiết chứng từ, tab mới']),
    ('Khách hàng', 'Textbox', 'Read-only', '–', 'Có (*)', 'Theo phiếu giao việc', '- “Mã KH - Tên khách hàng”.'),
    ('Địa chỉ lắp đặt', 'Textbox', 'Read-only', '–', 'Không', 'Theo chứng từ', '- Hiện với phiếu lắp đặt / hợp đồng.'),
    ('Người liên hệ', 'Textbox', 'Read-only', '–', 'Có (*)', 'Theo chứng từ', '- Kèm SĐT liên hệ, Người yêu cầu, SĐT người yêu cầu.'),
    ('Ghi chú', 'Textarea', 'Enable', 'Không giới hạn', 'Không', 'Trống', '- Gợi ý “Nhập ghi chú”.'),
    ('Khối Chấm công', 'Table/Grid', 'Enable', '–', 'Không', 'Theo chấm công HRM',
     ['- Cột: STT, Ngày làm việc, Chấm công theo HRM (Checkin, Checkout, Giờ làm việc), Điều chỉnh theo thực tế (Checkin, Checkout, Giờ '
      'làm việc)', '- Ô điều chỉnh gợi ý “Chọn giờ”', '- Chưa có ngày công → “Không có dữ liệu”']),
    ('Khối File ảnh đính kèm', 'Table/Grid', 'Enable', 'png, jpg, jpeg, pdf, doc, docx, xls, xlsx; ≤ 5MB/tệp', 'Có khi có dòng 100%', 'Trống',
     ['- 2 khối Ảnh công trình, Ảnh biên bản bàn giao, mỗi khối có nút Thêm tài liệu', '- Bảng STT, Upload / File, Dung lượng; '
      '“Chưa có tài liệu nào.”', '- Thiếu khi có dòng 100% → ' + G1 + ' / ' + G2]),
    ('Bảng A - TÍNH CÔNG BẢO HÀNH SỬA CHỮA', 'Table/Grid', 'Enable', '–', '–', 'Theo phiếu giao việc',
     ['- Phiếu từ hợp đồng / phiếu bảo hành: I - Bảo hành hoặc I - Dịch vụ sửa chữa, II. Danh mục thiết bị cần bảo dưỡng',
      '- Cột: STT, Nội dung công việc, ĐVT, Kết quả (Đã hoàn thành, Hoàn thành %), SL bàn giao, Serial, ĐM công, CK đề xuất duyệt, CK '
      'được tính dự kiến, Ghi chú', '- Dòng “Tổng công được tính”']),
    ('Bảng A - Hạng mục lắp đặt, bàn giao', 'Table/Grid', 'Enable', '–', '–', 'Theo phiếu giao việc',
     ['- Phiếu lắp đặt: Hàng hóa, Model, ĐVT, SL bàn giao, SL tính công khoán, % Hoàn thành, ĐM công, CK được tính dự kiến, Serial, '
      'Kết quả, Ghi chú, Tổng cộng', '- Dòng tích hoàn thành phải đủ serial, serial không trùng']),
    ('Bảng A - TÍNH CÔNG DỊCH VỤ ĐÍNH KÈM', 'Table/Grid', 'Enable', '–', '–', 'Theo phiếu giao việc',
     '- Phiếu giao việc khác: Dịch vụ đi kèm, ĐM công, CK đề xuất (≤ ĐM công).'),
    ('Ô Hoàn thành / % Hoàn thành', 'Checkbox', 'Enable', '0 – 100%', 'Không', 'Chưa tích / 0',
     ['- Tích ô tiêu đề → tích cả cột', '- Đổi → tính lại CK được tính dự kiến và tổng']),
    ('Ô Serial', 'Textbox', 'Enable', 'Khác 0', 'Có khi tích hoàn thành (bảo hành, lắp đặt)', 'Theo phiếu',
     ['- Gợi ý “Nhập serial”', '- Thiếu → ' + REQ, '- Bằng 0 → ' + NOT0, '- Trùng → “Serial \"<giá trị>\" đang bị trùng trong danh sách”']),
    ('Ô CK đề xuất duyệt', 'Textbox', 'Enable', '0 – ĐM công', 'Không', '0', ['- Chỉ nhận số', '- Vượt ĐM công → ' + OVER]),
    ('Khối B - Công phụ tính P3', 'Table/Grid', 'Enable', '–', '–', 'Trống',
     ['- I - Công việc phụ tính P3: Công phụ tính P3 (*), Đã hoàn thành, ĐM công (*), CK đề xuất duyệt, Ghi chú, Xóa dòng',
      '- Nút Thêm dòng; gợi ý “Nhập công phụ tính P3”, “Nhập ĐM công”, “Nhập ghi chú”', '- Thiếu tên / ĐM công → ' + REQ,
      '- II - Tổng công định mức: Công khoán chính, Công khoán phụ, Tổng công định mức (ngày)']),
    ('Khối C - DANH SÁCH VẬT TƯ BÁN THÊM', 'Table/Grid', 'Enable', '0 – Số lượng HĐ', 'Không', 'Theo phiếu',
     ['- Tên vật tư, ĐVT, Số lượng HĐ, Số lượng giao', '- Vượt → ' + MAXV]),
    ('Nút Lưu', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Nút viền, biểu tượng đĩa', '- Lưu nháp (Đang tạo), không hỏi xác nhận']),
    ('Nút Lưu và Gửi duyệt', 'Button', 'Enable', '–', '–', 'Hiển thị', ['- Nút xanh, biểu tượng máy bay giấy', '- Mục 2.7']),
    ('Nút Quay lại', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Về màn trước; đã đổi dữ liệu thì hỏi “Thông tin chưa lưu”.'),
    ('Hộp Thông tin chưa lưu', 'Popup', 'Hiển thị', '–', '–', 'Ẩn',
     '- “Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?”, nút Thoát, Ở lại.'),
    ('Hộp Cảnh báo !', 'Popup', 'Hiển thị', '–', '–', 'Ẩn', '- Danh sách hàng lắp đặt chưa có phiếu xuất kho đủ số lượng.'),
    ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
     ['- “Bạn chưa nhập đầy đủ thông tin.”', '- “Vui lòng kiểm tra lại thông tin đã nhập”', '- ' + DUP, '- ' + PCT]),
]

fr(5, 'Tạo phiếu nhập kết quả', usecase=('FR-05', 'Tạo phiếu nhập kết quả', 'crud', A_TH),
   rule=('- Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX.', 'create'),
   intro=dict(
       ten='Lập phiếu nhập kết quả từ 1 phiếu giao việc (lưu nháp)',
       mota='Màn Tạo phiếu nhập kết quả luôn mở từ 1 phiếu giao việc (nút Nhập kết quả ở màn Phiếu giao việc được giao / Phiếu giao việc). '
            'Hệ thống chép sẵn thông tin khách hàng, chứng từ nguồn, chấm công HRM, các dòng việc đã giao (bảo hành / sửa chữa – bảo dưỡng / '
            'lắp đặt bàn giao / dịch vụ đính kèm), vật tư bán thêm và ĐM công. Người thực hiện ghi kết quả từng dòng (đã hoàn thành, % hoàn '
            'thành, serial, công khoán đề xuất), điều chỉnh giờ làm thực tế, thêm ảnh công trình / biên bản bàn giao, công phụ P3, ghi chú. '
            'Bấm Lưu → phiếu ở trạng thái Đang tạo, phiếu giao việc chuyển Đang nhập kết quả; bấm Lưu và Gửi duyệt → mục 2.7.',
       tacnhan='Người dùng có quyền thực hiện chức năng: người thực hiện của phiếu giao việc (nút Nhập kết quả chỉ hiện cho người thực hiện); '
               'theo thiết kế người có quyền “%s” cũng được (chỉ khai cho ERP).' % QN,
       dieukien='1. Người dùng đăng nhập thành công.\n2. Phiếu giao việc Chờ thực hiện, phiếu giao công tác chứa phiếu đã được duyệt.\n'
                '3. Phiếu giao việc chưa có phiếu nhập kết quả.',
       chinh='1. Người dùng vào Phiếu giao việc được giao, bấm Nhập kết quả ở dòng phiếu (hoặc nút Nhập kết quả ở chi tiết phiếu giao việc).\n'
             '2. Hệ thống mở trang “Tạo phiếu nhập kết quả” trong cùng tab với phiếu giao việc chọn sẵn, nạp dữ liệu nguồn.\n'
             '3. Hệ thống hiển thị khối Thông tin khách hàng (chỉ đọc), Chấm công, File ảnh đính kèm, các bảng A theo loại phiếu, B - Công '
             'phụ tính P3, C - Danh sách vật tư bán thêm.\n'
             '4. Người dùng tích Đã hoàn thành / nhập % hoàn thành, serial, CK đề xuất duyệt, ghi chú từng dòng; điều chỉnh giờ thực tế; '
             'thêm ảnh; bấm Thêm dòng để nhập công phụ P3.\n'
             '5. Hệ thống tính lại ngay CK được tính dự kiến, tổng công từng bảng, Công khoán chính / phụ, Tổng công định mức.\n'
             '6. Người dùng bấm Lưu; hệ thống kiểm tra toàn bộ form, có lỗi thì tô đỏ mọi ô lỗi, báo và cuộn tới ô đầu.\n'
             '7. Hợp lệ → hệ thống kiểm trùng phiếu, phiếu giao công tác đã duyệt, serial, phiếu xuất kho hàng lắp đặt; sinh mã, lưu phiếu '
             'Đang tạo, ghi tiến độ, chuyển phiếu giao việc sang Đang nhập kết quả, ghi lịch sử “Tạo mới” và “Thay đổi trạng thái” của '
             'phiếu giao việc.\n'
             '8. Hệ thống báo “Tạo phiếu nhập kết quả thành công.” và chuyển về danh sách Phiếu nhập kết quả.',
       phu='• Thiếu phiếu giao việc / phiếu giao việc không tồn tại → trang 404; lỗi nạp → “Không lấy được dữ liệu phiếu giao việc.”, quay về '
           'chi tiết phiếu giao việc.\n'
           '• Phiếu giao việc đã có phiếu nhập kết quả → %s.\n'
           '• Phiếu giao công tác chưa duyệt → %s.\n'
           '• Thiếu serial / tên, ĐM công dòng P3 / ảnh khi có dòng 100%% → lỗi dưới ô, “Bạn chưa nhập đầy đủ thông tin.”.\n'
           '• CK đề xuất vượt ĐM công / SL vượt / serial bằng 0 hoặc trùng → lỗi dưới ô, “Vui lòng kiểm tra lại thông tin đã nhập”.\n'
           '• Serial đã dùng ở phiếu khác → thông báo của hệ thống, serial mới nhập bị xóa để nhập lại.\n'
           '• Hàng lắp đặt chưa xuất kho đủ → hộp “Cảnh báo !” liệt kê hàng.\n'
           '• Bấm Quay lại khi đã đổi dữ liệu → hộp “Thông tin chưa lưu” (Thoát / Ở lại).' % (DUP, PCT),
       dacbiet='Không có Lưu và tiếp tục (form lập từ 1 phiếu giao việc). Mã phiếu <mã công ty>.PNKQ.<năm><6 số>. Ảnh tải lên ngay khi chọn '
               'tệp (≤ 5MB, png / jpg / jpeg / pdf / doc / docx / xls / xlsx). Khóa nút trong lúc lưu. Màn Tạo không kiểm quyền khi mở (giữ như '
               'ERP) — điều kiện nằm ở nút Nhập kết quả.'),
   layout=dict(entries=[
       (MENU_DG + ' => Nhập kết quả',
        'Lối vào chính (#12139): ở dòng phiếu giao việc Chờ thực hiện, bấm Nhập kết quả ở cột Hành động; màn Tạo mở trong cùng tab.'),
       ('', 'Lối vào khác: nút Nhập kết quả ở chi tiết phiếu giao việc (Phiếu giao việc / Phiếu giao việc được giao). Danh sách Phiếu nhập kết '
            'quả không có nút Tạo mới.')],
       shot=shot('40_create'), shot_caption='Màn Tạo phiếu nhập kết quả từ phiếu giao việc hợp đồng'),
   extra=[(shot('39_pgvdg'), 'Màn Phiếu giao việc được giao — nút Nhập kết quả ở cột Hành động'),
          (shot('40_create_full'), 'Toàn trang Tạo phiếu nhập kết quả (phiếu từ hợp đồng)'),
          (shot('41_create_ld_full'), 'Tạo phiếu nhập kết quả từ phiếu yêu cầu lắp đặt, bàn giao'),
          (shot('42_validate'), 'Lỗi kiểm tra ảnh bắt buộc (câu lỗi gán trên trình duyệt đúng theo code, không bấm Lưu)'),
          (shot('42b_validate_p3'), 'Lỗi kiểm tra dòng công phụ P3 (giả lập trên trình duyệt)'),
          (shot('44_unsaved'), 'Hộp Thông tin chưa lưu khi bấm Quay lại')],
   ui=[('Tiêu đề trang', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Tạo phiếu nhập kết quả”.')] + FORM_UI,
   ev=[
       ('Bấm Nhập kết quả (màn Phiếu giao việc)', 'Click',
        'Before:\n– Nút hiện khi phiếu giao việc Chờ thực hiện, phiếu giao công tác đã duyệt, chưa có phiếu nhập kết quả, mình là người thực '
        'hiện.\nDuring:\n– Mở màn Tạo kèm phiếu giao việc; thiếu / sai phiếu → trang 404.\nAfter:\n– Nạp dữ liệu nguồn.'),
       ('Mở màn Tạo', 'System',
        'Before:\n– Không kiểm quyền (giữ như ERP).\nDuring:\n– Chép khách hàng, chứng từ, chấm công, dòng việc, ĐM công từ phiếu giao '
        'việc.\n– Lỗi nạp → “Không lấy được dữ liệu phiếu giao việc.”, quay về chi tiết phiếu giao việc.\n'
        'After:\n– Hiển thị form, tính sẵn tổng công.'),
       ('Tích Đã hoàn thành / nhập % / CK đề xuất', 'Change',
        'Before:\n– Ô số chặn chữ.\nDuring:\n– Vượt ĐM công → ' + OVER + ' dưới ô ngay; hợp lệ thì xóa lỗi.\n'
        'After:\n– Tính lại CK được tính dự kiến, tổng bảng, Công khoán chính / phụ, Tổng công định mức; bật / tắt yêu cầu ảnh.'),
       ('Bấm Thêm tài liệu và chọn tệp', 'Click',
        'Before:\n– Kiểm đuôi tệp và dung lượng ≤ 5MB.\nDuring:\n– Tải tệp lên kho lưu trữ; sai → “File không hợp lệ” / “Dung lượng '
        'tối đa 5MB”.\nAfter:\n– Thêm dòng tệp vào khối, xóa lỗi ảnh bắt buộc.'),
       ('Bấm Thêm dòng / Xóa dòng (công phụ P3)', 'Click',
        'Before:\n– Chỉ ở màn Tạo / Sửa.\nDuring:\n– Thêm dòng trống / xóa đúng dòng bấm.\nAfter:\n– Tính lại Công khoán phụ, Tổng.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Kiểm tra cùng lúc: serial dòng tích, tên + ĐM công P3, ảnh khi có dòng 100%, CK đề xuất ≤ ĐM công, SL ≤ giới hạn.\n'
        '– Có lỗi → tô đỏ mọi ô lỗi, báo “Bạn chưa nhập đầy đủ thông tin.” / “Vui lòng kiểm tra lại thông tin đã nhập”, cuộn tới ô đầu.\n'
        'During:\n– Kiểm trùng phiếu (' + DUP + '), phiếu giao công tác đã duyệt, serial, phiếu xuất kho; sinh mã, lưu phiếu Đang tạo, '
        'ghi tiến độ; phiếu giao việc → Đang nhập kết quả.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử “Tạo mới”; báo “Tạo phiếu nhập kết quả thành công.”; về danh sách Phiếu nhập kết quả.'),
       ('Bấm Quay lại / rời trang', 'Click',
        'Before:\n– Có thay đổi so với lúc mở → hộp “Thông tin chưa lưu”.\nDuring:\n– Thoát → bỏ dữ liệu; Ở lại → đóng hộp.\n'
        'After:\n– Về màn trước (lùi 1 bước).'),
   ])

# ------------------------------------------------------------ 2.6
fr(6, 'Chỉnh sửa phiếu nhập kết quả', usecase=('FR-06', 'Chỉnh sửa phiếu nhập kết quả', 'crud', A_TH),
   rule=('- Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX.', 'create'),
   intro=dict(
       ten='Sửa phiếu nhập kết quả Đang tạo hoặc Không duyệt kết quả',
       mota='Người lập mở lại phiếu của mình khi phiếu còn Đang tạo (lưu nháp) hoặc vừa bị Không duyệt kết quả để sửa kết quả, ảnh, công phụ, '
            'ghi chú; form giống màn Tạo, dữ liệu điền sẵn theo lần lưu trước. Bấm Lưu → phiếu (trở về) Đang tạo; bấm Lưu và Gửi duyệt → '
            'Chờ duyệt kết quả (mục 2.7). Phiếu giao việc, khách hàng, chứng từ nguồn không đổi được. Không có quy tắc trùng giữa các phiếu '
            'ngoài “1 phiếu giao việc chỉ 1 phiếu nhập kết quả” (không tính chính phiếu đang sửa).',
       tacnhan='Người dùng có quyền thực hiện chức năng: người lập phiếu (không đặc cách Super admin; quyền Xem / Duyệt không cho sửa phiếu '
               'người khác).',
       dieukien='1. Người dùng đăng nhập thành công.\n2. Người đăng nhập là người lập phiếu.\n3. Phiếu Đang tạo hoặc Không duyệt kết quả.',
       chinh='1. Người dùng bấm Sửa (biểu tượng bút) ở cột Hành động hoặc nút Sửa ở chân trang chi tiết.\n'
             '2. Hệ thống kiểm tra người lập + trạng thái, mở trang “Sửa phiếu nhập kết quả: <mã>”.\n'
             '3. Hệ thống điền sẵn mọi khối theo dữ liệu đã lưu (kết quả từng dòng, serial, ảnh kèm dung lượng, công phụ P3, ghi chú, giờ '
             'điều chỉnh).\n'
             '4. Người dùng sửa các ô được phép (như màn Tạo).\n'
             '5. Người dùng bấm Lưu; hệ thống kiểm tra như màn Tạo.\n'
             '6. Hợp lệ → hệ thống cập nhật phiếu (trạng thái Đang tạo), ghi lại tiến độ, ghi lịch sử “Thay đổi thông tin” với giá trị cũ → '
             'mới của từng trường / bảng con.\n'
             '7. Hệ thống báo “Chỉnh sửa phiếu nhập kết quả thành công.” và về danh sách Phiếu nhập kết quả.',
       phu='• Không phải người lập / trạng thái khác Đang tạo, Không duyệt kết quả → trang 404 (mở thẳng đường dẫn) hoặc hệ thống từ chối '
           '“Bạn không có quyền sửa phiếu nhập kết quả này” khi lưu.\n'
           '• Phiếu đã bị người khác đổi trạng thái trong lúc sửa → %s.\n'
           '• Lỗi kiểm tra → như màn Tạo.\n'
           '• Bấm Quay lại khi đã đổi → hộp “Thông tin chưa lưu”; chưa đổi → về màn trước ngay.\n'
           '• Sửa phiếu Không duyệt rồi bấm Lưu → phiếu về Đang tạo, chỉ người lập thấy.' % CONFLICT,
       dacbiet='Trường không sửa được: Phiếu giao việc, chứng từ nguồn, Khách hàng, Người liên hệ, Người yêu cầu (chép từ phiếu giao việc), các '
               'cột ĐM công, SL bàn giao. Phiếu không có Khóa / Mở khóa. Lịch sử ghi theo trường và theo bảng con (Thiết bị bảo hành, Hàng lắp '
               'đặt, Công phụ tính P3, Chấm công, Ảnh công trình…).'),
   layout=dict(menu=MENU + ' => Sửa', shot=shot('45_edit'), shot_caption='Màn Sửa phiếu nhập kết quả (phiếu Đang tạo của DNS Admin)',
               note='Nút Sửa nằm ở cột Hành động của danh sách và ở chân trang chi tiết phiếu.'),
   extra=[(shot('45_edit_full'), 'Toàn trang Sửa phiếu nhập kết quả')],
   ui=[('Tiêu đề trang', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- “Sửa phiếu nhập kết quả: <mã>”.'),
       ('Nút Sửa (dòng / chi tiết)', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Theo điều kiện', '- Hiện khi đủ BR-06.')] + FORM_UI,
   ev=[
       ('Bấm Sửa', 'Click',
        'Before:\n– Nút chỉ hiện khi mình là người lập + Đang tạo / Không duyệt kết quả.\nDuring:\n– Mở trang Sửa.\nAfter:\n– Nạp dữ liệu phiếu.'),
       ('Mở trang Sửa', 'System',
        'Before:\n– Kiểm người lập + trạng thái; không đạt hoặc phiếu không còn → trang 404.\nDuring:\n– Nạp phiếu, ảnh, dung lượng ảnh, '
        'dữ liệu nguồn.\n– Lỗi khác → “Không tải được phiếu nhập kết quả.”.\nAfter:\n– Hiển thị form điền sẵn.'),
       ('Đổi giá trị ô', 'Change',
        'Before:\n– Ô được phép sửa.\nDuring:\n– Kiểm tra định dạng ngay khi gõ.\nAfter:\n– Tính lại tổng; đánh dấu form có thay đổi.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Kiểm tra như màn Tạo; kiểm lại người lập + trạng thái (không đạt → từ chối / ' + CONFLICT + ').\n'
        'During:\n– Cập nhật phiếu về Đang tạo, ghi lại tiến độ, phiếu giao việc giữ / về Đang nhập kết quả.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử “Thay đổi thông tin” (cũ → mới); báo “Chỉnh sửa phiếu nhập kết quả thành công.”; về danh sách.'),
       ('Bấm Quay lại / rời trang', 'Click',
        'Before:\n– Có thay đổi → hộp “Thông tin chưa lưu”.\nDuring:\n– Thoát → bỏ thay đổi; Ở lại → đóng hộp.\nAfter:\n– Về màn trước.'),
   ])

# ------------------------------------------------------------ 2.7
fr(7, 'Lưu và gửi duyệt', usecase=('FR-07', 'Lưu và gửi duyệt', 'action', A_TH),
   rule=('- Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX.', 'create'),
   intro=dict(
       ten='Lưu phiếu nhập kết quả và gửi người duyệt kết quả',
       mota='Ở màn Tạo hoặc Sửa, người lập bấm Lưu và Gửi duyệt để lưu và chuyển phiếu sang Chờ duyệt kết quả. Hệ thống luôn hỏi xác nhận; khi '
            'không có dòng nào hoàn thành, câu hỏi đổi thành cảnh báo phiếu không hoàn thành công việc. Gửi xong phiếu khóa với người lập '
            '(không sửa, không xóa), phiếu giao việc chuyển Đã nhập kết quả, người có quyền “%s” cùng công ty nhận thông báo '
            '“[PNKQ] Chờ duyệt”. Kiểm tra dữ liệu giống nút Lưu.' % QD,
       tacnhan='Người dùng có quyền thực hiện chức năng: người lập phiếu (màn Tạo: người thực hiện phiếu giao việc).',
       dieukien='1. Người dùng đăng nhập thành công.\n2. Đang ở màn Tạo, hoặc màn Sửa phiếu Đang tạo / Không duyệt kết quả của mình.',
       chinh='1. Người dùng nhập / sửa kết quả rồi bấm Lưu và Gửi duyệt.\n'
             '2. Hệ thống kiểm tra toàn bộ form như nút Lưu; có lỗi thì tô đỏ, báo và dừng.\n'
             '3. Hợp lệ → hộp “Xác nhận lưu và gửi duyệt”: “Lưu và gửi duyệt phiếu nhập kết quả của phiếu giao việc \'<mã>\'? Phiếu sẽ '
             'chuyển sang trạng thái Chờ duyệt kết quả.” (không dòng nào hoàn thành: ' + NOTDONE + ').\n'
             '4. Người dùng bấm Lưu và Gửi duyệt trong hộp.\n'
             '5. Hệ thống lưu phiếu trạng thái Chờ duyệt kết quả, chuyển phiếu giao việc sang Đã nhập kết quả, ghi lịch sử 2 phiếu.\n'
             '6. Hệ thống gửi thông báo “[PNKQ] Chờ duyệt” tới người có quyền Duyệt cùng công ty, báo thành công và về danh sách.',
       phu='• Bấm Hủy trong hộp → không lưu, form giữ nguyên.\n'
           '• Lỗi kiểm tra / trùng phiếu / phiếu giao công tác chưa duyệt / serial / phiếu xuất kho → như nút Lưu (mục 2.5).\n'
           '• Phiếu bị đổi trạng thái trong lúc sửa → %s.\n'
           '• Không có ai có quyền Duyệt cùng công ty → phiếu vẫn gửi, không ai nhận thông báo.\n'
           '• Mất kết nối khi lưu → thông báo lỗi, phiếu giữ trạng thái cũ.' % CONFLICT,
       dacbiet='Nhãn nút ghi đúng “Lưu và Gửi duyệt” (chữ G hoa như hệ thống). Sau khi gửi, phiếu xuất hiện ở lối vào “Phiếu nhập kết quả chờ '
               'duyệt” và Trung tâm phê duyệt của người duyệt. Khóa nút trong lúc lưu.'),
   layout=dict(menu=MENU_DG + ' => Nhập kết quả => Lưu và Gửi duyệt', shot=shot('43_confirm_send'),
               shot_caption='Hộp Xác nhận lưu và gửi duyệt (gọi đúng câu của code trên trình duyệt rồi bấm Hủy)',
               note='Nút Lưu và Gửi duyệt nằm ở chân trang màn Tạo và màn Sửa phiếu nhập kết quả.'),
   ui_kw=dict(required=False, scope=False),
   ui=[
       ('Nút Lưu và Gửi duyệt', 'Button', 'Enable', 'Hiển thị', ['- Nút xanh ở chân trang Tạo / Sửa', '- Khóa khi đang lưu']),
       ('Tiêu đề hộp', 'Label', 'Hiển thị', 'Ẩn', '- “Xác nhận lưu và gửi duyệt”.'),
       ('Nội dung hộp', 'Label', 'Hiển thị', 'Ẩn',
        ['- Có dòng hoàn thành: “Lưu và gửi duyệt phiếu nhập kết quả của phiếu giao việc \'<mã>\'? Phiếu sẽ chuyển sang trạng thái Chờ duyệt '
         'kết quả.”', '- Không dòng nào hoàn thành: ' + NOTDONE]),
       ('Nút Lưu và Gửi duyệt (trong hộp)', 'Button', 'Enable', 'Hiển thị', '- Thực hiện lưu + gửi.'),
       ('Nút Hủy', 'Button', 'Enable', 'Hiển thị', '- Đóng hộp, không lưu.'),
       ('Nút (x)', 'Icon Button', 'Enable', 'Hiển thị', '- Giống Hủy.'),
       ('Thông báo thành công', 'Toast / Alert', 'Hiển thị', 'Ẩn',
        '- “Tạo phiếu nhập kết quả thành công.” / “Chỉnh sửa phiếu nhập kết quả thành công.”'),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', 'Ẩn',
        ['- “Bạn chưa nhập đầy đủ thông tin.”', '- “Vui lòng kiểm tra lại thông tin đã nhập”', '- ' + CONFLICT]),
       ('Trạng thái phiếu sau gửi', 'Badge', 'Read-only', 'Theo dữ liệu', '- Chờ duyệt kết quả (cam).'),
       ('Trạng thái phiếu giao việc', 'Badge', 'Read-only', 'Theo dữ liệu', '- Đã nhập kết quả.'),
       ('Thông báo tới người duyệt', 'Label', 'Hiển thị', 'Theo dữ liệu', '- “[PNKQ] Chờ duyệt: <mã phiếu>”, bấm mở chi tiết phiếu.'),
       ('Nút Sửa, Xóa sau gửi', 'Icon Button', 'Ẩn', 'Ẩn', '- Không còn hiện với người lập.'),
   ],
   ev=[
       ('Bấm Lưu và Gửi duyệt', 'Click',
        'Before:\n– Kiểm tra toàn bộ form như nút Lưu; có lỗi → tô đỏ, báo, dừng.\nDuring:\n– Hiện hộp xác nhận (câu theo việc có dòng '
        'hoàn thành hay không).\nAfter:\n– Chờ người dùng xác nhận.'),
       ('Bấm Lưu và Gửi duyệt trong hộp', 'Click',
        'Before:\n– Kiểm trùng phiếu, phiếu giao công tác đã duyệt, serial, phiếu xuất kho; với phiếu sửa: người lập + trạng thái.\n'
        'During:\n– Lưu phiếu Chờ duyệt kết quả, ghi tiến độ; phiếu giao việc → Đã nhập kết quả.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử “Thay đổi trạng thái” cho phiếu và phiếu giao việc; gửi “[PNKQ] Chờ duyệt” tới người có quyền Duyệt cùng '
        'công ty; báo thành công, về danh sách.'),
       ('Bấm Hủy / (x)', 'Click', 'Before:\n– Không lưu.\nAfter:\n– Đóng hộp, form giữ nguyên dữ liệu.'),
       ('Nhận thông báo Chờ duyệt', 'System',
        'Before:\n– Người nhận có quyền Duyệt cùng công ty với phiếu.\nDuring:\n– Ghi thông báo chuông.\nAfter:\n– Bấm thông báo → chi '
        'tiết phiếu nhập kết quả.'),
   ])

# ------------------------------------------------------------ 2.8
fr(8, 'Xem chi tiết phiếu nhập kết quả',
   rule=('- Màn Xem chi tiết và Phân quyền.', 'detail'),
   intro=dict(
       ten='Xem chi tiết 1 phiếu nhập kết quả',
       mota='Bấm Số phiếu nhập kết quả để mở trang chi tiết chỉ đọc: thông tin khách hàng và chứng từ, chấm công, ảnh đính kèm, các bảng kết quả '
            'theo loại phiếu, công phụ P3, tổng công định mức, vật tư bán thêm, khối “Kết quả duyệt” (khi đã có phiếu duyệt) và khối Lịch '
            'sử. Chân trang có các nút cùng điều kiện với cột Hành động: Sửa, Duyệt kết quả / Tiếp tục duyệt, Không duyệt, Xóa, Quay lại.',
       tacnhan='Người dùng có quyền thực hiện chức năng: người lập phiếu; hoặc có quyền “%s” theo mức (phiếu không phải Đang tạo); hoặc có quyền '
               '“%s” với phiếu mình duyệt được.' % (QV, QD),
       dieukien=DK + '\n4. Phiếu không phải Đang tạo của người khác.',
       chinh='1. Người dùng bấm Số phiếu nhập kết quả ở danh sách (hoặc Xem phiếu nhập kết quả ở Phiếu giao việc, mã phiếu ở báo cáo theo dõi, '
             'thông báo chuông, Trung tâm phê duyệt).\n'
             '2. Hệ thống ghi nhớ bộ lọc danh sách (10 phút), mở trang “Chi tiết phiếu nhập kết quả: <mã>” kèm nhãn trạng thái.\n'
             '3. Hệ thống kiểm tra người xem theo BR-01.\n'
             '4. Hệ thống hiển thị các khối ở chế độ chỉ đọc; phiếu đã duyệt / đang duyệt có thêm khối Kết quả duyệt (Số phiếu duyệt kết quả, '
             'Người duyệt, Ngày duyệt, Ngày bàn giao, bảng công khoán được duyệt, nhãn trạng thái phiếu duyệt).\n'
             '5. Chân trang hiện nút theo điều kiện và nút Quay lại.\n'
             '6. Người dùng bấm Quay lại → về màn trước (danh sách, giữ bộ lọc); mở trực tiếp → danh sách Phiếu nhập kết quả (#12189).',
       phu='• Phiếu không tồn tại / người xem không có quyền / Đang tạo của người khác → chuyển trang 404.\n'
           '• Lỗi khác khi tải → thông báo “Không tải được phiếu nhập kết quả.”.\n'
           '• Bấm Phiếu giao việc / chứng từ nguồn → mở chi tiết ở tab mới.\n'
           '• Bấm tệp ảnh → xem trước / tải tệp.\n'
           '• Phiên đăng nhập hết hạn → hệ thống báo hết phiên, chuyển về màn đăng nhập.',
       dacbiet='Ô Ghi chú bị khóa. Lý do Không duyệt chỉ xem ở Lịch sử (dòng “Lý do: …”), không có khối Ghi chú duyệt (#12009). Ảnh cũ lập ở '
               'ERP hiển thị theo đường dẫn ERP. Trên dev, một số phiếu Không duyệt kết quả (vd TPE.PNKQ.2026009116) mở chi tiết bị lỗi máy chủ '
               '— xem Phần báo cáo.'),
   layout=dict(menu=MENU + ' => Số phiếu nhập kết quả', shot=shot('17_detail'),
               shot_caption='Màn Chi tiết phiếu nhập kết quả (phiếu từ hợp đồng, Đã duyệt kết quả)',
               note='Trang chi tiết mở trong cùng tab trình duyệt khi bấm Số phiếu nhập kết quả ở danh sách.'),
   extra=[(shot('17_detail_full'), 'Toàn trang chi tiết phiếu Đã duyệt kết quả — có khối Kết quả duyệt'),
          (shot('17b_detail_bh'), 'Chi tiết phiếu từ phiếu bảo hành, Chờ duyệt kết quả — nút Duyệt kết quả, Không duyệt'),
          (shot('17e_detail_ld_full'), 'Chi tiết phiếu từ yêu cầu lắp đặt, bàn giao'),
          (shot('17f_detail_gvk'), 'Chi tiết phiếu từ yêu cầu giao việc khác'),
          (shot('17g_detail_draft'), 'Chi tiết phiếu Đang tạo của mình — nút Sửa, Xóa'),
          (shot('17i_detail_cont'), 'Chi tiết phiếu Đang duyệt kết quả — nút Tiếp tục duyệt'),
          (shot('17h_detail_rej'), 'Chi tiết phiếu Không duyệt kết quả')],
   ui_kw=dict(required=False),
   ui=[
       ('Tiêu đề trang', 'Label', 'Hiển thị', '–', 'Theo dữ liệu', ['- “Chi tiết phiếu nhập kết quả: <mã>”', '- Nhãn trạng thái cùng màu danh sách']),
       ('Khối Thông tin khách hàng', 'Label', 'Read-only', '–', 'Theo dữ liệu', '- Góc phải: “<Người tạo> - <dd/mm/yyyy hh:mm>”.'),
       ('Phiếu giao việc / chứng từ nguồn', 'Link', 'Enable', '–', 'Theo dữ liệu', '- Bấm → chi tiết, tab mới.'),
       ('Khách hàng, Người liên hệ, Người yêu cầu', 'Textbox', 'Read-only', '–', 'Theo dữ liệu', '- Kèm SĐT, Địa chỉ lắp đặt.'),
       ('Ghi chú', 'Textarea', 'Read-only', '–', 'Theo dữ liệu', '- Khóa ở màn chi tiết.'),
       ('Khối Chấm công', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Giờ theo HRM và giờ điều chỉnh thực tế.'),
       ('Khối File ảnh đính kèm', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', '- Ảnh công trình, Ảnh biên bản bàn giao; bấm tệp → xem / tải.'),
       ('Bảng A / B / C', 'Table/Grid', 'Read-only', '–', 'Theo loại phiếu', '- Như màn Tạo, không có nút Thêm dòng / Xóa dòng.'),
       ('Khối Kết quả duyệt', 'Table/Grid', 'Read-only', '–', 'Ẩn khi chưa có phiếu duyệt',
        ['- Số phiếu duyệt kết quả, Người duyệt, Ngày duyệt, Ngày bàn giao', '- Bảng: STT, Loại công việc, Nội dung công việc, Serial, Đã '
         'hoàn thành, % Hoàn thành, ĐM công, CK đề xuất duyệt, CK duyệt, Ghi chú', '- Nhãn trạng thái phiếu duyệt: Đang tạo / Chờ hạch toán '
         '/ Chờ BKS duyệt kết quả / Đã hạch toán']),
       ('Khối Lịch sử', 'Table/Grid', 'Read-only', '–', 'Thu gọn', '- Nút Xem lịch sử / Thu gọn, Làm mới, Bộ lọc (mục 2.10).'),
       ('Nút Sửa', 'Button', 'Enable / Ẩn', '–', 'Theo điều kiện', '- BR-06; bấm → mục 2.6.'),
       ('Nút Duyệt kết quả / Tiếp tục duyệt', 'Button', 'Enable / Ẩn', '–', 'Theo điều kiện', '- BR-09; bấm → mục 2.11.'),
       ('Nút Không duyệt', 'Button', 'Enable / Ẩn', '–', 'Theo điều kiện', '- Nút đỏ, BR-10; bấm → mục 2.12.'),
       ('Nút Xóa', 'Button', 'Enable / Ẩn', '–', 'Theo điều kiện', '- Nút đỏ, BR-08; bấm → mục 2.9.'),
       ('Nút Quay lại', 'Button', 'Enable', '–', 'Hiển thị', '- Lùi về màn trước; mở trực tiếp → danh sách.'),
       ('Thông báo lỗi tải', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- “Không tải được phiếu nhập kết quả.”'),
   ],
   ev=[
       ('Bấm Số phiếu nhập kết quả', 'Click',
        'Before:\n– Ghi nhớ bộ lọc danh sách (10 phút).\nDuring:\n– Chuyển sang trang chi tiết trong cùng tab.\nAfter:\n– Bắt đầu nạp dữ liệu.'),
       ('Mở trang chi tiết', 'System',
        'Before:\n– Kiểm người xem: người lập; quyền Xem theo mức (trừ Đang tạo của người khác); quyền Duyệt với phiếu duyệt được.\n'
        '– Không đạt / không có phiếu → trang 404, dừng xử lý.\n'
        'During:\n– Nạp phiếu, bảng con, ảnh, kết quả duyệt, cờ hành động.\n– Lỗi khác → “Không tải được phiếu nhập kết quả.”.\n'
        'After:\n– Hiển thị chi tiết chỉ đọc + nút chân trang theo điều kiện.'),
       ('Bấm Phiếu giao việc / chứng từ nguồn', 'Click', 'Before:\n– Ô có liên kết.\nAfter:\n– Mở chi tiết ở tab mới; màn giữ nguyên.'),
       ('Bấm Xem lịch sử / nút chân trang', 'Click',
        'Before:\n– Khối Lịch sử mặc định thu gọn; nút chân trang hiện theo cờ do máy chủ tính cho đúng người xem.\nDuring:\n– Xem lịch sử: '
        'nạp các mốc của phiếu; Sửa / Duyệt kết quả / Tiếp tục duyệt: chuyển trang; Không duyệt / Xóa: mở hộp xác nhận.\nAfter:\n– Hiển thị '
        'lịch sử ngay dưới form, hoặc chuyển sang chức năng tương ứng (mục 2.6, 2.9, 2.11, 2.12).'),
       ('Bấm Quay lại / nút lùi trình duyệt', 'Click',
        'Before:\n– Đi vào từ trong hệ thống thì lùi 1 bước; mở trực tiếp thì về danh sách Phiếu nhập kết quả.\n'
        'After:\n– Về danh sách, khôi phục bộ lọc (nếu còn trong 10 phút).'),
   ])

# ------------------------------------------------------------ 2.9
fr(9, 'Xóa phiếu nhập kết quả', usecase=('FR-09', 'Xóa phiếu nhập kết quả', 'action', A_TH),
   rule=('- Quy tắc Xóa.', 'delete'),
   intro=dict(
       ten='Xóa phiếu nhập kết quả Đang tạo hoặc Không duyệt kết quả',
       mota='Người lập xóa phiếu nhập kết quả của mình khi phiếu còn Đang tạo hoặc Không duyệt kết quả. Xóa là xóa hẳn phiếu cùng các dòng kết '
            'quả, trả tiến độ đã ghi nhận và đưa phiếu giao việc về trạng thái Chờ thực hiện để người thực hiện có thể nhập kết quả lại từ '
            'đầu (nút Nhập kết quả hiện lại ở Phiếu giao việc được giao).',
       tacnhan='Người dùng có quyền thực hiện chức năng: người lập phiếu (không đặc cách Super admin).',
       dieukien='1. Người dùng đăng nhập thành công.\n2. Người đăng nhập là người lập phiếu.\n3. Phiếu Đang tạo hoặc Không duyệt kết quả.',
       chinh='1. Người dùng bấm Xóa (thùng rác đỏ) ở cột Hành động hoặc nút Xóa ở chân trang chi tiết.\n'
             '2. Hệ thống hiện hộp “Xác nhận xóa”: “Bạn có chắc muốn xóa bản ghi này không?” (từ chi tiết: “Bạn có chắc muốn xóa phiếu nhập '
             'kết quả \'<mã>\'?”).\n'
             '3. Người dùng bấm Xóa.\n'
             '4. Hệ thống kiểm tra người lập + trạng thái trong 1 lần xử lý; xóa phiếu và các dòng con, gỡ tiến độ đã ghi nhận.\n'
             '5. Hệ thống chuyển phiếu giao việc về Chờ thực hiện và ghi lịch sử “Thay đổi trạng thái” cho phiếu giao việc; ghi lịch sử xóa '
             'của phiếu nhập kết quả.\n'
             '6. Hệ thống báo “Xóa thành công.”, nạp lại danh sách (từ chi tiết thì về danh sách Phiếu nhập kết quả).',
       phu='• Bấm Hủy / (x) / click ra ngoài hộp → không xóa.\n'
           '• Không phải người lập → hệ thống từ chối “Bạn không có quyền xóa phiếu nhập kết quả này”.\n'
           '• Phiếu đã gửi duyệt / đổi trạng thái → %s; danh sách nạp lại.\n'
           '• Phiếu không còn → “Không tìm thấy phiếu nhập kết quả”.\n'
           '• Lỗi khác → “Xóa không thành công”.\n'
           '• Đang ở dòng cuối của trang > 1 → sau khi xóa lùi 1 trang.' % CONFLICT,
       dacbiet='Phiếu đã xóa không khôi phục được; lịch sử xóa vẫn lưu. Khóa nút trong lúc xóa. Phiếu Chờ duyệt / Đang duyệt / Đã duyệt không '
               'xóa được (phải Không duyệt trước).'),
   layout=dict(menu=MENU + ' => Xóa', shot=shot('13_delete'), shot_caption='Hộp Xác nhận xóa từ danh sách (mở rồi bấm Hủy)',
               note='Hộp xác nhận được mở ngay trên màn hình danh sách hoặc màn chi tiết theo đường dẫn ở trên.'),
   extra=[(shot('13b_delete_detail'), 'Hộp Xác nhận xóa từ màn chi tiết')],
   ui_kw=dict(required=False, scope=False),
   ui=[
       ('Nút Xóa (dòng)', 'Icon Button', 'Enable / Ẩn', 'Theo điều kiện', ['- Thùng rác đỏ, chú thích “Xóa”', '- Chỉ khi đủ BR-08']),
       ('Nút Xóa (màn chi tiết)', 'Button', 'Enable / Ẩn', 'Theo điều kiện', '- Nút đỏ ở chân trang chi tiết, cùng điều kiện.'),
       ('Tiêu đề hộp', 'Label', 'Hiển thị', 'Ẩn', '- “Xác nhận xóa”.'),
       ('Nội dung hộp', 'Label', 'Hiển thị', 'Ẩn',
        ['- Từ danh sách: “Bạn có chắc muốn xóa bản ghi này không?”', '- Từ chi tiết: “Bạn có chắc muốn xóa phiếu nhập kết quả \'<mã>\'?”']),
       ('Nút Xóa (trong hộp)', 'Button', 'Enable', 'Hiển thị', '- Màu đỏ; thực hiện xóa, khóa nút trong lúc xóa.'),
       ('Nút Hủy', 'Button', 'Enable', 'Hiển thị', '- Đóng hộp, không xóa.'),
       ('Nút (x)', 'Icon Button', 'Enable', 'Hiển thị', '- Giống Hủy.'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', 'Ẩn',
        ['- “Xóa thành công.”', '- ' + CONFLICT, '- “Bạn không có quyền xóa phiếu nhập kết quả này”', '- “Xóa không thành công”']),
       ('Dòng phiếu sau khi xóa', 'Table/Grid', 'Hiển thị', 'Theo dữ liệu', '- Biến mất khỏi danh sách; tổng N giảm 1.'),
       ('Phiếu giao việc', 'Badge', 'Hiển thị', 'Theo dữ liệu', '- Về Chờ thực hiện; nút Nhập kết quả hiện lại.'),
       ('Lịch sử phiếu giao việc', 'Label', 'Hiển thị', 'Theo dữ liệu', '- Thêm dòng “Thay đổi trạng thái” → Chờ thực hiện.'),
   ],
   ev=[
       ('Bấm Xóa', 'Click', 'Before:\n– Nút chỉ hiện khi đủ BR-08.\nAfter:\n– Hiện hộp Xác nhận xóa.'),
       ('Bấm Xóa trong hộp', 'Click',
        'Before:\n– Kiểm tra người đăng nhập là người lập; không → từ chối, dừng.\n– Kiểm tra Đang tạo / Không duyệt kết quả (không → ' +
        CONFLICT + ').\nDuring:\n– Xóa phiếu + dòng con, gỡ tiến độ, phiếu giao việc về Chờ thực hiện trong 1 lần.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử 2 phiếu; hiển thị “Xóa thành công.”; nạp lại danh sách / về danh sách.'),
       ('Bấm Hủy / (x) / click ra ngoài hộp', 'Click', 'Before:\n– Không xóa.\nAfter:\n– Đóng hộp, màn giữ nguyên.'),
       ('Xóa dòng cuối của trang', 'System', 'Before:\n– Trang hiện tại > 1 và chỉ còn 1 dòng.\nAfter:\n– Lùi 1 trang rồi nạp lại.'),
       ('Hai người cùng thao tác', 'System',
        'Before:\n– Trong lúc hộp xác nhận đang mở, phiếu đã được gửi duyệt / xóa ở nơi khác.\nDuring:\n– Máy chủ khóa phiếu, kiểm lại '
        'người lập + trạng thái; không đạt → ' + CONFLICT + ' hoặc “Không tìm thấy phiếu nhập kết quả”.\nAfter:\n– Không xóa; danh sách '
        'nạp lại để hiện đúng trạng thái và nút mới.'),
   ])

# ------------------------------------------------------------ 2.10
fr(10, 'Xem lịch sử thay đổi',
   rule=('- Quy tắc ghi lịch sử.', 'history'),
   intro=dict(
       ten='Xem lịch sử thay đổi của phiếu nhập kết quả',
       mota='Xem các mốc thao tác của phiếu: thời điểm, hành động, người thực hiện, giá trị cũ → mới. Các loại mốc: “Tạo mới”, “Thay đổi thông '
            'tin” (sửa trường và bảng con: thiết bị bảo hành, sửa chữa, dịch vụ / vật tư, bảo dưỡng, hàng lắp đặt, dịch vụ đính kèm, công phụ P3, '
            'hàng hoá, chấm công, ảnh công trình, ảnh biên bản bàn giao), “Thay đổi trạng thái” (gửi duyệt, duyệt, không duyệt kèm “Lý do: …”). '
            'Cửa sổ ở danh sách và khối Lịch sử ở màn chi tiết dùng chung nội dung.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm Lịch sử (biểu tượng đồng hồ) ở cột Hành động, hoặc Xem lịch sử ở khối Lịch sử màn chi tiết.\n'
             '2. Hệ thống mở cửa sổ “Lịch sử thay đổi: <mã>” và nạp các mốc.\n'
             '3. Hệ thống hiển thị các mốc, mới nhất ở trên.',
       phu='• Phiếu lập ở hệ thống ERP trước khi chuyển chưa có mốc → “Chưa có lịch sử thao tác nào.”.\n'
           '• Bấm Bộ lọc → mở các ô Loại hành động, Người thực hiện, Từ ngày, Đến ngày; chọn là lọc ngay.\n'
           '• Không có mốc khớp bộ lọc → “Không có lịch sử phù hợp bộ lọc.”.\n'
           '• Bấm Đóng / (x) / click ra ngoài cửa sổ → đóng; danh sách giữ nguyên trang, bộ lọc.',
       dacbiet='Xem, lọc, in, xuất Excel không ghi mốc. Lý do Không duyệt chỉ xem được ở đây.'),
   layout=dict(menu=MENU + ' => Lịch sử', shot=shot('16_history'), shot_caption='Cửa sổ Lịch sử thay đổi',
               note='Modal Lịch sử thay đổi được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'),
   extra=[(shot('16c_history_filter'), 'Khối Bộ lọc trong cửa sổ Lịch sử thay đổi'),
          (shot('17c_detail_history'), 'Khối Lịch sử ở màn chi tiết phiếu nhập kết quả')],
   ui_kw=dict(required=False),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '- “Lịch sử thay đổi: <mã phiếu>”.'),
       ('Danh sách mốc', 'Table/Grid', 'Read-only', '–', 'Theo dữ liệu', [
           '- Mỗi mốc: thời điểm dd/mm/yyyy hh:mm, hành động, “Người thực hiện: <tên> — <phòng ban>”',
           '- Thay đổi thông tin: tên trường / bảng, giá trị cũ → mới', '- Thay đổi trạng thái: “Trạng thái: <cũ> → <mới>”, kèm “Lý do: …”',
           '- Mới nhất ở trên']),
       ('Nút Bộ lọc', 'Button', 'Enable', '–', 'Hiển thị', '- Mở / thu gọn khối ô lọc.'),
       ('Loại hành động', 'Dropdown', 'Enable', 'Danh sách hành động', 'Trống', ['- Gợi ý “Chọn loại hành động”', '- Chọn là lọc ngay']),
       ('Người thực hiện', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Trống', '- Chọn là lọc ngay.'),
       ('Từ ngày', 'Datepicker', 'Enable', 'dd/mm/yyyy', 'Trống', '- Lọc mốc từ ngày này.'),
       ('Đến ngày', 'Datepicker', 'Enable', 'dd/mm/yyyy', 'Trống', '- Lọc mốc đến hết ngày này.'),
       ('Nút Làm mới', 'Button', 'Enable', '–', 'Hiển thị', '- Xóa điều kiện lọc.'),
       ('Trạng thái rỗng', 'Label', 'Hiển thị', '–', 'Ẩn', ['- “Chưa có lịch sử thao tác nào.”', '- “Không có lịch sử phù hợp bộ lọc.”']),
       ('Khối Lịch sử ở màn chi tiết', 'Table/Grid', 'Read-only', '–', 'Thu gọn', '- Nút Xem lịch sử / Thu gọn, Làm mới, Bộ lọc.'),
       ('Nút Đóng', 'Button', 'Enable', '–', 'Hiển thị', '- Đóng cửa sổ.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Giống nút Đóng.'),
   ],
   ev=[
       ('Mở lịch sử', 'Click',
        'Before:\n– Phiếu đang hiển thị trên danh sách / màn chi tiết.\nDuring:\n– Nạp các mốc của phiếu.\nAfter:\n– Hiển thị các mốc, mới nhất trên.'),
       ('Đổi điều kiện Bộ lọc', 'Change', 'Before:\n– Không có nút Tìm kiếm: chọn là lọc.\nAfter:\n– Lọc lại danh sách mốc.'),
       ('Bấm Làm mới', 'Click', 'Before:\n– Khối lọc đang mở.\nAfter:\n– Xóa điều kiện lọc, hiện lại đủ các mốc.'),
       ('Thao tác ghi trên phiếu', 'System',
        'Before:\n– Người dùng Tạo, Sửa, Gửi duyệt, Duyệt, Không duyệt hoặc Xóa phiếu.\nDuring:\n– Hệ thống ghi 1 mốc với người thực hiện, '
        'thời điểm, giá trị cũ → mới (Sửa: từng trường và 12 bảng con; Không duyệt: kèm “Lý do: …”); đồng thời ghi mốc “Thay đổi trạng '
        'thái” ở lịch sử phiếu giao việc.\nAfter:\n– Lần mở lịch sử sau hiện mốc mới ở trên cùng; xem, lọc, in, xuất không sinh mốc.'),
       ('Bấm Xem lịch sử / Thu gọn ở màn chi tiết', 'Click',
        'Before:\n– Khối Lịch sử ở cuối màn chi tiết, mặc định thu gọn.\nDuring:\n– Nạp các mốc lần đầu mở.\nAfter:\n– Mở rộng / thu '
        'gọn khối; nhãn hiện số mốc; Làm mới nạp lại.'),
       ('Bấm Đóng / (x) / click ra ngoài cửa sổ', 'Click',
        'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng cửa sổ; danh sách giữ nguyên trang và bộ lọc.'),
   ])

# ------------------------------------------------------------ 2.11
fr(11, 'Duyệt kết quả', usecase=('FR-11', 'Duyệt kết quả', 'action', A_DK),
   rule=('- Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX.', 'create'),
   intro=dict(
       ten='Duyệt kết quả phiếu nhập kết quả (Lưu nháp / Tiếp tục duyệt / Duyệt)',
       mota='Người có quyền “%s” cùng công ty mở chế độ duyệt của phiếu Chờ duyệt kết quả (hoặc Tiếp tục duyệt phiếu Đang duyệt kết quả do mình '
            'lưu nháp). Màn “Duyệt kết quả phiếu nhập kết quả: <mã>” hiện kết quả người thực hiện đã nhập, thêm ô Ngày bàn giao (*) (mặc định '
            'hôm nay) và cột CK duyệt (*) ở từng dòng. Lưu → lưu phiếu duyệt nháp, phiếu chuyển Đang duyệt kết quả. Duyệt → phiếu Đã duyệt kết '
            'quả, phiếu giao việc Đã duyệt kết quả; phiếu từ hợp đồng / bảo hành chuyển Chờ hạch toán và báo Kế toán kho, loại khác Đã hạch toán.'
            % QD,
       tacnhan='Người dùng có quyền thực hiện chức năng: “%s” cùng công ty với phiếu; Tiếp tục duyệt: người đã lưu phiếu duyệt nháp.' % QD,
       dieukien='1. Người dùng đăng nhập thành công.\n2. Phiếu Chờ duyệt kết quả (Duyệt kết quả) hoặc Đang duyệt kết quả + mình lập phiếu duyệt '
                'nháp (Tiếp tục duyệt).\n3. Phiếu chưa có phiếu duyệt kết quả khác.',
       chinh='1. Người duyệt bấm Duyệt kết quả / Tiếp tục duyệt ở cột Hành động hoặc chân trang chi tiết (hoặc mở từ lối vào chờ duyệt / thông '
             'báo / Trung tâm phê duyệt).\n'
             '2. Hệ thống kiểm quyền + trạng thái, mở chế độ duyệt với dữ liệu kết quả, Ngày bàn giao = hôm nay, CK duyệt điền sẵn.\n'
             '3. Người duyệt chỉnh Ngày bàn giao, CK duyệt, kết quả từng dòng nếu cần.\n'
             '4. Người duyệt bấm Lưu (lưu nháp, không hỏi) hoặc Duyệt.\n'
             '5. Hệ thống kiểm tra: Ngày bàn giao bắt buộc, CK duyệt ≤ ĐM công; có lỗi → tô đỏ, báo, dừng.\n'
             '6. Bấm Duyệt → hộp “Xác nhận duyệt”: “Duyệt kết quả phiếu nhập kết quả \'<mã>\'? Phiếu duyệt kết quả sẽ chuyển sang Chờ hạch '
             'toán và gửi đến Kế toán kho.” (loại khác: “…sẽ chuyển sang Đã hạch toán.”; không dòng nào hoàn thành: ' + NOTDONE + ').\n'
             '7. Người duyệt bấm Duyệt trong hộp; hệ thống lưu phiếu duyệt, đổi trạng thái phiếu và phiếu giao việc, cập nhật serial / hợp đồng '
             '/ yêu cầu lắp đặt, ghi lịch sử, gửi thông báo “[PNKQ] Đã duyệt” cho người lập (và Kế toán kho khi Chờ hạch toán).\n'
             '8. Hệ thống báo “Duyệt kết quả thành công.” (Lưu: “Lưu phiếu duyệt kết quả thành công.”) và về danh sách.',
       phu='• Không có quyền / khác công ty / trạng thái đã đổi khi mở → “Trạng thái đã bị thay đổi. Vui lòng load lại trang”, chuyển về chi '
           'tiết.\n'
           '• Phiếu đã có phiếu duyệt kết quả (người khác vừa duyệt) → “Phiếu nhập kết quả này đã có phiếu duyệt kết quả. Vui lòng load lại '
           'trang”.\n'
           '• Thiếu Ngày bàn giao → %s; CK duyệt vượt ĐM công → %s.\n'
           '• Người duyệt là trưởng phòng có nhân viên còn hàng quá hạn → báo chặn và hiện cửa sổ danh sách nhân viên quá hạn.\n'
           '• Hàng lắp đặt chưa xuất kho đủ → hộp “Cảnh báo !”.\n'
           '• Bấm Hủy trong hộp xác nhận → không duyệt, màn giữ nguyên.\n'
           '• Bấm Quay lại khi đã đổi dữ liệu → hộp “Thông tin chưa lưu”.' % (HAND, OVER_A),
       dacbiet='1 cấp duyệt. Không chuyển sang hệ thống ERP như thiết kế ban đầu (Phase 5, user chốt 03/11/2026: chế độ duyệt nằm ngay trong màn '
               'Phiếu nhập kết quả). Bước Chờ BKS duyệt / hạch toán do hệ thống ERP xử lý. Khóa nút trong lúc lưu.'),
   layout=dict(menu=MENU + ' => Duyệt kết quả', shot=shot('46_approve'),
               shot_caption='Màn Duyệt kết quả phiếu nhập kết quả (phiếu từ phiếu bảo hành, Chờ duyệt kết quả)',
               note='Nút Duyệt kết quả / Tiếp tục duyệt nằm ở cột Hành động của danh sách và chân trang chi tiết; mở trang duyệt trong cùng tab.'),
   extra=[(shot('46_approve_full'), 'Toàn trang chế độ duyệt — cột CK duyệt (*), ô Ngày bàn giao'),
          (shot('46b_continue'), 'Tiếp tục duyệt phiếu Đang duyệt kết quả'),
          (shot('47_approve_validate'), 'Lỗi thiếu Ngày bàn giao (gán câu lỗi đúng code trên trình duyệt, không bấm Lưu / Duyệt)'),
          (shot('48_confirm_approve'), 'Hộp Xác nhận duyệt (gọi đúng câu code rồi bấm Hủy)')],
   ui=[
       ('Tiêu đề trang', 'Label', 'Hiển thị', '–', '–', 'Theo dữ liệu', '- “Duyệt kết quả phiếu nhập kết quả: <mã>”.'),
       ('Nút Duyệt kết quả / Tiếp tục duyệt', 'Icon Button', 'Enable / Ẩn', '–', '–', 'Theo điều kiện', '- Dấu tích tròn; BR-09.'),
       ('Ô Phiếu nhập kết quả, Số hợp đồng / Số phiếu bảo hành, Phiếu yêu cầu lắp đặt', 'Link', 'Read-only', '–', 'Có (*)', 'Theo phiếu',
        '- Bấm → chi tiết, tab mới.'),
       ('Ngày bàn giao', 'Datepicker', 'Enable', 'dd/mm/yyyy', 'Có', 'Hôm nay',
        ['- Gợi ý “Chọn ngày bàn giao”', '- Trống → ' + HAND]),
       ('Cột CK duyệt', 'Textbox', 'Enable', '0 – ĐM công', 'Có', 'Theo CK đề xuất',
        ['- Ở bảng A và B', '- Vượt → ' + OVER_A]),
       ('Cột Kết quả / Serial', 'Checkbox', 'Enable', '–', 'Không', 'Theo phiếu', '- Người duyệt chỉnh được như màn nhập.'),
       ('Bảng II - Tổng công định mức', 'Table/Grid', 'Read-only', '–', '–', 'Tự tính',
        '- 2 cột Tổng công khoán đề xuất, Công khoán được duyệt; dòng Tổng công định mức (ngày).'),
       ('Nút Lưu', 'Button', 'Enable / Ẩn', '–', '–', 'Hiển thị', '- Lưu phiếu duyệt nháp, không hỏi xác nhận.'),
       ('Nút Duyệt', 'Button', 'Enable / Ẩn', '–', '–', 'Hiển thị', '- Nút xanh; hỏi xác nhận trước khi duyệt.'),
       ('Nút Không duyệt', 'Button', 'Enable / Ẩn', '–', '–', 'Hiển thị', '- Nút đỏ; mục 2.12.'),
       ('Nút Quay lại', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Về màn trước; hỏi nếu đã đổi.'),
       ('Hộp Xác nhận duyệt', 'Popup', 'Hiển thị', '–', '–', 'Ẩn', '- Nút Duyệt, Hủy.'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
        ['- “Duyệt kết quả thành công.”', '- “Lưu phiếu duyệt kết quả thành công.”', '- “Bạn chưa nhập đầy đủ thông tin.”', '- ' + CONFLICT,
         '- “Duyệt kết quả không thành công”']),
   ],
   ev=[
       ('Bấm Duyệt kết quả / Tiếp tục duyệt', 'Click',
        'Before:\n– Nút hiện theo BR-09.\nDuring:\n– Mở trang duyệt.\nAfter:\n– Nạp dữ liệu duyệt (phiếu duyệt nháp nếu Tiếp tục duyệt).'),
       ('Mở trang duyệt', 'System',
        'Before:\n– Kiểm quyền Duyệt + cùng công ty + trạng thái; không đạt → ' + CONFLICT + ', về chi tiết.\nDuring:\n– Nạp kết quả, '
        'Ngày bàn giao = hôm nay, CK duyệt.\nAfter:\n– Hiển thị chế độ duyệt.'),
       ('Bấm Lưu', 'Click',
        'Before:\n– Kiểm Ngày bàn giao, CK duyệt; lỗi → tô đỏ, dừng. Chặn người duyệt có nhân viên còn hàng quá hạn.\n'
        'During:\n– Lưu / cập nhật phiếu duyệt Đang tạo; phiếu → Đang duyệt kết quả; phiếu giao việc → Đang duyệt kết quả.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử; “Lưu phiếu duyệt kết quả thành công.”; về danh sách.'),
       ('Bấm Duyệt', 'Click',
        'Before:\n– Kiểm như Lưu.\nDuring:\n– Hiện hộp Xác nhận duyệt (câu theo loại phiếu / có dòng hoàn thành).\nAfter:\n– Chờ xác nhận.'),
       ('Bấm Duyệt trong hộp', 'Click',
        'Before:\n– Kiểm lại quyền, trạng thái, chưa có phiếu duyệt khác, phiếu xuất kho hàng lắp đặt.\n'
        'During:\n– Phiếu duyệt → Chờ hạch toán (hợp đồng / bảo hành) hoặc Đã hạch toán; phiếu + phiếu giao việc → Đã duyệt kết quả; ghi '
        'tiến độ, serial, hợp đồng, yêu cầu lắp đặt.\n' + ERR + '\n'
        'After:\n– Ghi lịch sử; gửi “[PNKQ] Đã duyệt” cho người lập, báo Kế toán kho khi Chờ hạch toán; “Duyệt kết quả thành công.”; về danh sách.'),
       ('Bấm Hủy trong hộp', 'Click', 'Before:\n– Không duyệt.\nAfter:\n– Đóng hộp, giữ dữ liệu đang nhập.'),
   ])

# ------------------------------------------------------------ 2.12
fr(12, 'Không duyệt kết quả', usecase=('FR-12', 'Không duyệt kết quả', 'action', A_DK),
   rule=('- Thông báo và Quy tắc Xóa.', 'notice'),
   intro=dict(
       ten='Trả về phiếu nhập kết quả kèm lý do',
       mota='Người có quyền “%s” cùng công ty trả về phiếu Chờ duyệt kết quả hoặc Đang duyệt kết quả, bắt buộc nhập lý do. Phiếu chuyển Không '
            'duyệt kết quả; người lập được Sửa / Xóa / gửi lại; tiến độ đã ghi nhận chuyển Không duyệt. Nếu phiếu đang có phiếu duyệt nháp '
            '(Đang duyệt kết quả) thì phiếu duyệt nháp bị xóa và phiếu giao việc từ Đang duyệt kết quả về Đã nhập kết quả. Người lập nhận '
            'thông báo “[PNKQ] Không duyệt” kèm lý do.' % QD,
       tacnhan='Người dùng có quyền thực hiện chức năng: “%s” cùng công ty với phiếu (phiếu Đang duyệt: thêm là người lập phiếu duyệt nháp).' % QD,
       dieukien='1. Người dùng đăng nhập thành công.\n2. Phiếu Chờ duyệt kết quả hoặc Đang duyệt kết quả.',
       chinh='1. Người duyệt bấm Không duyệt kết quả ở cột Hành động, nút Không duyệt ở chân trang chi tiết hoặc ở chế độ duyệt.\n'
             '2. Hệ thống hiện hộp “Xác nhận không duyệt”: “Bạn chắc chắn không duyệt kết quả này?” kèm ô Lý do không duyệt (*).\n'
             '3. Người duyệt nhập lý do và bấm Không duyệt.\n'
             '4. Hệ thống kiểm quyền + trạng thái, chuyển phiếu sang Không duyệt kết quả, lưu lý do, đổi tiến độ sang Không duyệt (xóa phiếu '
             'duyệt nháp nếu có).\n'
             '5. Hệ thống ghi lịch sử “Thay đổi trạng thái” kèm “Lý do: …”, gửi thông báo cho người lập.\n'
             '6. Hệ thống báo “Không duyệt thành công.” và về danh sách.',
       phu='• Để trống lý do → %s dưới ô, không gửi.\n'
           '• Bấm Hủy / (x) → không thay đổi.\n'
           '• Phiếu đã đổi trạng thái → %s, màn nạp lại.\n'
           '• Không có quyền → “Không có quyền!”.\n'
           '• Lỗi khác → “Không duyệt không thành công”.' % (REASON, CONFLICT),
       dacbiet='Phiếu Không duyệt từ trạng thái Chờ duyệt kết quả giữ phiếu giao việc ở Đã nhập kết quả (giữ như ERP). Lý do không hiện ở màn chi '
               'tiết, chỉ ở Lịch sử.'),
   layout=dict(menu=MENU + ' => Không duyệt kết quả', shot=shot('14_reject'),
               shot_caption='Hộp Xác nhận không duyệt (mở rồi bấm Hủy)',
               note='Hộp được mở ngay trên danh sách, màn chi tiết hoặc chế độ duyệt.'),
   extra=[(shot('14b_reject_error'), 'Lỗi chưa nhập lý do (chèn câu lỗi đúng code trên trình duyệt, không bấm Không duyệt)')],
   ui_kw=dict(required=False),
   ui=[
       ('Nút Không duyệt kết quả (dòng)', 'Icon Button', 'Enable / Ẩn', '–', 'Theo điều kiện', ['- Dấu × tròn đỏ', '- BR-10']),
       ('Nút Không duyệt (chi tiết / chế độ duyệt)', 'Button', 'Enable / Ẩn', '–', 'Theo điều kiện', '- Nút đỏ.'),
       ('Tiêu đề hộp', 'Label', 'Hiển thị', '–', 'Ẩn', '- “Xác nhận không duyệt”.'),
       ('Nội dung hộp', 'Label', 'Hiển thị', '–', 'Ẩn', '- “Bạn chắc chắn không duyệt kết quả này?”'),
       ('Lý do không duyệt', 'Textarea', 'Enable', 'Không giới hạn; bắt buộc', 'Trống',
        ['- Gợi ý “Nhập lý do không duyệt”', '- Trống → ' + REASON]),
       ('Nút Không duyệt (trong hộp)', 'Button', 'Enable', '–', 'Hiển thị', '- Màu đỏ; thực hiện không duyệt.'),
       ('Nút Hủy', 'Button', 'Enable', '–', 'Hiển thị', '- Đóng hộp.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Giống Hủy.'),
       ('Thông báo', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn',
        ['- “Không duyệt thành công.”', '- ' + CONFLICT, '- “Không duyệt không thành công”']),
       ('Trạng thái phiếu sau xử lý', 'Badge', 'Read-only', '–', 'Theo dữ liệu', '- Không duyệt kết quả (đỏ); người lập thấy Sửa, Xóa.'),
       ('Thông báo tới người lập', 'Label', 'Hiển thị', '–', 'Theo dữ liệu', '- “[PNKQ] Không duyệt: <mã>” kèm người duyệt, lý do.'),
   ],
   ev=[
       ('Bấm Không duyệt kết quả', 'Click', 'Before:\n– Nút hiện theo BR-10.\nAfter:\n– Hiện hộp kèm ô lý do.'),
       ('Bấm Không duyệt trong hộp', 'Click',
        'Before:\n– Lý do bắt buộc (trống → ' + REASON + ', dừng); kiểm quyền + trạng thái.\n'
        'During:\n– Phiếu → Không duyệt kết quả, lưu lý do; tiến độ → Không duyệt; Đang duyệt: xóa phiếu duyệt nháp, phiếu giao việc về Đã '
        'nhập kết quả.\n' + ERR + '\nAfter:\n– Ghi lịch sử kèm lý do; gửi thông báo người lập; “Không duyệt thành công.”; về danh sách.'),
       ('Bấm Hủy / (x)', 'Click', 'Before:\n– Không thay đổi.\nAfter:\n– Đóng hộp.'),
       ('Trạng thái đã đổi', 'System', 'Before:\n– Người khác vừa duyệt / không duyệt.\nAfter:\n– ' + CONFLICT + '; nạp lại màn.'),
       ('Gõ lý do', 'Change',
        'Before:\n– Ô Lý do không duyệt bắt buộc.\nDuring:\n– Đã hiện lỗi trống thì gõ ký tự đầu tiên là xóa lỗi.\nAfter:\n– Nút Không '
        'duyệt trong hộp gửi lý do đã bỏ khoảng trắng đầu / cuối; lý do được ghi vào lịch sử và thông báo gửi người lập.'),
   ])

# ------------------------------------------------------------ 2.13
fr(13, 'In danh sách', usecase=('FR-13', 'In danh sách', 'io', A_QL),
   rule=('- Màn Danh sách và Quy tắc Excel.', 'list'),
   intro=dict(
       ten='In danh sách phiếu nhập kết quả theo bộ lọc',
       mota='Xem trước và in danh sách các phiếu trong phạm vi khớp bộ lọc (không phân trang), mẫu “DANH SÁCH PHIẾU NHẬP KẾT QUẢ”, khổ ngang, '
            'letterhead công ty của người in, có chỗ ký Người lập. Tối đa 2.000 dòng — với phạm vi Tổng công ty (gần 9.000 phiếu) phải lọc trước '
            'khi in. Màn không có In từng phiếu.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng lọc danh sách (mục 2.2) rồi bấm In danh sách.\n'
             '2. Hệ thống lấy các phiếu trong phạm vi theo bộ lọc + sắp xếp, dựng bản in theo mẫu.\n'
             '3. Hệ thống mở cửa sổ “Xem trước danh sách phiếu nhập kết quả”.\n'
             '4. Người dùng bấm In → hộp thoại in của trình duyệt.',
       phu='• Trên 2.000 dòng → không dựng bản in, ẩn nút In, hiện “Danh sách có N dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui '
           'lòng thu hẹp bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.”.\n'
           '• Không có dòng → bản in chỉ có tiêu đề cột.\n'
           '• Lỗi khi dựng → thông báo lỗi, không mở bản in.\n'
           '• Bấm (x) / phím Esc → đóng cửa sổ.',
       dacbiet='Cột: STT, Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Ngày tạo, Người duyệt, '
               'Ngày duyệt, Trạng thái. Người lập = người đang in. Letterhead lấy theo công ty người in (danh sách nhiều công ty).'),
   layout=dict(menu=MENU + ' => In danh sách', shot=shot('19_printlist'), shot_caption='Cửa sổ Xem trước danh sách phiếu nhập kết quả (đã lọc)',
               note='Modal Xem trước được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'),
   extra=[(shot('19b_print_over'), 'Danh sách vượt 2.000 dòng — câu nhắc thu hẹp bộ lọc, không có nút In')],
   ui_kw=dict(required=False),
   ui=[
       ('Nút In danh sách', 'Button', 'Enable', '–', 'Hiển thị', '- Thanh công cụ của bảng.'),
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', '- “Xem trước danh sách phiếu nhập kết quả”.'),
       ('Nút In', 'Button', 'Enable / Ẩn', '–', 'Hiển thị', ['- Nút xanh cạnh tiêu đề', '- Ẩn khi vượt 2.000 dòng']),
       ('Nút (x)', 'Icon Button', 'Enable', '–', 'Hiển thị', '- Đóng cửa sổ.'),
       ('Letterhead', 'Label', 'Read-only', '–', 'Theo công ty người in', '- Ảnh đầu trang của công ty người đang đăng nhập.'),
       ('Tiêu đề bản in', 'Label', 'Read-only', '–', 'Hiển thị', '- “DANH SÁCH PHIẾU NHẬP KẾT QUẢ”.'),
       ('Bảng danh sách', 'Table/Grid', 'Read-only', '≤ 2.000 dòng', 'Theo bộ lọc', '- STT + 10 cột (bỏ Người / Ngày cập nhật, Hành động).'),
       ('Cột ngày', 'Table/Grid', 'Read-only', 'dd/mm/yyyy hh:mm', 'Theo dữ liệu', '- Ngày tạo, Ngày duyệt kèm giờ.'),
       ('Chỗ ký', 'Label', 'Read-only', '–', 'Hiển thị', '- “Ngày ..... Tháng ...... Năm .....”, Người lập + họ tên người in.'),
       ('Dòng nhắc vượt trần', 'Label', 'Hiển thị', '–', 'Ẩn', '- Câu “Danh sách có N dòng, vượt mức in tối đa 2,000 dòng…”.'),
       ('Thông báo lỗi', 'Toast / Alert', 'Hiển thị', '–', 'Ẩn', '- Khi máy chủ lỗi lúc dựng bản in.'),
   ],
   ev=[
       ('Bấm In danh sách', 'Click',
        'Before:\n– Áp phạm vi quyền + bộ lọc + sắp xếp đang có; không kiểm quyền riêng.\n'
        'During:\n– Đếm tổng; > 2.000 → dòng nhắc vượt trần.\n' + ERR + '\nAfter:\n– Hiển thị bản xem trước danh sách.'),
       ('Bấm In', 'Click', 'Before:\n– Bản in đã dựng.\nAfter:\n– Mở hộp thoại in của trình duyệt.'),
       ('Bấm (x) / phím Esc', 'Click', 'Before:\n– Không hỏi.\nAfter:\n– Đóng cửa sổ, danh sách giữ nguyên.'),
       ('Mở cửa sổ', 'System', 'Before:\n– Letterhead theo công ty người in.\nAfter:\n– Hiển thị bản in khổ ngang.'),
       ('Dựng bản in', 'System',
        'Before:\n– Dữ liệu = phạm vi quyền của người in + bộ lọc + sắp xếp hiện tại (không phân trang).\nDuring:\n– Đếm số dòng; ≤ 2.000 '
        'thì dựng bảng 11 cột, ngày kèm giờ, chỗ ký Người lập ghi họ tên người in; > 2.000 thì chỉ hiện câu nhắc thu hẹp bộ lọc, ẩn nút '
        'In.\nAfter:\n– Bản in giữ viền, tiêu đề cột lặp lại khi sang trang; đóng cửa sổ không làm đổi danh sách.'),
   ])

# ------------------------------------------------------------ 2.14
fr(14, 'Xuất Excel danh sách', usecase=('FR-14', 'Xuất Excel danh sách', 'io', A_QL),
   rule=('- Quy tắc Excel và Cấu hình cột.', 'excel'),
   intro=dict(
       ten='Xuất danh sách phiếu nhập kết quả ra file Excel',
       mota='Chọn trường và thứ tự cột rồi xuất toàn bộ phiếu trong phạm vi khớp bộ lọc (không phân trang) ra file Excel. File dựng ngay trên '
            'trình duyệt theo từng đợt, có dòng tiến độ; cột STT luôn đứng đầu; có letterhead và tiêu đề “DANH SÁCH PHIẾU NHẬP KẾT QUẢ”.',
       tacnhan=TN, dieukien=DK,
       chinh='1. Người dùng bấm Xuất Excel.\n'
             '2. Hệ thống mở cửa sổ “Chọn trường xuất file” với 12 trường, tích sẵn các trường ứng với cột đang hiện.\n'
             '3. Người dùng tích trường, kéo đổi thứ tự rồi bấm Xuất file.\n'
             '4. Hệ thống lấy lần lượt toàn bộ phiếu, hiện tiến độ “Đã tải x/y dòng…” rồi “Đang dựng file x/y dòng…”.\n'
             '5. Hệ thống tải file “danh_sach_phieu_nhap_ket_qua.xlsx” (trang tính “Phiếu nhập kết quả”), báo “Xuất Excel thành công.”.',
       phu='• Không có phiếu khớp → không tạo file, báo “Không có dữ liệu để xuất”.\n'
           '• Bỏ tích hết trường → nút Xuất file bị khóa.\n'
           '• Lỗi khi xuất → “Lỗi khi xuất Excel”.\n'
           '• Bấm Đóng / (x) → không xuất.',
       dacbiet='Không giới hạn số dòng (phạm vi Tổng công ty gần 9.000 dòng mất vài chục giây). Khóa nút Xuất Excel trong lúc xuất. Tên file, '
               'tiêu đề giống nhau ở 3 lối vào.'),
   layout=dict(menu=MENU + ' => Xuất Excel', shot=shot('20_export'), shot_caption='Cửa sổ Chọn trường xuất file',
               note='Modal Chọn trường xuất file được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'),
   ui=[
       ('Tiêu đề cửa sổ', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Chọn trường xuất file”.'),
       ('Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '–', 'Hiển thị', '- “Tích chọn trường cần xuất, kéo để đổi thứ tự cột trong file.”'),
       ('Danh sách trường', 'Table/Grid', 'Enable', 'Danh sách 12 trường', 'Ít nhất 1', 'Theo cột đang hiện',
        '- Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Ngày tạo, Người cập nhật, Ngày cập '
        'nhật, Người duyệt, Ngày duyệt, Trạng thái.'),
       ('Ô tích từng trường', 'Checkbox', 'Enable', '–', 'Ít nhất 1', 'Đang tích', '- Bỏ tích → trường không có trong file.'),
       ('Biểu tượng kéo thả', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Kéo đổi vị trí cột trong file.'),
       ('Nút Chọn tất cả', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Tích mọi trường.'),
       ('Nút Bỏ chọn hết', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Bỏ tích mọi trường.'),
       ('Dòng “Đang chọn n/12 trường”', 'Label', 'Read-only', '–', '–', 'Theo lựa chọn', '- n = số trường đang tích.'),
       ('Nút Xuất file', 'Button', 'Enable / Disable', '–', '–', 'Hiển thị',
        ['- Bấm → tải file Excel', '- Khóa khi chưa tích trường nào hoặc đang xuất']),
       ('Nút Đóng', 'Button', 'Enable', '–', '–', 'Hiển thị', '- Đóng, không xuất.'),
       ('Nút (x)', 'Icon Button', 'Enable', '–', '–', 'Hiển thị', '- Giống nút Đóng.'),
       ('Dòng tiến độ', 'Label', 'Read-only', '–', '–', 'Ẩn', ['- “Đã tải x/y dòng…”', '- “Đang dựng file x/y dòng…”']),
       ('Nội dung file Excel', 'Table/Grid', 'Read-only', '–', '–', 'Theo bộ lọc',
        ['- Letterhead + tiêu đề “DANH SÁCH PHIẾU NHẬP KẾT QUẢ”', '- Dòng tên cột: STT + các trường đã chọn']),
       ('Thông báo kết quả', 'Toast / Alert', 'Hiển thị', '–', '–', 'Ẩn',
        ['- “Xuất Excel thành công.”', '- “Không có dữ liệu để xuất”', '- “Lỗi khi xuất Excel”']),
   ],
   ev=[
       ('Bấm Xuất Excel', 'Click', 'Before:\n– Không có lượt xuất đang chạy.\nAfter:\n– Mở cửa sổ, tích sẵn trường ứng với cột đang hiện.'),
       ('Kéo biểu tượng kéo thả', 'Drag', 'Before:\n– Kéo bằng biểu tượng của trường.\nAfter:\n– Đổi thứ tự cột trong file.'),
       ('Bấm Xuất file', 'Click',
        'Before:\n– Có ít nhất 1 trường được tích; khóa nút trong lúc xuất; dữ liệu là phạm vi quyền + bộ lọc.\n'
        'During:\n– Lấy toàn bộ phiếu theo bộ lọc + sắp xếp theo từng đợt, hiện tiến độ.\n– Không có dòng → “Không có dữ liệu để xuất”.\n'
        '– Lỗi → “Lỗi khi xuất Excel”.\n' + ERR + '\nAfter:\n– Tải file, báo “Xuất Excel thành công.”.'),
       ('Bấm Đóng / (x)', 'Click', 'Before:\n– Không hỏi xác nhận.\nAfter:\n– Đóng cửa sổ, không xuất.'),
       ('Tích / bỏ tích trường, Chọn tất cả / Bỏ chọn hết', 'Change',
        'Before:\n– Lần mở đầu tích sẵn trường ứng với cột đang hiện trên bảng.\nDuring:\n– Cập nhật dòng “Đang chọn n/12 trường”; n = 0 '
        'thì khóa nút Xuất file.\nAfter:\n– File chỉ gồm STT + các trường đã tích, đúng thứ tự kéo thả; lựa chọn không lưu lại cho lần sau.'),
   ])

# ============================================================== PHẦN 4
d.h1('Phần 4. Quy tắc nghiệp vụ')
d.rule_ref('. Phần này chỉ ghi các quy tắc đặc thù của màn Phiếu nhập kết quả; không lặp lại các quy tắc đã có trong SRS quy tắc chung.',
           anchor='list', head='Quy tắc áp dụng', lead='Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung ')
d.rule_table([
    ('BR-01', 'Phạm vi danh sách và quyền xem', [
        '– Tổng công ty: mọi phiếu; Công ty: công ty người xem + mình lập; Phòng ban: phòng mình quản lý + mình lập; không quyền Xem: mình lập.',
        '– Phiếu Đang tạo chỉ người lập thấy; lối vào chờ duyệt: phiếu Chờ duyệt kết quả cùng công ty (có quyền Duyệt).',
        '– Nhiều mức → áp mức rộng nhất; không đặc cách Super admin.'],
     ['Xem danh sách', 'Xem chi tiết', 'In', 'Xuất Excel']),
    ('BR-02', 'Luồng trạng thái', [
        '– Đang tạo → (Lưu và Gửi duyệt) Chờ duyệt kết quả → (Lưu ở chế độ duyệt) Đang duyệt kết quả → (Duyệt) Đã duyệt kết quả → (ERP) Chờ '
        'BKS duyệt kết quả.',
        '– Chờ duyệt / Đang duyệt → (Không duyệt) Không duyệt kết quả → (Sửa + Lưu) Đang tạo / (Gửi lại) Chờ duyệt kết quả.',
        '– Phiếu giao việc: Đang nhập kết quả (lưu nháp) → Đã nhập kết quả (gửi) → Đang duyệt kết quả → Đã duyệt kết quả; Xóa → Chờ thực hiện.'],
     ['Tạo', 'Gửi duyệt', 'Duyệt', 'Không duyệt', 'Xóa']),
    ('BR-03', 'Điều kiện lập phiếu', [
        '– 1 phiếu giao việc chỉ 1 phiếu nhập kết quả (kiểm cả khi sửa, không tính chính phiếu).',
        '– Phiếu giao công tác chứa phiếu giao việc phải đã duyệt.',
        '– Mã <mã công ty>.PNKQ.<năm><6 số>, tự sinh, không trùng.'],
     ['Tạo phiếu nhập kết quả']),
    ('BR-04', 'Kiểm tra form nhập', [
        '– Serial bắt buộc ở dòng bảo hành / lắp đặt đã tích hoàn thành; serial khác 0, không trùng trong danh sách và với phiếu khác.',
        '– Công phụ P3: tên + ĐM công bắt buộc; CK đề xuất ≤ ĐM công; số lượng không vượt giới hạn dòng.',
        '– Có dòng hoàn thành 100% → bắt buộc ảnh công trình và ảnh biên bản bàn giao; tệp ≤ 5MB, đúng đuôi.'],
     ['Tạo', 'Sửa', 'Gửi duyệt']),
    ('BR-05', 'Công khoán', [
        '– CK được tính dự kiến theo % hoàn thành × ĐM công; Công khoán chính = tổng bảng A; Công khoán phụ = tổng công phụ P3.',
        '– Tổng công định mức (ngày) = chính + phụ; chế độ duyệt hiện 2 cột đề xuất / được duyệt.',
        '– Máy chủ tính lại khi lưu.'],
     ['Tạo', 'Sửa', 'Duyệt']),
    ('BR-06', 'Điều kiện Sửa', [
        '– Người lập + trạng thái Đang tạo hoặc Không duyệt kết quả; không đặc cách Super admin.',
        '– Không đổi phiếu giao việc, khách hàng, chứng từ nguồn.'],
     ['Chỉnh sửa']),
    ('BR-07', 'Gửi duyệt và thông báo', [
        '– Luôn hỏi xác nhận; không dòng nào hoàn thành → câu cảnh báo “Phiếu không hoàn thành công việc…”.',
        '– Gửi “[PNKQ] Chờ duyệt” tới người có quyền Duyệt cùng công ty.'],
     ['Lưu và gửi duyệt']),
    ('BR-08', 'Điều kiện và tác động Xóa', [
        '– Người lập + Đang tạo / Không duyệt kết quả.',
        '– Xóa hẳn phiếu + dòng con, gỡ tiến độ; phiếu giao việc về Chờ thực hiện (nhập lại được).'],
     ['Xóa']),
    ('BR-09', 'Điều kiện Duyệt', [
        '– Duyệt kết quả: Chờ duyệt kết quả + quyền Duyệt + cùng công ty; Tiếp tục duyệt: Đang duyệt kết quả + mình lập phiếu duyệt nháp.',
        '– Ngày bàn giao bắt buộc; CK duyệt ≤ ĐM công; chặn người duyệt có nhân viên còn hàng quá hạn.',
        '– Phiếu từ hợp đồng / bảo hành → Chờ hạch toán (báo Kế toán kho); loại khác hoặc không dòng hoàn thành → Đã hạch toán.'],
     ['Duyệt kết quả']),
    ('BR-10', 'Điều kiện Không duyệt', [
        '– Chờ duyệt / Đang duyệt kết quả + quyền Duyệt + cùng công ty (Đang duyệt: thêm là người lập phiếu duyệt nháp).',
        '– Lý do bắt buộc, ghi vào lịch sử; Đang duyệt: xóa phiếu duyệt nháp, phiếu giao việc về Đã nhập kết quả.'],
     ['Không duyệt kết quả']),
    ('BR-11', 'Quy tắc ghi lịch sử', [
        '– “Tạo mới”, “Thay đổi thông tin” (trường + 12 bảng con), “Thay đổi trạng thái” (kèm lý do không duyệt), xóa.',
        '– Lưu / gửi / duyệt / không duyệt / xóa ghi thêm mốc “Thay đổi trạng thái” ở lịch sử phiếu giao việc kèm mã phiếu nhập kết quả.',
        '– Xem, lọc, in, xuất không ghi mốc.'],
     ['Lịch sử', 'Tạo', 'Sửa', 'Duyệt', 'Xóa']),
    ('BR-12', 'Hiển thị, in, xuất', [
        '– Người tạo / cập nhật / duyệt dạng “Họ tên - Mã phòng ban”; ngày dd/mm/yyyy hh:mm.',
        '– In tối đa 2.000 dòng; Xuất Excel không giới hạn, rỗng không ra file; bộ lọc ghi nhớ 10 phút.'],
     ['Xem danh sách', 'In', 'Xuất Excel']),
])

# ============================================================== PHẦN 5
d.h1('Phần 5. Bảng danh sách các màn hình tham chiếu dữ liệu')
d.p('Các màn hình dưới đây mở, đọc hoặc bị đổi dữ liệu bởi Phiếu nhập kết quả (trạng thái phiếu giao việc, tiến độ giao việc, serial, kết quả '
    'duyệt, hạch toán).')
d.table(['STT', 'Nhóm', 'Màn hình', 'Đường dẫn'], [
    ('1', 'CSKH sau bán', 'Phiếu giao việc được giao (nút Nhập kết quả mở màn Tạo — #12139; trạng thái phiếu giao việc đổi khi phiếu nhập kết quả '
                          'được lưu, gửi duyệt, duyệt, không duyệt, xóa)', 'CSKH sau bán -> Giao việc'),
    ('2', 'CSKH sau bán', 'Phiếu giao việc (nút Nhập kết quả / Xem phiếu nhập kết quả; lịch sử phiếu giao việc ghi mốc kèm mã phiếu nhập kết '
                          'quả)', 'CSKH sau bán -> Giao việc'),
    ('3', 'Công việc', 'Phiếu giao công tác (phải đã duyệt thì mới lập được phiếu nhập kết quả; chấm công người thực hiện lấy theo phiếu)',
     'Công việc -> Phân công công việc'),
    ('4', 'Trung tâm phê duyệt', 'Phiếu chờ duyệt (loại “Phiếu nhập kết quả CSKH”, phiếu Chờ duyệt / Đang duyệt kết quả; bấm mở màn duyệt)',
     'Trung tâm phê duyệt'),
    ('5', 'Bán hàng', 'Danh sách hợp đồng dịch vụ, phụ lục bổ sung (Số hợp đồng mở chi tiết; duyệt kết quả cập nhật tiến độ / serial hợp đồng)',
     'Bán hàng -> Bán dịch vụ -> HĐ Sửa chữa - Bảo dưỡng - Bảo trì'),
    ('6', 'CSKH sau bán', 'Phiếu bảo hành (Số hợp đồng = mã phiếu bảo hành; tiến độ bảo hành đổi khi duyệt / không duyệt)',
     'CSKH sau bán -> Kiểm tra bảo hành sửa chữa'),
    ('7', 'Bán hàng', 'YC lắp đặt, bàn giao (Số phiếu Y/C; duyệt kết quả cập nhật trạng thái / serial lắp đặt)',
     'Bán hàng -> Yêu cầu -> Lắp đặt - BH - SC'),
    ('8', 'Bán hàng', 'YC giao việc khác (Số phiếu Y/C mở chi tiết)', 'Bán hàng -> Yêu cầu -> Lắp đặt - BH - SC'),
    ('9', 'CSKH sau bán', 'Báo cáo theo dõi lắp đặt - bàn giao - sửa chữa - bảo dưỡng (mã phiếu nhập kết quả mở chi tiết)',
     'CSKH sau bán -> Báo cáo'),
    ('10', 'Hệ thống ERP', 'Hợp đồng bán hàng hãng (Số hợp đồng phiếu lắp đặt), Kế toán kho hạch toán phiếu duyệt kết quả, BKS duyệt kết quả',
     'Hệ thống ERP (chưa chuyển sang HRM)'),
], widths=[0.65, 1.2, 2.45, 2.2])

d.save()
print('Đã ghi', OUT)
