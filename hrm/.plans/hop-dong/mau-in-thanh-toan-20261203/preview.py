import sys
S, D = sys.argv[1], sys.argv[2]
CODES = {85:'HD-04A',86:'HD-06A',87:'HD-02A',88:'HD-01A',89:'HD-03A',100:'HD-05A',103:'HD-07B',105:'HD-01A.2',106:'HD-03A.2',107:'HD-02A.2'}
NAMES = {85:'HĐ mua bán vật tư (Phòng Dầu)',86:'HĐ dự án',87:'HĐ thiết bị có lắp đặt, thanh toán từng đợt',88:'HĐ thiết bị – mẫu đơn giản (trả hết tiền)',89:'HĐ vật tư – mẫu thông thường',100:'Mẫu đơn hàng < 20tr',103:'HĐ mua bán 3 bên',105:'Marketing online – HĐ thiết bị đơn giản',106:'Marketing online – HĐ vật tư thông thường',107:'Marketing online – HĐ thiết bị có lắp đặt'}
SAMPLE = ('<span style="background:#fff3c4"><b>- Thanh toán lần 1:</b> Bên mua đặt cọc cho Bên bán 30% tổng giá trị hợp đồng, tương đương số tiền là: 271,296,864 đồng (Bằng chữ: Hai trăm bảy mươi mốt triệu hai trăm chín mươi sáu nghìn tám trăm sáu mươi tư đồng), trong vòng 3 ngày kể từ ngày ký hợp đồng.<br>'
          '<b>- Thanh toán lần 2:</b> Bên mua thanh toán cho Bên bán 50% tổng giá trị hợp đồng, tương đương số tiền là: 452,161,440 đồng (Bằng chữ: Bốn trăm năm mươi hai triệu một trăm sáu mươi mốt nghìn bốn trăm bốn mươi đồng), ngay khi giao hàng đợt 1.<br>'
          '<b>- Thanh toán lần 3:</b> Bên mua thanh toán cho Bên bán 20% tổng giá trị hợp đồng, tương đương số tiền là: 180,864,576 đồng (Bằng chữ: Một trăm tám mươi triệu tám trăm sáu mươi tư nghìn năm trăm bảy mươi sáu đồng), trong vòng 5 ngày kể từ ngày nghiệm thu.<br></span>')
OLD = '<span style="background:#ffe0e0">[{{THANH_TOAN}} — đợt in kiểu cũ, không kèm điều kiện]</span>'
def blockstart(s, i):
    return max(s.rfind('<p', 0, i), s.rfind('<div', 0, i))
def sec(s, var):
    v = s.find(var)
    a = s.find('ĐIỀU 3')
    a = blockstart(s, a if 0 <= a < v else max(s.rfind('Phương thức thanh to', 0, v), s.rfind('3.1', 0, v)))
    b = s.find('ĐIỀU 4', v)
    b = blockstart(s, b) if b >= 0 else s.find('<table', v)
    return s[a:b]
rows = []
for tid in CODES:
    g = open(f'{S}/hd/{tid}.html', encoding='utf-8').read()
    m = open(f'{S}/out/{tid}-{CODES[tid]}.html', encoding='utf-8').read()
    rows.append(f'<h2>#{tid} · {CODES[tid]} — {NAMES[tid]}</h2><div class="g"><div><h3>Hiện tại</h3><div class="doc">{sec(g, "{{THANH_TOAN}}").replace("{{THANH_TOAN}}", OLD)}</div></div><div><h3>Sau khi sửa</h3><div class="doc">{sec(m, "{{THANH_TOAN_CO_DIEU_KIEN}}").replace("{{THANH_TOAN_CO_DIEU_KIEN}}", SAMPLE)}</div></div></div>')
page = ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Mẫu in HĐ bán — phần thanh toán (03/12/2026)</title><style>'
        'body{font-family:system-ui,sans-serif;margin:24px;color:#222}h1{font-size:20px}h2{font-size:16px;margin:32px 0 8px;border-top:1px solid #ccc;padding-top:16px}'
        'h3{font-size:13px;color:#666;margin:0 0 6px}.g{display:grid;grid-template-columns:1fr 1fr;gap:16px}.doc{font-family:"Times New Roman",serif;border:1px solid #ddd;padding:12px 16px;background:#fff;overflow:hidden}'
        '.doc span{font-size:15px!important}.note{background:#f5f7fa;padding:10px 14px;border-radius:6px;font-size:14px;line-height:1.5}</style></head><body>'
        '<h1>Mẫu in Hợp đồng bán (prod TPE) — soạn lại phần thanh toán theo biến mới</h1>'
        '<div class="note">Nền vàng = ví dụ nội dung <code>{{THANH_TOAN_CO_DIEU_KIEN}}</code> tự sinh từ các đợt nhập trên phần mềm (3 đợt minh hoạ). Nền đỏ = biến cũ <code>{{THANH_TOAN}}</code>. Chỉ Điều 3 thay đổi, phần còn lại của mẫu giữ nguyên.</div>'
        + ''.join(rows) + '</body></html>')
open(f'{D}/xem-truoc.html', 'w', encoding='utf-8').write(page)
for part in page.split('<h2>')[1:]:
    print(part.split('</h2>')[0][:20], '#fff3c4' in part, '#ffe0e0' in part)
