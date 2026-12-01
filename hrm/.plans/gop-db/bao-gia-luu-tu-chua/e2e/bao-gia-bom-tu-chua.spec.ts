import { test, expect, Page, request } from '@playwright/test';
import { execFileSync } from 'child_process';
import * as fs from 'fs';
import * as path from 'path';

/**
 * E2E UI — "Báo giá lưu tự chứa" Đợt 2, Task 11 (plan HRM/.plans/gop-db/bao-gia-luu-tu-chua).
 *
 * Mục đích: màn Sửa / Xem / bản in của báo giá TỪ BOM phải hiện Y HỆT trước khi đổi cách đọc dữ liệu
 * (API Task 10 trả shape tự lập: parent_id = id dòng báo giá, quotation_group_id thay bom_list_group_id),
 * khoá danh sách hàng chỉ sửa giá vẫn giữ (nay theo isFromBom).
 *
 *  - MOC=1  : chụp MỐC (chạy trên API CŨ + FE cũ) ⇒ ghi e2e/fixtures/bao-gia-bom-moc.json
 *  - mặc định: đo lại và so với mốc 100% (trừ ngoại lệ đã chốt: tỷ suất hàng tạm — xem EXPECTED_CHANGES).
 *
 * Fixture: e2e/fixtures/provision_bao_gia_bom.php (idempotent) chạy trong beforeAll — báo giá BOM E2E
 * (cha–con, nhóm 2 cấp, nhóm rỗng, hàng không nhóm) + báo giá tự lập đối chứng; kèm BG-2026-00003 (#3) thật, chỉ đọc.
 * Đăng nhập: JWT nhân viên 13 (namdangit) đọc từ file JWT_FILE → localStorage.access_token (không in token).
 *
 * Chạy (Node 20): BASE_URL=http://127.0.0.1:3090 API_REPO=<wt>/hrm-api JWT_FILE=<file> \
 *   npx playwright test bao-gia-bom-tu-chua --project=chromium --no-deps --workers=1
 * ⚠️ KHÔNG chờ networkidle (app polling nền). Bộ serial: ca fail ⇒ ca sau "did not run", đọc dòng tổng kết.
 */

test.describe.configure({ mode: 'serial' });

const BASE_URL = process.env.BASE_URL || 'http://127.0.0.1:3000';
const API_REPO = process.env.API_REPO || path.join(__dirname, '..', '..', '..', 'hrm-api');
const JWT_FILE = process.env.JWT_FILE || '';
const MOC_FILE = path.join(__dirname, '..', '..', 'fixtures', 'bao-gia-bom-moc.json');
const PROVISION = path.join(__dirname, '..', '..', 'fixtures', 'provision_bao_gia_bom.php');
const WRITE_MOC = process.env.MOC === '1';
const API_BASE = process.env.API_BASE || 'http://127.0.0.1:8000';
const REAL_ID = 3; // BG-2026-00003 — báo giá BOM thật (nhóm + hàng con), trạng thái không sửa được ⇒ chỉ đọc

const token = JWT_FILE ? fs.readFileSync(JWT_FILE, 'utf8').trim() : '';
test.use({
  storageState: { cookies: [], origins: [{ origin: BASE_URL, localStorage: [{ name: 'access_token', value: token }] }] },
});

let FX: any;
const measured: Record<string, any> = {};

test.beforeAll(() => {
  if (!token) throw new Error('Thiếu JWT_FILE');
  const env = {
    ...process.env,
    DB_DATABASE: 'hrm_erp_rbac_rehearsal',
    DB_DATABASE_SECOND: 'hrm_erp_rbac_rehearsal',
    DB_DATABASE_TPE: 'hrm_erp_rbac_rehearsal',
  };
  const out = execFileSync('php', ['artisan', 'tinker', '--execute', `require '${PROVISION}';`], {
    cwd: API_REPO, encoding: 'utf8', timeout: 180000, env,
  });
  const line = out.split('\n').find((l) => l.startsWith('BGBOM_JSON='));
  if (!line) throw new Error('Provision không in BGBOM_JSON:\n' + out);
  FX = JSON.parse(line.slice('BGBOM_JSON='.length));
});

test.beforeEach(({ page }) => {
  test.setTimeout(240000);
  page.setDefaultTimeout(60000);
});

