// Bảng / sơ đồ phủ toàn màn giữa các thao tác. open(page, html) · on(page, n) làm nổi khối data-n · close(page)
const CSS = `
#__slide{position:fixed;inset:0;z-index:2147483600;background:#f4f8f7;font-family:Roboto,Arial,sans-serif;color:#0f2b26;padding:44px 70px 130px;box-sizing:border-box;overflow:hidden}
#__slide h1{font-size:42px;line-height:1.25;font-weight:700;margin:0 0 6px;color:#0b3b34}
#__slide .sub{font-size:23px;color:#48625c;margin:0 0 26px}
#__slide .row{display:flex;gap:18px;align-items:stretch}
#__slide .box{flex:1;background:#fff;border:2px solid #cfe0db;border-radius:12px;padding:24px 26px;font-size:24px;line-height:1.45;transition:.25s}
#__slide .box b{display:block;font-size:26px;margin-bottom:6px;color:#0b3b34}
#__slide .box small{display:block;font-size:20px;color:#5a736d;margin-top:6px}
#__slide .arr{align-self:center;font-size:32px;color:#7c9a93;flex:none}
#__slide .lab{font-size:24px;font-weight:700;margin:22px 0 10px;color:#0b3b34}
#__slide .hot{border-color:#f59e0b!important;background:#fff8e8!important}
#__slide .warn{border-color:#f3c98b}
#__slide table{width:100%;border-collapse:collapse;background:#fff;font-size:22px}
#__slide th{background:#d8e7e1;text-align:left;padding:11px 14px;font-size:20px}
#__slide td{padding:11px 14px;border-bottom:1px solid #dbe7e3}
#__slide tr.hot td{background:#fff3d6}
#__slide .r{text-align:right}`
exports.open = async (p, html) => { await p.evaluate(([css, html]) => {
    document.getElementById('__slide')?.remove()
    const d = document.createElement('div'); d.id = '__slide'; d.innerHTML = `<style>#__cur{opacity:0!important}${css}</style>${html}`; document.body.appendChild(d)
}, [CSS, html]) }
exports.on = (p, ...ns) => p.evaluate((ns) => document.querySelectorAll('#__slide [data-n]').forEach((e) => e.classList.toggle('hot', ns.includes(+e.dataset.n))), ns)
exports.close = (p) => p.evaluate(() => document.getElementById('__slide')?.remove())

exports.CHUOI = `<h1>Gửi xong, phiếu của bạn đi đâu?</h1><p class="sub">Kinh doanh chỉ lập Yêu cầu xuất hàng. Các phiếu sau do kho và kế toán lập tiếp từ phiếu của bạn.</p>
<div class="row"><div class="box" data-n="1"><b>1. Yêu cầu xuất hàng</b>Kinh doanh lập và gửi<small>Bạn làm ở đây</small></div><div class="arr">→</div>
<div class="box" data-n="2"><b>2. Đề nghị xuất kho</b>Kế toán kho duyệt yêu cầu bằng cách lập phiếu này<small>Kế toán kho đang giữ</small></div><div class="arr">→</div>
<div class="box" data-n="3"><b>3. Phiếu xuất kho</b>Thủ kho lấy hàng theo vị trí và xuất<small>Thủ kho đang giữ</small></div><div class="arr">→</div>
<div class="box" data-n="4"><b>4. Phiếu xuất hàng</b>Kế toán kho duyệt, ghi sổ<small>Tab Xuất hàng báo Đã hạch toán</small></div></div>
<div class="lab">Nếu bị trả lại</div><div class="row"><div class="box" data-n="5">Kế toán kho bấm <b style="display:inline">Không duyệt</b> yêu cầu: phiếu quay về <b style="display:inline">Đang tạo</b> kèm lý do. Bạn sửa rồi gửi lại.</div></div>`

exports.DIEUKIEN = `<h1>Khi nào được lập Yêu cầu xuất hàng?</h1><p class="sub">Đủ cả ba điều kiện thì màn hợp đồng hiện nút Yêu cầu xuất hàng.</p>
<div class="row"><div class="box" data-n="1"><b>Hợp đồng có hiệu lực</b>Trạng thái Có hiệu lực hoặc Đang thực hiện</div>
<div class="box" data-n="2"><b>Bạn là người lập hợp đồng</b>Người khác xem được nhưng không có nút này</div>
<div class="box" data-n="3"><b>Còn hàng chưa yêu cầu</b>Phiếu nháp cũng tính là đã yêu cầu</div></div>
<div class="lab">Yêu cầu phải qua những ai duyệt?</div>
<div class="row"><div class="box" data-n="4"><b>Hợp đồng đủ mốc thời gian</b>Gửi thẳng tới Kế toán kho</div>
<div class="box warn" data-n="5"><b>Chưa nhập ngày mốc thực hiện</b>Trưởng phòng → Ban giám đốc → Kế toán kho<small>Mốc: khách bàn giao mặt bằng, bàn giao childpart, hoặc hai bên chốt thiết kế</small></div></div>`

