# -*- coding: utf-8 -*-
"""Cập nhật tab "53. Phiếu giao chỉ tiêu kinh doanh theo nhân viên" (#11651) trên sheet QA "Luồng mới" — 01/12/2026.

Khuôn = tab 52 (#11643) đã làm 27/11: khối MÔ TẢ CHỨC NĂNG 10 mục ở đầu tab, GIỮ NGUYÊN 34 case cũ (kể cả cột J..R
kết quả QA), chèn thêm case mới theo nhóm. Nội dung lấy từ code develop (client 17c776506, api 0a133947a, gồm sửa QA
#12231 #12288 #12330 #12332 #12333 #12334) + tài liệu Mô tả nghiệp vụ 20/11.

Chạy: python -X utf8 gen_tab53_11651.py <outdir>  → <outdir>/tab53.json
"""
import json
import os
import sys

MOD = 'Giao chỉ tiêu KD theo NV'
MENU = '1. Vào phân hệ Bán hàng > nhóm "Kế hoạch" > mục "Giao chỉ tiêu kinh doanh" > bấm "Theo nhân viên".'
MENU_CD = '1. Vào phân hệ Bán hàng > nhóm "Phê Duyệt" > "Kế hoạch & chỉ tiêu" > "Giao chỉ tiêu NV chờ duyệt".'
Q_VIEW = '"Xem chỉ tiêu"'
Q_CREATE = '"Tạo chỉ tiêu kinh doanh theo nhân viên"'
Q_APPROVE = '"Duyệt chỉ tiêu kinh doanh theo nhân viên"'
ACC_A = ('Tài khoản A (Trần Văn Bình- 11010021): trưởng phòng Kinh doanh 1 (KD1), công ty TPE; quản lý 2 phòng KD1 và KD3; '
         'có quyền ' + Q_CREATE + ', KHÔNG có quyền ' + Q_VIEW + ' và ' + Q_APPROVE + '.')
PB = ('Phiếu giao chỉ tiêu theo phòng ban TPE_CTKD_2027.00051 (công ty TPE, năm 2027, Đã duyệt) có phòng KD1 tại Hà Nội và '
      'Hải Phòng; phòng KD3 không có chỉ tiêu năm 2027.')
ACC_D = 'Tài khoản D: công ty TPE, có quyền ' + Q_APPROVE + ' và ' + Q_VIEW + ' mức Công ty.'
P1 = 'Phiếu P1 = TPE_CTKDNV_2027.00071 của phòng KD1 do A lập, Hà Nội đã giao Nguyễn Văn Nam- 11010031 (Doanh số Hàng hóa 3,000,000,000).'
LIST_PRE = (ACC_D + '\nCông ty TPE có các phiếu theo nhân viên: TPE_CTKDNV_2026.00012 (Đã duyệt, KD1), TPE_CTKDNV_2027.00071 (Chờ duyệt, KD1), '
            'TPE_CTKDNV_2027.00075 (Hủy, KD2); A lập thêm 1 phiếu Đang tạo năm 2028 cho KD1.')


def steps(lst):
    out = []
    n = 0
    for s in lst:
        if s.startswith('1. '):
            out.append(s)
            n = 1
        else:
            n += 1
            out.append('%d. %s' % (n, s))
    return '\n'.join(out)


def exp(lst):
    return '\n'.join('- ' + x for x in lst)


def tc(tid, fn, pr, pre, st, data, ex):
    return ['', '', tid, fn, pr, pre, steps(st), data or '—', exp(ex)]


def sec(label):
    return ['', '', label] + [''] * 6


