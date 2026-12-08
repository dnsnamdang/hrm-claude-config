// Chạy nốt các khâu kho + kế toán cho 1 YCXH đã gửi (KHÔNG quay). node dot.js <id YCXH> — GHI THẬT. Mọi khâu xuất đủ SL yêu cầu.
const { chromium } = require('playwright'); const fs = require('fs'); const B = 'https://hrm-crm.eteksofts.com'
;(async () => {
    const t = fs.readFileSync(process.env.TOKEN_FILE, 'utf8').trim(); const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 1600, height: 900 }, locale: 'vi-VN' }); await c.addInitScript((x) => localStorage.setItem('access_token', x), t)
    const p = await c.newPage(); p.setDefaultTimeout(60000)
    const go = async (u) => { await p.goto(B + u, { waitUntil: 'networkidle', timeout: 120000 }); await p.waitForTimeout(1500) }
    const bt = (re) => p.locator('button', { hasText: re }).last()
    const send = async (re, url, method, confirm) => { const w = p.waitForResponse((r) => r.request().method() === method && url.test(r.url())); await bt(re).click(); if (confirm) { const x = p.locator('.modal.show button', { hasText: confirm }).last(); await x.waitFor(); await p.waitForTimeout(500); await x.click() } const r = await w; const j = await r.json(); console.log(method, r.status(), JSON.stringify(j).slice(0, 250)); if (r.status() >= 400) throw new Error('LOI'); await p.waitForTimeout(2500); return j.data }
    const yc = process.argv[2]
    await go('/finance/warehouse-export-requests/create?request_id=' + yc); const dn = await send(/^\s*Gửi thủ kho\s*$/, /export-requests/, 'POST')
    await go('/finance/warehouse-exports/create?warehouse_export_request_id=' + dn.id)
    // mỗi mặt hàng 1 bảng vị trí: lấy lần lượt tới đủ "SL yêu cầu"
    const need = (await p.locator('body').innerText()).match(/SL yêu cầu:\s*([\d.,]+)/g).map((x) => Number(x.replace(/[^\d.]/g, '')))
    const tb = p.locator('table', { has: p.locator('th', { hasText: 'Tồn khả dụng' }) })
    for (let k = 0; k < need.length; k++) { let n = need[k]; const rs = tb.nth(k).locator('tbody tr'); for (let i = 0; i < (await rs.count()) && n > 0; i++) { const a = Number((await rs.nth(i).locator('td').nth(2).innerText()).replace(/,/g, '')); const q = Math.min(a, n); if (q > 0) { const inp = rs.nth(i).locator('input'); await inp.fill(String(q)); await inp.press('Tab'); n -= q } } if (n > 0) throw new Error('Thiếu tồn dòng ' + k) }
    const px = (await send(/^\s*Lưu\s*$/, /warehouse-exports/, 'POST')).detail
    await go(`/finance/warehouse-exports/${px.id}/pick`); await p.locator('.js-pick-group .select2-selection').first().click(); await p.locator('.select2-container--open .select2-search__field').first().type('DNS Admin'); await p.waitForTimeout(900); await p.locator('.select2-results__option', { hasText: 'DNS Admin' }).first().click()
    const w = p.waitForResponse((r) => /pick-print/.test(r.url()) && r.request().method() === 'POST'); await p.locator('.js-print-group').first().click(); console.log('PICK', (await w).status())
    await go(`/finance/warehouse-exports/${px.id}/edit`); await send(/^\s*Gửi xuất kho\s*$/, /warehouse-exports/, 'PUT')
    await go('/finance/product-exports/create?warehouse_export_id=' + px.id); const n = await p.locator('tbody input[type=number]').count(); if (n !== need.length) console.log('so dong', n, need)
    for (let i = 0; i < n; i++) { await p.locator('tbody .select2-selection').nth(i).click(); await p.waitForTimeout(400); await p.locator('.select2-results__option', { hasText: 'LN01' }).first().click(); await p.waitForTimeout(2000); const q = p.locator('tbody input[type=number]').nth(i); await q.fill(String(need[i])); await q.press('Tab'); await p.waitForTimeout(400) }
    await p.screenshot({ path: 'raw/dot-pxh.png' })
    const pxh = await send(/^\s*Gửi duyệt\s*$/, /product-exports$/, 'POST', /^\s*Gửi duyệt\s*$/)
    fs.appendFileSync('backup/da-ghi.txt', `08/12 dot.js YCXH ${yc} -> DNXK ${dn.id} ${dn.code} -> PXK ${px.id} ${px.code} -> PXH ${pxh.id} ${pxh.code}\n`); await b.close()
})().catch((e) => { console.error('DUNG', e.message); process.exit(1) })
