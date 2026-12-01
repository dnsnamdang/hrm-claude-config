// Phần 5 — Người lập xác nhận khách hàng đã ký. Bước CUỐI bấm "Xác nhận" thật. DRY=1: không xác nhận.
const path = require('path')
const { run, sleep, mark, hover, click, topModal, closeModal, show } = require('./engine')

const C5 = '5. Khách hàng ký'
const CODE = 'HD-HUONG-DAN-01'
const DRY = !!process.env.DRY

const prep = async (p, B) => {
    await p.goto(`${B}/assign/contracts`, { waitUntil: 'networkidle', timeout: 120000 })
    await p.getByText(CODE).first().waitFor({ timeout: 120000 })
    await sleep(1500)
}
const foot = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).last()

const steps = [
    { ch: C5, cap: 'Duyệt xong, hợp đồng ở trạng thái "Chờ KH ký"', say: 'Sau khi được duyệt, người lập nhận thông báo, và hợp đồng chuyển sang trạng thái chờ khách hàng ký. Bạn mở chi tiết hợp đồng.',
        act: async (p) => {
            const c = p.getByText(CODE).first(); await mark(c.locator('xpath=ancestor::tr[1]'), 2500)
            await p.evaluate(() => { let el = document.querySelector('table'); while (el && el.scrollWidth <= el.clientWidth + 2) el = el.parentElement; if (el) el.scrollTo({ left: 5000, behavior: 'smooth' }) })
            await sleep(1500); const st = p.locator('table tbody tr', { hasText: 'Chờ KH ký' }).first().getByText('Chờ KH ký'); await mark(st, 2000); await sleep(1500)
            await p.evaluate(() => { let el = document.querySelector('table'); while (el && el.scrollWidth <= el.clientWidth + 2) el = el.parentElement; if (el) el.scrollTo({ left: 0 }) })
            await click(p, p.getByText(CODE).first()); await p.waitForURL(/contracts\/\d+$/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(800)
        } },
    { ch: C5, cap: 'Thanh nút: KH đã ký · Hỗ trợ hạch toán · In · Hủy duyệt · Đóng hợp đồng', say: 'Ở trạng thái này có các nút: KH đã ký, Hỗ trợ hạch toán, In, Hủy duyệt và Đóng hợp đồng.',
        act: async (p) => { await mark(foot(p, 'KH đã ký').locator('xpath=..'), 4000) } },
    { ch: C5, cap: '"Hủy duyệt" · "Đóng hợp đồng": bắt buộc nhập lý do', say: 'Hủy duyệt dùng khi cần đưa hợp đồng về để sửa lại. Đóng hợp đồng dùng khi hợp đồng không tiếp tục thực hiện. Cả hai đều phải nhập lý do.',
        act: async (p) => { const a = foot(p, 'Hủy duyệt'); await hover(p, a); await mark(a, 2200); await sleep(2200); const b = foot(p, 'Đóng hợp đồng'); await hover(p, b); await mark(b, 2200) } },
    { ch: C5, cap: 'Khách hàng ký xong: bấm "KH đã ký"', say: 'Khi khách hàng đã ký hợp đồng, bạn bấm KH đã ký.',
        act: async (p) => { await click(p, foot(p, 'KH đã ký')); await sleep(1200) } },
    { ch: C5, cap: 'Chọn ngày ký và tải lên file hợp đồng đã ký', say: 'Popup Xác nhận khách hàng đã ký hiện ra. Bạn chọn ngày ký, rồi tải lên file hợp đồng đã ký, có thể là PDF, ảnh hoặc file Word.',
        act: async (p) => {
            const m = topModal(p)
            await mark(m.locator('input[placeholder="Chọn ngày..."], .mx-input').first(), 2000); await sleep(1800)
            const up = m.getByText(/Chọn file hợp đồng đã ký/).first(); await hover(p, up); await mark(up, 1500); await sleep(1200)
            await m.locator('input[type=file]').first().setInputFiles(path.join(__dirname, 'hop-dong-da-ky-mau.pdf'))
            await sleep(2500)
        } },
    { ch: C5, cap: 'Hợp đồng chuyển "Có hiệu lực" khi đủ điều kiện hiệu lực và tới ngày hiệu lực', say: 'Lưu ý: hợp đồng sẽ chuyển sang có hiệu lực khi đủ điều kiện hiệu lực và tới ngày hiệu lực.',
        act: async (p) => { await mark(topModal(p).getByText(/chuyển/).first(), 3000) } },
    { ch: C5, cap: 'Bấm "Xác nhận"', say: 'Bấm Xác nhận để hoàn tất.',
        act: async (p) => {
            const b = topModal(p).locator('.modal-footer button', { hasText: /^\s*Xác nhận\s*$/ }).first()
            await hover(p, b)
            if (DRY) { await mark(b, 2000); return }
            await sleep(300)
            await b.click()
            await sleep(3000)
            await p.waitForLoadState('networkidle').catch(() => {})
            console.log('AFTER_SIGNED_URL', p.url())
        } },
]

run(DRY ? 'p5dry' : 'p5', prep, steps).catch((e) => { console.error(e); process.exit(1) })
