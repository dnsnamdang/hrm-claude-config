/**
 * Động cơ quay video HDSD theo BƯỚC (skill video-creator-docs). Mỗi phần (part) quay riêng 1 webm + timeline,
 * build.py ghép các phần theo thứ tự. Thao tác chạy lúc bắt đầu bước; bước sau chỉ bắt đầu khi lời bước trước đọc xong.
 * Token: biến môi trường TOKEN_FILE (JWT tài khoản test trên cổng dev, KHÔNG lưu trong thư mục này).
 */
const { chromium } = require('playwright')
const fs = require('fs')
const path = require('path')
const crypto = require('crypto')
const { execFileSync } = require('child_process')

const OUT = __dirname
const BASE = process.env.BASE || 'https://hrm-crm.eteksofts.com'
const W = 1600
const H = 900
const GAP = 0.35
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

const OVERLAY_INIT = () => {
    const ensure = () => {
        if (document.getElementById('__cur')) return
        const cur = document.createElement('div')
        cur.id = '__cur'
        cur.style.cssText = 'position:fixed;z-index:2147483647;width:22px;height:22px;border-radius:50%;background:rgba(239,68,68,.35);border:2px solid #ef4444;pointer-events:none;left:-50px;top:-50px;transform:translate(-50%,-50%);transition:left .25s ease,top .25s ease'
        document.body.appendChild(cur)
        document.addEventListener('mousemove', (e) => { cur.style.left = e.clientX + 'px'; cur.style.top = e.clientY + 'px' }, true)
        document.addEventListener('mousedown', () => { cur.style.background = 'rgba(239,68,68,.7)'; setTimeout(() => (cur.style.background = 'rgba(239,68,68,.35)'), 250) }, true)
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensure)
    else ensure()
}

async function caption(page, chapter, text) {
    await page.evaluate(([chapter, text]) => {
        let box = document.getElementById('__cap')
        if (!box) {
            box = document.createElement('div')
            box.id = '__cap'
            box.style.cssText = 'position:fixed;z-index:2147483646;left:50%;bottom:72px;transform:translateX(-50%);max-width:1150px;background:rgba(15,23,42,.88);color:#fff;font:500 19px/1.45 Roboto,Arial,sans-serif;padding:12px 22px;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,.25);pointer-events:none;text-align:center'
            document.body.appendChild(box)
            const ch = document.createElement('div')
            ch.id = '__chap'
            ch.style.cssText = 'position:fixed;z-index:2147483646;left:76px;bottom:16px;background:#16a34a;color:#fff;font:700 14px Roboto,Arial,sans-serif;padding:6px 14px;border-radius:999px;pointer-events:none;box-shadow:0 4px 12px rgba(0,0,0,.2)'
            document.body.appendChild(ch)
        }
        document.getElementById('__chap').textContent = chapter
        box.textContent = text
    }, [chapter, text])
}

async function mark(locator, ms = 2600) {
    try {
        await locator.first().evaluate((el, ms) => {
            const r = el.getBoundingClientRect()
            const m = document.createElement('div')
            m.style.cssText = `position:fixed;z-index:2147483645;left:${r.left - 6}px;top:${r.top - 6}px;width:${r.width + 12}px;height:${r.height + 12}px;border:3px solid #f59e0b;border-radius:8px;box-shadow:0 0 0 4px rgba(245,158,11,.25);pointer-events:none`
            document.body.appendChild(m)
            setTimeout(() => m.remove(), ms)
        }, ms)
    } catch (e) {}
}

async function show(page, locator) {
    try { await locator.first().evaluate((e) => e.scrollIntoView({ block: 'center', behavior: 'smooth' })); await sleep(500) } catch (e) {}
}

async function hover(page, locator) {
    try {
        const box = await locator.first().boundingBox()
        if (box && (box.y < 60 || box.y + box.height > H - 60)) { await show(page, locator) }
        const b2 = await locator.first().boundingBox()
        if (b2) await page.mouse.move(b2.x + b2.width / 2, b2.y + b2.height / 2, { steps: 12 })
    } catch (e) {}
}

