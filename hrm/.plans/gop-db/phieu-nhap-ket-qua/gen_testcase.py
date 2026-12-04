# -*- coding: utf-8 -*-
"""Testcase màn "Phiếu nhập kết quả" (lối vào ?type=all + 2 lối vào phụ chờ duyệt / của tôi) — skill testcase-documenter,
KHUÔN CHUẨN 03/11/2026 (tc_chuan.build_chuan, loai='phieu').

Chạy: python gen_testcase.py -> testcase.xlsx, sau đó: python .claude/skills/testcase-documenter/assets/check_tc.py testcase.xlsx phieu
Loại 'phieu' (xác định từ code 04/12/2026): chứng từ 6 trạng thái (Đang tạo -> Chờ duyệt kết quả -> Đang duyệt kết quả -> Đã duyệt kết quả /
Không duyệt kết quả, Chờ BKS duyệt kết quả). Màn CÓ: Tạo (Lưu nháp), Chỉnh sửa, Xóa, Lưu và Gửi duyệt, Duyệt kết quả (Lưu / Tiếp tục duyệt /
Duyệt), Không duyệt, Lịch sử, Xem chi tiết, In danh sách, Tùy chỉnh cột, Xuất Excel. KHÔNG có: Lưu và tiếp tục, Khóa / Mở khóa, Hủy phiếu riêng,
In từng phiếu, Import -> bỏ các nhóm đó.
Nhóm: I Hiển thị · II Tìm kiếm & lọc (gồm "Cài đặt bộ lọc:") · III Thêm mới (Lưu nháp) · IV Chỉnh sửa · V Xóa · VI Gửi duyệt · VII Duyệt
phiếu · VIII Không duyệt phiếu · IX Lịch sử · X Xem chi tiết · XI In danh sách · XII Tùy chỉnh cột · XIII Xuất Excel · XIV Ràng buộc · XV
Phân quyền (cuối). Mỗi case ghi stt checklist nó phủ (ck) — gen_checklist.py đọc CK.
Nguồn hành vi (đọc 04/12/2026): FE pages/customer-care/wr-import-results/** + components WrImportResultForm / wrImportResultActions /
wrApproveResultBuild; BE CustomerCare WrImportResultService / Controller / Notifier. Số liệu mẫu: dev-hrm 04/12/2026, DNS Admin.
"""
import os
import sys
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '.claude', 'skills', 'testcase-documenter', 'assets'))
from tc_chuan import build_chuan  # noqa: E402

OUT = os.path.join(HERE, 'testcase.xlsx')
MENU = 'Vào phân hệ CSKH sau bán > nhóm "Giao việc" > bấm "Phiếu nhập kết quả".'
DG = 'Vào phân hệ CSKH sau bán > nhóm "Giao việc" > bấm "Phiếu giao việc được giao".'
WAIT = 'Mở lối vào "Phiếu nhập kết quả chờ duyệt" (đường dẫn được gửi / thông báo Chờ duyệt).'
MINE = 'Mở lối vào "Phiếu nhập kết quả của tôi" (đường dẫn được gửi).'
ADV = 'Bấm Tìm kiếm nâng cao.'
EMPTY = '"Không có dữ liệu phù hợp."'
CONFLICT = '"Trạng thái đã bị thay đổi. Vui lòng load lại trang"'
REQ = '"Bắt buộc phải nhập"'
OVER = '"Công khoán đề xuất duyệt không được lớn hơn định mức công"'
OVER_A = '"Công khoán duyệt không được lớn hơn định mức công"'
G1 = '"Ảnh công trình là bắt buộc khi có sản phẩm hoàn thành 100%"'
G2 = '"Ảnh biên bản bàn giao là bắt buộc khi có sản phẩm hoàn thành 100%"'
HAND = '"Bắt buộc phải nhập ngày bàn giao."'
NOTDONE = '"Phiếu không hoàn thành công việc, bạn có đồng ý không?"'
REASON = '"Bạn phải nhập lý do không duyệt"'
DUP = ('"Phiếu giao việc này đã có phiếu nhập kết quả, không thể tạo thêm. Vui lòng mở phiếu kết quả đã có để chỉnh sửa."')
PCT = '"Chỉ được nhập kết quả khi phiếu công tác (PCT) đã được duyệt"'
MISS = '"Bạn chưa nhập đầy đủ thông tin."'
CHECK = '"Vui lòng kiểm tra lại thông tin đã nhập"'
UNSAVED = '"Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?"'

ADMIN = ('Tài khoản DNS Admin có quyền "Xem phiếu nhập kết quả" mức Tổng công ty và quyền "Duyệt phiếu nhập kết quả"; danh sách có 8.977 '
         'phiếu; lối vào chờ duyệt 257 phiếu; lối vào của tôi 6 phiếu.')
P123 = ('Phiếu TPE.PNKQ.2026009123: DNS Admin lập, Đang tạo, từ phiếu giao việc TPE.PGV.2026018725, hợp đồng '
        'HDDV_TPE_HN_KD2_26_0411_21.10.')
P122 = ('Phiếu TPE.PNKQ.2026009122: Chờ duyệt kết quả, phiếu giao việc TPE.PGV.2026018724, phiếu bảo hành TPE.PBH.2026.008445, khách hàng '
        '"29TPHPTU-570-CÔNG TY TNHH DỊCH VỤ Ô TÔ CARPLA".')
P125 = 'Phiếu TPE.PNKQ.2026009125: từ phiếu yêu cầu lắp đặt bàn giao TPE.YCLDBG.2026001191.'
P127 = ('Phiếu TPE.PNKQ.2026009127: từ phiếu yêu cầu giao việc khác TPE.YCGVK.2026003064, khách hàng "29TPHPYE-1-CÔNG TY TNHH TOYOTA HÀ '
        'ĐÔNG".')
P124 = 'Phiếu TPE.PNKQ.2026009124: Đã duyệt kết quả.'
P054 = 'Phiếu TPE.PNKQ.2026009054: Đang duyệt kết quả (đã có phiếu duyệt nháp).'
P598 = 'Phiếu TPE.PNKQ.2026008598: Không duyệt kết quả.'
ACC_T = ('Tài khoản T (kỹ thuật): không có quyền Xem / Duyệt; là người thực hiện của phiếu giao việc PGV-X (từ hợp đồng HĐ-X, Chờ thực hiện, '
         'phiếu giao công tác đã duyệt, chưa có phiếu nhập kết quả; 2 thiết bị bảo hành ĐM công 1.00 / dòng, 1 dịch vụ bảo dưỡng ĐM công 2.00).')
ACC_C = ('Tài khoản C: quyền "Xem phiếu nhập kết quả" mức Công ty, công ty đang làm việc là công ty 1 (có phiếu do người công ty 1 lập và '
         'phiếu công ty 4).')
ACC_P = 'Tài khoản P: quyền "Xem phiếu nhập kết quả" mức Phòng ban, quản lý phòng 51 của công ty 1.'
ACC_N = 'Tài khoản N: không có quyền nào, không lập phiếu nhập kết quả nào.'
ACC_D = ('Tài khoản D: quyền "Duyệt phiếu nhập kết quả" (kèm Xem) ở công ty 1; phiếu PN-2 của T (công ty 1) đang Chờ duyệt kết quả, có 2 '
         'dòng hoàn thành 100%.')
ACC_D4 = 'Tài khoản D4: quyền "Duyệt phiếu nhập kết quả" ở công ty 4 (khác công ty phiếu PN-2).'
PN1 = 'PN-1: phiếu T lập từ PGV-X, Đang tạo.'
SAVE_NOTE = 'Ở môi trường thật chỉ chạy trên dữ liệu thử; không thao tác trên phiếu của khách hàng.'

CK = defaultdict(list)


def T(no, func, prio, pre, steps, td, exp):
    if isinstance(pre, (list, tuple)):
        pre = '\n'.join(pre)
    if isinstance(td, (list, tuple)):
        td = '\n'.join(td)
    st = '\n'.join('%d. %s' % (i + 1, s) for i, s in enumerate(steps))
    ex = '\n'.join(x if x.startswith('- ') else '- ' + x for x in exp)
    return ('%03d' % no, func, prio, pre, st, td, ex)


class Sec(list):
    def __init__(self, idx):
        super().__init__()
        self.idx = idx

    def add(self, func, prio, pre, steps, td, exp, ck=()):
        self.append(T(len(self) + 1, func, prio, pre, steps, td, exp))
        tid = 'TC_%02d.%s' % (self.idx, self[-1][0])
        for s in (ck if isinstance(ck, (list, tuple)) else [ck]):
            CK[s].append(tid)


DESCRIPTION_BLOCK = [
    ('1. Mục đích tính năng',
     'Màn Phiếu nhập kết quả (CSKH sau bán > Giao việc) ghi nhận kết quả thực hiện của phiếu giao việc: người thực hiện lập phiếu từ nút Nhập '
     'kết quả của phiếu giao việc, lưu nháp, sửa, xóa, gửi duyệt; người có quyền Duyệt duyệt (Lưu / Tiếp tục duyệt / Duyệt) hoặc không duyệt '
     'kèm lý do; quản lý xem danh sách theo phạm vi quyền, xem chi tiết, lịch sử, in và xuất Excel. Cùng màn có 2 lối vào phụ: "Phiếu nhập '
     'kết quả chờ duyệt" và "Phiếu nhập kết quả của tôi".'),
    ('2. Đối tượng được tính / hiển thị',
     '- Phiếu ở 6 trạng thái: Đang tạo (xám), Chờ duyệt kết quả (cam), Đang duyệt kết quả (cam), Đã duyệt kết quả (xanh lá), Chờ BKS duyệt '
     'kết quả (cam), Không duyệt kết quả (đỏ).\n'
     '- Trong phạm vi: Tổng công ty = mọi phiếu; Công ty = phiếu công ty đang làm việc + phiếu mình lập; Phòng ban = phiếu phòng mình quản lý '
     '+ phiếu mình lập; không có quyền Xem = phiếu mình lập.\n'
     '- Lối vào chờ duyệt: phiếu Chờ duyệt kết quả cùng công ty (có quyền Duyệt); lối vào của tôi: phiếu mình lập.'),
    ('3. Đối tượng bị ẩn / không tính',
     '- Phiếu Đang tạo của người khác (kể cả với quyền Tổng công ty).\n- Phiếu ngoài phạm vi quyền.\n'
     '- Phiếu đã xóa (xóa hẳn, không có trạng thái Hủy).\n- Phiếu duyệt kết quả không hiện thành dòng riêng.'),
    ('4. Bộ lọc thời gian áp dụng cho',
     '- Ô Ngày tạo: ngày lập phiếu nhập kết quả, từ đầu ngày Từ ngày đến hết ngày Đến ngày.'),
    ('5. Cấu trúc dữ liệu / cây phân cấp',
     '- Chứng từ nguồn (hợp đồng / phụ lục, phiếu bảo hành, yêu cầu lắp đặt bàn giao, yêu cầu giao việc khác) > phiếu giao việc > phiếu nhập '
     'kết quả (1 – 1) > phiếu duyệt kết quả.\n'
     '- Phiếu nhập kết quả > bảng A (bảo hành / sửa chữa – bảo dưỡng / lắp đặt / dịch vụ đính kèm), B công phụ P3, C vật tư bán thêm, chấm '
     'công, ảnh công trình, ảnh biên bản bàn giao.'),
    ('6. Quy tắc cộng dồn / deduplicate',
     '- Mỗi phiếu giao việc chỉ có 1 phiếu nhập kết quả (kiểm cả khi sửa, không tính chính phiếu).\n'
     '- Serial không trùng trong cùng phiếu và với phiếu khác.\n'
     '- Mỗi phiếu nhập kết quả chỉ có 1 phiếu duyệt kết quả.'),
    ('7. Phân quyền cấp',
     '- Xem phiếu nhập kết quả — mức: Tổng công ty / Công ty / Phòng ban.\n'
     '- Duyệt phiếu nhập kết quả: Duyệt / Không duyệt phiếu cùng công ty; mở lối vào chờ duyệt.\n'
     '- Nhập kết quả thực hiện: chỉ khai cho hệ thống cũ, màn này không dùng.\n'
     '- Tạo: người thực hiện phiếu giao việc (nút Nhập kết quả). Sửa / Xóa / Gửi duyệt: người lập. Không đặc cách Super admin.'),
    ('8. Cách tính các ô thống kê',
     '- Dòng "Hiển thị a–b / N": N là tổng số phiếu trong phạm vi khớp bộ lọc.\n'
     '- CK được tính dự kiến = % hoàn thành x ĐM công; Công khoán chính = tổng các bảng A; Công khoán phụ = tổng công phụ P3; Tổng công '
     'định mức (ngày) = chính + phụ.'),
    ('9. Ghi chú đọc bảng',
     '- Danh sách không có nút Tạo mới: lập từ nút Nhập kết quả ở Phiếu giao việc được giao / chi tiết phiếu giao việc.\n'
     '- Nút ghi đúng "Lưu và Gửi duyệt" (chữ G hoa như hệ thống).\n'
     '- Có dòng hoàn thành 100% thì bắt buộc ảnh công trình và ảnh biên bản bàn giao.\n'
     '- Lý do không duyệt chỉ xem ở Lịch sử.\n'
     '- In tối đa 2.000 dòng; Xuất Excel không giới hạn.\n'
     '- ' + SAVE_NOTE),
]