# ───────────────────────── MÔ TẢ CHỨC NĂNG ─────────────────────────
DESC = [
    ('1. Mục đích', 'Phòng kinh doanh chia chỉ tiêu năm của phòng (đã được giao ở Phiếu giao chỉ tiêu theo phòng ban) cho từng nhân viên kinh doanh tại từng Tỉnh/TP. '
                    'Mỗi phiếu = 1 phòng · 1 năm; 8 ô số: Khách hãng / Khách khác × Hàng hóa / Dịch vụ × SL khách / Doanh số.\n'
                    'Theo #11651: bỏ phần nhập chi tiết khách hàng và tích khách hàng mới, chỉ nhập thẳng số.'),
    ('2. Đường dẫn', 'Phân hệ Bán hàng > Kế hoạch > Giao chỉ tiêu kinh doanh > Theo nhân viên (Danh sách, Tạo, Sửa, Chi tiết).\n'
                     'Lối vào duyệt: Bán hàng > Phê Duyệt > Kế hoạch & chỉ tiêu > Giao chỉ tiêu NV chờ duyệt (chỉ phiếu Chờ duyệt của công ty đang làm việc).'),
    ('3. Phạm vi dữ liệu', 'Ô Phòng ban chỉ có phòng người lập được lập (có quyền Xem chỉ tiêu mức Công ty trở lên: mọi phòng; không có: phòng mình quản lý) '
                           'VÀ đã có chỉ tiêu trong phiếu theo phòng ban Đã duyệt của năm đang chọn. Tỉnh/TP và dòng "Chỉ tiêu giao" tự nạp từ phiếu đó.\n'
                           'Danh sách theo quyền Xem chỉ tiêu; phiếu Đang tạo chỉ người lập thấy.'),
    ('4. Danh sách', 'Tìm nhanh theo số phiếu; lọc Công ty (nếu xem Tổng công ty), Phòng ban, Năm, Người tạo, Người duyệt, Trạng thái; sắp xếp theo cột.\n'
                     'Cột: Số phiếu (bấm mở Chi tiết), Phòng ban, Năm, Người tạo, Ngày tạo, Người duyệt, Ngày duyệt (ẩn sẵn), Người cập nhật, Ngày cập nhật, Trạng thái, Hành động.'),
    ('5. Chức năng chính', 'Tạo mới (Lưu, Lưu và gửi), Sửa, Gửi duyệt, Duyệt, Từ chối, Hủy duyệt, Hủy phiếu.\n'
                           'Tab "Giao chỉ tiêu": cây Tỉnh/TP > Nhân viên, dòng TỔNG + Chỉ tiêu giao ghim đầu bảng; tab "Tổng hợp": doanh số theo nhân viên.'),
    ('6. Quy tắc nghiệp vụ', 'Bắt buộc Năm, Phòng ban; mỗi (công ty, phòng, năm) 1 phiếu còn hiệu lực. Dòng có số phải chọn nhân viên; 1 nhân viên không lặp trong cùng Tỉnh/TP. '
                             'SL khách số nguyên, Doanh số tối đa 2 số lẻ, tối đa 13 chữ số.\n'
                             'Giao vượt chỉ tiêu chỉ tô cam, không chặn. Gửi duyệt: tổng doanh số > 0, có SL khách thì phải có Doanh số và ngược lại, phòng còn chỉ tiêu đã duyệt.'),
    ('7. Luồng trạng thái', 'Đang tạo > Chờ duyệt (Gửi duyệt) > Đã duyệt (Duyệt). Từ chối, Hủy duyệt đưa về Đang tạo (bắt buộc lý do).\n'
                            'Hủy phiếu (Đang tạo / Chờ duyệt, bắt buộc lý do) chuyển Hủy. Chỉ phiếu Đang tạo của chính mình sửa được.'),
    ('8. Phân quyền', '"Tạo chỉ tiêu kinh doanh theo nhân viên": Tạo mới; Sửa, Gửi duyệt, Hủy phiếu của mình. "Duyệt chỉ tiêu kinh doanh theo nhân viên": Duyệt, Từ chối, Hủy duyệt phiếu công ty đang làm việc '
                      '(quyền duyệt của phiếu theo phòng ban không dùng được).\n'
                      '"Xem chỉ tiêu" mức Tổng công ty / Công ty; không có quyền Xem chỉ thấy phiếu mình lập / mình duyệt. In, Xuất Excel, Lịch sử: ai xem được phiếu.'),
    ('9. Ảnh hưởng dữ liệu', 'Đầu vào: phiếu giao chỉ tiêu theo phòng ban Đã duyệt; khi phiếu này Chờ duyệt / Đã duyệt thì phiếu theo phòng ban chứa phòng đó không Hủy duyệt được.\n'
                             'Đầu ra: phiếu Đã duyệt là chỉ tiêu của Kế hoạch bán hàng / Kế hoạch phát triển thị trường của nhân viên. Gửi duyệt / Duyệt / Từ chối / Hủy duyệt gửi thông báo [CTKDNV].'),
    ('10. Chức năng bổ trợ', 'In phiếu (A4 ngang, khối ký Người lập · Trưởng phòng · Người duyệt); Xuất Excel danh sách và từng phiếu; Lịch sử thay đổi (chuyển trạng thái kèm lý do).\n'
                             'Ô "Hiển thị đến cấp" (Chỉ Tỉnh/TP / Đến Nhân viên); rê chuột ô tô cam xem phần vượt chỉ tiêu.'),
]

