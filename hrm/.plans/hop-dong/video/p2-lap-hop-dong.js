// Phần 2 — Lập hợp đồng từ báo giá trúng thầu. Bước CUỐI bấm "Lưu nháp" (ghi dữ liệu thật trên dev).
// DRY=1: quay thử, không bấm Lưu nháp.
const { run, sleep, mark, hover, click, ff, btn, tab, topModal, pick, typeIn, show } = require('./engine')

const C2 = '2. Lập hợp đồng'
const BG = 'BG-2026-00311'
const DRY = !!process.env.DRY

const prep = async (p, B) => {
    await p.goto(`${B}/assign/contracts`, { waitUntil: 'networkidle', timeout: 120000 })
    await p.locator('button', { hasText: /Tạo hợp đồng/ }).first().waitFor({ timeout: 120000 })
    await sleep(1500)
}
const foot = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).last()
const goTab = async (p, t) => { const b = tab(p, t); await show(p, b); await click(p, b); await sleep(1200) }

const steps = [
    { ch: C2, cap: 'Bấm "Tạo hợp đồng" ⇒ màn "Lập hợp đồng"', say: 'Bạn bấm Tạo hợp đồng. Màn Lập hợp đồng mở ra, gồm khối thông tin hợp đồng, khối các bên ký kết, và các tab chi tiết ở dưới.',
        act: async (p) => {
            await click(p, p.locator('button', { hasText: /Tạo hợp đồng/ }).first())
            await p.waitForURL(/contracts\/create/, { timeout: 60000 })
            await p.waitForLoadState('networkidle').catch(() => {})
            await sleep(800)
            await p.mouse.move(800, 500, { steps: 8 })
        } },
    { ch: C2, cap: 'Hợp đồng lập từ báo giá: ô "Báo giá nguồn" bấm "Chọn"', say: 'Hợp đồng luôn được lập từ một báo giá. Ở ô Báo giá nguồn, bạn bấm Chọn.',
        act: async (p) => { const b = p.locator('button', { hasText: /^\s*Chọn\s*$/ }).first(); await mark(ff(p, 'Báo giá nguồn'), 2000); await sleep(1200); await click(p, b); await sleep(1500) } },
    { ch: C2, cap: 'Chỉ hiện báo giá Trúng thầu, do bạn lập, chưa có hợp đồng',
        say: 'Popup Chọn báo giá trúng thầu chỉ liệt kê những báo giá đã trúng thầu, do chính bạn lập, và chưa có hợp đồng nào.',
        act: async (p) => { await mark(topModal(p).locator('table'), 4000) } },
    { ch: C2, cap: 'Bấm vào dòng báo giá để chọn', say: 'Bạn bấm vào dòng báo giá cần lập hợp đồng.',
        act: async (p) => { const r = topModal(p).locator('tbody tr', { hasText: BG }).first(); await click(p, r); await sleep(3500) } },
    { ch: C2, cap: 'Thông tin khách hàng, bảng giá, hàng hoá được lấy từ báo giá', say: 'Hệ thống tự lấy từ báo giá sang: bảng giá, thông tin khách hàng ở bên B, danh sách hàng hoá và nhóm ngành.',
        act: async (p) => { await mark(ff(p, 'Bảng giá'), 2500); await sleep(1500); await mark(p.getByText('BÊN B').first().locator('xpath=ancestor::*[2]'), 3000) } },
    { ch: C2, cap: 'Nhập "Số hợp đồng"', say: 'Bạn nhập số hợp đồng.',
        act: async (p) => { await typeIn(p, ff(p, 'Số hợp đồng').locator('input'), 'HD-HUONG-DAN-01') } },
    { ch: C2, cap: 'Chọn "Ngày ký"', say: 'Chọn ngày ký trên lịch.',
        act: async (p) => { await click(p, ff(p, 'Ngày ký').locator('input')); await sleep(700); const d = p.locator('.mx-table-date td.today').first(); await hover(p, d); await sleep(300); await d.click(); await sleep(500) } },
    { ch: C2, cap: '"Điều kiện hiệu lực" ⇒ hệ thống tự tính "Ngày hiệu lực"', say: 'Chọn điều kiện hiệu lực. Với điều kiện Kể từ ngày ký, ngày hiệu lực được tự tính theo ngày ký.',
        act: async (p) => { await pick(p, ff(p, 'Điều kiện hiệu lực'), 'Kể từ ngày ký'); await sleep(500); await mark(ff(p, 'Ngày hiệu lực'), 2500) } },
    { ch: C2, cap: 'Nhập "Thời hạn thực hiện (ngày)" và chọn "Mốc tính thời hạn"', say: 'Nhập thời hạn thực hiện tính bằng ngày, rồi chọn mốc tính thời hạn.',
        act: async (p) => { await typeIn(p, ff(p, 'Thời hạn thực hiện \\(ngày\\)').locator('input'), '60'); await pick(p, ff(p, 'Mốc tính thời hạn'), 'Kể từ ngày hiệu lực') } },
    { ch: C2, cap: 'Bên A: chọn tài khoản ngân hàng, người ký, chức danh người ký', say: 'Ở khối các bên ký kết, bên A là công ty mình. Bạn chọn tài khoản ngân hàng, người ký, và chức danh của người ký.',
        act: async (p) => {
            await show(p, ff(p, 'Người ký'))
            await pick(p, ff(p, 'Tài khoản ngân hàng', 0), '0531100096008')
            await pick(p, ff(p, 'Người ký'), 'DNS Admin')
            await pick(p, ff(p, 'Chức danh người ký'), null)
        } },
    { ch: C2, cap: 'Bên B: lấy từ khách hàng của báo giá; chọn người đại diện, thêm tài khoản ngân hàng nếu cần',
        say: 'Bên B là khách hàng, đã lấy sẵn từ báo giá. Bạn kiểm tra người đại diện. Nếu cần ghi tài khoản ngân hàng của khách mà chưa có, bấm dấu cộng để thêm.',
        act: async (p) => { await mark(ff(p, 'Người đại diện'), 2500); await sleep(1500); const plus = p.locator('[title="Thêm tài khoản ngân hàng cho khách hàng"]').first(); await hover(p, plus); await mark(plus, 2200) } },
    { ch: C2, cap: 'Tab "Chi tiết hợp đồng": hàng hoá lấy từ báo giá', say: 'Tiếp theo là các tab ở dưới. Tab Chi tiết hợp đồng hiện hàng hoá lấy từ báo giá. Bạn chỉ được nhập vượt trội và giảm giá ở dòng hàng cha.',
        act: async (p) => { await goTab(p, 'Chi tiết hợp đồng'); await mark(p.locator('table:visible').first().locator('thead'), 3500) } },
    { ch: C2, cap: '"Tổng hợp theo VAT" và khối "Tổng hợp thanh toán"', say: 'Tab con Tổng hợp theo VAT gom tiền theo từng mức thuế. Cuối bảng là khối Tổng hợp thanh toán, cho biết tổng giá trị hợp đồng.',
        act: async (p) => { const t = tab(p, 'Tổng hợp theo VAT'); await hover(p, t); await mark(t, 2000); const s = p.locator('table:visible', { hasText: 'Tổng giá trị hợp đồng' }).last(); await sleep(1200); await show(p, s); await mark(s, 3000) } },
    { ch: C2, cap: 'Tab "Khuyến mại": chương trình khuyến mại áp dụng cho hợp đồng', say: 'Tab Khuyến mại hiện các chương trình khuyến mại áp dụng cho hợp đồng. Bấm Thêm chương trình nếu cần áp dụng thêm.',
        act: async (p) => { await goTab(p, 'Khuyến mại'); const b = p.locator('button', { hasText: 'Thêm chương trình' }).first(); await hover(p, b); await mark(b, 2500) } },
    { ch: C2, cap: 'Tab "Thực hiện": phòng thực hiện, nhân viên và % đóng góp', say: 'Tab Thực hiện ghi phòng thực hiện chính, nhân viên tham gia và phần trăm đóng góp. Mỗi phòng phải đủ một trăm phần trăm. Bấm Thêm phòng hỗ trợ nếu có phòng khác cùng làm.',
        act: async (p) => { await goTab(p, 'Thực hiện'); const b = p.locator('button', { hasText: 'Thêm phòng hỗ trợ' }).first(); await sleep(1200); await hover(p, b); await mark(b, 2500) } },
    { ch: C2, cap: 'Tab "Giao hàng": địa chỉ, có lắp đặt hay không, số ngày cảnh báo', say: 'Tab Giao hàng: bạn nhập địa chỉ giao hàng, chọn có lắp đặt hay không, và số ngày cảnh báo trước hạn giao.',
        act: async (p) => { await goTab(p, 'Giao hàng'); const k = p.getByText(/^\s*Không\s*$/).first(); await click(p, k); await sleep(500); await mark(ff(p, 'Lắp đặt').or(k.locator('xpath=ancestor::*[3]')).first(), 2500) } },
    { ch: C2, cap: 'Kế hoạch giao hàng: bấm "Thêm đợt"', say: 'Kế hoạch giao hàng chia theo đợt. Bạn bấm Thêm đợt.',
        act: async (p) => { const b = p.getByText('Thêm đợt').first(); await show(p, b); await click(p, b); await sleep(1500) } },
    { ch: C2, cap: 'Chọn ngày giao, ghi chú, tích hàng và số lượng giao trong đợt', say: 'Trong popup Thêm đợt giao, bạn chọn ngày giao cụ thể hoặc khoảng ngày, ghi chú nếu cần, rồi tích các hàng giao trong đợt này.',
        act: async (p) => {
            const m = topModal(p)
            await click(p, m.locator('input[placeholder="Chọn ngày..."]').first()); await sleep(600)
            await p.locator('.mx-datepicker-main:visible .mx-btn-icon-right').first().click().catch(() => {}); await sleep(400)
            const d = p.locator('.mx-datepicker-main:visible .mx-table-date td.cell:not(.not-current-month)', { hasText: /^15$/ }).first(); await hover(p, d); await d.click(); await sleep(500)
            await typeIn(p, m.locator('input[placeholder^="VD:"]').first(), 'Giao tại kho khách hàng')
            const all = m.locator('thead input[type=checkbox]').first(); await hover(p, all); await all.evaluate((e) => e.click()); await sleep(800)
            await mark(m.locator('.modal-footer'), 2500)
        } },
    { ch: C2, cap: 'Bấm "Lưu đợt"', say: 'Chọn xong, bấm Lưu đợt. Đợt giao hiện thành một thẻ, bấm vào thẻ để sửa.',
        act: async (p) => { await click(p, topModal(p).locator('button', { hasText: 'Lưu đợt' })); await sleep(1500); await mark(p.getByText('Các đợt giao').first().locator('xpath=ancestor::*[2]'), 3000) } },
    { ch: C2, cap: 'Tab "Điều khoản thanh toán": các lần thanh toán', say: 'Tab Điều khoản thanh toán: mỗi dòng là một lần thanh toán. Bạn chọn loại thanh toán, phần trăm, điều kiện thanh toán, và số ngày tính từ mốc đó. Bấm Thêm đợt để chia nhiều lần.',
        act: async (p) => {
            await goTab(p, 'Điều khoản thanh toán')
            const row = p.locator('table:visible').filter({ has: p.locator('th', { hasText: 'Điều kiện thanh toán' }) }).locator('tbody tr').first()
            await pick(p, row.locator('td').nth(1), 'Thanh toán')
            await pick(p, row.locator('td').nth(5), 'Kể từ ngày ký')
            await typeIn(p, row.locator('td').nth(6).locator('input').first(), '30')
            await sleep(400)
        } },
    { ch: C2, cap: 'Tab "Mẫu in": chọn mẫu hợp đồng', say: 'Tab Mẫu in: bạn chọn mẫu hợp đồng. Lời văn của mẫu được chép vào hợp đồng và hiện bản xem trước theo từng trang.',
        act: async (p) => { await goTab(p, 'Mẫu in'); await pick(p, ff(p, 'Mẫu hợp đồng'), 'HD-01A.2'); await sleep(2500) } },
    { ch: C2, cap: '"Sửa mẫu in" ⇒ hợp đồng phải qua Pháp chế duyệt', say: 'Nếu bấm Sửa mẫu in để đổi lời văn, hợp đồng sẽ phải qua thêm bước Pháp chế duyệt. Giữ nguyên mẫu thì không cần.',
        act: async (p) => { const b = p.locator('button', { hasText: 'Sửa mẫu in' }).first(); await hover(p, b); await mark(b, 3000) } },
    { ch: C2, cap: 'Tab "Đính kèm": tải lên tài liệu kèm hợp đồng', say: 'Tab Đính kèm để tải lên các tài liệu kèm theo hợp đồng.',
        act: async (p) => { await goTab(p, 'Đính kèm') } },
    { ch: C2, cap: '"Lưu nháp" · "Gửi duyệt" · "Quay lại"', say: 'Ở cuối màn có ba nút. Lưu nháp để lưu lại làm tiếp sau. Gửi duyệt để lưu và gửi luôn cho trưởng phòng duyệt. Quay lại để thoát.',
        act: async (p) => { await mark(foot(p, 'Lưu nháp').locator('xpath=..'), 4000) } },
    { ch: C2, cap: 'Bấm "Lưu nháp"', say: 'Ở đây mình bấm Lưu nháp.',
        act: async (p) => {
            const b = foot(p, 'Lưu nháp')
            await hover(p, b)
            if (DRY) { await mark(b, 2000); return }
            await sleep(300)
            await b.click()
            await p.waitForURL(/contracts\/\d+/, { timeout: 60000 })
            await p.waitForLoadState('networkidle').catch(() => {})
            console.log('CONTRACT_URL', p.url())
        } },
]

run(DRY ? 'p2dry' : 'p2', prep, steps).catch((e) => { console.error(e); process.exit(1) })