# ===================================================================== I. HIỂN THỊ
S1 = Sec(1)
S1.add('Mở màn hình từ menu', 'P0', ADMIN, [MENU], '—',
       ['Tiêu đề trang và tiêu đề bảng "Phiếu nhập kết quả"', 'Dòng "Hiển thị 1–10 / 8977"', 'Phiếu mới tạo nhất ở trên'], ck=[1, 2, 16, 19])
S1.add('Mục menu nằm đúng nhóm Giao việc', 'P1', ADMIN, ['Vào phân hệ CSKH sau bán.', 'Bấm nhóm "Giao việc".'], '—',
       ['Nhóm có các mục Phiếu chờ giao việc, Phiếu giao việc, Phiếu giao việc được giao, Phiếu nhập kết quả',
        'Mục "Phiếu nhập kết quả" bấm được, không cần quyền'], ck=[1])
S1.add('Các nút chức năng', 'P1', ADMIN, [MENU], '—',
       ['Khối lọc: ô tìm "Tìm theo số phiếu nhập kết quả", Tìm kiếm, Làm mới, Tìm kiếm nâng cao, Cài đặt bộ lọc',
        'Bảng: In danh sách, Xuất Excel, Cấu hình cột hiển thị', 'KHÔNG có nút Tạo mới, Import'], ck=[3])
S1.add('Cột mặc định', 'P0', ADMIN, [MENU], '—',
       ['14 cột: STT, Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Ngày tạo, Người cập '
        'nhật, Ngày cập nhật, Người duyệt, Ngày duyệt, Trạng thái, Hành động', 'Không có cột ẩn mặc định'], ck=[4, 5])
S1.add('Dữ liệu dòng phiếu bảo hành khớp chi tiết', 'P0', ADMIN + '\n' + P122, [MENU, 'Tìm dòng TPE.PNKQ.2026009122.'], '—',
       ['Số phiếu giao việc TPE.PGV.2026018724', 'Số hợp đồng TPE.PBH.2026.008445',
        'Khách hàng "29TPHPTU-570-CÔNG TY TNHH DỊCH VỤ Ô TÔ CARPLA"', 'Người tạo dạng "Họ tên - Mã phòng ban", ngày dd/mm/yyyy hh:mm',
        'Người duyệt, Ngày duyệt trống'], ck=[6])
S1.add('Phiếu lắp đặt / giao việc khác: hiện Số phiếu Y/C', 'P1', ADMIN + '\n' + P125 + '\n' + P127, [MENU, 'Tìm 2 dòng 009125, 009127.'],
       '—', ['009125: Số phiếu Y/C TPE.YCLDBG.2026001191', '009127: Số hợp đồng trống, Số phiếu Y/C TPE.YCGVK.2026003064'], ck=[6])
S1.add('Trạng thái hiển thị đúng nhãn và màu', 'P0', ADMIN + '\n' + P123 + '\n' + P124 + '\n' + P054 + '\n' + P598, [MENU], '—',
       ['009123 nhãn xám "Đang tạo"', '009122 nhãn cam "Chờ duyệt kết quả"', '009054 nhãn cam "Đang duyệt kết quả"',
        '009124 nhãn xanh lá "Đã duyệt kết quả"', '008598 nhãn đỏ "Không duyệt kết quả"'], ck=[7])
S1.add('Phiếu Đang tạo của người khác không hiện', 'P0', ADMIN + '\n' + PN1, [MENU, 'Tìm PN-1.'], 'Từ khóa: mã PN-1',
       ['Bảng hiện ' + EMPTY, 'Dù có quyền Tổng công ty'], ck=[7, 299])
S1.add('Không có phiếu trong phạm vi', 'P0', ACC_N, ['Đăng nhập tài khoản N.', MENU], '—',
       ['Bảng hiện ' + EMPTY, 'Dòng tổng N = 0, phân trang mờ'], ck=[8])
S1.add('Không có phiếu khớp bộ lọc', 'P1', ADMIN, [MENU, 'Nhập từ khóa không tồn tại, bấm Tìm kiếm.'], 'Từ khóa: XYZ999',
       ['Bảng hiện ' + EMPTY], ck=[9])
S1.add('Số dòng mặc định và đổi số dòng / trang', 'P1', ADMIN, [MENU, 'Đang ở trang 3, đổi Số dòng/trang sang 50.'], '—',
       ['Mặc định 10 dòng/trang', 'Lựa chọn 5, 10, 20, 50, 100', 'Đổi xong về trang 1, hiện 50 dòng'], ck=[10, 11, 18])
S1.add('Chuyển trang trước / sau / đầu / cuối', 'P1', ADMIN, [MENU, 'Bấm trang tiếp, trang cuối, trang đầu, trang trước.'], '—',
       ['Nạp đúng trang', 'Ở trang đầu nút về đầu / lùi mờ; ở trang cuối nút tiến / về cuối mờ', 'Bộ lọc, sắp xếp giữ nguyên'],
       ck=[12, 13, 14])
S1.add('STT liên tục giữa các trang', 'P2', ADMIN, [MENU, 'Sang trang 2.'], '—', ['STT trang 2 bắt đầu từ 11'], ck=[15])
S1.add('Về trang 1 khi đổi bộ lọc', 'P1', ADMIN, [MENU, 'Sang trang 5.', ADV, 'Chọn Trạng thái "Đã duyệt kết quả".'], '—',
       ['Danh sách về trang 1, tổng số cập nhật theo bộ lọc'], ck=[17])
S1.add('Sắp xếp tăng / giảm theo Số phiếu nhập kết quả', 'P1', ADMIN, [MENU, 'Bấm tiêu đề cột Số phiếu nhập kết quả 2 lần.'], '—',
       ['Lần 1 tăng dần, lần 2 giảm dần', 'Về trang 1, bộ lọc giữ nguyên', 'Bảng không nhảy bố cục'], ck=[20, 21, 25])
S1.add('Sắp xếp theo Ngày tạo / Ngày cập nhật', 'P2', ADMIN, [MENU, 'Bấm tiêu đề Ngày tạo, rồi Ngày cập nhật.'], '—',
       ['Sắp đúng theo ngày giờ', 'Sang trang 2 giữ chiều sắp xếp'], ck=[22, 24])
S1.add('Cột không sắp xếp được', 'P2', ADMIN, [MENU, 'Bấm tiêu đề Khách hàng, Người tạo, Trạng thái.'], '—',
       ['Không đổi thứ tự; chỉ 6 cột Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Ngày tạo, Ngày cập nhật sắp xếp '
        'được'], ck=[23])
S1.add('Mở chứng từ liên quan ở tab mới', 'P1', ADMIN + '\n' + P122, [MENU, 'Ở dòng 009122 bấm Số phiếu giao việc, rồi Số hợp đồng.'], '—',
       ['Mở chi tiết phiếu giao việc TPE.PGV.2026018724 ở tab mới', 'Mở chi tiết phiếu bảo hành TPE.PBH.2026.008445 ở tab mới',
        'Danh sách giữ nguyên'], ck=[6])
S1.add('Lối vào chờ duyệt và của tôi', 'P0', ADMIN, [WAIT, MINE], '—',
       ['Chờ duyệt: tiêu đề "Phiếu nhập kết quả chờ duyệt", 257 phiếu, đều Chờ duyệt kết quả',
        'Của tôi: tiêu đề "Phiếu nhập kết quả của tôi", 6 phiếu DNS Admin lập'], ck=[1, 2, 299])
S1.add('Lỗi khi tải dữ liệu', 'P2', ADMIN + '\nMáy chủ đang lỗi.', [MENU], '—', ['Thông báo "Lỗi khi tải dữ liệu"', 'Bảng trống'], ck=[8])

# ===================================================================== II. TÌM KIẾM & LỌC
S2 = Sec(2)
S2.add('Tìm đúng số phiếu', 'P0', ADMIN, [MENU, 'Nhập số phiếu, nhấn Enter.'], 'Từ khóa: TPE.PNKQ.2026009122',
       ['Chỉ 1 dòng 009122', 'Dòng tổng "Hiển thị 1–1 / 1"'], ck=[26, 35, 41])
S2.add('Tìm một phần, không phân biệt hoa thường, bỏ khoảng trắng', 'P1', ADMIN, [MENU, 'Nhập từ khóa, bấm Tìm kiếm.'],
       'Từ khóa: "  pnkq.20260091  "', ['Hiện các phiếu chứa "PNKQ.20260091"', 'Khoảng trắng đầu / cuối bị bỏ'], ck=[27, 28, 32])
S2.add('Từ khóa có dấu / không tồn tại', 'P2', ADMIN, [MENU, 'Nhập từ khóa, bấm Tìm kiếm.'], 'Từ khóa: "phiếu"; "XYZ999"',
       ['Bảng hiện ' + EMPTY + ' (số phiếu không có chữ có dấu)'], ck=[29, 30, 40])
S2.add('Ký tự đặc biệt', 'P2', ADMIN, [MENU, 'Nhập ký tự đặc biệt, bấm Tìm kiếm.'], 'Từ khóa: %; _; \'; <script>',
       ['Không lỗi màn', '% và _ là ký tự đại diện nên hiện mọi phiếu (đúng theo code)', 'Ký tự khác: ' + EMPTY], ck=[31])
S2.add('Ô tìm không giới hạn ký tự, xóa từ khóa', 'P2', ADMIN, [MENU, 'Dán chuỗi 300 ký tự, bấm Tìm kiếm.', 'Xóa hết, bấm Tìm kiếm.'],
       'Chuỗi 300 ký tự', ['Nhận đủ chuỗi, bảng ' + EMPTY, 'Xóa từ khóa: về danh sách đầy đủ'], ck=[33, 34])
S2.add('Mở Tìm kiếm nâng cao và giá trị mặc định', 'P1', ADMIN, [MENU, ADV], '—',
       ['Hiện ô Công ty, Phòng ban, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Người duyệt, Trạng thái, Ngày '
        'tạo; đều trống', 'Nút đổi thành "Ẩn tìm kiếm nâng cao"'], ck=[36])
S2.add('Lọc theo Trạng thái', 'P0', ADMIN, [MENU, ADV, 'Chọn Trạng thái "Chờ duyệt kết quả".'], '—',
       ['Lọc ngay, chỉ phiếu Chờ duyệt kết quả', 'Trạng thái có 6 lựa chọn'], ck=[37, 41])
