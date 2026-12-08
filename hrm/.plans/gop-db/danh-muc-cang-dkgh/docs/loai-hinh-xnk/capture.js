// Chụp ảnh SRS + HDSD màn "Danh sách loại hình XNK" trên DEV (dev-hrm). Khuôn: danh-muc-kho/docs/warehouses/capture.js.
// AN TOÀN (dev dùng chung): KHÔNG bấm xác nhận Lưu / Xóa / Khóa / Mở khóa / Import.
//   Mở popup -> chụp -> Đóng / Hủy. Import chỉ Load lên bảng + Validate (Validate không ghi dữ liệu).
//   Ảnh Mở khóa / Xóa: dev không có bản ghi Khóa / bản ghi chưa dùng thì đổi TẠM JSON trả về trên trình duyệt (ghi rõ ảnh giả lập).
// Đăng nhập: tự đăng nhập ở trang /login (openDev đôi khi lỗi "navigation interrupted" — BRIEF_DOT5), lưu .dev_state.json
//   trong thư mục này; XOÁ file đó khi xong.
// Chạy: C:/Users/Legion/AppData/Local/nvm/v24.6.0/node.exe capture.js [bước ...]
//   Không truyền bước = chạy mọi bước trừ template/import/probe.
const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/Legion/AppData/Local/nvm/v24.6.0/node_modules/@playwright/mcp/node_modules/playwright');

const PW_DEV = path.join(__dirname, '..', '..', '..', 'phieu-theo-form-quoc-gia', 'pw_dev.js');
const SRC = fs.readFileSync(PW_DEV, 'utf8');
const DEV = /const DEV = '([^']+)'/.exec(SRC)[1];
const EMAIL = /const EMAIL = '([^']+)'/.exec(SRC)[1];
const PASS = /const PASS = '([^']+)'/.exec(SRC)[1];
const STATE = path.join(__dirname, '.dev_state.json');

const CFG = {
    route: '/purchase/import-export-types',
    nhom: 'Danh mục',
    muc: 'Danh sách loại hình XNK',
    search: 'Tìm theo mã, tên loại hình',
    filters: [
        ['Khai kết hợp', 'o_khaikethop'],
        ['Trạng thái', 'o_trangthai'],
        ['Người cập nhật', 'o_nguoicapnhat'],
    ],
    historyCode: 'A11',
    // Lịch sử giả lập TRÊN TRÌNH DUYỆT nếu bản ghi chưa có lịch sử thật (đặt khi bước findhist không tìm thấy).
    mockHistory: [
        { id: 3, action: 'update', action_label: 'Thay đổi thông tin', action_group: 'update', action_color: '#2563eb',
          actor_id: 13, actor_dept_code: 'CTV_NV', actor_code: 'DNS01', actor_name: 'DNS Admin', department_name: 'PHÒNG CỘNG TÁC VIÊN_NV',
          note: null, changes: [{ field: 'Khai kết hợp', old: 'Không', new: 'Có' }],
          created_at: '05/12/2026 10:21', created_at_raw: '2026-12-05 10:21:00' },
        { id: 2, action: 'update', action_label: 'Thay đổi thông tin', action_group: 'update', action_color: '#2563eb',
          actor_id: 13, actor_dept_code: 'CTV_NV', actor_code: 'DNS01', actor_name: 'DNS Admin', department_name: 'PHÒNG CỘNG TÁC VIÊN_NV',
          note: null, changes: [{ field: 'Ghi chú', old: '', new: 'Áp dụng cho hàng nhập kinh doanh' }],
          created_at: '04/12/2026 09:15', created_at_raw: '2026-12-04 09:15:00' },
        { id: 1, action: 'create', action_label: 'Tạo mới', action_group: 'create', action_color: '#16a34a',
          actor_id: 13, actor_dept_code: 'CTV_NV', actor_code: 'DNS01', actor_name: 'DNS Admin', department_name: 'PHÒNG CỘNG TÁC VIÊN_NV',
          note: null, changes: [], created_at: '03/12/2026 14:04', created_at_raw: '2026-12-03 14:04:00' },
    ],
    historyApi: /\/api\/v1\/catalog-histories\/import_export_types\/\d+(\?|$)/,
    lockConfirmId: '#confirm-lock-purchase-import-export-type',
    unlockConfirmId: '#confirm-unlock-purchase-import-export-type',
    deleteConfirmId: '#confirm-delete-purchase-import-export-type',
    apiList: /\/api\/v1\/purchase\/import-export-types\?/,
    importFile: path.join(__dirname, 'hdsd_shots', 'import_test.xlsx'),
};
const SHOTS = path.join(__dirname, 'hdsd_shots');
const ICONS = path.join(SHOTS, 'icons');
fs.mkdirSync(ICONS, { recursive: true });
const ONLY = process.argv.slice(2);
const HIST_FILE = path.join(SHOTS, '_hist_code.txt');
if (fs.existsSync(HIST_FILE)) {
    CFG.historyCode = fs.readFileSync(HIST_FILE, 'utf8').trim();
    CFG.mockHistory = null; // có bản ghi có lịch sử thật
}

