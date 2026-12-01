# Tối ưu chất lượng bản chữ + biên bản — Đợt 1 (30/11/2026)

User duyệt "làm theo đề xuất" (30/11): mục 14 → 1, 4, 9, 11 → 8, 10 (danh sách phương án ở tin nhắn 30/11).
Đợt 2 (sau khi đo): so PhoWhisper (5) với 1 dịch vụ cloud (7); quyết tách người nói (6).

## Đã chốt (30/11, AskUserQuestion)
1. Từ điển thuật ngữ chung: **file trong repo** `hrm-api/config/meeting_ai_glossary.php` (sửa = deploy).
2. Bản chữ chuẩn để đo: **Claude soạn nháp từ bản chữ tốt nhất hiện có, user nghe & sửa**.
3. Chạy đo Whisper: **VPS dev**, thư mục riêng `~/meeting-ai-bench`, dùng venv + model có sẵn
   `/var/www/tpe/shared/meeting-ai`, nice 19, 4 thread — không đụng code/DB/worker dev-hrm.
4. Hiệu đính bản chữ: **giữ cả 2 bản** — lưu bản gốc Whisper + danh sách chỉnh sửa; màn hiện bản hiệu đính,
   có nút xem bản gốc, chỗ [?] tô nổi. ⇒ 1 migration thêm cột (HỎI RIÊNG trước khi chạy, nêu tên file + DB).

