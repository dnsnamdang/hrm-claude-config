// Phần 5b — kết quả đợt 1: phần mềm tự xuất 2 bộ hàng cha + bảng giải thích (chỉ xem)
const { run, sleep, mark, hover, click, tab, topModal, closeModal, gonHD } = require('./engine')
const S = require('./slides')
const C = '4. Tự xuất hàng cha khi đủ hàng con'
const prep = async (p, B) => { await p.goto(`${B}/assign/contracts/7`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await gonHD(p); await tab(p, 'Xuất hàng').click(); await p.getByText('Các đợt xuất').first().waitFor(); await sleep(1500) }
const row = (p, c) => p.locator('.hdx tbody tr', { hasText: c }).first()
const steps = [
    { ch: C, cap: 'Hàng con: đã hạch toán 3 và 2', say: 'Kế toán kho làm xong, bạn xem lại tab Xuất hàng. Hàng con đã hạch toán ba mễ kê ba tấn, và hai thiết bị kiểm tra áp suất.', act: async (p) => { await mark(row(p, 'TORI-T43001'), 6000); await mark(row(p, 'JONN-AE300100'), 6000) } },
    { ch: C, cap: 'Hàng cha: "Đã lắp 2/5 bộ", phần mềm tự xuất bán 2 bộ', say: 'Nhìn lên hàng cha, có dòng chữ Đã lắp hai trên năm bộ. Phần mềm đã tự xuất bán hai bộ, dù bạn không lập phiếu nào cho hàng cha.', act: async (p) => { await mark(row(p, 'TORI-T46001').locator('.hdx-tag'), 7000); await sleep(3500); await mark(row(p, 'TORI-T46001'), 4500) } },
    { ch: C, cap: 'Bấm con số để xem phiếu tự động', say: 'Bấm vào số hai ở cột Đã hạch toán, bạn thấy phiếu xuất hàng do phần mềm tự tạo.', act: async (p) => { await click(p, row(p, 'TORI-T46001').locator('a.hdx-n').nth(2)); await topModal(p).waitFor(); await sleep(2500); await p.screenshot({ path: __dirname + '/raw/p5b-pop.png' }) } },
    { ch: C, cap: 'Vì sao là 2 bộ?', say: 'Vì sao lại là hai bộ? Mình đóng cửa sổ này và xem cách phần mềm tính.', act: async (p) => { await closeModal(p); await sleep(1200); await S.open(p, S.TUXUAT) } },
    { ch: C, cap: 'Đợt 1: 3 và 2 ⇒ đủ 2 bộ, dư 1 Mễ kê 3 tấn', say: 'Mỗi bộ cần một mễ kê ba tấn và một thiết bị. Đợt một xuất ba và hai, nên chỉ đủ hai bộ. Một mễ kê còn dư nằm chờ đợt sau, không mất đi.', act: (p) => S.on(p, 1) },
    { ch: C, cap: 'Đợt 2: cộng dồn đủ 5 và 5 ⇒ tự xuất 3 bộ còn lại', say: 'Đợt hai, bạn xuất thêm hai mễ kê và ba thiết bị. Phần mềm cộng dồn cả hai đợt, đủ năm bộ, trừ hai bộ đã xuất, nên tự xuất nốt ba bộ.', act: (p) => S.on(p, 2) },
    { ch: C, cap: 'Hạch toán 1: xuất hàng con', say: 'Về hạch toán, khi phiếu xuất hàng con hoàn tất, phần mềm ghi Nợ một năm bốn một, Có một năm sáu một. Lúc này chưa có doanh thu.', act: (p) => S.on(p, 3) },
    { ch: C, cap: 'Hạch toán 2: nhập hàng cha', say: 'Với các bộ đã đủ, phần mềm nhập hàng cha, ghi Nợ một năm năm, Có một năm bốn một.', act: (p) => S.on(p, 4) },
    { ch: C, cap: 'Hạch toán 3: xuất bán hàng cha, ghi doanh thu và công nợ', say: 'Rồi xuất bán hàng cha, ghi Nợ sáu ba hai, Có một năm năm, kèm doanh thu và công nợ của khách.', act: (p) => S.on(p, 5) },
    { ch: C, cap: 'Cả chuỗi chạy cùng một lần với phiếu hàng con', say: 'Cả ba bước chạy cùng lúc, ngay khi phiếu hàng con hoàn tất. Vì vậy, bạn đừng lập thêm yêu cầu xuất bán cho những bộ lắp từ hàng con.', act: (p) => S.on(p, 3, 4, 5) },
]
run('p5b', prep, steps).catch((e) => { console.error(e); process.exit(1) })