/** Chuẩn hoá chữ: mã báo giá fixture (sinh theo lượt) → <CODE>, ngày dd/mm/yyyy → <date>, gộp khoảng trắng. */
function maskFactory(code: string) {
  return (v: any): any => {
    if (typeof v === 'string') {
      return v
        .split(code).join('<CODE>')
        .replace(/\b\d{2}\/\d{2}\/\d{4}( \d{2}:\d{2}(:\d{2})?)?\b/g, '<date>')
        .replace(/\s+/g, ' ')
        .trim();
    }
    if (Array.isArray(v)) return v.map(maskFactory(code));
    if (v && typeof v === 'object') {
      const o: any = {};
      Object.keys(v).forEach((k) => { o[k] = maskFactory(code)(v[k]); });
      return o;
    }
    return v;
  };
}

/** Đo 1 bảng: mỗi dòng tbody/tfoot → loại dòng, cấp nhóm, chữ từng ô, ô nào có input/select (+ giá trị, disabled). */
async function measureTable(page: Page, tableSel: string) {
  return page.evaluate((sel) => {
    const norm = (s: any) => String(s == null ? '' : s).replace(/\s+/g, ' ').trim();
    const t = document.querySelector(sel) as HTMLTableElement | null;
    if (!t) return null;
    const kinds = ['q-section-row', 'group-row', 'parent-row', 'child-row', 'group-total-row', 'total-row', 'q-svc-row'];
    const row = (tr: Element) => {
      const el = tr as HTMLElement;
      const kind = kinds.filter((c) => el.classList.contains(c)).join(' ') || el.className || 'tr';
      const lvl = (el.className.match(/group-level-(\d)/) || [])[1] || null;
      const visible = el.offsetParent !== null;
      const cells = Array.from(el.children).map((td) => {
        const inputs = Array.from(td.querySelectorAll('input,select,textarea')).map((i: any) => {
          const tag = i.tagName.toLowerCase();
          const val = tag === 'select' ? norm(i.options[i.selectedIndex] && i.options[i.selectedIndex].text) : norm(i.value);
          return `${tag}${i.type && tag === 'input' ? ':' + i.type : ''}${i.disabled ? ':disabled' : ''}${i.readOnly ? ':readonly' : ''}=${val}`;
        });
        const colspan = (td as HTMLTableCellElement).colSpan || 1;
        // nút trong ô (kể cả nút chỉ hiện khi rê chuột — innerText bỏ qua phần visibility:hidden)
        const btns = Array.from(td.querySelectorAll('button, .v2-base-btn')).map((b) => norm(b.textContent) || norm(b.getAttribute('title')) || 'icon');
        return { t: norm((td as HTMLElement).innerText), in: inputs, btn: btns, cs: colspan };
      });
      return { kind, lvl, visible, cells };
    };
    return {
      head: Array.from(t.querySelectorAll('thead th')).map((th) => norm((th as HTMLElement).innerText)),
      body: Array.from(t.querySelectorAll('tbody tr')).map(row),
      foot: Array.from(t.querySelectorAll('tfoot tr')).map(row),
    };
  }, tableSel);
}

/** Đo tới khi 2 lượt liên tiếp (cách 2s) giống nhau — tồn kho / ĐVT / giá đổi nạp bất đồng bộ. */
async function stableTable(page: Page, sel: string) {
  let prev = JSON.stringify(await measureTable(page, sel));
  for (let i = 0; i < 10; i++) {
    await page.waitForTimeout(2000);
    const cur = JSON.stringify(await measureTable(page, sel));
    if (cur === prev && i >= 1) return JSON.parse(cur);
    prev = cur;
  }
  return JSON.parse(prev);
}

async function measurePageExtras(page: Page, scopeSel: string) {
  return page.evaluate((scope) => {
    const norm = (s: any) => String(s == null ? '' : s).replace(/\s+/g, ' ').trim();
    const root = document.querySelector(scope) || document.body;
    const infoTh = Array.from(document.querySelectorAll('table.info-table th')).map((th) => norm((th as HTMLElement).innerText));
    const title = norm((root.querySelector('.products-title > span:first-child') as HTMLElement | null)?.innerText);
    const buttons = Array.from(root.querySelectorAll('button'))
      .filter((b) => (b as HTMLElement).offsetParent !== null)
      .map((b) => norm((b as HTMLElement).innerText))
      .filter(Boolean);
    const dragHandles = root.querySelectorAll('.q-drag-handle').length;
    const groupTitles = Array.from(root.querySelectorAll('tr.group-row')).map((tr) => ({
      lvl: (tr.className.match(/group-level-(\d)/) || [])[1] || null,
      text: norm((tr as HTMLElement).innerText),
    }));
    return { infoTh, title, buttons, dragHandles, groupTitles };
  }, scopeSel);
}

