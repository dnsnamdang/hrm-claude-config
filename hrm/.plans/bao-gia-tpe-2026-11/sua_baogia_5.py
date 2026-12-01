import sys
from copy import copy
from openpyxl import load_workbook
F=sys.argv[1]; wb=load_workbook(F); ws=wb['Chi tiết 2 tháng']
N=None
G=[
('Chấm công, tính lương, nhân sự',[
 ('Quản lý đơn – đề nghị tra soát admin: bổ sung logic tra soát theo phiếu công tác, phiếu giao việc, phiếu làm thêm, phiếu giao công tác kỹ thuật, phiếu giao công tác khác',4000000,'Web app'),
 ('Bảng tổng hợp chấm công: bổ sung cột Số ngày nghỉ cắt phép, Số ngày NV xin nghỉ, Số ngày nghỉ phép theo tra soát Admin, Số lượt tra soát công Admin',1200000,'Web app'),
 ('Thành phần lương hệ thống: thêm thành phần lương "Khen thưởng" lấy từ Quyết định khen thưởng có hiệu lực',N,'Web app'),
 ('Cấu hình quy định làm thêm: thêm cấu hình số giờ làm thêm tối đa/năm',1200000,'Web app'),
 ('Chấm công – phê duyệt: bổ sung chức năng phê duyệt thiết bị chấm công trên app',800000,'Mobile app'),
 ('Hồ sơ nhân sự: Quá trình công tác tự động lấy dữ liệu từ các luồng nghiệp vụ',1500000,'Web app')]),
('Meeting',[
 ('Loại meeting, Lịch meeting: bổ sung cấu hình Có chọn dự án, Có chọn hợp đồng và ràng buộc bắt buộc khi tạo Lịch meeting',700000,'Web app'),
 ('Biên bản meeting: bổ sung chức năng yêu cầu bổ sung thông tin và cập nhật biên bản cho cuộc họp đã hoàn thành',200000,'Web app')]),
('Danh mục, phân chia thị trường và chỉ tiêu kinh doanh',[
 ('Danh mục khu vực kinh doanh: làm mới theo file đính kèm',3000000,'Web app'),
 ('Phường/Xã: bổ sung trường Khu vực kinh doanh trên màn Danh sách, Thêm mới, Cập nhật, Xem chi tiết, Import, Export và Tùy chỉnh cột hiển thị',0,'Web app'),
 ('Lĩnh vực công ty kinh doanh: bổ sung cột Số chương tại bảng chi tiết và tùy chọn Số chương trong cấu hình hiển thị cột',0,'Web app'),
 ('Phiếu phân thị trường theo phòng ban: chỉnh sửa phân theo khu vực kinh doanh',2500000,'Web app'),
 ('Phiếu phân thị trường theo nhân viên: chỉnh sửa phân theo khu vực',3000000,'Web app'),
 ('Phiếu giao chỉ tiêu kinh doanh theo phòng ban: bỏ phần chọn chi tiết khách hàng',0,'Web app'),
 ('Phiếu giao chỉ tiêu kinh doanh theo nhân viên: bỏ phần nhập chi tiết thông tin khách hàng',0,'Web app'),
 ('Kế hoạch bán hàng theo nhân viên: bỏ bớt trường và thêm Doanh số xuất hàng',0,'Web app'),
 ('Kế hoạch phát triển thị trường theo nhân viên: bỏ bớt trường thông tin',2500000,'Web app'),
 ('Báo cáo phân chia thị trường: thay Phường/Xã bằng Khu vực kinh doanh',3000000,'Web app')]),
('Giá bán',[
 ('Cập nhật giá bán: cho phép nhập giá mới bằng 0, tự động chuyển về 0 đồng khi hết hạn và cập nhật ràng buộc chọn hàng hóa tại Hỏi giá, Báo giá, Bomlist',200000,'Web app'),
 ('Cập nhật giá bán: hiển thị hàng hóa ở trạng thái Đang nhập thông tin',0,'Web app'),
 ('Cập nhật giá nhanh: thêm import Excel và thời gian hiệu lực',N,'Web app'),
 ('Cấu hình giá bán theo hãng: thêm mới chức năng, phân quyền và thiết lập luồng hỏi giá về công ty quản lý',6000000,'Web app'),
 ('Bảng giá hàng hóa: thêm mới màn Bảng giá hàng hóa',3500000,'Web app')]),
('Hàng hóa và Catalog',[
 ('Dữ liệu hàng hóa công ty: bổ sung tùy chọn Hàng cần/không cần tính giá bán và luồng chuyển vào Hàng đang kinh doanh',0,'Web app'),
 ('Dữ liệu hàng hóa công ty: phóng to ảnh sản phẩm, mở rộng cấu hình cột hiển thị',0,'Web app'),
 ('Thêm hàng hóa: bổ sung thêm nhanh danh mục và ràng buộc bắt buộc trường hình ảnh',0,'Web app'),
 ('Popup chọn hàng hóa (Báo giá, Dữ liệu hàng hóa công ty): tối ưu UI/UX, cấu hình cột hiển thị và chuẩn hóa logic lọc catalog',0,'Web app'),
 ('Hàng đang kinh doanh: đổi tên chức năng Sao chép hàng hóa, bổ sung in barcode và mở rộng cấu hình cột hiển thị',0,'Web app'),
 ('Hàng đang kinh doanh: luồng xử lý, chặn tiến trình và cảnh báo tới các công ty kế thừa khi công ty quản lý chuyển hàng hóa sang Ngừng kinh doanh',N,'Web app'),
 ('Hàng đang kinh doanh: hỗ trợ import dữ liệu danh mục của ETEK POWER lên cổng chính theo file đính kèm',500000,'Web app'),
 ('Hàng hóa đang khóa: bổ sung 5 trường thông tin trong cấu hình cột hiển thị',0,'Web app'),
 ('Kho dữ liệu hàng hóa: bổ sung 4 trường thông tin trong cấu hình cột hiển thị',0,'Web app'),
 ('Catalog: thêm mới màn Catalog, chức năng Xây dựng catalog và bổ sung cột SL KM có thể xuất, Tồn có thể lắp ráp',2000000,'Web app')]),
('Báo giá, Yêu cầu hỏi giá',[
 ('In báo giá, Hợp đồng, Biên bản bàn giao: bổ sung tùy chọn in Hãng sản xuất',0,'Web app'),
 ('Quản lý báo giá, BOM giải pháp: tối ưu hiển thị cột Thông số kỹ thuật kèm nút Xem thêm và bổ sung cột Thông số cơ bản',0,'Web app'),
 ('Yêu cầu hỏi giá: bổ sung trường Gửi tới công ty, ràng buộc tạo phiếu, cấu trúc xem 2 cấp và trạng thái Chờ tính giá, Chờ XNK duyệt',1500000,'Web app'),
 ('Yêu cầu hỏi giá: hiển thị hàng con cấu thành bộ, chuẩn hóa hàng tạm cha – con và bổ sung cột nguồn gốc, trạng thái dữ liệu giá',500000,'Web app'),
 ('Yêu cầu hỏi giá: tìm kiếm theo Model và bộ lọc nâng cao tại màn Chọn từ kho hàng tạm',0,'Web app'),
 ('PTKD duyệt yêu cầu hỏi giá: tùy chọn Duyệt không cần tính giá và quy tắc duyệt chi tiết từng dòng hàng cha – con',0,'Web app')]),
('Bán hàng, hợp đồng, CSKH',[
 ('Báo cáo hàng giữ: làm mới theo giao diện đã chốt',12000000,'Web app'),
 ('Quyết toán hợp đồng: bổ sung điều kiện được quyết toán hợp đồng',0,'Web app'),
 ('CSKH sau bán – luồng nhập kết quả, duyệt kết quả: thêm logic thuê nhân công ngoài',N,'Web app')]),
('Dự án TKT, Giải pháp',[
 ('Dự án TKT: tự động cập nhật tiến trình nội bộ theo tiến độ tạo và upload hợp đồng',500000,'Web app'),
 ('Dự án TKT: thanh Tiến trình nội bộ hiển thị tên bước và ngày chuyển trên màn Xem chi tiết và Quản lý dự án TKT',0,'Web app'),
 ('Làm giải pháp: bổ sung liên kết xem chi tiết tại cột Yêu cầu làm GP, cột Dự án và trường Mã hạng mục',0,'Web app')]),
]
S=sum(c or 0 for _,it in G for _,c,_ in it); print('Tổng thêm',S, 'số dòng', sum(len(it) for _,it in G))

