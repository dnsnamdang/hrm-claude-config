// Chụp ảnh SRS + HDSD "Báo cáo chi tiết chi phí vận chuyển theo lái xe" trên DEV (dev-hrm), headless riêng.
// Khuôn: chi-phi-lai-xe-tong-hop/capture.js (hàm chung _cap_common.js chép nguyên từ hieu-qua-gop-xe). Màn CHỈ ĐỌC:
// Tìm kiếm, popup danh sách, xem trước In, Xuất Excel (file để trong hdsd_shots). KHÔNG bấm Lưu ở Tuỳ chỉnh cột / Cài đặt bộ lọc.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
const fs = require('fs');
const path = require('path');
const C = require('./_cap_common.js').make(__dirname);
const { log, shot, shotEl, shotM, modal, icon, clipIcon, ff, pick, go, toasts } = C;

const ROUTE = '/transport/driver-cost-reports/detail';
const SUMMARY = '/transport/driver-cost-reports/summary';
const ITEM = 'Báo cáo chi tiết chi phí vận chuyển theo lái xe';
const DRIVER = 'Nguyễn Văn Tế';

/** Kỳ Năm nay (+ lọc 1 lái xe nếu có) */
async function year(page, driver = DRIVER, size = null) {
    await go(page, ROUTE);
    const t = Date.now();
    await pick(page, 'Kỳ', 'Năm nay');
    log('Tải kỳ Năm nay (ms, gồm chờ 3s):', Date.now() - t);
    if (driver) await pick(page, 'Nhân viên', driver);
    if (size) {
        await page.locator('select.tp-page-size').first().selectOption(size);
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
    }
}

const rowsOf = (page) =>
    page.locator('table.rsum-tb tr').evaluateAll((trs) => trs.map((tr) => [...tr.children].map((td) => td.innerText.trim().replace(/\s+/g, ' ')).join(' | ')));