async function waitEdit(page: Page, id: number) {
  await page.goto(`/assign/quotations/${id}/edit`, { waitUntil: 'domcontentloaded', timeout: 180000 });
  await page.locator('table.quotation-edit-table tr.parent-row').first().waitFor({ state: 'visible', timeout: 90000 });
  await page.waitForTimeout(2500); // loadUnitOptions / giá đổi / tồn kho nạp sau
}

async function waitView(page: Page, id: number) {
  await page.goto(`/assign/quotations/${id}`, { waitUntil: 'domcontentloaded', timeout: 180000 });
  await page.locator('table.quotation-view-table tr.parent-row').first().waitFor({ state: 'visible', timeout: 90000 });
  await page.waitForTimeout(2500);
}

async function measureEdit(page: Page, id: number) {
  await waitEdit(page, id);
  const base = {
    extras: await measurePageExtras(page, '.products-wrap'),
    table: await stableTable(page, 'table.quotation-edit-table'),
  };
  // Bấm "Ẩn/Hiện cột chi tiết" ⇒ đo trạng thái còn lại
  const toggle = page.locator('.products-wrap button', { hasText: /cột chi tiết/ }).first();
  const toggleLabel = (await toggle.innerText()).replace(/\s+/g, ' ').trim();
  await toggle.click();
  const extra = await stableTable(page, 'table.quotation-edit-table');
  return { ...base, toggleLabel, toggled: extra };
}

async function measureView(page: Page, id: number) {
  await waitView(page, id);
  const base = {
    extras: await measurePageExtras(page, '.page-content'),
    table: await stableTable(page, 'table.quotation-view-table'),
  };
  const btn = page.locator('button', { hasText: /cột chi tiết/ }).first();
  let extra = null;
  let toggleLabel = null;
  if (await btn.count()) {
    toggleLabel = (await btn.innerText()).replace(/\s+/g, ' ').trim();
    await btn.click();
    extra = await stableTable(page, 'table.quotation-view-table');
  }
  return { ...base, toggleLabel, toggled: extra };
}

/** Bản in: bấm In → chọn từng mẫu → Xem trước → đo bảng in → đóng. */
async function measurePrint(page: Page) {
  const out: Record<string, any> = {};
  for (const tpl of ['Một bảng chung', 'Tách theo nhóm hàng (có dòng cộng từng nhóm)']) {
    await page.getByRole('button', { name: /(^|\s)In\s*$/ }).first().click();
    const dlg = page.locator('.modal.show').last();
    await dlg.getByText(tpl, { exact: true }).click();
    await dlg.getByRole('button', { name: /Xem trước/ }).click();
    await page.locator('.print-preview-modal table.print-table').first().waitFor({ state: 'visible', timeout: 30000 });
    await page.waitForTimeout(1000);
    out[tpl] = await measureTable(page, '.print-preview-modal table.print-table');
    await page.keyboard.press('Escape');
    await page.locator('.print-preview-modal').first().waitFor({ state: 'hidden', timeout: 15000 }).catch(() => {});
    await page.waitForTimeout(500);
  }
  return out;
}

/**
 * Ngoại lệ DUY NHẤT đã chốt (controller ruling 4 — sửa lỗi ở BE Task 10): báo giá BOM nay có `temp_margin_percent`
 * cho dòng hàng tạm gốc (cũ luôn null vì tra theo id hàng BOM). Màn Xem (rowMarginPercent) ưu tiên số của BE ⇒ ô
 * "Tỷ suất LN" của đúng các dòng hàng tạm dưới đây đổi; mọi ô khác phải giữ nguyên.
 *  - P3 cha tạm có con: FE tự tính trên giá nhập lưu (320,000) ⇒ 181.25%; BE tính trên tổng giá nhập con (520,000,
 *    đúng số xét duyệt L3 và đúng giá nhập màn Sửa hiện) ⇒ 73.08%.
 *  - HH000002 (BG-2026-00003) giá nhập 0: FE không tính được ⇒ "—"; BE trả 0 ⇒ "0%".
 */