async function open() {
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        deviceScaleFactor: 2,
        storageState: fs.existsSync(STATE) ? STATE : undefined,
        acceptDownloads: true,
    });
    const page = await ctx.newPage();
    await page.goto(DEV + CFG.route).catch(() => {});
    await page.waitForTimeout(4000);
    if (page.url().includes('/login')) {
        await page.goto(DEV + '/login').catch(() => {});
        await page.locator('input[type=password]').waitFor({ timeout: 30000 });
        await page.fill('#emailaddress, input[type=email], input[name=email]', EMAIL);
        await page.fill('#password, input[type=password]', PASS);
        await page.keyboard.press('Enter');
        await page.waitForURL((u) => !String(u).includes('/login'), { timeout: 60000 });
        await page.waitForLoadState('networkidle').catch(() => {});
        await ctx.storageState({ path: STATE });
    }
    return { browser, ctx, page };
}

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
const act = (row, title) => row.locator(`span[title="${title}"] button, button[title="${title}"]`);
/** Đổi TẠM JSON danh sách trên trình duyệt (không ghi gì vào hệ thống). fn(rows) sửa tại chỗ. */
async function fakeList(page, fn) {
    await page.route(CFG.apiList, async (route) => {
        const res = await route.fetch();
        const j = await res.json();
        if (j.data && j.data.length) fn(j.data);
        await route.fulfill({ response: res, json: j });
    });
}

async function searchCode(page, code) {
    await page.locator(`input[placeholder="${CFG.search}"]`).fill(code);
    await page.keyboard.press('Enter');
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(3000);
}

