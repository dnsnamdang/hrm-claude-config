// Phần 4 — Trưởng phòng duyệt: menu Phê Duyệt → Danh sách HĐ chờ duyệt → màn Duyệt hợp đồng → Duyệt. Bước CUỐI duyệt thật. DRY=1: không duyệt.
const { run, sleep, mark, hover, click, topModal, closeModal, typeIn, show } = require('./engine')

const C4 = '4. Duyệt hợp đồng'
const CODE = 'HD-HUONG-DAN-01'
const DRY = !!process.env.DRY

const prep = async (p, B) => {
    await p.goto(`${B}/sale/dashboard`, { waitUntil: 'networkidle', timeout: 120000 })
    await sleep(2500)
}
const foot = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).last()
const sideHover = async (p) => { await p.mouse.move(400, 500, { steps: 6 }); await sleep(300); await p.mouse.move(30, 437, { steps: 14 }); await sleep(1200) }

const steps = [
    { ch: C4, cap: 'Người duyệt nhận thông báo, vào menu "Phê Duyệt"', say: 'Tiếp theo là phần duyệt. Khi có hợp đồng gửi duyệt, trưởng phòng nhận được thông báo. Để xem các hợp đồng đang chờ mình duyệt, bạn rê chuột vào menu bên trái, bấm Phê duyệt.',
        act: async (p) => { await sideHover(p); await click(p, p.locator('span', { hasText: /^Phê Duyệt$/ }).first()); await sleep(1000) } },
    { ch: C4, cap: 'Chọn "HĐ Dự án" → "Danh sách HĐ chờ duyệt"', say: 'Chọn nhóm HĐ Dự án, rồi bấm Danh sách hợp đồng chờ duyệt.',
        act: async (p) => {
            await click(p, p.locator('a,div,span', { hasText: /^\s*HĐ Dự án\s*\d*\s*$/ }).last()); await sleep(1200)
            const l = p.getByText(/^\s*Danh sách HĐ chờ duyệt\s*$/).first(); await hover(p, l); await mark(l, 1800); await sleep(1500)
            await l.click(); await p.waitForURL(/contracts\/pending-approval/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(800)
            await p.mouse.move(800, 600, { steps: 8 })
        } },
    { ch: C4, cap: 'Chỉ hiện hợp đồng đang chờ đúng bước duyệt của bạn', say: 'Màn này chỉ hiện những hợp đồng đang chờ đúng bước duyệt của bạn, có bộ lọc và các nút giống màn danh sách.',
        act: async (p) => { await mark(p.locator('table').first(), 3500) } },
    { ch: C4, cap: 'Bấm nút "Duyệt" ở cột Hành động', say: 'Ở cột Hành động của hợp đồng cần duyệt, bạn bấm nút Duyệt.',
        act: async (p) => {
            await p.evaluate(() => { let el = document.querySelector('table'); while (el && el.scrollWidth <= el.clientWidth + 2) el = el.parentElement; if (el) el.scrollTo({ left: 5000, behavior: 'smooth' }) })
            await sleep(1000)
            const row = p.locator('table tbody tr', { hasText: CODE }).first()
            const b = row.locator('[title="Duyệt"]').first()
            await hover(p, b); await mark(b, 1800); await sleep(1800)
            await b.click(); await p.waitForURL(/support-accounting/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(1500)
            await p.mouse.move(700, 500, { steps: 8 })
        } },
    { ch: C4, cap: 'Màn "Duyệt hợp đồng" — tab "Hỗ trợ hạch toán"', say: 'Màn Duyệt hợp đồng mở ra. Tab Hỗ trợ hạch toán cho biết hiệu quả thực hiện hợp đồng so với mức tối thiểu, và cơ cấu giá trị gồm giá vốn, chi phí và lãi.',
        act: async (p) => { await mark(p.getByText('Hiệu quả thực hiện hợp đồng').first().locator('xpath=ancestor::*[3]'), 4000) } },
    { ch: C4, cap: 'Dự toán thực hiện hợp đồng · thưởng theo phòng thực hiện', say: 'Bên dưới là bảng dự toán thực hiện hợp đồng, và bảng thưởng theo phòng thực hiện. Người duyệt có thể chọn nguồn vốn và điều chỉnh các ô đang mở để nhập.',
        act: async (p) => { await mark(p.getByText('DỰ TOÁN THỰC HIỆN HỢP ĐỒNG').first().locator('xpath=ancestor::table[1]'), 3000); await sleep(2500); await mark(p.getByText(/^Phòng thực hiện:/).first().locator('xpath=ancestor::table[1]'), 3000) } },
    { ch: C4, cap: 'Tab "Bản in hợp đồng": xem lời văn hợp đồng theo từng trang', say: 'Tab Bản in hợp đồng cho xem trước hợp đồng theo từng trang, phóng to thu nhỏ, và in ngay tại đây.',
        act: async (p) => { await click(p, p.locator('button', { hasText: 'Bản in hợp đồng' }).first()); await sleep(3500) } },
    { ch: C4, cap: 'Tab "Phân tích lãi lỗ"', say: 'Tab Phân tích lãi lỗ tổng hợp doanh thu, chi phí và lợi nhuận của hợp đồng.',
        act: async (p) => { await click(p, p.locator('button', { hasText: 'Phân tích lãi lỗ' }).first()); await sleep(3000) } },
    { ch: C4, cap: 'Khung bên phải: giá trị, người lập, tuyến duyệt', say: 'Khung bên phải tóm tắt giá trị hợp đồng, thời gian chờ, người lập, và tuyến duyệt: lập hợp đồng, trưởng phòng, ban giám đốc khi cần chuyển duyệt, rồi khách hàng ký.',
        act: async (p) => { await click(p, p.locator('button', { hasText: 'Hỗ trợ hạch toán' }).first()); await sleep(800); await mark(p.getByText('Tuyến duyệt').first().locator('xpath=ancestor::*[2]'), 4000) } },
    { ch: C4, cap: 'Bấm "Lịch sử duyệt"', say: 'Bấm Lịch sử duyệt để xem các lần gửi duyệt, duyệt và ghi chú kèm theo.',
        act: async (p) => { await click(p, p.locator('button', { hasText: /Lịch sử duyệt/ }).first()); await sleep(1500) } },
    { ch: C4, cap: 'Bấm "Đóng" để quay lại', say: 'Xem xong bấm Đóng.',
        act: async (p) => { const x = p.locator('[title="Đóng"], [aria-label="Đóng"]').last(); await click(p, x); await sleep(800) } },
    { ch: C4, cap: 'Thanh nút: Duyệt · Chuyển duyệt BGĐ · Từ chối', say: 'Cuối màn có ba nút. Duyệt để duyệt hợp đồng. Chuyển duyệt BGĐ khi hợp đồng cần ban giám đốc duyệt, ví dụ thưởng khác quy chế. Từ chối để trả hợp đồng về cho người lập.',
        act: async (p) => { await mark(foot(p, 'Duyệt').locator('xpath=..'), 4500) } },
    { ch: C4, cap: '"Từ chối": bắt buộc nhập lý do', say: 'Khi bấm Từ chối, bạn phải nhập lý do. Người lập sửa xong có thể gửi duyệt lại.',
        act: async (p) => { await click(p, foot(p, 'Từ chối')); await sleep(1200); await mark(topModal(p).locator('textarea').first(), 2500) } },
    { ch: C4, cap: 'Bấm "Hủy" để quay lại', say: 'Ở đây mình bấm Hủy.', act: async (p) => { await closeModal(p) } },
    { ch: C4, cap: 'Bấm "Duyệt", nhập ghi chú nếu cần', say: 'Hợp đồng đạt yêu cầu, mình bấm Duyệt, và nhập ghi chú nếu cần.',
        act: async (p) => { await click(p, foot(p, 'Duyệt')); await sleep(1200); await typeIn(p, topModal(p).locator('textarea').first(), 'Đồng ý.') } },
    { ch: C4, cap: 'Bấm "Duyệt" ⇒ hợp đồng chuyển "Chờ KH ký"', say: 'Bấm Duyệt để xác nhận. Hợp đồng không cần pháp chế hay ban giám đốc nên chuyển thẳng sang chờ khách hàng ký, và người lập nhận được thông báo.',
        act: async (p) => {
            const b = topModal(p).locator('.modal-footer button', { hasText: /^\s*Duyệt\s*$/ }).first()
            await hover(p, b)
            if (DRY) { await mark(b, 2000); return }
            await sleep(300)
            await b.click()
            await sleep(3000)
            await p.waitForLoadState('networkidle').catch(() => {})
            console.log('AFTER_APPROVE_URL', p.url())
        } },
]

run(DRY ? 'p4dry' : 'p4', prep, steps).catch((e) => { console.error(e); process.exit(1) })
