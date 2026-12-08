// Phần 1 — Giới thiệu, vào HĐ, điều kiện xuất, cấp duyệt, đường đi của phiếu (CHỈ XEM)
const { run, sleep, mark, hover, click, tab, show, typeIn } = require('./engine')
const S = require('./slides')
const C0 = 'Giới thiệu', C1 = '1. Điều kiện xuất hàng'
const prep = async (p, B) => { await p.goto(`${B}/`, { waitUntil: 'networkidle', timeout: 120000 }); await p.getByText(/^\s*Bán hàng\s*$/i).first().waitFor({ timeout: 120000 }); await sleep(1500) }
const steps = [
    { ch: C0, cap: 'Hướng dẫn sử dụng Phần mềm quản trị ERP TPE', say: 'Xin chào. Các bạn đang xem video hướng dẫn sử dụng Phần mềm quản trị ERP TPE.' },
    { ch: C0, cap: 'Xuất hàng từ hợp đồng bán: dành cho kinh doanh lập hợp đồng', say: 'Video này dành cho kinh doanh đã lập hợp đồng và cần xuất hàng cho khách. Bạn sẽ biết khi nào được xuất, cách gửi yêu cầu, phiếu đi qua những ai, và cách theo dõi hàng đã xuất.' },
    { ch: C0, cap: 'Từ trang chủ, bấm "Bán hàng"', say: 'Từ trang chủ, bạn bấm vào mục Bán hàng.', act: async (p) => { const q = p.getByText(/^\s*Bán hàng\s*$/i).first(); await hover(p, q); await mark(q, 2500) } },
    { ch: C0, cap: 'Menu trái → "Hợp đồng bán hàng" → "Hợp đồng (dự án TKT)"', say: 'Rê chuột vào menu bên trái, bấm Hợp đồng bán hàng, rồi chọn Hợp đồng, dự án TKT.',
        act: async (p) => {
            await click(p, p.getByText(/^\s*Bán hàng\s*$/i).first()); await p.waitForURL(/sale\/dashboard/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(1200)
            await p.mouse.move(400, 500, { steps: 6 }); await p.mouse.move(30, 259, { steps: 14 }); await sleep(1200)
            await click(p, p.locator('span', { hasText: /^\s*Hợp đồng bán hàng\s*$/ }).first()); await sleep(1200)
            const l = p.getByText(/^\s*Hợp đồng \(dự án TKT\)\s*$/).first(); await hover(p, l); await mark(l, 1500); await sleep(1200); await l.click()
            await p.waitForURL(/assign\/contracts/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await p.locator('tbody tr', { hasText: 'BG-2026-00503' }).first().waitFor(); await p.mouse.move(800, 780, { steps: 10 })
        } },
    { ch: C0, cap: 'Bấm mã hợp đồng cần xuất hàng', say: 'Bạn tìm hợp đồng cần xuất hàng, rồi bấm vào mã để mở chi tiết.',
        act: async (p) => { const c = p.locator('tbody tr', { hasText: 'BG-2026-00503' }).first().locator('td').nth(1).locator('a,button,.v2-cell-link,[role=button]').first(); await hover(p, c); await mark(c.locator('xpath=ancestor::tr[1]'), 2200); await sleep(2200); await c.click(); await p.waitForURL(/contracts\/\d+/, { timeout: 60000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await sleep(800) } },
    { ch: C1, cap: 'Hợp đồng "Có hiệu lực" ⇒ có nút "Yêu cầu xuất hàng"', say: 'Hợp đồng này đang Có hiệu lực, nên cuối màn hình có nút Yêu cầu xuất hàng.',
        act: async (p) => { await mark(p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last(), 4000) } },
    { ch: C1, cap: 'Ba điều kiện để lập Yêu cầu xuất hàng', say: 'Nút này chỉ hiện khi đủ ba điều kiện. Một là hợp đồng Có hiệu lực, hoặc Đang thực hiện.', act: async (p) => { await S.open(p, S.DIEUKIEN); await S.on(p, 1) } },
    { ch: C1, say: 'Hai là bạn chính là người lập hợp đồng.', act: (p) => S.on(p, 2) },
    { ch: C1, say: 'Ba là hợp đồng còn hàng chưa yêu cầu xuất. Lưu ý, phiếu bạn lưu nháp cũng đã giữ số lượng.', act: (p) => S.on(p, 3) },
    { ch: C1, cap: 'Đủ mốc thời gian: gửi thẳng Kế toán kho', say: 'Về cấp duyệt. Nếu hợp đồng đã đủ mốc thời gian thực hiện, yêu cầu của bạn đi thẳng tới kế toán kho.', act: (p) => S.on(p, 4) },
    { ch: C1, cap: 'Thiếu ngày mốc: Trưởng phòng → Ban giám đốc → Kế toán kho', say: 'Nếu chưa nhập ngày mốc, ví dụ ngày khách bàn giao mặt bằng, thì yêu cầu phải qua trưởng phòng, rồi ban giám đốc, sau đó mới tới kế toán kho.', act: (p) => S.on(p, 5) },
    { ch: C1, cap: 'Công nợ, giá trị: xét khi duyệt hợp đồng', say: 'Còn công nợ và giá trị thì xét từ lúc duyệt hợp đồng. Hợp đồng phải lên ban giám đốc nếu giá trị vượt mức trưởng phòng được duyệt, doanh số vượt trội quá hạn mức, hoặc bán dưới giá net.', act: async (p) => { await S.open(p, S.BGD); await S.on(p, 1) } },
    { ch: C1, say: 'Hoặc khi công nợ của khách, hay công nợ của nhân viên lập hợp đồng, vượt hạn mức, hoặc khách thuộc nhóm không ràng buộc phân chia thị trường.', act: (p) => S.on(p, 2) },
    { ch: C1, say: 'Hoặc khi có thay đổi so với quy chế, có chi phí dự phòng, hay phòng quy định phải chuyển ban giám đốc.', act: (p) => S.on(p, 3) },
    { ch: C1, cap: 'Đường đi của phiếu sau khi bạn gửi', say: 'Vậy gửi xong, phiếu của bạn đi đâu? Bạn chỉ lập Yêu cầu xuất hàng.', act: async (p) => { await S.open(p, S.CHUOI); await S.on(p, 1) } },
    { ch: C1, say: 'Kế toán kho nhận yêu cầu, rồi lập Đề nghị xuất kho.', act: (p) => S.on(p, 2) },
    { ch: C1, say: 'Thủ kho lấy hàng, và lập Phiếu xuất kho. Lúc này hàng rời kho.', act: (p) => S.on(p, 3) },
    { ch: C1, say: 'Cuối cùng, kế toán kho lập và duyệt Phiếu xuất hàng để ghi sổ.', act: (p) => S.on(p, 4) },
    { ch: C1, say: 'Nếu kế toán kho không duyệt, yêu cầu quay về trạng thái Đang tạo, kèm lý do. Bạn sửa lại rồi gửi lần nữa.', act: (p) => S.on(p, 5) },
]
run('p1', prep, steps).catch((e) => { console.error(e); process.exit(1) })
