// Chụp ảnh SRS + HDSD "Báo cáo tổng hợp chi phí vận chuyển theo lái xe" trên DEV (dev-hrm), headless riêng.
// Khuôn: hieu-qua-gop-xe/capture.js (hàm chung _cap_common.js chép nguyên). Màn CHỈ ĐỌC: Tìm kiếm, popup danh sách,
// xem trước In, Xuất Excel (file để trong hdsd_shots). KHÔNG bấm Lưu ở cửa sổ Tuỳ chỉnh cột.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
const fs = require('fs');
const path = require('path');
const C = require('./_cap_common.js').make(__dirname);
const { log, shot, shotEl, shotM, modal, icon, clipIcon, ff, pick, go, toasts } = C;

const ROUTE = '/transport/driver-cost-reports/summary';
const ITEM = 'Báo cáo tổng hợp chi phí vận chuyển theo lái xe';
const DRIVER = 'Nguyễn Văn Tế';

/** Kỳ Năm nay, 20 lái xe / trang (đủ mọi lái xe trên 1 trang để cộng dòng TỔNG từ ảnh) */
async function year(page, size = '20') {
    await go(page, ROUTE);
    const t = Date.now();
    await pick(page, 'Kỳ', 'Năm nay');
    log('Tải kỳ Năm nay (ms, gồm chờ 3s):', Date.now() - t);
    if (size) {
        await page.locator('select.tp-page-size').first().selectOption(size);
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
    }
}

const rowOf = (page, name) => page.locator('table.rsum-tb tr', { has: page.locator('td.rsum-tb__name', { hasText: name }) }).first();