VR=next(r for r in range(3,ws.max_row+1) if ws.cell(r,1).value=='VIII')
IX=next(r for r in range(3,ws.max_row+1) if ws.cell(r,1).value=='IX')
# snapshot phần sau
TOT=next(r for r in range(3,ws.max_row+1) if ws.cell(r,2).value=='TỔNG CỘNG')
def snap(r): return {'lv':ws.row_dimensions[r].outline_level,'cells':[[ws.cell(r,c).value,copy(ws.cell(r,c)._style)] for c in range(1,7)]}
tail=[snap(r) for r in range(IX,TOT)]
st={k:snap(r) for k,r in {'top':3,'l1':4,'l2':5,'leaf':6}.items()}
new=[]
def mk(t,lv,vals):
    return {'lv':lv,'cells':[[vals[i],copy(st[t]['cells'][i][1])] for i in range(6)]}
new.append(mk('l1',1,['3','Các yêu cầu bổ sung, điều chỉnh theo phân hệ',None,None,None,S]))
for i,(g,its) in enumerate(G,1):
    new.append(mk('l2',2,[f'3.{i}',g,None,None,None,sum(c or 0 for _,c,_ in its)]))
    for j,(t,c,nt) in enumerate(its,1):
        loai='Mới' if 'thêm mới' in t.lower() else 'Nâng cấp'
        new.append(mk('leaf',3,[f'3.{i}.{j}',t,loai,nt,None,c]))