S2.add('Lọc theo Số phiếu giao việc / Số hợp đồng / Số phiếu Y/C', 'P0', ADMIN + '\n' + P122 + '\n' + P125,
       [MENU, ADV, 'Nhập Số hợp đồng, nhấn Enter.', 'Làm mới, nhập Số phiếu Y/C, nhấn Enter.', 'Làm mới, nhập Số phiếu giao việc.'],
       'Số hợp đồng: PBH.2026.008445; Số phiếu Y/C: YCLDBG.2026001191; Số phiếu giao việc: 2026018724',
       ['Số hợp đồng tìm cả mã phiếu bảo hành -> 009122', 'Số phiếu Y/C -> 009125', 'Số phiếu giao việc -> 009122', 'Ô gõ chữ chỉ lọc khi '
        'nhấn Enter / Tìm kiếm'], ck=[37])
S2.add('Lọc theo Khách hàng', 'P1', ADMIN + '\n' + P127, [MENU, ADV, 'Gõ "TO" rồi "TOYOTA HÀ ĐÔNG" vào ô Khách hàng, chọn.'], '—',
       ['Gõ 1 ký tự chưa gợi ý; từ 2 ký tự hiện gợi ý', 'Chọn xong lọc ngay, có 009127'], ck=[37])
S2.add('Lọc theo Người tạo, Người duyệt, Ngày tạo', 'P1', ADMIN, [MENU, ADV, 'Chọn Người tạo DNS Admin.', 'Làm mới, chọn Người duyệt.',
                                                                 'Làm mới, chọn Ngày tạo 01/12/2026 – 04/12/2026.'], '—',
       ['Đúng phiếu DNS Admin lập', 'Đúng phiếu người đó duyệt', 'Ngày tạo trong khoảng, tính đến hết ngày 04/12/2026'], ck=[37])
S2.add('Lọc Công ty – Phòng ban', 'P1', ADMIN, [MENU, ADV, 'Chọn Công ty, rồi Phòng ban.', 'Đổi Công ty khác.'], '—',
       ['Lọc đúng phiếu công ty / phòng', 'Đổi Công ty thì ô Phòng ban bị xóa giá trị'], ck=[37])
S2.add('Kết hợp nhiều tiêu chí và ô tìm nhanh', 'P0', ADMIN, [MENU, ADV, 'Chọn Trạng thái "Đã duyệt kết quả" + Ngày tạo tháng 11/2026.',
                                                              'Nhập từ khóa "PNKQ.2026008", nhấn Enter.'], '—',
       ['Kết quả thỏa đồng thời mọi tiêu chí', 'Tổng số, phân trang theo kết quả lọc', 'Sắp xếp đang chọn giữ nguyên'],
       ck=[38, 39, 42, 43])
S2.add('Làm mới xóa toàn bộ tiêu chí', 'P0', ADMIN, [MENU, 'Đặt từ khóa + 3 tiêu chí + sắp xếp.', 'Bấm Làm mới.'], '—',
       ['Mọi ô trống kể cả ô tìm nhanh', 'Bỏ sắp xếp, về trang 1, tổng 8977'], ck=[44])
S2.add('Giữ bộ lọc khi mở chi tiết rồi quay lại', 'P1', ADMIN, [MENU, 'Lọc Trạng thái "Đã duyệt kết quả".', 'Mở chi tiết 1 phiếu.',
                                                                'Bấm Quay lại trong 10 phút.'], '—',
       ['Bộ lọc, khách hàng đã chọn, khối lọc được khôi phục', 'Quá 10 phút thì bộ lọc về trống'], ck=[45])
S2.add('F5 / tab mới / tài khoản khác', 'P2', ADMIN, [MENU, 'Lọc Trạng thái, chưa mở chi tiết; nhấn F5.', 'Mở màn ở tab mới.'], '—',
       ['F5 khi chưa mở chi tiết: bộ lọc về trống (đúng theo code)', 'Tab mới: bộ lọc trống',
        'Bộ lọc ghi nhớ theo trình duyệt, không theo tài khoản'], ck=[46, 47, 48])
S2.add('Đổi lối vào thì bỏ bộ lọc lối vào trước', 'P2', ADMIN, [MENU, 'Lọc Trạng thái.', WAIT], '—',
       ['Lối vào chờ duyệt không mang bộ lọc của lối vào chính'], ck=[45])
S2.add('Cài đặt bộ lọc: mở cửa sổ', 'P1', ADMIN, [MENU, 'Bấm Cài đặt bộ lọc.'], '—',
       ['Cửa sổ "Cài đặt bộ lọc", 9 mục: Công ty – Phòng ban, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Người '
        'duyệt, Trạng thái, Ngày tạo; đều tích', 'Nút Lưu, Khôi phục mặc định, Đóng'], ck=[36])
S2.add('Cài đặt bộ lọc: bỏ tích, kéo thứ tự, lưu', 'P1', ADMIN, [MENU, 'Bấm Cài đặt bộ lọc.', 'Bỏ tích Người duyệt, kéo Trạng thái lên đầu.',
                                                                 'Bấm Lưu.', 'Nhấn F5.'], '—',
       ['Báo "Cập nhật thành công"', 'Khối lọc không còn Người duyệt, Trạng thái đứng đầu', 'Sau F5 vẫn giữ'], ck=[36])
S2.add('Cài đặt bộ lọc: Khôi phục mặc định, Đóng không lưu', 'P2', ADMIN, [MENU, 'Bấm Cài đặt bộ lọc, đổi vài mục.', 'Bấm Đóng.',
                                                                           'Mở lại, bấm Khôi phục mặc định.'], '—',
       ['Đóng: khối lọc không đổi', 'Khôi phục: tích lại đủ 9 mục theo thứ tự gốc, chưa lưu'], ck=[36])
S2.add('Cài đặt bộ lọc: riêng theo lối vào và tài khoản', 'P2', ADMIN + '\n' + ACC_C,
       [MENU, 'Lưu cài đặt bỏ ô Người duyệt.', WAIT, 'Đăng nhập tài khoản C, vào màn.'], '—',
       ['Lối vào chờ duyệt vẫn có ô Người duyệt', 'Tài khoản C không bị ảnh hưởng'], ck=[48])
S2.add('Cài đặt bộ lọc: không có quyền Xem chỉ 8 mục', 'P2', ACC_T, ['Đăng nhập tài khoản T.', MENU, 'Bấm Cài đặt bộ lọc.'], '—',
       ['Không có mục Công ty – Phòng ban'], ck=[36])

# ===================================================================== III. THÊM MỚI
S3 = Sec(3)
S3.add('Mở màn Tạo từ Phiếu giao việc được giao', 'P0', ACC_T, ['Đăng nhập tài khoản T.', DG, 'Ở dòng PGV-X bấm Nhập kết quả.'], '—',
       ['Mở trang "Tạo phiếu nhập kết quả" cùng tab', 'Phiếu giao việc PGV-X chọn sẵn, không đổi được'], ck=[49, 50])
S3.add('Mở màn Tạo từ chi tiết phiếu giao việc', 'P1', ACC_T, ['Đăng nhập tài khoản T.', DG, 'Mở chi tiết PGV-X, bấm Nhập kết quả.'], '—',
       ['Mở màn Tạo với PGV-X'], ck=[49])
S3.add('Danh sách không có nút Tạo mới', 'P2', ADMIN, [MENU], '—', ['Không có nút Tạo mới trên danh sách Phiếu nhập kết quả'], ck=[49])
S3.add('Bố cục form theo phiếu từ hợp đồng', 'P0', ACC_T, ['Đăng nhập T, mở màn Tạo của PGV-X.'], '—',
       ['Khối Thông tin khách hàng chỉ đọc (Khách hàng, Người liên hệ, Người yêu cầu, SĐT), góc phải người tạo + ngày giờ',
        'Khối Chấm công, File ảnh đính kèm (Ảnh công trình, Ảnh biên bản bàn giao)',
        'Bảng A - TÍNH CÔNG BẢO HÀNH SỬA CHỮA, B - Công phụ tính P3, C - DANH SÁCH VẬT TƯ BÁN THÊM', 'Nút Lưu, Lưu và Gửi duyệt, Quay lại'],
       ck=[51, 54])
S3.add('Giá trị mặc định', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.'], '—',
       ['Dòng việc, ĐM công, SL bàn giao chép từ PGV-X', 'Đã hoàn thành chưa tích, % = 0, CK đề xuất = 0', 'Chấm công theo HRM điền sẵn',
        'Bảng B trống, Ghi chú trống'], ck=[53])
S3.add('Trường bắt buộc / không bắt buộc', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.'], '—',
       ['(*) ở Phiếu giao việc, Khách hàng, Người liên hệ (chỉ đọc)', 'Serial bắt buộc khi tích hoàn thành dòng bảo hành / lắp đặt',
        'Công phụ tính P3 và ĐM công (*) ở dòng P3', 'Ảnh bắt buộc chỉ khi có dòng hoàn thành 100%', 'Ghi chú không bắt buộc'], ck=[52])
S3.add('Bố cục form theo phiếu lắp đặt bàn giao', 'P1', ACC_T + '\nPGV-L: phiếu giao việc từ yêu cầu lắp đặt bàn giao, T thực hiện.',
       ['Mở màn Tạo của PGV-L.'], '—',
       ['Ô Hợp đồng (link), Địa chỉ lắp đặt', 'Bảng A - Hạng mục lắp đặt, bàn giao: Hàng hóa, Model, ĐVT, SL bàn giao, SL tính công khoán, % '
        'Hoàn thành, ĐM công, CK được tính dự kiến, Serial, Kết quả, Ghi chú'], ck=[51])
S3.add('Bố cục form theo phiếu giao việc khác', 'P2', ACC_T + '\nPGV-K: phiếu giao việc từ yêu cầu giao việc khác.', ['Mở màn Tạo của PGV-K.'],
       '—', ['Ô Phiếu YCGV khác (link)', 'Bảng A - TÍNH CÔNG DỊCH VỤ ĐÍNH KÈM: Dịch vụ đi kèm, ĐM công, CK đề xuất'], ck=[51])
S3.add('Lưu nháp thành công', 'P0', ACC_T, ['Mở màn Tạo của PGV-X.', 'Tích Đã hoàn thành dòng bảo hành 1, nhập serial SN-001.',
                                             'Thêm ảnh công trình và ảnh biên bản bàn giao (png 1MB).', 'Nhập Ghi chú, bấm Lưu.'],
       'Serial: SN-001; Ghi chú: "Đã thay linh kiện"',
       ['Không hỏi xác nhận', 'Báo "Tạo phiếu nhập kết quả thành công.", về danh sách',
        'Phiếu mới mã <mã công ty>.PNKQ.<năm><6 số>, nhãn xám "Đang tạo"', 'PGV-X chuyển "Đang nhập kết quả"'], ck=[55, 58, 59, 79])
S3.add('Lưu nháp khi chưa nhập kết quả nào', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Không đổi gì, bấm Lưu.'], '—',
       ['Lưu được (không có dòng 100% nên không bắt ảnh)', 'Phiếu Đang tạo'], ck=[56, 57])
S3.add('Dữ liệu sau lưu khớp chi tiết', 'P0', ACC_T + '\nVừa lưu PN-1 theo TC_03.009.', ['Mở chi tiết PN-1.'], '—',
       ['Serial SN-001, dòng 1 Đã hoàn thành, 2 ảnh, ghi chú đúng như đã nhập', 'Người tạo T, ngày tạo hiện tại'], ck=[58])
S3.add('Lịch sử tạo', 'P0', ACC_T + '\nVừa lưu PN-1.', ['Mở Lịch sử PN-1.', 'Mở Lịch sử PGV-X.'], '—',
       ['PN-1 có mốc "Tạo mới" của T', 'PGV-X có mốc "Thay đổi trạng thái" -> Đang nhập kết quả kèm mã PN-1'], ck=[60])
S3.add('Thiếu serial khi tích hoàn thành', 'P0', ACC_T, ['Mở màn Tạo của PGV-X.', 'Tích Đã hoàn thành dòng 1, để trống serial, bấm Lưu.'],
       '—', ['Ô serial viền đỏ, dưới ô ' + REQ, 'Thông báo ' + MISS, 'Không lưu'], ck=[61, 70, 80])
