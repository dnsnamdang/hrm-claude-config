// Lập + gửi YCXH loại 20 cho HĐ 7 đợt 2: TORI-T43001 x2, JONN-AE300100 x3 (KHÔNG quay). GHI THẬT.
const { chromium } = require('playwright'); const fs = require('fs'); const B = 'https://hrm-crm.eteksofts.com'
const Q = { 'TORI-T43001': 2, 'JONN-AE300100': 3 }
;(async () => {
    const t = fs.readFileSync(process.env.TOKEN_FILE, 'utf8').trim(); const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 1600, height: 900 } }); await c.addInitScript((x) => localStorage.setItem('access_token', x), t)
    const p = await c.newPage(); p.setDefaultTimeout(30000); await p.goto(B + '/finance/product-export-requests/create?hrm_contract_id=7', { waitUntil: 'networkidle', timeout: 120000 }); await p.waitForTimeout(1500)
    const sel = async (n, re) => { await p.locator('.select2-selection').nth(n).click(); await p.waitForTimeout(600); await p.locator('.select2-results__option', { hasText: re }).first().click(); await p.waitForTimeout(1500) }
    await sel(0, /^\s*Xuất sản xuất hợp đồng\s*$/); await p.locator('input[placeholder^="Nhấn vào đây để chọn hợp đồng"]').click(); await p.waitForTimeout(2500); await p.locator('.modal.show tbody tr', { hasText: 'HD-TEST-XUAT-01' }).locator('td').nth(1).click(); await p.waitForTimeout(2000)
    await sel(1, /Liên Ninh/); await sel(2, /Nhân viên vận chuyển/)
    for (const r of await p.locator('tbody tr').all()) { const k = r.locator('input[type=checkbox]'); if (!(await k.count())) continue; const m = (await r.locator('td').nth(2).innerText()).replace(/[↳\s]/g, ''); if (Q[m]) { const i = r.locator('input[type=number]'); await i.fill(String(Q[m])); await i.press('Tab') } else if (await k.isChecked()) await k.evaluate((e) => e.click()) }
    await p.waitForTimeout(500); await p.screenshot({ path: 'raw/yc20.png' }); if (process.env.DRY) return b.close()
    await p.locator('button', { hasText: /Lưu và gửi duyệt/ }).click(); const x = p.locator('.modal.show button', { hasText: /^\s*Xác nhận\s*$/ }); await x.waitFor(); const w = p.waitForResponse((r) => r.request().method() === 'POST' && /product-export-requests/.test(r.url())); await x.click(); const r = await w; const j = await r.json(); console.log(r.status(), JSON.stringify(j)); if (r.status() < 400) { fs.appendFileSync('backup/da-ghi.txt', `08/12 YCXH ${j.data.id} ${j.data.code} loai 20 dot 2 (2+3)\n`); fs.writeFileSync('raw/yc.id', String(j.data.id)) } await b.close()
})().catch((e) => { console.error('DUNG', e.message); process.exit(1) })
