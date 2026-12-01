import sys
from copy import copy
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
F = sys.argv[1]
wb = load_workbook(F)
ws = wb['Chi tiết 2 tháng']

T = {
'1.1.1':'Đồng bộ giao diện các màn hình, bảng dữ liệu và bản in',
'1.1.1.1':'Thống nhất các thành phần dùng chung: tab, nút gạt, thẻ khách hàng, ô chọn dạng popup; chuẩn hoá tiêu đề khối và form Meeting',
'1.1.1.2':'Chuyển các màn in cũ sang cửa sổ xem trước bản in dùng chung',
'1.1.1.3':'Màn tìm hợp đồng: biểu tượng sắp xếp đồng bộ với bảng dữ liệu chuẩn',
'1.1.1.4':'Phân hệ Bán hàng: làm gọn tiêu đề bộ lọc và tiêu đề khung theo giao diện mới',
'1.1.1.5':'Chuẩn hoá bộ lọc, cấu hình cột, sắp xếp mặc định; tự chuyển tới ô nhập sai; trang vẫn hoạt động khi có lỗi kết nối',
'1.1.1.6':'Đồng bộ bảng dữ liệu theo chuẩn MISA, ô nhập, thanh cuộn, bộ lọc và thông báo lỗi trên biểu mẫu',
'1.1.2':'Menu và thanh tiêu đề',
'1.1.2.1':'Hoàn thiện menu, thanh tiêu đề và liên kết qua lại giữa ERP và HRM',
'1.1.2.2':'Điều chỉnh màu nền menu mở rộng cho hài hoà với thanh menu',
'1.1.2.3':'Chuyển 4 phân hệ cũ sang menu bên theo chuẩn mới, hiển thị tên màn hình trên thanh tiêu đề, thu gọn menu theo kiểu MISA',
'1.1.2.4':'Gom nhóm menu danh mục Hàng hoá, Xe – Logistics, Catalog',
'1.1.2.5':'Thêm lối tắt mở Trợ lý AI và Tin nhắn trên thanh tiêu đề',
'1.2.1.1':'Giao diện app theo thiết kế mới: bộ lọc, thanh tiêu đề theo màu từng phân hệ, hiệu ứng chờ trên nút, chọn khách hàng dùng chung',
'1.2.1.2':'Làm lại phân hệ Meeting trên app đồng bộ với web: thanh tiêu đề, chuông thông báo, bộ lọc',
'1.2.1.3':'Rà soát và làm lại màn hình cũ của 4 phân hệ; đơn từ có Lưu nháp và cảnh báo khi chưa lưu; cập nhật màn làm bài thi',
'1.2.1.4':'Chạm ra ngoài để đóng bàn phím; bổ sung biểu tượng cho toàn bộ nút trên app',
'1.2.1.5':'Làm lại Việc của tôi trên app: bộ lọc, màn hình khi chưa có dữ liệu, hộp thoại đồng bộ, chọn nhân sự theo cách mới',
'1.2.1.6':'Màn Đăng nhập và Chọn phân hệ trên app theo giao diện mới đồng bộ web',
'1.2.1.7':'Làm lại danh sách và màn đăng ký Đơn đi muộn/về sớm, Kết thúc sớm, Duyệt thay đổi giờ kết thúc',
'1.2.1.8':'Biểu tượng thông báo theo từng loại, bấm chuông mở đúng phân hệ, màn Cài đặt mới (Nhắc việc, Thông báo cơm)',
'1.2.1.9':'Làm lại màn Chấm công và Lịch sử chấm công, thẻ Đơn xin nghỉ mới, hiển thị số thông báo chưa đọc trên biểu tượng app',
'1.2.1.10':'Ô chọn ngày mới có âm lịch, Thích/Trả lời bình luận, hiển thị trạng thái Đã báo vắng, biểu tượng app mới',
'1.2.1.11':'Đưa phân hệ Công việc lên đầu màn chọn phân hệ, thêm bảng chuyển nhanh phân hệ',
'1.3.1':'Đóng gói và phát hành app (TestFlight, App Store, Google Play)',
'1.3.1.1':'Phát hành các bản app HRM TPE và Tân Phát ERP-HRM trên iOS và Android, cập nhật logo ETEK SOFTS mới',
'1.3.1.2':'Tự động gia hạn bản thử nghiệm TestFlight, tách phiên bản riêng theo từng khách hàng',
'1.3.1.3':'Tách bản app theo cổng của từng khách hàng, đổi tên app hiển thị trên điện thoại',
'1.3.2':'Nâng cấp nền tảng và chính sách app',
'1.3.2.2':'Nâng cấp công cụ đóng gói Android lên phiên bản mới',
'2.1.1.1':'Gắn nhiệm vụ vào Nhóm trao đổi: tab Nhiệm vụ của nhóm, chọn nhóm trao đổi khi tạo, mở nhanh tin nhắn gốc',
'2.1.1.2':'Gõ # trong chat để chèn nhiệm vụ, tạo nhiệm vụ từ tin nhắn, hiển thị thẻ nhiệm vụ trong chat nhóm',
'2.1.1.3':'Kiểm soát khi bớt thành viên hoặc hạ vai trò người còn việc dở, đóng nhóm thì huỷ việc dở; siết quyền xem/sửa nhiệm vụ',
'2.1.1.4':'Thông báo thay đổi trạng thái nhiệm vụ ngay trong nhóm, bấm để mở chi tiết; thẻ nhiệm vụ và tab Nhiệm vụ tự cập nhật tức thời',
'2.1.2.1':'Bình luận nhiệm vụ / vấn đề: ghim, đánh dấu đã giải quyết, quản lý xoá, phân trang, hiển thị thời gian',
'2.1.2.2':'Ghi nhận thao tác hệ thống trong bình luận; gắn tên người bằng @ như chat, gợi ý cả cộng tác viên',
'2.1.3':'Màn tạo / sửa / xem chi tiết nhiệm vụ',
'2.1.3.1':'Giao nhiệm vụ cho cộng tác viên; nút Giao cho tôi ở Nhiệm vụ và Vấn đề',
'2.1.3.2':'Làm lại giao diện nhiệm vụ: tạo/sửa/xem trên cùng một khung, nhập kết quả, thao tác nhanh ngay trên dòng',
'2.2.1':'Thu hồi / Huỷ / Gia hạn nhiệm vụ',
'2.2.1.1':'Đề nghị gia hạn, theo dõi nhiệm vụ, lọc nhiệm vụ quá hạn, sửa nhanh từng thông tin',
'2.2.1.2':'Thu hồi và Huỷ nhiệm vụ',
'2.3.1.1':'Đưa màn Nhiệm vụ / Vấn đề lên app, bộ lọc đồng bộ web, bấm thông báo mở đúng màn',
'2.3.1.2':'Bình luận nhiệm vụ / vấn đề trên app: ghim, đánh dấu đã giải quyết, phân trang',
'2.3.1.3':'Thu hồi / Huỷ nhiệm vụ ở màn chi tiết trên app',
'2.3.1.4':'Nhiệm vụ trên app: chi tiết 3 tab, danh sách theo nhóm, tạo/sửa, báo kết quả, thao tác nhanh',
'2.3.1.5':'Nút Giao cho tôi ở ô Người thực hiện; chi tiết nhiệm vụ ưu tiên phần trao đổi, Bình luận tách thành tab riêng',
'3.1':'Làm lại UI/UX phần Vấn đề (tương tự Nhiệm vụ)',
'3.1.1':'Màn tạo / sửa / xem chi tiết / xử lý vấn đề',
'3.1.1.1':'Xem chi tiết vấn đề 4 tab, nút thao tác theo từng bước, theo dõi vấn đề, phân quyền với tệp đính kèm',
'3.1.1.2':'Form tạo/sửa vấn đề mới, sửa nhanh từng thông tin, tự động theo dõi, đánh dấu đỏ ô bắt buộc',
'3.1.1.3':'Đủ các bước xử lý: phân công, báo xử lý, đổi người phụ trách, đóng vấn đề',
'3.1.1.4':'Thêm / xoá tệp sau khi tạo vấn đề, tách riêng tệp chứng cứ',
'3.1.1.6':'Áp dụng giao diện vấn đề mới cho 13 màn hình, tăng tốc độ tải',
'3.1.2.1':'Tab Vấn đề trong nhóm; thẻ vấn đề trong chat cập nhật tức thời; tạo vấn đề từ tin nhắn trên web',
'3.2':'Bổ sung chức năng nhỏ phần Vấn đề (tương tự Nhiệm vụ): Đề nghị gia hạn, Duyệt gia hạn',
'3.3':'Đưa chức năng Vấn đề lên mobile app (tương tự Nhiệm vụ)',
'3.3.1.2':'Hiển thị thẻ vấn đề trong chat trên app, tạo vấn đề từ tin nhắn, đếm số vấn đề đang mở',
'4.1.1':'Check-in phòng họp, kiosk, mã QR',
'4.1.1.1':'Quét mã QR check-in / check-out phòng họp trên app',
'4.1.1.2':'Check-in/check-out phòng họp, tự huỷ khi không check-in, mã QR, kiosk trên máy tính bảng, nhắc lịch, dịch vụ phòng',
'4.1.2.1':'Chức năng đặt phòng họp giai đoạn 1 và cập nhật',
'4.1.2.2':'Rút gọn đặt phòng: gợi ý phòng trống, đề xuất đặt phòng ngay sau khi lên lịch họp, nút Đăng ký phòng ở màn xem',
'4.1.3.1':'Thứ tự ưu tiên phòng họp, sắp xếp phòng theo thứ tự',
'4.1.3.3':'Tổng quan phòng họp trống dạng lưới trên app',
'5.1':'Nhóm trao đổi và Chat trên web',
'5.1.1':'Nhóm trao đổi và chat 1-1, nhận tin nhắn tức thời',
'5.1.2':'Xoá tin ở phía tôi, trạng thái đang soạn tin, đang trực tuyến, ảnh đại diện theo hồ sơ, lưu nháp tin theo từng hội thoại',
'5.1.3':'Chia sẻ tin nhắn sang nhiều hội thoại, thanh thao tác trên tin nhắn, nhãn Dự án trong lịch sử',
'5.1.4':'Nhóm trao đổi gắn Dự án khách hàng, @all nhắc cả nhóm, xem thông tin cá nhân và nhắn tin 1-1',
'5.1.5':'Tạo nhắc việc nhanh từ tin nhắn, thanh thao tác tin nhắn lớn hơn, cỡ chữ dễ đọc, đếm ký tự khi soạn',
'5.1.6':'Tab Thành viên nhóm có phân trang; chọn thành viên theo vai trò, đổi vai trò hoặc mời ra hàng loạt; tự rời nhóm',
'5.1.7':'Hiển thị họ tên và mã công ty của người khác công ty trong chat',
'5.1.8':'Chụp màn hình và chỉnh ảnh, nén ảnh, thông báo tin nhắn trên web và điện thoại, biểu tượng cảm xúc/sticker, đánh dấu tin chưa đọc',
'5.1.9':'Khung bên phải tổng hợp Ảnh, Tệp, Link, Nhiệm vụ của hội thoại',
'5.1.10':'Gửi yêu cầu hỗ trợ / báo lỗi: chụp trang đang xem và gửi vào chat',
'5.1.11':'Tối ưu nhóm đông người: hiển thị người đã đọc, gửi thông báo theo từng đợt, đếm tin chưa đọc nhanh, thông báo tới nhanh hơn',
'5.1.12':'Hoàn thiện giao diện chat, tăng tốc tab Vấn đề của nhóm',
'5.1.13':'Giao diện chat mới, tab Meeting trong nhóm, mở Chat dạng ngăn bên cạnh trang đang làm, tin nhắn dạng bong bóng',
'6.3.1':'Mua hàng (đặt hàng nhà cung cấp, yêu cầu đặt / nhập hàng, mua dịch vụ)',
'7.1.1':'Bộ màn hình demo phân hệ Kế toán (thực hiện tháng 07–08/2026)',
'7.1.1.6':'Sổ Cái S03b-DN theo tài khoản và pháp nhân',
'7.1.1.14':'Màn chọn phân hệ 2 cấp, phân quyền dạng bảng ma trận',
'8.1':'Trợ lý AI tra cứu và trả lời số liệu nghiệp vụ',
'8.1.1':'Tra cứu báo giá, phòng họp, công/phép/công tác cho lãnh đạo; thống kê nghỉ, đi muộn, công việc trong ngày',
'8.1.2':'Tra cứu thành phần tham gia meeting (phía công ty, điểm danh, khách hàng)',
'8.1.3':'Báo cáo phát triển thị trường: phân cấp theo tiêu chí, chi tiết chỉ tiêu, tra cứu các công ty khác',
'8.1.4':'Báo cáo kết quả Dự án TKT, thống kê dự án theo tháng, nhóm giải pháp, lĩnh vực, loại hình',
'8.1.5':'Tổng hợp và thống kê giải pháp theo phòng ban (đủ 4 vai trò), báo cáo giải pháp cho lãnh đạo',
'8.1.6':'Trả lời đúng số liệu được hỏi, giới hạn số lượng hiển thị, ghi nhớ đối tượng đang trao đổi, kiểm soát phạm vi dữ liệu theo quyền',
'8.1.7':'Phát triển thị trường: trả lời gọn, tìm kiếm trên toàn tập đoàn, phân trang kết quả',
'8.1.8':'Dự án TKT: danh sách gọn, thống kê theo tháng, hiểu câu hỏi theo kỳ',
'8.1.9':'Giải pháp: tính cả giải pháp đã hoàn thành, phạm vi theo quyền, thống kê trễ hạn và tiến trình',
'8.2':'Cấu hình model AI, hạn mức sử dụng và thống kê chi phí',
'8.2.1':'Chọn model AI (có DeepSeek), bảng giá, so sánh các model, bộ câu hỏi đánh giá chất lượng',
'8.2.2':'Màn Thống kê sử dụng Trợ lý AI: lọc/sắp xếp, thống kê theo model, đặt hạn mức riêng từng người và theo cấp bậc',
'8.2.3':'Cải tiến màn cấu hình model, thống kê theo model',
'8.2.4':'Giảm chi phí cho mỗi câu hỏi',
'8.3.1':'Trang trò chuyện với TPE SMART AGENT: danh sách hội thoại, ghim hội thoại, câu trả lời trình bày rõ ràng, dễ đọc',
'8.3.2':'Mở Trợ lý AI dạng ngăn bên cạnh, dùng ngay trên trang đang làm',
'8.3.3':'TPE SMART AGENT trên app mobile',
'8.3.4':'Gợi ý câu hỏi tiếp theo, số công tháng lấy theo bảng chấm công chi tiết, trả lời ngắn gọn khi không có dữ liệu',
'9.1.1':'Báo lịch từ Việc của tôi, xem lịch, cấu hình thứ tự hiển thị lãnh đạo',
'10.1.1':'Nhắc hạn công việc, cài đặt nhắc việc theo từng người, bản tin đầu ngày, menu Tạo mới đủ 8 loại',
'10.1.2':'Nhắc việc cho nhiều người, chọn nhân viên theo nhiều điều kiện lọc trên web và app',
'10.1.3':'Thông báo nội bộ có thời gian áp dụng hiển thị trên Lịch làm việc',
'10.1.4':'Tắt chuông thông báo theo khung giờ trong Cài đặt thông báo trên app',
'10.1.5':'Việc của tôi trên web: Danh bạ cá nhân, Loại nhắc việc, nhóm Đã kết thúc',
'10.1.6':'Việc của tôi trên app: Danh bạ cá nhân, Loại nhắc việc, nhóm Đã kết thúc',
'10.1.7':'Việc của tôi: nhắc hạn, lọc theo loại việc và trạng thái, 5 kiểu sắp xếp, việc quá hạn xếp cuối',
'10.1.8':'Lọc phiếu giao việc theo quyền, lọc nhiệm vụ theo hạn và nhãn, xem biên bản theo phần được chọn',
'10.2.1':'Biểu tượng theo từng loại thông báo, tắt chuông theo khung giờ trên web và app',
'10.2.2':'Thông báo hiển thị đủ thông tin chính, nút Xem thêm, ẩn nội dung nhạy cảm trên màn hình khoá',
'10.2.3':'Tiêu đề thông báo dễ hiểu trên màn hình khoá, trên web và trong danh sách; bấm vào mở đúng phiếu',
'10.2.4':'Màn hình đang mở tự cập nhật khi có thông báo mới',
}
COST = {'1':0,'2':30000000,'3':20000000,'4':45000000,'5':200000000,'6':120000000,
        '8':250000000,'9':4000000,'10':20000000,'11':120000000}

