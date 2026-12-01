import sys, re
from copy import copy
from openpyxl import load_workbook
F=sys.argv[1]
wb=load_workbook(F); ws=wb['Chi tiết 2 tháng']
NC=6
def snap(r):
    return {'lv':ws.row_dimensions[r].outline_level,'h':ws.row_dimensions[r].height,
            'cells':[(ws.cell(r,c).value, copy(ws.cell(r,c)._style)) for c in range(1,NC+1)]}
rows=[snap(r) for r in range(3,189)]
TPL={k:snap(r) for k,r in {'top':3,'l1':4,'leaf':99}.items()}

# tách theo đầu việc
groups=[]
for rw in rows:
    if rw['lv']==0: groups.append([rw])
    else: groups[-1].append(rw)
def key(g): return str(g[0]['cells'][0][0])
groups=[g for g in groups if key(g) not in ('6','7')]

def new_row(tpl, stt, text, cost=None, lv=None):
    t=TPL[tpl]; cells=[[v,copy(s)] for v,s in t['cells']]
    cells=[[None,s] for v,s in cells]
    cells[0][0]=stt; cells[1][0]=text; cells[5][0]=cost
    return {'lv':t['lv'] if lv is None else lv,'h':None,'cells':[tuple(c) for c in cells]}
def setv(rw, col, val):
    c=list(rw['cells']); c[col]=(val,c[col][1]); rw['cells']=c
def find(g, stt):
    for rw in g:
        if str(rw['cells'][0][0])==stt: return rw
    raise KeyError(stt)
def after_block(g, stt):
    # chỉ số ngay sau khối con của dòng stt
    i=next(i for i,rw in enumerate(g) if str(rw['cells'][0][0])==stt)
    j=i+1
    while j<len(g) and g[j]['lv']>g[i]['lv']: j+=1
    return j

G={key(g):g for g in groups}
# Nhiệm vụ / Vấn đề: giao diện không tính phí, chi phí dồn vào phần app
for k,total in (('2',30000000),('3',20000000)):
    g=G[k]
    for s in (k+'.1',k+'.2'):
        rw=find(g,s); setv(rw,1,rw['cells'][1][0]+' (không tính phí)'); setv(rw,5,0)
    setv(find(g,k+'.3'),5,total)
# WorkSpace: thêm dòng cuối
G['5'].append(new_row('l1','5.3','Phát triển đầy đủ các tính năng gọi thoại, video call, bình chọn cho không gian làm việc'))
# Agent: bổ sung
G['8'] += [new_row('l1','8.4','Ghi âm cuộc họp: AI Agent tự động tổng hợp nội dung, đưa ra kết luận và tự động giao việc'),
           new_row('l1','8.5','Huấn luyện AI trả lời toàn bộ các nội dung trên ERP'),
           new_row('l1','8.6','Các tính năng tự động hoá bằng AI')]

ROMAN=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII']
out=[]
for i,g in enumerate(groups):
    for rw in g:
        stt=str(rw['cells'][0][0]) if rw['cells'][0][0] is not None else ''
        if rw['lv']==0:
            setv(rw,0,ROMAN[i]); setv(rw,1,re.sub(r'^\d+\.\s*','',rw['cells'][1][0]))
        elif stt:
            setv(rw,0,stt.split('.',1)[1])
        out.append(rw)

# ghi lại
last=ws.max_row
for r in range(3,last+1):
    for c in range(1,NC+1):
        ws.cell(r,c).value=None; ws.cell(r,c)._style=copy(ws.cell(1,3)._style)
    ws.row_dimensions[r].outline_level=0; ws.row_dimensions[r].height=None
r=3; tops=[]
for rw in out:
    for c,(v,s) in enumerate(rw['cells'],1):
        ws.cell(r,c).value=v; ws.cell(r,c)._style=copy(s)
    ws.row_dimensions[r].outline_level=rw['lv']; ws.row_dimensions[r].height=rw['h']
    if rw['lv']==0: tops.append(r)
    r+=1
TOTAL=r+1
for c,(v,s) in enumerate(TPL['top']['cells'],1):
    ws.cell(TOTAL,c)._style=copy(s)
ws.cell(TOTAL,2).value='TỔNG CỘNG'
ws.cell(TOTAL,6).value='=SUM('+','.join(f'F{x}' for x in tops)+')'
# đảm bảo font + định dạng số
for row in ws.iter_rows(min_row=2,max_row=TOTAL,max_col=NC):
    for c in row:
        f=copy(c.font); f.name='Times New Roman'; f.sz=12; c.font=f
        a=copy(c.alignment); a.indent=0
        if c.column==6 and c.row>2: a.horizontal='right'; c.number_format='#,##0'
        if c.column==1: a.horizontal='center'
        c.alignment=a

# sheet Tổng hợp
ws2=wb['Tổng hợp']
fh=copy(ws2.cell(2,1)._style), copy(ws2.cell(2,2)._style)
ft=copy(ws2.cell(12,1)._style), copy(ws2.cell(12,2)._style)
note=ws2.cell(14,1).value
for rr in range(2,ws2.max_row+1):
    for c in (1,2): ws2.cell(rr,c).value=None
rr=2
for x in tops:
    ws2.cell(rr,1).value=ws.cell(x,1).value+'. '+ws.cell(x,2).value; ws2.cell(rr,2).value=ws.cell(x,6).value
    ws2.cell(rr,1)._style, ws2.cell(rr,2)._style = copy(fh[0]), copy(fh[1]); rr+=1
ws2.cell(rr,1).value='Tổng'; ws2.cell(rr,2).value=f'=SUM(B2:B{rr-1})'
ws2.cell(rr,1)._style, ws2.cell(rr,2)._style = copy(ft[0]), copy(ft[1])
for c in (1,2): ws2.cell(rr+1,c)._style=copy(fh[c-1]); ws2.cell(rr+1,c).value=None
ws2.cell(rr+2,1).value=note
wb.save(F)
for x in range(2,TOTAL+1):
    if ws.row_dimensions[x].outline_level<=1: print(x,ws.row_dimensions[x].outline_level,ws.cell(x,1).value,'|',ws.cell(x,2).value,'|',ws.cell(x,6).value)