S3.add('Thiếu ảnh khi có dòng hoàn thành 100%', 'P0', ACC_T,
       ['Mở màn Tạo của PGV-X.', 'Tích hoàn thành dòng 1, nhập serial, không thêm ảnh, bấm Lưu.'], '—',
       ['Khối Ảnh công trình báo ' + G1, 'Khối Ảnh biên bản bàn giao báo ' + G2, 'Không lưu'], ck=[61, 80])
S3.add('Dòng công phụ P3 thiếu tên / ĐM công', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Bấm Thêm dòng ở bảng B, để trống, bấm Lưu.'], '—',
       ['Ô Công phụ tính P3 và ĐM công báo ' + REQ, 'Không lưu'], ck=[61])
S3.add('Báo mọi ô lỗi cùng lúc', 'P0', ACC_T, ['Mở màn Tạo của PGV-X.', 'Để thiếu serial dòng 1, thêm dòng P3 trống, CK đề xuất dòng 2 = 5, '
                                                                     'bấm Lưu.'], '—',
       ['Tất cả ô lỗi cùng tô đỏ trong 1 lần bấm', 'Màn cuộn tới ô lỗi đầu tiên'], ck=[61, 70])
S3.add('CK đề xuất vượt ĐM công', 'P0', ACC_T, ['Mở màn Tạo của PGV-X.', 'Nhập CK đề xuất duyệt dòng 1 = 1.5 (ĐM công 1.00).'],
       'CK đề xuất: 1.5', ['Báo ngay dưới ô ' + OVER, 'Bấm Lưu: thông báo ' + CHECK + ', không lưu'], ck=[62, 66, 81])
S3.add('CK đề xuất đúng bằng ĐM công', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Nhập CK đề xuất dòng 1 = 1.00, bấm Lưu.'], 'CK đề xuất: 1.00',
       ['Không báo lỗi, lưu được'], ck=[65])
S3.add('Ô số chặn chữ', 'P2', ACC_T, ['Mở màn Tạo của PGV-X.', 'Gõ "abc" vào ô CK đề xuất duyệt.'], 'abc',
       ['Ô không nhận chữ'], ck=[62, 63])
S3.add('Serial bằng 0 / trùng trong phiếu', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Tích 2 dòng, serial dòng 1 = 0, bấm Lưu.',
                                                          'Sửa dòng 1 = SN-9, dòng 2 = SN-9, bấm Lưu.'], 'Serial: 0; SN-9',
       ['Serial 0: "Không ghi nhận số 0"', 'Trùng: "Serial "SN-9" đang bị trùng trong danh sách"', 'Không lưu'], ck=[62, 67, 82])
S3.add('Serial đã dùng ở phiếu khác', 'P1', ACC_T + '\nSerial SN-100 đã ghi ở phiếu nhập kết quả khác.',
       ['Mở màn Tạo của PGV-X.', 'Nhập serial SN-100 ở dòng đã tích, bấm Lưu.'], 'Serial: SN-100',
       ['Hệ thống báo serial đã dùng, serial vừa nhập bị xóa để nhập lại', 'Không lưu'], ck=[67, 82])
S3.add('Số lượng vật tư bán thêm vượt Số lượng HĐ', 'P2', ACC_T, ['Mở màn Tạo của PGV-X.', 'Bảng C nhập Số lượng giao = SL HĐ + 1.'], '—',
       ['Dưới ô "Giá trị nhập vào không được vượt quá N."'], ck=[66])
S3.add('Khoảng trắng / chỉ khoảng trắng ở Ghi chú, serial', 'P2', ACC_T, ['Mở màn Tạo của PGV-X.', 'Serial dòng tích nhập "   ", Ghi chú '
                                                                                            '"  abc  ", bấm Lưu.'], '—',
       ['Serial chỉ khoảng trắng coi như trống: ' + REQ, 'Ghi chú lưu "abc"'], ck=[68, 69])
S3.add('Ghi chú không giới hạn ký tự', 'P2', ACC_T, ['Mở màn Tạo của PGV-X.', 'Dán Ghi chú 2.000 ký tự, bấm Lưu.'], 'Ghi chú 2.000 ký tự',
       ['Lưu đủ nội dung; ô chữ không có độ dài tối thiểu'], ck=[64, 65])
S3.add('Lỗi biến mất sau khi sửa', 'P1', ACC_T, ['Lưu lỗi thiếu serial như TC_03.013.', 'Nhập serial.'], '—',
       ['Viền đỏ và câu lỗi của ô đó mất ngay'], ck=[71])
S3.add('Tải ảnh sai định dạng / quá 5MB', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Bấm Thêm tài liệu, chọn tệp .exe.', 'Chọn ảnh 6MB.'],
       'tool.exe; anh_6MB.jpg', ['"File không hợp lệ"', '"Dung lượng tối đa 5MB"', 'Tệp không được thêm'], ck=[62])
S3.add('Tính công khoán khi nhập kết quả', 'P0', ACC_T,
       ['Mở màn Tạo của PGV-X.', 'Tích hoàn thành 2 dòng bảo hành (ĐM 1.00), nhập % = 50 dịch vụ bảo dưỡng (ĐM 2.00).',
        'Thêm dòng P3 ĐM công 0.5.'], '—',
       ['CK được tính dự kiến: 1.00, 1.00, 1.00', 'Công khoán chính 3.00, Công khoán phụ 0.50, Tổng công định mức 3.50 (ngày)'], ck=[55])
S3.add('Phiếu giao việc đã có phiếu nhập kết quả', 'P0', ACC_T + '\n' + PN1, ['Mở lại màn Tạo của PGV-X bằng đường dẫn đã lưu.', 'Bấm Lưu.'],
       '—', ['Báo ' + DUP, 'Không tạo phiếu thứ 2'], ck=[67, 102])
S3.add('Phiếu giao công tác chưa duyệt', 'P0', ACC_T + '\nPGV-Y: T thực hiện, phiếu giao công tác chưa duyệt.',
       ['Mở màn Tạo của PGV-Y bằng đường dẫn được gửi.', 'Bấm Lưu.'], '—', ['Báo ' + PCT, 'Không lưu'], ck=[61])
S3.add('Đóng khi chưa nhập', 'P1', ACC_T, ['Mở màn Tạo của PGV-X.', 'Bấm Quay lại.'], '—', ['Về màn trước ngay, không hỏi'], ck=[93])
S3.add('Đóng khi đã nhập: Thoát / Ở lại', 'P0', ACC_T, ['Mở màn Tạo, tích 1 dòng.', 'Bấm Quay lại.', 'Bấm Ở lại.', 'Bấm Quay lại, chọn Thoát.'],
       '—', ['Hộp "Thông tin chưa lưu": ' + UNSAVED, 'Ở lại: đóng hộp, dữ liệu giữ nguyên', 'Thoát: về màn trước, không tạo phiếu'],
       ck=[94, 96, 97])
S3.add('Rời trang bằng menu / không có nút X', 'P2', ACC_T, ['Mở màn Tạo, tích 1 dòng.', 'Bấm mục menu khác.'], '—',
       ['Hiện hộp Thông tin chưa lưu', 'Màn Tạo là trang, không có nút X'], ck=[95])
S3.add('Nhập rồi khôi phục giá trị ban đầu', 'P2', ACC_T, ['Mở màn Tạo, tích dòng 1 rồi bỏ tích.', 'Bấm Quay lại.'], '—',
       ['Không hỏi Thông tin chưa lưu (dữ liệu như lúc mở)'], ck=[98, 99])
S3.add('Mở form lâu rồi lưu', 'P2', ACC_T + '\nTrong lúc T mở form, PGV-X được người khác nhập kết quả.', ['Để form 30 phút, bấm Lưu.'], '—',
       ['Báo ' + DUP + ', không tạo trùng'], ck=[100])
S3.add('Bấm Lưu liên tục', 'P1', ACC_T, ['Mở màn Tạo hợp lệ, bấm Lưu 3 lần nhanh.'], '—',
       ['Nút khóa trong lúc lưu', 'Chỉ 1 phiếu được tạo'], ck=[101])
S3.add('Hai tab cùng tạo cho 1 phiếu giao việc', 'P1', ACC_T, ['Mở màn Tạo PGV-X ở 2 tab.', 'Tab 1 bấm Lưu, tab 2 bấm Lưu.'], '—',
       ['Tab 1 thành công', 'Tab 2 báo ' + DUP], ck=[102])
S3.add('Hàng lắp đặt chưa xuất kho đủ', 'P2', ACC_T + '\nPGV-L có hàng chưa xuất kho đủ số lượng.', ['Mở màn Tạo PGV-L, nhập kết quả, bấm Lưu.'],
       '—', ['Hộp "Cảnh báo !" liệt kê hàng chưa có phiếu xuất kho đủ'], ck=[61])

# ===================================================================== IV. CHỈNH SỬA
S4 = Sec(4)
S4.add('Mở màn Sửa từ danh sách', 'P0', ADMIN + '\n' + P123, [MENU, 'Ở dòng 009123 bấm Sửa (bút).'], '—',
       ['Mở trang "Sửa phiếu nhập kết quả: TPE.PNKQ.2026009123"', 'Dữ liệu điền đúng lần lưu trước (kết quả, serial, ảnh kèm dung lượng, '
        'ghi chú)'], ck=[103, 104])
S4.add('Trường được / không được sửa', 'P1', ADMIN + '\n' + P123, ['Mở màn Sửa 009123.'], '—',
       ['Không sửa: Phiếu giao việc, chứng từ nguồn, Khách hàng, Người liên hệ, ĐM công, SL bàn giao',
        'Sửa được: kết quả, %, serial, CK đề xuất, giờ điều chỉnh, ảnh, công phụ P3, ghi chú'], ck=[105])
S4.add('Các nút màn Sửa', 'P2', ADMIN + '\n' + P123, ['Mở màn Sửa 009123.'], '—', ['Nút Lưu, Lưu và Gửi duyệt, Quay lại'], ck=[106])
S4.add('Sửa 1 trường', 'P0', ACC_T + '\n' + PN1, ['Đăng nhập T, mở Sửa PN-1.', 'Đổi Ghi chú, bấm Lưu.'], 'Ghi chú: "Bổ sung"',
       ['Báo "Chỉnh sửa phiếu nhập kết quả thành công.", về danh sách', 'Chi tiết hiện ghi chú mới, các trường khác giữ nguyên',
        'Phiếu vẫn Đang tạo'], ck=[107, 109, 110])
S4.add('Sửa nhiều trường và bảng con', 'P1', ACC_T + '\n' + PN1, ['Mở Sửa PN-1.', 'Tích dòng 2 + serial SN-002, thêm dòng P3, đổi giờ checkout, '
                                                                                'bấm Lưu.'], '—',
       ['Lưu thành công, chi tiết đúng mọi thay đổi', 'Tổng công tính lại'], ck=[108, 110])
S4.add('Ngày / người cập nhật', 'P1', ACC_T + '\n' + PN1, ['Sửa PN-1, lưu.', 'Xem dòng PN-1 trên danh sách.'], '—',
       ['Người cập nhật T, Ngày cập nhật = thời điểm lưu'], ck=[111])
S4.add('Lịch sử sửa', 'P0', ACC_T + '\n' + PN1, ['Sửa Ghi chú và serial PN-1, lưu.', 'Mở Lịch sử PN-1.'], '—',
       ['Mốc "Thay đổi thông tin" ghi Ghi chú cũ -> mới và bảng thiết bị bảo hành (serial) cũ -> mới'], ck=[112])
S4.add('Lỗi kiểm tra khi sửa', 'P0', ACC_T + '\n' + PN1, ['Mở Sửa PN-1.', 'Xóa serial dòng đã tích, CK đề xuất vượt ĐM công, bấm Lưu.'], '—',
       ['Serial: ' + REQ, 'CK: ' + OVER, 'Không lưu'], ck=[113, 114, 115, 117])
