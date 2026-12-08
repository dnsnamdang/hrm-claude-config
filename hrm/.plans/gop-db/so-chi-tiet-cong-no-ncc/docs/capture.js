// Chụp ảnh SRS + HDSD "Sổ chi tiết công nợ phải trả nhà cung cấp" trên DEV (dev-hrm), trình duyệt headless riêng.
// Khuôn: cong-no-khach-hang/docs/so-chi-tiet/capture.js (đã duyệt).
// Màn CHỈ ĐỌC: chỉ bấm Tìm kiếm, Xuất Excel (file để trong thư mục này), mở xem trước bản In (KHÔNG in), mở rồi ĐÓNG
// cửa sổ Cài đặt bộ lọc (KHÔNG bấm Lưu). Không bấm Lưu / Xoá / Duyệt bất kỳ phiếu nào.
// - Chặn đọc "Cài đặt bộ lọc" đã lưu của tài khoản dev TRÊN TRÌNH DUYỆT (route) để màn hiện đủ ô mặc định — không ghi gì lên máy chủ.
// - Màn không nhận bộ lọc qua đường dẫn ⇒ nạp bộ lọc bằng cách ghi "bộ lọc đã nhớ" (10 phút) vào bộ nhớ trình duyệt trước khi mở
//   màn — đúng cơ chế màn tự khôi phục bộ lọc khi người dùng quay lại trong 10 phút.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
const fs = require('fs');
const path = require('path');
const { open, DEV } = require('D:/CompanyProject/hrm/hrm-claude-config/hrm/.plans/gop-db/danh-muc-kho/docs/_capture_login.js');

