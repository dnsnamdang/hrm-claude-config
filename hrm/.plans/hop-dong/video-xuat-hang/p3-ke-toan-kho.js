// Phần 3 — KD theo dõi phiếu ở tab Xuất hàng; Kế toán kho lập Đề nghị xuất kho (GHI THẬT). YC=<id>, MA=<mã>.
const { run, sleep, mark, hover, click, tab, show, topModal, gonHD } = require('./engine')
const YC = process.env.YC || '44458', MA = 'PYCXH-' + YC
const C = '3. Phiếu đi đâu sau khi gửi'
const prep = async (p, B) => { await p.goto(`${B}/assign/contracts/7`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await gonHD(p); await sleep(800) }
const steps = [
    { ch: C, cap: 'Mở lại hợp đồng → tab "Xuất hàng"', say: 'Gửi xong, bạn mở lại hợp đồng, vào tab Xuất hàng để theo dõi.', act: async (p) => { await click(p, tab(p, 'Xuất hàng')); await p.getByText(MA).first().waitFor(); await sleep(500) } },
    { ch: C, cap: 'Cột "Đã yêu cầu": 3 và 2. Trạng thái "Đang xử lý"', say: 'Hai hàng con đã có số ở cột Đã yêu cầu, trạng thái chuyển sang Đang xử lý.',
        act: async (p) => { for (const c of ['TORI-T43001', 'JONN-AE300100']) await mark(p.locator('tbody tr', { hasText: c }).first(), 4000) } },
    { ch: C, cap: '"Các đợt xuất": phiếu đang ở khâu nào', say: 'Phía dưới là Các đợt xuất. Mỗi phiếu có bốn khâu: Đã yêu cầu, Kho đang soạn, Đã xuất khỏi kho, và Đã hạch toán. Khâu sáng màu là khâu phiếu đã tới.',
        act: async (p) => { const l = p.getByText('Đã xuất khỏi kho').last(); await show(p, l); await mark(l.locator('xpath=..'), 6000) } },
    { ch: C, cap: 'Bấm mã phiếu để xem chi tiết', say: 'Bấm vào mã phiếu để xem chi tiết. Phiếu đang Chờ duyệt, tức là kế toán kho đang giữ.',
        act: async (p) => { const a = p.locator('a', { hasText: MA }).first(); await a.evaluate((e) => e.removeAttribute('target')); await click(p, a); await p.waitForURL(/product-export-requests\/\d+/); await p.getByText('Chờ duyệt').first().waitFor(); await sleep(800); await mark(p.getByText('Chờ duyệt').first(), 3500) } },
    { ch: C, cap: 'Kế toán kho: "Lập đề nghị xuất kho" là duyệt, "Không duyệt" là trả lại bạn', say: 'Từ đây là việc của kế toán kho, bạn xem để biết phiếu đi thế nào. Lập đề nghị xuất kho nghĩa là duyệt. Không duyệt thì phiếu quay về cho bạn, kèm lý do, để sửa và gửi lại.',
        act: async (p) => { const a = p.locator('button,a', { hasText: /^\s*Lập đề nghị xuất kho\s*$/ }).first(); await hover(p, a); await mark(a, 5000); await sleep(5500); const k = p.locator('button', { hasText: /^\s*Không duyệt\s*$/ }).first(); await hover(p, k); await mark(k, 4500) } },
    { ch: C, cap: 'Kế toán kho lập Đề nghị xuất kho', say: 'Kế toán kho bấm Lập đề nghị xuất kho. Thông tin lấy sẵn từ yêu cầu của bạn.',
        act: async (p) => { await click(p, p.locator('button,a', { hasText: /^\s*Lập đề nghị xuất kho\s*$/ }).first()); await p.waitForURL(/warehouse-export-requests\/create/); await p.locator('tbody tr', { hasText: 'TORI-T43001' }).first().waitFor(); await sleep(800) } },
    { ch: C, cap: 'Kiểm số lượng xuất kho', say: 'Họ kiểm lại số lượng xuất kho của từng mặt hàng.', act: async (p) => { const r = p.locator('tbody tr', { hasText: 'JONN-AE300100' }).first(); await show(p, r); await mark(p.locator('tbody tr', { hasText: 'TORI-T43001' }).first(), 3000); await mark(r, 3000) } },
    { ch: C, cap: 'Bấm "Gửi thủ kho"', say: 'Rồi bấm Gửi thủ kho. Phiếu chuyển sang tay thủ kho.',
        act: async (p) => {
            if (process.env.DRY) return
            const w = p.waitForResponse((r) => r.request().method() === 'POST' && /export-requests/.test(r.url()), { timeout: 60000 })
            await click(p, p.locator('button', { hasText: /^\s*Gửi thủ kho\s*$/ }).last()); await sleep(1500)
            const x = p.locator('.modal.show button', { hasText: /^\s*(Xác nhận|Đồng ý|Gửi thủ kho)\s*$/ }).last(); if (await x.count()) await click(p, x)
            const r = await w; console.log('POST', r.status(), r.url(), (await r.text()).slice(0, 500)); await sleep(3000); console.log('SAU GUI', p.url()); await p.screenshot({ path: __dirname + '/raw/p3-sau-gui.png' })
        } },
]
run('p3', prep, steps).catch((e) => { console.error(e); process.exit(1) })
