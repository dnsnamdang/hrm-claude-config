// Phần 5a — Kế toán kho lập Phiếu xuất hàng từ PXK (GHI THẬT: hạch toán + tự xuất hàng cha). PX=<id PXK>
const { run, sleep, mark, hover, click, show, topModal } = require('./engine')
const PX = process.env.PX || '38132', SL = (process.env.SL || '3,2').split(',')
const C = '3. Phiếu đi đâu sau khi gửi'
const prep = async (p, B) => { await p.goto(`${B}/finance/warehouse-exports/${PX}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Tạo phiếu xuất hàng\s*$/ }).first().waitFor(); await sleep(800) }
const kho = async (p, n) => { await click(p, p.locator('tbody .select2-selection').nth(n)); await sleep(500); const o = p.locator('.select2-results__option', { hasText: 'LN01' }).first(); await hover(p, o); await o.click(); await sleep(1500) }
const sl = async (p, n, q) => { const i = p.locator('tbody input[type=number]').nth(n); await hover(p, i); await mark(i, 1500); await i.click({ clickCount: 3 }); await i.fill(q); await i.press('Tab'); await sleep(600) }
const steps = [
    { ch: C, cap: 'Kế toán kho mở Phiếu xuất kho, bấm "Tạo phiếu xuất hàng"', say: 'Bước cuối là của kế toán kho. Họ mở phiếu xuất kho, bấm Tạo phiếu xuất hàng.',
        act: async (p) => { await click(p, p.locator('button', { hasText: /^\s*Tạo phiếu xuất hàng\s*$/ }).first()); await p.waitForURL(/product-exports\/create/); await p.locator('tbody input[type=number]').nth(1).waitFor(); await sleep(800) } },
    { ch: C, cap: 'Chọn kho kế toán và nhập số lượng xuất', say: 'Ở từng mặt hàng, họ chọn kho kế toán và nhập số lượng xuất.', act: async (p) => { for (const n of [0, 1]) { await kho(p, n); await sl(p, n, SL[n]) } } },
    { ch: C, cap: 'Bấm "Gửi duyệt" và xác nhận', say: 'Rồi bấm Gửi duyệt, và xác nhận. Khi phiếu hoàn tất, phần mềm ghi sổ hàng con.',
        act: async (p) => {
            await click(p, p.locator('button', { hasText: /^\s*Gửi duyệt\s*$/ }).last()); const x = topModal(p).locator('button', { hasText: /^\s*Gửi duyệt\s*$/ }); await x.waitFor(); await sleep(1200)
            const w = p.waitForResponse((r) => r.request().method() === 'POST' && /product-exports$/.test(r.url()), { timeout: 120000 }); await click(p, x); const r = await w; console.log('POST', r.status(), (await r.text()).slice(0, 600)); if (r.status() >= 400) throw new Error('Lưu lỗi')
            await p.waitForURL(/product-exports$/); await sleep(2500); await p.screenshot({ path: __dirname + '/raw/p5a-sau-gui.png' })
        } },
]
run('p5a', prep, steps).catch((e) => { console.error(e); process.exit(1) })
