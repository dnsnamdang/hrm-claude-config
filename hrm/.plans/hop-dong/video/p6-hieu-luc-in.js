// Phần 6 — Hợp đồng có hiệu lực + In + Lịch sử + kết. CHỈ XEM (không bấm In của trình duyệt).
const { run, sleep, mark, hover, click, tab, topModal, closeModal, show } = require('./engine')

const C6 = '6. Có hiệu lực · In · Lịch sử'
const C9 = 'Kết thúc'

const prep = async (p, B) => {
    await p.goto(`${B}/assign/contracts/5`, { waitUntil: 'networkidle', timeout: 120000 })
    await p.getByText('Có hiệu lực').first().waitFor({ timeout: 120000 })
    await sleep(1500)
}
const foot = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).last()
const goTab = async (p, t) => { const b = tab(p, t); await show(p, b); await click(p, b); await sleep(1300) }

const steps = [
    { ch: C6, cap: 'Hợp đồng chuyển "Có hiệu lực", lưu kèm file đã ký', say: 'Xác nhận xong, hợp đồng chuyển sang trạng thái có hiệu lực. Dòng thông báo trên cùng ghi ngày khách hàng ký, bấm vào tên file để mở bản đã ký.',
        act: async (p) => { await mark(p.getByText(/Khách hàng đã ký ngày/).first().locator('xpath=..'), 4000) } },
    { ch: C6, cap: 'Có thêm tab "Xuất hàng" và nút "Yêu cầu xuất hàng", "Thanh lý"', say: 'Lúc này màn có thêm tab Xuất hàng để theo dõi hàng đã xuất, nút Yêu cầu xuất hàng để lập yêu cầu xuất hàng theo hợp đồng, và nút Thanh lý khi kết thúc hợp đồng.',
        act: async (p) => { const t = tab(p, 'Xuất hàng'); await hover(p, t); await mark(t, 2200); await sleep(2200); await mark(foot(p, 'Yêu cầu xuất hàng').locator('xpath=..'), 3000) } },
    { ch: C6, cap: 'Tab "Điều khoản thanh toán": hạn thanh toán dự kiến', say: 'Tab Điều khoản thanh toán giờ hiện hạn thanh toán dự kiến, tính từ mốc và số ngày đã nhập.',
        act: async (p) => { await goTab(p, 'Điều khoản thanh toán'); await mark(p.locator('table:visible').filter({ has: p.locator('th', { hasText: /Hạn/ }) }).first(), 3500) } },
    { ch: C6, cap: 'Bấm "In" ⇒ chọn "In hợp đồng" ⇒ bấm "In"', say: 'Để in hợp đồng, bạn bấm In, giữ chế độ In hợp đồng, rồi bấm In.',
        act: async (p) => {
            await click(p, foot(p, 'In')); await sleep(1500)
            const m = topModal(p); await mark(m.locator('.modal-body'), 1800); await sleep(1800)
            await click(p, m.locator('.modal-footer button', { hasText: /^\s*In\s*$/ }).first()); await sleep(4000)
        } },
    { ch: C6, cap: 'Bản xem trước hợp đồng theo mẫu đã chọn, có mã QR', say: 'Bản xem trước hiện ra theo mẫu đã chọn, điền sẵn thông tin hai bên, hàng hoá, và mã QR để tra cứu. Bấm In ở trên để mở hộp thoại in của trình duyệt.',
        act: async (p) => {
            const m = topModal(p)
            await p.mouse.move(800, 500, { steps: 6 })
            await p.mouse.wheel(0, 500); await sleep(1500); await p.mouse.wheel(0, -500); await sleep(800)
            const b = m.locator('button', { hasText: /^\s*In\s*$/ }).first(); await hover(p, b); await mark(b, 2500)
        } },
    { ch: C6, cap: 'Bấm "×" để đóng', say: 'Ở đây mình bấm dấu nhân để đóng bản xem trước.',
        act: async (p) => { const x = topModal(p).locator('button.close, [aria-label="Close"], .modal-header button').last(); await click(p, x); await sleep(1000) } },
    { ch: C6, cap: 'Bấm "Lịch sử": toàn bộ quá trình của hợp đồng', say: 'Cuối cùng, bấm Lịch sử để xem lại toàn bộ quá trình: tạo mới, gửi duyệt, duyệt, và khách hàng ký.',
        act: async (p) => { await goTab(p, 'Chi tiết hợp đồng'); await click(p, p.locator('[title="Lịch sử hợp đồng"]').first()); await sleep(1500); await mark(topModal(p).locator('.modal-body'), 4000) } },
    { ch: C6, cap: 'Bấm "Đóng" để quay lại', say: 'Bấm Đóng để quay lại.', act: async (p) => { await closeModal(p) } },
    { ch: C9, cap: 'Các chức năng chính của hợp đồng bán hàng', say: 'Đó là các chức năng chính của hợp đồng bán hàng: lập hợp đồng từ báo giá, gửi duyệt, duyệt, xác nhận khách hàng ký, in và xem lịch sử.' },
    { ch: C9, cap: 'Cảm ơn các bạn đã xem video!', say: 'Cảm ơn các bạn đã xem video!' },
]

run('p6', prep, steps).catch((e) => { console.error(e); process.exit(1) })