S4.add('Lỗi biến mất khi sửa hợp lệ', 'P2', ACC_T + '\n' + PN1, ['Gây lỗi như TC_04.008.', 'Nhập lại serial, CK hợp lệ.'], '—',
       ['Viền đỏ, câu lỗi mất ngay'], ck=[118])
S4.add('Sửa trùng phiếu giao việc khác', 'P2', ACC_T + '\n' + PN1, ['Mở Sửa PN-1, bấm Lưu.'], '—',
       ['Không báo trùng với chính phiếu PN-1 (chỉ trùng khi phiếu giao việc có phiếu khác)'], ck=[116])
S4.add('Mở không thay đổi / đổi rồi trả về', 'P2', ACC_T + '\n' + PN1, ['Mở Sửa PN-1, bấm Quay lại.', 'Mở lại, đổi Ghi chú rồi trả về như cũ, '
                                                                                         'bấm Quay lại.'], '—',
       ['Về màn trước, không hỏi Thông tin chưa lưu'], ck=[119, 120])
S4.add('Đóng khi đã đổi: Thoát / Ở lại', 'P1', ACC_T + '\n' + PN1, ['Mở Sửa PN-1, đổi Ghi chú.', 'Bấm Quay lại, chọn Ở lại.',
                                                                    'Bấm Quay lại, chọn Thoát.'], '—',
       ['Hộp ' + UNSAVED, 'Ở lại giữ dữ liệu đang sửa', 'Thoát: phiếu không đổi, không ghi lịch sử'], ck=[121, 122, 123, 124, 125])
S4.add('Không sửa được phiếu đã gửi duyệt', 'P0', ADMIN + '\n' + P122, [MENU, 'Xem dòng 009122.', 'Mở thẳng đường dẫn Sửa của 009122.'], '—',
       ['Không có nút Sửa', 'Mở thẳng: chuyển trang không tìm thấy'], ck=[126, 290])
S4.add('Sửa phiếu Không duyệt kết quả', 'P0', ACC_T + '\nPN-2 của T vừa bị Không duyệt kết quả.', ['Mở Sửa PN-2, sửa serial, bấm Lưu.'], '—',
       ['Lưu thành công', 'PN-2 về "Đang tạo", chỉ T thấy'], ck=[107])
S4.add('Phiếu bị người khác đổi trạng thái trong lúc sửa', 'P1', ACC_T + '\nT mở Sửa PN-1; tab khác T bấm Lưu và Gửi duyệt PN-1.',
       ['Ở tab đầu bấm Lưu.'], '—', ['Báo ' + CONFLICT, 'Không ghi đè'], ck=[128])
S4.add('Phiếu bị xóa trong lúc sửa', 'P2', ACC_T + '\nT mở Sửa PN-1 ở 2 tab; tab 2 xóa PN-1.', ['Tab 1 bấm Lưu.'], '—',
       ['Báo "Không tìm thấy phiếu nhập kết quả" hoặc ' + CONFLICT + ', không tạo lại phiếu'], ck=[127])
S4.add('Sửa không đổi phiếu giao việc liên kết', 'P2', ACC_T + '\n' + PN1, ['Sửa PN-1, lưu.', 'Mở PGV-X.'], '—',
       ['PN-1 vẫn gắn PGV-X; PGV-X vẫn "Đang nhập kết quả"'], ck=[129])

# ===================================================================== V. XÓA
S5 = Sec(5)
S5.add('Nút Xóa chỉ hiện đúng điều kiện', 'P0', ADMIN + '\n' + P123 + '\n' + P122, [MENU, 'Xem cột Hành động dòng 009123, 009122.'], '—',
       ['009123 (DNS Admin lập, Đang tạo): có Xóa (thùng rác đỏ)', '009122 (Chờ duyệt): không có Xóa'], ck=[130])
S5.add('Hộp xác nhận xóa', 'P1', ADMIN + '\n' + P123, [MENU, 'Bấm Xóa dòng 009123.'], '—',
       ['Hộp "Xác nhận xóa": "Bạn có chắc muốn xóa bản ghi này không?"', 'Nút Xóa, Hủy, (x)'], ck=[131, 132])
S5.add('Hộp xác nhận từ chi tiết', 'P2', ADMIN + '\n' + P123, ['Mở chi tiết 009123, bấm Xóa.'], '—',
       ['Câu "Bạn có chắc muốn xóa phiếu nhập kết quả \'TPE.PNKQ.2026009123\'?"'], ck=[132])
S5.add('Xóa thành công', 'P0', ACC_T + '\n' + PN1, ['Đăng nhập T.', MENU, 'Bấm Xóa dòng PN-1, bấm Xóa trong hộp.'], '—',
       ['Báo "Xóa thành công."', 'PN-1 mất khỏi danh sách, tổng giảm 1', 'PGV-X về "Chờ thực hiện", nhập kết quả lại được'],
       ck=[133, 139, 140, 141])
S5.add('Hủy xóa', 'P0', ACC_T + '\n' + PN1, ['Bấm Xóa dòng PN-1.', 'Bấm Hủy; lặp lại bấm (x).'], '—',
       ['Hộp đóng, PN-1 còn nguyên, trạng thái không đổi'], ck=[134])
S5.add('Xóa phiếu có dòng con', 'P1', ACC_T + '\nPN-1 có 2 dòng kết quả, 2 ảnh, 1 dòng P3.', ['Xóa PN-1.', 'Mở lại màn Tạo của PGV-X.'], '—',
       ['Xóa hẳn phiếu và dòng con, gỡ tiến độ', 'Màn Tạo không còn kết quả cũ'], ck=[136, 141])
S5.add('Không xóa được phiếu đã gửi / đã duyệt', 'P0', ADMIN + '\n' + P122 + '\n' + P124, [MENU, 'Xem 009122, 009124.'], '—',
       ['Không có nút Xóa (phiếu đã gửi duyệt / đã duyệt coi như đang được dùng)'], ck=[135, 137])
S5.add('Phiếu đã bị xóa / đổi trạng thái ở tab khác', 'P1', ACC_T + '\nPN-1 mở ở 2 tab; tab 2 đã xóa PN-1.', ['Tab 1 bấm Xóa PN-1, xác nhận.'],
       '—', ['Báo "Không tìm thấy phiếu nhập kết quả" hoặc ' + CONFLICT, 'Danh sách nạp lại'], ck=[138])
S5.add('Xóa phiếu Không duyệt kết quả', 'P1', ACC_T + '\nPN-2 của T Không duyệt kết quả.', ['Xóa PN-2.'], '—',
       ['Xóa thành công, phiếu giao việc của PN-2 về Chờ thực hiện'], ck=[133, 141])
S5.add('Lịch sử phiếu giao việc khi xóa', 'P2', ACC_T + '\nVừa xóa PN-1.', ['Mở Lịch sử PGV-X.'], '—',
       ['Mốc "Thay đổi trạng thái" -> Chờ thực hiện kèm mã PN-1'], ck=[141])

# ===================================================================== VI. GỬI DUYỆT
S6 = Sec(6)
S6.add('Hộp xác nhận Lưu và Gửi duyệt', 'P0', ACC_T, ['Mở màn Tạo PGV-X, tích hoàn thành dòng 1 + serial + 2 ảnh.', 'Bấm Lưu và Gửi duyệt.'],
       '—', ['Hộp "Xác nhận lưu và gửi duyệt": "Lưu và gửi duyệt phiếu nhập kết quả của phiếu giao việc \'<mã PGV-X>\'? Phiếu sẽ chuyển sang '
             'trạng thái Chờ duyệt kết quả."', 'Nút Lưu và Gửi duyệt, Hủy, (x)'], ck=[86])
S6.add('Gửi duyệt thành công từ màn Tạo', 'P0', ACC_T, ['Như TC_06.001, bấm Lưu và Gửi duyệt trong hộp.'], '—',
       ['Báo "Tạo phiếu nhập kết quả thành công.", về danh sách', 'Phiếu nhãn cam "Chờ duyệt kết quả"', 'PGV-X "Đã nhập kết quả"',
        'Nút Sửa, Xóa không còn'], ck=[86, 92])
S6.add('Gửi duyệt từ màn Sửa', 'P0', ACC_T + '\n' + PN1, ['Mở Sửa PN-1, bấm Lưu và Gửi duyệt, xác nhận.'], '—',
       ['Báo "Chỉnh sửa phiếu nhập kết quả thành công."', 'PN-1 "Chờ duyệt kết quả"'], ck=[86])
S6.add('Không dòng nào hoàn thành', 'P1', ACC_T, ['Mở màn Tạo PGV-X, không tích dòng nào.', 'Bấm Lưu và Gửi duyệt.'], '—',
       ['Hộp hỏi ' + NOTDONE], ck=[86])
S6.add('Thiếu bắt buộc / sai định dạng khi gửi', 'P0', ACC_T, ['Mở màn Tạo PGV-X, tích dòng 1 không serial, CK vượt ĐM công.',
                                                               'Bấm Lưu và Gửi duyệt.'], '—',
       ['Không hiện hộp xác nhận', 'Tô đỏ ô lỗi, báo ' + MISS + ' / ' + CHECK], ck=[87, 88])
S6.add('Trùng phiếu khi gửi', 'P1', ACC_T + '\n' + PN1, ['Mở màn Tạo PGV-X bằng đường dẫn cũ, Lưu và Gửi duyệt, xác nhận.'], '—',
       ['Báo ' + DUP], ck=[89])
S6.add('Hủy gửi duyệt', 'P0', ACC_T, ['Mở hộp xác nhận như TC_06.001.', 'Bấm Hủy; lặp lại bấm (x).'], '—',
       ['Hộp đóng, form giữ nguyên dữ liệu, không lưu'], ck=[90, 91])
S6.add('Thông báo cho người duyệt', 'P0', ACC_T + '\n' + ACC_D + '\n' + ACC_D4, ['T gửi duyệt phiếu PN-3 (công ty 1).', 'D, D4 xem chuông thông '
                                                                                                                   'báo.'], '—',
       ['D nhận "[PNKQ] Chờ duyệt: <mã PN-3>", bấm mở chi tiết PN-3', 'D4 (khác công ty) không nhận'], ck=[86])
S6.add('Phiếu xuất hiện ở lối vào chờ duyệt', 'P0', ACC_D + '\nT vừa gửi PN-3.', ['Đăng nhập D.', WAIT], '—',
       ['Có PN-3 trạng thái Chờ duyệt kết quả'], ck=[92])
S6.add('Lịch sử khi gửi duyệt', 'P1', ACC_T + '\nVừa gửi PN-3.', ['Mở Lịch sử PN-3 và PGV của PN-3.'], '—',
       ['PN-3: "Thay đổi trạng thái" -> Chờ duyệt kết quả', 'PGV: -> Đã nhập kết quả kèm mã PN-3'], ck=[86])

# ===================================================================== VII. DUYỆT PHIẾU
S7 = Sec(7)
S7.add('Điều kiện hiện nút Duyệt kết quả', 'P0', ADMIN + '\n' + P122 + '\n' + P124 + '\n' + P054, [MENU, 'Xem cột Hành động 009122, 009124, '
                                                                                                      '009054.'], '—',
       ['009122 (Chờ duyệt): có Duyệt kết quả (dấu tích tròn)', '009124 (Đã duyệt): không có',
        '009054 (Đang duyệt): Tiếp tục duyệt chỉ hiện với người đã lưu phiếu duyệt nháp'], ck=[300])
S7.add('Mở chế độ duyệt', 'P0', ACC_D, ['Đăng nhập D.', WAIT, 'Bấm Duyệt kết quả ở dòng PN-2.'], '—',
       ['Trang "Duyệt kết quả phiếu nhập kết quả: <mã PN-2>"', 'Ô Ngày bàn giao (*) mặc định hôm nay', 'Cột CK duyệt (*) điền sẵn',
        'Nút Lưu, Duyệt, Không duyệt, Quay lại'], ck=[300])
