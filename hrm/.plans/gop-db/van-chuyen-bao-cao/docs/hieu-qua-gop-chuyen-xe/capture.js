// Chụp ảnh SRS + HDSD "Báo cáo chi tiết hiệu quả gộp theo chuyến xe" trên DEV (dev-hrm), headless riêng.
// Khuôn: ../hieu-qua-gop-xe/capture.js (BC hiệu quả gộp xe vận tải — cùng khung TransportReportPage).
// Màn CHỈ ĐỌC: Tìm kiếm, popup danh sách, xem trước In, Xuất Excel (file để trong hdsd_shots). Không bấm Lưu cấu hình cột.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]   — xong XOÁ .dev_state.json
const fs = require('fs');
const path = require('path');
const C = require('./_cap_common.js').make(__dirname);
const { log, shot, shotEl, shotM, modal, icon, clipIcon, ff, pick, go, toasts } = C;

const ROUTE = '/transport/trip-gross-reports/detail';
const ROUTE_XE = '/transport/trip-gross-reports/by-vehicle';
const ITEM = 'Báo cáo chi tiết hiệu quả gộp theo chuyến xe';
const KY = process.env.KY || 'Tháng trước';
const PLATE = process.env.PLATE || '29D-53315';
const PLATE_XE = process.env.PLATE_XE || '29H-01788';

// Kỳ mẫu: Tuỳ chọn qua thanh địa chỉ (màn đọc bộ lọc ban đầu từ query — như khi mở từ BC xe vận tải)
const FROM = process.env.FROM || '2026-10-01';
const TO = process.env.TO || '2026-10-31';
const Q = `?period=custom&from=${FROM}&to=${TO}` + (process.env.QPLATE ? `&license_plate_id=${process.env.QPLATE}` : '');

async function period(page) {
    const t = Date.now();
    await go(page, ROUTE + Q);
    log('Tải kỳ', FROM, TO, '(ms, gồm chờ 3.5s):', Date.now() - t);
}

const goalText = async (page) => (await page.locator('.rsum-goal').first().innerText()).replace(/\s+/g, ' ');

