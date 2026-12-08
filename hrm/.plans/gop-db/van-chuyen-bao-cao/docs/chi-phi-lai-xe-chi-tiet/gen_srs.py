# -*- coding: utf-8 -*-
"""SRS - Báo cáo chi tiết chi phí vận chuyển theo lái xe (form Danh mục quốc gia + quy tắc màn BÁO CÁO của skill srs-documenter).

Khuôn: chi-phi-lai-xe-tong-hop/gen_srs.py (cùng khung trang, chép từ hieu-qua-gop-xe) — hàm dựng ở _trp_docs.py (chép nguyên).
Nguồn (code HRM develop 08/12/2026, worktree .worktrees/develop):
  FE hrm-client/pages/transport/driver-cost-reports/detail/index.vue, components/{DriverCostReportPage, DriverCostSummary,
     DriverCostTable, DriverCostItemModal, DrillNum, InfoTip, format.js, api.js}, components/subsystem-menu/{transport, master-data}.js
  BE Modules/Finance/Http/Controllers/V1/{TransportReportController, DriverCostReportController},
     Services/DriverCostReport/{DriverCostReportService, DriverCostReportPrintService, TransportReportPrintService,
     TripAccountingQuery}, Services/Concerns/ResolvesReportPeriod;
     quyền: app/Support/Permissions/Catalog/warehouse.php (warehouse.bao_cao_van_chuyen.view, mức 3 Công ty / 4 Tổng công ty)
Ảnh: hdsd_shots/ (capture.js, dev-hrm 08/12/2026).
Chạy:  python gen_srs.py [--no-word]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _trp_docs as D  # noqa: E402
from _trp_docs import L, ui, UI6, UI6W, UI7, UI7W  # noqa: E402

TEN = 'Báo cáo chi tiết chi phí vận chuyển theo lái xe'
TEN_TH = 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN)
Q = 'Người dùng đã đăng nhập (mọi người dùng; quyền chỉ quyết định phạm vi dữ liệu)'
DK = '1. Người dùng đăng nhập thành công.\n2. Không cần quyền để mở màn; phạm vi dữ liệu theo BR-02.'
DK_DATA = DK + '\n3. Báo cáo đã tải xong theo bộ lọc đang chọn.'
NUM = ('- Số theo định dạng 1,234,567 (tối đa 2 chữ số lẻ); số âm có dấu "-".',)
ZERO_MONEY = '- Dòng TỔNG: số 0 in "0" (chữ nhạt); dòng lái xe và dòng chuyến: tiền bằng 0 để trống.'
ZERO_KM = '- Mọi dòng: số 0 in "0" (chữ nhạt).'
TXT_LEAF = '- Chỉ có ở dòng chuyến; dòng TỔNG và dòng lái xe để trống.'
POPUP = 'Cửa sổ %s được mở ngay trên màn báo cáo theo đường dẫn ở trên.'

# ---------------------------------------------------------------- nội dung ⓘ (nguyên văn giao diện, chụp 08/12/2026)
TIP = {
    'trang': 'MỤC ĐÍCH BÁO CÁO • Chi tiết chi phí vận chuyển và quãng đường của từng chuyến xe theo lái xe trong kỳ • Nguồn: bút toán của phiếu hạch toán chuyến xe chở hàng / chuyến xe khác • Kỳ lọc theo ngày hạch toán',
    'ky': 'Lọc theo NGÀY HẠCH TOÁN của phiếu hạch toán chuyến xe.',
    'congty': 'Công ty của lái xe trên bút toán hạch toán chuyến xe.',
    'ten': 'LÁI XE / PHIẾU HẠCH TOÁN • Mỗi nhóm là 1 lái xe; mỗi dòng con là 1 chuyến (1 phiếu hạch toán chuyến xe của lái xe đó) • Bấm mã phiếu / tên chuyến để mở màn tương ứng ở tab mới • Dòng TỔNG tính trên toàn bộ dữ liệu đã lọc, không theo trang',
    'time': 'THỜI GIAN • Ngày cập nhật phiếu hạch toán chuyến xe (…) • Kỳ báo cáo lọc theo NGÀY HẠCH TOÁN',
    'total': 'CỘNG • Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường • KHÔNG gồm Công tác phí (…)',
    'km_norm': 'KM ĐỊNH MỨC • Km của tuyến đường × 2 nếu chuyến 2 chiều • Chuyến xe khác không có tuyến: km nhập trên chuyến',
    'km_real': 'KM THỰC CHẠY • Km kết thúc − km bắt đầu nhập trên chuyến xe',
    'km_diff': 'CHÊNH LỆCH (KM) • KM thực chạy − KM định mức',
    'diff_pct': '% CHÊNH LỆCH • Chênh lệch ÷ KM định mức × 100 • Dòng lái xe / TỔNG tính trên tổng km, không cộng dồn %',
    'blk_trips': 'CHUYẾN XE • Mỗi chuyến là 1 phiếu hạch toán chuyến xe của 1 lái xe, có ngày hạch toán trong kỳ • Số nhỏ bên cạnh là tiền Cộng (không gồm Công tác phí) • Bấm vào con số để mở danh sách chuyến',
    'blk_costs': 'CHI PHÍ • Tiền hạch toán theo mã công việc: Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường • Cộng = Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường (không gồm Công tác phí, …) • Khoản không phát sinh thì không hiện',
    'blk_km': 'QUÃNG ĐƯỜNG • KM định mức = km của tuyến đường × 2 nếu chuyến 2 chiều • KM thực chạy = km kết thúc − km bắt đầu nhập trên chuyến xe • % chênh lệch = chênh lệch ÷ KM định mức × 100',
}

P5 = [
    ('Vận chuyển', 'Chuyến xe chở hàng (lập, kết thúc chuyến — nguồn km, tuyến đường, tải trọng / dòng xe tính cước, biển số, xe của chuyến)', 'Vận chuyển => Chuyến xe => Chuyến xe chở hàng'),
    ('Vận chuyển', 'Chuyến xe chở hàng chờ hạch toán (hạch toán chuyến: ghi bút toán Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường gắn lái xe — nguồn số của báo cáo)', 'Vận chuyển => Chuyến xe => Chuyến xe chở hàng chờ hạch toán'),
    ('Vận chuyển', 'Chuyến xe khác (lập, kết thúc chuyến)', 'Vận chuyển => Chuyến xe => Chuyến xe khác'),
    ('Vận chuyển', 'Chuyến xe khác chờ duyệt / chờ hạch toán (hạch toán chuyến xe khác — nguồn số của báo cáo)', 'Vận chuyển => Chuyến xe => Chuyến xe khác chờ duyệt; Chuyến xe khác chờ hạch toán'),
    ('Vận chuyển', 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe (cùng nguồn, cùng cách tính, cùng quyền; bấm tên lái xe mở báo cáo này)', 'Vận chuyển => Báo cáo vận chuyển => Báo cáo tổng hợp chi phí vận chuyển theo lái xe'),
    ('Vận chuyển', 'Báo cáo chi tiết hiệu quả gộp theo chuyến xe (cùng nguồn phiếu hạch toán, cùng quyền)', 'Vận chuyển => Báo cáo vận chuyển => Báo cáo chi tiết hiệu quả gộp theo chuyến xe'),
    ('Vận chuyển', 'Báo cáo hiệu quả gộp xe vận tải (cùng nguồn phiếu hạch toán, cùng quyền)', 'Vận chuyển => Báo cáo vận chuyển => Báo cáo hiệu quả gộp xe vận tải'),
    ('Danh mục dùng chung', 'Tải trọng xe (danh sách của ô lọc Tải trọng xe — chỉ mục đang hoạt động)', 'Danh mục dùng chung => Danh mục xe => Tải trọng xe'),
    ('Danh mục dùng chung', 'Dòng xe (danh sách của ô lọc Dòng xe — chỉ mục đang hoạt động)', 'Danh mục dùng chung => Danh mục xe => Dòng xe'),
    ('Danh mục dùng chung', 'Biển số xe (danh sách của ô lọc Biển số xe — chỉ mục đang hoạt động)', 'Danh mục dùng chung => Danh mục xe => Biển số xe'),
]

FR = []

# ================================================================ 2.1 Xem báo cáo
COT = [
    ['Tiêu đề trang', 'Label', 'Hiển thị', TEN, ['- Ở thanh trên cùng, kèm icon ⓘ (nội dung = mục đích báo cáo).']],
    ['Dòng kỳ của khối tổng hợp', 'Label', 'Hiển thị', 'Kỳ tháng mm/yyyy (theo ngày hạch toán)', [
        '- "Kỳ <nhãn kỳ> (theo ngày hạch toán)" + icon ⓘ mục đích báo cáo + "· N chuyến · M lái xe · Cộng X".',
        '- Nhãn kỳ: "tuần này", "tháng mm/yyyy", "năm yyyy", "từ dd/mm/yyyy đến dd/mm/yyyy".',
        '- Nút "Thu gọn" / "Mở rộng" ẩn / hiện các khối số bên dưới.',
        '- Icon ⓘ: "%s"' % TIP['trang']]],
    ['Khối Chuyến xe', 'Label', 'Read-only', 'Theo dữ liệu', [
        '- Góc phải: "Cộng <tổng tiền Cộng>".',
        '- Ô "Tất cả chuyến": số chuyến + chữ "chuyến".',
        '- Ô "Chuyến xe chở hàng", "Chuyến xe khác": số chuyến + tiền Cộng của nhóm; ẩn khi bằng 0.',
        '- Con số gạch chân bấm được → mở popup danh sách chuyến (mục 2.3); số 0 không bấm được.',
        '- Icon ⓘ: "%s"' % TIP['blk_trips']]],
    ['Khối Chi phí', 'Label', 'Read-only', 'Theo dữ liệu', [
        '- Góc phải: "<k> khoản" = số khoản chi phí có phát sinh.',
        '- Mỗi ô 1 khoản: Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường; khoản bằng 0 không hiện; cả 5 khoản bằng 0 thì ẩn cả khối. Không bấm được.',
        '- Icon ⓘ: "%s"' % TIP['blk_costs']]],
    ['Khối Quãng đường', 'Label', 'Read-only', 'Theo dữ liệu', [
        '- Ô KM định mức, KM thực chạy (đơn vị km); ô Chênh lệch (km), % Chênh lệch chỉ hiện khi khác 0.', '- Icon ⓘ: "%s"' % TIP['blk_km']]],
    ['Bảng báo cáo', 'Table/Grid', 'Read-only', 'Theo dữ liệu', [
        '- Bảng cây 2 cấp: dòng TỔNG → dòng lái xe (1, 2, 3…) → dòng chuyến (1.1, 1.2…; mỗi dòng 1 phiếu hạch toán của lái xe đó).',
        '- 19 cột (mỗi cột mô tả ở 1 dòng bên dưới): STT, Lái xe / Phiếu hạch toán, Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch.',
        '- Tiêu đề bảng dính khi cuộn; bảng rộng hơn màn hình thì có thanh cuộn ngang.',
        '- Không có dữ liệu: "Không có chuyến xe nào khớp bộ lọc."',
        '- Đang tải lại: bảng mờ đi, giữ số liệu cũ đến khi có kết quả mới.']],
    ['Ô chọn cấp bung (tiêu đề cột Lái xe / Phiếu hạch toán)', 'Dropdown', 'Enable', '"Đến từng chuyến xe"', [
        '- 2 lựa chọn: "Chỉ lái xe" (gập mọi lái xe, chỉ còn dòng lái xe) / "Đến từng chuyến xe" (mở sẵn mọi lái xe đến dòng chuyến).',
        '- Không xoá trống được; không tải lại dữ liệu; không ảnh hưởng In / Xuất Excel.']],
    ['Dòng TỔNG', 'Table/Grid', 'Read-only', 'Theo dữ liệu', [
        '- Dòng đầu bảng, nền cam; cột STT ghi "TỔNG", cột tên ghi "LÁI XE / PHIẾU HẠCH TOÁN" kèm icon ⓘ.',
        '- Cộng TOÀN BỘ chuyến theo bộ lọc, không theo trang; các cột chữ để trống.', '- Icon ⓘ: "%s"' % TIP['ten']]],
    ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Dòng lái xe: 1, 2, 3… liên tục qua các trang (trang 2 bắt đầu từ 11 khi 10 lái xe/trang).', '- Dòng chuyến: <STT lái xe>.<thứ tự chuyến> (1.1, 1.2…).']],
    ['Cột Lái xe / Phiếu hạch toán', 'Table/Grid', 'Read-only', 'Hiển thị', [
        '- Dòng lái xe: nút mũi tên mở / gập các chuyến + họ tên lái xe (chữ đậm, KHÔNG phải liên kết) + mã nhân viên (chữ nhỏ). Không tìm được tên: "Nhân viên #<số>".',
        '- Dòng chuyến: mã phiếu hạch toán dạng liên kết; bấm → mở chi tiết phiếu hạch toán chuyến xe (chở hàng hoặc khác, theo loại phiếu) ở tab mới.']],
    ['Cột Số chuyến', 'Table/Grid', 'Read-only', 'Hiển thị', [
        '- Dòng lái xe: số chuyến gạch chân + chữ "chuyến"; dòng TỔNG: số gạch chân; dòng chuyến: để trống.',
        '- Bấm → popup danh sách chuyến của đúng dòng đó (mục 2.3). Số 0 không bấm được.']],
    ['Cột Thời gian', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', ['- Ngày cập nhật phiếu hạch toán (kỳ báo cáo vẫn lọc theo ngày hạch toán).', TXT_LEAF, '- Icon ⓘ: "%s"' % TIP['time']]],
    ['Cột Tải trọng tính cước', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tải trọng ghi trên chuyến xe.', TXT_LEAF]],
    ['Cột Dòng xe tính cước', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Dòng xe ghi trên chuyến xe.', TXT_LEAF]],
    ['Cột Xe chạy thực tế', 'Table/Grid', 'Read-only', 'Hiển thị', ['- "<Biển số> - <tải trọng> - <dòng xe>" của xe chạy thực tế; chuyến không gắn xe thì để trống.', TXT_LEAF]],
    ['Cột Chuyến xe', 'Table/Grid', 'Read-only', 'Liên kết', ['- Tên chuyến xe; bấm → mở chi tiết chuyến xe (chở hàng hoặc khác) ở tab mới.', TXT_LEAF]],
    ['Cột Tuyến đường', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên tuyến; chuyến xe khác không có tuyến: "<điểm đi> - <điểm đến>".', TXT_LEAF]],
    ['Cột Công lái xe', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng tiền bút toán Công lái xe.', *NUM, ZERO_MONEY]],
    ['Cột Xăng xe', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng tiền bút toán Xăng xe.', *NUM, ZERO_MONEY]],
    ['Cột Chi phí khác', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng tiền bút toán Chi phí khác.', *NUM, ZERO_MONEY]],
    ['Cột Công tác phí', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng tiền bút toán Công tác phí (chỉ để xem, không cộng vào cột Cộng).', *NUM, ZERO_MONEY]],
    ['Cột Vé cầu đường', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tổng tiền bút toán Vé cầu đường.', *NUM, ZERO_MONEY]],
    ['Cột Cộng', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường.', *NUM, ZERO_MONEY, '- Icon ⓘ: "%s"' % TIP['total']]],
    ['Cột KM định mức', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Km định mức của chuyến; dòng lái xe / TỔNG = cộng các chuyến.', *NUM, ZERO_KM, '- Icon ⓘ: "%s"' % TIP['km_norm']]],
    ['Cột KM thực chạy', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Km thực chạy của chuyến (có thể rất lớn / âm khi km trên chuyến nhập sai); dòng lái xe / TỔNG = cộng.', *NUM, ZERO_KM, '- Icon ⓘ: "%s"' % TIP['km_real']]],
    ['Cột Chênh lệch (KM)', 'Table/Grid', 'Read-only', 'Hiển thị', ['- KM thực chạy − KM định mức.', *NUM, ZERO_KM, '- Icon ⓘ: "%s"' % TIP['km_diff']]],
    ['Cột % Chênh lệch', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Chênh lệch ÷ KM định mức × 100, kèm dấu %; KM định mức = 0 thì để trống.', '- Icon ⓘ: "%s"' % TIP['diff_pct']]],
    ['Chân bảng', 'Label', 'Hiển thị', 'Theo dữ liệu', ['- "Hiển thị a–b / N lái xe": phân trang theo LÁI XE (mỗi lái xe kèm đủ các chuyến của mình).']],
    ['Ô Số dòng/trang', 'Dropdown', 'Enable', '10', ['- Lựa chọn 10, 20, 50, 100 lái xe / trang; đổi → về trang 1.']],
    ['Phân trang', 'Button', 'Enable', 'Trang 1', ['- «, ‹, số trang, ›, »; giữ bộ lọc, dòng TỔNG và khối tổng hợp.']],
    ['Nút Cấu hình cột hiển thị', 'Button', 'Enable', 'Hiển thị', ['- Biểu tượng cột, đầu cụm nút; mở cửa sổ Tuỳ chỉnh cột (mục 2.6).']],
    ['Nút In báo cáo', 'Button', 'Enable', 'Hiển thị', ['- Mở cửa sổ "In báo cáo" (mục 2.4).', '- Báo cáo chưa tải xong: "Báo cáo chưa tải xong, vui lòng thử lại."']],
    ['Nút Xuất Excel', 'Button', 'Enable', 'Hiển thị', ['- Tải ngay file Excel (mục 2.5), không qua cửa sổ chọn.', '- Báo cáo chưa tải xong: "Báo cáo chưa tải xong, vui lòng thử lại."']],
]

DATA_MAIN = [
    ('Tập dữ liệu / thời điểm số liệu', 'Bút toán của phiếu hạch toán chuyến xe chở hàng và phiếu hạch toán chuyến xe khác, có GẮN NHÂN VIÊN (lái xe), thuộc 1 trong 5 mã công việc Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, có ngày hạch toán trong kỳ, trong phạm vi quyền (BR-02), thoả các ô lọc. Mỗi "chuyến" = 1 phiếu hạch toán × 1 lái xe (phiếu có 2 lái xe ra 2 chuyến, mỗi lái xe 1 chuyến). Số liệu đọc tại thời điểm tải (không lưu sẵn).', TIP['trang']),
    ('Dòng lái xe', 'Nhân viên gắn trên bút toán; hiện họ tên + mã nhân viên. Xếp theo họ tên A → Z (cùng tên thì theo thứ tự tạo nhân viên). Bút toán không gắn nhân viên không lên báo cáo. Các cột số = cộng các chuyến của lái xe.', TIP['ten']),
    ('Dòng chuyến', '1 phiếu hạch toán của lái xe. Trong 1 lái xe, chuyến xếp theo ngày hạch toán cũ → mới, cùng ngày thì theo mã phiếu.', TIP['ten']),
    ('Số chuyến', 'Đếm số phiếu hạch toán có bút toán của lái xe trong kỳ (dòng chuyến để trống).', '—'),
    ('Thời gian', 'Ngày cập nhật gần nhất của phiếu hạch toán (khác ngày hạch toán dùng để lọc kỳ).', TIP['time']),
    ('Tải trọng tính cước, Dòng xe tính cước, Chuyến xe, Tuyến đường', 'Lấy từ chuyến xe của phiếu hạch toán. Chuyến xe khác không có tuyến: "<điểm đi> - <điểm đến>".', '—'),
    ('Xe chạy thực tế', 'Biển số - tải trọng - dòng xe của XE gắn trên chuyến (có thể khác tải trọng / dòng xe tính cước).', '—'),
    ('Công lái xe / Xăng xe / Chi phí khác / Công tác phí / Vé cầu đường', 'Cộng số tiền (quy đổi VND) các bút toán của lái xe trên phiếu theo đúng mã công việc tương ứng.', TIP['blk_costs']),
    ('Cộng', 'Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường; KHÔNG cộng Công tác phí.', TIP['total']),
    ('KM định mức', 'Mỗi chuyến: km của tuyến đường × 2 nếu chuyến 2 chiều (× 1 nếu 1 chiều); chuyến xe khác không có tuyến thì lấy km nhập trên chuyến.', TIP['km_norm']),
    ('KM thực chạy', 'Mỗi chuyến: km kết thúc − km bắt đầu nhập trên chuyến xe.', TIP['km_real']),
    ('Chênh lệch (KM)', 'KM thực chạy − KM định mức.', TIP['km_diff']),
    ('% Chênh lệch', 'Chênh lệch ÷ KM định mức × 100, làm tròn 2 chữ số lẻ; dòng lái xe / TỔNG tính trên TỔNG km của dòng (không cộng dồn %). KM định mức = 0 thì để trống.', TIP['diff_pct']),
    ('Khối Chuyến xe', 'Tất cả chuyến = số chuyến của báo cáo; Chuyến xe chở hàng / Chuyến xe khác = theo loại phiếu hạch toán, kèm tiền Cộng của nhóm.', TIP['blk_trips']),
    ('Khối Chi phí, Quãng đường', 'Bằng đúng các cột tương ứng ở dòng TỔNG.', TIP['blk_costs']),
    ('Ràng buộc khớp số', '- Dòng lái xe = cộng các dòng chuyến của lái xe; dòng TỔNG = cộng các dòng lái xe ở mọi trang (riêng %% Chênh lệch tính lại trên tổng km).\n- Số chuyến dòng lái xe = số dòng chuyến của lái xe đó.\n- Cộng = Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường ở mọi dòng.\n- Dòng TỔNG khớp dòng lái xe tương ứng của %s khi lọc đúng lái xe đó, cùng kỳ (khi không dùng các ô lọc chỉ có ở báo cáo này).' % TEN_TH, '—'),
    ('Lưu ý km', 'Phiếu hạch toán có 2 lái xe thì km của chuyến được tính cho CẢ 2 lái xe (phiếu hiện ở cả 2 nhóm), nên KM ở dòng TỔNG có thể lớn hơn tổng km thực của các chuyến.', '—'),
    ('Chân bảng "Hiển thị a–b / N lái xe"', 'N = số lái xe có chuyến theo bộ lọc.', '—'),
]

POPUP_MAIN = [
    ('Ô số ở khối Chuyến xe (Tất cả chuyến / Chuyến xe chở hàng / Chuyến xe khác)', 'Danh sách chuyến (mục 2.3)', 'Những chuyến nào tạo nên con số', 'Chuyến theo bộ lọc màn chính, thu theo loại chuyến'),
    ('Số chuyến ở dòng TỔNG', 'Danh sách chuyến — "Tất cả chuyến xe"', 'Xem toàn bộ chuyến của báo cáo', 'Mọi chuyến theo bộ lọc'),
    ('Số chuyến ở dòng lái xe', 'Danh sách chuyến — "<tên lái xe> - <mã>"', 'Chuyến của 1 lái xe', 'Chuyến của lái xe đó theo bộ lọc'),
    ('Mã phiếu hạch toán / tên chuyến xe ở dòng chuyến', 'Không phải popup — mở chi tiết phiếu hạch toán / chuyến xe ở tab mới', 'Xem chứng từ gốc của chuyến', '1 phiếu / 1 chuyến'),
    ('Ô tiền, km (mọi cột số), khối Chi phí, Quãng đường', 'Không bấm được', '—', '—'),
]

FR.append({
    'ten': 'Xem báo cáo chi tiết chi phí vận chuyển theo lái xe',
    'qtc': 'Màn Báo cáo, Phân trang, Định dạng số.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem báo cáo chi tiết chi phí vận chuyển theo lái xe'],
        ['Mô tả', 'Hiển thị chi phí vận chuyển theo lái xe và chi tiết đến từng chuyến (phiếu hạch toán) trong kỳ: thông tin chuyến, 5 khoản chi phí, tiền Cộng, km định mức / thực chạy / chênh lệch; khối tổng hợp đầu trang. Màn chỉ đọc.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn theo đường dẫn menu, hoặc bấm tên lái xe ở %s (mở ở tab mới).\n2. Hệ thống tải ngay báo cáo: mở từ menu thì kỳ mặc định "Tháng này"; mở từ báo cáo tổng hợp thì lấy sẵn Kỳ (cả khoảng ngày Tuỳ chọn), Công ty và Nhân viên được truyền sang. Hiện khối tổng hợp, dòng TỔNG, trang 1 gồm 10 lái xe, mỗi lái xe mở sẵn các chuyến.\n3. Người dùng đọc số, đổi cấp bung / mở gập từng lái xe, đổi bộ lọc (mục 2.2), bấm số chuyến xem danh sách (mục 2.3) hoặc bấm mã phiếu / tên chuyến mở chứng từ gốc.' % TEN_TH],
        ['Dòng sự kiện phụ', '• Không có chuyến: khối tổng hợp hiện số 0, bảng "Không có chuyến xe nào khớp bộ lọc."\n• Lỗi tải: báo lỗi, giữ số liệu đang hiện (không xoá trắng màn); thông báo mặc định "Không tải được báo cáo. Vui lòng thử lại."\n• Đổi bộ lọc liên tục: chỉ kết quả của lần lọc mới nhất được hiển thị.\n• Chuyển trang / đổi số dòng: dòng TỔNG và khối tổng hợp không đổi.\n• Phiên đăng nhập hết hạn: hệ thống báo và đưa về màn đăng nhập (quy tắc chung).'],
        ['Yêu cầu đặc biệt', 'Môi trường thử nghiệm 08/12/2026: kỳ "Năm nay" (1.802 chuyến, 14 lái xe) hiện số dưới 1 giây sau khi chọn kỳ.'],
    ],
    'anh': [('01_open', 'Màn Báo cáo chi tiết chi phí vận chuyển theo lái xe lúc mới mở (kỳ Tháng này)'),
            ('03_report', 'Kỳ Năm nay, lọc Nhân viên Nguyễn Văn Tế: dòng lái xe và các dòng chuyến (cấp "Đến từng chuyến xe")'),
            ('03d_level1', 'Kỳ Năm nay, cấp bung "Chỉ lái xe": mỗi lái xe 1 dòng'),
            ('04_tip', 'Icon ⓘ ở tiêu đề cột giải thích cách lấy số (cột Thời gian)'),
            ('06_link', 'Mở từ báo cáo tổng hợp (bấm tên lái xe): báo cáo chi tiết lọc sẵn lái xe, cùng kỳ')],
    'ui': ui(UI6, COT),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Không kiểm quyền vào màn; đọc phạm vi của người dùng (BR-02) để mở / khoá ô Công ty.\nAfter:\n– Lấy bộ lọc truyền sang (nếu mở từ báo cáo tổng hợp), nếu không thì kỳ "Tháng này"; tải báo cáo 10 lái xe / trang, cấp "Đến từng chuyến xe"; nạp cấu hình cột đã lưu của người dùng.'],
        ['Đổi ô lọc / bấm Tìm kiếm', 'Change / Click', 'Xem mục 2.2.'],
        ['Đổi ô chọn cấp bung', 'Change', 'After:\n– "Chỉ lái xe": gập mọi lái xe; "Đến từng chuyến xe": mở mọi lái xe. Không tải lại dữ liệu.'],
        ['Bấm mũi tên ở dòng lái xe', 'Click', 'After:\n– Mở / gập các dòng chuyến của riêng lái xe đó.'],
        ['Chuyển trang / đổi Số dòng/trang', 'Click / Change', 'After:\n– Tải trang lái xe mới, giữ bộ lọc, dòng TỔNG, khối tổng hợp; đổi số dòng thì về trang 1.'],
        ['Bấm con số gạch chân (khối Chuyến xe / cột Số chuyến)', 'Click', 'After:\n– Mở popup danh sách chuyến của đúng ô số (mục 2.3).'],
        ['Bấm mã phiếu hạch toán / tên chuyến xe', 'Click', 'After:\n– Mở chi tiết phiếu hạch toán / chuyến xe tương ứng (chở hàng hoặc khác) ở tab mới.'],
        ['Bấm Thu gọn / Mở rộng', 'Click', 'After:\n– Ẩn / hiện các khối số của khối tổng hợp.'],
        ['Rê chuột vào icon ⓘ', 'Hover', 'After:\n– Hiện chú thích cách tính (nội dung ở bảng 2.1.5).'],
    ],
    'them': [
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Bảng dưới mô tả cách hệ thống tính từng chỉ tiêu, từng cột số liệu và nội dung icon ⓘ (nguyên văn trên giao diện).'),
            ('data', DATA_MAIN)]),
        ('Danh sách popup mở từ số liệu', [('popup', POPUP_MAIN)]),
    ],
})

# ================================================================ 2.2 Tìm kiếm và lọc
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tìm kiếm và lọc báo cáo'],
        ['Mô tả', 'Chọn kỳ báo cáo (kỳ có sẵn hoặc khoảng ngày tuỳ chọn), thu hẹp theo Công ty, Nhân viên (lái xe), mã phiếu hạch toán, tải trọng xe, dòng xe, tuyến đường, biển số xe.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn %s.' % TEN],
        ['Dòng sự kiện chính', '1. Người dùng chọn Kỳ, Công ty, Nhân viên, Tải trọng xe, Dòng xe, Tuyến đường, Biển số xe → hệ thống tải lại báo cáo ngay khi đổi một ô (không cần bấm Tìm kiếm), về trang 1.\n2. Ô Phiếu hạch toán: gõ mã (hoặc một phần mã) rồi bấm Enter hoặc Tìm kiếm thì mới lọc.\n3. Chọn Kỳ "Tuỳ chọn": hiện thêm ô Thời gian (Từ ngày → Đến ngày); chọn đủ 2 ngày thì báo cáo tự tải.'],
        ['Dòng sự kiện phụ', '• Kỳ "Tuỳ chọn" chưa đủ 2 ngày mà bấm Tìm kiếm → "Chọn đủ ngày bắt đầu và ngày kết thúc của kỳ Tuỳ chọn.", không tải.\n• Đến ngày nhỏ hơn Từ ngày → "Ngày kết thúc phải sau hoặc bằng ngày bắt đầu".\n• Đổi Kỳ khỏi "Tuỳ chọn" → ô Thời gian biến mất, khoảng ngày bị xoá.\n• Đổi Công ty → ô Nhân viên bị xoá trống, danh sách nhân viên nạp lại theo công ty mới.\n• Bấm Xóa lọc → mọi ô về mặc định (Kỳ "Tháng này"; người không có quyền mức Tổng công ty giữ công ty bị khoá), tải lại.\n• Bấm "Ẩn tìm kiếm nâng cao" → thu gọn khu vực ô lọc (nút đổi thành "Tìm kiếm nâng cao"); bấm lại để mở.\n• Bấm "Cài đặt bộ lọc" → chọn ô lọc hiển thị và thứ tự (quy tắc chung).'],
    ],
    'anh': [('07_filter_doc', 'Lọc Phiếu hạch toán "TPV_HTCXCH_01512" (bấm Enter) — kỳ Năm nay còn 1 chuyến'),
            ('07b_filter_payload', 'Lọc Tải trọng xe "1.21 tấn" — kỳ Năm nay còn 112 chuyến, 6 lái xe'),
            ('08_custom', 'Kỳ Tuỳ chọn: hiện ô Thời gian; bấm Tìm kiếm khi chưa chọn ngày'),
            ('08d_filter_setting', 'Cửa sổ Cài đặt bộ lọc')],
    'ui': ui(UI7, [
        ['Tiêu đề khu vực lọc', 'Label', 'Hiển thị', '–', '–', ['- "Bộ lọc báo cáo chi tiết chi phí vận chuyển theo lái xe" + icon ⓘ "MỤC ĐÍCH BÁO CÁO" (nội dung như tiêu đề trang).']],
        ['Ô Kỳ', 'Dropdown', 'Enable', 'Tuần này, Tháng này, Tháng trước, Năm nay, Tuỳ chọn', 'Tháng này', ['- Không xoá trống được.', '- Icon ⓘ: "%s"' % TIP['ky'], '- Tuần tính từ thứ Hai đến Chủ nhật; Năm nay = 01/01 → 31/12 năm hiện tại.']],
        ['Ô Thời gian', 'Datepicker', 'Enable / Ẩn', 'dd/mm/yyyy', 'Trống', ['- Chỉ hiện khi Kỳ = Tuỳ chọn, ngay sau ô Kỳ; 1 ô gồm Từ ngày → Đến ngày, tính cả 2 đầu.', '- Phải chọn đủ 2 ngày; Đến ngày ≥ Từ ngày.']],
        ['Ô Công ty', 'Dropdown', 'Enable / Disable', 'Công ty đang hoạt động', 'Trống (tất cả)', ['- Quyền mức Tổng công ty: chọn được mọi công ty, để trống = tất cả, có nút × xoá.', '- Mức khác: ô khoá ở công ty đang làm việc của người xem, không xoá được.', '- Lọc theo công ty của lái xe trên bút toán; icon ⓘ: "%s"' % TIP['congty']]],
        ['Ô Nhân viên', 'Dropdown', 'Enable', 'Mã - Họ tên mọi nhân viên của công ty đang chọn (để trống Công ty: mọi nhân viên)', 'Trống', ['- Gõ để tìm; nút × xoá.', '- Giữ bút toán gắn đúng nhân viên đã chọn (lái xe).']],
        ['Ô Phiếu hạch toán', 'Textbox', 'Enable', 'Chữ tự do', 'Trống', ['- Gợi ý "Mã phiếu hạch toán chuyến xe"; nút × xoá.', '- Tìm theo mã phiếu hạch toán CHỨA chuỗi đã gõ (không phân biệt hoa thường).', '- Chỉ lọc khi bấm Enter hoặc Tìm kiếm.']],
        ['Ô Tải trọng xe', 'Dropdown', 'Enable', 'Danh mục Tải trọng xe đang hoạt động', 'Trống', ['- Giữ chuyến có tải trọng tính cước ghi trên chuyến = mục đã chọn; nút × xoá.']],
        ['Ô Dòng xe', 'Dropdown', 'Enable', 'Danh mục Dòng xe đang hoạt động', 'Trống', ['- Giữ chuyến có dòng xe tính cước ghi trên chuyến = mục đã chọn; nút × xoá.']],
        ['Ô Tuyến đường', 'Dropdown', 'Enable', 'Danh mục tuyến đường đang hoạt động', 'Trống', ['- Gõ để tìm; giữ chuyến có tuyến đường = mục đã chọn (chuyến xe khác không có tuyến bị loại); nút × xoá.']],
        ['Ô Biển số xe', 'Dropdown', 'Enable', 'Danh mục Biển số xe đang hoạt động', 'Trống', ['- Giữ chuyến có biển số GHI TRÊN CHUYẾN = mục đã chọn (không xét biển số của xe chạy thực tế); nút × xoá.']],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', ['- Tải lại báo cáo theo các ô đang chọn (kể cả ô Phiếu hạch toán), về trang 1.']],
        ['Nút Xóa lọc', 'Button', 'Enable', '–', '–', ['- Mọi ô về mặc định và tải lại.']],
        ['Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', ['- Mở cửa sổ "Cài đặt bộ lọc": tích chọn ô lọc hiển thị, kéo để đổi thứ tự; nút Lưu / Khôi phục mặc định / Đóng; lưu theo từng màn hình (quy tắc chung).']],
        ['Nút Ẩn tìm kiếm nâng cao / Tìm kiếm nâng cao', 'Button', 'Enable', '–', '–', ['- Thu gọn / mở lại khu vực ô lọc; báo cáo giữ nguyên.']],
    ]),
    'ui_widths': UI7W,
    'events': [
        ['Đổi Kỳ / Công ty / Nhân viên / Tải trọng xe / Dòng xe / Tuyến đường / Biển số xe', 'Change', 'After:\n– Tải lại báo cáo từ trang 1 (Kỳ Tuỳ chọn chưa đủ 2 ngày thì chưa tải).\n– Đổi Công ty: xoá ô Nhân viên, nạp lại danh sách nhân viên.'],
        ['Gõ ô Phiếu hạch toán', 'Keypress', 'After:\n– Chưa lọc; bấm Enter thì tải lại báo cáo từ trang 1.'],
        ['Bấm Tìm kiếm', 'Click', 'Before:\n– Kỳ Tuỳ chọn chưa đủ ngày → "Chọn đủ ngày bắt đầu và ngày kết thúc của kỳ Tuỳ chọn.", dừng.\nAfter:\n– Tải lại báo cáo từ trang 1.'],
        ['Bấm Xóa lọc', 'Click', 'After:\n– Mọi ô về mặc định, tải lại báo cáo.'],
        ['Bấm Cài đặt bộ lọc / Ẩn tìm kiếm nâng cao', 'Click', 'After:\n– Mở cửa sổ cài đặt / thu gọn – mở khu vực lọc.'],
    ],
    'them': [
        ('Mở từ báo cáo tổng hợp', [
            ('bullet', 'Bấm tên lái xe ở %s mở màn này ở tab mới, lấy sẵn Kỳ (cả khoảng ngày Tuỳ chọn), Công ty và Nhân viên của báo cáo tổng hợp; các ô lọc khác để trống.' % TEN_TH),
            ('bullet', 'Sau khi mở, người dùng đổi bộ lọc bình thường; Xóa lọc đưa mọi ô về mặc định.'),
        ]),
    ],
})

# ================================================================ 2.3 Popup danh sách chuyến
POP_COLS = [
    ['Tiêu đề popup', 'Label', 'Hiển thị', 'Theo ô số đã bấm', ['- "Tất cả chuyến xe" / "Chuyến xe chở hàng" / "Chuyến xe khác" / "<tên lái xe> - <mã>".', '- Dòng phụ: "N chuyến · Cộng: X · Kỳ <nhãn kỳ>".', '- Nút phóng to và × góc phải.']],
    ['Ô tìm "Lái xe / phiếu / chuyến / tuyến / xe"', 'Textbox', 'Enable', 'Trống', ['- Lọc ngay khi gõ theo tên / mã lái xe, mã phiếu hạch toán, tên chuyến xe, tuyến đường, xe chạy thực tế; không phân biệt hoa thường / có dấu; nút × xoá.']],
    ['Ô Lái xe', 'Dropdown', 'Enable / Ẩn', 'Trống ("Chọn lái xe")', ['- Các lái xe có trong danh sách; ẩn khi popup mở từ 1 dòng lái xe.']],
    ['Ô Loại chuyến', 'Dropdown', 'Enable / Ẩn', 'Trống ("Chọn loại chuyến")', ['- Chuyến xe chở hàng / Chuyến xe khác; ẩn khi popup mở từ ô theo loại chuyến.']],
    ['Nút Tìm kiếm / Làm mới', 'Button', 'Enable', '–', ['- Tìm kiếm: áp ô tìm, về trang 1. Làm mới: xoá ô tìm và các ô lọc của popup.']],
    ['Bộ đếm', 'Label', 'Hiển thị', '"n / N chuyến"', ['- n = số dòng sau lọc trong popup, N = tổng dòng của ô số.']],
    ['Bảng', 'Table/Grid', 'Read-only', 'Theo dữ liệu', ['- 12 cột: STT, Lái xe, Thời gian, Phiếu hạch toán, Chuyến xe, Tuyến đường, Xe chạy thực tế, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch.', '- Bấm tiêu đề cột (có mũi tên) để sắp xếp tăng / giảm; số so số, ngày so ngày; ô trống xuống cuối.', '- Cộng bằng 0 để trống; không có dòng: "Không có chuyến xe nào khớp bộ lọc."']],
    ['Cột Lái xe', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Họ tên, dưới là mã nhân viên.']],
    ['Cột Thời gian', 'Table/Grid', 'Read-only', 'dd/mm/yyyy', ['- Ngày cập nhật phiếu hạch toán (kỳ vẫn lọc theo ngày hạch toán).']],
    ['Cột Phiếu hạch toán / Chuyến xe', 'Table/Grid', 'Read-only', 'Liên kết', ['- Bấm → mở chi tiết phiếu hạch toán / chuyến xe ở tab mới.']],
    ['Cột Tuyến đường', 'Table/Grid', 'Read-only', 'Hiển thị', ['- Tên tuyến; chuyến xe khác không có tuyến: "<điểm đi> - <điểm đến>".']],
    ['Cột Xe chạy thực tế', 'Table/Grid', 'Read-only', 'Hiển thị', ['- "<Biển số> - <tải trọng> - <dòng xe>" của xe chạy thực tế.']],
    ['Phân trang', 'Button', 'Enable', '20 dòng/trang', ['- Lựa chọn 20, 50, 100; "Hiển thị a–b / n chuyến".']],
    ['Nút In danh sách', 'Button', 'Enable', '–', ['- Mở cửa sổ "In danh sách" chọn cột (các cột đang hiện), bấm In → xem trước bản in "DANH SÁCH CHUYẾN XE THEO LÁI XE" theo ô số + ô lọc của popup.']],
    ['Nút Xuất Excel danh sách', 'Button', 'Enable', '–', ['- Tải ngay file danh_sach_chuyen_xe_theo_lai_xe_yyyymmdd.xlsx gồm đủ 19 cột chi tiết (kể cả 5 khoản chi phí, loại chuyến, tải trọng, dòng xe) theo ô số + ô lọc của popup.']],
    ['Nút Đóng', 'Button', 'Enable', '–', ['- Đóng popup; mở lại thì sạch lọc / sắp xếp.']],
]
FR.append({
    'ten': 'Xem danh sách chuyến xe', 'uc': 'uc_danhsach',
    'qtc': 'Popup, Định dạng số.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem danh sách chuyến xe tạo nên con số'],
        ['Mô tả', 'Popup liệt kê từng chuyến (phiếu hạch toán × lái xe) của ô số đã bấm, lọc / sắp xếp / in / xuất Excel tại chỗ.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA + '\n4. Ô số bấm vào lớn hơn 0.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm con số gạch chân (khối Chuyến xe hoặc cột Số chuyến ở dòng TỔNG / dòng lái xe).\n2. Hệ thống mở popup, tải đủ mọi chuyến của ô số theo bộ lọc màn chính.\n3. Người dùng tìm, lọc, sắp xếp, chuyển trang; bấm In danh sách / Xuất Excel danh sách / Đóng.'],
        ['Dòng sự kiện phụ', '• Đang tải: dòng phụ "Đang tải…".\n• Lỗi tải: báo lỗi, popup giữ nguyên.\n• Chọn cột in bỏ hết: "Vui lòng chọn ít nhất 1 cột để in".'],
    ],
    'menu_them': ' => Bấm số chuyến {icon:lnk_sochuyen}',
    'ghi_chu_layout': POPUP % 'danh sách chuyến',
    'anh': [('05_drill', 'Popup danh sách chuyến của 1 lái xe (bấm số 19 ở dòng Nguyễn Văn Tế)'),
            ('05e_drill_print', 'Xem trước bản in danh sách chuyến của 1 lái xe')],
    'ui': ui(UI6, POP_COLS),
    'ui_widths': UI6W,
    'events': [
        ['Bấm con số', 'Click', 'After:\n– Mở popup, tải đủ chuyến của ô số (bộ lọc màn chính + phạm vi ô số).'],
        ['Gõ ô tìm / chọn ô lọc', 'Keypress / Change', 'After:\n– Lọc ngay trong popup, về trang 1; bộ đếm cập nhật.'],
        ['Bấm Làm mới', 'Click', 'After:\n– Bỏ ô tìm, ô lọc; hiện lại đủ N chuyến.'],
        ['Bấm tiêu đề cột', 'Click', 'After:\n– Sắp xếp tăng → giảm theo cột.'],
        ['Bấm In danh sách', 'Click', 'After:\n– Mở cửa sổ chọn cột; bấm In → cửa sổ xem trước bản in.'],
        ['Bấm Xuất Excel danh sách', 'Click', 'After:\n– Tải file Excel ngay.'],
        ['Bấm Đóng / ×', 'Click', 'After:\n– Đóng popup.'],
    ],
    'them': [
        ('Mục đích thiết kế popup', [
            ('bullet', 'Gom các chuyến của một con số vào một danh sách phẳng để tìm / sắp xếp / in / xuất Excel riêng, không phải cuộn bảng cây.'),
            ('bullet', 'Là popup để giữ nguyên báo cáo, bộ lọc và trang đang xem.'),
            ('bullet', 'Ràng buộc khớp số: số dòng popup = con số đã bấm; Cộng ở dòng phụ = cột Cộng ở dòng tương ứng của báo cáo.'),
        ]),
        ('Các biến thể theo con số bấm', [('variant', [
            ('Tất cả chuyến / số chuyến dòng TỔNG', 'Mọi chuyến theo bộ lọc', 'Tất cả chuyến xe', 'Hiện cả 2 ô lọc'),
            ('Chuyến xe chở hàng / Chuyến xe khác', 'Chuyến của loại đó', 'Chuyến xe chở hàng / Chuyến xe khác', 'Ẩn ô Loại chuyến'),
            ('Số chuyến dòng lái xe', 'Chuyến của lái xe', '<tên lái xe> - <mã>', 'Ẩn ô Lái xe'),
        ])]),
        ('Cách lấy dữ liệu và giải thích chỉ tiêu', [
            ('p', 'Mỗi dòng là 1 chuyến (1 phiếu hạch toán của 1 lái xe), số liệu giống dòng chuyến của bảng báo cáo. Xếp mặc định theo lái xe (họ tên A → Z), cùng lái xe thì ngày hạch toán cũ → mới.'),
        ]),
    ],
})

# ================================================================ 2.4 In
FR.append({
    'ten': 'In báo cáo', 'uc': 'uc_in',
    'qtc': 'In.',
    'gioi_thieu': [
        ['Tên chức năng', 'In báo cáo chi tiết chi phí vận chuyển theo lái xe'],
        ['Mô tả', 'Chọn bản in (bảng tổng hợp dạng cây hoặc danh sách chuyến xe) và cột in, xem trước rồi in; luôn lấy MỌI trang và MỌI chuyến theo bộ lọc đang hiển thị.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm In báo cáo.\n2. Hệ thống mở cửa sổ "In báo cáo": 2 bản "In bảng tổng hợp" (mặc định) / "In danh sách chuyến xe", khu vực "Chọn cột in" tích sẵn mọi cột.\n3. Người dùng chọn bản, tích / bỏ cột, bấm In.\n4. Hệ thống mở cửa sổ xem trước: tiêu đề công ty, tên báo cáo, dòng kỳ + điều kiện lọc, bảng theo cột đã chọn, ngày in, khối người lập.\n5. Người dùng bấm In trong cửa sổ xem trước để in ra máy in.'],
        ['Dòng sự kiện phụ', '• Bỏ hết cột: "Vui lòng chọn ít nhất 1 cột để in", không mở xem trước.\n• Vượt 2.000 dòng: cửa sổ xem trước chỉ báo số dòng vượt mức in tối đa và gợi ý thu hẹp bộ lọc / dùng Xuất Excel, ẩn nút In.\n• Bấm Hủy / × → đóng, không in.'],
    ],
    'menu_them': ' => In báo cáo {icon:btn_in}',
    'ghi_chu_layout': POPUP % 'In báo cáo',
    'anh': [('09_print_opt', 'Cửa sổ In báo cáo — bản "In bảng tổng hợp" và cột in'),
            ('10_print', 'Xem trước bản in bảng tổng hợp (kỳ Năm nay, lọc Nguyễn Văn Tế)'),
            ('09b_print_opt_list', 'Cửa sổ In báo cáo — bản "In danh sách chuyến xe"')],
    'ui': ui(UI6, [
        ['Lựa chọn In bảng tổng hợp', 'Radio', 'Enable', 'Được chọn', ['- "Đúng bảng đang xem, đủ mọi trang và mọi chuyến, kèm dòng TỔNG."', '- Icon ⓘ "Cột STT và Lái xe / Phiếu hạch toán luôn được in."', '- 17 cột chọn được: Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch.', '- Bản in "BÁO CÁO CHI TIẾT CHI PHÍ VẬN CHUYỂN THEO LÁI XE": dòng TỔNG → lái xe đánh STT I, II, III… ("Họ tên - Mã") → các chuyến đánh 1, 2, 3… (mã phiếu); luôn in đủ chuyến, không theo ô chọn cấp bung; số 0 in "0".']],
        ['Lựa chọn In danh sách chuyến xe', 'Radio', 'Enable', 'Không', ['- "Mỗi dòng 1 chuyến của 1 lái xe, đúng bộ lọc báo cáo hiện tại."', '- 19 cột chọn được: Lái xe, Thời gian, Phiếu hạch toán, Loại chuyến, Chuyến xe, Tuyến đường, Xe chạy thực tế, Tải trọng tính cước, Dòng xe tính cước, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch.', '- Bản in "DANH SÁCH CHUYẾN XE THEO LÁI XE" kèm dòng "N chuyến · Cộng: X VND · KM định mức: … · KM thực chạy: …".']],
        ['Chọn cột in / Chọn tất cả', 'Checkbox', 'Enable', 'Tích tất cả', ['- Bỏ / tích từng cột hoặc tất cả.']],
        ['Nút In', 'Button', 'Enable', '–', ['- Mở cửa sổ xem trước theo bản + cột đã chọn.']],
        ['Nút Hủy / ×', 'Button', 'Enable', '–', ['- Đóng cửa sổ.']],
        ['Cửa sổ xem trước', 'Label', 'Read-only', 'Theo dữ liệu', ['- Tiêu đề "Xem trước báo cáo chi tiết chi phí vận chuyển theo lái xe" (bản danh sách: "Xem trước danh sách chuyến xe"), nút In, nút ×.', '- Tiêu đề công ty của người in; dòng kỳ "(theo ngày hạch toán)" + các điều kiện đang lọc; cuối bản in "Ngày dd Tháng mm Năm yyyy", "Người lập (Ký, họ tên)".']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In báo cáo', 'Click', 'Before:\n– Báo cáo chưa tải xong → "Báo cáo chưa tải xong, vui lòng thử lại.", dừng.\nAfter:\n– Mở cửa sổ chọn bản + cột.'],
        ['Bấm In (cửa sổ chọn)', 'Click', 'Before:\n– Không có cột nào → "Vui lòng chọn ít nhất 1 cột để in".\nAfter:\n– Lấy mọi dòng theo bộ lọc đang hiển thị, dựng bản in, mở xem trước.'],
        ['Bấm In (xem trước)', 'Click', 'After:\n– Gửi ra máy in.'],
    ],
})

# ================================================================ 2.5 Xuất Excel
FR.append({
    'ten': 'Xuất Excel', 'uc': 'uc_xuat',
    'qtc': 'Xuất Excel.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất báo cáo ra Excel'],
        ['Mô tả', 'Tải ngay file Excel bảng cây (đủ cột, mọi trang, mọi chuyến) theo bộ lọc đang hiển thị; không qua cửa sổ chọn bản / cột.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK_DATA],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xuất Excel.\n2. Trình duyệt tải file "bao_cao_chi_tiet_chi_phi_van_chuyen_theo_lai_xe.xlsx".'],
        ['Dòng sự kiện phụ', '• Báo cáo chưa tải xong: "Báo cáo chưa tải xong, vui lòng thử lại.".\n• Lỗi: "Lỗi khi xuất Excel".\n• Cần danh sách phẳng từng chuyến: dùng "Xuất Excel danh sách" trong popup (mục 2.3).'],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'anh': [('11_excel', 'File Excel tải về (mở bằng Excel; kỳ Năm nay, lọc Nguyễn Văn Tế)')],
    'ui': ui(UI6, [
        ['Nút Xuất Excel', 'Button', 'Enable', '–', ['- Tải file theo bộ lọc đang hiển thị, mọi trang.']],
        ['File Excel', 'File', '–', '–', ['- Logo + tiêu đề công ty, "BÁO CÁO CHI TIẾT CHI PHÍ VẬN CHUYỂN THEO LÁI XE", dòng kỳ + điều kiện lọc; bảng STT, Lái xe / Phiếu hạch toán + 17 cột; dòng TỔNG → lái xe (STT I, II…, "Họ tên - Mã") → từng chuyến (STT 1, 2…, mã phiếu); số 0 ghi 0; khối "Người lập".', '- Ô số là kiểu số.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Xuất Excel', 'Click', 'Before:\n– Báo cáo chưa tải xong → "Báo cáo chưa tải xong, vui lòng thử lại.", dừng.\nAfter:\n– Tải file theo đúng bộ lọc đang hiển thị, mọi trang.'],
    ],
})

# ================================================================ 2.6 Tuỳ chỉnh cột
FR.append({
    'ten': 'Tùy chỉnh cột hiển thị',
    'qtc': 'Tùy chỉnh cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tùy chỉnh cột hiển thị'],
        ['Mô tả', 'Ẩn / hiện và đổi thứ tự các cột của bảng báo cáo; cấu hình lưu theo người dùng và theo màn. Không ảnh hưởng In / Xuất Excel.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Cấu hình cột hiển thị.\n2. Hệ thống mở cửa sổ "Tuỳ chỉnh cột".\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự, bấm Lưu.\n4. Hệ thống áp lên bảng, lưu cấu hình, báo "Cập nhật thành công".'],
        ['Dòng sự kiện phụ', '• STT và Lái xe / Phiếu hạch toán là cột khoá, luôn hiện.\n• Bấm Đóng → bỏ thay đổi. Lỗi lưu: "Thao tác thất bại".'],
    ],
    'menu_them': ' => Cấu hình cột hiển thị {icon:btn_cauhinhcot}',
    'ghi_chu_layout': POPUP % 'Tuỳ chỉnh cột',
    'anh': [('12_colcfg', 'Cửa sổ Tuỳ chỉnh cột')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', ['- "Tích chọn cột cần hiển thị, kéo ☰ để đổi thứ tự cột trên bảng."']],
        ['Danh sách cột', 'Checkbox', 'Enable', 'Theo cấu hình đã lưu', ['- STT, Lái xe / Phiếu hạch toán (khoá), Số chuyến, Thời gian, Tải trọng tính cước, Dòng xe tính cước, Xe chạy thực tế, Chuyến xe, Tuyến đường, Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường, Cộng, KM định mức, KM thực chạy, Chênh lệch (KM), % Chênh lệch.', '- Mặc định hiện tất cả.']],
        ['Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', ['- Tích / bỏ tích mọi cột (trừ cột khoá).']],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn 19/19 cột', ['- Cập nhật theo số cột đang tích.']],
        ['Nút Lưu', 'Button', 'Enable', '–', ['- Áp dụng và lưu; "Cập nhật thành công".']],
        ['Nút Đóng / ×', 'Button', 'Enable', '–', ['- Đóng, không áp dụng.']],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Cấu hình cột hiển thị', 'Click', 'After:\n– Mở cửa sổ theo cấu hình đang dùng.'],
        ['Bấm Lưu', 'Click', 'After:\n– Ẩn / hiện, sắp lại cột trên bảng; lưu theo người dùng.'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng, không áp dụng.'],
    ],
})

# ---------------------------------------------------------------- Phần 2 + 4
PERMS = [
    ('Xem báo cáo vận chuyển — mức Tổng công ty', 'Thấy bút toán của mọi công ty; ô Công ty mở, để trống = tất cả công ty.'),
    ('Xem báo cáo vận chuyển — mức Công ty', 'Thấy bút toán có công ty của lái xe = công ty đang làm việc của người xem; ô Công ty khoá ở công ty đó.'),
    ('(Không có quyền)', 'Vẫn mở được màn; chỉ thấy bút toán do chính mình lập; ô Công ty khoá ở công ty của mình.'),
]
FUNCS = ['FR-01 Xem báo cáo chi tiết chi phí vận chuyển theo lái xe', 'FR-02 Tìm kiếm và lọc', 'FR-03 Xem danh sách chuyến xe',
         'FR-04 In báo cáo', 'FR-05 Xuất Excel', 'FR-06 Tùy chỉnh cột hiển thị']

S = {
    'ten': TEN,
    'menu': [('Vận chuyển', 'menu_phanhe'), ('Báo cáo vận chuyển', 'menu_nhom'), (TEN, 'menu_muc')],
    'muc_dich': [
        'Là căn cứ nghiệm thu màn báo cáo.',
        'Phạm vi chức năng: Xem báo cáo (bảng cây lái xe → chuyến, mở chứng từ gốc của chuyến), Tìm kiếm và lọc (kể cả mở từ báo cáo tổng hợp), Xem danh sách chuyến xe (popup), In báo cáo, Xuất Excel, Tùy chỉnh cột hiển thị. Màn chỉ đọc — không thêm / sửa / xoá dữ liệu.',
        'Mục đích sử dụng dữ liệu: soi chi tiết từng chuyến của từng lái xe (phiếu hạch toán, xe, tuyến, chi phí, km) để kiểm soát chi phí vận chuyển và đối chiếu km thực chạy với định mức.',
        'Làm rõ cách chọn bút toán, cách tính từng khoản, cột Cộng, km ở dòng chuyến / lái xe / TỔNG và khối tổng hợp, các ô lọc riêng của báo cáo chi tiết, phạm vi dữ liệu theo quyền, popup và bản in / Excel.',
    ],
    'thuat_ngu': [
        ['Chuyến', 'Một phiếu hạch toán chuyến xe (chuyến xe chở hàng hoặc chuyến xe khác) của một lái xe; phiếu có 2 lái xe tính là 2 chuyến.'],
        ['Phiếu hạch toán chuyến xe', 'Chứng từ ghi các bút toán chi phí của một chuyến xe sau khi chuyến kết thúc.'],
        ['Bút toán', 'Một dòng hạch toán của phiếu: mã công việc, số tiền, nhân viên (lái xe), ngày hạch toán.'],
        ['Công lái xe, Xăng xe, Chi phí khác, Công tác phí, Vé cầu đường', '5 mã công việc của bút toán chi phí vận chuyển.'],
        ['Cộng', 'Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường (không gồm Công tác phí).'],
        ['Ngày hạch toán', 'Ngày ghi sổ bút toán; dùng để xếp kỳ.'],
        ['Tải trọng / Dòng xe tính cước', 'Tải trọng, dòng xe ghi trên chuyến xe (dùng tính cước), có thể khác xe chạy thực tế.'],
        ['Xe chạy thực tế', 'Xe gắn trên chuyến: biển số - tải trọng - dòng xe của xe đó.'],
        ['KM định mức', 'Km chuẩn của tuyến đường (× 2 nếu 2 chiều).'],
        ['KM thực chạy', 'Km kết thúc − km bắt đầu nhập trên chuyến.'],
        ['Cấp bung', 'Mức mở sẵn của bảng cây: chỉ dòng lái xe, hoặc đến từng chuyến.'],
        ['Phạm vi dữ liệu', 'Phần số liệu người dùng được xem theo mức quyền (tổng công ty / công ty / của mình).'],
    ],
    'quyen_truoc': [
        'Màn KHÔNG chặn quyền vào: mọi người dùng đăng nhập đều thấy mục menu và mở được màn, dùng được mọi chức năng. Quyền "Xem báo cáo vận chuyển" (phân hệ Kho, nhóm Vận chuyển - Bốc xếp; mức Công ty / Tổng công ty) chỉ mở rộng PHẠM VI DỮ LIỆU. Có cả 2 mức thì tính mức cao hơn.',
    ],
    'quyen_rows': [list(p) for p in PERMS],
    'ma_tran': [['Chức năng', 'Tổng công ty', 'Công ty', 'Không quyền']] + [[f, 'Có', 'Có', 'Có'] for f in FUNCS],
    'ma_tran_widths': [3.0, 1.0, 1.0, 1.0],
    'quyen_sau': [
        'Mọi chức năng dùng được với mọi mức; khác nhau ở phạm vi số liệu (BR-02). Phạm vi áp cho mọi con số: khối tổng hợp, bảng, popup, bản in, file Excel.',
        'Phạm vi xét trên TỪNG BÚT TOÁN (công ty của lái xe / người lập bút toán), không phải trên cả phiếu.',
        'Mở chi tiết phiếu hạch toán / chuyến xe từ bảng hoặc popup: màn đích tự áp quyền xem của chính nó.',
        'Mở từ báo cáo tổng hợp: Công ty truyền sang chỉ có tác dụng với mức Tổng công ty (BR-02).',
    ],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Kỳ báo cáo', ['– Mặc định "Tháng này" (mở từ báo cáo tổng hợp thì theo kỳ truyền sang); Tuần này (thứ Hai → Chủ nhật), Tháng trước, Năm nay, Tuỳ chọn (Từ ngày → Đến ngày, tính cả 2 đầu, phải đủ 2 ngày, Đến ngày ≥ Từ ngày).', '– Xếp kỳ theo NGÀY HẠCH TOÁN của bút toán.'], ['Xem báo cáo', 'Tìm kiếm và lọc']),
        ('BR-02', 'Phạm vi dữ liệu', ['– Mức Tổng công ty: mọi công ty; ô Công ty lọc thêm theo công ty của lái xe trên bút toán.', '– Mức Công ty: bút toán có công ty của lái xe = công ty đang làm việc của người xem.', '– Không quyền: bút toán do chính người xem lập.', '– Ô Công ty chỉ mở với mức Tổng công ty; mức khác hệ thống bỏ qua công ty gửi lên.'], ['Mọi chức năng hiện số liệu']),
        ('BR-03', 'Bút toán lên báo cáo', ['– Bút toán của phiếu hạch toán chuyến xe chở hàng / chuyến xe khác, có gắn nhân viên (lái xe), mã công việc thuộc Công lái xe / Xăng xe / Chi phí khác / Công tác phí / Vé cầu đường.', '– Ô Nhân viên: giữ bút toán gắn đúng nhân viên đó.', '– Ô Phiếu hạch toán: mã phiếu CHỨA chuỗi đã gõ. Ô Tải trọng xe / Dòng xe / Tuyến đường / Biển số xe: so với giá trị GHI TRÊN CHUYẾN xe của phiếu.'], ['Xem báo cáo', 'Tìm kiếm và lọc']),
        ('BR-04', 'Gom dòng', ['– 1 chuyến = 1 phiếu hạch toán × 1 lái xe; bảng cây lái xe → chuyến.', '– Lái xe xếp theo họ tên A → Z; chuyến trong lái xe xếp theo ngày hạch toán cũ → mới rồi mã phiếu; phân trang theo lái xe, mặc định 10.'], ['Xem báo cáo', 'In', 'Xuất Excel']),
        ('BR-05', 'Các khoản chi phí và Cộng', ['– Mỗi khoản = tổng tiền quy đổi các bút toán đúng mã công việc.', '– Cộng = Công lái xe + Xăng xe + Chi phí khác + Vé cầu đường; KHÔNG gồm Công tác phí.'], ['Xem báo cáo', 'In', 'Xuất Excel']),
        ('BR-06', 'Km và % chênh lệch', ['– KM định mức = km tuyến × 2 nếu 2 chiều; chuyến xe khác không tuyến: km nhập trên chuyến.', '– KM thực chạy = km kết thúc − km bắt đầu; Chênh lệch = thực chạy − định mức.', '– % = Chênh lệch ÷ KM định mức × 100 tính trên tổng km của dòng; định mức = 0 thì để trống.', '– Phiếu có 2 lái xe: km của chuyến tính cho cả 2 lái xe.'], ['Xem báo cáo', 'In', 'Xuất Excel']),
        ('BR-07', 'Dòng TỔNG và khối tổng hợp', ['– Tính trên toàn bộ dữ liệu đã lọc, không theo trang, không đổi khi chuyển trang.'], ['Xem báo cáo']),
        ('BR-08', 'Định dạng số', ['– Dạng 1,234,567, tối đa 2 chữ số lẻ, số âm có dấu "-".', '– Dòng TỔNG: số 0 in "0" (chữ nhạt); dòng lái xe / dòng chuyến: tiền bằng 0 để trống, km bằng 0 in "0"; popup: Cộng bằng 0 để trống.'], ['Xem báo cáo', 'Xem danh sách chuyến xe']),
        ('BR-09', 'In / Xuất Excel', ['– Lấy MỌI dòng theo bộ lọc ĐANG HIỂN THỊ (không theo trang, không theo cấp bung).', '– In: chọn bản + cột; STT và Lái xe / Phiếu hạch toán luôn in; tối đa 2.000 dòng, vượt thì không in, gợi ý Xuất Excel.', '– Xuất Excel màn chính: tải thẳng bảng cây đủ cột.'], ['In', 'Xuất Excel', 'Xem danh sách chuyến xe']),
        ('BR-10', 'Mở chứng từ gốc / mở từ báo cáo tổng hợp', ['– Bấm mã phiếu hạch toán / tên chuyến xe mở chi tiết tương ứng ở tab mới (theo loại chuyến chở hàng / khác).', '– Mở từ %s: lấy sẵn Kỳ, khoảng ngày Tuỳ chọn, Công ty, Nhân viên.' % TEN_TH], ['Xem báo cáo', 'Tìm kiếm và lọc']),
        ('BR-11', 'Cấu hình cột', ['– Lưu theo người dùng + màn; cột STT, Lái xe / Phiếu hạch toán luôn hiện; không ảnh hưởng In / Excel.'], ['Tùy chỉnh cột hiển thị']),
    ],
    'phan5': {
        'cau_dan': 'Báo cáo chỉ đọc. Các màn hình dưới đây ghi ra số liệu mà báo cáo cộng lại (phiếu hạch toán chuyến xe và các bút toán của nó), cấp danh sách cho các ô lọc, hoặc dùng chung nguồn / quyền với báo cáo.',
        'rows': P5,
    },
}

UML = {
    'actor': 'Người dùng đã đăng nhập',
    'mains': [('FR-01', 'Xem báo cáo chi tiết chi phí vận chuyển theo lái xe', 'view'), ('FR-04', 'In báo cáo', 'io'), ('FR-05', 'Xuất Excel', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc', 'view'), ('FR-03', 'Xem danh sách chuyến xe', 'view'), ('FR-06', 'Tùy chỉnh cột hiển thị', 'view')],
    'rieng': [('FR-03', 'Xem danh sách chuyến xe', 'view', 'uc_danhsach'), ('FR-04', 'In báo cáo', 'io', 'uc_in'), ('FR-05', 'Xuất Excel', 'io', 'uc_xuat')],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    print(L.draw_uml(scr, UML['actor'], UML['mains'], UML['subs'], UML['rieng']))
    print('docx:', D.build_srs_report(scr, S, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        L.check_docx(OUT)