const EXPECTED_CHANGES: Record<string, Record<string, [string, string]>> = {
  fx_view: { 'E2E-BGBOM-P3': ['181.25%', '73.08%'] },
  real3_view: { HH000002: ['—', '0%'] },
};

function applyExpectedChanges(key: string, moc: any) {
  const changes = EXPECTED_CHANGES[key];
  if (!changes) return moc;
  for (const tKey of ['table', 'toggled']) {
    const t = moc[tKey];
    if (!t) continue;
    const col = t.head.findIndex((h: string) => /^Tỷ suất LN/.test(h));
    if (col < 0) throw new Error(`${key}.${tKey}: không thấy cột Tỷ suất LN`);
    let hit = 0;
    for (const r of t.body) {
      if (!/parent-row|child-row/.test(r.kind)) continue;
      const ch = changes[r.cells[1] && r.cells[1].t];
      if (!ch) continue;
      expect(r.cells[col].t, `mốc ${key}.${tKey} ${r.cells[1].t}`).toBe(ch[0]);
      r.cells[col].t = ch[1];
      hit++;
    }
    expect(hit, `${key}.${tKey}: đủ dòng ngoại lệ`).toBe(Object.keys(changes).length);
  }
  return moc;
}

function compareOrWrite(key: string, value: any) {
  const mask = maskFactory(key.startsWith('fx') ? FX.code : '\u0000');
  measured[key] = mask(value);
}

test('Đo báo giá BOM fixture (cha–con, nhóm 2 cấp) — màn Sửa', async ({ page }) => {
  compareOrWrite('fx_edit', await measureEdit(page, FX.quotation_id));
});

test('Đo báo giá BOM fixture — màn Xem + bản in', async ({ page }) => {
  const view = await measureView(page, FX.quotation_id);
  const print = await measurePrint(page);
  compareOrWrite('fx_view', view);
  compareOrWrite('fx_print', print);
});

test('Đo BG-2026-00003 thật (chỉ đọc) — Sửa + Xem + bản in', async ({ page }) => {
  compareOrWrite('real3_edit', await measureEdit(page, REAL_ID));
  const view = await measureView(page, REAL_ID);
  const print = await measurePrint(page);
  compareOrWrite('real3_view', view);
  compareOrWrite('real3_print', print);
});

test('Số đo khớp mốc (hoặc ghi mốc khi MOC=1)', async () => {
  if (!WRITE_MOC) fs.writeFileSync(MOC_FILE.replace('.json', '.sau.json'), JSON.stringify(measured, null, 2));
  // Khung đã bắt chụp được: có nhóm 2 cấp, có hàng con, ô nhập chỉ ở cột giá (khẳng định cả trên mốc).
  const rows = measured.fx_edit.table.body;
  const groups = rows.filter((r: any) => /group-row/.test(r.kind));
  expect(groups.some((g: any) => g.lvl === '2'), 'fixture phải có nhóm cấp 2').toBeTruthy();
  expect(rows.filter((r: any) => /child-row/.test(r.kind)).length, 'fixture phải có 4 hàng con').toBe(4);
  expect(rows.filter((r: any) => /parent-row/.test(r.kind)).length, 'fixture phải có 4 dòng cha/độc lập').toBe(4);
  expect(measured.fx_edit.extras.title).toContain('Chi tiết sản phẩm — sửa giá');

  if (WRITE_MOC) {
    fs.writeFileSync(MOC_FILE, JSON.stringify({ _note: 'Mốc chụp trên API cũ 79b552c3f + FE 30497ca79 (Task 11 Step 1)', _ngoai_le: 'xem EXPECTED_CHANGES trong spec', ...measured }, null, 2));
    return;
  }
  const moc = JSON.parse(fs.readFileSync(MOC_FILE, 'utf8'));
  for (const k of Object.keys(measured)) {
    const expected = applyExpectedChanges(k, JSON.parse(JSON.stringify(moc[k])));
    expect(measured[k], `Số đo "${k}" phải khớp mốc`).toEqual(expected);
  }
});

