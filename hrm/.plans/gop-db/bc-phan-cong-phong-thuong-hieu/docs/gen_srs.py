# -*- coding: utf-8 -*-
"""SRS - BC phân công phòng phụ trách thương hiệu - hãng SX (STT 154, Đợt 5) — form Danh mục quốc gia + quy tắc màn BÁO CÁO
của skill srs-documenter. Khuôn: cong-no-khach-hang/docs/so-chi-tiet/gen_srs.py (đã duyệt) + danh-muc-kho/docs/_lib_win.py
(KHÔNG sửa lib dùng chung). Hàm dựng `build_srs_report` chép từ màn mẫu (+ kiểu bảng 'variant' của compare/gen_srs.py).

Nguồn (code HRM nhánh develop, worktree .worktrees/develop):
  FE hrm-client/pages/purchase/reports/assign-department-brands/{index.vue, components/AdbSummary.vue, AdbTable.vue,
     AdbItemListModal.vue, InfoTip.vue}; components/subsystem-menu/lookup.js (lối vào DUY NHẤT, link ?type=all),
     purchase.js (mục cùng tên KHÔNG có link — xám); components/modal/SettingHistoryModal.vue
  BE Modules/Purchase/{Routes/api.php, Http/Controllers/V1/AssignDepartmentBrandReportController.php,
     Services/AssignDepartmentBrandReportService.php, Services/AssignDepartmentBrandReportPrintService.php,
     Export/AssignDepartmentBrandReportExport.php}; resources/views/{exports,prints}/purchase/assign_department_brand_report;
     app/Services/SettingHistory/Adapters/AssignDepartmentBrandPairAdapter.php; quyền: app/Support/Permissions/Catalog/purchase.php
  Tham số `type` (?type=all): FE và BE KHÔNG đọc -> có hay không đều cùng một báo cáo.
Ảnh: hdsd_shots/ (capture.js, dev-hrm 08/12/2026).
Chạy:  python gen_srs.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(GOPDB, 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402
from _lib_win import QgWriter, SRS_ROLES, QTC_LINK, h1_trang_moi  # noqa: E402

TEN_FILE = 'BC phân công phòng phụ trách thương hiệu - hãng SX'
TEN = 'Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN_FILE)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN_FILE)
QUYEN = 'Xem báo cáo danh sách thương hiệu hãng sản xuất'
Q = 'Người dùng có quyền "%s" (mức Tổng công ty, Công ty hoặc Phòng ban)' % QUYEN
DK = '1. Người dùng đăng nhập thành công.\n2. Có quyền "%s" (BR-02).' % QUYEN
DK_DATA = DK + '\n3. Báo cáo đã tải xong theo bộ lọc (quyền mức Tổng công ty: đã chọn Công ty).'
MSG_BB = 'Chưa chọn đủ điều kiện bắt buộc'

UI6 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Giá trị ban đầu', 'Mô tả']
UI6W = [0.5, 1.35, 0.85, 0.8, 0.95, 2.75]
UI7 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Giá trị ban đầu', 'Mô tả']
UI7W = [0.45, 1.2, 0.85, 0.8, 1.0, 0.85, 2.6]


def ui(header, rows):
    return [header] + [[str(i + 1)] + r for i, r in enumerate(rows)]


# Nguyên văn các icon ⓘ (capture.js đọc trên dev 08/12/2026, khớp code FE)
TIP_MUC_DICH = ('MỤC ĐÍCH BÁO CÁO • Xem mỗi cặp Thương hiệu - Hãng sản xuất đang do phòng nào, người nào phụ trách • Phòng: theo '
                'phiếu phân công phòng phụ trách đã duyệt gần nhất • Người: theo phiếu phân công nhân viên phụ trách đã duyệt gần nhất • '
                'Số liệu tại thời điểm mở báo cáo, theo phạm vi quyền của bạn')
TIP_PHAM_VI = 'PHẠM VI PHÂN CÔNG • Các cặp Thương hiệu - Hãng sản xuất đã có phòng phụ trách, theo bộ lọc đang chọn'
TIP_CHUA_CO = ('CHƯA CÓ NGƯỜI PHỤ TRÁCH • Cặp đã có phòng phụ trách nhưng phòng đó chưa phân công nhân viên (phiếu phân công nhân '
               'viên đã duyệt)')
TIP_THEO_PHONG = ('THEO PHÒNG PHỤ TRÁCH • Số cặp Thương hiệu - Hãng sản xuất mỗi phòng đang phụ trách (Phòng đại diện hãng), theo bộ '
                  'lọc đang chọn')
TIP_PDH = 'PHÒNG ĐẠI DIỆN HÃNG • Theo phiếu phân công phòng phụ trách đã duyệt gần nhất của cặp'
TIP_DH = 'ĐẠI DIỆN HÃNG • Nhân viên phòng đại diện hãng được phân công, kèm số điện thoại • Trống: phòng chưa phân công nhân viên'
TIP_PM = 'PHÒNG MUA • Theo phiếu phân công phòng phụ trách đã duyệt gần nhất của cặp'
TIP_NM = 'NGƯỜI MUA HÀNG • Nhân viên phòng mua được phân công, kèm số điện thoại • Trống: phòng chưa phân công nhân viên'
TIP_PB = 'Lấy các cặp mà phòng này là phòng đại diện hãng HOẶC phòng mua.'

# ---------------------------------------------------------------- Phần 5 (grep code FE/BE + menu 08/12/2026)
P5 = [
    ('Thông báo', 'Phiếu báo hàng về — người chỉ được xem phiếu của mình thấy thêm phiếu của các cặp thương hiệu - hãng mà mình đang là người mua hàng phụ trách (cùng dữ liệu phân công)', 'Thông báo => Thông báo => Phiếu báo hàng về'),
    ('Bán hàng', 'YC hỏi giá — người duyệt bước "Chờ XNK duyệt" của từng nhóm thương hiệu - hãng là người mua hàng đang phụ trách cặp đó; cặp chưa có người mua hàng thì không gửi được', 'Bán hàng => Yêu cầu => Hàng hóa => YC hỏi giá'),
    ('Trung tâm phê duyệt', 'Phiếu chờ duyệt — nhóm YC hỏi giá chờ XNK duyệt hiện cho người mua hàng đang phụ trách cặp; đổi phân công thì người duyệt đổi theo', 'Trung tâm phê duyệt => Phiếu chờ duyệt'),
    ('Bán hàng', 'YC hãng bảo hành — hiện người phụ trách mua hàng của cặp thương hiệu - hãng và gửi thông báo cho người đó khi gửi duyệt', 'Bán hàng => Yêu cầu => Hàng hóa => YC hãng bảo hành'),
    ('Danh mục dùng chung', 'Danh mục Thương hiệu (nguồn ô lọc Thương hiệu — mọi thương hiệu đang hoạt động)', 'Danh mục dùng chung => Nguồn gốc, đặc tính => Thương hiệu'),
    ('Danh mục dùng chung', 'Danh mục Hãng sản xuất (nguồn ô lọc Hãng sản xuất — mọi hãng đang hoạt động)', 'Danh mục dùng chung => Nguồn gốc, đặc tính => Hãng sản xuất'),
    ('Mua hàng', 'Phiếu phân công phòng phụ trách thương hiệu - hãng và Phiếu phân công nhân viên phụ trách (chứng từ nguồn của báo cáo; chưa có màn trên HRM, dữ liệu có sẵn)', '—'),
]

FR = []
NUM = '- Số theo định dạng 1,234,567 (số nguyên, dấu phẩy ngăn nghìn).'

# ================================================================ 2.1 Xem báo cáo
COT = [
    ['Tiêu đề trang', 'Label', 'Hiển thị', TEN, ['- Ở thanh trên cùng, kèm icon ⓘ.', '- Icon ⓘ: "%s"' % TIP_MUC_DICH]],
    ['Khối "Bộ lọc báo cáo"', 'Panel', 'Hiển thị', 'Mở', ['- Tiêu đề "Bộ lọc báo cáo" kèm icon ⓘ cùng nội dung ⓘ tiêu đề trang.', '- Các ô lọc và nút: xem mục 2.2.']],
    ['Nút Cấu hình cột hiển thị (biểu tượng cột)', 'Button', 'Enable', 'Hiển thị', ['- Rê chuột: "Cấu hình cột hiển thị".', '- Bấm → mở cửa sổ "Tuỳ chỉnh cột" (mục 2.5).']],
    ['Nút In báo cáo', 'Button', 'Enable', 'Hiển thị', ['- Bấm → mở cửa sổ "In báo cáo" chọn cột in (mục 2.6).', '- Quyền mức Tổng công ty mà ô Công ty trống: báo "%s", không mở.' % MSG_BB]],
    ['Nút Xuất Excel', 'Button', 'Enable', 'Hiển thị', ['- Bấm → tải ngay file Excel theo bộ lọc đang hiển thị (mục 2.7).', '- Quyền mức Tổng công ty mà ô Công ty trống: báo "%s".' % MSG_BB]],
    ['Dòng tóm tắt', 'Label', 'Read-only', 'Theo dữ liệu', ['- Dạng "Phân công tại dd/mm/yyyy hh:mm · a thương hiệu · b hãng sản xuất · c cặp".', '- "Phân công tại": thời điểm hệ thống lấy số liệu (lúc tải báo cáo).', '- a, b, c: như 3 ô của khối Phạm vi phân công.']],
    ['Nút Thu gọn / Mở rộng', 'Button', 'Enable', 'Thu gọn', ['- Ẩn / hiện các khối thống kê; dòng tóm tắt luôn hiện.']],
    ['Khối Phạm vi phân công', 'Panel', 'Read-only', 'Luôn hiện', ['- 3 ô: Thương hiệu, Hãng sản xuất, Cặp thương hiệu - hãng.', '- Icon ⓘ: "%s"' % TIP_PHAM_VI, '- Bấm số (khác 0) → mở popup danh sách tương ứng (mục 2.3); số 0 không bấm được.']],
    ['Ô Thương hiệu', 'Label', 'Read-only', 'Theo dữ liệu', ['- Số thương hiệu KHÁC NHAU có trong các cặp sau lọc.', '- Bấm số → popup "Danh sách thương hiệu" (mục 2.3).', NUM]],
    ['Ô Hãng sản xuất', 'Label', 'Read-only', 'Theo dữ liệu', ['- Số hãng sản xuất KHÁC NHAU có trong các cặp sau lọc.', '- Bấm số → popup "Danh sách hãng sản xuất" (mục 2.3).']],
    ['Ô Cặp thương hiệu - hãng', 'Label', 'Read-only', 'Theo dữ liệu', ['- Số cặp sau lọc.', '- Bấm số → popup "Danh sách cặp thương hiệu - hãng sản xuất" (mục 2.3).']],
    ['Khối Chưa có người phụ trách', 'Panel', 'Read-only', 'Ẩn khi cả 2 ô bằng 0', ['- Ô "Chưa có đại diện hãng", ô "Chưa có người mua hàng" (nền cam); ô bằng 0 thì ẩn ô đó.', '- Icon ⓘ: "%s"' % TIP_CHUA_CO, '- Bấm số → popup cặp chưa có người tương ứng (mục 2.3).']],
    ['Khối Theo phòng phụ trách', 'Panel', 'Read-only', 'Ẩn khi không có cặp', ['- Mỗi Phòng đại diện hãng 1 ô: tên phòng + số cặp phòng đó phụ trách; phòng nhiều cặp đứng trước, bằng nhau thì theo tên.', '- Cặp chưa có phòng đại diện hãng gom vào ô "Chưa có phòng" (không bấm được).', '- Icon ⓘ: "%s"' % TIP_THEO_PHONG, '- Bấm số → popup "Cặp thương hiệu - hãng do <tên phòng> phụ trách" (mục 2.3).']],
    ['Bảng chi tiết báo cáo', 'Table/Grid', 'Read-only', 'Theo dữ liệu', [
        '- Các cột (mỗi cột mô tả ở 1 dòng dưới): STT · Thương hiệu / Hãng sản xuất (kèm ô chọn cấp) · Phòng đại diện hãng · Đại diện hãng · Phòng mua · Người mua hàng · Lịch sử thay đổi.',
        '- Thứ tự dòng: dòng TỔNG → dòng nhóm (thương hiệu hoặc hãng, in đậm, nền xanh) → các dòng cặp của nhóm.',
        '- Hiện cột theo Cấu hình cột hiển thị của người dùng (mục 2.5); bảng hẹp hơn tổng độ rộng cột thì cuộn ngang; tiêu đề cột dính khi cuộn dọc.',
        '- Tiêu đề cột không bấm sắp xếp được.',
        '- Không có dữ liệu: dưới dòng TỔNG hiện "Không có dữ liệu phù hợp".',
        '- Đang tải lại: bảng và khối thống kê mờ đi, giữ số cũ đến khi có số mới.']],
    ['Ô chọn cấp (cạnh tiêu đề cột Thương hiệu / Hãng sản xuất)', 'Dropdown', 'Enable', 'Đến hãng sản xuất', [
        '- Rê chuột: "Chọn cấp muốn bung sẵn trong bảng".',
        '- Tổng hợp theo Thương hiệu: "Đến thương hiệu" (chỉ dòng nhóm) / "Đến hãng sản xuất" (bung cả dòng cặp).',
        '- Tổng hợp theo Hãng sản xuất: "Đến hãng sản xuất" / "Đến thương hiệu".',
        '- Mặc định: bung đến cấp cặp. Chỉ đổi cách xem, không tải lại số liệu.']],
    ['Dòng TỔNG', 'Table/Grid', 'Read-only', 'Luôn hiện', ['- Ô STT ghi "TỔNG"; ô kế bên ghi "N thương hiệu" (hoặc "N hãng sản xuất" khi tổng hợp theo hãng), N = số nhóm sau lọc trên MỌI trang.', '- Các ô khác để trống; không đổi khi chuyển trang.']],
    ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Dòng nhóm: 1, 2, 3… liên tục qua các trang (trang 2 bắt đầu từ 21 với 20 dòng/trang).', '- Dòng cặp: <STT nhóm>.<thứ tự> (1.1, 1.2…).']],
    ['Cột Thương hiệu / Hãng sản xuất', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tiêu đề đổi thành "Hãng sản xuất / Thương hiệu" khi Tổng hợp theo Hãng sản xuất.', '- Dòng nhóm: mũi tên bung / thu + tên nhóm + "(n hãng)" hoặc "(n thương hiệu)" = số cặp của nhóm. Rê chuột mũi tên: "Ẩn hãng" / "Hiện hãng".', '- Dòng cặp: tên hãng sản xuất (hoặc tên thương hiệu khi tổng hợp theo hãng).', '- Nhóm và cặp xếp theo tên A→Z.']],
    ['Cột Phòng đại diện hãng', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên phòng đại diện hãng ghi trên phiếu phân công phòng đã duyệt gần nhất của cặp.', '- Dòng nhóm để trống. Tên dài tự xuống dòng.', '- Icon ⓘ: "%s"' % TIP_PDH]],
    ['Cột Đại diện hãng', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Họ tên nhân viên + số điện thoại (chữ nhỏ, xám) theo phiếu phân công nhân viên đã duyệt gần nhất của cặp, đúng phòng đại diện hãng.', '- Trống khi phòng chưa phân công nhân viên.', '- Icon ⓘ: "%s"' % TIP_DH]],
    ['Cột Phòng mua', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên phòng mua ghi trên phiếu phân công phòng đã duyệt gần nhất của cặp.', '- Icon ⓘ: "%s"' % TIP_PM]],
    ['Cột Người mua hàng', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Họ tên + số điện thoại người mua hàng theo phiếu phân công nhân viên đã duyệt gần nhất, đúng phòng mua.', '- Trống khi phòng mua chưa phân công nhân viên.', '- Icon ⓘ: "%s"' % TIP_NM]],
    ['Cột Lịch sử thay đổi', 'Button', 'Enable', 'Hiển thị', ['- Dòng cặp: nút biểu tượng đồng hồ, rê chuột "Xem lịch sử phân công"; bấm → popup "Lịch sử phân công: <thương hiệu> - <hãng>" (mục 2.4).', '- Dòng nhóm, dòng TỔNG: trống.']],
    ['Chân bảng', 'Label', 'Hiển thị', 'Theo dữ liệu', ['- "Hiển thị a–b / N thương hiệu" (hoặc "hãng sản xuất"): đếm theo DÒNG NHÓM, không đếm dòng cặp.']],
    ['Ô Số dòng/trang', 'Dropdown', 'Enable', '20', ['- Lựa chọn: 10, 20, 50, 100 nhóm / trang (mỗi nhóm kèm đủ cặp của nó, không bị cắt sang trang sau).', '- Đổi số dòng → về trang 1.']],
    ['Phân trang', 'Button', 'Enable', 'Trang 1', ['- «, ‹, số trang, ›, »; chuyển trang giữ bộ lọc, khối thống kê và dòng TỔNG.']],
]

DATA_MAIN = [
    ('Tập dữ liệu', 'Mỗi cặp Thương hiệu - Hãng sản xuất lấy DÒNG PHÂN CÔNG MỚI NHẤT trong các phiếu phân công phòng phụ trách ĐÃ DUYỆT (phiếu nháp / chờ duyệt không tính). Sau đó áp phạm vi quyền (BR-02) và mọi ô lọc cho TỪNG cặp. Mỗi cặp 1 dòng.', TIP_MUC_DICH),
    ('Dòng tóm tắt "Phân công tại …"', 'Thời điểm hệ thống lấy số liệu (lúc tải báo cáo). Báo cáo không theo kỳ: luôn là phân công hiện hành tại thời điểm xem.', '(chung ⓘ tiêu đề trang)'),
    ('Ô Thương hiệu / Hãng sản xuất', 'Đếm số thương hiệu / hãng KHÁC NHAU trong tập cặp sau lọc, trên MỌI trang.', TIP_PHAM_VI),
    ('Ô Cặp thương hiệu - hãng', 'Đếm số cặp sau lọc. = tổng "(n hãng)" của mọi dòng nhóm = số dòng popup danh sách cặp.', '(dùng chung ⓘ của khối)'),
    ('Ô Chưa có đại diện hãng', 'Đếm cặp không tìm được nhân viên đại diện hãng: không có phiếu phân công nhân viên ĐÃ DUYỆT nào của cặp với phòng phụ trách = Phòng đại diện hãng của cặp (hoặc có nhưng không ghi người). Ô bằng 0 thì ẩn.', TIP_CHUA_CO),
    ('Ô Chưa có người mua hàng', 'Tương tự, với Phòng mua và người mua hàng. Ô bằng 0 thì ẩn; cả 2 ô bằng 0 thì ẩn cả khối.', '(dùng chung ⓘ của khối)'),
    ('Khối Theo phòng phụ trách', 'Đếm cặp theo Phòng đại diện hãng của cặp. Cặp không có phòng đại diện hãng gom vào "Chưa có phòng". Tổng các ô = ô Cặp thương hiệu - hãng.', TIP_THEO_PHONG),
    ('Dòng TỔNG', 'Số dòng nhóm (thương hiệu khi tổng hợp theo Thương hiệu, hãng khi tổng hợp theo Hãng) trên mọi trang = ô Thương hiệu (hoặc ô Hãng sản xuất) của khối Phạm vi phân công = N ở chân bảng.', '—'),
    ('Dòng nhóm "(n hãng)" / "(n thương hiệu)"', 'Số cặp của nhóm sau lọc.', '—'),
    ('Cột Phòng đại diện hãng / Phòng mua', 'Tên phòng LƯU TRÊN dòng phân công mới nhất của cặp (tên tại thời điểm lập phiếu, có thể khác tên phòng hiện tại).', '%s / %s' % (TIP_PDH, TIP_PM)),
    ('Cột Đại diện hãng / Người mua hàng', 'Nhân viên trên dòng phân công nhân viên MỚI NHẤT trong các phiếu phân công nhân viên ĐÃ DUYỆT, cùng cặp và có phòng phụ trách đúng bằng Phòng đại diện hãng (hoặc Phòng mua) của cặp; kèm số điện thoại trong hồ sơ nhân viên.', '%s / %s' % (TIP_DH, TIP_NM)),
    ('Thứ tự', 'Nhóm xếp theo tên A→Z (không phân biệt hoa thường); trong nhóm, cặp xếp theo tên hãng (hoặc thương hiệu) A→Z.', '—'),
    ('Phân trang', 'Phân trang theo DÒNG NHÓM: 1 trang = 20 nhóm (mặc định) kèm đủ cặp; khối thống kê và dòng TỔNG tính trên toàn bộ.', '—'),
    ('Ràng buộc khớp số', '- Ô Cặp thương hiệu - hãng = tổng số cặp các dòng nhóm = tổng các ô khối Theo phòng phụ trách.\n- Dòng TỔNG = ô Thương hiệu (tổng hợp theo Thương hiệu) hoặc ô Hãng sản xuất (tổng hợp theo Hãng) = N chân bảng.\n- Ô Chưa có đại diện hãng = số dòng cặp có cột Đại diện hãng trống (mọi trang).\n- Đổi Tổng hợp theo không làm đổi các ô của khối thống kê.', '—'),
]

POPUP_MAIN = [
    ('Số ở ô Thương hiệu / Hãng sản xuất (khối Phạm vi phân công)', 'Danh sách thương hiệu / Danh sách hãng sản xuất (mục 2.3)', 'Con số N thương hiệu (hãng) này là những thương hiệu (hãng) nào, mỗi cái bao nhiêu cặp', 'Mỗi thương hiệu (hãng) 1 dòng + Số cặp; số dòng = số đã bấm'),
    ('Số ở ô Cặp thương hiệu - hãng', 'Danh sách cặp thương hiệu - hãng sản xuất (mục 2.3)', 'Xem trọn các cặp dạng danh sách phẳng, tìm / sắp theo phòng, người', 'Mọi cặp sau lọc; số dòng = số đã bấm'),
    ('Số ở ô Chưa có đại diện hãng / Chưa có người mua hàng', 'Danh sách cặp chưa có người (mục 2.3)', 'Cặp nào đang thiếu người phụ trách để bổ sung phân công', 'Chỉ cặp thiếu người tương ứng; số dòng = số đã bấm'),
    ('Số ở ô phòng của khối Theo phòng phụ trách', 'Danh sách cặp do phòng phụ trách (mục 2.3)', 'Phòng này đang phụ trách những cặp nào', 'Cặp có Phòng đại diện hãng = phòng đã bấm; ô "Chưa có phòng" không bấm được'),
    ('Nút đồng hồ ở cột Lịch sử thay đổi (dòng cặp)', 'Lịch sử phân công (mục 2.4)', 'Cặp này trước đây do phòng / người nào phụ trách, từ khi nào', 'Các lần phân công của đúng cặp đã bấm'),
    ('Số 0 ở khối thống kê, dòng TỔNG, "(n hãng)" của dòng nhóm', 'Không bấm được', '—', '—'),
]

FR.append({
    'ten': 'Xem báo cáo',
    'qtc': 'Màn Báo cáo, Phân trang, Định dạng số.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất'],
        ['Mô tả', 'Cho biết mỗi cặp Thương hiệu - Hãng sản xuất đang do phòng nào (phòng đại diện hãng, phòng mua) và người nào (đại diện hãng, người mua hàng) phụ trách; khối thống kê đếm thương hiệu / hãng / cặp, cặp chưa có người, số cặp theo phòng; bảng cây gom theo Thương hiệu hoặc Hãng sản xuất. Màn chỉ đọc.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn theo đường dẫn menu.\n2. Hệ thống tải danh mục ô lọc và quyền; quyền mức Tổng công ty: ô Công ty điền sẵn công ty đang làm việc; mức Công ty / Phòng ban: ô Công ty khoá ở công ty đang làm việc.\n3. Hệ thống tự tải báo cáo (Tổng hợp theo Thương hiệu, bung đến cấp cặp, 20 nhóm/trang): dòng tóm tắt, khối thống kê, dòng TỔNG, các dòng nhóm và cặp.\n4. Chân bảng ghi "Hiển thị a–b / N thương hiệu".'],
        ['Dòng sự kiện phụ', '• Không có cặp nào khớp: khối Phạm vi phân công hiện 0, bảng hiện dòng TỔNG "0 thương hiệu" và "Không có dữ liệu phù hợp".\n• Đổi ô chọn cấp / bấm mũi tên dòng nhóm: chỉ bung / thu tại chỗ, không tải lại.\n• Lỗi khi lấy dữ liệu → "Lỗi khi lấy dữ liệu báo cáo" (hoặc "Không tải được báo cáo. Vui lòng thử lại."); báo cáo đang hiện được giữ nguyên.\n• Đổi bộ lọc liên tục: chỉ hiện kết quả của lần lọc mới nhất.\n• Không có quyền → hệ thống báo không có quyền, không có số liệu.\n• Phiên đăng nhập hết hạn: chuyển về màn đăng nhập (quy tắc chung).'],
        ['Yêu cầu đặc biệt', 'Trên môi trường thử nghiệm (9 thương hiệu, 12 cặp), mở màn đến khi có bảng khoảng 4–5 giây (gồm tải danh mục ô lọc 1.338 thương hiệu, 1.036 hãng).'],
    ],
    'anh': [('01_report', 'Màn Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất khi mở (công ty CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT)'),
            ('02_summary', 'Dòng tóm tắt và 3 khối thống kê'),
            ('03_table', 'Bảng chi tiết báo cáo (Tổng hợp theo Thương hiệu, bung đến hãng sản xuất)'),
            ('04_level1', 'Ô chọn cấp "Đến thương hiệu": chỉ còn dòng nhóm'),
            ('05_bymanu', 'Tổng hợp theo Hãng sản xuất: dòng nhóm là hãng, dòng con là thương hiệu')],
    'ui': ui(UI6, COT),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Không có quyền "%s" → hệ thống báo không có quyền, không có số liệu.\nAfter:\n– Tải danh mục ô lọc + quyền, đặt sẵn ô Công ty, tải báo cáo trang 1.' % QUYEN],
        ['Đổi giá trị ô lọc / bấm Tìm kiếm / Xóa lọc', 'Change / Click', 'Xem mục 2.2.'],
        ['Đổi ô chọn cấp', 'Change', 'After:\n– Bung / thu mọi dòng nhóm của trang theo cấp đã chọn; không tải lại.'],
        ['Bấm mũi tên ở dòng nhóm', 'Click', 'After:\n– Bung / thu riêng nhóm đó.'],
        ['Chuyển trang / đổi Số dòng/trang', 'Click / Change', 'After:\n– Tải lại trang mới theo bộ lọc đang áp, áp lại cấp đang chọn; đổi số dòng thì về trang 1.'],
        ['Bấm số ở khối thống kê', 'Click', 'Xem mục 2.3.'],
        ['Bấm nút đồng hồ cột Lịch sử thay đổi', 'Click', 'Xem mục 2.4.'],
        ['Bấm Thu gọn / Mở rộng', 'Click', 'After:\n– Ẩn / hiện các khối thống kê.'],
        ['Rê chuột vào icon ⓘ', 'Hover', 'After:\n– Hiện nội dung ⓘ nguyên văn như bảng trên.'],
    ],
    'them': [
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột và nội dung icon ⓘ (nguyên văn trên giao diện). "Cặp" là một bộ Thương hiệu - Hãng sản xuất đã được phân công phòng phụ trách.'),
            ('data', DATA_MAIN)]),
        ('Danh sách popup mở từ số liệu', [
            ('p', 'Các vị trí bấm được trên báo cáo và popup mở ra:'),
            ('popup', POPUP_MAIN)]),
    ],
})

# ================================================================ 2.2 Tìm kiếm và lọc
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown.',
    'gioi_thieu': [
        ['Tên chức năng', 'Lọc báo cáo phân công'],
        ['Mô tả', 'Thu hẹp các cặp theo Công ty, Phòng ban, Thương hiệu, Hãng sản xuất, Phòng đại diện hãng, Phòng mua, Đại diện hãng, Người mua hàng; chọn Tổng hợp theo Thương hiệu hoặc Hãng sản xuất. Mọi ô là ô chọn: đổi giá trị là tải lại ngay. Màn không có ô tìm nhanh.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn %s.' % TEN],
        ['Dòng sự kiện chính', '1. Người dùng chọn giá trị ở một ô lọc.\n2. Hệ thống tải lại báo cáo từ trang 1, áp ĐỒNG THỜI mọi ô đang chọn (điều kiện VÀ).\n3. Khối thống kê, dòng TỔNG, bảng và chân bảng tính lại theo bộ lọc mới.'],
        ['Dòng sự kiện phụ', '• Quyền mức Tổng công ty xoá trống ô Công ty → viền đỏ + chữ "Bắt buộc chọn" dưới ô, thông báo "%s", không tải lại (báo cáo đang hiện giữ nguyên).\n• Đổi Công ty → xoá Phòng ban, Phòng đại diện hãng, Phòng mua, Đại diện hãng, Người mua hàng đang chọn và tải lại danh mục phòng theo công ty mới.\n• Chọn phòng mà người đang chọn ở ô Đại diện hãng / Người mua hàng không thuộc phòng đó → ô người bị xoá.\n• Bấm Xóa lọc → mọi ô về mặc định (Công ty về công ty đang làm việc; mức Công ty / Phòng ban giữ công ty bị khoá; Tổng hợp theo = Thương hiệu), tải lại.\n• Bấm Ẩn tìm kiếm nâng cao → thu gọn khối lọc.\n• Bấm Cài đặt bộ lọc → chọn ô lọc hiển thị, kéo đổi thứ tự (quy tắc chung).\n• Tải lại trang (F5) / mở lại màn: bộ lọc về mặc định (màn không ghi nhớ bộ lọc).' % MSG_BB],
    ],
    'anh': [('06_filter', 'Lọc Phòng đại diện hãng = BAN KIỂM SOÁT: còn 1 cặp'),
            ('07_required', 'Quyền mức Tổng công ty xoá trống ô Công ty'),
            ('11_filter_setting', 'Cửa sổ Cài đặt bộ lọc')],
    'ui': ui(UI7, [
        ['Ô Công ty', 'Dropdown', 'Enable / Disable', 'Danh sách công ty', 'Công ty đang làm việc', [
            '- Bắt buộc (dấu *) với quyền mức Tổng công ty; trống → "Bắt buộc chọn" + thông báo "%s".' % MSG_BB,
            '- Mức Công ty / Phòng ban: khoá ở công ty đang làm việc, không đổi được.',
            '- Biểu tượng ổ khoá cạnh nhãn (chỉ mức Tổng công ty): rê chuột "Hiện cả công ty đã khoá"; bấm để hiện / ẩn công ty đã khoá trong danh sách.',
            '- Lọc theo công ty của phiếu phân công phòng.']],
        ['Ô Phòng ban', 'Dropdown', 'Enable / Ẩn', 'Phòng đang phụ trách thương hiệu - hãng (theo phân công hiện hành) thuộc công ty đã chọn', 'Trống', [
            '- Chỉ hiện với quyền mức Tổng công ty, Công ty.',
            '- Icon ⓘ: "%s"' % TIP_PB,
            '- Có ổ khoá cạnh nhãn: hiện cả phòng đã khoá.']],
        ['Ô Thương hiệu', 'Dropdown (chọn nhiều)', 'Enable', 'Mọi thương hiệu đang hoạt động', 'Trống', ['- Chọn nhiều; lấy cặp có thương hiệu thuộc danh sách đã chọn.']],
        ['Ô Hãng sản xuất', 'Dropdown (chọn nhiều)', 'Enable', 'Mọi hãng sản xuất đang hoạt động', 'Trống', ['- Chọn nhiều; lấy cặp có hãng thuộc danh sách đã chọn.']],
        ['Ô Phòng đại diện hãng', 'Dropdown', 'Enable', 'Phòng đang là phòng đại diện hãng theo phân công hiện hành', 'Trống', ['- Lấy cặp có Phòng đại diện hãng = phòng đã chọn.']],
        ['Ô Phòng mua', 'Dropdown', 'Enable', 'Phòng đang là phòng mua theo phân công hiện hành', 'Trống', ['- Lấy cặp có Phòng mua = phòng đã chọn.']],
        ['Ô Đại diện hãng', 'Dropdown', 'Enable', 'Nhân viên đang là đại diện hãng, dạng "Tên - Mã phòng - Mã NV"', 'Trống', ['- Chỉ liệt kê người thuộc phòng đang chọn ở ô Phòng đại diện hãng (nếu trống thì theo ô Phòng ban).', '- Lấy cặp có Đại diện hãng = người đã chọn.', '- Không có ai: "Không có dữ liệu".']],
        ['Ô Người mua hàng', 'Dropdown', 'Enable', 'Nhân viên đang là người mua hàng, dạng "Tên - Mã phòng - Mã NV"', 'Trống', ['- Chỉ liệt kê người thuộc phòng đang chọn ở ô Phòng mua (nếu trống thì theo ô Phòng ban).', '- Lấy cặp có Người mua hàng = người đã chọn.']],
        ['Ô Tổng hợp theo', 'Dropdown', 'Enable', 'Thương hiệu / Hãng sản xuất', 'Thương hiệu', ['- Mặc định: Thương hiệu.', '- Thương hiệu: dòng nhóm là thương hiệu, dòng con là hãng.', '- Hãng sản xuất: dòng nhóm là hãng, dòng con là thương hiệu; chân bảng đếm hãng.', '- Bấm × xoá → coi như Thương hiệu.']],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', ['- Tải lại báo cáo từ trang 1 theo bộ lọc hiện tại.']],
        ['Nút Xóa lọc', 'Button', 'Enable', '–', '–', ['- Đưa mọi ô về mặc định rồi tải lại.']],
        ['Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', ['- Mở cửa sổ "Cài đặt bộ lọc": tích chọn ô hiển thị, kéo đổi thứ tự; Lưu / Khôi phục mặc định / Đóng. Lưu theo người dùng, từng màn.']],
        ['Nút Ẩn tìm kiếm nâng cao', 'Button', 'Enable', '–', 'Mở', ['- Thu gọn / mở khối các ô lọc.']],
    ]),
    'ui_widths': UI7W,
    'events': [
        ['Đổi giá trị một ô lọc', 'Change', 'Before:\n– Mức Tổng công ty mà ô Công ty trống → "Bắt buộc chọn", thông báo "%s", dừng.\nAfter:\n– Tải lại báo cáo từ trang 1; đổi Công ty thì tải lại cả danh mục phòng / người.' % MSG_BB],
        ['Bấm Tìm kiếm', 'Click', 'After:\n– Tải lại báo cáo từ trang 1 theo bộ lọc hiện tại.'],
        ['Bấm Xóa lọc', 'Click', 'After:\n– Mọi ô về mặc định, tải lại báo cáo.'],
        ['Bấm Cài đặt bộ lọc / Ẩn tìm kiếm nâng cao', 'Click', 'After:\n– Mở cửa sổ cài đặt / thu gọn khối lọc (quy tắc chung).'],
    ],
})

# ================================================================ 2.3 Popup danh sách từ số liệu
FR.append({
    'ten': 'Xem danh sách từ số liệu thống kê', 'uc': 'uc_popup',
    'qtc': 'Popup, Phân trang.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem danh sách sau một con số của khối thống kê'],
        ['Mô tả', 'Bấm một con số (khác 0) ở khối thống kê → popup liệt kê đúng các thương hiệu / hãng / cặp tạo nên con số đó, theo bộ lọc đang hiển thị; tìm, sắp xếp, phân trang ngay trong popup.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm một con số ở khối thống kê.\n2. Hệ thống mở popup "Bạn đang xem: <tiêu đề>", dưới tiêu đề ghi "N <thương hiệu / hãng / cặp> · Phân công tại <thời điểm>", tải TRỌN danh sách theo bộ lọc đang hiển thị.\n3. Người dùng gõ ô tìm, bấm tiêu đề cột để sắp xếp, chuyển trang.\n4. Bấm Đóng hoặc × để đóng.'],
        ['Dòng sự kiện phụ', '• Đang tải: dưới tiêu đề "Đang tải…", bảng "Đang tải dữ liệu...".\n• Ô tìm không khớp dòng nào: "Không có dòng nào khớp ô tìm.".\n• Mỗi lần mở là trạng thái mới: không giữ ô tìm, sắp xếp, trang của lần trước.\n• Lỗi tải → thông báo lỗi, popup trống.'],
    ],
    'menu_them': ' => bấm số ở khối thống kê',
    'ghi_chu_layout': 'Popup mở ngay trên màn báo cáo.',
    'anh': [('08_drill_pairs', 'Popup Danh sách cặp thương hiệu - hãng sản xuất (bấm số 12 ở ô Cặp thương hiệu - hãng)'),
            ('08b_drill_brands', 'Popup Danh sách thương hiệu (bấm số 9 ở ô Thương hiệu)'),
            ('08c_drill_missing', 'Popup Cặp thương hiệu - hãng chưa có đại diện hãng (bấm số 2)'),
            ('08d_drill_dept', 'Popup Cặp thương hiệu - hãng do PHÒNG QUẢN TRỊ THÔNG TIN phụ trách (bấm số 10)')],
    'ui': ui(UI6, [
        ['Tiêu đề popup', 'Label', 'Hiển thị', 'Theo con số đã bấm', ['- "Bạn đang xem: <tiêu đề>" (bảng Các biến thể).', '- Dòng phụ: "N thương hiệu" / "N hãng" / "N cặp" · "Phân công tại dd/mm/yyyy hh:mm" (N = số dòng trước khi tìm).', '- Nút phóng to, nút × đóng.']],
        ['Ô tìm', 'Textbox', 'Enable', 'Trống', ['- Nhãn: "Thương hiệu" / "Hãng sản xuất" (popup danh sách thương hiệu / hãng) hoặc "Thương hiệu / hãng / phòng / người phụ trách" (popup cặp).', '- Tìm gần đúng, không phân biệt hoa thường, không phân biệt dấu, trong các cột của popup; lọc ngay khi gõ hoặc bấm Tìm kiếm.']],
        ['Nút Tìm kiếm / Làm mới', 'Button', 'Enable', '–', ['- Làm mới: xoá ô tìm, về trang 1.']],
        ['Bộ đếm "x / y dòng"', 'Label', 'Read-only', 'Theo dữ liệu', ['- x = số dòng khớp ô tìm, y = tổng dòng của popup.']],
        ['Bảng danh sách thương hiệu / hãng', 'Table/Grid', 'Read-only', 'Theo dữ liệu', ['- Cột: STT · Thương hiệu (hoặc Hãng sản xuất) · Số cặp.', '- Số cặp = số cặp của thương hiệu (hãng) trong báo cáo đang lọc.']],
        ['Bảng danh sách cặp', 'Table/Grid', 'Read-only', 'Theo dữ liệu', ['- Cột: STT · Thương hiệu · Hãng sản xuất · Phòng đại diện hãng · Đại diện hãng (kèm SĐT) · Phòng mua · Người mua hàng (kèm SĐT).', '- Mỗi cặp 1 dòng; dữ liệu như cột cùng tên của bảng báo cáo.']],
        ['Tiêu đề cột (sắp xếp)', 'Button', 'Enable', 'Theo thứ tự tên', ['- Mọi cột trừ STT bấm được: tăng ↔ giảm; ô trống luôn xuống cuối; chữ so theo tiếng Việt, Số cặp so theo số.']],
        ['Chân bảng + phân trang', 'Label / Button', 'Enable', '20 dòng/trang', ['- "Hiển thị a–b / N <đơn vị>"; Số dòng/trang 20, 50, 100; «, ‹, số trang, ›, ».']],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', ['- Đóng popup, báo cáo giữ nguyên bộ lọc, trang, cấp đang xem.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm con số', 'Click', 'Before:\n– Mức Tổng công ty mà ô Công ty trống → thông báo "%s", dừng.\nAfter:\n– Mở popup, tải danh sách theo bộ lọc của báo cáo đang hiển thị.' % MSG_BB],
        ['Gõ ô tìm / bấm Tìm kiếm', 'Keypress / Click', 'After:\n– Lọc tại chỗ trên danh sách đã tải, về trang 1, cập nhật bộ đếm.'],
        ['Bấm tiêu đề cột', 'Click', 'After:\n– Sắp xếp tăng / giảm trên danh sách đã lọc.'],
        ['Bấm Đóng / ×', 'Click', 'After:\n– Đóng popup.'],
    ],
    'them': [
        ('Mục đích thiết kế popup', [
            ('bullet', 'Trả lời câu hỏi "con số này gồm những thương hiệu / hãng / cặp nào, đang do phòng nào, ai phụ trách" — nhất là 2 ô Chưa có người phụ trách (cặp nào cần bổ sung phân công) và số cặp từng phòng.'),
            ('bullet', 'Là popup để giữ nguyên báo cáo, bộ lọc, trang và cấp đang xem; danh sách phẳng dễ tìm / sắp theo phòng, người hơn bảng cây.'),
            ('bullet', 'Ràng buộc khớp số: số dòng popup (trước khi gõ ô tìm) = con số đã bấm; cùng phạm vi quyền và bộ lọc của báo cáo.'),
            ('bullet', 'Trong popup người dùng chỉ xem, tìm, sắp xếp, chuyển trang; mỗi lần mở là trạng thái mới.'),
        ]),
        ('Các biến thể theo con số bấm', [('variant', [
            ('Ô Thương hiệu', 'Mỗi thương hiệu có trong các cặp sau lọc + Số cặp', 'Danh sách thương hiệu', 'Ô tìm chỉ theo tên thương hiệu; bảng 2 cột'),
            ('Ô Hãng sản xuất', 'Mỗi hãng có trong các cặp sau lọc + Số cặp', 'Danh sách hãng sản xuất', 'Ô tìm chỉ theo tên hãng; bảng 2 cột'),
            ('Ô Cặp thương hiệu - hãng', 'Mọi cặp sau lọc', 'Danh sách cặp thương hiệu - hãng sản xuất', 'Bảng 6 cột cặp'),
            ('Ô Chưa có đại diện hãng', 'Cặp có cột Đại diện hãng trống', 'Cặp thương hiệu - hãng chưa có đại diện hãng', 'Bảng 6 cột cặp'),
            ('Ô Chưa có người mua hàng', 'Cặp có cột Người mua hàng trống', 'Cặp thương hiệu - hãng chưa có người mua hàng', 'Bảng 6 cột cặp'),
            ('Ô một phòng ở khối Theo phòng phụ trách', 'Cặp sau lọc có Phòng đại diện hãng = phòng đó', 'Cặp thương hiệu - hãng do <tên phòng> phụ trách', 'Cố định thêm điều kiện Phòng đại diện hãng = phòng đã bấm (không hiện thành ô lọc)'),
        ])]),
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Tập dữ liệu là các cặp của báo cáo đang hiển thị (cùng phạm vi quyền và bộ lọc), tải lại tại thời điểm bấm.'),
            ('data', [
                ('Số cặp (popup thương hiệu / hãng)', 'Đếm cặp của thương hiệu (hãng) đó trong tập cặp sau lọc; tổng cột = ô Cặp thương hiệu - hãng.', '—'),
                ('Dòng cặp', 'Như dòng cặp của bảng báo cáo (phòng theo phiếu phân công phòng đã duyệt gần nhất, người theo phiếu phân công nhân viên đã duyệt gần nhất).', '—'),
                ('Thứ tự mặc định', 'Theo tên thương hiệu (hãng) rồi tên hãng (thương hiệu) A→Z.', '—'),
                ('"Phân công tại"', 'Thời điểm lấy số liệu của báo cáo đang hiển thị.', '—'),
            ])]),
    ],
})

# ================================================================ 2.4 Lịch sử phân công
FR.append({
    'ten': 'Xem lịch sử phân công', 'uc': 'uc_lichsu',
    'qtc': 'Lịch sử thay đổi, Popup.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem lịch sử phân công của một cặp thương hiệu - hãng'],
        ['Mô tả', 'Popup dòng thời gian các lần phân công phòng / người của 1 cặp: lần đầu "Tạo mới" (đủ 4 thông tin), các lần sau "Thay đổi thông tin" (chỉ thông tin đổi, giá trị cũ → mới), kèm "Thời gian phụ trách".'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA + '\n4. Cặp nằm trong phạm vi quyền của người xem.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm nút đồng hồ ở cột Lịch sử thay đổi của một dòng cặp.\n2. Hệ thống mở popup "Lịch sử phân công: <thương hiệu> - <hãng>", liệt kê các lần phân công MỚI NHẤT Ở TRÊN.\n3. Người dùng bấm Bộ lọc để lọc theo Loại hành động, Người thực hiện, Từ ngày – Đến ngày (quy tắc chung).\n4. Bấm Đóng hoặc ×.'],
        ['Dòng sự kiện phụ', '• Cặp ngoài phạm vi quyền → hệ thống từ chối, popup không có dữ liệu.\n• Lần phân công không đổi thông tin nào so với lần trước thì không hiện.\n• Người thực hiện luôn ghi "Hệ thống" (dữ liệu phân công không lưu người thao tác).'],
    ],
    'menu_them': ' => nút đồng hồ cột Lịch sử thay đổi',
    'ghi_chu_layout': 'Popup mở ngay trên màn báo cáo.',
    'anh': [('09_history', 'Popup Lịch sử phân công của cặp 2UUL - 3D BETA S.R.L (môi trường thử chỉ có lần "Tạo mới")')],
    'ui': ui(UI6, [
        ['Tiêu đề popup', 'Label', 'Hiển thị', 'Lịch sử phân công: <thương hiệu> - <hãng>', ['- Biểu tượng đồng hồ; nút × đóng.']],
        ['Nút Bộ lọc', 'Button', 'Enable', 'Đóng', ['- Mở bộ lọc Loại hành động / Người thực hiện / Từ ngày – Đến ngày (quy tắc chung của popup lịch sử).']],
        ['Mốc thời gian', 'Label', 'Read-only', 'Theo dữ liệu', ['- dd/mm/yyyy hh:mm của lần phân công; mới nhất ở trên cùng.']],
        ['Loại hành động', 'Label', 'Read-only', 'Theo dữ liệu', ['- "Tạo mới" (lần đầu) hoặc "Thay đổi thông tin" (các lần sau).']],
        ['Người thực hiện', 'Label', 'Read-only', 'Hệ thống', ['- Luôn "Người thực hiện: Hệ thống".']],
        ['Các thông tin', 'Label', 'Read-only', 'Theo dữ liệu', ['- Phòng đại diện hãng, Người đại diện hãng, Phòng mua, Người mua hàng.', '- Tạo mới: giá trị ban đầu (chữ xanh); thông tin trống không hiện.', '- Thay đổi thông tin: chỉ thông tin đổi, giá trị cũ (đỏ) → mới (xanh).']],
        ['Ghi chú thời gian phụ trách', 'Label', 'Read-only', 'Theo dữ liệu', ['- "Thời gian phụ trách: dd/mm/yyyy - dd/mm/yyyy"; chưa kết thúc thì "- nay".', '- Ngày bắt đầu = ngày nhận phụ trách của lần đó; thiếu thì lấy ngày kết thúc của lần trước, lần đầu lấy ngày phân công phòng.']],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', ['- Đóng popup, báo cáo giữ nguyên.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm nút đồng hồ', 'Click', 'Before:\n– Cặp ngoài phạm vi → từ chối.\nAfter:\n– Mở popup, tải lịch sử của cặp.'],
        ['Bấm Bộ lọc / đổi điều kiện lọc', 'Click / Change', 'After:\n– Lọc dòng thời gian theo điều kiện (quy tắc chung).'],
        ['Bấm Đóng / ×', 'Click', 'After:\n– Đóng popup.'],
    ],
    'them': [
        ('Mục đích thiết kế popup', [
            ('bullet', 'Trả lời câu hỏi "cặp này trước đây do phòng / người nào phụ trách, đổi khi nào, đến nay ai phụ trách".'),
            ('bullet', 'Là popup để xem ngay trên báo cáo, không rời bộ lọc, trang đang xem.'),
            ('bullet', 'Ràng buộc khớp số: lần mới nhất (trên cùng) cho biết phân công hiện hành của cặp; người đọc đối chiếu với dòng cặp trên báo cáo.'),
            ('bullet', 'Người dùng chỉ xem, lọc; mỗi lần mở tải lại.'),
        ]),
        ('Các biến thể theo con số bấm', [('variant', [
            ('Nút đồng hồ ở mọi dòng cặp (cả 2 kiểu Tổng hợp theo)', 'Các lần phân công của đúng cặp', 'Lịch sử phân công: <thương hiệu> - <hãng>', 'Không có ô lọc cố định'),
        ])]),
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Mỗi lần phân công (phòng hoặc nhân viên) được hệ thống chụp lại thành 1 bản ghi lịch sử của cặp; popup so mỗi bản ghi với bản ghi liền trước để ra thông tin đổi.'),
            ('data', [
                ('Tạo mới', 'Bản ghi đầu tiên của cặp: hiện các thông tin có giá trị.', '—'),
                ('Thay đổi thông tin', 'Bản ghi sau: chỉ thông tin khác bản ghi liền trước; không khác gì thì bỏ.', '—'),
                ('Tên phòng trong lịch sử', 'Tên phòng HIỆN TẠI trong danh mục phòng ban (có thể khác tên lưu trên phiếu ở bảng báo cáo).', '—'),
            ])]),
    ],
})

# ================================================================ 2.5 Tùy chỉnh cột
FR.append({
    'ten': 'Tùy chỉnh cột', 'qtc': 'Tùy chỉnh cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Cấu hình cột hiển thị'],
        ['Mô tả', 'Chọn cột hiện trên bảng báo cáo và thứ tự cột; lưu theo người dùng cho màn này.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm nút Cấu hình cột hiển thị.\n2. Hệ thống mở cửa sổ "Tuỳ chỉnh cột" liệt kê 7 cột.\n3. Người dùng tích / bỏ tích, kéo biểu tượng ≡ để đổi thứ tự, bấm Lưu.\n4. Bảng hiện đúng các cột đã chọn theo thứ tự mới.'],
        ['Dòng sự kiện phụ', '• Bấm Đóng / × → không lưu.\n• Cột STT, Thương hiệu / Hãng sản xuất bị khoá (ổ khoá): luôn hiện, không kéo được.\n• Cấu hình giữ sau khi tải lại trang, đăng nhập lại.'],
    ],
    'anh': [('10_colcfg', 'Cửa sổ Tuỳ chỉnh cột')],
    'ui': ui(UI6, [
        ['Tiêu đề "Tuỳ chỉnh cột"', 'Label', 'Hiển thị', '–', ['- Dòng hướng dẫn "Tích chọn cột cần hiển thị, kéo ≡ để đổi thứ tự cột trên bảng."']],
        ['Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', ['- Tích / bỏ tích mọi cột không khoá.']],
        ['Danh sách cột', 'Checkbox', 'Enable', 'Tích đủ 7', ['- STT (khoá), Thương hiệu / Hãng sản xuất (khoá), Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng, Lịch sử thay đổi.']],
        ['Bộ đếm', 'Label', 'Read-only', 'Đang chọn 7/7 cột', ['- "Đang chọn x/7 cột".']],
        ['Nút Lưu / Đóng', 'Button', 'Enable', '–', ['- Lưu: áp và ghi nhớ; Đóng: bỏ thay đổi.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm nút Cấu hình cột hiển thị', 'Click', 'After:\n– Mở cửa sổ với cấu hình đang dùng.'],
        ['Tích / kéo cột', 'Change / Drag', 'After:\n– Cập nhật bộ đếm, thứ tự trong cửa sổ.'],
        ['Bấm Lưu', 'Click', 'After:\n– Lưu theo người dùng, đóng cửa sổ, bảng vẽ lại.'],
        ['Bấm Đóng / ×', 'Click', 'After:\n– Đóng, không lưu.'],
    ],
})

# ================================================================ 2.6 In
FR.append({
    'ten': 'In báo cáo', 'uc': 'uc_in', 'qtc': 'In.',
    'gioi_thieu': [
        ['Tên chức năng', 'In báo cáo phân công'],
        ['Mô tả', 'Chọn cột in rồi xem trước bản in "BÁO CÁO PHÂN CÔNG PHÒNG PHỤ TRÁCH THƯƠNG HIỆU - HÃNG SẢN XUẤT" gồm MỌI nhóm và cặp theo bộ lọc đang hiển thị.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm In báo cáo.\n2. Hệ thống mở cửa sổ "In báo cáo", phần "Chọn cột in" tích sẵn 4 cột.\n3. Người dùng bỏ / tích cột, bấm In.\n4. Hệ thống mở cửa sổ "Xem trước báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất": tiêu đề công ty (letterhead) của công ty đang làm việc, tên báo cáo, "Thời điểm in: dd/mm/yyyy hh:mm", bảng STT · Thương hiệu / Hãng sản xuất · các cột đã chọn; dòng nhóm in đậm kèm "(n hãng)".\n5. Bấm In trong cửa sổ để in ra máy in.'],
        ['Dòng sự kiện phụ', '• Mức Tổng công ty mà ô Công ty trống → "%s", không mở.\n• Báo cáo chưa tải xong → "Báo cáo chưa tải xong, vui lòng thử lại.".\n• Bỏ tích hết cột rồi bấm In → báo đỏ, cửa sổ không đóng (quy tắc chung).\n• Vượt 3.000 dòng (nhóm + cặp) → cửa sổ xem trước chỉ báo vượt mức in tối đa, không có nội dung in.\n• Bấm Hủy / × → đóng.' % MSG_BB],
    ],
    'menu_them': ' => In báo cáo {icon:btn_in}',
    'ghi_chu_layout': 'Các cửa sổ mở ngay trên màn báo cáo.',
    'anh': [('12_print_opt', 'Cửa sổ In báo cáo — Chọn cột in'),
            ('13_print_preview', 'Cửa sổ xem trước bản in')],
    'ui': ui(UI6, [
        ['Cửa sổ "In báo cáo"', 'Popup', 'Hiển thị', '–', ['- Mục "Chọn cột in" kèm icon ⓘ: "Cột STT và Thương hiệu / Hãng sản xuất luôn được in."', '- Ô "Chọn tất cả" (bán chọn khi tích 1 phần).']],
        ['Danh sách cột in', 'Checkbox', 'Enable', 'Tích cả 4', ['- Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng.']],
        ['Nút In / Hủy', 'Button', 'Enable', '–', ['- In: mở xem trước với cột đã chọn; Hủy: đóng.']],
        ['Cửa sổ xem trước', 'Popup', 'Read-only', '–', ['- Tiêu đề "Xem trước báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất", nút In, nút ×.', '- Bản in: letterhead, tên báo cáo in hoa, "Thời điểm in", bảng; người dùng không có số điện thoại thì chỉ in tên, có thì "Tên - SĐT".']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In báo cáo', 'Click', 'Before:\n– Thiếu Công ty (mức Tổng công ty) → "%s", dừng.\nAfter:\n– Mở cửa sổ chọn cột in.' % MSG_BB],
        ['Bấm In (cửa sổ chọn cột)', 'Click', 'After:\n– Lấy mọi nhóm, cặp theo bộ lọc đang hiển thị, dựng bản in, mở xem trước.'],
        ['Bấm In (cửa sổ xem trước)', 'Click', 'After:\n– Gửi bản xem trước ra máy in.'],
        ['Bấm Hủy / ×', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# ================================================================ 2.7 Xuất Excel
FR.append({
    'ten': 'Xuất Excel', 'uc': 'uc_xuat', 'qtc': 'Xuất Excel.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất báo cáo ra Excel'],
        ['Mô tả', 'Tải ngay file Excel gồm MỌI nhóm và cặp (mọi trang) theo bộ lọc đang hiển thị; không có cửa sổ chọn cột.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xuất Excel.\n2. Trình duyệt tải về file bao-cao-phan-cong-phong-phu-trach-thuong-hieu-hang-san-xuat.xlsx.'],
        ['Dòng sự kiện phụ', '• Mức Tổng công ty mà ô Công ty trống → "%s".\n• Báo cáo chưa tải xong → "Báo cáo chưa tải xong, vui lòng thử lại.".\n• Không có cặp nào: file có tiêu đề, hàng tên cột và dòng "Không có dữ liệu phù hợp".\n• Lỗi → "Lỗi khi xuất Excel".' % MSG_BB],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'ghi_chu_layout': 'File được tải về ngay từ màn báo cáo.',
    'anh': [('14_export_file', 'Nội dung file Excel tải về (ảnh dựng lại từ file thật, môi trường thử 08/12/2026)')],
    'ui': ui(UI6, [
        ['Nút Xuất Excel', 'Button', 'Enable', 'Enable', ['- Tải ngay, không có thông báo trên màn.']],
        ['File Excel', 'File', '–', '–', [
            '- Dòng 1: "BÁO CÁO PHÂN CÔNG PHÒNG PHỤ TRÁCH THƯƠNG HIỆU - HÃNG SẢN XUẤT"; dòng 2: "Thời điểm xuất: dd/mm/yyyy hh:mm".',
            '- Hàng tên cột: STT, Thương hiệu / Hãng sản xuất (hoặc Hãng sản xuất / Thương hiệu), Phòng đại diện hãng, Đại diện hãng, Phòng mua, Người mua hàng — LUÔN đủ 6 cột, không theo Cấu hình cột.',
            '- Dòng nhóm in đậm: STT 1, 2…, tên + "(n hãng)" / "(n thương hiệu)" gộp các ô còn lại; dòng cặp STT dạng chữ "1.1", "1.10" (không bị đổi thành số).',
            '- Người: "Tên - SĐT" (không có SĐT thì chỉ tên).']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Xuất Excel', 'Click', 'Before:\n– Thiếu Công ty (mức Tổng công ty) → "%s", dừng.\nAfter:\n– Tải file theo bộ lọc đang hiển thị (lỗi: "Lỗi khi xuất Excel").' % MSG_BB],
    ],
})

# ---------------------------------------------------------------- Phần 2 + 4
PERMS = [
    ('%s — mức Tổng công ty' % QUYEN, 'Ô Công ty đổi được, BẮT BUỘC chọn (mặc định công ty đang làm việc); thấy cặp của phiếu phân công thuộc công ty đã chọn; có ô Phòng ban.'),
    ('%s — mức Công ty' % QUYEN, 'Ô Công ty khoá ở công ty đang làm việc; thấy cặp của phiếu phân công thuộc công ty đó; có ô Phòng ban.'),
    ('%s — mức Phòng ban' % QUYEN, 'Ô Công ty khoá; không có ô Phòng ban; thấy cặp có Phòng đại diện hãng HOẶC Phòng mua thuộc phòng mình đang làm hoặc phòng mình được giao quản lý.'),
    ('(Không có quyền)', 'Không thấy mục menu; mở màn bằng đường dẫn thì bị báo không có quyền, không có số liệu, không In / Xuất Excel / xem lịch sử được.'),
]
FUNCS = ['FR-01 Xem báo cáo', 'FR-02 Tìm kiếm và lọc', 'FR-03 Xem danh sách từ số liệu thống kê', 'FR-04 Xem lịch sử phân công',
         'FR-05 Tùy chỉnh cột', 'FR-06 In báo cáo', 'FR-07 Xuất Excel']

S = {
    'ten': TEN,
    'menu': [('Thông báo', 'menu_phanhe'), ('Thông báo', 'menu_nhom'), ('Phân công phòng phụ trách thương hiệu', 'menu_muc')],
    'hoac': 'Màn chỉ có 1 lối vào ở trên. Phân hệ Mua hàng (đang ẩn) có mục "Phân công phòng phụ trách thương hiệu - hãng sản xuất" ở nhóm Báo cáo nhưng mục này chưa mở (chữ xám, không bấm được). Lối vào có kèm tham số "type=all" trên đường dẫn; tham số này không làm thay đổi báo cáo (có hay không đều cùng nút, cùng phạm vi theo quyền).',
    'muc_dich': [
        'Là căn cứ nghiệm thu màn báo cáo.',
        'Làm rõ cách chọn lần phân công hiện hành của mỗi cặp, cách đếm các ô thống kê, cách gom cây theo Thương hiệu / Hãng sản xuất, phạm vi dữ liệu theo 3 mức quyền, và các popup danh sách / lịch sử.',
    ],
    'thuat_ngu': [
        ['Cặp', 'Một bộ Thương hiệu - Hãng sản xuất được phân công phòng phụ trách.'],
        ['Phiếu phân công phòng phụ trách', 'Phiếu giao cho mỗi cặp một Phòng đại diện hãng và một Phòng mua; chỉ phiếu ĐÃ DUYỆT được tính.'],
        ['Phiếu phân công nhân viên phụ trách', 'Phiếu của một phòng giao nhân viên đại diện hãng / người mua hàng cho các cặp phòng đó phụ trách; chỉ phiếu ĐÃ DUYỆT được tính.'],
        ['Phòng đại diện hãng / Đại diện hãng', 'Phòng và nhân viên làm việc với hãng cho cặp đó.'],
        ['Phòng mua / Người mua hàng', 'Phòng và nhân viên mua hàng (xuất nhập khẩu) cho cặp đó.'],
        ['Tổng hợp theo', 'Cách gom cây: dòng nhóm là Thương hiệu (dòng con là hãng) hoặc là Hãng sản xuất (dòng con là thương hiệu).'],
        ['Phạm vi dữ liệu', 'Phần cặp người dùng được xem theo mức quyền (Tổng công ty / Công ty / Phòng ban).'],
    ],
    'quyen_truoc': [
        'Màn kiểm quyền "%s" (3 mức phạm vi), áp cho mọi thao tác: xem, danh mục ô lọc, popup danh sách, lịch sử, In, Xuất Excel. Mục menu ẩn với người không có quyền.' % QUYEN,
    ],
    'quyen_rows': [list(p) for p in PERMS],
    'ma_tran': [['Chức năng', 'Tổng công ty', 'Công ty', 'Phòng ban', 'Không quyền']] + [[f, 'Có', 'Có', 'Có', 'Không'] for f in FUNCS],
    'ma_tran_widths': [2.6, 1.0, 0.9, 0.9, 1.0],
    'quyen_sau': [
        'Phạm vi áp cho mọi con số: khối thống kê, dòng TỔNG, bảng, popup danh sách, lịch sử, bản in, file Excel.',
        '"Công ty đang làm việc" = công ty người dùng đang chọn khi đăng nhập. "Phòng mình quản lý" = phòng ban người dùng được giao quản lý trong hồ sơ nhân sự.',
        'Người có nhiều vai trò khác mức thì áp mức lớn nhất.',
    ],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Lần phân công hiện hành của cặp', [
            '– Phòng: dòng phân công MỚI NHẤT của cặp trong các phiếu phân công phòng phụ trách ĐÃ DUYỆT; phiếu nháp / chờ duyệt / không duyệt không tính, kể cả khi mới hơn.',
            '– Người: dòng MỚI NHẤT trong các phiếu phân công nhân viên ĐÃ DUYỆT, cùng cặp và cùng phòng phụ trách (Phòng đại diện hãng cho Đại diện hãng, Phòng mua cho Người mua hàng).',
            '– Không tìm được người → ô người để trống, cặp được đếm vào khối Chưa có người phụ trách.'], ['Xem báo cáo', 'Popup', 'In', 'Xuất Excel']),
        ('BR-02', 'Quyền và phạm vi dữ liệu', [
            '– Tổng công ty: cặp của phiếu thuộc công ty đã chọn ở ô Công ty (bắt buộc).',
            '– Công ty: cặp của phiếu thuộc công ty đang làm việc.',
            '– Phòng ban: cặp có Phòng đại diện hãng hoặc Phòng mua thuộc phòng mình / phòng mình quản lý.',
            '– Không quyền: ẩn menu, từ chối mọi thao tác.'], ['Mọi chức năng']),
        ('BR-03', 'Công ty bắt buộc (mức Tổng công ty)', [
            '– Ô Công ty trống → "Bắt buộc chọn" dưới ô + thông báo "%s"; không tải, không In, không Xuất Excel, không mở popup.' % MSG_BB,
            '– Lần đầu mở màn và khi Xóa lọc: ô Công ty tự điền công ty đang làm việc.'], ['Xem báo cáo', 'Tìm kiếm và lọc', 'In', 'Xuất Excel']),
        ('BR-04', 'Lọc', [
            '– Mọi ô lọc áp cho TỪNG cặp, kết hợp điều kiện VÀ.',
            '– Phòng ban: cặp có Phòng đại diện hãng HOẶC Phòng mua = phòng đã chọn.',
            '– Đổi ô lọc là tải lại ngay, về trang 1.',
            '– Đổi Công ty xoá các ô phòng / người đang chọn; chọn phòng thì ô người chỉ còn người thuộc phòng đó.',
            '– Màn không ghi nhớ bộ lọc: mở lại / F5 về mặc định.'], ['Tìm kiếm và lọc']),
        ('BR-05', 'Danh mục ô lọc', [
            '– Thương hiệu, Hãng sản xuất: toàn bộ danh mục đang hoạt động (kể cả chưa có phân công).',
            '– Phòng ban, Phòng đại diện hãng, Phòng mua, Đại diện hãng, Người mua hàng: theo phân công HIỆN HÀNH (chưa kết thúc) trong lịch sử phân công; phòng thuộc công ty đang chọn; tên phòng là tên hiện tại.',
            '– Vì vậy có thể chọn giá trị không có cặp nào trên báo cáo → kết quả rỗng.'], ['Tìm kiếm và lọc']),
        ('BR-06', 'Cây và phân trang', [
            '– Tổng hợp theo Thương hiệu: nhóm = thương hiệu, con = hãng; theo Hãng sản xuất: ngược lại.',
            '– Nhóm và con xếp theo tên A→Z; phân trang theo nhóm (mặc định 20), nhóm không bị cắt giữa 2 trang.',
            '– Ô chọn cấp chỉ đổi cách xem, mặc định bung đến cấp cặp.'], ['Xem báo cáo']),
        ('BR-07', 'Khối thống kê', [
            '– Tính trên toàn bộ cặp sau lọc, không theo trang, không đổi khi đổi Tổng hợp theo.',
            '– Ô / khối bằng 0 của khối Chưa có người phụ trách thì ẩn; số 0 không bấm được.',
            '– Số khác 0 bấm mở popup danh sách đúng tập tạo nên số đó.'], ['Xem báo cáo', 'Xem danh sách từ số liệu thống kê']),
        ('BR-08', 'Tên phòng', [
            '– Bảng, popup, bản in, Excel: tên phòng LƯU TRÊN phiếu phân công.',
            '– Ô lọc và popup lịch sử: tên phòng hiện tại trong danh mục.'], ['Mọi chức năng']),
        ('BR-09', 'In / Xuất Excel', [
            '– Theo bộ lọc của báo cáo ĐANG HIỂN THỊ, đủ mọi trang, gồm dòng nhóm và dòng cặp; không gồm khối thống kê và dòng TỔNG.',
            '– In: chọn 4 cột tuỳ ý, tối đa 3.000 dòng. Excel: luôn 6 cột, không giới hạn.',
            '– Người ghi "Tên - SĐT".'], ['In', 'Xuất Excel']),
        ('BR-10', 'Lịch sử phân công', [
            '– Lấy từ lịch sử phân công của cặp; lần đầu "Tạo mới", sau là "Thay đổi thông tin" chỉ thông tin đổi; mới nhất ở trên.',
            '– Người thực hiện luôn "Hệ thống". Cặp ngoài phạm vi quyền không xem được.'], ['Xem lịch sử phân công']),
        ('BR-11', 'Lối vào', [
            '– Một lối vào: Thông báo => Thông báo => Phân công phòng phụ trách thương hiệu; tham số "type=all" trên đường dẫn không đổi báo cáo.',
            '– Mọi người có quyền đều có đủ In báo cáo, Xuất Excel, Lịch sử thay đổi, Cấu hình cột.'], ['Xem báo cáo']),
    ],
    'phan5': {
        'cau_dan': 'Các màn hình dưới đây dùng chung dữ liệu phân công phòng / người phụ trách thương hiệu - hãng với báo cáo này, hoặc là nguồn danh mục của ô lọc.',
        'rows': P5,
    },
}

UML = {
    'actor': 'Người dùng có quyền xem báo cáo',
    'mains': [('FR-01', 'Xem báo cáo', 'view'), ('FR-06', 'In báo cáo', 'io'), ('FR-07', 'Xuất Excel', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc', 'view'), ('FR-03', 'Xem danh sách từ số liệu', 'view'),
             ('FR-04', 'Xem lịch sử phân công', 'view'), ('FR-05', 'Tùy chỉnh cột', 'view')],
    'rieng': [('FR-03', 'Xem danh sách từ số liệu', 'view', 'uc_popup'), ('FR-04', 'Xem lịch sử phân công', 'view', 'uc_lichsu'),
              ('FR-06', 'In báo cáo', 'io', 'uc_in'), ('FR-07', 'Xuất Excel', 'io', 'uc_xuat')],
}


# ---------------------------------------------------------------- dựng tài liệu (chép màn mẫu so-chi-tiet + 'variant')
def build_srs_report(scr, S, out):
    w = QgWriter(L.SRS_TPL, SRS_ROLES, body_from=10, cover_replace={'Danh mục quốc gia': S['ten']})

    def img(path, cap, width=6.2):
        w.image(path, width=width, caption=cap)
        L._keep_next(w)

    def sub(text):
        w.raw('sub', text)
        L._keep_with_next(w)

    menu = []
    for i, (text, icon) in enumerate(S['menu']):
        menu.append(('Phân hệ ' if i == 0 else ' => ') + text + ' ')
        if icon:
            menu.append(scr.ic(icon, 0.24))

    h1_trang_moi(w, 'Phần 1. Giới thiệu')
    w.h2('1 Mục đích')
    w.p('Tài liệu này đặc tả yêu cầu phần mềm cho màn hình %s, nhằm:' % S['ten'])
    for b in S['muc_dich']:
        w.bullet(b)
    w.h2('2 Thuật ngữ và viết tắt')
    w.table([['Thuật ngữ', 'Mô tả']] + S['thuat_ngu'], widths=[1.3, 3])

    h1_trang_moi(w, 'Phần 2. Phân quyền')
    w.h2('1 Danh sách quyền')
    for p in S['quyen_truoc']:
        w.p(p)
    w.table([['Tên quyền', 'Phạm vi dữ liệu trên màn hình']] + S['quyen_rows'], widths=[2.0, 3])
    w.h2('2 Ma trận phân quyền')
    w.table(S['ma_tran'], widths=S.get('ma_tran_widths'))
    for p in S.get('quyen_sau', []):
        w.p(p)

    h1_trang_moi(w, 'Phần 3. Đặc tả chi tiết theo từng chức năng')
    w.h2('1 Sơ đồ UML tổng quan')
    img(os.path.join(scr.uml, 'overview.png'), 'Sơ đồ Use Case tổng quan màn %s' % S['ten'], 6.3)
    w.h2('2 Đặc tả chi tiết từng chức năng')
    for i, fr in enumerate(S['fr']):
        assert fr.get('ui') and fr.get('events'), fr['ten']
        n = '2.%d' % (i + 1)
        w.h3('%s %s' % (n, fr['ten']))
        k = 0
        if fr.get('uc'):
            k += 1
            sub('%s.%d Biểu đồ Usecase' % (n, k))
            img(os.path.join(scr.uml, fr['uc'] + '.png'), 'Biểu đồ Use Case — %s' % fr['ten'], 6.2)
        k += 1
        sub('%s.%d Giới thiệu' % (n, k))
        w.clone_texts('qtc', ['Quy tắc chung: ', 'Áp dụng SRS Các quy tắc chung ', QTC_LINK,
                              ' - %s Chỉ bổ sung quy tắc riêng của %s.' % (fr['qtc'], S['ten'])])
        w.table([['Mục', 'Nội dung']] + fr['gioi_thieu'], widths=[1, 3.2])
        k += 1
        sub('%s.%d Layout màn hình' % (n, k))
        w.p('Đường dẫn màn hình:')
        extra = scr.segs(fr['menu_them']) if fr.get('menu_them') else []
        w.raw('menu_b', 'Menu: ')
        w.raw('menu', menu + extra)
        if i == 0 and S.get('hoac'):
            w.p(S['hoac'])
        if fr.get('ghi_chu_layout'):
            w.p(fr['ghi_chu_layout'])
        for name, cap in fr.get('anh', []):
            img(scr.shot(name), cap, L._fit_width(scr.shot(name)))
        k += 1
        sub('%s.%d Mô tả chi tiết giao diện' % (n, k))
        w.table(fr['ui'], widths=fr.get('ui_widths'))
        k += 1
        sub('%s.%d Danh sách event và xử lý event' % (n, k))
        w.table([['STT', 'Event', 'Loại event', 'Xử lý event']] +
                [[str(j + 1)] + e for j, e in enumerate(fr['events'])], widths=[0.5, 1.4, 0.8, 3.5])
        for title, items in fr.get('them', []):
            k += 1
            sub('%s.%d %s' % (n, k, title))
            for it in items:
                kind = it[0]
                if kind == 'p':
                    w.p(it[1])
                elif kind == 'bullet':
                    w.bullet(it[1])
                elif kind == 'data':
                    w.table([['STT', 'Chỉ tiêu / Cột', 'Cách lấy dữ liệu', 'Nội dung icon ⓘ']] +
                            [[str(j + 1)] + list(r) for j, r in enumerate(it[1])], widths=[0.55, 1.3, 2.9, 2.0])
                elif kind == 'popup':
                    w.table([['STT', 'Bấm vào', 'Popup mở ra', 'Mục đích thiết kế', 'Dữ liệu hiển thị']] +
                            [[str(j + 1)] + list(r) for j, r in enumerate(it[1])], widths=[0.55, 1.55, 1.4, 1.6, 1.65])
                elif kind == 'variant':
                    w.table([['STT', 'Con số / vị trí bấm', 'Tập dòng hiển thị', 'Tiêu đề popup', 'Ô lọc ẩn / cố định']] +
                            [[str(j + 1)] + list(r) for j, r in enumerate(it[1])], widths=[0.55, 1.4, 1.5, 1.6, 1.7])

    h1_trang_moi(w, 'Phần 4. Quy tắc nghiệp vụ')
    w.p('**Quy tắc áp dụng:** Các quy tắc nghiệp vụ dùng chung được định nghĩa tại SRS Các quy tắc chung '
        'SRS_Các quy tắc chung_VN_1.0. Phần này chỉ ghi các quy tắc đặc thù của %s; không lặp lại các quy tắc '
        'đã có trong SRS quy tắc chung.' % S['ten'])
    j = lambda v: '\n'.join(v) if isinstance(v, (list, tuple)) else v  # noqa: E731
    rows = [['STT', 'Mã quy tắc', 'Tên quy tắc', 'Mô tả', 'Phạm vi áp dụng']]
    for i, q in enumerate(S['quy_tac'], 1):
        assert q[0] == 'BR-%02d' % i, q[0]
        rows.append([str(i), q[0], q[1], j(q[2]), j(q[3])])
    w.table(rows, widths=[0.5, 0.85, 1.3, 2.75, 1.2])

    p5 = S['phan5']
    h1_trang_moi(w, 'Phần 5. Bảng danh sách các màn hình dùng chung / tham chiếu dữ liệu')
    w.p(p5['cau_dan'])
    w.table([['STT', 'Nhóm', 'Màn hình', 'Đường dẫn']] +
            [[str(i + 1)] + list(r) for i, r in enumerate(p5['rows'])], widths=[0.5, 1.0, 2.6, 2.3])

    w.rebuild_toc(levels=(1, 2, 3))
    L._exclude_toc_heading(w)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    L._table_runs_13(w)
    w.save(out)
    L.force_times_new_roman(out)
    return out


if __name__ == '__main__':
    scr = L.Screen(HERE)
    print(L.draw_uml(scr, UML['actor'], UML['mains'], UML['subs'], UML['rieng']))
    print('docx:', build_srs_report(scr, S, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        L.check_docx(OUT)
