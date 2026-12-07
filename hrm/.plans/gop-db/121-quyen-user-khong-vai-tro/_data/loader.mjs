import { pathToFileURL } from 'node:url'
import fs from 'node:fs'
const ROOT = 'D:/laragon/www/hrm/hrm-client/'
export async function resolve(spec, ctx, next) {
  let s = spec
  if (s.startsWith('@/') || s.startsWith('~/')) s = pathToFileURL(ROOT + s.slice(2)).href
  if ((s.startsWith('file:') || s.startsWith('.')) && !/\.(m?js|json)$/.test(s)) {
    const base = s.startsWith('.') ? new URL(s, ctx.parentURL) : new URL(s)
    for (const ext of ['.js', '/index.js']) { const u = new URL(base.href + ext); if (fs.existsSync(u)) return { url: u.href, shortCircuit: true, format: 'module' } }
  }
  if (s.startsWith('file:')) return { url: s, shortCircuit: true, format: 'module' }
  return next(s, ctx)
}
export async function load(url, ctx, next) {
  if (url.startsWith('file:') && url.endsWith('.js')) { const r = await next(url, { ...ctx, format: 'module' }); return { ...r, format: 'module' } }
  return next(url, ctx)
}
