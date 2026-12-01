# -*- coding: utf-8 -*-
"""Testcase #12091 — Báo cáo thị trường theo Khu vực kinh doanh (01/12/2026), tab mới trên sheet QA "Luồng mới".

Khuôn tab 52/53: khối MÔ TẢ CHỨC NĂNG 10 mục + bảng TC cột A..I. Nhóm I (quy tắc chung) và X (báo cáo không đổi) viết ở đây;
nhóm II–IX (8 báo cáo) do 4 agent đọc code develop viết ra `tc12091_{A,B,C,D}.json` trong thư mục dữ liệu.

Chạy: python -X utf8 gen_tc_12091.py <thư mục chứa tc12091_*.json>  → <dir>/tab12091.json (+ tsv)
"""
import json
import os
import sys

MOD = 'Báo cáo thị trường theo KVKD'
MENU = '1. Vào phân hệ CSKH trước bán > Báo cáo > Báo cáo thị trường.'
REPORTS = ['Báo cáo kế hoạch & kết quả làm việc theo nhân viên', 'Báo cáo phát triển thị trường - Khách hàng',
           'Báo cáo kết quả CSKH tiềm năng', 'Báo cáo tổng hợp CSKH tiềm năng', 'Báo cáo tổng hợp nhu cầu làm dịch vụ',
           'Báo cáo kết quả meeting theo thị trường', 'Báo cáo phát triển khách hàng theo NVKD', 'Báo cáo phân chia thị trường',
           'Danh sách đăng ký khách hàng toàn công ty']
DATA = ('Tài khoản QA có quyền xem các báo cáo, công ty TPE. Danh mục Khu vực kinh doanh (KVKD):\n'
        '- Hà Nội: "Hà Nội - Cầu Giấy" (phường Dịch Vọng, Nghĩa Đô), "Hà Nội - Đống Đa" (phường Láng, Kim Liên), "Hà Nội - Hoàn Kiếm" ĐÃ KHOÁ (phường Hàng Bạc)\n'
        '- Hải Phòng: "Hải Phòng - Lê Chân" (phường An Biên)\n'
        'Khách hàng: KH01 Công ty An Phát (Hà Nội, phường Dịch Vọng); KH02 Công ty Bình Minh (Hà Nội, phường Láng); KH03 Công ty Hồng Hà '
        '(Hà Nội, phường Hàng Bạc — KVKD đã khoá); KH04 Công ty Sao Mai (Hà Nội, phường chưa thuộc KVKD nào); KH05 Công ty Minh Long '
        '(ô Tỉnh/TP trên hồ sơ ghi Hưng Yên nhưng Phường/xã là An Biên — thuộc KVKD Hải Phòng - Lê Chân); KH06 Công ty Đại Dương (Hải Phòng, phường An Biên). '
        'Các KH đều có phát sinh (meeting, nhu cầu, chăm sóc…) trong kỳ xem báo cáo.')

