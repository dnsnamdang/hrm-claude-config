// Chụp ảnh SRS + HDSD màn Danh mục điều kiện giao hàng trên DEV (dev-hrm). Khuôn: danh-muc-kho/docs/warehouses/capture.js
// AN TOÀN (dev dùng chung): KHÔNG bấm xác nhận Lưu / Xóa / Khóa / Mở khóa / Import.
//   Mở popup -> chụp -> Đóng / Hủy. Import chỉ Load lên bảng + Validate (Validate không ghi dữ liệu).
//   Ảnh Mở khóa: nếu không có bản ghi Khóa thì đổi TẠM trạng thái 1 dòng trong JSON trả về trên trình duyệt.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
//   Không truyền bước = chạy mọi bước trừ template/import/findhist.
const fs = require('fs');
const path = require('path');
const { open, DEV } = require('../../../danh-muc-kho/docs/_capture_login.js');

const CFG = {
    route: '/purchase/shipping-conditions',
    nhom: 'Danh mục',
    muc: 'Điều kiện giao hàng',
    search: 'Tìm theo mã, tên điều kiện giao hàng',
    filters: [
        ['Trạng thái', 'o_trangthai'],
        ['Người cập nhật', 'o_nguoicapnhat'],
    ],
    // bản ghi CÓ lịch sử: bước `findhist` tự tìm, ghi vào hdsd_shots/_hist_code.txt
    historyCode: null,
    editCode: null, // null = lấy dòng Hoạt động đầu tiên có nút Sửa
    mockHistory: null, // đặt mảng mốc giả lập nếu dev không có bản ghi nào có lịch sử
    historyApi: /\/api\/v1\/catalog-histories\/shipping_conditions\/\d+(\?|$)/,
    lockConfirmId: '#confirm-lock-purchase-shipping-condition',
    unlockConfirmId: '#confirm-unlock-purchase-shipping-condition',
    deleteConfirmId: '#confirm-delete-purchase-shipping-condition',
    apiList: /\/api\/v1\/purchase\/shipping-conditions\?/,
    importFile: path.join(__dirname, 'hdsd_shots', 'import_test.xlsx'),
    lockedStatus: 2,
};
const SHOTS = path.join(__dirname, 'hdsd_shots');
const ICONS = path.join(SHOTS, 'icons');
fs.mkdirSync(ICONS, { recursive: true });
const ONLY = process.argv.slice(2);
const HIST_FILE = path.join(SHOTS, '_hist_code.txt');
if (fs.existsSync(HIST_FILE)) CFG.historyCode = fs.readFileSync(HIST_FILE, 'utf8').trim();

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
// Tài khoản dev đã lưu cấu hình cột riêng (bật Người/Ngày cập nhật) -> trên trình duyệt trả cấu hình rỗng để ảnh
// ra đúng BỘ CỘT MẶC ĐỊNH của màn (không ghi gì lên hệ thống).
let colRouted = false;
async function go(page, url = CFG.route) {
    if (!colRouted) {
        colRouted = true;
        await page.route(/column-customizations\/detail/, (route) =>
            route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ code: 200, message: 'success', data: {} }) })
        );
    }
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
const rowOf = (page, code) =>
    page
        .locator('tbody tr')
        .filter({ has: page.locator('button.v2-cell-link', { hasText: new RegExp('^\\s*' + esc(code) + '\\s*$') }) })
        .first();
const ff = (page, label) =>
    page.locator('.ff').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + esc(label) + '\\s*$') }) });
async function mockHistory(page) {
    if (!CFG.mockHistory) return;
    await page.route(CFG.historyApi, (route) =>
        route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ code: 200, message: 'success', data: CFG.mockHistory }) })
    );
}
const act = (row, title) => row.locator(`span[title="${title}"] button`);

