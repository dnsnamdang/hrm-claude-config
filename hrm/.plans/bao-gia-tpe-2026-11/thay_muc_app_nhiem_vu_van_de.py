# 25/11/2026 — Thay I.2 (Nhiệm vụ trên app) và II.2 (Vấn đề trên app) bằng danh sách chức năng LỚN đang có
# trên TPE_APP (rà origin/develop 3b9d77f: ui/work/task, ui/work/issue, ui/task/task_comments_page,
# ui/bao_cao_tien_do_task, ui/chat/work, ui/chat/widget/*_card). Không liệt kê chỉnh sửa nhỏ.
# Chạy: python3 thay_muc_app_nhiem_vu_van_de.py <file.xlsx>
import re, sys, copy
from copy import copy as ccopy
from openpyxl import load_workbook

NHIEM_VU = [
 'Danh sách nhiệm vụ: tìm kiếm, bộ lọc, lọc theo vai trò (tôi làm, tôi giao, tôi theo dõi, tôi duyệt kết quả), gom nhóm và sắp xếp, tùy chọn cách xem',
 'Tạo / sửa nhiệm vụ: nhiệm vụ chung và nhiệm vụ cụ thể, giao cho một hoặc nhiều người hoặc cho phòng ban / bộ phận xử lý, nhiệm vụ con, checklist, tệp đính kèm, người duyệt kết quả, người theo dõi, lịch báo cáo tiến độ, lưu nháp',
 'Xem chi tiết nhiệm vụ: thông tin, tiến độ, nhật ký tiến độ, lịch sử thay đổi; sửa nhanh từng thông tin',
 'Luồng xử lý nhiệm vụ: duyệt triển khai, phân công người làm, nhận / từ chối nhận việc, đổi người làm, bắt đầu, tạm dừng, thu hồi, hủy',
 'Cập nhật tiến độ và báo kết quả: tiến độ, giờ làm, tệp kết quả; duyệt kết quả hoặc trả lại làm thêm',
 'Gia hạn nhiệm vụ: đề nghị gia hạn, đồng ý / từ chối gia hạn, đổi hạn',
 'Báo cáo tiến độ nhiệm vụ theo lịch hằng ngày / hằng tuần / hằng tháng',
 'Bình luận nhiệm vụ: trả lời, gắn tên bằng @, thả cảm xúc, ghim, đánh dấu đã giải quyết, đính kèm ảnh / tệp',
 'Nhiệm vụ trong Nhóm trao đổi công việc: tab Nhiệm vụ của nhóm, giao việc ngay trong nhóm, gõ # để chèn nhiệm vụ vào tin nhắn, thẻ nhiệm vụ trong chat',
 'Phê duyệt kết quả nhiệm vụ chờ tôi duyệt; bấm thông báo mở đúng nhiệm vụ',
]
VAN_DE = [
 'Danh sách vấn đề: tìm kiếm, bộ lọc, lọc theo vai trò (tôi phát hiện, tôi phụ trách xử lý, tôi theo dõi, tôi duyệt đóng)',
 'Tạo / sửa vấn đề: thông tin vấn đề, đánh giá ảnh hưởng, liên kết giải pháp / dự án / hạng mục / nhiệm vụ, đơn vị xử lý hoặc người phụ trách, người phối hợp, người theo dõi, người duyệt đóng, kế hoạch và điều kiện đóng vấn đề',
 'Xem chi tiết vấn đề: thông tin vấn đề, thông tin xử lý, tệp đính kèm / chứng cứ, lịch sử thay đổi',
 'Luồng xử lý vấn đề: phân công, đổi người phụ trách, thu hồi, xử lý (nhóm nguyên nhân, cách xử lý), gửi duyệt đóng, hoàn thành, đóng, mở lại, từ chối',
 'Bình luận vấn đề: trả lời, gắn tên bằng @, thả cảm xúc, ghim, đánh dấu đã giải quyết, đính kèm ảnh / tệp',
 'Vấn đề trong Nhóm trao đổi công việc: tab Vấn đề của nhóm, báo vấn đề ngay trong nhóm, tạo vấn đề từ tin nhắn, thẻ vấn đề trong chat',
 'Phê duyệt đóng vấn đề chờ tôi duyệt; bấm thông báo mở đúng vấn đề',
]