# ───────────────────────── I. HIỂN THỊ & TRUY CẬP (nhóm mới, chèn đầu) ─────────────────────────
G_HT = [
    tc('TC_01.001', 'Mở màn từ menu', 'P0', LIST_PRE, [MENU], '',
       ['Mở màn "Danh sách phiếu giao chỉ tiêu kinh doanh theo nhân viên"',
        'Có ô tìm nhanh (placeholder "Tìm theo số phiếu"), nút Tìm kiếm nâng cao',
        'Có nút Tạo mới, Xuất Excel, Cấu hình cột hiển thị']),
    tc('TC_01.002', 'Các cột mặc định và màu trạng thái', 'P0', 'Giống TC_01.001', [MENU], '',
       ['Cột hiện: STT, Số phiếu, Phòng ban, Năm, Người tạo, Ngày tạo, Người duyệt, Người cập nhật, Ngày cập nhật, Trạng thái, Hành động',
        'Cột Ngày duyệt ẩn mặc định, bật lại được ở Cấu hình cột',
        'Trạng thái: Đang tạo (xám), Chờ duyệt (cam), Đã duyệt (xanh lá), Hủy (đỏ)',
        'Ngày có kèm giờ; phiếu Đang tạo năm 2028 của A KHÔNG hiện với D (phiếu Đang tạo chỉ người lập thấy)']),
    tc('TC_01.003', 'Bấm số phiếu mở màn Chi tiết', 'P0', 'Giống TC_01.001', [MENU, 'Bấm số phiếu TPE_CTKDNV_2026.00012.'], '',
       ['Mở màn "Chi tiết phiếu giao chỉ tiêu kinh doanh theo nhân viên: TPE_CTKDNV_2026.00012", nhãn Đã duyệt cạnh tiêu đề',
        'Cột Hành động không có nút Xem riêng (xem chi tiết bằng cách bấm số phiếu)']),
    tc('TC_01.004', 'Tìm nhanh theo số phiếu', 'P1', 'Giống TC_01.001', [MENU, 'Gõ lần lượt vào ô tìm nhanh, bấm Enter.'],
       'tpe_ctkdnv_2026\n2027.00071\nKHONGCO',
       ['"tpe_ctkdnv_2026": ra TPE_CTKDNV_2026.00012 (không phân biệt hoa thường, khớp một phần)',
        '"2027.00071": ra đúng 1 phiếu', '"KHONGCO": bảng không có dòng nào']),
    tc('TC_01.005', 'Bộ lọc nâng cao và Làm mới', 'P1', 'Giống TC_01.001',
       [MENU, 'Bấm Tìm kiếm nâng cao, lọc Phòng ban = Kinh doanh 1, bấm Tìm kiếm.', 'Lọc thêm Năm = 2027.', 'Bấm Làm mới.'], '',
       ['Có ô lọc: Phòng ban, Năm, Người tạo, Người duyệt, Trạng thái (ô Công ty chỉ hiện với người xem mức Tổng công ty)',
        'Bước 2: chỉ còn 2 phiếu của KD1; bước 3: chỉ còn TPE_CTKDNV_2027.00071',
        'Bước 4: các ô lọc về trống, danh sách hiện lại đủ phiếu']),
    tc('TC_01.006', 'Sắp xếp và phân trang', 'P2', 'Giống TC_01.001', [MENU, 'Bấm tiêu đề cột Năm 2 lần.', 'Đổi số dòng / trang, bấm trang sau.'], '',
       ['Mặc định phiếu mới nhất ở đầu', 'Bấm lần 1 xếp tăng, lần 2 xếp giảm theo Năm; STT liên tục khi sang trang',
        'Cột STT, Hành động không sắp xếp']),
    tc('TC_01.007', 'Lối vào Giao chỉ tiêu NV chờ duyệt', 'P0', ACC_D + '\nCông ty TPE có phiếu Chờ duyệt TPE_CTKDNV_2027.00071; công ty TPSG có 1 phiếu Chờ duyệt.',
       [MENU_CD], '',
       ['Tiêu đề "Danh sách phiếu giao chỉ tiêu kinh doanh theo nhân viên chờ duyệt"',
        'Chỉ có TPE_CTKDNV_2027.00071 (phiếu Chờ duyệt của công ty đang làm việc), không có phiếu của TPSG',
        'Không có nút Tạo mới, không có ô lọc Trạng thái']),
    tc('TC_01.008', 'Hành động trên dòng theo trạng thái', 'P0', ACC_A + '\nA đã lập 4 phiếu: Đang tạo (2028), Chờ duyệt, Đã duyệt, Hủy.',
       [MENU, 'Mở menu ⋮ ở từng phiếu.'], '',
       ['Đang tạo: Sửa, Gửi duyệt, Hủy phiếu, In, Xuất Excel, Lịch sử',
        'Chờ duyệt: Hủy phiếu, In, Xuất Excel, Lịch sử (không có Sửa)',
        'Đã duyệt: In, Xuất Excel, Lịch sử', 'Hủy: chỉ Lịch sử (không In, không Xuất Excel)',
        'Nút không dùng được thì ẩn hẳn, không hiện xám']),
]

