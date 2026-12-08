// Phần 4c — KD xem tab Xuất hàng khi phiếu đã xuất khỏi kho, chưa hạch toán (chỉ xem)
const { run, sleep, mark, tab, show, gonHD } = require('./engine')
const C = '3. Phiếu đi đâu sau khi gửi'
const prep = async (p, B) => { await p.goto(`${B}/assign/contracts/7`, { waitUntil: 'networkidle', timeout: 120000 }); await p.locator('button', { hasText: /^\s*Yêu cầu xuất hàng\s*$/ }).last().waitFor(); await gonHD(p); await tab(p, 'Xuất hàng').click(); await p.getByText('Các đợt xuất').first().waitFor(); await sleep(1500) }
const steps = [
    { ch: C, cap: 'Tab Xuất hàng: phiếu đã tới khâu "Đã xuất khỏi kho"', say: 'Nếu lúc này bạn xem lại tab Xuất hàng, phiếu đã tới khâu Đã xuất khỏi kho.',
        act: async (p) => { await p.mouse.wheel(0, 700); await sleep(700); const l = p.getByText('Đã xuất khỏi kho').last(); await mark(l.locator('xpath=..'), 5000) } },
    { ch: C, cap: 'Chờ Kế toán kho lập Phiếu xuất hàng thì cột số liệu mới cập nhật', say: 'Hai cột Đã xuất kho và Đã hạch toán trên bảng vẫn là không. Hai cột này có số khi kế toán kho làm xong phiếu xuất hàng.',
        act: async (p) => { await p.mouse.wheel(0, -900); await sleep(700); for (const c of ['Đã xuất kho', 'Đã hạch toán']) await mark(p.locator('th', { hasText: c }).first(), 5000) } },
]
run('p4c', prep, steps).catch((e) => { console.error(e); process.exit(1) })