async function click(page, locator) {
    await hover(page, locator)
    await sleep(250)
    await locator.first().click()
}

/** Ô nổi có nhãn (V2BaseFloatingField .ff) theo đúng chữ nhãn. */
const ff = (page, label, n = 0) => page.locator('.ff').filter({ has: page.locator('.ff__text', { hasText: new RegExp('^\\s*' + label + '\\s*$') }) }).nth(n)
const btn = (scope, text) => scope.locator('button', { hasText: new RegExp('^\\s*' + text + '\\s*$') })
const tab = (page, name) => page.locator('button,.nav-link,[role=tab]', { hasText: new RegExp('^\\s*' + name) }).first()
const topModal = (page) => page.locator('.modal.show').last()

async function pick(page, box, text) {
    await click(page, box.locator('.select2-selection'))
    await sleep(700)
    const s = page.locator('.select2-container--open .select2-search__field')
    if (text && (await s.count()) && (await s.first().isVisible())) await s.first().type(text.slice(0, 12), { delay: 50 })
    await sleep(800)
    const o = page.locator('.select2-container--open .select2-results__option:not(.select2-results__option--disabled)', text ? { hasText: text } : {}).filter({ hasNotText: /^\s*(--|–|—)/ }).first()
    await hover(page, o)
    await sleep(300)
    await o.click()
    await sleep(400)
}

async function typeIn(page, locator, text) {
    await click(page, locator)
    await locator.first().fill('')
    await locator.first().type(text, { delay: 55 })
}

async function closeModal(page) {
    const m = topModal(page)
    const b = m.locator('.modal-footer button', { hasText: /^\s*(Đóng|Hủy|Huỷ)\s*$/ }).last()
    if (await b.count()) await click(page, b)
    else await page.keyboard.press('Escape')
    await sleep(700)
}

function tts(steps) {
    const TTS = path.join(OUT, 'ttsenv', 'bin', 'edge-tts')
    const CACHE = path.join(OUT, 'tts-cache')
    fs.mkdirSync(CACHE, { recursive: true })
    const one = (text) => {
        const f = path.join(CACHE, crypto.createHash('md5').update(text).digest('hex') + '.mp3')
        if (fs.existsSync(f) && fs.statSync(f).size > 1000) return f
        for (let k = 0; k < 16; k++) {
            try { execFileSync(TTS, ['--voice', 'vi-VN-HoaiMyNeural', '--rate=+4%', '--text', text, '--write-media', f], { stdio: 'ignore', timeout: 60000 }) } catch (e) {}
            if (fs.existsSync(f) && fs.statSync(f).size > 1000) return f
            execFileSync('sleep', [String(2 + k * 2)])
        }
        throw new Error('Không tạo được lời đọc: ' + text)
    }
    const silence = path.join(CACHE, 'gap.mp3')
    if (!fs.existsSync(silence)) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=24000:cl=mono', '-t', '0.25', '-c:a', 'libmp3lame', silence])
    const VO = path.join(OUT, 'voice')
    fs.mkdirSync(VO, { recursive: true })
    return steps.map((s) => {
        const parts = (s.say.match(/[^.!?]+[.!?]+/g) || [s.say]).map((x) => x.trim()).filter(Boolean)
        const files = parts.length ? parts.map(one) : [silence]
        const key = crypto.createHash('md5').update(s.say).digest('hex')
        const list = path.join(VO, key + '.txt')
        fs.writeFileSync(list, files.map((f, k) => (k ? `file '${silence}'\nfile '${f}'` : `file '${f}'`)).join('\n'))
        const f = path.join(VO, key + '.wav')
        if (!fs.existsSync(f)) execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-ar', '48000', '-ac', '1', f])
        const dur = Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' }).trim())
        return { file: f, dur }
    })
}