test('Báo giá BOM: không có nút/ô thêm–xoá hàng, ô nhập chỉ ở cột giá + ghi chú', async () => {
  const e = measured.fx_edit;
  // Thanh tiêu đề "Chi tiết sản phẩm": không có "Thêm nhóm"
  expect(e.extras.buttons, 'không có nút Thêm nhóm').not.toContain('Thêm nhóm');
  // Khối A — Hàng hoá + dòng nhóm / cha / con: không có nút thêm–xoá–sửa hàng (khối B Dịch vụ vẫn có "Thêm mới" — không thuộc BOM)
  const sectionA = e.table.body.find((r: any) => /q-section-row/.test(r.kind) && /^A — Hàng hoá/.test(r.cells[0].t));
  expect(sectionA.cells[0].t, 'khối A chỉ có tiêu đề').toBe('A — Hàng hoá');
  for (const r of e.table.body.filter((x: any) => /group-row|parent-row|child-row/.test(x.kind))) {
    const txt = r.cells.map((c: any) => c.t + ' ' + c.btn.join(' ')).join(' | ');
    for (const label of ['Thêm mới', 'Thêm nhóm con', 'Nhân bản', 'Thêm con', 'Dữ liệu mẫu']) {
      expect(txt.includes(label), `dòng "${txt.slice(0, 40)}" không có nút ${label}`).toBeFalsy();
    }
  }
  expect(e.extras.dragHandles, 'không kéo thả hàng/nhóm').toBe(0);
  expect(e.table.head).not.toContain('Thao tác');
  const headIdx = (name: RegExp) => e.table.head.findIndex((h: string) => name.test(h));
  // Mốc (code cũ) cho nhập: Giá nhập / Giá bán / VAT / GG + "Ghi chú" (ghi chú dòng, có sẵn từ trước — không thuộc danh sách hàng)
  const priceCols = new Set([headIdx(/^Ghi chú$/), headIdx(/^Giá nhập/), headIdx(/^Giá bán/), headIdx(/^VAT/), headIdx(/^GG\(%\)/), headIdx(/^GG\(₫\)/)].filter((i) => i >= 0));
  const qtyCol = headIdx(/^SL$/);
  let inputs = 0;
  for (const r of e.table.body.filter((x: any) => /parent-row|child-row/.test(x.kind))) {
    // dòng cha–con không có cột Thao tác ⇒ chỉ số ô = chỉ số cột tiêu đề
    r.cells.forEach((c: any, i: number) => {
      if (c.in.length && !priceCols.has(i)) throw new Error(`Ô có input ngoài cột giá: cột ${e.table.head[i]} dòng ${r.cells[1] && r.cells[1].t}`);
      inputs += c.in.length;
    });
    expect(r.cells[qtyCol].in, 'SL không sửa được').toEqual([]);
  }
  expect(inputs, 'vẫn có ô nhập giá').toBeGreaterThan(0);
});

test('Báo giá TỰ LẬP đối chứng: vẫn thêm/xoá hàng được (không lưu)', async ({ page }) => {
  await waitEdit(page, FX.self_built_id);
  const extras = await measurePageExtras(page, '.products-wrap');
  expect(extras.title).toBe('Chi tiết sản phẩm');
  for (const label of ['Thêm nhóm', 'Thêm mới', 'Dữ liệu mẫu']) expect(extras.buttons).toContain(label);
  const parents = page.locator('table.quotation-edit-table tr.parent-row');
  await expect(parents).toHaveCount(2);
  // Thêm: Nhân bản T1 ⇒ 3 dòng
  const t1 = parents.filter({ hasText: 'E2E Tự lập T1' }).first();
  await t1.hover(); // nút dưới tên hàng chỉ hiện khi rê chuột vào dòng
  await t1.getByRole('button', { name: /Nhân bản/ }).click();
  await expect(parents).toHaveCount(3);
  // Xoá: T2 ⇒ còn 2
  await parents.filter({ hasText: 'E2E Tự lập T2' }).first().locator('button[title="Xoá"]').click();
  await page.locator('.modal.show, .v-confirm, [role="dialog"]').getByRole('button', { name: /(^|\s)Xóa\s*$/ }).last().click();
  await expect(parents).toHaveCount(2);
  await expect(page.locator('table.quotation-edit-table')).not.toContainText('E2E Tự lập T2');
});

