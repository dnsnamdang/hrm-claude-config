"""Dò toàn bộ màn còn hiện trên menu sau khi nâng 1 công ty lên gop_db.

    python3.14 do-man.py --fe http://127.0.0.1:3010 --api http://127.0.0.1:8010 \
        --menu menu-an-<cong-ty>.json --email a@x --password '...' --out ket-qua.json [--tu 0 --den 999]

Mặc định (--nguon-link menu): vào dashboard từng phân hệ, đọc MENU ĐÃ LỌC THEO QUYỀN của chính tài khoản (computed
`navLinks` + `groups` của SaleHubSidebar) rồi chỉ mở các màn user thấy được. Màn thấy trên menu mà bị đẩy về
404 / login là LỖI (menu hiện mục mà không vào được). --nguon-link file: mở mọi `link_hien` của file menu (không lọc quyền).

Mỗi màn: mở, chờ app tải xong, ghi lại
  - API trả >= 500, hoặc 404/405 (endpoint không tồn tại) — LỖI
  - API trả 403 — chỉ ghi chú (tài khoản không có quyền là bình thường)
  - lỗi JS (pageerror) và console.error — LỖI / ghi chú
  - bị đẩy sang /login, /pages/extras/404, /feature-unavailable — ghi chú
Đăng nhập qua API rồi gắn access_token vào localStorage (trang /login headless ở dev mode hay kẹt spinner).
"""
import argparse
import json
import time
import urllib.request

from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('--fe', required=True)
ap.add_argument('--api', required=True)
ap.add_argument('--menu', required=True)
ap.add_argument('--email')
ap.add_argument('--password')
ap.add_argument('--token-file', help='file chứa JWT sẵn (PROD: tạo bằng tinker, không đổi mật khẩu ai)')
ap.add_argument('--out', required=True)
ap.add_argument('--tu', type=int, default=0)
ap.add_argument('--den', type=int, default=10 ** 6)
ap.add_argument('--cho', type=int, default=2500, help='ms chờ thêm sau khi app tải xong')
ap.add_argument('--nguon-link', default='menu', choices=['menu', 'file'])
a = ap.parse_args()

links_file = json.load(open(a.menu, encoding='utf-8'))['link_hien']
CHO_APP = "() => window.$nuxt && !document.querySelector('.sk-circle') && document.querySelector('#__nuxt') && document.querySelector('#__nuxt').innerText.length > 20"
DOC_MENU = """() => {
  const out = []
  const walk = (vm) => { if ((vm.$options.__file || '').includes('SaleHubSidebar')) out.push(vm); (vm.$children || []).forEach(walk) }
  walk(window.$nuxt.$root)
  const links = new Set()
  const gom = (x) => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) return x.forEach(gom); if (typeof x.link === 'string') links.add(x.link.split('?')[0]); Object.values(x).forEach((v) => typeof v === 'object' && gom(v)) }
  out.forEach((v) => { gom(v.navLinks); gom(v.groups) })
  document.querySelectorAll('a[href^="/"]').forEach((e) => links.add(e.getAttribute('href').split('?')[0]))
  return [...links]
}"""
if a.token_file:
    token = open(a.token_file).read().strip()
else:
  req = urllib.request.Request(a.api + '/api/v1/users/auth/login', data=json.dumps({'email': a.email, 'password': a.password}).encode(),
                             headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
  token = json.load(urllib.request.urlopen(req))['access_token']

ket_qua = []
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 1600, 'height': 1000})
    page = ctx.new_page()
    page.goto(a.fe + '/login', wait_until='domcontentloaded')
    page.evaluate("t => localStorage.setItem('access_token', t)", token)
    if a.nguon_link == 'menu':
        page.goto(a.fe + '/', wait_until='domcontentloaded')
        page.wait_for_function(CHO_APP, timeout=120000)
        page.wait_for_timeout(a.cho)
        dash = sorted({l for l in page.evaluate(DOC_MENU) if l.endswith('/dashboard')})
        tim = set()
        for d in dash:
            try:
                page.goto(a.fe + d, wait_until='domcontentloaded', timeout=120000)
                page.wait_for_function(CHO_APP, timeout=120000)
                page.wait_for_timeout(a.cho)
                tim.update(page.evaluate(DOC_MENU))
            except Exception as e:
                print('Không đọc được menu', d, str(e)[:120], flush=True)
        bo = ('/change_password', '/assign/messages')
        links = sorted(l for l in tim if l.startswith('/') and not l.startswith(bo) and '/employee_info/' not in l)
        print(f'Menu của tài khoản: {len(links)} màn (từ {len(dash)} phân hệ)', flush=True)
    else:
        links = links_file
    links = links[a.tu:a.den]
    cur = {}

    def on_resp(r):
        if not r.url.startswith(a.api) or not cur:
            return
        s = r.status
        if s >= 500 or s in (404, 405):
            body = ''
            try:
                body = r.text()[:300]
            except Exception:
                pass
            cur['loi_api'].append(f'{s} {r.request.method} {r.url[len(a.api):][:160]} {body}')
        elif s == 403:
            cur['cam_api'].append(f'{r.request.method} {r.url[len(a.api):][:120]}')

    page.on('response', on_resp)
    page.on('pageerror', lambda e: cur and cur['loi_js'].append(str(e)[:300]))
    page.on('console', lambda m: cur and m.type == 'error' and cur['console'].append(m.text[:300]))

    for i, link in enumerate(links):
        cur.clear()
        cur.update({'link': link, 'loi_api': [], 'cam_api': [], 'loi_js': [], 'console': [], 'den': '', 'giay': 0})
        t0 = time.time()
        try:
            page.goto(a.fe + link, wait_until='domcontentloaded', timeout=120000)
            page.wait_for_function("() => window.$nuxt && !document.querySelector('.sk-circle') && document.querySelector('#__nuxt') && document.querySelector('#__nuxt').innerText.length > 20", timeout=120000)
            page.wait_for_timeout(a.cho)
        except Exception as e:
            cur['loi_js'].append('TIMEOUT/ĐIỀU HƯỚNG: ' + str(e)[:200])
        cur['den'] = page.url[len(a.fe):]
        if a.nguon_link == 'menu' and (cur['den'].startswith('/pages/extras/404') or cur['den'].startswith('/login')):
            cur['loi_js'].append('MENU HIỆN MÀ VÀO KHÔNG ĐƯỢC → ' + cur['den'])
        cur['giay'] = round(time.time() - t0, 1)
        ket_qua.append(dict(cur))
        flag = 'LỖI' if (cur['loi_api'] or cur['loi_js']) else ('403' if cur['cam_api'] else 'ok')
        print(f"[{i + a.tu}] {flag:4} {cur['giay']:5}s {link} -> {cur['den']}", flush=True)
    b.close()

json.dump(ket_qua, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
