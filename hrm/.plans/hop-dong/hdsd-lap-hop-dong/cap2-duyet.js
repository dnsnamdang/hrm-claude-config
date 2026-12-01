// Chặng 2 (GHI DỮ LIỆU dev): HĐ id 6 Gửi duyệt → (TP) Từ chối → chụp Không duyệt → Gửi duyệt lại → (TP) Duyệt.
const { open, go, shot, icon, btn, modal, sleep } = require('./caplib')
const ID = 6

async function submit(p) {
    await go(p, `/assign/contracts/${ID}`)
    await btn(p, 'Gửi duyệt').last().click(); await sleep(1200)
    await modal(p).locator('textarea').first().fill('Nhờ anh/chị duyệt giúp hợp đồng.')
    await modal(p).locator('.modal-footer button', { hasText: /Gửi duyệt/ }).first().click(); await sleep(4000)
}

;(async () => {
    const { b, p } = await open()
    try {
        await submit(p)
        await shot(p, '13_danh_sach_cho_duyet')
        // Người lập theo dõi tuyến duyệt: mở chi tiết → Hỗ trợ hạch toán (người lập không thấy nút Duyệt)
        await go(p, `/assign/contracts/${ID}`)
        await shot(p, '14_chi_tiet_cho_duyet')
        // (TP) Từ chối
        await go(p, `/assign/contracts/${ID}/support-accounting`)
        await sleep(2000)
        await btn(p, 'Từ chối').last().click(); await sleep(1200)
        await modal(p).locator('textarea').first().fill('Bổ sung địa chỉ giao hàng ở tab Giao hàng.')
        await modal(p).locator('.modal-footer button', { hasText: /Xác nhận từ chối/ }).first().click(); await sleep(4000)
        // Người lập thấy Không duyệt + lý do
        await go(p, `/assign/contracts/${ID}`)
        await shot(p, '15_khong_duyet')
        await icon(p, 'btn_gui_duyet_lai', btn(p, 'Gửi duyệt').last())
        // Sửa: bổ sung địa chỉ giao hàng
        await btn(p, 'Sửa').last().click(); await p.waitForURL(/edit/); await sleep(3500)
        await p.locator('button,.nav-link', { hasText: /^\s*Giao hàng/ }).first().click(); await sleep(1200)
        const addr = p.locator('.ff').filter({ has: p.locator('.ff__text', { hasText: /^\s*Địa chỉ giao hàng\s*$/ }) }).first().locator('input,textarea').first()
        await addr.fill('Phường Vĩnh Yên, Tỉnh Phú Thọ')
        await shot(p, '16_sua_hop_dong')
        // Gửi duyệt ngay ở màn Sửa (lưu + gửi)
        await btn(p, 'Gửi duyệt').last().click(); await sleep(2000)
        if (await p.locator('.modal.show').count()) {
            await shot(p, '17_gui_duyet_lai')
            const m = modal(p)
            if (await m.locator('textarea').count()) await m.locator('textarea').first().fill('Đã bổ sung địa chỉ giao hàng.')
            await m.locator('.modal-footer button', { hasText: /Gửi duyệt/ }).first().click()
        }
        await sleep(4500)
        console.log('AFTER RESUBMIT', p.url())
        // (TP) Duyệt
        await go(p, `/assign/contracts/${ID}/support-accounting`)
        await sleep(2000)
        await btn(p, 'Duyệt').last().click(); await sleep(1200)
        await modal(p).locator('textarea').first().fill('Đồng ý.')
        await modal(p).locator('.modal-footer button', { hasText: /^\s*Duyệt\s*$/ }).first().click(); await sleep(4500)
        console.log('AFTER APPROVE', p.url())
    } catch (e) {
        console.log('ERR', e.message.split('\n')[0]); await p.screenshot({ path: __dirname + '/shots/_err.png' })
    }
    await b.close()
})()