S7.add('Hộp xác nhận duyệt phiếu từ hợp đồng / bảo hành', 'P0', ACC_D, ['Mở chế độ duyệt PN-2 (từ hợp đồng), bấm Duyệt.'], '—',
       ['Hộp "Xác nhận duyệt": "Duyệt kết quả phiếu nhập kết quả \'<mã PN-2>\'? Phiếu duyệt kết quả sẽ chuyển sang Chờ hạch toán và gửi đến '
        'Kế toán kho."', 'Nút Duyệt, Hủy'], ck=[301])
S7.add('Hộp xác nhận duyệt phiếu loại khác / không dòng hoàn thành', 'P2', ACC_D + '\nPN-4: từ yêu cầu giao việc khác; PN-5: không dòng nào '
                                                                                   'hoàn thành.', ['Mở chế độ duyệt PN-4, bấm Duyệt.',
                                                                                                   'Mở chế độ duyệt PN-5, bấm Duyệt.'],
       '—', ['PN-4: "…sẽ chuyển sang Đã hạch toán."', 'PN-5: ' + NOTDONE], ck=[301])
S7.add('Duyệt thành công', 'P0', ACC_D, ['Mở chế độ duyệt PN-2, bấm Duyệt, xác nhận.'], '—',
       ['Báo "Duyệt kết quả thành công.", về danh sách', 'PN-2 nhãn xanh lá "Đã duyệt kết quả", có Người duyệt D, Ngày duyệt',
        'Phiếu giao việc của PN-2 "Đã duyệt kết quả"'], ck=[302, 305, 312])
S7.add('Thiếu Ngày bàn giao', 'P0', ACC_D, ['Mở chế độ duyệt PN-2, xóa Ngày bàn giao, bấm Duyệt.'], '—',
       ['Ô Ngày bàn giao đỏ: ' + HAND, 'Không hiện hộp xác nhận'], ck=[303])
S7.add('CK duyệt vượt ĐM công', 'P0', ACC_D, ['Mở chế độ duyệt PN-2, CK duyệt dòng 1 = 1.5 (ĐM 1.00), bấm Duyệt.'], 'CK duyệt: 1.5',
       ['Dưới ô ' + OVER_A, 'Không duyệt'], ck=[303, 304])
S7.add('Chặn người duyệt có nhân viên còn hàng quá hạn', 'P2', ACC_D + '\nD là trưởng phòng có nhân viên còn hàng quá hạn.',
       ['Mở chế độ duyệt PN-2, bấm Duyệt, xác nhận.'], '—', ['Báo chặn, hiện cửa sổ danh sách nhân viên quá hạn', 'PN-2 giữ Chờ duyệt'],
       ck=[304])
S7.add('Lưu phiếu duyệt nháp rồi Tiếp tục duyệt', 'P0', ACC_D, ['Mở chế độ duyệt PN-2, sửa CK duyệt, bấm Lưu.',
                                                                'Ở danh sách bấm Tiếp tục duyệt ở PN-2.'], '—',
       ['Báo "Lưu phiếu duyệt kết quả thành công.", không hỏi xác nhận', 'PN-2 "Đang duyệt kết quả", phiếu giao việc "Đang duyệt kết quả"',
        'Tiếp tục duyệt mở lại đúng CK duyệt đã lưu'], ck=[305, 306])
S7.add('Dữ liệu sau duyệt', 'P0', ACC_D + '\nVừa duyệt PN-2.', ['Mở chi tiết PN-2.'], '—',
       ['Khối "Kết quả duyệt": Số phiếu duyệt kết quả, Ngày bàn giao, CK được duyệt', 'Phiếu duyệt kết quả trạng thái Chờ hạch toán'],
       ck=[306])
S7.add('Ảnh hưởng chứng từ liên quan', 'P1', ACC_D + '\nVừa duyệt PN-2 (từ hợp đồng HĐ-X).', ['Mở chi tiết HĐ-X.'], '—',
       ['Tiến độ / serial hợp đồng cập nhật theo kết quả duyệt'], ck=[307])
S7.add('Thông báo sau duyệt', 'P1', ACC_D + '\nVừa duyệt PN-2.', ['T xem chuông thông báo, bấm vào.'], '—',
       ['T nhận "[PNKQ] Đã duyệt: <mã PN-2>"', 'Bấm mở đúng chi tiết PN-2', 'Kế toán kho nhận thông báo (phiếu Chờ hạch toán)'],
       ck=[308, 309])
S7.add('Hủy thao tác duyệt', 'P0', ACC_D, ['Mở chế độ duyệt PN-2, bấm Duyệt, bấm Hủy.'], '—',
       ['Hộp đóng, PN-2 vẫn Chờ duyệt kết quả, không có phiếu duyệt'], ck=[310])
S7.add('Không duyệt lại phiếu đã duyệt', 'P0', ACC_D + '\nPN-2 đã duyệt; D mở chế độ duyệt PN-2 ở tab cũ trước đó.',
       ['Ở tab cũ bấm Duyệt, xác nhận.'], '—',
       ['Báo "Phiếu nhập kết quả này đã có phiếu duyệt kết quả. Vui lòng load lại trang" hoặc ' + CONFLICT, 'Không tạo phiếu duyệt thứ 2'],
       ck=[311])
S7.add('Lịch sử duyệt', 'P1', ACC_D + '\nVừa duyệt PN-2.', ['Mở Lịch sử PN-2.'], '—',
       ['Mốc "Thay đổi trạng thái" -> Đã duyệt kết quả, người thực hiện D, thời gian duyệt'], ck=[312])
S7.add('Mở chế độ duyệt khi phiếu đã đổi trạng thái', 'P2', ACC_D + '\nPN-2 vừa bị người khác Không duyệt.', ['Bấm Duyệt kết quả ở dòng cũ.'],
       '—', ['Báo ' + CONFLICT + ', chuyển về chi tiết'], ck=[311])

# ===================================================================== VIII. KHÔNG DUYỆT
S8 = Sec(8)
S8.add('Điều kiện hiện nút Không duyệt', 'P0', ADMIN + '\n' + P122 + '\n' + P124, [MENU, 'Xem cột Hành động 009122, 009124.'], '—',
       ['009122: có Không duyệt kết quả (dấu × tròn đỏ)', '009124 (Đã duyệt): không có'], ck=[313])
S8.add('Hộp xác nhận không duyệt', 'P0', ACC_D, ['Đăng nhập D, bấm Không duyệt kết quả ở PN-2.'], '—',
       ['Hộp "Xác nhận không duyệt": "Bạn chắc chắn không duyệt kết quả này?"', 'Ô Lý do không duyệt (*) gợi ý "Nhập lý do không duyệt"',
        'Nút Không duyệt, Hủy'], ck=[314])
S8.add('Không duyệt thành công', 'P0', ACC_D, ['Mở hộp như TC_08.002, nhập lý do, bấm Không duyệt.'], 'Lý do: "Thiếu ảnh biên bản"',
       ['Báo "Không duyệt thành công.", về danh sách', 'PN-2 nhãn đỏ "Không duyệt kết quả"', 'T thấy lại nút Sửa, Xóa'],
       ck=[315, 318])
S8.add('Bỏ trống lý do', 'P0', ACC_D, ['Mở hộp, để trống lý do (hoặc chỉ khoảng trắng), bấm Không duyệt.'], '—',
       ['Dưới ô ' + REASON, 'Hộp vẫn mở, phiếu không đổi'], ck=[316])
S8.add('Lý do dài', 'P2', ACC_D, ['Mở hộp, dán lý do 1.000 ký tự, bấm Không duyệt.'], 'Lý do 1.000 ký tự',
       ['Lưu đủ lý do, hiện đủ ở Lịch sử'], ck=[317])
S8.add('Lý do hiện ở Lịch sử', 'P1', ACC_D + '\nVừa không duyệt PN-2.', ['Mở chi tiết PN-2.', 'Mở Lịch sử PN-2.'], '—',
       ['Chi tiết không có khối lý do', 'Lịch sử có "Trạng thái: Chờ duyệt kết quả -> Không duyệt kết quả", "Lý do: Thiếu ảnh biên bản", người D, '
        'thời gian'], ck=[319, 324])
S8.add('Không duyệt phiếu Đang duyệt kết quả', 'P0', ACC_D + '\nPN-2 Đang duyệt kết quả (D đã Lưu phiếu duyệt nháp).',
       ['Ở chế độ duyệt bấm Không duyệt, nhập lý do, xác nhận.'], '—',
       ['PN-2 "Không duyệt kết quả"', 'Phiếu duyệt nháp bị xóa', 'Phiếu giao việc từ Đang duyệt kết quả về "Đã nhập kết quả"'], ck=[320])
S8.add('Không duyệt phiếu Chờ duyệt: phiếu giao việc giữ nguyên', 'P1', ACC_D, ['Không duyệt PN-2 khi đang Chờ duyệt.', 'Mở phiếu giao việc '
                                                                                                                  'của PN-2.'], '—',
       ['Phiếu giao việc vẫn "Đã nhập kết quả" (giữ như hệ thống cũ)'], ck=[320])
S8.add('Thông báo cho người lập', 'P1', ACC_D + '\nVừa không duyệt PN-2.', ['T xem chuông thông báo.'], '—',
       ['T nhận "[PNKQ] Không duyệt: <mã PN-2>" kèm người duyệt, lý do; bấm mở chi tiết'], ck=[321])
S8.add('Hủy không duyệt', 'P0', ACC_D, ['Mở hộp, nhập lý do, bấm Hủy.'], '—', ['Hộp đóng, PN-2 vẫn Chờ duyệt kết quả'], ck=[322])
S8.add('Không duyệt lại phiếu đã xử lý', 'P0', ACC_D + '\nPN-2 đã được duyệt ở tab khác.', ['Ở tab cũ bấm Không duyệt, nhập lý do, xác nhận.'],
       '—', ['Báo ' + CONFLICT, 'Phiếu giữ Đã duyệt kết quả'], ck=[323])
S8.add('Không duyệt khi không có quyền', 'P1', ACC_D4, ['Đăng nhập D4, mở chi tiết PN-2 bằng đường dẫn được gửi.'], '—',
       ['Không có nút Không duyệt'], ck=[313])

# ===================================================================== IX. LỊCH SỬ
S9 = Sec(9)
S9.add('Mở cửa sổ lịch sử', 'P0', ADMIN + '\n' + P122, [MENU, 'Bấm Lịch sử (đồng hồ) dòng 009122.'], '—',
       ['Cửa sổ "Lịch sử thay đổi: TPE.PNKQ.2026009122"', 'Mỗi mốc: thời điểm dd/mm/yyyy hh:mm, hành động, "Người thực hiện: <tên> — <phòng '
                                                         'ban>"', 'Mới nhất ở trên'],
       ck=[162, 163, 164, 165, 166, 167])
S9.add('Nội dung mốc Thay đổi thông tin', 'P0', ACC_T + '\nPN-1 đã sửa serial và ghi chú.', ['Mở Lịch sử PN-1.'], '—',
       ['Tên trường / bảng, giá trị cũ -> mới'], ck=[168, 177, 178, 183])
S9.add('Mốc Tạo mới', 'P1', ACC_T + '\nPN-1 vừa tạo.', ['Mở Lịch sử PN-1.'], '—', ['Mốc "Tạo mới" của T'], ck=[176])
S9.add('Lọc theo loại hành động / người / thời gian', 'P1', ADMIN + '\n' + P122,
       ['Mở Lịch sử 009122, bấm Bộ lọc.', 'Chọn Loại hành động "Thay đổi trạng thái".', 'Thêm Người thực hiện, Từ ngày – Đến ngày.'], '—',
       ['Mỗi ô chọn lọc ngay', 'Kết hợp đúng mọi điều kiện'], ck=[169, 170, 171, 172, 175])