const CFG = {
    route: '/finance/supplier-debt-details',
    rail: 'Kế toán công nợ',
    group: 'Nhà cung cấp',
    item: 'Sổ chi tiết công nợ phải trả nhà cung cấp',
    stateKey: 'supplier_debt_details',
    // Dò dữ liệu dev 08/12/2026: TK 331 (id 258), NCC id 28169 (15TPHPDO-149 VẬN TẢI DUYÊN HẢI) có 31 bút toán VNĐ 01/01–30/11/2026
    q: { account_id: 258, supplier_id: 28169, supplier_option: { id: 28169, text: '15TPHPDO-149 - CÔNG TY TNHH VẬN TẢI DUYÊN HẢI' }, date_from: '2026-01-01', date_to: '2026-11-30', type_report: 1 },
    // NCC có bút toán USD trên TK 331: GYSCN (id 23466) 15 bút toán
    qFx: { account_id: 258, supplier_id: 23466, supplier_option: { id: 23466, text: 'GYSCN - GYS TRADING SHANGHAI CO., LTD' }, date_from: '2026-01-01', date_to: '2026-11-30', type_report: 2 },
};
const DEFAULT = {
    keyword: '', company_id: null, account_id: null, supplier_id: null, supplier_option: null, date_range: null, date_from: '', date_to: '',
    account_ref_id: null, contract_code: '', invoice: '', employee_id: null, type_report: 1, money_from: '', money_to: '',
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

/** Mở màn; `filt` = bộ lọc nạp sẵn (ghi vào "bộ lọc đã nhớ" của màn), null = màn trống */
async function go(page, filt) {
    if (!page.url().startsWith(DEV)) {
        await page.goto(DEV + '/');
        await page.waitForLoadState('networkidle').catch(() => {});
    }
    await page.evaluate(
        ([key, f]) => {
            if (f) localStorage.setItem(key, JSON.stringify({ filter: f, filterCollapsed: false, timestamp: Date.now() }));
            else localStorage.removeItem(key);
        },
        [CFG.stateKey, filt ? { ...DEFAULT, ...filt } : null]
    );
    await page.goto(DEV + CFG.route);
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(2500);
}
async function waitRows(page) {
    const t = Date.now();
    await page.locator('tbody tr.summary-row').first().waitFor({ timeout: 90000 });
    await page.waitForLoadState('networkidle').catch(() => {});
    const ms = Date.now() - t;
    await page.waitForTimeout(3000);
    return ms;
}
async function loadMain(page, q) {
    await go(page, q || CFG.q);
    return waitRows(page);
}
const rowsText = (page) =>
    page.locator('tbody tr').evaluateAll((trs) => trs.slice(0, 120).map((tr) => [...tr.children].map((td) => td.innerText.trim()).join(' | ')));

const steps = {
    async menu(page) {
        await page.setViewportSize({ width: 1440, height: 900 });
        await go(page, null);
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
                await clipIcon(page, grp.nth(i).locator('xpath=..'), 'menu_nhomcon', 2);
                await grp.nth(i).click();
                await page.waitForTimeout(1200);
                break;
            }
        }
        log('Mục trong nhóm Nhà cung cấp:', JSON.stringify(await page.locator('text=' + CFG.group).locator('xpath=../..').first().innerText().catch(() => '')));
        await page.screenshot({ path: path.join(SHOTS, '00_menu.png') });
        const item = page.getByText(CFG.item, { exact: true });
        for (let i = 0; i < (await item.count()); i++) {
            const b = await item.nth(i).boundingBox();
            if (b && b.x > 230) {
                await clipIcon(page, item.nth(i).locator('xpath=..'), 'menu_muc', 2);
                break;
            }
        }
        await page.setViewportSize({ width: 1920, height: 1080 });
    },
    async empty(page) {
        await go(page, null);
        await shot(page, '01_empty');
        log('Ô lọc:', JSON.stringify(await page.locator('.ff__text').allInnerTexts()));
        await icon(page.locator('input[placeholder="Tìm theo số chứng từ hoặc số hợp đồng"]').locator('xpath=..'), 'o_timnhanh');
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        await icon(page.locator('button', { hasText: 'Cài đặt bộ lọc' }), 'btn_caidatboloc');
        await icon(page.locator('button', { hasText: /tìm kiếm nâng cao/i }), 'btn_timkiemnangcao');
        await icon(page.locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        const fields = [
            ['Công ty', 'o_congty'], ['Tài khoản', 'o_taikhoan'], ['Nhà cung cấp', 'o_ncc'], ['Thời gian', 'o_thoigian'],
            ['Tài khoản đối ứng', 'o_tkdoiung'], ['Đơn hàng/Hợp đồng', 'o_hopdong'], ['Số chứng từ', 'o_sochungtu'], ['Nhân viên', 'o_nhanvien'],
            ['Loại tiền', 'o_loaitien'], ['Số tiền từ', 'o_sotientu'], ['Số tiền đến', 'o_sotienden'],
        ];
        for (const [lb, nm] of fields) {
            if (await ff(page, lb).count()) await icon(ff(page, lb), nm);
            else log('Không thấy ô', lb);
        }
        const ti = page.locator('.ri-information-line').first();
        await ti.hover().catch(() => {});
        await page.waitForTimeout(900);
        log('Tip tiêu đề:', JSON.stringify(await page.locator('.popover, .tooltip').allInnerTexts()));
        await page.screenshot({ path: path.join(SHOTS, '01b_title_tip.png'), clip: { x: 0, y: 0, width: 1200, height: 300 } });
        await away(page);
        await page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }).first().click();
        await page.waitForTimeout(1200);
        await shot(page, '02_required');
        const errs = await page.locator('.ff').evaluateAll((xs) => xs.map((x) => x.innerText.trim()).filter((t) => /Vui lòng/.test(t)));
        log('Lỗi bắt buộc:', JSON.stringify(errs));
        log('Bảng khi thiếu:', JSON.stringify(await page.locator('tbody').innerText()));
        await page.locator('button', { hasText: 'Xuất Excel' }).first().click();
        await page.waitForTimeout(800);
        log('Toast thiếu điều kiện:', JSON.stringify(await page.locator('.toasted').allInnerTexts()));
        await shot(page, '02b_toast');
        await page.locator('button', { hasText: 'Cài đặt bộ lọc' }).first().click();
        await page.waitForTimeout(1200);
        log('Cài đặt bộ lọc:', JSON.stringify(await page.locator('.modal.show:visible .modal-content').last().innerText()));
        await shotM(page, '13_filter_setting');
        await page.locator('.modal.show:visible button', { hasText: 'Đóng' }).last().click();
    },
    async supplier(page) {
        await go(page, null);
        const box = ff(page, 'Nhà cung cấp');
        await box.locator('.select2-selection, .select2, input').first().click();
        await page.waitForTimeout(800);
        log('Gợi ý khi chưa gõ:', JSON.stringify(await page.locator('.select2-results').allInnerTexts()));
        await page.keyboard.type('VẬN TẢI', { delay: 60 });
        await page.waitForTimeout(3500);
        log('Gợi ý "VẬN TẢI":', JSON.stringify(await page.locator('.select2-results').allInnerTexts()));
        const b = await box.boundingBox();
        await page.screenshot({ path: path.join(SHOTS, '09_supplier_search.png'), clip: { x: Math.max(0, b.x - 10), y: Math.max(0, b.y - 10), width: 760, height: 520 } });
        await page.keyboard.press('Escape');
    },
    async report(page) {
        const ms = await loadMain(page);
        log('Thời gian tải (NCC 15TPHPDO-149, 01/01-30/11/2026, nạp bộ lọc đã nhớ):', ms, 'ms');
        await shot(page, '03_report');
        await shotEl(page, page.locator('section.tp-card').last(), '03b_table');
        log('Chân bảng:', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()));
        log('Giá trị ô:', JSON.stringify(await page.locator('.ff').evaluateAll((xs) => xs.map((x) => x.innerText.replace(/\s+/g, ' ').trim()))));
        log('Tiêu đề cột:', JSON.stringify(await page.locator('thead').innerText()));
        fs.writeFileSync(path.join(SHOTS, '_report_rows.txt'), (await rowsText(page)).join('\n'));
        await page.locator('.page-link[aria-label="Go to last page"]').first().click().catch((e) => log('không bấm trang cuối', e.message));
        await page.waitForTimeout(3000);
        log('Chân bảng trang cuối:', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()));
        fs.writeFileSync(path.join(SHOTS, '_report_last.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '04_last_page');
    },
    async zoom(page) {
        await loadMain(page);
        await away(page);
        const tb = await page.locator('table.report-table').boundingBox();
        const r = await page.locator('tbody tr').nth(7).boundingBox();
        await page.screenshot({ path: path.join(SHOTS, '12_read_zoom_full.png'), clip: { x: tb.x, y: tb.y, width: Math.min(tb.width, 1880 - tb.x), height: r.y - tb.y } });
        log('Mốc cột (x tương đối, ảnh 2x):', JSON.stringify(await page.locator('thead tr').first().locator('th').evaluateAll((ths, x0) => ths.map((t) => [t.innerText.trim(), Math.round((t.getBoundingClientRect().left - x0) * 2), Math.round((t.getBoundingClientRect().right - x0) * 2)]), tb.x)));
    },
    async keyword(page) {
        await loadMain(page);
        await page.locator('input[placeholder="Tìm theo số chứng từ hoặc số hợp đồng"]').fill('THCPNK');
        await page.keyboard.press('Enter');
        await page.waitForTimeout(1500);
        await waitRows(page);
        log('Chân bảng tìm THCPNK', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()));
        fs.writeFileSync(path.join(SHOTS, '_kw_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '05_keyword');
    },
    async contract(page) {
        // Đơn hàng/Hợp đồng khớp CHÍNH XÁC: đủ mã ra dòng, một phần mã ra rỗng (chỉ lấy số liệu cho testcase, không đưa ảnh vào tài liệu)
        for (const code of ['BESITA 0626 HP', 'BESITA']) {
            await loadMain(page, { ...CFG.q, contract_code: code });
            log('Hợp đồng "' + code + '":', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()), JSON.stringify((await rowsText(page)).slice(0, 6)));
        }
        await loadMain(page, { ...CFG.q, money_from: '5000000' });
        log('Số tiền từ 5,000,000:', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()), JSON.stringify((await rowsText(page)).slice(0, 8)));
        await loadMain(page, { ...CFG.q, date_from: '2026-09-01', date_to: '2026-09-30' });
        log('Kỳ tháng 9:', JSON.stringify(await page.locator('.tp-small-text').allInnerTexts()), JSON.stringify((await rowsText(page)).slice(0, 14)));
        await loadMain(page, { ...CFG.q, date_from: '2026-11-01', date_to: '2026-11-30' });
        log('Kỳ tháng 11 (không phát sinh):', JSON.stringify((await rowsText(page)).slice(0, 5)));
    },
    async foreign(page) {
        const ms = await loadMain(page, CFG.qFx);
        log('Thời gian tải Ngoại tệ:', ms);
        log('Tiêu đề cột Ngoại tệ:', JSON.stringify(await page.locator('thead').innerText()));
        fs.writeFileSync(path.join(SHOTS, '_fx_rows.txt'), (await rowsText(page)).join('\n'));
        await shot(page, '06_foreign');
    },
    async exportx(page) {
        await loadMain(page);
        const [dl] = await Promise.all([
            page.waitForEvent('download', { timeout: 120000 }),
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
        await page.locator('.modal.show:visible iframe, .modal.show:visible .report-print-notice').first().waitFor({ timeout: 60000 }).catch(() => {});
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3500);
        await shotM(page, '08_print');
        log('Tiêu đề cửa sổ in:', JSON.stringify(await page.locator('.modal.show:visible .modal-title, .modal.show:visible h5').allInnerTexts()));
        await page.keyboard.press('Escape');
    },
    async reverse(page) {
        await go(page, null);
        const a = page.locator('input[placeholder="Từ ngày"]').first();
        await a.click();
        await a.fill('30/11/2026');
        await a.press('Enter');
        await page.waitForTimeout(500);
        const b = page.locator('input[placeholder="Đến ngày"]').first();
        await b.click();
        await b.fill('01/01/2026');
        await b.press('Enter');
        await page.waitForTimeout(500);
        await page.mouse.click(1880, 900);
        log('Gõ ngày ngược chiều -> giá trị ô:', JSON.stringify(await page.locator('input.mx-input').evaluateAll((xs) => xs.map((x) => x.value))));
        await shot(page, '11_reverse');
    },
};

(async () => {
    const { browser, page } = await open(__dirname);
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
        await page.evaluate((k) => localStorage.removeItem(k), CFG.stateKey).catch(() => {});
        await browser.close();
    }
})().catch((e) => {
    console.error(e);
    process.exit(1);
});
