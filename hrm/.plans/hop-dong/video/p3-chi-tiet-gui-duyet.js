// Phần 3 — Màn chi tiết hợp đồng nháp + Lịch sử + In + Gửi duyệt. Bước CUỐI bấm "Gửi duyệt" thật. DRY=1: không gửi.
const { run, sleep, mark, hover, click, btn, tab, topModal, closeModal, typeIn, show } = require('./engine')

const C3 = '3. Chi tiết & gửi duyệt'
const CODE = 'HD-HUONG-DAN-01'
const DRY = !!process.env.DRY

const prep = async (p, B) => {
    await p.goto(`${B}/assign/contracts`, { waitUntil: 'networkidle', timeout: 120000 })
    await p.getByText(CODE).first().waitFor({ timeout: 120000 })
    await sleep(1500)
}
const foot = (p, t) => p.locator('button', { hasText: new RegExp('^\\s*' + t + '\\s*$') }).last()
const goTab = async (p, t) => { const b = tab(p, t); await show(p, b); await click(p, b); await sleep(1200) }

const steps = [
    { ch: C3, cap: 'Hợp đồng vừa lưu nằm trong danh sách, trạng thái "Đang tạo"', say: 'Hợp đồng vừa lưu nháp đã có trong danh sách, ở trạng thái Đang tạo. Bạn bấm vào mã hợp đồng để mở chi tiết.',
        act: async (p) => {
            const c = p.getByText(CODE).first(); await hover(p, c); await mark(c.locator('xpath=ancestor::tr[1]'), 2500); await sleep(2500)
            await c.click(); await p.waitForURL(/contracts\/\d+$/, { timeout: 60000 }); await p.waitForLoadState('networkidle').catch(() => {}); await sleep(800)
        } },
    { ch: C3, cap: 'Màn chi tiết: mã hợp đồng tự sinh, trạng thái ở tiêu đề', say: 'Màn chi tiết hiện mã hợp đồng do hệ thống tự sinh và trạng thái ngay trên tiêu đề. Ngày kết thúc thực hiện được tính tự động.',
        act: async (p) => { await mark(p.locator('.ff', { hasText: 'Số hợp đồng' }).first(), 2500); await sleep(1500); await mark(p.locator('.ff', { hasText: 'Ngày kết thúc thực hiện' }).first(), 2500) } },
    { ch: C3, cap: 'Các tab xem lại nội dung đã nhập', say: 'Các tab ở dưới cho xem lại toàn bộ nội dung đã nhập: hàng hoá, thực hiện, giao hàng, điều khoản thanh toán, mẫu in và đính kèm.',
        act: async (p) => { await goTab(p, 'Giao hàng'); await sleep(1500); await goTab(p, 'Mẫu in'); await sleep(1500) } },
    { ch: C3, cap: 'Bấm "Lịch sử" để xem ai đã làm gì, lúc nào', say: 'Bấm nút Lịch sử để xem các lần thay đổi của hợp đồng.',
        act: async (p) => { await goTab(p, 'Chi tiết hợp đồng'); const b = p.locator('[title="Lịch sử hợp đồng"]').first(); await click(p, b); await sleep(1500) } },
    { ch: C3, say: 'Mỗi dòng ghi thời gian, việc đã làm và người thực hiện. Có bộ lọc để tìm nhanh theo loại thay đổi.',
        act: async (p) => { await mark(topModal(p).locator('.modal-body'), 4000) } },
    { ch: C3, cap: 'Bấm "Đóng" để quay lại', say: 'Bấm Đóng để quay lại.', act: async (p) => { await closeModal(p) } },
    { ch: C3, cap: 'Thanh nút: Gửi duyệt · Sửa · Hỗ trợ hạch toán · In · Xóa', say: 'Ở cuối màn là các nút thao tác. Khi hợp đồng còn Đang tạo, bạn có thể gửi duyệt, sửa, xem hỗ trợ hạch toán, in, hoặc xoá.',
        act: async (p) => { await mark(foot(p, 'Gửi duyệt').locator('xpath=..'), 4000) } },
    { ch: C3, cap: '"Sửa": mở lại form để chỉnh · "Xóa": chỉ xoá được khi còn Đang tạo', say: 'Nút Sửa mở lại form để chỉnh. Nút Xoá chỉ có khi hợp đồng còn đang tạo.',
        act: async (p) => { const s = foot(p, 'Sửa'); await hover(p, s); await mark(s, 2000); await sleep(1800); const x = foot(p, 'Xóa'); await hover(p, x); await mark(x, 2000) } },
    { ch: C3, cap: '"Hỗ trợ hạch toán": hiệu quả, cơ cấu giá trị và thưởng của hợp đồng', say: 'Nút Hỗ trợ hạch toán mở bảng tính hiệu quả hợp đồng, giá vốn, lãi và thưởng. Đây cũng là màn người duyệt dùng, mình sẽ xem ở phần duyệt.',
        act: async (p) => { const s = foot(p, 'Hỗ trợ hạch toán'); await hover(p, s); await mark(s, 3000) } },
    { ch: C3, cap: 'Bấm "In" ⇒ chọn chế độ in', say: 'Bấm In để in hợp đồng.',
        act: async (p) => { await click(p, foot(p, 'In')); await sleep(1500) } },
    { ch: C3, say: 'Bạn chọn chế độ in: hợp đồng, phụ lục hàng hoá mẫu một hoặc mẫu hai, hay biên bản giao nhận. Bảng hàng hoá in dạng tổng hợp hoặc chi tiết theo nhóm. Rồi bấm In.',
        act: async (p) => { await mark(topModal(p).locator('.modal-body'), 4500) } },
    { ch: C3, cap: 'Bấm "Đóng" để quay lại', say: 'Phần in mình xem ở cuối video. Giờ bấm Đóng.', act: async (p) => { await closeModal(p) } },
    { ch: C3, cap: 'Bấm "Gửi duyệt"', say: 'Kiểm tra xong, bạn bấm Gửi duyệt.',
        act: async (p) => { await click(p, foot(p, 'Gửi duyệt')); await sleep(1200) } },
    { ch: C3, cap: 'Nhập ghi chú cho người duyệt (không bắt buộc)', say: 'Popup Gửi duyệt hợp đồng hiện ra. Bạn có thể ghi chú cho người duyệt.',
        act: async (p) => { await typeIn(p, topModal(p).locator('textarea').first(), 'Nhờ anh chị duyệt giúp hợp đồng.') } },
    { ch: C3, cap: 'Bấm "Gửi duyệt" ⇒ hợp đồng chuyển "Chờ TP duyệt"', say: 'Bấm Gửi duyệt. Hợp đồng chuyển sang trạng thái chờ trưởng phòng duyệt, và trưởng phòng nhận được thông báo.',
        act: async (p) => {
            const b = topModal(p).locator('.modal-footer button', { hasText: /Gửi duyệt/ }).first()
            await hover(p, b)
            if (DRY) { await mark(b, 2000); return }
            await sleep(300)
            await b.click()
            await sleep(3000)
            await p.waitForLoadState('networkidle').catch(() => {})
            console.log('AFTER_SUBMIT_URL', p.url())
        } },
]

run(DRY ? 'p3dry' : 'p3', prep, steps).catch((e) => { console.error(e); process.exit(1) })
