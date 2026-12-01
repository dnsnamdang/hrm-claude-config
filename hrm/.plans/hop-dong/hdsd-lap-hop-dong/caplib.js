// Thư viện chụp ảnh HDSD (Playwright headless, 1440x900). Token: env TOKEN_FILE. Ảnh → shots/, ảnh nút → icons/.
const { chromium } = require('playwright')
const fs = require('fs')
const path = require('path')

const BASE = process.env.BASE || 'https://hrm-crm.eteksofts.com'
const DIR = __dirname
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

async function open() {
    const TOKEN = fs.readFileSync(process.env.TOKEN_FILE, 'utf8').trim()
    const b = await chromium.launch()
    const c = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: 'vi-VN', deviceScaleFactor: 2 })
    await c.addInitScript((t) => localStorage.setItem('access_token', t), TOKEN)
    const p = await c.newPage()
    p.setDefaultTimeout(30000)
    p.on('dialog', (d) => d.dismiss().catch(() => {}))
    p.on('response', async (r) => {
        if (r.url().includes('/api/') && r.status() >= 400) {
            let x = ''
            try { x = (await r.text()).slice(0, 300) } catch (e) {}
            console.log('API', r.status(), r.request().method(), r.url().replace(BASE, ''), x)
        }
    })
    return { b, p }
}

async function go(p, url) {
    await p.goto(BASE + url, { waitUntil: 'networkidle', timeout: 120000 })
    await sleep(2500)
}

async function shot(p, name, opts = {}) {
    await p.mouse.move(760, 896)
    await sleep(opts.wait || 1200)
    await p.screenshot({ path: path.join(DIR, 'shots', name + '.png'), fullPage: !!opts.full })
    console.log('shot', name)
}

/** Ảnh nút: chụp đúng khung phần tử (pad px), menu nền tối thì pad 12 và giữ trong thanh bên (≤218). */
async function icon(p, name, loc, opts = {}) {
    try {
        const el = loc.first()
        await el.scrollIntoViewIfNeeded({ timeout: 5000 }).catch(() => {})
        const bb = await el.boundingBox()
        if (!bb) { console.log('ICON MISS', name); return }
        const pad = opts.pad != null ? opts.pad : 1
        let x = Math.max(0, bb.x - pad), y = Math.max(0, bb.y - pad), w = bb.width + pad * 2, h = bb.height + pad * 2
        if (opts.maxRight) w = Math.min(w, opts.maxRight - x)
        if (opts.maxW) w = Math.min(w, opts.maxW)
        await p.screenshot({ path: path.join(DIR, 'icons', name + '.png'), clip: { x, y, width: w, height: h } })
    } catch (e) { console.log('ICON ERR', name, e.message.split('\n')[0]) }
}

const ff = (p, label, n = 0) => p.locator('.ff').filter({ has: p.locator('.ff__text', { hasText: new RegExp('^\\s*' + label + '\\s*$') }) }).nth(n)
const btn = (scope, text) => scope.locator('button', { hasText: new RegExp('^\\s*' + text + '\\s*$') })
const tab = (p, name) => p.locator('button,.nav-link,[role=tab]', { hasText: new RegExp('^\\s*' + name) }).first()
const modal = (p) => p.locator('.modal.show').last()

async function pick(p, box, text) {
    await box.locator('.select2-selection').first().click()
    await sleep(600)
    const s = p.locator('.select2-container--open .select2-search__field')
    if (text && (await s.count()) && (await s.first().isVisible())) await s.first().fill(text.slice(0, 12))
    await sleep(800)
    await p.locator('.select2-container--open .select2-results__option:not(.select2-results__option--disabled)', text ? { hasText: text } : {}).filter({ hasNotText: /^\s*(--|–|—)/ }).first().click()
    await sleep(400)
}

module.exports = { open, go, shot, icon, ff, btn, tab, modal, pick, sleep, BASE, DIR }