# ───────────────────────── THÊM MỚI — case thêm ─────────────────────────
PRE_TM = ACC_A + '\n' + PB
G_TM = [
    tc('TC_03.023', 'Ô Phòng ban chỉ có phòng được lập và đã có chỉ tiêu', 'P0', PRE_TM,
       [MENU, 'Bấm Tạo mới.', 'Chọn Năm 2027, mở ô Phòng ban.'], '',
       ['Ô Phòng ban có Kinh doanh 1, KHÔNG có Kinh doanh 3 (chưa có chỉ tiêu năm 2027), không có phòng A không quản lý',
        'Mặc định chọn sẵn phòng của A nếu phòng đó có trong danh sách',
        'Chọn KD1: bảng nạp Hà Nội, Hải Phòng, mỗi tỉnh sẵn 1 dòng nhân viên trống; dòng "Chỉ tiêu giao" bằng chỉ tiêu phòng (cộng dồn các khối)']),
    tc('TC_03.024', 'Phòng chưa có chỉ tiêu năm đang chọn', 'P1', PRE_TM, [MENU, 'Bấm Tạo mới.', 'Chọn Năm 2028 (chưa có phiếu theo phòng ban Đã duyệt).'], '',
       ['Ô Phòng ban không có phòng nào để chọn', 'Khối Chi tiết hiện "Chọn phòng ban để nạp chỉ tiêu"; không lưu được phiếu']),
    tc('TC_03.025', 'Đổi Năm / Phòng ban khi đã giao nhân viên', 'P1', PRE_TM + '\nPhòng KD1 có chỉ tiêu cả năm 2027 và 2026.',
       [MENU, 'Bấm Tạo mới, chọn Năm 2027, phòng KD1, giao Nguyễn Văn Nam- 11010031 ở Hà Nội.', 'Đổi Năm sang 2026, bấm Hủy.', 'Đổi Năm sang 2026, bấm Đồng ý.'], '',
       ['Hộp xác nhận "Đổi năm? Dữ liệu giao nhân viên đã nhập sẽ mất."',
        'Hủy: giữ Năm 2027 và dòng đã giao', 'Đồng ý: nạp lại chỉ tiêu năm 2026, dòng đã giao bị xoá',
        'Đổi phòng tương tự hiện "Đổi phòng? Dữ liệu giao nhân viên đã nhập sẽ mất."']),
    tc('TC_03.026', 'Bấm × ô Phòng ban — dropdown không đè hộp xác nhận', 'P1', 'Giống TC_03.025',
       [MENU, 'Bấm Tạo mới, chọn phòng KD1, giao 1 nhân viên.', 'Bấm dấu × ở ô Phòng ban.'], '',
       ['Hiện hộp xác nhận "Đổi phòng? …", danh sách chọn phòng KHÔNG bung ra đè lên hộp',
        'Bấm Hủy: ô Phòng ban vẫn là KD1, dữ liệu giữ nguyên']),
    tc('TC_03.027', 'Phòng đã có phiếu còn hiệu lực trong năm', 'P0', PRE_TM + '\nKD1 đã có phiếu TPE_CTKDNV_2027.00071 (Đang tạo) năm 2027.',
       [MENU, 'Bấm Tạo mới, chọn Năm 2027, phòng KD1, giao 1 nhân viên có Doanh số.', 'Bấm Lưu.'], '',
       ['Không lưu; chữ đỏ dưới ô Phòng ban "Phòng đã có phiếu TPE_CTKDNV_2027.00071 (Đang tạo) cho năm 2027"',
        'Nếu phiếu cũ đã Hủy thì lưu được phiếu mới']),
    tc('TC_03.028', 'Nhân viên đã giao ở cùng Tỉnh/TP không chọn lại được', 'P1', 'Giống TC_03.023',
       [MENU, 'Bấm Tạo mới, chọn KD1; Hà Nội dòng 1 chọn Nguyễn Văn Nam- 11010031.', 'Bấm "Thêm Nhân Viên" ở Hà Nội, mở ô chọn nhân viên dòng 2.', 'Mở ô chọn nhân viên ở Hải Phòng.'], '',
       ['Dòng 2 Hà Nội: danh sách chọn KHÔNG có Nguyễn Văn Nam', 'Hải Phòng: vẫn chọn được Nguyễn Văn Nam (khác tỉnh)',
        'Ô chọn tìm được theo tên hoặc mã nhân viên, chỉ có nhân viên đang làm việc của công ty']),
    tc('TC_03.029', 'Doanh số nhập số thập phân', 'P1', 'Giống TC_03.023',
       [MENU, 'Bấm Tạo mới, chọn KD1; Hà Nội chọn Nguyễn Văn Nam- 11010031, SL khách Hàng hóa 2.', 'Gõ vào ô Doanh số Hàng hóa lần lượt các giá trị ở Test Data, bấm Lưu.', 'Mở Chi tiết phiếu.'],
       '1500000.25\n1500000.256',
       ['1500000.25: ô hiện 1,500,000.25, lưu và xem lại đúng 1,500,000.25',
        '1500000.256: ô hiện 1,500,000.26 (làm tròn 2 số lẻ), giá trị lưu là 1,500,000.26',
        'Ô SL khách vẫn chỉ nhận số nguyên; dòng tỉnh, TỔNG cộng đúng phần thập phân']),
    tc('TC_03.030', 'Ô chọn nhân viên mở nhanh khi nhiều dòng', 'P1', 'Giống TC_03.023\nPhòng KD1 có chỉ tiêu ở khoảng 30 Tỉnh/TP, công ty có khoảng 400 nhân viên.',
       [MENU, 'Bấm Tạo mới, chọn KD1.', 'Ô "Hiển thị đến cấp" chọn "Đến Nhân viên".', 'Bấm vào ô chọn nhân viên của 1 dòng.'], '',
       ['Bảng bung tới cấp Nhân viên ngay (không treo trình duyệt)', 'Danh sách nhân viên chỉ nạp khi bấm vào ô, mở ra đầy đủ nhân viên để chọn',
        'Chọn "Chỉ Tỉnh/TP": bảng thu gọn còn dòng Tỉnh/TP']),
    tc('TC_03.031', 'Quay lại khi chưa lưu', 'P1', 'Giống TC_03.023',
       [MENU, 'Bấm Tạo mới, chọn KD1, nhập 1 dòng nhân viên.', 'Bấm Quay lại, bấm Ở lại.', 'Bấm Quay lại lần nữa, bấm Thoát.'], '',
       ['Hiện hộp "Thông tin chưa lưu" (2 nút Ở lại / Thoát)', 'Ở lại: vẫn ở form, số đã nhập còn nguyên', 'Thoát: về danh sách, không tạo phiếu']),
]

# ───────────────────────── CHỈNH SỬA — case thêm ─────────────────────────
G_SUA = [
    tc('TC_04.006', 'Nút Sửa chỉ có ở phiếu Đang tạo của chính mình', 'P0', ACC_A + '\nA có 4 phiếu: Đang tạo, Chờ duyệt, Đã duyệt, Hủy. A2 (cùng quyền) có 1 phiếu Đang tạo.',
       [MENU, 'Xem cột Hành động của các phiếu.', 'Mở Chi tiết phiếu Chờ duyệt và Đã duyệt.'], '',
       ['Chỉ phiếu Đang tạo của A có Sửa; phiếu Đang tạo của A2 không hiện với A', 'Màn Chi tiết phiếu Chờ duyệt, Đã duyệt không có nút Sửa']),
    tc('TC_04.007', 'Mở đường link Sửa của phiếu không còn Đang tạo', 'P1', ACC_A + '\n' + P1 + ' P1 đã Chờ duyệt.',
       ['1. Mở thẳng đường link màn Sửa của P1 (đã lưu từ lúc P1 còn Đang tạo).'], '',
       ['Hệ thống tự chuyển sang màn Chi tiết P1, không cho sửa',
        'Đang mở màn Sửa mà phiếu bị gửi duyệt ở tab khác thì bấm Lưu bị chặn "Chỉ sửa được phiếu ở trạng thái Đang tạo."']),
    tc('TC_04.008', 'Sửa lại nạp chỉ tiêu phòng mới nhất', 'P1', ACC_A + '\n' + P1 + ' P1 Đang tạo; sau đó phiếu theo phòng ban được sửa chỉ tiêu Hà Nội Doanh số Hàng hóa 3,000,000,000 → 3,500,000,000 và duyệt lại.',
       [MENU, 'Mở Sửa P1.'], '',
       ['Dòng "Chỉ tiêu giao" Hà Nội hiện số mới 3,500,000,000', 'Số đã giao cho nhân viên giữ nguyên; tô cam / bỏ tô cam theo số mới']),
    tc('TC_04.009', 'Phiếu bị Từ chối: hiện lý do, sửa và gửi lại', 'P0', ACC_A + '\n' + P1 + ' P1 vừa bị D Từ chối với lý do "Sai số liệu".',
       [MENU, 'Mở Sửa P1.', 'Sửa Doanh số, bấm Lưu và gửi.'], '',
       ['Form hiện dòng "Lý do từ chối: Sai số liệu"', 'Lưu và gửi thành công "Đã gửi duyệt TPE_CTKDNV_2027.00071", P1 Chờ duyệt, về danh sách']),
]

