# -*- coding: utf-8 -*-
"""SRS - Bảng cân đối phát sinh công nợ khách hàng (form Danh mục quốc gia + quy tắc màn BÁO CÁO của skill srs-documenter).

Khuôn: ../so-chi-tiet/gen_srs.py (đợt 4, đã duyệt) + danh-muc-kho/docs/_lib_win.py (KHÔNG sửa lib dùng chung).

Nguồn (code HRM worktree develop 08/12/2026):
  FE hrm-client/pages/finance/customer-debt-balances/{index.vue, components/constants.js}, components/subsystem-menu/finance.js,
     components/V2BaseCompanyDepartmentFilter.vue, utils/filterRequiredErrors.js, utils/mixins/{filterStateMixin, reportPrintPreviewMixin}.js,
     utils/export/listExportFile.js
  BE Modules/Finance/Http/Controllers/V1/CustomerDebtBalanceController.php (+ Concerns/ValidatesAccountDebtFilters.php),
     Services/CustomerDebt/CustomerDebtBalanceService.php, Services/AccountDebt/{AccountBalanceService, Concerns/AccountDebtCommon}.php,
     Services/AccountDebt/PartnerLedgerService.php (ô KH/NCC); quyền: app/Support/Permissions/Catalog/accounting.php
Ảnh: hdsd_shots/ (capture.js, dev-hrm 08/12/2026).
Chạy:  python gen_srs.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOPDB = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(GOPDB, 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402
from _lib_win import QgWriter, SRS_ROLES, QTC_LINK, h1_trang_moi  # noqa: E402

TEN = 'Bảng cân đối phát sinh công nợ khách hàng'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN)
QUYEN = 'Xem bảng cân đối phát sinh công nợ khách hàng'
QUYEN_SCT = 'Xem sổ chi tiết công nợ phải thu khách hàng'
Q = 'Người dùng có quyền "%s" (mức Công ty hoặc Tổng công ty)' % QUYEN
DK = '1. Người dùng đăng nhập thành công.\n2. Có quyền "%s" (BR-02).' % QUYEN
DK_DATA = DK + '\n3. Đã chọn Tài khoản và Thời gian (Từ ngày, Đến ngày).'

UI6 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Giá trị ban đầu', 'Mô tả']
UI6W = [0.5, 1.35, 0.85, 0.8, 0.95, 2.75]
UI7 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Giá trị ban đầu', 'Mô tả']
UI7W = [0.45, 1.2, 0.85, 0.8, 1.0, 0.85, 2.6]


def ui(header, rows):
    return [header] + [[str(i + 1)] + r for i, r in enumerate(rows)]


TIP_TRANG = ('Số dư công nợ của từng khách hàng theo từng loại tiền trên một tài khoản theo dõi công nợ: dư đầu kỳ, phát sinh trong kỳ, '
             'dư cuối kỳ. Bấm mã khách hàng để xem sổ chi tiết. Quyền xem theo tổng công ty hoặc công ty (công ty: sổ của công ty mình '
             'và các hợp đồng do mình tạo).')
NUM = '- Số theo định dạng 1,234,567.89 (tối đa 2 chữ số lẻ, bỏ số 0 thừa).'
NUM2 = '- Ô bằng 0 hoặc không có giá trị để trống.'
MSG_THIEU = 'Vui lòng chọn tài khoản và thời gian'
LOI_NHAC = 'Chọn tài khoản và thời gian để xem bảng cân đối.'
KND = 'Không có dữ liệu phù hợp bộ lọc.'
CHI_TIEU = ['Dư nợ đầu kỳ', 'Dư có đầu kỳ', 'Phát sinh nợ', 'Phát sinh có', 'Dư nợ cuối kỳ', 'Dư có cuối kỳ']

# ---------------------------------------------------------------- Phần 5 (dò code FE/BE + menu 08/12/2026)
P5 = [
    ('Tài chính', 'Sổ chi tiết công nợ phải thu khách hàng (bấm mã KH/NCC mở sổ chi tiết cùng bộ lọc; cùng sổ công nợ, cùng phạm vi — số dư cuối kỳ khớp nhau)', 'Tài chính => Kế toán công nợ => Khách hàng'),
    ('Tài chính', 'Bảng cân đối phát sinh công nợ nhân viên (cùng khung bảng cân đối: dư đầu kỳ, phát sinh, dư cuối kỳ, Chỉ tiêu, In, Xuất Excel)', 'Tài chính => Kế toán công nợ => Nhân viên'),
    ('Tài chính', 'Phiếu xuất hàng (chứng từ ghi Nợ công nợ phải thu)', 'Tài chính => Hàng hoá - Dịch vụ - Vận chuyển => Xuất hàng'),
    ('Tài chính', 'Phiếu xuất bán hàng mượn (chứng từ ghi Nợ công nợ phải thu)', 'Tài chính => Hàng hoá - Dịch vụ - Vận chuyển => Mượn hàng'),
    ('Tài chính', 'Phiếu nhập hàng (hàng khách trả lại — ghi Có công nợ)', 'Tài chính => Hàng hoá - Dịch vụ - Vận chuyển => Nhập hàng'),
    ('Tài chính', 'Phiếu thu, Phiếu báo có (khách thanh toán — ghi Có công nợ)', 'Tài chính => Quản lý tiền => Thanh toán tiền mặt'),
    ('Tài chính', 'Phiếu chi, Phiếu ủy nhiệm chi (trả lại tiền khách — ghi Nợ công nợ)', 'Tài chính => Quản lý tiền => Thanh toán tiền mặt'),
    ('Tài chính', 'Phiếu kế toán (bù trừ / điều chỉnh công nợ)', 'Tài chính => Sổ tổng hợp => Sổ tổng hợp'),
    ('Tài chính', 'Khai báo đầu kỳ công nợ (số dư đầu kỳ theo khách hàng - hợp đồng)', 'Tài chính => Khai báo đầu kỳ'),
    ('Tài chính', 'Danh mục tài khoản (ô Tài khoản chỉ lấy tài khoản đang hoạt động có đánh dấu theo dõi công nợ)', 'Tài chính => Danh mục'),
]

FR = []

# ================================================================ 2.1 Xem bảng cân đối
COT = [
    ['Tiêu đề trang', 'Label', 'Hiển thị', TEN, ['- Ở thanh trên cùng, kèm icon ⓘ.', '- Icon ⓘ: "%s"' % TIP_TRANG]],
    ['Tiêu đề bảng', 'Label', 'Hiển thị', TEN, ['- Tiêu đề khối bảng kết quả.']],
    ['Nút In', 'Button', 'Enable', 'Hiển thị', ['- Mở cửa sổ xem trước bản in theo bộ lọc đã áp (mục 2.3).', '- Thiếu ô bắt buộc: báo "%s", mở khung lọc và tô đỏ ô thiếu.' % MSG_THIEU]],
    ['Nút Xuất Excel', 'Button', 'Enable / Disable', 'Hiển thị', ['- Tải ngay file Excel theo bộ lọc đã áp (mục 2.4); không có cửa sổ chọn cột.', '- Thiếu ô bắt buộc: báo "%s".' % MSG_THIEU, '- Bị khoá trong lúc đang xuất; bên cạnh hiện tiến độ "Đang chuẩn bị dữ liệu…", "Đã tải a/b dòng…", "Đang dựng file N dòng…".']],
    ['Bảng cân đối', 'Table/Grid', 'Read-only', 'Lời nhắc', [
        '- Loại tiền VNĐ: 10 cột — STT, Mã KH/NCC, Tên KH/NCC, Loại tiền, nhóm VNĐ gồm Dư đầu kỳ (Nợ, Có), Phát sinh (Nợ, Có), Dư cuối kỳ (Nợ, Có). Tiêu đề 3 tầng.',
        '- Loại tiền Ngoại tệ: thêm nhóm "Nguyên tệ" (6 cột cùng cấu trúc) đứng trước nhóm VNĐ — 16 cột.',
        '- Thứ tự: dòng Tổng của từng loại tiền (nền xám, chữ đậm) ở trên cùng, sau đó các dòng khách hàng × loại tiền.',
        '- Tiêu đề bảng dính khi cuộn dọc.',
        '- Thứ tự dòng cố định theo Mã KH/NCC (dòng không có mã xếp cuối), cùng khách hàng theo loại tiền; tiêu đề cột không bấm sắp xếp được, không có tùy chỉnh cột.',
        '- Chưa chọn đủ ô bắt buộc: "%s"' % LOI_NHAC,
        '- Đang tải: "Đang tải dữ liệu..."',
        '- Không có dòng nào: "%s" (không có dòng Tổng).' % KND]],
    ['Dòng Tổng', 'Table/Grid', 'Read-only', 'Theo dữ liệu', [
        '- Mỗi loại tiền 1 dòng; chữ "Tổng" ở ô gộp 3 cột đầu (căn phải), cột Loại tiền ghi tên loại tiền.',
        '- Dư đầu kỳ / Dư cuối kỳ: cột Nợ = cộng dư Nợ của các dòng dư Nợ, cột Có = cộng dư Có của các dòng dư Có (không bù trừ giữa các khách hàng).',
        '- Phát sinh Nợ / Có = cộng phát sinh của mọi dòng.',
        '- Tính trên mọi dòng thỏa bộ lọc (mọi trang); không đổi khi chuyển trang.']],
    ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', ['- 1, 2, 3… liên tục qua các trang.']],
    ['Cột Mã KH/NCC', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Mã khách hàng (hoặc nhà cung cấp) ghi trên bút toán.', '- Có quyền "%s": mã là liên kết, bấm mở màn Sổ chi tiết công nợ phải thu khách hàng ở tab mới với bộ lọc của dòng (BR-09); không có quyền đó: chữ thường.' % QUYEN_SCT, '- Bút toán gắn khách hàng không còn trong danh mục: để trống.']],
    ['Cột Tên KH/NCC', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên khách hàng; dài thì xuống dòng.']],
    ['Cột Loại tiền', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên loại tiền của dòng (VNĐ, USD…). Một khách hàng có bút toán nhiều loại tiền thì ra nhiều dòng.']],
    ['Nhóm Nguyên tệ (Dư đầu kỳ, Phát sinh, Dư cuối kỳ — Nợ / Có)', 'Table/Grid', 'Read-only', 'Chỉ Loại tiền Ngoại tệ', ['- Số theo nguyên tệ của dòng (vd USD).', NUM, NUM2]],
    ['Cột Dư đầu kỳ - Nợ / Có (VNĐ)', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Số dư trước Từ ngày quy đổi VNĐ: dương ghi cột Nợ, âm ghi (số tuyệt đối) cột Có.', NUM, NUM2]],
    ['Cột Phát sinh - Nợ / Có (VNĐ)', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng ghi Nợ và tổng ghi Có trong kỳ, không bù trừ.', NUM, NUM2]],
    ['Cột Dư cuối kỳ - Nợ / Có (VNĐ)', 'Table/Grid', 'Read-only', 'Hiển thị', ['- = Dư đầu kỳ + Phát sinh Nợ − Phát sinh Có; dương ở cột Nợ, âm ở cột Có.', NUM, NUM2]],
    ['Chân bảng', 'Label', 'Hiển thị', 'Ẩn khi không có dữ liệu', ['- "Hiển thị a–b / N dòng": N = số dòng khách hàng × loại tiền theo bộ lọc (không tính dòng Tổng).']],
    ['Ô Số dòng/trang', 'Dropdown', 'Enable', '10', ['- Lựa chọn: 10, 20, 50, 100 dòng / trang.', '- Đổi số dòng → quay về trang 1.']],
    ['Phân trang', 'Button', 'Enable', 'Trang 1', ['- «, ‹, số trang, ›, »; chuyển trang giữ bộ lọc và dòng Tổng.']],
]

DATA_MAIN = [
    ('Tập dữ liệu / thời điểm số liệu', 'Bút toán đã ghi sổ có gắn khách hàng, trên tài khoản đã chọn và các tài khoản con TRỰC TIẾP (vd chọn 131 thì lấy 131, 1311, 1312, 1313), có ngày hạch toán đến hết Đến ngày, sau khi áp phạm vi quyền (BR-02) và các ô lọc. Loại tiền VNĐ: chỉ bút toán VNĐ; Ngoại tệ: chỉ bút toán khác VNĐ. Đọc tại thời điểm tải (không lưu sẵn).', '—'),
    ('Một dòng', 'Gom các bút toán theo khách hàng × loại tiền. Bỏ dòng có dư đầu kỳ, phát sinh Nợ, phát sinh Có đều bằng 0 (dòng ngoại tệ xét cả số nguyên tệ).', '(chung ⓘ tiêu đề trang)'),
    ('Dư đầu kỳ (Nợ / Có)', 'Tổng ghi Nợ − Tổng ghi Có của các bút toán có ngày hạch toán TRƯỚC Từ ngày. Dương → cột Nợ, âm → cột Có (số tuyệt đối). Nhóm VNĐ dùng số quy đổi VNĐ, nhóm Nguyên tệ dùng số nguyên tệ.', '—'),
    ('Phát sinh Nợ / Có', 'Tổng ghi Nợ và tổng ghi Có của các bút toán có ngày hạch toán từ đầu ngày Từ ngày đến hết ngày Đến ngày.', '—'),
    ('Dư cuối kỳ (Nợ / Có)', 'Dư đầu kỳ + Phát sinh Nợ − Phát sinh Có, làm tròn 2 chữ số lẻ; dương → cột Nợ, âm → cột Có.', '—'),
    ('Dòng Tổng', 'Mỗi loại tiền 1 dòng. Dư đầu / cuối kỳ: cột Nợ = cộng các dòng đang dư Nợ, cột Có = cộng các dòng đang dư Có (không bù trừ). Phát sinh: cộng mọi dòng. Tính trên TOÀN bộ dòng thỏa bộ lọc.', '—'),
    ('Chỉ tiêu + Số tiền', 'Chọn Chỉ tiêu (%s) rồi nhập Số tiền từ / đến: chỉ giữ dòng có chỉ tiêu đó (số VNĐ, có dấu) trong khoảng. Số tiền đồng thời lọc TỪNG bút toán trước khi gom (BR-06).' % ', '.join(CHI_TIEU), '—'),
    ('Ràng buộc khớp số', '- Dư cuối kỳ (ròng) = Dư đầu kỳ (ròng) + Phát sinh Nợ − Phát sinh Có, cho từng dòng và cho dòng Tổng.\n- Cùng tài khoản, kỳ, loại tiền, khách hàng: dư đầu kỳ / phát sinh / dư cuối kỳ của dòng bằng 3 dòng tổng của Sổ chi tiết công nợ phải thu khách hàng.\n- Kỳ liền sau: Dư đầu kỳ = Dư cuối kỳ của kỳ trước.', '—'),
    ('Chân bảng "Hiển thị a–b / N dòng"', 'N = số dòng khách hàng × loại tiền theo bộ lọc.', '—'),
]

POPUP_MAIN = [
    ('Mã KH/NCC ở cột Mã KH/NCC', 'Không phải popup — mở màn Sổ chi tiết công nợ phải thu khách hàng ở tab mới', 'Xem từng bút toán tạo nên số dư của khách hàng', 'Sổ chi tiết điền sẵn Tài khoản, Khách hàng, Thời gian, Công ty, Phòng ban, Bộ phận, Nhân viên, Số tiền và Loại tiền theo loại tiền của dòng; tự tải số liệu'),
    ('Ô số tiền / dòng Tổng', 'Không bấm được', '—', '—'),
]

FR.append({
    'ten': 'Xem bảng cân đối',
    'qtc': 'Màn Báo cáo, Phân trang, Định dạng số.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem bảng cân đối phát sinh công nợ khách hàng'],
        ['Mô tả', 'Hiển thị số dư công nợ của từng khách hàng theo từng loại tiền trên một tài khoản: dư đầu kỳ, phát sinh trong kỳ, dư cuối kỳ (Nợ / Có), kèm dòng Tổng mỗi loại tiền; xem theo VNĐ hoặc Ngoại tệ. Màn chỉ đọc.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn theo đường dẫn menu; bảng hiện "%s", chưa tải số liệu.\n2. Người dùng chọn Tài khoản và Thời gian (mục 2.2).\n3. Hệ thống tính số liệu theo phạm vi quyền và bộ lọc, hiện dòng Tổng và trang 1 gồm 10 dòng.\n4. Chân bảng ghi "Hiển thị a–b / N dòng".' % LOI_NHAC],
        ['Dòng sự kiện phụ', '• Không có dòng nào thỏa bộ lọc: "%s".\n• Lỗi khi lấy dữ liệu → "Lỗi khi tải dữ liệu".\n• Đổi bộ lọc liên tục: chỉ hiện kết quả của lần lọc mới nhất.\n• Chuyển trang / đổi số dòng: không tính lại dòng Tổng.\n• Bấm Mã KH/NCC → mở Sổ chi tiết công nợ phải thu khách hàng ở tab mới (BR-09).\n• Phiên đăng nhập hết hạn: hệ thống chuyển về màn đăng nhập (quy tắc chung), không hiện số liệu cũ.' % KND],
        ['Yêu cầu đặc biệt', 'Trên môi trường thử nghiệm, tài khoản 131 kỳ 10 tháng (3,994 dòng) tải khoảng 15–25 giây; lọc thêm từ khóa / khách hàng nhanh hơn. Mỗi lần chuyển trang hệ thống gom lại toàn bộ sổ nên cũng mất thời gian tương đương.'],
    ],
    'anh': [('01_empty', 'Màn Bảng cân đối phát sinh công nợ khách hàng lúc mới mở (chưa chọn bộ lọc)'),
            ('03_report', 'Bảng cân đối có số liệu (TK 131, 01/01/2026 – 31/10/2026, VNĐ)'),
            ('06_foreign', 'Loại tiền Ngoại tệ: thêm nhóm cột Nguyên tệ')],
    'ui': ui(UI6, COT),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Không có quyền "%s" → hệ thống báo không có quyền, không tải danh mục và số liệu.\nAfter:\n– Tải danh mục ô lọc; khôi phục bộ lọc đã dùng trong 10 phút (BR-10); đủ ô bắt buộc thì tải số liệu.' % QUYEN],
        ['Bấm Tìm kiếm / đổi giá trị ô lọc', 'Click / Change', 'Xem mục 2.2.'],
        ['Chuyển trang / đổi Số dòng/trang', 'Click / Change', 'After:\n– Tải lại các dòng của trang mới theo bộ lọc đã áp, giữ dòng Tổng; đổi số dòng thì về trang 1.'],
        ['Bấm Mã KH/NCC', 'Click', 'After:\n– Mở Sổ chi tiết công nợ phải thu khách hàng ở tab mới với bộ lọc ĐÃ ÁP + khách hàng + loại tiền của dòng; bảng cân đối giữ nguyên.'],
        ['Rê chuột vào icon ⓘ tiêu đề trang', 'Hover', 'After:\n– Hiện mô tả màn và phạm vi quyền.'],
    ],
    'them': [
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu và từng cột. "Bút toán" là một dòng ghi Nợ hoặc ghi Có vào sổ công nợ do chứng từ sinh ra khi hạch toán.'),
            ('data', DATA_MAIN)]),
        ('Danh sách popup mở từ số liệu', [
            ('p', 'Màn không có popup chi tiết; mã khách hàng mở màn Sổ chi tiết ở tab mới.'),
            ('popup', POPUP_MAIN)]),
    ],
})

# ================================================================ 2.2 Tìm kiếm và lọc
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tìm kiếm và lọc bảng cân đối'],
        ['Mô tả', 'Chọn tài khoản, kỳ; thu hẹp bằng ô tìm nhanh, KH/NCC, Chỉ tiêu + Số tiền, Công ty / Phòng ban / Bộ phận / Nhân viên; chọn Loại tiền.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn %s.' % TEN],
        ['Dòng sự kiện chính', '1. Người dùng chọn Tài khoản, Thời gian.\n2. Hệ thống tự tải bảng ngay khi đủ 2 ô bắt buộc.\n3. Người dùng gõ thêm ô tìm nhanh / Số tiền rồi bấm Tìm kiếm hoặc Enter; hoặc chọn KH/NCC, Loại tiền, Chỉ tiêu, ô tổ chức (tải lại ngay).\n4. Hệ thống áp đồng thời mọi điều kiện, tính lại dòng Tổng, tải lại từ trang 1.'],
        ['Dòng sự kiện phụ', '• Bấm Tìm kiếm khi thiếu ô bắt buộc → chữ đỏ dưới ô "Vui lòng chọn tài khoản" / "Vui lòng chọn thời gian", không tải; chọn xong ô thì chữ đỏ tự tắt.\n• Lịch của ô Thời gian không cho chọn Đến ngày trước Từ ngày.\n• Bấm Làm mới → mọi ô về mặc định (Loại tiền = VNĐ), bảng về lời nhắc.\n• F5 = Làm mới; chuyển sang màn khác rồi quay lại → bộ lọc về mặc định.\n• Bấm Cài đặt bộ lọc → chọn ô lọc được hiển thị, kéo đổi thứ tự (quy tắc chung).'],
    ],
    'anh': [('02_required', 'Bấm Tìm kiếm khi chưa chọn Tài khoản, Thời gian'),
            ('05_keyword', 'Ô tìm nhanh "14TQUPCA": còn 9 dòng, dòng Tổng tính lại'),
            ('10_chitieu', 'Chỉ tiêu "Dư nợ cuối kỳ", Số tiền từ 1,000,000,000'),
            ('13_filter_setting', 'Cửa sổ Cài đặt bộ lọc (mặc định hiện đủ 7 ô)')],
    'ui': ui(UI7, [
        ['Ô tìm nhanh', 'Textbox', 'Enable', 'Chữ tự do', 'Trống', ['- Placeholder "Tìm theo mã hoặc tên khách hàng".', '- Lọc gần đúng theo mã HOẶC tên khách hàng của dòng (không theo số điện thoại).', '- Không giới hạn số ký tự; bỏ khoảng trắng đầu / cuối; ký tự % và _ được hiểu là ký tự thường.', '- Áp khi bấm Tìm kiếm / Enter; tính lại dòng Tổng.']],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', ['- Kiểm 2 ô bắt buộc rồi tải lại bảng từ trang 1.']],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', ['- Xoá mọi điều kiện, Loại tiền về VNĐ, ẩn chữ đỏ, bảng về lời nhắc.']],
        ['Nút Ẩn / Tìm kiếm nâng cao', 'Button', 'Enable', '–', 'Mở', ['- Thu gọn / mở khu vực các ô lọc.']],
        ['Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', ['- Chọn ô lọc hiển thị và thứ tự; lưu theo người dùng, từng màn. Ô bị ẩn thì giá trị đang lọc của ô đó bị xoá.']],
        ['Ô Công ty', 'Dropdown', 'Enable / Ẩn', 'Danh sách công ty', 'Trống', ['- Chỉ hiện với quyền mức Tổng công ty.', '- Icon khoá cạnh nhãn: bật / tắt hiện cả công ty đã khoá.', '- Lọc theo công ty ghi trên bút toán.']],
        ['Ô Phòng ban', 'Dropdown', 'Enable', 'Theo công ty đã chọn', 'Trống', ['- Lọc theo phòng ban ghi trên bút toán.', '- Icon khoá: hiện cả phòng ban đã khoá.']],
        ['Ô Bộ phận', 'Dropdown', 'Enable', 'Theo phòng ban đã chọn', 'Trống', ['- Lọc theo bộ phận ghi trên bút toán.']],
        ['Ô Nhân viên', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Trống', ['- Lọc bút toán của hợp đồng do nhân viên đó tạo.', '- Icon khoá: hiện cả nhân viên đã nghỉ.']],
        ['Ô Tài khoản', 'Dropdown', 'Enable', 'Tài khoản đang hoạt động có theo dõi công nợ, dạng "Số hiệu - Tên"', 'Trống', ['- Bắt buộc (dấu *).', '- Lấy tài khoản đã chọn + tài khoản con trực tiếp.', '- Trống khi Tìm kiếm: "Vui lòng chọn tài khoản".']],
        ['Ô Thời gian', 'Datepicker', 'Enable', 'dd/mm/yyyy', 'Trống', ['- Bắt buộc (dấu *); 1 ô gồm Từ ngày → Đến ngày, tính cả 2 đầu theo ngày hạch toán.', '- Không chọn được Đến ngày trước Từ ngày.', '- Trống khi Tìm kiếm: "Vui lòng chọn thời gian".']],
        ['Ô KH/NCC', 'Dropdown', 'Enable', 'Gõ từ 2 ký tự, tối đa 20 kết quả', 'Trống', ['- Placeholder "Nhập tên, số điện thoại hoặc mã KH/NCC để tìm kiếm"; chọn 1 khách hàng / nhà cung cấp.', '- Tìm theo mã, tên hoặc số điện thoại; hiển thị "Mã - Tên"; có nút × xoá.', '- Chọn xong → tải lại ngay, chỉ còn dòng của khách hàng đó.']],
        ['Ô Loại tiền', 'Dropdown', 'Enable', 'VNĐ / Ngoại tệ', 'VNĐ', ['- VNĐ: chỉ bút toán VNĐ, bảng 10 cột.', '- Ngoại tệ: chỉ bút toán khác VNĐ, thêm nhóm cột Nguyên tệ, dòng Tổng theo từng loại tiền.', '- Đổi giá trị → tải lại ngay. Bấm × xoá → coi như VNĐ.']],
        ['Ô Chỉ tiêu', 'Dropdown', 'Enable', ', '.join(CHI_TIEU), 'Trống', ['- Chọn chỉ tiêu để áp ô Số tiền trên số đã gom của từng dòng (BR-06).', '- Chọn mà chưa nhập Số tiền: kết quả không đổi.']],
        ['Ô Số tiền', 'Number', 'Enable', 'Số, 1 ô "từ → đến"', 'Trống', ['- Placeholder "Nhập số tiền từ" → "Nhập số tiền đến".', '- Luôn lọc TỪNG bút toán theo số quy đổi VNĐ (≥ từ, ≤ đến); có Chỉ tiêu thì lọc thêm trên số đã gom (BR-06). Nhập 0 = không lọc.', '- Tự thêm dấu phẩy ngăn nghìn; áp khi Enter / Tìm kiếm.']],
    ]),
    'ui_widths': UI7W,
    'events': [
        ['Chọn Tài khoản / Thời gian / KH/NCC / Loại tiền / Chỉ tiêu / ô tổ chức', 'Change', 'After:\n– Đủ 2 ô bắt buộc → tải lại bảng (kể cả dòng Tổng) từ trang 1; chưa đủ → bảng về lời nhắc.'],
        ['Gõ ô tìm nhanh / Số tiền', 'Keypress', 'After:\n– Chưa lọc; chờ Enter hoặc Tìm kiếm.'],
        ['Bấm Tìm kiếm / Enter', 'Click', 'Before:\n– Thiếu ô bắt buộc → chữ đỏ dưới ô, mở khung lọc nếu đang thu gọn, dừng.\nAfter:\n– Áp mọi điều kiện, tải lại từ trang 1, lưu bộ lọc.'],
        ['Bấm Làm mới', 'Click', 'After:\n– Xoá mọi điều kiện và bộ lọc đã lưu, bảng về lời nhắc.'],
    ],
})

# ================================================================ 2.3 In
FR.append({
    'ten': 'In báo cáo', 'uc': 'uc_in',
    'qtc': 'In.',
    'gioi_thieu': [
        ['Tên chức năng', 'In bảng cân đối phát sinh công nợ khách hàng'],
        ['Mô tả', 'Xem trước và in theo mẫu "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ KHÁCH HÀNG", khổ ngang, gồm MỌI dòng theo bộ lọc đã áp.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm In.\n2. Hệ thống mở cửa sổ "Xem trước bảng cân đối phát sinh công nợ khách hàng": tiêu đề công ty của người in, tên báo cáo, khối thông tin lọc (Công ty, Phòng ban, KH/NCC, Tài khoản, Loại tiền, Thời gian), bảng như màn hình (dòng Tổng đứng đầu, chữ "Tổng" căn giữa ô gộp 3 cột), dòng "Ngày … tháng … năm …", chỗ ký Người lập, Kế toán trưởng.\n3. Người dùng bấm In trong cửa sổ để in ra máy in.'],
        ['Dòng sự kiện phụ', '• Thiếu ô bắt buộc → "%s", không mở cửa sổ.\n• Vượt 2.000 dòng → cửa sổ chỉ hiện: "Danh sách có N dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.", không có nội dung in.' % MSG_THIEU],
    ],
    'menu_them': ' => In {icon:btn_in}',
    'ghi_chu_layout': 'Cửa sổ xem trước bản in được mở ngay trên màn bảng cân đối theo đường dẫn ở trên.',
    'anh': [('08_print', 'Cửa sổ Xem trước bảng cân đối (lọc từ khóa 14TQUPCA)'),
            ('08b_print_limit', 'In khi vượt 2.000 dòng (TK 131 cả kỳ, không lọc thêm)')],
    'ui': ui(UI6, [
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Xem trước bảng cân đối phát sinh công nợ khách hàng', ['- Nút × đóng cửa sổ.']],
        ['Nút In', 'Button', 'Enable / Ẩn', 'Hiển thị', ['- In bản xem trước ra máy in.', '- Không dùng được khi vượt trần 2.000 dòng.']],
        ['Bản xem trước', 'Label', 'Read-only', 'Theo dữ liệu', ['- Khổ ngang; khối thông tin lọc dạng "Nhãn : Giá trị"; ô Công ty / Phòng ban / KH/NCC không chọn thì ghi "Tất cả"; người quyền mức Công ty luôn thấy Công ty "Tất cả".', '- Bảng cùng cột với màn hình theo Loại tiền; dòng Tổng in đậm; ô không có số để trống.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In (màn bảng cân đối)', 'Click', 'Before:\n– Thiếu ô bắt buộc → toast "%s", dừng.\nAfter:\n– Lấy mọi dòng theo bộ lọc đã áp, dựng bản in, mở cửa sổ xem trước.' % MSG_THIEU],
        ['Bấm In (trong cửa sổ)', 'Click', 'After:\n– Gửi bản xem trước ra máy in.'],
        ['Bấm ×', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# ================================================================ 2.4 Xuất Excel
FR.append({
    'ten': 'Xuất Excel', 'uc': 'uc_xuat',
    'qtc': 'Xuất Excel.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất bảng cân đối ra Excel'],
        ['Mô tả', 'Tải ngay file Excel gồm dòng Tổng và MỌI dòng (mọi trang) theo bộ lọc đã áp, đủ cột theo Loại tiền; không có cửa sổ chọn cột.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xuất Excel.\n2. Hệ thống tải dữ liệu theo từng lượt 2.000 dòng, hiện tiến độ cạnh nút.\n3. Hệ thống tải về file bang_can_doi_phat_sinh_cong_no_khach_hang.xlsx, báo "Xuất Excel thành công".'],
        ['Dòng sự kiện phụ', '• Thiếu ô bắt buộc → "%s".\n• Không có dòng nào → "Không có dữ liệu để xuất", không tải file.\n• Lỗi → "Lỗi khi xuất Excel".' % MSG_THIEU],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'ghi_chu_layout': 'File được tải về ngay từ màn bảng cân đối theo đường dẫn ở trên.',
    'anh': [('07_export', 'Xuất Excel thành công (thông báo góc màn hình)')],
    'ui': ui(UI6, [
        ['Nút Xuất Excel', 'Button', 'Enable / Disable', 'Enable', ['- Khoá trong lúc đang xuất; bên cạnh hiện tiến độ.']],
        ['File Excel', 'File', '–', '–', [
            '- Sheet "Bang can doi cong no KH"; dòng tiêu đề "BẢNG CÂN ĐỐI PHÁT SINH CÔNG NỢ KHÁCH HÀNG", dưới là dòng chữ nhỏ "Từ ngày dd/mm/yyyy đến ngày dd/mm/yyyy".',
            '- Tiêu đề cột 1 tầng: STT, Mã KH/NCC, Tên KH/NCC, Loại tiền, VNĐ - Dư đầu kỳ Nợ, VNĐ - Dư đầu kỳ Có, VNĐ - Phát sinh Nợ, VNĐ - Phát sinh Có, VNĐ - Dư cuối kỳ Nợ, VNĐ - Dư cuối kỳ Có (Ngoại tệ: thêm 6 cột "Nguyên tệ - …" trước nhóm VNĐ).',
            '- Dòng Tổng (chữ "Tổng" ở cột Tên KH/NCC) đứng trước các dòng khách hàng; cuối file có dòng "Ngày ..., tháng ..., năm ..." và chỗ ký "Người lập".',
            '- Cột số lưu dạng số, định dạng 1,234,567.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Xuất Excel', 'Click', 'Before:\n– Thiếu ô bắt buộc → "%s", dừng.\nAfter:\n– Tải mọi dòng theo bộ lọc đã áp, dựng file, tải về, báo "Xuất Excel thành công" (không có dòng: "Không có dữ liệu để xuất"; lỗi: "Lỗi khi xuất Excel").' % MSG_THIEU],
    ],
})

# ---------------------------------------------------------------- Phần 2 + 4
PERMS = [
    ('%s — mức Tổng công ty' % QUYEN, 'Thấy số liệu của mọi công ty; có ô Công ty.'),
    ('%s — mức Công ty' % QUYEN, 'Thấy bút toán ghi cho công ty đang làm việc, cộng bút toán của hợp đồng do chính mình tạo (ở công ty khác); không có ô Công ty.'),
    ('%s (quyền màn khác)' % QUYEN_SCT, 'Không ảnh hưởng số liệu màn này; chỉ quyết định Mã KH/NCC có bấm sang Sổ chi tiết được không.'),
    ('(Không có quyền xem bảng cân đối)', 'Không thấy mục menu; mở màn bằng đường dẫn thì bị báo không có quyền, không có số liệu, không In / Xuất Excel được.'),
]
FUNCS = ['FR-01 Xem bảng cân đối', 'FR-02 Tìm kiếm và lọc', 'FR-03 In báo cáo', 'FR-04 Xuất Excel']

S = {
    'ten': TEN,
    'menu': [('Tài chính', 'menu_phanhe'), ('Kế toán công nợ', 'menu_nhom'), ('Khách hàng', 'menu_nhomcon'), (TEN, 'menu_muc')],
    'hoac': None,
    'muc_dich': [
        'Là căn cứ nghiệm thu màn báo cáo.',
        'Làm rõ cách gom bút toán thành dòng khách hàng × loại tiền, cách tính Dư đầu kỳ / Phát sinh / Dư cuối kỳ và dòng Tổng ở mẫu VNĐ và Ngoại tệ, tác động của Chỉ tiêu + Số tiền, liên kết sang Sổ chi tiết, và phạm vi dữ liệu theo 2 mức quyền.',
    ],
    'thuat_ngu': [
        ['Công nợ phải thu', 'Số tiền khách hàng còn phải trả công ty, ghi trên tài khoản phải thu khách hàng (131 và tài khoản con).'],
        ['Bút toán', 'Một dòng ghi Nợ hoặc ghi Có vào sổ công nợ do một chứng từ sinh ra khi hạch toán.'],
        ['Ngày hạch toán', 'Ngày chứng từ được ghi sổ; là ngày dùng để xếp kỳ.'],
        ['Kỳ', 'Từ ngày đến hết Đến ngày của ô Thời gian.'],
        ['Dư Nợ / Dư Có', 'Số dư dương (khách còn nợ) ghi bên Nợ; số dư âm (khách trả thừa / ứng trước) ghi bên Có.'],
        ['Tài khoản con trực tiếp', 'Tài khoản cấp ngay dưới tài khoản đã chọn (131 → 1311, 1312, 1313), không lấy cấp sâu hơn.'],
        ['Nguyên tệ', 'Số tiền theo loại tiền gốc của bút toán (vd USD).'],
        ['Số quy đổi VNĐ', 'Số tiền bút toán quy ra VNĐ theo tỷ giá ghi trên bút toán.'],
        ['KH/NCC', 'Khách hàng hoặc nhà cung cấp — đối tượng công nợ ghi trên bút toán (cùng một danh mục).'],
        ['Chỉ tiêu', 'Cột số đã gom dùng để so với ô Số tiền: dư nợ / dư có đầu kỳ, phát sinh nợ / có, dư nợ / dư có cuối kỳ.'],
        ['Phạm vi dữ liệu', 'Phần sổ người dùng được xem theo mức quyền (Tổng công ty / Công ty).'],
    ],
    'quyen_truoc': [
        'Màn kiểm quyền "%s" (2 mức phạm vi). Không có quyền thì mục menu bị ẩn và mọi thao tác xem, In, Xuất Excel đều bị từ chối.' % QUYEN,
    ],
    'quyen_rows': [list(p) for p in PERMS],
    'ma_tran': [['Chức năng', 'Tổng công ty', 'Công ty', 'Không quyền']] + [[f, 'Có', 'Có', 'Không'] for f in FUNCS]
              + [['Bấm Mã KH/NCC sang Sổ chi tiết', 'Khi có thêm quyền Sổ chi tiết', 'Khi có thêm quyền Sổ chi tiết', 'Không']],
    'ma_tran_widths': [2.8, 1.1, 1.0, 1.1],
    'quyen_sau': [
        'Phạm vi áp cho mọi con số: dòng khách hàng, dòng Tổng, file Excel và bản in.',
        '"Hợp đồng do mình tạo" = bút toán có người tạo hợp đồng là người đang xem. "Công ty đang làm việc" = công ty người dùng đang chọn khi đăng nhập. Có nhiều vai trò khác mức thì áp mức lớn hơn.',
    ],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Điều kiện bắt buộc', [
            '– Phải chọn đủ Tài khoản và Thời gian mới tải số liệu, In, Xuất Excel; KH/NCC không bắt buộc.',
            '– Chưa đủ: bảng hiện lời nhắc; Tìm kiếm báo đỏ dưới ô; In / Xuất Excel báo "%s".' % MSG_THIEU,
            '– Đến ngày không được nhỏ hơn Từ ngày ("Đến ngày phải lớn hơn hoặc bằng Từ ngày.").'], ['Mọi chức năng']),
        ('BR-02', 'Quyền và phạm vi dữ liệu', [
            '– Tổng công ty: không giới hạn.',
            '– Công ty: bút toán ghi cho công ty đang làm việc HOẶC thuộc hợp đồng do mình tạo.',
            '– Không quyền: ẩn menu, từ chối mọi thao tác.'], ['Mọi chức năng']),
        ('BR-03', 'Tập bút toán và cách gom dòng', [
            '– Chỉ bút toán có gắn khách hàng, trên tài khoản đã chọn + tài khoản con trực tiếp, ngày hạch toán đến hết Đến ngày.',
            '– Loại tiền VNĐ: bút toán VNĐ; Ngoại tệ: bút toán khác VNĐ.',
            '– Gom theo khách hàng × loại tiền; bỏ dòng có dư đầu kỳ, phát sinh Nợ và phát sinh Có đều bằng 0.',
            '– Xếp theo Mã KH/NCC (dòng không có mã cuối cùng), rồi loại tiền.'], ['Xem bảng cân đối', 'In', 'Xuất Excel']),
        ('BR-04', 'Số dư của dòng', [
            '– Dư đầu kỳ = Nợ − Có trước Từ ngày; Phát sinh = Σ Nợ, Σ Có trong kỳ (không bù trừ); Dư cuối kỳ = đầu kỳ + Nợ − Có.',
            '– Số dư dương ghi cột Nợ, âm ghi cột Có (số tuyệt đối). Đầu kỳ tính cho mọi loại tiền, nhóm Nguyên tệ dùng số nguyên tệ.'], ['Xem bảng cân đối', 'In', 'Xuất Excel']),
        ('BR-05', 'Dòng Tổng', [
            '– Mỗi loại tiền 1 dòng, đứng đầu bảng, không đổi khi chuyển trang.',
            '– Dư đầu / cuối kỳ Nợ = cộng các dòng dư Nợ; Có = cộng các dòng dư Có (KHÔNG bù trừ giữa khách hàng). Vì vậy Tổng dư cuối Nợ − Tổng dư cuối Có mới bằng Tổng dư đầu (ròng) + Phát sinh Nợ − Phát sinh Có.'], ['Xem bảng cân đối', 'In', 'Xuất Excel']),
        ('BR-06', 'Ô Số tiền và Chỉ tiêu', [
            '– Số tiền từ / đến luôn lọc TỪNG bút toán theo số quy đổi VNĐ (cả bút toán đầu kỳ) trước khi gom.',
            '– Có chọn Chỉ tiêu: lọc thêm dòng đã gom có chỉ tiêu (số VNĐ có dấu, vd Dư có đầu kỳ = Có − Nợ) trong khoảng.',
            '– Nhập 0 hoặc để trống = không lọc; chọn Chỉ tiêu mà không nhập Số tiền: không đổi kết quả.'], ['Tìm kiếm và lọc']),
        ('BR-07', 'Lọc tổ chức và đối tượng', [
            '– Công ty (chỉ mức Tổng công ty), Phòng ban, Bộ phận: theo đơn vị ghi trên bút toán.',
            '– Nhân viên: theo người tạo hợp đồng của bút toán.',
            '– KH/NCC: theo khách hàng ghi trên bút toán; ô tìm nhanh: theo mã hoặc tên khách hàng của dòng.'], ['Tìm kiếm và lọc']),
        ('BR-08', 'Định dạng số', [
            '– Dạng 1,234,567.89, tối đa 2 chữ số lẻ; ô bằng 0 để trống.'], ['Xem bảng cân đối', 'In', 'Xuất Excel']),
        ('BR-09', 'Liên kết sang Sổ chi tiết', [
            '– Chỉ khi người dùng có thêm quyền "%s".' % QUYEN_SCT,
            '– Mở tab mới, điền sẵn Tài khoản, Khách hàng của dòng, Thời gian, Công ty, Phòng ban, Bộ phận, Nhân viên, Số tiền (bộ lọc ĐÃ ÁP) và Loại tiền theo loại tiền của dòng; tự tải số liệu. Ô tìm nhanh và Chỉ tiêu không truyền sang.'], ['Xem bảng cân đối']),
        ('BR-10', 'Ghi nhớ bộ lọc', [
            '– Mở lại màn trong 10 phút (tab mới / đường dẫn): giữ bộ lọc.',
            '– Chuyển sang màn khác trong ứng dụng, tải lại trang (F5) hoặc Làm mới: bộ lọc về mặc định.'], ['Tìm kiếm và lọc']),
        ('BR-11', 'In / Xuất Excel', [
            '– Lấy MỌI dòng theo bộ lọc ĐÃ ÁP (ô gõ dở chưa bấm Tìm kiếm không tính).',
            '– In tối đa 2.000 dòng; Excel không giới hạn, tải theo lượt 2.000 dòng.'], ['In', 'Xuất Excel']),
    ],
    'phan5': {
        'cau_dan': 'Các màn hình dưới đây dùng chung sổ công nợ / khung tính với báo cáo này, được mở từ báo cáo này, hoặc là chứng từ nguồn sinh bút toán được cộng vào số dư.',
        'rows': P5,
    },
}

UML = {
    'actor': 'Người dùng có quyền xem bảng cân đối',
    'mains': [('FR-01', 'Xem bảng cân đối', 'view'), ('FR-03', 'In báo cáo', 'io'), ('FR-04', 'Xuất Excel', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc', 'view')],
    'rieng': [('FR-03', 'In báo cáo', 'io', 'uc_in'), ('FR-04', 'Xuất Excel', 'io', 'uc_xuat')],
}


# ---------------------------------------------------------------- dựng tài liệu (chép màn mẫu compare/gen_srs.py)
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
        assert L.check_docx(OUT).get('ok'), 'check_docx lỗi (mục lục / font / cỡ chữ bảng)'
