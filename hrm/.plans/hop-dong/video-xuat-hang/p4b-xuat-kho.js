// Phần 4b — Thủ kho giao phiếu lấy hàng rồi Gửi xuất kho (GHI THẬT, trừ tồn kho). PX=<id PXK>
const { run, sleep, mark, hover, click, tab, show, topModal, gonHD, closeModal } = require('./engine')
const PX = process.env.PX || '38132'
const C = '3. Phiếu đi đâu sau khi gửi'
const prep = async (p, B) => { await p.goto(`${B}/finance/warehouse-exports/${PX}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Phiếu lấy hàng\s*$/ }).first().waitFor(); await sleep(800) }
const steps = [
    { ch: C, cap: 'Thủ kho giao "Phiếu lấy hàng" cho người đi lấy', say: 'Tiếp theo, thủ kho bấm Phiếu lấy hàng, và chọn người đi lấy.',
        act: async (p) => { await click(p, p.locator('button', { hasText: /^\s*Phiếu lấy hàng\s*$/ }).first()); await p.waitForURL(/\/pick/); await p.locator('.js-pick-group').first().waitFor(); await sleep(500); await click(p, p.locator('.js-pick-group .select2-selection').first()); await sleep(600); const q = p.locator('.select2-container--open .select2-search__field'); if (await q.count()) await q.first().type('DNS Admin', { delay: 60 }); await sleep(900); await click(p, p.locator('.select2-results__option', { hasText: 'DNS Admin' }).first()); await sleep(600) } },
    { ch: C, cap: 'Bấm "In" để lấy phiếu giao cho người đi lấy', say: 'Bấm In để có phiếu giao cho người đi lấy hàng.',
        act: async (p) => { const w = p.waitForResponse((r) => /pick-print/.test(r.url()) && r.request().method() === 'POST'); await click(p, p.locator('.js-print-group').first()); const r = await w; console.log('PICK', r.status()); await sleep(3500); await p.screenshot({ path: __dirname + '/raw/p4-in.png' }) } },
    { ch: C, cap: 'Lấy hàng xong: bấm "Xuất kho"', say: 'Khi đã lấy hàng xong, thủ kho bấm Xuất kho.',
        act: async (p) => { if (await topModal(p).count()) await closeModal(p); await click(p, p.locator('.js-go-export').first()); await p.waitForURL(/\/edit/); await p.locator('button', { hasText: /^\s*Gửi xuất kho\s*$/ }).waitFor(); await sleep(800) } },
    { ch: C, cap: 'Bấm "Gửi xuất kho": hàng được trừ khỏi tồn kho', say: 'Rồi bấm Gửi xuất kho. Lúc này hàng được trừ khỏi tồn kho.',
        act: async (p) => { const w = p.waitForResponse((r) => r.request().method() === 'PUT' && /warehouse-exports/.test(r.url()), { timeout: 60000 }); await click(p, p.locator('button', { hasText: /^\s*Gửi xuất kho\s*$/ })); const r = await w; console.log('PUT', r.status(), (await r.text()).slice(0, 300)); await p.waitForURL(/warehouse-exports\/\d+$/); await sleep(2000); await p.screenshot({ path: __dirname + '/raw/p4-sau-gui.png' }) } },
]
run('p4b', prep, steps).catch((e) => { console.error(e); process.exit(1) })
