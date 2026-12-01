import json, glob, sys, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

S = sys.argv[1]
OUT = sys.argv[2]
HESO = 0.09  # ~5 dev x 44 ngày làm việc / ~2.576 commit có nghĩa trong 2 tháng

items = []
boqua = 0
for f in sorted(glob.glob(S + '/out*.json')):
    d = json.load(open(f))
    items += d['items']
    boqua += d.get('bo_qua', 0)

# norm ma
for it in items:
    it['ma'] = str(it['ma']).strip().lower()
    if it['ma'] in ('3', '2', '1', '4', '6'):
        it['ma'] += 'a'
    if it['ma'] == '4b':
        it['ma'] = '4a'

TREE = [
    ('1. Tổng thể phần mềm', [
        ('1a', 'Đồng bộ giao diện các phân hệ cũ sang chuẩn mới để toàn phần mềm đồng nhất về nhận diện'),
        ('1b', 'Thiết kế lại toàn bộ Mobile app theo nhận diện mới đồng bộ web: toàn bộ các UI dùng chung, các phiếu cũ đang rà soát và làm lại cho tối ưu hơn'),
        ('1c', 'Nâng cấp nền tảng công nghệ cho app lên bản mới nhất'),
    ]),
    ('2. Nhiệm vụ', [
        ('2a', 'Làm lại UI/UX cho toàn bộ phần nhiệm vụ để tối ưu hơn + phù hợp với thao tác trên các màn hình nhóm trao đổi công việc'),
        ('2b', 'Bổ sung chức năng nhỏ trong Nhiệm vụ cho đầy đủ: Thu hồi / Huỷ / Đề nghị gia hạn / Duyệt gia hạn'),
        ('2c', 'Đưa toàn bộ chức năng của Nhiệm vụ lên mobile app'),
    ]),
    ('3. Vấn đề', [
        ('3a', 'Tương tự nhiệm vụ — Làm lại UI/UX phần Vấn đề'),
        ('3b', 'Tương tự nhiệm vụ — Bổ sung chức năng nhỏ (Thu hồi / Huỷ / Gia hạn…)'),
        ('3c', 'Tương tự nhiệm vụ — Đưa chức năng Vấn đề lên mobile app'),
    ]),
    ('4. Phòng họp (Phần này TPE có note là chưa phải phần ưu tiên)', [
        ('4a', 'Đã làm và đưa vào sử dụng các chức năng của quản lý phòng họp lên cổng chính: Web/App'),
        ('4x', 'Các chức năng TPE có note nhưng chưa làm: Đổi phòng giữa các user, đánh giá sao cho dịch vụ phòng họp'),
    ]),
    ('5. WorkSpace (Không gian trao đổi công việc)', [
        ('5', None),
    ]),
    ('6. Chuyển đổi', [
        ('6a', 'Hoàn thành 80% các nội dung công việc theo hợp đồng đã ký =>> Còn lại là các đầu việc chờ TPE chốt cách làm'),
        ('6b', 'DNS chủ động chuyển đổi xong phân hệ quản lý kho, quản lý vận chuyển bốc xếp'),
        ('6c', 'Đề xuất với TPE chuyển các phân hệ mua hàng để áp dụng đồng bộ được phần Không gian trao đổi công việc và AI'),
    ]),
    ('7. Kế toán', [
        ('7', 'Đã lên được các màn hình demo, dự kiến từ tháng 12 sẽ tập trung để hoàn thiện phần hệ này'),
    ]),
    ('8. TPE Smart Agent (AI)', [
        ('ai', None),
    ]),
    ('9. Lịch làm việc lãnh đạo', [
        ('lld', None),
    ]),
    ('10. Khác', [
        ('8', None),
    ]),
]