DESC = [
    ('1. Mục đích', 'Chiều "thị trường" của nhóm Báo cáo thị trường đổi từ Tỉnh/TP / Phường-xã sang Tỉnh/TP → Khu vực kinh doanh (KVKD) — KVKD là cụm phường/xã trong 1 tỉnh dùng để giao thị trường.\n'
                    '8 báo cáo được sửa; "Báo cáo kế hoạch & kết quả làm việc theo nhân viên" giữ nguyên (đa số nguồn của báo cáo này không gắn khách hàng).'),
    ('2. Đường dẫn', 'Phân hệ CSKH trước bán > Báo cáo > Báo cáo thị trường: Kết quả CSKH tiềm năng · Tổng hợp CSKH tiềm năng · Tổng hợp nhu cầu làm dịch vụ · Kết quả meeting theo thị trường · '
                     'Phát triển thị trường - Khách hàng · Phát triển khách hàng theo NVKD · Phân chia thị trường · Danh sách đăng ký khách hàng toàn công ty.'),
    ('3. Phạm vi dữ liệu', 'KH thuộc KVKD theo Phường/xã trên hồ sơ KH (danh mục Khu vực kinh doanh). Tỉnh/TP của KH = tỉnh của KVKD; KH chưa thuộc KVKD thì lấy Tỉnh/TP trên hồ sơ.\n'
                           'Phân chia thị trường: chỉ lấy phiếu phân chia thị trường theo nhân viên Đã duyệt. Phạm vi xem theo quyền của từng báo cáo, không đổi.'),
    ('4. Danh sách', 'Báo cáo dạng cây: cấp KVKD nằm ngay dưới Tỉnh/TP (thay cấp Phường/xã nếu có). Báo cáo dạng bảng: thêm cột "Khu vực KD".\n'
                     'Ô lọc thêm Tỉnh/TP + Khu vực kinh doanh (báo cáo chưa có), hoặc đổi ô Phường/xã thành Khu vực kinh doanh.'),
    ('5. Chức năng chính', 'Xem báo cáo theo Tỉnh/TP → KVKD; lọc theo Tỉnh/TP và KVKD; mở popup danh sách chi tiết mang đúng Tỉnh + KVKD; Xuất Excel; In.\n'
                           'Phát triển thị trường - KH: thêm tiêu chí có cấp KVKD. Phân chia thị trường: cây TỔNG → Tỉnh/TP → KVKD → Phòng → Nhân viên.'),
    ('6. Quy tắc nghiệp vụ', 'KH chưa thuộc KVKD vào nhóm "Chưa xác định khu vực", xếp cuối trong tỉnh; KH không có tỉnh vẫn vào "Chưa xác định thị trường". KVKD đã khoá vẫn hiện tên (trừ Phân chia thị trường: loại hẳn).\n'
                             'Ô KVKD phụ thuộc ô Tỉnh/TP: chọn tỉnh thì chỉ còn KVKD của tỉnh đó, đổi tỉnh thì bỏ KVKD không còn hợp lệ; lọc "Chưa xác định khu vực" luôn đi kèm tỉnh.'),
    ('7. Luồng trạng thái', 'Báo cáo chỉ đọc, không có luồng trạng thái.\n'
                            'Phân chia thị trường chỉ tính phiếu theo nhân viên Đã duyệt (Đang tạo / Chờ duyệt không vào báo cáo).'),
    ('8. Phân quyền', 'Không thêm quyền mới: ai đang xem được báo cáo nào thì vẫn xem được, phạm vi dữ liệu theo quyền sẵn có của từng báo cáo.\n'
                      'Xuất Excel / In theo quyền sẵn có của từng báo cáo.'),
    ('9. Ảnh hưởng dữ liệu', 'Số theo tỉnh đổi với KH có Tỉnh/TP trên hồ sơ khác tỉnh của KVKD (KH tính theo tỉnh của KVKD).\n'
                             'Meeting ghi lại Tỉnh/TP + KVKD của khách hàng khi lưu (đổi khách hàng thì ghi lại) — Phát triển thị trường - KH đọc theo giá trị này.'),
    ('10. Chức năng bổ trợ', 'Excel / bản in có cấp hoặc cột KVKD; dòng điều kiện lọc dưới tiêu đề ghi Tỉnh/TP · Khu vực kinh doanh.\n'
                             'Thu gọn / mở từng nhánh, ô "Hiển thị đến cấp"; rê chuột vào KVKD xem danh sách phường/xã (Phân chia thị trường).'),
]


def tc(tid, fn, pr, pre, st, data, ex):
    return {'id': tid, 'fn': fn, 'pr': pr, 'pre': pre, 'steps': st, 'data': data, 'exp': ex}


G_CHUNG = {'label': 'I. QUY TẮC CHUNG', 'b': 'QUY TẮC CHUNG', 'cases': [
    tc('TC_01.001', 'Nhóm Báo cáo thị trường đủ 9 báo cáo', 'P1', DATA, [MENU, 'Lần lượt mở từng báo cáo.'], '',
       ['Nhóm "Báo cáo thị trường" có 9 chức năng: ' + '; '.join(REPORTS),
        'Mở được cả 9 báo cáo, không lỗi; 8 báo cáo (trừ Kế hoạch & kết quả làm việc theo nhân viên) có Khu vực kinh doanh ở ô lọc / cấp cây / cột']),
    tc('TC_01.002', 'Tỉnh/TP của khách hàng lấy theo KVKD', 'P0', 'Giống TC_01.001',
       [MENU, 'Mở Báo cáo kết quả meeting theo thị trường, Tổng hợp nhu cầu làm dịch vụ, Danh sách đăng ký khách hàng toàn công ty.', 'Tìm KH05 Công ty Minh Long.'], '',
       ['KH05 nằm dưới Hải Phòng › Hải Phòng - Lê Chân (tỉnh của KVKD), KHÔNG nằm dưới Hưng Yên',
        'Lọc Tỉnh/TP = Hưng Yên không ra KH05; lọc Hải Phòng thì ra KH05',
        'Số đếm theo tỉnh của Hải Phòng tính cả KH05']),
    tc('TC_01.003', 'KH chưa thuộc KVKD vào "Chưa xác định khu vực"', 'P0', 'Giống TC_01.001\nThêm KH07 Công ty Ánh Dương không có Tỉnh/TP.',
       [MENU, 'Mở Báo cáo tổng hợp nhu cầu làm dịch vụ, xem nhánh Hà Nội.', 'Xem cuối báo cáo.'], '',
       ['KH04 Công ty Sao Mai nằm dưới Hà Nội › "Chưa xác định khu vực", nhóm này xếp CUỐI trong Hà Nội (sau các KVKD có tên)',
        'KH07 vẫn nằm trong nhóm "Chưa xác định thị trường" như trước, cấp khu vực bên dưới là "Chưa xác định khu vực"']),
    tc('TC_01.004', 'KVKD đã khoá', 'P1', 'Giống TC_01.001',
       [MENU, 'Mở Báo cáo kết quả CSKH tiềm năng, xem phần Thị trường của Hà Nội.', 'Mở Báo cáo kết quả meeting theo thị trường, chọn Thị trường = Hà Nội, mở ô lọc Khu vực kinh doanh.', 'Mở Báo cáo phân chia thị trường.'], '',
       ['Các báo cáo (trừ Phân chia thị trường): KH03 vẫn gom dưới "Hà Nội - Hoàn Kiếm", hiện đúng tên KVKD đã khoá',
        'Báo cáo kết quả meeting theo thị trường: ô lọc có "Hà Nội - Hoàn Kiếm" (đánh dấu 🔒) vì còn dữ liệu; chọn để lọc được',
        'Báo cáo phân chia thị trường: KHÔNG có "Hà Nội - Hoàn Kiếm" trong cây lẫn ô lọc']),
    tc('TC_01.005', 'Đổi danh mục KVKD thì báo cáo theo KVKD mới', 'P1', 'Giống TC_01.001',
       ['1. Vào danh mục Khu vực kinh doanh, thêm phường của KH04 (Công ty Sao Mai) vào "Hà Nội - Đống Đa", lưu.', 'Mở lại Báo cáo tổng hợp nhu cầu làm dịch vụ và Danh sách đăng ký khách hàng toàn công ty.'], '',
       ['KH04 chuyển từ "Chưa xác định khu vực" sang "Hà Nội - Đống Đa"',
        'Riêng meeting đã lưu trước khi đổi danh mục: Báo cáo phát triển thị trường - Khách hàng vẫn theo KVKD ghi lúc lưu meeting (xem nhóm VI)']),
]}