# ───────────────────────── GỬI DUYỆT — case thêm ─────────────────────────
G_GUI = [
    tc('TC_05.006', 'Gửi duyệt từ danh sách thành công', 'P0', ACC_A + '\n' + P1 + ' P1 Đang tạo. ' + ACC_D,
       [MENU, 'Ở dòng P1 bấm ⋮ > Gửi duyệt.', 'Bấm Hủy; bấm Gửi duyệt lần nữa và xác nhận.'], '',
       ['Hộp "Gửi duyệt phiếu TPE_CTKDNV_2027.00071?"', 'Hủy: phiếu vẫn Đang tạo',
        'Xác nhận: báo thành công, P1 chuyển Chờ duyệt', 'D (người có quyền Duyệt) nhận thông báo "[CTKDNV] Gửi duyệt: TPE_CTKDNV_2027.00071", bấm vào mở Chi tiết P1']),
    tc('TC_05.007', 'Gửi duyệt khi phòng không còn chỉ tiêu đã duyệt', 'P1', ACC_A + '\n' + P1 + ' P1 Đang tạo; sau đó phiếu theo phòng ban TPE_CTKD_2027.00051 bị Hủy duyệt.',
       [MENU, 'Ở dòng P1 bấm ⋮ > Gửi duyệt, xác nhận.'], '',
       ['Báo "Phòng chưa có chỉ tiêu được duyệt cho năm 2027" (không còn đuôi "— mở Sửa để kiểm tra lại phiếu")', 'P1 vẫn Đang tạo']),
    tc('TC_05.008', 'Công ty chưa có người duyệt', 'P2', ACC_A + '\n' + P1 + ' P1 Đang tạo; công ty TPE không ai có quyền ' + Q_APPROVE + '.',
       [MENU, 'Gửi duyệt P1.'], '', ['Báo "Chưa phân quyền người duyệt"', 'P1 vẫn Đang tạo']),
]

