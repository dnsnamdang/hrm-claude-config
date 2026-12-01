#!/usr/bin/env python3
"""Ghép nhãn người nói vào bản chữ: mỗi đoạn chữ lấy người nói chiếm nhiều thời gian nhất trong khoảng của nó.
python merge.py TRANSCRIPT_JSON DIAR_JSON OUT_TXT  (TRANSCRIPT_JSON = list segments {start,end,text})"""
import json, sys
segs = json.load(open(sys.argv[1])); turns = json.load(open(sys.argv[2]))["turns"]
out, prev = [], None
for s in segs:
    cover = {}
    for t in turns:
        ov = min(s["end"], t["end"]) - max(s["start"], t["start"])
        if ov > 0:
            cover[t["speaker"]] = cover.get(t["speaker"], 0) + ov
    spk = "Người %d" % (max(cover, key=cover.get) + 1) if cover else "?"
    m, sec = divmod(int(s["start"]), 60)
    if spk != prev:
        out.append("")
        prev = spk
    out.append(f"[{m:02d}:{sec:02d}] {spk}: {s['text']}")
open(sys.argv[3], "w").write("\n".join(out).strip() + "\n")
print("ghi", sys.argv[3], len(segs), "đoạn")