LAST = 183
for r in range(3, LAST+1):
    k = str(ws.cell(r,1).value)
    if k in T: ws.cell(r,2).value = T[k]
    if ws.cell(r,4).value == 'Demo HTML': ws.cell(r,4).value = 'Web (demo)'

# xoá dòng tổng ngày công cũ, chép kiểu dòng cấp 0 / cấp 1
for r in (184,185):
    for c in range(1,6):
        ws.cell(r,c).value=None
def copy_row(src, dst):
    for c in range(1,7):
        s, d = ws.cell(src, min(c,5)), ws.cell(dst, c)
        d._style = copy(s._style)
    ws.row_dimensions[dst].outline_level = ws.row_dimensions[src].outline_level
NEW = [('11','11. Chuyển đổi phân hệ Mua hàng từ ERP sang HRM',3),
       ('11.1','Mua hàng nhập khẩu',4),('11.2','Mua hàng trong nước – hãng',4),
       ('11.3','Mua hàng trong nước – tự do',4),('11.4','Các báo cáo mua hàng',4)]
r = LAST+1
for stt, txt, src in NEW:
    copy_row(src, r)
    ws.cell(r,1).value, ws.cell(r,2).value = stt, txt
    for c in (3,4,5): ws.cell(r,c).value=None
    r += 1