const steps = {
    async probe2(page) {
        await period(page);
        log('PROBE2', await goalText(page));
        const rows = await page.locator('table.rsum-tb tr').evaluateAll((trs) => trs.slice(0, 60).map((tr) => tr.innerText.replace(/\s+/g, ' ').slice(0, 220)));
        log(rows.join('\n'));
    },
    // Ảnh đọc báo cáo: cửa sổ rộng 2900px để thấy đủ 17 cột, lọc 1 xe; ghi toạ độ cột để make_zoom.py cắt
    async read(page) {
        await page.setViewportSize({ width: 2900, height: 900 });
        await period(page);
        await pick(page, 'Biển số xe', PLATE || '29D-53315');
        log('Đọc báo cáo:', await goalText(page));
        const tb = page.locator('.ptr-table').first();
        await shotEl(page, tb, '13_read_wide');
        const box = await tb.boundingBox();
        const cols = await page.locator('table.rsum-tb thead th').evaluateAll((ths) => ths.map((th) => { const r = th.getBoundingClientRect(); return [th.dataset.col, Math.round(r.left), Math.round(r.right)]; }));
        fs.writeFileSync(path.join(C.SHOTS, '_read_cols.json'), JSON.stringify({ box, cols }));
        const rows = await page.locator('table.rsum-tb tr').evaluateAll((trs) => trs.map((tr) => [...tr.children].map((td) => td.innerText.trim().replace(/\s+/g, ' ')).join(' | ')));
        fs.writeFileSync(path.join(C.SHOTS, '_read_rows.txt'), rows.join('\n'));
        await page.setViewportSize({ width: 1440, height: 900 });
    },
    async probe(page) {
        for (const k of ['Tháng này', 'Tháng trước', 'Năm nay']) {
            await go(page, ROUTE);
            const t = Date.now();
            await pick(page, 'Kỳ', k);
            log('PROBE', k, Date.now() - t, 'ms:', await goalText(page));
            const rows = await page.locator('table.rsum-tb tr.rsum-tb__row--d0').evaluateAll((trs) => trs.slice(0, 12).map((tr) => tr.innerText.replace(/\s+/g, ' ').slice(0, 160)));
            log(rows.join('\n'));
            log('Chân:', (await page.locator('.ptr-table').innerText()).split('\n').slice(-3).join(' / '));
        }
    },
    async menu(page) {
        await go(page, ROUTE);
        await page.mouse.move(30, 300);
        await page.waitForTimeout(1500);
        await clipIcon(page, page.locator('a.logo').first(), 'menu_phanhe', 8, 300);
        const cat = page.locator('a.cat', { hasText: /Báo cáo vận chuyển/ }).first();
        await clipIcon(page, cat, 'menu_nhom', 0, 300);
        await cat.click();
        await page.waitForTimeout(1500);
        await page.screenshot({ path: path.join(C.SHOTS, '00_menu.png') });
        const it = page.getByText(ITEM, { exact: true });
        for (let i = 0; i < (await it.count()); i++) {
            const b = await it.nth(i).boundingBox();
            if (b && b.x > 280) {
                await clipIcon(page, it.nth(i).locator('xpath=..'), 'menu_muc', 2);
                break;
            }
        }
    },
    async open(page) {
        const t = Date.now();
        await go(page, ROUTE);
        log('Mở màn (Tháng này) ms gồm chờ 3.5s:', Date.now() - t, await goalText(page));
        await shot(page, '01_open');
        await icon(ff(page, 'Kỳ'), 'o_ky');
        await icon(ff(page, 'Công ty'), 'o_congty');
        await icon(ff(page, 'Lái xe'), 'o_laixe');
        await icon(ff(page, 'Phiếu hạch toán'), 'o_phieu');
        await icon(ff(page, 'Tải trọng xe'), 'o_taitrong');
        await icon(ff(page, 'Dòng xe'), 'o_dongxe');
        await icon(ff(page, 'Tuyến đường'), 'o_tuyen');
        await icon(ff(page, 'Biển số xe'), 'o_bienso');
        await icon(page.locator('button:visible', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button:visible', { hasText: 'Xóa lọc' }), 'btn_xoaloc');
        await icon(page.locator('button:visible', { hasText: 'In báo cáo' }), 'btn_in');
        await icon(page.locator('button:visible', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        log('Nút trên khu vực lọc:', await page.locator('.v2-smart-filter button:visible, button:visible').evaluateAll((bs) => bs.map((b) => (b.innerText || b.title || '').trim()).filter(Boolean).slice(0, 25)));
        fs.writeFileSync(path.join(C.SHOTS, '_open.txt'), await page.locator('body').innerText());
    },
    async report(page) {
        await period(page);
        log('Khối tổng hợp:', await goalText(page));
        await shot(page, '03_report');
        await shot(page, '03_report_full', { fullPage: true });
        await shotEl(page, page.locator('.ptr-table').first(), '03b_table');
        await shotEl(page, page.locator('section.rsum').first(), '03c_summary');
        const rows = await page.locator('table.rsum-tb tr').evaluateAll((trs) => trs.map((tr) => [...tr.children].map((td) => td.innerText.trim().replace(/\s+/g, ' ')).join(' | ')));
        fs.writeFileSync(path.join(C.SHOTS, '_report_rows.txt'), rows.join('\n'));
        fs.writeFileSync(path.join(C.SHOTS, '_report.txt'), await page.locator('body').innerText());
        log('Chân bảng:', await page.locator('.ptr-table').innerText().then((t) => t.split('\n').slice(-6).join(' / ')));
        const th = page.locator('thead th[data-col="driver_cost"]').first();
        await th.locator('.info-tip, i, svg').last().hover().catch(() => th.hover());
        await page.waitForTimeout(900);
        await page.screenshot({ path: path.join(C.SHOTS, '04_tip.png') });
        log('Tip cột:', await page.locator('.popover:visible, .tooltip:visible').allTextContents());
        await icon(page.locator('.rsum-tb__level-wrap'), 'o_capbung');
        await icon(page.locator('table.rsum-tb tr.trp-row--leaf a.v2-cell-link').first(), 'lnk_phieu');
        await icon(page.locator('.rsum-tb__sec .rsum-drill'), 'lnk_sochuyen');
        await page.locator('.rsum-tb__level-wrap .select2-selection').first().click();
        await page.waitForTimeout(500);
        log('Ô chọn cấp:', await page.locator('.select2-results__option:visible').allTextContents());
        await page.locator('.select2-results__option:visible', { hasText: 'Chỉ xe' }).first().click();
        await page.waitForTimeout(1200);
        await shotEl(page, page.locator('.ptr-table').first(), '03d_level1');
    },
    async tipsum(page) {
        await period(page);
        const tips = [];
        for (const sel of ['.rsum-goal', '.rsum-blk[data-block="trips"] .rsum-blk__title', '.rsum-blk[data-block="money"] .rsum-blk__title', '.rsum-blk[data-block="km"] .rsum-blk__title', '.rsum-tb__sec .rsum-tb__name', 'thead th[data-col="time"]', 'thead th[data-col="km_norm"]', 'thead th[data-col="km_real"]', 'thead th[data-col="km_diff"]', 'thead th[data-col="diff_pct"]', 'thead th[data-col="revenue"]', 'thead th[data-col="driver_cost"]', 'thead th[data-col="gross"]']) {
            const el = page.locator(sel).first();
            const ic = el.locator('i, svg, .info-tip').last();
            await ((await ic.count()) ? ic : el).hover().catch(() => {});
            await page.waitForTimeout(800);
            tips.push(sel + ' => ' + (await page.locator('.popover:visible, .tooltip:visible').allTextContents()).join(' || '));
            await page.mouse.move(720, 897);
            await page.waitForTimeout(300);
        }
        // icon ⓘ của ô Kỳ / Công ty
        for (const lb of ['Kỳ', 'Công ty']) {
            const ic = ff(page, lb).locator('i, svg, .info-tip').first();
            await ic.hover().catch(() => {});
            await page.waitForTimeout(800);
            tips.push('ô ' + lb + ' => ' + (await page.locator('.popover:visible, .tooltip:visible').allTextContents()).join(' || ') + ' | title=' + (await ic.getAttribute('title').catch(() => '')));
            await page.mouse.move(720, 897);
        }
        fs.writeFileSync(path.join(C.SHOTS, '_tips.txt'), tips.join('\n'));
    },
    async drill(page) {
        await period(page);
        await page.locator('.rsum-tb__sec .rsum-drill').first().click();
        await modal(page).locator('tbody tr').first().waitFor({ timeout: 30000 });
        await page.waitForTimeout(1500);
        await shotM(page, '05_drill');
        fs.writeFileSync(path.join(C.SHOTS, '_drill.txt'), await modal(page).innerText());
        await icon(modal(page).locator('button', { hasText: 'In danh sách' }), 'btn_indanhsach');
        await icon(modal(page).locator('button', { hasText: 'Xuất Excel danh sách' }), 'btn_xuatexceldanhsach');
        await icon(modal(page).locator('button', { hasText: 'Đóng' }), 'btn_dong');
        await modal(page).locator('button', { hasText: 'Đóng' }).last().click();
        await page.waitForTimeout(800);
        const loss = page.locator('.rsum-blk__item[data-item="loss"] .rsum-drill').first();
        if (await loss.count()) {
            await loss.click();
            await modal(page).locator('tbody tr').first().waitFor({ timeout: 30000 });
            await page.waitForTimeout(1500);
            await shotM(page, '05b_drill_loss');
            log('Popup chuyến lỗ:', (await modal(page).innerText()).slice(0, 300));
            await modal(page).locator('button', { hasText: 'Đóng' }).last().click();
            await page.waitForTimeout(800);
        }
        // số chuyến của 1 xe (dòng nhóm đầu tiên hoặc PLATE)
        const row = PLATE ? page.locator('tr.rsum-tb__row--d0', { hasText: PLATE }).first() : page.locator('tr.rsum-tb__row--d0').first();
        await row.locator('.rsum-drill').first().click();
        await page.waitForTimeout(1000);
        for (let i = 0; i < 40 && (await modal(page).innerText()).includes('Đang tải'); i++) await page.waitForTimeout(500);
        await page.waitForTimeout(1500);
        await shotM(page, '05c_drill_plate');
        log('Popup 1 xe:', (await modal(page).innerText()).slice(0, 500));
        await modal(page).locator('button', { hasText: 'In danh sách' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '05d_drill_print_opt');
        log('Chọn cột in danh sách:', (await modal(page).innerText()).slice(0, 500));
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(6000);
        await shotM(page, '05e_drill_print');
        await page.keyboard.press('Escape');
    },
    async fromxe(page, ctx) {
        await go(page, ROUTE_XE);
        await pick(page, 'Kỳ', 'Năm nay');
        const a = page.locator('table.rsum-tb a.v2-cell-link', { hasText: PLATE_XE }).first();
        log('Bấm biển số ở BC xe vận tải:', await a.innerText(), await a.getAttribute('href'));
        const xeRow = await a.locator('xpath=ancestor::tr').innerText();
        log('Dòng xe ở BC xe vận tải:', xeRow.replace(/\s+/g, ' '));
        const [np] = await Promise.all([ctx.waitForEvent('page'), a.click()]);
        await np.setViewportSize({ width: 1440, height: 900 });
        await np.waitForLoadState('networkidle').catch(() => {});
        await np.waitForTimeout(5000);
        log('Tab mới:', np.url(), (await np.locator('.rsum-goal').first().innerText()).replace(/\s+/g, ' '));
        log('Dòng TỔNG tab mới:', (await np.locator('tr.rsum-tb__sec').first().innerText()).replace(/\s+/g, ' '));
        await np.mouse.move(720, 897);
        await np.screenshot({ path: path.join(C.SHOTS, '06_from_xe.png') });
        await np.close();
    },
    async filter(page) {
        await period(page);
        if (PLATE) {
            await pick(page, 'Biển số xe', PLATE);
            await shot(page, '07_filter_plate');
            log('Lọc biển số:', await goalText(page));
        }
        // ô Phiếu hạch toán: gõ 1 phần mã, chưa Enter -> chưa lọc; Enter -> lọc
        await period(page);
        const code = await page.locator('table.rsum-tb tr.trp-row--leaf a.v2-cell-link').first().innerText();
        const part = code.slice(-5);
        const inp = ff(page, 'Phiếu hạch toán').locator('input').first();
        await inp.fill(part);
        await page.waitForTimeout(2500);
        log('Gõ', part, 'chưa Enter:', await goalText(page));
        await inp.press('Enter');
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
        log('Sau Enter:', await goalText(page));
        await shot(page, '07c_filter_doc');
        // ô Lái xe
        await period(page);
        const drv = await page.locator('table.rsum-tb tr.trp-row--leaf td').nth(8).innerText().catch(() => '');
        log('Lái xe dòng đầu:', drv);
        await ff(page, 'Lái xe').locator('.select2-selection').first().click();
        await page.waitForTimeout(600);
        log('DS lái xe (10 đầu):', (await page.locator('.select2-results__option:visible').allTextContents()).slice(0, 10));
        await page.keyboard.press('Escape');
        // ô khác
        for (const lb of ['Tải trọng xe', 'Dòng xe', 'Tuyến đường', 'Công ty']) {
            await ff(page, lb).locator('.select2-selection').first().click().catch(() => {});
            await page.waitForTimeout(600);
            log('DS', lb, ':', (await page.locator('.select2-results__option:visible').allTextContents()).slice(0, 8));
            await page.keyboard.press('Escape');
            await page.waitForTimeout(300);
        }
    },
    async custom(page) {
        await go(page, ROUTE);
        await ff(page, 'Kỳ').locator('.select2-selection').first().click();
        await page.waitForTimeout(500);
        log('Lựa chọn Kỳ:', await page.locator('.select2-results__option:visible').allTextContents());
        await page.locator('.select2-results__option:visible', { hasText: 'Tuỳ chọn' }).first().click();
        await page.waitForTimeout(1500);
        await icon(page.locator('.ff:visible', { hasText: 'Thời gian' }), 'o_thoigian');
        await page.locator('button:visible', { hasText: /^\s*Tìm kiếm\s*$/ }).first().click();
        await page.waitForTimeout(700);
        log('Toast thiếu ngày:', await toasts(page));
        await shot(page, '08_custom');
        log('Nút khu lọc:', await page.locator('button:visible').evaluateAll((bs) => bs.map((b) => (b.innerText || b.title || '').trim()).filter(Boolean).slice(0, 20)));
    },
    async print(page) {
        await period(page);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '09_print_opt');
        log('Cửa sổ in:', (await modal(page).innerText()).slice(0, 800));
        await icon(modal(page).locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in_modal');
        await icon(modal(page).locator('button', { hasText: 'Hủy' }), 'btn_huy');
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(9000);
        await shotM(page, '10_print');
        log('Bản in:', (await modal(page).innerText()).slice(0, 400));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(1000);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await modal(page).getByText('Danh sách chuyến xe', { exact: true }).first().click();
        await page.waitForTimeout(800);
        await shotM(page, '09b_print_opt_list');
        log('Chọn cột bản danh sách:', (await modal(page).innerText()).slice(0, 800));
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(9000);
        await shotM(page, '10b_print_list');
        log('Bản in DS:', (await modal(page).innerText()).slice(0, 400));
        await page.keyboard.press('Escape');
    },
    async exportx(page) {
        await period(page);
        await page.locator('button:visible', { hasText: 'Xuất Excel' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '11_export_opt');
        log('Cửa sổ xuất:', (await modal(page).innerText()).slice(0, 800));
        const btn = modal(page).locator('button', { hasText: /^\s*Xuất( Excel| file)?\s*$/ }).last();
        await icon(btn, 'btn_xuat_modal');
        const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 120000 }), btn.click()]);
        const out = path.join(C.SHOTS, dl.suggestedFilename());
        await dl.saveAs(out);
        log('Excel:', out);
        log('Toast:', await toasts(page));
    },
    async colcfg(page) {
        await go(page, ROUTE);
        await page.locator('button[title="Cấu hình cột hiển thị"]').click();
        await page.waitForTimeout(1500);
        await shotM(page, '12_colcfg');
        log('Cửa sổ cột:', (await modal(page).innerText()).slice(0, 600));
        await icon(modal(page).locator('button', { hasText: 'Chọn tất cả' }), 'btn_chontatca');
        await icon(modal(page).locator('button', { hasText: 'Bỏ chọn hết' }), 'btn_bochonhet');
        await icon(modal(page).locator('button', { hasText: /^\s*Lưu\s*$/ }), 'btn_luu');
        await icon(modal(page).locator('button', { hasText: 'Đóng' }), 'btn_dong_cfg');
        await modal(page).locator('button', { hasText: 'Đóng' }).last().click(); // KHÔNG bấm Lưu
    },
};

C.run(steps, process.argv.slice(2)).catch((e) => {
    console.error(e);
    process.exit(1);
});