G_KHONG_DOI = {'label': 'X. BÁO CÁO KHÔNG ĐỔI', 'b': 'BÁO CÁO KHÔNG ĐỔI', 'cases': [
    tc('TC_10.001', 'Báo cáo kế hoạch & kết quả làm việc theo nhân viên giữ nguyên', 'P2', 'Giống TC_01.001',
       [MENU, 'Mở Báo cáo kế hoạch & kết quả làm việc theo nhân viên, xem ô lọc và bảng; Xuất Excel.'], '',
       ['Không có ô lọc Tỉnh/TP, Khu vực kinh doanh; không có cột KVKD', 'Số liệu, ô lọc, Excel như trước khi sửa nhóm báo cáo thị trường']),
]}


def steps(lst):
    out, n = [], 0
    for s in lst:
        s = s.strip()
        if n == 0:
            out.append(s if s[:2] == '1.' else '1. ' + s)
            n = 1
        else:
            n += 1
            out.append('%d. %s' % (n, s))
    return '\n'.join(out)


def row(c):
    return ['', '', c['id'], c['fn'], c['pr'], c['pre'], steps(c['steps']), c.get('data') or '', '\n'.join('- ' + x.lstrip('- ').strip() for x in c['exp'])]


def main():
    d = sys.argv[1]
    groups = [G_CHUNG]
    notes = {}
    for k in 'ABCD':
        j = json.load(open(os.path.join(d, 'tc12091_%s.json' % k), encoding='utf-8'))
        groups += j['groups']
        notes[k] = j.get('notes', [])
    groups.append(G_KHONG_DOI)
    rows, ids = [], []
    for g in groups:
        rows.append(['', '', g['label']] + [''] * 6)
        for i, c in enumerate(g['cases']):
            r = row(c)
            if i == 0:
                r[0], r[1] = MOD, g['b']
            rows.append(r)
            ids.append(c['id'])
    assert len(ids) == len(set(ids)), 'trùng mã'
    banned = ['API', 'ERP', 'E2E', 'gọi thẳng', 'null', 'snapshot', 'mockup']
    for r in rows:
        for c in r:
            for b in banned:
                if b in c:
                    print('!! cấm "%s":' % b, r[2], c[:80])
    q = lambda s: '"' + s.replace('"', '""') + '"' if ('\n' in s or '\t' in s or s.startswith('"')) else s  # noqa: E731
    tsv = lambda rr: '\n'.join('\t'.join(q(c) for c in x) for x in rr)  # noqa: E731
    sec_rows = [i for i, r in enumerate(rows) if not r[2].startswith('TC_')]
    out = {'DESC': tsv([['MÔ TẢ CHỨC NĂNG', '']] + [[a, b] for a, b in DESC]), 'BODY': tsv(rows), 'n': len(rows), 'sec': sec_rows,
           'rows': rows, 'notes': notes}
    json.dump(out, open(os.path.join(d, 'tab12091.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('cases', len(ids), 'rows', len(rows), 'groups', [(g['label'], len(g['cases'])) for g in groups])


if __name__ == '__main__':
    main()