const rowOf = (page, name) => page.locator('table.rsum-tb tr', { has: page.locator('td.rsum-tb__name', { hasText: name }) }).first();
const setLevel = async (page, text) => {
    await page.locator('.rsum-tb__level-wrap .select2-selection').first().click();
    await page.waitForTimeout(500);
    await page.locator('.select2-results__option:visible', { hasText: text }).first().click();
    await page.waitForTimeout(1500);
};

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
        fs.writeFileSync(path.join(C.SHOTS, '_open.txt'), await page.locator('body').innerText());
        log('Nhãn ô lọc:', (await page.locator('.ff:visible .ff__text').allTextContents()).map((x) => x.trim()));
        const map = {
            'Kỳ': 'o_ky', 'Nhân viên': 'o_nhanvien', 'Phiếu hạch toán': 'o_phieuht', 'Tải trọng xe': 'o_taitrong',
            'Dòng xe': 'o_dongxe', 'Tuyến đường': 'o_tuyen', 'Biển số xe': 'o_bienso',
        };
        for (const [lb, nm] of Object.entries(map)) {
            let loc = ff(page, lb);
            if (!(await loc.count())) loc = page.locator('.ff:visible', { hasText: lb }).first();
            await icon(loc, nm);
        }
        await icon(page.locator('.drv-company').first(), 'o_congty');
        await icon(page.locator('button:visible', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button:visible', { hasText: 'Xóa lọc' }), 'btn_xoaloc');
        await icon(page.locator('button:visible', { hasText: 'In báo cáo' }), 'btn_in');
        await icon(page.locator('button:visible', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        await icon(page.locator('button:visible', { hasText: 'Cài đặt bộ lọc' }), 'btn_caidatboloc');
        await icon(page.locator('button:visible', { hasText: /tìm kiếm nâng cao/i }), 'btn_timkiemnangcao');
        log('Nút trên header:', await page.locator('button:visible').allTextContents().then((a) => a.map((x) => x.trim()).filter(Boolean).slice(0, 30)));
        for (const lb of ['Tải trọng xe', 'Dòng xe', 'Tuyến đường', 'Biển số xe']) {
            await ff(page, lb).locator('.select2-selection').first().click().catch(() => {});
            await page.waitForTimeout(700);
            const opts = await page.locator('.select2-results__option:visible').allTextContents();
            log('DS ' + lb + ' (' + opts.length + '):', opts.slice(0, 12));
            await page.keyboard.press('Escape');
            await page.waitForTimeout(300);
        }
    },
    async report(page) {
        await year(page);
        await shot(page, '03_report');
        await shot(page, '03_report_full', { fullPage: true });
        await shotEl(page, page.locator('.ptr-table').first(), '03b_table');
        await shotEl(page, page.locator('section.rsum').first(), '03c_summary');
        fs.writeFileSync(path.join(C.SHOTS, '_report_rows.txt'), (await rowsOf(page)).join('\n'));
        fs.writeFileSync(path.join(C.SHOTS, '_report.txt'), await page.locator('body').innerText());
        log('Chân bảng:', await page.locator('.ptr-table').innerText().then((t) => t.split('\n').slice(-6).join(' / ')));
        await icon(page.locator('.rsum-tb__level-wrap'), 'o_capbung');
        await icon(page.locator('.rsum-tb__sec .rsum-drill'), 'lnk_sochuyen');
        await icon(page.locator('.rsum-caret').first(), 'btn_caret');
        const leaf = page.locator('tr.drv-row--leaf').first();
        await icon(leaf.locator('td.rsum-tb__name a.v2-cell-link'), 'lnk_phieuht');
        await icon(leaf.locator('td[data-col="trip"] a.v2-cell-link, a.v2-cell-link >> nth=1'), 'lnk_chuyenxe');
        log('Link phiếu:', await leaf.locator('a.v2-cell-link').evaluateAll((as) => as.map((a) => a.textContent.trim() + ' -> ' + a.title)));
        await page.locator('.rsum-tb__level-wrap .select2-selection').first().click();
        await page.waitForTimeout(500);
        log('Ô chọn cấp:', await page.locator('.select2-results__option:visible').allTextContents());
        await page.keyboard.press('Escape');
        // thời gian tooltip
        const th = page.locator('thead th[data-col="time"]').first();
        await th.locator('.ptr-info, i, svg').first().hover().catch(() => th.hover());
        await page.waitForTimeout(900);
        await page.screenshot({ path: path.join(C.SHOTS, '04_tip.png') });
        log('Tip cột Thời gian:', await page.locator('.popover:visible').allTextContents());
    },
    async all(page) {
        await year(page, null);
        await shot(page, '03e_all');
        fs.writeFileSync(path.join(C.SHOTS, '_all_rows.txt'), (await rowsOf(page)).join('\n'));
        log('Kỳ Năm nay tất cả:', (await page.locator('.rsum-goal').innerText().catch(() => '')).replace(/\s+/g, ' '));
        log('Phân trang:', await page.locator('.tp-pagination, .ptr-pager, .pagination').first().innerText().catch(() => ''));
        await setLevel(page, 'Chỉ lái xe');
        await shot(page, '03d_level1');
        await shotEl(page, page.locator('.ptr-table').first(), '03d_level1_table');
        // mở 1 lái xe bằng mũi tên
        await page.locator('.rsum-caret').first().click();
        await page.waitForTimeout(1200);
        await shot(page, '03g_caret');
    },
    async tipsum(page) {
        await year(page);
        const tips = [];
        const sels = ['.rsum-goal', '.rsum-blk[data-block="trips"] .rsum-blk__title', '.rsum-blk[data-block="costs"] .rsum-blk__title', '.rsum-blk[data-block="km"] .rsum-blk__title', '.rsum-tb__sec .rsum-tb__name', 'thead th[data-col="name"]', '.drv-company'];
        for (const c of ['time', 'payload', 'category', 'real_car', 'trip', 'road', 'total', 'km_norm', 'km_real', 'km_diff', 'diff_pct']) sels.push(`thead th[data-col="${c}"]`);
        for (const sel of sels) {
            const el = page.locator(sel).first();
            if (!(await el.count())) continue;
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
        try {
            const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 90000 }), modal(page).locator('button', { hasText: 'Xuất Excel danh sách' }).click()]);
            const out = path.join(C.SHOTS, dl.suggestedFilename());
            await dl.saveAs(out);
            log('Excel danh sách:', out);
        } catch (e) {
            log('Không tải được Excel danh sách', e.message.split('\n')[0]);
        }
        await modal(page).locator('button', { hasText: 'In danh sách' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '05d_drill_print_opt');
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(6000);
        await shotM(page, '05e_drill_print');
        log('Bản in danh sách:', (await modal(page).innerText()).slice(0, 400));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(1000);
    },
    async filter(page) {
        // Phiếu hạch toán (ô chữ, Enter)
        await year(page, null);
        const inp = ff(page, 'Phiếu hạch toán').locator('input').first();
        await inp.fill('TPV_HTCXCH_01512');
        await page.waitForTimeout(1500);
        log('Gõ xong chưa Enter - goal:', (await page.locator('.rsum-goal').innerText().catch(() => '')).replace(/\s+/g, ' '));
        await inp.press('Enter');
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
        await shot(page, '07_filter_doc');
        log('Lọc phiếu:', (await page.locator('.rsum-goal').innerText()).replace(/\s+/g, ' '));
        fs.writeFileSync(path.join(C.SHOTS, '_filter_doc_rows.txt'), (await rowsOf(page)).join('\n'));
        // Tuyến đường
        await year(page, null);
        await ff(page, 'Tuyến đường').locator('.select2-selection').first().click();
        await page.waitForTimeout(700);
        const roads = await page.locator('.select2-results__option:visible').allTextContents();
        await page.keyboard.press('Escape');
        log('Tuyến (đầu):', roads.slice(0, 5));
        // Biển số xe: chọn mục thứ 2
        await ff(page, 'Biển số xe').locator('.select2-selection').first().click();
        await page.waitForTimeout(700);
        const plates = await page.locator('.select2-results__option:visible').allTextContents();
        log('Biển số (đầu):', plates.slice(0, 5));
        await page.keyboard.press('Escape');
        // Tải trọng xe — chọn 1
        await ff(page, 'Tải trọng xe').locator('.select2-selection').first().click();
        await page.waitForTimeout(700);
        const pl = page.locator('.select2-results__option:visible');
        log('Tải trọng:', await pl.allTextContents());
        await pl.nth(Math.min(1, (await pl.count()) - 1)).click();
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
        await shot(page, '07b_filter_payload');
        log('Lọc tải trọng:', (await page.locator('.rsum-goal').innerText()).replace(/\s+/g, ' '));
    },
    async advanced(page) {
        await go(page, ROUTE);
        await page.locator('button:visible', { hasText: /tìm kiếm nâng cao/i }).first().click();
        await page.waitForTimeout(1200);
        await shot(page, '08c_hide_adv');
        log('Sau khi bấm ẩn nâng cao - nhãn:', (await page.locator('.ff:visible .ff__text').allTextContents()).map((x) => x.trim()));
        await icon(page.locator('button:visible', { hasText: /tìm kiếm nâng cao/i }), 'btn_hiennangcao');
        await page.locator('button:visible', { hasText: /tìm kiếm nâng cao/i }).first().click();
        await page.waitForTimeout(800);
        await page.locator('button:visible', { hasText: 'Cài đặt bộ lọc' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '08d_filter_setting');
        log('Cài đặt bộ lọc:', (await modal(page).innerText()).slice(0, 600));
        await page.keyboard.press('Escape'); // KHÔNG bấm Lưu
        await page.waitForTimeout(600);
        if (await page.locator('.modal.show:visible').count()) await modal(page).locator('button', { hasText: /Đóng|Hủy/ }).last().click().catch(() => {});
    },
    async link(page, ctx) {
        // mở từ Báo cáo tổng hợp (bấm tên lái xe)
        await go(page, SUMMARY);
        await pick(page, 'Kỳ', 'Năm nay');
        const [np] = await Promise.all([ctx.waitForEvent('page'), rowOf(page, DRIVER).locator('a.v2-cell-link').first().click()]);
        await np.setViewportSize({ width: 1440, height: 900 });
        await np.waitForLoadState('networkidle').catch(() => {});
        await np.waitForTimeout(5000);
        log('Tab mới:', np.url().replace(/^https?:\/\/[^/]+/, ''));
        await np.mouse.move(720, 897);
        await np.screenshot({ path: path.join(C.SHOTS, '06_link.png') });
        log('Tab mới - dòng kỳ:', (await np.locator('.rsum-goal').innerText().catch(() => '')).replace(/\s+/g, ' '));
        await np.close();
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
    },
    async print(page) {
        await year(page);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '09_print_opt');
        log('Cửa sổ In:', (await modal(page).innerText()).slice(0, 900));
        await icon(modal(page).locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in_modal');
        await icon(modal(page).locator('button', { hasText: 'Hủy' }), 'btn_huy');
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(8000);
        await shotM(page, '10_print');
        log('Bản in:', (await modal(page).innerText()).slice(0, 500));
        await page.keyboard.press('Escape');
        await page.waitForTimeout(1000);
        await page.locator('button:visible', { hasText: 'In báo cáo' }).click();
        await page.waitForTimeout(1500);
        await modal(page).getByText('In danh sách chuyến xe', { exact: true }).first().click();
        await page.waitForTimeout(800);
        await shotM(page, '09b_print_opt_list');
        await modal(page).locator('button', { hasText: /^\s*In\s*$/ }).last().click();
        await page.waitForTimeout(8000);
        await shotM(page, '10b_print_list');
        await page.keyboard.press('Escape');
    },
    async exportx(page) {
        await year(page);
        const t = Date.now();
        const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 90000 }), page.locator('button:visible', { hasText: 'Xuất Excel' }).first().click()]);
        const out = path.join(C.SHOTS, dl.suggestedFilename());
        await dl.saveAs(out);
        log('Excel:', out, 'ms:', Date.now() - t);
        log('Có cửa sổ mở sau khi bấm?', await page.locator('.modal.show:visible').count());
    },
    async colcfg(page) {
        await go(page, ROUTE);
        await page.locator('button[title="Cấu hình cột hiển thị"]').click();
        await page.waitForTimeout(1500);
        await shotM(page, '12_colcfg');
        log('Tuỳ chỉnh cột:', (await modal(page).innerText()).slice(0, 800));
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