# ───────────────────────── DUYỆT / TỪ CHỐI / HỦY DUYỆT / HỦY PHIẾU (nhóm mới) ─────────────────────────
PEND = ACC_D + '\n' + P1 + ' P1 Chờ duyệt.'
G_DUYET = [
    tc('TC_07.001', 'Duyệt phiếu', 'P0', PEND, [MENU_CD, 'Ở dòng P1 bấm Duyệt.', 'Ở màn Chi tiết bấm Duyệt, xác nhận.'], '',
       ['Bấm Duyệt ở danh sách mở màn Chi tiết P1 (có nút Duyệt, Từ chối)',
        'Hộp "Duyệt phiếu TPE_CTKDNV_2027.00071? Phiếu đã duyệt không sửa được."',
        'Xác nhận: P1 Đã duyệt, có Người duyệt / Ngày duyệt, quay về danh sách; A nhận thông báo "[CTKDNV] Đã duyệt: TPE_CTKDNV_2027.00071"']),
    tc('TC_07.002', 'Từ chối ngay ở danh sách', 'P0', PEND, [MENU_CD, 'Ở dòng P1 bấm ⋮ > Từ chối.', 'Nhập lý do "Sai số liệu", bấm Từ chối.'], '',
       ['Popup "Từ chối phiếu" kèm ô Lý do bắt buộc', 'P1 về Đang tạo; A nhận thông báo "[CTKDNV] Từ chối: TPE_CTKDNV_2027.00071. Lý do: Sai số liệu"',
        'Nút Từ chối ở màn Chi tiết cho kết quả giống hệt']),
    tc('TC_07.003', 'Từ chối bỏ trống lý do', 'P1', PEND, [MENU_CD, 'Ở dòng P1 bấm ⋮ > Từ chối.', 'Để trống lý do (hoặc chỉ gõ dấu cách), bấm Từ chối.'], '',
       ['Báo "Bắt buộc phải nhập" ở ô Lý do, không từ chối', 'P1 vẫn Chờ duyệt']),
    tc('TC_07.004', 'Hủy duyệt bắt buộc nhập lý do', 'P0', ACC_D + '\n' + P1 + ' P1 Đã duyệt.',
       [MENU, 'Ở dòng P1 bấm ⋮ > Hủy duyệt.', 'Để trống lý do, bấm Hủy duyệt.', 'Nhập lý do "Điều chỉnh chỉ tiêu", bấm Hủy duyệt.'], '',
       ['Popup "Hủy duyệt phiếu": "Hủy duyệt phiếu TPE_CTKDNV_2027.00071? Phiếu trở về Đang tạo để người lập sửa." kèm ô Lý do',
        'Bỏ trống: báo "Bắt buộc phải nhập", không hủy duyệt',
        'Có lý do: P1 về Đang tạo; A nhận thông báo "[CTKDNV] Hủy duyệt: TPE_CTKDNV_2027.00071. Lý do: Điều chỉnh chỉ tiêu"']),
    tc('TC_07.005', 'Lý do Hủy duyệt / Hủy phiếu quá 255 ký tự', 'P2', 'Giống TC_07.004', [MENU, 'Hủy duyệt P1 với lý do 256 ký tự.'], 'Chuỗi 256 ký tự',
       ['Báo "Lý do tối đa 255 ký tự", P1 giữ nguyên trạng thái', 'Lý do đúng 255 ký tự thì thực hiện được']),
    tc('TC_07.006', 'Hủy phiếu bắt buộc nhập lý do', 'P0', ACC_A + '\n' + P1 + ' P1 Chờ duyệt.',
       [MENU, 'Ở dòng P1 bấm ⋮ > Hủy phiếu.', 'Nhập lý do "Lập nhầm", bấm Hủy phiếu.', 'Bấm Tạo mới, chọn Năm 2027, phòng KD1.'], '',
       ['Popup "Hủy phiếu": "Hủy phiếu TPE_CTKDNV_2027.00071? Phiếu Hủy không sửa được; phòng được tạo phiếu khác cho năm 2027." kèm ô Lý do bắt buộc',
        'P1 chuyển Hủy (nhãn đỏ), không gửi thông báo', 'Bước 3: lập được phiếu mới cho KD1 năm 2027']),
    tc('TC_07.007', 'Hai người thao tác cùng lúc', 'P1', PEND + '\nD và D2 (cùng quyền Duyệt) cùng mở Chi tiết P1.',
       ['1. D bấm Duyệt, xác nhận.', 'D2 (chưa tải lại trang) bấm Từ chối, nhập lý do, xác nhận.'], '',
       ['D2 bị chặn "Trạng thái đã bị thay đổi. Vui lòng load lại trang"', 'P1 giữ trạng thái Đã duyệt']),
    tc('TC_07.008', 'Phiếu theo phòng ban không Hủy duyệt được khi phiếu NV đang dùng', 'P0',
       'Tài khoản D3 có quyền "Duyệt chỉ tiêu kinh doanh theo phòng ban". ' + P1 + ' P1 Chờ duyệt (hoặc Đã duyệt).',
       ['1. Vào Giao chỉ tiêu kinh doanh > Theo phòng ban, Hủy duyệt phiếu TPE_CTKD_2027.00051 (nhập lý do).'], '',
       ['Bị chặn "Đã có phiếu giao chỉ tiêu theo nhân viên TPE_CTKDNV_2027.00071 dùng chỉ tiêu của phiếu này, cần hủy duyệt/từ chối phiếu đó trước"',
        'P1 Đang tạo hoặc Hủy thì phiếu theo phòng ban Hủy duyệt được']),
]

# ───────────────────────── LỊCH SỬ THAY ĐỔI (nhóm mới) ─────────────────────────
G_LS = [
    tc('TC_08.001', 'Lịch sử chuyển trạng thái kèm lý do', 'P0', ACC_D + '\n' + P1 + ' P1 đã đi qua: Tạo mới, Gửi duyệt, Từ chối (lý do "Sai số liệu"), Gửi duyệt lại, Duyệt, Hủy duyệt (lý do "Điều chỉnh"), Hủy phiếu (lý do "Lập nhầm").',
       [MENU, 'Ở dòng P1 bấm ⋮ > Lịch sử.'], '',
       ['Lịch sử xếp mới → cũ, mỗi dòng có người thao tác và thời gian',
        'Gửi duyệt / Duyệt / Từ chối / Hủy duyệt / Hủy hiện nhóm "Thay đổi trạng thái" (màu cam) kèm "Trạng thái A → B"',
        'Dòng Từ chối có "Lý do từ chối: Sai số liệu", Hủy duyệt có "Lý do hủy duyệt: Điều chỉnh", Hủy có "Lý do hủy: Lập nhầm"']),
    tc('TC_08.002', 'Lịch sử Tạo mới và Sửa', 'P1', ACC_A + '\n' + P1 + ' P1 Đang tạo.', [MENU, 'Mở Sửa P1, đổi Doanh số 1 dòng, bấm Lưu.', 'Mở Lịch sử P1.'], '',
       ['Có dòng Tạo mới và dòng Thay đổi thông tin của A', 'Dòng Thay đổi thông tin ghi Số phiếu, Năm, Phòng ban của phiếu']),
]