/**
 * Không quyền "Xem giá vốn hàng hoá" + KHÔNG phải người tạo (user nocost của e2e_provision, đã có trên rehearsal):
 * màn Xem báo giá BOM fixture che giá nhập hàng ERP. User nocost có quyền duyệt giá BOM/giải pháp
 * (presale.gia_bom_giai_phap_*.approve) ⇒ BE isCreatorOrApprover = true ⇒ VẪN thấy giá nhập hàng TẠM (canSeeTempPrice) —
 * đúng luật Review Focus 5, khẳng định luôn. (Ca này không có mốc trên code cũ — chỉ khẳng định sau khi đổi cách đọc.)
 */
test('Không quyền giá vốn (không phải người tạo): màn Xem BOM che giá nhập hàng ERP, hàng tạm theo canSeeTempPrice', async ({ browser }) => {
  const ctx0 = await request.newContext({ baseURL: API_BASE, extraHTTPHeaders: { Accept: 'application/json' } });
  const res = await ctx0.post('/api/v1/users/auth/login', { data: { email: 'e2e_assign_nocost@test.local', password: 'Password@123' } });
  expect(res.ok(), 'đăng nhập user nocost').toBeTruthy();
  const j = await res.json();
  const tk = j.access_token || (j.data && j.data.access_token);
  const det = await ctx0.get(`/api/v1/assign/quotations/${FX.quotation_id}`, { headers: { Authorization: `Bearer ${tk}` } });
  const dd = (await det.json()).data;
  await ctx0.dispose();
  expect(dd.can_view_import_price, 'nocost không có quyền giá vốn').toBeFalsy();
  const ctx = await browser.newContext({ storageState: { cookies: [], origins: [{ origin: BASE_URL, localStorage: [{ name: 'access_token', value: tk }] }] } });
  const page = await ctx.newPage();
  page.setDefaultTimeout(60000);
  await waitView(page, FX.quotation_id);
  const t = await stableTable(page, 'table.quotation-view-table');
  const col = (re: RegExp) => t!.head.findIndex((h: string) => re.test(h));
  const costCols = [col(/^Giá nhập/), col(/^Thành tiền nhập/)];
  expect(costCols.every((i) => i >= 0)).toBeTruthy();
  const goods = t!.body.filter((r: any) => /parent-row|child-row/.test(r.kind));
  expect(goods.length, 'đủ 8 dòng hàng').toBe(8);
  const erp = goods.find((r: any) => r.cells[1].t === 'SUKE-ST-IW1640:01');
  for (const i of costCols) expect(erp.cells[i].t, `hàng ERP — ${t!.head[i]}`).toBe('—');
  const tempVisible = !!dd.can_view_temp_product_price;
  const p4 = goods.find((r: any) => r.cells[1].t === 'E2E-BGBOM-P4');
  expect(p4.cells[costCols[0]].t, 'hàng tạm theo can_view_temp_product_price').toBe(tempVisible ? '500,000' : '—');
  expect(p4.cells[col(/^Giá bán/)].t, 'giá bán vẫn hiện').toBe('650,000');
  const body = await page.locator('body').innerText();
  for (const v of ['1,697,080', '3,394,160']) expect(body, `lộ giá vốn ERP ${v}`).not.toContain(v);
  await ctx.close();
});

/**
 * Lưu lại báo giá BOM từ màn Sửa (Review Focus 3): payload mỗi dòng mang price_id (BE upsertBomProducts tìm theo price_id),
 * giá mới được ghi, cha–con / nhóm / SL không đổi. Ghi vào báo giá E2E (provision dựng lại mỗi lượt).
 */
