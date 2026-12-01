// Phần 1 — Giới thiệu + vào menu + màn Danh sách hợp đồng (CHỈ XEM, quay lại bao nhiêu lần cũng được)
const { run, sleep, mark, hover, click, btn, topModal, closeModal, typeIn, show } = require('./engine')

const C0 = 'Giới thiệu'
const C1 = '1. Danh sách hợp đồng'

const prep = async (p, B) => {
    await p.goto(`${B}/`, { waitUntil: 'networkidle', timeout: 120000 })
    await p.getByText(/^\s*Bán hàng\s*$/i).first().waitFor({ timeout: 120000 })
    await sleep(1500)
}

const sideHover = async (p) => {
    await p.mouse.move(400, 500, { steps: 6 })
    await sleep(300)
    await p.mouse.move(30, 259, { steps: 14 })
    await sleep(1200)
}
const toolbar = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).first()
const QUICK = 'input[placeholder^="Tìm theo mã hợp đồng"]'

const steps = [
    { ch: C0, cap: 'Hướng dẫn sử dụng Phần mềm quản trị ERP TPE', say: 'Xin chào. Các bạn đang xem video hướng dẫn sử dụng Phần mềm quản trị ERP TPE.' },
    { ch: C0, cap: 'Hợp đồng bán hàng: danh sách · lập hợp đồng · gửi duyệt · duyệt · khách hàng ký · in · lịch sử',
        say: 'Video này hướng dẫn quản lý hợp đồng bán hàng, gồm xem danh sách, lập hợp đồng từ báo giá, gửi duyệt, duyệt, xác nhận khách hàng đã ký, in hợp đồng và xem lịch sử.' },
    { ch: C0, cap: 'Từ trang chủ, bấm "Bán hàng" ở khối Kinh doanh – Tài chính', say: 'Từ trang chủ, bạn bấm vào mục Bán hàng, ở khối Kinh doanh, Tài chính.',
        act: async (p) => { const q = p.getByText(/^\s*Bán hàng\s*$/i).first(); await hover(p, q); await mark(q, 3500) } },
    { ch: C0, cap: 'Rê chuột vào thanh menu bên trái, bấm nhóm "Bán hàng"', say: 'Hệ thống mở phân hệ Bán hàng. Bạn rê chuột vào thanh menu bên trái, rồi bấm vào nhóm Bán hàng.',
        act: async (p) => {
            await click(p, p.getByText(/^\s*Bán hàng\s*$/i).first())
            await p.waitForURL(/sale\/dashboard/, { timeout: 60000 })
            await p.waitForLoadState('networkidle').catch(() => {})
            await sleep(1500)
            await sideHover(p)
            const g = p.locator('span', { hasText: /^Bán hàng$/ }).first()
            await click(p, g)
            await sleep(800)
        } },
    { ch: C0, cap: 'Chọn "Hợp đồng bán hàng" → "Hợp đồng (dự án TKT)"', say: 'Trong bảng chức năng, bạn chọn Hợp đồng bán hàng, rồi bấm vào Hợp đồng, dự án TKT.',
        act: async (p) => {
            await click(p, p.locator('a,div,span', { hasText: /^\s*Hợp đồng bán hàng\s*\d*\s*$/ }).last())
            await sleep(1200)
            const l = p.getByText(/^\s*Hợp đồng \(dự án TKT\)\s*$/).first()
            await hover(p, l)
            await mark(l, 2000)
            await sleep(1600)
            await l.click()
            await p.waitForURL(/assign\/contracts/, { timeout: 60000 })
            await p.waitForLoadState('networkidle').catch(() => {})
            await sleep(1000)
            await p.mouse.move(800, 600, { steps: 10 })
        } },
    { ch: C1, cap: 'Màn "Danh sách hợp đồng": bộ lọc ở trên, bảng hợp đồng ở dưới', say: 'Đây là màn Danh sách hợp đồng. Phía trên là bộ lọc, phía dưới là bảng các hợp đồng bạn được xem.',
        act: async (p) => { await mark(p.locator('table').first(), 3500) } },
    { ch: C1, cap: 'Ô tìm nhanh: mã hợp đồng, số hợp đồng, mã báo giá, mã / tên khách hàng, MST',
        say: 'Muốn tìm nhanh, bạn gõ vào ô này mã hợp đồng, số hợp đồng, mã báo giá, mã hoặc tên khách hàng, hay mã số thuế.',
        act: async (p) => { const q = p.locator(QUICK); await mark(q, 3000); await typeIn(p, q, 'BG-2026') } },
    { ch: C1, cap: 'Bấm "Tìm kiếm" để lọc · "Làm mới" để xoá điều kiện', say: 'Sau đó bấm Tìm kiếm để lọc. Bấm Làm mới để xoá hết điều kiện lọc và tải lại danh sách.',
        act: async (p) => {
            await click(p, p.locator('button.v2-btn--primary', { hasText: /Tìm kiếm/ }).first())
            await sleep(1500)
            const r = toolbar(p, 'Làm mới'); await hover(p, r); await mark(r, 2000); await sleep(1500); await r.click()
        } },
    { ch: C1, cap: 'Bấm "Tìm kiếm nâng cao" để mở thêm các ô lọc', say: 'Muốn lọc chi tiết hơn, bạn bấm Tìm kiếm nâng cao.',
        act: async (p) => { await click(p, toolbar(p, 'Tìm kiếm nâng cao')); await sleep(1000) } },
    { ch: C1, cap: 'Lọc theo công ty, phòng ban, người tạo, khách hàng, trạng thái, ngày ký, ngày hiệu lực, giá trị hợp đồng…',
        say: 'Các ô lọc hiện ra, gồm công ty, phòng ban, người tạo, khách hàng, trạng thái, nhóm ngành, bảng giá, người duyệt, hàng hoá, giá trị hợp đồng, và các mốc ngày như ngày ký, ngày hiệu lực, ngày hết hạn.',
        act: async (p) => { await mark(p.locator('.ff, .v2-filter-field').filter({ hasText: 'Trạng thái' }).first(), 2500); await sleep(2500); await mark(p.locator('.ff, .v2-filter-field').filter({ hasText: 'Ngày ký' }).first(), 2500) } },
    { ch: C1, cap: 'Bấm "Ẩn tìm kiếm nâng cao" để thu gọn', say: 'Lọc xong, bạn bấm Ẩn tìm kiếm nâng cao để thu gọn lại.',
        act: async (p) => { await click(p, toolbar(p, 'Ẩn tìm kiếm nâng cao')); await sleep(800) } },
    { ch: C1, cap: '"Cài đặt bộ lọc": chọn ô lọc muốn hiển thị và thứ tự', say: 'Nút Cài đặt bộ lọc cho bạn chọn những ô lọc nào được hiển thị.',
        act: async (p) => { await click(p, toolbar(p, 'Cài đặt bộ lọc')); await sleep(1200) } },
    { ch: C1, say: 'Bạn tích chọn trường muốn hiện, kéo để đổi thứ tự, rồi bấm Lưu. Cài đặt được nhớ riêng cho từng màn hình. Bấm Khôi phục mặc định để quay về như ban đầu.',
        act: async (p) => { await mark(topModal(p).locator('.modal-body'), 4000) } },
    { ch: C1, cap: 'Bấm "Đóng" để quay lại', say: 'Ở đây mình bấm Đóng để quay lại.', act: async (p) => { await closeModal(p) } },
    { ch: C1, cap: 'Bảng hợp đồng: mã, báo giá, khách hàng, ngày ký, hiệu lực, giá trị, trạng thái…',
        say: 'Bảng hợp đồng cho biết mã hợp đồng, mã báo giá, khách hàng, ngày ký, ngày hiệu lực, giá trị hợp đồng, người tạo và trạng thái.',
        act: async (p) => { await mark(p.locator('table thead').first(), 4000) } },
    { ch: C1, cap: 'Bấm vào mã hợp đồng để mở màn chi tiết', say: 'Bấm vào mã hợp đồng để mở màn chi tiết của hợp đồng đó.',
        act: async (p) => { const c = p.locator('table tbody tr td').nth(1).locator('a, span, button').first(); await hover(p, c); await mark(c, 3000) } },
    { ch: C1, cap: 'Cột "Hành động": hỗ trợ hạch toán · in hợp đồng · lịch sử', say: 'Kéo bảng sang phải là cột Trạng thái và cột Hành động, với các nút xem hỗ trợ hạch toán, in hợp đồng và xem lịch sử.',
        act: async (p) => {
            await p.evaluate(() => { const w = [...document.querySelectorAll('table')][0].closest('.table-responsive, .v2-table-wrapper, [class*=scroll], div'); let el = document.querySelector('table'); while (el && el.scrollWidth <= el.clientWidth + 2) el = el.parentElement; if (el) el.scrollTo({ left: 5000, behavior: 'smooth' }) })
            await sleep(1200)
            const a = p.locator('table tbody tr').first().locator('td').last()
            await hover(p, a); await mark(a, 3500)
        } },
    { ch: C1, cap: '"Cấu hình cột hiển thị": chọn cột và thứ tự cột', say: 'Nút có biểu tượng cột ở góc phải giúp bạn chọn cột hiển thị trên bảng.',
        act: async (p) => {
            await p.evaluate(() => { let el = document.querySelector('table'); while (el && el.scrollWidth <= el.clientWidth + 2) el = el.parentElement; if (el) el.scrollTo({ left: 0, behavior: 'smooth' }) })
            await click(p, p.locator('[title="Cấu hình cột hiển thị"]').first()); await sleep(1000)
        } },
    { ch: C1, say: 'Tích chọn cột cần hiện, kéo biểu tượng ba gạch để đổi thứ tự, có nút Chọn tất cả và Bỏ chọn hết, rồi bấm Lưu.',
        act: async (p) => { await mark(topModal(p).locator('.modal-body'), 4000) } },
    { ch: C1, cap: 'Bấm "Đóng" để quay lại', say: 'Mình bấm Đóng để quay lại.', act: async (p) => { await closeModal(p) } },
    { ch: C1, cap: '"Xuất Excel": tải danh sách đang lọc ra file Excel', say: 'Nút Xuất Excel tải danh sách đang lọc về máy dưới dạng file Excel.',
        act: async (p) => { const x = toolbar(p, 'Xuất Excel'); await hover(p, x); await mark(x, 3000) } },
    { ch: C1, cap: 'Phân trang: chọn số dòng mỗi trang, chuyển trang', say: 'Cuối bảng là phân trang. Bạn chọn số dòng mỗi trang và bấm chuyển trang.',
        act: async (p) => { const g = p.locator('select').last(); await hover(p, g); await mark(g, 3000); await sleep(1500); await mark(p.locator('ul.pagination, .pagination').last(), 2500) } },
    { ch: C1, cap: 'Bấm "Tạo hợp đồng" để lập hợp đồng mới', say: 'Để lập hợp đồng mới, bạn bấm nút Tạo hợp đồng. Mình sẽ hướng dẫn ở phần tiếp theo.',
        act: async (p) => { const t = toolbar(p, 'Tạo hợp đồng'); await hover(p, t); await mark(t, 3500) } },
]

run('p1', prep, steps).catch((e) => { console.error(e); process.exit(1) })