const steps = {
    async probe(page) {
        await go(page);
        console.log('URL', page.url());
        console.log((await page.locator('body').innerText()).slice(0, 3000));
        const n = await page.locator('tbody tr').count();
        for (let i = 0; i < n; i++) console.log('ROW', i, (await page.locator('tbody tr').nth(i).innerHTML()).replace(/\s+/g, ' ').slice(0, 1500));
    },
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
        fs.writeFileSync(path.join(SHOTS, '_list_text.txt'), await page.locator('body').innerText());
        await icon(page.locator(`input[placeholder="${CFG.search}"]`).locator('xpath=..'), 'o_timnhanh');
        await icon(page.locator('button', { hasText: 'Tìm kiếm nâng cao' }), 'btn_timkiemnangcao');
        await icon(page.locator('button', { hasText: /^\s*Tìm kiếm\s*$/ }), 'btn_timkiem');
        await icon(page.locator('button', { hasText: 'Làm mới' }), 'btn_lammoi');
        await icon(page.locator('button', { hasText: /^\s*Tạo mới\s*$/ }), 'btn_taomoi');
        await icon(page.locator('button', { hasText: /^\s*In\s*$/ }), 'btn_in');
        await icon(page.locator('button', { hasText: 'Import Excel' }), 'btn_import');
        await icon(page.locator('button', { hasText: 'Xuất Excel' }), 'btn_xuatexcel');
        await icon(page.locator('button[title="Cấu hình cột hiển thị"]'), 'btn_cauhinhcot');
        await page.locator('button', { hasText: 'Tìm kiếm nâng cao' }).first().click();
        await page.waitForTimeout(1500);
        await shot(page, '02_filter');
        for (const [lb, nm] of CFG.filters) {
            if (await ff(page, lb).count()) await icon(ff(page, lb), nm);
            else console.log('thiếu ô lọc', lb);
        }
    },
    async rows(page) {
        // Dev: mọi loại hình đều đã có tờ khai dùng (không có nút Xóa) -> GIẢ LẬP 1 dòng chưa dùng để chụp nút Xóa + hộp xác nhận
        let faked = false;
        await fakeList(page, (rows) => {
            if (!rows.some((r) => r.is_can_delete)) {
                const r = rows.find((x) => Number(x.status) === 1) || rows[0];
                r.is_can_delete = true;
                faked = true;
            }
        });
        await go(page);
        console.log('giả lập 1 dòng chưa dùng (có nút Xóa):', faked);
        fs.writeFileSync(path.join(SHOTS, '_rows_fake.txt'), String(faked));
        const full = page.locator('tbody tr').filter({ has: page.locator('[title="Xóa"]') }).first();
        await page.screenshot({ path: path.join(SHOTS, '03_rows.png') });
        await icon(act(full, 'Sửa'), 'btn_sua');
        await icon(act(full, 'Xóa'), 'btn_xoa');
        const more = full.locator('button[title="Hành động khác"]');
        if (await more.count()) {
            await icon(more, 'btn_bacham_row');
            await more.click();
            await page.waitForTimeout(800);
            const menu = page.locator('.v2-row-actions__menu:visible').first();
            await icon(menu.locator('button[title="Khóa"]'), 'item_khoa');
            await icon(menu.locator('button[title="Lịch sử"]'), 'item_lichsu');
            await page.screenshot({ path: path.join(SHOTS, '03_rowmenu.png') });
            await menu.locator('button[title="Khóa"]').click();
        } else {
            await act(full, 'Khóa').first().click();
        }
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
        await page.unroute(CFG.apiList);
        // dòng thật (không có Xóa): Sửa / Khóa / Lịch sử hiện thẳng
        await go(page);
        await page.screenshot({ path: path.join(SHOTS, '03_rows_real.png') });
        const plain = page.locator('tbody tr').filter({ has: page.locator('[title="Khóa"]') }).first();
        if (await plain.count()) {
            await icon(act(plain, 'Khóa'), 'btn_khoa_row');
            await icon(act(plain, 'Lịch sử'), 'btn_lichsu_row');
        } else console.log('không có dòng Khóa hiện thẳng');
    },
    async unlock(page) {
        let faked = false;
        await fakeList(page, (rows) => {
            if (!rows.some((r) => Number(r.status) === 0)) {
                const r = rows[rows.length - 1];
                Object.assign(r, { status: 0, status_text: 'Khóa', is_locked: true, is_can_delete: false });
                faked = true;
            }
        });
        await go(page);
        console.log('đổi tạm 1 dòng sang Khóa (chỉ trình duyệt):', faked);
        fs.writeFileSync(path.join(SHOTS, '_unlock_fake.txt'), String(faked));
        await page.screenshot({ path: path.join(SHOTS, '04_locked_row.png') });
        const row = page.locator('tbody tr').filter({ has: page.locator('[title="Mở khóa"]') }).first();
        await icon(act(row, 'Mở khóa'), 'btn_mokhoa_row');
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
        await page.locator('button', { hasText: /^\s*Tạo mới\s*$/ }).first().click();
        await page.waitForTimeout(2500);
        await shotM(page, '10_create');
        const m = modal(page);
        await icon(m.locator('button', { hasText: /^\s*Lưu\s*$/ }), 'btn_luu');
        await icon(m.locator('button', { hasText: 'Lưu và tiếp tục' }), 'btn_luutieptuc');
        await icon(m.locator('button', { hasText: /^\s*Đóng\s*$/ }), 'btn_dong');
        fs.writeFileSync(path.join(SHOTS, '_create_text.txt'), await m.innerText({ timeout: 5000 }).catch(() => ''));
        // lỗi định dạng mã báo ngay khi gõ (KHÔNG bấm Lưu)
        await m.locator('input[name="code"]').click();
        await page.keyboard.type('Loại @01', { delay: 40 });
        await page.waitForTimeout(800);
        await shotM(page, '11_code_error');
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
    /** Tìm bản ghi CÓ lịch sử -> ghi mã vào _hist_code.txt */
    async findhist(page) {
        await go(page);
        const n = await page.locator('tbody tr').count();
        for (let i = 0; i < n; i++) {
            const row = page.locator('tbody tr').nth(i);
            const code = (await row.locator('button.v2-cell-link').innerText()).trim();
            if (await act(row, 'Lịch sử').count()) await act(row, 'Lịch sử').first().click();
            else {
                await row.locator('button[title="Hành động khác"]').click();
                await page.waitForTimeout(500);
                await page.locator('.v2-row-actions__menu:visible button[title="Lịch sử"]').first().click();
            }
            await page.waitForTimeout(3000);
            const txt = await modal(page).innerText();
            await closeModal(page, /^\s*Đóng\s*$/);
            if (!txt.includes('Chưa có lịch sử')) {
                console.log('bản ghi có lịch sử:', code);
                fs.writeFileSync(path.join(SHOTS, '_hist_code.txt'), code);
                return;
            }
        }
        console.log('KHÔNG tìm thấy bản ghi có lịch sử');
    },
    async edit(page) {
        await go(page);
        await searchCode(page, CFG.historyCode);
        await act(rowOf(page, CFG.historyCode), 'Sửa').first().click();
        await page.waitForTimeout(3000);
        await shotM(page, '12_edit');
        fs.writeFileSync(path.join(SHOTS, '_edit_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
        // chưa sửa gì -> đóng ngay; nếu vẫn hiện hộp chưa lưu thì Thoát
        const um = page.locator('.modal.show:visible').filter({ hasText: 'Thông tin chưa lưu' });
        if (await um.count()) {
            console.log('CẢNH BÁO: Sửa chưa đổi gì mà vẫn hỏi Thông tin chưa lưu');
            await um.last().locator('button', { hasText: /^\s*Thoát\s*$/ }).click();
        }
    },
    async detail(page) {
        await mockHistory(page);
        await go(page);
        await searchCode(page, CFG.historyCode);
        await page.locator('button.v2-cell-link', { hasText: CFG.historyCode }).first().click();
        await page.waitForTimeout(4000);
        await shotM(page, '17_detail');
        const xem = modal(page).locator('button', { hasText: 'Xem lịch sử' });
        if (await xem.count()) {
            await icon(xem, 'btn_xemlichsu');
            await xem.first().click();
            await page.waitForTimeout(3000);
            await shotM(page, '17b_detail_history');
        }
        fs.writeFileSync(path.join(SHOTS, '_detail_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
    },
    async history(page) {
        await mockHistory(page);
        await go(page);
        await searchCode(page, CFG.historyCode);
        const row = rowOf(page, CFG.historyCode);
        if (await act(row, 'Lịch sử').count()) await act(row, 'Lịch sử').first().click();
        else {
            await row.locator('button[title="Hành động khác"]').click();
            await page.waitForTimeout(600);
            await page.locator('.v2-row-actions__menu:visible button[title="Lịch sử"]').first().click();
        }
        await page.waitForTimeout(3500);
        await shotM(page, '16_history');
        fs.writeFileSync(path.join(SHOTS, '_history_text.txt'), await modal(page).innerText());
        await closeModal(page, /^\s*Đóng\s*$/);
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
        // Xuất file thật (chỉ đọc) để đối chiếu tiêu đề + cột
        const [dl] = await Promise.all([
            page.waitForEvent('download', { timeout: 60000 }).catch(() => null),
            m.locator('button', { hasText: 'Xuất file' }).click(),
        ]);
        if (dl) {
            await dl.saveAs(path.join(SHOTS, 'export.xlsx'));
            console.log('file xuất:', dl.suggestedFilename());
        }
        await page.waitForTimeout(1500);
        if (await modal(page).count()) await closeModal(page, /^\s*Đóng\s*$/);
    },
    async print(page) {
        await go(page);
        await page.locator('button', { hasText: /^\s*In\s*$/ }).first().click();
        await page.waitForTimeout(6000);
        await shot(page, '24_print');
        const m = page.locator('.modal.show:visible').last();
        if (await m.count()) {
            fs.writeFileSync(path.join(SHOTS, '_print_text.txt'), await m.innerText().catch(() => ''));
            const btns = m.locator('button');
            const k = await btns.count();
            const names = [];
            for (let i = 0; i < k; i++) names.push(((await btns.nth(i).innerText().catch(() => '')) || (await btns.nth(i).getAttribute('title')) || '').trim());
            console.log('nút trong xem trước In:', names);
            const inBtn = m.locator('button', { hasText: /^\s*In\s*$/ });
            if (await inBtn.count()) await icon(inBtn, 'btn_in_preview');
            await closeModal(page, /^\s*(Đóng|Hủy)\s*$/);
        } else console.log('không thấy popup xem trước In');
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
        await page.waitForTimeout(7000);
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
    const { browser, page } = await open();
    try {
        for (const [k, f] of Object.entries(steps)) {
            if (ONLY.length && !ONLY.includes(k)) continue;
            if (!ONLY.length && ['template', 'import', 'findhist', 'probe'].includes(k)) continue;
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
