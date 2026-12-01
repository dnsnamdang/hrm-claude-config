import sys
from copy import copy
from openpyxl import load_workbook
F=sys.argv[1]
wb=load_workbook(F); ws=wb['Chi tiết 2 tháng']
NC=6
def snap(r):
    return {'lv':ws.row_dimensions[r].outline_level,
            'cells':[[ws.cell(r,c).value, copy(ws.cell(r,c)._style)] for c in range(1,NC+1)]}
# tìm dòng TỔNG CỘNG
TOT=next(r for r in range(3,ws.max_row+1) if ws.cell(r,2).value=='TỔNG CỘNG')
rows=[snap(r) for r in range(3,TOT) if any(ws.cell(r,c).value is not None for c in range(1,NC+1))]
TPL={k:snap(r) for k,r in {'top':3,'l1':4,'l2':5,'leaf':6}.items()}
def mk(tpl, stt, text, cost=None, nt=None, loai=None):
    cells=[[None,copy(s)] for v,s in TPL[tpl]['cells']]
    cells[0][0]=stt; cells[1][0]=text; cells[2][0]=loai; cells[3][0]=nt; cells[5][0]=cost
    return {'lv':TPL[tpl]['lv'],'cells':cells}
groups=[]
for rw in rows:
    if rw['lv']==0: groups.append([rw])
    else: groups[-1].append(rw)
G={g[0]['cells'][0][0]:g for g in groups}

def rebuild(g, ten, ui_text, app_text, cost):
    top=g[0]
    feats=[rw for rw in g[1:] if rw['lv']>=2]
    out=[top, mk('l1','1',ui_text,0), mk('l1','2',app_text,cost)]
    k=0; m=0
    for rw in feats:
        if rw['lv']==2:
            k+=1; m=0; rw['cells'][0][0]=f'2.{k}'
        else:
            m+=1; rw['cells'][0][0]=f'2.{k}.{m}'; rw['cells'][3][0]='Mobile app'
        out.append(rw)
    return out
RENAME={'Nhiệm vụ trên app':'Danh sách, chi tiết, bình luận nhiệm vụ','Vấn đề trên app':'Thẻ vấn đề trong chat, giao việc nhanh'}
for g in (G['II'],G['III']):
    for rw in g:
        if rw['cells'][1][0] in RENAME: rw['cells'][1][0]=RENAME[rw['cells'][1][0]]
        if isinstance(rw['cells'][1][0],str): rw['cells'][1][0]=rw['cells'][1][0].replace(' trên web','')
G['II'][:]=rebuild(G['II'],'nhiệm vụ',
    'Thay đổi toàn bộ UI/UX phần Nhiệm vụ cho tối ưu và phù hợp với thao tác trên màn hình nhóm trao đổi công việc (DNS không tính phí)',
    'Xây dựng toàn bộ chức năng Nhiệm vụ trên mobile app', 30000000)
G['III'][:]=rebuild(G['III'],'vấn đề',
    'Thay đổi toàn bộ UI/UX phần Vấn đề (DNS không tính phí)',
    'Xây dựng toàn bộ chức năng Vấn đề trên mobile app', 20000000)

# nền tảng: chỉ Web app / Mobile app
MAP={'Web HRM':'Web app','ERP':'Web app','App':'Mobile app','Mobile app':'Mobile app','Web app':'Web app'}
for g in groups:
    for rw in g:
        v=rw['cells'][3][0]
        if isinstance(v,str) and v:
            s=[]
            for p in [x.strip() for x in v.split(',')]:
                q=MAP.get(p)
                if q and q not in s: s.append(q)
            if not s: s=['Web app']
            s.sort(key=lambda x: x!='Web app')
            rw['cells'][3][0]=', '.join(s)
        t=rw['cells'][1][0]
        if isinstance(t,str): rw['cells'][1][0]=t.replace(' bao gồm cac ',' bao gồm các ')

# mục X
groups.append([mk('top','X','Chuyển đổi, nâng cấp nền tảng cho toàn bộ phân hệ Quản lý kho và Quản lý vận chuyển',50000000)])

out=[rw for g in groups for rw in g]
last=ws.max_row
blank=copy(ws.cell(1,3)._style)
for r in range(3,last+1):
    for c in range(1,NC+1): ws.cell(r,c).value=None; ws.cell(r,c)._style=copy(blank)
    ws.row_dimensions[r].outline_level=0
r=3; tops=[]
for rw in out:
    for c,(v,s) in enumerate(rw['cells'],1): ws.cell(r,c).value=v; ws.cell(r,c)._style=copy(s)
    ws.row_dimensions[r].outline_level=rw['lv']
    if rw['lv']==0: tops.append(r)
    r+=1
TOTAL=r+1
for c,(v,s) in enumerate(TPL['top']['cells'],1): ws.cell(TOTAL,c)._style=copy(s)
ws.cell(TOTAL,2).value='TỔNG CỘNG'
ws.cell(TOTAL,6).value='=SUM('+','.join(f'F{x}' for x in tops)+')'
for row in ws.iter_rows(min_row=2,max_row=TOTAL,max_col=NC):
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a=copy(c.alignment); a.indent=0
        if c.column==6 and c.row>2: a.horizontal='right'; c.number_format='#,##0'
        if c.column==1: a.horizontal='center'
        c.alignment=a
ws.column_dimensions['D'].width=24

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
ws2.cell(rr,1)._style, ws2.cell(rr,2)._style = copy(ft[0]), copy(ft[1])
ws2.cell(rr+2,1).value=note
for row in ws2.iter_rows():
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        if c.column==2 and c.row>1: c.number_format='#,##0'
wb.save(F)
for x in range(2,TOTAL+1):
    lv=ws.row_dimensions[x].outline_level
    if x<90 or lv==0: print(x,lv,ws.cell(x,1).value,'|',(ws.cell(x,2).value or '')[:70],'|',ws.cell(x,4).value,'|',ws.cell(x,6).value)
