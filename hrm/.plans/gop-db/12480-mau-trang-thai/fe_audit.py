"""#12480 kiểm kê FE: màn hiển thị trạng thái mà màu không lấy từ BE / mã ngoài chuẩn. Chạy trong hrm-client."""
import re, glob, json, sys, collections
STD = {'#16A34A','#2563EB','#D97706','#F59E0B','#DC2626','#0EA5E9','#7C3AED','#64748B','#6B7280'}
STATUS = re.compile(r'status_(name|text|label)|statusName|statusText|statusLabel|getStatus(Name|Text|Label)|trạng thái', re.I)
res = {}
for f in glob.glob('pages/**/*.vue', recursive=True) + glob.glob('components/**/*.vue', recursive=True):
    f = f.replace(chr(92), '/')
    if f.startswith('components/V2Base'): continue
    s = open(f, encoding='utf8', errors='ignore').read()
    tpl = s.split('<script')[0]
    if not STATUS.search(tpl): continue
    flags = []
    if re.search(r'status-pill|tpl-status-', tpl): flags.append('pill')
    if re.search(r'<b-badge|class="[^"]*\bbadge(-\w+)?\b', tpl): flags.append('bs-badge')
    for m in re.finditer(r'<V2BaseBadge[^>]*?:color="([^"]+)"', tpl):
        e = m.group(1)
        if not re.search(r'(status_?color|statusColor|\.color)\b', e) or re.search(r'\(', e): flags.append('local-color:' + e[:40])
    if re.search(r'<V2BaseBadge(?![^>]*:color=)[^>]*:variant=', tpl): flags.append('variant-map')
    if re.search(r'status[^"]*"[^>]*:style="|:style="[^"]*(statusColor|status)', tpl): flags.append('inline-style')
    if re.search(r':class="[^"]*(text-(success|danger|warning|info|primary)|badge-)', tpl): flags.append('bs-class')
    hexes = {h.upper() for h in re.findall(r"['\"](#[0-9A-Fa-f]{6})['\"]", s.split('<script')[1].split('</script>')[0] if '<script' in s else '')}
    non = sorted(hexes - STD)
    # chỉ tính hex trong map trạng thái (gần chữ status/trạng thái)
    sc = s.split('<script')[1] if '<script' in s else ''
    if non and re.search(r'(status|trạng thái)[\s\S]{0,300}#[0-9A-Fa-f]{6}', sc, re.I): flags.append('script-hex:' + ','.join(non[:6]))
    if flags: res[f] = flags
json.dump(res, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('files', len(res))
c = collections.Counter(x.split(':')[0] for v in res.values() for x in v); print(c)
c2 = collections.Counter(f.split('/')[1] for f in res); print(c2)
