// Phần 2 — KD lập YCXH "Xuất sản xuất hợp đồng" (loại 20) đợt 1: 3 + 2. Bước cuối LƯU THẬT. DRY=1: không gửi.
const { run, sleep, mark, hover, click, tab, show, typeIn, topModal, gonHD } = require('./engine')
const S = require('./slides')
const C = '2. Yêu cầu xuất hàng con', DRY = !!process.env.DRY
const CID = 7, CODE = 'HD-TEST-XUAT-01'
const prep = async (p, B) => { await p.goto(`${B}/assign/contracts/${CID}`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await gonHD(p); await S.open(p, S.HAILOAI); await sleep(1000) }
const sel = async (p, n, re) => { await click(p, p.locator('.select2-selection').nth(n)); await sleep(800); const o = p.locator('.select2-results__option', { hasText: re }).first(); await hover(p, o); await mark(o, 1200); await sleep(1200); await o.click(); await sleep(1500) }
const row = (p, code) => p.locator('tbody tr', { hasText: code }).first()
const setQty = async (p, code, q) => { const i = row(p, code).locator('input[type=number]'); await hover(p, i); await mark(i, 2000); await i.click({ clickCount: 3 }); await i.fill(String(q)); await i.press('Tab'); await sleep(700) }
const untick = async (p, code) => { const c = row(p, code).locator('input[type=checkbox]'); await hover(p, row(p, code).locator('td').first()); await c.evaluate((e) => e.click()); await sleep(600) }
const steps = [
    { ch: C, cap: 'Xuất sản xuất hợp đồng: xuất hàng con để lắp thành hàng cha', say: 'Có hai loại yêu cầu. Xuất sản xuất hợp đồng dùng để xuất hàng con, lắp thành hàng cha. Khi đủ bộ, phần mềm tự xuất bán hàng cha, bạn không phải lập thêm phiếu.', act: (p) => S.on(p, 1) },
    { ch: C, cap: 'Xuất bán hợp đồng: xuất hàng cha có sẵn, hoặc hàng không có cấp con', say: 'Xuất bán hợp đồng dùng khi hàng cha đã có sẵn trong kho, hoặc mặt hàng không có cấp con.', act: (p) => S.on(p, 2) },
    { ch: C, say: 'Hai cách dùng chung một số lượng. Tổng số bộ lắp và số hàng cha xuất sẵn không vượt quá số lượng trên hợp đồng.', act: (p) => S.on(p, 3) },
    { ch: C, cap: 'Ví dụ: 5 bộ Mễ kê 6 tấn, mỗi bộ 2 hàng con', say: 'Trong hợp đồng này, mình cần giao năm bộ mễ kê sáu tấn. Mỗi bộ lắp từ hai hàng con. Mình sẽ xuất hàng con trước.',
        act: async (p) => { await S.close(p); await click(p, tab(p, 'Xuất hàng')); await sleep(1800); const r = row(p, 'TORI-T46001'); await show(p, r); await mark(r, 4000) } },
    { ch: C, cap: 'Bấm "Yêu cầu xuất hàng"', say: 'Bạn bấm Yêu cầu xuất hàng.', act: async (p) => { await click(p, p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last()); await p.waitForURL(/product-export-requests\/create/); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(1000) } },
    { ch: C, cap: 'Hệ thống chọn sẵn loại "Xuất bán hợp đồng" và hợp đồng của bạn', say: 'Phần mềm mở màn Tạo yêu cầu xuất hàng, chọn sẵn loại Xuất bán hợp đồng và hợp đồng của bạn.', act: async (p) => { await mark(p.locator('.select2-selection').first(), 3000) } },
    { ch: C, cap: 'Đổi loại thành "Xuất sản xuất hợp đồng", đừng nhầm với "Xuất sản xuất"', say: 'Để xuất hàng con, bạn đổi loại thành Xuất sản xuất hợp đồng. Chú ý, đừng chọn nhầm Xuất sản xuất, đó là loại khác, không gắn với hợp đồng.', act: (p) => sel(p, 0, /^\s*Xuất sản xuất hợp đồng\s*$/) },
    { ch: C, cap: 'Bấm ô "Hợp đồng", chọn lại hợp đồng', say: 'Đổi loại xong, bạn bấm vào ô Hợp đồng để chọn lại. Danh sách hiện các hợp đồng còn hàng con để xuất.',
        act: async (p) => { await click(p, p.locator('input[placeholder^="Nhấn vào đây để chọn hợp đồng"]')); await sleep(2500); await mark(topModal(p).locator('tbody tr', { hasText: CODE }).first(), 3500) } },
    { ch: C, cap: 'Bấm vào dòng hợp đồng để chọn', say: 'Bấm vào dòng hợp đồng để chọn.', act: async (p) => { await click(p, topModal(p).locator('tbody tr', { hasText: CODE }).first().locator('td').nth(1)); await sleep(2000) } },
    { ch: C, cap: 'Chọn kho xuất. Cột "Tồn kho" hiện số hàng trong kho đó', say: 'Tiếp theo, chọn kho xuất. Ở đây mình chọn kho Liên Ninh.', act: (p) => sel(p, 1, /Liên Ninh/) },
    { ch: C, cap: 'Chọn hình thức vận chuyển', say: 'Rồi chọn hình thức vận chuyển.', act: (p) => sel(p, 2, /Nhân viên vận chuyển/) },
    { ch: C, cap: 'Bảng hàng hoá: chỉ tick được hàng con', say: 'Ở bảng hàng hoá, với loại này bạn chỉ tick được hàng con. Bảng cho biết số theo hợp đồng, đã yêu cầu, còn lại, và tồn kho.',
        act: async (p) => { await show(p, row(p, 'TORI-T43001')); await mark(row(p, 'TORI-T43001'), 3500); await mark(row(p, 'JONN-AE300100'), 3500) } },
    { ch: C, cap: 'Bỏ tick mặt hàng chưa xuất đợt này', say: 'Đợt này mình chưa xuất hàng con của bộ dụng cụ, nên bỏ tick hai dòng đó.', act: async (p) => { await untick(p, 'TORI-GJ-1003GJ-1103'); await untick(p, 'GROZ-MP21BF') } },
    { ch: C, cap: 'Đợt 1: 3 Mễ kê 3 tấn và 2 Thiết bị kiểm tra áp suất', say: 'Số lượng xuất, mình nhập ba mễ kê ba tấn, và hai thiết bị kiểm tra áp suất. Mình cố ý nhập lệch nhau, để lát nữa xem phần mềm tính số bộ thế nào.',
        act: async (p) => { await setQty(p, 'TORI-T43001', 3); await setQty(p, 'JONN-AE300100', 2) } },
    { ch: C, cap: '"Lưu nháp" giữ số lượng nhưng chưa gửi đi. "Lưu và gửi duyệt" là gửi ngay', say: 'Lưu nháp thì phiếu ở lại với bạn, chưa ai xử lý. Muốn kho làm ngay, bạn bấm Lưu và gửi duyệt.',
        act: async (p) => { await mark(p.locator('button', { hasText: /^\s*Lưu nháp\s*$/ }), 2500); await sleep(2500); await mark(p.locator('button', { hasText: /Lưu và gửi duyệt/ }), 3500) } },
    { ch: C, cap: 'Bấm "Lưu và gửi duyệt"', say: 'Bạn bấm Lưu và gửi duyệt. Phần mềm hỏi lại một lần trước khi gửi.',
        act: async (p) => { const b = p.locator('button', { hasText: /Lưu và gửi duyệt/ }); if (DRY) { await hover(p, b); return } await click(p, b); await topModal(p).locator('button', { hasText: /^\s*Xác nhận\s*$/ }).waitFor() } },
    { ch: C, cap: 'Bấm "Xác nhận": yêu cầu tới Kế toán kho, trạng thái Chờ duyệt', say: 'Bạn bấm Xác nhận. Hợp đồng này đủ mốc thời gian, nên yêu cầu đi thẳng tới kế toán kho, ở trạng thái Chờ duyệt.',
        act: async (p) => { if (DRY) return; const w = p.waitForResponse((r) => r.request().method() === 'POST' && /product-export-requests/.test(r.url()), { timeout: 60000 }); await click(p, topModal(p).locator('button', { hasText: /^\s*Xác nhận\s*$/ })); const r = await w; console.log('POST', r.status(), (await r.text()).slice(0, 400)); await sleep(3500); await p.waitForLoadState('networkidle').catch(() => {}); console.log('SAU GUI', p.url()); await p.screenshot({ path: __dirname + '/raw/p2-sau-gui.png' }) } },
]
run(DRY ? 'p2dry' : 'p2', prep, steps).catch((e) => { console.error(e); process.exit(1) })
