// Phần 4 — Thủ kho lập Phiếu xuất kho từ ĐNXK và Gửi xuất kho (GHI THẬT, trừ tồn kho). DN=<id ĐNXK>
const { run, sleep, mark, hover, click, tab, show, gonHD } = require('./engine')
const DN = process.env.DN || '39087'
const C = '3. Phiếu đi đâu sau khi gửi'
const prep = async (p, B) => { await p.goto(`${B}/finance/warehouse-export-requests/${DN}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Tạo phiếu xuất kho\s*$/ }).first().waitFor(); await sleep(800) }
const nhap = async (p, n, q) => { const i = p.locator('table input[type=number]').nth(n); await show(p, i); await hover(p, i); await mark(i, 2000); await i.click({ clickCount: 3 }); await i.fill(String(q)); await i.press('Tab'); await sleep(600) }
const steps = [
    { ch: C, cap: 'Thủ kho mở Đề nghị xuất kho, bấm "Tạo phiếu xuất kho"', say: 'Bây giờ tới thủ kho. Họ mở đề nghị xuất kho, và bấm Tạo phiếu xuất kho.',
        act: async (p) => { await click(p, p.locator('button', { hasText: /^\s*Tạo phiếu xuất kho\s*$/ }).first()); await p.waitForURL(/warehouse-exports\/create/); await p.locator('table input[type=number]').nth(2).waitFor(); await sleep(600) } },
    { ch: C, cap: 'Nhập số lượng lấy ở từng vị trí trong kho', say: 'Với mỗi mặt hàng, thủ kho nhập số lượng lấy ở từng vị trí trong kho: ba mễ kê ba tấn, và hai thiết bị kiểm tra áp suất.', act: async (p) => { await nhap(p, 0, 3); await nhap(p, 2, 2) } },
    { ch: C, cap: 'Bấm "Lưu"', say: 'Rồi bấm Lưu. Phiếu xuất kho được tạo.',
        act: async (p) => { const w = p.waitForResponse((r) => r.request().method() === 'POST' && /warehouse-exports/.test(r.url()), { timeout: 60000 }); await click(p, p.locator('button', { hasText: /^\s*Lưu\s*$/ }).last()); const r = await w; console.log('POST', r.status(), (await r.text()).slice(0, 300)); await p.waitForURL(/warehouse-exports\/\d+$/); await sleep(1800); await p.screenshot({ path: __dirname + '/raw/p4-da-luu.png' }) } },
]
run('p4a', prep, steps).catch((e) => { console.error(e); process.exit(1) })
