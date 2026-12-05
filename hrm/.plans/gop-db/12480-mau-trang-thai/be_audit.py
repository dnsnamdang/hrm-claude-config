import re, glob, sys, json, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from classify import classify, G
ENTRY = re.compile(r"\[([^\[\]]{0,400}?)\]", re.S)
def kv(body, key):
    m = re.search(r"['\"]%s['\"]\s*=>\s*(['\"])(.*?)\1" % key, body)
    return m.group(2) if m else None
out = []
for f in glob.glob('Modules/**/*.php', recursive=True) + glob.glob('app/**/*.php', recursive=True):
    f = f.replace(os.sep, '/')
    if '/Tests/' in f or '/Database/' in f: continue
    s = open(f, encoding='utf8', errors='ignore').read()
    if "'name'" not in s and '"name"' not in s: continue
    for m in ENTRY.finditer(s):
        b = m.group(1)
        name = kv(b, 'name') or kv(b, 'text') or kv(b, 'label')
        if not name: continue
        color = kv(b, 'color'); typ = kv(b, 'type') or kv(b, 'class') or kv(b, 'variant')
        if not color and not typ: continue
        if color and not re.match(r'#[0-9A-Fa-f]{6}$', color): continue
        if typ and not color and typ not in ('danger','success','warning','info','primary','secondary','light','dark','muted'): continue
        g = classify(name)
        line = s[:m.start()].count('\n') + 1
        exp = G.get(g)
        ok = color and exp and color.upper() == exp
        out.append(dict(f=f, line=line, name=name, color=color, type=typ, group=g, expected=exp, ok=bool(ok)))
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), ensure_ascii=False, indent=0)
bad = [o for o in out if not o['ok']]
print('entries', len(out), 'files', len({o['f'] for o in out}), '| lệch/thiếu màu', len(bad), 'files', len({o['f'] for o in bad}))
print('không phân nhóm được', sum(1 for o in out if not o['group']))
print(collections.Counter(o['f'].split('/')[1] for o in bad))