test('Báo giá BOM: sửa giá rồi Lưu nháp — payload có price_id, giữ nguyên cha–con/nhóm/SL', async ({ page }) => {
  const api = await request.newContext({ baseURL: API_BASE, extraHTTPHeaders: { Accept: 'application/json', Authorization: `Bearer ${token}` } });
  const detail = async () => (await (await api.get(`/api/v1/assign/quotations/${FX.quotation_id}`)).json()).data;
  const shape = (d: any) => d.products.map((p: any) => ({ id: p.price_id, code: p.code, parent: p.parent_id, group: p.quotation_group_id, qty: Number(p.qty_needed) }));
  const before = await detail();

  await waitEdit(page, FX.quotation_id);
  const p4 = page.locator('table.quotation-edit-table tr.parent-row', { hasText: 'E2E-BGBOM-P4' }).first();
  const headers = await page.locator('table.quotation-edit-table thead th').allInnerTexts();
  const saleIdx = headers.findIndex((h) => /^Giá bán/.test(h.trim()));
  const saleInput = p4.locator('td').nth(saleIdx).locator('input').first();
  await saleInput.click();
  await saleInput.fill('700000');
  await saleInput.blur();

  let payload: any = null;
  page.on('request', (r) => {
    if (r.method() === 'PUT' && new RegExp(`/assign/quotations/${FX.quotation_id}$`).test(r.url().split('?')[0])) payload = r.postDataJSON();
  });
  await page.getByRole('button', { name: /Lưu nháp/ }).first().click();
  await expect.poll(() => payload, { timeout: 60000 }).not.toBeNull();
  await expect.poll(async () => Number((await detail()).products.find((p: any) => p.code === 'E2E-BGBOM-P4').quoted_price), { timeout: 60000 }).toBe(700000);

  expect(payload.products.length).toBe(8);
  for (const p of payload.products) expect(p.price_id, 'mọi dòng gửi price_id').toBeTruthy();
  expect(payload.groups, 'báo giá BOM không gửi nhóm').toBeUndefined();
  const after = await detail();
  expect(shape(after), 'cha–con / nhóm / SL giữ nguyên').toEqual(shape(before));
  await api.dispose();
});

/**
 * Màn TẠO báo giá từ dự án có BOM (chưa lưu): dòng nạp từ BOM (loadBomProducts) nay đi cùng 1 đường với màn Sửa —
 * khoá dòng _tempId 'bom_p_<id hàng BOM>', cha–con qua khoá đó, nhóm BOM ('bom_g_') hiện thành nhóm 2 cấp.
 * Thay đổi hiển thị đã báo: code cũ dựng nhóm từ item.groups (màn tạo không có) ⇒ mọi dòng rơi vào nhóm ẩn "Không nhóm".
 * Chỉ mở màn, KHÔNG lưu.
 */
test('Màn tạo từ BOM: nhóm 2 cấp + cha–con đúng, danh sách khoá', async ({ page }) => {
  await page.goto(`/assign/quotations/create?project_id=${FX.project_id}`, { waitUntil: 'domcontentloaded', timeout: 180000 });
  await page.locator('table.quotation-edit-table tr.parent-row').first().waitFor({ state: 'visible', timeout: 120000 });
  const t = await stableTable(page, 'table.quotation-edit-table');
  const rows = t!.body.filter((r: any) => /group-row|parent-row|child-row/.test(r.kind));
  // ô Tên ở cột 2 (danh sách khoá ⇒ không có cột Thao tác; hàng tạm chưa lưu chưa hiện mã)
  const summary = rows.map((r: any) => (/group-row/.test(r.kind) ? `G${r.lvl}:${r.cells[0].t.replace(/\s*\(\d+ hàng\)/, '')}` : `${r.cells[0].t}|${r.cells[2].t}`));
  expect(summary).toEqual([
    '1|E2E Hàng lẻ P4',
    'G1:I. E2E Nhóm 1',
    '1|E2E Cha tạm P3', '1.1|E2E Con C3', '1.2|E2E Con C4',
    'G2:I.1. E2E Nhóm 1.1',
    '1|E2E Cha ERP P1', '1.1|E2E Con C1', '1.2|E2E Con C2',
    'G1:II. E2E Nhóm 2',
    '1|E2E Hàng tạm P2',
  ]);
  expect(t!.head).not.toContain('Thao tác');
});

/**
 * Import Excel vào báo giá BOM (ruling Task 11): xuất file dữ liệu báo giá (export-quotation-data) của fixture, đổi
 * "Đơn Giá bán" của P4 (hàng không nhóm) thành 777,000 và của C3 (hàng con) thành 333,000 → Import (từng phần) ⇒ màn Sửa
 * hiện đúng giá mới trên đúng dòng (FE gộp theo price_id do BE trả). Không lưu báo giá.
 */
