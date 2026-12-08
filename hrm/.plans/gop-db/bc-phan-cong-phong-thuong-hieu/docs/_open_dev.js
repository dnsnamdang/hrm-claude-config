// Mở trình duyệt headless RIÊNG, đăng nhập dev-hrm (tự đăng nhập trong script — tránh lỗi "navigation interrupted" của
// openDev ghi trong BRIEF_DOT5). Tài khoản đọc từ pw_dev.js (không chép mật khẩu sang file này).
// Phiên lưu ở .dev_state.json trong thư mục docs — XOÁ khi xong việc.
const fs = require('fs');
const path = require('path');
const { chromium } = require('C:/Users/Legion/AppData/Local/nvm/v24.6.0/node_modules/@playwright/mcp/node_modules/playwright');

const PW_DEV = 'D:/CompanyProject/hrm/hrm-claude-config/hrm/.plans/gop-db/phieu-theo-form-quoc-gia/pw_dev.js';
const SRC = fs.readFileSync(PW_DEV, 'utf8');
const EMAIL = /const EMAIL = '([^']+)'/.exec(SRC)[1];
const PASS = /const PASS = '([^']+)'/.exec(SRC)[1];
const DEV = 'https://dev-hrm.eteksofts.com';

async function open(dir, opts = {}) {
    const stateFile = path.join(dir, '.dev_state.json');
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        viewport: { width: opts.w || 1440, height: opts.h || 900 },
        deviceScaleFactor: opts.scale || 2,
        acceptDownloads: true,
        storageState: fs.existsSync(stateFile) ? stateFile : undefined,
    });
    const page = await ctx.newPage();
    await page.goto(DEV + '/login').catch(() => {});
    await page.waitForLoadState('networkidle').catch(() => {});
    await page.waitForTimeout(1500);
    if (page.url().includes('/login')) {
        await page.locator('input[type=password]').first().waitFor({ timeout: 60000 });
        await page.fill('#emailaddress, input[type=email], input[name=email]', EMAIL);
        await page.fill('#password, input[type=password]', PASS);
        await page.keyboard.press('Enter');
        await page.waitForURL((u) => !String(u).includes('/login'), { timeout: 60000 });
        await page.waitForLoadState('networkidle').catch(() => {});
        await page.waitForTimeout(4000);
        await ctx.storageState({ path: stateFile });
    }
    return { browser, ctx, page, DEV };
}

module.exports = { open, DEV };