# ───────────────────────── XEM CHI TIẾT PHIẾU (nhóm mới) ─────────────────────────
G_XEM = [
    tc('TC_09.001', 'Giao diện màn Chi tiết', 'P0', ACC_D + '\nPhiếu TPE_CTKDNV_2026.00012 Đã duyệt, KD1, Hà Nội giao 2 nhân viên.', [MENU, 'Bấm số phiếu TPE_CTKDNV_2026.00012.'], '',
       ['Tiêu đề "Chi tiết phiếu giao chỉ tiêu kinh doanh theo nhân viên: TPE_CTKDNV_2026.00012" kèm nhãn Đã duyệt; khối "Thông tin phiếu" KHÔNG có nhãn trạng thái riêng, không có ô Số phiếu',
        'Dòng người tạo / ngày tạo ở góc khối; ô Năm, Phòng ban khung xám chỉ đọc',
        'Tên nhân viên in đậm, mã nhân viên và "(2 nhân viên)" ở dòng tỉnh chữ mờ; ô số không sửa được',
        'Tab "Tổng hợp" xem được; không có nút Lưu']),
    tc('TC_09.002', 'Nút ở màn Chi tiết khớp danh sách', 'P0', 'Giống TC_01.008',
       [MENU, 'Lần lượt mở Chi tiết phiếu Đang tạo (A), Chờ duyệt (A rồi D), Đã duyệt (D), Hủy.'], '',
       ['Đang tạo (A): Sửa, Gửi duyệt, Hủy phiếu, Xuất Excel, In', 'Chờ duyệt: A thấy Hủy phiếu; D thấy Duyệt, Từ chối',
        'Đã duyệt (D): Hủy duyệt, Xuất Excel, In', 'Hủy: chỉ Quay lại', 'Nút ở Chi tiết giống menu ⋮ của cùng phiếu ngoài danh sách (trừ Lịch sử)']),
    tc('TC_09.003', 'Mở đường link phiếu không có quyền xem', 'P1', 'Tài khoản N không có quyền nào của màn; phiếu TPE_CTKDNV_2026.00012 do người khác lập.',
       ['1. Đăng nhập N, mở thẳng đường link Chi tiết phiếu TPE_CTKDNV_2026.00012.'], '',
       ['Báo "Phiếu không tồn tại hoặc bạn không có quyền xem", không hiện dữ liệu phiếu']),
]

# ───────────────────────── IN PHIẾU & XUẤT EXCEL (nhóm mới) ─────────────────────────
G_IN = [
    tc('TC_10.001', 'In phiếu', 'P0', 'Giống TC_09.001', [MENU, 'Ở dòng TPE_CTKDNV_2026.00012 bấm ⋮ > In.'], '',
       ['Cửa sổ xem trước khổ A4 ngang: đầu trang công ty của phiếu, "Số:", "Ngày tạo:", tiêu đề "PHIẾU GIAO CHỈ TIÊU KINH DOANH THEO NHÂN VIÊN"',
        'Dòng thông tin "Năm: 2026 · Phòng ban: …" — KHÔNG có Trạng thái',
        'Bảng Giao chỉ tiêu (Chỉ tiêu giao, tổng tỉnh, dòng nhân viên) và mục "Tổng hợp theo nhân viên"',
        'Khối ký Người lập · Trưởng phòng · Người duyệt, mỗi ô có "(Ký, ghi rõ họ tên)", khoảng trống để ký rồi mới tới tên; KHÔNG có chữ "Ngày …" dưới tên']),
    tc('TC_10.002', 'Xuất Excel 1 phiếu', 'P1', 'Giống TC_09.001', [MENU, 'Ở dòng TPE_CTKDNV_2026.00012 bấm ⋮ > Xuất Excel.'], '',
       ['Tải file tên là số phiếu, có 2 trang tính "Giao chỉ tiêu" và "Tổng hợp theo nhân viên"', 'Số trong file khớp màn Chi tiết, định dạng 1,234,567']),
    tc('TC_10.003', 'Xuất Excel danh sách', 'P1', 'Giống TC_01.001', [MENU, 'Lọc Năm = 2027.', 'Bấm Xuất Excel, chọn cột, bấm Xuất.'], '',
       ['Hiện popup chọn trường (Số phiếu, Phòng ban, Năm, Người tạo, Ngày tạo, Người duyệt, Ngày duyệt, Trạng thái…)',
        'File chỉ có phiếu năm 2027 theo đúng bộ lọc, đúng các cột đã chọn']),
]

