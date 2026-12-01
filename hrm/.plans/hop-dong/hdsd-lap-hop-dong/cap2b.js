const { open, go, shot, icon, btn, modal, sleep } = require('./caplib')
const ID = 6
;(async () => {
    const { b, p } = await open()
    try {
        await go(p, `/assign/contracts/${ID}`)
        await icon(p, 'btn_gui_duyet_lai', btn(p, 'Gửi duyệt lại').last())
        await btn(p, 'Sửa').last().click(); await p.waitForURL(/edit/); await sleep(3500)
        await p.locator('button,.nav-link', { hasText: /^\s*Giao hàng/ }).first().click(); await sleep(1200)
        await p.locator('.ff').filter({ has: p.locator('.ff__text', { hasText: /^\s*Địa chỉ giao hàng\s*$/ }) }).first().locator('input,textarea').first().fill('Phường Vĩnh Yên, Tỉnh Phú Thọ')
        await icon(p, 'btn_gui_duyet_lai_sua', btn(p, 'Gửi duyệt lại').last())
        await btn(p, 'Gửi duyệt lại').last().click(); await sleep(2500)
        if (await p.locator('.modal.show').count()) {
            await shot(p, '17_gui_duyet_lai')
            const m = modal(p)
            if (await m.locator('textarea').count()) await m.locator('textarea').first().fill('Đã bổ sung địa chỉ giao hàng.')
            await m.locator('.modal-footer button', { hasText: /Gửi duyệt/ }).first().click()
        }
        await sleep(5000); console.log('AFTER RESUBMIT', p.url())
        await go(p, `/assign/contracts/${ID}/support-accounting`); await sleep(2000)
        await btn(p, 'Duyệt').last().click(); await sleep(1200)
        await modal(p).locator('textarea').first().fill('Đồng ý.')
        await modal(p).locator('.modal-footer button', { hasText: /^\s*Duyệt\s*$/ }).first().click(); await sleep(4500)
        console.log('AFTER APPROVE', p.url())
    } catch (e) { console.log('ERR', e.message.split('\n')[0]); await p.screenshot({ path: __dirname + '/shots/_err.png' }) }
    await b.close()
})()
