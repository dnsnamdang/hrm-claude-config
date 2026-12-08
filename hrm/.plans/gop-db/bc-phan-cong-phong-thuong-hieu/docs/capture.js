// Chụp ảnh SRS + HDSD "BC phân công phòng phụ trách thương hiệu - hãng SX" trên DEV (dev-hrm), headless riêng.
// Màn CHỈ ĐỌC: chỉ đổi ô lọc, bấm Tìm kiếm, mở popup danh sách / lịch sử / cấu hình cột / cài đặt bộ lọc rồi ĐÓNG (không
// bấm Lưu), mở xem trước bản In (không in), Xuất Excel (file để trong hdsd_shots/). Không ghi gì lên máy chủ.
// Dev 08/12/2026: chỉ công ty "CÔNG TY CỔ PHẦN CÔNG NGHỆ THIẾT BỊ TÂN PHÁT" có phân công (9 thương hiệu, 12 cặp).
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]   — xong XOÁ .dev_state.json
const fs = require('fs');
const path = require('path');
const { open, DEV } = require('./_open_dev.js');

const ROUTE = '/purchase/reports/assign-department-brands?type=all';
const ITEM = 'Phân công phòng phụ trách thương hiệu';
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
const ff = (page, label) =>
    page.locator('.ff').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + label + '\\s*\\*?\\s*$') }) });
const tipsText = async (page) => (await page.locator('.popover:visible').allInnerTexts()).map((t) => t.replace(/\s+/g, ' ').trim());
const closeModal = async (page) => {
    const m = page.locator('.modal.show:visible').last();
    const btn = m.locator('button', { hasText: /^\s*(Đóng|Hủy|Huỷ)\s*$/ });
    if (await btn.count()) await btn.last().click();
    else await page.keyboard.press('Escape');
    await page.waitForTimeout(1000);
};

async function load(page) {
    const t = Date.now();
    await page.goto(DEV + ROUTE);
    await page.locator('table.rsum-tb tbody tr.rsum-tb__row--d1').first().waitFor({ timeout: 90000 });
    await page.waitForLoadState('networkidle').catch(() => {});
    const ms = Date.now() - t;
    await page.waitForTimeout(3000);
    return ms;
}
const rowsText = (page) =>
    page.locator('table.rsum-tb tbody tr').evaluateAll((trs) => trs.map((tr) => [...tr.children].map((td) => td.innerText.replace(/\s+/g, ' ').trim()).join(' | ')));
const summaryText = (page) => page.locator('section.rsum').innerText();

/** Chọn 1 giá trị ở ô chọn của bộ lọc (select2) theo nhãn ô */
async function pick(page, label, text) {
    const f = ff(page, label).first();
    await f.locator('.select2-selection, .select2-container').first().click();
    await page.waitForTimeout(700);
    const opt = page.locator('.select2-results__option', { hasText: text }).first();
    await opt.click();
    await page.waitForTimeout(3500);
}

