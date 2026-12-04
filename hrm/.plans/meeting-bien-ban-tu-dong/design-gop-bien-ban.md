# Gộp tab Biên bản (Nhập tay / Dùng AI) — 01/12/2026

Mockup: `mockup-gop-bien-ban.html` (ghép từ DOM + CSS chép nguyên app local :3000 — script `build_mockup.py`).

## Đã chốt (user 01/12/2026)
1. **Hướng A — AI điền vào biên bản chuẩn.** Chỉ còn 1 tab "Biên bản"; tab "AI tạo biên bản" bỏ. Nút gạt
   (V2BaseSegmented) **Nhập tay / Dùng AI** ở đầu khối IV, lưu theo từng cuộc họp.
2. **Đổi chế độ khi đã có dữ liệu: giữ dữ liệu cả 2**, chỉ hiện chế độ đang chọn (không xoá).
3. **Phần AI (ghi âm, bản chữ, người nói) chỉ người tạo / chủ trì xem**; người khác thấy biên bản đã đưa vào.
4. **Mặc định Nhập tay** khi tạo meeting.

## Bố cục
- I–III Thông tin chung + In / Xuất Excel — giữ nguyên.
- IV/ Nội dung meeting: 1/ Khảo sát nhu cầu KH (dùng chung, giữ nguyên) · [Dùng AI] 2/ Ghi âm & AI soạn biên bản
  (ghi âm / tải file, bản chữ + người nói, Nội dung chi tiết, Tóm tắt, nút **Đưa vào biên bản**) · Ghi nhận nội dung
  meeting (dùng chung; dòng do AI điền có nhãn AI + mốc giờ) · Tài liệu đính kèm (dùng chung).
- V/ Kết luận (dùng chung, vẫn bắt buộc khi Hoàn thành); Dùng AI có nút **Lấy kết luận AI**.
- "Gợi ý nhiệm vụ" của AI gộp vào bảng Ghi nhận (giao nhiệm vụ từ cột Hành động như hiện tại).
- In / Xuất Excel: phần cũ giữ nguyên; Dùng AI thêm 3 mục tuỳ chọn: Nội dung chi tiết · Tóm tắt · Bản chữ có người
  nói (phụ lục).

## Đề xuất đã đưa vào mockup đầy đủ (01/12, user: "làm mockup đầy đủ theo hướng bạn đề xuất")
5. Bảng Ghi nhận ← phần AI MỚI **"Ghi nhận nội dung"** (mỗi vấn đề 1 dòng, AI soạn dựa trên Nội dung chi tiết; thay
   "Gợi ý nhiệm vụ"). Chi tiết / Tóm tắt ở lại khối AI (đọc, sửa, in tuỳ chọn). Kết luận AI → V/ Kết luận.
6. Nhiệm vụ 1 luồng chung: dòng có việc → tick sẵn "Giao người xử lý" + người thực hiện / hạn nếu họp có nói; giao từ
   nút Giao từng dòng hoặc **"Giao các dòng đã đủ người & hạn (n)"**; dòng thiếu thì nhắc "thiếu …".
7. Khối AI hiện đủ 3 nút phần: Nội dung chi tiết · Tóm tắt · Kết luận.
8. Popup **"Đưa vào biên bản"**: xem trước từng dòng (tick bỏ dòng), cột Ưu tiên.
9. **User chốt 01/12: Đưa vào (kể cả lần sau, sau khi Tạo lại AI) XOÁ CẢ bảng Ghi nhận (kể cả dòng nhập tay) + Kết luận**,
   thay toàn bộ bằng kết quả AI; popup cảnh báo số dòng bị xoá. Nhiệm vụ đã giao vẫn còn ở phân hệ Nhiệm vụ (mất liên
   kết "Đã giao n nhiệm vụ" ở dòng cũ).
10. **Mức độ ưu tiên** (user: "chưa nhập được mức độ ưu tiên khi giao việc"): dòng tick "Giao người xử lý" có chip
    Bình thường / Cao / Khẩn cấp (prioritySegments, kiểu tkp-prio-seg như form nhiệm vụ) ngay dưới ô tick, trong cột
    Nội dung; màn Chi tiết hiện nhãn màu. AI gợi ý mức theo lời trong họp. Nút Giao (từng dòng → form tạo nhiệm vụ
    nhận sẵn priority) và giao hàng loạt đều dùng mức này. ⇒ cần cột `meeting_reports.priority` (migration) — áp cho
    cả chế độ Nhập tay.

Mockup `mockup-gop-bien-ban.html` (build_mockup2.py) — 7 bước: Nhập tay · AI chưa ghi âm · AI có kết quả · Popup đưa
vào · Sau khi đưa vào (Sửa) · Chi tiết giao nhiệm vụ · Popup cấu hình in. Đo Playwright 01/12: mỗi bước đúng panel,
số dòng / nhãn AI / tick / nút Giao khớp dữ liệu, nút gạt đúng vị trí, không tràn ngang.

