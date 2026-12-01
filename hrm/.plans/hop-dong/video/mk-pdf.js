const { chromium } = require('playwright')
;(async () => { const b = await chromium.launch(); const p = await b.newPage()
await p.setContent('<html><body style="font-family:Times New Roman;padding:60px"><h2 style="text-align:center">HỢP ĐỒNG MUA BÁN (BẢN ĐÃ KÝ)</h2><p style="text-align:center">Tài liệu mẫu dùng cho video hướng dẫn sử dụng</p><p style="margin-top:400px;display:flex;justify-content:space-between"><b>ĐẠI DIỆN BÊN A</b><b>ĐẠI DIỆN BÊN B</b></p></body></html>')
await p.pdf({ path: __dirname + '/hop-dong-da-ky-mau.pdf', format: 'A4' }); await b.close() })()
