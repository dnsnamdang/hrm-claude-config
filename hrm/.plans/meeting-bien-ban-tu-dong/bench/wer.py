#!/usr/bin/env python3
"""WER bản chuyển chữ so với bản chuẩn. python3 wer.py ref out/<cấu hình>
ref/X.txt: mỗi dòng "[mm:ss] câu" (mốc giờ bỏ qua). out/<cấu hình>/X.json: {"segments":[{"text":..}]}"""
import json, os, re, sys, unicodedata

def norm(text):
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub(r"\[[0-9:]+\]", " ", text)          # mốc giờ
    text = re.sub(r"\[\?\]", " ", text)
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return text.split()

def edit(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]

ref_dir, out_dir = sys.argv[1], sys.argv[2]
tot_e = tot_n = 0
for c in "ABC":
    rp, op = os.path.join(ref_dir, c + ".txt"), os.path.join(out_dir, c + ".json")
    if not (os.path.exists(rp) and os.path.exists(op)):
        print(f"{c}: thiếu file"); continue
    ref = norm("\n".join(l for l in open(rp, encoding="utf-8") if not l.startswith("#")))
    hyp = norm(" ".join(s["text"] for s in json.load(open(op, encoding="utf-8"))["segments"]))
    e = edit(ref, hyp)
    tot_e += e; tot_n += len(ref)
    print(f"{c}: WER {e / max(1, len(ref)):.1%}  ({e} lỗi / {len(ref)} từ chuẩn, máy ra {len(hyp)} từ)")
if tot_n:
    print(f"CHUNG: WER {tot_e / tot_n:.1%}  ({tot_e}/{tot_n})")
