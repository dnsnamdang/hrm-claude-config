// Chụp ảnh SRS + HDSD "Bảng cân đối phát sinh công nợ nhân viên" trên DEV (dev-hrm), trình duyệt headless riêng.
// Khuôn: cong-no-khach-hang/docs/bang-can-doi/capture.js. Màn CHỈ ĐỌC: chỉ bấm Tìm kiếm, Xuất Excel (file để trong hdsd_shots/), mở xem trước
// bản In (KHÔNG in), mở rồi ĐÓNG cửa sổ Cài đặt bộ lọc (KHÔNG bấm Lưu), mở Sổ chi tiết từ link mã nhân viên. Không bấm Lưu / Xoá / Duyệt.
// Màn không nhận bộ lọc qua đường dẫn ⇒ đặt bộ lọc bằng "bộ lọc đã nhớ" của chính màn (localStorage của trình duyệt headless này,
// như người dùng vừa lọc xong trong 10 phút) rồi mở màn — không ghi gì lên máy chủ.
// "Cài đặt bộ lọc" đã lưu của tài khoản dev bị chặn đọc TRÊN TRÌNH DUYỆT (route) để màn hiện đủ ô như mặc định.
// Đăng nhập: tự đăng nhập (BRIEF_DOT5: openDev hay bị "navigation interrupted"), lưu phiên vào .dev_state.json (xoá khi xong).
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
const fs = require('fs');
const path = require('path');
const PW_DEV = 'D:/CompanyProject/hrm/hrm-claude-config/hrm/.plans/gop-db/phieu-theo-form-quoc-gia/pw_dev.js';
const { chromium } = require('C:/Users/Legion/AppData/Local/nvm/v24.6.0/node_modules/@playwright/mcp/node_modules/playwright');
const SRC = fs.readFileSync(PW_DEV, 'utf8');
const DEV = /const DEV = '([^']+)'/.exec(SRC)[1];
const EMAIL = /const EMAIL = '([^']+)'/.exec(SRC)[1];
const PASS = /const PASS = '([^']+)'/.exec(SRC)[1];

const CFG = {
    route: '/finance/employee-debt-balances',
    lsKey: 'employee_debt_balances',
    rail: 'Kế toán công nợ',
    group: 'Nhân viên',
    item: 'Bảng cân đối phát sinh công nợ nhân viên',
    ph: 'Tìm theo mã hoặc tên nhân viên',
    // Dò ở bước probe; đặt qua biến môi trường để khỏi sửa file: ACC=<id> KW=<từ khoá>
    main: { account_id: Number(process.env.ACC || 0), date_from: '2026-01-01', date_to: '2026-10-31', type_report: 1 },
    kw: process.env.KW || '',
    probe: (process.env.PROBE || '').split(',').filter(Boolean).map(Number),
};
const SHOTS = path.join(__dirname, 'hdsd_shots');
const ICONS = path.join(SHOTS, 'icons');
fs.mkdirSync(ICONS, { recursive: true });
const ONLY = process.argv.slice(2);
const LOG = path.join(SHOTS, '_log.txt');
const log = (...a) => {
    const s = a.join(' ');
    console.log(s);
    fs.appendFileSync(LOG, s + '\n');
};

async function openSafe() {
    const stateFile = path.join(__dirname, '.dev_state.json');
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        viewport: { width: 1920, height: 1080 },
        deviceScaleFactor: 2,
        acceptDownloads: true,
        storageState: fs.existsSync(stateFile) ? stateFile : undefined,
    });
    const page = await ctx.newPage();
    await page.goto(DEV + '/login').catch(() => {});
    // Đã có phiên: trang /login tự chuyển đi; chưa có: hiện ô mật khẩu
    for (let i = 0; i < 60; i++) {
        await page.waitForTimeout(1000);
        if (!page.url().includes('/login')) break;
        if (await page.locator('input[type=password]').first().isVisible().catch(() => false)) break;
    }
    if (page.url().includes('/login')) {
        await page.locator('input[type=password]').first().waitFor({ timeout: 60000 });
        await page.fill('#emailaddress, input[type=email], input[name=email]', EMAIL);
        await page.fill('#password, input[type=password]', PASS);
        await page.keyboard.press('Enter');
        await page.waitForURL((u) => !String(u).includes('/login'), { timeout: 60000 });
        await page.waitForLoadState('networkidle').catch(() => {});
        await ctx.storageState({ path: stateFile });
    }
    return { browser, ctx, page };
}