S9.add('Không có mốc phù hợp / Làm mới', 'P2', ADMIN, ['Mở Lịch sử, lọc khoảng ngày không có mốc.', 'Bấm Làm mới.'], '—',
       ['"Không có lịch sử phù hợp bộ lọc."', 'Làm mới hiện lại đủ mốc'], ck=[173, 174])
S9.add('Phiếu cũ chưa có mốc', 'P2', ADMIN + '\nPhiếu lập ở hệ thống cũ trước khi chuyển.', ['Mở Lịch sử phiếu đó.'], '—',
       ['"Chưa có lịch sử thao tác nào."'], ck=[173])
S9.add('Không ghi mốc khi không thay đổi', 'P1', ACC_T + '\n' + PN1, ['Mở Sửa PN-1, không đổi, bấm Lưu.', 'Xem, lọc, in, xuất danh sách.',
                                                                      'Mở Lịch sử PN-1.'], '—',
       ['Không có mốc Thay đổi thông tin mới', 'Xem / lọc / in / xuất không ghi mốc'], ck=[182])
S9.add('Đóng cửa sổ', 'P2', ADMIN, [MENU, 'Sang trang 3, mở Lịch sử 1 dòng, bấm Đóng; lặp lại bấm (x).'], '—',
       ['Cửa sổ đóng, danh sách giữ trang 3 và bộ lọc'], ck=[184, 185])
S9.add('Khối Lịch sử ở chi tiết', 'P2', ADMIN + '\n' + P122, ['Mở chi tiết 009122, bấm Xem lịch sử.'], '—',
       ['Hiện cùng nội dung với cửa sổ ở danh sách, có Làm mới, Bộ lọc, Thu gọn'], ck=[162])

# ===================================================================== X. XEM CHI TIẾT
S10 = Sec(10)
S10.add('Mở chi tiết từ danh sách', 'P0', ADMIN + '\n' + P122, [MENU, 'Bấm số phiếu TPE.PNKQ.2026009122.'], '—',
        ['Trang "Chi tiết phiếu nhập kết quả: TPE.PNKQ.2026009122" kèm nhãn cam "Chờ duyệt kết quả"', 'Mở trong cùng tab (trang, không '
                                                                                                         'phải popup)'],
        ck=[186, 187])
S10.add('Đủ khối và khớp dữ liệu', 'P0', ADMIN + '\n' + P122, ['Mở chi tiết 009122.'], '—',
        ['Thông tin khách hàng, Chấm công, File ảnh, bảng A theo loại, B công phụ P3, Tổng công định mức, C vật tư bán thêm, Lịch sử',
         'Khách hàng, phiếu giao việc, phiếu bảo hành khớp dòng danh sách'], ck=[188, 189, 190])
S10.add('Chỉ đọc, không có nút Lưu', 'P1', ADMIN + '\n' + P122, ['Mở chi tiết 009122, thử gõ vào Ghi chú, serial.'], '—',
        ['Mọi ô khóa', 'Không có nút Lưu'], ck=[191, 192])
S10.add('Nút chân trang theo điều kiện', 'P0', ADMIN + '\n' + P123 + '\n' + P122, ['Mở chi tiết 009123.', 'Mở chi tiết 009122.'], '—',
        ['009123: Sửa, Xóa, Quay lại', '009122: Duyệt kết quả, Không duyệt, Quay lại'], ck=[193])
S10.add('Chi tiết phiếu đã duyệt', 'P1', ADMIN + '\n' + P124, ['Mở chi tiết 009124.'], '—',
        ['Có khối "Kết quả duyệt" (Số phiếu duyệt kết quả, Ngày bàn giao, CK được duyệt)', 'Chỉ có nút Quay lại'], ck=[193])
S10.add('Chi tiết phiếu lắp đặt / giao việc khác', 'P2', ADMIN + '\n' + P125 + '\n' + P127, ['Mở chi tiết 009125, 009127.'], '—',
        ['009125: bảng Hạng mục lắp đặt, bàn giao', '009127: bảng Dịch vụ đính kèm'], ck=[189])
S10.add('Khu vực lịch sử', 'P2', ADMIN + '\n' + P122, ['Mở chi tiết 009122, bấm Xem lịch sử.'], '—', ['Hiện các mốc của phiếu'], ck=[195])
S10.add('Quay lại giữ trang và bộ lọc', 'P1', ADMIN, [MENU, 'Lọc Trạng thái, sang trang 2.', 'Mở chi tiết 1 phiếu, bấm Quay lại.'], '—',
        ['Về danh sách, giữ bộ lọc (trong 10 phút)'], ck=[196, 197])
S10.add('Mở thẳng đường dẫn chi tiết', 'P2', ADMIN + '\n' + P122, ['Dán đường dẫn chi tiết 009122 vào tab mới, bấm Quay lại.'], '—',
        ['Về danh sách Phiếu nhập kết quả'], ck=[196])
S10.add('Phiếu không tồn tại / Đang tạo của người khác', 'P0', ADMIN + '\n' + PN1, ['Mở đường dẫn chi tiết PN-1.', 'Mở đường dẫn số phiếu không '
                                                                                                      'tồn tại.'], '—',
        ['Cả 2 chuyển trang không tìm thấy'], ck=[188])

# ===================================================================== XI. IN DANH SÁCH
S11 = Sec(11)
S11.add('Xem trước bản in', 'P0', ADMIN, [MENU, ADV, 'Lọc Trạng thái "Chờ duyệt kết quả".', 'Bấm In danh sách.'], '—',
        ['Cửa sổ "Xem trước danh sách phiếu nhập kết quả"', 'Tiêu đề "DANH SÁCH PHIẾU NHẬP KẾT QUẢ", khổ ngang, letterhead',
         'Chỉ phiếu Chờ duyệt kết quả, đúng thứ tự trên màn'])
S11.add('Cột và chỗ ký trên bản in', 'P1', ADMIN, ['Mở xem trước như TC_11.001.'], '—',
        ['Cột STT, Số phiếu nhập kết quả, Số phiếu giao việc, Số hợp đồng, Số phiếu Y/C, Khách hàng, Người tạo, Ngày tạo, Người duyệt, …',
         'Chỗ ký "Ngày ..... Tháng ...... Năm .....", Người lập + họ tên người in'])
S11.add('Vượt 2.000 dòng', 'P0', ADMIN, [MENU, 'Không lọc, bấm In danh sách.'], '—',
        ['Không dựng bản in, ẩn nút In', 'Câu "Danh sách có 8977 dòng, vượt mức in tối đa 2,000 dòng nên chưa in được. Vui lòng thu hẹp bộ '
                                          'lọc…"'])
S11.add('Bấm In', 'P1', ADMIN, ['Mở xem trước như TC_11.001, bấm In.'], '—', ['Mở hộp thoại in của trình duyệt'])
S11.add('In khi không có dòng / đóng', 'P2', ADMIN, [MENU, 'Lọc không có kết quả, bấm In danh sách.', 'Bấm (x).'], '—',
        ['Bản in chỉ có tiêu đề cột', 'Cửa sổ đóng'])

# ===================================================================== XII. TÙY CHỈNH CỘT
S12 = Sec(12)
S12.add('Mở cửa sổ Tùy chỉnh cột', 'P1', ADMIN, [MENU, 'Bấm Cấu hình cột hiển thị.'], '—',
        ['Cửa sổ "Tuỳ chỉnh cột", 14 cột đều tích', 'Dòng "Đang chọn 14/14 cột"'], ck=[198, 199, 200])
S12.add('Ẩn / hiện cột', 'P0', ADMIN, ['Mở Tùy chỉnh cột, bỏ tích Người cập nhật, Ngày cập nhật, bấm Lưu.', 'Mở lại, tích lại, Lưu.'], '—',
        ['Báo "Cập nhật thành công"', 'Bảng ẩn / hiện đúng 2 cột'], ck=[201, 202, 206])
S12.add('Cột khóa không ẩn', 'P1', ADMIN, ['Mở Tùy chỉnh cột.'], '—',
        ['STT, Số phiếu nhập kết quả, Hành động có ổ khóa, không bỏ tích, không kéo được'], ck=[203, 205])
S12.add('Kéo đổi thứ tự cột', 'P1', ADMIN, ['Mở Tùy chỉnh cột, kéo Trạng thái lên sau Số phiếu nhập kết quả, Lưu.'], '—',
        ['Bảng hiện Trạng thái ở vị trí mới'], ck=[204])
S12.add('Chọn tất cả / Bỏ chọn hết', 'P2', ADMIN, ['Mở Tùy chỉnh cột, bấm Bỏ chọn hết, rồi Chọn tất cả.'], '—',
        ['Bỏ / tích mọi cột không khóa; cột khóa giữ tích'], ck=[201, 202])
S12.add('Đóng không lưu', 'P1', ADMIN, ['Mở Tùy chỉnh cột, bỏ tích vài cột, bấm Đóng.'], '—', ['Bảng giữ cấu hình cũ'], ck=[207])
S12.add('Ghi nhớ sau F5 và theo tài khoản', 'P1', ADMIN + '\n' + ACC_C, ['Lưu cấu hình ẩn Ngày duyệt, nhấn F5.', 'Đăng nhập C, vào màn.'], '—',
        ['DNS Admin: sau F5 vẫn ẩn Ngày duyệt', 'C: vẫn đủ 14 cột'], ck=[208, 209])
S12.add('Không ảnh hưởng dữ liệu và bộ lọc', 'P2', ADMIN, [MENU, 'Lọc Trạng thái, ẩn 2 cột, Lưu.'], '—',
        ['Tổng số, bộ lọc, trang giữ nguyên'], ck=[210, 211])
S12.add('Cấu hình riêng theo lối vào', 'P2', ADMIN, ['Ở lối vào chính ẩn cột Người duyệt, Lưu.', WAIT], '—',
        ['Lối vào chờ duyệt vẫn hiện cột Người duyệt'], ck=[209])

# ===================================================================== XIII. XUẤT EXCEL
S13 = Sec(13)
S13.add('Mở cửa sổ chọn trường', 'P1', ADMIN, [MENU, 'Bấm Xuất Excel.'], '—',
        ['Cửa sổ "Chọn trường xuất file", 12 trường, tích sẵn theo cột đang hiện', 'Dòng "Đang chọn n/12 trường"'],
        ck=[212, 213, 214, 215])
S13.add('Xuất theo bộ lọc', 'P0', ADMIN, [MENU, ADV, 'Lọc Trạng thái "Chờ duyệt kết quả".', 'Bấm Xuất Excel, Xuất file.'], '—',
        ['Tiến độ "Đã tải x/y dòng…" rồi "Đang dựng file x/y dòng…"', 'Tải "danh_sach_phieu_nhap_ket_qua.xlsx", báo "Xuất Excel thành công."',
         'Số dòng = tổng sau lọc'], ck=[219, 220, 223, 227])
S13.add('Nội dung file', 'P0', ADMIN, ['Mở file vừa xuất.'], '—',
        ['Trang tính "Phiếu nhập kết quả", letterhead, tiêu đề "DANH SÁCH PHIẾU NHẬP KẾT QUẢ"', 'STT đứng đầu, cột đúng trường đã chọn và '
                                                                                                 'thứ tự', 'Dữ liệu, ngày dd/mm/yyyy hh:mm, '
                                                                                                           'tiếng Việt khớp màn hình'],
        ck=[224, 225, 226, 228, 229, 230])
S13.add('Chọn một số trường / tất cả', 'P1', ADMIN, ['Bấm Xuất Excel, bỏ tích còn 3 trường, kéo đổi thứ tự, Xuất file.', 'Lặp lại tích hết.'],
        '—', ['File chỉ có STT + 3 trường đúng thứ tự', 'Tích hết: đủ 12 trường'], ck=[216, 217])