KETOAN_DEMO = [
    'Khế ước đi vay: danh sách, form 4 tab + sinh lịch trả nợ, chi tiết + ghi nhận trả nợ',
    'Khế ước cho vay: danh sách, form, chi tiết + ghi nhận thu nợ',
    'Sổ nhật ký chung S03a-DN (lọc nhiều cấp, luỹ kế kỳ trước, in mẫu TT99)',
    'Nhật ký thu tiền / chi tiền S03a1, S03a2',
    'Sổ quỹ tiền mặt S04a/S04b (VNĐ, ngoại tệ, cảnh báo chi tiền mặt ≥ 5 triệu theo NĐ 181/2025)',
    'Sổ Cái S03b-DN theo tài khoản × pháp nhân',
    'Bảng cân đối kế toán B01-DN (hợp nhất, loại trừ giao dịch nội bộ)',
    'Bảng cân đối phát sinh, Bảng cân đối công nợ',
    'Bảng kê hoá đơn bán hàng, dịch vụ',
    'Bảng kê chứng từ theo mã phí',
    'Sổ tổng hợp chữ T của một tài khoản',
    'Báo cáo số dư tiền (chi tiết / tổng hợp / đối chiếu sao kê ngân hàng)',
    'Cấu hình hạch toán cho các loại phiếu (công thức, điều kiện, lịch sử phiên bản)',
    'Màn chọn phân hệ 2 cấp, demo phân quyền (ma trận quyền)',
]