/**
 * Quay 1 phần. prep(page): chuẩn bị (cắt khỏi video). steps: [{ch, cap?, say, act?}].
 * Bước lỗi in "Bước N lỗi" — đọc log để sửa. STOP_ON_ERROR=1: dừng ngay khi 1 bước lỗi (dùng cho bước ghi dữ liệu).
 */
async function run(part, prep, steps) {
    const voice = tts(steps)
    console.log(`[${part}] lời đọc: ${steps.length} bước, ${voice.reduce((n, v) => n + v.dur, 0).toFixed(0)}s`)
    const TOKEN = fs.readFileSync(process.env.TOKEN_FILE, 'utf8').trim()
    const browser = await chromium.launch()
    const dir = path.join(OUT, 'raw', part)
    fs.rmSync(dir, { recursive: true, force: true })
    fs.mkdirSync(dir, { recursive: true })
    const context = await browser.newContext({ viewport: { width: W, height: H }, recordVideo: { dir, size: { width: W, height: H } }, locale: 'vi-VN', acceptDownloads: true })
    await context.addInitScript((t) => localStorage.setItem('access_token', t), TOKEN)
    await context.addInitScript(OVERLAY_INIT)
    const page = await context.newPage()
    page.setDefaultTimeout(30000)
    page.on('dialog', (d) => d.dismiss().catch(() => {}))
    page.on('response', async (r) => {
        if (r.url().includes('/api/') && r.status() >= 400) {
            let x = ''
            try { x = (await r.text()).slice(0, 300) } catch (e) {}
            console.log('API', r.status(), r.request().method(), r.url().replace(BASE, ''), x)
        }
    })
    const t0 = Date.now()
    const cuts = []
    const timeline = []
    let failed = []
    await prep(page, BASE)
    cuts.push([0, (Date.now() - t0) / 1000 - 0.3])
    let cap = ''
    for (let i = 0; i < steps.length; i++) {
        const s = steps[i]
        if (s.cap) cap = s.cap
        await caption(page, s.ch, cap).catch(() => {})
        const start = (Date.now() - t0) / 1000
        timeline.push({ i, start, dur: voice[i].dur, file: voice[i].file })
        const tStart = Date.now()
        try {
            if (s.act) await s.act(page)
        } catch (e) {
            console.error(`[${part}] Bước ${i} lỗi: ${e.message.split('\n')[0]}`)
            failed.push(i)
            await page.screenshot({ path: path.join(dir, `loi-buoc-${i}.png`) }).catch(() => {})
            if (process.env.STOP_ON_ERROR) break
        }
        if (s.cut) cuts.push([start, (Date.now() - t0) / 1000])
        await caption(page, s.ch, cap).catch(() => {})
        const left = (voice[i].dur + GAP) * 1000 - (Date.now() - tStart)
        if (left > 0) await sleep(left)
    }
    await sleep(1500)
    const video = page.video()
    await context.close()
    await browser.close()
    const webm = await video.path()
    fs.writeFileSync(path.join(OUT, `timeline-${part}.json`), JSON.stringify({ webm, timeline, cuts }, null, 2))
    console.log(`[${part}] VIDEO ${webm} ${((Date.now() - t0) / 1000).toFixed(0)}s; bước lỗi: ${failed.length ? failed.join(',') : 'không'}`)
}

module.exports = { run, sleep, caption, mark, show, hover, click, ff, btn, tab, topModal, pick, typeIn, closeModal, BASE }

/** Thu gọn 2 khối đầu màn HĐ (Thông tin hợp đồng, Các bên ký kết) để bảng ở tab nằm trọn khung hình. */
module.exports.gonHD = async (page) => {
    for (const t of ['Các bên ký kết', 'Thông tin hợp đồng']) {
        const b = page.locator('button,[role=button]', { hasText: new RegExp('^\\s*' + t) }).first()
        if (await b.count()) { await b.click(); await sleep(500) }
    }
}