F = sys.argv[1]
wb = load_workbook(F); ws = wb['Chi tiết 2 tháng']; MAXC = ws.max_column
snap = lambda r: {'h': ws.row_dimensions[r].height,
                  'cells': [(c.value, ccopy(c._style), c.hyperlink.target if c.hyperlink else None) for c in ws[r][:MAXC]]}
old = {r: snap(r) for r in range(3, ws.max_row + 1)}
A = lambda r: str(old[r]['cells'][0][0]).strip() if old[r]['cells'][0][0] is not None else None
B = lambda r: old[r]['cells'][1][0] or ''

def block(roman):
    """dòng '2' (Xây dựng ... mobile app) của mục roman và khoảng con của nó"""
    r0 = next(r for r in old if A(r) == roman)
    r2 = next(r for r in old if r > r0 and A(r) == '2')
    assert 'mobile app' in B(r2), B(r2)
    end = r2 + 1
    while end in old and A(end) and A(end).startswith('2.'): end += 1
    return r2, end                     # con: (r2, end)
nv2, nv_end = block('I'); vd2, vd_end = block('II')
leaf_tpl = next(old[r] for r in old if A(r) == '1.1' and old[r]['cells'][1][1] and r > vd_end)  # dòng con thường (Workspace 1.1)

def rows_for(items):
    out = []
    for i, text in enumerate(items, 1):
        s = copy.deepcopy(leaf_tpl)
        s['cells'] = [(None, st, None) for (_, st, _) in s['cells']]
        s['cells'][0] = (f'2.{i}', s['cells'][0][1], None)
        s['cells'][1] = (text, s['cells'][1][1], None)
        s['h'] = None
        out.append((None, s))
    return out

seq = []
for r in range(3, ws.max_row + 1):
    if nv2 < r < nv_end or vd2 < r < vd_end: continue
    seq.append((r, copy.deepcopy(old[r])))
    if r == nv2: seq += rows_for(NHIEM_VU)
    if r == vd2: seq += rows_for(VAN_DE)
rowmap = {r: 3 + i for i, (r, _) in enumerate(seq) if r}
def remap(f):
    if not isinstance(f, str) or not f.startswith('='): return f
    return re.sub(r"(?<![A-Za-z'!])([A-Z])(\d+)\b", lambda m: f'{m.group(1)}{rowmap.get(int(m.group(2)), int(m.group(2)))}', f)

last = ws.max_row
for r in range(3, last + 1):
    ws.row_dimensions[r].height = None
    for c in ws[r][:MAXC]: c.value = None; c.hyperlink = None; c.style = 'Normal'
for i, (r, s) in enumerate(seq):
    rr = 3 + i
    ws.row_dimensions[rr].height = s['h']
    for ci, (v, st, link) in enumerate(s['cells'], 1):
        c = ws.cell(rr, ci); c._style = ccopy(st); c.value = remap(v)
        if link: c.hyperlink = link
ws2 = wb['Tổng hợp']
for row in ws2.iter_rows():
    for c in row:
        if isinstance(c.value, str) and "'Chi tiết 2 tháng'!" in c.value:
            c.value = re.sub(r"'Chi tiết 2 tháng'!D(\d+)", lambda m: f"'Chi tiết 2 tháng'!D{rowmap[int(m.group(1))]}", c.value)
wb.save(F)
print('Nhiệm vụ:', nv_end - nv2 - 1, '->', len(NHIEM_VU), '| Vấn đề:', vd_end - vd2 - 1, '->', len(VAN_DE))
