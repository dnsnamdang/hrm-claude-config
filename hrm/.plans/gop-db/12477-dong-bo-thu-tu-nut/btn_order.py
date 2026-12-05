"""Kiểm kê thứ tự nút (#12477). Chạy trong hrm-client: python -X utf8 btn_order.py [--list] [--json out]
Hạng: 0 Lưu nháp · 1 chính (primary) · 2 phụ (secondary) · 3 nguy hiểm · 4 Làm mới/Nhập lại · 5 Đóng/Huỷ/Quay lại
Nhóm = các nút là con trực tiếp (hoặc bọc 1 lớp span/div/template) của cùng 1 phần tử cha."""
import glob, re, os, sys, json
from html.parser import HTMLParser

BTN = {'v2basebutton', 'b-button'}
WRAP = {'span', 'div', 'template', 'b-overlay'}
def norm(t): return re.sub(r'\s+', ' ', t).strip()

class Node:
    def __init__(s, tag, attrs, line, parent):
        s.tag, s.attrs, s.line, s.parent, s.kids, s.text = tag, dict(attrs), line, parent, [], ''
VOID = {'input','br','img','hr','meta','link','col','area','base','embed','source','track','wbr'}
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.root = Node('root', [], 0, None); s.cur = s.root
    def handle_starttag(s, tag, attrs):
        n = Node(tag, attrs, s.getpos()[0], s.cur); s.cur.kids.append(n)
        if tag not in VOID: s.cur = n
    def handle_startendtag(s, tag, attrs):
        s.cur.kids.append(Node(tag, attrs, s.getpos()[0], s.cur))
    def handle_endtag(s, tag):
        n = s.cur
        while n is not None and n.tag != tag: n = n.parent
        if n is not None and n.parent is not None: s.cur = n.parent
    def handle_data(s, d):
        n = s.cur
        while n is not None:
            n.text += d; n = n.parent

def btn_of(n):
    if n.tag in BTN: return n
    if n.tag in WRAP:
        bs = [k for k in n.kids if k.tag in BTN]
        others = [k for k in n.kids if k.tag not in BTN]
        if len(bs) == 1 and not any(k.tag in BTN or k.tag in WRAP for k in others): return bs[0]
    return None

DRAFT = re.compile(r'lưu nháp', re.I)
DANGER_TXT = re.compile(r'^(xoá|xóa|từ chối|không duyệt|hủy phiếu|huỷ phiếu|hủy duyệt|huỷ duyệt|xoá phiếu|xóa phiếu|hủy|huỷ)\b', re.I)
RESET = re.compile(r'^(làm mới|nhập lại|xoá trắng|xóa trắng|đặt lại|xoá lọc|xóa lọc)\b', re.I)
EXIT = re.compile(r'^(đóng|hủy bỏ|huỷ bỏ|quay lại|thoát|bỏ qua|cancel|close|trở lại)\b', re.I)
EXIT2 = re.compile(r'^(hủy|huỷ|không)$', re.I)
def rank(b):
    a = b.attrs; t = norm(b.text)
    keys = set(a.keys())
    variant = (a.get('variant') or '')
    danger = a.get('status') == 'danger' or (b.tag == 'v2basebutton' and 'danger' in variant)
    if DRAFT.search(t): return 0, t
    if danger and 'primary' in keys and not re.fullmatch(r'(đóng|quay lại|hủy|huỷ)', t, re.I): return 3, t
    if EXIT.search(t): return 5, t
    if EXIT2.search(t) and not (danger and 'primary' in keys): return 5, t   # "Hủy" đóng popup
    if danger: return 3, t
    if RESET.search(t): return 4, t
    if DANGER_TXT.search(t): return 3, t
    if 'primary' in keys or variant in ('primary','success','info'): return 1, t
    if 'secondary' in keys or variant.startswith('outline') or variant in ('secondary','warning'): return 2, t
    if 'tertiary' in keys: return 4, t
    if 'light' in keys or variant == 'light': return 2, t
    return 1, t

FILTER = re.compile(r'^(tìm kiếm|tìm|áp dụng|lọc)$', re.I)
ACTION = re.compile(r'^(lưu|duyệt|gửi|xác nhận|đồng ý|chọn|in|hoàn thành|nhập kết quả|tạo mới|thêm mới|cập nhật|chuyển|trình|ký|chốt|nộp|import|xuất)', re.I)
def is_bar(g):
    ts = [t for _, t, _ in g]
    if any(FILTER.search(t) for t in ts): return False
    return any(r in (0, 5) for r, _, _ in g) or any(r == 1 and ACTION.search(t) for r, t, _ in g)
def scan(p):
    s = open(p, encoding='utf-8').read()
    m = re.search(r'<template[^>]*>(.*)</template>', s.split('<script')[0], re.S)
    if not m: return []
    pr = P(); 
    try: pr.feed(m.group(1))
    except Exception: return []
    off = s[:m.start(1)].count('\n')
    out = []
    def walk(n):
        seq = []
        for k in n.kids:
            b = btn_of(k)
            if b is not None:
                r, t = rank(b)
                if t: seq.append((r, t[:30], b.line + off))
            # slot làm vách ngăn: không gộp nút trước/sau slot thành 1 nhóm
            elif k.tag == 'slot' and seq: seq.append(('slot', k.attrs.get('name', ''), k.line + off))
        groups = [[]]
        for x in seq:
            if x[0] == 'slot': groups.append([])
            else: groups[-1].append(x)
        for g in groups:
            if len(g) >= 2 and is_bar(g):
                mx = -1; bad = False
                for r, _, _ in g:
                    if r < mx: bad = True
                    mx = max(mx, r)
                if bad: out.append(g)
        # V2Footer (#12477): slot custom-actions chỉ chứa nút chính/phụ; nút nguy hiểm/thoát -> slot danger-actions
        if n.tag == 'template' and ('#custom-actions' in n.attrs or 'v-slot:custom-actions' in n.attrs):
            def allb(x):
                for k in x.kids:
                    if k.tag in BTN: yield k
                    else: yield from allb(k)
            badb = [(r, t[:30], b.line + off) for b in allb(n) for r, t in [rank(b)] if r in (3, 4, 5) and t]
            if badb: out.append([('SLOT custom-actions có nút hạng 3/4/5', '', n.line + off)] + badb)
        for k in n.kids: walk(k)
    walk(pr.root)
    return out

files = glob.glob('pages/**/*.vue', recursive=True) + glob.glob('components/**/*.vue', recursive=True) + glob.glob('layouts/*.vue')
res = {}
for p in files:
    g = scan(p)
    if g: res[p.replace(os.sep, '/')] = g
print('file lệch:', len(res), '· nhóm lệch:', sum(len(v) for v in res.values()))
if '--list' in sys.argv:
    for p, gs in sorted(res.items()):
        for g in gs: print(p, '|', ' → '.join(f'{r}:{t}@{l}' for r, t, l in g))
if '--json' in sys.argv:
    json.dump(res, open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
