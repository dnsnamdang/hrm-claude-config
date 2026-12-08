// Hàm chụp cho Báo cáo chi tiết hiệu quả gộp theo chuyến xe — khung TransportReportPage.
// Chỉ ĐỌC: Tìm kiếm, mở popup, Xuất Excel (file để trong thư mục mình), xem trước In. KHÔNG bấm Lưu ở cửa sổ Tuỳ chỉnh cột.
const fs = require('fs');
const path = require('path');
// Chép từ ../hieu-qua-gop-xe/_cap_common.js (BC hiệu quả gộp xe vận tải). Riêng hàm open(): tự đăng nhập qua /login (brief đợt 5 —
// openDev hay gặp "navigation interrupted by another navigation to /login"), lưu phiên vào .dev_state.json (XOÁ khi xong).
const PW_DEV = 'D:/CompanyProject/hrm/hrm-claude-config/hrm/.plans/gop-db/phieu-theo-form-quoc-gia/pw_dev.js';
const { DEV } = require(PW_DEV);
const { chromium } = require('C:/Users/Legion/AppData/Local/nvm/v24.6.0/node_modules/@playwright/mcp/node_modules/playwright');
const SRC = fs.readFileSync(PW_DEV, 'utf8');
const EMAIL = /const EMAIL = '([^']+)'/.exec(SRC)[1];
const PASS = /const PASS = '([^']+)'/.exec(SRC)[1];

async function open(dir) {
    const stateFile = path.join(dir, '.dev_state.json');
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        viewport: { width: 1440, height: 900 },
        deviceScaleFactor: 2,
        acceptDownloads: true,
        storageState: fs.existsSync(stateFile) ? stateFile : undefined,
    });
    const page = await ctx.newPage();
    if (!fs.existsSync(stateFile)) {
        await page.goto(DEV + '/login');
        await page.locator('input[type=password]').waitFor({ timeout: 60000 });
        await page.fill('#emailaddress, input[type=email], input[name=email]', EMAIL);
        await page.fill('#password, input[type=password]', PASS);
        await page.keyboard.press('Enter');
        await page.waitForURL((u) => !String(u).includes('/login'), { timeout: 60000 });
        await page.waitForLoadState('networkidle').catch(() => {});
        await ctx.storageState({ path: stateFile });
    }
    return { browser, ctx, page };
}

function make(dir) {
    const SHOTS = path.join(dir, 'hdsd_shots');
    const ICONS = path.join(SHOTS, 'icons');
    fs.mkdirSync(ICONS, { recursive: true });
    const LOG = path.join(SHOTS, '_log.txt');
    const log = (...a) => {
        const s = a.map((x) => (typeof x === 'string' ? x : JSON.stringify(x))).join(' ');
        console.log(s);
        fs.appendFileSync(LOG, s + '\n');
    };
    const away = async (page) => {
        await page.mouse.move(720, 897);
        await page.waitForTimeout(500);
    };
    const shot = async (page, name, opts = {}) => {
        await away(page);
        await page.screenshot({ path: path.join(SHOTS, name + '.png'), ...opts });
    };
    const shotEl = async (page, loc, name) => {
        await away(page);
        await loc.screenshot({ path: path.join(SHOTS, name + '.png') });
    };
    const modal = (page) => page.locator('.modal.show:visible .modal-content').last();
    const shotM = async (page, name) => shotEl(page, modal(page), name);
    const icon = async (loc, name) => {
        try {
            await loc.first().scrollIntoViewIfNeeded().catch(() => {});
            await loc.first().screenshot({ path: path.join(ICONS, name + '.png') });
        } catch (e) {
            log('Không cắt được icon', name, e.message.split('\n')[0]);
        }
    };
    const clipIcon = async (page, loc, name, pad = 0, maxX = null) => {
        const b = await loc.first().boundingBox();
        const x = b.x - pad;
        const y = b.y - pad;
        let w = b.width + 2 * pad;
        if (maxX !== null && x + w > maxX) w = maxX - x;
        await page.screenshot({ path: path.join(ICONS, name + '.png'), clip: { x, y, width: w, height: b.height + 2 * pad } });
    };
    const ff = (page, label) =>
        page.locator('.ff:visible').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + label + '\\s*$') }) });
    const pick = async (page, label, text) => {
        await ff(page, label).locator('.select2-selection:visible').first().click();
        await page.waitForTimeout(500);
        const opt = page.locator('.select2-results__option:visible', { hasText: text }).first();
        await opt.waitFor({ timeout: 20000 });
        await opt.click();
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3000);
    };
    const go = async (page, route) => {
        await page.goto(DEV + route);
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(3500);
    };
    const toasts = async (page) => page.locator('.toasted').allTextContents();
    const run = async (steps, only) => {
        const { browser, page, ctx } = await open(dir);
        await page.setViewportSize({ width: 1440, height: 900 });
        try {
            for (const [name, fn] of Object.entries(steps)) {
                if (only.length && !only.includes(name)) continue;
                log('== bước', name);
                try {
                    await fn(page, ctx);
                } catch (e) {
                    log('LỖI bước', name, e.message.split('\n')[0]);
                    await page.screenshot({ path: path.join(SHOTS, '_err_' + name + '.png') }).catch(() => {});
                }
            }
        } finally {
            await browser.close();
        }
    };
    return { SHOTS, ICONS, log, away, shot, shotEl, shotM, modal, icon, clipIcon, ff, pick, go, toasts, run, DEV };
}

module.exports = { make };
