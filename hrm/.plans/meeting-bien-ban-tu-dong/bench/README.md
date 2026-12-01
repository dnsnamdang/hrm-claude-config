# Bộ đo chất lượng chuyển chữ (design-toi-uu-chat-luong.md §14)

Chạy trên VPS dev (`ssh -p 2230 erp_tpe@124.158.4.24`), thư mục `~/meeting-ai-bench` — KHÔNG đụng app dev-hrm.
Dùng venv + model của app: `/var/www/tpe/shared/meeting-ai/{venv,models/large-v3}`, nice 19, 4 thread.

- Âm thanh: `test4.webm` (= ~/Desktop/test 4.webm, họp 30'30"). 3 đoạn 5': A 00:00–05:00 · B 22:00–27:00 · C 10:00–15:00.
- `ref/{A,B,C}.txt`: bản chữ CHUẨN — Claude soạn nháp từ lượt chuyển chữ tốt nhất (meeting 2335 minute 2),
  **user nghe & sửa** (mỗi dòng "[mm:ss] câu"; mốc giờ chỉ để dò, không tính điểm).
- `prep.sh`: cắt 3 đoạn ra `clips/*.wav`.
- `run.sh <tên cấu hình> [--prompt ..] [--hotwords ..]`: chuyển chữ 3 đoạn bằng `transcribe.py` (bản trong thư mục này) ⇒ `out/<cấu hình>/{A,B,C}.json`.
- `wer.py ref out/<cấu hình>`: tỉ lệ sai từ (WER) từng đoạn + chung, sau chuẩn hoá (chữ thường, bỏ dấu câu, giữ dấu tiếng Việt).

Cấu hình đợt 1: `old` (prompt như app trước 30/11, không hotwords) · `new` (prompt + hotwords từ điển).

Chấm tóm tắt (thủ công): mỗi phần ghi số ý sai · ý thiếu · mâu thuẫn · mốc giờ sai — `cham-tom-tat.md`.
