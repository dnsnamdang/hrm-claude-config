import sys
from copy import copy
from openpyxl import load_workbook
F=sys.argv[1]; wb=load_workbook(F); ws=wb['Chi tiết 2 tháng']
X=[('Danh mục kho',['Danh mục kho vật lý','Danh mục kho kế toán','Danh mục nhà kho','Danh mục dãy','Danh mục khoang','Danh mục vị trí','Danh mục kiện']),
   ('Tồn kho đầu kỳ',['Khai báo tồn kho đầu kỳ']),
   ('Nhập kho',['Phiếu nhập lại điều chỉnh sai số liệu','Phiếu nhập kho điều chỉnh kiểm kê','Phiếu nhập kho chờ báo thừa, thiếu','Phiếu báo hàng thừa, thiếu nhập kho']),
   ('Xuất kho',['Phiếu xuất điều chỉnh sai số liệu','Phiếu xuất kho điều chỉnh kiểm kê']),
   ('Điều chuyển',['Điều chuyển kho','Phiếu điều chuyển vị trí']),
   ('Kiểm kho',['Kiểm kê theo vị trí','Kiểm kê theo hàng hóa']),
   ('Báo cáo kho',['Thẻ kho','Báo cáo tồn kho chi tiết theo mặt hàng','Báo cáo tồn kho tổng hợp theo mặt hàng','Báo cáo tồn kho theo vị trí','Báo cáo tồn theo kho','Tổng hợp xuất nhập tồn','Báo cáo hàng thừa thiếu sau tổng kiểm kê hàng hóa']),
   ('Hoạt động kho',[]),
   ('Theo dõi theo kho',[]),
   ('Vận chuyển – Bốc xếp',['Chuyến xe chở hàng','Chuyến xe khác','Báo cáo cẩu hàng bốc xếp theo nhà cung cấp','Báo cáo cẩu hàng bốc xếp theo nhân viên','Báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên','Danh mục mẫu báo giá vận chuyển','Bảng giá hiệu lực vận chuyển','Tổng hợp giá vận chuyển đề xuất','Hợp đồng vận chuyển','Báo cáo tổng hợp chi phí vận chuyển theo lái xe','Báo cáo chi tiết chi phí vận chuyển theo lái xe','Báo cáo chi tiết hiệu quả gộp theo chuyến xe','Báo cáo hiệu quả gộp xe vận tải','Báo cáo chi tiết chuyến xe'])]
XR=next(r for r in range(3,ws.max_row+1) if ws.cell(r,1).value=='X')
TOT=next(r for r in range(3,ws.max_row+1) if ws.cell(r,2).value=='TỔNG CỘNG')
sumf=ws.cell(TOT,6).value
totstyle=[copy(ws.cell(TOT,c)._style) for c in range(1,7)]
l1=[copy(ws.cell(4,c)._style) for c in range(1,7)]
leaf=[copy(ws.cell(6,c)._style) for c in range(1,7)]
blank=copy(ws.cell(1,3)._style)
for r in range(XR+1, ws.max_row+1):
    for c in range(1,7): ws.cell(r,c).value=None; ws.cell(r,c)._style=copy(blank)
    ws.row_dimensions[r].outline_level=0
r=XR+1
def put(stl,lv,vals):
    global r
    for c in range(1,7): ws.cell(r,c)._style=copy(stl[c-1]); ws.cell(r,c).value=vals[c-1]
    ws.row_dimensions[r].outline_level=lv; r+=1
for i,(g,items) in enumerate(X,1):
    put(l1,1,[str(i),g,None,None if items else 'Web app',None,None])
    for j,t in enumerate(items,1):
        put(leaf,2,[f'{i}.{j}',t,None,'Web app',None,None])
TOTAL=r+1
for c in range(1,7): ws.cell(TOTAL,c)._style=copy(totstyle[c-1])
ws.cell(TOTAL,2).value='TỔNG CỘNG'; ws.cell(TOTAL,6).value=sumf
for row in ws.iter_rows(min_row=XR,max_row=TOTAL,max_col=6):
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a=copy(c.alignment); a.indent=0
        if c.column==1: a.horizontal='center'
        if c.column==6: a.horizontal='right'; c.number_format='#,##0'
        c.alignment=a
wb.save(F); print(XR,TOTAL,sumf)