exports.BGD = `<h1>Công nợ và giá trị hợp đồng xét lúc nào?</h1><p class="sub">Xét khi duyệt HỢP ĐỒNG, không xét lại ở Yêu cầu xuất hàng. Gặp một trong các trường hợp dưới đây, hợp đồng phải lên Ban giám đốc.</p>
<div class="row"><div class="box" data-n="1"><b>Giá trị và giá bán</b>• Giá trị vượt mức Trưởng phòng được duyệt<br>• Doanh số vượt trội quá hạn mức của phòng<br>• Bán dưới giá net</div>
<div class="box" data-n="2"><b>Công nợ và khách hàng</b>• Công nợ khách hàng vượt hạn mức<br>• Công nợ nhân viên lập vượt hạn mức<br>• Khách thuộc nhóm không ràng buộc phân chia thị trường</div>
<div class="box" data-n="3"><b>Quy chế của phòng</b>• Đổi tỷ lệ, thưởng so với quy chế<br>• Có chi phí dự phòng<br>• Quy chế yêu cầu chuyển duyệt<br>• Trưởng phòng không được duyệt hợp đồng</div></div>`

exports.HAILOAI = `<h1>Chọn loại yêu cầu nào?</h1><p class="sub">Hàng cha là mặt hàng bán cho khách. Hàng con là các món dùng để lắp ra hàng cha.</p>
<div class="row"><div class="box" data-n="1"><b>Xuất sản xuất hợp đồng</b>Xuất hàng con để lắp thành hàng cha.<small>Đủ bộ thì phần mềm tự nhập và tự xuất bán hàng cha. Bạn không lập thêm phiếu.</small></div>
<div class="box" data-n="2"><b>Xuất bán hợp đồng</b>Xuất hàng cha có sẵn trong kho, hoặc hàng không có cấp con.</div></div>
<div class="lab">Hai cách dùng chung một số lượng</div><div class="row"><div class="box" data-n="3">Số bộ lắp từ hàng con + số hàng cha xuất sẵn không vượt quá số lượng trên hợp đồng.</div></div>`

exports.TUXUAT = `<h1>Phần mềm tự xuất hàng cha như thế nào?</h1><p class="sub">Hợp đồng: 5 bộ Mễ kê 6 tấn. Mỗi bộ gồm 1 Mễ kê 3 tấn và 1 Thiết bị kiểm tra áp suất.</p>
<table><tr><th>Đợt xuất hàng con</th><th class="r">Mễ kê 3 tấn</th><th class="r">Thiết bị áp suất</th><th class="r">Bộ mới đủ</th><th>Phần mềm làm gì</th></tr>
<tr data-n="1"><td>Đợt 1</td><td class="r">3</td><td class="r">2</td><td class="r">2</td><td>Tự nhập và xuất bán 2 bộ. Dư 1 Mễ kê 3 tấn, chờ đợt sau</td></tr>
<tr data-n="2"><td>Đợt 2</td><td class="r">2</td><td class="r">3</td><td class="r">3</td><td>Cộng dồn đủ 5 và 5, tự xuất bán 3 bộ còn lại</td></tr></table>
<div class="lab">Ghi sổ khi phiếu xuất hàng con được duyệt</div>
<div class="row"><div class="box" data-n="3"><b>Xuất hàng con</b>Nợ 1541 / Có 1561<small>Chưa ghi doanh thu</small></div><div class="arr">→</div>
<div class="box" data-n="4"><b>Nhập hàng cha</b>Nợ 155 / Có 1541<small>Theo giá vốn các con đã dùng</small></div><div class="arr">→</div>
<div class="box" data-n="5"><b>Xuất bán hàng cha</b>Nợ 632 / Có 155<small>Kèm doanh thu và công nợ của khách</small></div></div>`

exports.PHULUC = `<h1>Hợp đồng có phụ lục: cộng, trừ hàng thế nào?</h1><p class="sub">Phụ lục chỉ có tác dụng khi đã Có hiệu lực. Đang chờ duyệt thì chưa cộng, chưa trừ.</p>
<div class="row"><div class="box" data-n="1"><b>Phụ lục bổ sung: cộng thêm</b>Không cộng vào dòng của hợp đồng gốc. Bạn lập Yêu cầu xuất hàng trên chính phụ lục.<small>Tab Xuất hàng của hợp đồng gốc hiện thêm nhóm Phụ lục bổ sung</small></div>
<div class="box" data-n="2"><b>Phụ lục giảm: trừ đi</b>Trừ thẳng vào số được xuất của hàng cha, hàng con giảm theo tỷ lệ.<small>Không giảm được phần đã yêu cầu hoặc đã xuất</small></div></div>
<div class="lab">Ví dụ: hợp đồng 10 cái, đã yêu cầu xuất 4 cái</div>
<table><tr><th>Trường hợp</th><th class="r">SL HĐ</th><th class="r">SL sau giảm</th><th class="r">Đã yêu cầu</th><th class="r">Còn lại</th><th>Xuất thêm ở đâu</th></tr>
<tr data-n="3"><td>Phụ lục bổ sung 5 cái</td><td class="r">10</td><td class="r">10</td><td class="r">4</td><td class="r">6</td><td>6 trên hợp đồng gốc, 5 trên phụ lục</td></tr>
<tr data-n="4"><td>Phụ lục giảm 3 cái</td><td class="r">10</td><td class="r">7</td><td class="r">4</td><td class="r">3</td><td>3 trên hợp đồng gốc. Giảm được nhiều nhất 6</td></tr></table>`
