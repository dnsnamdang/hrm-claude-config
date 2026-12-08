// Chụp ảnh SRS + HDSD màn Danh mục địa chỉ lấy hàng trên DEV (dev-hrm). Khuôn: danh-muc-kho/docs/warehouses/capture.js,
// đổi cho màn cây 2 tầng (dòng NCC ▸ dòng địa chỉ) + popup theo NCC nhiều dòng + In.
// AN TOÀN (dev dùng chung): KHÔNG bấm xác nhận Lưu / Xóa / Khóa / Mở khóa / Import.
//   - Popup Tạo mới: chỉ bấm Lưu khi CHƯA chọn nhà cung cấp (popup tự kiểm, không gửi gì lên hệ thống) để chụp lỗi.
//   - Ảnh Mở khóa / popup Sửa có dòng khóa: đổi TẠM trạng thái 1 địa chỉ trong dữ liệu trả về trên trình duyệt.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
const fs = require('fs');
const path = require('path');
const { open, DEV } = require('../../../danh-muc-kho/docs/_capture_login.js');

const CFG = {
    route: '/purchase/pick-up-addresses',
    nhom: 'Danh mục',
    muc: 'Địa chỉ lấy hàng',
    search: 'Tìm theo mã, tên nhà cung cấp, địa điểm giao hàng',
    filters: [
        ['Điều kiện giao hàng', 'o_dkgh'],
        ['Cảng đi', 'o_cangdi'],
        ['Trạng thái', 'o_trangthai'],
        ['Người cập nhật', 'o_nguoicapnhat'],
    ],
    apiList: /\/purchase\/pick-up-addresses\?/,
    apiBySupplier: /\/purchase\/pick-up-addresses\/by-supplier\/\d+/,
    deleteConfirmId: '#confirm-delete-purchase-pick-up-address',
    lockConfirmId: '#confirm-lock-purchase-pick-up-address',
    unlockConfirmId: '#confirm-unlock-purchase-pick-up-address',
    mergeKeyword: '20TTHPGI-27',
    importFile: path.join(__dirname, 'hdsd_shots', 'import_test.xlsx'),
};
const SHOTS = path.join(__dirname, 'hdsd_shots');
const ICONS = path.join(SHOTS, 'icons');
fs.mkdirSync(ICONS, { recursive: true });
const ONLY = process.argv.slice(2);
const HIST_FILE = path.join(SHOTS, '_hist_row.txt'); // số thứ tự dòng địa chỉ (0-based) có lịch sử

const away = async (page) => {
    await page.mouse.move(1435, 895);
    await page.waitForTimeout(600);
};
const shot = async (page, name) => {
    await away(page);
    await page.screenshot({ path: path.join(SHOTS, name + '.png') });
};
const shotM = async (page, name, loc = null) => {
    await away(page);
    const box = loc || page.locator('.modal.show:visible .modal-content').last();
    await box.screenshot({ path: path.join(SHOTS, name + '.png') });
};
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
const modal = (page) => page.locator('.modal.show:visible').last();
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\-]/g, '\\$&');
async function go(page, url = CFG.route) {
    await page.goto(DEV + url);
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.locator('tbody tr').first().waitFor({ timeout: 30000 }).catch(() => {});
    await page.waitForTimeout(3000);
}
async function closeModal(page, text = /^\s*(Đóng|Hủy)\s*$/) {
    const btn = modal(page).locator('button', { hasText: text });
    if (await btn.count()) await btn.last().click();
    else await page.keyboard.press('Escape');
    await page.waitForTimeout(1000);
}
const ff = (page, label) =>
    page.locator('.ff').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + esc(label) + '\\s*$') }) });
const act = (row, title) => row.locator(`span[title="${title}"] button, button[title="${title}"]`).first();
/** Cuộn ngang bảng sang phải để thấy cột Trạng thái + Hành động (STT, Nhà cung cấp dính bên trái). */
async function scrollRight(page) {
    await page.evaluate(() => {
        const t = document.querySelector('table');
        let el = t;
        while (el && !(el.scrollWidth > el.clientWidth + 5 && getComputedStyle(el).overflowX !== 'visible')) el = el.parentElement;
        if (el) el.scrollLeft = el.scrollWidth;
    });
    await page.waitForTimeout(800);
}
const parents = (page) => page.locator('tbody tr.row-parent');
const children = (page) => page.locator('tbody tr.row-child');

