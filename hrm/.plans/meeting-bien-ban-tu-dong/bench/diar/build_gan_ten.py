#!/usr/bin/env python3
"""Sinh gan-ten-nguoi-noi.html từ labeled_*.txt — công cụ gán tên người nói chạy trên máy (không cần server).
python3 build_gan_ten.py [labeled_resnet34.txt]"""
import json
import os
import re
import sys

D = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, 'labeled_resnet34.txt')
rows = []
for line in open(src, encoding='utf-8').read().splitlines():
    m = re.match(r'\[(\d\d:\d\d)\] (Người \d+|\?): (.*)', line)
    if m:
        rows.append({'t': m.group(1), 's': m.group(2), 'x': m.group(3)})

TPL = r'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gán tên người nói</title>
<style>
:root{--bg:#f8fafc;--card:#fff;--line:#e5e7eb;--muted:#6b7280;--text:#1f2937;--brand:#2563eb}
*{box-sizing:border-box}body{margin:0;font:14px/1.55 -apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--text)}
.wrap{max-width:1100px;margin:0 auto;padding:16px}
h1{font-size:18px;margin:0 0 4px}.sub{color:var(--muted);margin:0 0 14px}
.grid{display:grid;grid-template-columns:300px 1fr;gap:14px}@media(max-width:800px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.spk{display:flex;align-items:center;gap:8px;margin-bottom:8px}
.dot{width:12px;height:12px;border-radius:3px;flex:0 0 12px}
.spk label{flex:0 0 74px;font-weight:600}.spk small{color:var(--muted);flex:0 0 58px;text-align:right}
input[type=text]{flex:1;min-width:0;padding:6px 8px;border:1px solid #cbd5e1;border-radius:6px;font:inherit}
input[type=text]:focus{outline:none;border-color:var(--brand)}
.btns{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
button{padding:7px 12px;border-radius:6px;border:1px solid #cbd5e1;background:#fff;cursor:pointer;font:inherit}
button.primary{background:var(--brand);border-color:var(--brand);color:#fff}
.opt{display:flex;gap:6px;align-items:center;color:var(--muted);margin-top:10px}
.tx{max-height:78vh;overflow:auto}
.row{display:flex;gap:10px;padding:4px 6px;border-radius:4px}.row:hover{background:#f1f5f9}
.t{color:var(--muted);font-variant-numeric:tabular-nums;flex:0 0 44px}
.who{flex:0 0 120px;font-weight:600}.say{flex:1}
.filter{margin-bottom:8px;display:flex;gap:6px;flex-wrap:wrap}
.chip{font-size:12px;padding:3px 8px;border-radius:999px;border:1px solid var(--line);background:#fff;cursor:pointer}
.chip.on{border-color:var(--brand);color:var(--brand)}
</style></head><body><div class="wrap">
<h1>Gán tên người nói — test 4</h1>
<p class="sub">Gõ tên cho từng nhãn (vd "Anh Phong", "Chị Thúy"), bản chữ bên phải đổi ngay. Bấm chip để chỉ xem 1 người khi nghe đối chiếu. Tên đã gõ được nhớ trên máy này.</p>
<div class="grid">
<div class="card"><div id="spks"></div>
<div class="opt"><input type="checkbox" id="merge" checked><label for="merge">Gộp các dòng liền nhau cùng người</label></div>
<div class="btns"><button class="primary" id="dl">Tải bản chữ .txt</button><button id="cp">Copy</button><button id="rs">Xoá tên</button></div>
<p class="sub" id="msg" style="margin-top:8px"></p></div>
<div class="card"><div class="filter" id="flt"></div><div class="tx" id="tx"></div></div>
</div></div>
<script>
const ROWS = __ROWS__;
const COLORS = ['#2563EB','#16A34A','#D97706','#7C3AED','#DC2626','#0EA5E9','#64748B'];
const KEY = 'gan-ten-nguoi-noi-test4';
let names = {}; try { names = JSON.parse(localStorage.getItem(KEY) || '{}') } catch (e) {}
let only = null;
const labels = [...new Set(ROWS.map(r => r.s))].sort((a, b) => (parseInt(a.replace(/\D/g, '')) || 99) - (parseInt(b.replace(/\D/g, '')) || 99));
const words = {}; ROWS.forEach(r => { words[r.s] = (words[r.s] || 0) + r.x.split(/\s+/).length });
const color = l => COLORS[labels.indexOf(l) % COLORS.length];
const nameOf = l => (names[l] || '').trim() || l;
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
function save() { try { localStorage.setItem(KEY, JSON.stringify(names)) } catch (e) {} }
function blocks() {
  const merge = document.getElementById('merge').checked, out = [];
  ROWS.forEach(r => { const last = out[out.length - 1];
    if (merge && last && last.s === r.s) last.x += ' ' + r.x; else out.push(Object.assign({}, r)); });
  return out;
}
function renderSpk() {
  document.getElementById('spks').innerHTML = labels.map(l => '<div class="spk"><span class="dot" style="background:' + color(l) + '"></span><label>' + l + '</label><input type="text" data-l="' + l + '" value="' + esc(names[l] || '') + '" placeholder="Nhập tên"><small>' + words[l] + ' từ</small></div>').join('');
  document.querySelectorAll('#spks input').forEach(i => i.addEventListener('input', e => { names[e.target.dataset.l] = e.target.value; save(); renderTx(); renderFlt(); }));
}
function renderFlt() {
  document.getElementById('flt').innerHTML = '<span class="chip ' + (only === null ? 'on' : '') + '" data-l="">Tất cả</span>' + labels.map(l => '<span class="chip ' + (only === l ? 'on' : '') + '" data-l="' + l + '" style="color:' + color(l) + '">' + esc(nameOf(l)) + '</span>').join('');
  document.querySelectorAll('#flt .chip').forEach(c => c.onclick = () => { only = c.dataset.l || null; renderFlt(); renderTx(); });
}
function renderTx() {
  document.getElementById('tx').innerHTML = blocks().filter(b => !only || b.s === only).map(b => '<div class="row"><span class="t">' + b.t + '</span><span class="who" style="color:' + color(b.s) + '">' + esc(nameOf(b.s)) + '</span><span class="say">' + esc(b.x) + '</span></div>').join('');
}
const asText = () => blocks().map(b => '[' + b.t + '] ' + nameOf(b.s) + ': ' + b.x).join('\n');
document.getElementById('merge').onchange = renderTx;
document.getElementById('dl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([asText()], {type: 'text/plain;charset=utf-8'})); a.download = 'test4-ban-chu-co-ten.txt'; a.click(); };
document.getElementById('cp').onclick = () => navigator.clipboard.writeText(asText()).then(() => { document.getElementById('msg').textContent = 'Đã copy.' });
document.getElementById('rs').onclick = () => { names = {}; save(); renderSpk(); renderFlt(); renderTx(); };
renderSpk(); renderFlt(); renderTx();
</script></body></html>'''

out = os.path.join(D, 'gan-ten-nguoi-noi.html')
open(out, 'w', encoding='utf-8').write(TPL.replace('__ROWS__', json.dumps(rows, ensure_ascii=False)))
print(len(rows), 'dòng →', out)