import unicodedata
def _n(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return ''.join(ch for ch in s if unicodedata.category(ch) != 'Mn')

RULES = {
    '1a': [('Menu, thanh tiêu đề (topbar)', ['menu', 'topbar', 'tieu de']),
           ('Đồng bộ giao diện các màn / bảng / bản in', [''])],
    '1b': [('Thiết kế lại giao diện app', [''])],
    '1c': [('Build, phát hành app (TestFlight / Store)', ['phat hanh', 'build', 'testflight', 'tach ban']),
           ('Nâng cấp nền tảng & chính sách app', [''])],
    '2a': [('Nhiệm vụ trong Nhóm trao đổi công việc', ['nhom trao doi']),
           ('Bình luận nhiệm vụ', ['binh luan']),
           ('Panel tạo / sửa / chi tiết nhiệm vụ', [''])],
    '2b': [('Thu hồi / Huỷ / Gia hạn nhiệm vụ', [''])],
    '2c': [('Nhiệm vụ trên app', [''])],
    '3a': [('Vấn đề trong Nhóm trao đổi công việc', ['nhom trao doi']),
           ('Panel tạo / sửa / chi tiết / xử lý vấn đề', [''])],
    '3b': [('Gia hạn vấn đề', [''])],
    '3c': [('Vấn đề trên app', [''])],
    '4a': [('Check-in phòng họp / Kiosk / QR', ['check', 'kiosk', 'qr']),
           ('Đặt phòng họp', ['dat phong', 'booking', 'meeting']),
           ('Phòng họp trên app', ['app']),
           ('Quản lý phòng họp', [''])],
    '5': [('Chat trên app', ['app']),
          ('Nhóm trao đổi / Chat trên web', [''])],
    '6a': [('Popup chọn hàng hoá dùng chung', ['popup chon hang', 'hang hoa - popup', 'popup xay dung', 'tim kiem hang']),
           ('Yêu cầu hỏi giá (YCHG) & hàng tạm', ['ychg', 'hoi gia', 'hang tam']),
           ('Yêu cầu / Phiếu tính giá', ['tinh gia', 'ptg', 'yctg']),
           ('Giá bán & chính sách giá', ['gia ban', 'gia theo cong ty', 'chinh sach gia', 'ke thua gia', 'dvt chua co gia', 'gia hang']),
           ('Danh mục hàng hoá & quản lý hàng hoá', ['hang hoa', 'kho du lieu hang', 'import hang', 'cap nhat nhanh', 'loai hang', 'xe', 'catalog', 'kccppt']),
           ('Báo giá', ['bao gia']),
           ('Hợp đồng bán, mẫu in, biên bản bàn giao', ['hop dong', 'bien ban', 'bb ', 'don hang', 'mau in']),
           ('Yêu cầu xuất hàng (YCXH)', ['ycxh', 'yeu cau xuat']),
           ('CSKH, giao việc, phiếu nhập kết quả', ['cskh', 'giao viec', 'ket qua', 'nhu cau', 'sua chua', 'sc-bd', 'phan cong']),
           ('Hạch toán dịch vụ / mua dịch vụ', ['hach toan', 'ho tro dich vu', 'ket chuyen']),
           ('Công nợ, đề nghị thanh toán / thu tiền / xuất hoá đơn', ['cong no', 'de nghi', 'han muc']),
           ('Cấu hình quy chế (hoa hồng, thưởng, điều khoản…)', ['quy che', 'he so', 'ty le', 'dieu khoan', 'chinh sach kinh doanh']),
           ('Báo cáo, quyết toán thưởng & thu nhập bán hàng', ['bao cao', 'bc ', 'quyet toan', 'thu nhap', 'thuong']),
           ('Danh mục dùng chung, khách hàng, khu vực, chỉ tiêu', ['danh muc', 'master', 'khach hang', 'khu vuc', 'chi tieu', 'thi truong']),
           ('Khác (chuyển đổi)', [''])],
    '6b': [('Quản lý vận chuyển, chuyến xe, bốc xếp', ['xe', 'van chuyen', 'boc xep']),
           ('Giữ hàng', ['giu']),
           ('Kiểm kê', ['kiem ke']),
           ('Yêu cầu / Đề nghị / Phiếu xuất kho', ['xuat', 'pxk', 'ycxh']),
           ('Yêu cầu / Đề nghị / Phiếu nhập kho', ['nhap']),
           ('Điều chuyển kho / vị trí / chi nhánh', ['dieu chuyen']),
           ('Báo cáo kho, thẻ kho, lịch sử chứng từ', ['bao cao', 'bc ', 'the kho', 'lich su', 'ton']),
           ('Khác (kho)', [''])],
    '6c': [('Mua hàng (đặt hàng NCC, YC đặt / nhập hàng, mua dịch vụ)', [''])],
    '8': [('TPE Smart Agent (AI)', ['agent']),
          ('Phân quyền RBAC / Vai trò & quyền', ['rbac', 'quyen']),
          ('Báo cáo quản trị (HRM)', ['bao cao']),
          ('Chấm công / Lương / Nhân sự', ['cham cong', 'nhan su', 'nhu cau dung nguoi', 'dao tao']),
          ('Meeting / CRM / Dự án tiềm năng', ['meeting', 'crm', 'tkt', 'du an', 'ban do']),
          ('Việc của tôi / Nhắc việc / Danh bạ / Lịch lãnh đạo', ['viec cua toi', 'cong viec']),
          ('Thông báo', ['thong bao']),
          ('Bảo trì & sửa lỗi ERP cũ', ['erp cu']),
          ('Bảo trì & sửa lỗi theo phản hồi / ticket', ['sua loi', 'bao tri']),
          ('Hạ tầng, bảo mật, gộp DB, cài đặt phân hệ, lịch sử', [''])],
}

def canon(ma, g):
    ng = _n(g)
    for name, kws in RULES.get(ma, []):
        if any(_n(k) in ng for k in kws):
            return name
    return g

LOAI_ORDER ={'Mới': 0, 'Nâng cấp': 1, 'Sửa lỗi': 2}

by = collections.defaultdict(lambda: collections.defaultdict(list))
items = [it for it in items if it.get('loai') != 'Sửa lỗi']
for it in items:
    if it['ma'] in ('6a','6b','6c') and _n(canon(it['ma'], it.get('nhom') or '')).startswith('khac'):
        continue
    if 'sua loi' in _n(canon(it['ma'], it.get('nhom') or '')) or 'bao tri' in _n(canon(it['ma'], it.get('nhom') or '')):
        continue
    g = canon(it['ma'], it.get('nhom') or 'Khác')
    if it['ma'] == '8' and g == 'TPE Smart Agent (AI)':
        v = _n(it['viec'])
        if any(k in v for k in ['model', 'thong ke agent', 'chi phi', 'han muc', 'bang gia', 'cache']):
            g = 'Cấu hình model AI, hạn mức & thống kê chi phí'
        elif any(k in v for k in ['trang tro chuyen', 'ghim', 'goi y', 'giao dien']):
            g = 'Giao diện trò chuyện với trợ lý AI'
        else:
            g = 'Trợ lý AI tra cứu & trả lời số liệu nghiệp vụ'
        by['ai'][g].append(it)
        continue
    by[it['ma']][g].append(it)

# ---- chỉnh theo yêu cầu user (lượt 4) ----
def mk(viec, loai, nt, sc, thang):
    return {'viec': viec, 'loai': loai, 'nen_tang': nt, 'so_commit': sc, 'thang': thang}
AI_UI = 'Giao diện trò chuyện với trợ lý AI'
# Chat của Agent về đúng phần Agent
for g, lst in list(by['5'].items()):
    for it in list(lst):
        v = _n(it['viec'])
        if 'agent' in v and 'app chat' in v:
            lst.remove(it)
            by['ai'][AI_UI].append(mk('TPE SMART AGENT trên app mobile: trò chuyện với trợ lý AI', 'Mới', ['App', 'API'], 2, it.get('thang', '')))
            lst.append(mk('App Chat cho bản Tân Phát; trả lời tin tự gắn @tên', 'Mới', it['nen_tang'], it['so_commit'] - 2, it.get('thang', '')))
        elif 'agent' in v:
            lst.remove(it)
            by['ai'][AI_UI].append(mk('Ngăn trượt Agent cạnh Chat ngay trên trang đang làm', 'Mới', ['Web HRM'], 1, it.get('thang', '')))
            lst.append(mk('Giao diện chat mới, tab Meeting trong nhóm, ngăn trượt Chat, tin nhắn kiểu bong bóng', it['loai'], it['nen_tang'], it['so_commit'] - 1, it.get('thang', '')))
# Chat trên app: 1 dòng "Đủ tính năng như web"
for g in list(by['5']):
    if 'app' in _n(g):
        lst = by['5'][g]
        sc = sum(x.get('so_commit', 1) for x in lst)
        nt = sorted({p for x in lst for p in x.get('nen_tang', [])})
        by['5'][g] = [mk('Đủ tính năng như web', 'Mới', nt, sc, min(x.get('thang', '') for x in lst))]
# Lịch lãnh đạo tách riêng; mục Khác chỉ giữ Việc của tôi + Thông báo
VCT_OLD = 'Việc của tôi / Nhắc việc / Danh bạ / Lịch lãnh đạo'
VCT = 'Việc của tôi / Nhắc việc / Danh bạ cá nhân'
khac = {VCT: [], 'Thông báo': list(by['8'].get('Thông báo', []))}
LLD = 'Lịch làm việc lãnh đạo (web + app)'
for it in by['8'].get(VCT_OLD, []):
    v = _n(it['viec'])
    if 'lanh dao' not in v:
        khac[VCT].append(it); continue
    if 'danh ba' in v:  # việc gộp: tách đôi
        rest = it['viec'].replace(', Lịch làm việc lãnh đạo', '')
        half = max(1, it['so_commit'] // 2) if it['so_commit'] > 1 else 0
        khac[VCT].append(mk(rest, it['loai'], it['nen_tang'], it['so_commit'] - half, it.get('thang', '')))
        app = 'App' in it['nen_tang'] and len(it['nen_tang']) == 1
        by['lld'][LLD].append(mk('Lịch làm việc lãnh đạo trên ' + ('app mobile' if app else 'web'), it['loai'], it['nen_tang'], half, it.get('thang', '')))
    else:
        it = dict(it); it['viec'] = it['viec'].replace('Lịch công tác lãnh đạo', 'Lịch làm việc lãnh đạo')
        by['lld'][LLD].append(it)
by['8'] = khac
known = {m for _, subs in TREE for m, _ in subs}
unknown = [m for m in by if m not in known]
for m in unknown:
    for g, lst in by[m].items():
        by['8'][g].extend(lst)
    del by[m]

wb = Workbook()
ws = wb.active
ws.title = 'Chi tiết 2 tháng'
thin = Side(style='thin', color='BFBFBF')
B = Border(left=thin, right=thin, top=thin, bottom=thin)
F1 = PatternFill('solid', fgColor='1ABC9C')
F2 = PatternFill('solid', fgColor='D8F3EC')
F3 = PatternFill('solid', fgColor='F2F2F2')
hdr = ['STT', 'Nội dung công việc', 'Loại', 'Nền tảng', 'Số commit', 'Tháng', 'Ngày công (ước)']
ws.append(['TỔNG HỢP CÔNG VIỆC ĐÃ LÀM 19/09/2026 – 19/11/2026 (phục vụ lên báo giá)'])
ws['A1'].font = Font(bold=True, size=14)
ws.append(['Nguồn: lịch sử commit hrm-api, hrm-client (web HRM), ERP, app mobile TPE_APP. Số commit để tham khảo khối lượng, không phải giờ công. Đã bỏ các việc sửa lỗi (trách nhiệm bảo hành). Phần Chuyển đổi chỉ nêu mục lớn (chi tiết theo hợp đồng đã ký).'])
ws['A2'].font = Font(italic=True, color='666666')
ws.append([])
ws.append(hdr)
for c in ws[4]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = F1; c.border = B
    c.alignment = Alignment(horizontal='center', vertical='center')
ws.freeze_panes = 'A5'

summary = []

def row(vals, level, fill=None, bold=False, italic=False):
    ws.append(vals)
    r = ws.max_row
    for c in ws[r][:7]:
        c.border = B
        c.alignment = Alignment(wrap_text=True, vertical='top')
        if fill: c.fill = fill
        if bold or italic: c.font = Font(bold=bold, italic=italic)
    ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='top', indent=level * 2)
    if isinstance(ws.cell(r, 5).value, (int, float)) and ws.cell(r, 5).value:
        ws.cell(r, 7).value = f'=ROUND(E{r}*$C$3,1)'
        ws.cell(r, 7).number_format = '0.0'
    if level:
        ws.row_dimensions[r].outline_level = min(level, 7)
    return r

title_rows = []
for i, (title, subs) in enumerate(TREE, 1):
    r1 = row([str(i), title], 0, F1, bold=True)
    for c in ws[r1][:6]: c.font = Font(bold=True, color='FFFFFF')
    tot_items = tot_commit = 0
    for j, (ma, note) in enumerate(subs, 1):
        groups = by.get(ma, {})
        if ma in ('8', '5', 'ai', 'lld'):
            # nhóm làm cấp 2 trực tiếp
            prefix = f'{i}'
            gl = sorted(groups.items(), key=lambda kv: -sum(x.get('so_commit', 1) for x in kv[1]))
            for k, (g, lst) in enumerate(gl, 1):
                sc = sum(x.get('so_commit', 1) for x in lst)
                row([f'{i}.{k}', g, '', '', sc, ''], 1, F2, bold=True)
                for n, it in enumerate(sorted(lst, key=lambda x: (LOAI_ORDER.get(x.get('loai'), 9), x.get('thang', ''))), 1):
                    row([f'{i}.{k}.{n}', it['viec'], it.get('loai', ''), ', '.join(it.get('nen_tang', [])), it.get('so_commit', 1), it.get('thang', '')], 2)
                tot_items += len(lst); tot_commit += sc
            continue
        r2 = row([f'{i}.{j}', note, '', '', None, ''], 1, F2, bold=True)
        if ma == '4x':
            row(['', '(Chưa thực hiện)', '', '', None, ''], 2, italic=True)
            continue
        if ma == '7':
            row([f'{i}.{j}.1', 'Bộ màn hình demo phân hệ Kế toán (làm 07–08/2026, trước khoảng 2 tháng — liệt kê để tham chiếu)', '', 'Demo HTML', None, '07-08'], 2, F3, bold=True)
            for n, t in enumerate(KETOAN_DEMO, 1):
                row([f'{i}.{j}.1.{n}', t, 'Mới', 'Demo HTML', None, '07-08'], 3)
        sub_c = 0
        gl = sorted(groups.items(), key=lambda kv: -sum(x.get('so_commit', 1) for x in kv[1]))
        base = 2 if ma == '7' else 1
        for k, (g, lst) in enumerate(gl, base):
            sc = sum(x.get('so_commit', 1) for x in lst)
            row([f'{i}.{j}.{k}', g, '', '', sc, ''], 2, F3, bold=ma not in ('6a','6b','6c'))
            if ma in ('6a','6b','6c'):
                sub_c += sc; tot_items += len(lst)
                continue
            for n, it in enumerate(sorted(lst, key=lambda x: (LOAI_ORDER.get(x.get('loai'), 9), x.get('thang', ''))), 1):
                row([f'{i}.{j}.{k}.{n}', it['viec'], it.get('loai', ''), ', '.join(it.get('nen_tang', [])), it.get('so_commit', 1), it.get('thang', '')], 3)
            sub_c += sc; tot_items += len(lst)
        if not groups and ma != '7':
            row(['', '(Không thấy commit trong 2 tháng)', '', '', None, ''], 2, italic=True)
        ws.cell(r2, 5).value = sub_c or None
        tot_commit += sub_c
    ws.cell(r1, 5).value = tot_commit
    ws.cell(r1, 7).value = f'=ROUND(E{r1}*$C$3,1)'
    ws.cell(r1, 7).font = Font(bold=True, color='FFFFFF')
    title_rows.append(r1)
    summary.append((title, tot_items, tot_commit))

ws.column_dimensions['A'].width = 11
ws.column_dimensions['B'].width = 95
ws.column_dimensions['C'].width = 10
ws.column_dimensions['D'].width = 20
ws.column_dimensions['E'].width = 10
ws.column_dimensions['F'].width = 8
ws.column_dimensions['G'].width = 16
ws.column_dimensions['E'].hidden = True
ws['B3'] = 'Hệ số ngày công / commit (sửa ô bên cạnh, toàn bảng tự tính lại):'
ws['B3'].alignment = Alignment(horizontal='right')
ws['B3'].font = Font(italic=True, color='666666')
ws['C3'] = HESO
ws['C3'].fill = PatternFill('solid', fgColor='FFF2CC')
ws['C3'].font = Font(bold=True)
ws.append([])
ws.append(['', 'TỔNG NGÀY CÔNG (ƯỚC)', '', '', None, '', '=' + '+'.join(f'G{x}' for x in title_rows)])
for c in ws[ws.max_row][:7]:
    c.font = Font(bold=True); c.fill = F2; c.border = B
ws.sheet_properties.outlinePr.summaryBelow = False

s2 = wb.create_sheet('Tổng hợp')
s2.append(['Đầu việc', 'Số việc chi tiết', 'Ngày công (ước)'])
for c in s2[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = F1
for k, t in enumerate(summary):
    s2.append([t[0], t[1], f"='Chi tiết 2 tháng'!G{title_rows[k]}"])
s2.append(['Tổng', sum(t[1] for t in summary), f'=SUM(C2:C{len(summary)+1})'])
for c in s2[s2.max_row]: c.font = Font(bold=True)
s2.append([])
s2.append([f'Đã loại: việc Sửa lỗi / bảo trì (không báo giá) và commit kỹ thuật ({boqua} commit merge, test, tài liệu nội bộ…)'])
s2.column_dimensions['A'].width = 60
s2.column_dimensions['B'].width = 16
s2.column_dimensions['C'].width = 16
wb.save(OUT)
print(summary, 'boqua', boqua, 'unknown', unknown, 'items', len(items))