## Thiết kế
### 1 — Bỏ nén 32 kbps (hrm-client `utils/audioRecorder.js`)
Bỏ `audioBitsPerSecond: 32000` ⇒ mặc định trình duyệt (opus ~128 kbps, 30' ≈ 28 MB < giới hạn 200 MB dev).
Giữ nguyên echoCancellation/noiseSuppression (A/B mục 2 để đợt sau).

### 4 — Từ điển thuật ngữ
- `config/meeting_ai_glossary.php`: `terms` = danh sách từ/cụm đúng chính tả (tên công ty, mã phòng, từ nghiệp vụ);
  `misheard` = cặp "máy hay nghe nhầm ⇒ đúng" (vd "đèn xe kho" ⇒ "đề nghị xuất kho").
- Whisper: `initial_prompt` = tiêu đề + mô tả ngắn + khách hàng + người dự + thuật ngữ (cắt 800 ký tự);
  thêm `--hotwords` (faster-whisper 1.2.1) = thuật ngữ + tên người dự.
- Claude: đưa cả `terms` + `misheard` vào khối ngữ cảnh.
- Nội dung bản đầu: Claude soạn từ 2 lượt chữ meeting 2335 + danh mục phòng ⇒ user duyệt.

### 11 — Thêm ngữ cảnh cho Claude
Thêm vào khối THÔNG TIN CUỘC HỌP: khách hàng (`customer_name`), nội dung/chương trình (`content`, cắt 2.000 ký tự).

### 8 — Hiệu đính bản chữ
- Sau khi có bản chữ, phần sinh nội dung đầu tiên tự chạy bước hiệu đính (khoá Cache::lock theo minute, chạy 1 lần).
- Claude KHÔNG viết lại cả bản (quá dài, tốn token ra) mà trả JSON danh sách sửa theo số dòng:
  `[{"i": 12, "text": "câu đã sửa", "uncertain": false, "note": "nghe nhầm 'đèn xe kho'"}]`;
  `uncertain: true` = chỗ không chắc (đánh [?]). Chia đoạn ~15.000 ký tự.
- Lưu `meeting_ai_minutes.transcript_corrections_json` (longText, nullable) — cột mới, migration
  `2026_11_30_000001_add_transcript_corrections_to_meeting_ai_minutes`. Trạng thái ở `parts_status.clean`.
- 4 phần dùng bản đã hiệu đính (dòng [?] giữ nguyên chữ + đánh dấu "[?]").
- Màn "Bản chữ cuộc họp": mặc định bản hiệu đính, dòng đã sửa tô nhẹ (di chuột/bấm thấy câu gốc), dòng [?] tô vàng;
  công tắc "Bản gốc".

### 9 — Tạo theo chuỗi
- Tóm tắt / Kết luận / Nhiệm vụ dựa trên **Nội dung chi tiết** (+ bản chữ làm căn cứ trích). Chưa có Chi tiết ⇒
  tự tạo Chi tiết trước (ghi vào phần Chi tiết, có phiên bản) rồi mới tạo phần được bấm.
- Luật cứng ở COMMON: 1 ý chỉ ở 1 trạng thái — đã ở "Vấn đề còn mở" thì không ở "Đã thống nhất"; mốc giờ thống
  nhất `hh:mm:ss` (từ bản chữ), bỏ mm:ss.

### 10 — Lượt tự kiểm
- Sau Tóm tắt và Kết luận (ngắn): 1 lần gọi soát bản nháp với Nội dung chi tiết + bản chữ: bỏ ý không có căn cứ,
  sửa mâu thuẫn, chuẩn mốc giờ; trả bản đã sửa. Chi tiết (dài) và Nhiệm vụ (có câu trích) không tự kiểm.

### 14 — Bộ đo (ngoài source, `.plans/.../bench/`)
- 3 đoạn × 5' của `~/Desktop/test 4.webm`: A 00:00–05:00 (đầu file, từng bị mất), B 22:00–27:00 (chỗ mâu thuẫn),
  C 1 đoạn nhiều thuật ngữ. Bản chuẩn `ref/A.txt…` (Claude nháp, user sửa).
- `bench.py`: chạy transcribe.py theo cấu hình (cũ / mới), tính tỉ lệ sai từ (WER) sau chuẩn hoá (chữ thường,
  bỏ dấu câu). Tóm tắt chấm theo bảng: ý sai · ý thiếu · mâu thuẫn · mốc giờ sai.

## Kết quả đo lần 1 (30/11 ~21:30, dev, so với bản NHÁP — chưa phải bản chuẩn)
| Cấu hình | A (từ ra) | B | C | Thời gian A/B/C |
|---|---|---|---|---|
| old (prompt cũ) | 799 | 969 | 926 | 358/245/212 s |
| new (prompt + hotwords 31 từ) | 610 | 778 | 802 | 407/455/304 s |
- hotwords SỬA THUẬT NGỮ RẤT TỐT ("Ban Lãnh đạo duyệt", "chuyển chờ duyệt", "Zalo") NHƯNG: bịa "Hãy đăng ký kênh…"
  giữa file, bỏ sót đoạn (A 61–100 s, C 109–134 s), gộp câu dài ⇒ ít chữ hơn 15–25%, chậm hơn.
- ⇒ Quyết định tạm: `meeting_ai.whisper_hotwords` = false (mặc định); từ điển vẫn dùng ở Claude (hiệu đính).
  transcribe.py lọc câu kiểu kênh YouTube ở MỌI vị trí.
- Đang đo thêm: `short` (hotwords 10 từ) · `inprompt` (thuật ngữ trong initial_prompt, không hotwords).
- WER thật cần user sửa `bench/ref/{A,B,C}.txt`.

## Kết quả đo lần 2 (30/11 ~22:00) — 4 cấu hình Whisper
| Cấu hình | Từ ra A/B/C | Thuật ngữ đúng | Chỗ nghe nhầm (9 mẫu) |
|---|---|---|---|
| old | 799/969/926 | ít | 16 |
| new (hotwords 31 từ) | 610/778/799 | nhiều | 0 — nhưng bịa câu + mất đoạn |
| short (hotwords 10 từ) | 501/753/530 | khá | 0 — mất chữ nặng nhất |
| inprompt (thuật ngữ trong initial_prompt) | 754/997/926 | ≈ old | 17 |
⇒ Gợi ý từ cho Whisper: hoặc vô tác dụng, hoặc làm mất nội dung. GIỮ whisper_hotwords = false. Thuật ngữ trông vào
Claude hiệu đính + đợt 2 (đổi mô hình). User 30/11: từ viết tắt không ai đọc khi họp ⇒ bỏ ý "từ điển viết tắt".
User 30/11: từ điển tay không tính trước được cho mọi chủ đề ⇒ hướng tự sinh từ dữ liệu (chờ user chốt).

## Lên dev-hrm 30/11 ~21:40 (user cho phép ①→⑤)
- develop api ee8962d4d · client 954237771 (kèm 1 commit người khác mỗi repo, không migration); nhánh bf8360340 / 7b0013bfb.
- hrm_erp_test: migrate --path đúng 2026_11_30_000001; route:cache; queue:restart (2 worker chạy lại 21:39).
- ⚠️ Thử thật THẤT BẠI: key Claude trên dev (chép từ prod TPE ngày 20/11) báo "credit balance is too low" —
  cả key local cũng vậy. Nội dung cũ meeting 2335 không mất (job lỗi trước khi ghi).

## Phương án 3 (user chọn 30/11 ~22:15): từ điển tự sinh → đợt 2 so mô hình
Đã chốt (AskUserQuestion 30/11):
1. Nguồn từ điển tự sinh: **Nhân viên + phòng ban** · **Khách hàng của meeting** (tên KH + người liên hệ) ·
   **Tên màn hình/menu phần mềm**. KHÔNG lấy hàng hoá. Chỉ đưa cho Claude (bước hiệu đính), không đưa Whisper.
2. Từ điển tay: **giữ phần thuật ngữ chung, bỏ các cặp "nghe nhầm" chỉ đúng với test 4**.
3. PhoWhisper: **thử trên VPS dev**, venv riêng ~/meeting-ai-bench/pho (torch CPU + transformers + ctranslate2),
   đổi vinai/PhoWhisper-large → CTranslate2, đo A/B/C như lần trước. Không đụng app dev-hrm.
4. Cloud STT: **chưa thử**.

Thiết kế từ điển tự sinh:
- Service `MeetingAi\GlossaryBuilder::forMeeting($meeting, $transcript)`: gom ứng viên từ 3 nguồn (lọc công ty meeting),
  chuẩn hoá bỏ dấu + chữ thường, chấm điểm = tỉ lệ âm tiết của ứng viên có trong bản chữ; giữ ứng viên ≥ 60% và
  ≥ 1 âm tiết đặc trưng (tên riêng: tên gọi khớp), tối đa ~150 mục, sắp theo điểm.
- Tên menu: FE là nguồn duy nhất (components/subsystems.js + subsystem-menu/*) ⇒ script trích ra file sinh sẵn
  `hrm-api/config/meeting_ai_menu_terms.php` (bundle esbuild như memory audit-menu-registry), chạy lại khi menu đổi.
- Khối ngữ cảnh Claude: "TÊN RIÊNG CÓ THỂ XUẤT HIỆN (lấy từ dữ liệu hệ thống)" — Claude chỉ dùng để sửa chính tả
  tên/màn bị nghe nhầm, không thêm ý.

## Đợt 2 — PhoWhisper-large vs large-v3 (30/11 ~23:45, dev, cùng prompt, không hotwords)
| | Từ ra A/B/C | Thuật ngữ đúng | Chỗ nghe nhầm (9 mẫu) | Thời gian A/B/C |
|---|---|---|---|---|
| large-v3 (old) | 799/969/926 | ít | 16 | 358/245/212 s |
| PhoWhisper-large | **1061/1137/1088 (+15–33%)** | "ban giám đốc duyệt", "chờ duyệt", "Zalo" ×5 | **1** | 317/302/240 s |
- PhoWhisper nghe tiếng Việt văn nói tốt hơn rõ: thêm nhiều chữ (đoạn A large-v3 mất câu), gần như hết lỗi đồng âm.
- Nhược: KHÔNG dấu câu, chữ thường, mỗi đoạn ~30 s (mốc giờ thô, khó đọc) ⇒ cần tách câu theo word_timestamps
  (khoảng lặng) trong transcribe.py + Claude thêm dấu câu ở bước hiệu đính.
- Model: ~/meeting-ai-bench/pho/model-ct2 (fp32 6 GB, nạp int8). Chưa đưa vào app.
- Từ điển tự sinh (GlossaryBuilder) code xong local, PHPUnit 48/48, chưa commit/chưa lên dev.

## Tách người nói — đo sherpa-onnx (01/12, dev ~/meeting-ai-bench/diar, test 4 trọn 30'30")
- pyannote-segmentation-3.0 (ONNX) + embedding, ngưỡng 0.5, 4 thread, nice 19:
  · wespeaker resnet34: **5 người**, 513 lượt, **226 s** (RTF 0.12) — giây nói: 707/475/260/249/32.
  · 3dspeaker eres2net: 194 "người" — ngưỡng 0.5 không hợp thang điểm model này (cần dò ngưỡng nếu muốn so).
- Bản chữ PhoWhisper (lượt 3) ghép nhãn theo chồng lấn thời gian: bench/diar/labeled_resnet34.txt — CHỜ user nghe đối chiếu.
- Hạn chế: đoạn chữ dài ≤30 từ nên đổi người giữa đoạn bị gộp; khi tích hợp nên cắt đoạn tại ranh giới lượt lời (word_timestamps).
- pyannote bản PyTorch chưa đo: cần token HuggingFace (chấp nhận điều khoản speaker-diarization-3.1 + segmentation-3.0).