S13.add('Không chọn trường', 'P2', ADMIN, ['Bấm Xuất Excel, bỏ tích hết.'], '—', ['Nút Xuất file bị khóa'], ck=[218])
S13.add('Xuất nhiều trang', 'P0', ADMIN, [MENU, 'Không lọc, Xuất Excel, Xuất file.'], '—',
        ['File đủ 8977 dòng (không giới hạn, mất vài chục giây)', 'Nút Xuất Excel khóa trong lúc xuất'], ck=[221])
S13.add('Danh sách rỗng', 'P2', ADMIN, [MENU, 'Lọc không có kết quả, Xuất Excel, Xuất file.'], '—',
        ['Không ra file, báo "Không có dữ liệu để xuất" (đúng theo code)'], ck=[222])
S13.add('Xuất theo phạm vi quyền', 'P1', ACC_P, ['Đăng nhập P.', MENU, 'Xuất Excel.'], '—', ['File chỉ có phiếu trong phạm vi của P'],
        ck=[293])

# ===================================================================== XIV. RÀNG BUỘC
S14 = Sec(14)
S14.add('Nút Nhập kết quả ở phiếu giao việc', 'P0', ACC_T, ['Đăng nhập T.', DG], '—',
        ['PGV-X (Chờ thực hiện, phiếu giao công tác đã duyệt, chưa có phiếu nhập kết quả): có Nhập kết quả',
         'Phiếu đã có phiếu nhập kết quả: không có Nhập kết quả'], ck=[268, 274])
S14.add('Phiếu mới xuất hiện ở màn liên quan', 'P0', ACC_T + '\nVừa lưu PN-1.', ['Mở chi tiết PGV-X ở màn Phiếu giao việc.', 'Mở Báo cáo theo '
                                                                                                                         'dõi lắp đặt - '
                                                                                                                         'bàn giao.'], '—',
        ['PGV-X có nút Xem phiếu nhập kết quả mở PN-1', 'Báo cáo hiện mã PN-1, bấm mở chi tiết'], ck=[269, 274])
S14.add('Trạng thái phiếu giao việc đổi theo phiếu nhập kết quả', 'P0', ACC_T + '\n' + ACC_D,
        ['T lưu nháp PN-1.', 'T gửi duyệt.', 'D Lưu phiếu duyệt nháp.', 'D Duyệt.'], '—',
        ['PGV-X lần lượt: Đang nhập kết quả -> Đã nhập kết quả -> Đang duyệt kết quả -> Đã duyệt kết quả'], ck=[281, 284])
S14.add('Xóa trả phiếu giao việc về Chờ thực hiện', 'P0', ACC_T + '\n' + PN1, ['Xóa PN-1.', 'Mở Phiếu giao việc được giao.'], '—',
        ['PGV-X "Chờ thực hiện", có lại nút Nhập kết quả'], ck=[270, 280, 285])
S14.add('Phiếu duyệt / đang duyệt không xóa được', 'P1', ADMIN + '\n' + P054, [MENU, 'Xem dòng 009054.'], '—',
        ['Không có Xóa — tránh mất phiếu duyệt nháp liên quan'], ck=[270])
S14.add('Thông tin chép từ phiếu giao việc', 'P1', ACC_T + '\n' + PN1, ['Đổi người liên hệ ở chứng từ nguồn của PGV-X.', 'Mở chi tiết PN-1.'],
        '—', ['Khách hàng, chứng từ nguồn giữ nguyên liên kết; mã phiếu không đổi'], ck=[272, 278, 279])
S14.add('Lối vào chờ duyệt và Trung tâm phê duyệt cập nhật', 'P1', ACC_D + '\nT vừa gửi PN-3.', [WAIT, 'Mở Trung tâm phê duyệt.',
                                                                                                 'D duyệt PN-3, mở lại 2 nơi.'], '—',
        ['Trước duyệt: PN-3 có ở cả 2 nơi (loại "Phiếu nhập kết quả CSKH")', 'Sau duyệt: PN-3 không còn ở lối vào chờ duyệt'],
        ck=[282])
S14.add('Phiếu thuộc đúng phiếu giao việc và chứng từ', 'P2', ADMIN + '\n' + P122, ['Mở chi tiết 009122, bấm link phiếu giao việc.'], '—',
        ['Mở đúng TPE.PGV.2026018724; phiếu giao việc trỏ ngược về 009122'], ck=[283, 285])
S14.add('Không có phiếu trùng cho 1 phiếu giao việc', 'P0', ACC_T + '\n' + PN1, ['Mở màn Tạo PGV-X bằng đường dẫn cũ, Lưu.'], '—',
        ['Báo ' + DUP], ck=[286])
S14.add('Phiếu giao công tác phải duyệt trước', 'P1', ACC_T + '\nPGV-Y có phiếu giao công tác chưa duyệt.', [DG, 'Xem dòng PGV-Y.'], '—',
        ['Không có nút Nhập kết quả'], ck=[268])
S14.add('Duyệt cập nhật chứng từ nguồn', 'P2', ACC_D + '\nPN-L: từ yêu cầu lắp đặt YC-L, Chờ duyệt.', ['D duyệt PN-L.', 'Mở chi tiết YC-L.'],
        '—', ['Trạng thái / serial lắp đặt cập nhật', 'Phiếu duyệt kết quả Đã hạch toán'], ck=[281])

# ===================================================================== XV. PHÂN QUYỀN
S15 = Sec(15)
S15.add('Mức Tổng công ty', 'P0', ADMIN, [MENU], '—', ['Thấy 8977 phiếu mọi công ty (trừ Đang tạo của người khác)', 'Có ô Công ty, Phòng ban'],
        ck=[287, 299])
S15.add('Mức Công ty', 'P0', ACC_C, ['Đăng nhập C.', MENU], '—',
        ['Chỉ phiếu công ty 1 + phiếu mình lập', 'Không có ô Công ty, có ô Phòng ban'], ck=[287, 299])
S15.add('Mức Phòng ban', 'P0', ACC_P, ['Đăng nhập P.', MENU], '—', ['Chỉ phiếu phòng 51 + phiếu mình lập'], ck=[287, 299])
S15.add('Không có quyền Xem', 'P0', ACC_T, ['Đăng nhập T.', MENU], '—',
        ['Chỉ phiếu T lập', 'Không có ô Công ty – Phòng ban'], ck=[287, 299])
S15.add('Không có quyền nào', 'P0', ACC_N, ['Đăng nhập N.', MENU, 'Mở thẳng chi tiết phiếu 009122.'], '—',
        ['Danh sách rỗng ' + EMPTY, 'Chi tiết: trang không tìm thấy'], ck=[287, 288, 296])
S15.add('Xem chi tiết theo mức quyền', 'P0', ACC_C, ['Đăng nhập C.', 'Mở chi tiết phiếu công ty 1 và phiếu công ty 4 (đường dẫn được gửi).'], '—',
        ['Công ty 1 xem được', 'Công ty 4: trang không tìm thấy'], ck=[288, 296])
S15.add('Tạo: chỉ người thực hiện thấy Nhập kết quả', 'P0', ACC_C + '\nPGV-X do T thực hiện.', ['Đăng nhập C.', 'Mở chi tiết PGV-X.'], '—',
        ['Không có nút Nhập kết quả'], ck=[289, 295])
S15.add('Sửa / Xóa / Gửi duyệt chỉ người lập', 'P0', ADMIN + '\n' + PN1, ['Đăng nhập DNS Admin, mở thẳng đường dẫn Sửa PN-1.'], '—',
        ['Trang không tìm thấy', 'Quyền Tổng công ty, Duyệt không cho sửa / xóa phiếu người khác'], ck=[290, 291, 296])
S15.add('Duyệt cần quyền Duyệt cùng công ty', 'P0', ACC_D4 + '\n' + ACC_D, ['Đăng nhập D4.', WAIT, 'Mở chi tiết PN-2 bằng đường dẫn được gửi.'],
        '—', ['Lối vào chờ duyệt không có PN-2', 'Chi tiết (nếu xem được) không có nút Duyệt / Không duyệt'], ck=[295, 299])
S15.add('Quản lý không có quyền Duyệt', 'P1', ACC_C + '\nPN-2 công ty 1 Chờ duyệt.', ['Đăng nhập C.', MENU, 'Tìm PN-2.'], '—',
        ['Xem được PN-2, không có Duyệt / Không duyệt / Sửa / Xóa', 'Chỉ có Lịch sử'], ck=[295])
S15.add('Super admin không đặc cách', 'P0', 'Tài khoản S thuộc vai trò Super admin, không có quyền Xem / Duyệt phiếu nhập kết quả, không lập phiếu.',
        ['Đăng nhập S.', MENU], '—', ['Danh sách rỗng', 'Không có nút thao tác trên phiếu người khác'], ck=[299])
S15.add('Lịch sử, in, xuất theo phạm vi', 'P2', ACC_P, ['Đăng nhập P.', MENU, 'Mở Lịch sử 1 phiếu, In danh sách (lọc), Xuất Excel.'], '—',
        ['Lịch sử mở được', 'Bản in và file chỉ có phiếu trong phạm vi'], ck=[293, 294])
S15.add('Bị gỡ quyền giữa lúc thao tác', 'P1', ACC_D + '\nD đang mở chế độ duyệt PN-2; quản trị gỡ quyền Duyệt của D.', ['D bấm Duyệt, xác nhận.'],
        '—', ['Báo "Không có quyền!" hoặc ' + CONFLICT, 'PN-2 giữ Chờ duyệt'], ck=[297, 298])
S15.add('Đổi công ty đang làm việc', 'P1', ACC_C + '\nC làm việc ở công ty 1 và công ty 4, quyền Xem mức Công ty chỉ cấp ở công ty 1.',
        ['Đăng nhập C.', 'Đổi công ty đang làm việc sang công ty 4.', MENU], '—',
        ['Quyền tính lại theo công ty 4: chỉ còn phiếu C lập'], ck=[299])

SECTIONS = [
    ('I', 'HIỂN THỊ TRANG & TRUY CẬP', S1),
    ('II', 'TÌM KIẾM & LỌC DANH SÁCH', S2),
    ('III', 'THÊM MỚI – TẠO PHIẾU NHẬP KẾT QUẢ (LƯU NHÁP)', S3),
    ('IV', 'CHỈNH SỬA', S4),
    ('V', 'XÓA', S5),
    ('VI', 'GỬI DUYỆT – LƯU VÀ GỬI DUYỆT', S6),
    ('VII', 'DUYỆT PHIẾU – DUYỆT KẾT QUẢ', S7),
    ('VIII', 'KHÔNG DUYỆT PHIẾU – KHÔNG DUYỆT KẾT QUẢ', S8),
    ('IX', 'LỊCH SỬ THAY ĐỔI', S9),
    ('X', 'XEM CHI TIẾT PHIẾU NHẬP KẾT QUẢ', S10),
    ('XI', 'IN PHIẾU – IN DANH SÁCH PHIẾU NHẬP KẾT QUẢ', S11),
    ('XII', 'TÙY CHỈNH CỘT', S12),
    ('XIII', 'XUẤT DANH SÁCH EXCEL', S13),
    ('XIV', 'RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC – PHIẾU GIAO VIỆC, PHIẾU GIAO CÔNG TÁC, PHÊ DUYỆT', S14),
    ('XV', 'PHÂN QUYỀN', S15),
]

if __name__ == '__main__':
    ids = [(s.idx, tc[0]) for _, _, s in SECTIONS for tc in s]
    assert len(ids) == len(set(ids)), 'Trùng mã TC'
    total = len(ids)
    p0 = sum(1 for _, _, s in SECTIONS for tc in s if tc[2] == 'P0')
    print('Tong %d TC, P0 %d (%.0f%%)' % (total, p0, 100.0 * p0 / total))
    build_chuan(output_file=OUT, sheet_name='Trang tính1',
                feature_name='Phiếu nhập kết quả - Cập nhật ngày 04/12/2026',
                module_name='Phiếu nhập kết quả', description_block=DESCRIPTION_BLOCK,
                sections=[(r, t, list(s)) for r, t, s in SECTIONS], loai='phieu')