const away = async (page) => {
    await page.mouse.move(1900, 1060);
    await page.waitForTimeout(600);
};
const shot = async (page, name) => {
    await away(page);
    await page.screenshot({ path: path.join(SHOTS, name + '.png') });
};
const shotEl = async (page, loc, name) => {
    await away(page);
    await loc.screenshot({ path: path.join(SHOTS, name + '.png') });
};
const shotM = async (page, name) => shotEl(page, page.locator('.modal.show:visible .modal-content').last(), name);
const icon = async (loc, name) => {
    await loc.first().scrollIntoViewIfNeeded().catch(() => {});
    await loc.first().screenshot({ path: path.join(ICONS, name + '.png') });
};
const clipIcon = async (page, loc, name, pad = 0, maxX = null) => {
    const b = await loc.first().boundingBox();
    const x = b.x - pad;
    const y = b.y - pad;
    let w = b.width + 2 * pad;
    const h = b.height + 2 * pad;
    if (maxX !== null && x + w > maxX) w = maxX - x;
    await page.screenshot({ path: path.join(ICONS, name + '.png'), clip: { x, y, width: w, height: h } });
};
const esc = (s) => s.replace(/[/]/g, '\\/');
const ff = (page, label) =>
    page.locator('.ff').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + esc(label) + '\\s*\\*?\\s*$') }) });

async function go(page) {
    await page.goto(DEV + CFG.route);
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(2500);
}
/** Mở màn với bộ lọc đã nhớ (như người dùng vừa lọc trong 10 phút) */
async function goWith(page, filter) {
    await page.goto(DEV + '/');
    await page.waitForLoadState('domcontentloaded').catch(() => {});
    await page.evaluate(([k, f]) => {
        const base = { keyword: '', company_id: null, department_id: null, part_id: null, employee_id: null, account_id: null,
            date_range: null, date_from: '', date_to: '', currency_id: null, type_report: 1, filter_money_by: null, money_from: '', money_to: '' };
        localStorage.setItem(k, JSON.stringify({ filter: Object.assign(base, f), filterCollapsed: false, timestamp: Date.now() }));
    }, [CFG.lsKey, filter]);
    const t = Date.now();
    await page.goto(DEV + CFG.route);
    return t;
}
async function waitRows(page) {
    const t = Date.now();
    await page.locator('tbody tr.summary-row').first().waitFor({ timeout: 120000 });
    await page.waitForLoadState('networkidle').catch(() => {});
    const ms = Date.now() - t;
    await page.waitForTimeout(3000);
    return ms;
}
async function loadMain(page, extra) {
    const t = await goWith(page, Object.assign({}, CFG.main, extra || {}));
    await waitRows(page);
    return Date.now() - t;
}
const rowsText = (page) =>
    page.locator('tbody tr').evaluateAll((trs) => trs.slice(0, 25).map((tr) => [...tr.children].map((td) => td.innerText.trim()).join(' | ')));
const footer = async (page) => JSON.stringify(await page.locator('.tp-small-text').allInnerTexts());

