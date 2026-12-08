// Phần 8 — quản lý hàng đã xuất ở tab Xuất hàng (HĐ 7), ghi chú phụ lục, tóm tắt + câu kết. Chỉ xem.
const { run, sleep, mark, hover, click, tab, show, topModal, closeModal, gonHD } = require('./engine')
const S = require('./slides')
const C = '7. Quản lý hàng đã xuất ở tab Xuất hàng', D = '8. Hợp đồng có phụ lục', E = 'Tóm tắt'
const prep = async (p, B) => { await p.goto(`${B}/assign/contracts/7`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await gonHD(p); await tab(p, 'Xuất hàng').click(); await p.getByText('Các đợt xuất').first().waitFor(); await sleep(1500) }
const row = (p, c) => p.locator('.hdx tbody tr', { hasText: c }).first()
const the = (p, t) => p.locator('.hdx-kpi--btn', { hasText: t }).first()
const cot = (p, t) => p.locator('.hdx thead th', { hasText: t }).first()
const steps = [
    { ch: C, cap: 'Tab "Xuất hàng": xem hợp đồng đã giao tới đâu', say: 'Hàng ngày, bạn theo dõi hàng đã xuất ngay tại tab Xuất hàng của hợp đồng.', act: (p) => mark(tab(p, 'Xuất hàng'), 4000) },
    { ch: C, cap: 'Tiến độ xuất hàng tính theo giá trị đã hạch toán', say: 'Ô đầu tiên là tiến độ xuất hàng, tính theo giá trị đã hạch toán trên tổng giá trị hàng.', act: (p) => mark(p.locator('.hdx-kpi--prog'), 5500) },
    { ch: C, cap: 'Bấm thẻ trạng thái để lọc, bấm lần nữa để bỏ lọc', say: 'Bốn thẻ bên cạnh đếm số dòng theo trạng thái. Bấm Chưa yêu cầu để chỉ xem những mặt hàng bạn chưa lập phiếu. Bấm lần nữa để bỏ lọc.', act: async (p) => { await sleep(3000); await click(p, the(p, 'Chưa yêu cầu')); await sleep(5200); await click(p, the(p, 'Chưa yêu cầu')); await sleep(600) } },
    { ch: C, cap: 'Đã yêu cầu → Đã xuất kho → Đã hạch toán', say: 'Trong bảng, Đã yêu cầu là số bạn đã lập phiếu. Đã xuất kho là số hàng đã rời kho. Đã hạch toán là số đã ghi sổ.', act: async (p) => { for (const t of ['Đã yêu cầu', 'Đã xuất kho', 'Đã hạch toán']) { await mark(cot(p, t), 2600); await sleep(2700) } } },
    { ch: C, cap: '"Trả lại": hàng khách trả. "Còn lại": số còn được lập yêu cầu', say: 'Cột Trả lại là số khách đã trả. Cột Còn lại là số bạn còn được lập yêu cầu.', act: async (p) => { await mark(cot(p, 'Trả lại'), 2600); await sleep(2700); await mark(cot(p, 'Còn lại'), 3000) } },
    { ch: C, cap: 'Hàng cha lắp từ hàng con: xem "Đã lắp mấy bộ"', say: 'Với hàng cha, dòng chữ Đã lắp cho biết bao nhiêu bộ đã được lắp từ hàng con.', act: (p) => mark(row(p, 'TORI-T46001').locator('.hdx-tag'), 5000) },
    { ch: C, cap: 'Bấm vào con số để xem các phiếu tạo nên số đó', say: 'Muốn biết một con số đến từ phiếu nào, bạn bấm vào nó. Ví dụ, năm bộ mễ kê đã hạch toán gồm hai phiếu, hai bộ và ba bộ.', act: async (p) => { await click(p, row(p, 'TORI-T46001').locator('a.hdx-n').nth(2)); await topModal(p).locator('tbody tr').first().waitFor(); await sleep(1200); await p.screenshot({ path: __dirname + '/raw/p8-pop.png' }) } },
    { ch: C, cap: 'Bấm mã phiếu để mở phiếu', say: 'Bấm vào mã phiếu để mở phiếu đó.', act: (p) => mark(topModal(p).locator('tbody a').first(), 3000) },
    { ch: C, cap: '"Các đợt xuất": mỗi yêu cầu đang ở khâu nào', say: 'Kéo xuống dưới là Các đợt xuất. Mỗi yêu cầu của bạn là một đợt, có bốn khâu. Khâu nào xong thì hiện màu xanh. Nhìn vào đây là biết phiếu đang ở đâu.', act: async (p) => { await closeModal(p); await show(p, p.locator('.hdx-tl .hdx-ev').first()); await mark(p.locator('.hdx-tl .hdx-ev').first(), 8000); await p.waitForTimeout(800); await p.screenshot({ path: __dirname + '/raw/p8-dot.png' }) } },
    { ch: C, cap: 'Bấm nút tải lại để lấy số mới nhất', say: 'Đang mở sẵn màn này, bạn bấm nút tải lại để lấy số mới nhất.', act: async (p) => { const b = p.locator('button:has(i.ri-refresh-line), button:has(i.ri-restart-line), [title*="ải lại"]').filter({ visible: true }).first(); await hover(p, b); await mark(b, 3500); await sleep(1200); await b.click() } },
    { ch: D, cap: 'Phụ lục chỉ cộng, trừ hàng khi đã Có hiệu lực', say: 'Lưu ý khi hợp đồng có phụ lục. Phụ lục chỉ có tác dụng khi đã Có hiệu lực. Đang chờ duyệt thì chưa cộng, chưa trừ.', act: (p) => S.open(p, S.PHULUC) },
    { ch: D, cap: 'Phụ lục bổ sung: lập yêu cầu trên chính phụ lục', say: 'Phụ lục bổ sung là cộng thêm hàng. Số này không cộng vào hợp đồng gốc. Bạn mở phụ lục, và lập yêu cầu xuất hàng trên chính phụ lục đó. Tab Xuất hàng của hợp đồng gốc hiện thêm một nhóm Phụ lục bổ sung để bạn theo dõi chung.', act: (p) => S.on(p, 1) },
    { ch: D, cap: 'Phụ lục giảm: trừ vào số được xuất của hợp đồng gốc', say: 'Phụ lục giảm thì trừ thẳng vào số được xuất của hàng cha, hàng con giảm theo tỷ lệ. Phần đã yêu cầu hoặc đã xuất thì không giảm được.', act: (p) => S.on(p, 2) },
    { ch: D, cap: 'HĐ 10 cái, đã yêu cầu 4, bổ sung 5', say: 'Ví dụ, hợp đồng mười cái, đã yêu cầu bốn. Bổ sung năm cái, thì bạn còn xuất sáu cái trên hợp đồng gốc, và năm cái trên phụ lục.', act: (p) => S.on(p, 3) },
    { ch: D, cap: 'HĐ 10 cái, đã yêu cầu 4, giảm 3', say: 'Còn nếu giảm ba cái, số sau giảm là bảy, đã yêu cầu bốn, nên chỉ còn xuất ba cái.', act: (p) => S.on(p, 4) },
    { ch: E, cap: 'Lập yêu cầu → theo dõi ở tab Xuất hàng → nhập ngày mốc kịp thời', say: 'Tóm lại, xuất hàng con thì chọn Xuất sản xuất hợp đồng, xuất hàng cha có sẵn thì chọn Xuất bán hợp đồng, rồi theo dõi phiếu ở tab Xuất hàng.', act: (p) => S.open(p, S.CHUOI) },
    { ch: E, cap: 'Cảm ơn các bạn đã xem video!', say: 'Cảm ơn các bạn đã xem video!' },
]
run('p8', prep, steps).catch((e) => { console.error(e); process.exit(1) })