const steps = {
    async menu(page) {
        await page.setViewportSize({ width: 1440, height: 900 });
        await load(page);
        await page.mouse.move(40, 300);
        await page.waitForTimeout(1200);
        await clipIcon(page, page.locator('a.logo').first(), 'menu_phanhe', 12, 300);
        const cat = page.locator('a.cat', { hasText: /^\s*Thông báo\s*$/ }).first();
        await clipIcon(page, cat, 'menu_nhom', 0, 300);
        await cat.click();
        await page.waitForTimeout(1500);
        await page.screenshot({ path: path.join(SHOTS, '00_menu.png') });
        const item = page.getByText(ITEM, { exact: true });
        for (let i = 0; i < (await item.count()); i++) {
            const b = await item.nth(i).boundingBox();
            if (b && b.x > 250) {
                await clipIcon(page, item.nth(i).locator('xpath=..'), 'menu_muc', 2);
                break;
            }
        }
        await page.setViewportSize({ width: 1920, height: 1080 });
    },
    async report(page) {
        const ms = await load(page);
        log('Thời gian tải (mở màn, công ty mặc định):', ms, 'ms');
        await shot(page, '01_report');
        log('Ô lọc:', JSON.stringify(await page.locator('.ff__text').allInnerTexts()));
        log('Khối tổng hợp:', JSON.stringify(await summaryText(page)));
        fs.writeFileSync(path.join(SHOTS, '_report_rows.txt'), (await rowsText(page)).join('\n'));
        await shotEl(page, page.locator('section.rsum').first(), '02_summary');
        await shotEl(page, page.locator('.ptr-table').first(), '03_table');
        log('Chân bảng:', JSON.stringify(await page.locator('.ptr-table').innerText().then((t) => t.split('\n').slice(-6))));
        const fields = [
            ['Công ty', 'o_congty'], ['Phòng ban', 'o_phongban'], ['Thương hiệu', 'o_thuonghieu'], ['Hãng sản xuất', 'o_hangsx'],
            ['Phòng đại diện hãng', 'o_phongdaidien'], ['Phòng mua', 'o_phongmua'], ['Đại diện hãng', 'o_daidien'],
            ['Người mua hàng', 'o_nguoimua'], ['Tổng hợp theo', 'o_tonghop'],
        ];
        for (const [lb, nm] of fields) {
            if (await ff(page, lb).count()) {
                // nhãn nổi (ô đã có giá trị) nằm TRÊN viền ô -> cắt rộng lên trên 12px cho đủ chữ
                await away(page);
                const b = await ff(page, lb).first().boundingBox();
                await page.screenshot({ path: path.join(ICONS, nm + '.png'), clip: { x: b.x - 2, y: b.y - 12, width: b.width + 4, height: b.height + 14 } });
            }
            else log('Không thấy ô', lb);
        }
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Xóa lọc' }), 'btn_xoaloc');
        await icon(page.locator('button', { hasText: 'In báo cáo' }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button', { hasText: 'Cài đặt bộ lọc' }), 'btn_caidatboloc');
        await icon(page.locator('button', { hasText: /tìm kiếm nâng cao/i }), 'btn_timkiemnangcao');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        await icon(page.locator('button[title="Xem lịch sử phân công"]'), 'btn_lichsu');
        await icon(page.locator('.rsum-tb__level-wrap'), 'o_capbung');
        await icon(page.locator('button.rsum-caret').first(), 'btn_mui_ten');
        await icon(page.locator('button.rsum-toggle'), 'btn_thugon');
        // Nội dung các icon ⓘ (hover từng cái)
        const infos = page.locator('.ri-information-line:visible');
        const n = await infos.count();
        for (let i = 0; i < n; i++) {
            await infos.nth(i).hover().catch(() => {});
            await page.waitForTimeout(700);
            log('Tip', i, JSON.stringify(await tipsText(page)));
            if (i === 0) await page.screenshot({ path: path.join(SHOTS, '01b_title_tip.png'), clip: { x: 0, y: 0, width: 1300, height: 360 } });
            await away(page);
        }
        await page.locator('.adb-lock-toggle').first().hover().catch(() => {});
        await page.waitForTimeout(700);
        log('Tip khoá công ty:', JSON.stringify(await tipsText(page)));
    },
    async level(page) {
        await load(page);
        const w = page.locator('.rsum-tb__level-wrap .select2-selection').first();
        await w.click();
        await page.waitForTimeout(700);
        log('Lựa chọn cấp:', JSON.stringify(await page.locator('.select2-results__option').allInnerTexts()));
        await page.locator('.select2-results__option', { hasText: 'Đến thương hiệu' }).first().click();
        await page.waitForTimeout(1500);
        fs.writeFileSync(path.join(SHOTS, '_level1_rows.txt'), (await rowsText(page)).join('\n'));
        await shotEl(page, page.locator('.ptr-table').first(), '04_level1');
    },
    async bymanu(page) {
        await load(page);
        await pick(page, 'Tổng hợp theo', 'Hãng sản xuất');
        fs.writeFileSync(path.join(SHOTS, '_bymanu_rows.txt'), (await rowsText(page)).join('\n'));
        log('Khối tổng hợp theo hãng:', JSON.stringify(await summaryText(page)));
        await shot(page, '05_bymanu');
    },
    async filter(page) {
        await load(page);
        await pick(page, 'Phòng đại diện hãng', 'BAN KIỂM SOÁT');
        fs.writeFileSync(path.join(SHOTS, '_filter_rows.txt'), (await rowsText(page)).join('\n'));
        log('Khối tổng hợp lọc BAN KIỂM SOÁT:', JSON.stringify(await summaryText(page)));
        await shot(page, '06_filter');
        // ô Đại diện hãng chỉ còn người của phòng đang chọn
        const f = ff(page, 'Đại diện hãng').first();
        await f.locator('.select2-selection').first().click();
        await page.waitForTimeout(700);
        log('Đại diện hãng khi lọc phòng BAN KIỂM SOÁT:', JSON.stringify(await page.locator('.select2-results__option').allInnerTexts()));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(500);
        // Xóa lọc
        await page.locator('button', { hasText: 'Xóa lọc' }).first().click();
        await page.waitForTimeout(3500);
        log('Sau Xóa lọc:', JSON.stringify(await summaryText(page)));
        // Lọc thương hiệu không có phân công
        await pick(page, 'Thương hiệu', 'ABB');
        log('Lọc thương hiệu ABB:', JSON.stringify(await page.locator('.ptr-table').innerText()));
        await shotEl(page, page.locator('.adb-body').first(), '06b_empty');
    },
    async required(page) {
        await load(page);
        await ff(page, 'Công ty').first().locator('.select2-selection__clear').first().click();
        await page.waitForTimeout(1200);
        log('Toast thiếu công ty:', JSON.stringify(await page.locator('.toasted').allInnerTexts()));
        log('Lỗi ô Công ty:', JSON.stringify(await ff(page, 'Công ty').first().innerText()));
        await shot(page, '07_required');
    },
    async drill(page) {
        await load(page);
        await page.locator('[data-item="pairs"] button.adb-drill').first().click();
        await page.waitForTimeout(3500);
        log('Popup cặp:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '08_drill_pairs');
        await closeModal(page);
        await page.locator('[data-item="brands"] button.adb-drill').first().click();
        await page.waitForTimeout(3500);
        log('Popup thương hiệu:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '08b_drill_brands');
        await closeModal(page);
        await page.locator('[data-item="no_brand_employee"] button.adb-drill').first().click();
        await page.waitForTimeout(3500);
        log('Popup chưa có đại diện:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '08c_drill_missing');
        await closeModal(page);
        await page.locator('[data-block="departments"] button.adb-drill').first().click();
        await page.waitForTimeout(3500);
        log('Popup theo phòng:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '08d_drill_dept');
        await closeModal(page);
    },
    async history(page) {
        await load(page);
        await page.locator('button[title="Xem lịch sử phân công"]').first().click();
        await page.waitForTimeout(4000);
        log('Popup lịch sử:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '09_history');
        await closeModal(page);
        // cặp ETEK POWER - Hãng khác (đổi đại diện hãng) — dòng 8.2
        await page.locator('button[title="Xem lịch sử phân công"]').nth(10).click();
        await page.waitForTimeout(4000);
        log('Popup lịch sử 8.2:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '09b_history');
        await closeModal(page);
    },
    async colcfg(page) {
        await load(page);
        await page.locator('button[title="Cấu hình cột hiển thị"]').first().click();
        await page.waitForTimeout(1500);
        log('Cấu hình cột:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '10_colcfg');
        await closeModal(page);
    },
    async fsetting(page) {
        await load(page);
        await page.locator('button', { hasText: 'Cài đặt bộ lọc' }).first().click();
        await page.waitForTimeout(1500);
        log('Cài đặt bộ lọc:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '11_filter_setting');
        await closeModal(page);
    },
    async print(page) {
        await load(page);
        await page.locator('button', { hasText: 'In báo cáo' }).first().click();
        await page.waitForTimeout(1500);
        log('Popup In:', JSON.stringify(await page.locator('.modal.show:visible').last().innerText()));
        await shotM(page, '12_print_opt');
        await page.locator('.modal.show:visible button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(2000);
        await page.locator('.modal.show:visible iframe').first().waitFor({ timeout: 60000 }).catch(() => {});
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(4000);
        log('Tiêu đề xem trước:', JSON.stringify(await page.locator('.modal.show:visible .modal-title, .modal.show:visible h5').allInnerTexts()));
        await shotM(page, '13_print_preview');
        await page.keyboard.press('Escape');
    },
    async exportx(page) {
        await load(page);
        const [dl] = await Promise.all([
            page.waitForEvent('download', { timeout: 120000 }),
            page.locator('button', { hasText: 'Xuất Excel' }).first().click(),
        ]);
        const out = path.join(SHOTS, dl.suggestedFilename());
        await dl.saveAs(out);
        await page.waitForTimeout(800);
        log('Excel:', out);
        await page.screenshot({ path: path.join(SHOTS, '14_export.png') });
    },
};

(async () => {
    const { browser, page } = await open(__dirname, { w: 1920, h: 1080 });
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