/** Đổi TẠM địa chỉ đầu tiên của NCC đầu trang sang Khóa (chỉ trên trình duyệt). */
async function fakeLockedList(page) {
    await page.route(CFG.apiList, async (route) => {
        const res = await route.fetch();
        const j = await res.json();
        const g = (j.data || []).find((x) => x.rows && x.rows.length);
        if (g) Object.assign(g.rows[0], { status: 2, status_text: 'Khóa', is_locked: true, is_can_delete: false });
        await route.fulfill({ response: res, json: j });
    });
}

const steps = {
    async menu(page) {
        await go(page);
        await page.mouse.move(40, 300);
        await page.waitForTimeout(1200);
        await clipIcon(page, page.locator('a.logo').first(), 'menu_phanhe', 12, 218);
        const cat = page.locator('a.cat', { hasText: CFG.nhom }).first();
        await clipIcon(page, cat, 'menu_nhom', 0, 218);
        await cat.click();
        await page.waitForTimeout(1500);
        const item = page.getByText(CFG.muc, { exact: true });
        let el = null;
        for (let i = 0; i < (await item.count()); i++) {
            const b = await item.nth(i).boundingBox();
            if (b && b.x > 230) {
                el = item.nth(i);
                break;
            }
        }
        await clipIcon(page, el.locator('xpath=..'), 'menu_muc', 2);
        await page.screenshot({ path: path.join(SHOTS, '00_menu.png') });
    },
    async list(page) {
        await go(page);
        await shot(page, '01_list');
        await scrollRight(page);
        await shot(page, '01b_list_right');
        await page.evaluate(() => window.scrollTo(0, 0));
        await icon(page.locator(`input[placeholder="${CFG.search}"]`).locator('xpath=..'), 'o_timnhanh');
        await icon(page.locator('button', { hasText: 'Tìm kiếm nâng cao' }), 'btn_timkiemnangcao');
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        await icon(page.locator('button', { hasText: 'Cài đặt bộ lọc' }), 'btn_caidatboloc');
        await icon(page.locator('button', { hasText: 'Tạo mới' }), 'btn_taomoi');
        await icon(page.locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Import Excel' }), 'btn_import');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        const tg = parents(page).first().locator('button.group-toggle-btn');
        await icon(tg, 'btn_thugon');
        await tg.click();
        await page.waitForTimeout(800);
        await icon(parents(page).first().locator('button.group-toggle-btn'), 'btn_morong');
        await shot(page, '03_collapsed');
        await page.locator('button', { hasText: 'Tìm kiếm nâng cao' }).first().click();
        await page.waitForTimeout(1500);
        await shot(page, '02_filter');
        for (const [lb, nm] of CFG.filters) {
            if (await ff(page, lb).count()) await icon(ff(page, lb), nm);
            else console.log('thiếu ô lọc', lb);
        }
    },
    async search(page) {
        await go(page);
        await page.locator(`input[placeholder="${CFG.search}"]`).fill('Shanghai');
        await page.keyboard.press('Enter');
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3500);
        await shot(page, '04_search');
        fs.writeFileSync(path.join(SHOTS, '_search_text.txt'), await page.locator('table').first().innerText());
    },
    async rows(page) {
        await go(page);
        await icon(act(parents(page).first(), 'Sửa'), 'btn_sua');
        const c = children(page).filter({ has: page.locator('[title="Xóa"]') }).first();
        await icon(act(c, 'Xóa'), 'btn_xoa');
        await icon(act(c, 'Khóa'), 'btn_khoa_row');
        await icon(act(c, 'Lịch sử'), 'btn_lichsu_row');
        await act(c, 'Xóa').click();
        await page.waitForTimeout(1200);
        const dm = page.locator(CFG.deleteConfirmId);
        await shotM(page, '13_delete', dm.locator('.modal-content'));
        await icon(dm.locator('button', { hasText: /^\s*Xóa\s*$/ }), 'btn_confirm_xoa');
        await icon(dm.locator('button', { hasText: /^\s*Hủy\s*$/ }), 'btn_huy_confirm');
        fs.writeFileSync(path.join(SHOTS, '_delete_text.txt'), await dm.innerText());
        await dm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(1000);
        await act(c, 'Khóa').click();
        await page.waitForTimeout(1200);
        const cm = page.locator(CFG.lockConfirmId);
        await shotM(page, '14_lock', cm.locator('.modal-content'));
        await icon(cm.locator('button', { hasText: /^\s*Khóa\s*$/ }), 'btn_confirm_khoa');
        fs.writeFileSync(path.join(SHOTS, '_lock_text.txt'), await cm.innerText());
        await cm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(1000);
    },
    async unlock(page) {
        await fakeLockedList(page);
        await go(page);
        const row = children(page).filter({ has: page.locator('[title="Mở khóa"]') }).first();
        await scrollRight(page);
        await shot(page, '05_locked_row');
        await icon(act(row, 'Mở khóa'), 'btn_mokhoa_row');
        await act(row, 'Mở khóa').click();
        await page.waitForTimeout(1200);
        const cm = page.locator(CFG.unlockConfirmId);
        await shotM(page, '15_unlock', cm.locator('.modal-content'));
        await icon(cm.locator('button', { hasText: /^\s*Mở khóa\s*$/ }), 'btn_confirm_mokhoa');
        fs.writeFileSync(path.join(SHOTS, '_unlock_text.txt'), await cm.innerText());
        await cm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(800);
        await page.unroute(CFG.apiList);
    },
    async create(page) {
        await go(page);
        await page.locator('button', { hasText: 'Tạo mới' }).first().click();
        await page.waitForTimeout(2000);
        await shotM(page, '10_create');
        const m = modal(page);
        await icon(m.locator('button', { hasText: /^\s*Lưu\s*$/ }), 'btn_luu');
        await icon(m.locator('button', { hasText: 'Lưu và tiếp tục' }), 'btn_luutieptuc');
        await icon(m.locator('button', { hasText: /^\s*Đóng\s*$/ }), 'btn_dong');
        await icon(m.locator('button', { hasText: 'Thêm địa chỉ lấy hàng' }), 'btn_themdong');
        await icon(m.locator('button[title="Xóa dòng"], [title="Xóa dòng"]'), 'btn_xoadong');
        // Lưu khi CHƯA chọn NCC: popup tự kiểm, KHÔNG gửi gì lên hệ thống
        await m.locator('button', { hasText: /^\s*Lưu\s*$/ }).click();
        await page.waitForTimeout(1500);
        await shotM(page, '11_required_error');
        fs.writeFileSync(path.join(SHOTS, '_create_err_text.txt'), await m.innerText());
        // thêm 1 dòng -> form đã đổi -> Đóng hỏi "Thông tin chưa lưu"
        await m.locator('button', { hasText: 'Thêm địa chỉ lấy hàng' }).click();
        await page.waitForTimeout(600);
        await m.locator('button', { hasText: /^\s*Đóng\s*$/ }).click();
        await page.waitForTimeout(1200);
        const um = page.locator('.modal.show:visible').filter({ hasText: 'Thông tin chưa lưu' }).last();
        await shotM(page, '18_unsaved', um.locator('.modal-content'));
        fs.writeFileSync(path.join(SHOTS, '_unsaved_text.txt'), await um.innerText({ timeout: 5000 }).catch(() => 'KHÔNG HIỆN HỘP'));
        await icon(um.locator('button', { hasText: /^\s*Thoát\s*$/ }), 'btn_thoat');
        await icon(um.locator('button', { hasText: /^\s*Ở lại\s*$/ }), 'btn_olai');
        await um.locator('button', { hasText: /^\s*Thoát\s*$/ }).click();
        await page.waitForTimeout(1200);
    },
    /** Tạo mới chọn NCC đã có địa chỉ -> nạp sẵn (chỉ đọc dữ liệu), rồi Đóng -> Thoát. */
    async merge(page) {
        await go(page);
        await page.locator('button', { hasText: 'Tạo mới' }).first().click();
        await page.waitForTimeout(2000);
        const m = modal(page);
        await m.locator('.select2-selection, .select2-container').first().click();
        await page.waitForTimeout(800);
        await page.locator('.select2-search__field').last().fill(CFG.mergeKeyword);
        await page.waitForTimeout(3000);
        await shotM(page, '10a_create_supplier');
        await page.locator('.select2-results__option', { hasText: CFG.mergeKeyword }).first().click();
        await page.waitForTimeout(3000);
        await shotM(page, '10b_create_merged');
        fs.writeFileSync(path.join(SHOTS, '_merge_text.txt'), await m.innerText());
        await m.locator('button', { hasText: /^\s*Đóng\s*$/ }).click();
        await page.waitForTimeout(1200);
        const um = page.locator('.modal.show:visible').filter({ hasText: 'Thông tin chưa lưu' }).last();
        if (await um.count()) await um.locator('button', { hasText: /^\s*Thoát\s*$/ }).click();
        await page.waitForTimeout(1000);
    },
    async edit(page) {
        await go(page);
        await act(parents(page).first(), 'Sửa').click();
        await page.waitForTimeout(3000);
        await shotM(page, '12_edit');
        fs.writeFileSync(path.join(SHOTS, '_edit_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
        // dòng đang Khóa trong popup Sửa (đổi TẠM dữ liệu trả về)
        await page.route(CFG.apiBySupplier, async (route) => {
            const res = await route.fetch();
            const j = await res.json();
            if (j.data && j.data.rows && j.data.rows.length) Object.assign(j.data.rows[0], { status: 2, status_text: 'Khóa', is_locked: true });
            await route.fulfill({ response: res, json: j });
        });
        await act(parents(page).first(), 'Sửa').click();
        await page.waitForTimeout(3000);
        await m_hover_lock(page);
        await shotM(page, '12b_edit_locked');
        await closeModal(page, /^\s*Đóng\s*$/);
        await page.unroute(CFG.apiBySupplier);
    },
    async detail(page) {
        await go(page);
        await parents(page).first().locator('button.v2-cell-link').click();
        await page.waitForTimeout(3000);
        await shotM(page, '17_detail');
        fs.writeFileSync(path.join(SHOTS, '_detail_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async findhist(page) {
        await go(page);
        const n = await children(page).count();
        for (let i = 0; i < n; i++) {
            await act(children(page).nth(i), 'Lịch sử').click();
            await page.waitForTimeout(2500);
            const txt = await modal(page).innerText();
            await closeModal(page, /^\s*Đóng\s*$/);
            if (!txt.includes('Chưa có lịch sử')) {
                console.log('dòng có lịch sử:', i, txt.slice(0, 200).replace(/\n/g, ' | '));
                fs.writeFileSync(HIST_FILE, String(i));
                return;
            }
        }
        console.log('KHÔNG có dòng có lịch sử ở trang 1');
    },
    async history(page) {
        const i = fs.existsSync(HIST_FILE) ? Number(fs.readFileSync(HIST_FILE, 'utf8')) : 0;
        await go(page);
        await act(children(page).nth(i), 'Lịch sử').click();
        await page.waitForTimeout(3500);
        await shotM(page, '16_history');
        fs.writeFileSync(path.join(SHOTS, '_history_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async print(page) {
        await go(page);
        await page.locator('button', { hasText: /^\s*In\s*$/ }).first().click();
        await page.waitForTimeout(1500);
        await page.locator('.modal.show:visible iframe').first().waitFor({ timeout: 60000 }).catch(() => {});
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(5000);
        await shotM(page, '19_print');
        fs.writeFileSync(path.join(SHOTS, '_print_text.txt'), await modal(page).innerText());
        const btns = await modal(page).locator('button').allInnerTexts();
        console.log('nút cửa sổ in:', JSON.stringify(btns));
        const pIn = modal(page).locator('button', { hasText: /^\s*In\s*$/ });
        if (await pIn.count()) await icon(pIn, 'btn_in_popup');
        await page.keyboard.press('Escape');
    },
    async export(page) {
        await go(page);
        await page.locator('button', { hasText: 'Xuất Excel' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '20_export');
        const m = modal(page);
        await icon(m.locator('button', { hasText: 'Xuất file' }), 'btn_xuatfile');
        await icon(m.locator('button', { hasText: 'Chọn tất cả' }), 'btn_chontatca');
        await icon(m.locator('button', { hasText: 'Bỏ chọn hết' }), 'btn_bochonhet');
        fs.writeFileSync(path.join(SHOTS, '_export_text.txt'), await m.innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async colcfg(page) {
        await go(page);
        await page.locator('button[title="Cấu hình cột hiển thị"]').first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '25_colcfg');
        fs.writeFileSync(path.join(SHOTS, '_colcfg_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async template(page) {
        await go(page);
        await page.locator('button', { hasText: 'Import Excel' }).first().click();
        await page.waitForTimeout(1500);
        const [dl] = await Promise.all([
            page.waitForEvent('download'),
            modal(page).locator('button', { hasText: 'Tải file mẫu' }).click(),
        ]);
        await dl.saveAs(path.join(SHOTS, 'template.xlsx'));
        console.log('file mẫu:', dl.suggestedFilename());
    },
    async import(page) {
        await go(page);
        await page.locator('button', { hasText: 'Import Excel' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '21_import_open');
        const m = modal(page);
        await icon(m.locator('button', { hasText: 'Chọn file Excel' }), 'btn_chonfile');
        await icon(m.locator('button', { hasText: 'Tải file mẫu' }), 'btn_taifilemau');
        await m.locator('input[type=file]').setInputFiles(CFG.importFile);
        await page.waitForTimeout(1000);
        await icon(m.locator('button', { hasText: 'Load lên bảng' }), 'btn_load');
        await m.locator('button', { hasText: 'Load lên bảng' }).click();
        await page.waitForTimeout(2500);
        await shotM(page, '22_import_loaded');
        await icon(m.locator('button', { hasText: /^\s*Validate\s*$/ }), 'btn_validate');
        await m.locator('button', { hasText: /^\s*Validate\s*$/ }).click(); // Validate KHÔNG ghi dữ liệu
        await page.waitForTimeout(6000);
        await shotM(page, '23_import_validated');
        fs.writeFileSync(path.join(SHOTS, '_import_text.txt'), await m.innerText());
        const bo = m.locator('button', { hasText: 'Bỏ dòng lỗi' });
        if (await bo.count()) await icon(bo, 'btn_bodongloi');
        const xv = m.locator('button', { hasText: /trạng thái validate/ });
        if (await xv.count()) await icon(xv, 'btn_xoavalidate');
        if (await bo.count()) {
            await bo.first().click();
            await page.waitForTimeout(1200);
            await icon(m.locator('button', { hasText: /^\s*Import\s*$/ }), 'btn_import_modal');
        }
        // KHÔNG bấm Import
        await m.locator('button', { hasText: /^\s*Đóng\s*$/ }).last().click();
        await page.waitForTimeout(1000);
    },
};

async function m_hover_lock(page) {
    const l = modal(page).locator('.pua-lock').first();
    if (await l.count()) await icon(l.locator('xpath=..'), 'o_dongkhoa');
}

(async () => {
    const { browser, page } = await open(__dirname);
    try {
        for (const [k, f] of Object.entries(steps)) {
            if (ONLY.length && !ONLY.includes(k)) continue;
            if (!ONLY.length && ['template', 'import', 'findhist'].includes(k)) continue;
            console.log('==', k);
            try {
                await f(page);
            } catch (e) {
                console.log('LỖI bước', k, e.message.split('\n')[0]);
            }
        }
    } finally {
        await browser.close();
    }
})().catch((e) => {
    console.error(e);
    process.exit(1);
});
