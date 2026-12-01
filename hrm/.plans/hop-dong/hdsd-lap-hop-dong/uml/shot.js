const { chromium } = require('playwright')
;(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1230, height: 600 }, deviceScaleFactor: 2 })
await p.goto('file://' + __dirname + '/so-do.html'); const el = p.locator('.w'); await el.screenshot({ path: __dirname + '/overview.png' }); await b.close() })()