## Chốt thêm (user 01/12)
11. Đổi chế độ / "Đưa vào biên bản" / sửa bảng: **áp đúng logic hiện có về điều kiện lập biên bản** (màn nào, trạng thái nào,
    hạn nhập #11014 đang cho sửa biên bản thì mới được) — không thêm luật mới.
12. Đồng ý 2 cột mới: `meetings.report_mode` (meeting cũ = Nhập tay) · `meeting_reports.priority` (mặc định Bình thường).
13. UI bảng gọn: OK. Yêu cầu tiếp: tối ưu TỔNG THỂ tab Biên bản (logic, khoa học, gọn) — xem mục "Bố cục tab v2".

14. (Q1 01/12) **Sửa luôn `syncReports`** trong đợt này: chạy thử xác nhận lỗi xoá–tạo lại id trước; đúng thì cập nhật
    theo id (sửa dòng cũ, thêm dòng mới, xoá dòng bị bỏ) để giữ liên kết nhiệm vụ.
15. (Q2 01/12) "Đưa vào biên bản": **cảnh báo + GIỮ LẠI các dòng đã giao nhiệm vụ** (giữ nguyên dòng + liên kết); dòng
    chưa giao và Kết luận thay bằng AI. Popup ghi "Giữ lại n dòng đã giao nhiệm vụ". (Điều chỉnh mục 9.)

## Còn mở (hỏi khi lên plan code)
- (đã chốt mục 9)
- Màn chi tiết (đang xem) hay chỉ màn sửa mới được Đưa vào biên bản / đổi chế độ?
- Cột lưu chế độ (vd `meetings.report_mode`) + migration; dữ liệu cũ mặc định Nhập tay.

## Bảng Ghi nhận dạng GỌN (user 01/12: "tối ưu UI/UX bảng nội dung + giao việc, nhìn rối quá")
- 4 cột: `#` (+ icon AI) · **Nội dung trao đổi** (dòng 2 xám "→ phương án", chip mốc giờ mai-ts) · **Giao việc** (chip người
  thực hiện · ngày hạn · nhãn ưu tiên trên 1 hàng; "Đề xuất: …" dòng phụ; thiếu ⇒ chữ cam "Chưa chọn người / Chưa có hạn";
  dòng không giao ⇒ "Chỉ ghi nhận") · thao tác.
- Màn Sửa: KHÔNG hiện ô nhập ở chế độ xem; bấm ✎ ⇒ dòng mở **khung sửa ngay dưới dòng** (nội dung, phương án, tick Giao
  người xử lý, người đề xuất / thực hiện / hạn / ưu tiên, Huỷ / Xong), mỗi lúc 1 dòng. Thêm dòng = mở khung sửa dòng mới.
- Màn Chi tiết: cùng bố cục; thao tác = Giao (V2BaseQuickAddButton) / "Đã giao n"; đầu bảng "Giao n việc đã đủ người & hạn".
- Đo 01/12 (mockup): bảng 6 dòng màn Chi tiết 500px → 404px; dòng ~90px → 59–66px; không tràn ngang.
- Khi code: đây là thay đổi giao diện bảng biên bản của CẢ chế độ Nhập tay (MeetingReport.vue) — bản in / Excel không đổi.

## Bố cục tab v2 (01/12 — user: "tối ưu lại tổng thể toàn bộ Tab biên bản, logic, khoa học, gọn hơn")
Thứ tự theo luồng làm việc, mỗi khối 1 card V2BaseFormSection, bỏ số La Mã trên màn (bản in giữ nguyên đánh số):
1. **Thanh đầu tab** (thay khối "I–III Thông tin chung"): Cách lập biên bản [Nhập tay | Dùng AI] (màn Chi tiết: nhãn chỉ
   đọc) · "ⓘ I–III tự thêm khi in" · Hạn nhập biên bản (#11014) · In · Xuất Excel. Cao 50px.
2. **Khảo sát nhu cầu khách hàng** (khi loại họp cần) — mặc định THU GỌN 1 dòng tóm tắt + "Mở chi tiết". 74px.
3. **Ghi âm & AI soạn biên bản** (chỉ Dùng AI) — tự thu gọn theo tiến độ: chưa ghi 156px · có kết quả (3 phần + dải Đưa
   vào) 466px · ĐÃ đưa vào ⇒ 1 dòng 81px ("Đã đưa vào lúc … · 6 dòng + Kết luận" + Xem kết quả AI / Bản chữ / Đưa vào lại).
4. **Ghi nhận nội dung meeting** — bảng gọn (mục trên); tiêu đề kèm "n dòng · m việc cần giao"; nút Thêm dòng (Sửa) /
   "Giao n việc đã đủ người & hạn" (Chi tiết) ở đầu card.
5. **Kết luận \*** — Dùng AI có nút "Lấy kết luận AI" + nhãn AI khi nội dung từ AI.
6. **Tài liệu đính kèm** — chưa có tài liệu ⇒ 1 dòng "Chưa có tài liệu · Thêm tài liệu" (không vẽ bảng rỗng).
Đo mockup (1280px): màn Chi tiết Dùng AI sau khi đưa vào 6 dòng: cả tab 1,069px; nút cụm cách 12px; không tràn ngang.