const steps = {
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
        log('Mở màn (Tháng này) ms gồm chờ 3.5s:', Date.now() - t);
        await shot(page, '01_open');
        await icon(ff(page, 'Kỳ'), 'o_ky');
        await icon(ff(page, 'Công ty'), 'o_congty');
        await icon(ff(page, 'Nhân viên'), 'o_nhanvien');
        await icon(page.locator('button:visible', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button:visible', { hasText: 'Xóa lọc' }), 'btn_xoaloc');
        await icon(page.locator('button:visible', { hasText: 'In báo cáo' }), 'btn_in');
        await icon(page.locator('button:visible', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        fs.writeFileSync(path.join(C.SHOTS, '_open.txt'), await page.locator('body').innerText());
    },
    async report(page) {
        await year(page);
        await shot(page, '03_report');
        await shot(page, '03_report_full', { fullPage: true });
        await shotEl(page, page.locator('.ptr-table').first(), '03b_table');
        await shotEl(page, page.locator('section.rsum').first(), '03c_summary');
        const rows = await page.locator('table.rsum-tb tr').evaluateAll((trs) => trs.map((tr) => [...tr.children].map((td) => td.innerText.trim().replace(/\s+/g, ' ')).join(' | ')));
        fs.writeFileSync(path.join(C.SHOTS, '_report_rows.txt'), rows.join('\n'));
        fs.writeFileSync(path.join(C.SHOTS, '_report.txt'), await page.locator('body').innerText());
        log('Chân bảng:', await page.locator('.ptr-table').innerText().then((t) => t.split('\n').slice(-6).join(' / ')));
        const th = page.locator('thead th[data-col="total"]').first();
        await th.locator('.ptr-info').first().hover().catch(() => th.hover());
        await page.waitForTimeout(900);
        await page.screenshot({ path: path.join(C.SHOTS, '04_tip.png') });
        log('Tip cột Cộng:', await page.locator('.popover:visible').allTextContents());
        await icon(rowOf(page, DRIVER).locator('a.v2-cell-link'), 'lnk_laixe');
        await icon(page.locator('.rsum-tb__sec .rsum-drill'), 'lnk_sochuyen');
    },
    async tipsum(page) {
        await year(page, null);
        const tips = [];
        const sels = ['.rsum-goal', '.rsum-blk[data-block="trips"] .rsum-blk__title', '.rsum-blk[data-block="costs"] .rsum-blk__title', '.rsum-blk[data-block="km"] .rsum-blk__title', '.rsum-tb__sec .rsum-tb__name', '.drv-company', '.ff:visible >> nth=0'];
        for (const c of ['total', 'km_norm', 'km_real', 'km_diff', 'diff_pct']) sels.push(`thead th[data-col="${c}"]`);
        for (const sel of sels) {
            const el = page.locator(sel).first();
            const ic = el.locator('.ptr-info, i.ri-information-line, .ri-information-line').first();
            await ((await ic.count()) ? ic : el).hover().catch(() => {});
            await page.waitForTimeout(800);
            tips.push(sel + ' => ' + (await page.locator('.popover:visible, .tooltip:visible').allTextContents()).join(' || '));
            await page.mouse.move(720, 897);
            await page.waitForTimeout(300);
        }
        fs.writeFileSync(path.join(C.SHOTS, '_tips.txt'), tips.join('\n'));
    },
    async drill(page) {
        await year(page);
        await rowOf(page, DRIVER).locator('.rsum-drill').first().click();
        await modal(page).locator('tbody tr').first().waitFor({ timeout: 30000 });
        await page.waitForTimeout(1500);
        await shotM(page, '05_drill');
        fs.writeFileSync(path.join(C.SHOTS, '_drill.txt'), await modal(page).innerText());
        await icon(modal(page).locator('button', { hasText: 'In danh sách' }), 'btn_indanhsach');
        await icon(modal(page).locator('button', { hasText: 'Xuất Excel danh sách' }), 'btn_xuatexceldanhsach');
        await icon(modal(page).locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        await icon(modal(page).locator('button', { hasText: 'Đóng' }), 'btn_dong');
        // Xuất Excel danh sách (tải thẳng)
        try {
            const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 90000 }), modal(page).locator('button', { hasText: 'Xuất Excel danh sách' }).click()]);
            const out = path.join(C.SHOTS, dl.suggestedFilename());
            await dl.saveAs(out);
            log('Excel danh sách:', out);
        } catch (e) {
            log('Không tải được Excel danh sách', e.message.split('\n')[0]);
        }
        // In danh sách -> chọn cột
        await modal(page).locator('button', { hasText: 'In danh sách' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '05d_drill_print_opt');
        log('Chọn cột in danh sách:', (await modal(page).innerText()).slice(0, 500));
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(6000);
        await shotM(page, '05e_drill_print');
        log('Bản in danh sách:', (await modal(page).innerText()).slice(0, 400));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(1000);
    },
    async drilltype(page) {
        await year(page);
        await page.locator('.rsum-blk__item[data-item="other"] .rsum-drill').first().click();
        await modal(page).locator('tbody tr').first().waitFor({ timeout: 30000 });
        await page.waitForTimeout(1500);
        await shotM(page, '05b_drill_type');
        log('Popup chuyến xe khác:', (await modal(page).innerText()).slice(0, 400));
        // ô tìm
        const kw = modal(page).locator('input:visible').first();
        await kw.fill('vinh');
        await page.waitForTimeout(1200);
        log('Tìm "vinh":', (await modal(page).locator('.report-drill-count').innerText().catch(() => '')));
        await kw.fill('');
        await modal(page).locator('button', { hasText: 'Đóng' }).last().click();
        await page.waitForTimeout(800);
    },
    async link(page, ctx) {
        await year(page);
        const [np] = await Promise.all([ctx.waitForEvent('page'), rowOf(page, DRIVER).locator('a.v2-cell-link').first().click()]);
        await np.setViewportSize({ width: 1440, height: 900 });
        await np.waitForLoadState('networkidle').catch(() => {});
        await np.waitForTimeout(5000);
        log('Tab mới:', np.url());
        await np.mouse.move(720, 897);
        await np.screenshot({ path: path.join(C.SHOTS, '06_link.png') });
        log('Tab mới - dòng kỳ:', (await np.locator('.rsum-goal').innerText().catch(() => '')).replace(/\s+/g, ' '));
        await np.close();
    },
    async filter(page) {
        await year(page, null);
        await pick(page, 'Nhân viên', DRIVER);
        await shot(page, '07_filter_emp');
        log('Lọc nhân viên:', (await page.locator('.rsum-goal').innerText()).replace(/\s+/g, ' '));
        await go(page, ROUTE);
        await pick(page, 'Kỳ', 'Năm nay');
        await page.locator('.drv-company .select2-selection').first().click();
        await page.waitForTimeout(600);
        log('DS công ty:', await page.locator('.select2-results__option:visible').allTextContents());
        await page.locator('.select2-results__option:visible').nth(1).click();
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
        await shot(page, '07b_filter_company');
        log('Lọc công ty:', (await page.locator('.rsum-goal').innerText()).replace(/\s+/g, ' '));
        await ff(page, 'Nhân viên').locator('.select2-selection').first().click();
        await page.waitForTimeout(800);
        log('Số NV sau khi chọn công ty:', await page.locator('.select2-results__option:visible').count());
        await page.keyboard.press('Escape');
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
        const inp = page.locator('.ff:visible', { hasText: 'Thời gian' }).locator('input').first();
        await inp.click();
        await page.waitForTimeout(800);
        await page.screenshot({ path: path.join(C.SHOTS, '08b_custom_cal.png') });
        await page.keyboard.press('Escape');
    },
    async print(page) {
        await year(page, null);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '09_print_opt');
        log('Cửa sổ In:', (await modal(page).innerText()).slice(0, 700));
        await icon(modal(page).locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in_modal');
        await icon(modal(page).locator('button', { hasText: 'Hủy' }), 'btn_huy');
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(8000);
        await shotM(page, '10_print');
        log('Bản in:', (await modal(page).innerText()).slice(0, 400));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(1000);
        // bản Danh sách chuyến xe — lọc 1 lái xe cho gọn
        await pick(page, 'Nhân viên', DRIVER);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await modal(page).getByText('In danh sách chuyến xe', { exact: true }).first().click();
        await page.waitForTimeout(800);
        await shotM(page, '09b_print_opt_list');
        log('Chọn cột bản danh sách:', (await modal(page).innerText()).slice(0, 900));
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(8000);
        await shotM(page, '10b_print_list');
        await page.keyboard.press('Escape');
    },
    async exportx(page) {
        await year(page, null);
        const t = Date.now();
        const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 90000 }), page.locator('button:visible', { hasText: 'Xuất Excel' }).first().click()]);
        const out = path.join(C.SHOTS, dl.suggestedFilename());
        await dl.saveAs(out);
        log('Excel:', out, 'ms:', Date.now() - t);
        log('Có cửa sổ mở sau khi bấm?', await page.locator('.modal.show:visible').count());
        log('Toast:', await toasts(page));
    },
    async colcfg(page) {
        await go(page, ROUTE);
        await page.locator('button[title="Cấu hình cột hiển thị"]').click();
        await page.waitForTimeout(1500);
        await shotM(page, '12_colcfg');
        log('Tuỳ chỉnh cột:', (await modal(page).innerText()).slice(0, 600));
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