ws.cell(VR,6).value=20000000+S
blank=copy(ws.cell(1,3)._style)
for r in range(IX,ws.max_row+1):
    for c in range(1,7): ws.cell(r,c).value=None; ws.cell(r,c)._style=copy(blank)
    ws.row_dimensions[r].outline_level=0
r=IX; tops=[]
for rw in new+tail:
    for c,(v,s) in enumerate(rw['cells'],1): ws.cell(r,c).value=v; ws.cell(r,c)._style=copy(s)
    ws.row_dimensions[r].outline_level=rw['lv']; r+=1
tops=[x for x in range(3,r) if ws.row_dimensions[x].outline_level==0 and ws.cell(x,1).value]
TOTAL=r+1
for c in range(1,7): ws.cell(TOTAL,c)._style=copy(st['top']['cells'][c-1][1])
ws.cell(TOTAL,2).value='TỔNG CỘNG'; ws.cell(TOTAL,6).value='=SUM('+','.join(f'F{x}' for x in tops)+')'
for row in ws.iter_rows(min_row=IX,max_row=TOTAL,max_col=6):
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a=copy(c.alignment); a.indent=0
        if c.column==1: a.horizontal='center'
        if c.column==6: a.horizontal='right'; c.number_format='#,##0'
        c.alignment=a
# Tổng hợp
ws2=wb['Tổng hợp']
fh=copy(ws2.cell(2,1)._style), copy(ws2.cell(2,2)._style)
TR=next(x for x in range(2,ws2.max_row+1) if ws2.cell(x,1).value=='Tổng')
ft=copy(ws2.cell(TR,1)._style), copy(ws2.cell(TR,2)._style)
note='Không bao gồm các công việc sửa lỗi, bảo trì.'
for x in range(2,ws2.max_row+3):
    for c in (1,2): ws2.cell(x,c).value=None; ws2.cell(x,c)._style=copy(fh[c-1])
rr=2
for x in tops:
    ws2.cell(rr,1).value=f'{ws.cell(x,1).value}. {ws.cell(x,2).value}'; ws2.cell(rr,2).value=ws.cell(x,6).value; rr+=1
ws2.cell(rr,1).value='Tổng'; ws2.cell(rr,2).value=f'=SUM(B2:B{rr-1})'
ws2.cell(rr,1)._style, ws2.cell(rr,2)._style = ft
ws2.cell(rr+2,1).value=note
for row in ws2.iter_rows():
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        if c.column==2 and c.row>1: c.number_format='#,##0'
wb.save(F); print('VIII',VR,ws.cell(VR,6).value,'TOTAL row',TOTAL)
