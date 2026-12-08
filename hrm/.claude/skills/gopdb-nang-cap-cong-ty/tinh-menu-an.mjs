// Tính danh sách menu_key cần ẨN khi đưa 1 công ty từ FE cũ (nhánh tpe) lên gop_db, để menu "y như đang dùng".
//
//   node tinh-menu-an.mjs --client <thư mục hrm-client có node_modules> --cu <commit FE cũ> --moi <commit gop_db> \
//        [--tat erp,decision] [--bat rice]
//
// Quy tắc (đọc cả cây menu thật bằng esbuild, KHÔNG regex):
//  1. Phân hệ cũ ĐANG HIỆN = có trong SUBSYSTEMS cũ, không nằm trong --tat (các cờ use_erp/use_decision… = 0 của DB).
//     Link cũ đang hiện = mọi `link` trong cây menu của các phân hệ đó.
//  2. Ở gop_db: phân hệ có key trùng phân hệ cũ đang hiện, hoặc 'admin' (màn Vai trò mới) ⇒ GIỮ NGUYÊN (được cả màn mới).
//     Phân hệ cũ bị tắt (--tat) ⇒ ẨN.
//  3. Phân hệ MỚI của gop_db ⇒ chỉ giữ nhánh menu có chứa link cũ đang hiện (màn được dời sang đây); nhánh còn lại ẨN;
//     không nhánh nào chứa link cũ ⇒ ẨN cả phân hệ.
//  4. Ở MỌI phân hệ còn hiện: mục trỏ vào đường bị `middleware/modules.js` chặn khi phân hệ đó tắt (vd `/decision`,
//     `/regulations` khi tắt decision; `/rice` khi tắt rice) ⇒ ẨN, vì bấm vào sẽ bị đẩy về 404 (gặp ở Toyota 07/12/2026:
//     gop_db dời "Danh mục hỗ trợ chi phí hoạt động" /decision/... sang menu Chấm công). Thêm tiền tố bằng --chan /a,/b.
// In ra JSON { an: [menu_key…], giu: {...}, chuyen: [...], link_hien: [màn còn hiện — dùng để dò màn sau khi nâng] } — truyền `an` cho `gopdb:nang-cap-cong-ty --buoc=menu --an-phan-he=`.
import { execSync } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { createRequire } from 'node:module'

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => (v.startsWith('--') ? a.concat([[v.slice(2), arr[i + 1]]]) : a), []))
const client = path.resolve(args.client || '.')
const tat = new Set((args.tat || '').split(',').filter(Boolean))
const bat = new Set((args.bat || '').split(',').filter(Boolean))
const CHAN_THEO_PHAN_HE = { decision: ['/decision', '/regulations'], rice: ['/rice'] }
const chan = new Set((args.chan || '').split(',').filter(Boolean))
for (const k of tat) for (const t of CHAN_THEO_PHAN_HE[k] || []) chan.add(t)
const biChan = (l) => !!l && [...chan].some((t) => l === t || l.startsWith(t + '/'))
const require = createRequire(path.join(client, 'package.json'))
const esbuild = require('esbuild')

function xuat(commit) {
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'menu-' + commit.replace(/\W/g, '') + '-'))
    execSync(`git -C "${client}" archive ${commit} components utils | tar -x -C "${dir}"`)
    return dir
}

async function napSubsystems(dir) {
    const out = path.join(dir, '__bundle.mjs')
    await esbuild.build({
        entryPoints: [path.join(dir, 'components/subsystems.js')],
        bundle: true, format: 'esm', platform: 'node', outfile: out, logLevel: 'silent',
        plugins: [{
            name: 'alias',
            setup(b) {
                b.onResolve({ filter: /^[@~]\// }, (a) => {
                    let p = path.join(dir, a.path.slice(2))
                    for (const c of [p, p + '.js', path.join(p, 'index.js')]) if (fs.existsSync(c) && fs.statSync(c).isFile()) return { path: c }
                    return { path: p, namespace: 'rong' }
                })
                b.onResolve({ filter: /\.(vue|scss|css|svg|png)$/ }, (a) => ({ path: a.path, namespace: 'rong' }))
                b.onLoad({ filter: /.*/, namespace: 'rong' }, () => ({ contents: 'export default {}', loader: 'js' }))
            },
        }],
        external: ['vue', 'lodash', 'dayjs', 'moment'],
    })
    return import(out)
}

function duyet(items, cha, cb) {
    for (const it of items || []) {
        const p = cha.concat([it.label])
        cb(it, p)
        duyet(it.subItems, p, cb)
    }
}
function links(items) {
    const s = new Set()
    duyet(items, [], (it) => { if (it.link) s.add(String(it.link).split('?')[0]) })
    return s
}

const cu = await napSubsystems(xuat(args.cu))
const moiDir = xuat(args.moi)
const moi = await napSubsystems(moiDir)
const vis = await import(path.join(moiDir, '__vis.mjs')).catch(async () => {
    await esbuild.build({ entryPoints: [path.join(moiDir, 'utils/menuVisibility.js')], bundle: true, format: 'esm', platform: 'node', outfile: path.join(moiDir, '__vis.mjs'), logLevel: 'silent' })
    return import(path.join(moiDir, '__vis.mjs'))
})

const cuHien = cu.SUBSYSTEMS.filter((s) => !tat.has(s.key) && (!s.isShowKey || bat.has(s.key) || !tat.has(s.key)))
const linkCu = new Set()
for (const s of cuHien) for (const l of links(s.menu)) linkCu.add(l)
const keyCu = new Set(cuHien.map((s) => s.key))

const an = []
const linkHien = new Set()
const giu = {}
const chuyen = []
for (const s of moi.SUBSYSTEMS) {
    if (keyCu.has(s.key) || s.key === 'admin') {
        giu[s.key] = 'giữ nguyên (phân hệ đang dùng)'
        duyet(s.menu, [], (it, p) => {
            const l = it.link ? String(it.link).split('?')[0] : null
            if (!l) return
            if (biChan(l)) { an.push(vis.buildMenuKey(s.key, p, it)); chuyen.push(`ẨN vì phân hệ tắt: ${s.key} :: ${p.join(' › ')} (${l})`); return }
            linkHien.add(l)
        })
        continue
    }
    if (tat.has(s.key)) { an.push(vis.buildSubsystemKey(s.key)); continue }
    const coLinkCu = (items) => [...links(items)].some((l) => linkCu.has(l))
    if (!coLinkCu(s.menu)) { an.push(vis.buildSubsystemKey(s.key)); continue }
    giu[s.key] = 'chỉ giữ nhánh có màn cũ'
    const xet = (items, cha) => {
        for (const it of items || []) {
            const p = cha.concat([it.label])
            const l = it.link ? String(it.link).split('?')[0] : null
            if (l && biChan(l)) { an.push(vis.buildMenuKey(s.key, p, it)); continue }
            if (l && linkCu.has(l)) { chuyen.push(`${s.key} :: ${p.join(' › ')} (${l})`); linkHien.add(l); continue }
            if (it.subItems && coLinkCu(it.subItems)) { xet(it.subItems, p); continue }
            an.push(vis.buildMenuKey(s.key, p, it))
        }
    }
    xet(s.menu, [])
}
console.log(JSON.stringify({ an, giu, chuyen, link_hien: [...linkHien].filter((l) => l.startsWith('/')).sort() }, null, 1))