END = r-1
TOTAL = END+2
for c in range(1,7):
    ws.cell(END+1,c).value=None
copy_row(3, TOTAL)
ws.row_dimensions[TOTAL].outline_level = 0
ws.cell(TOTAL,1).value=None; ws.cell(TOTAL,2).value='TỔNG CỘNG'
for c in (3,4,5): ws.cell(TOTAL,c).value=None

# cột Chi phí (F)
copy_row(2, 2) ; ws.cell(2,6)._style = copy(ws.cell(2,4)._style); ws.cell(2,6).value='Chi phí (VNĐ)'
for rr in range(3, END+1):
    ws.cell(rr,6)._style = copy(ws.cell(rr,4)._style)
    k = str(ws.cell(rr,1).value)
    if ws.row_dimensions[rr].outline_level == 0 and k in COST:
        ws.cell(rr,6).value = COST[k]
tops = [rr for rr in range(3, END+1) if ws.row_dimensions[rr].outline_level == 0 and ws.cell(rr,6).value is not None]
ws.cell(TOTAL,6).value = '=SUM(' + ','.join(f'F{x}' for x in tops) + ')'
ws.column_dimensions['F'].width = 18

# font Times New Roman 12, bỏ thụt đầu dòng
for row in ws.iter_rows(min_row=1, max_row=TOTAL, max_col=6):
    for c in row:
        f = copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a = copy(c.alignment); a.indent=0
        if c.column==6 and c.row>2: a.horizontal='right'
        c.alignment=a
        if c.column==6 and c.row>2: c.number_format='#,##0'
ws.freeze_panes='A3'

# sheet Tổng hợp
ws2 = wb['Tổng hợp']
ws2.cell(11,1).value=None
ws2.insert_rows(11)
for c in (1,2): ws2.cell(11,c)._style = copy(ws2.cell(10,c)._style)
ws2.cell(11,1).value='11. Chuyển đổi phân hệ Mua hàng từ ERP sang HRM'
ws2.cell(11,2).value=120000000
ws2.cell(12,1).value='Tổng'; ws2.cell(12,2).value='=SUM(B2:B11)'
ws2.cell(14,1).value='Không bao gồm các công việc sửa lỗi, bảo trì.'
for row in ws2.iter_rows():
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a=copy(c.alignment); a.indent=0; c.alignment=a
        if c.column==2 and c.row>1: c.number_format='#,##0'
wb.save(F)
print('END',END,'TOTAL',TOTAL,'tops',tops)