test('Báo giá BOM: Import Excel (file xuất của chính báo giá, đổi giá) ⇒ giá mới hiện đúng dòng', async ({ page }) => {
  const api = await request.newContext({ baseURL: API_BASE, extraHTTPHeaders: { Authorization: `Bearer ${token}` } });
  const res = await api.get(`/api/v1/assign/quotations/${FX.quotation_id}/export-quotation-data`);
  expect(res.ok(), 'xuất file dữ liệu báo giá').toBeTruthy();
  const b64 = (await res.body()).toString('base64');
  await api.dispose();

  await waitEdit(page, FX.quotation_id);
  // Sửa file bằng SheetJS có sẵn trên trang (XLSX global của modal import)
  const edited = await page.evaluate((src) => {
    const X = (window as any).XLSX;
    const wb = X.read(src, { type: 'base64' });
    const ws = wb.Sheets[wb.SheetNames[0]];
    const range = X.utils.decode_range(ws['!ref']);
    let headRow = -1; let priceCol = -1; let codeCol = -1;
    for (let r = range.s.r; r <= range.e.r && headRow < 0; r++) {
      for (let c = range.s.c; c <= range.e.c; c++) {
        const v = ws[X.utils.encode_cell({ r, c })];
        const t = v ? String(v.v).trim() : '';
        if (/^Đơn Giá bán/i.test(t)) { headRow = r; priceCol = c; }
        if (/^Mã hàng/i.test(t)) codeCol = c;
      }
    }
    const hits: string[] = [];
    const set: Record<string, number> = { 'E2E-BGBOM-P4': 777000, 'E2E-BGBOM-C3': 333000 };
    for (let r = headRow + 1; r <= range.e.r; r++) {
      const code = ws[X.utils.encode_cell({ r, c: codeCol })];
      const k = code ? String(code.v).trim() : '';
      if (set[k] != null) { ws[X.utils.encode_cell({ r, c: priceCol })] = { t: 'n', v: set[k] }; hits.push(k); }
    }
    return { b64: X.write(wb, { type: 'base64', bookType: 'xlsx' }), hits, headRow, priceCol, codeCol };
  }, b64);
  expect(edited.hits.sort(), `tìm thấy dòng trong file (head ${edited.headRow}, giá ${edited.priceCol}, mã ${edited.codeCol})`).toEqual(['E2E-BGBOM-C3', 'E2E-BGBOM-P4']);

  await page.locator('.products-wrap button', { hasText: 'Import Excel' }).first().click();
  await page.locator('input[type="file"][accept=".xlsx,.xls"]').setInputFiles({
    name: 'bgbom.xlsx', mimeType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', buffer: Buffer.from(edited.b64, 'base64'),
  });
  await page.getByRole('button', { name: /Load lên bảng/ }).click();
  await page.getByRole('button', { name: /Validate/ }).click();
  const importBtn = page.locator('.qim-toolbar button, button', { hasText: /^\s*\S*\s*Import\s*$/ }).last();
  await expect.poll(async () => (await importBtn.getAttribute('aria-disabled')) !== 'true', { timeout: 90000 }).toBeTruthy();
  await importBtn.click();
  await page.locator('.modal.show footer button, .modal.show .modal-footer button', { hasText: /^\s*Import\s*$/ }).last().click();

  const rowOf = (code: string, kind: string) => page.locator(`table.quotation-edit-table tr.${kind}`, { hasText: code }).first();
  const headers = await page.locator('table.quotation-edit-table thead th').allInnerTexts();
  const saleIdx = headers.findIndex((h) => /^Giá bán/.test(h.trim()));
  await expect(rowOf('E2E-BGBOM-P4', 'parent-row').locator('td').nth(saleIdx).locator('input')).toHaveValue('777,000', { timeout: 60000 });
  await expect(rowOf('E2E-BGBOM-C3', 'child-row').locator('td').nth(saleIdx).locator('input')).toHaveValue('333,000');
  // dòng không đổi giữ nguyên
  await expect(rowOf('E2E-BGBOM-P2', 'parent-row').locator('td').nth(saleIdx).locator('input')).toHaveValue('1,400');
  await expect(page.locator('table.quotation-edit-table tr.parent-row')).toHaveCount(4);
  await expect(page.locator('table.quotation-edit-table tr.child-row')).toHaveCount(4);
});