# ───────────────────────── PHÂN QUYỀN (nhóm mới, cuối) ─────────────────────────
G_PQ = [
    tc('TC_11.001', 'Tạo mới cần quyền ' + Q_CREATE, 'P0', 'Tài khoản V3: chỉ có quyền ' + Q_VIEW + ' mức Công ty.', [MENU], '',
       ['Không có nút Tạo mới', 'Mở thẳng đường link màn Tạo rồi bấm Lưu: bị chặn, không tạo phiếu']),
    tc('TC_11.002', 'Sửa / Gửi duyệt / Hủy phiếu chỉ người lập', 'P0', ACC_A + '\nA2 cùng quyền với A, cùng công ty. ' + P1 + ' P1 Đang tạo.',
       ['1. Đăng nhập A2.', 'Vào danh sách, tìm P1.'], '',
       ['A2 không thấy P1 (phiếu Đang tạo chỉ người lập thấy)', 'Khi P1 Chờ duyệt: A2 thấy P1 (nếu có quyền Xem) nhưng không có Hủy phiếu']),
    tc('TC_11.003', 'Duyệt / Từ chối / Hủy duyệt cần quyền ' + Q_APPROVE, 'P0',
       'Tài khoản D3 chỉ có "Duyệt chỉ tiêu kinh doanh theo phòng ban" + ' + Q_VIEW + ' mức Công ty. ' + P1 + ' P1 Chờ duyệt.',
       ['1. Đăng nhập D3, mở danh sách và Chi tiết P1.', 'Đăng nhập D (có quyền ' + Q_APPROVE + '), làm lại.'], '',
       ['D3: không có Duyệt, Từ chối ở danh sách lẫn Chi tiết (quyền duyệt phiếu theo phòng ban không dùng cho phiếu này)',
        'D: có Duyệt, Từ chối; sau khi Duyệt có Hủy duyệt']),
    tc('TC_11.004', 'Quyền Duyệt chỉ áp dụng công ty đang làm việc', 'P0', 'D có quyền ' + Q_APPROVE + ' ở TPE, không có ở TPSG. Phiếu Chờ duyệt của TPSG; D có ' + Q_VIEW + ' mức Tổng công ty.',
       [MENU, 'Mở Chi tiết phiếu Chờ duyệt của TPSG.'], '', ['Xem được phiếu nhưng không có Duyệt, Từ chối']),
    tc('TC_11.005', 'Quyền ' + Q_VIEW + ' mức Tổng công ty / Công ty', 'P0', 'V1 có ' + Q_VIEW + ' mức Tổng công ty; V2 mức Công ty (TPE). TPE và TPSG đều có phiếu Đã duyệt.',
       [MENU, 'Đăng nhập lần lượt V1, V2.'], '',
       ['V1: thấy phiếu của mọi công ty, có ô lọc Công ty', 'V2: chỉ thấy phiếu của TPE, không có ô lọc Công ty', 'Cả hai không thấy phiếu Đang tạo của người khác']),
    tc('TC_11.006', 'Không có quyền ' + Q_VIEW, 'P0', ACC_A + '\nA đã lập P1 (Đã duyệt); phòng khác có phiếu Đã duyệt do người khác lập.',
       [MENU], '', ['A chỉ thấy phiếu mình lập (và phiếu mình đã duyệt nếu có), không thấy phiếu của phòng khác']),
    tc('TC_11.007', 'Phòng được chọn khi tạo phiếu theo quyền Xem', 'P1', ACC_A + '\nV4: có ' + Q_CREATE + ' và ' + Q_VIEW + ' mức Công ty (TPE). KD1, KD2 đều có chỉ tiêu Đã duyệt năm 2027.',
       [MENU, 'Đăng nhập A, bấm Tạo mới, Năm 2027, mở ô Phòng ban.', 'Đăng nhập V4, làm lại.'], '',
       ['A: chỉ có KD1 (phòng A quản lý và có chỉ tiêu)', 'V4: có cả KD1, KD2 (mọi phòng của công ty đã có chỉ tiêu năm 2027)']),
]

# Cập nhật case cũ (theo code mới): TC_03.001 bỏ ô Số phiếu (#12231).
UPD = {
    'TC_03.001': {
        'I': exp(['Tiêu đề "Tạo phiếu giao chỉ tiêu kinh doanh theo nhân viên"',
                  'Khối "Thông tin phiếu": Năm (dấu * đỏ), Phòng ban (dấu * đỏ); KHÔNG còn ô Số phiếu (số phiếu hiện trên tiêu đề màn Chi tiết sau khi lưu)',
                  'Khối "Chi tiết" có 2 thẻ "Giao chỉ tiêu", "Tổng hợp"',
                  'Chân trang: Lưu, Lưu và gửi, Quay lại',
                  'KHÔNG có ô Công ty (công ty = công ty người tạo), KHÔNG có nút Lưu nháp, Lưu và tiếp tục']),
        'M': 'Cập nhật 01/12/2026: bỏ ô Số phiếu khỏi khối Thông tin phiếu (#12231). Cần test lại.',
    },
}


def main():
    outdir = sys.argv[1]
    blocks = {
        'HT': [sec('I. HIỂN THỊ & TRUY CẬP')] + G_HT,
        'TM': G_TM, 'SUA': G_SUA, 'GUI': G_GUI,
        'DUYET': [sec('V. DUYỆT / TỪ CHỐI / HỦY DUYỆT / HỦY PHIẾU')] + G_DUYET
                 + [sec('VI. LỊCH SỬ THAY ĐỔI')] + G_LS
                 + [sec('VII. XEM CHI TIẾT PHIẾU')] + G_XEM
                 + [sec('VIII. IN PHIẾU & XUẤT EXCEL')] + G_IN,
        'PQ': [sec('X. PHÂN QUYỀN')] + G_PQ,
    }
    groups = {  # nhãn cột B cho case đầu mỗi nhóm mới
        'TC_01.001': 'HIỂN THỊ & TRUY CẬP', 'TC_07.001': 'DUYỆT / TỪ CHỐI / HỦY DUYỆT / HỦY PHIẾU', 'TC_08.001': 'LỊCH SỬ THAY ĐỔI',
        'TC_09.001': 'XEM CHI TIẾT PHIẾU', 'TC_10.001': 'IN PHIẾU & XUẤT EXCEL', 'TC_11.001': 'PHÂN QUYỀN',
    }
    for rows in blocks.values():
        for r in rows:
            if r[2] in groups:
                r[0], r[1] = MOD, groups[r[2]]
    ids = [r[2] for b in blocks.values() for r in b if r[2].startswith('TC_')]
    assert len(ids) == len(set(ids))
    json.dump({'desc': DESC, 'blocks': blocks, 'upd': UPD,
               'renames': {'I. THÊM MỚI': 'II. THÊM MỚI', 'II. CHỈNH SỬA': 'III. CHỈNH SỬA', 'III. GỬI DUYỆT': 'IV. GỬI DUYỆT',
                           'IV. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC': 'IX. RÀNG BUỘC VỚI CÁC CHỨC NĂNG KHÁC'}},
              open(os.path.join(outdir, 'tab53.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('new cases', len(ids), {k: len(v) for k, v in blocks.items()})


if __name__ == '__main__':
    main()
