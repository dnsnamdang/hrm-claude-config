#!/usr/bin/env python3
"""Thử lời dặn "đoán nghĩa câu vô nghĩa" trên 1 đoạn bản chữ (không ghi DB).
ANTHROPIC_API_KEY=... python3 thu_doan_nghia.py labeled_resnet34.txt 18:00 25:00"""
import json
import os
import re
import sys
import urllib.request

PROMPT = """Bạn là người hiệu đính bản chữ cuộc họp tiếng Việt do máy chuyển từ ghi âm (không dấu câu, hay nghe nhầm).
Mỗi dòng: "#<số> [mm:ss] <người nói>: câu".

Với MỖI dòng có từ nghe nhầm, cụm vô nghĩa trong tiếng Việt, hoặc thiếu dấu câu:
- Viết lại câu cho có nghĩa, đúng chính tả, có dấu câu — dựa vào ngữ cảnh các dòng trước/sau, chủ đề cuộc họp.
- Giữ văn nói và đúng ý người nói; KHÔNG thêm ý mới, KHÔNG tóm tắt, KHÔNG gộp/tách dòng.
- "kind": "fix" = chắc chắn (sửa chính tả, từ nghe nhầm rõ ràng, dấu câu);
          "guess" = phải ĐOÁN ý từ ngữ cảnh (cụm vô nghĩa) — người dùng sẽ nghe lại để xác nhận;
          "unclear" = không đoán được, giữ nguyên câu.
- "note": ngắn gọn đã đổi gì.
Trả về DUY NHẤT mảng JSON: [{"i": 12, "text": "...", "kind": "fix|guess|unclear", "note": "..."}]"""

src, t_from, t_to = sys.argv[1], sys.argv[2], sys.argv[3]
rows = []
for line in open(src, encoding='utf-8'):
    m = re.match(r'\[(\d\d:\d\d)\] (Người \d+|\?): (.*)', line.strip())
    if m and t_from <= m.group(1) < t_to:
        rows.append((m.group(1), m.group(2), m.group(3)))
user = "CHỦ ĐỀ: họp nội bộ phần mềm HRM/ERP (nhiệm vụ, vấn đề, nhóm làm việc, giao việc, mã phòng).\n\n" + "\n".join(
    f"#{i} [{t}] {s}: {x}" for i, (t, s, x) in enumerate(rows))
body = json.dumps({"model": "claude-sonnet-5-5", "max_tokens": 8000, "system": PROMPT,
                   "messages": [{"role": "user", "content": user}]}).encode()
req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
    "x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"})
res = json.load(urllib.request.urlopen(req, timeout=300))
text = "".join(b.get("text", "") for b in res["content"])
if "[" not in text: print("STOP", res.get("stop_reason"), res["usage"], repr(text[:800])); sys.exit(1)
items = json.loads(text[text.index('['):text.rindex(']') + 1])
print("usage", res["usage"]["input_tokens"], "in /", res["usage"]["output_tokens"], "out;", len(items), "dòng")
for it in items:
    t, s, x = rows[it["i"]]
    print(f"\n[{t}] {s} ({it['kind']})\n  GỐC: {x}\n  SỬA: {it['text']}")
