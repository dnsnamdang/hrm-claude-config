# Bản in HĐLĐ: mục "i." in thành "a." (chị Duyên NSHC báo qua chat 09/12) — @cuong61n

- [x] 09/12 Tra bản in HĐLĐ 846 (chị Duyên: "nay làm 4-5 HĐ cái nào cũng thế", ảnh hộp thoại in khoanh đỏ đoạn Điều 3)
  - Nghiệp vụ: Điều 3 khoản 1 "Nghĩa vụ" và khoản 2 "Quyền lợi" đánh a, b, c… — mục thứ 9 ("Khi nghỉ việc phải bàn giao…", "Chế độ nghỉ ngơi…") in ra "a." thay vì "i."
  - Gốc: mẫu in id 9 "Hợp đồng lao động xác định thời hạn_HN" (bảng `hrm_print_templates`, sửa lần cuối 20/11/2026 bởi user 883) có 2 thẻ `<li … value="1">` — dấu vết dán từ Word (Word hiểu "i." là số La Mã = 1). HĐ lập từ mẫu chép nguyên HTML vào `decision_labor_contracts.print_template` → 10 HĐ từ 01/12 dính (832, 840–843, 846–850); mẫu 69/70/71 (ETEK GREEN) không dính. Không phải lỗi code / bộ chia trang Paged.js (HTML in ra giữ nguyên `value="1"`)
  - Đã kiểm (local :3002, tạm chép mẫu HĐ 846 vào HĐ 704 rồi trả lại; chặn hộp thoại in, lấy đúng HTML nút In gửi đi, xuất PDF 100% + 90%): còn `value="1"` → "a."; bỏ 2 thuộc tính → "i." đúng. Không tái hiện được vệt gạch ngang trong ảnh (ảnh nhỏ, có thể là vạch khoanh đỏ)
  - Trạng thái: user đồng ý "xử lý" → đã sửa PROD (mục dưới)
- [x] 09/12 Sửa dữ liệu PROD (hrm_erp_gop), sao lưu HTML từng bản ghi ở `backup-20261209*/` cùng thư mục; mỗi UPDATE khoá bằng MD5 nội dung cũ
  - Chỉ bỏ ` value="1"` ở `<li>` KHÔNG đứng đầu danh sách (đánh số sai); `value="10"` của mục "j" ngay sau tự đúng
  - Đợt 1: mẫu 9 + 10 HĐ từ 01/12 (832, 840–843, 846–850) — 11/11 dòng
  - Đợt 2 (quét toàn bộ): thêm 7 mẫu cùng lỗi (7, 10, 40, 41, 62, 63, 73 — HN / STPE / TPV / Etekpower) + 145 HĐLĐ cũ từ 17/12/2025 (mẫu 9: 108, 7: 15, 62: 12, 63: 6, 41: 4, 40: 1) — 152/152 dòng; HĐ 750 có value="1" ở mục đầu (đúng) → bỏ qua
  - Đợt 3: bảng `decisions` 4 dòng cùng nội dung (549, 716, 790, 791) — 4/4
  - Kiểm sau sửa: không còn mẫu nào / HĐ nào (trừ 750) có `<li value="1">` lệch vị trí; 6 bảng quyết định khác (phụ lục, thanh lý, đào tạo…) = 0

## Đợt 2 — khoảng trắng lớn giữa "Điều 3" / "1. Nghĩa vụ:" / "a." (user báo lại 09/12: "tôi thấy vẫn bị mà")
- [x] 09/12 Sửa bộ chia trang dùng chung `utils/print/pagedContract.js` (hrm-client gop_db, worktrees/gop_db-client) — đang chờ kiểm hồi quy
  - Nghiệp vụ: ảnh user gửi là "Điều 3" + "1. Nghĩa vụ:" nằm cuối tờ, mục a sang tờ sau → giữa chúng hở 1 khoảng trắng lớn; ngoài ra mỗi lần sang danh sách mới hở thêm 16px
  - Gốc 1 (khoảng hở 16px): `createDocumentProfile` đặt `normalizeCss` (mặc định trình duyệt, thêm 04/12 khi đưa Paged.js vào) SAU CSS của chứng từ ⇒ `ul, ol { margin: 1em !important }` đè `margin: 0.3em` của `decisionPrintStyle.js`. Sửa: đưa `normalizeCss` lên TRƯỚC (đúng như in cũ = mặc định trình duyệt + CSS chứng từ). Đo lại: lề ol 16px → 4.8px
  - Gốc 2 (tiêu đề trơ cuối tờ): luật chống mồ côi chỉ nhận đoạn "Điều N". Thêm `isHeadingBlock()`: đoạn/mục danh sách ngắn ≤ 80 ký tự, in đậm toàn bộ, kết thúc bằng ":" (không tính trong bảng); cụm tiêu đề liền nhau chỉ ngắt ở tiêu đề trên cùng (`previousHeading()`), mục đầu danh sách ngắt ở cả `<ol>`
  - Kiểm hồi quy (local :3002, HĐ 704 tạm chứa nội dung HĐ 846), chạy cùng bộ 27 mẫu với code cũ ↔ mới, so số tờ + dòng cuối mỗi tờ:
    - 0 mẫu báo "Không chia được" ở cả 2 bản
    - 7 chứng từ KHÔNG soạn bằng CKEditor (biên bản họp, phiếu bảo hành, phiếu thu, phiếu chi, PNK, yêu cầu tính giá, HĐ vận chuyển): giống hệt từng tờ
    - Quyết định không có danh sách (khen thưởng, kỷ luật, cử đào tạo, tiếp nhận, điều chuyển, thành lập PB): giống hệt
    - Mẫu có danh sách (HĐLĐ 669/677/702/704, phụ lục 412, bổ nhiệm 4, sửa đổi PB 1, định biên 5): chữ dồn khít hơn nên điểm ngắt tờ dịch lên; HĐ 702 và 704 từ 5 tờ còn 4 (bản cũ có tờ chỉ chứa 1 dòng / tờ trắng)
    - HĐ 704: bản cũ "Điều 3" nằm cuối tờ 2, bản mới "Điều 3" + "1. Nghĩa vụ:" + mục a cùng sang tờ 3
    - Gia hạn HĐ 119 / chấm dứt HĐ 199 không có nội dung in ở DB local (timeout cả 2 bản, không phải lỗi)
  - Trạng thái: user duyệt "đẩy task mẫu in lên prod" → commit 060af27b3 trên gop_db (hrm-client), đã push, deploy PROD bằng ~/build_tpe.sh 09/12
  - Đối chiếu phản hồi chị Duyên ("trước in ok, nay giãn dòng nhảy trang"): dựng lại cách in cũ trước 04/12 (iframe trắng + CSS quyết định lineHeight 1.4 + @page 20/15/20/25mm) và bản in mới (HTML thật nút In gửi ra, có DOCTYPE) cho cùng nội dung HĐ 846 → PDF: cả 2 đều 4 tờ, khoảng cách dòng và khoảng cách giữa danh sách như nhau, mục "i." đúng; khác duy nhất: bản mới đưa "Điều 3" + "1. Nghĩa vụ:" sang tờ 3 cùng mục a
  - Bẫy khi tự kiểm: lấy `outerHTML` của iframe in sẽ mất `<!DOCTYPE>` → Chrome dựng quirks mode, dòng có chữ cỡ khác bị ép sát (16px) — phải thêm `<!DOCTYPE html>` trước khi xuất PDF