async function searchCode(page, code) {
    await page.locator(`input[placeholder="${CFG.search}"]`).fill(code);
    await page.keyboard.press('Enter');
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(3000);
}
async function openHistory(page, row) {
    if (await act(row, 'Lịch sử').count()) await act(row, 'Lịch sử').first().click();
    else {
        await row.locator('button[title="Hành động khác"]').click();
        await page.waitForTimeout(600);
        await page.locator('.v2-row-actions__menu:visible button[title="Lịch sử"]').first().click();
    }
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
        await icon(page.locator(`input[placeholder="${CFG.search}"]`).locator('xpath=..'), 'o_timnhanh');
        // màn chỉ 2 ô lọc, nằm gọn 1 hàng -> không có nút Tìm kiếm nâng cao / Cài đặt bộ lọc
        const adv = page.locator('button', { hasText: 'Tìm kiếm nâng cao' });
        if (await adv.count()) await icon(adv, 'btn_timkiemnangcao');
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        const cdb = page.locator('button', { hasText: 'Cài đặt bộ lọc' });
        if (await cdb.count()) await icon(cdb, 'btn_caidatboloc');
        await icon(page.locator('button', { hasText: 'Tạo mới' }), 'btn_taomoi');
        await icon(page.locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Import Excel' }), 'btn_import');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        if (await adv.count()) {
            await adv.first().click();
            await page.waitForTimeout(1500);
            await shot(page, '02_filter');
        }
        for (const [lb, nm] of CFG.filters) {
            if (await ff(page, lb).count()) await icon(ff(page, lb), nm);
            else console.log('thiếu ô lọc', lb);
        }
        fs.writeFileSync(path.join(SHOTS, '_list_text.txt'), await page.locator('body').innerText());
    },
    async rows(page) {
        await go(page);
        // dòng đủ 4 nút: Sửa, Xóa + "…" (Khóa, Lịch sử)
        const full = page
            .locator('tbody tr')
            .filter({ has: page.locator('span[title="Xóa"]') })
            .filter({ has: page.locator('button[title="Hành động khác"]') })
            .first();
        console.log('dòng có Xóa:', await full.count());
        await icon(act(full, 'Sửa'), 'btn_sua');
        await icon(act(full, 'Xóa'), 'btn_xoa');
        await icon(full.locator('button[title="Hành động khác"]'), 'btn_bacham_row');
        await full.locator('button[title="Hành động khác"]').click();
        await page.waitForTimeout(800);
        const menu = page.locator('.v2-row-actions__menu:visible').first();
        await icon(menu.locator('button[title="Khóa"]'), 'item_khoa');
        await icon(menu.locator('button[title="Lịch sử"]'), 'item_lichsu');
        await page.screenshot({ path: path.join(SHOTS, '03_rowmenu.png') });
        await menu.locator('button[title="Khóa"]').click();
        await page.waitForTimeout(1200);
        await shotM(page, '14_lock', page.locator(CFG.lockConfirmId + ' .modal-content'));
        const cm = page.locator(CFG.lockConfirmId);
        await icon(cm.locator('button', { hasText: /^\s*Khóa\s*$/ }), 'btn_confirm_khoa');
        await icon(cm.locator('button', { hasText: /^\s*Hủy\s*$/ }), 'btn_huy_confirm');
        fs.writeFileSync(path.join(SHOTS, '_lock_text.txt'), await cm.innerText());
        await cm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(1000);
        await act(full, 'Xóa').first().click();
        await page.waitForTimeout(1200);
        await shotM(page, '13_delete', page.locator(CFG.deleteConfirmId + ' .modal-content'));
        const dm = page.locator(CFG.deleteConfirmId);
        await icon(dm.locator('button', { hasText: /^\s*Xóa\s*$/ }), 'btn_confirm_xoa');
        fs.writeFileSync(path.join(SHOTS, '_delete_text.txt'), await dm.innerText());
        await dm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(1000);
        // dòng không có Xóa (đang được dùng): Khóa / Lịch sử hiện thẳng
        const plain = page
            .locator('tbody tr')
            .filter({ hasNot: page.locator('span[title="Xóa"]') })
            .filter({ has: page.locator('span[title="Khóa"]') })
            .first();
        if (await plain.count()) {
            await icon(act(plain, 'Khóa'), 'btn_khoa_row');
            await icon(act(plain, 'Lịch sử'), 'btn_lichsu_row');
        } else console.log('không có dòng Khóa hiện thẳng');
    },
    async unlock(page) {
        let faked = false;
        await page.route(CFG.apiList, async (route) => {
            const res = await route.fetch();
            const j = await res.json();
            if (j.data && j.data.length && !j.data.some((r) => Number(r.status) === CFG.lockedStatus)) {
                const r = j.data.find((x) => !x.is_can_delete) || j.data[0];
                Object.assign(r, { status: CFG.lockedStatus, status_text: 'Khóa', is_locked: true, is_can_delete: false });
                faked = true;
            }
            await route.fulfill({ response: res, json: j });
        });
        await go(page);
        console.log('đổi tạm 1 dòng sang Khóa (chỉ trình duyệt):', faked);
        fs.writeFileSync(path.join(SHOTS, '_unlock_faked.txt'), String(faked));
        const row = page.locator('tbody tr').filter({ has: page.locator('span[title="Mở khóa"]') }).first();
        await icon(act(row, 'Mở khóa'), 'btn_mokhoa_row');
        await row.screenshot({ path: path.join(SHOTS, '15b_locked_row.png') });
        await act(row, 'Mở khóa').first().click();
        await page.waitForTimeout(1200);
        await shotM(page, '15_unlock', page.locator(CFG.unlockConfirmId + ' .modal-content'));
        const cm = page.locator(CFG.unlockConfirmId);
        await icon(cm.locator('button', { hasText: /^\s*Mở khóa\s*$/ }), 'btn_confirm_mokhoa');
        fs.writeFileSync(path.join(SHOTS, '_unlock_text.txt'), await cm.innerText());
        await cm.locator('button', { hasText: /^\s*Hủy\s*$/ }).click();
        await page.waitForTimeout(800);
        await page.unroute(CFG.apiList);
    },
    async create(page) {
        await go(page);
        await page.locator('button', { hasText: 'Tạo mới' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '10_create');
        const m = modal(page);
        fs.writeFileSync(path.join(SHOTS, '_create_text.txt'), await m.innerText({ timeout: 5000 }).catch(() => ''));
        await icon(m.locator('button', { hasText: /^\s*Lưu\s*$/ }), 'btn_luu');
        await icon(m.locator('button', { hasText: 'Lưu và tiếp tục' }), 'btn_luutieptuc');
        await icon(m.locator('button', { hasText: /^\s*Đóng\s*$/ }), 'btn_dong');
        // gõ Mã sai định dạng -> báo đỏ realtime (KHÔNG bấm Lưu)
        await m.locator('input[name="code"]').click();
        await page.keyboard.type('fob @1', { delay: 60 });
        await m.locator('input[name="name"]').click();
        await page.keyboard.type('Giao hàng tài liệu mẫu', { delay: 30 });
        await page.waitForTimeout(1200);
        await shotM(page, '11_code_error');
        fs.writeFileSync(path.join(SHOTS, '_code_error_text.txt'), await m.innerText({ timeout: 5000 }).catch(() => ''));
        // đóng khi đã nhập -> hộp "Thông tin chưa lưu"; Thoát = đóng không lưu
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
    /** Tìm bản ghi CÓ lịch sử (duyệt 2 trang đầu) -> ghi tên vào _hist_code.txt */
    async findhist(page) {
        await go(page);
        for (let p = 1; p <= 2; p++) {
            if (p > 1) {
                await page.locator('.pagination button, .pagination a, button', { hasText: new RegExp('^\\s*' + p + '\\s*$') }).last().click();
                await page.waitForTimeout(3000);
            }
            const n = await page.locator('tbody tr').count();
            for (let i = 0; i < n; i++) {
                const row = page.locator('tbody tr').nth(i);
                const code = (await row.locator('button.v2-cell-link').innerText()).trim();
                await openHistory(page, row);
                await page.waitForTimeout(2500);
                const txt = await modal(page).innerText();
                await closeModal(page, /^\s*Đóng\s*$/);
                const n2 = (txt.match(/Người thực hiện/g) || []).length;
                if (!txt.includes('Chưa có lịch sử') && n2 >= 2) {
                    console.log('bản ghi có lịch sử:', code, n2, 'mốc');
                    fs.writeFileSync(path.join(SHOTS, '_hist_code.txt'), code);
                    return;
                }
            }
        }
        console.log('KHÔNG tìm thấy bản ghi có >= 2 mốc lịch sử ở 2 trang đầu');
    },
    async edit(page) {
        await go(page);
        let er;
        if (CFG.editCode) {
            await searchCode(page, CFG.editCode);
            er = rowOf(page, CFG.editCode);
        } else er = page.locator('tbody tr').filter({ has: page.locator('span[title="Sửa"]') }).first();
        await act(er, 'Sửa').first().click();
        await page.waitForTimeout(2500);
        await shotM(page, '12_edit');
        fs.writeFileSync(path.join(SHOTS, '_edit_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async detail(page) {
        await mockHistory(page);
        await go(page);
        await searchCode(page, CFG.historyCode);
        await page.locator('button.v2-cell-link', { hasText: CFG.historyCode }).first().click();
        await page.waitForTimeout(3500);
        await shotM(page, '17_detail');
        const xem = modal(page).locator('button', { hasText: 'Xem lịch sử' });
        if (await xem.count()) {
            await icon(xem, 'btn_xemlichsu');
            await xem.first().click();
            await page.waitForTimeout(2500);
            await shotM(page, '17b_detail_history');
        }
        fs.writeFileSync(path.join(SHOTS, '_detail_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async history(page) {
        await mockHistory(page);
        await go(page);
        await searchCode(page, CFG.historyCode);
        await openHistory(page, rowOf(page, CFG.historyCode));
        await page.waitForTimeout(3500);
        await shotM(page, '16_history');
        fs.writeFileSync(path.join(SHOTS, '_history_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async print(page) {
        await go(page);
        await page.locator('button', { hasText: /^\s*In\s*$/ }).first().click();
        await page.waitForTimeout(6000);
        await shot(page, '19_print_full');
        const m = modal(page);
        if (await m.count()) {
            await shotM(page, '19_print');
            fs.writeFileSync(path.join(SHOTS, '_print_text.txt'), (await m.innerText()).slice(0, 4000));
            const btns = await m.locator('button').allInnerTexts();
            console.log('nút trong popup in:', btns.map((s) => s.trim()).filter(Boolean));
            const inBtn = m.locator('button', { hasText: /^\s*In\s*$/ });
            if (await inBtn.count()) await icon(inBtn, 'btn_in_popup');
            await closeModal(page, /^\s*(Đóng|Hủy)\s*$/);
        } else console.log('không thấy popup in');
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
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async import(page) {
        await go(page);
        await page.locator('button', { hasText: 'Import Excel' }).first().click();
        await page.waitForTimeout(1500);
        await shotM(page, '21_import_open');
        const m = modal(page);
        for (const [t, n] of [
            ['Chọn file Excel', 'btn_chonfile'],
            ['Tải file mẫu', 'btn_taifilemau'],
        ])
            await icon(m.locator('button', { hasText: t }), n);
        await m.locator('input[type=file]').setInputFiles(CFG.importFile);
        await page.waitForTimeout(1000);
        await icon(m.locator('button', { hasText: 'Load lên bảng' }), 'btn_load');
        await m.locator('button', { hasText: 'Load lên bảng' }).click();
        await page.waitForTimeout(2500);
        await shotM(page, '22_import_loaded');
        await icon(m.locator('button', { hasText: /^\s*Validate\s*$/ }), 'btn_validate');
        await m.locator('button', { hasText: /^\s*Validate\s*$/ }).click();
        await page.waitForTimeout(6000);
        await shotM(page, '23_import_validated');
        fs.writeFileSync(path.join(SHOTS, '_import_text.txt'), await m.innerText());
        const bo = m.locator('button', { hasText: 'Bỏ dòng lỗi' });
        if (await bo.count()) await icon(bo, 'btn_bodongloi');
        const xv = m.locator('button', { hasText: /trạng thái validate/ });
        if (await xv.count()) await icon(xv, 'btn_xoavalidate');
        // Bỏ dòng lỗi (chỉ trên bảng xem trước) để nút Import sáng lên -> cắt icon, KHÔNG bấm
        if (await bo.count()) {
            await bo.first().click();
            await page.waitForTimeout(1200);
            await icon(m.locator('button', { hasText: /^\s*Import\s*$/ }), 'btn_import_modal');
        }
        // KHÔNG bấm Import — đóng popup
        await m.locator('button', { hasText: /^\s*Đóng\s*$/ }).last().click();
        await page.waitForTimeout(1000);
    },
};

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