const steps = {
    async menu(page) {
        await page.setViewportSize({ width: 1440, height: 900 });
        await go(page);
        await page.mouse.move(40, 300);
        await page.waitForTimeout(1200);
        await clipIcon(page, page.locator('a.logo').first(), 'menu_phanhe', 12, 218);
        const cat = page.locator('a.cat', { hasText: new RegExp('^\\s*' + CFG.rail + '\\s*$') }).first();
        await clipIcon(page, cat, 'menu_nhom', 0, 218);
        await cat.click();
        await page.waitForTimeout(1500);
        const grp = page.getByText(CFG.group, { exact: true });
        for (let i = 0; i < (await grp.count()); i++) {
            const b = await grp.nth(i).boundingBox();
            if (b && b.x > 200) {
                await grp.nth(i).click();
                await page.waitForTimeout(1200);
                await page.mouse.move(40, 300);
                await page.waitForTimeout(600);
                await clipIcon(page, grp.nth(i).locator('xpath=..'), 'menu_nhomcon', 2);
                break;
            }
        }
        await page.screenshot({ path: path.join(SHOTS, '00_menu.png') });
        const item = page.getByText(CFG.item, { exact: true });
        for (let i = 0; i < (await item.count()); i++) {
            const b = await item.nth(i).boundingBox();
            if (b && b.x > 230) {
                await clipIcon(page, item.nth(i).locator('xpath=..'), 'menu_muc', 2);
                break;
            }
        }
        log('Mục có chữ công nợ:', JSON.stringify(await page.locator('a, span').filter({ hasText: /công nợ/i }).allInnerTexts()));
        await page.setViewportSize({ width: 1920, height: 1080 });
    },
    async empty(page) {
        await go(page);
        await shot(page, '01_empty');
        log('Ô lọc:', JSON.stringify(await page.locator('.ff__text').allInnerTexts()));
        log('Bảng rỗng:', JSON.stringify(await rowsText(page)));
        await icon(page.locator(`input[placeholder="${CFG.ph}"]`).locator('xpath=..'), 'o_timnhanh');
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        await icon(page.locator('button', { hasText: 'Cài đặt bộ lọc' }), 'btn_caidatboloc');
        await icon(page.locator('button', { hasText: /tìm kiếm nâng cao/i }), 'btn_timkiemnangcao');
        await icon(page.locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        const fields = [
            ['Công ty', 'o_congty'], ['Phòng ban', 'o_phongban'], ['Bộ phận', 'o_bophan'], ['Nhân viên', 'o_nhanvien'],
            ['Tài khoản', 'o_taikhoan'], ['Thời gian', 'o_thoigian'], ['Loại tiền', 'o_loaitien'], ['Mẫu', 'o_mau'],
            ['Chỉ tiêu', 'o_chitieu'], ['Số tiền', 'o_sotien'],
        ];
        for (const [lb, nm] of fields) {
            if (await ff(page, lb).count()) await icon(ff(page, lb), nm);
            else log('Không thấy ô', lb);
        }
        const ti = page.locator('.ri-information-line').first();
        await ti.hover().catch(() => {});
        await page.waitForTimeout(900);
        log('Tip tiêu đề:', JSON.stringify(await page.locator('.popover, .tooltip').allInnerTexts()));
        await page.screenshot({ path: path.join(SHOTS, '01b_title_tip.png'), clip: { x: 0, y: 0, width: 1400, height: 320 } });
        await away(page);
        await page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }).first().click();
        await page.waitForTimeout(1200);
        await shot(page, '02_required');
        const errs = await page.locator('.ff').evaluateAll((xs) => xs.map((x) => x.innerText.trim()).filter((t) => /Vui lòng/.test(t)));
        log('Lỗi bắt buộc:', JSON.stringify(errs));
        await page.locator('button', { hasText: 'Xuất Excel' }).first().click();
        await page.waitForTimeout(800);
        log('Toast thiếu điều kiện:', JSON.stringify(await page.locator('.toasted').allInnerTexts()));
        await shot(page, '02b_toast');
        await page.locator('button', { hasText: 'Cài đặt bộ lọc' }).first().click();
        await page.waitForTimeout(1200);
        await shotM(page, '13_filter_setting');
        log('Cài đặt bộ lọc:', JSON.stringify(await page.locator('.modal.show:visible .modal-content').last().innerText()));
        await page.locator('.modal.show:visible button', { hasText: 'Đóng' }).last().click();
        // Ô Chỉ tiêu: các lựa chọn
        const ct = ff(page, 'Chỉ tiêu');
        if (await ct.count()) {
            await ct.locator('.select2-selection, .multiselect, select, .vs__dropdown-toggle').first().click().catch(() => {});
            await page.waitForTimeout(800);
            log('Lựa chọn Chỉ tiêu:', JSON.stringify(await page.locator('.select2-results__option, .multiselect__option, li[role=option]').allInnerTexts()));
            await page.keyboard.press('Escape');
        }
    },
    async probe(page) {
        // Dò dữ liệu: đọc danh sách tài khoản / loại tiền / chỉ tiêu (meta), rồi thử từng tài khoản trong PROBE
        const metaP = page.waitForResponse((r) => r.url().includes('employee-debt-balances/meta'), { timeout: 60000 }).catch(() => null);
        await go(page);
        const mr = await metaP;
        if (mr) {
            const j = await mr.json().catch(() => ({}));
            const d = j.data || {};
            log('Tài khoản:', JSON.stringify(d.accounts));
            log('Loại tiền:', JSON.stringify(d.currencies));
            log('Chỉ tiêu:', JSON.stringify(d.filter_money_by));
            log('Quyền:', JSON.stringify(d.permissions), 'can_view_detail', d.can_view_detail);
        }
        for (const acc of CFG.probe) {
            const t = await goWith(page, Object.assign({}, CFG.main, { account_id: acc }));
            await page.locator('tbody tr.summary-row, tbody td:has-text("Không có dữ liệu")').first().waitFor({ timeout: 120000 }).catch(() => {});
            await page.waitForTimeout(2500);
            log('TK', acc, 'tải', Date.now() - t, 'ms; chân bảng', await footer(page));
            log('  ', JSON.stringify((await rowsText(page)).slice(0, 6)));
        }
    },
    async report(page) {
        const ms = await loadMain(page);
        log('Thời gian tải (TK', CFG.main.account_id, ', 01/01-31/10/2026, VNĐ, không lọc thêm):', ms, 'ms');
        await shot(page, '03_report');
        await shotEl(page, page.locator('section.tp-card').last(), '03b_table');
        log('Chân bảng:', await footer(page));
        log('Giá trị ô:', JSON.stringify(await page.locator('.ff').evaluateAll((xs) => xs.map((x) => x.innerText.replace(/\s+/g, ' ').trim()))));
        log('Tiêu đề bảng:', JSON.stringify(await page.locator('thead').innerText()));
        fs.writeFileSync(path.join(SHOTS, '_report_rows.txt'), (await rowsText(page)).join('\n'));
        log('href mã dòng 1:', await page.locator('tbody tr:not(.summary-row) td:nth-child(2) a').first().getAttribute('href').catch(() => 'không có link'));
        await page.locator('.page-link[aria-label="Go to last page"]').first().click().catch((e) => log('không bấm trang cuối', e.message));
        await page.waitForTimeout(1500);
        await page.locator('tbody td', { hasText: 'Đang tải dữ liệu' }).first().waitFor({ state: 'hidden', timeout: 120000 }).catch(() => {});
        await page.waitForTimeout(1500);
        log('Chân bảng trang cuối:', await footer(page));
        fs.writeFileSync(path.join(SHOTS, '_report_last.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '04_last_page');
    },
    async keyword(page) {
        await loadMain(page);
        await page.locator(`input[placeholder="${CFG.ph}"]`).fill(CFG.kw);
        await page.keyboard.press('Enter');
        await page.waitForTimeout(1500);
        await waitRows(page);
        log('Chân bảng tìm', CFG.kw, await footer(page));
        fs.writeFileSync(path.join(SHOTS, '_kw_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '05_keyword');
    },
    async currency(page) {
        // Ô Loại tiền: xem các lựa chọn (mở rồi đóng), Mẫu: xem các lựa chọn
        await go(page);
        for (const lb of ['Loại tiền', 'Mẫu']) {
            const box = ff(page, lb);
            await box.locator('.select2-selection').first().click({ timeout: 8000 }).catch((e) => log('không bấm ô', lb, e.message.split('\n')[0]));
            await page.waitForTimeout(900);
            log('Lựa chọn', lb, JSON.stringify(await page.locator('.select2-results__option, .vs__dropdown-option, .multiselect__option, li[role=option]').allInnerTexts()));
            if (lb === 'Loại tiền') await shot(page, '09_currency');
            await page.keyboard.press('Escape');
            await page.mouse.click(1800, 1000);
            await page.waitForTimeout(500);
        }
    },
    async mau(page) {
        // Đổi Mẫu sang Ngoại tệ trên màn (KHÔNG bấm Tìm kiếm) rồi In / Xuất Excel: bản in, file theo Mẫu nào?
        await loadMain(page);
        await ff(page, 'Mẫu').locator('.select2-selection').first().click({ timeout: 8000 });
        await page.waitForTimeout(800);
        await page.locator('.select2-results__option', { hasText: 'Ngoại tệ' }).first().click();
        await page.waitForTimeout(2500);
        log('Sau khi đổi Mẫu, tiêu đề bảng:', JSON.stringify(await page.locator('thead').innerText()));
        await shot(page, '15_mau_doi');
        await page.locator('button', { hasText: /^\s*In\s*$/ }).first().click();
        await page.locator('.modal.show:visible iframe').first().waitFor({ timeout: 90000 }).catch(() => {});
        await page.waitForTimeout(5000);
        const fr = page.frames().find((f) => f !== page.mainFrame() && f.url() !== 'about:blank') || page.frames()[page.frames().length - 1];
        const txt = await fr.locator('body').innerText().catch(() => '');
        log('Bản in sau đổi Mẫu (500 ký tự đầu):', JSON.stringify(txt.slice(0, 500)));
        await shotM(page, '15b_mau_in');
        await page.keyboard.press('Escape');
        await page.waitForTimeout(800);
        const [dl] = await Promise.all([
            page.waitForEvent('download', { timeout: 240000 }),
            page.locator('button', { hasText: 'Xuất Excel' }).first().click(),
        ]);
        const out = path.join(SHOTS, '_mau_' + dl.suggestedFilename());
        await dl.saveAs(out);
        log('Excel sau đổi Mẫu:', out);
    },
    async chitieu(page) {
        // Chỉ tiêu 5 = Dư nợ cuối kỳ, từ MONEY (mặc định 10 triệu)
        await loadMain(page, { filter_money_by: 5, money_from: process.env.MONEY || '10,000,000' });
        log('Chỉ tiêu Dư nợ cuối kỳ >=', process.env.MONEY || '10,000,000', await footer(page));
        fs.writeFileSync(path.join(SHOTS, '_ct_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '10_chitieu');
    },
    async foreign(page) {
        const ms = await loadMain(page, { type_report: 2 });
        log('Thời gian tải Ngoại tệ:', ms);
        log('Chân bảng Ngoại tệ:', await footer(page));
        log('Tiêu đề bảng NT:', JSON.stringify(await page.locator('thead').innerText()));
        fs.writeFileSync(path.join(SHOTS, '_fx_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '06_foreign');
    },
    async usd(page) {
        await loadMain(page, { type_report: 2, currency_id: 2 });
        log('Loại tiền USD + Mẫu Ngoại tệ:', await footer(page));
        fs.writeFileSync(path.join(SHOTS, '_usd_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '06b_usd');
    },
    async drill(page) {
        await loadMain(page, CFG.kw ? { keyword: CFG.kw } : {});
        const a = page.locator('tbody tr:not(.summary-row) td:nth-child(2) a').first();
        log('Dòng 1:', JSON.stringify(await page.locator('tbody tr:not(.summary-row)').first().innerText()));
        const [p2] = await Promise.all([page.context().waitForEvent('page'), a.click()]);
        await p2.waitForLoadState('networkidle').catch(() => {});
        await p2.locator('tbody tr.summary-row').first().waitFor({ timeout: 120000 }).catch(() => {});
        await p2.waitForTimeout(3000);
        await p2.mouse.move(1900, 1060);
        log('Sổ chi tiết mở từ link:', p2.url());
        log('Sổ chi tiết 4 dòng đầu:', JSON.stringify(await p2.locator('tbody tr').evaluateAll((trs) => trs.slice(0, 4).map((tr) => tr.innerText.replace(/\s+/g, ' ')))));
        await p2.screenshot({ path: path.join(SHOTS, '14_drill.png') });
        await p2.close();
    },
    async exportx(page) {
        await loadMain(page);
        const [dl] = await Promise.all([
            page.waitForEvent('download', { timeout: 240000 }),
            page.locator('button', { hasText: 'Xuất Excel' }).first().click(),
        ]);
        const out = path.join(SHOTS, dl.suggestedFilename());
        await dl.saveAs(out);
        await page.waitForTimeout(500);
        log('Excel:', out, 'toast', JSON.stringify(await page.locator('.toasted').allInnerTexts()));
        await page.screenshot({ path: path.join(SHOTS, '07_export.png') });
    },
    async print(page) {
        await loadMain(page);
        await page.locator('button', { hasText: /^\s*In\s*$/ }).first().click();
        await page.waitForTimeout(1500);
        await page.locator('.modal.show:visible iframe, .modal.show:visible .report-print-notice').first().waitFor({ timeout: 90000 }).catch(() => {});
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(4000);
        await shotM(page, '08_print');
        log('Tiêu đề cửa sổ in:', JSON.stringify(await page.locator('.modal.show:visible .modal-title, .modal.show:visible h5').allInnerTexts()));
        await page.keyboard.press('Escape');
    },
};

(async () => {
    const { browser, page } = await openSafe();
    await page.context().route('**/human/filter-customizations/detail*', (route) =>
        route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ message: 'ok', data: null }) }));
    await page.setViewportSize({ width: 1920, height: 1080 });
    try {
        for (const [name, fn] of Object.entries(steps)) {
            if (ONLY.length && !ONLY.includes(name)) continue;
            log('== bước', name);
            try {
                await fn(page);
            } catch (e) {
                log('LỖI bước', name, e.message.split('\n')[0]);
                await page.screenshot({ path: path.join(SHOTS, '_err_' + name + '.png') });
            }
        }
    } finally {
        await browser.close();
    }
})().catch((e) => {
    console.error(e);
    process.exit(1);
});
